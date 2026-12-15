#!/usr/bin/env python3
"""MARKT Autonomous Growth & Marketing Engine CLI for fabrikt.co."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.db import fetch_all, init_db
from engine.distribution.adapters import dispatch_queue
from engine.growth_tools.site_builder import build_growth_site
from engine.intel.scanner import run_intel_cycle
from engine.strategy.bandit import record_arm_feedback, select_next_cycle_arms
from engine.studio.generator import generate_campaign_batch, generate_fresh_cycle
from engine.studio.video_studio import render_viral_short_mp4
from engine.studio.visual_factory import render_all_visuals


def cmd_run(live: bool = False) -> dict:
    init_db()
    intel = run_intel_cycle()
    batch = generate_campaign_batch()
    if not batch:
        batch = generate_fresh_cycle(max_items=3, render_visuals=True)
    visuals = render_all_visuals()
    videos = render_viral_short_mp4()
    site = build_growth_site()
    bandit_next = [
        {"arm_id": a["arm_id"], "channel": a["channel"], "theta": a["sampled_theta"], "wildcard": bool(a["is_wildcard"])}
        for a in select_next_cycle_arms(batch_size=6)
    ]
    dispatched = dispatch_queue(live=live)
    return {
        "mode": "LIVE" if live else "DRY_RUN_READY",
        "intel": {"fetched": intel["fetched"], "newly_stored": intel["newly_stored"], "by_side": intel["by_side"]},
        "content_generated": batch,
        "visuals": visuals,
        "videos": videos,
        "growth_site": site,
        "bandit_next_cycle": bandit_next,
        "distribution": dispatched,
    }


def cmd_status() -> dict:
    init_db()
    return {
        "intel_count": fetch_all("SELECT market_side, COUNT(*) AS cnt FROM intel_signals GROUP BY market_side"),
        "experiments": fetch_all("SELECT arm_id, channel, status, trials, alpha, beta, last_score FROM experiments"),
        "content_items": fetch_all(
            "SELECT id, arm_id, channel, lang, linter_score, status, scheduled_for, utm_slug FROM content_items"
        ),
        "channel_health": fetch_all("SELECT channel, state, posts_today, links_today, cooldown_until FROM channel_health"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="MARKT Autonomous Marketing Engine (fabrikt.co)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Execute full autonomous cycle")
    p_run.add_argument("--live", action="store_true", help="Publish via configured official APIs")

    sub.add_parser("intel", help="Run live market & competitor scanner")
    sub.add_parser("studio", help="Generate & lint viral campaign batch")
    sub.add_parser("visuals", help="Render Design DNA PNG visuals ($0 headless Chrome)")
    sub.add_parser("video", help="Build HyperFrames project & render viral MP4s ($0)")
    sub.add_parser("site", help="Build viral calculator & Programmatic SEO static site")
    sub.add_parser("bandit", help="Select next 70/30 Thompson Sampling arms")

    p_dist = sub.add_parser("dispatch", help="Run Anti-Ban preflight & dispatch queue")
    p_dist.add_argument("--live", action="store_true")

    p_fb = sub.add_parser("feedback", help="Feed performance telemetry into Bandit optimizer")
    p_fb.add_argument("--arm", required=True)
    p_fb.add_argument("--impressions", type=int, required=True)
    p_fb.add_argument("--saves", type=int, default=0)
    p_fb.add_argument("--clicks", type=int, default=0)
    p_fb.add_argument("--signups", type=int, default=0)

    sub.add_parser("status", help="Show database, health, and campaign status")

    args = parser.parse_args()
    if args.cmd == "run":
        out = cmd_run(live=args.live)
    elif args.cmd == "intel":
        out = run_intel_cycle()
    elif args.cmd == "studio":
        out = generate_campaign_batch() or generate_fresh_cycle(max_items=3, render_visuals=True)
    elif args.cmd == "visuals":
        out = render_all_visuals()
    elif args.cmd == "video":
        out = render_viral_short_mp4()
    elif args.cmd == "site":
        out = build_growth_site()
    elif args.cmd == "bandit":
        out = select_next_cycle_arms()
    elif args.cmd == "dispatch":
        out = dispatch_queue(live=args.live)
    elif args.cmd == "feedback":
        out = record_arm_feedback(args.arm, args.impressions, args.saves, args.clicks, args.signups)
    elif args.cmd == "status":
        out = cmd_status()
    else:
        raise SystemExit(1)

    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
