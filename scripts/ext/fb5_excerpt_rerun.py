#!/usr/bin/env python3
"""Public tests run again on the initial programs that failed them, for the tasks with a long public test file.

The manuscript reports, for the 62 new tasks whose public test file is longer than the 80 lines that the
first call shows, how many failing initial programs of the panel (standard prompt) fail only tests that the
excerpt cut or did not show. The counts came from a check that stored its result outside this repository.
This script repeats that check and stores the result, so that the audit (scripts/ext/fb5_audit.py) can
name a source. It was written after the results of the study were known.
It follows the earlier check step by step and adds no analysis.

Procedure
  * A program is the stored file of the first call (cache/attempt1) of a cell whose grade file says that the
    initial program failed the public tests and that a program is present.
  * Each distinct program (task and SHA-256 of the file) is run once and counts for all its cells.
  * The program is copied as src/solution.py beside the other source files of the task, the public test
    files are copied to tests/, and pytest runs all tests without stopping at the first failure, with
    PYTHONHASHSEED=0 and a time limit of 90 seconds.
  * Where the command sandbox-exec exists, the run has no network access. No model is called.
  * A test function is "visible" if it ends at or before line 80 of the public test file, "cut" if it starts
    at or before line 80 and ends after it, and "beyond" if it starts after line 80.

Reads   configs/r3_panel.json,
        tasks/categories_v2.json, tasks/python/<task>/src and tests_public, and
        .agent_runs/r3-<slug>-std-rep<k>/grades.csv and cache/attempt1/.
Writes  reports/r3_fb5/excerpt_rerun_programs.csv (one row per distinct program) and
        reports/r3_fb5/excerpt_rerun_counts.csv. The work directory is a temporary directory outside the
        repository and is removed. No timestamp is written.

Run from the repository root (about 40 minutes with 8 workers; programs that reach the time limit take most of it):

    .venv/bin/python scripts/ext/fb5_excerpt_rerun.py [--limit N] [--workers W]
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures as cf
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
OUT = ROOT / "reports" / "r3_fb5"
LINES_SHOWN = 80      # lines of the public test file that the first call shows
TIME_LIMIT = 90       # seconds for one run of the public tests, as in the earlier check
SANDBOX = ["sandbox-exec", "-p", "(version 1)(allow default)(deny network*)"]


def test_positions(task: str) -> tuple[int, dict[str, tuple[int, int]]]:
    """Number of lines of the public test file and the first and last line of each test function."""
    files = sorted((ROOT / "tasks" / "python" / task / "tests_public").glob("test_*.py"))
    if len(files) != 1:
        raise RuntimeError(f"{task}: {len(files)} public test files")
    txt = files[0].read_text(encoding="utf-8")
    pos = {}
    for node in ast.walk(ast.parse(txt)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            pos[node.name] = (min([node.lineno] + [d.lineno for d in node.decorator_list]), node.end_lineno)
    return len(txt.splitlines()), pos


def kind(pos: dict[str, tuple[int, int]], node: str) -> str:
    a, b = pos[re.sub(r"\[.*$", "", node.split("::")[-1])]
    return "visible" if b <= LINES_SHOWN else ("cut" if a <= LINES_SHOWN else "beyond")


def run_one(work: Path, task: str, sha: str, src: Path, sandbox: bool) -> dict:
    dest = work / f"{task}_{sha[:12]}"
    (dest / "src").mkdir(parents=True)
    for f in (ROOT / "tasks" / "python" / task / "src").glob("*.py"):
        shutil.copy(f, dest / "src" / f.name)
    shutil.copy(src, dest / "src" / "solution.py")
    (dest / "tests").mkdir()
    for f in (ROOT / "tasks" / "python" / task / "tests_public").glob("*.py"):
        shutil.copy(f, dest / "tests" / f.name)
    (dest / "conftest.py").write_text("import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n", encoding="utf-8")
    env = {**os.environ, "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}
    res = {"status": "ok", "failed": [], "errors": [], "rc": ""}
    cmd = [sys.executable, "-m", "pytest", "-q", "--disable-warnings", "--tb=no", "-rfE", "-p", "no:cacheprovider", "tests"]
    try:
        p = subprocess.run((SANDBOX if sandbox else []) + cmd, cwd=dest, capture_output=True, text=True,
                           timeout=TIME_LIMIT, env=env)
        res["rc"] = p.returncode
        for line in p.stdout.splitlines():
            m = re.match(r"(FAILED|ERROR) tests/test_solution\.py(?:::(\S+))?", line)
            if m:
                if m.group(2) is None:
                    res["status"] = "collection_error"
                else:
                    (res["failed"] if m.group(1) == "FAILED" else res["errors"]).append(m.group(2))
        if p.returncode not in (0, 1) and res["status"] == "ok":
            res["status"] = f"rc{p.returncode}"
    except subprocess.TimeoutExpired:
        res["status"] = "timeout"
    shutil.rmtree(dest, ignore_errors=True)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--limit", type=int, default=0, help="run only the first N distinct programs (for timing; writes no file)")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from fb6_inputs import files, need, primary_runs
    std = primary_runs("panel", prompts=("std",))
    need("fb5_excerpt_rerun.py", records=files(std, "grades.csv"), programs=[r / "cache" / "attempt1" for r in std])
    t0 = time.time()
    models = json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
    panel = [m for m in models if m["arm"] == "panel"]
    v2 = sorted(json.loads((ROOT / "tasks" / "categories_v2.json").read_text(encoding="utf-8")))
    pos = {}
    for t in v2:
        n, p = test_positions(t)
        if n > LINES_SHOWN:
            pos[t] = p
    long_tasks = sorted(pos)
    jobs: dict[tuple[str, str], list[tuple[str, int]]] = defaultdict(list)
    src_of = {}
    for m in panel:
        mid = m["id"].replace("/", "__")
        for k in range(1, 6):
            root = RUNS / f"r3-{m['slug']}-std-rep{k}"
            with (root / "grades.csv").open(newline="", encoding="utf-8") as fh:
                g = {r["task"]: r for r in csv.DictReader(fh)}
            for t in long_tasks:
                if g[t]["attempt1_public_pass"] == "True" or g[t]["program_present"] != "True":
                    continue
                f = root / "cache" / "attempt1" / f"{t}__{mid}__standard.py"
                h = hashlib.sha256(f.read_bytes()).hexdigest()
                jobs[(t, h)].append((m["slug"], k))
                src_of[(t, h)] = f
    keys = sorted(jobs)
    print(f"tasks with a long public test file: {len(long_tasks)}; failing initial programs: "
          f"{sum(len(v) for v in jobs.values())}; distinct: {len(keys)}", flush=True)
    if args.limit:
        keys = keys[:args.limit]
    sandbox = shutil.which("sandbox-exec") is not None
    work = Path(tempfile.mkdtemp(prefix="fb5_excerpt_rerun_"))
    try:
        with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
            results = list(ex.map(lambda key: run_one(work, key[0], key[1], src_of[key], sandbox), keys))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"{len(keys)} programs run in {time.time() - t0:.0f} s; status {dict(Counter(r['status'] for r in results))}")
    if args.limit:
        return 0

    rows, cells, unknown = [], Counter(), 0
    for key, r in zip(keys, results):
        t, h = key
        w = len(jobs[key])
        names = r["failed"] + r["errors"]
        cls = ""
        if r["status"] != "ok":
            cls = r["status"]
        elif not names:
            cls = "passes in this run"
        else:
            try:
                ks = {kind(pos[t], n) for n in names}
                cls = ("only visible tests" if ks == {"visible"} else
                       ("only tests cut or not shown" if "visible" not in ks else "both kinds"))
            except KeyError:
                cls = "test name not found in the file"
                unknown += w
        cells[cls] += w
        rows.append([t, h[:16], w, r["status"], r["rc"], len(r["failed"]), len(r["errors"]), cls,
                     ";".join(sorted(names))])
    with (OUT / "excerpt_rerun_programs.csv").open("w", newline="", encoding="utf-8") as fh:
        w_ = csv.writer(fh, lineterminator="\n")
        w_.writerow(["task", "sha256_16", "cells", "status", "exit_code", "failed", "errors", "class", "failing_tests"])
        w_.writerows(rows)
    named = cells["only visible tests"] + cells["only tests cut or not shown"] + cells["both kinds"]
    total = sum(cells.values())
    out = [["tasks with a public test file longer than 80 lines", len(long_tasks)],
           ["initial programs that failed the public tests during the runs (cells)", total],
           ["distinct programs", len(keys)],
           ["cells whose single failing tests can be named", named],
           ["of these, cells that fail only tests cut or not shown by the excerpt", cells["only tests cut or not shown"]],
           ["share of these cells (%)", f"{100 * cells['only tests cut or not shown'] / named:.4f}" if named else ""],
           ["cells that fail only tests inside the first 80 lines", cells["only visible tests"]],
           ["cells that fail tests of both kinds", cells["both kinds"]]]
    for k in sorted(cells):
        if k not in ("only visible tests", "only tests cut or not shown", "both kinds"):
            out.append([f"cells with the result: {k}", cells[k]])
    out.append(["network access denied during the runs (1 yes, 0 no)", int(sandbox)])
    with (OUT / "excerpt_rerun_counts.csv").open("w", newline="", encoding="utf-8") as fh:
        w_ = csv.writer(fh, lineterminator="\n")
        w_.writerow(["quantity", "value"])
        w_.writerows(out)
    for r in out:
        print(f"  {r[1]:>8}  {r[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
