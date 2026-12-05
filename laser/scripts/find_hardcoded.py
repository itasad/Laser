#!/usr/bin/env python3
"""Find off-system values in product code: the evidence behind a Laser audit.

Scans CSS/SCSS, HTML, JSX/TSX, Vue, Svelte and Astro files for values that
should come from tokens, and (with --tokens) suggests the closest token.

Severity
  critical  blocks users: focus outline removed with no replacement
  major     breaks the system: hard-coded colors, Tailwind default palette or
            arbitrary colors, primitives used directly, literal font families
  minor     drift: literal spacing / radius / font-size / z-index / timing

Usage:
  python find_hardcoded.py src/
  python find_hardcoded.py src/ --tokens tokens/laser.tokens.json     # with suggestions
  python find_hardcoded.py src/components/Button.tsx --json
  python find_hardcoded.py src/ --min-severity major

Exit code 1 if anything critical or major is found.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, Iterable, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import laser_color as lc  # noqa: E402
import laser_tokens as lt  # noqa: E402

CSS_EXT = {".css", ".scss", ".sass", ".less", ".pcss"}
MARKUP_EXT = {".html", ".htm", ".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte", ".astro", ".mdx"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", "out", "coverage", ".turbo", ".svelte-kit", "vendor", "__pycache__"}
SEVERITY_ORDER = {"minor": 0, "major": 1, "critical": 2}

PALETTE = ("slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|"
           "blue|indigo|violet|purple|fuchsia|pink|rose|mauve|olive|mist|taupe")
COLOR_UTIL = "bg|text|border|border-[trblxy]|ring|ring-offset|outline|fill|stroke|from|via|to|shadow|accent|caret|decoration|divide|placeholder"
NAMED = ("white|black|red|blue|green|yellow|orange|purple|pink|gray|grey|silver|navy|teal|maroon|olive|"
         "lime|aqua|fuchsia|crimson|gold|indigo|violet|tomato|coral|salmon|beige|ivory|khaki|lavender")

RULES: List[Tuple[str, str, "re.Pattern[str]", str, str]] = [
    # (id, severity, pattern, applies_to, message)
    ("color-hex", "major", re.compile(r"(?<![\w&/])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b"), "all",
     "Hard-coded hex color"),
    ("color-function", "major", re.compile(r"\b(?:rgba?|hsla?|oklch|oklab|hwb)\(\s*[\d.][^)]*\)"), "all",
     "Hard-coded color function"),
    ("color-named", "major", re.compile(r"(?:\b(?:color|background(?:-color)?|border(?:-[a-z]+)?-color|fill|stroke|outline-color|backgroundColor|borderColor)\s*:\s*['\"]?)(" + NAMED + r")\b(?![-\w])", re.I), "all",
     "Named CSS color"),
    ("tw-default-palette", "major", re.compile(r"(?<![\w-])(?:[a-z0-9-]+:)*(?:" + COLOR_UTIL + r")-(?:(?:" + PALETTE + r")-\d{2,3}|white|black)(?:/\d+)?\b"), "markup",
     "Tailwind default palette class (Laser clears the default palette, so this renders nothing)"),
    ("tw-arbitrary-color", "major", re.compile(r"(?<![\w-])(?:[a-z0-9-]+:)*(?:" + COLOR_UTIL + r")-\[(?:#|rgba?\(|hsla?\(|oklch\()[^\]]*\]"), "markup",
     "Tailwind arbitrary color"),
    ("primitive-direct", "major", re.compile(r"--(?:[a-z]+-)?primitive-[a-z0-9-]+"), "all",
     "Primitive token used directly (skips the semantic tier)"),
    ("font-family-literal", "major", re.compile(r"(?:font-family\s*:\s*(?!\s*(?:var\(|inherit|initial|unset))|fontFamily\s*:\s*['\"])"), "all",
     "Literal font family"),
    ("focus-removed", "critical", re.compile(r"(?:outline\s*:\s*(?:none|0)\b|(?<![\w-])(?:focus(?:-visible)?:)?outline-none\b)"), "all",
     "Focus outline removed"),
    ("tw-arbitrary-size", "minor", re.compile(r"(?<![\w-])(?:[a-z0-9-]+:)*(?:-?(?:p|px|py|pt|pb|pl|pr|ps|pe|m|mx|my|mt|mb|ml|mr|gap|gap-x|gap-y|space-x|space-y|w|h|size|min-w|min-h|max-w|max-h|text|leading|tracking|rounded(?:-[trblse]{1,2})?|top|left|right|bottom|inset))-\[-?\d[\d.]*(?:px|rem|em|%)?\]"), "markup",
     "Tailwind arbitrary size (off the spacing/type scale)"),
    ("css-literal-size", "minor", re.compile(r"\b(?:margin|padding|gap|row-gap|column-gap|inset|border-radius|font-size|line-height|letter-spacing)(?:-[a-z]+)*\s*:\s*[^;{}\n]*?\b\d*\.?\d+(?:px|rem|em)\b"), "css",
     "Literal size in CSS"),
    ("js-literal-size", "minor", re.compile(r"\b(?:padding|margin|gap|fontSize|borderRadius|lineHeight|letterSpacing)(?:Top|Right|Bottom|Left|Inline|Block|X|Y)?\s*:\s*['\"]?\d+(?:\.\d+)?(?:px|rem)?['\"]?\s*[,}]"), "markup",
     "Literal size in a style object"),
    ("z-index-literal", "minor", re.compile(r"(?:z-index\s*:\s*\d{2,}|zIndex\s*:\s*\d{2,}|(?<![\w-])z-\[\d+\])"), "all",
     "Literal z-index"),
    ("motion-literal", "minor", re.compile(r"(?:transition(?:-duration)?|animation(?:-duration)?)\s*:\s*[^;{}\n]*\b\d+(?:\.\d+)?m?s\b|cubic-bezier\(\s*[\d.]"), "css",
     "Literal duration or easing"),
]


def iter_files(paths: Iterable[str]) -> Iterable[str]:
    for root in paths:
        if os.path.isfile(root):
            yield root
            continue
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")]
            for f in files:
                if os.path.splitext(f)[1].lower() in CSS_EXT | MARKUP_EXT:
                    yield os.path.join(d, f)


def is_generated(text: str, path: str) -> bool:
    return lt.GENERATED_MARKER in text[:400] or path.endswith(".tokens.json")


class Suggester:
    def __init__(self, tokens_path: Optional[str]):
        self.colors: List[Tuple[Tuple[float, float, float], str, str]] = []
        self.dims: Dict[str, List[Tuple[float, str]]] = {"space": [], "radius": [], "text": []}
        self.tw = True
        if not tokens_path or not os.path.exists(tokens_path):
            return
        ts = lt.load_project(tokens_path, lt.default_dark_path(tokens_path))["light"]
        prefix = lt.root_laser_ext(tokens_path).get("prefix", "")
        for p, t in ts.tokens.items():
            if t.tier == "primitive":
                continue
            try:
                v = ts.value(p)
            except lt.TokenError:
                continue
            name = lt.css_name(p, prefix)
            if t.type == "color":
                lch, a = lt.color_to_oklch(v)
                if a == 1 and p.startswith("semantic."):
                    self.colors.append((lch, name, p))
            elif t.type == "dimension" and isinstance(v, dict):
                px = lt.dim_px(v)
                for k in self.dims:
                    if p.startswith(f"semantic.{k}.") or (k == "space" and p.startswith("semantic.space.")):
                        self.dims[k].append((px, name))

    def color(self, literal: str) -> Optional[str]:
        if not self.colors or not literal:
            return None
        try:
            lch, _ = lc.parse_color(literal)
        except ValueError:
            return None
        ranked = sorted(((lc.delta_e_ok(lch, c), n, p) for c, n, p in self.colors), key=lambda x: x[0])
        d, name, path = ranked[0]
        if d <= 0.02:
            same = [f"var({n})" for dd, n, _ in ranked if dd <= 0.02][:3]
            return " or ".join(same) + " (near-identical color: pick the one whose job matches)"
        if d <= 0.06:
            return f"var({name}) (close match, check it's the same job)"
        return "no close token: if this color has a real job, add a semantic token for it"

    def size(self, px: float, kind: str) -> Optional[str]:
        opts = self.dims.get(kind) or []
        exact = [n for v, n in opts if abs(v - px) < 0.01]
        if exact:
            return f"var({exact[0]})"
        if opts:
            v, n = min(opts, key=lambda o: abs(o[0] - px))
            return f"off-scale; nearest is var({n}) ({v:g}px)"
        return None


def rgb_to_hex(text: str) -> Optional[str]:
    m = re.match(r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)", text)
    if not m:
        return None
    return "#" + "".join(f"{min(255, round(float(x))):02x}" for x in m.groups())


def literal_px(text: str) -> Optional[float]:
    m = re.search(r"(\d*\.?\d+)(px|rem|em)\b", text)
    if not m:
        return None
    return float(m.group(1)) * (16 if m.group(2) in ("rem", "em") else 1)


def _has_focus_replacement(body: str) -> bool:
    return bool(re.search(
        r"(?:box-shadow\s*:(?!\s*(?:none|0)\b)|outline\s*:(?!\s*(?:none|0)\b)[^;}\n]+)",
        body,
        re.I,
    ))


def _base_selectors(selector: str) -> List[str]:
    out: List[str] = []
    for part in selector.split(","):
        base = re.sub(r":focus(?:-visible|-within)?\b", "", part).strip()
        base = re.sub(r"\s+", " ", base)
        if base:
            out.append(base)
    return out


def _css_focus_rule_info(text: str) -> Tuple[List[Tuple[int, int, str, str]], set]:
    """Return (rule_blocks, ok_base_selectors) for a CSS stylesheet.

    Each block is (start_line, end_line, selector, body). ok_base_selectors holds
    base selectors that declare a :focus-visible replacement rule.
    """
    blocks: List[Tuple[int, int, str, str]] = []
    stack: List[Tuple[str, int, int]] = []  # (header, header_line, body_start_idx)
    n, i, line = len(text), 0, 1
    stmt_start, stmt_line = 0, 1
    in_comment = False
    quote: Optional[str] = None
    while i < n:
        ch = text[i]
        if ch == "\n":
            line += 1
        if in_comment:
            if ch == "*" and i + 1 < n and text[i + 1] == "/":
                in_comment = False
                i += 2
                continue
            i += 1
            continue
        if quote:
            if ch == "\\" and i + 1 < n:
                if text[i + 1] == "\n":
                    line += 1
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            in_comment = True
            i += 2
            continue
        if ch in ("'", '"'):
            quote = ch
            i += 1
            continue
        if ch == "{":
            header = re.sub(r"/\*.*?\*/", "", text[stmt_start:i], flags=re.S).strip()
            stack.append((header, line, i + 1))
            stmt_start, stmt_line = i + 1, line
        elif ch == "}":
            if stack:
                header, hline, body_start = stack.pop()
                body = text[body_start:i]
                if header and not header.startswith("@"):
                    blocks.append((hline, line, header, body))
            stmt_start, stmt_line = i + 1, line
        elif ch == ";" and (not stack or stack[-1][0].startswith("@")):
            stmt_start, stmt_line = i + 1, line
        i += 1
    ok_bases = set()
    for _, _, sel, body in blocks:
        if ":focus-visible" in sel and _has_focus_replacement(body):
            ok_bases.update(_base_selectors(sel))
    return blocks, ok_bases


def _css_line_focus_ok(ln: int, blocks: List[Tuple[int, int, str, str]], ok_bases: set) -> bool:
    for start_ln, end_ln, sel, body in blocks:
        if start_ln <= ln <= end_ln:
            if _has_focus_replacement(body):
                return True
            bases = set(_base_selectors(sel))
            return bool(bases) and bases <= ok_bases
    return False


def scan_file(path: str, sug: Suggester) -> List[Dict[str, Any]]:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return []
    if is_generated(text, path):
        return []
    ext = os.path.splitext(path)[1].lower()
    kind = "css" if ext in CSS_EXT else "markup"
    css_blocks, css_ok_bases = _css_focus_rule_info(text) if kind == "css" else ([], set())
    tw_focus_ok = re.compile(r"focus-visible:(?:shadow|ring|outline-(?!none))")
    findings = []
    in_block_comment = False
    for ln, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if kind == "css":
            if in_block_comment:
                if "*/" in line:
                    in_block_comment = False
                continue
            if stripped.startswith("/*") and "*/" not in stripped:
                in_block_comment = True
                continue
        if stripped.startswith(("//", "/*", "*", "<!--")) or "laser-ignore" in line:
            continue
        for rid, sev, pat, applies, msg in RULES:
            if applies != "all" and applies != kind:
                continue
            for m in pat.finditer(line):
                snippet = m.group(0)
                before = line[max(0, m.start() - 8):m.start()]
                if rid == "color-hex":
                    if re.search(r"(href|to|id|url\()\s*=?\s*['\"(]?$", before) or "url(" in line[:m.start()]:
                        continue
                    if kind == "markup" and not re.search(r"['\"`:\s(,\[]$", before or " "):
                        continue
                if rid == "focus-removed" and (
                        (kind == "css" and _css_line_focus_ok(ln, css_blocks, css_ok_bases))
                        or (kind == "markup" and tw_focus_ok.search(line))):
                    continue
                suggestion = None
                if rid in ("color-hex", "color-function"):
                    suggestion = sug.color(snippet if rid == "color-hex" else rgb_to_hex(snippet))
                elif rid == "color-named":
                    suggestion = "use a semantic color token (e.g. var(--color-content))"
                elif rid == "tw-default-palette":
                    suggestion = "use a Laser semantic class, e.g. bg-surface, text-content-muted, bg-action-primary"
                elif rid == "tw-arbitrary-color":
                    hexm = re.search(r"#[0-9a-fA-F]{3,8}", snippet)
                    suggestion = sug.color(hexm.group(0)) if hexm else None
                elif rid == "primitive-direct":
                    suggestion = "alias the semantic token that does this job (create one if the job is new)"
                elif rid == "font-family-literal":
                    suggestion = "var(--font-body) / var(--font-heading) / var(--font-mono), or class font-body"
                elif rid == "focus-removed":
                    suggestion = "add a visible focus style: box-shadow: var(--shadow-focus); outline: 2px solid transparent;"
                elif rid in ("css-literal-size", "js-literal-size", "tw-arbitrary-size"):
                    px = literal_px(snippet)
                    if px is None and rid == "js-literal-size":
                        num = re.search(r"\d+(?:\.\d+)?", snippet.split(":", 1)[1])
                        px = float(num.group(0)) if num else None
                    k = "radius" if re.search(r"radius|rounded", snippet, re.I) else (
                        "text" if re.search(r"font-?size|fontSize|text-\[", snippet, re.I) else "space")
                    if px is not None:
                        if px == 0:
                            continue
                        suggestion = sug.size(px, k)
                elif rid == "z-index-literal":
                    suggestion = "use a layer token: var(--z-dropdown), var(--z-modal), var(--z-toast)..."
                elif rid == "motion-literal":
                    suggestion = "var(--duration-fast|base|slow) with var(--ease-standard|enter|exit|emphasis)"
                findings.append({"file": path, "line": ln, "col": m.start() + 1, "rule": rid, "severity": sev,
                                 "snippet": snippet.strip()[:80], "message": msg, "suggestion": suggestion,
                                 "_span": (m.start(), m.end())})
    # `bg-[#fff]` matches both the hex rule and the Tailwind-arbitrary rule: keep only the latter.
    wrappers = [(f["line"], f["_span"]) for f in findings if f["rule"] == "tw-arbitrary-color"]
    findings = [f for f in findings
                if not (f["rule"] in ("color-hex", "color-function")
                        and any(ln == f["line"] and a <= f["_span"][0] and f["_span"][1] <= b for ln, (a, b) in wrappers))]
    for f in findings:
        f.pop("_span", None)
    return findings


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paths", nargs="+")
    p.add_argument("--tokens", default=None, help="tokens file, for token suggestions")
    p.add_argument("--min-severity", choices=list(SEVERITY_ORDER), default="minor")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    sug = Suggester(args.tokens)
    floor = SEVERITY_ORDER[args.min_severity]
    findings: List[Dict[str, Any]] = []
    files = 0
    for f in iter_files(args.paths):
        files += 1
        findings += [x for x in scan_file(f, sug) if SEVERITY_ORDER[x["severity"]] >= floor]
    findings.sort(key=lambda x: (-SEVERITY_ORDER[x["severity"]], x["file"], x["line"]))
    counts = {s: sum(1 for x in findings if x["severity"] == s) for s in ("critical", "major", "minor")}
    if args.json:
        print(json.dumps({"files": files, "counts": counts, "findings": findings}, indent=2))
    else:
        for x in findings:
            print(f"{x['severity'].upper():8} {x['file']}:{x['line']}:{x['col']}  {x['message']}: {x['snippet']}")
            if x["suggestion"]:
                print(f"         -> {x['suggestion']}")
        print(f"\nScanned {files} file(s): {counts['critical']} critical, {counts['major']} major, {counts['minor']} minor.")
        if not findings:
            print("No off-system values found.")
        print("Mark an intentional exception with a `laser-ignore` comment on the same line.")
    return 1 if counts["critical"] or counts["major"] else 0


if __name__ == "__main__":
    sys.exit(main())
