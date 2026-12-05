# Laser

**Laser is a Claude skill that helps you build a custom design system from scratch.** It is for product designers, developers and founders who want a design system that fits their product, brand and technical workflow, without starting from a pre-built kit or template.

Laser does not hand out a ready-made look. It brings a *method*: it interviews you, writes a project brief you approve, then builds your system one approved phase at a time. The result is a single source of truth for your design decisions (a JSON token file) plus generated CSS, Tailwind v4, TypeScript and Figma-import files, accessibility checks, component code, a showcase page and a written decision log.

> Status: **v0.1.1**, private repository. See [Known limits](#known-limits-v011) for what has and has not been verified.

---

## Contents

1. [What you get](#what-you-get)
2. [How Laser works](#how-laser-works)
3. [How the files fit together](#how-the-files-fit-together)
4. [Repository structure](#repository-structure)
5. [Install the skill](#install-the-skill)
6. [Try it](#try-it)
7. [Run the scripts](#run-the-scripts)
8. [Tokens in plain words](#tokens-in-plain-words)
9. [Testing](#testing)
10. [Known limits (v0.1.1)](#known-limits-v011)
11. [Roadmap and contributing](#roadmap-and-contributing)

---

## What you get

| You give Laser | Laser gives you |
|---|---|
| Your product idea, audience and tasks | `brief.md`: an approved, ID-numbered brief (the *why*) |
| A logo, brand guide, screenshots or existing code (any of these, or none) | `LASER.md`: a decision log; every choice has a reason and points back to a brief item (the *what*) |
| Your stack (HTML/CSS and Tailwind, React and TypeScript, Figma) | `tokens/laser.tokens.json` (+ a dark file): one master file in the DTCG format |
| Your product type (AI, SaaS, marketing, commerce) | Generated `tokens.css`, `tailwind.css`, `tokens.ts`, Figma-import JSON |
| | Contrast results for every text and background pair, in every theme |
| | Component code with a full state set, a product pattern pack, and a showcase page |

Laser aims at **WCAG 2.2 AA**. Scripts check contrast and structure; they do not replace testing with real assistive technology and real people.

## How Laser works

You talk to Claude as normal. Laser decides what to do from what it finds in your project folder.

```mermaid
flowchart LR
    A["Intake<br/>role and inputs"] --> B["Interview<br/>adaptive questions"]
    B --> C["brief.md<br/>drafted by Laser"]
    C --> D{"You approve<br/>the brief?"}
    D -- "change something" --> C
    D -- "yes" --> P1["Phase 1<br/>Foundations"]
    P1 --> P2["Phase 2<br/>Tokens"]
    P2 --> P3["Phase 3<br/>Core components"]
    P3 --> P4["Phase 4<br/>Product patterns"]
    P4 --> P5["Phase 5<br/>Docs"]
    P5 --> L["LASER.md<br/>decision log"]

    style D fill:#fff4d6,stroke:#b58105
    style C fill:#e8f0ff,stroke:#3b6fd4
```

After **every** phase Laser shows you what changed in plain words, runs its checks, records each decision in `LASER.md`, and waits for your approval before the next phase.

| Phase | What happens | Output |
|---|---|---|
| Intake and interview | Laser asks your role once (founder, designer, developer, other) and adapts. It reads anything you provide before asking questions the files already answer. | Answers |
| Brief | Items get IDs (`PRD-`, `AUD-`, `TASK-`, `BRD-`, `TEC-`, `SCP-`, `CON-`) and a source (`user`, `file`, or `ASSUMED`). You approve it. | `brief.md` |
| 1 Foundations | Color, type, density, shape, motion and one signature element | `laser.spec.json` |
| 2 Tokens | Three-tier tokens built and checked | `tokens/` and `tokens/build/` |
| 3 Core components | Button, input, card and more, in your stack | Component code |
| 4 Product patterns | Patterns for your product type (AI is the deep pack) | Pattern code and tokens |
| 5 Docs | Showcase page and finished decision log | `docs/index.html`, `LASER.md` |

**Escape hatches.** Laser steps aside if your project already uses another design system you want to keep, if you explicitly override a rule (it logs the exception and moves on), or if you only want a one-off screen.

**Later, in a project that has `LASER.md`:** Laser also loads for any UI work (build a screen, add a component, audit the code, explain a token) and keeps the system consistent.

## How the files fit together

Every design decision lives in one JSON file. Everything else is generated from it or checks it.

```mermaid
flowchart TD
    SPEC["laser.spec.json<br/>approved Phase 1 choices"]
    SPEC -->|"scaffold_tokens.py"| TOK["laser.tokens.json<br/>laser.dark.tokens.json<br/>MASTER (edit these)"]

    TOK -->|"validate_tokens.py"| V["Structure, aliases,<br/>naming, tier rules"]
    TOK -->|"check_contrast.py"| C["WCAG contrast<br/>every pair, every theme"]
    TOK -->|"build_tokens.py"| B["tokens/build/ (never hand-edit)"]
    TOK -->|"make_docs_page.py"| D["docs/index.html<br/>showcase page"]

    B --> B1["tokens.css"]
    B --> B2["tailwind.css"]
    B --> B3["tokens.ts"]
    B --> B4["figma/*.tokens.json"]

    CODE["Your source code"] -->|"find_hardcoded.py"| F["Audit report:<br/>off-system colors, sizes,<br/>fonts, removed focus"]
    TOK -.->|"suggests the matching token"| F

    style TOK fill:#e8f0ff,stroke:#3b6fd4
    style B fill:#f2f2f2,stroke:#888
```

### Three tiers of tokens

```mermaid
flowchart LR
    P["primitive<br/>raw values<br/>brand-600, space-4"] --> S["semantic<br/>named by job<br/>action-primary, surface"]
    S --> K["component<br/>button-primary-bg<br/>input-border-focus"]
    K --> U["Your product code"]
    S --> U
```

Product code touches **semantic** or **component** tokens only. That is what lets you change a brand color or add dark mode in one place.

## Repository structure

```
Laser/                                 repository root
├── README.md                          this file
├── AGENTS.md                          instructions for coding agents that maintain Laser
├── .gitignore
├── .gitattributes
└── laser/                             THE SKILL (this folder is what gets packaged)
    ├── SKILL.md                       router: decides what to do and which file to load next
    ├── assets/
    │   ├── brief-template.md          starting point for a project's brief.md
    │   └── LASER-template.md          starting point for a project's decision log
    ├── references/                    loaded on demand, one per phase or topic
    │   ├── interview-guide.md         question bank and how to adapt to the user
    │   ├── brief-guide.md             how to write and approve the brief
    │   ├── decision-record.md         how to log decisions and run impact checks
    │   ├── phase-1-foundations.md     color, type, density, shape, motion
    │   ├── phase-2-tokens.md          token tiers, naming, building
    │   ├── phase-3-components.md      component anatomy and full state set
    │   ├── phase-5-docs.md            showcase page and docs
    │   ├── accessibility.md           WCAG 2.2 AA requirements, with levels
    │   ├── audit.md                   how to audit a codebase against its system
    │   ├── outputs/
    │   │   ├── html-tailwind.md       HTML/CSS and Tailwind v4 output
    │   │   ├── react-ts.md            React and TypeScript output
    │   │   └── figma.md               Figma variables output
    │   └── packs/                     Phase 4 product pattern packs
    │       ├── ai.md                  deep: chat, streaming, agent steps, citations, risks
    │       ├── saas.md                starter depth
    │       ├── marketing.md           starter depth
    │       └── commerce-mobile.md     starter depth
    ├── scripts/                       Python 3.8+, standard library only, no network
    │   ├── laser_color.py             OKLCH color math and WCAG contrast
    │   ├── laser_tokens.py            shared token library (load, resolve, naming)
    │   ├── scaffold_tokens.py         spec to three-tier tokens
    │   ├── validate_tokens.py         structure and naming checks
    │   ├── check_contrast.py          contrast for every pair and theme
    │   ├── build_tokens.py            CSS, Tailwind, TypeScript, Figma files
    │   ├── find_hardcoded.py          finds values that bypass the tokens
    │   └── make_docs_page.py          generates the showcase page
    ├── examples/
    │   └── friendly-violet/           worked example: "Pebble", a FICTIONAL AI writing assistant
    │       ├── brief.md               approved brief
    │       ├── LASER.md               decision log (D-001 to D-013)
    │       ├── laser.spec.json        Phase 1 choices
    │       ├── tokens/                master tokens and build/ outputs
    │       └── docs/index.html        showcase page
    └── evals/                         maintainer tests (not shipped in the .skill package)
        ├── run_checks.py              63 automated checks
        ├── evals.json                 8 realistic test prompts with expectations
        ├── trigger-tests.json         14 should-trigger and 12 should-not-trigger queries
        ├── README.md                  how to run each kind of test
        └── fixtures/offsystem-app/    sample code with planted problems for the audit
```

**Why `SKILL.md` stays short.** It is the only file always loaded. It routes to the right reference at the right phase so the assistant does not carry unneeded text. It must stay under 500 lines.

## Install the skill

The skill is the `laser/` folder. Pick one route.

**Claude Code (Windows, PowerShell)**

```powershell
# Copies the skill into your personal skills folder
Copy-Item -Recurse .\laser "$env:USERPROFILE\.claude\skills\laser"
```

**Claude Code (macOS / Linux)**

```bash
mkdir -p ~/.claude/skills && cp -r laser ~/.claude/skills/laser
```

**Claude app.** Build the package (see below) and add the resulting `laser.skill` file from the app's skills settings. Menu names change between app versions, so check the current Claude help pages.

**Build the `laser.skill` package.** Use the packaging script from Anthropic's `skill-creator` skill (it leaves `evals/` out):

```
python -m scripts.package_skill <path-to>/laser <output-folder>
```

Run it from the folder that contains `skill-creator`'s `scripts/` directory.

## Try it

Start a new chat in a project folder with the skill installed and say one of these:

| Say | What should happen |
|---|---|
| `make me a design system` | One question about your product, then the interview; nothing is built before you approve a brief |
| `I'm a founder with a violet logo and an AI app. Where do we start?` | Short interview, brief with `ASSUMED` tags, approval gate, AI pattern pack offered |
| `Audit src/ against our design system` (in a project with `LASER.md`) | A ranked report first; fixes only after you approve |
| `Add a Dialog component` (in a project with `LASER.md`) | Reads your decisions first; uses only your tokens; logs a new decision |

More test prompts with expected behavior are in [`laser/evals/evals.json`](laser/evals/evals.json).

## Run the scripts

You do not need to run these by hand; Claude runs them for you. This is for maintainers and curious people. Each command below uses the worked example. On Windows, `py` is the Python launcher; on macOS and Linux use `python3`. Every script also has `--help`.

```powershell
# 1. Check the token file is well formed
py laser\scripts\validate_tokens.py --tokens laser\examples\friendly-violet\tokens\laser.tokens.json --strict

# 2. Check contrast for every text and background pair, in every theme
py laser\scripts\check_contrast.py --tokens laser\examples\friendly-violet\tokens\laser.tokens.json

# 3. Generate CSS, Tailwind, TypeScript and Figma files
py laser\scripts\build_tokens.py --tokens laser\examples\friendly-violet\tokens\laser.tokens.json --out laser\examples\friendly-violet\tokens\build

# 4. Find hard-coded values that bypass the tokens
py laser\scripts\find_hardcoded.py laser\evals\fixtures\offsystem-app\src --tokens laser\examples\friendly-violet\tokens\laser.tokens.json

# 5. Explore a brand color before committing to it
py laser\scripts\laser_color.py palette --seed "#6D4AFF"
```

| Script | What it does | Exit code 1 means |
|---|---|---|
| `scaffold_tokens.py` | Builds the full token set from `laser.spec.json`, choosing shades by measured contrast | Could not write or spec invalid |
| `validate_tokens.py` | Checks structure, aliases, tiers and naming (codes `E0xx` errors, `W1xx` warnings) | Errors found (or warnings with `--strict`) |
| `check_contrast.py` | Tests every declared text/background pair in each theme; `--suggest` proposes fixes | At least one pair fails |
| `build_tokens.py` | Generates CSS variables, Tailwind v4 theme, typed TS tokens, Figma-import JSON | Build failed |
| `find_hardcoded.py` | Reports colors, sizes, fonts and focus removals that bypass tokens, with a suggested token | Findings exist |
| `make_docs_page.py` | Generates the showcase page and keeps your hand-written component demos | Could not write |

## Tokens in plain words

A **design token** is a named design decision, like a Figma variable. Instead of writing `#6D4AFF` in forty places, you name it once (`action-primary`) and use the name everywhere. Change the value once and the whole product follows.

Laser stores tokens in the **DTCG** format, a JSON standard for design tokens. A tiny excerpt:

```json
{
  "semantic": {
    "color": {
      "action": {
        "primary": { "$root": { "$type": "color", "$value": "{primitive.color.brand.600}" } }
      }
    }
  }
}
```

Read it as: "the primary action color is whatever brand shade 600 is." The generated CSS then contains `--color-action-primary`, which your styles use. CSS names drop the tier and `$root`.

## Testing

Run the automated checks from the repository root:

```powershell
py laser\evals\run_checks.py
```

```bash
python3 laser/evals/run_checks.py
```

Expected: `63/63 checks passed`. They cover the skill structure, color math, the worked example (including that committed build files match a fresh build), a fresh system from the starter spec, the audit fixture, the eval files, and P0 security and stability checks.

These checks test code, not behavior. Whether Claude *follows* Laser's instructions is tested by running the prompts in `evals.json` and `trigger-tests.json` with a model and grading the results; see [`laser/evals/README.md`](laser/evals/README.md).

## Known limits (v0.1.1)

Stated plainly so nobody builds on a claim that was never tested.

- **Tailwind output is not compiled.** The generated `tailwind.css` has never been run through the real Tailwind compiler.
- **Figma import is untested.** The generated files follow the expected format; whether your Figma plan imports them cleanly is unverified.
- **Not run on real Windows.** Scripts were tested on Linux, plus a simulated Windows console encoding.
- **One alternate theme.** Light plus one alternate (usually dark). No third theme and no high-contrast generator yet.
- **Packs.** The AI pack is deep; SaaS, marketing and commerce are starter depth.
- **Model behavior is untested.** The eval prompts and trigger tests exist but have not been run with a model.
- **Accessibility.** Scripts check contrast and structure. They do not test with screen readers or real users.
- **No license yet.** All rights reserved until you add one.

## Roadmap and contributing

The plan to v1.0.0 has 72 items across ten releases, each behind a written gate (v0.1.1 hardening, v0.2.0 tested components, v0.3.0 interviews and briefs, v0.4.0 themes and accessibility, v0.5.0 Figma round trip, v0.6.0 product packs, v0.7.0 drift control and CI, v0.8.0 more stacks and languages, v0.9.0 release candidate, v1.0.0 stable).

Changes are meant to be made with a coding agent. Read [`AGENTS.md`](AGENTS.md) first. It covers how to sync from GitHub at the start of every release, the rules every change must follow, and how to release.

The example system, **Pebble**, is fictional. Never copy its values into a real product; run the interview instead.
