# Brief: Pebble (worked example)

> **This is a fictional product used to show what Laser produces.** Pebble, its audience and its numbers are invented. Never copy its values into a real product; run the interview instead.

| | |
|---|---|
| **Version** | 1.0 |
| **Status** | approved |
| **Approved by** | Example founder (fictional) |
| **Approval date** | 2026-03-02 |
| **Last changed** | 2026-03-02 |

**Summary.** Pebble is an AI writing assistant that helps small teams draft, edit and fact-check documents. People use it for long sessions at a desk and quick checks on a phone. It should feel friendly and trustworthy, never gimmicky.

> Source tags: `user` (said or provided), `file: <name>` (read from an input), `ASSUMED` (my guess; confirmed at approval). IDs are never renumbered.

## Product
- **PRD-1** An AI writing assistant: chat plus an editor, drafts and edits text with the team's own documents as context · user
- **PRD-2** Stage: MVP, first 50 pilot teams · user
- **PRD-3** Product type: AI product (chat, streaming answers, sources) · user

## Audience
- **AUD-1** Non-technical office workers on small teams (marketing, HR, operations); comfortable with chat apps, not with developer tools · user
- **AUD-2** Mostly laptop for long sessions; phone for quick checks and approvals; 40-minute average session · user
- **AUD-3** English first; text must tolerate 30% longer strings for translation later · ASSUMED

## Key tasks
- **TASK-1** Write or paste a request and get a draft · user
- **TASK-2** Read long answers and the sources behind claims · user
- **TASK-3** Approve or reject suggested edits, one at a time · user

## Brand and personality
- **BRD-1** Feels: friendly, calm, trustworthy, a little playful · user
- **BRD-2** Must not feel: corporate-cold, techy, noisy · user
- **BRD-3** Liked: Notion's calm for reading, Linear's polish; disliked: neon "AI" gradients and robot imagery · user
- **BRD-4** Fixed assets: brand violet `#6D4AFF` (from the logo); open: everything else · file: logo.png
- **BRD-5** Signature: a soft violet glow when something is focused or selected, so keyboard use feels special rather than technical · user

## Technical constraints
- **TEC-1** Stack: Vite + React + TypeScript; Tailwind v4 already in the project · user
- **TEC-2** Outputs: HTML/CSS + Tailwind, React + TypeScript; Figma variables later · user
- **TEC-3** Library stance: headless accessibility helpers allowed for dialog and menus; no visual kit · user
- **TEC-4** Latest evergreen browsers; dark mode required at launch · user
- **TEC-5** Accessibility target: WCAG 2.2 AA · ASSUMED (default; confirmed)
- **TEC-6** Designer uses Figma; one developer maintains the front end · user

## Scope and priorities
- **SCP-1** In scope now: foundations, tokens, core components, AI pattern pack, showcase page · user
- **SCP-2** Demo to pilot teams in 6 weeks · user
- **SCP-3** Certain components: button, text input, card, dialog, alert, chat message, prompt input, citation chip · user

## Constraints and risks
- **CON-1** The model API key must never ship in the browser; usage costs are capped per team · user

## Out of scope (heard, deferred)
- Marketing site: revisit after the pilot
- Native mobile apps: revisit if usage warrants

## Open questions
- Does Pebble need a high-contrast theme for a pilot customer? Owner: founder
