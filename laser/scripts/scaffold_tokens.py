#!/usr/bin/env python3
"""Generate a complete 3-tier DTCG token set from a Laser spec (laser.spec.json).

The spec holds the user's approved Phase 1 decisions (brand color, fonts,
density, corners, motion...). This script turns them into:

  tokens/laser.tokens.json        primitives + semantic (light) + components
  tokens/laser.dark.tokens.json   only the semantic values that change in dark

It picks shades by measuring WCAG contrast, so text/background pairs pass AA
by construction; check_contrast.py re-verifies after any hand edit.

Usage:
  python scaffold_tokens.py laser.spec.json --out tokens/
  python scaffold_tokens.py laser.spec.json --out tokens/ --force   # overwrite
  python scaffold_tokens.py --example > laser.spec.json             # starter spec

Anything the spec leaves out gets a documented default, printed as ASSUMED so
Laser can record it in LASER.md and confirm it with the user.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import laser_color as lc  # noqa: E402
import laser_tokens as lt  # noqa: E402

EXAMPLE_SPEC = {
    "system": {"name": "Example", "version": "0.1.0", "prefix": ""},
    "color": {
        "brand": {"seed": "#6D4AFF", "anchor": True},
        "accent": None,
        "neutral": {"tint": "brand", "chroma": 0.012},
        "status": {"success": None, "warning": None, "danger": None, "info": None},
    },
    "typography": {
        "families": {
            "body": ["Inter", "system-ui", "sans-serif"],
            "heading": ["Inter", "system-ui", "sans-serif"],
            "mono": ["JetBrains Mono", "ui-monospace", "monospace"],
        },
        "baseSize": 16,
        "ratio": 1.2,
        "weights": {"regular": 400, "medium": 500, "semibold": 600, "bold": 700},
    },
    "space": {"base": 4},
    "density": "comfortable",
    "radius": {"control": 6, "container": 12, "dialog": 16},
    "elevation": "soft",
    "motion": "spring",
    "focus": {"style": "glow", "color": "brand", "width": 2, "offset": 2},
    "themes": ["light", "dark"],
    "components": ["button", "input", "card"],
    "trace": {
        "primitive.color.brand": {"decision": "D-001", "brief": ["BRD-1"]},
        "semantic.color": {"decision": "D-002", "brief": ["AUD-1", "TEC-3"]},
    },
}

STATUS_HUES = {"success": 150.0, "warning": 70.0, "danger": 27.0, "info": 245.0}
STATUS_CHROMA = {"success": 0.17, "warning": 0.17, "danger": 0.21, "info": 0.16}
SPACE_STEPS = [0, 0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 14, 16, 20, 24, 32]
DENSITY = {
    "compact": {
        "inset": {"xs": 1, "sm": 2, "md": 3, "lg": 4, "xl": 6},
        "stack": {"xs": 1, "sm": 2, "md": 3, "lg": 4, "xl": 6, "2xl": 8},
        "inline": {"xs": 1, "sm": 1.5, "md": 2, "lg": 3},
        "section": {"sm": 8, "md": 12, "lg": 16},
        "control": {"sm": 28, "md": 32, "lg": 40},
    },
    "comfortable": {
        "inset": {"xs": 1, "sm": 2, "md": 4, "lg": 6, "xl": 8},
        "stack": {"xs": 1, "sm": 2, "md": 4, "lg": 6, "xl": 8, "2xl": 12},
        "inline": {"xs": 1, "sm": 2, "md": 3, "lg": 4},
        "section": {"sm": 12, "md": 16, "lg": 24},
        "control": {"sm": 32, "md": 40, "lg": 48},
    },
    "spacious": {
        "inset": {"xs": 2, "sm": 3, "md": 6, "lg": 8, "xl": 12},
        "stack": {"xs": 2, "sm": 3, "md": 6, "lg": 8, "xl": 12, "2xl": 16},
        "inline": {"xs": 1.5, "sm": 2, "md": 4, "lg": 6},
        "section": {"sm": 16, "md": 24, "lg": 32},
        "control": {"sm": 36, "md": 44, "lg": 52},
    },
}
MOTION = {
    "none": {"instant": 0, "fast": 100, "base": 150, "slow": 150, "emphasis": "standard", "enter": "standard"},
    "subtle": {"instant": 50, "fast": 150, "base": 200, "slow": 300, "emphasis": "decelerate", "enter": "decelerate"},
    "spring": {"instant": 50, "fast": 150, "base": 250, "slow": 400, "emphasis": "spring", "enter": "spring-soft"},
}
EASINGS = {
    "linear": [0, 0, 1, 1],
    "standard": [0.2, 0, 0, 1],
    "decelerate": [0, 0, 0, 1],
    "accelerate": [0.3, 0, 1, 1],
    "spring": [0.34, 1.56, 0.64, 1],       # overshoots ~10%, then settles
    "spring-soft": [0.34, 1.25, 0.64, 1],  # gentler overshoot for entrances
}


class Scaffold:
    def __init__(self, spec: Dict[str, Any]):
        self.spec = spec
        self.assumed: List[str] = []
        self.base: Dict[str, Any] = {}
        self.dark: Dict[str, Any] = {}
        self.scales: Dict[str, Dict[str, Dict]] = {}
        self.pairs: List[Dict[str, Any]] = []

    # -- helpers ------------------------------------------------------------
    def get(self, dotted: str, default: Any) -> Any:
        node: Any = self.spec
        for seg in dotted.split("."):
            if not isinstance(node, dict) or node.get(seg) is None:
                self.assumed.append(f"{dotted} = {json.dumps(default)}")
                return default
            node = node[seg]
        return node

    def require(self, dotted: str) -> Any:
        node: Any = self.spec
        for seg in dotted.split("."):
            if not isinstance(node, dict) or node.get(seg) in (None, "", []):
                raise SystemExit(f"Spec is missing '{dotted}'. Decide it with the user in Phase 1, then re-run.")
            node = node[seg]
        return node

    @staticmethod
    def put(tree: Dict[str, Any], path: str, node: Dict[str, Any]) -> None:
        cur = tree
        parts = path.split(".")
        for p in parts[:-1]:
            cur = cur.setdefault(p, {})
        cur[parts[-1]] = node

    def hex(self, scale: str, step: str) -> str:
        return self.scales[scale][step]["hex"]

    @staticmethod
    def ratio(hex1: str, hex2: str) -> float:
        return lc.contrast_ratio(lc.parse_hex(hex1)[0], lc.parse_hex(hex2)[0])

    def pick(self, scale: str, candidates: Sequence[str], against: Sequence[str], minimum: float) -> str:
        """First candidate step meeting `minimum` against every hex in `against`."""
        for s in candidates:
            if all(self.ratio(self.hex(scale, s), a) >= minimum for a in against):
                return s
        best = max(candidates, key=lambda s: min(self.ratio(self.hex(scale, s), a) for a in against))
        self.assumed.append(f"WARNING {scale}: no step in {list(candidates)} reaches {minimum}:1; used {best}")
        return best

    def pick_action(self, scale: str, order: Sequence[str], light_text: str, dark_text: str) -> Tuple[str, str, str, str]:
        """Choose (rest, hover, active, text) for a filled button that keeps 4.5:1 in every state."""
        steps = lc.STEPS
        for s in order:
            for text_name, text_hex in (("light", light_text), ("dark", dark_text)):
                if self.ratio(self.hex(scale, s), text_hex) < 4.5:
                    continue
                i = steps.index(s)
                direction = 1 if text_name == "light" else -1  # darker under light text, lighter under dark text
                hi, ai = i + direction, i + 2 * direction
                if not (0 <= hi < len(steps) and 0 <= ai < len(steps)):
                    continue
                hover, active = steps[hi], steps[ai]
                if all(self.ratio(self.hex(scale, x), text_hex) >= 4.5 for x in (hover, active)):
                    return s, hover, active, text_name
        raise SystemExit(f"Could not find an accessible filled-button color in '{scale}'. Try a different seed.")

    @staticmethod
    def ref(path: str) -> str:
        return "{" + path + "}"

    def pair(self, fg: str, bg: str, minimum: float, label: str) -> None:
        self.pairs.append({"fg": fg, "bg": bg, "min": minimum, "label": label})

    # -- primitives ---------------------------------------------------------
    def build_colors(self) -> None:
        brand = self.require("color.brand.seed")
        anchor = self.get("color.brand.anchor", True)
        brand_lch, _ = lc.parse_color(brand)
        self.scales["brand"] = lc.generate_scale(brand_lch, anchor=anchor)
        accent = (self.spec.get("color") or {}).get("accent")
        if accent and accent.get("seed"):
            self.scales["accent"] = lc.generate_scale(lc.parse_color(accent["seed"])[0], anchor=accent.get("anchor", False))
        neutral = self.get("color.neutral", {"tint": "brand", "chroma": 0.012})
        tint = neutral.get("tint", "brand")
        chroma = float(neutral.get("chroma", 0.012))
        if tint in (None, "none"):
            hue, chroma = 0.0, 0.0
        elif tint == "brand":
            hue = brand_lch[2]
        elif tint == "accent" and "accent" in self.scales:
            hue = lc.parse_color(accent["seed"])[0][2]
        else:
            hue = float(tint)
        self.scales["neutral"] = lc.neutral_scale(hue, chroma)
        status = (self.spec.get("color") or {}).get("status") or {}
        for name, h in STATUS_HUES.items():
            seed = status.get(name)
            if seed:
                lch = lc.parse_color(seed)[0]
            else:
                lch = (0.6, STATUS_CHROMA[name], h)
                self.assumed.append(f"color.status.{name} = oklch(0.6 {STATUS_CHROMA[name]} {h}) (default hue)")
            self.scales[name] = lc.generate_scale(lch, anchor=bool(seed))
        group: Dict[str, Any] = {"$type": "color", "$description": "Raw color scales. Never use directly in components; alias them from semantic tokens."}
        for name, scale in self.scales.items():
            g: Dict[str, Any] = {}
            for step, info in scale.items():
                node: Dict[str, Any] = {"$value": lt.make_color(info["oklch"])}
                if info.get("seed"):
                    node["$description"] = "Exact brand seed color."
                g[step] = node
            group[name] = g
        # Translucent colors for shadows, scrims and the focus glow.
        n1000 = self.scales["neutral"]["1000"]["oklch"]
        alpha: Dict[str, Any] = {"$description": "Translucent colors for shadows, scrims and glows."}
        for a in (0, 4, 8, 12, 16, 24, 40, 60):
            alpha[f"shadow-{a}"] = {"$value": lt.make_color(n1000, a / 100) if a else {"colorSpace": "srgb", "components": [0, 0, 0], "alpha": 0, "hex": "#000000"}}
        group["alpha"] = alpha
        self.base["primitive"]["color"] = group

    def add_glow_colors(self, focus_scale: str, light_step: str, dark_step: str) -> None:
        alpha = self.base["primitive"]["color"]["alpha"]
        for mode, step in (("light", light_step), ("dark", dark_step)):
            lch = self.scales[focus_scale][step]["oklch"]
            alpha[f"{focus_scale}-{step}-glow"] = {"$value": lt.make_color(lch, 0.4 if mode == "light" else 0.5)}

    def build_scales(self) -> None:
        base = float(self.get("space.base", 4))
        space: Dict[str, Any] = {"$type": "dimension", "$description": f"Spacing scale, multiples of a {base:g}px base. Names are multiples (1-5 = 1.5x)."}
        for s in SPACE_STEPS:
            space[str(s).replace(".", "-").replace("-0", "") if s != 0 else "0"] = {"$value": {"value": round(s * base / 16, 4), "unit": "rem"}}
        self.base["primitive"]["space"] = space
        self.base_px = base

        radius_spec = self.get("radius", {"control": 6, "container": 12, "dialog": 16})
        r_values = sorted({0, 2, 4, 6, 8, 12, 16, 24} | {int(v) for v in radius_spec.values() if v is not None and v < 9999})
        radius: Dict[str, Any] = {"$type": "dimension", "$description": "Corner radius scale in px."}
        for r in r_values:
            radius[str(r)] = {"$value": {"value": r, "unit": "px"}}
        radius["full"] = {"$value": {"value": 9999, "unit": "px"}}
        self.base["primitive"]["radius"] = radius

        density = self.get("density", "comfortable")
        if density not in DENSITY:
            raise SystemExit(f"density must be one of {list(DENSITY)}")
        self.density = DENSITY[density]
        sizes: Dict[str, Any] = {"$type": "dimension", "$description": "Fixed sizes (control heights, touch targets) in px."}
        for px in sorted({24, 44} | set(self.density["control"].values())):
            sizes[str(px)] = {"$value": {"value": px, "unit": "px"}}
        self.base["primitive"]["size"] = sizes

        typo = self.spec.get("typography") or {}
        fams = typo.get("families") or {}
        body = self.require("typography.families.body")
        heading = fams.get("heading") or body
        if not fams.get("heading"):
            self.assumed.append("typography.families.heading = same as body")
        mono = fams.get("mono") or ["ui-monospace", "SFMono-Regular", "Menlo", "Consolas", "monospace"]
        if not fams.get("mono"):
            self.assumed.append("typography.families.mono = system monospace stack")
        self.base["primitive"]["font"] = {
            "family": {"$type": "fontFamily", "body": {"$value": body}, "heading": {"$value": heading}, "mono": {"$value": mono}},
        }
        weights = self.get("typography.weights", {"regular": 400, "medium": 500, "semibold": 600, "bold": 700})
        self.weights = weights
        self.base["primitive"]["font"]["weight"] = {"$type": "fontWeight", **{str(w): {"$value": int(w)} for w in sorted(set(weights.values()))}}
        base_size = float(self.get("typography.baseSize", 16))
        ratio = float(self.get("typography.ratio", 1.2))
        names = ["xs", "sm", "base", "lg", "xl", "2xl", "3xl", "4xl", "5xl"]
        self.type_px: Dict[str, int] = {}
        for i, n in enumerate(names):
            px = round(base_size * ratio ** (i - 2))
            px = max(px, 12)  # nothing smaller than 12px
            if self.type_px and px <= max(self.type_px.values()):
                px = max(self.type_px.values()) + 1
            self.type_px[n] = px
        self.base["primitive"]["font"]["size"] = {
            "$type": "dimension", "$description": f"Type scale: base {base_size:g}px, ratio {ratio:g}. In rem so text follows the user's browser font size.",
            **{str(px): {"$value": {"value": round(px / 16, 4), "unit": "rem"}} for px in sorted(set(self.type_px.values()))},
        }
        self.base["primitive"]["line-height"] = {
            "$type": "number", "$description": "Unitless line heights (x100 in the name).",
            "115": {"$value": 1.15}, "130": {"$value": 1.3}, "150": {"$value": 1.5}, "165": {"$value": 1.65},
        }
        self.base["primitive"]["duration"] = {"$type": "duration", **{str(d): {"$value": {"value": d, "unit": "ms"}} for d in (0, 50, 100, 150, 200, 250, 300, 400, 500)}}
        self.base["primitive"]["easing"] = {"$type": "cubicBezier", **{k: {"$value": v} for k, v in EASINGS.items()}}

    def space_ref(self, multiple: float) -> str:
        key = "0" if multiple == 0 else str(multiple).replace(".", "-").replace("-0", "")
        if multiple not in SPACE_STEPS:
            raise SystemExit(f"Internal: space multiple {multiple} not in scale")
        return self.ref(f"primitive.space.{key}")

    # -- semantic -----------------------------------------------------------
    def build_semantic_colors(self) -> None:
        N = "primitive.color.neutral"
        light_bg = [self.hex("neutral", "0"), self.hex("neutral", "50")]
        dark_bg = [self.hex("neutral", "900"), self.hex("neutral", "950")]
        dark_raised = self.hex("neutral", "800")
        light_text, dark_text = self.hex("neutral", "0"), self.hex("neutral", "950")

        L: Dict[str, str] = {}
        D: Dict[str, str] = {}

        def both(path: str, light_ref: str, dark_ref: str) -> None:
            L[path], D[path] = light_ref, dark_ref

        both("surface.canvas", f"{N}.50", f"{N}.950")
        both("surface.$root", f"{N}.0", f"{N}.900")
        both("surface.raised", f"{N}.0", f"{N}.800")
        both("surface.sunken", f"{N}.100", f"{N}.1000")
        both("surface.overlay", f"{N}.0", f"{N}.800")
        both("surface.inverse", f"{N}.900", f"{N}.50")
        both("content.$root", f"{N}.900", f"{N}.50")
        # secondary sits one step closer to the primary text than muted, so the hierarchy stays visible.
        sec_l = self.pick("neutral", ["800", "700"], light_bg + [self.hex("neutral", "100")], 4.5)
        sec_d = self.pick("neutral", ["200", "300"], dark_bg + [dark_raised], 4.5)
        mut_l = self.pick("neutral", ["600", "700"], light_bg, 4.5)
        mut_d = self.pick("neutral", ["400", "300"], dark_bg + [dark_raised], 4.5)
        both("content.secondary", f"{N}.{sec_l}", f"{N}.{sec_d}")
        both("content.muted", f"{N}.{mut_l}", f"{N}.{mut_d}")
        both("content.disabled", f"{N}.400", f"{N}.600")
        both("content.inverse", f"{N}.0", f"{N}.950")
        both("line.$root", f"{N}.200", f"{N}.700")
        both("line.subtle", f"{N}.100", f"{N}.800")
        ls_l = self.pick("neutral", ["500", "600"], light_bg, 3)
        ls_d = self.pick("neutral", ["500", "400", "300"], dark_bg + [dark_raised], 3)
        both("line.strong", f"{N}.{ls_l}", f"{N}.{ls_d}")

        # Filled actions: every state keeps 4.5:1 with its text.
        B = "primitive.color.brand"
        seed_step = next((s for s, i in self.scales["brand"].items() if i.get("seed")), "600")
        si = lc.STEPS.index(seed_step)
        light_order = sorted(lc.STEPS[3:10], key=lambda s: abs(lc.STEPS.index(s) - si))
        rest, hov, act, txt = self.pick_action("brand", light_order, light_text, dark_text)
        if rest != seed_step:
            self.assumed.append(
                f"NOTE brand seed {self.hex('brand', seed_step)} sits at step {seed_step}, but the filled primary button "
                f"uses step {rest} (light) so its text keeps 4.5:1. The exact brand color is not the button color; "
                f"tell the user and record it in LASER.md.")
        both("action.primary.$root", f"{B}.{rest}", "")
        L["action.primary.hover"], L["action.primary.active"] = f"{B}.{hov}", f"{B}.{act}"
        on_l = f"{N}.0" if txt == "light" else f"{N}.950"
        rest_d, hov_d, act_d, txt_d = self.pick_action("brand", ["400", "300", "500", "200", "600"], light_text, dark_text)
        D["action.primary.$root"], D["action.primary.hover"], D["action.primary.active"] = f"{B}.{rest_d}", f"{B}.{hov_d}", f"{B}.{act_d}"
        on_d = f"{N}.0" if txt_d == "light" else f"{N}.950"
        both("content.on-action", on_l, on_d)
        both("action.primary.subtle", f"{B}.50", f"{B}.950")
        both("action.primary.subtle-hover", f"{B}.100", f"{B}.900")
        both("action.secondary.$root", f"{N}.100", f"{N}.800")
        both("action.secondary.hover", f"{N}.200", f"{N}.700")
        both("action.secondary.active", f"{N}.300", f"{N}.600")
        R = "primitive.color.danger"
        r, rh, ra, rt = self.pick_action("danger", ["600", "700", "500", "800"], light_text, dark_text)
        rd, rhd, rad, rtd = self.pick_action("danger", ["400", "300", "500", "200"], light_text, dark_text)
        both("action.danger.$root", f"{R}.{r}", f"{R}.{rd}")
        both("action.danger.hover", f"{R}.{rh}", f"{R}.{rhd}")
        both("action.danger.active", f"{R}.{ra}", f"{R}.{rad}")
        both("content.on-danger", f"{N}.0" if rt == "light" else f"{N}.950", f"{N}.0" if rtd == "light" else f"{N}.950")
        if "accent" in self.scales:
            A = "primitive.color.accent"
            a, ah, aa, at = self.pick_action("accent", ["500", "600", "400", "700"], light_text, dark_text)
            ad, ahd, aad, atd = self.pick_action("accent", ["400", "300", "500"], light_text, dark_text)
            both("action.accent.$root", f"{A}.{a}", f"{A}.{ad}")
            both("action.accent.hover", f"{A}.{ah}", f"{A}.{ahd}")
            both("content.on-accent", f"{N}.0" if at == "light" else f"{N}.950", f"{N}.0" if atd == "light" else f"{N}.950")

        link_l = self.pick("brand", ["600", "700", "800"], light_bg, 4.5)
        link_d = self.pick("brand", ["300", "200", "400"], dark_bg + [dark_raised], 4.5)
        both("content.link", f"{B}.{link_l}", f"{B}.{link_d}")
        lh_l = lc.STEPS[min(lc.STEPS.index(link_l) + 1, 10)]
        lh_d = lc.STEPS[max(lc.STEPS.index(link_d) - 1, 0)]
        both("content.link-hover", f"{B}.{lh_l}", f"{B}.{lh_d}")

        for st in STATUS_HUES:
            S = f"primitive.color.{st}"
            fg_l = self.pick(st, ["700", "800", "900"], [self.hex(st, "50")] + light_bg, 4.5)
            fg_d = self.pick(st, ["300", "200", "100"], [self.hex(st, "950")] + dark_bg + [dark_raised], 4.5)
            both(f"status.{st}.fg", f"{S}.{fg_l}", f"{S}.{fg_d}")
            both(f"status.{st}.bg", f"{S}.50", f"{S}.950")
            both(f"status.{st}.line", f"{S}.200", f"{S}.800")

        focus_cfg = self.get("focus", {"style": "ring", "color": "brand", "width": 2, "offset": 2})
        fscale = focus_cfg.get("color", "brand")
        if fscale not in self.scales:
            fscale = "brand"
        f_l = self.pick(fscale, ["500", "600", "700"], light_bg, 3)
        f_d = self.pick(fscale, ["400", "300", "200"], dark_bg + [dark_raised], 3)
        both("focus.ring", f"primitive.color.{fscale}.{f_l}", f"primitive.color.{fscale}.{f_d}")
        self.add_glow_colors(fscale, f_l, f_d)
        both("focus.glow", f"primitive.color.alpha.{fscale}-{f_l}-glow", f"primitive.color.alpha.{fscale}-{f_d}-glow")
        hl = "accent" if "accent" in self.scales else "brand"
        both("highlight", f"primitive.color.{hl}.100", f"primitive.color.{hl}.900")
        both("scrim", "primitive.color.alpha.shadow-40", "primitive.color.alpha.shadow-60")
        self.focus_cfg = focus_cfg

        sem: Dict[str, Any] = {"$type": "color", "$description": "Colors by job, not by hue. Components use these (or component tokens), never primitives."}
        dk: Dict[str, Any] = {}
        for path, target in L.items():
            self.put(sem, path, {"$value": self.ref(target)})
        for path, target in D.items():
            if target and target != L.get(path):
                self.put(dk, path, {"$value": self.ref(target)})
        self.base["semantic"]["color"] = sem
        self.dark.setdefault("semantic", {})["color"] = dk

        C = "semantic.color"
        for bg in ("surface.$root", "surface.canvas", "surface.raised", "surface.sunken"):
            self.pair(f"{C}.content.$root", f"{C}.{bg}", 4.5, f"body text on {bg}")
        for fg in ("content.secondary", "content.muted", "content.link"):
            for bg in ("surface.$root", "surface.canvas", "surface.raised"):
                self.pair(f"{C}.{fg}", f"{C}.{bg}", 4.5, f"{fg} on {bg}")
        for st in ("$root", "hover", "active"):
            self.pair(f"{C}.content.on-action", f"{C}.action.primary.{st}", 4.5, f"primary button text ({st})")
            self.pair(f"{C}.content.on-danger", f"{C}.action.danger.{st}", 4.5, f"danger button text ({st})")
        for st in ("$root", "hover"):
            self.pair(f"{C}.content.$root", f"{C}.action.secondary.{st}", 4.5, f"secondary button text ({st})")
        if "accent" in self.scales:
            self.pair(f"{C}.content.on-accent", f"{C}.action.accent.$root", 4.5, "accent button text")
        self.pair(f"{C}.content.inverse", f"{C}.surface.inverse", 4.5, "inverse text (tooltips, toasts)")
        for st in STATUS_HUES:
            self.pair(f"{C}.status.{st}.fg", f"{C}.status.{st}.bg", 4.5, f"{st} text on {st} background")
            self.pair(f"{C}.status.{st}.fg", f"{C}.surface.$root", 4.5, f"{st} text on surface")
        for bg in ("surface.$root", "surface.canvas", "surface.raised"):
            self.pair(f"{C}.line.strong", f"{C}.{bg}", 3, f"input borders on {bg} (WCAG 1.4.11)")
            self.pair(f"{C}.focus.ring", f"{C}.{bg}", 3, f"focus indicator on {bg} (WCAG 1.4.11)")

    def build_semantic_rest(self) -> None:
        S = self.base["semantic"]
        P = "primitive"
        S["spacing"] = {"$type": "dimension", "$description": "Base unit for Tailwind's numeric spacing utilities (p-4 = 4 x base).",
                        "$root": {"$value": self.space_ref(1)}}
        space: Dict[str, Any] = {"$type": "dimension", "$description": "Spacing by job. inset = padding inside, stack = vertical gaps, inline = horizontal gaps, section = between page sections."}
        for group in ("inset", "stack", "inline", "section"):
            space[group] = {k: {"$value": self.space_ref(v)} for k, v in self.density[group].items()}
        S["space"] = space
        S["size"] = {"$type": "dimension",
                     "control": {k: {"$value": self.ref(f"{P}.size.{v}")} for k, v in self.density["control"].items()},
                     "touch-min": {"$value": self.ref(f"{P}.size.24"), "$description": "WCAG 2.2 AA 2.5.8 minimum target (24x24 CSS px)."},
                     "touch-comfortable": {"$value": self.ref(f"{P}.size.44"), "$description": "Recommended target for touch-first screens."}}
        radius = self.get("radius", {"control": 6, "container": 12, "dialog": 16})
        S["radius"] = {"$type": "dimension",
                       "control": {"$value": self.ref(f"{P}.radius.{int(radius.get('control', 6))}"), "$description": "Buttons, inputs, chips: small interactive parts."},
                       "container": {"$value": self.ref(f"{P}.radius.{int(radius.get('container', 12))}"), "$description": "Cards, panels, popovers."},
                       "dialog": {"$value": self.ref(f"{P}.radius.{int(radius.get('dialog', 16))}"), "$description": "Modals and sheets."},
                       "pill": {"$value": self.ref(f"{P}.radius.full")}}
        S["font"] = {"$type": "fontFamily", **{k: {"$value": self.ref(f"{P}.font.family.{k}")} for k in ("body", "heading", "mono")}}
        S["font-weight"] = {"$type": "fontWeight", **{k: {"$value": self.ref(f"{P}.font.weight.{int(v)}")} for k, v in self.weights.items()}}
        S["text"] = {"$type": "dimension", "$description": "Font sizes. Tailwind: text-sm, text-lg...",
                     **{n: {"$value": self.ref(f"{P}.font.size.{px}")} for n, px in self.type_px.items()}}
        S["leading"] = {"$type": "number", "tight": {"$value": self.ref(f"{P}.line-height.115")}, "snug": {"$value": self.ref(f"{P}.line-height.130")},
                        "normal": {"$value": self.ref(f"{P}.line-height.150")}, "relaxed": {"$value": self.ref(f"{P}.line-height.165")}}
        w = self.weights
        wk = {k for k in w}

        def weight(name: str, fallback: str) -> str:
            return self.ref(f"semantic.font-weight.{name if name in wk else fallback}")

        styles = {
            "display": ("heading", "5xl", weight("bold", "semibold"), "tight"),
            "heading-1": ("heading", "4xl", weight("bold", "semibold"), "tight"),
            "heading-2": ("heading", "3xl", weight("semibold", "bold"), "tight"),
            "heading-3": ("heading", "2xl", weight("semibold", "bold"), "snug"),
            "title": ("heading", "xl", weight("semibold", "bold"), "snug"),
            "body-lg": ("body", "lg", weight("regular", "medium"), "relaxed"),
            "body": ("body", "base", weight("regular", "medium"), "normal"),
            "body-sm": ("body", "sm", weight("regular", "medium"), "normal"),
            "label": ("body", "sm", weight("medium", "semibold"), "snug"),
            "caption": ("body", "xs", weight("regular", "medium"), "normal"),
            "code": ("mono", "sm", weight("regular", "medium"), "normal"),
        }
        S["typography"] = {"$type": "typography", "$description": "Complete text styles. CSS: font: var(--typography-body). Tailwind: type-body."}
        for name, (fam, size, wt, lead) in styles.items():
            S["typography"][name] = {"$value": {
                "fontFamily": self.ref(f"semantic.font.{fam}"), "fontSize": self.ref(f"semantic.text.{size}"),
                "fontWeight": wt, "lineHeight": self.ref(f"semantic.leading.{lead}"),
                "letterSpacing": {"value": 0, "unit": "px"},
            }}

        # Elevation
        elevation = self.get("elevation", "soft")
        A = "primitive.color.alpha"

        def sh(x: float, y: float, blur: float, spread: float, color: str, inset: bool = False) -> Dict[str, Any]:
            d = {"color": self.ref(color), "offsetX": {"value": x, "unit": "px"}, "offsetY": {"value": y, "unit": "px"},
                 "blur": {"value": blur, "unit": "px"}, "spread": {"value": spread, "unit": "px"}}
            if inset:
                d["inset"] = True
            return d

        if elevation == "flat":
            raised = [sh(0, 0, 0, 0, f"{A}.shadow-0")]
            overlay = [sh(0, 0, 0, 1, f"{A}.shadow-12"), sh(0, 8, 24, 0, f"{A}.shadow-8")]
            raised_d, overlay_d = raised, [sh(0, 0, 0, 1, f"{A}.shadow-40"), sh(0, 8, 24, 0, f"{A}.shadow-40")]
        elif elevation == "crisp":
            raised = [sh(0, 0, 0, 1, f"{A}.shadow-8"), sh(0, 1, 0, 0, f"{A}.shadow-12")]
            overlay = [sh(0, 0, 0, 1, f"{A}.shadow-8"), sh(0, 8, 24, 0, f"{A}.shadow-16")]
            raised_d = [sh(0, 0, 0, 1, f"{A}.shadow-40"), sh(0, 1, 0, 0, f"{A}.shadow-60")]
            overlay_d = [sh(0, 0, 0, 1, f"{A}.shadow-40"), sh(0, 8, 24, 0, f"{A}.shadow-60")]
        else:  # soft
            raised = [sh(0, 1, 2, 0, f"{A}.shadow-8"), sh(0, 2, 8, 0, f"{A}.shadow-8")]
            overlay = [sh(0, 4, 12, 0, f"{A}.shadow-8"), sh(0, 16, 40, 0, f"{A}.shadow-16")]
            raised_d = [sh(0, 1, 2, 0, f"{A}.shadow-40"), sh(0, 2, 8, 0, f"{A}.shadow-24")]
            overlay_d = [sh(0, 4, 12, 0, f"{A}.shadow-40"), sh(0, 16, 40, 0, f"{A}.shadow-60")]
        fc = self.focus_cfg
        width, offset = float(fc.get("width", 2)), float(fc.get("offset", 2))
        focus = [sh(0, 0, 0, offset, "semantic.color.surface.$root"), sh(0, 0, 0, offset + width, "semantic.color.focus.ring")]
        if fc.get("style", "ring") == "glow":
            focus.append(sh(0, 0, 12, offset + width, "semantic.color.focus.glow"))
        S["shadow"] = {"$type": "shadow",
                       "raised": {"$value": raised, "$description": "Cards and anything sitting slightly above the page."},
                       "overlay": {"$value": overlay, "$description": "Menus, popovers, dialogs."},
                       "focus": {"$value": focus, "$description": "Keyboard focus. Pair with `outline: 2px solid transparent` so it still shows in Windows High Contrast."}}
        self.dark["semantic"]["shadow"] = {"raised": {"$value": raised_d}, "overlay": {"$value": overlay_d}}

        motion = self.get("motion", "subtle")
        if motion not in MOTION:
            raise SystemExit(f"motion must be one of {list(MOTION)}")
        m = MOTION[motion]
        D, E = "primitive.duration", "primitive.easing"
        reduced = {"laser": {"reducedMotion": self.ref(f"{D}.0")}}
        S["duration"] = {"$type": "duration",
                         "instant": {"$value": self.ref(f"{D}.{m['instant']}")},
                         "fast": {"$value": self.ref(f"{D}.{m['fast']}"), "$description": "Hovers, presses, small state changes."},
                         "base": {"$value": self.ref(f"{D}.{m['base']}"), "$description": "Menus, tooltips, expanding panels.", "$extensions": {"laser": {"reducedMotion": self.ref(f"{D}.100")}}},
                         "slow": {"$value": self.ref(f"{D}.{m['slow']}"), "$description": "Dialogs, page-level transitions.", "$extensions": {"laser": {"reducedMotion": self.ref(f"{D}.100")}}}}
        S["ease"] = {"$type": "cubicBezier",
                     "standard": {"$value": self.ref(f"{E}.standard")},
                     "enter": {"$value": self.ref(f"{E}.{m['enter']}"), "$extensions": {"laser": {"reducedMotion": self.ref(f"{E}.decelerate")}}},
                     "exit": {"$value": self.ref(f"{E}.accelerate")},
                     "emphasis": {"$value": self.ref(f"{E}.{m['emphasis']}"), "$description": "Signature motion for key moments.", "$extensions": {"laser": {"reducedMotion": self.ref(f"{E}.standard")}}}}
        del reduced
        S["z"] = {"$type": "number", "$description": "Stacking order. Use these instead of random z-index numbers.",
                  **{k: {"$value": v} for k, v in (("base", 0), ("raised", 10), ("sticky", 100), ("dropdown", 1000), ("overlay", 1100), ("modal", 1200), ("toast", 1300), ("tooltip", 1400))}}
        S["breakpoint"] = {"$type": "dimension", "$description": "Mobile-first min-widths.",
                           "$extensions": {"laser": {"literal": "Layout breakpoints are fixed layout values, not part of a scale."}},
                           **{k: {"$value": {"value": v, "unit": "rem"}} for k, v in (("sm", 40), ("md", 48), ("lg", 64), ("xl", 80))}}

    def build_components(self) -> None:
        wanted = self.get("components", ["button", "input", "card"])
        C = "semantic.color"
        comp: Dict[str, Any] = {}
        if "button" in wanted:
            comp["button"] = {
                "$description": "Button tokens. Alias semantic tokens only.",
                "radius": {"$type": "dimension", "$value": self.ref("semantic.radius.control")},
                "height": {"$type": "dimension", **{k: {"$value": self.ref(f"semantic.size.control.{k}")} for k in ("sm", "md", "lg")}},
                "padding-x": {"$type": "dimension", "sm": {"$value": self.ref("semantic.space.inline.md")},
                              "md": {"$value": self.ref("semantic.space.inset.md")}, "lg": {"$value": self.ref("semantic.space.inset.lg")}},
                "font": {"$type": "typography", "$value": self.ref("semantic.typography.label")},
                "primary": {"$type": "color", "bg": {"$value": self.ref(f"{C}.action.primary.$root")}, "bg-hover": {"$value": self.ref(f"{C}.action.primary.hover")},
                            "bg-active": {"$value": self.ref(f"{C}.action.primary.active")}, "fg": {"$value": self.ref(f"{C}.content.on-action")}},
                "secondary": {"$type": "color", "bg": {"$value": self.ref(f"{C}.action.secondary.$root")}, "bg-hover": {"$value": self.ref(f"{C}.action.secondary.hover")},
                              "bg-active": {"$value": self.ref(f"{C}.action.secondary.active")}, "fg": {"$value": self.ref(f"{C}.content.$root")}},
                "ghost": {"$type": "color", "bg-hover": {"$value": self.ref(f"{C}.action.primary.subtle")}, "bg-active": {"$value": self.ref(f"{C}.action.primary.subtle-hover")},
                          "fg": {"$value": self.ref(f"{C}.content.link")}},
                "danger": {"$type": "color", "bg": {"$value": self.ref(f"{C}.action.danger.$root")}, "bg-hover": {"$value": self.ref(f"{C}.action.danger.hover")},
                           "bg-active": {"$value": self.ref(f"{C}.action.danger.active")}, "fg": {"$value": self.ref(f"{C}.content.on-danger")}},
            }
        if "input" in wanted:
            comp["input"] = {
                "$description": "Text input, select and textarea tokens.",
                "radius": {"$type": "dimension", "$value": self.ref("semantic.radius.control")},
                "height": {"$type": "dimension", "$value": self.ref("semantic.size.control.md")},
                "padding-x": {"$type": "dimension", "$value": self.ref("semantic.space.inset.sm")},
                "bg": {"$type": "color", "$value": self.ref(f"{C}.surface.$root")},
                "fg": {"$type": "color", "$value": self.ref(f"{C}.content.$root")},
                "placeholder": {"$type": "color", "$value": self.ref(f"{C}.content.muted")},
                "border": {"$type": "color", "$value": self.ref(f"{C}.line.strong")},
                "border-hover": {"$type": "color", "$value": self.ref(f"{C}.content.muted")},
                "border-invalid": {"$type": "color", "$value": self.ref(f"{C}.status.danger.fg")},
                "bg-disabled": {"$type": "color", "$value": self.ref(f"{C}.surface.sunken")},
            }
        if "card" in wanted:
            comp["card"] = {
                "$description": "Card container tokens.",
                "bg": {"$type": "color", "$value": self.ref(f"{C}.surface.raised")},
                "border": {"$type": "color", "$value": self.ref(f"{C}.line.subtle")},
                "radius": {"$type": "dimension", "$value": self.ref("semantic.radius.container")},
                "shadow": {"$type": "shadow", "$value": self.ref("semantic.shadow.raised")},
                "padding": {"$type": "dimension", "$value": self.ref("semantic.space.inset.lg")},
            }
        if comp:
            self.base["component"] = comp

    def apply_trace(self) -> None:
        for path, meta in (self.spec.get("trace") or {}).items():
            node = lt.get_node(self.base, path)
            if not isinstance(node, dict):
                self.assumed.append(f"WARNING trace path not found: {path}")
                continue
            node.setdefault("$extensions", {}).setdefault("laser", {}).update(meta)

    def run(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        system = self.spec.get("system") or {}
        self.base = {"$description": f"{system.get('name', 'Product')} design tokens (Laser). Master source: edit here, then run build_tokens.py.",
                     "primitive": {"$description": "Tier 1: raw values. Never referenced by component code."},
                     "semantic": {"$description": "Tier 2: values by job (surface, content, action...). What product code uses."}}
        self.dark = {"$description": "Dark theme: only values that differ from laser.tokens.json.", "semantic": {}}
        self.build_colors()
        self.build_scales()
        self.build_semantic_colors()
        self.build_semantic_rest()
        self.build_components()
        self.apply_trace()
        self.base["$extensions"] = {"laser": {
            "system": system.get("name", "Product"), "version": system.get("version", "0.1.0"),
            "prefix": system.get("prefix", ""), "themes": self.spec.get("themes", ["light", "dark"]),
            "defaultTheme": self.spec.get("defaultTheme", "light"), "generatedBy": "scaffold_tokens.py",
            "contrastPairs": self.pairs, "assumed": self.assumed,
        }}
        return self.base, self.dark


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("spec", nargs="?", help="path to laser.spec.json")
    p.add_argument("--out", default="tokens", help="output folder (default: tokens)")
    p.add_argument("--name", default="laser", help="file name stem (default: laser -> laser.tokens.json)")
    p.add_argument("--force", action="store_true", help="overwrite existing token files")
    p.add_argument("--example", action="store_true", help="print an example spec and exit")
    args = p.parse_args(argv)
    if args.example:
        print(json.dumps(EXAMPLE_SPEC, indent=2))
        return 0
    if not args.spec:
        p.error("spec path required (or use --example)")
    spec = lt.load_json(args.spec)
    base_path = os.path.join(args.out, f"{args.name}.tokens.json")
    dark_path = os.path.join(args.out, f"{args.name}.dark.tokens.json")
    if not args.force and (os.path.exists(base_path) or os.path.exists(dark_path)):
        print(f"Refusing to overwrite {base_path}. Hand edits would be lost. Use --force if that is intended.", file=sys.stderr)
        return 2
    base, dark = Scaffold(spec).run()
    lt.save_json(base_path, base)
    themes = spec.get("themes", ["light", "dark"])
    if "dark" in themes:
        lt.save_json(dark_path, dark)
    n = sum(1 for _ in lt.iter_tokens(base))
    print(f"Wrote {base_path} ({n} tokens)" + (f" and {dark_path}" if "dark" in themes else ""))
    assumed = base["$extensions"]["laser"]["assumed"]
    if assumed:
        print("\nASSUMED (record in LASER.md and confirm with the user):")
        for a in assumed:
            print(f"  - {a}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
