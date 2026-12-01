#!/usr/bin/env python3
"""Sensitivity analysis: rerun of two panel models with the lenient extraction rule.

Reads the runs in .agent_runs/sens_extract/ (OPENROUTER_EXTRACT=lenient) and compares them with
the primary runs in .agent_runs/ (first fenced block). The rerun is a new set of calls, so a
difference to the primary runs mixes the extraction rule with the variation between calls.
Only complete repetitions (386 graded tasks) are used. Writes reports/r3/r3_sens_extract.csv and
reports/r3_sens_extract.md.

    .venv/bin/python scripts/ext/r3_sens_extract.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r3_stats as S  # noqa: E402

SENS = S.RUNS / "sens_extract"
MODELS = ["qwen36-35b", "ministral-14b"]


def load(root: Path, tasks: list[str]):
    g = {r["task"]: r for r in csv.DictReader(open(root / "grades.csv", encoding="utf-8"))}
    if len(g) < len(tasks):
        return None
    fin = np.array([S.tf(g[t]["final_hidden_pass"]) for t in tasks])
    ini = np.array([S.tf(g[t]["attempt1_hidden_pass"]) for t in tasks])
    rep = np.array([S.tf(g[t]["repair_attempted"]) for t in tasks])
    a1 = sum(1 for f in (root / "cache" / "attempt1").glob("*.py") if S.short_file(f) == "path")
    fp = sum(1 for f in (root / "cache").glob("*.py") if S.short_file(f) == "path")
    ft = sum(1 for f in (root / "cache").glob("*.py") if S.short_file(f) == "text")
    return {"fin": fin, "ini": ini, "rep": rep, "a1_path": a1, "final_path": fp, "final_text": ft}


def main() -> None:
    from fb6_inputs import LENIENT_MODELS, files, lenient_runs, need, primary_runs
    runs = primary_runs(slugs=LENIENT_MODELS) + lenient_runs()
    need("r3_sens_extract.py", records=files(runs, "grades.csv"),
         programs=[r / "cache" for r in runs] + [r / "cache" / "attempt1" for r in runs])
    tasks, _cat, tset = S.load_tasks()
    v2 = np.array([tset[t] == "v2" for t in tasks])
    out = []
    md = ["# Rerun with the lenient extraction rule (sensitivity analysis)", "",
          "Primary: first fenced block of the reply. Lenient: lines that hold only a file path are dropped and "
          "the first fenced block that parses as Python is taken. The lenient runs are new calls to the same "
          "endpoints. Only complete repetitions are used.", ""]
    rows, crows = [], []
    for m in MODELS:
        data = {}
        for label, base in (("primary", S.RUNS), ("lenient", SENS)):
            for p in S.PROMPTS:
                reps = []
                for k in S.REPS:
                    root = base / f"r3-{m}-{p}-rep{k}"
                    if (root / "grades.csv").exists():
                        d = load(root, tasks)
                        if d is not None:
                            reps.append(d)
                data[(label, p)] = reps
                if not reps:
                    continue
                fin = np.mean([d["fin"] for d in reps], axis=0)
                ini = np.mean([d["ini"] for d in reps], axis=0)
                per_rep = [100 * d["fin"].mean() for d in reps]
                r = [m, label, p, len(reps), f"{100 * ini.mean():.2f}", f"{100 * fin.mean():.2f}",
                     f"{min(per_rep):.2f}", f"{max(per_rep):.2f}", f"{100 * fin[~v2].mean():.2f}",
                     f"{100 * fin[v2].mean():.2f}", sum(d["a1_path"] for d in reps),
                     sum(d["final_path"] for d in reps), sum(d["final_text"] for d in reps),
                     int(sum(d["rep"].sum() for d in reps))]
                rows.append(r)
                out.append(r)
        for label in ("primary", "lenient"):
            a, b = data[(label, "sec")], data[(label, "std")]
            n = min(len(a), len(b))
            if n == 0:
                continue
            x = np.mean([d["fin"] for d in a[:n]], axis=0)
            y = np.mean([d["fin"] for d in b[:n]], axis=0)
            lo, hi = S.boot_ci_diff(x, y, 4100 + MODELS.index(m))
            mx, my = x > 0.5, y > 0.5
            n10, n01, pv = S.mcnemar_exact(my, mx)
            xi = np.mean([d["ini"] for d in a[:n]], axis=0)
            yi = np.mean([d["ini"] for d in b[:n]], axis=0)
            crows.append([m, label, n, f"{100 * (x - y).mean():+.2f}", f"{100 * lo:+.1f} to {100 * hi:+.1f}",
                          n10, n01, S.fmt_p(pv), f"{100 * (xi - yi).mean():+.2f}"])
    head = ["model", "rule", "prompt", "repetitions", "initial %", "final %", "final min", "final max",
            "final v1 %", "final v2 %", "path-only first attempts", "path-only final programs",
            "other short final programs", "repairs attempted"]
    md += [S.table(head, rows), "",
           "Secure minus standard, final program, mean over the complete repetitions, bootstrap over tasks. "
           "McNemar on the per-task majority outcome, unadjusted.", "",
           S.table(["model", "rule", "repetitions", "difference (points)", "95% interval", "standard only",
                    "secure only", "p", "difference, initial"], crows), ""]
    S.OUT.mkdir(parents=True, exist_ok=True)
    with open(S.OUT / "r3_sens_extract.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([h.replace(" ", "_") for h in head])
        w.writerows(out)
    (S.ROOT / "reports" / "r3_sens_extract.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
