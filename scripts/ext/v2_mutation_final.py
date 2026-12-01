#!/usr/bin/env python3
"""Mutation run on the final v2 task set (tag v2-tasks-final), for a complete mutation score.

The construction-time runs (reports/v2/validation.json, reports/v2/mutants/) were made in
batches while tasks were still being revised, and they hold totals for only part of the
released tasks. This script reruns mutmut with the same function and counting rule
(scripts/ext/v2_validate.py, mutation_with_survivors) on all 201 released v2 tasks, on the
hidden suite and on the full suite, and writes to a separate folder so that the adjudicated
survivor diffs of the construction phase are not touched.

Output  reports/v2/mutation_final/<task>.json     one file per task, written when it is done
        reports/v2/mutation_final/mutants/        survivor diffs of this run
        reports/v2/mutation_final/summary.csv     written when all tasks are done

A task whose file exists is skipped, so the command can be stopped and started again.
Run with the project environment first on PATH:
    PATH="$PWD/.venv/bin:$PATH" .venv/bin/python scripts/ext/v2_mutation_final.py --workers 3
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext import v2_validate as V  # noqa: E402
from ext.v2_common import ROOT, TASKS  # noqa: E402

OUT = ROOT / "reports" / "v2" / "mutation_final"
V.REPORTS = OUT          # survivor diffs go to OUT / "mutants"
SUITES = ["tests_hidden", "tests"]


def one(task: str) -> str:
    f = OUT / f"{task}.json"
    if f.exists():
        return f"{task}: present, skipped"
    rec = {"task": task}
    for suite in SUITES:
        r = V.mutation_with_survivors(TASKS / task, suite)
        if "survivor_file" in r:
            r["survivor_file"] = f"reports/v2/mutation_final/mutants/{task}_{suite}.md"
        rec[suite] = r
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
    tmp.replace(f)
    return f"{task}: " + ", ".join(f"{s} {rec[s].get('status')} {rec[s].get('killed')}/{rec[s].get('total')}" for s in SUITES)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    tasks = sorted(json.loads((ROOT / "tasks" / "manifest_v2.json").read_text()))
    todo = [t for t in tasks if a.only in t]
    with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
        for msg in ex.map(one, todo):
            print(msg, flush=True)
    files = [OUT / f"{t}.json" for t in tasks]
    if all(f.exists() for f in files):
        with open(OUT / "summary.csv", "w", newline="", encoding="utf-8") as out:
            w = csv.writer(out, lineterminator="\n")
            w.writerow(["task", "suite", "status", "total", "killed", "survived", "timeout_mutants", "suspicious", "score"])
            for f in files:
                rec = json.loads(f.read_text())
                for s in SUITES:
                    r = rec[s]
                    w.writerow([rec["task"], s, r.get("status"), r.get("total"), r.get("killed"), r.get("survived"),
                                r.get("timeout_mutants"), r.get("suspicious"), r.get("score")])
        print(f"wrote {OUT / 'summary.csv'}")
    else:
        print(f"{sum(f.exists() for f in files)} of {len(files)} tasks done")


if __name__ == "__main__":
    main()
