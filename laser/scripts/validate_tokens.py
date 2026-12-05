#!/usr/bin/env python3
"""Validate Laser token files against DTCG 2025.10 and Laser's tier rules.

Usage:
  python validate_tokens.py                                  # tokens/laser.tokens.json (+ dark file)
  python validate_tokens.py --tokens path/to/laser.tokens.json --json
  python validate_tokens.py --strict                         # warnings also fail (CI)

Exit code: 0 = no errors, 1 = errors (or warnings with --strict), 2 = file problem.

Checks
  errors   : bad names, token+group mix, unknown/undeterminable $type, value shape,
             missing or circular aliases, alias type mismatch, tier violations,
             CSS-name collisions, dark-file paths that don't exist in the base file
  warnings : literal values in semantic/component tiers, decisions not traced to
             LASER.md, deprecated tokens still referenced, naming style, hex
             fallback mismatch, px font sizes
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import laser_color as lc  # noqa: E402
import laser_tokens as lt  # noqa: E402

NAME_STYLE = re.compile(r"^(\$root|[a-z0-9]+(-[a-z0-9]+)*)$")
TIER_ALLOWED = {  # which tiers each tier may alias
    "primitive": set(),
    "semantic": {"primitive", "semantic"},
    "component": {"semantic", "component"},
}


class Report:
    def __init__(self) -> None:
        self.items: List[Dict[str, str]] = []

    def add(self, level: str, code: str, path: str, msg: str, fix: str = "") -> None:
        self.items.append({"level": level, "code": code, "path": path, "message": msg, "fix": fix})

    def count(self, level: str) -> int:
        return sum(1 for i in self.items if i["level"] == level)


def is_alias(v: Any) -> bool:
    return (isinstance(v, str) and bool(lt.ALIAS_RE.match(v))) or (isinstance(v, dict) and set(v) == {"$ref"})


def dim_ok(v: Any) -> bool:
    if is_alias(v):
        return True
    return isinstance(v, dict) and (isinstance(v.get("value"), (int, float)) or is_alias(v.get("value"))) and v.get("unit") in ("px", "rem")


def check_value(typ: str, v: Any) -> Optional[str]:
    """Return an error message if `v` is not a valid DTCG value of `typ` (aliases allowed anywhere)."""
    if is_alias(v):
        return None
    if typ == "color":
        if not isinstance(v, dict):
            return "color value must be an object {colorSpace, components, alpha?, hex?} (DTCG 2025.10)"
        if "colorSpace" not in v or "components" not in v:
            return "color needs 'colorSpace' and 'components'"
        if not isinstance(v["components"], list) or len(v["components"]) != 3:
            return "color 'components' must be a list of 3 values"
        for c in v["components"]:
            if not (isinstance(c, (int, float)) or c == "none" or is_alias(c)):
                return "color components must be numbers, 'none' or $ref"
        if "alpha" in v and not (isinstance(v["alpha"], (int, float)) and 0 <= v["alpha"] <= 1):
            return "alpha must be a number from 0 to 1"
        if "hex" in v and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(v["hex"])):
            return "hex fallback must be 6-digit CSS hex like #6d4aff"
        return None
    if typ == "dimension":
        return None if dim_ok(v) else "dimension must be {value: number, unit: 'px' | 'rem'}"
    if typ == "duration":
        ok = isinstance(v, dict) and isinstance(v.get("value"), (int, float)) and v.get("unit") in ("ms", "s")
        return None if ok else "duration must be {value: number, unit: 'ms' | 's'}"
    if typ == "number":
        return None if isinstance(v, (int, float)) and not isinstance(v, bool) else "number must be a JSON number"
    if typ == "fontFamily":
        names = [v] if isinstance(v, str) else (v if isinstance(v, list) and v and all(isinstance(x, str) for x in v) else None)
        if names is None:
            return "fontFamily must be a string or list of strings"
        for x in names:
            if not x.strip() or lt.UNSAFE_FONT_RE.search(x):
                return f"fontFamily contains unsafe or empty font name {x!r}"
        return None
    if typ == "fontWeight":
        ok = (isinstance(v, (int, float)) and 1 <= v <= 1000) or v in lt.FONT_WEIGHTS
        return None if ok else "fontWeight must be 1-1000 or a DTCG keyword (e.g. 'semi-bold')"
    if typ == "cubicBezier":
        ok = isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v) and 0 <= v[0] <= 1 and 0 <= v[2] <= 1
        return None if ok else "cubicBezier must be [x1, y1, x2, y2] with x values from 0 to 1"
    if typ == "strokeStyle":
        if isinstance(v, str):
            ok = v in ("solid", "dashed", "dotted", "double", "groove", "ridge", "outset", "inset")
            return None if ok else "unknown strokeStyle keyword"
        ok = isinstance(v, dict) and isinstance(v.get("dashArray"), list) and v.get("lineCap") in ("round", "butt", "square")
        return None if ok else "strokeStyle object needs dashArray and lineCap"
    if typ == "border":
        if not isinstance(v, dict) or not {"color", "width", "style"} <= set(v):
            return "border needs color, width and style"
        return check_value("color", v["color"]) or check_value("dimension", v["width"]) or check_value("strokeStyle", v["style"])
    if typ == "transition":
        if not isinstance(v, dict) or not {"duration", "delay", "timingFunction"} <= set(v):
            return "transition needs duration, delay and timingFunction"
        return check_value("duration", v["duration"]) or check_value("duration", v["delay"]) or check_value("cubicBezier", v["timingFunction"])
    if typ == "shadow":
        for s in (v if isinstance(v, list) else [v]):
            if is_alias(s):
                continue
            if not isinstance(s, dict) or not {"color", "offsetX", "offsetY", "blur", "spread"} <= set(s):
                return "each shadow needs color, offsetX, offsetY, blur, spread"
            err = check_value("color", s["color"]) or next((check_value("dimension", s[k]) for k in ("offsetX", "offsetY", "blur", "spread") if check_value("dimension", s[k])), None)
            if err:
                return err
        return None
    if typ == "gradient":
        if not isinstance(v, list):
            return "gradient must be a list of {color, position}"
        for s in v:
            if is_alias(s):
                continue
            if not isinstance(s, dict) or "color" not in s or "position" not in s:
                return "gradient stops need color and position"
        return None
    if typ == "typography":
        if not isinstance(v, dict):
            return "typography must be an object"
        missing = {"fontFamily", "fontSize", "fontWeight", "lineHeight", "letterSpacing"} - set(v)
        if missing:
            return "typography is missing " + ", ".join(sorted(missing))
        return (check_value("fontFamily", v["fontFamily"]) or check_value("dimension", v["fontSize"])
                or check_value("fontWeight", v["fontWeight"]) or check_value("number", v["lineHeight"])
                or check_value("dimension", v["letterSpacing"]))
    return f"unknown type {typ!r}"


def all_refs(v: Any) -> List[str]:
    out: List[str] = []
    if isinstance(v, str):
        m = lt.ALIAS_RE.match(v)
        if m:
            out.append(m.group(1))
    elif isinstance(v, dict):
        if set(v) == {"$ref"}:
            out.append(lt.pointer_to_path(v["$ref"]))
        else:
            for x in v.values():
                out += all_refs(x)
    elif isinstance(v, list):
        for x in v:
            out += all_refs(x)
    return out


def check_structure(tree: Dict[str, Any], rep: Report, label: str) -> None:
    def walk(node: Dict[str, Any], path: List[str]) -> None:
        for k, v in node.items():
            p = ".".join(path + [k])
            if k.startswith("$"):
                if k == "$root" and not lt.is_token(v):
                    rep.add("error", "E002", p, "$root must be a token (an object with $value)")
                continue
            if any(c in k for c in "{}."):
                rep.add("error", "E002", p, f"name {k!r} contains {{, }} or . which DTCG forbids", "Use hyphens: 1-5 instead of 1.5")
            elif not NAME_STYLE.match(k):
                rep.add("warning", "W104", p, f"name {k!r} is not lowercase-kebab-case", "Use lowercase words joined by hyphens")
            if isinstance(v, dict):
                if lt.is_token(v):
                    kids = [c for c in v if not c.startswith("$")]
                    if kids:
                        rep.add("error", "E003", p, f"object has $value AND children {kids}: it can't be both a token and a group",
                                "Move the value to a $root child")
                    if "$type" in v and v["$type"] not in lt.TYPES:
                        rep.add("error", "E004", p, f"unknown $type {v['$type']!r}")
                else:
                    if "$type" in v and v["$type"] not in lt.TYPES:
                        rep.add("error", "E004", p, f"unknown group $type {v['$type']!r}")
                    walk(v, path + [k])
            elif not path:
                rep.add("error", "E009", p, "top-level entries must be groups (primitive, semantic, component)")
    walk(tree, [])
    if label == "base":
        for k in tree:
            if not k.startswith("$") and k not in lt.TIERS:
                rep.add("warning", "W109", k, f"top-level group {k!r} is not a Laser tier", "Use primitive, semantic or component")


def validate(tokens_path: str, dark_path: Optional[str]) -> Report:
    rep = Report()
    base_tree = lt.load_json(tokens_path)
    check_structure(base_tree, rep, "base")
    dark_tree = None
    if dark_path and os.path.exists(dark_path):
        dark_tree = lt.load_json(dark_path)
        check_structure(dark_tree, rep, "dark")
        base_paths = {p for p, *_ in lt.iter_tokens(base_tree)}
        for p, node, gtype, _ in lt.iter_tokens(dark_tree):
            if p not in base_paths:
                rep.add("error", "E011", p, f"{os.path.basename(dark_path)} overrides a token that doesn't exist in the base file",
                        "Add it to the base file first, or fix the path")
            elif p.startswith("primitive."):
                rep.add("warning", "W111", p, "primitives should not change per theme", "Override the semantic token instead")

    modes = {"light": lt.TokenSet(base_tree, "light")}
    if dark_tree is not None:
        modes["dark"] = lt.TokenSet(lt.overlay_mode(base_tree, dark_tree), "dark")
    meta = (base_tree.get("$extensions") or {}).get(lt.EXT) or {}
    prefix = meta.get("prefix", "")
    if prefix:
        try:
            lt.validate_prefix(prefix)
        except lt.TokenError as e:
            rep.add("error", "E002", "$extensions.laser.prefix", str(e), "Use only letters, digits, hyphens, or underscores")
            prefix = ""

    names: Dict[str, str] = {}
    untraced_groups: Dict[str, int] = {}
    for mode, ts in modes.items():
        for p, t in ts.tokens.items():
            tag = p if mode == "light" else f"{p} (dark)"
            if mode == "dark" and p in modes["light"].tokens and t.raw == modes["light"].tokens[p].raw:
                continue  # unchanged; already checked in light
            if t.type is None:
                rep.add("error", "E004", tag, "type can't be determined (no $type on token or any parent group)", "Add $type")
                continue
            if t.type not in lt.TYPES:
                continue
            err = check_value(t.type, t.raw)
            if err:
                rep.add("error", "E005", tag, err)
                continue
            try:
                ts.resolve_token(p)
            except lt.TokenError as e:
                rep.add("error", "E006", tag, str(e))
                continue
            target = t.alias_target()
            if target and target in ts.tokens:
                tt = ts.tokens[target].type
                if tt and tt != t.type:
                    rep.add("error", "E007", tag, f"type {t.type} aliases {target} of type {tt}")
            for r in all_refs(t.raw):
                rt = r.split(".", 1)[0]
                allowed = TIER_ALLOWED.get(t.tier)
                if allowed is not None and rt in lt.TIERS and rt not in allowed:
                    if t.tier == "primitive":
                        rep.add("error", "E008", tag, f"primitives hold raw values; this one aliases {r}", "Put a literal value here")
                    elif t.tier == "component" and rt == "primitive":
                        rep.add("error", "E008", tag, f"component token skips a tier by aliasing {r}",
                                "Alias a semantic token instead (create one if the job is new)")
                    else:
                        rep.add("error", "E008", tag, f"{t.tier} token may not alias {rt} tier ({r})")
                if r in ts.tokens and ts.tokens[r].deprecated:
                    rep.add("warning", "W103", tag, f"uses deprecated token {r}: {ts.tokens[r].deprecated}")
            if mode != "light":
                continue
            # literal values in upper tiers
            if t.tier in ("semantic", "component") and not target and t.type not in lt.COMPOSITE and t.type not in ("number",):
                if not t.laser.get("literal"):
                    rep.add("warning", "W101", p, f"{t.tier} token has a raw value instead of an alias",
                            'Alias a primitive, or add $extensions.laser.literal: "<reason>"')
            # trace to LASER.md decisions
            if t.tier == "semantic" and not t.laser.get("decision"):
                group = ".".join(p.split(".")[:2])
                untraced_groups[group] = untraced_groups.get(group, 0) + 1
            # hex fallback agrees with components
            raw = t.raw
            if t.type == "color" and isinstance(raw, dict) and raw.get("hex") and raw.get("colorSpace") in ("srgb", "oklch", "oklab", "hsl"):
                try:
                    comp = lt.color_hex({k: v for k, v in raw.items() if k != "hex"})
                    a, _ = lc.parse_hex(comp)
                    b, _ = lc.parse_hex(raw["hex"])
                    if max(abs(x - y) for x, y in zip(a, b)) > 2.5 / 255:
                        rep.add("warning", "W105", p, f"hex fallback {raw['hex']} doesn't match components ({comp})",
                                "Regenerate the hex from the components")
                except (lt.TokenError, ValueError):
                    pass
            if t.type == "dimension" and isinstance(raw, dict) and raw.get("unit") == "px" and (
                    p.startswith("primitive.font.size") or p.startswith("semantic.text.")):
                rep.add("warning", "W107", p, "font size in px won't scale with the user's browser text size", "Use rem")
            n = lt.css_name(p, prefix)
            if n in names and names[n] != p:
                rep.add("error", "E010", p, f"CSS name {n} collides with {names[n]}", "Rename one of them")
            names[n] = p
    for group, count in sorted(untraced_groups.items()):
        rep.add("warning", "W102", group, f"{count} semantic tokens have no decision ID (no $extensions.laser.decision here or on a parent group)",
                'Add "$extensions": {"laser": {"decision": "D-00X", "brief": ["AUD-1"]}} to the group')
    return rep


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tokens", default=os.path.join("tokens", "laser.tokens.json"))
    p.add_argument("--dark", default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = p.parse_args(argv)
    dark = args.dark or lt.default_dark_path(args.tokens)
    try:
        rep = validate(args.tokens, dark)
    except (lt.TokenError, OSError) as e:
        print(f"Cannot read tokens: {e}", file=sys.stderr)
        return 2
    errors, warnings = rep.count("error"), rep.count("warning")
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "items": rep.items}, indent=2))
    else:
        for level in ("error", "warning"):
            for i in [x for x in rep.items if x["level"] == level]:
                print(f"{level.upper():7} {i['code']}  {i['path']}\n         {i['message']}" + (f"\n         fix: {i['fix']}" if i["fix"] else ""))
        print(f"\n{errors} error(s), {warnings} warning(s) in {args.tokens}" + (" + dark theme" if os.path.exists(dark) else ""))
        if not errors and not warnings:
            print("Tokens are valid.")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
