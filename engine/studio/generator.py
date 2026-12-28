from __future__ import annotations

import hashlib
from typing import Any

from ..config import get_competitors
from ..db import get_conn, init_db, utc_now
from .linter import lint_content

# Viral, native-format, two-sided campaign blueprints grounded 100% in fabrikt.co facts.
# Each blueprint produces platform-native syntax (never copy-pasted across channels).
VIRAL_BLUEPRINTS: list[dict[str, Any]] = [
    {
        "arm_id": "x_cold_eviction_en",
        "channel": "x",
        "angle": "3.70ms_cafe_eviction_hook",
        "format": "short_thread_with_card",
        "audience_layer": "cold_unaware",
        "lang": "en",
        "persona": "systems_engineer",
        "is_wildcard": 0,
        "visual_template": "eviction_benchmark",
        "title": "3.70 ms kill-switch turning empty gaming cafes into 8K render farms",
        "body": (
            "Gaming cafes sit on thousands of RTX GPUs that stay locked 14+ hours a day.\n\n"
            "Most owners refuse distributed compute for one reason: if a player sits down and the background job stutters Valorant or trips anti-cheat, they lose the customer.\n\n"
            "We solved it with Windows JobObject eviction.\n"
            "Desk unlocks -> Blender terminates in 3.70 ms p99. Zero kernel hooks. Public anti-cheat audit.\n\n"
            "Result: cafes keep 70% of render revenue by invoice. Creators render an 8K Blender frame (256 samples, 16 tiles over 10GbE LAN) for $0.213.\n\n"
            "Idle computers, one API: {utm_url}"
        ),
    },
    {
        "arm_id": "x_tr_two_sided_viral",
        "channel": "x",
        "angle": "idle_rtx_tr_economics",
        "format": "punchy_thread_with_card",
        "audience_layer": "cold_unaware",
        "lang": "tr",
        "persona": "founder_operator",
        "is_wildcard": 0,
        "visual_template": "two_sided_economics",
        "title": "Boş yatan RTX kartlar + $0.213 8K render ekonomisi",
        "body": (
            "İki tarafı da bozuk bir piyasa:\n\n"
            "Bir uçta 3D sanatçılar ve geliştiriciler tek bir 8K Blender karesi ya da video transcode için buluta servet ödüyor.\n"
            "Diğer uçta evlerdeki ve internet kafelerdeki RTX bilgisayarlar günün yarısından fazlasında boş yatıyor.\n\n"
            "fabrikt.co ikisini tek API'da birleştiriyor:\n"
            "- İş 16 parçaya (tile) ya da 10 sn'lik dilimlere bölünür, paralel işlenir, SHA-256 ile doğrulanır.\n"
            "- 8K Blender karesi $0.213. 10 dk video transcode $0.24.\n"
            "- Kafe PC'leri oyuncu oturunca 3.70 ms p99'da işi bırakır, gelirin %70'ini faturayla alır. Ev kullanıcıları tarayıcı sekmesiyle Burst Credit veya Stripe Connect nakit kazanır.\n\n"
            "Kripto token yok. Sürpriz fatura yok. {utm_url}"
        ),
    },
    {
        "arm_id": "reddit_pmf_blender_en",
        "channel": "reddit",
        "angle": "single_venue_10gbe_lan_architecture",
        "format": "zero_link_technical_breakdown",
        "audience_layer": "pmf_problem_aware",
        "lang": "en",
        "persona": "systems_engineer",
        "is_wildcard": 0,
        "visual_template": "tile_split_explainer",
        "title": "How we got an 8K 256-sample Cycles frame down to $0.213 without cloud GPU markup (16-tile Single-Venue LAN Burst)",
        "body": (
            "Biggest hidden bottleneck on distributed Blender rendering is not GPU speed. It is uploading a 2 GB .blend with packed textures to 16 different residential machines over slow home connections.\n\n"
            "What actually worked when we engineered fabrikt studio:\n"
            "1. Co-locate all 16 tiles of a single frame inside one gaming cafe on a 10GbE LAN. The packed scene downloads once to the venue and fans out locally.\n"
            "2. Pre-flight sanitize with headless Blender 5.0 (strips untrusted Python scripts, keeps pure-math drivers, probes VRAM before dispatch).\n"
            "3. Lock budget with `max_price` in MICROUSD. If the pre-flight estimate is above your ceiling, the job rejects with $0 charged.\n"
            "4. Hedge stragglers automatically: if a tile exceeds 1.4x expected time, a backup copy starts and first verified OpenEXR tile wins.\n"
            "5. If the evening gaming peak fills the cafe, overflow tiles spill to cloud nodes while your price stays fixed at $0.213/frame.\n\n"
            "Also works in reverse: anyone can lend idle browser compute (WebCodecs/WebGPU) to earn Burst Credits and pay for 8K renders without spending cash.\n\n"
            "Happy to share our p99 Windows JobObject eviction benchmark (3.70 ms) or SHA-256 receipt format in comments if useful."
        ),
    },
    {
        "arm_id": "linkedin_cafe_b2b_tr",
        "channel": "linkedin",
        "angle": "cafe_revenue_70_percent_tr",
        "format": "operator_case_memo",
        "audience_layer": "core_trust_buyers",
        "lang": "tr",
        "persona": "field_researcher",
        "is_wildcard": 0,
        "visual_template": "cafe_roi_calculator",
        "title": "60 RTX bilgisayarı olan bir oyun merkezinin boş saat ekonomisi",
        "body": (
            "Geçen hafta 60 RTX kasalı bir espor/internet kafe işletmecisiyle elektrik ve doluluk matematiğini çıkardık.\n\n"
            "Sabah 09:00 ile 15:00 arası ve gece 02:00 sonrası koltukların %65'i kilitli bekliyor. Kira, bakım ve donanım amortismanı ise 24 saat işliyor.\n\n"
            "İşletmecilerin GPU paylaşımına mesafeli durmasının 3 haklı sebebi vardı:\n"
            "1) Anti-cheat ban riski (Vanguard, FACEIT, EAC).\n"
            "2) Oyuncu oturduğunda FPS düşüşü.\n"
            "3) Kripto cüzdan ve fatura belirsizliği.\n\n"
            "Fabrikt Cafe Client tam bu 3 engeli teknik kanıtla kaldırıyor:\n"
            "- Sıfır kernel/anti-cheat hook (açık denetim raporu yayında).\n"
            "- Ekran kilidi açıldığı an Windows JobObject eviction ile Blender 3.70-4.68 ms p99 içinde tamamen kapanır.\n"
            "- Render gelirinin %70'i kripto olmadan doğrudan fatura ile işletmeye ödenir.\n"
            "- Güç tavanı ve elektrik tarifesi sınırını işletme belirler.\n\n"
            "Donanımınız sadece oyuncu varken değil, kilitliyken de gerçek stüdyoların 8K render işini işleyerek gelir üretebilir.\n"
            "Teknik kanıtlar ve kurulum: {utm_url}"
        ),
    },
    {
        "arm_id": "bluesky_dev_api_en",
        "channel": "bluesky",
        "angle": "ten_min_video_24_cents",
        "format": "developer_receipt_drop",
        "audience_layer": "pmf_problem_aware",
        "lang": "en",
        "persona": "systems_engineer",
        "is_wildcard": 0,
        "visual_template": "api_price_compare",
        "title": "10-minute video transcode in browser tabs for $0.24",
        "body": (
            "Sent a 10-minute video to POST /v1/jobs on fabrikt.co.\n"
            "Split at keyframes -> 60 chunks (10s each) -> processed in parallel on idle WebCodecs/WebGPU browser tabs -> checked via 64-bit frame fingerprint -> merged into one MP4.\n\n"
            "Total cost: $0.24 (MICROUSD max_price lock + SHA-256 receipt). {utm_url}"
        ),
    },
    {
        "arm_id": "devto_trust_architecture_en",
        "channel": "devto",
        "angle": "anti_cheat_and_sha256_verification",
        "format": "engineering_deep_dive",
        "audience_layer": "core_trust_buyers",
        "lang": "en",
        "persona": "systems_engineer",
        "is_wildcard": 0,
        "visual_template": "verification_receipt",
        "title": "How to verify distributed compute from untrusted idle PCs without blockchain overhead",
        "body": (
            "Everyone who builds a distributed compute network hits the same wall: why would a developer trust a 10-second video chunk or OpenEXR tile computed on a stranger's laptop?\n\n"
            "Most Web3 networks answer with staking tokens and slow consensus. Studios and backend engineers do not want to buy volatile coins just to transcode an MP4 or render an 8K Blender frame.\n\n"
            "At fabrikt.co, we built verification directly into deterministic pipelines:\n\n"
            "### 1. Exact vs Perceptual Verification\n"
            "- **File verification ($0.021/GB):** 4 MiB slices checked by exact SHA-256 digest.\n"
            "- **Video transcode ($0.004/10s) & frame extraction ($0.001/10s):** 64-bit frame fingerprint, allowing at most 6 bits of codec variance.\n"
            "- **Blender 8K render ($0.213/frame):** Headless Blender 5.0 strips Python scripts before dispatch, probes VRAM, and runs noise measurement across 16 tiles.\n\n"
            "### 2. Cross-Subnet Secret Re-Verification\n"
            "Random chunks are re-executed silently on a different subnet. If a node fakes output, the mismatch fails verification, the chunk is re-dispatched, and the bad node earns $0.\n\n"
            "### 3. Offline Ed25519 + SHA-256 Receipts & Hedging\n"
            "If any chunk runs >1.4x its expected duration, a speculative backup copy starts automatically. Every finished job ships a chained SHA-256 receipt you can verify offline.\n\n"
            "Try the CLI (`fabrikt render scene.blend --res 7680x4320 --max-price 0.25`) with $100 Welcome Credit or open a browser tab at /node to earn Burst Credits: {utm_url}"
        ),
    },
    {
        "arm_id": "shorts_wildcard_challenge_en",
        "channel": "youtube_shorts",
        "angle": "wildcard_your_pc_sleeping_vs_earning",
        "format": "hyperframes_vertical_9x16",
        "audience_layer": "cold_unaware",
        "lang": "en",
        "persona": "founder_operator",
        "is_wildcard": 1,
        "visual_template": "hyperframes_viral_short",
        "title": "Your RTX GPU sleeps 16h/day while 3D artists pay $5/frame",
        "body": (
            "Your $1,000 PC sits idle 16 hours a day burning standby watts.\n"
            "Meanwhile an indie artist is waiting 4 hours to render one 8K Blender frame.\n\n"
            "fabrikt.co connects both sides with one API: split into 16 verified tiles, $0.213 per 8K frame, 3.70 ms instant pause the second you touch your desk.\n"
            "Zero crypto. Earn Burst Credits or Stripe payouts, or burn $100 Welcome Credit on your next render: {utm_url}"
        ),
    },
    {
        "arm_id": "x_wildcard_agent_mcp_en",
        "channel": "x",
        "angle": "wildcard_claude_mcp_distributed_compute",
        "format": "experimental_cli_demo",
        "audience_layer": "cold_unaware",
        "lang": "en",
        "persona": "systems_engineer",
        "is_wildcard": 1,
        "visual_template": "api_price_compare",
        "title": "Give your AI coding agent a distributed render & video cluster in one command",
        "body": (
            "AI agents write code fast, then choke the second they need to transcode 40 videos or render 8K Blender scenes locally.\n\n"
            "One command via fabrikt CLI or Claude Code MCP v2.0:\n"
            "`fabrikt render scene.blend --res 7680x4320 --max-price 0.25`\n\n"
            "Idempotency-Key prevents retry double-billing. max_price hard-caps spend. Every chunk returns a signed SHA-256 receipt.\n"
            "Start with $100 Welcome Credit: {utm_url}"
        ),
    },
]


def _make_utm(arm_id: str, channel: str, idx: int) -> tuple[str, str]:
    slug_raw = f"{arm_id}:{channel}:{idx}"
    slug = hashlib.sha1(slug_raw.encode("utf-8")).hexdigest()[:8]
    url = (
        f"https://fabrikt.co/?utm_source={channel}&utm_medium=markt_auto"
        f"&utm_campaign={arm_id}&utm_content={slug}"
    )
    return slug, url


def _enrich_with_live_voc(body: str, audience_layer: str) -> str:
    """Optionally attach a concrete live market stat from SQLite intel_signals."""
    try:
        conn = get_conn()
        row = conn.execute(
            "SELECT COUNT(*) AS cnt FROM intel_signals"
        ).fetchone()
        conn.close()
        if row and row["cnt"] > 0 and "{voc_count}" in body:
            return body.replace("{voc_count}", str(row["cnt"]))
    except Exception:
        pass
    return body


def generate_campaign_batch(selected_arm_ids: list[str] | None = None) -> list[dict[str, Any]]:
    init_db()
    now = utc_now()
    conn = get_conn()
    created: list[dict[str, Any]] = []
    try:
        blueprints = (
            [b for b in VIRAL_BLUEPRINTS if b["arm_id"] in selected_arm_ids]
            if selected_arm_ids
            else VIRAL_BLUEPRINTS
        )
        for idx, bp in enumerate(blueprints):
            # Ensure experiment arm exists in Bandit table
            conn.execute(
                """
                INSERT OR IGNORE INTO experiments
                (arm_id, channel, angle, format, audience_layer, lang, is_wildcard, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    bp["arm_id"],
                    bp["channel"],
                    bp["angle"],
                    bp["format"],
                    bp["audience_layer"],
                    bp["lang"],
                    bp["is_wildcard"],
                    now,
                ),
            )
            slug, utm_url = _make_utm(bp["arm_id"], bp["channel"], idx)
            body = _enrich_with_live_voc(bp["body"], bp["audience_layer"]).replace("{utm_url}", utm_url)

            # Check if this exact slug already exists
            exists = conn.execute(
                "SELECT id FROM content_items WHERE utm_slug = ?", (slug,)
            ).fetchone()
            if exists:
                continue

            lint = lint_content(body, persona=bp["persona"], check_db_dedup=True)
            status = "PASSED" if lint.passed else "BLOCKED"
            cur = conn.execute(
                """
                INSERT INTO content_items
                (arm_id, channel, lang, persona, audience_layer, title, body, media_path,
                 utm_slug, utm_url, simhash, linter_score, linter_notes, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    bp["arm_id"],
                    bp["channel"],
                    bp["lang"],
                    bp["persona"],
                    bp["audience_layer"],
                    bp["title"],
                    body,
                    "",
                    slug,
                    utm_url,
                    lint.simhash_hex,
                    lint.score,
                    str(lint.notes),
                    status,
                    now,
                ),
            )
            created.append(
                {
                    "id": cur.lastrowid,
                    "arm_id": bp["arm_id"],
                    "channel": bp["channel"],
                    "lang": bp["lang"],
                    "audience_layer": bp["audience_layer"],
                    "visual_template": bp["visual_template"],
                    "title": bp["title"],
                    "utm_slug": slug,
                    "linter_score": lint.score,
                    "linter_passed": lint.passed,
                    "linter_notes": lint.notes,
                    "status": status,
                }
            )
        conn.commit()
    finally:
        conn.close()
    return created


def generate_fresh_cycle(max_items: int = 3, render_visuals: bool = True) -> list[dict[str, Any]]:
    """Continuously mint fresh, SimHash-unique, signal-grounded posts + dynamic visuals on every cron run."""
    init_db()
    now = utc_now()
    conn = get_conn()
    created: list[dict[str, Any]] = []
    try:
        signals = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM intel_signals ORDER BY engagement_score DESC LIMIT 25"
            ).fetchall()
        ]
        existing_count = conn.execute("SELECT COUNT(*) AS cnt FROM content_items").fetchone()["cnt"]

        # Structurally distinct rotating angles so every 6-hour cycle passes 90-day SimHash dedup (<0.68)
        angle_pool: list[dict[str, Any]] = [
            {
                "channel": "x", "lang": "en", "persona": "systems_engineer", "layer": "pmf_problem_aware",
                "angle": "hedging_straggler_14x", "accent": "#84cbd8",
                "build": lambda sig, n, u: (
                    f"Why distributed jobs stall at 99% — and how 1.4x hedging fixes it",
                    f"Watched '{sig}' hit the feed again.\n\n"
                    f"Single slow machine ruins parallel compute. On fabrikt.co, any chunk exceeding 1.4x median runtime automatically spawns a duplicate worker on another node. First verified output merges; the slow copy cancels.\n\n"
                    f"Result: predictable ETAs on $0.213 8K Blender frames and $0.004/10s video chunks without paying AWS spot markup. {u}",
                    ("SPECULATIVE HEDGING · 1.4x RULE", "Never wait on a slow node at 99%.", "1.4x",
                     "Any late chunk spawns a backup copy automatically; first SHA-256 verified result wins.",
                     ["16-tile Single-Venue 10GbE LAN Burst for 8K Blender", "Cloud overflow kicks in at evening peak with zero price change", "Idempotency-Key + hard max_price ceiling", "$100 Welcome Credit live at fabrikt.co"]),
                ),
            },
            {
                "channel": "bluesky", "lang": "en", "persona": "systems_engineer", "layer": "cold_unaware",
                "angle": "frame_extraction_penny_math", "accent": "#84cbd8",
                "build": lambda sig, n, u: (
                    f"Extracting timestamped WebP frames from a {20 + (n * 5) % 80}-min video for ${round(((20 + (n * 5) % 80) * 6) * 0.001, 2)}",
                    f"Need training frames or scene thumbnails without spinning up FFmpeg workers?\n\n"
                    f"fabrikt.co splits a {20 + (n * 5) % 80}-min video into 10s chunks across idle WebCodecs browser tabs at $0.001 per 10s (total ${round(((20 + (n * 5) % 80) * 6) * 0.001, 2)}). Returns timestamped WebP frames in one ZIP, verified by 64-bit frame fingerprint.\n\n"
                    f"Those idle browser tabs earn Burst Credits or Stripe Connect cash — zero crypto. {u}",
                    ("FRAME EXTRACTION · $0.001 / 10s", f"{20 + (n * 5) % 80} min video -> WebP ZIP.", f"${round(((20 + (n * 5) % 80) * 6) * 0.001, 2)}",
                     "Parallelized across idle WebCodecs/WebGPU browser tabs with 64-bit frame fingerprint checks.",
                     ["Zero FFmpeg server fleet or Lambda timeout headaches", "Delivered as timestamped WebP frames in one ZIP", "Browser node lenders earn Burst Credits or Stripe USD", "Works via REST API or zero-deps fabrikt CLI"]),
                ),
            },
            {
                "channel": "linkedin", "lang": "tr", "persona": "founder_operator", "layer": "core_trust_buyers",
                "angle": "tr_blender_studio_max_price", "accent": "#f0b54f",
                "build": lambda sig, n, u: (
                    f"Mimari görselleştirme ve 3D stüdyolarında sürpriz render faturasını bitiren tek satır",
                    f"3D ve ArchViz ekiplerinin render farm'larda en çok yandığı nokta GPU hızı değil, iş bittikten sonra gelen sürpriz node-saat faturası.\n\n"
                    f"fabrikt.co API ve Blender 3.6–5.0 eklentisinde her iş başlamadan önce `max_price` tavanı (MICROUSD) kilitlenir. Ön tarama (headless Blender 5.0 pre-flight) maliyeti tavanı aşarsa iş hiç başlamaz ve $0 kesilir.\n\n"
                    f"- 8K 256 sample Blender karesi: $0.213 (16 tile, 10GbE LAN Burst)\n"
                    f"- Çevrimdışı doğrulanabilir SHA-256 + Ed25519 makbuz\n"
                    f"- Nakit ödemeden önce ofisteki boş PC'lerle /node üzerinden Burst Credit biriktirme imkânı\n"
                    f"Yeni hesaplara $100 Hoş Geldin Kredisi: {u}",
                    ("BLENDER 3.6–5.0 · MAX_PRICE KİLİDİ", "Bütçeyi aşan render işi asla başlamaz.", "$0.213",
                     "8K 256-sample kare · 16 paralel tile · çevrimdışı SHA-256 + Ed25519 makbuz.",
                     ["Headless Blender 5.0 ile ön VRAM ve güvenlik taraması", "Sürpriz fatura yok: max_price aşılırsa $0 kesinti", "Ofisteki boş PC'lerle tarayıcıdan Burst Credit kazanma", "Yeni stüdyolar için $100 Hoş Geldin Kredisi"]),
                ),
            },
            {
                "channel": "x", "lang": "tr", "persona": "founder_operator", "layer": "cold_unaware",
                "angle": "tr_browser_tab_earn_nocrypto", "accent": "#f0b54f",
                "build": lambda sig, n, u: (
                    f"Kurulum yapmadan, kripto cüzdanı açmadan boş PC ile compute geliri",
                    f"Bilgisayarın gece ya da arka planda boş dururken hiçbir .exe kurmadan sadece bir tarayıcı sekmesi açarak (WebGPU/WebCodecs) video dilimi ve dosya doğrulama parçaları işleyebilir.\n\n"
                    f"- Light / Balanced / Full yük seçimi + otomatik ısınma molası\n"
                    f"- Doğrulanan her chunk için Burst Credit (8K Blender render'da harca) ya da Stripe Connect nakit çekim\n"
                    f"- Kripto coin yok, belirsiz token yok, sadece gerçek USD compute talebi\n\n"
                    f"Diğer uçta geliştiriciler 10 dk videoyu $0.24'e transcode ediyor: {u}",
                    ("KURULUMSUZ NODE · WEBGPU TAB", "Tek tarayıcı sekmesiyle boş gücü nakde çevir.", "0 Kurulum",
                     "WebCodecs + WebGPU ile doğrulanan her chunk Burst Credit veya Stripe Connect kazandırır.",
                     ["Light / Balanced / Full kullanım modu + termal koruma", "Kripto token veya madencilik yazılımı yok", "Kazanılan Burst Credit ile $0.213 8K render alma", "fabrikt.co/node üzerinden 30 saniyede test et"]),
                ),
            },
            {
                "channel": "devto", "lang": "en", "persona": "systems_engineer", "layer": "pmf_problem_aware",
                "angle": "sha256_file_verify_4mib", "accent": "#84cbd8",
                "build": lambda sig, n, u: (
                    f"Parallelizing SHA-256 verification for 10 GB datasets across idle browser tabs ($0.021/GB)",
                    f"Verifying multi-gigabyte release artifacts or media archives on a single CI runner burns wall-clock minutes.\n\n"
                    f"On fabrikt.co, `verify` jobs slice files up to 10 GB (multipart presign) into 4 MiB chunks, dispatch across idle browser nodes, run hidden cross-subnet re-checks so no node can spoof hashes, and return an offline-verifiable Ed25519 + SHA-256 digest chain.\n\n"
                    f"Cost: $0.021 per GB (10 GB = $0.21). Zero IAM setup, idempotent retries via `Idempotency-Key`, and $100 Welcome Credit to benchmark against your current pipeline: {u}",
                    ("FILE VERIFICATION · $0.021 / GB", "10 GB SHA-256 verification for $0.21.", "4 MiB",
                     "Resumable 10 GB multipart upload sliced into parallel verified chunks with Ed25519 receipt.",
                     ["Cross-subnet silent re-verification blocks fake hashes", "Bad nodes earn $0; mismatched slices re-run automatically", "600–6,000 req/min REST API + zero-deps CLI", "Try with $100 Welcome Credit at fabrikt.co/docs"]),
                ),
            },
            {
                "channel": "reddit", "lang": "en", "persona": "field_researcher", "layer": "core_trust_buyers",
                "angle": "blender_python_sanitization_security", "accent": "#84cbd8",
                "build": lambda sig, n, u: (
                    f"Why running stranger .blend files on gaming cafe GPUs is terrifying (and how we sandboxed it)",
                    f"Anyone who has touched Blender farms knows `.blend` files can embed arbitrary Python scripts (`bpy` auto-exec). Handing an untrusted scene to a gaming cafe PC with 60 RTX rigs is a non-starter unless you kill code execution before dispatch.\n\n"
                    f"Our pre-flight pipeline on fabrikt studio:\n"
                    f"1. Every upload runs through isolated headless Blender 5.0 sanitization — strips executable Python scripts while preserving pure-math drivers.\n"
                    f"2. Probes exact VRAM requirements so tiles never OOM mid-frame.\n"
                    f"3. Runs inside Windows JobObjects with zero kernel/anti-cheat hooks (public audit published) and 3.70–4.68 ms p99 instant termination when a player unlocks the desk.\n\n"
                    f"That is what unlocked 70% invoiced venue payouts and $0.213 8K Cycles frames without touching crypto tokens. Happy to share the raw sanitization checklist or p99 JSON telemetry in comments.",
                    ("PRE-FLIGHT SANITIZATION · BLENDER 5.0", "How untrusted .blend files run safely on cafe GPUs.", "0 Hooks",
                     "Headless Blender 5.0 strips Python scripts + probes VRAM before 16-tile dispatch.",
                     ["Pure-math drivers preserved; arbitrary scripts stripped", "3.70–4.68 ms p99 Windows JobObject eviction proof", "Public anti-cheat audit (cafe-anticheat-audit.md)", "70% invoiced cafe share + $0.213/frame 8K renders"]),
                ),
            },
        ]

        # Rotate through pool starting from existing_count so each cron run tries fresh angles
        rotated = angle_pool[existing_count % len(angle_pool) :] + angle_pool[: existing_count % len(angle_pool)]
        for idx, entry in enumerate(rotated):
            if len(created) >= max_items:
                break
            sig = signals[(existing_count + idx) % len(signals)] if signals else None
            sig_ref = sig["title"][:68] if sig else "distributed Blender & video pipelines"
            arm_id = f"auto_{entry['channel']}_{entry['angle']}"

            conn.execute(
                """
                INSERT OR IGNORE INTO experiments
                (arm_id, channel, angle, format, audience_layer, lang, is_wildcard, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (arm_id, entry["channel"], entry["angle"], "dynamic_signal_card", entry["layer"], entry["lang"], 1, now),
            )

            slug_raw = f"{arm_id}:{existing_count + idx}:{now[:16]}"
            slug = hashlib.sha1(slug_raw.encode("utf-8")).hexdigest()[:8]
            utm_url = f"https://fabrikt.co/?utm_source={entry['channel']}&utm_medium=markt_auto&utm_campaign={arm_id}&utm_content={slug}"
            title, body, card_spec = entry["build"](sig_ref, existing_count + idx, utm_url)

            lint = lint_content(body, persona=entry["persona"], check_db_dedup=True)
            if not lint.passed:
                continue

            media_path = ""
            if render_visuals:
                try:
                    from .visual_factory import render_dynamic_card

                    media_path = str(
                        render_dynamic_card(
                            slug=f"dyn_{slug}",
                            tag=card_spec[0],
                            headline=card_spec[1],
                            big_stat=card_spec[2],
                            sub=card_spec[3],
                            bullets=card_spec[4],
                            accent=entry["accent"],
                        )
                    )
                except Exception:
                    media_path = ""

            cur = conn.execute(
                """
                INSERT INTO content_items
                (arm_id, channel, lang, persona, audience_layer, title, body, media_path,
                 utm_slug, utm_url, simhash, linter_score, linter_notes, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PASSED', ?)
                """,
                (
                    arm_id,
                    entry["channel"],
                    entry["lang"],
                    entry["persona"],
                    entry["layer"],
                    title,
                    body,
                    media_path,
                    slug,
                    utm_url,
                    lint.simhash_hex,
                    lint.score,
                    str(lint.notes),
                    now,
                ),
            )
            created.append(
                {
                    "id": cur.lastrowid,
                    "arm_id": arm_id,
                    "channel": entry["channel"],
                    "lang": entry["lang"],
                    "title": title,
                    "media_path": media_path,
                    "utm_slug": slug,
                    "linter_score": lint.score,
                    "status": "PASSED",
                }
            )

        # Fallback: combinatorial synthesizer (competitor x workload x hook x proof) so content never stalls
        if len(created) < max_items:
            competitors = get_competitors()["competitors"]
            workloads = [
                ("8K Blender Cycles (256 spp)", "$0.213/frame", "16 tiles via Single-Venue 10GbE LAN Burst", "fabrikt render scene.blend --res 7680x4320 --max-price 0.25", "demand_render"),
                ("10-min Video Transcoding", "$0.24 total", "60 keyframe chunks on idle WebCodecs/WebGPU browser tabs", "POST /v1/jobs kind=video.transcode max_price=240000", "demand_video"),
                ("Timestamped Frame Extraction", "$0.001/10s", "WebP frames zipped and verified by 64-bit frame fingerprint", "POST /v1/jobs kind=video.frames", "demand_video"),
                ("10 GB File SHA-256 Verification", "$0.21 total", "4 MiB parallel slices with cross-subnet silent re-check", "POST /v1/jobs kind=verify (up to 10 GB multipart)", "demand_verify"),
            ]
            supply_hooks = [
                "Gaming cafes earn 70% of render revenue by invoice while desks sit locked; Windows JobObject eviction closes Blender in 3.70 ms p99 when a player returns.",
                "Home PCs lend idle browser tabs on /node (Light/Balanced/Full + thermal throttling) for Burst Credits or Stripe Connect USD — zero crypto tokens.",
                "Cafe operators set power caps, electricity tariffs, and a 15-minute idle guard with zero kernel anti-cheat hooks (public cafe-anticheat-audit.md).",
                "Bad nodes attempting fake outputs fail cross-subnet re-verification and earn $0; honest idle computers get paid per verified chunk.",
            ]
            channel_cycle = [
                ("x", "en", "systems_engineer", "pmf_problem_aware", "#84cbd8"),
                ("bluesky", "en", "founder_operator", "cold_unaware", "#84cbd8"),
                ("linkedin", "tr", "field_researcher", "core_trust_buyers", "#f0b54f"),
                ("devto", "en", "systems_engineer", "core_trust_buyers", "#84cbd8"),
            ]

            for offset in range(18):
                if len(created) >= max_items:
                    break
                seed_i = existing_count + offset
                comp = competitors[seed_i % len(competitors)]
                c_side = comp.get("side", "both_depin")
                # Match competitor domain strictly to relevant workload (never compare MediaConvert to Blender)
                if c_side == "demand_render":
                    wl_pool = [w for w in workloads if w[4] == "demand_render"]
                elif c_side == "demand_video":
                    wl_pool = [w for w in workloads if w[4] in ("demand_video", "demand_verify")]
                else:
                    wl_pool = workloads
                wl_name, wl_price, wl_mech, wl_cmd, _ = wl_pool[(seed_i + offset) % len(wl_pool)]
                sup_line = supply_hooks[(seed_i + offset * 2) % len(supply_hooks)]
                ch, lang, persona, layer, accent = channel_cycle[(seed_i + offset) % len(channel_cycle)]
                weakness = comp["weaknesses"][seed_i % len(comp["weaknesses"])]
                sig = signals[seed_i % len(signals)] if signals else None
                sig_title = sig["title"][:64] if sig else wl_name

                arm_id = f"synth_{ch}_{comp['name'].split('/')[0].strip().lower().replace(' ', '_')}_{offset % 4}"
                slug = hashlib.sha1(f"{arm_id}:{seed_i}:{now}".encode("utf-8")).hexdigest()[:8]
                utm_url = f"https://fabrikt.co/?utm_source={ch}&utm_medium=markt_synth&utm_campaign={arm_id}&utm_content={slug}"

                if lang == "tr":
                    title = f"{comp['name']} yerine {wl_name}: {wl_price} + %70 boş GPU ekonomisi"
                    body = (
                        f"Pazarda '{sig_title}' başlığı gündemdeyken {comp['name']} kullanan ekiplerin sık takıldığı nokta net: {weakness}.\n\n"
                        f"fabrikt.co bu darboğazı {wl_name} için {wl_price} birim fiyatla ({wl_mech}) çözüyor.\n"
                        f"Tek komut/istek: `{wl_cmd}` — `max_price` aşılırsa iş başlamaz, her çıktı çevrimdışı SHA-256 + Ed25519 makbuzla gelir.\n\n"
                        f"Arz tarafında ise kilitli internet kafe RTX PC'leri 3.70 ms p99 kapanmayla gelirin %70'ini faturayla alır; bireysel kullanıcılar tarayıcı sekmesiyle Burst Credit veya Stripe Connect kazanır.\n"
                        f"$100 Hoş Geldin Kredisi: {utm_url}"
                    )
                    tag = f"KIYAS · {comp['name'].upper()[:22]}"
                    hl = f"{wl_name}: {wl_price}."
                    sub = f"{comp['name']} sürtünmesi yok. {wl_mech}."
                    bullets = [f"Sorun ({comp['name']}): {weakness[:74]}", f"Çözüm: {wl_cmd}", "Arz: 3.70 ms p99 kafe kapanma + %70 faturalı pay", "$100 Hoş Geldin Kredisi · kripto token yok"]
                else:
                    title = f"Switching from {comp['name']} for {wl_name}: {wl_price} with SHA-256 receipts"
                    body = (
                        f"Triggered by '{sig_title}' today — teams leaving {comp['name']} keep citing the same pain: {weakness}.\n\n"
                        f"On fabrikt.co, {wl_name} runs at {wl_price} using {wl_mech}.\n"
                        f"Run it directly: `{wl_cmd}`. Hard `max_price` rejection + `Idempotency-Key` + offline Ed25519/SHA-256 receipts.\n\n"
                        f"Other side of the network: {sup_line}\n"
                        f"Benchmark with $100 Welcome Credit: {utm_url}"
                    )
                    tag = f"VS {comp['name'].upper()[:24]}"
                    hl = f"{wl_name} at {wl_price}."
                    sub = f"Why builders move off {comp['name']}: {weakness[:86]}."
                    bullets = [wl_mech, f"Command: {wl_cmd}", sup_line[:88], "$100 Welcome Credit · offline SHA-256 + Ed25519 receipt"]

                lint = lint_content(body, persona=persona, check_db_dedup=True)
                if not lint.passed:
                    continue

                conn.execute(
                    """
                    INSERT OR IGNORE INTO experiments
                    (arm_id, channel, angle, format, audience_layer, lang, is_wildcard, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (arm_id, ch, f"vs_{comp['name'][:20]}", "synthesized_comparison", layer, lang, 1, now),
                )

                media_path = ""
                if render_visuals:
                    try:
                        from .visual_factory import render_dynamic_card

                        media_path = str(
                            render_dynamic_card(
                                slug=f"dyn_{slug}",
                                tag=tag,
                                headline=hl,
                                big_stat=wl_price.split("/")[0].split(" ")[0],
                                sub=sub,
                                bullets=bullets,
                                accent=accent,
                            )
                        )
                    except Exception:
                        media_path = ""

                cur = conn.execute(
                    """
                    INSERT INTO content_items
                    (arm_id, channel, lang, persona, audience_layer, title, body, media_path,
                     utm_slug, utm_url, simhash, linter_score, linter_notes, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PASSED', ?)
                    """,
                    (arm_id, ch, lang, persona, layer, title, body, media_path, slug, utm_url, lint.simhash_hex, lint.score, str(lint.notes), now),
                )
                created.append(
                    {
                        "id": cur.lastrowid,
                        "arm_id": arm_id,
                        "channel": ch,
                        "lang": lang,
                        "title": title,
                        "media_path": media_path,
                        "utm_slug": slug,
                        "linter_score": lint.score,
                        "status": "PASSED",
                    }
                )
        conn.commit()
    finally:
        conn.close()
    return created

