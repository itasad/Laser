# AGENTS.md: improving the Laser skill

This file is for coding agents (Claude Code, OpenCode, Pi, or similar). Read it fully before changing anything.

## What this repo is

**Laser** is a skill that guides an AI assistant through building a *custom* design system for one product: interview, approved `brief.md`, five build phases, tokens, components, docs. It is used by product designers, developers and founders. Many of them cannot code and many use Windows, so every message, doc and error you write must work for them.

The product is the folder `laser/` (it is what gets packaged as `laser.skill`). Everything outside `laser/` is maintainer tooling and never ships.

## 1. Start of every release: pull from GitHub first

Do this at the start of every release cycle, and again whenever the user says "new release", "start vX.Y.Z" or "sync". Never work from a stale copy.

Windows (PowerShell) and macOS/Linux use the same git commands:

```
git status --short
git fetch --tags origin
git switch main
git pull --ff-only origin main
git log --oneline -5
git tag --sort=-v:refname | head -3
```

On Windows PowerShell replace the last line with `git tag --sort=-v:refname | Select-Object -First 3`.

Rules for this step:
1. If `git status --short` shows uncommitted changes, stop and ask the user whether to commit, stash or discard them. Never discard on your own.
2. If `git pull --ff-only` fails (diverged history), stop and report it. Do not merge, rebase or force-push without being asked.
3. **After pulling, re-read this file.** It may have changed. If it did, tell the user in one line what changed.
4. Read `ROADMAP.md` (release plan, items R-01 to R-72, each with a gate). If the file is missing, ask the user for it. Do not invent roadmap items.
5. Pick the release being worked on (the lowest version whose gate is not fully ticked), then create a branch: `git switch -c release/vX.Y.Z`.
6. Run the full checks once before you change anything (section 3). If they already fail, report that first. You need to know the starting state.

The GitHub address of this repo is: `https://github.com/<owner>/<repo>` (the user fills this in; if it is still a placeholder, ask).

## 2. Repo map

```
AGENTS.md                this file
ROADMAP.md               release plan and gates (user-maintained)
laser/                   THE SKILL (packaged and shipped)
  SKILL.md               router, must stay under 500 lines
  references/            loaded on demand: interview, brief, phases, accessibility,
                         audit, outputs/ (html-tailwind, react-ts, figma), packs/ (ai, saas, marketing, commerce-mobile)
  scripts/               Python 3.8+, standard library only
    laser_color.py       OKLCH color math, WCAG contrast
    laser_tokens.py      shared token library (load, alias resolve, naming)
    scaffold_tokens.py   spec -> 3-tier DTCG tokens
    validate_tokens.py   structure, aliases, naming (codes E0xx, W1xx)
    check_contrast.py    every text/background pair, every theme
    build_tokens.py      CSS, Tailwind v4, TypeScript, Figma-import files
    find_hardcoded.py    off-system colors, sizes, fonts, removed focus
    make_docs_page.py    showcase page
  assets/                brief and LASER.md templates
  examples/friendly-violet/   worked example (fictional product "Pebble"); never copy its values into real work
  evals/                 NOT shipped. run_checks.py, evals.json (8 prompts), trigger-tests.json, fixtures/
```

## 3. Commands

Run from the repo root. Windows first (`py` is the Python launcher), then macOS/Linux.

| Purpose | Windows | macOS / Linux |
|---|---|---|
| All automated checks (must say `53/53 passed` or more) | `py laser\evals\run_checks.py` | `python3 laser/evals/run_checks.py` |
| Validate the example tokens | `py laser\scripts\validate_tokens.py --tokens laser\examples\friendly-violet\tokens\laser.tokens.json --strict` | `python3 laser/scripts/validate_tokens.py --tokens laser/examples/friendly-violet/tokens/laser.tokens.json --strict` |
| Contrast on the example | `py laser\scripts\check_contrast.py --tokens laser\examples\friendly-violet\tokens\laser.tokens.json` | same with `python3` and `/` |
| Rebuild the example outputs | `py laser\scripts\build_tokens.py --tokens laser\examples\friendly-violet\tokens\laser.tokens.json --out laser\examples\friendly-violet\tokens\build` | same with `python3` and `/` |
| Package | see section 7 | |

Every script has `--help`. Run Python with `-I` when it reads untrusted files.

## 4. Non-negotiable rules

**Scripts**
- Standard library only. No `pip install`, no network calls, no telemetry, ever.
- Python 3.8 compatible (no `list[str]` in annotations, no `match`, no `X | Y` types). Today this is only checked by a syntax scan, not by running on a real 3.8 (roadmap R-62).
- Every `open()` / `read_text()` / `write_text()` passes `encoding="utf-8"`. Script output stays ASCII (Windows consoles often use cp1252 and crash on symbols like a check mark or arrow).
- Users never see a Python traceback. Raise `TokenError` (see `laser_tokens.py`) with a message that says what happened, why, and what to run next. Exit codes: 0 ok, 1 findings or failed checks, 2 bad usage or an unreadable input file.
- Do not rename or remove a script, flag, error code (`E0xx`, `W1xx`) or output file without asking the user. People's projects and docs depend on them.
- New behavior gets a check in `laser/evals/run_checks.py` **first** (write it, watch it fail, then implement).

**Skill content**
- `SKILL.md` is a router: under 500 lines, no deep detail. Detail goes in `references/`, loaded only at the phase that needs it.
- Every file under `references/` must be mentioned in `SKILL.md`. Every path in backticks in `SKILL.md` must exist (`run_checks.py` enforces both).
- Any command or flag shown in a doc must exist and work. Show the Windows form first.
- Write for a smart non-coder: plain words, explain code from scratch, no unexplained jargon (DTCG, OKLCH, alias, semantic token). Short sentences.
- Never weaken the approval gates (brief approval before Phase 1, approval after every phase) or the escape hatches (user keeps another design system; explicit user override wins).
- No borrowed identity: no copied Material, shadcn or Tailwind default look. The example product Pebble stays fictional.

**Truth and honesty**
- Contrast numbers, token counts and pass rates in docs come from running the scripts, never from memory. If you change tokens, re-measure every number quoted in docs and `LASER.md` (example: white on brand violet is quoted as 5.16:1).
- Do not claim what has not been tested. Current known limits (v0.1.0), remove one only after you verify it and write down the version tested:
  - Tailwind output has never been compiled with the real Tailwind compiler.
  - Figma import of the generated JSON has never been tried; plan-dependent.
  - Scripts have not run on real Windows (only a simulated cp1252 console).
  - One alternate theme only (light plus one).
  - SaaS, marketing and commerce packs are starter depth; the AI pack is the deep one.
  - Prompt evals and trigger tests have never been run with a model.
- WCAG levels must be exact: 2.4.11, 2.5.7, 2.5.8, 3.3.8 are AA; 3.3.7 is A; 2.4.13 and 2.3.3 are AAA. Reduced motion support is good practice, not an AA requirement.
- Tool and library facts (Tailwind v4, DTCG, Figma, Playwright) go stale. Check current docs before you write or change them, and say which version you checked.

**Safety (the founder lens)**
- Never commit secrets, `.env` files or real user data. Docs and examples must tell AI-app builders: model API keys never ship in browser code; cap usage and cost per user; treat user input and retrieved text as untrusted (prompt injection).

**Data model**
- The DTCG JSON token file is the single source of truth. Never hand-edit anything under `tokens/build/`; change tokens, then rebuild.
- IDs are never renumbered or reused: brief items `PRD- AUD- TASK- BRD- TEC- SCP- CON-`, decisions `D-001...`, roadmap items `R-01...`.
- CSS names drop the tier and `$root`: `semantic.color.surface.$root` becomes `--color-surface`; primitives keep `--primitive-...`.

## 5. How to work on one roadmap item

1. Read the item in `ROADMAP.md` and the "Ready to ship when" list for its release.
2. Restate the item in one sentence and name the files you expect to touch. If it needs a decision the roadmap does not make (a file format change, a new dependency, a rename), ask the user.
3. Add or extend a check in `run_checks.py` that fails for the right reason.
4. Make the smallest change that passes. No drive-by refactors.
5. Run all checks. Fix every failure you caused. If a failure was already there, say so.
6. If you changed a script, token output or example: rebuild the example, then confirm `run_checks.py` shows the committed build matches a fresh build.
7. If the change affects what the user sees (showcase page, component code): render it with Playwright (Chromium is usually preinstalled) and look at light, dark and a 375px-wide screen. Check there are no undefined CSS variables and no console errors. A passing script is not a visual check.
8. Update the docs that describe the change and the "known limits" list if a limit is now verified or new.
9. Commit with the item ID first: `R-04: catch template literals in find_hardcoded`. One item per commit when practical.

## 6. Testing the skill itself (needs a model)

`run_checks.py` tests code, not behavior. To test behavior:
1. Open a fresh session with only this skill installed.
2. Run each prompt in `laser/evals/evals.json` and grade it against its `expectations`; do the same for `laser/evals/trigger-tests.json`.
3. Three runs per prompt (model output varies). Save results under `laser/evals/results/vX.Y.Z/` with the date and model name.
4. A prompt that fails means an instruction in `SKILL.md` or a reference let it through. Fix the instruction, not the grading.

If you cannot run a model here, say so plainly and leave those gate items unticked. Never tick a gate you did not verify.

## 7. Releasing

A release is done only when every box in that version's "Ready to ship when" list in `ROADMAP.md` is ticked **with evidence** (a command output, a file path, a result file).

1. Full checks pass, on Windows if the release touches scripts (R-03).
2. Bump the version everywhere it appears. Find them first: Windows `Select-String -Path laser\*.md,laser\assets\*.md -Pattern "0\.1\.0"`, or `grep -rn "0\.1\.0" laser --include=*.md`. Today it appears in `SKILL.md` ("Honest limits") and in `assets/LASER-template.md`. Add a root `CHANGELOG.md` entry listing the R-IDs shipped.
3. Package the skill (the packager leaves `evals/` out): from the folder that holds the skill-creator `scripts/` directory run `python -m scripts.package_skill <path-to>/laser <output-dir>`. Unpack the result into an empty folder and confirm `SKILL.md`, `references/`, `scripts/`, `assets/`, `examples/` are present and `evals/` is not.
4. Show the user the diff summary, the changelog entry and the package path. **Do not push, tag or publish a GitHub release until the user says so.** When they do: `git push origin release/vX.Y.Z`, open a pull request, and after merge `git tag vX.Y.Z` and `git push origin vX.Y.Z`. Attach `laser.skill` to the release.
5. After the release is published, go back to section 1 for the next one.

## 8. Ask the user before

- Changing the token file schema, the `$extensions.laser` fields, or any output file name.
- Adding any dependency, network access, or a new script that users must run.
- Changing the interview questions' order, the approval gates, or the escape hatches.
- Deleting content from `references/` (move it or ask).
- Editing this file. Propose the change in your final message instead; the user decides.

## 9. Final message format

Short, in plain words: what changed (3 to 6 lines), which checks you ran and their results (numbers), which gate items you ticked and which are still open and why, and the one next step. No recap of every file touched.
