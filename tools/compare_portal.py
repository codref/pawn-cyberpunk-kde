#!/usr/bin/env python3
"""Report drift between style/tokens.json and the Pawn Portal cyberpunk skin.

Read-only: opens the portal's theme.ts and styles.css, never writes anywhere.
Exit status 1 when a value differs, 2 when the portal files are missing.

    python tools/compare_portal.py [--portal ../pawnai/portal/src]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def css_block(css: str, selector: str) -> str:
    """Concatenated bodies of every rule whose selector list is exactly `selector`."""
    out = []
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sel = " ".join(m.group(1).split())
        if sel == selector:
            out.append(m.group(2))
    return "\n".join(out)


def css_vars(block: str) -> dict[str, str]:
    return {k: v.strip().lower() for k, v in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", block)}


def ts_object(ts: str, name: str) -> dict[str, str]:
    m = re.search(rf"export const {name} = \{{(.*?)\}} as const", ts, re.S)
    if not m:
        return {}
    return {k: v.lower() for k, v in re.findall(r'"?([\w-]+)"?\s*:\s*"(#[0-9a-fA-F]{6})"', m.group(1))}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--portal", type=Path, default=ROOT.parent / "pawnai" / "portal" / "src")
    args = ap.parse_args()

    theme_ts = args.portal / "lib" / "theme.ts"
    styles = args.portal / "styles.css"
    if not theme_ts.is_file() or not styles.is_file():
        print(f"portal sources not found under {args.portal}", file=sys.stderr)
        return 2

    tokens = json.loads((ROOT / "style" / "tokens.json").read_text())
    css = re.sub(r"/\*.*?\*/", "", styles.read_text(), flags=re.S)
    checks: list[tuple[str, str, str | None]] = []

    brand = ts_object(theme_ts.read_text(), "CYBER_BRAND")
    for key, want in tokens["brand"].items():
        checks.append((f"theme.ts CYBER_BRAND.{key}", want, brand.get(key)))

    for mode, selector in (("light", ":root"), ("dark", "body.body--dark")):
        found = css_vars(css_block(css, selector))
        for key, want in tokens["swatch"][mode].items():
            checks.append((f"styles.css {selector} --pawn-sw-{key}", want, found.get(f"--pawn-sw-{key}")))

    dark = css_vars(css_block(css, "body.pawn-skin-cyberpunk.body--dark"))
    light = css_vars(css_block(css, "body.pawn-skin-cyberpunk.body--light"))
    base = css_vars(css_block(css, "body.pawn-skin-cyberpunk"))
    pairs = [
        ("dark --pawn-bg", tokens["dark"]["surface"]["page"], dark.get("--pawn-bg")),
        ("dark --pawn-tabbar", tokens["dark"]["surface"]["panel"], dark.get("--pawn-tabbar")),
        ("dark --pawn-bubble-user", tokens["dark"]["surface"]["raised"], dark.get("--pawn-bubble-user")),
        ("dark --pawn-folder", tokens["dark"]["accent"]["folder"], dark.get("--pawn-folder")),
        ("--pawn-neon", tokens["dark"]["accent"]["neon"], base.get("--pawn-neon")),
        ("--pawn-hot", tokens["dark"]["accent"]["hot"], base.get("--pawn-hot")),
        ("light --pawn-bg", tokens["light"]["surface"]["page"], light.get("--pawn-bg")),
        ("light --pawn-tabbar", tokens["light"]["surface"]["panel"], light.get("--pawn-tabbar")),
        ("light --pawn-bubble-user", tokens["light"]["surface"]["raised"], light.get("--pawn-bubble-user")),
        ("light --pawn-neon", tokens["light"]["accent"]["neon"], light.get("--pawn-neon")),
        ("light --pawn-hot", tokens["light"]["accent"]["hot"], light.get("--pawn-hot")),
        ("light --pawn-folder", tokens["light"]["accent"]["folder"], light.get("--pawn-folder")),
    ]
    checks += [(f"styles.css cyberpunk {n}", w, g) for n, w, g in pairs]

    drift = [(n, w, g) for n, w, g in checks if (g or "").lower() != w.lower()]
    for name, want, got in drift:
        print(f"DRIFT  {name}: tokens {want}  portal {got or '(missing)'}")
    print(f"{len(checks) - len(drift)}/{len(checks)} values match")
    return 1 if drift else 0


if __name__ == "__main__":
    sys.exit(main())
