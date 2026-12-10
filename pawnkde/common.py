"""Shared helpers: token loading, colour maths, file output."""
from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = ROOT / "style" / "tokens.json"
TEMPLATES = ROOT / "templates"


def load_tokens(path: Path = TOKENS) -> dict:
    return json.loads(path.read_text())


def _merge(base: dict, over: dict) -> dict:
    for k, v in over.items():
        base[k] = _merge(base.get(k, {}), v) if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return base


def variants(t: dict) -> list[str]:
    return list(t.get("variants", {}))


def variant(t: dict, key: str) -> dict:
    """Tokens for a variant: its `dark` overrides merged over the base dark set.
    Every generator reads t["dark"], so it builds the variant unchanged."""
    v = t["variants"][key]
    out = copy.deepcopy(t)
    _merge(out["dark"], copy.deepcopy(v.get("dark", {})))
    out["_variant"] = {"key": key, "label": v["label"], "description": v.get("description", "")}
    return out


@dataclass(frozen=True)
class Names:
    camel: str      # PawnCyberpunk[Carbon]: colour scheme, Kvantum, Aurorae, Konsole
    kebab: str      # pawn-cyberpunk[-carbon]: Plasma theme
    lnf: str        # org.pawn.cyberpunk[.carbon]: global theme + splash
    grid: str       # PawnGrid[Carbon]: wallpaper package
    title: str      # Pawn Cyberpunk[ Carbon]
    grid_title: str  # Pawn Grid[ Carbon]


def names(t: dict) -> Names:
    v = t.get("_variant")
    if not v:
        return Names("PawnCyberpunk", "pawn-cyberpunk", "org.pawn.cyberpunk", "PawnGrid", "Pawn Cyberpunk", "Pawn Grid")
    label, key = v["label"], v["key"]
    return Names(f"PawnCyberpunk{label}", f"pawn-cyberpunk-{key}", f"org.pawn.cyberpunk.{key}",
                 f"PawnGrid{label}", f"Pawn Cyberpunk {label}", f"Pawn Grid {label}")


def rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def hex_of(c: tuple[float, float, float]) -> str:
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in c)


def mix(a: str, b: str, t: float) -> str:
    """Blend colour `a` over `b` at opacity `t` (0 = b, 1 = a), like CSS color-mix."""
    ca, cb = rgb(a), rgb(b)
    return hex_of(tuple(x * t + y * (1 - t) for x, y in zip(ca, cb)))


def kde(hex_color: str) -> str:
    """KDE colour-scheme triplet `r,g,b`."""
    return ",".join(str(v) for v in rgb(hex_color))


def rgba(hex_color: str, alpha: float) -> str:
    r, g, b = rgb(hex_color)
    return f"rgba({r},{g},{b},{alpha:g})"


def luminance(hex_color: str) -> float:
    def ch(v: int) -> float:
        s = v / 255
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = (ch(v) for v in rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def fill(template: str, **values: object) -> str:
    """Replace `@@name@@` placeholders. Safe for QML/JS/SVG, which use `$`."""
    out = template
    for key, value in values.items():
        out = out.replace(f"@@{key}@@", str(value))
    if "@@" in out:
        left = out[out.index("@@") :][:40]
        raise KeyError(f"unfilled placeholder near: {left!r}")
    return out


def template(rel: str, **values: object) -> str:
    return fill((TEMPLATES / rel).read_text(), **values)


@dataclass
class Out:
    """Writes files under build/, remembering what was written."""

    root: Path
    written: list[Path]

    def write(self, rel: str, content: str | bytes) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content)
        self.written.append(path)
        return path
