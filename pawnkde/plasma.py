"""Plasma desktop theme `pawn-cyberpunk`.

Only the frames that carry the look are drawn; every other SVG falls back to
the stock theme, recoloured by the bundled `colors` file.
"""
from __future__ import annotations

import gzip
import io
import json

from . import colors as colors_layer
from .common import Out, mix
from .svgframe import Frame, Paint, Sheet, add_frame, element, plasma_names

THEME = "pawn-cyberpunk"


def svgz(text: str) -> bytes:
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0, filename="") as gz:
        gz.write(text.encode())
    return buf.getvalue()


def _sheet(*frames: tuple[str, Frame], extra: list[tuple[str, float, float]] = ()) -> str:
    sh = Sheet()
    for prefix, f in frames:
        add_frame(sh, f, plasma_names(prefix))
    for eid, w, h in extra:
        element(sh, eid, w, h)
    return sh.render()


def build(t: dict, out: Out) -> None:
    d = t["dark"]
    s, a, al = d["surface"], d["accent"], d["alpha"]
    neon, hot = a["neon"], a["hot"]
    sw = t["swatch"]["dark"]
    notch = t["shape"]["notch_control"]
    base = f"plasma/desktoptheme/{THEME}"

    def surface_frames(alpha_scale: float) -> dict[str, str]:
        """Dialog / panel / tooltip / widget background at a given opacity."""
        dialog = Frame(
            corner=10, mid=4, notch=notch,
            fill=Paint(s["page"], min(1, 0.95 * alpha_scale)),
            border=Paint(neon, al["border"] + 0.1),
            margins=dict(top=8, right=8, bottom=8, left=8),
            glow=Paint(neon, 0.16), glow_size=14,
        )
        panel = Frame(
            corner=10, mid=4, notch=notch,
            fill=Paint(s["panel"], min(1, 0.92 * alpha_scale)),
            border=Paint(neon, 0.55),
            margins=dict(top=4, right=4, bottom=4, left=4),
            glow=Paint(neon, 0.18), glow_size=12,
        )
        tooltip = Frame(
            corner=8, mid=4, notch=6,
            fill=Paint(s["page"], min(1, 0.96 * alpha_scale)),
            border=Paint(neon, 0.6),
            margins=dict(top=6, right=8, bottom=6, left=8),
            glow=Paint(neon, 0.2), glow_size=10,
        )
        widget = Frame(
            corner=16, mid=4, notch=t["shape"]["notch_card"],
            fill=Paint(s["card_bottom"], min(1, 0.9 * alpha_scale)),
            border=Paint(neon, al["border"]),
            accents={"left": (Paint(neon, 0.9), 3)},
            margins=dict(top=10, right=10, bottom=10, left=12),
            glow=Paint("#000000", 0.45), glow_size=16,
        )
        return {
            "dialogs/background": _sheet(("", dialog)),
            "widgets/panel-background": _sheet(("", panel)),
            "widgets/tooltip": _sheet(("", tooltip)),
            "widgets/background": _sheet(("", widget)),
            "widgets/translucentbackground": _sheet(("", widget)),
        }

    files: dict[str, str] = {}
    files.update(surface_frames(1.0))
    for variant, scale in (("translucent", 0.82), ("opaque", 10.0)):
        for k, v in surface_frames(scale).items():
            files[f"{variant}/{k}"] = v

    # Buttons: hairline at rest, lit border on hover, neon fill when pressed.
    btn = dict(corner=6, mid=4, notch=5, margins=dict(top=5, right=8, bottom=5, left=8))
    files["widgets/button"] = _sheet(
        ("normal", Frame(fill=Paint(mix(neon, s["panel"], 0.06)), border=Paint(neon, al["border"]), **btn)),
        ("hover", Frame(fill=Paint(mix(neon, s["panel"], 0.12)), border=Paint(neon, 0.85), **btn)),
        ("pressed", Frame(fill=Paint(mix(neon, s["panel"], 0.22)), border=Paint(neon, 1),
                          accents={"bottom": (Paint(neon), 2)}, **btn)),
        ("focus", Frame(border=Paint(neon, 1), **btn)),
        ("toolbutton-hover", Frame(fill=Paint(neon, al["hover"] + 0.04), border=Paint(neon, 0.45), **btn)),
        ("toolbutton-pressed", Frame(fill=Paint(neon, al["active"] + 0.06), border=Paint(neon, 0.8),
                                     accents={"bottom": (Paint(neon), 2)}, **btn)),
        ("toolbutton-focus", Frame(border=Paint(neon, 0.9), **btn)),
    )

    le = dict(corner=6, mid=4, notch=5, margins=dict(top=5, right=7, bottom=5, left=7))
    files["widgets/lineedit"] = _sheet(
        ("base", Frame(fill=Paint(s["page"]), border=Paint(neon, al["border"]), **le)),
        ("hover", Frame(border=Paint(neon, 0.7), **le)),
        ("focus", Frame(border=Paint(neon, 1), accents={"bottom": (Paint(neon), 2)}, **le)),
        extra=[("hint-focus-over-base", 4, 4)],
    )

    # Task manager: the lit bar faces the screen edge the panel sits on.
    tasks: list[tuple[str, Frame]] = []
    edge_of = {"": "bottom", "north-": "top", "east-": "right", "west-": "left"}
    for orient, edge in edge_of.items():
        k = dict(corner=4, mid=4, notch=3)
        tasks += [
            (f"{orient}normal", Frame(margins=dict(top=4, right=4, bottom=4, left=4), **k)),
            (f"{orient}hover", Frame(fill=Paint(neon, 0.08), border=Paint(neon, 0.3), **k)),
            (f"{orient}focus", Frame(fill=Paint(neon, al["active"]), border=Paint(neon, 0.35),
                                     accents={edge: (Paint(neon), 2)}, **k)),
            (f"{orient}attention", Frame(fill=Paint(hot, 0.18), border=Paint(hot, 0.5),
                                         accents={edge: (Paint(hot), 2)}, **k)),
            (f"{orient}minimized", Frame(accents={edge: (Paint(sw["steel"], 0.7), 1)}, **k)),
            (f"{orient}progress", Frame(fill=Paint(sw["toxic"], 0.18), accents={edge: (Paint(sw["toxic"]), 2)}, **k)),
        ]
    files["widgets/tasks"] = _sheet(*tasks)

    vi = dict(corner=3, mid=4, notch=0, margins=dict(top=4, right=6, bottom=4, left=6))
    files["widgets/viewitem"] = _sheet(
        ("normal", Frame(**vi)),
        ("hover", Frame(fill=Paint(neon, al["hover"] + 0.02), border=Paint(neon, 0.3), **vi)),
        ("selected", Frame(fill=Paint(neon, al["active"]), accents={"left": (Paint(neon), 2)}, **vi)),
        ("selected+hover", Frame(fill=Paint(neon, al["active"] + 0.05), border=Paint(neon, 0.3),
                                 accents={"left": (Paint(neon), 2)}, **vi)),
    )

    mb = dict(corner=3, mid=4, margins=dict(top=4, right=8, bottom=4, left=8))
    files["widgets/menubaritem"] = _sheet(
        ("normal", Frame(**mb)),
        ("hover", Frame(fill=Paint(neon, 0.1), **mb)),
        ("pressed", Frame(fill=Paint(neon, 0.18), accents={"bottom": (Paint(neon), 2)}, **mb)),
    )

    fr = dict(corner=4, mid=4, notch=0, margins=dict(top=4, right=4, bottom=4, left=4))
    files["widgets/frame"] = _sheet(
        ("plain", Frame(border=Paint(neon, al["border"] - 0.08), **fr)),
        ("raised", Frame(fill=Paint(s["panel"]), border=Paint(neon, al["border"]), **fr)),
        ("sunken", Frame(fill=Paint(s["page"]), border=Paint(neon, al["border"]), **fr)),
    )

    files["widgets/plasmoidheading"] = _sheet(
        ("header", Frame(corner=4, mid=4, fill=Paint(s["panel"], 0.9),
                         accents={"bottom": (Paint(neon, al["border"] + 0.1), 1)})),
        ("footer", Frame(corner=4, mid=4, fill=Paint(s["panel"], 0.9),
                         accents={"top": (Paint(neon, al["border"] + 0.1), 1)})),
        extra=[("hint-top-margin", 4, 6), ("hint-bottom-margin", 4, 6),
               ("hint-left-margin", 8, 4), ("hint-right-margin", 8, 4), ("hint-stretch-borders", 4, 4)],
    )

    tab = dict(corner=4, mid=4, margins=dict(top=4, right=8, bottom=4, left=8))
    files["widgets/tabbar"] = _sheet(
        ("north-active-tab", Frame(fill=Paint(neon, 0.1), accents={"bottom": (Paint(neon), 2)}, **tab)),
        ("south-active-tab", Frame(fill=Paint(neon, 0.1), accents={"top": (Paint(neon), 2)}, **tab)),
        ("west-active-tab", Frame(fill=Paint(neon, 0.1), accents={"right": (Paint(neon), 2)}, **tab)),
        ("east-active-tab", Frame(fill=Paint(neon, 0.1), accents={"left": (Paint(neon), 2)}, **tab)),
    )

    sb = dict(corner=2, mid=4)
    files["widgets/scrollbar"] = _sheet(
        ("background-vertical", Frame(fill=Paint(neon, 0.03), **sb)),
        ("background-horizontal", Frame(fill=Paint(neon, 0.03), **sb)),
        ("slider", Frame(fill=Paint(neon, 0.35), **sb)),
        ("mouseover-slider", Frame(fill=Paint(neon, 0.7), **sb)),
        extra=[("hint-scrollbar-size", 8, 8)],
    )

    for rel, text in files.items():
        out.write(f"{base}/{rel}.svgz", svgz(text))

    _, scheme, _ = colors_layer._scheme(t, "dark")
    out.write(f"{base}/colors", scheme)
    out.write(
        f"{base}/plasmarc",
        "[Wallpaper]\ndefaultWallpaperTheme=PawnGrid\ndefaultFileSuffix=.png\n"
        "defaultWidth=1920\ndefaultHeight=1080\n\n[AdaptiveTransparency]\nenabled=true\n\n"
        "[ContrastEffect]\nenabled=true\ncontrast=0.4\nintensity=0.6\nsaturation=1.6\n",
    )
    meta = {
        "KPlugin": {
            "Id": THEME,
            "Name": "Pawn Cyberpunk",
            "Description": "Black glass, hairline neon, notched corners. From the Pawn Portal cyberpunk skin.",
            "Category": "Plasma Theme",
            "License": "MIT",
            "Version": "0.1",
            "Authors": [{"Name": "Pawn"}],
            "Website": "",
        },
        "X-Plasma-API": "5.0",
        "X-Plasma-API-Minimum-Version": "6.0",
    }
    out.write(f"{base}/metadata.json", json.dumps(meta, indent=2) + "\n")
