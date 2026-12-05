# Laser evals

Three kinds of tests, from most to least repeatable.

| File | What it tests | Needs an AI? |
|---|---|---|
| `run_checks.py` | Scripts, the worked example, skill structure, the off-system fixture | No |
| `evals.json` | 8 realistic prompts, each with expectations to grade | Yes (run the prompt, then grade) |
| `trigger-tests.json` | 14 queries that should load Laser, 12 that should not | Yes (fresh session each) |

## Run the automated checks

Windows (PowerShell):

```
py evals\run_checks.py
```

macOS / Linux:

```
python3 evals/run_checks.py
```

Expected: `53/53 checks passed`. Run it after any change to a script, a reference file or the example.

## Run the prompt evals

1. Start a fresh session with only the Laser skill installed.
2. Paste the `prompt` from an entry in `evals.json` (copy the listed `files` into the project first).
3. Grade the result against that entry's `expectations`, one line at a time: pass, fail, or partly.
4. Fix the skill, not the grading. If a prompt fails, find which instruction in `SKILL.md` or the reference file let it through.

Eval 4 and 8 use `evals/fixtures/offsystem-app/`, a small app with planted problems (removed focus outline, hard-coded colors, Tailwind default palette, off-scale sizes). `run_checks.py` checks the finder reports each one.

## Run the trigger tests

For each query in `trigger-tests.json`, note the `context`, start a fresh session, and see whether Laser loads. Two entries are listed as `known_ambiguous`: either outcome is acceptable. If the real results differ from the lists, change the `description` in `SKILL.md` front matter and run again. The skill-creator description optimizer can automate this loop.

## What is not covered

- Whether the interview *feels* good: only a human can judge that.
- Tailwind output is not compiled here (no Tailwind compiler in the test environment).
- Figma import of the generated files is not tested.
