#!/usr/bin/env python3
"""Check (and optionally install) what the theme needs on Arch / Manjaro.

    python3 tools/deps.py              # report; exit 1 if something required is missing
    python3 tools/deps.py --install    # sudo pacman -S --needed for everything missing
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys

# (label, how to detect, pacman package, required)
DEPS = [
    ("rsvg-convert", ("exe", "rsvg-convert"), "librsvg", True),
    ("kwriteconfig6 / kreadconfig6", ("exe", "kwriteconfig6"), "kconfig", True),
    ("plasma-apply-* tools", ("exe", "plasma-apply-colorscheme"), "plasma-workspace", True),
    ("qdbus6", ("exe", "qdbus6"), "qt6-tools", True),
    ("Kvantum widget style", ("exe", "kvantummanager"), "kvantum", False),
    ("JetBrainsMono Nerd Font", ("font", "JetBrainsMono Nerd Font"), "ttf-jetbrains-mono-nerd", False),
    ("Papirus icons", ("pkg", "papirus-icon-theme"), "papirus-icon-theme", False),
    ("papirus-folders (cyan folders)", ("exe", "papirus-folders"), "papirus-folders", False),
    ("ImageMagick (JPEG preview)", ("exe", "magick"), "imagemagick", False),
    ("xmllint (make check)", ("exe", "xmllint"), "libxml2", False),
]


def present(kind: str, what: str) -> bool:
    if kind == "exe":
        return shutil.which(what) is not None
    if kind == "font":
        if not shutil.which("fc-list"):
            return False
        out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
        return what in out
    if kind == "pkg":
        return subprocess.run(["pacman", "-Q", what], capture_output=True).returncode == 0
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--install", action="store_true", help="install missing packages with sudo pacman")
    args = ap.parse_args()

    if sys.version_info < (3, 10):
        print("python 3.10 or newer is required")
        return 1

    missing_req, missing_opt = [], []
    for label, (kind, what), pkg, required in DEPS:
        ok = present(kind, what)
        tag = "ok " if ok else ("MISSING" if required else "missing (optional)")
        print(f"  {tag:20s} {label}  [{pkg}]")
        if not ok:
            (missing_req if required else missing_opt).append(pkg)

    todo = missing_req + missing_opt
    if not todo:
        print("all dependencies present")
        return 0
    cmd = ["sudo", "pacman", "-S", "--needed", *todo]
    if args.install:
        if not shutil.which("pacman"):
            print("pacman not found: install these with your package manager: " + " ".join(todo))
            return 1
        print("$ " + " ".join(cmd))
        return subprocess.run(cmd).returncode
    print("\nto install them:  make deps-install   (runs: " + " ".join(cmd) + ")")
    if missing_opt and not missing_req:
        print("optional pieces missing: the theme still installs; those layers are skipped or fall back")
    return 1 if missing_req else 0


if __name__ == "__main__":
    sys.exit(main())
