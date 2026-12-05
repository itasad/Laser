# Writing and gating the project's brief.md

Two files are easy to confuse: this guide (in the skill) and **the project's `brief.md`** (the file Laser writes into the user's project). Everything below is about the project's file.

## Contents
1. What the brief is for
2. Structure and ID scheme
3. Writing it from the interview
4. Mapping the user's own brief or PRD
5. The approval gate
6. Changing an approved brief (impact check)
7. Quality bar

## 1. What the brief is for

`brief.md` records **why**: the product, the audience, the brand, the constraints, the scope. It changes rarely. `LASER.md` records **what** was decided and cites the brief by ID. Because every design decision points at a brief item, you can later answer "why is the density comfortable?" and also catch a decision that no longer serves the brief.

It is also the one place the user can say "yes, that's my product" before anything is built. That is why it is a gate.

## 2. Structure and ID scheme

Start from `assets/brief-template.md`. Sections and ID prefixes:

| Section | Prefix | Holds |
|---|---|---|
| Product | `PRD-` | What it is, stage, one-sentence pitch |
| Audience | `AUD-` | Who, technical level, devices, setting |
| Key tasks | `TASK-` | The 3-5 things users do most |
| Brand and personality | `BRD-` | Feel words, anti-words, references, fixed assets, signature |
| Technical constraints | `TEC-` | Stack, outputs, library stance, platforms, accessibility target, tools |
| Scope and priorities | `SCP-` | Phases and components now/later, deadline |
| Constraints and risks | `CON-` | Legal, performance, untouchable code |

Rules:
- IDs are stable. Never renumber. A removed item keeps its ID with status `removed`.
- One fact per item, written so a stranger could act on it. "AUD-2: Mostly phone, one hand, on trains" beats "Mobile users".
- Each item carries a source: `user said`, `from <file>`, or `ASSUMED`. `ASSUMED` items must be confirmed at the gate.
- Header block: version (starts 0.1), status (`draft` | `approved`), approved by, approval date, last changed.

## 3. Writing it from the interview

1. Draft the whole brief from the intake answers and inputs. Quote or paraphrase the user's own words where you can; their words carry the brand.
2. Mark every inference `ASSUMED`. Aim for few: if more than a third of items are assumed, ask another round before drafting.
3. Write a 3-line **Summary** at the top (what we're building, for whom, the feeling). This is what a returning reader sees first.
4. Add **Out of scope** (explicitly): things you heard and are deferring. Deferral written down prevents scope creep later.
5. Keep it to about one page. If it is longer, it will not be read at the gate.

## 4. Mapping the user's own brief or PRD

When the user arrives with a document:
1. Read it fully. Do not run the whole interview.
2. Map each relevant statement to an ID in the template. Cite the source (`from prd.pdf p.3`).
3. List what the document does not answer. Ask only those questions, in one round.
4. Do not copy the whole PRD in; the brief holds only what a design system decision could depend on.
5. If the document contradicts itself or what the user says, surface it at the gate.

## 5. The approval gate

Present the brief in chat as a short readable summary (not the raw file), then ask one question:

> Is this your product? **Approve**, or tell me what to change. (Items marked ASSUMED are my guesses; please check those first.)

- Approval means an explicit yes. Silence, "looks fine, continue" mid-task, and a thumbs-up on something else do not count. A "yes but change X" means: change X, update the version, then confirm.
- On approval: set `status: approved`, `approved by`, `date`; bump the version to 1.0 for the first approval (0.x are drafts).
- Never start Phase 1 on a draft brief. This holds in unattended runs too: write the brief, stop, and leave a clear "waiting for approval" note.

## 6. Changing an approved brief (impact check)

Briefs do change (the audience shifts, a new platform appears). When it does:

1. Make the edit, bump the version (1.0 → 1.1 for small, 2.0 for a changed audience or product).
2. Find every `LASER.md` decision whose `Brief` field cites a changed ID. Use search; do not rely on memory.
3. List them for the user: decision ID, what it says, why the change may affect it.
4. Ask before changing any of them. Update only what the user approves; mark the rest `reviewed, unchanged` with the date.
5. If tokens change, run the full check sequence (validate, contrast, build) and note it in the change log.

## 7. Quality bar

- Every item is specific enough to act on.
- Every `ASSUMED` is visible and confirmed or corrected at the gate.
- No design decisions in the brief (no hex codes, no font names unless fixed by the brand). Those belong in `LASER.md`.
- Scope names what is out, not only what is in.
- The reader can tell, from the summary alone, what the product is and who it is for.
