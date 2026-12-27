from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from ..db import get_conn, utc_now
from .anti_ban import preflight_check, record_channel_publish, trigger_circuit_breaker


def _post_json(url: str, payload: dict[str, Any], headers: dict[str, str]) -> tuple[int, dict[str, Any]]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        return e.code, {"error": err_body[:300]}
    except Exception as e:
        return 0, {"error": str(e)}


def _publish_bluesky(text: str) -> tuple[bool, str, int]:
    handle = os.getenv("BSKY_HANDLE", "")
    app_pw = os.getenv("BSKY_APP_PASSWORD", "")
    if not handle or not app_pw:
        return False, "MISSING_ENV:BSKY_HANDLE,BSKY_APP_PASSWORD", 0
    st, sess = _post_json(
        "https://bsky.social/xrpc/com.atproto.server.createSession",
        {"identifier": handle, "password": app_pw},
        {"Content-Type": "application/json"},
    )
    if st != 200 or "accessJwt" not in sess:
        return False, f"AUTH_FAIL:{sess}", st
    st2, rec = _post_json(
        "https://bsky.social/xrpc/com.atproto.repo.createRecord",
        {
            "repo": sess["did"],
            "collection": "app.bsky.feed.post",
            "record": {"$type": "app.bsky.feed.post", "text": text[:300], "createdAt": utc_now().replace("+00:00", "Z")},
        },
        {"Content-Type": "application/json", "Authorization": f"Bearer {sess['accessJwt']}"},
    )
    if st2 == 200 and "uri" in rec:
        return True, rec["uri"], st2
    return False, f"POST_FAIL:{rec}", st2


def _publish_devto(title: str, body: str) -> tuple[bool, str, int]:
    api_key = os.getenv("DEVTO_API_KEY", "")
    if not api_key:
        return False, "MISSING_ENV:DEVTO_API_KEY", 0
    st, res = _post_json(
        "https://dev.to/api/articles",
        {
            "article": {
                "title": title,
                "published": True,
                "body_markdown": body,
                "tags": ["blender", "webgpu", "distributed", "api"],
            }
        },
        {"Content-Type": "application/json", "api-key": api_key, "User-Agent": "MARKT-Engine/1.0"},
    )
    if st in (200, 201) and "url" in res:
        return True, str(res["url"]), st
    return False, f"POST_FAIL:{res}", st


def _publish_x(text: str) -> tuple[bool, str, int]:
    token = os.getenv("X_OAUTH2_USER_TOKEN", "")
    if not token:
        return False, "MISSING_ENV:X_OAUTH2_USER_TOKEN", 0
    # Split long copy into thread-safe first tweet (official v2 API)
    first_chunk = text[:278]
    st, res = _post_json(
        "https://api.twitter.com/2/tweets",
        {"text": first_chunk},
        {"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
    )
    if st in (200, 201) and "data" in res:
        return True, str(res["data"].get("id", "")), st
    return False, f"POST_FAIL:{res}", st


def _publish_linkedin(text: str) -> tuple[bool, str, int]:
    token = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
    author = os.getenv("LINKEDIN_AUTHOR_URN", "")
    if not token or not author:
        return False, "MISSING_ENV:LINKEDIN_ACCESS_TOKEN,LINKEDIN_AUTHOR_URN", 0
    st, res = _post_json(
        "https://api.linkedin.com/v2/ugcPosts",
        {
            "author": author,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": text[:2950]},
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
        },
        {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
            "X-Restli-Protocol-Version": "2.0.0",
        },
    )
    if st in (200, 201):
        return True, str(res.get("id", "linkedin_ok")), st
    return False, f"POST_FAIL:{res}", st


def dispatch_queue(live: bool = False) -> list[dict[str, Any]]:
    """Run Anti-Ban preflight on PASSED content items and either schedule/dry-run or publish via official APIs."""
    conn = get_conn()
    try:
        items = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM content_items WHERE status = 'PASSED' ORDER BY id ASC"
            ).fetchall()
        ]
    finally:
        conn.close()

    results: list[dict[str, Any]] = []
    for row in items:
        ch = row["channel"]
        subreddit = "blender" if ch == "reddit" else ""
        gate = preflight_check(ch, row["body"], subreddit=subreddit)
        if not gate.allowed:
            results.append(
                {"id": row["id"], "channel": ch, "status": "GATED", "reason": gate.reason}
            )
            continue

        if not live:
            c2 = get_conn()
            try:
                c2.execute(
                    "UPDATE content_items SET status = 'QUEUED', scheduled_for = ?, body = ? WHERE id = ?",
                    (gate.scheduled_for_utc, gate.sanitized_body, row["id"]),
                )
                c2.commit()
            finally:
                c2.close()
            results.append(
                {
                    "id": row["id"],
                    "channel": ch,
                    "status": "QUEUED_DRY_RUN",
                    "scheduled_for_utc": gate.scheduled_for_utc,
                    "gate": gate.reason,
                }
            )
            continue

        # Live official API dispatch
        ok, ext_id, code = False, "NO_ADAPTER", 0
        if ch == "bluesky":
            ok, ext_id, code = _publish_bluesky(gate.sanitized_body)
        elif ch == "devto":
            ok, ext_id, code = _publish_devto(row["title"], gate.sanitized_body)
        elif ch == "x":
            ok, ext_id, code = _publish_x(gate.sanitized_body)
        elif ch == "linkedin":
            ok, ext_id, code = _publish_linkedin(gate.sanitized_body)
        else:
            ok, ext_id, code = False, f"AWAITING_OAUTH_CREDENTIALS:{ch}", 0

        if code in (429, 403):
            until = trigger_circuit_breaker(ch, f"HTTP_{code}:{ext_id}")
            results.append({"id": row["id"], "channel": ch, "status": "CIRCUIT_BREAKER", "cooldown_until": until})
            continue

        c2 = get_conn()
        try:
            if ok:
                had_link = bool(re.search(r"https?://\S+", gate.sanitized_body))
                c2.execute(
                    """
                    UPDATE content_items
                    SET status = 'PUBLISHED', published_at = ?, external_post_id = ?, body = ?
                    WHERE id = ?
                    """,
                    (utc_now(), ext_id, gate.sanitized_body, row["id"]),
                )
                c2.commit()
                c2.close()
                record_channel_publish(ch, had_link=had_link)
                results.append({"id": row["id"], "channel": ch, "status": "PUBLISHED", "external_id": ext_id})
            else:
                c2.execute(
                    "UPDATE content_items SET status = 'QUEUED', scheduled_for = ? WHERE id = ?",
                    (gate.scheduled_for_utc, row["id"]),
                )
                c2.commit()
                c2.close()
                results.append(
                    {
                        "id": row["id"],
                        "channel": ch,
                        "status": "READY_NEEDS_API_ENV",
                        "detail": ext_id,
                        "scheduled_for_utc": gate.scheduled_for_utc,
                    }
                )
        except Exception:
            c2.close()
            raise
    return results
