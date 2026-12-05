# LASER.md: Pebble design system (worked example)

Decision record. Read this and `brief.md` before changing anything. Format rules: Laser skill, `references/decision-record.md`.

> Fictional example. Contrast numbers below were measured by `check_contrast.py` on this system's actual tokens.

| | |
|---|---|
| **System version** | 0.1.0 |
| **Built on brief** | 1.0 (`brief.md`) |
| **Token files** | `tokens/laser.tokens.json`, `tokens/laser.dark.tokens.json` |
| **CSS prefix** | none |
| **Themes** | light, dark (default light) |
| **Stack / outputs** | Vite + React + TypeScript, Tailwind v4 (TEC-1, TEC-2) |

## Phase status

| Phase | Status | Date |
|---|---|---|
| 1 Foundations | approved | 2026-03-02 |
| 2 Tokens | approved | 2026-03-02 |
| 3 Core components | approved (button, input, card; dialog, alert deferred) | 2026-03-03 |
| 4 Product patterns | approved (AI pack: message, prompt, citation, step) | 2026-03-03 |
| 5 Docs | approved | 2026-03-03 |

## Decisions

### D-001 · Use the AI product pattern pack
- **Decision:** Chat message, prompt input, citation chip and agent step patterns come from `packs/ai.md`.
- **Why:** PRD-3 says AI product; TASK-1 and TASK-2 are chat and reading sources.
- **Brief:** PRD-3, TASK-1, TASK-2
- **Alternatives rejected:** SaaS dashboard pack (no data-heavy screens in scope, SCP-1).
- **Tokens:** `component.message.*`, `component.prompt.*`, `component.citation.*`, `component.step.*`
- **Status:** accepted · 2026-03-02 · approved by founder

### D-002 · Outputs and library stance
- **Decision:** Deliver Tailwind v4 theme plus plain CSS variables and typed TS tokens. Use a headless library for dialog and menus only.
- **Why:** The project already uses Tailwind v4 (TEC-1); dialog focus handling and menu keyboard behavior are easy to get wrong by hand (TEC-3).
- **Brief:** TEC-1, TEC-2, TEC-3
- **Alternatives rejected:** Hand-built dialog (accessibility risk for one maintainer, TEC-6); a styled UI kit (would import another identity).
- **Tokens:** n/a
- **Status:** accepted · 2026-03-02 · approved by founder

### D-003 · Color: violet seed, tinted neutrals
- **Decision:** Brand violet `#6D4AFF` is kept exactly (anchored at brand-600). Neutrals are tinted toward the brand hue (chroma 0.012). Filled actions use brand-600 in light and brand-400 in dark.
- **Why:** BRD-4 fixes the logo color. White text on it measures 5.16:1 (hover 7.64:1, active 10.58:1), so no shade shifting was needed. Tinted neutrals feel calmer and more cohesive with the brand (BRD-1).
- **Brief:** BRD-1, BRD-4, TEC-5
- **Alternatives rejected:** Coral accent (reads as "error" beside danger red); pure gray neutrals (colder, against BRD-2 "corporate-cold").
- **Tokens:** `primitive.color.brand.*`, `primitive.color.neutral.*`, `semantic.color.*`
- **Status:** accepted · 2026-03-02 · approved by founder

### D-004 · Typography: Inter, ratio 1.2
- **Decision:** Inter for body, heading and (with JetBrains Mono for code) everything else; 16px base, ratio 1.2; weights 400/500/600/700; sizes in rem.
- **Why:** Long reading sessions (AUD-2) need a highly readable neutral face; ratio 1.2 keeps headings calm rather than dramatic (BRD-2 "noisy"). rem lets text follow the user's browser setting (TEC-5).
- **Brief:** AUD-1, AUD-2, BRD-1, TEC-5
- **Alternatives rejected:** A rounded display face for headings (adds personality but hurts long-form reading, AUD-2).
- **Tokens:** `semantic.font.*`, `semantic.text.*`, `semantic.typography.*`
- **Status:** accepted · 2026-03-02 · approved by founder

### D-005 · Comfortable density, 4px spacing
- **Decision:** 4px base scale; comfortable density (control heights 32/40/48px); touch-comfortable target 44px; breakpoints sm 40rem, md 48rem, lg 64rem, xl 80rem.
- **Why:** Long sessions on a laptop (AUD-2) favor roomy controls; phone use means 44px targets matter. 24px is the AA floor (TEC-5).
- **Brief:** AUD-2, TEC-5
- **Alternatives rejected:** Compact density (would shrink targets for the phone use in AUD-2).
- **Tokens:** `semantic.space.*`, `semantic.size.*`, `semantic.breakpoint.*`, `semantic.z.*`
- **Status:** accepted · 2026-03-02 · approved by founder

### D-006 · Corners mixed by size
- **Decision:** Controls 6px, containers 12px, dialogs 16px.
- **Why:** Rounded enough to feel friendly (BRD-1) while small controls stay crisp and precise next to text (BRD-2 "techy" avoided by softness, "gimmicky" by restraint).
- **Brief:** BRD-1, BRD-2
- **Alternatives rejected:** One 12px radius everywhere (small buttons looked like pills).
- **Tokens:** `semantic.radius.*`
- **Status:** accepted · 2026-03-02 · approved by founder

### D-007 · Soft elevation and the violet focus glow (signature)
- **Decision:** Soft layered shadows. Focus is a surface-colored gap, a 2px violet ring, and a soft violet halo. The ring is brand-500 in light (3.59:1 on the page surface) and brand-300 in dark (5.32:1).
- **Why:** BRD-5 asks for the focus/selection glow as the signature. The solid ring carries the contrast; the halo is decoration, so the 3:1 requirement holds even if the glow does not render (Windows forced-colors keeps a transparent outline).
- **Brief:** BRD-5, TEC-5
- **Alternatives rejected:** A contrasting second color for the glow (adds a color to maintain); a plain ring (not distinctive).
- **Tokens:** `semantic.shadow.focus`, `semantic.color.focus.*`
- **Status:** accepted · 2026-03-02 · approved by founder

### D-008 · Springy motion with reduced-motion fallback
- **Decision:** Durations 150/250/400ms; overshoot easing for emphasis and entrances. Under `prefers-reduced-motion` durations shorten to 100ms or zero and springs become standard easing.
- **Why:** Gentle spring supports "a little playful" (BRD-1). Springs apply to small controls only, never to streamed text.
- **Brief:** BRD-1
- **Alternatives rejected:** No motion (loses the playful note); expressive page transitions (against "noisy", BRD-2).
- **Tokens:** `semantic.duration.*`, `semantic.ease.*`
- **Status:** accepted · 2026-03-02 · approved by founder

### D-009 · Core components: button, input, card
- **Decision:** Button (primary, secondary, ghost, danger; sm/md/lg), text input, card, with full state sets in both themes. Dialog and alert deferred to v0.2.
- **Why:** TASK-1 needs button and input; TASK-2 needs card. SCP-3 also lists dialog and alert; they use a headless library (D-002) and are scheduled after the demo path works.
- **Brief:** TASK-1, TASK-2, SCP-3
- **Alternatives rejected:** Building all eight listed components first (would miss the 6-week demo, SCP-2).
- **Tokens:** `component.button.*`, `component.input.*`, `component.card.*`
- **Status:** accepted · 2026-03-03 · approved by founder

### D-010 · AI pattern tokens and the citation background
- **Decision:** Add `component.message`, `prompt`, `citation`, `step` tokens. Citation chips sit on `surface.raised` with a hairline border.
- **Why:** On `surface.sunken` the link color measured 4.38:1 and failed AA; on `surface.raised` it passes. Message and step states always carry an icon plus text, never color alone.
- **Brief:** PRD-3, TASK-2, TASK-3
- **Alternatives rejected:** A new darker link color for chips only (a one-off token to maintain).
- **Tokens:** `component.message.*`, `component.prompt.*`, `component.citation.*`, `component.step.*`
- **Status:** accepted · 2026-03-03 · approved by founder

### D-011 · Light-first with dark at launch
- **Decision:** Light is the default theme; dark ships at launch and follows the OS unless the user chooses.
- **Why:** Long reading sessions in offices (AUD-2) are mostly light mode; TEC-4 requires dark at launch.
- **Brief:** AUD-2, TEC-4
- **Alternatives rejected:** Dark-first (common for AI tools, but the audience is office workers reading long text).
- **Tokens:** all `semantic.color.*` plus `laser.dark.tokens.json`
- **Status:** accepted · 2026-03-02 · approved by founder

### D-012 · No CSS prefix
- **Decision:** Variables are unprefixed (`--color-surface`).
- **Why:** Matches Tailwind v4's own theme variable names (TEC-1), so `bg-surface` and `rounded-control` work directly. The project loads no other library that defines the same names.
- **Brief:** TEC-1
- **Alternatives rejected:** `ls-` prefix (extra mapping layer with no clash to avoid today).
- **Tokens:** all
- **Status:** accepted · 2026-03-02 · approved by founder

### D-013 · Status colors use defaults (needs confirmation)
- **Decision:** Success, warning, danger and info use Laser's default hues (150, 70, 27, 245).
- **Why:** No brand input on status colors; all pairs pass AA in both themes.
- **Brief:** TEC-5
- **Alternatives rejected:** none considered
- **Tokens:** `primitive.color.{success,warning,danger,info}.*`
- **Status:** proposed · 2026-03-02 · awaiting the founder's confirmation (listed as ASSUMED by the scaffold)

## Conventions

- Tiers: `primitive` (raw values) → `semantic` (by job) → `component`. Product code uses semantic or component tokens only.
- CSS names drop the tier and `$root`: `semantic.color.surface.$root` → `--color-surface`. Primitives keep their tier: `--primitive-color-brand-600`.
- Names are lowercase-kebab-case; no `.`, `{` or `}` in names (DTCG).
- Rebuild (Windows PowerShell; use `python3` on macOS/Linux):
  ```
  py <skill>\scripts\validate_tokens.py
  py <skill>\scripts\check_contrast.py
  py <skill>\scripts\build_tokens.py
  py <skill>\scripts\make_docs_page.py
  ```
- Never hand-edit files in `tokens/build/`.
- Intentional exceptions in code carry a `laser-ignore` comment and an entry below.

## Exceptions

_None._

## Open questions

- High-contrast theme for a pilot customer? Not supported by the v0.1.0 scripts (one alternate theme). · owner: founder
- Confirm status colors (D-013). · owner: founder

## Change log

- 2026-03-03 · v0.1.0 · Added AI pack tokens (D-010), core components (D-009), showcase page · validate ✓ contrast ✓ (86/86) build ✓
- 2026-03-02 · v0.1.0 · Foundations and tokens (D-003 to D-008, D-011, D-012) · validate ✓ contrast ✓ build ✓
