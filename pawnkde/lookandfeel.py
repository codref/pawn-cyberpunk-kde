"""Global theme `org.pawn.cyberpunk`: defaults for every layer, plus the splash."""
from __future__ import annotations

import json
import shutil
import subprocess

from .common import Out, mix, template
from .wallpaper import render, svg

ID = "org.pawn.cyberpunk"


def build(t: dict, out: Out) -> None:
    d = t["dark"]
    base = f"look-and-feel/{ID}"
    meta = {
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Id": ID,
            "Name": "Pawn Cyberpunk",
            "Description": "Black glass, hairline neon, notched corners. From the Pawn Portal cyberpunk skin.",
            "License": "MIT",
            "Version": "0.1",
            "Authors": [{"Name": "Pawn"}],
        },
    }
    out.write(f"{base}/metadata.json", json.dumps(meta, indent=2) + "\n")

    # No layouts/ directory: applying the theme never touches the panel layout.
    defaults = """[kdeglobals][KDE]
widgetStyle=kvantum

[kdeglobals][General]
ColorScheme=PawnCyberpunk

[kdeglobals][Icons]
Theme=Papirus-Dark

[plasmarc][Theme]
name=pawn-cyberpunk

[kcminputrc][Mouse]
cursorTheme=breeze_cursors

[kwinrc][WindowSwitcher]
LayoutName=org.kde.breeze.desktop

[kwinrc][DesktopSwitcher]
LayoutName=org.kde.breeze.desktop

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__PawnCyberpunk

[KSplash]
Theme=org.pawn.cyberpunk

[Wallpaper]
Image=PawnGrid
"""
    out.write(f"{base}/contents/defaults", defaults)

    qml = template(
        "splash/Splash.qml",
        void=d["surface"]["void"],
        neon=d["accent"]["neon"],
        hot=d["accent"]["hot"],
        dim=d["ink"]["dim"],
        mono=t["type"]["mono"],
        brand_tracking=t["type"]["brand_tracking_em"],
        label_tracking=t["type"]["label_tracking_em"],
        sweep_ms=t["motion"]["sweep_ms"],
    )
    out.write(f"{base}/contents/splash/Splash.qml", qml)

    # images: splash background (no brand mark; the splash draws its own) and previews
    bg = out.write(f"{base}/contents/splash/images/background.svg", svg(t, 1920, 1080, 1.0, mark=False))
    if render(bg, bg.with_suffix(".png"), 1920, 1080):
        bg.unlink()
        out.written.remove(bg)
    else:
        raise SystemExit("rsvg-convert is required to build the splash background")

    prev = out.write(f"{base}/contents/previews/preview.svg", _preview(t, 640, 360))
    full = prev.with_name("fullscreenpreview.png")
    render(prev, prev.with_suffix(".png"), 640, 360)
    render(prev, full, 1920, 1080)
    jpg = full.with_suffix(".jpg")
    if shutil.which("magick"):
        subprocess.run(["magick", str(full), "-quality", "88", str(jpg)], check=True)
        full.unlink()
    else:
        # Qt sniffs image content, so a PNG under the .jpg name still loads
        full.rename(jpg)
    splash_prev = prev.with_name("splash.png")
    render(prev, splash_prev, 640, 360)
    prev.unlink()
    out.written.remove(prev)


def _preview(t: dict, w: int, h: int) -> str:
    """Wallpaper plus a mock window and panel, enough to recognise the theme."""
    d = t["dark"]
    s, a = d["surface"], d["accent"]
    neon, hot = a["neon"], a["hot"]
    wall = svg(t, w, h, h / 1080 * 1.5, mark=True)
    k = w / 640
    win = f"""
  <g transform="scale({k})">
    <polygon points="150,70 482,70 490,78 490,280 150,280" fill="{s['panel']}" stroke="{neon}" stroke-opacity="0.85"/>
    <rect x="151" y="71" width="330" height="20" fill="{s['page']}"/>
    <rect x="151" y="91" width="338" height="1" fill="{neon}" fill-opacity="0.35"/>
    <text x="162" y="85" font-family="{t['type']['mono']}" font-size="9" fill="{d['ink']['header_text']}">Pawn Cyberpunk</text>
    <path d="M470,77 l6,6 m0,-6 l-6,6" stroke="{hot}" stroke-width="1.3"/>
    <rect x="160" y="102" width="90" height="170" fill="{s['page']}"/>
    <text x="168" y="118" font-family="{t['type']['mono']}" font-size="7" fill="{hot}">//</text>
    <text x="180" y="118" font-family="{t['type']['mono']}" font-size="7" fill="{neon}" letter-spacing="1">CHATS</text>
    <rect x="164" y="128" width="82" height="14" fill="{neon}" fill-opacity="0.14"/>
    <rect x="164" y="128" width="2" height="14" fill="{neon}"/>
    <rect x="172" y="133" width="50" height="4" fill="{d['ink']['text']}" fill-opacity="0.8"/>
    <rect x="172" y="152" width="60" height="4" fill="{d['ink']['text']}" fill-opacity="0.45"/>
    <rect x="172" y="168" width="40" height="4" fill="{d['ink']['text']}" fill-opacity="0.45"/>
    <polygon points="262,240 352,240 358,246 358,262 262,262" fill="{mix(neon, s['panel'], 0.22)}" stroke="{neon}"/>
    <rect x="262" y="260" width="96" height="2" fill="{neon}"/>
    <text x="284" y="255" font-family="{t['type']['mono']}" font-size="7" fill="{neon}" letter-spacing="1">EXECUTE</text>
    <rect x="262" y="108" width="216" height="10" fill="{d['ink']['text']}" fill-opacity="0.7"/>
    <rect x="262" y="126" width="190" height="5" fill="{d['ink']['text']}" fill-opacity="0.4"/>
    <rect x="262" y="137" width="200" height="5" fill="{d['ink']['text']}" fill-opacity="0.4"/>
    <rect x="0" y="336" width="640" height="24" fill="{s['panel']}" fill-opacity="0.92"/>
    <rect x="0" y="336" width="640" height="1" fill="{neon}" fill-opacity="0.55"/>
    <rect x="40" y="340" width="22" height="16" fill="{neon}" fill-opacity="0.14"/>
    <rect x="40" y="354" width="22" height="2" fill="{neon}"/>
    <text x="10" y="352" font-size="12" fill="{neon}">♟</text>
  </g>"""
    return wall.replace("</svg>", win + "\n</svg>")
