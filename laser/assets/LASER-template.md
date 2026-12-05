# LASER.md: {{System name}} design system

Decision record. Read this and `brief.md` before changing anything. Format rules: Laser skill, `references/decision-record.md`.

| | |
|---|---|
| **System version** | 0.1.0 |
| **Built on brief** | {{version}} (`brief.md`) |
| **Token files** | `tokens/laser.tokens.json`, `tokens/laser.dark.tokens.json` |
| **CSS prefix** | {{none | ls}} |
| **Themes** | {{light, dark}} (default {{light}}) |
| **Stack / outputs** | {{from TEC-1, TEC-2}} |

## Phase status

| Phase | Status | Date |
|---|---|---|
| 1 Foundations | not started | |
| 2 Tokens | not started | |
| 3 Core components | not started | |
| 4 Product patterns | not started | |
| 5 Docs | not started | |

## Decisions

<!-- One entry per decision. Why and Brief are required. Never delete; supersede. -->

### D-001 · {{Title}}
- **Decision:** {{what was decided}}
- **Why:** {{the reason, tied to the brief}}
- **Brief:** {{AUD-1, BRD-2}}
- **Alternatives rejected:** {{option: why not}}
- **Tokens:** {{paths affected, or n/a}}
- **Status:** proposed · {{YYYY-MM-DD}} · approved by {{name}}

## Conventions

- Tiers: `primitive` (raw values) → `semantic` (by job) → `component`. Product code uses semantic or component tokens only.
- CSS names drop the tier and `$root`: `semantic.color.surface.$root` → `--color-surface`. Primitives keep their tier: `--primitive-color-brand-600`.
- Names are lowercase-kebab-case; no `.`, `{` or `}` in names (DTCG).
- Rebuild: `validate_tokens.py` → `check_contrast.py` → `build_tokens.py` (see the Laser skill for paths). Never hand-edit files in `tokens/build/`.
- Intentional exceptions in code carry a `laser-ignore` comment and an entry below.

## Exceptions

<!-- what · where · why · date -->

## Open questions

<!-- question · owner -->

## Change log

<!-- newest first: date · version · change · checks (validate / contrast / build) -->
