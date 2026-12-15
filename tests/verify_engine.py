"""Deterministic verification suite for MARKT Engine safety & optimization gates."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.studio.linter import compute_simhash, lint_content, simhash_similarity
from engine.strategy.bandit import compute_intent_score


def run_tests() -> None:
    # 1. Anti-Slop Linter MUST block classic AI marketing slop
    slop = (
        "In today's fast-paced world, we are thrilled to announce a revolutionary, "
        "game-changing, seamless solution to unlock the power of your computer! "
        "Delve into the future today! #AI #SaaS #Tech #Startup"
    )
    res_slop = lint_content(slop, persona="systems_engineer", check_db_dedup=False)
    assert not res_slop.passed, f"Expected AI slop to fail, got score={res_slop.score}"
    assert res_slop.score < 40, f"Expected very low score for AI slop, got {res_slop.score}"

    # 2. Concrete engineering copy MUST pass cleanly
    real_copy = (
        "We measured Windows JobObject eviction on 60 RTX cafe PCs.\n"
        "Player unlocks the desk -> Blender closes in 3.70 ms p99.\n"
        "Result: 8K Cycles frames cost $0.213 across 16 tiles with an offline SHA-256 receipt, "
        "and cafes keep 70% by invoice."
    )
    res_good = lint_content(real_copy, persona="systems_engineer", check_db_dedup=False)
    assert res_good.passed, f"Expected real engineering copy to pass, notes={res_good.notes}"
    assert res_good.score >= 85, f"Expected >=85, got {res_good.score}"

    # 3. SimHash catches near-duplicate cross-posts
    h1 = compute_simhash(real_copy)
    h2 = compute_simhash(real_copy.replace("60 RTX", "64 RTX"))
    h3 = compute_simhash("10-minute video transcoding on WebCodecs browser tabs costs $0.24 total.")
    assert simhash_similarity(h1, h2) > 0.70, "Near-duplicate should show high similarity"
    assert simhash_similarity(h1, h3) < 0.68, "Distinct post should show low similarity"

    # 4. Intent score weights real signups & clicks over empty impressions
    vanity = compute_intent_score(impressions=10000, saves_shares=5, clicks=2, signups=0)
    high_intent = compute_intent_score(impressions=1500, saves_shares=70, clicks=65, signups=14)
    assert high_intent > vanity * 2.5, f"High intent ({high_intent}) must crush vanity ({vanity})"

    print(
        f"ALL TESTS PASSED | slop_score={res_slop.score} | good_score={res_good.score} "
        f"| vanity={vanity} | high_intent={high_intent}"
    )


if __name__ == "__main__":
    run_tests()
