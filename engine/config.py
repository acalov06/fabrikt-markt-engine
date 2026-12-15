from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT_DIR / "config"
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"
GENERATED_DIR = ASSETS_DIR / "generated"
SEED_DIR = ASSETS_DIR / "seed"
SITE_OUT_DIR = ROOT_DIR / "dist_growth_site"


def load_dotenv(path: Path | None = None) -> None:
    """Zero-dependency .env loader (does not overwrite existing OS env vars)."""
    env_file = path or (ROOT_DIR / ".env")
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and v and k not in os.environ:
            os.environ[k] = v


load_dotenv()


def load_json(name: str) -> dict[str, Any]:
    path = CONFIG_DIR / name
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def get_product_profile() -> dict[str, Any]:
    return load_json("product_profile.json")


def get_design_dna() -> dict[str, Any]:
    return load_json("design_dna.json")


def get_brand_voice() -> dict[str, Any]:
    return load_json("brand_voice.json")


def get_competitors() -> dict[str, Any]:
    return load_json("competitors.json")


def get_channels_config() -> dict[str, Any]:
    return load_json("channels.json")
