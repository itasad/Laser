# Phase 1: Foundations

Output: a set of approved choices, saved as `laser.spec.json` in the project root, each logged in `LASER.md` with its reason and brief IDs. Phase 2 turns the spec into tokens, so a vague spec makes vague tokens. Make each decision concrete.

## Contents
1. Process
2. Color
3. Typography
4. Spacing and density
5. Shape and elevation
6. Motion
7. Focus and the signature detail
8. The spec file
9. Phase exit checklist

## 1. Process

1. Re-read `brief.md`. Pull out the feel words (BRD-1), anti-words (BRD-2), audience setting (AUD-2) and constraints (TEC-*).
2. Take each family below in order (color, type, shape and density, motion and signature). For each: derive a proposal from the brief, show it, get approval. Founders on "recommend for me" get one full proposal across all families; designers get 2-3 options per family.
3. Show, don't describe. When a browser is available, render a quick HTML specimen (swatches, type sample, a button with the focus style) and screenshot it. If not, use `laser_color.py palette` output and plain descriptions.
4. Log each decision in `LASER.md` as `proposed`, set `accepted` on approval.

## 2. Color

**Mapping feel to color** (starting points, not rules; the brief and brand assets win):

| Brief says | Lean toward |
|---|---|
| calm, trustworthy, premium | lower chroma, cool hues, neutral tint, restrained accent |
| energetic, bold, fast | higher chroma, one vivid accent, high contrast neutrals |
| friendly, approachable | warm or mid hues, medium chroma, rounder shapes elsewhere |
| precise, technical | near-neutral palette, one sharp accent, mono details |

**Brand seed.** If the brand has a fixed color, use it exactly and anchor it (`"anchor": true`): the seed lands on its nearest step byte-for-byte. Otherwise propose 2-3 seeds and preview with `laser_color.py palette --seed "<hex>"`. Check the honest fit: a vivid yellow cannot carry white text at 4.5:1, so it becomes an accent or a surface color, not a filled-button color. Say so and show the number.

**Palette generation.** Scales run 50 to 950 in OKLCH (equal lightness steps look equally different, which hex and HSL do not guarantee). Colors outside sRGB are reduced in chroma, keeping lightness and hue. Never hand-tune a step without re-running the contrast check.

**Neutrals.** `tint: "brand"` with chroma about 0.01 gives grays that sit well beside the brand color; `"none"` for strictly neutral. Tinted neutrals are a cheap way to look cohesive.

**Accent (optional).** A second color only if the brief needs a second voice (highlights, data, secondary actions). Default: none. Each color you add multiplies the contrast checks.

**Status colors.** Success, warning, danger, info get default hues (150, 70, 27, 245). Check they stay distinguishable from the brand hue: a red brand needs a different danger treatment so brand actions never look like errors. Never carry meaning by color alone (add icon or text).

**Themes.** Decide light-first or dark-first and whether both ship. Dark is not an inverted light: surfaces step *lighter* with elevation, accents move to lighter shades, shadows lose effect. `scaffold_tokens.py` handles this; you decide whether dark ships (`themes` in the spec).

## 3. Typography

- **Choose by job.** Body typeface: readability at 14-18px. Heading typeface: personality, may be the same family. Mono only if the product shows code or data.
- **Source and license.** Web-safe or system stack (fastest, no cost), Google Fonts or Fontsource (free, self-host for privacy and speed), licensed (ask who holds the license). Always list a fallback chain ending in `system-ui, sans-serif`. Flag a font that needs a license the user lacks.
- **Scale.** Base size 16px; ratio 1.125 (tight, dense UIs), 1.2 (balanced, default), 1.25 (dramatic, marketing). The scaffold never goes below 12px and always outputs rem so text follows the user's browser setting.
- **Weights.** Three or four are enough: regular, medium, semibold, bold. Fewer weights load faster.
- **Line height and tracking.** Headings tight (1.15-1.3), body 1.5, long-form 1.65. Letter spacing is zero by default; add per-style adjustments only when the face needs them.
- Test with real strings from the product (long German word, a number table, a 60-character label), not "Lorem ipsum".

## 4. Spacing and density

Spacing is a 4px base scale (`space.base`, change to 8 only for very airy brands). Density sets how big the semantic steps are:

| Density | Control heights (sm/md/lg) | Use when |
|---|---|---|
| compact | 28 / 32 / 40 | data-dense dashboards, expert tools |
| comfortable (default) | 32 / 40 / 48 | most product UI |
| spacious | 36 / 44 / 52 | marketing, touch-first, low-density screens |

Touch-first products: the minimum target is 24x24 CSS px (WCAG 2.5.8) but aim for 44px on touch. The scaffold emits `size.touch-min` and `size.touch-comfortable` for this reason. A compact density with touch devices in AUD-2 is a conflict: raise it with the user.

## 5. Shape and elevation

- **Radius** by role: `control` (buttons, inputs), `container` (cards, popovers), `dialog` (modals). "Mixed by size" means small parts sharper than large containers. A single radius for everything is also valid; set all three equal.
- **Elevation:** `flat` (borders only), `crisp` (hairline plus small shadow), `soft` (layered diffuse shadows). Dark themes reduce shadow effect and rely on lighter surfaces.
- Borders: `line.strong` is for input and control boundaries (needs 3:1); `line` and `line.subtle` are decorative dividers (no ratio requirement).

## 6. Motion

| Character | Durations (fast / base / slow) | Easing | Use when |
|---|---|---|---|
| none | 100 / 150 / 150 ms | standard | accessibility-first, utilitarian tools |
| subtle | 150 / 200 / 300 ms | decelerate | most products |
| spring | 150 / 250 / 400 ms | overshoot curves | friendly, playful, consumer |

Springs overshoot by design. For users who ask their device for less motion, the generated CSS shortens durations and swaps spring easings for plain ones automatically (`prefers-reduced-motion`). Motion should explain change (where something came from), not decorate. Keep UI response under about 300ms; slower feels sluggish.

## 7. Focus and the signature detail

Focus is the highest-value place for a signature because every keyboard user sees it constantly. Options:

- **ring**: solid two-ring (gap + colored ring). Clear, calm, highest compatibility.
- **glow**: the ring plus a soft halo of the focus color. Distinctive, still passes because the solid ring carries the contrast; the halo is decoration.

The focus color needs 3:1 against every surface it appears on (the scaffold checks surface, canvas, raised, both themes). Whatever the signature is (focus treatment, a corner cut, an accent gesture, a motion curve), it must come from the brief (BRD-5) and appear in several components, or it will not read as a signature.

## 8. The spec file

`python scaffold_tokens.py --example` prints a complete example. Fields you set:

```json
{
  "system": {"name": "Acme", "version": "0.1.0", "prefix": ""},
  "color": {"brand": {"seed": "#6D4AFF", "anchor": true}, "accent": null,
            "neutral": {"tint": "brand", "chroma": 0.012},
            "status": {"success": null, "warning": null, "danger": null, "info": null}},
  "typography": {"families": {"body": ["Inter", "system-ui", "sans-serif"]}, "baseSize": 16, "ratio": 1.2},
  "space": {"base": 4}, "density": "comfortable",
  "radius": {"control": 6, "container": 12, "dialog": 16},
  "elevation": "soft", "motion": "spring",
  "focus": {"style": "glow", "color": "brand", "width": 2, "offset": 2},
  "themes": ["light", "dark"], "components": ["button", "input", "card"],
  "trace": {"primitive.color.brand": {"decision": "D-003", "brief": ["BRD-1"]}}
}
```

- Only `color.brand.seed` and `typography.families.body` are required; every omitted field gets a documented default, printed as `ASSUMED` (a `NOTE` or `WARNING` line there means the scaffold had to deviate from the brand color to keep contrast). Confirm those with the user and log them.
- `trace` writes decision IDs and brief IDs into the token groups so tokens and `LASER.md` point at each other. Add one entry per decision.
- `prefix` stays `""` unless the user will mix Laser CSS into a project that already defines unprefixed variables (then use a short prefix such as `ls`; see `phase-2-tokens.md`).

## 9. Phase exit checklist

- [ ] Every family approved by the user; each in `LASER.md` with Why + brief IDs
- [ ] `laser.spec.json` saved; `ASSUMED` defaults reviewed and logged as proposed decisions
- [ ] Brand-fixed values (logo color, licensed fonts) respected exactly
- [ ] A signature detail chosen and traceable to BRD-5
- [ ] Phase status set to approved in `LASER.md`
