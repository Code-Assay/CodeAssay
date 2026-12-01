#!/usr/bin/env python3
"""Similarity audit of the 201 released v2 tasks against HumanEval and MBPP.

Same metric, normalization, corpora and threshold as the published v1 audit
(scripts/leakage_check.py, whose functions are imported): the maximum normalized
character-level difflib.SequenceMatcher ratio of each task against all 1,138 HumanEval
and MBPP items, separately for descriptions and for reference solutions.

One difference from the v1 script: some v2 task.yaml files hold the description as a YAML
block, so the title and description are read with the project's YAML reader and not with
the line parser of the v1 script.

The claim this supports is narrow: no sign that a task was derived from HumanEval or MBPP.
It says nothing about the training data of any model.

Output  reports/v2/leakage_similarity_v2.csv, reports/v2/leakage_summary_v2.md
Run:    .venv/bin/python scripts/ext/v2_leakage.py [--data DIR]
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import leakage_check as LC  # noqa: E402
from ext.v2_common import ROOT, TASKS, read_task_yaml  # noqa: E402

OUT = ROOT / "reports" / "v2"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(LC.DATA), help="folder with HumanEval.jsonl and mbpp.jsonl")
    a = ap.parse_args()
    LC.DATA = Path(a.data)
    LC.fetch(offline=False)
    pool_desc, pool_code = LC.load_reference_corpora()
    tasks = sorted(json.loads((ROOT / "tasks" / "manifest_v2.json").read_text()))
    rows = []
    for t in tasks:
        y = read_task_yaml(TASKS / t)
        desc = f"{y.get('title', '')} {y.get('description', '')}"
        sol = (TASKS / t / "src" / "solution.py").read_text(encoding="utf-8")
        d_max, d_id = LC.best_match(desc, pool_desc)
        s_max, s_id = LC.best_match(sol, pool_code)
        rows.append([t, f"{d_max:.4f}", d_id, f"{s_max:.4f}", s_id])
    with open(OUT / "leakage_similarity_v2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "desc_max", "desc_nearest", "solution_max", "solution_nearest"])
        w.writerows(rows)
    L = ["# Similarity audit of the v2 tasks against HumanEval and MBPP", "",
         f"CodeAssay v2 tasks: {len(rows)}. Reference corpus: {len(pool_desc)} tasks (HumanEval and MBPP).",
         "Metric: maximum normalized character-level SequenceMatcher ratio against any reference task.",
         f"Candidate-overlap threshold: {LC.THRESHOLD:.2f}.", "", "## Input digests (SHA-256)"]
    for name in LC.SOURCES:
        L.append(f"- `{name}`: `{LC.digest(LC.DATA / name)}`")
    for label, col in (("Descriptions (title + description)", 1), ("Reference solutions", 3)):
        vals = [float(r[col]) for r in rows]
        LC.summarize(vals, label, L)
        top = sorted(rows, key=lambda r: -float(r[col]))[:5]
        L.append("- highest: " + ", ".join(f"{r[0]} {r[col]} ({r[col + 1]})" for r in top))
    (OUT / "leakage_summary_v2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
