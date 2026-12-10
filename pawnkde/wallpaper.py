"""PawnGrid wallpaper: 28px neon grid, scanlines, radial vignette, faint brand mark."""
from __future__ import annotations

import json
import shutil
import subprocess

from .common import Out, names, rgb

SIZES = [(1920, 1080), (2560, 1440), (3840, 2160), (1920, 1200), (2560, 1600)]


def gradient_map(t: dict, steps: int = 17) -> dict[str, str]:
    """feComponentTransfer tables mapping luminance onto the Pawn ramp:
    void -> page -> deep cyan fill -> neon -> near white."""
    s, a = t["dark"]["surface"], t["dark"]["accent"]
    fill_hex = t["dark"]["fill"]["primary"]
    stops = [(0.0, s["void"]), (0.1, s["page"]), (0.5, fill_hex), (0.85, a["neon"]), (1.0, "#e9fbff")]
    tables: dict[str, list[str]] = {"R": [], "G": [], "B": []}
    for i in range(steps):
        x = i / (steps - 1)
        for (x0, c0), (x1, c1) in zip(stops, stops[1:]):
            if x0 <= x <= x1:
                f = (x - x0) / (x1 - x0)
                c = [(p + (q - p) * f) / 255 for p, q in zip(rgb(c0), rgb(c1))]
                break
        for ch, v in zip("RGB", c):
            tables[ch].append(f"{v:.3f}")
    return {k: " ".join(v) for k, v in tables.items()}


def photo_layer(t: dict, href: str, strength: float) -> tuple[str, str]:
    """(defs, body) that grade an image into the Pawn palette.

    The image is gradient-mapped through the cyan ramp, then `strength` of
    that is mixed over the original (1 = pure duotone, 0 = untouched)."""
    tb = gradient_map(t)
    k = max(0.0, min(1.0, strength))
    defs = f"""
    <filter id="grade" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feColorMatrix in="SourceGraphic" type="matrix" result="lum"
        values="0.2126 0.7152 0.0722 0 0  0.2126 0.7152 0.0722 0 0  0.2126 0.7152 0.0722 0 0  0 0 0 1 0"/>
      <feComponentTransfer in="lum" result="mapped">
        <feFuncR type="table" tableValues="{tb['R']}"/>
        <feFuncG type="table" tableValues="{tb['G']}"/>
        <feFuncB type="table" tableValues="{tb['B']}"/>
      </feComponentTransfer>
      <feComposite in="mapped" in2="SourceGraphic" operator="arithmetic" k1="0" k2="{k:.3f}" k3="{1 - k:.3f}" k4="0"/>
    </filter>"""
    body = f"""
  <image href="{href}" x="0" y="0" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" filter="url(#grade)"/>"""
    return defs, body


def svg(t: dict, w: int, h: int, scale: float = 1.0, mark: bool = True,
        photo: str | None = None, strength: float = 0.85) -> str:
    """The PawnGrid wallpaper; with `photo` (an image href, e.g. a data: URI)
    the grid, scanlines, vignette and mark are laid over that image instead."""
    s = t["dark"]["surface"]
    neon = t["dark"]["accent"]["neon"]
    hot = t["dark"]["accent"]["hot"]
    tex = t["texture"]
    g = tex["grid_size"] * scale
    sp = tex["scanline_period"] * scale
    mono = t["type"]["mono"]
    photo_defs, photo_body = photo_layer(t, photo, strength) if photo else ("", "")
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
    </filter>{photo_defs}
  </defs>
  {photo_body or '<rect width="100%" height="100%" fill="url(#base)"/>'}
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
    n = names(t)
    base = f"wallpapers/{n.grid}"
    meta = {
        "KPlugin": {
            "Id": n.grid,
            "Name": n.grid_title,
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
