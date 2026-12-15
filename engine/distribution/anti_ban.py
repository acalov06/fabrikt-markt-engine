from __future__ import annotations

import random
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from ..config import get_channels_config
from ..db import get_conn, utc_now


@dataclass
class GateDecision:
    allowed: bool
    reason: str
    scheduled_for_utc: str
    sanitized_body: str


def _parse_iso(ts: str) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts)
    except ValueError:
        return None


def compute_jitter_slot(channel: str, base_time: datetime | None = None) -> str:
    cfg = get_channels_config()["channels"].get(channel, {})
    h_start, h_end = cfg.get("active_hours_utc", [12, 21])
    j_min, j_max = cfg.get("jitter_minutes", [10, 45])
    now = base_time or datetime.now(timezone.utc)
    # Gaussian jitter centered between j_min and j_max
    mu = (j_min + j_max) / 2.0
    sigma = max(1.0, (j_max - j_min) / 4.0)
    delay_min = max(j_min, min(j_max, int(random.gauss(mu, sigma))))
    slot = now + timedelta(minutes=delay_min)
    # Snap into active human hours window if outside
    if slot.hour < h_start:
        slot = slot.replace(hour=h_start, minute=random.randint(7, 53), second=random.randint(5, 55))
    elif slot.hour >= h_end:
        slot = (slot + timedelta(days=1)).replace(
            hour=h_start, minute=random.randint(7, 53), second=random.randint(5, 55)
        )
    return slot.isoformat(timespec="seconds")


def preflight_check(channel: str, body: str, subreddit: str = "") -> GateDecision:
    cfg_all = get_channels_config()
    ch_cfg = cfg_all["channels"].get(channel)
    if not ch_cfg or not ch_cfg.get("enabled", False):
        return GateDecision(False, f"CHANNEL_DISABLED:{channel}", "", body)

    conn = get_conn()
    try:
        health = conn.execute(
            "SELECT * FROM channel_health WHERE channel = ?", (channel,)
        ).fetchone()
        # Automatic daily rollover so 24/7 warm-up progresses cleanly across UTC days
        if health:
            last_upd = _parse_iso(health["updated_at"])
            now_utc = datetime.now(timezone.utc)
            if last_upd and last_upd.date() < now_utc.date():
                new_days = health["days_active"] + (1 if health["posts_today"] > 0 else 0)
                new_state = health["state"]
                if new_state == "COLD" and new_days >= 7:
                    new_state = "WARMING"
                elif new_state == "WARMING" and new_days >= 21:
                    new_state = "ACTIVE"
                elif new_state == "COOLDOWN":
                    cd = _parse_iso(health["cooldown_until"])
                    if not cd or now_utc >= cd:
                        new_state = "WARMING"
                conn.execute(
                    """
                    UPDATE channel_health
                    SET posts_today = 0, links_today = 0, days_active = ?, state = ?, updated_at = ?
                    WHERE channel = ?
                    """,
                    (new_days, new_state, utc_now(), channel),
                )
                conn.commit()
                health = conn.execute(
                    "SELECT * FROM channel_health WHERE channel = ?", (channel,)
                ).fetchone()
    finally:
        conn.close()

    state = health["state"] if health else "COLD"
    posts_today = health["posts_today"] if health else 0
    links_today = health["links_today"] if health else 0
    cooldown_until = _parse_iso(health["cooldown_until"]) if health else None
    now = datetime.now(timezone.utc)

    # 1. Circuit breaker cooldown check
    if state == "COOLDOWN" and cooldown_until and now < cooldown_until:
        return GateDecision(False, f"CIRCUIT_BREAKER_COOLDOWN_UNTIL:{cooldown_until.isoformat()}", "", body)

    # 2. Warm-up daily rate limit
    max_daily = ch_cfg["warmup_limits"].get(state, 1)
    if posts_today >= max_daily:
        return GateDecision(False, f"WARMUP_DAILY_CAP_REACHED:{posts_today}/{max_daily}({state})", "", body)

    # 3. External link ratio protection
    sanitized = body
    has_link = bool(re.search(r"https?://\S+", sanitized))
    max_link_ratio = ch_cfg.get("external_link_ratio_max", 0.35)
    projected_ratio = (links_today + (1 if has_link else 0)) / max(1, posts_today + 1)
    if has_link and posts_today >= 1 and projected_ratio > max_link_ratio:
        # Strip inline URL to protect organic reach (link goes to profile / reply funnel)
        sanitized = re.sub(r"\s*https?://\S+", "", sanitized).strip()
        sanitized += "\n\n(Search: fabrikt.co)"

    # 4. Community / Subreddit rule gate
    if channel == "reddit" and subreddit:
        sub_rule = ch_cfg.get("subreddit_rules", {}).get(subreddit, {})
        if sub_rule and not sub_rule.get("allow_direct_promo_link", False):
            sanitized = re.sub(r"\s*https?://\S+", "", sanitized).strip()

    # 5. Character length compliance
    max_chars = ch_cfg.get("max_chars", 2000)
    if len(sanitized) > max_chars and not ch_cfg.get("supports_threads", False):
        sanitized = sanitized[: max_chars - 3].rstrip() + "..."

    slot = compute_jitter_slot(channel, now)
    return GateDecision(True, f"APPROVED:{state}({posts_today+1}/{max_daily})", slot, sanitized)


def record_channel_publish(channel: str, had_link: bool) -> None:
    conn = get_conn()
    now = utc_now()
    try:
        row = conn.execute("SELECT * FROM channel_health WHERE channel = ?", (channel,)).fetchone()
        if not row:
            return
        posts = row["posts_today"] + 1
        links = row["links_today"] + (1 if had_link else 0)
        days = max(1, row["days_active"])
        state = row["state"]
        # Automatic warm-up progression
        if state == "COLD" and days >= 7:
            state = "WARMING"
        elif state == "WARMING" and days >= 21:
            state = "ACTIVE"
        conn.execute(
            """
            UPDATE channel_health
            SET posts_today = ?, links_today = ?, state = ?, updated_at = ?
            WHERE channel = ?
            """,
            (posts, links, state, now, channel),
        )
        conn.commit()
    finally:
        conn.close()


def trigger_circuit_breaker(channel: str, error_reason: str) -> str:
    policy = get_channels_config()["anti_ban_policy"]["circuit_breaker"]
    hours = int(policy.get("cooldown_hours", 48))
    until = (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat(timespec="seconds")
    conn = get_conn()
    try:
        conn.execute(
            """
            UPDATE channel_health
            SET state = 'COOLDOWN', cooldown_until = ?, last_error = ?, updated_at = ?
            WHERE channel = ?
            """,
            (until, error_reason[:240], utc_now(), channel),
        )
        conn.commit()
    finally:
        conn.close()
    return until
