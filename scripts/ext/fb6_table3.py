#!/usr/bin/env python3
"""Size of the tasks (the table "Size of the tasks" of the article), computed from the task files.

The printed table had no machine-readable source. This script counts the measures again from the task
files and writes them as CSV, so that each cell of the table has a file, a row and a column.

Definitions
  words in the description   words of the description as the driver reads it from task.yaml and sends it to the
                             model (the text after `description:`, see read_task in scripts/agents/openrouter_agent.py),
                             split at white space. In 53 v1 tasks and 12 v2 tasks this text starts with a block
                             marker of the file format (`|`, `>` or `>-`), which is not a word of the description and
                             is not counted. With the marker counted the median of the v1 tasks is 78 and not 77, and
                             no other value of the table changes.
  lines of the reference     physical lines of src/solution.py (blank lines and comments included)
  test function              a function at the top level of a test file whose name starts with `test`, or such
                             a method of a class whose name starts with `Test`. A parametrized function counts
                             once. Counted by parsing the file, without running it.
  public, hidden, full       tests_public/, tests_hidden/ and tests/ of the task. The full suite is the union of
                             the public and the hidden suite, and the script checks this for every task.
  assert statements          `assert` statements anywhere in the test files of the full suite. A `pytest.raises`
                             block is not an assert statement.
  per task                   median, lowest and highest value over the tasks of a set. A median that ends in .5
                             is written unrounded.

Reads   tasks/categories.json (the 185 v1 tasks), tasks/categories_v2.json (the 201 v2 tasks),
        tasks/python/<task>/task.yaml, src/solution.py, tests/, tests_public/, tests_hidden/
        tasks/python/test_split_manifest.json, test_split_manifest_v2.json   (cross-check of the test counts)
Writes  reports/r3_fb6/table3_task_size.csv   one row per measure and task set
        reports/r3_fb6/table3_tasks.csv       one row per task

    .venv/bin/python scripts/ext/fb6_table3.py

This script was written after the results of the study were known.
It uses no random numbers and runs no program.
"""
from __future__ import annotations

import argparse
import ast
import csv
import json
import re
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
TASKS = ROOT / "tasks" / "python"
OUT = ROOT / "reports" / "r3_fb6"
SUITES = {"public": "tests_public", "hidden": "tests_hidden", "full": "tests"}
BLOCK_MARKERS = ("|", ">", "|-", ">-", "|+", ">+")


def task_key(t: str) -> tuple[int, str]:
    return (len(t), t)


def test_functions(tree: ast.Module) -> list[str]:
    names = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            names.append(node.name)
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            names += [f"{node.name}.{n.name}" for n in node.body
                      if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")]
    return names


def suite(task: str, folder: str) -> tuple[list[str], int]:
    """Names of the test functions and the number of assert statements in the test files of one suite."""
    names, asserts = [], 0
    files = sorted((TASKS / task / folder).glob("test_*.py"))
    if not files:
        raise SystemExit(f"fb6_table3.py: {task}/{folder} holds no test file. Nothing was written.")
    for f in files:
        tree = ast.parse(f.read_text(encoding="utf-8"))
        names += test_functions(tree)
        asserts += sum(isinstance(n, ast.Assert) for n in ast.walk(tree))
    return names, asserts


def measure(task: str) -> dict:
    m = re.search(r"description:\s*(.+)", (TASKS / task / "task.yaml").read_text(encoding="utf-8"), re.S)     # as read_task of the driver
    if not m:
        raise SystemExit(f"fb6_table3.py: {task}/task.yaml holds no description. Nothing was written.")
    words = m.group(1).strip().split()
    marker = bool(words) and words[0] in BLOCK_MARKERS
    row = {"task": task, "description_words": len(words) - marker, "description_block_marker": int(marker),
           "solution_lines": len((TASKS / task / "src" / "solution.py").read_text(encoding="utf-8").splitlines())}
    names = {}
    for key, folder in SUITES.items():
        names[key], row[f"asserts_{key}"] = suite(task, folder)
        row[f"tests_{key}"] = len(names[key])
    if sorted(names["public"] + names["hidden"]) != sorted(names["full"]):
        raise SystemExit(f"fb6_table3.py: {task}: the full suite is not the union of the public and the hidden suite")
    return row


def med(v: list[int]) -> str:
    m = statistics.median(v)
    return str(int(m)) if m == int(m) else str(m)


def main() -> None:
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    sets = {"v1": sorted(json.loads((ROOT / "tasks" / "categories.json").read_text(encoding="utf-8")), key=task_key),
            "v2": sorted(json.loads((ROOT / "tasks" / "categories_v2.json").read_text(encoding="utf-8")), key=task_key)}
    if (len(sets["v1"]), len(sets["v2"])) != (185, 201):
        raise SystemExit("fb6_table3.py: unexpected number of tasks")
    rows = {ts: [dict(measure(t), task_set=ts) for t in tasks] for ts, tasks in sets.items()}

    # cross-check against the stored split manifests: test functions of the public and the hidden suite per task
    checked = {}
    for ts, name in (("v1", "test_split_manifest.json"), ("v2", "test_split_manifest_v2.json")):
        per = json.loads((TASKS / name).read_text(encoding="utf-8"))
        n = 0
        for r in rows[ts]:
            e = per[r["task"]]
            if (len(e["public_names"]), len(e["hidden_names"])) != (r["tests_public"], r["tests_hidden"]):
                raise SystemExit(f"fb6_table3.py: {r['task']}: test counts differ from {name}")
            n += 1
        checked[ts] = n

    head = ["task", "task_set", "description_words", "description_block_marker", "solution_lines", "tests_public", "tests_hidden", "tests_full",
            "asserts_public", "asserts_hidden", "asserts_full"]
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "table3_tasks.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        for ts in ("v1", "v2"):
            w.writerows([[r[h] for h in head] for r in rows[ts]])

    spec = [("Words in the description", "description_words", "per task"),
            ("Lines of the reference solution", "solution_lines", "per task"),
            ("Public test functions, total", "tests_public", "total"),
            ("Public test functions per task", "tests_public", "per task"),
            ("Hidden test functions, total", "tests_hidden", "total"),
            ("Hidden test functions per task", "tests_hidden", "per task"),
            ("Test functions per task", "tests_full", "per task"),
            ("assert statements in the full suites", "asserts_full", "total")]
    out = []
    for label, col, kind in spec:
        for ts in ("v1", "v2"):
            v = [r[col] for r in rows[ts]]
            out.append([label, ts, len(v), kind, col, sum(v) if kind == "total" else "", med(v) if kind == "per task" else "",
                        min(v) if kind == "per task" else "", max(v) if kind == "per task" else "",
                        f"{sum(v):,}" if kind == "total" else f"{med(v)} ({min(v)} to {max(v)})"])
    with open(OUT / "table3_task_size.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["measure", "task_set", "tasks", "kind", "column_of_table3_tasks", "total", "median", "lowest", "highest", "as_printed"])
        w.writerows(out)
    for r in out:
        print(f"{r[0]:<40} {r[1]}  {r[-1]}")
    print(f"test counts equal to the split manifests: v1 {checked['v1']} of 185 tasks, v2 {checked['v2']} of 201 tasks")


if __name__ == "__main__":
    main()
