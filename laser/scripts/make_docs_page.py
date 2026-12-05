#!/usr/bin/env python3
"""Generate the design system's showcase page (Phase 5) from the tokens.

Produces one self-contained HTML file, styled with the system's OWN tokens,
showing: semantic colors (light + dark, with contrast), palettes, type styles,
spacing, radius, shadows, motion, and a components area.

Component demos are written by hand (by Claude in Phase 3/5) between the markers
  <!-- LASER:COMPONENTS:START -->  ...  <!-- LASER:COMPONENTS:END -->
Re-running this script keeps whatever is between those markers.

Usage:
  python make_docs_page.py                                   # tokens/laser.tokens.json -> docs/index.html
  python make_docs_page.py --tokens tokens/laser.tokens.json --out docs/index.html
"""
from __future__ import annotations

import argparse
import html
import os
import re
import sys
from typing import Any, Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_tokens as bt  # noqa: E402
import check_contrast as cc  # noqa: E402
import laser_tokens as lt  # noqa: E402

START, END = "<!-- LASER:COMPONENTS:START -->", "<!-- LASER:COMPONENTS:END -->"
DEFAULT_COMPONENTS = (
    "<p class=\"muted\">No component demos yet. In Phase 3, Laser adds each approved component here "
    "in every state (default, hover, focus, active, disabled, loading, error).</p>"
)

PAGE_CSS = """
*,*::before,*::after{box-sizing:border-box}
body{margin:0;background:var(--color-surface-canvas,#f6f6f8);color:var(--color-content,#1b1b1f);
  font:var(--typography-body,400 1rem/1.5 system-ui,sans-serif)}
a{color:var(--color-content-link,#3446d4)}
.wrap{max-width:72rem;margin:0 auto;padding:var(--space-section-sm,3rem) var(--space-inset-md,1rem)}
header.top{display:flex;flex-wrap:wrap;gap:var(--space-inline-md,1rem);align-items:center;justify-content:space-between;
  margin-bottom:var(--space-section-sm,3rem)}
h1{font:var(--typography-heading-1,700 2.5rem/1.15 system-ui);margin:0}
h2{font:var(--typography-heading-2,600 2rem/1.15 system-ui);margin:var(--space-section-sm,3rem) 0 var(--space-stack-md,1rem)}
h3{font:var(--typography-title,600 1.25rem/1.3 system-ui);margin:var(--space-stack-lg,1.5rem) 0 var(--space-stack-sm,.5rem)}
.muted{color:var(--color-content-muted,#666)}
.mono{font-family:var(--font-mono,ui-monospace,monospace);font-size:var(--text-sm,.875rem)}
nav.toc{display:flex;flex-wrap:wrap;gap:var(--space-inline-sm,.5rem);margin-top:var(--space-stack-sm,.5rem)}
nav.toc a{font:var(--typography-label,500 .875rem/1.3 system-ui);text-decoration:none;padding:.25rem .625rem;
  border-radius:var(--radius-pill,999px);background:var(--color-action-secondary,#eee);color:var(--color-content,#111)}
.theme{display:inline-flex;border:1px solid var(--color-line,#ddd);border-radius:var(--radius-control,6px);overflow:hidden}
.theme button{font:var(--typography-label,500 .875rem/1.3 system-ui);border:0;padding:.5rem .875rem;cursor:pointer;
  background:var(--color-surface,#fff);color:var(--color-content,#111)}
.theme button[aria-pressed=true]{background:var(--color-action-primary,#333);color:var(--color-content-on-action,#fff)}
.theme button:focus-visible,nav.toc a:focus-visible{outline:2px solid transparent;box-shadow:var(--shadow-focus,0 0 0 3px #66f);position:relative}
.grid{display:grid;gap:var(--space-inline-md,1rem);grid-template-columns:repeat(auto-fill,minmax(14rem,1fr))}
.card{background:var(--color-surface-raised,#fff);border:1px solid var(--color-line-subtle,#eee);
  border-radius:var(--radius-container,12px);padding:var(--space-inset-md,1rem);box-shadow:var(--shadow-raised,none)}
.sw{height:4rem;border-radius:var(--radius-control,6px);border:1px solid var(--color-line-subtle,#eee);margin-bottom:.5rem}
.row{display:flex;justify-content:space-between;gap:.5rem;font-size:var(--text-sm,.875rem)}
.ramp{display:grid;grid-template-columns:repeat(auto-fit,minmax(3.5rem,1fr));border-radius:var(--radius-control,6px);overflow:hidden}
.ramp div{height:3.5rem;display:flex;align-items:flex-end;padding:.25rem;font-size:.6875rem}
.type-row{display:grid;grid-template-columns:minmax(8rem,12rem) 1fr;gap:var(--space-inline-md,1rem);align-items:baseline;
  padding:var(--space-stack-sm,.5rem) 0;border-bottom:1px solid var(--color-line-subtle,#eee)}
.bar{height:1rem;background:var(--color-action-primary,#333);border-radius:2px}
.space-row{display:grid;grid-template-columns:minmax(10rem,14rem) 1fr;gap:1rem;align-items:center;padding:.25rem 0}
.radius-box{height:5rem;background:var(--color-action-primary-subtle,#eef);border:2px solid var(--color-action-primary,#333)}
.shadow-box{height:6rem;background:var(--color-surface-raised,#fff);border-radius:var(--radius-container,12px);display:grid;place-items:center}
.motion-box{height:3rem;width:3rem;border-radius:var(--radius-control,6px);background:var(--color-action-primary,#333);transition-property:transform}
.motion-track:hover .motion-box,.motion-track:focus-within .motion-box{transform:translateX(min(12rem,40vw))}
.motion-track{padding:.75rem;border:1px dashed var(--color-line,#ddd);border-radius:var(--radius-container,12px)}
table{width:100%;border-collapse:collapse;font-size:var(--text-sm,.875rem)}
th,td{text-align:left;padding:.5rem;border-bottom:1px solid var(--color-line-subtle,#eee);vertical-align:top}
.ok{color:var(--color-status-success-fg,green)}.bad{color:var(--color-status-danger-fg,red);font-weight:600}
@media (max-width:40rem){.type-row,.space-row{grid-template-columns:1fr}}
"""

PAGE_JS = """
(function(){
  var root=document.documentElement, btns=document.querySelectorAll('[data-set-theme]');
  function apply(t){ if(t==='system'){root.removeAttribute('data-theme');} else {root.setAttribute('data-theme',t);}
    btns.forEach(function(b){b.setAttribute('aria-pressed', String(b.dataset.setTheme===t));});
    try{localStorage.setItem('laser-docs-theme',t);}catch(e){} }
  var saved='system'; try{saved=localStorage.getItem('laser-docs-theme')||'system';}catch(e){}
  btns.forEach(function(b){b.addEventListener('click',function(){apply(b.dataset.setTheme);});});
  apply(saved);
})();
"""


def esc(s: Any) -> str:
    return html.escape(str(s), quote=True)


def color_groups(res: Dict[str, Any]) -> Dict[str, List[str]]:
    groups: Dict[str, List[str]] = {}
    for p, e in res["modes"]["light"].items():
        if e["tier"] == "semantic" and e["type"] == "color":
            g = p.split(".")[2] if len(p.split(".")) > 3 else "other"
            groups.setdefault(g, []).append(p)
    return groups


def build_page(tokens_path: str, dark_path: Optional[str], existing: Optional[str]) -> str:
    b = bt.Builder(tokens_path, dark_path, None, "oklch")
    res = b.resolved()
    css = b.css()
    if re.search(r"</style", css, re.I):
        raise lt.TokenError("Unsafe '</style' sequence in generated CSS")
    meta = lt.root_laser_ext(tokens_path)
    name = meta.get("system", "Design system")
    version = meta.get("version", "0.1.0")
    L = res["modes"]["light"]
    D = res["modes"].get("dark", {})
    contrast = cc.run(tokens_path, dark_path, [], False)

    components = DEFAULT_COMPONENTS
    if existing and START in existing and END in existing:
        components = existing.split(START, 1)[1].split(END, 1)[0].strip()

    out: List[str] = []
    a = out.append
    a(f"<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">")
    a(f"<title>{esc(name)} Design System</title>\n<style>\n{css}\n{PAGE_CSS}\n</style>\n</head>\n<body>\n<div class=\"wrap\">")
    a("<header class=\"top\"><div>")
    a(f"<h1>{esc(name)}</h1><p class=\"muted\">Design system v{esc(version)} &middot; {len(L)} tokens &middot; built with Laser</p>")
    a("<nav class=\"toc\" aria-label=\"Sections\">" + "".join(
        f"<a href=\"#{s.lower()}\">{s}</a>" for s in ("Color", "Palettes", "Type", "Spacing", "Radius", "Elevation", "Motion", "Components", "Contrast")) + "</nav>")
    a("</div><div class=\"theme\" role=\"group\" aria-label=\"Theme\">"
      "<button type=\"button\" data-set-theme=\"light\">Light</button>"
      + ("<button type=\"button\" data-set-theme=\"dark\">Dark</button><button type=\"button\" data-set-theme=\"system\">System</button>" if D else "")
      + "</div></header>\n<main>")

    a("<section id=\"color\"><h2>Color</h2><p class=\"muted\">Semantic colors, named by job. Use these in product code.</p>")
    for g, paths in color_groups(res).items():
        a(f"<h3>{esc(g.replace('-', ' ').title())}</h3><div class=\"grid\">")
        for p in paths:
            e = L[p]
            dark_hex = D.get(p, {}).get("hex")
            desc = f"<div class=\"muted\" style=\"font-size:var(--text-xs,.75rem)\">{esc(e['description'])}</div>" if e["description"] else ""
            a(f"<div class=\"card\"><div class=\"sw\" style=\"background:var({esc(e['cssVar'])})\"></div>"
              f"<div class=\"mono\">{esc(e['cssVar'])}</div>"
              f"<div class=\"row muted\"><span>light {esc(e.get('hex', ''))}</span>"
              + (f"<span>dark {esc(dark_hex)}</span>" if dark_hex else "") + f"</div>{desc}</div>")
        a("</div>")
    a("</section>")

    a("<section id=\"palettes\"><h2>Palettes</h2><p class=\"muted\">Primitive scales. Product code never uses these directly.</p>")
    scales: Dict[str, List[str]] = {}
    for p, e in L.items():
        if p.startswith("primitive.color.") and e.get("alpha", 1) == 1:
            scales.setdefault(p.split(".")[2], []).append(p)
    for s, paths in scales.items():
        a(f"<h3>{esc(s)}</h3><div class=\"ramp\">")
        for p in paths:
            e = L[p]
            step = p.rsplit(".", 1)[1]
            light = e["hex"] and int(e["hex"][1:3], 16) * 0.299 + int(e["hex"][3:5], 16) * 0.587 + int(e["hex"][5:7], 16) * 0.114 > 150
            a(f"<div style=\"background:{esc(e['hex'])};color:{'#111' if light else '#fff'}\" title=\"{esc(e['cssVar'])} {esc(e['hex'])}\">{esc(step)}</div>")
        a("</div>")
    a("</section>")

    a("<section id=\"type\"><h2>Type</h2>")
    for p, e in L.items():
        if e["tier"] == "semantic" and e["type"] == "typography":
            cls = e["cssVar"][2:].replace("typography-", "type-", 1)
            a(f"<div class=\"type-row\"><div><div class=\"mono\">.{esc(cls)}</div><div class=\"muted mono\">{esc(e['css'])}</div></div>"
              f"<div class=\"{esc(cls)}\">The quick brown fox jumps over the lazy dog</div></div>")
    a("</section>")

    a("<section id=\"spacing\"><h2>Spacing</h2>")
    for p, e in L.items():
        if e["tier"] == "semantic" and p.startswith("semantic.space.") and e.get("px") is not None:
            a(f"<div class=\"space-row\"><span class=\"mono\">{esc(e['cssVar'])} &middot; {e['px']:g}px</span>"
              f"<div class=\"bar\" style=\"width:var({esc(e['cssVar'])})\"></div></div>")
    a("</section>")

    a("<section id=\"radius\"><h2>Radius</h2><div class=\"grid\">")
    for p, e in L.items():
        if e["tier"] == "semantic" and p.startswith("semantic.radius."):
            a(f"<div><div class=\"radius-box\" style=\"border-radius:var({esc(e['cssVar'])})\"></div>"
              f"<div class=\"mono\">{esc(e['cssVar'])}</div><div class=\"muted\">{esc(e['description'])}</div></div>")
    a("</div></section>")

    a("<section id=\"elevation\"><h2>Elevation</h2><div class=\"grid\">")
    for p, e in L.items():
        if e["tier"] == "semantic" and e["type"] == "shadow":
            a(f"<div class=\"shadow-box\" style=\"box-shadow:var({esc(e['cssVar'])})\"><span class=\"mono\">{esc(e['cssVar'])}</span></div>")
    a("</div></section>")

    a("<section id=\"motion\"><h2>Motion</h2><p class=\"muted\">Hover or focus a track to play. Reduced-motion settings shorten these automatically.</p><div class=\"grid\">")
    durations = [e for p, e in L.items() if p.startswith("semantic.duration.")]
    dur = next((e["cssVar"] for e in durations if e["cssVar"].endswith("slow")), durations[0]["cssVar"] if durations else None)
    for p, e in L.items():
        if e["tier"] == "semantic" and e["type"] == "cubicBezier":
            a(f"<div class=\"motion-track\" tabindex=\"0\"><div class=\"motion-box\" style=\"transition-duration:var({esc(dur or '--x')},300ms);"
              f"transition-timing-function:var({esc(e['cssVar'])})\"></div><div class=\"mono\">{esc(e['cssVar'])}</div></div>")
    a("</div></section>")

    a(f"<section id=\"components\"><h2>Components</h2>\n{START}\n{components}\n{END}\n</section>")

    a("<section id=\"contrast\"><h2>Contrast</h2><p class=\"muted\">WCAG 2.2 AA: 4.5:1 for text, 3:1 for UI parts and focus indicators.</p>")
    a("<table><thead><tr><th>Pair</th><th>Theme</th><th>Ratio</th><th>Result</th></tr></thead><tbody>")
    for r in contrast["results"]:
        ok = r["status"] == "pass"
        a(f"<tr><td>{esc(r.get('label', ''))}</td><td>{esc(r['mode'])}</td><td>{esc(r['ratio'])}:1 (min {esc(r.get('min', 4.5))})</td>"
          f"<td class=\"{'ok' if ok else 'bad'}\">{'Pass' if ok else 'Fail'}</td></tr>")
    a("</tbody></table></section>")

    a(f"</main>\n</div>\n<script>{PAGE_JS}</script>\n</body>\n</html>")
    return "\n".join(out)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tokens", default=os.path.join("tokens", "laser.tokens.json"))
    p.add_argument("--dark", default=None)
    p.add_argument("--out", default=os.path.join("docs", "index.html"))
    args = p.parse_args(argv)
    dark = args.dark or lt.default_dark_path(args.tokens)
    existing = None
    if os.path.exists(args.out):
        with open(args.out, encoding="utf-8") as fh:
            existing = fh.read()
    try:
        page = build_page(args.tokens, dark, existing)
    except lt.TokenError as e:
        print(f"Cannot build docs page: {e}", file=sys.stderr)
        return 1
    bt.write(args.out, page)
    kept = " (kept existing component demos)" if existing and START in existing else ""
    print(f"Wrote {args.out}{kept}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
