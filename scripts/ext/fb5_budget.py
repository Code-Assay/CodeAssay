#!/usr/bin/env python3
"""Standard error of a pass rate for designs with the same number of calls (item 13).

Specification: reports/r3_fb5/SPEC_budget.md. This analysis was specified after the results of the study
were known. It is exploratory.

Data: final program, standard prompt, the 19 panel models, 386 tasks, five repetitions, as in the
variance decomposition of the article (fb3_stats_c21.py). A design is a number of tasks b and a number
of runs k. Its number of calls per model and prompt is b * k, counted as initial calls. The designs lie
inside the observed range, with at most 386 tasks and at most five runs:

    386 tasks x 1 run, 193 x 2, 129 x 3 (387 calls), 77 x 5 (385 calls), and 386 x 5 as run in the study.

Three values are computed for each design.

  formula      100 * sqrt((s2_T + s2_MT) / b + s2_e / (b k)) from the pooled variance components, and the
               same for the difference between two models, 100 * sqrt(2 s2_MT / b + 2 s2_e / (b k)).
               The tasks are read as a sample of tasks like these.
  per model    the same quantity for each model from its own stored outcomes, without the pooled
               components: for every subset of k of the five runs, the variance over the 386 tasks of
               the task mean over these runs, divided by b; the mean over the subsets; the square
               root. This is the standard error that a draw of b tasks with replacement would give.
               The root mean square over the models equals the formula value by algebra for k = 5
               and up to a term of the order 1/386 for k < 5 (the mean square between the runs is
               not equal to the mean square within the cells). This checks the computation. The
               values of the single models and their order are the result.
  subsample    b of the 386 tasks drawn without replacement and k of the five runs drawn without
               replacement, 20,000 draws; standard deviation of the pass rate of each model over the
               draws. It is compared with the formula for a draw from a finite set,
               (1 - b/386) (s2_T + s2_MT) / b + s2_e / (b k) - s2_e / (5 * 386).
               The last term is there because the runs are drawn from five stored runs.

Reads   reports/r3/r3_cells.csv, reports/r3_fb3/stats_c21_components.csv
Writes  only below reports/r3_fb5/: budget_components.csv, budget_designs.csv, budget_models.csv,
        budget_values.csv, NUMBERS_budget.md

No timestamp is written, so a second run on the same data gives the same bytes.

Run from the worktree root (a few seconds):

    .venv/bin/python scripts/ext/fb5_budget.py
"""
from __future__ import annotations

import argparse
import csv
import sys
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from fb3_stats_c21 import components, mean_squares  # noqa: E402
from fb3_stats_common import ROOT, Data, table  # noqa: E402
from fb5_quality import rnd  # noqa: E402

OUT = ROOT / "reports" / "r3_fb5"
FB3 = ROOT / "reports" / "r3_fb3"
SEED = 7429163          # base seed of this script; every use adds a stated offset
NB = 20000              # draws of the subsample
DESIGNS = [(386, 1), (193, 2), (129, 3), (77, 5), (386, 5)]     # (tasks, runs); the last is the design of the study
EQUAL = [(386, 1), (193, 2), (129, 3), (77, 5)]                 # designs with about 386 calls


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main() -> None:
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    D = Data()
    F = D.stack("F", "std").astype(float)             # models x 5 x tasks
    a, n, B = F.shape
    ms = mean_squares(F.transpose(0, 2, 1))
    v = components(ms)
    s2_t, s2_mt, s2_e = v["task"], v["mt"], v["within"]
    if min(v["raw"].values()) < 0:
        raise SystemExit("a variance component is negative")

    # the components must be those of the stored decomposition
    with open(FB3 / "stats_c21_components.csv", encoding="utf-8") as f:
        ref = next(r for r in csv.DictReader(f) if (r["outcome"], r["prompt"], r["task_set"]) == ("final", "std", "all"))
    for name, val in (("sigma2_task", s2_t), ("sigma2_model_by_task", s2_mt), ("sigma2_within", s2_e)):
        if f"{val:.6f}" != ref[name]:
            raise SystemExit(f"{name} differs from reports/r3_fb3/stats_c21_components.csv")
    write_csv("budget_components.csv", ["outcome", "prompt", "models", "tasks", "repetitions", "component", "value"],
              [["final", "std", a, B, n, "sigma2_task", f"{s2_t:.8f}"],
               ["final", "std", a, B, n, "sigma2_model_by_task", f"{s2_mt:.8f}"],
               ["final", "std", a, B, n, "sigma2_within", f"{s2_e:.8f}"]])

    def formula(b: int, k: int) -> dict:
        task, rep = (s2_t + s2_mt) / b, s2_e / (b * k)
        return {"se": 100 * np.sqrt(task + rep), "task": 100 * np.sqrt(task), "rep": 100 * np.sqrt(rep),
                "diff": 100 * np.sqrt(2 * s2_mt / b + 2 * rep),
                "fixed": 100 * np.sqrt(rep),
                "finite": 100 * np.sqrt(max(0.0, (1 - b / B) * (s2_t + s2_mt) / b + rep - s2_e / (n * B)))}

    drows, mrows, RES = [], [], {}
    for d_i, (b, k) in enumerate(DESIGNS):
        fo = formula(b, k)
        subsets = [list(c) for c in combinations(range(n), k)]
        # per model, from its own outcomes: variance over tasks of the task mean over k runs, over b
        var_m = np.mean([F[:, s, :].mean(axis=1).var(axis=1, ddof=1) for s in subsets], axis=0) / b
        per = 100 * np.sqrt(var_m)
        rms = float(np.sqrt(np.mean(per ** 2)))
        if abs(rms - fo["se"]) > (1e-9 if k == n else 0.005):
            raise SystemExit(f"design {b} x {k}: the per-model values do not pool to the formula value")
        # subsample without replacement
        sub = None
        if b < B:
            rng = np.random.default_rng(SEED + 1 + d_i)
            rates = np.empty((NB, a))
            for i in range(NB):
                t = rng.choice(B, size=b, replace=False)
                r = rng.choice(n, size=k, replace=False)
                rates[i] = F[:, r][:, :, t].mean(axis=(1, 2))
            sub = 100 * rates.std(axis=0, ddof=1)
        RES[(b, k)] = {"fo": fo, "per": per, "rms": rms, "sub": sub}
        sub_rms = "" if sub is None else f"{np.sqrt(np.mean(sub ** 2)):.4f}"
        drows.append([b, k, b * k, f"{fo['se']:.4f}", f"{fo['task']:.4f}", f"{fo['rep']:.4f}", f"{fo['diff']:.4f}",
                      f"{fo['fixed']:.4f}", f"{rms:.4f}", f"{per.min():.4f}", f"{np.median(per):.4f}", f"{per.max():.4f}",
                      "" if sub is None else f"{fo['finite']:.4f}", sub_rms,
                      "" if sub is None else f"{sub.min():.4f}", "" if sub is None else f"{sub.max():.4f}",
                      "" if sub is None else SEED + 1 + d_i, "" if sub is None else NB])
        for j, m in enumerate(D.panel):
            mrows.append([m, D.meta[m]["tier"], b, k, b * k, f"{100 * F[j].mean():.4f}", f"{per[j]:.4f}",
                          "" if sub is None else f"{sub[j]:.4f}"])
    # order of the designs with about 386 calls, for each model
    P = np.array([RES[d]["per"] for d in EQUAL])                      # designs x models
    ordered = int(np.all(np.diff(P, axis=0) > 0, axis=0).sum())
    ratio_5 = P[3] / P[0]
    ratio_2 = P[1] / P[0]
    write_csv("budget_designs.csv",
              ["tasks", "runs", "calls", "se_pass_rate_formula", "part_from_tasks", "part_from_repetition",
               "se_difference_formula", "se_pass_rate_tasks_fixed", "per_model_root_mean_square", "per_model_min",
               "per_model_median", "per_model_max", "se_formula_finite_set", "subsample_root_mean_square", "subsample_min",
               "subsample_max", "seed", "draws"], drows)
    write_csv("budget_models.csv", ["model", "tier", "tasks", "runs", "calls", "pass_rate_pct", "se_per_model",
                                    "se_subsample"], mrows)

    V = []

    def add(key: str, quantity: str, value: float, nd: int, source: str) -> None:
        V.append([key, quantity, rnd(value, nd) if nd > 0 else str(int(round(value))), repr(float(value)), source])

    for b, k in DESIGNS:
        r, tag, sel = RES[(b, k)], f"d{b}x{k}", f"budget_designs.csv, tasks={b};runs={k}"
        add(tag + ".calls", f"{b} tasks, {k} runs: calls per model and prompt", b * k, 0, sel + ", calls")
        add(tag + ".se", f"{b} tasks, {k} runs: standard error of a pass rate, formula (points)", r["fo"]["se"], 2,
            sel + ", se_pass_rate_formula")
        add(tag + ".task", f"{b} tasks, {k} runs: part from the tasks (points)", r["fo"]["task"], 2, sel + ", part_from_tasks")
        add(tag + ".rep", f"{b} tasks, {k} runs: part from repetition (points)", r["fo"]["rep"], 2,
            sel + ", part_from_repetition")
        add(tag + ".diff", f"{b} tasks, {k} runs: standard error of a difference between two models, formula (points)",
            r["fo"]["diff"], 2, sel + ", se_difference_formula")
        add(tag + ".per_min", f"{b} tasks, {k} runs: lowest value of a single model (points)", r["per"].min(), 2,
            sel + ", per_model_min")
        add(tag + ".per_max", f"{b} tasks, {k} runs: highest value of a single model (points)", r["per"].max(), 2,
            sel + ", per_model_max")
        if r["sub"] is not None:
            add(tag + ".finite", f"{b} tasks, {k} runs: formula for a draw from the finite set (points)", r["fo"]["finite"], 2,
                sel + ", se_formula_finite_set")
            add(tag + ".sub", f"{b} tasks, {k} runs: subsample without replacement, root mean square (points)",
                float(np.sqrt(np.mean(r["sub"] ** 2))), 2, sel + ", subsample_root_mean_square")
    add("order.models", "models for which the standard error rises from 386 x 1 to 193 x 2 to 129 x 3 to 77 x 5", ordered, 0,
        "budget_models.csv, se_per_model")
    add("ratio.77x5.min", "77 x 5 against 386 x 1, ratio of the standard errors, lowest model", ratio_5.min(), 2,
        "budget_models.csv, se_per_model")
    add("ratio.77x5.max", "77 x 5 against 386 x 1, ratio of the standard errors, highest model", ratio_5.max(), 2,
        "budget_models.csv, se_per_model")
    add("ratio.193x2.min", "193 x 2 against 386 x 1, ratio of the standard errors, lowest model", ratio_2.min(), 2,
        "budget_models.csv, se_per_model")
    add("ratio.193x2.max", "193 x 2 against 386 x 1, ratio of the standard errors, highest model", ratio_2.max(), 2,
        "budget_models.csv, se_per_model")
    write_csv("budget_values.csv", ["key", "quantity", "printed", "unrounded", "source"], V)

    L = ["# Numbers of the comparison of designs with the same number of calls (item 13)", "",
         "Written by `scripts/ext/fb5_budget.py`. Specification: `SPEC_budget.md`. The analysis is exploratory and was",
         "specified after the results of the study were known.", "",
         "Final program, standard prompt, 19 panel models, 386 tasks, five repetitions. Variance components "
         f"(`budget_components.csv`): task {s2_t:.6f}, model by task {s2_mt:.6f}, repetition {s2_e:.6f}. They equal the stored "
         "values of `reports/r3_fb3/stats_c21_components.csv`.", "",
         "## Designs (`budget_designs.csv`)", "",
         "Standard errors in percentage points. A call is an initial call for one task in one run. Second calls and tokens "
         "are not counted, and the work of building and checking a task is not counted.", "",
         table(["tasks", "runs", "calls", "pass rate, formula", "part from tasks", "part from repetition",
                "difference of two models, formula", "tasks fixed (repetition only)", "single models, lowest to highest"],
               [[b, k, b * k, rnd(RES[(b, k)]["fo"]["se"], 2), rnd(RES[(b, k)]["fo"]["task"], 2),
                 rnd(RES[(b, k)]["fo"]["rep"], 2), rnd(RES[(b, k)]["fo"]["diff"], 2), rnd(RES[(b, k)]["fo"]["fixed"], 2),
                 f"{rnd(RES[(b, k)]['per'].min(), 2)} to {rnd(RES[(b, k)]['per'].max(), 2)}"] for b, k in DESIGNS]), "",
         f"For {ordered} of the {a} models the value of the single model rises in the order 386 x 1, 193 x 2, 129 x 3, 77 x 5. "
         f"The ratio of 77 x 5 to 386 x 1 lies between {rnd(ratio_5.min(), 2)} and {rnd(ratio_5.max(), 2)} over the models, "
         f"and that of 193 x 2 to 386 x 1 between {rnd(ratio_2.min(), 2)} and {rnd(ratio_2.max(), 2)}.", "",
         "The root mean square of the single-model values (column `per_model_root_mean_square`) equals the formula value "
         "for five runs and differs from it by less than 0.005 points for fewer runs (checked in the script). This follows "
         "from the method of moments and shows only that the computation is right.", "",
         "## Subsample without replacement", "",
         f"{NB:,} draws of b of the 386 tasks and k of the five runs, both without replacement. The formula for a finite set is "
         "given in the specification.", "",
         table(["tasks", "runs", "formula, finite set", "subsample, root mean square over the models", "subsample, lowest to "
                "highest model", "seed"],
               [[b, k, rnd(RES[(b, k)]["fo"]["finite"], 2), rnd(float(np.sqrt(np.mean(RES[(b, k)]["sub"] ** 2))), 2),
                 f"{rnd(RES[(b, k)]['sub'].min(), 2)} to {rnd(RES[(b, k)]['sub'].max(), 2)}", SEED + 1 + i]
                for i, (b, k) in enumerate(DESIGNS) if RES[(b, k)]["sub"] is not None]), "",
         "## Limits", "",
         "- In the formula the part from repetition depends on the number of calls b * k alone, and the part from the tasks "
         "falls with b. At an equal number of calls the formula therefore gives the smallest standard error for one run on "
         "the most tasks whenever the tasks vary. The direction is a property of the formula. The data give the sizes.",
         "- The comparison holds for tasks read as a sample of tasks like these. For a statement about a fixed set of tasks "
         "repetition is the only one of the two sources (column \"tasks fixed\").",
         "- It counts calls. It does not count the work of building and checking a task, so it is no statement on cost.",
         "- No design has more than 386 tasks or more than five runs. Values outside this range are not computed.",
         "- The components are pooled over the models and over the two task sets, which differ "
         "(`reports/r3_fb3/stats_c21_components.csv`).", "",
         "## All values with their source", "", table(["key", "quantity", "printed", "unrounded", "source"], V), ""]
    (OUT / "NUMBERS_budget.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}/budget_*.csv and NUMBERS_budget.md; models in the expected order: {ordered} of {a}")


if __name__ == "__main__":
    main()
