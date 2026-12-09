"""9-slice SVG frame generator shared by the Plasma theme, Aurorae and Kvantum.

Everything is drawn with plain rects, polygons and gradients so QtSvg (SVG Tiny
1.2: no filters, clip paths or patterns) renders it the same as a browser.

A frame is drawn once in canonical orientation (top edge / top-left corner)
and mirrored with matrix transforms for the other edges and corners, so a
notch, hairline or accent bar looks identical on every side.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

SIDES = ("top", "right", "bottom", "left")
CORNERS = ("topleft", "topright", "bottomright", "bottomleft")
# corner -> (horizontal side it touches, vertical side it touches)
CORNER_SIDES = {
    "topleft": ("top", "left"),
    "topright": ("top", "right"),
    "bottomright": ("bottom", "right"),
    "bottomleft": ("bottom", "left"),
}


def _n(v: float) -> str:
    return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


@dataclass
class Paint:
    color: str
    opacity: float = 1.0

    def fill(self) -> str:
        return f'fill="{self.color}"' + (f' fill-opacity="{_n(self.opacity)}"' if self.opacity < 1 else "")


@dataclass
class Frame:
    """One 9-slice frame. Sizes in px at 1x."""

    corner: int = 8
    mid: int = 4
    fill: Paint | None = None
    border: Paint | None = None
    border_width: float = 1
    notch: int = 0
    notched: tuple[str, ...] = ("topright",)
    # side -> (paint, width): solid bar drawn inside the frame along that side
    accents: dict[str, tuple[Paint, float]] = field(default_factory=dict)
    # content margins per side (hint-*-margin); None -> no hint elements
    margins: dict[str, float] | None = None
    # glow/shadow outside the frame
    glow: Paint | None = None
    glow_size: int = 0
    glow_hint_prefix: str = "shadow-"  # Plasma: shadow-*, Kvantum: unused
    # bounding-box marker so empty tiles still have a size
    marker_opacity: float = 0.004


@dataclass
class Sheet:
    """Accumulates frames into one SVG document, stacking them vertically."""

    defs: list[str] = field(default_factory=list)
    body: list[str] = field(default_factory=list)
    width: int = 0
    y: int = 0
    gap: int = 12
    _grad_ids: set[str] = field(default_factory=set)

    def add_raw(self, svg: str, w: int, h: int) -> tuple[int, int]:
        x, y = 0, self.y
        self.body.append(f'<g transform="translate(0,{y})">{svg}</g>')
        self.y += h + self.gap
        self.width = max(self.width, w)
        return x, y

    def gradient(self, gid: str, svg: str) -> str:
        if gid not in self._grad_ids:
            self._grad_ids.add(gid)
            self.defs.append(svg)
        return gid

    def render(self) -> str:
        h = max(self.y, 1)
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.width}" height="{h}" viewBox="0 0 {self.width} {h}" version="1.1">\n'
            f"<defs>{''.join(self.defs)}</defs>\n" + "\n".join(self.body) + "\n</svg>\n"
        )


def _marker(w: float, h: float, f: Frame) -> str:
    color = f.fill.color if f.fill else "#000000"
    return f'<rect x="0" y="0" width="{_n(w)}" height="{_n(h)}" fill="{color}" fill-opacity="{_n(f.marker_opacity)}"/>'


def _edge(f: Frame, side: str, length: float) -> str:
    """Canonical top edge tile: `length` wide, `corner` deep, outer edge at y=0."""
    c, bw = f.corner, f.border_width
    parts = [_marker(length, c, f)]
    if f.fill:
        parts.append(f'<rect x="0" y="0" width="{_n(length)}" height="{c}" {f.fill.fill()}/>')
    if f.border:
        parts.append(f'<rect x="0" y="0" width="{_n(length)}" height="{_n(bw)}" {f.border.fill()}/>')
    if side in f.accents:
        paint, aw = f.accents[side]
        parts.append(f'<rect x="0" y="0" width="{_n(length)}" height="{_n(aw)}" {paint.fill()}/>')
    return "".join(parts)


def _corner(f: Frame, corner: str) -> str:
    """Canonical top-left corner: outer edges at y=0 (horizontal) and x=0 (vertical)."""
    c, bw = f.corner, f.border_width
    n = f.notch if corner in f.notched else 0
    h_side, v_side = CORNER_SIDES[corner]
    parts = [_marker(c, c, f)]
    if f.fill:
        if n:
            parts.append(f'<polygon points="{n},0 {c},0 {c},{c} 0,{c} 0,{n}" {f.fill.fill()}/>')
        else:
            parts.append(f'<rect x="0" y="0" width="{c}" height="{c}" {f.fill.fill()}/>')
    if f.border:
        # Pieces must not overlap, or translucent borders double up at joins.
        if n:
            d = bw * 1.4142
            # diagonal hairline: a thin parallelogram along the cut, ending where
            # the straight edges begin
            parts.append(
                f'<polygon points="{n},0 {_n(n + d)},0 {_n(bw)},{_n(n + d - bw)} {_n(bw)},{_n(n + d)} 0,{_n(n + d)} 0,{n}" '
                f'{f.border.fill()}/>'
            )
            parts.append(f'<rect x="{_n(n + d)}" y="0" width="{_n(c - n - d)}" height="{_n(bw)}" {f.border.fill()}/>')
            parts.append(f'<rect x="0" y="{_n(n + d)}" width="{_n(bw)}" height="{_n(c - n - d)}" {f.border.fill()}/>')
        else:
            parts.append(f'<rect x="0" y="0" width="{c}" height="{_n(bw)}" {f.border.fill()}/>')
            parts.append(f'<rect x="0" y="{_n(bw)}" width="{_n(bw)}" height="{_n(c - bw)}" {f.border.fill()}/>')
    for side, axis in ((h_side, "h"), (v_side, "v")):
        if side in f.accents:
            paint, aw = f.accents[side]
            if axis == "h":
                parts.append(f'<rect x="{n}" y="0" width="{_n(c - n)}" height="{_n(aw)}" {paint.fill()}/>')
            else:
                parts.append(f'<rect x="0" y="{n}" width="{_n(aw)}" height="{_n(c - n)}" {paint.fill()}/>')
    return "".join(parts)


# transforms mapping the canonical tile into place; (x, y) is the tile origin
def _edge_tf(side: str, x: float, y: float, c: float, m: float) -> str:
    return {
        "top": f"matrix(1,0,0,1,{_n(x)},{_n(y)})",
        "bottom": f"matrix(1,0,0,-1,{_n(x)},{_n(y + c)})",
        "left": f"matrix(0,1,1,0,{_n(x)},{_n(y)})",
        "right": f"matrix(0,1,-1,0,{_n(x + c)},{_n(y)})",
    }[side]


def _corner_tf(corner: str, x: float, y: float, c: float) -> str:
    return {
        "topleft": f"matrix(1,0,0,1,{_n(x)},{_n(y)})",
        "topright": f"matrix(-1,0,0,1,{_n(x + c)},{_n(y)})",
        "bottomleft": f"matrix(1,0,0,-1,{_n(x)},{_n(y + c)})",
        "bottomright": f"matrix(-1,0,0,-1,{_n(x + c)},{_n(y + c)})",
    }[corner]


def plasma_names(prefix: str) -> Callable[[str], str]:
    """Plasma/Aurorae naming: `{prefix}-topleft`, ..., `{prefix}-center`."""
    return lambda part: f"{prefix}-{part}" if prefix else part


def kvantum_names(prefix: str) -> Callable[[str], str]:
    """Kvantum naming: interior is `{prefix}`, edges `{prefix}-top`, ..."""
    return lambda part: prefix if part == "center" else f"{prefix}-{part}"


def add_frame(sheet: Sheet, f: Frame, name: Callable[[str], str], hints: bool = True) -> None:
    """Lay out one frame (plus its glow) as a block in the sheet."""
    c, m = f.corner, f.mid
    s = f.glow_size if f.glow else 0
    pad = s
    block: list[str] = []
    # frame tiles, origin at (pad, pad)
    ox, oy = pad, pad
    pos = {
        "topleft": (ox, oy),
        "top": (ox + c, oy),
        "topright": (ox + c + m, oy),
        "left": (ox, oy + c),
        "center": (ox + c, oy + c),
        "right": (ox + c + m, oy + c),
        "bottomleft": (ox, oy + c + m),
        "bottom": (ox + c, oy + c + m),
        "bottomright": (ox + c + m, oy + c + m),
    }
    for corner in CORNERS:
        x, y = pos[corner]
        block.append(f'<g id="{name(corner)}" transform="{_corner_tf(corner, x, y, c)}">{_corner(f, corner)}</g>')
    for side in SIDES:
        x, y = pos[side]
        block.append(f'<g id="{name(side)}" transform="{_edge_tf(side, x, y, c, m)}">{_edge(f, side, m)}</g>')
    x, y = pos["center"]
    center = _marker(m, m, f) + (f'<rect x="0" y="0" width="{m}" height="{m}" {f.fill.fill()}/>' if f.fill else "")
    block.append(f'<g id="{name("center")}" transform="translate({x},{y})">{center}</g>')

    total = c * 2 + m + pad * 2
    hint_x = total + 4
    if hints and f.margins:
        for i, side in enumerate(SIDES):
            v = f.margins.get(side, 0)
            w, h = (4, v) if side in ("top", "bottom") else (v, 4)
            block.append(
                f'<rect id="{name("hint-" + side + "-margin")}" x="{hint_x + i * 12}" y="0" '
                f'width="{_n(w)}" height="{_n(h)}" fill="#ff00ff" fill-opacity="0.01"/>'
            )

    if f.glow and s:
        block.append(_glow(sheet, f, name, total + 4 + 52, 0))
        total = total + 4 + 52 + s * 2 + m + 12

    sheet.add_raw("".join(block), total + 60, c * 2 + m + pad * 2 + max(0, s * 2 + m - (c * 2 + m + pad * 2)))


def _glow(sheet: Sheet, f: Frame, name: Callable[[str], str], gx: float, gy: float) -> str:
    """shadow-* tiles: linear falloff on edges, radial in corners."""
    s, m = f.glow_size, f.mid
    g = f.glow
    lin = sheet.gradient(
        f"glowlin-{g.color[1:]}-{int(g.opacity * 1000)}",
        f'<linearGradient id="glowlin-{g.color[1:]}-{int(g.opacity * 1000)}" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0" stop-color="{g.color}" stop-opacity="{_n(g.opacity)}"/>'
        f'<stop offset="0.45" stop-color="{g.color}" stop-opacity="{_n(g.opacity * 0.35)}"/>'
        f'<stop offset="1" stop-color="{g.color}" stop-opacity="0"/></linearGradient>',
    )
    rid = f"glowrad-{g.color[1:]}-{int(g.opacity * 1000)}-{s}"
    rad = sheet.gradient(
        rid,
        f'<radialGradient id="{rid}" gradientUnits="userSpaceOnUse" cx="{s}" cy="{s}" r="{s}">'
        f'<stop offset="0" stop-color="{g.color}" stop-opacity="{_n(g.opacity)}"/>'
        f'<stop offset="0.45" stop-color="{g.color}" stop-opacity="{_n(g.opacity * 0.35)}"/>'
        f'<stop offset="1" stop-color="{g.color}" stop-opacity="0"/></radialGradient>',
    )
    p = f.glow_hint_prefix
    out = []
    pos = {
        "topleft": (gx, gy),
        "top": (gx + s, gy),
        "topright": (gx + s + m, gy),
        "left": (gx, gy + s),
        "center": (gx + s, gy + s),
        "right": (gx + s + m, gy + s),
        "bottomleft": (gx, gy + s + m),
        "bottom": (gx + s, gy + s + m),
        "bottomright": (gx + s + m, gy + s + m),
    }
    for corner in CORNERS:
        x, y = pos[corner]
        out.append(
            f'<g id="{p}{corner}" transform="{_corner_tf(corner, x, y, s)}">'
            f'<rect x="0" y="0" width="{s}" height="{s}" fill="url(#{rad})"/></g>'
        )
    # canonical edge for glow: outer edge at y=0, frame side at y=s -> gradient bottom (frame) to top
    for side in SIDES:
        x, y = pos[side]
        out.append(
            f'<g id="{p}{side}" transform="{_edge_tf(side, x, y, s, m)}">'
            f'<rect x="0" y="0" width="{m}" height="{s}" fill="url(#{lin})"/></g>'
        )
    x, y = pos["center"]
    out.append(f'<rect id="{p}center" x="{x}" y="{y}" width="{m}" height="{m}" fill="#000" fill-opacity="0"/>')
    hx = gx + s * 2 + m + 4
    for i, side in enumerate(SIDES):
        w, h = (2, s) if side in ("top", "bottom") else (s, 2)
        out.append(
            f'<rect id="{p}hint-{side}-margin" x="{hx + i * (s + 4)}" y="{gy}" width="{w}" height="{h}" '
            f'fill="#ff00ff" fill-opacity="0.01"/>'
        )
    return "".join(out)


def element(sheet: Sheet, eid: str, w: float, h: float, inner: str = "", opacity: float = 0.01) -> None:
    """A standalone named element (hints, separators, size markers)."""
    sheet.add_raw(
        f'<g id="{eid}"><rect x="0" y="0" width="{_n(w)}" height="{_n(h)}" fill="#ff00ff" fill-opacity="{_n(opacity)}"/>{inner}</g>',
        int(w) + 4,
        int(h),
    )
