"""SDDM login theme `pawn-cyberpunk` (Qt 6). Installed system-wide by the user, never by build/install."""
from __future__ import annotations

from .common import Out, rgb, template
from .wallpaper import render, svg

NAME = "pawn-cyberpunk"


def build(t: dict, out: Out) -> None:
    d = t["dark"]
    s, a = d["surface"], d["accent"]
    base = f"sddm/{NAME}"
    r, g, b = rgb(s["page"])
    qml = template(
        "sddm/Main.qml",
        void=s["void"], neon=a["neon"], hot=a["hot"], text=d["ink"]["text"], dim=d["ink"]["dim"],
        page=s["page"], panel=s["panel"], mono=t["type"]["mono"], primary=d["fill"]["primary"],
        volt=t["swatch"]["dark"]["volt"],
        page_rgb=f"{r / 255:.4f}, {g / 255:.4f}, {b / 255:.4f}",
        brand_tracking=t["type"]["brand_tracking_em"],
        label_tracking=t["type"]["label_tracking_em"],
        control_tracking=t["type"]["control_tracking_em"],
    )
    out.write(f"{base}/Main.qml", qml)
    out.write(
        f"{base}/metadata.desktop",
        "[SddmGreeterTheme]\nName=Pawn Cyberpunk\nDescription=Neon grid login from the Pawn Cyberpunk style\n"
        "Author=Pawn\nLicense=MIT\nType=sddm-theme\nVersion=0.1\nTheme-Id=pawn-cyberpunk\nTheme-API=2.0\n"
        "QtVersion=6\nMainScript=Main.qml\nConfigFile=theme.conf\nScreenshot=preview.png\n",
    )
    out.write(f"{base}/theme.conf", "[General]\nbackground=background.png\n")
    for name, w, h, mark in (("background", 1920, 1080, True), ("preview", 640, 360, True)):
        src = out.write(f"{base}/{name}.svg", svg(t, w, h, h / 1080 * (1 if name == "background" else 1.5), mark=mark))
        if render(src, src.with_suffix(".png"), w, h):
            src.unlink()
            out.written.remove(src)
