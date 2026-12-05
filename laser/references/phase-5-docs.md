# Phase 5: Docs and handoff

Output: `docs/index.html` (showcase page), a finished `LASER.md`, and a short "how to use this system" note for the user's team.

## Contents
1. The showcase page
2. Generate and extend it
3. Component demos
4. Finish LASER.md
5. Handoff note
6. Verification
7. Phase exit checklist

## 1. The showcase page

A single self-contained HTML file styled with the system's own tokens. It is both documentation and a test: if the page looks wrong, a token is wrong. It shows semantic colors (light and dark values and hex), palettes, type styles, spacing, radius, elevation, motion, components, and the contrast table, with a Light / Dark / System switch.

## 2. Generate and extend it

```bash
python3 $SKILL/scripts/make_docs_page.py --tokens tokens/laser.tokens.json --out docs/index.html
```

Re-running regenerates everything outside the markers and **keeps** whatever is between:

```html
<!-- LASER:COMPONENTS:START -->
...hand-written component demos...
<!-- LASER:COMPONENTS:END -->
```

Run it again after every token change so the page never goes stale.

## 3. Component demos

For each component, in the components block: a heading, a one-line purpose, the variants, every state side by side (default, hover, focus, active, disabled, loading, error), and a short "do / don't" line. Use the real CSS classes from the product code, not a copy, so the demo breaks when the component breaks. Force states for display with a class (`.is-hover`, `.is-focus`) that applies the same declarations, or show static screenshots of real states.

For a React project, keep the showcase page as plain HTML if the user wants a zero-dependency artifact, and offer Storybook only if they already use it; do not add it by default.

## 4. Finish LASER.md

- All phases and statuses current; every decision has Why and brief IDs.
- Conventions section has working rebuild commands for the user's OS.
- Exceptions list reviewed.
- Open questions assigned.
- Version bumped (0.1.0 for first complete system) and the brief version it builds on stated.

## 5. Handoff note

Write `docs/USING-THE-SYSTEM.md`, one page, for the people who will use it:
1. Where things live (brief, LASER.md, tokens, build, docs).
2. The three rules: use semantic tokens only; never hard-code a color, size or font; add a token and a decision when something is missing.
3. How to change a color or a font (edit tokens, then the three commands).
4. How to ask Claude to extend or audit it ("add a toast component to the system", "audit src/ against Laser").
5. How to publish the showcase page.

Explain each command for beginners, with Windows and macOS forms.

## 6. Verification

- Open the page; screenshot light, dark and 375px; check nothing overflows horizontally.
- Tab through the page; theme switch works by keyboard.
- Contrast table shows all pass.
- Page has no console errors.
- Delete a token in a scratch copy and confirm validate reports it (proves the pipeline guards the system).

## 7. Phase exit checklist

- [ ] Showcase page generated, reviewed in both themes and on a phone width
- [ ] Component demos for every shipped component, all states
- [ ] LASER.md complete and consistent with the tokens
- [ ] Handoff note written
- [ ] User told clearly what is deferred (v0.2 ideas, missing states, starter-depth packs)
