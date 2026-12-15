from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ..config import SITE_OUT_DIR, get_competitors, get_product_profile


def _slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def build_growth_site(out_dir: Path | None = None) -> dict[str, Any]:
    """Build a zero-cost Cloudflare Pages / GitHub Pages viral calculator + Programmatic SEO site."""
    dest = out_dir or SITE_OUT_DIR
    vs_dir = dest / "vs"
    vs_dir.mkdir(parents=True, exist_ok=True)

    competitors = get_competitors()["competitors"]
    profile = get_product_profile()

    # 1. Viral Two-Sided Interactive Calculator (Engineering as Marketing)
    vs_links_html = "".join(
        f'<a class="vs-pill" href="vs/fabrikt-vs-{_slugify(c["name"])}.html">fabrikt vs {c["name"]}</a>'
        for c in competitors
    )

    index_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Compute Cost & Idle GPU Earnings Calculator — fabrikt.co</title>
  <meta name="description" content="Calculate how much you save on 8K Blender renders ($0.213/frame) & video transcoding ($0.24/10m) — or how much your idle RTX PCs & gaming cafe can earn on fabrikt.co." />
  <style>
    :root {{
      --ground:#050702; --tile:#101113; --tile2:#1a1b1e; --navy:#172137;
      --white:#f9f9f7; --soft:#a9acb2; --cool:#84cbd8; --warm:#f0b54f; --line:#23252a;
    }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{
      background:var(--ground); color:var(--white);
      font-family: Inter, "Segoe UI", system-ui, sans-serif;
      line-height:1.5; padding:40px 20px 80px;
    }}
    .wrap {{ max-width:1040px; margin:0 auto; }}
    header {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:44px; }}
    .brand {{ font-weight:700; font-size:22px; letter-spacing:-0.03em; text-decoration:none; color:var(--white); }}
    .brand span {{ color:var(--cool); font-weight:500; }}
    h1 {{ font-size:clamp(2.2rem, 5vw, 3.6rem); letter-spacing:-0.04em; line-height:1.02; margin-bottom:16px; }}
    .lede {{ color:var(--soft); font-size:1.1rem; max-width:66ch; margin-bottom:32px; }}
    .tabs {{ display:flex; gap:8px; margin-bottom:24px; flex-wrap:wrap; }}
    .tab {{
      border:1px solid var(--line); background:var(--tile); color:var(--white);
      padding:12px 22px; border-radius:999px; cursor:pointer; font-weight:600; font-size:15px;
    }}
    .tab.active {{ background:var(--white); color:var(--ground); border-color:var(--white); }}
    .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
    @media (max-width:780px) {{ .grid {{ grid-template-columns:1fr; }} }}
    .card {{ background:var(--tile); border:1px solid var(--line); border-radius:10px; padding:24px; }}
    .card-navy {{ background:var(--navy); border:1px solid rgba(132,203,216,.25); border-radius:10px; padding:24px; }}
    label {{ display:block; color:var(--soft); font-size:14px; margin-top:16px; }}
    input[type=range] {{ width:100%; margin-top:8px; accent-color:var(--cool); }}
    .val {{ font-family:ui-monospace,Consolas,monospace; font-size:22px; font-weight:600; color:var(--white); }}
    .kpi {{ font-family:ui-monospace,Consolas,monospace; font-size:48px; font-weight:700; letter-spacing:-0.04em; color:var(--cool); line-height:1.05; }}
    .kpi-warm {{ color:var(--warm); }}
    pre {{
      margin-top:18px; background:#050702; border:1px solid var(--line); border-radius:8px;
      padding:14px; font-family:ui-monospace,Consolas,monospace; font-size:13px; overflow-x:auto; color:var(--cool);
    }}
    .cta {{
      display:inline-flex; align-items:center; justify-content:center; margin-top:20px;
      background:var(--white); color:var(--ground); text-decoration:none; font-weight:600;
      padding:12px 22px; border-radius:999px;
    }}
    .cta-ghost {{
      display:inline-flex; align-items:center; justify-content:center; margin-top:20px; margin-left:10px;
      border:1px solid var(--line); color:var(--white); text-decoration:none; font-weight:600;
      padding:12px 18px; border-radius:999px; background:transparent; cursor:pointer;
    }}
    .vs-section {{ margin-top:56px; padding-top:32px; border-top:1px solid var(--line); }}
    .vs-grid {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:16px; }}
    .vs-pill {{
      text-decoration:none; color:var(--white); background:var(--tile2);
      border:1px solid var(--line); padding:10px 16px; border-radius:999px; font-size:14px;
    }}
    .vs-pill:hover {{ border-color:var(--cool); }}
    .hidden {{ display:none; }}
  </style>
</head>
<body>
<div class="wrap">
  <header>
    <a class="brand" href="https://fabrikt.co/?utm_source=microtool&utm_medium=calc&utm_campaign=viral_tool">fabrikt <span>studio · calculator</span></a>
    <a class="vs-pill" href="https://fabrikt.co/?utm_source=microtool&utm_medium=header">Claim $100 Welcome Credit →</a>
  </header>

  <h1>Calculate your compute savings<br/>or idle GPU earnings.</h1>
  <p class="lede">Real list pricing from fabrikt.co: $0.213 per 8K Blender frame (256 samples, 16 tiles), $0.24 per 10-minute video transcode, and 70% invoiced revenue share for gaming cafes with 3.70 ms p99 eviction.</p>

  <div class="tabs">
    <button class="tab active" id="tab-buy" onclick="switchMode('buy')">I Need Compute (Blender / Video)</button>
    <button class="tab" id="tab-earn" onclick="switchMode('earn')">I Have Idle PCs / Gaming Cafe</button>
  </div>

  <section id="panel-buy" class="grid">
    <div class="card">
      <div style="font-weight:600;font-size:18px;">Workload Inputs</div>
      <label>8K Blender Frames (256 samples): <span class="val" id="frames-v">120</span></label>
      <input type="range" id="frames" min="0" max="1000" step="10" value="120" oninput="calcBuy()" />
      <label>Video Transcoding Minutes (720p/1080p MP4): <span class="val" id="mins-v">180</span> min</label>
      <input type="range" id="mins" min="0" max="2000" step="10" value="180" oninput="calcBuy()" />
      <label>File SHA-256 Verification (GB): <span class="val" id="gbs-v">50</span> GB</label>
      <input type="range" id="gbs" min="0" max="1000" step="10" value="50" oninput="calcBuy()" />
      <pre id="cli-snippet"></pre>
    </div>
    <div class="card-navy">
      <div style="font-size:13px;color:var(--soft);font-family:monospace;">ESTIMATED SAVINGS VS LEGACY FARMS</div>
      <div class="kpi" id="save-usd">$0</div>
      <p style="margin-top:12px;color:#d0d6e0;" id="buy-breakdown"></p>
      <p style="margin-top:12px;font-size:14px;color:var(--soft);">Hard budget guarantee: jobs exceeding <code>max_price</code> never start. Every job includes an offline SHA-256 + Ed25519 receipt.</p>
      <div>
        <a class="cta" href="https://fabrikt.co/signup?utm_source=microtool&utm_medium=calc_buy">Start with $100 Credit</a>
        <button class="cta-ghost" onclick="shareX('buy')">Share Result on X</button>
      </div>
    </div>
  </section>

  <section id="panel-earn" class="grid hidden">
    <div class="card">
      <div style="font-weight:600;font-size:18px;">Idle Fleet / Gaming Cafe Inputs</div>
      <label>RTX PCs Available: <span class="val" id="pcs-v">40</span> PCs</label>
      <input type="range" id="pcs" min="1" max="200" step="1" value="40" oninput="calcEarn()" />
      <label>Locked / Idle Hours per Day: <span class="val" id="hrs-v">12</span> hrs/day</label>
      <input type="range" id="hrs" min="2" max="22" step="1" value="12" oninput="calcEarn()" />
      <label>Network Utilization Assumption: <span class="val" id="util-v">35</span>%</label>
      <input type="range" id="util" min="10" max="80" step="5" value="35" oninput="calcEarn()" />
      <p style="margin-top:16px;font-size:13px;color:var(--soft);">*Illustrative demand scenario (not a revenue guarantee). Cafes keep 70% of render revenue by invoice, set custom power caps, and close Blender in 3.70–4.68 ms p99 when a player unlocks a desk.</p>
    </div>
    <div class="card-navy">
      <div style="font-size:13px;color:var(--soft);font-family:monospace;">ILLUSTRATIVE MONTHLY 70% SHARE</div>
      <div class="kpi kpi-warm" id="earn-usd">$0/mo</div>
      <p style="margin-top:12px;color:#d0d6e0;" id="earn-breakdown"></p>
      <p style="margin-top:12px;font-size:14px;color:var(--soft);">Zero crypto tokens. Zero kernel anti-cheat hooks. Public audit: <code>cafe-anticheat-audit.md</code>.</p>
      <div>
        <a class="cta" href="https://fabrikt.co/cafe?utm_source=microtool&utm_medium=calc_earn">Download Cafe Client</a>
        <a class="cta-ghost" href="https://fabrikt.co/node?utm_source=microtool&utm_medium=calc_node">Try Browser Node (1 PC)</a>
      </div>
    </div>
  </section>

  <section class="vs-section">
    <h2 style="font-size:1.5rem;letter-spacing:-0.02em;">Detailed Architecture & Pricing Comparisons</h2>
    <div class="vs-grid">{vs_links_html}</div>
  </section>
</div>
<script>
function switchMode(m) {{
  document.getElementById('panel-buy').classList.toggle('hidden', m !== 'buy');
  document.getElementById('panel-earn').classList.toggle('hidden', m !== 'earn');
  document.getElementById('tab-buy').classList.toggle('active', m === 'buy');
  document.getElementById('tab-earn').classList.toggle('active', m === 'earn');
}}
function calcBuy() {{
  const frames = +document.getElementById('frames').value;
  const mins = +document.getElementById('mins').value;
  const gbs = +document.getElementById('gbs').value;
  document.getElementById('frames-v').textContent = frames;
  document.getElementById('mins-v').textContent = mins;
  document.getElementById('gbs-v').textContent = gbs;
  const fabrikt = frames * 0.213 + (mins * 6) * 0.004 + gbs * 0.021;
  const legacy = frames * 3.20 + mins * 0.09 + gbs * 0.09;
  const saved = Math.max(0, legacy - fabrikt);
  document.getElementById('save-usd').textContent = '$' + saved.toFixed(0) + ' saved';
  document.getElementById('buy-breakdown').textContent =
    'fabrikt.co estimate: $' + fabrikt.toFixed(2) + ' vs ~$' + legacy.toFixed(2) + ' on legacy cloud/render farms.';
  document.getElementById('cli-snippet').textContent =
    'fabrikt render scene.blend --res 7680x4320 --frames ' + Math.max(1, frames) + ' --max-price ' + (fabrikt + 0.5).toFixed(2);
}}
function calcEarn() {{
  const pcs = +document.getElementById('pcs').value;
  const hrs = +document.getElementById('hrs').value;
  const util = +document.getElementById('util').value / 100;
  document.getElementById('pcs-v').textContent = pcs;
  document.getElementById('hrs-v').textContent = hrs;
  document.getElementById('util-v').textContent = Math.round(util * 100);
  // Conservative 1.8 8K-frame equivalents per active RTX GPU hour * $0.213 * 70% cafe share
  const monthly = pcs * hrs * 30 * util * 1.8 * 0.213 * 0.70;
  document.getElementById('earn-usd').textContent = '~$' + monthly.toFixed(0) + '/mo';
  document.getElementById('earn-breakdown').textContent =
    pcs + ' RTX PCs × ' + hrs + ' idle hrs/day at ' + Math.round(util*100) + '% demand utilization (70% invoiced venue share).';
}}
function shareX(mode) {{
  const txt = mode === 'buy'
    ? 'Just calculated my 8K Blender + video transcode cost on fabrikt.co: ' + document.getElementById('buy-breakdown').textContent + ' No surprise bills (max_price lock).'
    : 'Idle RTX gaming PCs earning 70% share with 3.70 ms eviction on fabrikt.co';
  window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(txt + ' https://fabrikt.co'), '_blank');
}}
calcBuy(); calcEarn();
</script>
</body>
</html>
"""
    (dest / "index.html").write_text(index_html, encoding="utf-8")

    # 2. Programmatic SEO Comparison Pages
    seo_pages: list[str] = ["index.html"]
    for comp in competitors:
        slug = f"fabrikt-vs-{_slugify(comp['name'])}.html"
        weaknesses_li = "".join(f"<li>{w}</li>" for w in comp["weaknesses"])
        guarantees_li = "".join(f"<li>{g}</li>" for g in profile["business_model"]["demand_side"]["guarantees"])
        page_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>fabrikt.co vs {comp['name']} — Pricing, Speed & Verification Breakdown</title>
  <meta name="description" content="Technical comparison of fabrikt studio vs {comp['name']}: $0.213 8K Blender frames, $0.24 10-min video transcoding, max_price caps, SHA-256 receipts, and 70% idle GPU payouts." />
  <style>
    body {{ background:#050702; color:#f9f9f7; font-family:Inter,system-ui,sans-serif; max-width:860px; margin:0 auto; padding:44px 20px; line-height:1.6; }}
    a {{ color:#84cbd8; }}
    .card {{ background:#101113; border:1px solid #23252a; border-radius:8px; padding:22px; margin:20px 0; }}
    h1 {{ font-size:2.4rem; letter-spacing:-0.03em; line-height:1.1; }}
    h2 {{ margin-top:26px; font-size:1.35rem; }}
    ul {{ margin:12px 0 0 20px; color:#d0d6e0; }}
    .cta {{ display:inline-block; margin-top:22px; background:#f9f9f7; color:#050702; padding:12px 22px; border-radius:999px; font-weight:600; text-decoration:none; }}
  </style>
</head>
<body>
  <p><a href="../index.html">← Back to Compute & Earnings Calculator</a></p>
  <h1>fabrikt.co vs {comp['name']}</h1>
  <p style="color:#a9acb2;margin-top:10px;">An engineering comparison for teams evaluating distributed compute, Blender 8K rendering, video transcoding, or monetizing idle GPUs.</p>

  <div class="card">
    <h2>Where teams hit friction with {comp['name']}</h2>
    <ul>{weaknesses_li}</ul>
  </div>

  <div class="card">
    <h2>How fabrikt studio solves it</h2>
    <ul>
      <li><strong>Published unit pricing:</strong> $0.213 per 8K Blender frame (256 samples, 16 tiles), $0.004/10s video transcode, $0.001/10s frame extraction, $0.021/GB SHA-256 verification.</li>
      <li><strong>Two-sided idle compute loop:</strong> Lend idle browser compute (WebGPU) for Burst Credits/Stripe or connect gaming cafe RTX fleets for 70% invoiced revenue with 3.70 ms p99 JobObject eviction.</li>
      {guarantees_li}
    </ul>
  </div>

  <a class="cta" href="https://fabrikt.co/signup?utm_source=seo&utm_medium=vs_page&utm_campaign={_slugify(comp['name'])}">Try fabrikt.co with $100 Welcome Credit</a>
</body>
</html>
"""
        (vs_dir / slug).write_text(page_html, encoding="utf-8")
        seo_pages.append(f"vs/{slug}")

    # 3. sitemap.xml & robots.txt
    urls_xml = "\n".join(f"  <url><loc>https://tools.fabrikt.co/{p}</loc></url>" for p in seo_pages)
    (dest / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls_xml}\n</urlset>\n',
        encoding="utf-8",
    )
    (dest / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://tools.fabrikt.co/sitemap.xml\n", encoding="utf-8")

    return {"site_dir": str(dest), "pages_generated": len(seo_pages), "pages": seo_pages}
