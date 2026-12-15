from __future__ import annotations

import hashlib
from typing import Any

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
        # Pick fresh live signals from intel_signals to anchor topicality
        signals = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM intel_signals ORDER BY engagement_score DESC LIMIT 20"
            ).fetchall()
        ]
        existing_count = conn.execute("SELECT COUNT(*) AS cnt FROM content_items").fetchone()["cnt"]

        scenarios = [
            {
                "channel": "x",
                "lang": "en",
                "persona": "systems_engineer",
                "layer": "pmf_problem_aware",
                "angle": "live_signal_render_math",
                "frames": 48 + (existing_count * 12) % 180,
                "accent": "#84cbd8",
            },
            {
                "channel": "bluesky",
                "lang": "en",
                "persona": "founder_operator",
                "layer": "cold_unaware",
                "angle": "live_signal_video_transcode_math",
                "mins": 15 + (existing_count * 7) % 90,
                "accent": "#84cbd8",
            },
            {
                "channel": "linkedin",
                "lang": "tr",
                "persona": "field_researcher",
                "layer": "core_trust_buyers",
                "angle": "live_signal_cafe_fleet_math_tr",
                "pcs": 35 + (existing_count * 5) % 85,
                "accent": "#f0b54f",
            },
        ]

        for idx, sc in enumerate(scenarios[:max_items]):
            sig = signals[(existing_count + idx) % len(signals)] if signals else None
            sig_ref = sig["title"][:72] if sig else "distributed Blender & video pipelines"
            arm_id = f"auto_{sc['channel']}_{sc['angle']}"

            conn.execute(
                """
                INSERT OR IGNORE INTO experiments
                (arm_id, channel, angle, format, audience_layer, lang, is_wildcard, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (arm_id, sc["channel"], sc["angle"], "dynamic_signal_card", sc["layer"], sc["lang"], 1, now),
            )

            slug_raw = f"{arm_id}:{existing_count + idx}:{now[:13]}"
            slug = hashlib.sha1(slug_raw.encode("utf-8")).hexdigest()[:8]
            utm_url = f"https://fabrikt.co/?utm_source={sc['channel']}&utm_medium=markt_auto&utm_campaign={arm_id}&utm_content={slug}"

            if sc["angle"] == "live_signal_render_math":
                frames = sc["frames"]
                cost = round(frames * 0.213, 2)
                legacy = round(frames * 3.20, 0)
                title = f"{frames} frames of 8K Blender for ${cost} instead of ~${int(legacy)}"
                body = (
                    f"Seeing builders debate '{sig_ref}' again.\n\n"
                    f"Here is the exact math for {frames} frames of 8K Blender Cycles (256 samples):\n"
                    f"- Legacy render farm: ~${int(legacy)} with post-run surprise billing.\n"
                    f"- fabrikt.co: ${cost} total ($0.213/frame, 16 tiles over Single-Venue 10GbE LAN Burst).\n\n"
                    f"Hard max_price lock rejects over-budget runs before a cent leaves your balance. Every frame ships an offline SHA-256 + Ed25519 receipt.\n"
                    f"Or lend idle browser compute on /node for Burst Credits: {utm_url}"
                )
                card_args = (
                    f"dyn_{slug}",
                    "LIVE BENCHMARK · 8K CYCLES",
                    f"{frames} frames in 8K for ${cost}.",
                    f"${cost}",
                    f"vs ~${int(legacy)} on legacy render farms. Hard max_price lock + 16-tile LAN Burst.",
                    [
                        f"$0.213 per 8K frame (256 samples, OpenEXR tiles)",
                        "Headless Blender 5.0 strips untrusted Python scripts",
                        "1.4x straggler hedging + cloud overflow at same price",
                        "Earn free renders by lending idle PC power on /node",
                    ],
                )
            elif sc["angle"] == "live_signal_video_transcode_math":
                mins = sc["mins"]
                chunks = mins * 6
                cost = round(chunks * 0.004, 2)
                title = f"{mins}-minute video split into {chunks} WebGPU chunks for ${cost}"
                body = (
                    f"Watched developers thread '{sig_ref}' today.\n\n"
                    f"A {mins}-minute MP4 transcode on fabrikt.co splits at keyframes into {chunks} chunks (10s each), runs in parallel across idle WebCodecs/WebGPU browser tabs, checks every clip by 64-bit frame fingerprint, and returns one MP4.\n\n"
                    f"Total cost: ${cost} ($0.004 per 10s). People lending those idle browser tabs earn Burst Credits or Stripe Connect payouts — zero crypto tokens.\n"
                    f"API + CLI docs: {utm_url}"
                )
                card_args = (
                    f"dyn_{slug}",
                    "WEBCODECS + WEBGPU · PARALLEL TRANSCODE",
                    f"{mins} min video -> {chunks} parallel chunks.",
                    f"${cost}",
                    f"Processed on idle browser tabs at $0.004/10s with 64-bit frame fingerprint check.",
                    [
                        "POST /v1/jobs with Idempotency-Key (zero double charge)",
                        "No GPU server spin-up or AWS MediaConvert egress markup",
                        "Browser tab nodes earn Burst Credits or Stripe Connect USD",
                        "Offline-verifiable SHA-256 digest chain on every job",
                    ],
                )
            else:
                pcs = sc["pcs"]
                hrs = 12
                est = int(pcs * hrs * 30 * 0.35 * 1.8 * 0.213 * 0.70)
                title = f"{pcs} RTX kasalı bir oyun merkezinde boş saatlerin dağıtık compute karşılığı"
                body = (
                    f"Sektörde '{sig_ref}' konuşulurken sahadaki gerçek tablo net:\n\n"
                    f"{pcs} RTX bilgisayara sahip bir internet kafede kasalar günde ortalama {hrs} saat kilitli bekliyor.\n"
                    f"Fabrikt Cafe Client ile kilitli makineler 8K Blender karelerinin 16 tile parçasını 10GbE LAN üzerinden işler; oyuncu masaya oturduğu an Windows JobObject eviction ile 3.70 ms p99 içinde kapanır.\n\n"
                    f"- Render gelirinin %70'i faturayla kafeye (örnek %35 doluluk senaryosunda ~${est}/ay, talep ve elektrik maliyetine bağlı).\n"
                    f"- Sıfır anti-cheat hook, kripto token yok, güç tavanı işletmeci kontrolünde.\n"
                    f"Detay ve açık denetim raporu: {utm_url}"
                )
                card_args = (
                    f"dyn_{slug}",
                    f"KAFE FİLO EKONOMİSİ · {pcs} RTX PC",
                    f"{pcs} kilitli RTX PC boş yatarken %70 gelir.",
                    f"~${est}/ay*",
                    f"Günde {hrs} boş saat · 3.70 ms p99 anında kapanma · sıfır anti-cheat hook.",
                    [
                        "Gelirin %70'i kripto olmadan doğrudan fatura ile ödenir",
                        "Oyuncu ekranı açtığı an Blender 3.70–4.68 ms'de kapanır",
                        "Elektrik tarifesi, güç tavanı ve 15 dk boşta bekleme ayarı",
                        "*Örnek %35 talep senaryosu (gelir garantisi değildir)",
                    ],
                )

            lint = lint_content(body, persona=sc["persona"], check_db_dedup=True)
            if not lint.passed:
                continue

            media_path = ""
            if render_visuals:
                try:
                    from .visual_factory import render_dynamic_card

                    media_path = str(
                        render_dynamic_card(
                            slug=card_args[0],
                            tag=card_args[1],
                            headline=card_args[2],
                            big_stat=card_args[3],
                            sub=card_args[4],
                            bullets=card_args[5],
                            accent=sc["accent"],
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
                    sc["channel"],
                    sc["lang"],
                    sc["persona"],
                    sc["layer"],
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
                    "channel": sc["channel"],
                    "lang": sc["lang"],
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

