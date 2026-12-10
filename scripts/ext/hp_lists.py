#!/usr/bin/env python3
"""Inventory of the added tests of the strengthened hidden suite (H+) and the two lists of SPEC 3.3.

Specification: reports/r3_hplus/SPEC.md, section 3, item 3. Run from the worktree root, before the regrade:
    .venv/bin/python scripts/ext/hp_lists.py
    .venv/bin/python scripts/ext/hp_lists.py reduced     # after the list: the two reduced suites
    .venv/bin/python scripts/ext/hp_lists.py removed     # the log of removed tests, from reports/r3_hplus/fixes
    .venv/bin/python scripts/ext/hp_lists.py sheet       # the sheet of 60 added tests for the check by an author

Writes reports/r3_hplus/test_lists.csv with one row per added test:
    task, set, test, rules, annotation_only, scheduling_or_wait, basis

annotation_only = yes
    Every rule of the test has a quote that is only a signature with a return annotation (or only the
    annotation), for example "keys()->list[str]" or "-> int". A quote that says anything else, or that uses
    the arrow for a mapping ("False -> ASC") or in a worked example, is not in the list. The quotes with an
    arrow were read one by one, and the pattern below gives the same list as that reading. The list goes by
    the quote alone, as the specification says, also where the test asserts more than the type.

scheduling_or_wait = yes
    The test, or a helper of the test file that it calls, starts a thread, sleeps, passes a timeout larger
    than zero, or waits with a limit; or the plan note of its rule starts with "wait" or "scheduling" or
    says that the result depends on scheduling. The list is wide on purpose. It also holds tests in which
    a limit only ends the test.
"""
from __future__ import annotations

import ast
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext import hp_rules_exec as H  # noqa: E402
from ext.fb3_reqmap_exec import parse_record  # noqa: E402

OUT = H.OUT / "test_lists.csv"
TYPE_WORD = r"(?:None|int|str|bool|bytes|float|list|dict|tuple|set|Any|[A-Z][A-Za-z]+)"
TYPE = rf"{TYPE_WORD}(?:\[[\w\[\], .|]*\])?"
SIGNATURE = re.compile(rf"^`?(?:async\s+)?(?:[\w.]+\(.*\))?\s*->\s*{TYPE}`?$")
SOURCE = {
    "thread": re.compile(r"\bthreading\b|\bThread\(|ThreadPoolExecutor"),
    "sleep": re.compile(r"\btime\.sleep\(|asyncio\.sleep\(\s*(?!0\s*\))"),
    "limit": re.compile(r"wait_for\(|\.join\(\s*(?:timeout\s*=\s*)?[\d.]+|\.wait\(\s*(?:timeout\s*=\s*)?[\d.]+|\.result\(\s*(?:timeout\s*=\s*)?[\d.]+"),
    "timeout": re.compile(r"timeout\s*=\s*(?:0?\.\d*[1-9]\d*|[1-9][\d.]*)"),
}
NOTE = re.compile(r"^\s*(?:wait|scheduling)\b|depends on (?:thread )?scheduling|the (?:test|call under test) waits", re.I)


def annotation_only(quote: str) -> bool:
    parts = [p.strip() for p in re.split(r"\[\.\.\.\]|\s+and\s+", quote) if p.strip()]
    return bool(parts) and all(SIGNATURE.match(p) for p in parts)


def reduced() -> None:
    """Write the two reduced suites of SPEC 3.3 from the list: suites/hplus_a (without the tests whose rule is
    only a return annotation) and suites/hplus_b (without the tests with a thread, a sleep, a timeout or a wait).
    They are copies of suites/hplus with the listed functions cut out, made for the second run of the programs
    that reached the time limit. A task whose tests are all left out gets no file."""
    import shutil
    with open(OUT, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for key, col in (("a", "annotation_only"), ("b", "scheduling_or_wait")):
        dest = H.ROOT / "suites" / f"hplus_{key}"
        shutil.rmtree(dest, ignore_errors=True)
        n_files = 0
        for t in sorted({r["task"] for r in rows}):
            out = {r["test"] for r in rows if r["task"] == t and r[col] == "yes"}
            keep = [r["test"] for r in rows if r["task"] == t and r[col] != "yes"]
            if not keep:
                continue
            src = (H.SUITE / t / "test_hplus.py").read_text(encoding="utf-8")
            lines = src.splitlines(keepends=True)
            drop = set()
            for fn in ast.parse(src).body:
                if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name in out:
                    first = min([fn.lineno] + [d.lineno for d in fn.decorator_list])
                    drop.update(range(first, fn.end_lineno + 1))
            text = "".join(line for i, line in enumerate(lines, 1) if i not in drop)
            got = [n.name for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")]
            assert got == keep, (t, key)
            (dest / t).mkdir(parents=True)
            (dest / t / "test_hplus.py").write_text(text, encoding="utf-8")
            n_files += 1
        print(f"suites/hplus_{key}: {n_files} files")


def removed() -> None:
    """Write reports/r3_hplus/removed_tests.csv from the logs in reports/r3_hplus/fixes (SPEC 2.4). A log named
    F*.csv belongs to the second reading, a log named G*.csv to the screen on stored programs."""
    stage = {"F": "second reading", "G": "screen on stored programs"}
    out = []
    for f in sorted((H.OUT / "fixes").glob("*.csv")):
        with open(f, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["decision"].strip() == "removed":
                    out.append({"task": r["task"], "test": r["test"], "rule": r["rule"], "stage": stage[f.name[0]],
                                "reason": "two_readings" if r["second_reading"].strip() == "unclear" else "not_stated", "detail": r["what_changed"]})
    out.sort(key=lambda r: (len(r["task"]), r["task"], r["test"]))
    with open(H.OUT / "removed_tests.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["task", "test", "rule", "stage", "reason", "detail"], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"removed_tests.csv: {len(out)} rows")


def sheet() -> None:
    """SPEC 2.4, item 3: a random sample of 60 added tests, stratified by task set, for a check by an author.
    Writes reports/r3_hplus/author_check/sheet.md (description, rule and test, in random order) and
    sheet.csv (one row per test, with empty columns for the verdict). The results of the second reading and
    of the screen are not in these files."""
    import random
    done = H.OUT / "author_check" / "sheet.csv"
    if done.exists():
        with open(done, encoding="utf-8") as fh:
            if any(r["verdict"] for r in csv.DictReader(fh)):
                sys.exit("author_check/sheet.csv holds verdicts and is not written again")
    with open(OUT, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    rng = random.Random(20261208)
    n1 = round(60 * sum(r["set"] == "v1" for r in rows) / len(rows))
    pick = rng.sample([r for r in rows if r["set"] == "v1"], n1) + rng.sample([r for r in rows if r["set"] == "v2"], 60 - n1)
    rng.shuffle(pick)
    dest = H.OUT / "author_check"
    dest.mkdir(exist_ok=True)
    md = ["# Check of 60 added tests by an author", "",
          "For each test: does the description state what the test asserts? Verdicts: `stated`, `not_stated`, or `unclear` "
          "(the description can be read in two ways and the test holds under one only). Write the verdict and a short reason in `sheet.csv`.", ""]
    out = []
    for i, r in enumerate(pick, 1):
        t = r["task"]
        raw = (H.TASKS / t / "task.yaml").read_text(encoding="utf-8")
        desc = re.search(r"description:\s*(.+)", raw, re.S).group(1).strip()
        src = (H.SUITE / t / "test_hplus.py").read_text(encoding="utf-8")
        fn = next(n for n in ast.parse(src).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == r["test"])
        rules = {x["rule"]: x for x in parse_record(H.record_path(t))}
        quotes = "; ".join(f"rule {n}: {rules[int(n)]['quote']}" for n in r["rules"].split(";"))
        md += [f"## {i}. {t}, `{r['test']}`", "", "Description of the task:", "", "```text", desc, "```", "", f"Rule of the test. {quotes}", "",
               "Test (helpers and imports of the file are in `suites/hplus/" + t + "/test_hplus.py`):", "", "```python", ast.get_source_segment(src, fn), "```", ""]
        out.append({"number": i, "task": t, "set": r["set"], "test": r["test"], "verdict": "", "reason": "", "checked_by": "", "checked_on": ""})
    (dest / "sheet.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(dest / "sheet.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"author_check/sheet.md and sheet.csv: {len(out)} tests ({n1} of v1 tasks, {60 - n1} of v2 tasks)")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "sheet":
        sheet()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "reduced":
        reduced()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "removed":
        removed()
        return
    meta = H.meta_of()
    rows = []
    for t in H.all_tasks():
        f = H.SUITE / t / "test_hplus.py"
        if not f.exists():
            continue
        src = f.read_text(encoding="utf-8")
        tree = ast.parse(src)
        rules = {r["rule"]: r for r in parse_record(H.record_path(t))}
        by_test = defaultdict(list)
        for n, p in H.read_plan(t).items():
            if p["action"] == "test":
                by_test[p["test"]].append((n, p.get("note", "")))
        helpers = {n.name: ast.get_source_segment(src, n) or "" for n in tree.body
                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not n.name.startswith("test_")}
        for fn in tree.body:
            if not (isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name.startswith("test_")):
                continue
            body = ast.get_source_segment(src, fn) or ""
            seen, todo = set(), [body]
            while todo:  # helpers of the file that the test uses, also through other helpers
                text = todo.pop()
                for name, hs in helpers.items():
                    if name not in seen and re.search(rf"\b{re.escape(name)}\b", text):
                        seen.add(name)
                        todo.append(hs)
            full = body + "\n" + "\n".join(helpers[n] for n in sorted(seen))
            mine = sorted(by_test.get(fn.name, []))
            ann = []
            for n, _ in mine:
                ann.append(rules[n].get("kind") != "example" and annotation_only(rules[n]["quote"]))
            basis = [k for k, rx in SOURCE.items() if rx.search(full)]
            if any(NOTE.search(note or "") for _, note in mine):
                basis.append("note")
            rows.append({"task": t, "set": meta[t][0], "test": fn.name, "rules": ";".join(str(n) for n, _ in mine),
                         "annotation_only": "yes" if ann and all(ann) else "no",
                         "scheduling_or_wait": "yes" if basis else "no", "basis": ";".join(basis)})
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for s in ("v1", "v2"):
        rs = [r for r in rows if r["set"] == s]
        print(f"{s}: {len(rs)} added tests in {len({r['task'] for r in rs})} tasks; annotation only {sum(r['annotation_only'] == 'yes' for r in rs)}; "
              f"scheduling or wait {sum(r['scheduling_or_wait'] == 'yes' for r in rs)}")
    print(f"wrote {OUT.relative_to(H.ROOT)} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
