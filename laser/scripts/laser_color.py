#!/usr/bin/env python3
"""Laser color math: OKLCH <-> sRGB, gamut mapping, WCAG contrast, palettes.

Standard library only, so it runs anywhere Python 3.8+ runs (Windows, macOS,
Linux, claude.ai sandbox) with no installs.

CLI examples:
  python laser_color.py palette --seed "#6D4AFF" --name brand
  python laser_color.py palette --seed "#6D4AFF" --name brand --anchor --json
  python laser_color.py contrast "#6D4AFF" "#FFFFFF"
  python laser_color.py convert "#6D4AFF"
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from typing import Dict, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Conversions (Bjorn Ottosson's OKLab, https://bottosson.github.io/posts/oklab/)
# ---------------------------------------------------------------------------

def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c: float) -> float:
    if c <= 0.0031308:
        return 12.92 * c
    return 1.055 * (c ** (1 / 2.4)) - 0.055


def srgb_to_oklab(rgb: Sequence[float]) -> Tuple[float, float, float]:
    r, g, b = (_srgb_to_linear(x) for x in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def oklab_to_linear_srgb(lab: Sequence[float]) -> Tuple[float, float, float]:
    L, a, b = lab
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )


def oklch_to_oklab(lch: Sequence[float]) -> Tuple[float, float, float]:
    L, C, H = lch
    h = math.radians(H or 0.0)
    return (L, C * math.cos(h), C * math.sin(h))


def oklab_to_oklch(lab: Sequence[float]) -> Tuple[float, float, float]:
    L, a, b = lab
    C = math.hypot(a, b)
    H = math.degrees(math.atan2(b, a)) % 360 if C > 1e-7 else 0.0
    return (L, C, H)


def srgb_to_oklch(rgb: Sequence[float]) -> Tuple[float, float, float]:
    return oklab_to_oklch(srgb_to_oklab(rgb))


def oklch_to_srgb_unclamped(lch: Sequence[float]) -> Tuple[float, float, float]:
    lin = oklab_to_linear_srgb(oklch_to_oklab(lch))
    return tuple(_linear_to_srgb(x) if x >= 0 else -_linear_to_srgb(-x) for x in lin)  # type: ignore


def in_gamut(lch: Sequence[float], eps: float = 1e-4) -> bool:
    return all(-eps <= c <= 1 + eps for c in oklch_to_srgb_unclamped(lch))


def gamut_map(lch: Sequence[float]) -> Tuple[float, float, float]:
    """Keep lightness and hue, reduce chroma until the color fits in sRGB."""
    L, C, H = lch
    L = min(max(L, 0.0), 1.0)
    if in_gamut((L, C, H)):
        return (L, C, H)
    lo, hi = 0.0, C
    for _ in range(40):
        mid = (lo + hi) / 2
        if in_gamut((L, mid, H)):
            lo = mid
        else:
            hi = mid
    return (L, lo, H)


def oklch_to_srgb(lch: Sequence[float]) -> Tuple[float, float, float]:
    rgb = oklch_to_srgb_unclamped(gamut_map(lch))
    return tuple(min(max(c, 0.0), 1.0) for c in rgb)  # type: ignore


# ---------------------------------------------------------------------------
# Parsing and formatting
# ---------------------------------------------------------------------------

_HEX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
_OKLCH = re.compile(
    r"^oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+)(?:deg)?\s*(?:/\s*([\d.]+)(%?))?\s*\)$",
    re.I,
)


def parse_hex(text: str) -> Tuple[Tuple[float, float, float], float]:
    m = _HEX.match(text.strip())
    if not m:
        raise ValueError(f"Not a hex color: {text!r}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    rgb = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    alpha = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    return rgb, alpha  # type: ignore


def parse_color(text: str) -> Tuple[Tuple[float, float, float], float]:
    """Parse '#rrggbb', '#rgb', '#rrggbbaa' or 'oklch(L C H / a)'. Returns (oklch, alpha)."""
    t = text.strip()
    m = _OKLCH.match(t)
    if m:
        L = float(m.group(1)) / (100 if m.group(2) else 1)
        alpha = 1.0
        if m.group(5):
            alpha = float(m.group(5)) / (100 if m.group(6) else 1)
        return (L, float(m.group(3)), float(m.group(4))), alpha
    rgb, alpha = parse_hex(t)
    return srgb_to_oklch(rgb), alpha


def to_hex(rgb: Sequence[float]) -> str:
    return "#" + "".join(f"{round(min(max(c, 0), 1) * 255):02x}" for c in rgb)


def oklch_hex(lch: Sequence[float]) -> str:
    return to_hex(oklch_to_srgb(lch))


def fmt_oklch(lch: Sequence[float], alpha: float = 1.0) -> str:
    L, C, H = lch
    base = f"oklch({L * 100:.2f}% {C:.4f} {H:.2f}"
    return base + (f" / {alpha:.3g})" if alpha < 1 else ")")


def round_lch(lch: Sequence[float]) -> List[float]:
    L, C, H = lch
    return [round(L, 4), round(C, 4), round(H, 2)]


# ---------------------------------------------------------------------------
# WCAG 2.x contrast
# ---------------------------------------------------------------------------

def relative_luminance(rgb: Sequence[float]) -> float:
    r, g, b = (_srgb_to_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def composite(fg: Sequence[float], alpha: float, bg: Sequence[float]) -> Tuple[float, float, float]:
    """Blend a translucent sRGB color over an opaque one (simple sRGB alpha blend, like browsers)."""
    return tuple(f * alpha + b * (1 - alpha) for f, b in zip(fg, bg))  # type: ignore


def contrast_ratio(rgb1: Sequence[float], rgb2: Sequence[float]) -> float:
    l1, l2 = relative_luminance(rgb1), relative_luminance(rgb2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def delta_e_ok(lch1: Sequence[float], lch2: Sequence[float]) -> float:
    """Perceptual distance in OKLab (about 0.02 = just noticeable)."""
    a, b = oklch_to_oklab(lch1), oklch_to_oklab(lch2)
    return math.dist(a, b)


# ---------------------------------------------------------------------------
# Palettes
# ---------------------------------------------------------------------------

STEPS = ["50", "100", "200", "300", "400", "500", "600", "700", "800", "900", "950"]
# Target OKLCH lightness per step. Chosen so steps look evenly spaced and so
# 600+ on white and 300- on near-black usually pass 4.5:1 for most hues.
LIGHTNESS = [0.975, 0.945, 0.890, 0.820, 0.730, 0.640, 0.555, 0.470, 0.390, 0.310, 0.235]
# How much of the seed's chroma each step keeps (colorful mid-tones, calmer ends).
CHROMA_CURVE = [0.12, 0.24, 0.45, 0.68, 0.88, 1.00, 1.00, 0.92, 0.80, 0.66, 0.52]


def generate_scale(seed: Sequence[float], anchor: bool = False,
                   chroma_override: Optional[float] = None) -> Dict[str, Dict]:
    """Build an 11-step scale (50-950) from a seed OKLCH color.

    anchor=True swaps the step closest in lightness for the exact seed, so a
    brand color is preserved byte-for-byte. Returns {step: {"oklch", "hex", "seed"}}.
    """
    L0, C0, H0 = seed
    C0 = chroma_override if chroma_override is not None else C0
    nearest = min(range(len(STEPS)), key=lambda i: abs(LIGHTNESS[i] - L0))
    scale: Dict[str, Dict] = {}
    for i, step in enumerate(STEPS):
        if anchor and i == nearest and chroma_override is None:
            lch = gamut_map(seed)
            is_seed = True
        else:
            lch = gamut_map((LIGHTNESS[i], C0 * CHROMA_CURVE[i], H0))
            is_seed = False
        scale[step] = {"oklch": round_lch(lch), "hex": oklch_hex(lch), "seed": is_seed}
    return scale


def neutral_scale(hue: float, chroma: float) -> Dict[str, Dict]:
    """Neutral ramp with optional tint, plus '0' (white) and '1000' (deepest)."""
    scale: Dict[str, Dict] = {"0": {"oklch": [1.0, 0.0, 0.0], "hex": "#ffffff", "seed": False}}
    for i, step in enumerate(STEPS):
        # Tint is strongest in the middle and fades at both ends.
        c = chroma * (0.55 + 0.45 * math.sin(math.pi * (i + 1) / (len(STEPS) + 1)))
        lch = gamut_map((LIGHTNESS[i], c, hue))
        scale[step] = {"oklch": round_lch(lch), "hex": oklch_hex(lch), "seed": False}
    deep = gamut_map((0.16, chroma * 0.6, hue))
    scale["1000"] = {"oklch": round_lch(deep), "hex": oklch_hex(deep), "seed": False}
    return scale


def first_step_meeting(scale: Dict[str, Dict], against_hex: str, minimum: float,
                       steps: Sequence[str]) -> Optional[str]:
    """First step (in the given order) whose contrast against a color meets `minimum`."""
    bg, _ = parse_hex(against_hex)
    for s in steps:
        if s in scale:
            fg, _ = parse_hex(scale[s]["hex"])
            if contrast_ratio(fg, bg) >= minimum:
                return s
    return None


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _cmd_palette(args: argparse.Namespace) -> int:
    seed, _ = parse_color(args.seed)
    scale = generate_scale(seed, anchor=args.anchor)
    if args.json:
        print(json.dumps({args.name: scale}, indent=2))
        return 0
    white, black = (1.0, 1.0, 1.0), (0.0, 0.0, 0.0)
    print(f"{args.name} scale from {args.seed}  (seed oklch {round_lch(seed)})")
    print(f"{'step':>5}  {'hex':8}  {'oklch':28}  {'vs white':>8}  {'vs black':>8}")
    for step, info in scale.items():
        rgb, _ = parse_hex(info["hex"])
        mark = "  <- seed" if info["seed"] else ""
        print(f"{step:>5}  {info['hex']:8}  {fmt_oklch(info['oklch']):28}  "
              f"{contrast_ratio(rgb, white):8.2f}  {contrast_ratio(rgb, black):8.2f}{mark}")
    return 0


def _cmd_contrast(args: argparse.Namespace) -> int:
    fg_lch, fa = parse_color(args.fg)
    bg_lch, _ = parse_color(args.bg)
    bg = oklch_to_srgb(bg_lch)
    fg = composite(oklch_to_srgb(fg_lch), fa, bg)
    ratio = contrast_ratio(fg, bg)
    print(f"{ratio:.2f}:1")
    print(f"  normal text (AA 4.5): {'pass' if ratio >= 4.5 else 'FAIL'}")
    print(f"  large text / UI parts / focus indicator (AA 3.0): {'pass' if ratio >= 3 else 'FAIL'}")
    return 0 if ratio >= args.min else 1


def _cmd_convert(args: argparse.Namespace) -> int:
    lch, alpha = parse_color(args.color)
    print(json.dumps({"oklch": round_lch(lch), "alpha": alpha, "hex": oklch_hex(lch),
                      "css": fmt_oklch(lch, alpha), "inGamut": in_gamut(lch)}, indent=2))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("palette", help="generate a 50-950 scale from a seed color")
    pp.add_argument("--seed", required=True, help='hex like "#6D4AFF" or "oklch(0.55 0.25 285)"')
    pp.add_argument("--name", default="brand")
    pp.add_argument("--anchor", action="store_true", help="keep the exact seed at its nearest step")
    pp.add_argument("--json", action="store_true")
    pp.set_defaults(func=_cmd_palette)
    pc = sub.add_parser("contrast", help="WCAG 2.x contrast ratio of two colors")
    pc.add_argument("fg")
    pc.add_argument("bg")
    pc.add_argument("--min", type=float, default=4.5)
    pc.set_defaults(func=_cmd_contrast)
    pv = sub.add_parser("convert", help="convert a color to OKLCH/hex")
    pv.add_argument("color")
    pv.set_defaults(func=_cmd_convert)
    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
