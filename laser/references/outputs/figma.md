# Output: Figma and Framer

What Laser delivers: DTCG token files in `tokens/build/figma/`. What it does not deliver in v0.1.0: Figma components, styles or layouts generated automatically. Be honest about the gap.

## Contents
1. What is generated
2. Import paths (and what to verify)
3. Recommended Figma variable structure
4. Keeping design and code in sync
5. Using the Figma MCP tools when connected
6. Framer
7. Limits

## 1. What is generated

| File | Contents |
|---|---|
| `primitives.tokens.json` | Color scales, space, radius, size, font families and weights, as DTCG |
| `semantic.light.tokens.json` | Semantic color, spacing, radius, type tokens (resolved to values; alias relationship is noted in `$description`) |
| `semantic.dark.tokens.json` | The same semantic tokens with dark values |

Only types that Figma variables hold are exported: color, dimension (converted to px), number, font family, font weight. Shadows, typography composites, durations and easings are not exported because Figma has no equivalent variable type; recreate shadows and text styles as Figma styles from `docs/index.html` or `tokens.resolved.json`.

Colors export as sRGB with a hex value, because Figma's variable colors are not OKLCH; some very saturated OKLCH colors are reduced to the nearest sRGB color.

## 2. Import paths (and what to verify)

State of play at the time of writing (verify with the user, because this changes): the DTCG format reached its first stable version in October 2025, and Figma announced native variable import and export that follows the DTCG specification at its Schema 2025 event. Reports from Figma's community forum in December 2025 say the rollout was gradual (some accounts had it, others were still waiting) and that exported files did not include variable descriptions. Plugins that import DTCG files as variables also exist, with varying support.

So: do not promise one-click import. Instead:
1. Ask which plan and Figma version the user has; ask them to look for variable import/export in the Variables panel menu.
2. If native import is available, import `primitives.tokens.json` first, then the semantic files (as modes of one collection, light and dark).
3. If not, use a DTCG-capable import plugin the user trusts (Tokens Studio, or the community "import DTCG tokens as variables" plugins). Check what the plugin supports (types, aliases) before relying on it.
4. If neither works, fall back to a short script for the Figma Plugin API or the connected Figma MCP tools (section 5), or to manual entry from the docs page for a small system.
5. After import, spot-check five variables against `tokens.resolved.json`.

## 3. Recommended Figma variable structure

- **Collection `Primitives`**: one mode. Groups: `color/brand/600`, `space/4`, `radius/12`.
- **Collection `Semantic`**: modes `Light` and `Dark`. Groups mirror the token paths without the tier: `color/surface/default`, `color/content/muted`, `space/inset/md`. (`$root` becomes `default`.)
- **Collection `Components`** (optional): component tokens, aliasing Semantic.
- Variable scopes: color variables scoped to Fill, Stroke or Text where possible so designers pick the right one; hide Primitives from publishing to keep designers on semantic variables.
- Alias semantic to primitive inside Figma so a primitive change flows through, if the import path preserves aliases; otherwise values are resolved copies and must be re-imported on change.

## 4. Keeping design and code in sync

One direction only: **JSON tokens → code and Figma**. Edits made in Figma variables do not flow back automatically. If a designer changes a value in Figma, treat it as a proposal: record a decision, update the JSON, rebuild, re-import. Say this at handoff so two sources of truth do not appear.

## 5. Using the Figma MCP tools when connected

If Figma tools are available in the session, load the relevant Figma skills as the tools' own instructions require (for example the skill for writing variables and building design-system libraries) before calling write tools. Typical uses: read variables (`get_variable_defs`) to audit a design against `tokens.resolved.json`; build variable collections from the DTCG files; generate component sets that bind to variables. Always confirm with the user before writing into a Figma file, and work in a branch or a copy when possible.

## 6. Framer

Framer supports color styles and CSS variables rather than a DTCG import. Paste values from `tokens.css` (copy the semantic color and type styles into Framer's styles) or use custom code with `tokens.css` in the site's head. Keep names identical to the CSS names so design and code are searchable together.

## 7. Limits

- No component generation in Figma from Laser alone (Figma MCP can help when connected).
- No bidirectional sync.
- OKLCH to sRGB conversion loses some chroma for vivid colors.
- Import behavior depends on the user's Figma plan, version and plugins; verify rather than assume.
