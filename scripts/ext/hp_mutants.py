#!/usr/bin/env python3
"""Stored surviving mutants of the hidden suites against the added tests of H+.

Specification: reports/r3_hplus/SPEC.md, section 2.5. Run from the worktree root:
    .venv/bin/python scripts/ext/hp_mutants.py
    .venv/bin/python scripts/ext/hp_mutants.py <task> ...   # run only the mutants of these tasks again

Population: the survivors of the hidden suites of the 201 new tasks that are stored with a diff in
reports/v2/mutation_final/mutants/<task>_tests_hidden.md and that change code (class "code" of
scripts/ext/v2_survivors.py). The published tasks have no stored diffs. The mutation tool is not run.

Each mutant is applied to a copy of the reference solution in a temporary directory outside the
repository. The hidden suite and the added tests are then run on it with the command of the task tests
(PYTHONHASHSEED=0, limit of 180 seconds). A mutant counts as detected by a suite when the pytest exit
code is not 0. Output: reports/r3_hplus/mutants.csv and a summary on the terminal.
"""
from __future__ import annotations

import csv
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.fb3_mutation_exec import CONFTEST, DiffError, apply_diff, blocks  # noqa: E402
from ext.v2_survivors import classify  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TASKS = ROOT / "tasks" / "python"
STORED = ROOT / "reports" / "v2" / "mutation_final" / "mutants"
SUITE = ROOT / "suites" / "hplus"
OUT = ROOT / "reports" / "r3_hplus"
ENV = {k: v for k, v in os.environ.items() if not any(s in k.upper() for s in ("KEY", "TOKEN", "SECRET", "PASSWORD"))}
ENV.update(PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")


def run(work: Path, suite: str) -> int:
    try:
        return subprocess.run([sys.executable, "-m", "pytest", "-q", "--disable-warnings", "-p", "no:cacheprovider", suite],
                              cwd=work, capture_output=True, text=True, timeout=180, env=ENV).returncode
    except subprocess.TimeoutExpired:
        return -1


def one(item: tuple[str, str, str]) -> dict:
    task, mid, diff = item
    row = {"task": task, "mutant": mid, "applied": "yes", "hidden_exit": "", "hplus_exit": "", "detected_by_added_tests": ""}
    ref = (TASKS / task / "src" / "solution.py").read_text(encoding="utf-8")
    try:
        mutant, _ = apply_diff(ref, diff)
    except DiffError as e:
        row["applied"] = f"no: {e}"
        return row
    work = Path(tempfile.mkdtemp(prefix="hp_mut_"))
    try:
        (work / "src").mkdir()
        for f in (TASKS / task / "src").glob("*.py"):
            shutil.copy(f, work / "src" / f.name)
        (work / "src" / "solution.py").write_text(mutant, encoding="utf-8")
        shutil.copytree(TASKS / task / "tests_hidden", work / "tests_hidden", ignore=shutil.ignore_patterns("__pycache__"))
        (work / "conftest.py").write_text(CONFTEST, encoding="utf-8")
        row["hidden_exit"] = run(work, "tests_hidden")
        added = SUITE / task / "test_hplus.py"
        if added.exists():
            (work / "tests_hplus").mkdir()
            shutil.copy(added, work / "tests_hplus" / "test_hplus.py")
            row["hplus_exit"] = run(work, "tests_hplus")
            row["detected_by_added_tests"] = "yes" if row["hplus_exit"] != 0 else "no"
        else:
            row["detected_by_added_tests"] = "no added tests"
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return row


def main() -> None:
    items = []
    for f in sorted(STORED.glob("*_tests_hidden.md")):
        task = f.name.split("_")[0]
        for mid, diff in blocks(f):
            if classify(diff) == "code":
                items.append((task, mid, diff))
    print(f"code-class survivors of the hidden suites with a stored diff: {len(items)} in {len({i[0] for i in items})} tasks")
    again = set(sys.argv[1:])  # tasks whose added tests changed: only their mutants are run again
    if again:
        with open(OUT / "mutants.csv", encoding="utf-8") as fh:
            old = {(r["task"], r["mutant"]): r for r in csv.DictReader(fh)}
        with ThreadPoolExecutor(max_workers=4) as ex:
            new = {(r["task"], r["mutant"]): r for r in ex.map(one, [i for i in items if i[0] in again])}
        rows = []
        for task, mid, _ in items:
            r = new.get((task, mid)) or old[(task, mid)]
            r["hidden_exit"] = int(r["hidden_exit"]) if str(r["hidden_exit"]).lstrip("-").isdigit() else r["hidden_exit"]
            rows.append(r)
        print(f"run again: {len(new)} mutants of {', '.join(sorted(again))}")
    else:
        with ThreadPoolExecutor(max_workers=4) as ex:
            rows = list(ex.map(one, items))
    with open(OUT / "mutants.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    c = Counter()
    for r in rows:
        if r["applied"] != "yes":
            c["diff could not be applied"] += 1
        elif r["hidden_exit"] != 0:
            c["detected by the hidden suite in this run (import failure, time limit or a test)"] += 1
        else:
            c[f"survives the hidden suite here; added tests: {r['detected_by_added_tests']}"] += 1
    for k, v in sorted(c.items()):
        print(f"  {v:5d}  {k}")


if __name__ == "__main__":
    main()
