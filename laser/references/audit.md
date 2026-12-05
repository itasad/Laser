# Audit

An audit checks real code or designs against **this user's** system (`LASER.md`, `brief.md`, tokens), not against a generic idea of good design. Report first; fix on approval.

## Contents
1. Before you start
2. Method
3. Severity
4. Report format
5. Applying fixes
6. Auditing a design (Figma or screenshots)
7. Auditing a system with no Laser files yet
8. Limits

## 1. Before you start

- Read `LASER.md`, `brief.md`, `tokens/laser.tokens.json`. The Exceptions list is allowed deviation, not a finding.
- Confirm scope: which folders or screens. If the project is a real repo, tell the user to commit first (fixes edit their files).
- Check the project does not follow another design system the user wants to keep (escape hatch in SKILL.md).

## 2. Method

1. **Token health.** `validate_tokens.py`, then `check_contrast.py`. Failures here outrank everything else.
2. **Code census.** `find_hardcoded.py <paths> --tokens tokens/laser.tokens.json --json`. This gives file, line, rule and a suggested token.
3. **Structure the scripts cannot see**, by reading code:
   - Components that rebuild a pattern the system already has (a second button style, a custom modal).
   - Missing states (no focus, loading, error, empty), checked against the state matrix in `phase-3-components.md`.
   - Semantics: clickable `<div>`s, missing labels, missing `alt`, heading order, `aria-*` misuse.
   - Responsive: fixed widths, horizontal scroll at 375px, touch targets under 24px.
   - Theme: components that ignore `data-theme`, colors that work in light only.
   - Motion: animation that ignores reduced motion, durations not from tokens.
4. **Decision conflicts.** Compare against accepted decisions in `LASER.md`: for each conflict, cite the decision ID.
5. **Look at it.** When a browser is available, screenshot key screens in light, dark and 375px. Automated findings miss visual drift.
6. **Group and de-duplicate.** Twenty hard-coded `#6D4AFF` occurrences are one finding with a count and one fix (add or use a token), not twenty.

## 3. Severity

| Level | Meaning | Examples |
|---|---|---|
| **Critical** | Blocks or excludes users | Focus outline removed with no replacement; text below 4.5:1; control unusable by keyboard; target under 24px with no spacing |
| **Major** | Breaks the system or will cause drift | Hard-coded colors or fonts; Tailwind default palette (renders nothing under Laser); primitive tokens in product code; component skipping a tier; missing dark values; a duplicate pattern |
| **Minor** | Small drift | Literal spacing, radius, z-index or duration that has a token; naming slips; missing token descriptions |

If unsure between two levels, choose the higher and say why.

## 4. Report format

Always this shape (the user may share it, so keep it self-contained):

```markdown
# Laser audit: {{scope}} · {{date}}
Checked against: LASER.md v{{x}}, brief v{{y}} · Files scanned: {{n}}

## Summary
{{Two or three sentences: how healthy it is, the single most important fix, effort estimate.}}
| Critical | Major | Minor |
|---|---|---|
| {{n}} | {{n}} | {{n}} |

## Critical
### 1. {{Title}} ({{count}} places)
- **Where:** `src/components/Button.tsx:14` (+{{n}} more)
- **Evidence:** {{the code or measurement}}
- **Why it matters:** {{who is harmed / which decision it breaks, e.g. D-007}}
- **Fix:** {{exact change}}

## Major
...
## Minor
...

## Needs your decision
{{Things where the right answer depends on intent, e.g. "this gradient has no token: add one, or approve as an Exception?"}}

## What is fine
{{Two or three specific things done well; builds trust and shows scope.}}
```

Rules: every finding has evidence, a reason and an exact fix. No finding without a location or a measurement. Do not pad: five real findings beat thirty vague ones.

## 5. Applying fixes

- **Interactive:** show the report, ask "apply all / apply critical and major / let me choose". Apply only what is approved.
- **Unattended:** apply fixes, then list every file changed and every change made, and say the user should review the diff.
- Fix with tokens, never with a different hard-coded value. If a needed token does not exist, run the extend flow: decision in `LASER.md`, then the semantic token, then the usage. Do not invent a one-off variable.
- If a "fix" would change the visible design, say so before doing it.
- After fixing: re-run `find_hardcoded.py`, `validate_tokens.py`, `check_contrast.py`; rebuild if tokens changed; look at the result; add a change-log line.
- Never edit `tokens/build/*`; fix the master and rebuild.

## 6. Auditing a design (Figma or screenshots)

Read what is available (Figma MCP tools such as variable definitions and design context if connected; otherwise the screenshots). Check: colors that are not a variable or not in the system; type outside the scale; spacing off the 4px grid; missing component states; contrast of text on its fill (compute from hex with `laser_color.py contrast`); touch targets; consistency of corner radius by role. Report in the same format, citing node names or screenshot regions instead of file lines.

## 7. Auditing a system with no Laser files yet

Treat it as discovery: run `find_hardcoded.py` for a census of colors, sizes and fonts actually in use, summarize the real palette and scale (often 40 grays), and propose a system that consolidates them. Offer the full new-system flow. Do not retrofit a Laser audit onto a codebase that has no Laser decisions: there is nothing to audit against.

## 8. Limits

State them in the report: scripts find literal values but cannot judge visual quality; contrast is checked on defined token pairs and literals, not on text over images; screen reader behavior needs manual testing. The audit is evidence, not certification.
