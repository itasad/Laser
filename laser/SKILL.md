---
name: laser
description: Build a custom design system from scratch for a specific product, then use, extend and audit it. Laser interviews the user, writes an approved brief.md, derives colors, type, spacing, shape and motion, and generates DTCG design tokens (single JSON source) with CSS, Tailwind v4, TypeScript and Figma exports, WCAG 2.2 AA contrast checks, component code, a showcase page and a LASER.md decision record. Use whenever the user wants to create, define, extend, audit, document or fix a design system, design tokens, a style guide, theme, brand UI kit or component library, or asks for dark mode/theming, Tailwind theme setup, Figma variables from code, or "make my UI consistent". Also use for ANY UI work in a project that contains LASER.md or laser.tokens.json, even if the user never says "Laser". Do not use when the user wants a one-off screen with no system, or when the project already follows another design system (shadcn, Material, Carbon) the user wants to keep.
---

# Laser

Laser builds a design system that belongs to one product. It never hands out a pre-made look. What it does bring is a **method**: a brief, three-tier tokens, accessibility checks, and a decision record that keeps the system consistent across sessions.

The reason this works: most design systems fail through drift (a new color here, a hard-coded 13px there), not through a bad first draft. So every decision gets written down with the reason, tokens come from one source file, and scripts check the rest.

## 1. Orient before doing anything

Look in the project folder (not this skill's folder) and decide which situation you are in:

| You find | Situation | Go to |
|---|---|---|
| Nothing Laser-related | **New system** | §2 |
| `brief.md` (draft or approved) but no `LASER.md` | **Brief done, build not started** | §3 |
| `LASER.md` + `tokens/laser.tokens.json` | **Existing Laser system**: read `LASER.md` fully first | §6 |
| The user's own brief / PRD / brand guide | Map it into brief format, ask only what is missing | `references/brief-guide.md` |
| `LASER.md` but no token files yet | **Build in progress** | Resume at the first phase not marked approved in its phase table (§2) |
| Token files (or CSS variables) but no `LASER.md` | **Tokens without a record** | Treat as an existing system: run an audit (§6), write `brief.md` from what you learn, then create `LASER.md`. Do not regenerate their tokens |

**Escape hatches (check these first, they override everything below):**
- The project already uses another design system and the user wants to keep it: do not impose Laser. Offer to audit it or build tokens that sit beside it.
- The user explicitly overrides ("ignore Laser here", "yes, really make it red"): do it, add one line to the Exceptions list in `LASER.md`, move on. Do not argue twice.
- The task is a one-off screen with no system implied: just build it well (see the `frontend-design` skill if present).

## 2. New system: the Laser flow

```
Intake ─► Interview ─► brief.md ─► ✅ approval gate ─► Phase 1 ─► 2 ─► 3 ─► 4 ─► 5
(role)    (inputs +                 user must say yes   ✓       ✓    ✓    ✓    ✓
          questions)                                    └─ each phase: show result, get approval, update LASER.md
```

1. **Intake.** Ask once, in one question: role (founder / designer / developer / other) and how much control they want (recommend for me / show me options / I decide). Adapt from their answer for the whole session. Then ask for inputs: logo, brand guide, screenshots, existing code, a URL, competitors they admire or dislike. Read everything they give you before asking questions it already answers. Full question bank: `references/interview-guide.md`.
2. **Write `brief.md`** in the project from `assets/brief-template.md`. Every item gets an ID (AUD-1, TASK-2...). Mark anything you inferred as `ASSUMED`. How: `references/brief-guide.md`.
3. **Approval gate.** Show the brief and get an explicit yes before Phase 1. A wrong brief poisons everything after it, so this gate is the one thing you do not skip, even when nobody is answering (see §7). If the user rejects or changes the brief: revise only the items they object to, bump the version, show what changed, and ask again. Do not restart the interview. A brief change after approval follows the impact check in §6.
4. **Phases.** One reference file per phase; read it when you reach that phase, not before.

| Phase | Output | Reference |
|---|---|---|
| 1 Foundations | Approved choices: color, type, density, shape, motion, signature. Saved as `laser.spec.json` | `references/phase-1-foundations.md` |
| 2 Tokens | `tokens/laser.tokens.json` (+ dark file), built CSS/Tailwind/TS/Figma | `references/phase-2-tokens.md` |
| 3 Core components | Component code + states, in the user's stack | `references/phase-3-components.md`, `references/outputs/` |
| 4 Product patterns | Patterns for the user's product type(s) | `references/packs/` |
| 5 Docs | `docs/index.html` showcase, finished `LASER.md` | `references/phase-5-docs.md` |

5. **After every phase:** update `LASER.md` (decision, reason, brief IDs it serves, alternatives rejected), run the checks in §5, show the user what changed in plain words, and ask for approval before the next phase. Phases the brief scopes out are skipped, and noted as deferred.

## 3. Brief exists, build not started

Check its header. `approved` → start Phase 1. `draft` → finish the approval gate first. Create `LASER.md` from `assets/LASER-template.md` with the brief version it builds on.

## 4. How to talk to the user

- **Founder / non-designer:** make recommendations, give one reason each, ask at most one question at a time, avoid jargon. Never show a token path unless asked.
- **Designer:** offer 2-3 directions with trade-offs, let them choose. Show visuals early (render a quick HTML swatch or type specimen and screenshot it). Speak in terms of Figma variables and styles when explaining tokens.
- **Developer:** show the files, commands and diffs. Offer the library choice (headless accessibility helpers such as Radix or React Aria are fine; they carry behavior, not look).
- **Beginner who says they can't code:** explain each command before they run it, give Windows commands first (`py` or `python`, backslashes, PowerShell), and explain code from scratch. Never leave a script call unexplained.
- Ask with `AskUserQuestion` when it exists (1-4 questions, recommended option first). Ask only questions whose answer changes what you build; otherwise state the assumption and move on. Tell the truth about trade-offs and say when an idea will not work.

## 5. Quality floor and automatic checks

Every system Laser builds meets these, whatever the brand:
- **WCAG 2.2 AA**: 4.5:1 text, 3:1 UI boundaries and focus indicators, 24px minimum targets, visible and unobscured focus. Laser adds reduced-motion support on top (that one is good practice, not an AA requirement). Details: `references/accessibility.md`.
- **Three tiers**: primitive (raw values) → semantic (by job) → component. Product code touches semantic or component tokens only.
- **Full state set** on every interactive component: default, hover, focus-visible, active, disabled, loading, error, in light and dark.
- **No borrowed identity**: no copied Material/shadcn/Tailwind default look. The brief and the user's choices drive every value.

Scripts live in this skill's `scripts/` folder (Python 3.8+, standard library only; no installs). Run from the project root and point at the skill path:

| Run | When | What it does |
|---|---|---|
| `scaffold_tokens.py laser.spec.json --out tokens` | End of Phase 1 | Builds the full token set; picks shades by measured contrast. Prints `ASSUMED` defaults to confirm and record |
| `validate_tokens.py` | After every token edit | DTCG correctness, alias and tier rules, naming |
| `check_contrast.py` | After every token edit | Every text/background pair, both themes. `--suggest` proposes fixes |
| `build_tokens.py` | After validate passes | CSS, Tailwind v4, TypeScript, Figma-import files, resolved JSON |
| `find_hardcoded.py src/ --tokens tokens/laser.tokens.json` | Audits; before finishing UI work | Off-system colors, sizes, fonts, removed focus |
| `make_docs_page.py` | Phase 5 and after changes | Showcase page; keeps hand-written component demos |
| `laser_color.py palette --seed "#6D4AFF"` | Exploring color | Scale preview with contrast against white/black |

Windows (PowerShell): `py "<skill folder>\scripts\validate_tokens.py"`. macOS/Linux: `python3`. Every script has `--help`.

**Before you say a phase is done:** validate passes with 0 errors, contrast passes in every theme, build succeeds, and you have looked at the result (screenshot the showcase page or component when a browser is available, then check light, dark and a 375px-wide screen). Arithmetic and contrast numbers come from the scripts, never from your head.

## 6. Existing Laser system: build, extend, audit, teach

Always start by reading `LASER.md` (the decisions) and `brief.md` (the why). Then:

- **Build UI** (screens, components): use `semantic.*`/`component.*` tokens only. Follow `references/outputs/` for the user's stack. If something needs a value the system lacks, add a token through the extend flow instead of hard-coding. Run `find_hardcoded.py` on what you wrote.
- **Extend** (new component, color, pattern): check `brief.md` scope, add the decision to `LASER.md` first, then tokens, then code. A change that contradicts a brief item or an earlier decision: stop, name the conflict, let the user choose. A brief edit: list the decisions that cite the changed IDs and ask before touching them. Process: `references/decision-record.md`.
- **Audit**: report first, fix on approval. Severity-ranked (critical / major / minor), each with the evidence, why it matters, and the exact fix. In an unattended run, apply fixes and list every change, and tell the user to review the diff. Method: `references/audit.md`.
- **Teach / explain**: use the user's own tokens and decisions as the examples, not generic ones.

Unsure which product pattern pack applies? Read the brief's product type, then the matching file in `references/packs/` (`ai.md` is the deep one; `saas.md`, `marketing.md`, `commerce-mobile.md` are starters. Say so honestly when a request goes beyond a starter pack).

## 7. Unattended runs (coding agent, no one answering)

Ask only when the request is vague. When nobody can answer: state the assumptions at the top of your work, mark them `ASSUMED` in `brief.md`, and build. Still write `brief.md` and stop at the approval gate for a *new* system (a wrong brief is the one thing that is expensive to undo). For audits, apply fixes and list every change. For edits to files in a real project, mention that the user should commit first.

## 8. Reference map (read only what the task needs)

- `references/interview-guide.md`: question bank by phase and role
- `references/brief-guide.md`: writing, mapping, and gating the project's `brief.md`
- `references/decision-record.md`: keeping `LASER.md`; impact checks
- `references/phase-1-foundations.md` … `phase-5-docs.md`: the build phases
- `references/accessibility.md`: WCAG 2.2 AA rules Laser enforces
- `references/audit.md`: audit method and report format
- `references/outputs/html-tailwind.md`, `react-ts.md`, `figma.md`: per-format delivery
- `references/packs/`: product-type patterns
- `assets/`: `brief-template.md`, `LASER-template.md`
- `examples/friendly-violet/`: a complete worked example (brief, spec, LASER.md, tokens). Use it to see the shape of good output; never copy its values into another product

## 9. Honest limits (v0.1.0)

Figma import of tokens depends on the user's Figma plan and plugins; the generated files follow the stable DTCG format (2025.10), but verify the import path with the user. The scripts check contrast with WCAG 2.x ratios, which is the AA requirement; they do not replace testing with a screen reader or real users. SaaS, marketing and commerce packs are starter depth. Trigger behavior on "any UI work" is deliberately limited to projects that already have Laser files.
