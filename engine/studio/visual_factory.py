from __future__ import annotations

import base64
import shutil
import subprocess
from pathlib import Path
from typing import Any

from ..config import GENERATED_DIR, SEED_DIR, get_design_dna

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def find_headless_browser() -> str:
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("No headless Chromium/Chrome/Edge browser found for zero-cost rendering.")


def _logo_data_uri(dark_bg: bool = True) -> str:
    fname = "fabrikt-studio-Ccj6ZuQH.svg" if dark_bg else "fabrikt-studio-ink-DVzxj7Xl.svg"
    p = SEED_DIR / fname
    if not p.exists():
        return ""
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def _base_css(width: int, height: int) -> str:
    dna = get_design_dna()["palette"]
    typo = get_design_dna()["typography"]
    return f"""
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: {width}px; height: {height}px; overflow: hidden;
      background: {dna['ground']}; color: {dna['white']};
      font-family: {typo['body']}; -webkit-font-smoothing: antialiased;
    }}
    .canvas {{
      width: {width}px; height: {height}px; padding: 44px 52px;
      display: flex; flex-direction: column; justify-content: space-between;
      position: relative;
      background:
        radial-gradient(circle at 88% 12%, rgba(132,203,216,0.14), transparent 42%),
        radial-gradient(circle at 12% 92%, rgba(23,33,55,0.65), transparent 50%),
        {dna['ground']};
    }}
    .topbar {{ display: flex; justify-content: space-between; align-items: center; }}
    .logo {{ height: 28px; width: auto; }}
    .pill {{
      display: inline-flex; align-items: center; gap: 8px;
      padding: 7px 14px; border-radius: 9999px;
      background: {dna['tile_2']}; border: 1px solid {dna['line']};
      font-family: {typo['mono']}; font-size: 13px; color: {dna['accent_cool']};
      letter-spacing: 0.02em;
    }}
    .dot {{ width: 8px; height: 8px; border-radius: 50%; background: {dna['accent_cool']}; }}
    .h1 {{
      font-size: 56px; font-weight: 600; line-height: 1.02;
      letter-spacing: -0.04em; color: {dna['white']};
    }}
    .sub {{
      font-size: 21px; color: {dna['ink_soft']}; line-height: 1.38;
      margin-top: 14px; max-width: 780px;
    }}
    .mono {{ font-family: {typo['mono']}; font-variant-numeric: tabular-nums; }}
    .card {{
      background: {dna['tile']}; border: 1px solid {dna['line']};
      border-radius: 8px; padding: 22px 24px;
    }}
    .card-white {{
      background: {dna['white']}; color: {dna['ground']};
      border-radius: 8px; padding: 22px 24px;
    }}
    .card-navy {{
      background: {dna['navy']}; border: 1px solid rgba(132,203,216,0.22);
      border-radius: 8px; padding: 22px 24px;
    }}
    .foot {{
      display: flex; justify-content: space-between; align-items: center;
      border-top: 1px solid {dna['line']}; padding-top: 16px;
      font-size: 15px; color: {dna['ink_soft']};
    }}
    .foot strong {{ color: {dna['white']}; font-weight: 600; }}
    """


def _template_eviction_benchmark() -> tuple[str, int, int]:
    w, h = 1200, 675
    logo = _logo_data_uri(True)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    {_base_css(w, h)}
    .grid {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 18px; align-items: stretch; margin: 14px 0; }}
    .big-num {{ font-size: 72px; font-weight: 600; letter-spacing: -0.05em; line-height: 0.95; color: #84cbd8; }}
    .metric-row {{ display: flex; justify-content: space-between; padding: 9px 0; border-bottom: 1px solid #23252a; font-size: 15px; }}
    .metric-row:last-child {{ border-bottom: 0; }}
    .tiles {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; margin-top: 10px; }}
    .t {{ height: 22px; border-radius: 4px; background: #f9f9f7; }}
    .t.busy {{ background: #84cbd8; }}
    .t.wait {{ background: #172137; border: 1px solid #2b3a5c; }}
    </style></head><body><div class="canvas" style="padding:34px 48px;">
      <div class="topbar">
        <img class="logo" src="{logo}" alt="fabrikt studio" />
        <span class="pill"><span class="dot"></span>WINDOWS JOBOBJECT EVICTION · PUBLIC PROOF</span>
      </div>
      <div>
        <div class="h1" style="font-size:48px;">Idle gaming cafe GPUs.<br/>Evicted in 3.70 ms p99.</div>
        <div class="sub" style="font-size:18px;margin-top:8px;">When a desk is locked, RTX rigs render 8K Blender tiles. The instant a player sits down, Blender closes before the mouse moves.</div>
      </div>
      <div class="grid">
        <div class="card-navy">
          <div class="mono" style="font-size:13px;color:#a9acb2;text-transform:uppercase;">Measured Process Eviction</div>
          <div class="big-num mono">3.70 ms</div>
          <div style="margin-top:10px;font-size:16px;color:#d0d6e0;">Zero kernel hooks · Public anti-cheat audit · Headless Blender 5.0 script sanitization</div>
          <div class="tiles">
            <div class="t"></div><div class="t"></div><div class="t"></div><div class="t"></div>
            <div class="t"></div><div class="t"></div><div class="t"></div><div class="t"></div>
            <div class="t"></div><div class="t"></div><div class="t busy"></div><div class="t busy"></div>
            <div class="t wait"></div><div class="t wait"></div><div class="t wait"></div><div class="t wait"></div>
          </div>
          <div class="mono" style="margin-top:8px;font-size:12px;color:#a9acb2;">16-TILE SINGLE-VENUE 10GbE LAN BURST · 10 DONE · 2 ACTIVE</div>
        </div>
        <div class="card">
          <div class="mono" style="font-size:13px;color:#84cbd8;margin-bottom:8px;">TWO-SIDED ECONOMICS</div>
          <div class="metric-row"><span>Cafe Revenue Share</span><strong class="mono" style="color:#f0b54f;">70% by invoice</strong></div>
          <div class="metric-row"><span>8K Blender Frame (256 spp)</span><strong class="mono">$0.213 / frame</strong></div>
          <div class="metric-row"><span>10-min Video Transcode</span><strong class="mono">$0.24 total</strong></div>
          <div class="metric-row"><span>Crypto / Volatile Tokens</span><strong class="mono" style="color:#f27a62;">None (USD + Stripe)</strong></div>
          <div class="metric-row"><span>Verification Receipt</span><strong class="mono">SHA-256 + Ed25519</strong></div>
        </div>
      </div>
      <div class="foot">
        <span><strong>fabrikt.co</strong> · Idle computers, one API</span>
        <span class="mono">Your computer, multiplied.</span>
      </div>
    </div></body></html>"""
    return html, w, h


def _template_two_sided_economics() -> tuple[str, int, int]:
    w, h = 1200, 675
    logo = _logo_data_uri(True)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    {_base_css(w, h)}
    .cols {{ display: grid; grid-template-columns: 1fr 0.85fr 1fr; gap: 16px; margin: 22px 0; align-items: stretch; }}
    .badge {{ font-size: 12px; padding: 4px 10px; border-radius: 999px; display: inline-block; margin-bottom: 12px; }}
    .b-earn {{ background: rgba(240,181,79,0.16); color: #f0b54f; }}
    .b-core {{ background: rgba(132,203,216,0.16); color: #84cbd8; }}
    .b-buy {{ background: #050702; color: #f9f9f7; }}
    ul {{ list-style: none; display: flex; flex-direction: column; gap: 10px; margin-top: 12px; font-size: 16px; }}
    li {{ padding-left: 14px; position: relative; }}
    li:before {{ content: "→"; position: absolute; left: 0; opacity: 0.6; }}
    .stat {{ font-size: 38px; font-weight: 600; letter-spacing: -0.04em; margin-top: 8px; }}
    </style></head><body><div class="canvas">
      <div class="topbar">
        <img class="logo" src="{logo}" alt="fabrikt studio" />
        <span class="pill"><span class="dot"></span>DAĞITIK HESAPLAMA AĞI · İKİ TARAFLI MODEL</span>
      </div>
      <div>
        <div class="h1" style="font-size:50px;">Boştaki PC kazansın.<br/>Ağır işler 10 kat ucuza bitsin.</div>
      </div>
      <div class="cols">
        <div class="card-navy">
          <span class="badge b-earn mono">ARZ · GÜCÜNÜ PAYLAŞ &amp; KAZAN</span>
          <div class="stat mono" style="color:#f0b54f;">%70 Gelir</div>
          <ul>
            <li><strong>Ev PC:</strong> Kurulumsuz tarayıcı sekmesi (WebGPU) → Burst Credit / Stripe nakit</li>
            <li><strong>İnternet Kafe:</strong> Kilitli RTX GPU → 3.70 ms p99 kapanma, faturayla %70 pay</li>
            <li>Isı koruması + sıfır anti-cheat hook</li>
          </ul>
        </div>
        <div class="card" style="display:flex;flex-direction:column;justify-content:space-between;">
          <div>
            <span class="badge b-core mono">FABRIKT CORE</span>
            <div style="font-size:20px;font-weight:600;margin-top:4px;">Parçala · Dağıt · Doğrula</div>
          </div>
          <div class="mono" style="background:#050702;padding:12px;border-radius:6px;font-size:13px;line-height:1.5;color:#84cbd8;">
            POST /v1/jobs<br/>
            chunks: 16 tiles<br/>
            max_price: 213000<br/>
            verify: sha256 + Ed25519
          </div>
          <div style="font-size:14px;color:#a9acb2;">Yanlış çıktı üreten node'a $0 ödeme. 1.4x geciken parça otomatik yedeklenir.</div>
        </div>
        <div class="card-white">
          <span class="badge b-buy mono">TALEP · PARALEL COMPUTE API</span>
          <div class="stat mono">$0.213</div>
          <div style="font-size:14px;color:#45474b;">8K Blender karesi (256 sample)</div>
          <ul style="color:#1a1b1e;">
            <li><strong>Video Transcode:</strong> 10 dk = $0.24</li>
            <li><strong>Kare Çıkarma:</strong> $0.001 / 10 sn</li>
            <li><strong>Dosya Doğrulama:</strong> $0.021 / GB</li>
            <li><strong>Sürpriz Fatura Yok:</strong> max_price kilidi</li>
          </ul>
        </div>
      </div>
      <div class="foot">
        <span><strong>fabrikt.co</strong> · $100 Hoş Geldin Kredisi + Kripto Token Yok</span>
        <span class="mono">fabrikt.co/node · fabrikt.co/cafe</span>
      </div>
    </div></body></html>"""
    return html, w, h


def _template_api_price_compare() -> tuple[str, int, int]:
    w, h = 1200, 675
    logo = _logo_data_uri(True)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    {_base_css(w, h)}
    .split {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 22px; margin: 22px 0; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 16px; }}
    th, td {{ text-align: left; padding: 13px 12px; border-bottom: 1px solid #23252a; }}
    th {{ color: #8a8f98; font-size: 13px; text-transform: uppercase; }}
    .win {{ color: #84cbd8; font-weight: 600; }}
    pre {{ font-size: 14px; line-height: 1.55; color: #050702; }}
    </style></head><body><div class="canvas">
      <div class="topbar">
        <img class="logo" src="{logo}" alt="fabrikt studio" />
        <span class="pill"><span class="dot"></span>PRICE TRANSPARENCY · NO SURPRISE BILLS</span>
      </div>
      <div>
        <div class="h1" style="font-size:52px;">One JSON field killed<br/>surprise render bills.</div>
      </div>
      <div class="split">
        <div class="card">
          <table>
            <thead><tr><th>Workload</th><th>Legacy Cloud / Farm</th><th class="win">fabrikt.co</th></tr></thead>
            <tbody>
              <tr><td>8K Blender (256 spp)</td><td class="mono" style="color:#a9acb2;">$2.00 – $8.00</td><td class="mono win">$0.213</td></tr>
              <tr><td>10-min Video Transcode</td><td class="mono" style="color:#a9acb2;">$0.60 – $1.80</td><td class="mono win">$0.240</td></tr>
              <tr><td>Frame Extraction (10m)</td><td class="mono" style="color:#a9acb2;">Custom EC2/Lambda</td><td class="mono win">$0.060</td></tr>
              <tr><td>File SHA-256 (10 GB)</td><td class="mono" style="color:#a9acb2;">Egress + compute</td><td class="mono win">$0.210</td></tr>
              <tr><td>Budget Protection</td><td style="color:#f27a62;">Post-run billing</td><td class="win">Hard max_price lock</td></tr>
            </tbody>
          </table>
        </div>
        <div class="card-white">
          <div class="mono" style="font-size:13px;color:#45474b;margin-bottom:10px;">POST /v1/jobs · Idempotency-Key guaranteed</div>
          <pre class="mono">{{
  "kind": "video.transcode",
  "input_key": "uploads/clip.mp4",
  "pay_with": "MICROUSD",
  "params": {{
    "target": {{ "width": 1280, "height": 720 }}
  }},
  "max_price": 240000
}}</pre>
          <div style="margin-top:14px;padding-top:12px;border-top:1px solid #d5d5d0;font-size:14px;color:#1a1b1e;">
            <strong>CLI:</strong> <span class="mono">fabrikt render scene.blend --res 7680x4320 --max-price 0.25</span>
          </div>
        </div>
      </div>
      <div class="foot">
        <span><strong>fabrikt.co/docs</strong> · $100 Welcome Credit · Blender 3.6–5.0 Add-on + Claude MCP v2.0</span>
        <span class="mono">SHA-256 verified</span>
      </div>
    </div></body></html>"""
    return html, w, h


def _template_tile_split_explainer() -> tuple[str, int, int]:
    w, h = 1200, 675
    logo = _logo_data_uri(True)
    tiles_html = "".join(
        f'<div class="cell {"done" if i < 10 else ("busy" if i < 12 else "wait")} mono">T{i+1:02d}</div>'
        for i in range(16)
    )
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    {_base_css(w, h)}
    .wrap {{ display: grid; grid-template-columns: 1fr 1.1fr; gap: 24px; margin: 22px 0; }}
    .matrix {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }}
    .cell {{
      height: 68px; border-radius: 6px; display: flex; align-items: center; justify-content: center;
      font-size: 15px; font-weight: 600;
    }}
    .done {{ background: #f9f9f7; color: #050702; }}
    .busy {{ background: #84cbd8; color: #050702; }}
    .wait {{ background: #172137; color: #a9acb2; border: 1px solid #2b3a5c; }}
    .step {{ padding: 14px 16px; background: #101113; border: 1px solid #23252a; border-radius: 6px; margin-bottom: 10px; }}
    .step b {{ color: #84cbd8; }}
    </style></head><body><div class="canvas">
      <div class="topbar">
        <img class="logo" src="{logo}" alt="fabrikt studio" />
        <span class="pill"><span class="dot"></span>ARCHITECTURE · SINGLE-VENUE 10GbE LAN BURST</span>
      </div>
      <div class="h1" style="font-size:48px;">Why 16 tiles inside one LAN beat residential render farms.</div>
      <div class="wrap">
        <div class="card">
          <div class="mono" style="font-size:13px;color:#a9acb2;margin-bottom:12px;">8K FRAME · 16 PARALLEL TILES · OPENEXR</div>
          <div class="matrix">{tiles_html}</div>
          <div class="mono" style="margin-top:12px;font-size:12px;color:#84cbd8;">sha256: 40b1 5d10 ee0f 4af4 a6fb c864 beae b6e4</div>
        </div>
        <div>
          <div class="step"><b>01. Download Once, Fan Out on 10GbE:</b> Packed 2 GB .blend hits the venue once instead of 16 home uplinks.</div>
          <div class="step"><b>02. Headless Blender 5.0 Sanitization:</b> Untrusted Python stripped &amp; VRAM probed before dispatch.</div>
          <div class="step"><b>03. 1.4x Straggler Hedging:</b> Any slow tile spawns a backup automatically; first verified tile wins.</div>
          <div class="step"><b>04. Cloud Overflow at Same Price:</b> Evening gaming rush? Overflow tiles finish in cloud at $0.213.</div>
        </div>
      </div>
      <div class="foot">
        <span><strong>fabrikt.co</strong> · Blender 3.6–5.0 Add-on &amp; Zero-deps CLI</span>
        <span class="mono">Offline Ed25519 Receipt</span>
      </div>
    </div></body></html>"""
    return html, w, h


def _template_cafe_roi_calculator() -> tuple[str, int, int]:
    w, h = 1080, 1080
    logo = _logo_data_uri(True)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    {_base_css(w, h)}
    .h1 {{ font-size: 58px; }}
    .box-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin: 28px 0; }}
    .kpi {{ font-size: 54px; font-weight: 600; letter-spacing: -0.04em; margin-top: 6px; }}
    </style></head><body><div class="canvas">
      <div class="topbar">
        <img class="logo" src="{logo}" alt="fabrikt studio" />
        <span class="pill"><span class="dot"></span>FABRIKT CAFE CLIENT · TR &amp; GLOBAL</span>
      </div>
      <div>
        <div class="h1">Kilitli RTX kasalarınız<br/>sabah 09–15 arası<br/>neden boş yatsın?</div>
        <div class="sub" style="font-size:24px;">Oyuncu yokken 8K Blender render alın. Oyuncu oturduğu an 3.70 ms'de kapansın. Kripto yok, anti-cheat riski yok.</div>
      </div>
      <div class="box-grid">
        <div class="card-navy">
          <div class="mono" style="color:#a9acb2;">KAFE GELİR PAYI</div>
          <div class="kpi mono" style="color:#f0b54f;">%70</div>
          <div style="margin-top:8px;color:#d0d6e0;">Doğrudan fatura ile ödeme</div>
        </div>
        <div class="card-navy">
          <div class="mono" style="color:#a9acb2;">OYUNCU OTURUNCA KAPANMA</div>
          <div class="kpi mono" style="color:#84cbd8;">3.70 ms</div>
          <div style="margin-top:8px;color:#d0d6e0;">Windows JobObject p99 kanıtlı</div>
        </div>
        <div class="card">
          <div class="mono" style="color:#a9acb2;">ANTI-CHEAT GÜVENLİĞİ</div>
          <div class="kpi mono" style="font-size:36px;color:#f9f9f7;">0 Kernel Hook</div>
          <div style="margin-top:8px;color:#a9acb2;">Halka açık denetim: cafe-anticheat-audit.md</div>
        </div>
        <div class="card-white">
          <div class="mono" style="color:#45474b;">KONTROL SİZDE</div>
          <div class="kpi mono" style="font-size:36px;">Güç Tavanı</div>
          <div style="margin-top:8px;color:#1a1b1e;">Elektrik tarifesi + 15 dk boşta bekleme kuralı</div>
        </div>
      </div>
      <div class="foot">
        <span><strong>fabrikt.co/cafe</strong> · FabriktCafeSetup.exe (Windows Uninstaller dahil)</span>
        <span class="mono">Your computer, multiplied.</span>
      </div>
    </div></body></html>"""
    return html, w, h


TEMPLATES = {
    "eviction_benchmark": _template_eviction_benchmark,
    "two_sided_economics": _template_two_sided_economics,
    "api_price_compare": _template_api_price_compare,
    "tile_split_explainer": _template_tile_split_explainer,
    "cafe_roi_calculator": _template_cafe_roi_calculator,
}


def render_visual(template_name: str, out_dir: Path | None = None) -> Path:
    if template_name not in TEMPLATES:
        raise ValueError(f"Unknown template: {template_name}")
    target_dir = out_dir or (GENERATED_DIR / "visuals")
    target_dir.mkdir(parents=True, exist_ok=True)
    html, w, h = TEMPLATES[template_name]()
    html_path = target_dir / f"{template_name}.html"
    png_path = target_dir / f"{template_name}.png"
    html_path.write_text(html, encoding="utf-8")

    browser = find_headless_browser()
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        f"--window-size={w},{h}",
        f"--screenshot={png_path}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if res.returncode != 0 or not png_path.exists():
        raise RuntimeError(f"Visual render failed for {template_name}: {res.stderr[:300]}")
    return png_path


def render_dynamic_card(
    slug: str,
    tag: str,
    headline: str,
    big_stat: str,
    sub: str,
    bullets: list[str],
    accent: str = "#84cbd8",
    out_dir: Path | None = None,
) -> Path:
    """Autonomously render a brand-consistent 2x retina card for any newly discovered trend/signal."""
    w, h = 1200, 675
    logo = _logo_data_uri(True)
    target_dir = out_dir or (GENERATED_DIR / "visuals" / "dynamic")
    target_dir.mkdir(parents=True, exist_ok=True)
    bullets_html = "".join(f"<li>{b}</li>" for b in bullets[:4])
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    {_base_css(w, h)}
    .mid {{ display: grid; grid-template-columns: 1fr 1.15fr; gap: 22px; margin: 16px 0; align-items: stretch; }}
    .big {{ font-size: 76px; font-weight: 700; letter-spacing: -0.05em; color: {accent}; line-height: 0.96; }}
    ul {{ list-style: none; display: flex; flex-direction: column; gap: 11px; font-size: 16px; color: #d0d6e0; }}
    li {{ padding-left: 16px; position: relative; }}
    li:before {{ content: "→"; position: absolute; left: 0; color: {accent}; }}
    </style></head><body><div class="canvas" style="padding:36px 48px;">
      <div class="topbar">
        <img class="logo" src="{logo}" alt="fabrikt studio" />
        <span class="pill"><span class="dot" style="background:{accent};"></span>{tag}</span>
      </div>
      <div>
        <div class="h1" style="font-size:46px;">{headline}</div>
      </div>
      <div class="mid">
        <div class="card-navy" style="display:flex;flex-direction:column;justify-content:center;">
          <div class="big mono">{big_stat}</div>
          <div style="margin-top:12px;font-size:17px;color:#d0d6e0;line-height:1.4;">{sub}</div>
        </div>
        <div class="card" style="display:flex;flex-direction:column;justify-content:center;">
          <ul>{bullets_html}</ul>
        </div>
      </div>
      <div class="foot">
        <span><strong>fabrikt.co</strong> · Idle computers, one API · $100 Welcome Credit</span>
        <span class="mono">Your computer, multiplied.</span>
      </div>
    </div></body></html>"""
    html_path = target_dir / f"{slug}.html"
    png_path = target_dir / f"{slug}.png"
    html_path.write_text(html, encoding="utf-8")
    browser = find_headless_browser()
    res = subprocess.run(
        [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--window-size={w},{h}",
            f"--screenshot={png_path}",
            html_path.as_uri(),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if res.returncode != 0 or not png_path.exists():
        raise RuntimeError(f"Dynamic card render failed: {res.stderr[:240]}")
    return png_path


def render_all_visuals() -> dict[str, str]:
    outputs: dict[str, str] = {}
    for name in TEMPLATES:
        outputs[name] = str(render_visual(name))
    return outputs
