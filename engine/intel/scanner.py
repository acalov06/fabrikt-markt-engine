from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from typing import Any

from ..config import get_competitors
from ..db import get_conn, init_db, utc_now

USER_AGENT = "MARKT-Intel/1.0 (fabrikt.co research; compliant public API reader)"

PAIN_PATTERNS: dict[str, list[str]] = {
    "price_shock": ["expensive", "cost", "pricing", "bill", "overpriced", "too much", "cheaper", "budget"],
    "render_slow": ["hours", "slow", "render time", "8k", "4k", "timeout", "queue", "bottleneck"],
    "gpu_idle": ["idle", "earn", "passive", "monetize", "electricity", "rtx", "unused gpu", "cafe"],
    "crypto_skepticism": ["crypto", "token", "scam", "coin", "wallet", "web3", "nft"],
    "anticheat_fear": ["anti-cheat", "vanguard", "ban", "kernel", "fps drop", "background"],
    "cloud_egress": ["aws", "mediaconvert", "mux", "egress", "lambda", "ffmpeg", "transcode"],
}


def _http_get_json(url: str, timeout: int = 12) -> dict[str, Any] | None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def classify_signal(text: str) -> tuple[str, list[str], str]:
    low = text.lower()
    tags = [tag for tag, kws in PAIN_PATTERNS.items() if any(kw in low for kw in kws)]
    competitors = get_competitors()["competitors"]
    comp_hit = ""
    for comp in competitors:
        base = comp["name"].split("/")[0].strip().lower()
        if base in low:
            comp_hit = comp["name"]
            break

    if any(k in low for k in ["earn", "idle", "salad", "nicehash", "honeygain", "cafe", "monetize"]):
        side = "supply_earn"
    elif any(k in low for k in ["blender", "cycles", "render farm", "sheepit", "garagefarm", "rebus", "8k", "archviz"]):
        side = "demand_render"
    elif any(k in low for k in ["ffmpeg", "transcod", "mediaconvert", "mux", "video", "frames"]):
        side = "demand_video"
    else:
        side = "cold_tech"
    return side, tags, comp_hit


def scan_hacker_news(limit_per_query: int = 5) -> list[dict[str, Any]]:
    cfg = get_competitors()
    queries = cfg["intel_sources"]["hn_queries"]
    signals: list[dict[str, Any]] = []
    endpoints = [
        ("https://hn.algolia.com/api/v1/search", limit_per_query),
        ("https://hn.algolia.com/api/v1/search_by_date", 3),
    ]
    seen_ids: set[str] = set()
    for base_url, lim in endpoints:
        for q in queries:
            qs = urllib.parse.urlencode({"query": q, "tags": "story", "hitsPerPage": lim})
            data = _http_get_json(f"{base_url}?{qs}")
            if not data:
                continue
            for hit in data.get("hits", []):
                oid = str(hit.get("objectID", ""))
                title = (hit.get("title") or "").strip()
                if not oid or not title or oid in seen_ids:
                    continue
                seen_ids.add(oid)
                points = float(hit.get("points") or 0)
                comments = float(hit.get("num_comments") or 0)
                excerpt = f"HN discussion ({int(points)} pts, {int(comments)} comments) matching '{q}'"
                side, tags, comp = classify_signal(f"{title} {q}")
                signals.append(
                    {
                        "source": "hackernews",
                        "external_id": f"hn:{oid}",
                        "title": title,
                        "excerpt": excerpt,
                        "url": f"https://news.ycombinator.com/item?id={oid}",
                        "market_side": side,
                        "competitor_mentioned": comp,
                        "pain_tags": tags,
                        "engagement_score": round(points + comments * 1.5, 2),
                    }
                )
    return signals


def scan_reddit_public(limit_per_query: int = 4) -> list[dict[str, Any]]:
    queries = [
        ("blender", "render farm expensive OR slow"),
        ("videoediting", "transcode OR export slow OR cloud cost"),
        ("ffmpeg", "cloud OR distributed OR aws mediaconvert"),
        ("pcgaming", "earn money idle GPU OR salad"),
        ("archviz", "render farm cost OR 8k"),
    ]
    signals: list[dict[str, Any]] = []
    for sub, q in queries:
        qs = urllib.parse.urlencode({"q": q, "restrict_sr": "1", "sort": "top", "t": "year", "limit": limit_per_query})
        data = _http_get_json(f"https://www.reddit.com/r/{sub}/search.json?{qs}")
        if not data:
            continue
        for child in data.get("data", {}).get("children", []):
            post = child.get("data", {})
            pid = post.get("id", "")
            title = (post.get("title") or "").strip()
            body = re.sub(r"\s+", " ", (post.get("selftext") or "").strip())[:280]
            if not pid or not title:
                continue
            score = float(post.get("score") or 0)
            comments = float(post.get("num_comments") or 0)
            side, tags, comp = classify_signal(f"{title} {body}")
            signals.append(
                {
                    "source": f"reddit:r/{sub}",
                    "external_id": f"reddit:{pid}",
                    "title": title,
                    "excerpt": body or f"r/{sub} post ({int(score)} upvotes, {int(comments)} comments)",
                    "url": f"https://www.reddit.com{post.get('permalink', '')}",
                    "market_side": side,
                    "competitor_mentioned": comp,
                    "pain_tags": tags,
                    "engagement_score": round(score + comments * 2.0, 2),
                }
            )
    return signals


def scan_github_ecosystem(limit_per_query: int = 3) -> list[dict[str, Any]]:
    queries = ["blender render farm", "distributed video transcoding", "webgpu compute"]
    signals: list[dict[str, Any]] = []
    for q in queries:
        qs = urllib.parse.urlencode({"q": q, "sort": "stars", "order": "desc", "per_page": limit_per_query})
        data = _http_get_json(f"https://api.github.com/search/repositories?{qs}")
        if not data:
            continue
        for repo in data.get("items", []):
            rid = str(repo.get("id", ""))
            name = repo.get("full_name", "")
            desc = (repo.get("description") or "").strip()[:240]
            stars = float(repo.get("stargazers_count") or 0)
            side, tags, comp = classify_signal(f"{name} {desc} {q}")
            signals.append(
                {
                    "source": "github",
                    "external_id": f"gh:{rid}",
                    "title": f"{name} ({int(stars)} stars)",
                    "excerpt": desc or f"Open-source repo matching '{q}'",
                    "url": repo.get("html_url", ""),
                    "market_side": side,
                    "competitor_mentioned": comp,
                    "pain_tags": tags,
                    "engagement_score": round(stars * 0.1, 2),
                }
            )
    return signals


def run_intel_cycle() -> dict[str, Any]:
    init_db()
    all_signals = scan_hacker_news() + scan_reddit_public() + scan_github_ecosystem()
    now = utc_now()
    conn = get_conn()
    inserted = 0
    try:
        for s in all_signals:
            cur = conn.execute(
                """
                INSERT OR IGNORE INTO intel_signals
                (source, external_id, title, excerpt, url, market_side, competitor_mentioned, pain_tags, engagement_score, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    s["source"],
                    s["external_id"],
                    s["title"],
                    s["excerpt"],
                    s["url"],
                    s["market_side"],
                    s["competitor_mentioned"],
                    json.dumps(s["pain_tags"]),
                    s["engagement_score"],
                    now,
                ),
            )
            if cur.rowcount > 0:
                inserted += 1
        conn.commit()
        rows = conn.execute(
            "SELECT market_side, COUNT(*) AS cnt FROM intel_signals GROUP BY market_side"
        ).fetchall()
        by_side = {r["market_side"]: r["cnt"] for r in rows}
        top_signals = [
            dict(r)
            for r in conn.execute(
                "SELECT source, title, market_side, pain_tags, engagement_score, url FROM intel_signals ORDER BY engagement_score DESC LIMIT 8"
            ).fetchall()
        ]
    finally:
        conn.close()

    return {
        "fetched": len(all_signals),
        "newly_stored": inserted,
        "by_side": by_side,
        "top_signals": top_signals,
    }
