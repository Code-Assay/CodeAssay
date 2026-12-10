#!/usr/bin/env python3
"""Rule records and added tests of the strengthened hidden suite (H+): execution and checks.

Specification: reports/r3_hplus/SPEC.md, section 2. Codebook of the rule records:
reports/r3_fb3/reqmap_codebook.md. Record format: see scripts/ext/fb3_reqmap_exec.py.

Files of one task
    reports/r3_fb3/fb3_reqmap_tasks/<task>.txt   rule record of a task of the earlier sample (not changed), or
    reports/r3_hplus/rules/<task>.txt            rule record of another task, same format
    suites/hplus/<task>/test_hplus.py            the added tests
    reports/r3_hplus/plan/<task>.csv             one row per rule that the hidden suite does not check:
                                                 rule,action,test,reason,note
                                                 action "test": test = name of the added test function
                                                 action "none": reason = time_limit, no_input or two_readings

An added test is a top-level function test_ruleNN_<words> (NN = number of the rule, two digits; a test
shared by rules that no input can tell apart is named after the lowest number). Its docstring starts
with "Rule NN: " followed by the quote of the rule as it stands in the record.

Usage (from the worktree root, with .venv/bin/python)
    hp_rules_exec.py run task203 [task204 ...]   execute and print, for work in progress
    hp_rules_exec.py all [jobs]                  every task with a record: write reports/r3_hplus/rules.csv
                                                 and the variants for the run in the container
    hp_rules_exec.py update task203 [...]        run these tasks again and replace their rows in rules.csv

What "run" checks for a task
    1. the record parses, and every quote stands in the description
    2. the reference solution passes the hidden suite, the public suite, and the added tests (five runs)
    3. each variant is executed against the three suites
    4. every rule whose hidden mark is "no" has a row in the plan file
    5. an added test fails on the variant of its rule, exists, and has the docstring described above
    6. every added test belongs to a row of the plan file
The exit code is 1 if a check of a task fails.
"""
from __future__ import annotations

import ast
import csv
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.fb3_reqmap_exec import RECORDS as OLD_RECORDS, TASKS, _norm, check_quotes, make_variant, parse_record, run_suite  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "r3_hplus"
NEW_RECORDS = OUT / "rules"
PLAN = OUT / "plan"
SUITE = ROOT / "suites" / "hplus"
VARIANTS = ROOT / ".hp_work" / "variants"
REASONS = {"time_limit", "no_input", "two_readings"}
N_REF_RUNS = 5


def quote_problems(task: str, rules: list[dict]) -> list[str]:
    """Quote check of the earlier audit, with one addition. The agents of the study read the description
    as the raw text after "description:" in task.yaml (scripts/agents/*.py), not through a YAML parser. A
    piece of a quote that the YAML reading does not hold (for example after a '#', which YAML takes as a
    comment) is accepted when it stands in that raw text."""
    bad = check_quotes(task, rules)
    if not bad:
        return []
    raw = (TASKS / task / "task.yaml").read_text(encoding="utf-8")
    m = re.search(r"description:\s*(.+)", raw, re.S)
    desc = _norm(m.group(1)) if m else ""
    out = []
    for r in rules:
        for piece in r["quote"].split("[...]"):
            piece = _norm(piece)
            if piece and piece not in desc:
                out.append(f"{task} rule {r['rule']}: not in the description: {piece[:70]!r}")
                break
    return out


def record_path(task: str) -> Path:
    old, new = OLD_RECORDS / f"{task}.txt", NEW_RECORDS / f"{task}.txt"
    if old.exists() and new.exists():
        raise RuntimeError(f"{task}: two rule records")
    return old if old.exists() else new


def all_tasks() -> list[str]:
    return sorted((d.name for d in TASKS.iterdir() if (d / "task.yaml").exists()), key=lambda t: (len(t), t))


def meta_of() -> dict:
    v1 = json.load(open(ROOT / "tasks" / "categories.json"))
    v2 = json.load(open(ROOT / "tasks" / "categories_v2.json"))
    return {**{t: ("v1", c) for t, c in v1.items()}, **{t: ("v2", c) for t, c in v2.items()}}


def read_plan(task: str) -> dict[int, dict]:
    p = PLAN / f"{task}.csv"
    if not p.exists():
        return {}
    with open(p, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for r in rows:
        if set(r) != {"rule", "action", "test", "reason", "note"}:
            raise ValueError(f"{p.name}: columns must be rule,action,test,reason,note")
        out[int(r["rule"])] = r
    return out


def added_tests(task: str) -> dict[str, str]:
    """name -> docstring of the top-level test functions of the added test file."""
    p = SUITE / task / "test_hplus.py"
    if not p.exists():
        return {}
    tree = ast.parse(p.read_text(encoding="utf-8"))
    return {n.name: (ast.get_docstring(n) or "") for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}


def run_task(task: str, workroot: Path, write_variants: bool = False) -> tuple[list[dict], list[str]]:
    problems: list[str] = []
    rules = parse_record(record_path(task))
    problems += [f"quote: {m}" for m in quote_problems(task, rules)]
    plan = read_plan(task)
    tests = added_tests(task)
    tdir = TASKS / task
    work = workroot / task
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    for sub in ("src", "tests_hidden", "tests_public"):
        shutil.copytree(tdir / sub, work / sub, ignore=shutil.ignore_patterns("__pycache__"))
    (work / "conftest.py").write_text("import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n", encoding="utf-8")
    suites = ["tests_hidden", "tests_public"]
    if tests:
        (work / "tests_hplus").mkdir()
        shutil.copy(SUITE / task / "test_hplus.py", work / "tests_hplus" / "test_hplus.py")
        suites.append("tests_hplus")
    ref = (tdir / "src" / "solution.py").read_text(encoding="utf-8")
    for s in suites:
        for k in range(N_REF_RUNS if s == "tests_hplus" else 1):
            failed, n, status = run_suite(work, s)
            if failed or status != "ok" or n == 0:
                problems.append(f"the reference solution does not pass {s} (run {k + 1}): {failed} {status}")
                break
    rows = []
    for r in rules:
        has_variant = bool(r["hunks"] or r["append"])
        row = {"task": task, "rule": r["rule"], "kind": r["kind"], "quote": r["quote"], "basis": "executed" if has_variant else "read",
               "hidden": r["read_hidden"], "public": r["read_public"], "hidden_failed": "", "public_failed": "", "hplus_failed": "",
               "action": "", "test": "", "reason": "", "hplus": "", "note": r["note"]}
        if has_variant:
            try:
                variant = make_variant(ref, r, task)
            except (ValueError, SyntaxError) as e:
                problems.append(f"rule {r['rule']}: {e}")
                rows.append(row)
                continue
            (work / "src" / "solution.py").write_text(variant, encoding="utf-8")
            if write_variants:
                (VARIANTS / task).mkdir(parents=True, exist_ok=True)
                (VARIANTS / task / f"rule{r['rule']:02d}.py").write_text(variant, encoding="utf-8")
            got = {}
            for s in suites:
                names: list[str] = []
                for _ in range(int(r["repeat"])):
                    failed, _, status = run_suite(work, s)
                    if status == "collection_error":
                        problems.append(f"rule {r['rule']}: the variant cannot be imported by {s}")
                    names += [x for x in failed if x not in names]
                got[s] = names
            row["hidden"] = "yes" if got["tests_hidden"] else "no"
            row["public"] = "yes" if got["tests_public"] else "no"
            row["hidden_failed"] = ", ".join(got["tests_hidden"])
            row["public_failed"] = ", ".join(got["tests_public"])
            row["hplus_failed"] = ", ".join(got.get("tests_hplus", []))
        p = plan.get(r["rule"])
        if row["hidden"] == "no":
            if p is None:
                problems.append(f"rule {r['rule']}: the hidden suite does not check it and the plan file has no row")
            else:
                row["action"], row["test"], row["reason"] = p["action"], p["test"], p["reason"]
                if p["action"] == "none":
                    if p["reason"] not in REASONS:
                        problems.append(f"rule {r['rule']}: reason must be one of {sorted(REASONS)}")
                elif p["action"] == "test":
                    doc = tests.get(p["test"])
                    if doc is None:
                        problems.append(f"rule {r['rule']}: added test {p['test']!r} is not in test_hplus.py")
                    else:
                        if not re.match(rf"test_rule0*{r['rule']}_", p["test"]) and not p["note"].startswith("shared"):
                            problems.append(f"rule {r['rule']}: the name of {p['test']} does not hold the rule number")
                        pieces = [_norm(x) for x in r["quote"].split("[...]") if _norm(x)]
                        if not re.match(r"Rule \d+", doc) or not all(x in _norm(doc) for x in pieces):
                            problems.append(f"rule {r['rule']}: the docstring of {p['test']} does not start with 'Rule NN:' or does not hold the quote")
                        if has_variant and p["test"] not in row["hplus_failed"].split(", "):
                            problems.append(f"rule {r['rule']}: {p['test']} does not fail on the variant")
                else:
                    problems.append(f"rule {r['rule']}: action must be test or none")
        elif p is not None:
            problems.append(f"rule {r['rule']}: the hidden suite checks it, so the plan file must not hold it")
        row["hplus"] = "yes" if (row["hidden"] == "yes" or (row["action"] == "test" and (row["test"] in row["hplus_failed"].split(", ") or not has_variant))) else "no"
        rows.append(row)
    (work / "src" / "solution.py").write_text(ref, encoding="utf-8")
    used = {p["test"] for p in plan.values() if p["action"] == "test"}
    for name in tests:
        if name not in used:
            problems.append(f"added test {name} belongs to no row of the plan file")
    for n in plan:
        if n not in {r["rule"] for r in rules}:
            problems.append(f"plan row for rule {n}, which is not in the record")
    return rows, problems


def show(task: str, rows: list[dict], problems: list[str]) -> None:
    n = len(rows)
    nh = sum(r["hidden"] == "yes" for r in rows)
    po = sum(r["hidden"] == "no" and r["public"] == "yes" for r in rows)
    none = sum(r["hidden"] == "no" and r["public"] == "no" for r in rows)
    nt = sum(r["action"] == "test" for r in rows)
    nn = sum(r["action"] == "none" for r in rows)
    print(f"{task}: {n} rules | hidden checks {nh} | public only {po} | no test {none} | added tests for {nt} | no added test for {nn} | checked under H+ {sum(r['hplus'] == 'yes' for r in rows)}")
    for r in rows:
        if r["hidden"] == "no":
            print(f"   rule {r['rule']:>2} [{r['basis']}] public={r['public']} -> {r['action'] or 'NO PLAN'} {r['test'] or r['reason']}"
                  f"{'' if r['action'] != 'test' or r['basis'] == 'read' else ('  fails on the variant' if r['test'] in r['hplus_failed'].split(', ') else '  DOES NOT FAIL ON THE VARIANT')}")
    for p in problems:
        print("   PROBLEM", p)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "run":
        workroot = Path(tempfile.mkdtemp(prefix="hp_rules_"))
        bad = 0
        for t in sys.argv[2:]:
            try:
                rows, problems = run_task(t, workroot)
            except Exception as e:
                print(f"{t}: PROBLEM {type(e).__name__}: {e}")
                bad += 1
                continue
            show(t, rows, problems)
            bad += bool(problems)
        shutil.rmtree(workroot, ignore_errors=True)
        sys.exit(1 if bad else 0)
    elif cmd == "all":
        # hp_rules_exec.py all [jobs]: tasks are independent, so several can run at the same time
        jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        workroot = Path(tempfile.mkdtemp(prefix="hp_rules_"))
        meta = meta_of()
        shutil.rmtree(VARIANTS, ignore_errors=True)
        out, bad, missing = [], [], []
        todo = []
        for t in all_tasks():
            if not record_path(t).exists():
                missing.append(t)
            else:
                todo.append(t)
        from concurrent.futures import ThreadPoolExecutor

        def one(t):
            try:
                return t, *run_task(t, workroot, write_variants=True)
            except Exception as e:
                return t, [], [f"{type(e).__name__}: {e}"]

        with ThreadPoolExecutor(max_workers=jobs) as ex:
            results = list(ex.map(one, todo))
        for t, rows, problems in results:
            if problems:
                bad.append((t, problems))
            for r in rows:
                out.append({"task": t, "set": meta[t][0], "category": meta[t][1], **{k: v for k, v in r.items() if k != "task"}})
        shutil.rmtree(workroot, ignore_errors=True)
        with open(OUT / "rules.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(out)
        print(f"wrote rules.csv: {len(out)} rules of {len({r['task'] for r in out})} tasks | tasks without a record: {len(missing)} | tasks with problems: {len(bad)}")
        for t, ps in bad:
            for p in ps:
                print(f"   {t}: {p}")
        sys.exit(1 if bad else 0)
    elif cmd == "update":
        # hp_rules_exec.py update task260 [...]: run these tasks again and replace their rows in rules.csv
        workroot = Path(tempfile.mkdtemp(prefix="hp_rules_"))
        meta = meta_of()
        with open(OUT / "rules.csv", encoding="utf-8") as f:
            old = list(csv.DictReader(f))
        bad = 0
        for t in sys.argv[2:]:
            shutil.rmtree(VARIANTS / t, ignore_errors=True)
            rows, problems = run_task(t, workroot, write_variants=True)
            show(t, rows, problems)
            if problems:
                bad += 1
                continue
            new = [{"task": t, "set": meta[t][0], "category": meta[t][1], **{k: str(v) for k, v in r.items() if k != "task"}} for r in rows]
            first = next(i for i, r in enumerate(old) if r["task"] == t)
            old = old[:first] + new + [r for r in old[first:] if r["task"] != t]
        shutil.rmtree(workroot, ignore_errors=True)
        with open(OUT / "rules.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(old[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(old)
        print(f"rules.csv: {len(old)} rules of {len({r['task'] for r in old})} tasks")
        sys.exit(1 if bad else 0)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
