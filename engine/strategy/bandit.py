from __future__ import annotations

import random
from typing import Any

from ..db import get_conn, init_db, utc_now


def compute_intent_score(impressions: int, saves_shares: int, clicks: int, signups: int) -> float:
    imp = max(1, impressions)
    reach_norm = min(1.0, imp / 2500.0)
    save_rate = min(1.0, (saves_shares / imp) / 0.04)
    click_rate = min(1.0, (clicks / imp) / 0.035)
    signup_rate = min(1.0, (signups / max(1, clicks)) / 0.18) if clicks > 0 else 0.0
    score = 0.10 * reach_norm + 0.25 * save_rate + 0.30 * click_rate + 0.35 * signup_rate
    return round(min(1.0, max(0.0, score)), 4)


def record_arm_feedback(
    arm_id: str,
    impressions: int,
    saves_shares: int = 0,
    clicks: int = 0,
    signups: int = 0,
) -> dict[str, Any]:
    """Update Thompson Sampling Beta posterior and auto-promote/retire arms based on growth velocity."""
    init_db()
    score = compute_intent_score(impressions, saves_shares, clicks, signups)
    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM experiments WHERE arm_id = ?", (arm_id,)).fetchone()
        if not row:
            raise ValueError(f"Unknown arm_id: {arm_id}")

        new_alpha = round(row["alpha"] + score * 4.0, 3)
        new_beta = round(row["beta"] + (1.0 - score) * 4.0, 3)
        trials = row["trials"] + 1
        low_streak = row["low_streak"] + 1 if score < 0.25 else 0
        win_streak = row["win_streak"] + 1 if score >= 0.65 else 0

        status = row["status"]
        if low_streak >= 2 and trials >= 2:
            status = "RETIRED"
        elif win_streak >= 2:
            status = "WINNER"
        else:
            status = "ACTIVE"

        conn.execute(
            """
            UPDATE experiments
            SET alpha = ?, beta = ?, trials = ?,
                total_impressions = total_impressions + ?,
                total_saves_shares = total_saves_shares + ?,
                total_clicks = total_clicks + ?,
                total_signups = total_signups + ?,
                last_score = ?, low_streak = ?, win_streak = ?, status = ?, updated_at = ?
            WHERE arm_id = ?
            """,
            (
                new_alpha,
                new_beta,
                trials,
                impressions,
                saves_shares,
                clicks,
                signups,
                score,
                low_streak,
                win_streak,
                status,
                utc_now(),
                arm_id,
            ),
        )
        conn.commit()
    finally:
        conn.close()

    return {
        "arm_id": arm_id,
        "intent_score": score,
        "alpha": new_alpha,
        "beta": new_beta,
        "status": status,
        "low_streak": low_streak,
        "win_streak": win_streak,
    }


def select_next_cycle_arms(batch_size: int = 6, explore_ratio: float = 0.30) -> list[dict[str, Any]]:
    """70% Exploit (Thompson Sampling winners) / 30% Explore (wildcard & under-tested experiments)."""
    init_db()
    conn = get_conn()
    try:
        rows = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM experiments WHERE status IN ('ACTIVE', 'WINNER')"
            ).fetchall()
        ]
    finally:
        conn.close()

    if not rows:
        return []

    explore_slots = max(1, round(batch_size * explore_ratio))
    exploit_slots = max(1, batch_size - explore_slots)

    wildcards = [r for r in rows if r["is_wildcard"] == 1 or r["trials"] == 0]
    core = [r for r in rows if r not in wildcards] or rows

    for r in rows:
        r["sampled_theta"] = round(random.betavariate(max(0.5, r["alpha"]), max(0.5, r["beta"])), 4)

    core_ranked = sorted(core, key=lambda x: x["sampled_theta"], reverse=True)
    wild_ranked = sorted(wildcards, key=lambda x: (x["trials"], -x["sampled_theta"]))

    picked: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in core_ranked[:exploit_slots] + wild_ranked[:explore_slots]:
        if item["arm_id"] not in seen:
            picked.append(item)
            seen.add(item["arm_id"])

    # Fill any remaining slots if pool was smaller
    for item in sorted(rows, key=lambda x: x["sampled_theta"], reverse=True):
        if len(picked) >= batch_size:
            break
        if item["arm_id"] not in seen:
            picked.append(item)
            seen.add(item["arm_id"])
    return picked
