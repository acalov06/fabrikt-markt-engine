from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import DATA_DIR

DB_PATH = DATA_DIR / "markt.db"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_conn(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=15000;")
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS intel_signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    external_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    excerpt TEXT NOT NULL,
    url TEXT NOT NULL,
    market_side TEXT NOT NULL,
    competitor_mentioned TEXT DEFAULT '',
    pain_tags TEXT DEFAULT '[]',
    engagement_score REAL DEFAULT 0.0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS experiments (
    arm_id TEXT PRIMARY KEY,
    channel TEXT NOT NULL,
    angle TEXT NOT NULL,
    format TEXT NOT NULL,
    audience_layer TEXT NOT NULL,
    lang TEXT NOT NULL,
    is_wildcard INTEGER DEFAULT 0,
    alpha REAL DEFAULT 2.0,
    beta REAL DEFAULT 2.0,
    trials INTEGER DEFAULT 0,
    total_impressions INTEGER DEFAULT 0,
    total_saves_shares INTEGER DEFAULT 0,
    total_clicks INTEGER DEFAULT 0,
    total_signups INTEGER DEFAULT 0,
    last_score REAL DEFAULT 0.0,
    low_streak INTEGER DEFAULT 0,
    win_streak INTEGER DEFAULT 0,
    status TEXT DEFAULT 'ACTIVE',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS content_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    arm_id TEXT NOT NULL,
    channel TEXT NOT NULL,
    lang TEXT NOT NULL,
    persona TEXT NOT NULL,
    audience_layer TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    media_path TEXT DEFAULT '',
    utm_slug TEXT UNIQUE NOT NULL,
    utm_url TEXT NOT NULL,
    simhash TEXT NOT NULL,
    linter_score REAL NOT NULL,
    linter_notes TEXT DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'PASSED',
    scheduled_for TEXT DEFAULT '',
    published_at TEXT DEFAULT '',
    external_post_id TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS channel_health (
    channel TEXT PRIMARY KEY,
    state TEXT NOT NULL DEFAULT 'COLD',
    posts_today INTEGER NOT NULL DEFAULT 0,
    links_today INTEGER NOT NULL DEFAULT 0,
    days_active INTEGER NOT NULL DEFAULT 0,
    baseline_reach REAL NOT NULL DEFAULT 100.0,
    consecutive_low_reach INTEGER NOT NULL DEFAULT 0,
    cooldown_until TEXT DEFAULT '',
    last_error TEXT DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS utm_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    utm_slug TEXT NOT NULL,
    arm_id TEXT NOT NULL,
    channel TEXT NOT NULL,
    event_type TEXT NOT NULL,
    meta TEXT DEFAULT '{}',
    created_at TEXT NOT NULL
);
"""


def init_db(db_path: Path = DB_PATH) -> Path:
    conn = get_conn(db_path)
    try:
        conn.executescript(SCHEMA_SQL)
        # Seed channel_health rows from config
        from .config import get_channels_config

        cfg = get_channels_config()
        now = utc_now()
        for ch_name in cfg.get("channels", {}):
            conn.execute(
                """
                INSERT OR IGNORE INTO channel_health (channel, state, updated_at)
                VALUES (?, ?, ?)
                """,
                (ch_name, "ACTIVE" if ch_name == "seo_microtools" else "COLD", now),
            )
        conn.commit()
    finally:
        conn.close()
    return db_path


def fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    conn = get_conn()
    try:
        cur = conn.execute(query, params)
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()
