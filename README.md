# MARKT — Autonomous Zero-Cost SaaS Growth Engine (`fabrikt.co`)

Zero-cost (`$0`), fully autonomous, TOS-compliant marketing and growth engine built specifically for **fabrikt studio (`fabrikt.co`)** — the two-sided distributed compute marketplace (*lend idle PC/cafe GPUs to earn* + *run 8K Blender renders, video transcoding, frame extraction & SHA-256 verification via one API*).

## Architecture
- **Intel (`engine/intel/scanner.py`):** Pulls live Voice-of-Customer (VoC) & competitor signals from Hacker News Algolia, Reddit public JSON, and GitHub Search into `data/markt.db`.
- **Strategy (`engine/strategy/bandit.py`):** Thompson Sampling Multi-Armed Bandit (`70%` Exploit / `30%` Explore). Auto-promotes high-intent winners and retires low-performing angles after 2 consecutive misses.
- **Studio (`engine/studio/`):**
  - `linter.py`: Deterministic Anti-Slop Linter (150+ EN/TR AI cliches banned, burstiness/cadence check, concrete proof density check, 90-day 64-bit SimHash cross-platform deduplication).
  - `generator.py`: Platform-native, two-sided EN+TR campaign generator targeting Cold/Viral, PMF/Problem-Aware, and Core Trust layers.
  - `visual_factory.py`: `$0` Design DNA renderer (HTML/CSS → 2x retina PNG via headless Chrome/Edge).
  - `video_studio.py`: `$0` HyperFrames editable 9:16 project + FFmpeg viral vertical short (`9:16`) & demo remix (`16:9`).
- **Distribution (`engine/distribution/`):**
  - `anti_ban.py`: Warm-up state machine (`COLD → WARMING → ACTIVE → COOLDOWN`), Gaussian active-hour jitter, external link ratio limiter, subreddit rule gate, and 429/403 Circuit Breaker.
  - `adapters.py`: Official API adapters (Bluesky ATProto, Dev.to Forem, X v2, LinkedIn v2). Never uses fake accounts, spam engagement bots, or CAPTCHA bypass.
- **Owned Growth Channel (`engine/growth_tools/site_builder.py`):** Builds `dist_growth_site/` (interactive Compute Savings & Cafe GPU Earnings Calculator + Programmatic SEO comparison pages) deployable free on Cloudflare Pages / GitHub Pages.
- **UTM Telemetry (`workflows/cloudflare_utm_worker.js`):** `$0` Cloudflare Worker + D1 short-link click & signup tracker.

## Quick Commands
```bash
# Run full autonomous cycle (safe dry-run queue)
python cli.py run

# Run live cycle (publishes to channels with API keys in environment)
python cli.py run --live

# Feed real conversion telemetry to mutate strategy automatically
python cli.py feedback --arm x_cold_eviction_en --impressions 4200 --saves 190 --clicks 210 --signups 28

# Check database, channel health, and queued/published items
python cli.py status
```
