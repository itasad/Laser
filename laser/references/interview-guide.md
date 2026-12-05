# Interview guide

The interview exists to fill the brief and to settle Phase 1. Its job is not to collect answers; it is to make good decisions cheap. Ask little, listen to what the user already gave you, and recommend.

## Contents
1. Ground rules
2. Round 0: intake (role, control, inputs)
3. Reading inputs before asking
4. Brief questions (map to brief.md sections)
5. Phase 1 questions (map to laser.spec.json)
6. Question budget by role
7. Unattended or unanswered
8. Anti-patterns

## 1. Ground rules

- **One round, 1-4 questions.** Use `AskUserQuestion` when it exists. Put your recommended option first and mark it. The user can always type their own answer.
- **Ask only if the answer changes what you build.** If every option leads to the same tokens, decide and move on.
- **Recommend, with a reason.** "I'd go Comfortable density: your audience (AUD-1) uses this for long sessions" beats a neutral menu.
- **Challenge, kindly.** If two answers conflict (e.g. "calm and premium" + "loud neon accent"), name the tension and let them pick. Say plainly when something won't work.
- **Never ask what a file already answers.** Read inputs first (section 3).
- **Explain terms in one line the first time.** "Design tokens are named design decisions, like `color.action.primary`."
- **Reflect back** each round in one or two lines before moving on, so the user can correct a misunderstanding cheaply.

## 2. Round 0: intake

Ask these together as one round (they are the only questions you always ask):

1. **Role**: founder / designer / developer / something else.
2. **Control**: "Recommend for me" / "Show me 2-3 options each time" / "I'll decide, you build".
3. **Inputs**: anything to read? (logo, brand guide, screenshots, current site or app, code folder, competitors they like or dislike, a PRD). Say "nothing yet" is fine.
4. **Beginner check** (only if their wording suggests it, or they are a designer): "Are you comfortable running commands, or should I explain each step?"

Adapt every later round to the answers. A founder who picks "Recommend for me" gets decisions plus one-line reasons and an approve/change choice; a designer who picks "options" gets 2-3 directions with trade-offs.

## 3. Reading inputs before asking

| Input | What to extract | Tool |
|---|---|---|
| Logo / brand image | Dominant brand color, mood, shape language (sharp vs round) | View the image; get an exact hex by eye-dropping a flat area or ask for it, then `laser_color.py convert "#hex"` |
| Brand guide / PDF | Named colors, fonts, tone words, don'ts | Read the PDF; quote the line you relied on in the brief |
| Screenshots / current UI | Density, corner style, type feel, what's inconsistent | View; list observed values (this also seeds an audit) |
| Existing code | Stack, CSS approach (Tailwind? CSS modules?), current tokens/colors, component library | `find_hardcoded.py <src>` gives a quick census of colors and sizes |
| URL | Same as screenshots; use browser or fetch tools if available | |
| PRD / spec | Audience, tasks, constraints, scope | Map into brief format (see `brief-guide.md`) |

If an input contradicts what the user says ("friendly and rounded" but the screenshots are sharp and dense), raise it as a question; do not silently pick one.

## 4. Brief questions

Cover these sections; skip any the inputs already answer. Each answer becomes an ID in `brief.md`.

**Product and audience (AUD-, TASK-)**
- What is it, in one sentence? What stage (idea / MVP / live)?
- Who uses it? Technical level, devices, setting (desk, phone on the move, long sessions or quick glances), languages, any accessibility needs you know of.
- The 3-5 most common things a user does (these decide which components matter most).
- Product type(s): AI product / SaaS dashboard / marketing site / commerce or mobile app / other. (Selects the pattern pack.)

**Brand and personality (BRD-)**
- 3-5 words for how it should feel; 2-3 words for how it must *not* feel.
- 1-3 products or sites they admire for look and feel, and why; 1-2 they dislike.
- Existing brand assets that are fixed (logo color, fonts, name styling) vs. open.
- Any "laser" motif equivalent: the one signature detail they want people to remember (focus glow, a sharp corner, an accent gesture). A system with no signature looks like everyone else's. Ask for it; offer 2-3 ideas drawn from their brand words.

**Technical constraints (TEC-)**
- Stack: framework, CSS approach, build tool. "No code yet" is valid.
- Outputs wanted: HTML/CSS (+Tailwind), React + TypeScript, Figma variables/specs.
- Library stance: hand-built everything, or headless helpers for accessibility (Radix, React Aria)? Recommend headless: keyboard and screen-reader behavior is hard to get right by hand and carries no visual identity.
- Platforms and browsers; must-support dark mode? offline? RTL?
- Accessibility target (default WCAG 2.2 AA; say so and move on unless they need more).
- Design tools used (Figma, Framer, WordPress, other) and who maintains the system.

**Scope and priorities (SCP-)**
- Which phases now vs later (a founder may only need foundations + tokens + 5 components).
- Deadline or demo date; what must exist by then.
- Which components are certain (usually button, input, card, nav, dialog) and which patterns matter first.

**Constraints and risks (CON-)** (optional section)
- Legal/brand restrictions, performance budget, existing code that cannot change.

## 5. Phase 1 questions

Ask after the brief is approved, one decision family per round. Always bring a recommendation derived from the brief, and show it (a swatch or type specimen) when a browser is available. Full method per family is in `phase-1-foundations.md`. The families:

1. **Color**: brand seed (exact hex or "derive from logo"), second accent yes/no, neutral tint (none / brand-tinted), status colors default or custom, light-first or dark-first.
2. **Typography**: typeface style, specific fonts (and licensing: web-safe, Google Fonts, licensed), scale ratio feel (tight 1.125 / balanced 1.2 / dramatic 1.25), mono needed?
3. **Shape and density**: corner style (sharp / subtle / rounded / mixed by size), density (compact / comfortable / spacious), elevation (flat / crisp / soft).
4. **Motion and signature**: motion character (none / subtle / springy), the signature detail, focus style (ring / glow).

For founders on "Recommend for me": present one complete proposal across all four families with a one-line reason each, then ask a single question: approve, or which family to change.

## 6. Question budget by role

| Role | Target | Style |
|---|---|---|
| Founder | about 8-10 total across the whole session | Recommend; approve-or-change |
| Designer | up to about 25, spread across phases | 2-3 options with trade-offs; show visuals; accept Figma-vocabulary answers |
| Developer | up to about 25 | Show files, commands, diffs; ask about stack and library stance early |

Count questions, not rounds. If you are over budget, you are asking things you could recommend.

## 7. Unattended or unanswered

If nobody answers: take the most reasonable reading of each question, write it into `brief.md` marked `ASSUMED`, list the assumptions at the top of your work, and continue to the approval gate. A new system still stops at the gate; the first thing the user does on return is approve or correct the brief.

## 8. Anti-patterns

- Asking 12 questions in the first message.
- Asking "what colors do you like?" with no input and no proposal. Propose three, with reasons.
- Treating the user's first answer as final when it contradicts their brand words; reconcile out loud.
- Asking about tokens, tiers or file formats of a founder. Those are your decisions; explain only on request.
- Accepting "all of the above" on every multi-select. Ask which one proves the idea first and defer the rest to a later phase.
