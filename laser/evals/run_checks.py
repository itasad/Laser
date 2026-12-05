#!/usr/bin/env python3
"""Automated checks for the Laser skill. Python standard library only.

Run from anywhere:

    py evals\\run_checks.py            (Windows)
    python3 evals/run_checks.py        (macOS / Linux)

What it checks (no AI involved, so these are repeatable):
  1. Skill structure: SKILL.md front matter, length, and that every file it points to exists.
  2. Color math: a few contrast values that must never change.
  3. The worked example (examples/friendly-violet): tokens valid, every contrast pair passes,
     the committed build files are up to date (no hand edits, no stale output).
  4. A fresh system from the starter spec: scaffold -> validate -> contrast -> build, including
     the optional `ls` prefix.
  5. The off-system fixture: the finder must report the problems we planted, and none in clean code.
  6. Eval files: well-formed, enough cases, no duplicates.

Exit code 0 = everything passed, 1 = something failed.
"""
import filecmp
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
SCRIPTS = os.path.join(ROOT, "scripts")
EXAMPLE = os.path.join(ROOT, "examples", "friendly-violet")
FIXTURE = os.path.join(ROOT, "evals", "fixtures", "offsystem-app", "src")

results = []  # (ok, name, detail)


def check(name, ok, detail=""):
    results.append((bool(ok), name, detail))
    print(("  PASS  " if ok else "  FAIL  ") + name + (f"  [{detail}]" if detail and not ok else ""))


def run(script, *args, cwd=None):
    cmd = [PY, "-I", os.path.join(SCRIPTS, script), *args]
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd or ROOT)
    return p.returncode, p.stdout, p.stderr


def section(title):
    print(f"\n{title}")


# ---------------------------------------------------------------- 1. structure
def check_structure():
    section("1. Skill structure")
    path = os.path.join(ROOT, "SKILL.md")
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    check("SKILL.md under 500 lines", len(lines) < 500, f"{len(lines)} lines")

    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    check("SKILL.md has front matter", bool(m))
    if m:
        fm = m.group(1)
        name = re.search(r"^name:\s*(.+)$", fm, re.M)
        desc = re.search(r"^description:\s*(.+)$", fm, re.M)
        check("name is 'laser'", bool(name) and name.group(1).strip() == "laser")
        check("description present and <= 1024 chars", bool(desc) and len(desc.group(1)) <= 1024,
              f"{len(desc.group(1)) if desc else 0} chars")
        if desc:
            check("description has no angle brackets", "<" not in desc.group(1) and ">" not in desc.group(1))

    # every path-like reference in backticks must exist
    missing = []
    for ref in sorted(set(re.findall(r"`((?:references|scripts|assets|examples|evals)/[A-Za-z0-9_./-]+)`", text))):
        if not os.path.exists(os.path.join(ROOT, ref.rstrip("/"))):
            missing.append(ref)
    check("every file SKILL.md points to exists", not missing, ", ".join(missing))

    # every reference file is mentioned somewhere in SKILL.md (no orphans)
    orphans = []
    for dirpath, _, files in os.walk(os.path.join(ROOT, "references")):
        for f in files:
            rel = os.path.relpath(os.path.join(dirpath, f), ROOT).replace(os.sep, "/")
            if rel not in text and f not in text:
                orphans.append(rel)
    check("no reference file is orphaned from SKILL.md", not orphans, ", ".join(orphans))

    # scripts compile
    bad = []
    for f in sorted(os.listdir(SCRIPTS)):
        if f.endswith(".py"):
            p = subprocess.run([PY, "-I", "-m", "py_compile", os.path.join(SCRIPTS, f)], capture_output=True, text=True)
            if p.returncode:
                bad.append(f)
    check("all scripts compile", not bad, ", ".join(bad))


# ---------------------------------------------------------------- 2. color math
def check_color():
    section("2. Color math")
    rc, out, _ = run("laser_color.py", "contrast", "#000000", "#FFFFFF")
    check("black on white is 21:1", "21" in out, out.strip()[:80])
    rc, out, _ = run("laser_color.py", "contrast", "#6D4AFF", "#FFFFFF")
    # The hex seed measures 5.15; the example's token stores the same color as 4-decimal OKLCH,
    # which measures 5.16. Both are the same color, so accept either.
    check("#6D4AFF on white is about 5.15-5.16:1 (the number quoted in the example)",
          "5.15" in out or "5.16" in out, out.strip()[:80])
    rc, out, _ = run("laser_color.py", "contrast", "#F59E0B", "#FFFFFF")
    ok = re.match(r"\s*2\.\d+:1", out) is not None  # exit code is non-zero for a failing pair
    check("amber on white is below 3:1 (eval 2 depends on this)", ok, out.strip()[:80])


# ---------------------------------------------------------------- 3. worked example
def check_example():
    section("3. Worked example (friendly-violet)")
    tok = os.path.join(EXAMPLE, "tokens", "laser.tokens.json")
    rc, out, err = run("validate_tokens.py", "--tokens", tok, "--strict")
    check("validate --strict: 0 errors, 0 warnings", rc == 0, (out + err).strip()[-200:])
    rc, out, err = run("check_contrast.py", "--tokens", tok)
    check("every contrast pair passes in light and dark", rc == 0, (out + err).strip()[-200:])

    with tempfile.TemporaryDirectory() as tmp:
        rc, out, err = run("build_tokens.py", "--tokens", tok, "--out", tmp)
        check("build runs", rc == 0, (out + err).strip()[-200:])
        stale = []
        for rel in ("tokens.css", "tailwind.css", "tokens.ts",
                    os.path.join("figma", "primitives.tokens.json"),
                    os.path.join("figma", "semantic.light.tokens.json"),
                    os.path.join("figma", "semantic.dark.tokens.json")):
            a, b = os.path.join(tmp, rel), os.path.join(EXAMPLE, "tokens", "build", rel)
            if not (os.path.exists(a) and os.path.exists(b) and filecmp.cmp(a, b, shallow=False)):
                stale.append(rel)
        check("committed build files match a fresh build (no hand edits)", not stale, ", ".join(stale))

        # the showcase page: regenerates and every var() it uses is defined
        page = os.path.join(tmp, "index.html")
        rc, out, err = run("make_docs_page.py", "--tokens", tok, "--out", page)
        check("docs page generates", rc == 0 and os.path.exists(page), (out + err).strip()[-200:])

    css = open(os.path.join(EXAMPLE, "tokens", "build", "tokens.css"), encoding="utf-8").read()
    html = open(os.path.join(EXAMPLE, "docs", "index.html"), encoding="utf-8").read()
    defined = set(re.findall(r"(--[a-z0-9-]+)\s*:", css + html))
    used = set(re.findall(r"var\((--[a-z0-9-]+)", html))
    undefined = sorted(u for u in used if u not in defined)
    check("showcase page uses no undefined CSS variables", not undefined, ", ".join(undefined[:8]))

    # the decision record must mention every token decision ID that the tokens cite
    laser_md = open(os.path.join(EXAMPLE, "LASER.md"), encoding="utf-8").read()
    cited = set(re.findall(r'"decision":\s*"(D-\d+)"', open(tok, encoding="utf-8").read()))
    unknown = sorted(d for d in cited if f"### {d} " not in laser_md)
    check("every decision ID cited in tokens exists in LASER.md", not unknown, ", ".join(unknown))

    brief = open(os.path.join(EXAMPLE, "brief.md"), encoding="utf-8").read()
    brief_ids = set(re.findall(r"\*\*((?:PRD|AUD|TASK|BRD|TEC|SCP|CON)-\d+)\*\*", brief))
    cited_ids = set(re.findall(r"\b(?:PRD|AUD|TASK|BRD|TEC|SCP|CON)-\d+\b", laser_md))
    ghost = sorted(cited_ids - brief_ids)
    check("every brief ID cited in LASER.md exists in brief.md", not ghost, ", ".join(ghost))
    no_source = [l for l in brief.splitlines()
                 if re.match(r"- \*\*[A-Z]+-\d+\*\*", l) and not re.search(r"· (user|ASSUMED|file:)", l)]
    check("every brief item carries a source tag", not no_source, no_source[0][:60] if no_source else "")


# ---------------------------------------------------------------- 4. fresh system
def check_fresh_system():
    section("4. Fresh system from the starter spec")
    with tempfile.TemporaryDirectory() as tmp:
        rc, spec_json, _ = run("scaffold_tokens.py", "--example")
        spec = os.path.join(tmp, "laser.spec.json")
        open(spec, "w", encoding="utf-8").write(spec_json)
        out_dir = os.path.join(tmp, "tokens")
        rc, out, err = run("scaffold_tokens.py", spec, "--out", out_dir)
        check("scaffold writes token files", rc == 0 and os.path.exists(os.path.join(out_dir, "laser.tokens.json")), (out + err)[-200:])
        tok = os.path.join(out_dir, "laser.tokens.json")
        rc, out, err = run("validate_tokens.py", "--tokens", tok)
        check("scaffolded tokens validate with 0 errors", rc == 0, (out + err)[-300:])
        rc, out, err = run("check_contrast.py", "--tokens", tok)
        check("scaffolded tokens pass every contrast pair", rc == 0, (out + err)[-300:])

        # refuses to overwrite without --force
        rc, _, _ = run("scaffold_tokens.py", spec, "--out", out_dir)
        check("scaffold refuses to overwrite without --force", rc != 0)

        b1 = os.path.join(tmp, "b1")
        rc, out, err = run("build_tokens.py", "--tokens", tok, "--out", b1)
        css = open(os.path.join(b1, "tokens.css"), encoding="utf-8").read() if rc == 0 else ""
        check("build (no prefix) emits --color-surface", "--color-surface:" in css, (out + err)[-200:])

        b2 = os.path.join(tmp, "b2")
        rc, out, err = run("build_tokens.py", "--tokens", tok, "--out", b2, "--prefix", "ls")
        css2 = open(os.path.join(b2, "tokens.css"), encoding="utf-8").read() if rc == 0 else ""
        tw2 = open(os.path.join(b2, "tailwind.css"), encoding="utf-8").read() if rc == 0 else ""
        check("build with prefix 'ls' emits --ls-color-surface", "--ls-color-surface:" in css2, (out + err)[-200:])
        check("prefixed build has no unprefixed semantic variables", not re.search(r"^\s*--color-surface:", css2, re.M))
        check("prefixed Tailwind file uses @theme inline", "@theme inline" in tw2)

        # a deliberate break must be caught, with a readable error and no traceback
        broken = os.path.join(tmp, "broken.tokens.json")
        data = json.load(open(tok, encoding="utf-8"))
        data["semantic"]["color"]["surface"]["$root"]["$value"] = "{primitive.color.nope.500}"
        json.dump(data, open(broken, "w", encoding="utf-8"))
        rc, out, err = run("validate_tokens.py", "--tokens", broken)
        check("validator catches a missing alias", rc == 1 and "Traceback" not in err, (out + err)[-200:])
        rc, out, err = run("build_tokens.py", "--tokens", broken, "--out", os.path.join(tmp, "b3"))
        check("build fails cleanly (no traceback) on a broken file", rc != 0 and "Traceback" not in err, err[-200:])


# ---------------------------------------------------------------- 5. fixture
def check_fixture():
    section("5. Off-system fixture")
    tok = os.path.join(EXAMPLE, "tokens", "laser.tokens.json")
    rc, out, err = run("find_hardcoded.py", FIXTURE, "--tokens", tok, "--json")
    try:
        data = json.loads(out)
    except ValueError:
        check("finder returns JSON", False, (out + err)[:200])
        return
    f = data["findings"]
    rules = {x["rule"] for x in f}
    by_file = {}
    for x in f:
        by_file.setdefault(os.path.basename(x["file"]), []).append(x)
    check("finder exits 1 on the bad fixture", rc == 1)
    check("critical: removed focus outline found in Button.css",
          any(x["rule"] == "focus-removed" and x["file"].endswith("Button.css") for x in f))
    for rule in ("color-hex", "color-function", "color-named", "tw-default-palette", "tw-arbitrary-color",
                 "tw-arbitrary-size", "font-family-literal", "z-index-literal", "motion-literal"):
        check(f"rule fires: {rule}", rule in rules)
    check("clean file has zero findings", "Clean.tsx" not in by_file)
    check("findings carry a token suggestion", sum(1 for x in f if x.get("suggestion")) >= len(f) * 0.9)
    check("counts: >=1 critical, >=8 major, >=6 minor",
          data["counts"]["critical"] >= 1 and data["counts"]["major"] >= 8 and data["counts"]["minor"] >= 6,
          str(data["counts"]))

    # laser-ignore must silence a line
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "x.css")
        open(p, "w", encoding="utf-8").write(".a { color: #123456; } /* laser-ignore */\n.b { color: #654321; }\n")
        rc, out, _ = run("find_hardcoded.py", p, "--json")
        hits = [x["snippet"] for x in json.loads(out)["findings"]]
        check("laser-ignore silences only its own line", hits == ["#654321"], str(hits))

    # the example's own build and docs must be clean of drift, apart from intentional demos
    rc, out, _ = run("find_hardcoded.py", os.path.join(EXAMPLE, "docs"), "--min-severity", "critical", "--json")
    check("example showcase page has no critical findings", json.loads(out)["counts"]["critical"] == 0)

    # P0-3: an unrelated :focus-visible rule must NOT suppress focus-removed on another selector
    with tempfile.TemporaryDirectory() as tmp:
        bad_css = os.path.join(tmp, "mixed.css")
        open(bad_css, "w", encoding="utf-8").write(
            ".link:focus-visible { box-shadow: 0 0 0 2px var(--color-focus-ring); }\n"
            ".btn:focus { outline: none; }\n"
        )
        rc, out, _ = run("find_hardcoded.py", bad_css, "--json")
        hits = [x for x in json.loads(out)["findings"] if x["rule"] == "focus-removed"]
        check("focus-removed still fires when only another selector has :focus-visible",
              rc == 1 and len(hits) == 1 and hits[0]["line"] == 2, str(hits))

        ok_css = os.path.join(tmp, "paired.css")
        open(ok_css, "w", encoding="utf-8").write(
            ".btn:focus { outline: none; }\n"
            ".btn:focus-visible { outline: 2px solid transparent; box-shadow: var(--shadow-focus); }\n"
        )
        rc, out, _ = run("find_hardcoded.py", ok_css, "--json")
        hits = [x for x in json.loads(out)["findings"] if x["rule"] == "focus-removed"]
        check("focus-removed suppressed only when same selector has :focus-visible replacement",
              len(hits) == 0, str(hits))


# ---------------------------------------------------------------- 6. eval files
def check_eval_files():
    section("6. Eval files")
    ev = json.load(open(os.path.join(ROOT, "evals", "evals.json"), encoding="utf-8"))
    cases = ev["evals"]
    check("at least 5 eval prompts", len(cases) >= 5, str(len(cases)))
    check("eval ids unique", len({c["id"] for c in cases}) == len(cases))
    check("each eval has a prompt and >= 3 expectations",
          all(c.get("prompt") and len(c.get("expectations", [])) >= 3 for c in cases))
    missing = []
    for c in cases:
        for f in c.get("files", []):
            if not f.startswith("(") and not os.path.exists(os.path.join(ROOT, f)):
                missing.append(f)
    check("files referenced by evals exist", not missing, ", ".join(missing))

    tr = json.load(open(os.path.join(ROOT, "evals", "trigger-tests.json"), encoding="utf-8"))
    pos, neg = tr["should_trigger"], tr["should_not_trigger"]
    check("at least 10 should-trigger and 10 should-not queries", len(pos) >= 10 and len(neg) >= 10, f"{len(pos)}/{len(neg)}")
    q = [(x["query"], x["context"]) for x in pos + neg]
    check("no duplicate query+context pairs", len(set(q)) == len(q))
    check("same query never appears in both lists with the same context",
          not ({(x["query"], x["context"]) for x in pos} & {(x["query"], x["context"]) for x in neg}))


# ---------------------------------------------------------------- 7. P0 hardening
def check_p0_hardening():
    section("7. P0 security and stability checks")
    src_tok = os.path.join(EXAMPLE, "tokens", "laser.tokens.json")
    with tempfile.TemporaryDirectory() as tmp:
        # P0-1a: unsafe CSS prefix must be rejected without injection or traceback
        bad_prefix = os.path.join(tmp, "bad_prefix.tokens.json")
        data = json.load(open(src_tok, encoding="utf-8"))
        data["$extensions"]["laser"]["prefix"] = "x:0}</style><script>alert(1)</script>/*"
        json.dump(data, open(bad_prefix, "w", encoding="utf-8"))
        rc, out, err = run("validate_tokens.py", "--tokens", bad_prefix)
        check("validator rejects unsafe CSS prefix", rc == 1 and "Traceback" not in err, (out + err)[-200:])
        rc, out, err = run("build_tokens.py", "--tokens", bad_prefix, "--out", os.path.join(tmp, "b_pref"))
        check("build fails cleanly on unsafe CSS prefix", rc != 0 and "Traceback" not in err, (out + err)[-200:])
        doc_pref = os.path.join(tmp, "doc_pref.html")
        rc, out, err = run("make_docs_page.py", "--tokens", bad_prefix, "--out", doc_pref)
        check("docs page refuses unsafe CSS prefix", rc != 0 and "Traceback" not in err and not os.path.exists(doc_pref),
              (out + err)[-200:])

        # P0-1b: unsafe fontFamily must be rejected before reaching <style>
        bad_font = os.path.join(tmp, "bad_font.tokens.json")
        data = json.load(open(src_tok, encoding="utf-8"))
        data["primitive"]["font"]["family"]["body"]["$value"] = ["Inter", "</style><script>alert(1)</script>"]
        json.dump(data, open(bad_font, "w", encoding="utf-8"))
        rc, out, err = run("validate_tokens.py", "--tokens", bad_font)
        check("validator rejects unsafe fontFamily", rc == 1 and "Traceback" not in err, (out + err)[-200:])
        doc_font = os.path.join(tmp, "doc_font.html")
        rc, out, err = run("make_docs_page.py", "--tokens", bad_font, "--out", doc_font)
        check("docs page refuses unsafe fontFamily", rc != 0 and "Traceback" not in err and not os.path.exists(doc_font),
              (out + err)[-200:])

        # P0-2: nested */ bypass (**//) in description must not break out of JSDoc in tokens.ts
        bad_desc = os.path.join(tmp, "bad_desc.tokens.json")
        data = json.load(open(src_tok, encoding="utf-8"))
        data["semantic"]["color"]["surface"]["$root"]["$description"] = "ok **// export const pwned = 1; /*"
        json.dump(data, open(bad_desc, "w", encoding="utf-8"))
        b_desc = os.path.join(tmp, "b_desc")
        rc, out, err = run("build_tokens.py", "--tokens", bad_desc, "--out", b_desc, "--targets", "ts")
        ts_text = open(os.path.join(b_desc, "tokens.ts"), encoding="utf-8").read() if rc == 0 else ""
        check("tokens.ts neutralizes nested */ comment breakout",
              rc == 0 and "\n  /** ok " in ts_text and "**/" not in ts_text and "*/ export const pwned" not in ts_text,
              ts_text[:300])

        # P0-4: cyclic $ref without /$value and out-of-range array $ref must return E006 without traceback
        bad_ref_cycle = os.path.join(tmp, "bad_ref_cycle.tokens.json")
        data = json.load(open(src_tok, encoding="utf-8"))
        data["semantic"]["color"]["surface"]["canvas"]["$value"] = {"$ref": "#/semantic/color/surface/canvas"}
        json.dump(data, open(bad_ref_cycle, "w", encoding="utf-8"))
        rc, out, err = run("validate_tokens.py", "--tokens", bad_ref_cycle)
        check("validator catches cyclic $ref without /$value cleanly",
              rc == 1 and "E006" in out and "Traceback" not in err, (out + err)[-200:])

        bad_ref_idx = os.path.join(tmp, "bad_ref_idx.tokens.json")
        data = json.load(open(src_tok, encoding="utf-8"))
        data["semantic"]["font"]["body"]["$value"] = {"$ref": "#/primitive/font/family/body/$value/abc"}
        json.dump(data, open(bad_ref_idx, "w", encoding="utf-8"))
        rc, out, err = run("validate_tokens.py", "--tokens", bad_ref_idx)
        check("validator catches invalid array index in $ref cleanly",
              rc == 1 and "E006" in out and "Traceback" not in err, (out + err)[-200:])


def main():
    print(f"Laser checks ({ROOT})")
    for fn in (check_structure, check_color, check_example, check_fresh_system, check_fixture, check_eval_files, check_p0_hardening):
        try:
            fn()
        except Exception as e:  # a crashed check is a failed check
            check(f"{fn.__name__} ran without crashing", False, f"{type(e).__name__}: {e}")
    failed = [r for r in results if not r[0]]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    if failed:
        print("Failed:")
        for _, name, detail in failed:
            print(f" - {name}" + (f"  [{detail}]" if detail else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
