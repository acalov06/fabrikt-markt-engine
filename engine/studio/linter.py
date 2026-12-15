from __future__ import annotations

import hashlib
import re
import statistics
from dataclasses import dataclass
from typing import Any

from ..config import get_brand_voice
from ..db import get_conn


@dataclass
class LintResult:
    passed: bool
    score: float
    simhash_hex: str
    max_existing_similarity: float
    notes: list[str]


def compute_simhash(text: str) -> str:
    tokens = re.findall(r"[a-z0-9çğıöşü]+", text.lower())
    if not tokens:
        return "0" * 16
    v = [0] * 64
    shingles = [" ".join(tokens[i : i + 3]) for i in range(max(1, len(tokens) - 2))]
    for sh in shingles:
        h = int(hashlib.md5(sh.encode("utf-8")).hexdigest()[:16], 16)
        for bit in range(64):
            if (h >> bit) & 1:
                v[bit] += 1
            else:
                v[bit] -= 1
    out = 0
    for bit in range(64):
        if v[bit] > 0:
            out |= 1 << bit
    return f"{out:016x}"


def simhash_similarity(hex_a: str, hex_b: str) -> float:
    a = int(hex_a, 16)
    b = int(hex_b, 16)
    dist = (a ^ b).bit_count()
    return round(1.0 - (dist / 64.0), 4)


def lint_content(text: str, persona: str = "systems_engineer", check_db_dedup: bool = True) -> LintResult:
    voice = get_brand_voice()
    thresh = voice["linter_thresholds"]
    score = 100.0
    notes: list[str] = []
    low = text.lower()

    # 1. Banned AI cliches (EN + TR)
    banned = voice["banned_ai_cliches_en"] + voice["banned_ai_cliches_tr"]
    found_cliches = [c for c in banned if c in low]
    if found_cliches:
        score -= 25.0 * len(found_cliches)
        notes.append(f"AI_CLICHE_DETECTED: {', '.join(found_cliches[:5])}")

    # 2. Em-dash & exclamation & hashtag spam
    em_dashes = text.count("—")
    if em_dashes > thresh["max_em_dashes"]:
        score -= 8.0 * (em_dashes - thresh["max_em_dashes"])
        notes.append(f"EXCESS_EM_DASH: {em_dashes}")

    excl = text.count("!")
    if excl > thresh["max_exclamation_marks"]:
        score -= 10.0 * (excl - thresh["max_exclamation_marks"])
        notes.append(f"EXCESS_EXCLAMATION: {excl}")

    hashtags = len(re.findall(r"(?<!\w)#[A-Za-z0-9_]+", text))
    if hashtags > thresh["max_hashtags"]:
        score -= 8.0 * (hashtags - thresh["max_hashtags"])
        notes.append(f"EXCESS_HASHTAGS: {hashtags}")

    # 3. Emoji limit per persona
    emoji_count = len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", text))
    max_emojis = voice["personas"].get(persona, {}).get("max_emojis", 1)
    if emoji_count > max_emojis:
        score -= 12.0 * (emoji_count - max_emojis)
        notes.append(f"EXCESS_EMOJIS: {emoji_count} > {max_emojis}")

    # 4. Concrete engineering/economic proof density
    proof_hits = 0
    for pat in voice["proof_signal_patterns"]:
        proof_hits += len(re.findall(pat, text, flags=re.IGNORECASE))
    if proof_hits < thresh["min_concrete_proof_signals"]:
        score -= 20.0
        notes.append(f"LOW_PROOF_DENSITY: {proof_hits} < {thresh['min_concrete_proof_signals']}")

    # 5. Sentence rhythm / burstiness (real humans vary sentence length)
    sentences = [s.strip() for s in re.split(r"[.!?\n]+", text) if len(s.strip().split()) >= 2]
    if len(sentences) >= 3:
        lengths = [len(s.split()) for s in sentences]
        stdev = statistics.pstdev(lengths)
        if stdev < thresh["min_sentence_length_stdev"]:
            score -= 10.0
            notes.append(f"MONOTONE_CADENCE: stdev={stdev:.2f}")

    # 6. Cross-platform SimHash deduplication against last 90 days
    sh = compute_simhash(text)
    max_sim = 0.0
    if check_db_dedup:
        try:
            conn = get_conn()
            rows = conn.execute(
                "SELECT simhash FROM content_items WHERE created_at >= datetime('now', '-90 days')"
            ).fetchall()
            conn.close()
            for r in rows:
                sim = simhash_similarity(sh, r["simhash"])
                if sim > max_sim:
                    max_sim = sim
            if max_sim > thresh["max_simhash_similarity"]:
                score -= 35.0
                notes.append(f"DUPLICATE_SIMHASH: {max_sim:.2f} > {thresh['max_simhash_similarity']}")
        except Exception:
            pass

    score = max(0.0, round(score, 1))
    passed = score >= thresh["min_score"] and max_sim <= thresh["max_simhash_similarity"]
    if not notes:
        notes.append(f"CLEAN: proof_signals={proof_hits}")
    return LintResult(
        passed=passed,
        score=score,
        simhash_hex=sh,
        max_existing_similarity=max_sim,
        notes=notes,
    )
