#!/usr/bin/env python3
"""Build the Pawn Cyberpunk KDE theme from style/tokens.json into build/.

    python build.py            # every layer
    python build.py colors     # one or more layers
    python build.py --list
"""
from __future__ import annotations

import argparse
import importlib
import shutil
import sys
from pathlib import Path

from pawnkde.common import ROOT, Out, load_tokens, variant, variants

LAYERS = ["colors", "konsole", "wallpaper", "plasma", "aurorae", "kvantum", "lookandfeel", "sddm"]
# layers built again for each variant in tokens.json "variants" (one login screen is enough)
VARIANT_LAYERS = [x for x in LAYERS if x != "sddm"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("layers", nargs="*", help=f"subset of: {', '.join(LAYERS)}")
    ap.add_argument("--out", type=Path, default=ROOT / "build")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list:
        print("\n".join(LAYERS))
        return 0
    chosen = args.layers or LAYERS
    unknown = [x for x in chosen if x not in LAYERS]
    if unknown:
        ap.error(f"unknown layer(s): {', '.join(unknown)}")

    tokens = load_tokens()
    if not args.layers and args.out.exists():
        shutil.rmtree(args.out)
    out = Out(args.out, [])
    for name in chosen:
        mod = importlib.import_module(f"pawnkde.{name}")
        mod.build(tokens, out)
        print(f"{name:12s} {sum(1 for p in out.written if p.is_file())} files so far")
    for key in variants(tokens):
        vt = variant(tokens, key)
        for name in (x for x in chosen if x in VARIANT_LAYERS):
            importlib.import_module(f"pawnkde.{name}").build(vt, out)
        print(f"{'+' + key:12s} {sum(1 for p in out.written if p.is_file())} files so far")
    return 0


if __name__ == "__main__":
    sys.exit(main())
