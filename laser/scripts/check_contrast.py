#!/usr/bin/env python3
"""Check WCAG 2.x contrast for every text/background pair, in every theme.

Pairs come from the tokens file's root `$extensions.laser.contrastPairs`
(written by scaffold_tokens.py; add your own as the system grows):

  {"fg": "semantic.color.content.$root", "bg": "semantic.color.surface.$root", "min": 4.5, "label": "body text"}

AA minimums (WCAG 2.2): 4.5 normal text, 3.0 large text (24px+, or 18.66px+ bold),
3.0 for UI component boundaries and focus indicators (1.4.11).

Usage:
  python check_contrast.py                       # tokens/laser.tokens.json + dark
  python check_contrast.py --suggest             # propose a passing primitive for failures
  python check_contrast.py --json
  python check_contrast.py --pair semantic.color.content.muted semantic.color.surface.canvas

Exit code 1 if any pair fails.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import laser_color as lc  # noqa: E402
import laser_tokens as lt  # noqa: E402


def opaque(ts: lt.TokenSet, path: str, backdrop: Tuple[float, float, float]) -> Tuple[float, float, float]:
    rgb, alpha = lt.color_to_srgb(ts.value(path))
    return lc.composite(rgb, alpha, backdrop) if alpha < 1 else rgb


def ratio_for(ts: lt.TokenSet, fg: str, bg: str, canvas: Optional[str]) -> float:
    base = opaque(ts, canvas, (1.0, 1.0, 1.0)) if canvas and canvas in ts.tokens else (1.0, 1.0, 1.0)
    b = opaque(ts, bg, base)
    f = opaque(ts, fg, b)
    return lc.contrast_ratio(f, b)


def suggest(ts: lt.TokenSet, fg: str, bg: str, minimum: float) -> Optional[str]:
    """Find the primitive closest to the current fg color that passes against bg."""
    try:
        target = ts.tokens[fg].alias_target()
        while target and ts.tokens[target].alias_target():
            target = ts.tokens[target].alias_target()
    except KeyError:
        return None
    if not target or not target.startswith("primitive.color."):
        return None
    scale_path = target.rsplit(".", 1)[0]
    bg_rgb, _ = lt.color_to_srgb(ts.value(bg))
    cur_lch, _ = lt.color_to_oklch(ts.value(target))
    options = []
    for p, t in ts.tokens.items():
        if p.rsplit(".", 1)[0] == scale_path and t.type == "color":
            rgb, a = lt.color_to_srgb(ts.value(p))
            if a == 1 and lc.contrast_ratio(rgb, bg_rgb) >= minimum:
                options.append((lc.delta_e_ok(lt.color_to_oklch(ts.value(p))[0], cur_lch), p))
    return min(options)[1] if options else None


def run(tokens_path: str, dark_path: Optional[str], extra: List[Dict[str, Any]], do_suggest: bool) -> Dict[str, Any]:
    modes = lt.load_project(tokens_path, dark_path)
    meta = lt.root_laser_ext(tokens_path)
    pairs = extra or meta.get("contrastPairs", [])
    canvas = "semantic.color.surface.canvas"
    results = []
    for mode, ts in modes.items():
        for pr in pairs:
            row = {"mode": mode, **pr}
            missing = [x for x in (pr["fg"], pr["bg"]) if x not in ts.tokens]
            if missing:
                row.update(status="missing", ratio=None, note=f"token not found: {', '.join(missing)}")
            else:
                r = ratio_for(ts, pr["fg"], pr["bg"], canvas)
                row.update(ratio=round(r, 2), status="pass" if r >= pr.get("min", 4.5) else "fail")
                if row["status"] == "fail" and do_suggest:
                    s = suggest(ts, pr["fg"], pr["bg"], pr.get("min", 4.5))
                    row["suggestion"] = f"alias {s} instead" if s else "no passing step on this scale; adjust the background or the scale"
            results.append(row)
    return {"pairs": len(pairs), "results": results,
            "failed": sum(1 for r in results if r["status"] != "pass")}


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tokens", default=os.path.join("tokens", "laser.tokens.json"))
    p.add_argument("--dark", default=None)
    p.add_argument("--pair", nargs=2, metavar=("FG", "BG"), action="append", help="check a specific pair (repeatable)")
    p.add_argument("--min", type=float, default=4.5, help="minimum for --pair checks")
    p.add_argument("--suggest", action="store_true")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    dark = args.dark or lt.default_dark_path(args.tokens)
    extra = [{"fg": f, "bg": b, "min": args.min, "label": "manual check"} for f, b in (args.pair or [])]
    try:
        out = run(args.tokens, dark, extra, args.suggest)
    except lt.TokenError as e:
        print(f"Cannot check contrast: {e}\nRun validate_tokens.py first.", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        if not out["pairs"]:
            print("No contrast pairs defined. Add $extensions.laser.contrastPairs to the tokens file or use --pair.")
            return 1
        for r in out["results"]:
            mark = {"pass": "pass", "fail": "FAIL", "missing": "MISSING"}[r["status"]]
            ratio = f"{r['ratio']:5.2f}:1" if r["ratio"] is not None else "   -   "
            print(f"{mark:7} {r['mode']:5} {ratio} (min {r.get('min', 4.5)})  {r.get('label', '')}")
            if r["status"] != "pass":
                print(f"        {r['fg']}  on  {r['bg']}")
                if r.get("note"):
                    print(f"        {r['note']}")
                if r.get("suggestion"):
                    print(f"        suggestion: {r['suggestion']}")
        total = len(out["results"])
        print(f"\n{total - out['failed']}/{total} checks pass" + ("" if not out["failed"] else f", {out['failed']} need fixing"))
    return 1 if out["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
