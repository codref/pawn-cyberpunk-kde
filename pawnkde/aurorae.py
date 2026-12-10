"""Aurorae window decoration `PawnCyberpunk`.

The decoration is drawn as one composite (glow padding, title bar with a
notched top-right corner, hairline frame, title rule) and clipped into the 9
tiles Aurorae stretches. Tiles sit at their natural positions, so gradients
use global coordinates and line up across tile seams.

The right column is as wide as the notch; its inner part sits under the
client window and is never seen.
"""
from __future__ import annotations

import json

from .common import Out, kde, mix, names
from .plasma import svgz
from .svgframe import _n



def _clip(x: float, y: float, w: float, h: float, tile: tuple[float, float, float, float]) -> tuple | None:
    tx, ty, tw, th = tile
    x0, y0 = max(x, tx), max(y, ty)
    x1, y1 = min(x + w, tx + tw), min(y + h, ty + th)
    if x1 - x0 <= 0 or y1 - y0 <= 0:
        return None
    return x0, y0, x1 - x0, y1 - y0


def decoration(t: dict, prefix: str, active: bool, maximized: bool, defs: list[str]) -> str:
    d = t["dark"]
    s = d["surface"]
    neon = d["accent"]["neon"]
    steel = t["swatch"]["dark"]["steel"]

    P = 0 if maximized else 14  # glow padding
    B = 0 if maximized else 2  # visible border
    L = 1 if maximized else B
    N = 0 if maximized else 10  # notch
    R = 1 if maximized else N
    T = 28  # title edge + title + edge
    M = 8  # stretched middle
    W = P + L + M + R + P
    H = P + T + M + (0 if maximized else B) + P
    cols = [0, P + L, P + L + M, W]
    rows = [0, P + T, P + T + M, H]
    names = [["topleft", "top", "topright"], ["left", "center", "right"], ["bottomleft", "bottom", "bottomright"]]

    fx, fy, fw, fh = P, P, L + M + R, T + M + (0 if maximized else B)
    line = neon if active else steel
    line_a = 0.85 if active else 0.35
    rule_a = 0.35 if active else 0.15
    title_bg = s["page"] if active else s["panel"]
    gid = f"{prefix}-g"

    rects: list[tuple[tuple, str]] = []  # (x,y,w,h), paint attrs
    if P:
        glow_a = 0.32 if active else 0.0
        shadow_a = 0.55 if active else 0.4
        # neon glow over a soft black drop shadow
        for name, color, a in ((f"{gid}-sh", "#000000", shadow_a), (f"{gid}-gl", neon, glow_a)):
            if a == 0:
                continue
            defs.append(
                f'<linearGradient id="{name}-v" x1="0" y1="1" x2="0" y2="0">'
                f'<stop offset="0" stop-color="{color}" stop-opacity="{a}"/>'
                f'<stop offset="0.4" stop-color="{color}" stop-opacity="{_n(a * 0.3)}"/>'
                f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
            )
            defs.append(
                f'<linearGradient id="{name}-vd" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{color}" stop-opacity="{a}"/>'
                f'<stop offset="0.4" stop-color="{color}" stop-opacity="{_n(a * 0.3)}"/>'
                f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
            )
            defs.append(
                f'<linearGradient id="{name}-h" x1="1" y1="0" x2="0" y2="0">'
                f'<stop offset="0" stop-color="{color}" stop-opacity="{a}"/>'
                f'<stop offset="0.4" stop-color="{color}" stop-opacity="{_n(a * 0.3)}"/>'
                f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
            )
            defs.append(
                f'<linearGradient id="{name}-hr" x1="0" y1="0" x2="1" y2="0">'
                f'<stop offset="0" stop-color="{color}" stop-opacity="{a}"/>'
                f'<stop offset="0.4" stop-color="{color}" stop-opacity="{_n(a * 0.3)}"/>'
                f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
            )
            for cx, cy in ((fx, fy), (fx + fw, fy), (fx, fy + fh), (fx + fw, fy + fh)):
                rid = f"{name}-r{int(cx)}-{int(cy)}"
                defs.append(
                    f'<radialGradient id="{rid}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{P}">'
                    f'<stop offset="0" stop-color="{color}" stop-opacity="{a}"/>'
                    f'<stop offset="0.4" stop-color="{color}" stop-opacity="{_n(a * 0.3)}"/>'
                    f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
                )
                rects.append(((cx - P if cx == fx else cx, cy - P if cy == fy else cy, P, P), f'fill="url(#{rid})"'))
            # edges: each rect is split across tiles; objectBoundingBox gradients
            # are per-piece, which is fine because they only vary across depth.
            rects.append(((fx, 0, fw, P), f'fill="url(#{name}-v)"'))
            rects.append(((fx, fy + fh, fw, P), f'fill="url(#{name}-vd)"'))
            rects.append(((0, fy, P, fh), f'fill="url(#{name}-h)"'))
            rects.append(((fx + fw, fy, P, fh), f'fill="url(#{name}-hr)"'))

    # frame body (title bar + borders); the notch corner is drawn separately
    body = f'fill="{title_bg}"'
    rects.append(((fx, fy, fw - N, fh), body))
    rects.append(((fx + fw - N, fy + N, N, fh - N), body))
    # hairlines (outer), minus the notch
    hl = f'fill="{line}" fill-opacity="{line_a}"'
    if not maximized:
        rects.append(((fx, fy, fw - N, 1), hl))
        rects.append(((fx, fy + 1, 1, fh - 1), hl))
        rects.append(((fx + fw - 1, fy + N, 1, fh - N - 1), hl))
        rects.append(((fx + 1, fy + fh - 1, fw - 2, 1), hl))
    # title rule under the title bar, like the portal header
    rects.append(((fx + (1 if not maximized else 0), fy + T - 1, fw - (2 if not maximized else 0), 1),
                  f'fill="{neon if active else steel}" fill-opacity="{rule_a}"'))

    out: list[str] = []
    for ri in range(3):
        for ci in range(3):
            tile = (cols[ci], rows[ri], cols[ci + 1] - cols[ci], rows[ri + 1] - rows[ri])
            parts = [
                f'<rect x="{_n(tile[0])}" y="{_n(tile[1])}" width="{_n(tile[2])}" height="{_n(tile[3])}" '
                f'fill="#000000" fill-opacity="0.004"/>'
            ]
            for geom, paint in rects:
                c = _clip(*geom, tile)
                if c:
                    parts.append(f'<rect x="{_n(c[0])}" y="{_n(c[1])}" width="{_n(c[2])}" height="{_n(c[3])}" {paint}/>')
            if names[ri][ci] == "topright" and N:
                x0, y0 = fx + fw - N, fy
                parts.append(
                    f'<polygon points="{x0},{y0} {x0},{y0 + N} {x0 + N},{y0 + N}" {body}/>'
                )
                if not maximized:
                    parts.append(
                        f'<polygon points="{x0},{y0} {x0 + 1.4},{y0} {x0 + N},{_n(y0 + N - 1.4)} {x0 + N},{y0 + N}" {hl}/>'
                    )
            out.append(f'<g id="{prefix}-{names[ri][ci]}">{"".join(parts)}</g>')
    return "".join(out), W, H


GLYPHS = {
    "close": "M7,6 L15,14 M15,6 L7,14",
    "maximize": "M6.5,5.5 H13.5 L15.5,7.5 V14.5 H6.5 Z",
    "restore": "M6.5,8.5 H12.5 V14.5 H6.5 Z M9.5,8.5 V5.5 H15.5 V11.5 H12.5",
    "minimize": "M6,13.5 H16",
    "alldesktops": "M11,7.5 A2.5,2.5 0 1 1 10.99,7.5 Z",
    "keepabove": "M7,12 L11,8 L15,12",
    "keepbelow": "M7,8 L11,12 L15,8",
    "shade": "M6,7.5 H16 M7,12 L11,15 L15,12",
    "help": "M8.5,8 C8.5,4.5 13.5,4.5 13.5,8 C13.5,10 11,10 11,12.5 M11,14.6 V15.2",
}


def button(t: dict, kind: str, w: int, h: int) -> str:
    d = t["dark"]
    neon, hot = d["accent"]["neon"], d["accent"]["hot"]
    steel = t["swatch"]["dark"]["steel"]
    text = d["ink"]["text"]
    accent = hot if kind == "close" else neon
    glyph = GLYPHS[kind]
    ox = (w - 22) / 2
    oy = (h - 20) / 2

    def state(sid: str, stroke: str, sa: float, bg: str | None, ba: float, border: float) -> str:
        parts = [f'<rect x="0" y="0" width="{w}" height="{h}" fill="#000" fill-opacity="0.004"/>']
        if bg:
            # notched chip behind the glyph
            n = 4
            parts.append(
                f'<polygon points="1,1 {w - 1 - n},1 {w - 1},{1 + n} {w - 1},{h - 1} 1,{h - 1}" '
                f'fill="{bg}" fill-opacity="{ba}" stroke="{bg}" stroke-opacity="{border}" stroke-width="1"/>'
            )
        parts.append(
            f'<path transform="translate({_n(ox)},{_n(oy)})" d="{glyph}" fill="none" stroke="{stroke}" '
            f'stroke-opacity="{sa}" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter"/>'
        )
        return f'<g id="{sid}">{"".join(parts)}</g>'

    states = [
        state("active-center", accent if kind == "close" else text, 0.9, None, 0, 0),
        state("hover-center", accent, 1, accent, 0.18, 0.8),
        state("pressed-center", accent, 1, accent, 0.34, 1),
        state("inactive-center", steel, 0.7, None, 0, 0),
        state("deactivated-center", steel, 0.3, None, 0, 0),
    ]
    # Each state is its own block so their bounds do not overlap.
    body = "".join(f'<g transform="translate({i * (w + 4)},0)">{s}</g>' for i, s in enumerate(states))
    total = len(states) * (w + 4)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="{h}" viewBox="0 0 {total} {h}">'
        f"{body}</svg>\n"
    )


def build(t: dict, out: Out) -> None:
    NAME = names(t).camel
    base = f"aurorae/themes/{NAME}"
    defs: list[str] = []
    blocks = []
    y = 0
    width = 0
    for prefix, active, maxed in (
        ("decoration", True, False),
        ("decoration-inactive", False, False),
        ("decoration-maximized", True, True),
        ("decoration-maximized-inactive", False, True),
    ):
        body, w, h = decoration(t, prefix, active, maxed, defs)
        blocks.append(f'<g transform="translate(0,{y})">{body}</g>')
        y += h + 10
        width = max(width, w)
    # Groups with transforms would shift userSpaceOnUse gradients for later
    # blocks; radial ids embed coordinates, and each block's own coordinates
    # are local to its translated group, so they line up.
    svg = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{y}" viewBox="0 0 {width} {y}">'
        f"<defs>{''.join(dict.fromkeys(defs))}</defs>{''.join(blocks)}</svg>\n"
    )
    out.write(f"{base}/decoration.svgz", svgz(svg))

    bw, bh = 24, 22
    for kind in GLYPHS:
        out.write(f"{base}/{kind}.svgz", svgz(button(t, kind, bw, bh)))

    d = t["dark"]
    title_on = d["ink"]["header_text"]
    title_off = mix(d["ink"]["muted"], d["surface"]["panel"], d["ink"]["muted_alpha"])
    rc = f"""[General]
ActiveTextColor={kde(title_on)}
InactiveTextColor={kde(title_off)}
TitleAlignment=Left
TitleVerticalAlignment=Center
Animation=120
UseTextShadow=false
Shadow=true
HaloActive=false
HaloInactive=false
DecorationPosition=0

[Layout]
BorderLeft=2
BorderRight=2
BorderBottom=2
TitleEdgeTop=3
TitleEdgeBottom=3
TitleEdgeLeft=10
TitleEdgeRight=8
TitleEdgeTopMaximized=3
TitleEdgeBottomMaximized=3
TitleEdgeLeftMaximized=8
TitleEdgeRightMaximized=6
TitleBorderLeft=10
TitleBorderRight=10
TitleHeight=22
ButtonWidth={bw}
ButtonHeight={bh}
ButtonSpacing=2
ButtonMarginTop=0
ExplicitButtonSpacer=10
PaddingTop=14
PaddingBottom=14
PaddingLeft=14
PaddingRight=14
"""
    out.write(f"{base}/{NAME}rc", rc)
    meta = {
        "KPlugin": {
            "Id": NAME,
            "Name": names(t).title,
            "Description": "Neon hairline frame with a notched corner and a soft glow",
            "License": "MIT",
            "Authors": [{"Name": "Pawn"}],
        },
        "X-Plasma-API": "declarativeappletscript",
    }
    out.write(f"{base}/metadata.json", json.dumps(meta, indent=2) + "\n")
    out.write(
        f"{base}/metadata.desktop",
        f"[Desktop Entry]\nName={names(t).title}\nComment=Neon hairline frame with a notched corner and a soft glow\n"
        f"X-KDE-PluginInfo-Name={NAME}\nX-KDE-PluginInfo-Version=0.1\nX-KDE-PluginInfo-License=MIT\n"
        "X-KDE-PluginInfo-EnabledByDefault=true\n",
    )
