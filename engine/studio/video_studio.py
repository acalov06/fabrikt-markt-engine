from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

from ..config import GENERATED_DIR, ROOT_DIR, SEED_DIR
from .visual_factory import find_headless_browser, _logo_data_uri


def _slide_html(
    tag: str,
    headline: str,
    big_stat: str,
    sub: str,
    accent: str,
    footer_left: str,
    progress_pct: int,
) -> str:
    logo = _logo_data_uri(True)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1080px; height: 1920px; overflow: hidden;
      background: #050702; color: #f9f9f7;
      font-family: "Inter", "Segoe UI", system-ui, sans-serif;
    }}
    .wrap {{
      width: 1080px; height: 1920px; padding: 140px 84px 160px;
      display: flex; flex-direction: column; justify-content: space-between;
      background:
        radial-gradient(circle at 80% 18%, {accent}28, transparent 45%),
        radial-gradient(circle at 18% 82%, #172137b0, transparent 52%),
        #050702;
    }}
    .top {{ display: flex; justify-content: space-between; align-items: center; }}
    .logo {{ height: 42px; }}
    .tag {{
      font-family: "Cascadia Mono", Consolas, monospace; font-size: 22px;
      padding: 12px 22px; border-radius: 999px; background: #1a1b1e;
      border: 1px solid #2a2d34; color: {accent};
    }}
    .center {{ display: flex; flex-direction: column; gap: 38px; }}
    .stat {{
      font-family: "Cascadia Mono", Consolas, monospace; font-size: 136px;
      font-weight: 700; letter-spacing: -0.05em; line-height: 0.95; color: {accent};
    }}
    .hl {{
      font-size: 74px; font-weight: 600; letter-spacing: -0.04em; line-height: 1.05;
    }}
    .sub {{
      font-size: 36px; color: #c4c9d4; line-height: 1.35;
    }}
    .bar-bg {{ height: 14px; background: #172137; border-radius: 999px; overflow: hidden; margin-bottom: 24px; }}
    .bar-fg {{ height: 100%; width: {progress_pct}%; background: {accent}; }}
    .foot {{
      display: flex; justify-content: space-between; font-size: 26px; color: #8a8f98;
      font-family: "Cascadia Mono", Consolas, monospace;
    }}
    </style></head><body><div class="wrap">
      <div class="top">
        <img class="logo" src="{logo}" alt="fabrikt studio" />
        <div class="tag">{tag}</div>
      </div>
      <div class="center">
        <div class="stat">{big_stat}</div>
        <div class="hl">{headline}</div>
        <div class="sub">{sub}</div>
      </div>
      <div>
        <div class="bar-bg"><div class="bar-fg"></div></div>
        <div class="foot"><span>{footer_left}</span><span>fabrikt.co</span></div>
      </div>
    </div></body></html>"""


def scaffold_hyperframes_project(project_dir: Path | None = None) -> Path:
    """Create a contract-compliant editable HyperFrames 9:16 viral short project."""
    proj = project_dir or (GENERATED_DIR / "hyperframes_fabrikt_9x16")
    (proj / "compositions").mkdir(parents=True, exist_ok=True)
    (proj / "assets").mkdir(parents=True, exist_ok=True)

    # Copy seed logo + demo video if present
    logo_src = SEED_DIR / "fabrikt-studio-Ccj6ZuQH.svg"
    if logo_src.exists():
        shutil.copy2(logo_src, proj / "assets" / "logo.svg")
    demo_src = ROOT_DIR / "gemini_generated_video_bae43905_x.mp4"
    if demo_src.exists():
        shutil.copy2(demo_src, proj / "assets" / "demo.mp4")

    index_html = """<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>fabrikt studio — Two-Sided Viral Short (9:16)</title>
  <style>
    :root {
      --bg: #050702;
      --ink: #f9f9f7;
      --cool: #84cbd8;
      --warm: #f0b54f;
      --navy: #172137;
    }
    html, body { margin: 0; padding: 0; background: var(--bg); overflow: hidden; }
    #stage { position: relative; width: 1080px; height: 1920px; background: var(--bg); }
    .clip { position: absolute; inset: 0; }
  </style>
</head>
<body>
  <div id="stage" data-composition-id="root" data-width="1080" data-height="1920" data-fps="30" data-duration="18">
    <div id="scene-hook" class="clip" data-start="0" data-duration="4.5" data-track-index="0" data-track-kind="graphics" data-src="compositions/scene-hook.html"></div>
    <div id="scene-supply" class="clip" data-start="4.5" data-duration="4.5" data-track-index="0" data-track-kind="graphics" data-src="compositions/scene-supply.html"></div>
    <div id="scene-demand" class="clip" data-start="9.0" data-duration="4.5" data-track-index="0" data-track-kind="graphics" data-src="compositions/scene-demand.html"></div>
    <div id="scene-cta" class="clip" data-start="13.5" data-duration="4.5" data-track-index="0" data-track-kind="graphics" data-src="compositions/scene-cta.html"></div>
  </div>
</body>
</html>
"""
    (proj / "index.html").write_text(index_html, encoding="utf-8")

    scenes = [
        ("scene-hook", "16h/DAY", "Your RTX GPU sits idle while studios pay $5/frame.", "Two broken sides of compute. One distributed API.", "#84cbd8"),
        ("scene-supply", "3.70 ms", "Lend idle PC power. Instant pause when you sit down.", "Browser tab -> Burst Credits or Stripe. Gaming cafes -> 70% invoiced share.", "#f0b54f"),
        ("scene-demand", "$0.213", "8K Blender frame split across 16 verified tiles.", "10-min video transcode: $0.24. Hard max_price lock. SHA-256 receipt.", "#84cbd8"),
        ("scene-cta", "fabrikt.co", "Your computer, multiplied.", "Start with $100 Welcome Credit or open /node to earn.", "#f9f9f7"),
    ]
    for sid, stat, hl, sub, accent in scenes:
        tpl = f"""<template>
  <style>
    #root {{
      width: 1080px; height: 1920px; background: #050702; color: #f9f9f7;
      font-family: system-ui, sans-serif; display: flex; flex-direction: column;
      justify-content: center; padding: 120px 90px; box-sizing: border-box;
    }}
    .stat {{ font-family: monospace; font-size: 132px; font-weight: 700; color: {accent}; letter-spacing: -0.04em; }}
    .hl {{ font-size: 72px; font-weight: 600; line-height: 1.06; margin-top: 28px; }}
    .sub {{ font-size: 36px; color: #a9acb2; line-height: 1.35; margin-top: 28px; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-duration="4.5">
    <div class="stat" data-var-text="{sid}_stat">{stat}</div>
    <div class="hl" data-var-text="{sid}_hl">{hl}</div>
    <div class="sub" data-var-text="{sid}_sub">{sub}</div>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    if (window.gsap) {{
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo(".stat", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }}, 0)
        .fromTo(".hl", {{ y: 30, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }}, 0.2)
        .fromTo(".sub", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, 0.45);
      window.__timelines["{sid}"] = tl;
    }}
  </script>
</template>
"""
        (proj / "compositions" / f"{sid}.html").write_text(tpl, encoding="utf-8")
    return proj


def render_viral_short_mp4(out_dir: Path | None = None) -> dict[str, str]:
    """Zero-cost deterministic MP4 generator using Headless Chrome slides + FFmpeg."""
    target = out_dir or (GENERATED_DIR / "videos")
    slides_dir = target / "slides_9x16"
    slides_dir.mkdir(parents=True, exist_ok=True)
    browser = find_headless_browser()

    slides = [
        ("01_hook", "IDLE COMPUTE GAP", "Your GPU sleeps 16h/day while creators pay $5/frame.", "16h/DAY", "Idle home PCs & locked cafe RTX rigs waste millions of compute hours.", "#84cbd8", "01 / 04 · THE PROBLEM", 25),
        ("02_supply", "EARN FROM IDLE PC", "Lend idle power. Pause in 3.70 ms when you return.", "70% PAY", "Browser tab -> Burst Credits or Stripe. Gaming cafes -> 70% invoice revenue, zero anti-cheat hooks.", "#f0b54f", "02 / 04 · SUPPLY SIDE", 50),
        ("03_demand", "DISTRIBUTED API", "8K Blender frame split into 16 verified tiles.", "$0.213", "10-min video transcode for $0.24. Hard max_price cap. Offline SHA-256 + Ed25519 receipt.", "#84cbd8", "03 / 04 · DEMAND SIDE", 75),
        ("04_cta", "YOUR COMPUTER, MULTIPLIED", "Burn $100 Welcome Credit or earn on /node.", "fabrikt.co", "Zero crypto tokens. Blender Add-on, CLI & Claude MCP v2.0 ready today.", "#f9f9f7", "04 / 04 · START NOW", 100),
    ]

    pngs: list[Path] = []
    for name, tag, hl, stat, sub, accent, foot, pct in slides:
        hp = slides_dir / f"{name}.html"
        pp = slides_dir / f"{name}.png"
        hp.write_text(_slide_html(tag, hl, stat, sub, accent, foot, pct), encoding="utf-8")
        subprocess.run(
            [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=1080,1920",
                f"--screenshot={pp}",
                hp.as_uri(),
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
        pngs.append(pp)

    # Assemble kinetic-zoom 16-second 9:16 vertical short with FFmpeg + subtle synthesized pulse audio
    out_mp4 = target / "fabrikt_viral_short_9x16.mp4"
    # Build filtergraph with smooth crossfade (xfade) between the 4 high-res cards
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", "4.5", "-i", str(pngs[0]),
        "-loop", "1", "-t", "4.5", "-i", str(pngs[1]),
        "-loop", "1", "-t", "4.5", "-i", str(pngs[2]),
        "-loop", "1", "-t", "4.5", "-i", str(pngs[3]),
        "-f", "lavfi", "-t", "16.5", "-i", "sine=frequency=110:sample_rate=44100",
        "-filter_complex",
        (
            "[0:v]fps=30,scale=1080:1920,format=yuv420p[v0];"
            "[1:v]fps=30,scale=1080:1920,format=yuv420p[v1];"
            "[2:v]fps=30,scale=1080:1920,format=yuv420p[v2];"
            "[3:v]fps=30,scale=1080:1920,format=yuv420p[v3];"
            "[v0][v1]xfade=transition=slideleft:duration=0.5:offset=4.0[x1];"
            "[x1][v2]xfade=transition=slideleft:duration=0.5:offset=8.0[x2];"
            "[x2][v3]xfade=transition=fade:duration=0.5:offset=12.0[vout];"
            "[4:a]volume=0.03,afade=t=in:st=0:d=0.6,afade=t=out:st=15.5:d=1.0[aout]"
        ),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        str(out_mp4),
    ]
    subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=True)

    # Also build a remixed 16:9 viral cut combining user's seed demo video + end CTA card
    seed_video = ROOT_DIR / "gemini_generated_video_bae43905_x.mp4"
    remix_mp4 = target / "fabrikt_demo_viral_16x9.mp4"
    result: dict[str, str] = {
        "hyperframes_project": str(scaffold_hyperframes_project()),
        "vertical_short_9x16": str(out_mp4),
    }
    if seed_video.exists():
        # Overlay crisp two-sided value prop lower-third directly onto the user's seed demo
        cmd_remix = [
            "ffmpeg", "-y",
            "-i", str(seed_video),
            "-vf", (
                "scale=1280:720:force_original_aspect_ratio=decrease,"
                "pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=#050702,"
                "drawbox=x=0:y=636:w=1280:h=84:color=#050702@0.82:t=fill,"
                "drawtext=text='fabrikt.co  |  8K Blender $0.213  |  10m Video $0.24  |  Lend Idle PC -> Earn 70%/Stripe':"
                "fontcolor=#f9f9f7:fontsize=24:x=(w-text_w)/2:y=666"
            ),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20",
            "-c:a", "copy",
            str(remix_mp4),
        ]
        res = subprocess.run(cmd_remix, capture_output=True, text=True, timeout=60)
        if res.returncode == 0 and remix_mp4.exists():
            result["demo_remix_16x9"] = str(remix_mp4)
    return result
