#!/usr/bin/env python3
"""Install, apply and restore the Pawn Cyberpunk KDE theme for the current user.

    python tools/kde.py install              # copy build/ into ~/.local/share and ~/.config/Kvantum
    python tools/kde.py apply [LAYER ...]    # snapshot current settings once, then switch
    python tools/kde.py apply --variant carbon   # the graphite, lower-contrast variant
    python tools/kde.py restore              # put the snapshot back
    python tools/kde.py uninstall            # restore if needed, then remove installed files
    python tools/kde.py status
    python tools/kde.py sddm                 # print the sudo commands for the login screen

Layers: colors plasma kvantum aurorae konsole fonts icons wallpaper splash.
Nothing here needs root; SDDM is printed, never run.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pawnkde.common import Names, load_tokens, names, variant, variants  # noqa: E402

BUILD = ROOT / "build"
HOME = Path.home()
DATA = Path(os.environ.get("XDG_DATA_HOME", HOME / ".local/share"))
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config"))
STATE = Path(os.environ.get("XDG_STATE_HOME", HOME / ".local/state")) / "pawn-cyberpunk-kde"
SNAPSHOT = STATE / "previous.json"

TOKENS = load_tokens()
VARIANTS = variants(TOKENS)  # e.g. ["carbon"]; the default (black) has no key


def theme_names(key: str | None) -> Names:
    if key and key not in VARIANTS:
        raise SystemExit(f"unknown variant '{key}'; choose from: {', '.join(VARIANTS) or 'none'}")
    return names(variant(TOKENS, key) if key else TOKENS)


def _targets(n: Names) -> dict[str, Path]:
    return {
        f"color-schemes/{n.camel}.colors": DATA / f"color-schemes/{n.camel}.colors",
        f"konsole/{n.camel}.colorscheme": DATA / f"konsole/{n.camel}.colorscheme",
        f"konsole/{n.camel}.profile": DATA / f"konsole/{n.camel}.profile",
        f"wallpapers/{n.grid}": DATA / f"wallpapers/{n.grid}",
        f"plasma/desktoptheme/{n.kebab}": DATA / f"plasma/desktoptheme/{n.kebab}",
        f"aurorae/themes/{n.camel}": DATA / f"aurorae/themes/{n.camel}",
        f"Kvantum/{n.camel}": CONFIG / f"Kvantum/{n.camel}",
        f"look-and-feel/{n.lnf}": DATA / f"plasma/look-and-feel/{n.lnf}",
    }


# build path -> install path, for every variant. Every target is a file or directory this theme owns.
TARGETS = {"color-schemes/PawnCyberpunkLight.colors": DATA / "color-schemes/PawnCyberpunkLight.colors"}
for _key in [None, *VARIANTS]:
    TARGETS.update(_targets(theme_names(_key)))

# (file, group, key) settings that apply may change; snapshotted before the first apply
KEYS = [
    ("kdeglobals", "General", "ColorScheme"),
    ("kdeglobals", "KDE", "widgetStyle"),
    ("kdeglobals", "General", "fixed"),
    ("plasmarc", "Theme", "name"),
    ("kwinrc", "org.kde.kdecoration2", "library"),
    ("kwinrc", "org.kde.kdecoration2", "theme"),
    ("ksplashrc", "KSplash", "Theme"),
    ("ksplashrc", "KSplash", "Engine"),
    ("konsolerc", "Desktop Entry", "DefaultProfile"),
    ("kdeglobals", "Icons", "Theme"),
]
LAYERS = ["colors", "plasma", "kvantum", "aurorae", "konsole", "fonts", "icons", "wallpaper", "splash"]


def run(*cmd: str, check: bool = True) -> str:
    print("  $", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit(f"command failed ({r.returncode}): {' '.join(cmd)}\n{r.stderr.strip()}")
    return r.stdout.strip()


def have(exe: str) -> bool:
    return shutil.which(exe) is not None


def read(file: str, group: str, key: str) -> str | None:
    r = subprocess.run(["kreadconfig6", "--file", file, "--group", group, "--key", key], capture_output=True, text=True)
    return r.stdout.rstrip("\n") if r.stdout.strip() else None


def write(file: str, group: str, key: str, value: str | None) -> None:
    if value is None:
        run("kwriteconfig6", "--file", file, "--group", group, "--key", key, "--delete")
    else:
        run("kwriteconfig6", "--file", file, "--group", group, "--key", key, value)


def current_wallpaper() -> str | None:
    rc = CONFIG / "plasma-org.kde.plasma.desktop-appletsrc"
    if not rc.is_file():
        return None
    for line in rc.read_text().splitlines():
        if line.startswith("Image="):
            return line.split("=", 1)[1]
    return None


def kvantum_theme() -> str | None:
    f = CONFIG / "Kvantum/kvantum.kvconfig"
    if not f.is_file():
        return None
    for line in f.read_text().splitlines():
        if line.startswith("theme="):
            return line.split("=", 1)[1]
    return None


def folder_color(theme: str) -> str | None:
    """Current papirus-folders colour of `theme` (the `>` line of --list)."""
    if not have("papirus-folders"):
        return None
    r = subprocess.run(["papirus-folders", "-l", "--theme", theme], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if line.strip().startswith(">"):
            return line.strip().lstrip(">").strip()
    return None


def icon_theme_installed(theme: str) -> bool:
    return any((d / theme / "index.theme").is_file() for d in (DATA / "icons", HOME / ".icons", Path("/usr/share/icons")))


# ---------------------------------------------------------------------------
def cmd_install(_: argparse.Namespace) -> None:
    if not BUILD.is_dir():
        raise SystemExit("build/ is missing: run `python build.py` first")
    for rel, dest in TARGETS.items():
        src = BUILD / rel
        if not src.exists():
            print(f"skip {rel} (not built)")
            continue
        if dest.is_dir():
            shutil.rmtree(dest)
        elif dest.exists():
            dest.unlink()
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dest)
        else:
            shutil.copy2(src, dest)
        print(f"installed {dest}")


def snapshot() -> None:
    icons = TOKENS["icons"]["theme"]
    if SNAPSHOT.exists():
        # a snapshot from an older version may miss settings added since:
        # record those now, before this apply changes them
        data = json.loads(SNAPSHOT.read_text())
        have_keys = {(f, g, k) for f, g, k, _ in data["keys"]}
        added = [[f, g, k, read(f, g, k)] for f, g, k in KEYS if (f, g, k) not in have_keys]
        if added or "papirus_folders" not in data:
            data["keys"] += added
            # unknown original colour: restore falls back to Papirus' default
            data.setdefault("papirus_folders", None)
            SNAPSHOT.write_text(json.dumps(data, indent=2) + "\n")
            print(f"snapshot updated with {len(added)} new setting(s): {SNAPSHOT}")
        else:
            print(f"snapshot kept: {SNAPSHOT}")
        return
    data = {
        "keys": [[f, g, k, read(f, g, k)] for f, g, k in KEYS],
        "wallpaper": current_wallpaper(),
        "kvantum": kvantum_theme(),
        "papirus_folders": folder_color(icons),
    }
    STATE.mkdir(parents=True, exist_ok=True)
    SNAPSHOT.write_text(json.dumps(data, indent=2) + "\n")
    print(f"saved current settings to {SNAPSHOT}")


def cmd_apply(args: argparse.Namespace) -> None:
    layers = args.layers or LAYERS
    bad = [x for x in layers if x not in LAYERS]
    if bad:
        raise SystemExit(f"unknown layer(s): {', '.join(bad)}; choose from {', '.join(LAYERS)}")
    missing = [str(d) for r, d in TARGETS.items() if (BUILD / r).exists() and not d.exists()]
    if missing:
        raise SystemExit("not installed yet: run `python tools/kde.py install` first")
    n = theme_names(args.variant)
    print(f"applying {n.title}")
    snapshot()
    for layer in layers:
        print(f"[{layer}]")
        if layer == "colors":
            run("plasma-apply-colorscheme", n.camel)
        elif layer == "plasma":
            run("plasma-apply-desktoptheme", n.kebab)
        elif layer == "kvantum":
            if not have("kvantummanager"):
                print("  kvantum is not installed; skipped (sudo pacman -S kvantum, then apply kvantum)")
                continue
            run("kvantummanager", "--set", n.camel)
            write("kdeglobals", "KDE", "widgetStyle", "kvantum")
        elif layer == "aurorae":
            # Plasma 6.8+ ships the Aurorae engine as org.kde.kwin.aurorae.v2
            v2 = Path("/usr/lib/qt6/plugins/org.kde.kdecoration3/org.kde.kwin.aurorae.v2.so").exists()
            write("kwinrc", "org.kde.kdecoration2", "library", "org.kde.kwin.aurorae.v2" if v2 else "org.kde.kwin.aurorae")
            write("kwinrc", "org.kde.kdecoration2", "theme", f"__aurorae__svg__{n.camel}")
            run("qdbus6", "org.kde.KWin", "/KWin", "reconfigure", check=False)
        elif layer == "konsole":
            write("konsolerc", "Desktop Entry", "DefaultProfile", f"{n.camel}.profile")
        elif layer == "fonts":
            write("kdeglobals", "General", "fixed", "JetBrainsMono Nerd Font,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1")
        elif layer == "icons":
            ic = TOKENS["icons"]
            if not icon_theme_installed(ic["theme"]):
                print(f"  {ic['theme']} is not installed; skipped (sudo pacman -S papirus-icon-theme)")
                continue
            changeicons = Path("/usr/lib/plasma-changeicons")
            if changeicons.exists():
                # sets kdeglobals and tells running apps to reload their icons
                run(str(changeicons), ic["theme"], check=False)
            else:
                write("kdeglobals", "Icons", "Theme", ic["theme"])
            if not have("papirus-folders"):
                print("  papirus-folders is not installed; folder colour unchanged (sudo pacman -S papirus-folders)")
            elif folder_color(ic["theme"]) != ic["folders"]:
                r = subprocess.run(["papirus-folders", "-C", ic["folders"], "--theme", ic["theme"]],
                                   capture_output=True, text=True)
                print(f"  $ papirus-folders -C {ic['folders']} --theme {ic['theme']}")
                if r.returncode != 0:
                    # only the system copy exists and it is root-owned
                    print(f"  could not change it without root; run: sudo papirus-folders -C {ic['folders']} --theme {ic['theme']}")
        elif layer == "wallpaper":
            img = TARGETS[f"wallpapers/{n.grid}"]
            run("plasma-apply-wallpaperimage", str(img), check=False)
        elif layer == "splash":
            write("ksplashrc", "KSplash", "Engine", "KSplashQML")
            write("ksplashrc", "KSplash", "Theme", n.lnf)
    print("done. Open apps pick up the widget style and fonts when restarted.")


def cmd_restore(_: argparse.Namespace) -> None:
    if not SNAPSHOT.exists():
        print("nothing to restore (no snapshot)")
        return
    data = json.loads(SNAPSHOT.read_text())
    values = {(f, g, k): v for f, g, k, v in data["keys"]}
    for (f, g, k), v in values.items():
        write(f, g, k, v)
    scheme = values.get(("kdeglobals", "General", "ColorScheme"))
    if scheme:
        run("plasma-apply-colorscheme", scheme, check=False)
    theme = values.get(("plasmarc", "Theme", "name"))
    if theme:
        run("plasma-apply-desktoptheme", theme, check=False)
    if have("kvantummanager") and data.get("kvantum"):
        run("kvantummanager", "--set", data["kvantum"], check=False)
    if data.get("wallpaper"):
        run("plasma-apply-wallpaperimage", data["wallpaper"], check=False)
    if "papirus_folders" in data and have("papirus-folders"):
        icons = TOKENS["icons"]["theme"]
        prev = data["papirus_folders"]
        if prev:
            run("papirus-folders", "-C", prev, "--theme", icons, check=False)
        else:
            run("papirus-folders", "-D", "--theme", icons, check=False)
    run("qdbus6", "org.kde.KWin", "/KWin", "reconfigure", check=False)
    SNAPSHOT.unlink()
    print("restored previous settings")


def cmd_uninstall(args: argparse.Namespace) -> None:
    cmd_restore(args)
    for dest in TARGETS.values():
        if dest.is_dir():
            shutil.rmtree(dest)
            print(f"removed {dest}")
        elif dest.exists():
            dest.unlink()
            print(f"removed {dest}")


def cmd_status(_: argparse.Namespace) -> None:
    for rel, dest in TARGETS.items():
        print(f"{'installed' if dest.exists() else 'missing  '}  {dest}")
    print()
    for f, g, k in KEYS:
        print(f"{f} [{g}] {k} = {read(f, g, k)}")
    print(f"kvantum theme = {kvantum_theme()}  (kvantum {'present' if have('kvantummanager') else 'not installed'})")
    icons = TOKENS["icons"]["theme"]
    print(f"{icons} folders = {folder_color(icons) or 'unknown'}  (papirus-folders {'present' if have('papirus-folders') else 'not installed'})")
    print(f"snapshot: {SNAPSHOT if SNAPSHOT.exists() else 'none'}")


def cmd_sddm(_: argparse.Namespace) -> None:
    src = BUILD / "sddm/pawn-cyberpunk"
    if not src.is_dir():
        raise SystemExit("build/sddm is missing: run `python build.py` first")
    print("# Preview first (no root needed):")
    print(f"sddm-greeter-qt6 --test-mode --theme {src}")
    print("\n# Install (run these yourself):")
    print(f"sudo cp -r {src} /usr/share/sddm/themes/pawn-cyberpunk")
    print("printf '[Theme]\\nCurrent=pawn-cyberpunk\\n' | sudo tee /etc/sddm.conf.d/zz-pawn-cyberpunk.conf")
    print("\n# Undo:")
    print("sudo rm -r /usr/share/sddm/themes/pawn-cyberpunk /etc/sddm.conf.d/zz-pawn-cyberpunk.conf")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("install")
    p = sub.add_parser("apply")
    p.add_argument("layers", nargs="*")
    p.add_argument("--variant", choices=VARIANTS, help="apply a variant instead of the default black theme")
    sub.add_parser("restore")
    sub.add_parser("uninstall")
    sub.add_parser("status")
    sub.add_parser("sddm")
    args = ap.parse_args()
    {"install": cmd_install, "apply": cmd_apply, "restore": cmd_restore, "uninstall": cmd_uninstall,
     "status": cmd_status, "sddm": cmd_sddm}[args.cmd](args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
