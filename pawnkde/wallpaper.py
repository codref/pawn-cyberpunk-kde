"""PawnGrid wallpaper: 28px neon grid, scanlines, radial vignette, faint brand mark."""
from __future__ import annotations

import json
import shutil
import subprocess

from .common import Out

SIZES = [(1920, 1080), (2560, 1440), (3840, 2160), (1920, 1200), (2560, 1600)]


def svg(t: dict, w: int, h: int, scale: float = 1.0, mark: bool = True) -> str:
    s = t["dark"]["surface"]
    neon = t["dark"]["accent"]["neon"]
    hot = t["dark"]["accent"]["hot"]
    tex = t["texture"]
    g = tex["grid_size"] * scale
    sp = tex["scanline_period"] * scale
    mono = t["type"]["mono"]
    fs = round(h * 0.022)
    mark_svg = ""
    if mark:
        x, y = round(w * 0.06), round(h * 0.9)
        mark_svg = f"""
  <g font-family="{mono}, monospace" font-size="{fs}" letter-spacing="{fs * t['type']['brand_tracking_em']:.1f}" opacity="0.55">
    <text x="{x}" y="{y}" fill="{hot}">//</text>
    <text x="{x + fs * 2.2:.0f}" y="{y}" fill="{neon}" filter="url(#glow)">PAWN</text>
  </g>
  <rect x="{x}" y="{y + fs * 0.6:.0f}" width="{fs * 9:.0f}" height="{max(1, round(2 * scale))}" fill="url(#rule)" opacity="0.7"/>"""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <radialGradient id="base" cx="50%" cy="42%" r="75%">
      <stop offset="0" stop-color="{s['panel']}"/>
      <stop offset="0.55" stop-color="{s['page']}"/>
      <stop offset="1" stop-color="{s['void']}"/>
    </radialGradient>
    <pattern id="grid" width="{g}" height="{g}" patternUnits="userSpaceOnUse">
      <path d="M {g} 0 L 0 0 0 {g}" fill="none" stroke="{neon}" stroke-opacity="{tex['grid_alpha_dark'] * 2.2:.3f}" stroke-width="{scale:g}"/>
    </pattern>
    <pattern id="scan" width="{sp}" height="{sp}" patternUnits="userSpaceOnUse">
      <rect width="{sp}" height="{scale:g}" fill="#000" fill-opacity="{tex['scanline_alpha'] * 4:.2f}"/>
    </pattern>
    <radialGradient id="vignette" cx="50%" cy="50%" r="72%">
      <stop offset="0.6" stop-color="#000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity="0.65"/>
    </radialGradient>
    <radialGradient id="haze" cx="78%" cy="18%" r="45%">
      <stop offset="0" stop-color="{hot}" stop-opacity="0.07"/>
      <stop offset="1" stop-color="{hot}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="haze2" cx="15%" cy="85%" r="50%">
      <stop offset="0" stop-color="{neon}" stop-opacity="0.06"/>
      <stop offset="1" stop-color="{neon}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rule" x1="0" x2="1">
      <stop offset="0" stop-color="{neon}"/>
      <stop offset="1" stop-color="{neon}" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
      <feGaussianBlur stdDeviation="{3 * scale:g}" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect width="100%" height="100%" fill="url(#base)"/>
  <rect width="100%" height="100%" fill="url(#haze)"/>
  <rect width="100%" height="100%" fill="url(#haze2)"/>
  <rect width="100%" height="100%" fill="url(#grid)"/>
  <rect width="100%" height="100%" fill="url(#scan)"/>
  <rect width="100%" height="100%" fill="url(#vignette)"/>{mark_svg}
</svg>
"""


def render(svg_path, png_path, w: int, h: int) -> bool:
    exe = shutil.which("rsvg-convert")
    if not exe:
        return False
    subprocess.run([exe, "-w", str(w), "-h", str(h), "-o", str(png_path), str(svg_path)], check=True)
    return True


def build(t: dict, out: Out) -> None:
    base = "wallpapers/PawnGrid"
    meta = {
        "KPlugin": {
            "Id": "PawnGrid",
            "Name": "Pawn Grid",
            "Description": "Neon grid, scanlines and vignette from the Pawn Cyberpunk style",
            "License": "MIT",
            "Authors": [{"Name": "Pawn"}],
        }
    }
    out.write(f"{base}/metadata.json", json.dumps(meta, indent=2) + "\n")
    for w, h in SIZES:
        scale = h / 1080
        src = out.write(f"{base}/contents/images/{w}x{h}.svg", svg(t, w, h, scale))
        png = src.with_suffix(".png")
        if render(src, png, w, h):
            src.unlink()
            out.written.remove(src)
            out.written.append(png)
    shot = out.write(f"{base}/contents/screenshot.svg", svg(t, 400, 250, 250 / 1080 * 1.6, mark=True))
    png = shot.with_suffix(".png")
    if render(shot, png, 400, 250):
        shot.unlink()
        out.written.remove(shot)
        out.written.append(png)
