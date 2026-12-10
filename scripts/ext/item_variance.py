#!/usr/bin/env python3
"""Mean pass rate and mean item variance of the tasks of each set, by size tier.

The item variance of a task within a tier is p(1 - p), where p is the pass rate of the task over the
models of the tier and the five repetitions. For each tier and each task set the script gives the mean of
p over the tasks, in percent, and the mean of p(1 - p) over the tasks. The item variance is tied to the
pass rate by arithmetic and is largest at 50%. This description was added after the results of the study
were known.

Data: final program, standard prompt, the 19 panel models, 386 tasks, five repetitions.

Reads   reports/r3/r3_cells.csv
Writes  reports/r3_itemvar/item_variance.csv

The values are written unrounded. No timestamp is written, so a second run on the same data gives the
same bytes.

Run from the worktree root (a few seconds):

    .venv/bin/python scripts/ext/item_variance.py
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CELLS = ROOT / "reports" / "r3" / "r3_cells.csv"
OUT = ROOT / "reports" / "r3_itemvar"
TIERS = ["large", "medium", "small"]
SETS = ["v1", "v2"]


def main() -> None:
    passed: dict[tuple[str, str], dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    models: dict[str, set[str]] = defaultdict(set)
    with CELLS.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["arm"] != "panel" or r["prompt"] != "std":
                continue
            passed[(r["group"], r["task_set"])][r["task"]].append(int(r["final_hidden_pass"]))
            models[r["group"]].add(r["model"])
    rows = []
    for tier in TIERS:
        for task_set in SETS:
            tasks = passed[(tier, task_set)]
            cells = {len(v) for v in tasks.values()}
            assert cells == {5 * len(models[tier])}, (tier, task_set, cells)
            p = [sum(v) / len(v) for v in tasks.values()]
            rows.append({"tier": tier, "task_set": task_set, "models": len(models[tier]), "tasks": len(p),
                         "cells_per_task": 5 * len(models[tier]),
                         "mean_pass_pct": repr(100 * sum(p) / len(p)),
                         "mean_item_variance": repr(sum(x * (1 - x) for x in p) / len(p))})
    assert sum(r["models"] for r in rows) == 2 * 19 and sum(r["tasks"] for r in rows) == 3 * 386
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "item_variance.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['tier']:7s} {r['task_set']} models {r['models']} tasks {r['tasks']} "
              f"pass {float(r['mean_pass_pct']):.1f} item variance {float(r['mean_item_variance']):.3f}")


if __name__ == "__main__":
    main()
