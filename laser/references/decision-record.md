# Keeping LASER.md (the decision record)

`LASER.md` is the memory of the system. A new session, a new teammate, or Claude next week all start by reading it. If it is loose, the system drifts, so its format is strict.

## Contents
1. What goes in it
2. The decision entry format
3. When to write and when to update
4. Impact checks
5. Exceptions
6. Change log
7. Quality bar

## 1. What goes in it

Start from `assets/LASER-template.md`. Sections, in order:

1. **Header**: system name, version, brief version it builds on, token files, prefix, themes.
2. **Phase status**: table of phases 1-5 with `not started | in progress | approved | deferred` and date.
3. **Decisions**: the log (section 2).
4. **Conventions**: naming rules in use (prefix, `$root`, kebab-case), tier rules, where files live, commands to rebuild.
5. **Exceptions**: approved deviations (section 5).
6. **Open questions**: things still undecided, each with an owner.
7. **Change log**: dated, one line per change, newest first.

## 2. The decision entry format

Every decision uses this shape. The **Why** and **Brief** fields are required; an entry without them is incomplete, because the reason is the whole value of the record.

```markdown
### D-007 · Primary action color
- **Decision:** Brand violet `#6D4AFF` anchors brand-600; filled buttons use it with white text.
- **Why:** BRD-1 asks for "friendly but trustworthy"; violet reads friendly and the seed passes about 5.2:1 with white, so no shade shifting was needed.
- **Brief:** BRD-1, AUD-2
- **Alternatives rejected:** Coral (reads as "error" next to danger red); blue (generic, BRD-3 "not generic").
- **Tokens:** `semantic.color.action.primary.*`
- **Status:** accepted · 2026-03-02 · approved by Sam
```

Fields: ID (sequential, never reused), title, decision, why, brief IDs, alternatives rejected (at least one when there was a real choice), tokens affected (so audits can find it), status (`proposed | accepted | superseded by D-0XX | rejected`), date, who approved.

Token files carry the same link in the other direction: `$extensions.laser.decision` and `$extensions.laser.brief` on the group. `validate_tokens.py` warns (W102) about semantic groups with no decision ID.

## 3. When to write and when to update

- **Before** changing tokens or adding a component: write the decision as `proposed`, get approval, set `accepted`. Tokens follow the decision, never the reverse.
- **End of every phase:** add or update all decisions made, set the phase status, add a change-log line.
- **Each session start** on an existing system: read `LASER.md` and the brief; at the end, update it again, even if only a change-log line.
- A decision that replaces another: mark the old one `superseded by D-0XX`; never delete.
- Record the `ASSUMED` defaults printed by `scaffold_tokens.py` as decisions the user must confirm (status `proposed`).

## 4. Impact checks

Run one whenever: the brief changes; a decision is superseded; a primitive color, type scale or spacing base changes; a request conflicts with an accepted decision.

1. Search `LASER.md` for decisions citing the affected brief IDs or tokens.
2. Search the tokens file for `$extensions.laser.decision` values of those IDs.
3. Search product code (`find_hardcoded.py`, plus grep for the changed token names) for usages.
4. Report: decisions affected, tokens affected, files affected, and what you would change. Ask before changing.

A request that contradicts an accepted decision gets a short, honest response: name the decision and its reason, state the cost of overriding it, and offer both paths (keep, or supersede with a new decision). If the user chooses to override, supersede properly; do not quietly hard-code.

## 5. Exceptions

A deviation the user approved goes in **Exceptions**, one line each: what, where, why, date. Examples: "Marketing page hero uses a one-off gradient (not tokenized): campaign, ends 2026-04-01." `find_hardcoded.py` honors a `laser-ignore` comment on the line; each such comment should have a matching Exceptions entry. Revisit expired exceptions at the next audit.

## 6. Change log

Newest first. One line: `2026-03-02 · v0.2.0 · Added toast + banner tokens (D-012, D-013) · validate ✓ contrast ✓ build ✓`. Include the check status so the log doubles as proof the gates passed.

## 7. Quality bar

- No decision without a Why and brief IDs.
- No token groups the decision log does not explain.
- Anyone can rebuild the system from the file: the commands in Conventions work as written.
- The file stays under about 400 lines; when it grows past that, move superseded decisions to a `LASER-archive.md` and link it.
