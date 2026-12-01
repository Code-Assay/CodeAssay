#!/usr/bin/env python3
"""Second computation of main values from the grade files of the runs.

The script reads the file `grades.csv` of each of the 260 primary runs and computes a set of main
values again. It imports no analysis script and no third-party package, and it does not read the cell
table `reports/r3/r3_cells.csv` as an input. It then compares its values with the output files of the
analysis scripts. Agreement shows that two separate computations give the same values from the same
grades. It does not show that the grades are correct.

Values computed
  cells      the four fields of each cell (program present, second call, initial and final hidden
             result), compared with every row of reports/r3/r3_cells.csv
  pass rates initial and final pass rate of each of the 52 configurations on all tasks, and the final
             rate on the published and on the new tasks, with the lowest and highest repetition,
             compared with reports/r3/r3_config_summary.csv
  prompt     difference between the secure and the standard prompt for each model, the counts of
             tasks that pass under one prompt only (majority of five), and the exact two-sided
             test, compared with reports/r3/r3_prompt_effect.csv
  stability  pairs of configuration and task with all five passes, all five failures, or a mixed
             outcome, for the final programs, compared with reports/r3/r3_reliability.csv, and the
             pooled counts for the initial and the final programs, compared with
             reports/r3_fb7/transitions_pooled.csv
  pairs      for each pair of the 19 panel models under the standard prompt: tasks passed by the
             majority of five, tasks passed by one model only, the exact two-sided test and its
             Holm adjustment over the 171 pairs, compared with reports/r3/r3_pairwise.csv

Reads   configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json,
        .agent_runs/r3-<model>-<prompt>-rep<k>/grades.csv, and the output files named above.
Writes  reports/r3_fb8/independent_checks.csv and reports/r3_fb8/INDEPENDENT.md. No timestamp is written.

Run from the repository root (a few seconds):

    .venv/bin/python scripts/ext/fb8_independent.py

The exit code is 1 if a compared value differs.
"""
from __future__ import annotations

import csv
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "r3_fb8"
PROMPTS = ("std", "sec")
REPS = (1, 2, 3, 4, 5)


def rows(rel: str) -> list[dict[str, str]]:
    with (ROOT / rel).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def r2(x: Fraction, n: int = 2) -> Decimal:
    """Round a fraction once, half away from zero."""
    q = Decimal(1).scaleb(-n)
    d = (Decimal(abs(x).numerator) / Decimal(abs(x).denominator)).quantize(q, rounding=ROUND_HALF_UP)
    return -d if x < 0 else d


def binom_two_sided(a: int, b: int) -> float:
    """Exact two-sided test of a against b with chance one half."""
    n = a + b
    if n == 0:
        return 1.0
    k = min(a, b)
    tail = sum(comb(n, i) for i in range(0, k + 1))
    return min(1.0, float(Fraction(2 * tail, 2 ** n)))


def holm(ps: list[float]) -> list[float]:
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def main() -> int:
    models = [m for m in json.loads((ROOT / "configs/r3_panel.json").read_text())["models"] if m["arm"] in ("panel", "bridge")]
    v1 = set(json.loads((ROOT / "tasks/categories.json").read_text()))
    v2 = set(json.loads((ROOT / "tasks/categories_v2.json").read_text()))
    tasks = sorted(v1 | v2)
    sets = {"all": tasks, "v1": sorted(v1), "v2": sorted(v2)}

    # cell[(model, prompt, rep)][task] = (present, second call, initial pass, final pass)
    cell: dict[tuple[str, str, int], dict[str, tuple[int, int, int, int]]] = {}
    for m in models:
        for p in PROMPTS:
            for k in REPS:
                f = f".agent_runs/r3-{m['slug']}-{p}-rep{k}/grades.csv"
                got = {}
                for r in rows(f):
                    got[r["task"]] = tuple(int(r[c] == "True") for c in ("program_present", "repair_attempted", "attempt1_hidden_pass", "final_hidden_pass"))
                # a task without a row has no program and counts as a failure
                cell[(m["slug"], p, k)] = {t: got.get(t, (0, 0, 0, 0)) for t in tasks}

    checks: list[list] = []

    def check(group: str, what: str, compared: int, differing: int, note: str = "") -> None:
        checks.append([group, what, compared, differing, "yes" if differing == 0 else "NO", note])

    # 1 cells
    n = bad = 0
    seen = set()
    for r in rows("reports/r3/r3_cells.csv"):
        key = (r["model"], r["prompt"], int(r["rep"]))
        mine = cell[key][r["task"]]
        theirs = tuple(int(r[c]) for c in ("program_present", "repair_attempted", "initial_hidden_pass", "final_hidden_pass"))
        seen.add((key, r["task"]))
        n += 1
        bad += mine != theirs
    check("cells", "four fields of each cell of r3_cells.csv", n, bad)
    check("cells", "cells of the grade files that r3_cells.csv has", len(cell) * len(tasks), len(cell) * len(tasks) - len(seen))

    # 2 pass rates
    def rate(key, ts, field) -> Fraction:
        return Fraction(100 * sum(cell[key][t][field] for t in ts), len(ts))

    n = bad = 0
    notes = []
    for r in rows("reports/r3/r3_config_summary.csv"):
        ks = [(r["model"], r["prompt"], k) for k in REPS]
        for name, ts in sets.items():
            fin = [rate(k, sets[name], 3) for k in ks]
            ini = [rate(k, sets[name], 2) for k in ks]
            mine = {f"initial_{name}_pct": sum(ini) / 5, f"final_{name}_pct": sum(fin) / 5, f"final_{name}_min": min(fin), f"final_{name}_max": max(fin)}
            for col, v in mine.items():
                n += 1
                if r2(v) != Decimal(r[col]):
                    bad += 1
                    notes.append(f"{r['model']} {r['prompt']} {col}: {r2(v)} against {r[col]}")
    check("pass rates", "initial and final pass rates of the 52 configurations, three task sets, with lowest and highest repetition", n, bad, "; ".join(notes[:5]))

    # majority outcome on the final programs
    def majority(model: str, p: str) -> dict[str, int]:
        return {t: int(sum(cell[(model, p, k)][t][3] for k in REPS) >= 3) for t in tasks}

    # 3 prompt difference
    n = bad = 0
    notes = []
    for r in rows("reports/r3/r3_prompt_effect.csv"):
        mdl = r["model"]
        mean = {p: sum(rate((mdl, p, k), tasks, 3) for k in REPS) / 5 for p in PROMPTS}
        ms, mc = majority(mdl, "std"), majority(mdl, "sec")
        so = sum(1 for t in tasks if ms[t] and not mc[t])
        co = sum(1 for t in tasks if mc[t] and not ms[t])
        mine = [("diff_pp", str(r2(mean["sec"] - mean["std"])), r["diff_pp"]), ("std_only_tasks", str(so), r["std_only_tasks"]),
                ("sec_only_tasks", str(co), r["sec_only_tasks"]), ("p_exact", f"{binom_two_sided(so, co):.6f}", r["p_exact"])]
        for col, a, b in mine:
            n += 1
            if Decimal(a) != Decimal(b):
                bad += 1
                notes.append(f"{mdl} {col}: {a} against {b}")
    check("prompt", "difference of the mean pass rates, tasks passed under one prompt only, exact test, per model", n, bad, "; ".join(notes[:5]))

    # 4 stability
    def state(key_model: str, p: str, t: str, field: int) -> str:
        s = sum(cell[(key_model, p, k)][t][field] for k in REPS)
        return "pass5" if s == 5 else "fail5" if s == 0 else "mixed"

    n = bad = 0
    for r in rows("reports/r3/r3_reliability.csv"):
        st = [state(r["model"], r["prompt"], t, 3) for t in tasks]
        si = [state(r["model"], r["prompt"], t, 2) for t in tasks]
        for col, v in (("pass_all5", st.count("pass5")), ("fail_all5", st.count("fail5")), ("mixed", st.count("mixed")), ("mixed_initial", si.count("mixed"))):
            n += 1
            bad += v != int(r[col])
    check("stability", "pairs with five passes, five failures and a mixed outcome, per configuration", n, bad)
    pooled = {r["task_set"]: r for r in rows("reports/r3_fb7/transitions_pooled.csv") if r["group"] == "all 52 configurations"}
    n = bad = 0
    for name, ts in sets.items():
        mi = mf = both = 0
        for m in models:
            for p in PROMPTS:
                for t in ts:
                    a, b = state(m["slug"], p, t, 2) == "mixed", state(m["slug"], p, t, 3) == "mixed"
                    mi, mf, both = mi + a, mf + b, both + (a and b)
        for col, v in (("pairs", len(models) * 2 * len(ts)), ("mixed_initial", mi), ("mixed_final", mf), ("mixed_to_mixed", both)):
            n += 1
            bad += v != int(pooled[name][col])
    check("stability", "pooled counts of mixed pairs for the initial and the final programs, three task sets", n, bad)

    # 5 pairs of panel models
    maj = {m["slug"]: majority(m["slug"], "std") for m in models if m["arm"] == "panel"}
    theirs = rows("reports/r3/r3_pairwise.csv")
    n = bad = 0
    notes = []
    sep = {}
    for name, ts in sets.items():
        block = [r for r in theirs if r["task_set"] == name]
        ps = []
        for r in block:
            a, b = maj[r["model_a"]], maj[r["model_b"]]
            ao = sum(1 for t in ts if a[t] and not b[t])
            bo = sum(1 for t in ts if b[t] and not a[t])
            p = binom_two_sided(ao, bo)
            ps.append(p)
            for col, v in (("a_pass", sum(a[t] for t in ts)), ("b_pass", sum(b[t] for t in ts)), ("a_only", ao), ("b_only", bo)):
                n += 1
                bad += v != int(r[col])
            n += 1
            if f"{p:.6f}" != r["p_exact"]:
                bad += 1
                notes.append(f"{name} {r['model_a']} {r['model_b']} p_exact: {p:.6f} against {r['p_exact']}")
        for r, q in zip(block, holm(ps)):
            n += 1
            if f"{q:.6f}" != r["p_holm"]:
                bad += 1
                notes.append(f"{name} {r['model_a']} {r['model_b']} p_holm: {q:.6f} against {r['p_holm']}")
        sep[name] = (sum(q < 0.05 for q in holm(ps)), sum(float(r["p_holm"]) < 0.05 for r in block), len(block))
    check("pairs", "majority passes, tasks passed by one model only, exact test and Holm adjustment, 171 pairs, three task sets", n, bad, "; ".join(notes[:5]))
    for name, (mine, th, k) in sep.items():
        check("pairs", f"pairs separated at 0.05 after Holm, task set {name}: {mine} of {k}", 1, int(mine != th))

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "independent_checks.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["group", "what", "values_compared", "values_differing", "equal", "first_differences"])
        w.writerows(checks)
    total, differing = sum(c[2] for c in checks), sum(c[3] for c in checks)
    L = ["# Second computation of main values from the grade files", "",
         "Generated by `scripts/ext/fb8_independent.py`. Do not edit by hand.", "",
         "The script reads the grade files of the 260 primary runs and computes the values below again, without the analysis",
         "scripts and without the cell table. It compares them with the output files of the analysis scripts. Agreement shows",
         "that two separate computations give the same values from the same grades. It does not show that the grades are correct.", "",
         "| Group | What | Values compared | Values differing |", "|---|---|---|---|"]
    L += [f"| {c[0]} | {c[1]} | {c[2]:,} | {c[3]:,} |" for c in checks]
    L += ["", f"Values compared in total: {total:,}. Values differing: {differing:,}.", "",
          "Not covered by this script: intervals from resampling, permutation tests, the variance components, the code measures,",
          "the runs on the other benchmarks, and the analyses of the sensitivity runs.", ""]
    (OUT / "INDEPENDENT.md").write_text("\n".join(L), encoding="utf-8")
    print(f"values compared: {total}; differing: {differing}")
    return 1 if differing else 0


if __name__ == "__main__":
    sys.exit(main())
