#!/usr/bin/env python3
"""Repetitions and the rerun of the conference models: values added later.

Specification: reports/r3_fb5/SPEC_prompts_stability.md, sections "Item 11" to "Item 15".
These analyses were specified after the results of the study were known. All of them are exploratory.

Item 11  Share of tasks with a mixed outcome: median over the 52 configurations, pooled share, and the share by
            the difficulty of the task.
Item 12  Ranking from one repetition against rankings that share no run with it (the other four repetitions,
            one other repetition), disjoint splits for two repetitions, and the deviation of the pass rate.
Item 13  The observed spread of the pass rate over the runs against the formula value, the ratio of the two mean
            squares, and a two-sided within-cell permutation test for each of the four comparisons on all tasks.
Item 14  Order and elapsed time of the repetitions from the call records, a trend test per model with the two
            prompts averaged, the pooled slope, and the largest differences between single runs.
Item 15  The rerun of the conference models against the conference run: intervals at two levels and the tests
            for every row.

Reads   reports/r3/r3_cells.csv, r3_bridge_equivalence.csv, reports/r2_repair_audit.csv
        reports/r3_fb3/stats_c19_budget.csv, stats_c19_bridge.csv, stats_c21_components.csv, stats_c21_run_term.csv
        .agent_runs/r3-<slug>-<std|sec>-rep<k>/events.jsonl     (time of every call; only differences of times are used)
        configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json
Writes  reports/r3_fb5/stability_c11_*.csv, stability_c12_*.csv, stability_c13_*.csv, stability_c14_*.csv,
        stability_c15_rows.csv, stability_numbers.csv, and NUMBERS_prompts_stability.md. Nothing else.

No output holds a calendar date. Times are hours since the first call of a model or of the study.
All resampling uses the base seed of fb5_prompts.py plus a stated offset, except where the seed of an earlier
tracked script is reused to reproduce a printed value on the same draws (each is stated at its use). No timestamp
is written, so a second run on the same data gives the same bytes.

Run from the worktree root (about three minutes):

    .venv/bin/python scripts/ext/fb5_stability.py
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from fb3_stats_c21 import components, mean_squares  # noqa: E402
from fb3_stats_common import PROMPTS, R3, RUNS, Data, holm, mcnemar_counts, signflip_exact  # noqa: E402
from fb5_prompts import FB3, NB, SEED, Numbers, boot_means, fmt_p, pctl, rh, write_csv  # noqa: E402

NPERM = 100000          # permutations of every new permutation test
CHUNK = 2000
OFF_C12 = 1100          # + index of the task set (all, v1, v2)
OFF_C13 = 1200          # + index of the comparison (final std, final sec, initial std, initial sec)
OFF_C14 = 1300
OFF_C15 = 1400          # + index of the row (model order of the configuration file, standard before secure)
SETS = ("all", "v1", "v2")
PNAME = {"std": "standard", "sec": "secure"}
Z95 = 1.959963984540054


# ---------------------------------------------------------------- item 11

def comment11(D: Data, N: Numbers) -> None:
    T = D.T
    rows = []
    for s in D.slugs:
        for p in PROMPTS:
            k = D.F[s][p].sum(axis=0)
            allp, allf = int(np.sum(k == 5)), int(np.sum(k == 0))
            mixed = T - allp - allf
            fam = "panel" if s in D.panel else "conference"
            rows.append([s, fam, p, allp, allf, mixed, f"{100 * mixed / T:.4f}", f"{100 * mixed / (mixed + allp):.4f}",
                         f"{100 * D.F[s][p].mean():.4f}"])
    write_csv("stability_c11_configs.csv", ["model", "family", "prompt", "pass_in_all_5", "fail_in_all_5", "mixed",
                                            "mixed_pct_of_tasks", "mixed_pct_of_tasks_passed_at_least_once", "pass_rate_pct"], rows)
    mx = np.array([r[5] for r in rows])
    ap = np.array([r[3] for r in rows])
    pan = np.array([r[1] == "panel" for r in rows])
    cond = 100.0 * mx / (mx + ap)
    srt = np.sort(mx)
    summ = [
        ["configurations", len(rows), ""],
        ["median number of mixed tasks over the configurations", f"{np.median(mx):.1f}", f"the two middle values are {srt[25]} and {srt[26]}"],
        ["median share of mixed tasks over the configurations (%)", f"{100 * np.median(mx) / T:.4f}", ""],
        ["lowest and highest share (%)", f"{100 * mx.min() / T:.4f};{100 * mx.max() / T:.4f}",
         f"{rows[int(mx.argmin())][0]} {rows[int(mx.argmin())][2]};{rows[int(mx.argmax())][0]} {rows[int(mx.argmax())][2]}"],
        ["pooled: mixed pairs of configuration and task", int(mx.sum()), ""],
        ["pooled: all pairs of configuration and task", len(rows) * T, ""],
        ["pooled share (%)", f"{100 * mx.sum() / (len(rows) * T):.4f}", ""],
        ["panel, 38 configurations: median share (%)", f"{100 * np.median(mx[pan]) / T:.4f}", ""],
        ["panel, 38 configurations: pooled count and share (%)", f"{int(mx[pan].sum())};{100 * mx[pan].sum() / (pan.sum() * T):.4f}", ""],
        ["conference models, 14 configurations: median share (%)", f"{100 * np.median(mx[~pan]) / T:.4f}", ""],
        ["conference models, 14 configurations: pooled count and share (%)",
         f"{int(mx[~pan].sum())};{100 * mx[~pan].sum() / ((~pan).sum() * T):.4f}", ""],
        ["share among tasks passed at least once: median over the configurations (%)", f"{np.median(cond):.4f}", ""],
        ["share among tasks passed at least once: lowest and highest (%)", f"{cond.min():.4f};{cond.max():.4f}", ""],
        ["share among tasks passed at least once: pooled (%)", f"{100 * mx.sum() / (mx.sum() + ap.sum()):.4f}", ""],
    ]
    write_csv("stability_c11_summary.csv", ["quantity", "value", "note"], summ)
    # difficulty of a task: passes among the 95 cells of the panel under the standard prompt (19 models, 5 repetitions)
    c = np.sum([D.F[s]["std"].sum(axis=0) for s in D.panel], axis=0).astype(int)
    assert c.max() <= 95
    mixed_ps = np.array([(lambda k: (k > 0) & (k < 5))(D.F[s]["std"].sum(axis=0)) for s in D.panel])
    mixed_all = np.array([(lambda k: (k > 0) & (k < 5))(D.F[s][p].sum(axis=0)) for s in D.slugs for p in PROMPTS])
    brow = []
    keep = {}
    for nb_, lab in ((10, "ten points"), (5, "twenty points")):
        b = np.minimum(nb_ - 1, (nb_ * c) // 95)                # the lower limit belongs to the step, the last step holds 100%
        for j in range(nb_):
            sel = b == j
            n = int(sel.sum())
            v1n = int((sel & D.v1).sum())
            a_, b_ = int(mixed_ps[:, sel].sum()), int(mixed_all[:, sel].sum())
            sh_p = 100.0 * a_ / (19 * n) if n else float("nan")
            sh_a = 100.0 * b_ / (52 * n) if n else float("nan")
            keep[(nb_, j)] = (n, sh_p, sh_a)
            brow.append([lab, f"{100 * j // nb_}", f"{100 * (j + 1) // nb_}", n, v1n, n - v1n, a_, 19 * n, f"{sh_p:.4f}",
                         b_, 52 * n, f"{sh_a:.4f}"])
    on_edge = int(np.sum((c * 10) % 95 == 0) - np.sum(c == 0) - np.sum(c == 95))
    write_csv("stability_c11_bins.csv",
              ["step_width", "from_pct_included", "to_pct_excluded_except_100", "tasks", "v1_tasks", "v2_tasks",
               "mixed_cells_panel_standard", "cells_panel_standard", "mixed_pct_panel_standard", "mixed_cells_52_configurations",
               "cells_52_configurations", "mixed_pct_52_configurations"], brow)
    f_ = "stability_c11_summary.csv"
    N.add(11, "median share of tasks with a mixed outcome over the 52 configurations (%)", rh(100 * np.median(mx) / T, 1),
          100 * np.median(mx) / T, f_, "row median share", "13.5", f"median count {np.median(mx):.1f} tasks")
    N.add(11, "pooled share of mixed outcomes (%), count of count", f"{rh(100 * mx.sum() / (len(rows) * T), 1)} "
          f"({int(mx.sum()):,} of {len(rows) * T:,})", 100 * mx.sum() / (len(rows) * T), f_, "rows pooled", "15.2 (3,047 of 20,072)", "")
    N.add(11, "median share, 38 panel configurations and 14 configurations of the conference models (%)",
          f"{rh(100 * np.median(mx[pan]) / T, 1)} and {rh(100 * np.median(mx[~pan]) / T, 1)}",
          f"{100 * np.median(mx[pan]) / T:.4f};{100 * np.median(mx[~pan]) / T:.4f}", f_, "rows panel and conference models", "19.2 and 11.1", "")
    N.add(11, "pooled share, panel and conference models (%)",
          f"{rh(100 * mx[pan].sum() / (pan.sum() * T), 1)} and {rh(100 * mx[~pan].sum() / ((~pan).sum() * T), 1)}",
          f"{100 * mx[pan].sum() / (pan.sum() * T):.4f};{100 * mx[~pan].sum() / ((~pan).sum() * T):.4f}", f_, "rows pooled count and share",
          "16.9 and 10.6", "")
    N.add(11, "share of mixed outcomes among tasks passed at least once, median over 52 configurations (range), pooled (%)",
          f"{rh(np.median(cond), 1)} ({rh(cond.min(), 1)} to {rh(cond.max(), 1)}), {rh(100 * mx.sum() / (mx.sum() + ap.sum()), 1)}",
          f"{np.median(cond):.4f};{cond.min():.4f};{cond.max():.4f};{100 * mx.sum() / (mx.sum() + ap.sum()):.4f}", f_,
          "rows share among tasks passed at least once", "19.3 (3.5 to 49.5), 21.3", "not in the approved plan; computed for the record")
    for nb_, lab in ((5, "twenty"), (10, "ten")):
        N.add(11, f"share of mixed cells by difficulty of the task in steps of {lab} points, panel, standard prompt (%), lowest step first",
              ", ".join(rh(keep[(nb_, j)][1], 1) for j in range(nb_)), ";".join(f"{keep[(nb_, j)][1]:.4f}" for j in range(nb_)),
              "stability_c11_bins.csv", f"step_width {lab} points, column mixed_pct_panel_standard",
              "14.1, 29.6, 26.4, 15.2, 4.6" if nb_ == 5 else "", "tasks per step: " + ", ".join(str(keep[(nb_, j)][0]) for j in range(nb_)))
        N.add(11, f"the same over all 52 configurations (%), steps of {lab} points",
              ", ".join(rh(keep[(nb_, j)][2], 1) for j in range(nb_)), ";".join(f"{keep[(nb_, j)][2]:.4f}" for j in range(nb_)),
              "stability_c11_bins.csv", f"step_width {lab} points, column mixed_pct_52_configurations", "", "")
    N.add(11, "tasks whose pass rate lies on an inner limit of the ten-point steps", str(on_edge), str(on_edge), "stability_c11_bins.csv",
          "computed from the integer counts", "12", "counted in the upper step")


# ---------------------------------------------------------------- item 12

def tau_b_rows(X: np.ndarray, Y: np.ndarray) -> np.ndarray:
    """Kendall tau_b for each row of two integer arrays of shape (draws, models). Ties are ties, since the values are counts."""
    m = X.shape[1]
    i, j = np.triu_indices(m, 1)
    sx = np.sign(X[:, i] - X[:, j]).astype(np.int8)
    sy = np.sign(Y[:, i] - Y[:, j]).astype(np.int8)
    num = (sx * sy).sum(axis=1, dtype=np.int64)
    den = np.sqrt((sx != 0).sum(axis=1, dtype=np.int64) * (sy != 0).sum(axis=1, dtype=np.int64))
    return num / den


def split_stats(cnt: np.ndarray, A: tuple, B: tuple, b: int) -> list:
    """cnt models x repetitions (integer passes). Compare the sum over the repetitions in A with that over B."""
    sa, sb = cnt[:, list(A)].sum(axis=1), cnt[:, list(B)].sum(axis=1)
    xa, xb = sa * len(B), sb * len(A)                             # integers on a common scale
    tau = float(tau_b_rows(xa[None, :], xb[None, :])[0])
    assert abs(tau - stats.kendalltau(xa, xb).statistic) < 1e-12
    ra, rb = stats.rankdata(-xa, method="average"), stats.rankdata(-xb, method="average")
    dev = 100.0 * np.abs(sa / (len(A) * b) - sb / (len(B) * b))
    return [tau, float(dev.max()), int(np.sum(ra != rb)), float(np.max(np.abs(ra - rb))), int(xa.max() == xa[int(np.argmax(xb))])]


def comment12(D: Data, N: Numbers) -> None:
    a = len(D.panel)
    designs = [
        ("1 of 5 against all five (holds the run)", [((r,), tuple(range(5))) for r in range(5)]),
        ("2 of 5 against all five (holds the runs)", [(c, tuple(range(5))) for c in combinations(range(5), 2)]),
        ("3 of 5 against all five (holds the runs)", [(c, tuple(range(5))) for c in combinations(range(5), 3)]),
        ("4 of 5 against all five (holds the runs)", [(c, tuple(range(5))) for c in combinations(range(5), 4)]),
        ("1 against the other 4", [((r,), tuple(x for x in range(5) if x != r)) for r in range(5)]),
        ("1 against 1", [((i,), (j,)) for i, j in combinations(range(5), 2)]),
        ("2 against 2", [(c, e) for c in combinations(range(5), 2) for e in combinations(range(5), 2) if c < e and not set(c) & set(e)]),
        ("2 against the other 3", [(c, tuple(x for x in range(5) if x not in c)) for c in combinations(range(5), 2)]),
    ]
    stored = {r["k"]: r for r in csv.DictReader(open(FB3 / "stats_c19_budget.csv", encoding="utf-8"))}
    split_rows, summ_rows, draw_rows = [], [], []
    S = {}
    for si, sname in enumerate(SETS):
        mask = D.sets[sname]
        b = int(mask.sum())
        cnt = np.array([D.F[s]["std"][:, mask].sum(axis=1) for s in D.panel]).astype(np.int64)    # model x repetition
        tot = cnt.sum(axis=1)
        for dname, splits in designs:
            res = []
            for A, B in splits:
                r = split_stats(cnt, A, B, b)
                res.append(r)
                split_rows.append([sname, dname, "+".join(str(x + 1) for x in A), "+".join(str(x + 1) for x in B), f"{r[0]:.6f}",
                                   f"{r[1]:.4f}", r[2], f"{r[3]:.1f}", r[4]])
            R = np.array(res, dtype=float)
            S[(sname, dname)] = R
            summ_rows.append([sname, dname, len(res), f"{R[:, 0].mean():.6f}", f"{R[:, 0].min():.6f}", f"{R[:, 0].max():.6f}",
                              f"{R[:, 1].mean():.4f}", f"{R[:, 1].max():.4f}", f"{R[:, 2].mean():.2f}", int(R[:, 2].max()),
                              f"{R[:, 3].max():.1f}", int(R[:, 4].sum())])
        if sname == "all":
            for k in (1, 2, 3, 4):                                 # check against the stored table of the earlier script
                R = S[("all", f"{k} of 5 against all five (holds the run{'s' if k > 1 else ''})")]
                assert f"{R[:, 0].mean():.4f}" == stored[str(k)]["tau_mean"] and f"{R[:, 0].min():.4f}" == stored[str(k)]["tau_min"], k
                assert f"{R[:, 1].mean():.3f}" == stored[str(k)]["deviation_mean"] and f"{R[:, 1].max():.3f}" == stored[str(k)]["deviation_max"], k
        # draws: one repetition per model at random
        seed = SEED + OFF_C12 + si
        rng = np.random.default_rng(seed)
        pick = rng.integers(0, 5, size=(NB, a))
        other = (pick + rng.integers(1, 5, size=(NB, a))) % 5
        one = cnt[np.arange(a)[None, :], pick]
        two = cnt[np.arange(a)[None, :], other]
        comps = (("one repetition per model against the mean of all five (holds the run)", one * 5, np.broadcast_to(tot, one.shape)),
                 ("one repetition per model against the mean of its other four", one * 4, tot[None, :] - one),
                 ("one repetition per model against one other repetition of each model", one, two))
        top = one == one.max(axis=1, keepdims=True)               # a tie counts for every model at the top
        order = np.argsort(-tot, kind="stable")
        for cname, X, Y in comps:
            t = tau_b_rows(X, Y)
            lo, hi = pctl(t, 95.0)
            draw_rows.append([sname, cname, NB, seed, f"{t.mean():.6f}", f"{lo:.6f}", f"{hi:.6f}",
                              D.panel[order[0]], f"{100 * top[:, order[0]].mean():.3f}", D.panel[order[1]],
                              f"{100 * top[:, order[1]].mean():.3f}", f"{100 * (top.sum(axis=1) > 1).mean():.3f}"])
            S[(sname, cname)] = (float(t.mean()), lo, hi)
        S[(sname, "top")] = (D.panel[order[0]], 100 * top[:, order[0]].mean(), D.panel[order[1]], 100 * top[:, order[1]].mean())
        # the draws of the printed text: seed 1000 + index of the task set, 2,000 draws, one call of the generator per draw
        rng = np.random.default_rng(1000 + si)
        taus, tops = [], []
        lo_r, hi_r = np.full(a, 99.0), np.zeros(a)
        for _ in range(2000):
            idx = rng.integers(0, 5, size=a)
            pk = cnt[np.arange(a), idx]
            taus.append(stats.kendalltau(tot / 5.0, pk).statistic)
            r = stats.rankdata(-pk, method="min")
            lo_r, hi_r = np.minimum(lo_r, r), np.maximum(hi_r, r)
            tops.append(int(np.argmax(pk)))
        taus = np.array(taus)
        tc = np.bincount(tops, minlength=a)
        draw_rows.append([sname, "draws of the printed text: one repetition per model against the mean of all five", 2000, 1000 + si,
                          f"{taus.mean():.6f}", f"{np.percentile(taus, 2.5):.6f}", f"{np.percentile(taus, 97.5):.6f}",
                          D.panel[order[0]], f"{100 * tc[order[0]] / 2000:.3f}", D.panel[order[1]], f"{100 * tc[order[1]] / 2000:.3f}", ""])
        S[(sname, "text")] = (float(taus.mean()), float(taus.min()), int((hi_r - lo_r).max()), 100 * tc[order[0]] / 2000, 100 * tc[order[1]] / 2000)
    write_csv("stability_c12_splits.csv", ["task_set", "design", "repetitions_a", "repetitions_b", "tau_b", "largest_deviation_pp",
                                           "models_with_another_rank", "largest_rank_shift", "same_first_model"], split_rows)
    write_csv("stability_c12_summary.csv", ["task_set", "design", "splits", "tau_b_mean", "tau_b_lowest", "tau_b_highest",
                                            "largest_deviation_pp_mean", "largest_deviation_pp_max", "models_with_another_rank_mean",
                                            "models_with_another_rank_max", "largest_rank_shift", "splits_with_same_first_model"], summ_rows)
    write_csv("stability_c12_draws.csv", ["task_set", "comparison", "draws", "seed", "tau_b_mean", "tau_b_p2.5", "tau_b_p97.5",
                                          "model_a", "first_place_pct_a", "model_b", "first_place_pct_b", "draws_with_tie_at_top_pct"], draw_rows)
    # deviation of the pass rate per model, all tasks
    rate = np.array([100.0 * D.F[s]["std"].mean(axis=1) for s in D.panel])                # model x repetition
    full = rate.mean(axis=1, keepdims=True)
    dev = np.abs(rate - full)
    rest = (rate.sum(axis=1, keepdims=True) - rate) / 4.0
    dev_ho = np.abs(rate - rest)
    assert np.allclose(dev_ho, 1.25 * dev)
    mrows = [[s] + [f"{x:.4f}" for x in rate[i]] + [f"{full[i, 0]:.4f}", f"{dev[i].mean():.4f}", f"{dev[i].max():.4f}",
                                                   int(dev[i].argmax()) + 1, f"{dev_ho[i].mean():.4f}", f"{dev_ho[i].max():.4f}",
                                                   int(rate[i].max() * D.T / 100 + 0.5) - int(rate[i].min() * D.T / 100 + 0.5)]
             for i, s in enumerate(D.panel)]
    write_csv("stability_c12_model_deviation.csv",
              ["model", "pass_rate_rep1", "pass_rate_rep2", "pass_rate_rep3", "pass_rate_rep4", "pass_rate_rep5", "mean_of_five",
               "mean_abs_deviation_from_mean_of_five", "largest_abs_deviation_from_mean_of_five", "repetition_of_largest",
               "mean_abs_deviation_from_other_four", "largest_abs_deviation_from_other_four", "range_in_tasks"], mrows)
    per_rep_max = dev.max(axis=0)                                  # per repetition, the largest deviation among the models
    i_max = np.unravel_index(int(dev.argmax()), dev.shape)
    i_mean = int(dev.mean(axis=1).argmax())
    ss, sd = "stability_c12_summary.csv", "stability_c12_draws.csv"
    h, o, tt, t3 = (S[("all", k)] for k in ("1 against the other 4", "1 against 1", "2 against 2", "2 against the other 3"))
    held = [float(x) for x in h[:, 0]]
    d4 = S[("all", "one repetition per model against the mean of its other four")]
    d1 = S[("all", "one repetition per model against one other repetition of each model")]
    d5 = S[("all", "one repetition per model against the mean of all five (holds the run)")]
    N.add(12, f"one random repetition per model against the mean of its other four: mean tau_b, 2.5% and 97.5% points of {NB} draws",
          f"{rh(d4[0], 3)} ({rh(d4[1], 3)} to {rh(d4[2], 3)})", f"{d4[0]:.6f};{d4[1]:.6f};{d4[2]:.6f}", sd,
          "task_set all, comparison other four", "0.975 (0.950 to 1.000)", f"seed {SEED + OFF_C12}")
    N.add(12, "one repetition against the mean of the other four, same repetition for every model: the five values",
          ", ".join(rh(x, 3) for x in held), ";".join(f"{x:.6f}" for x in held), "stability_c12_splits.csv",
          "task_set all, design 1 against the other 4, column tau_b", "0.977, 0.977, 0.965, 0.974, 0.977", "held-out repetition 1 to 5")
    N.add(12, "the same: mean (lowest to highest), models with another rank mean (most), largest rank shift",
          f"{rh(h[:, 0].mean(), 3)} ({rh(h[:, 0].min(), 3)} to {rh(h[:, 0].max(), 3)}); {rh(h[:, 2].mean(), 1)} ({int(h[:, 2].max())}); {int(h[:, 3].max())}",
          f"{h[:, 0].mean():.6f};{h[:, 0].min():.6f};{h[:, 0].max():.6f};{h[:, 2].mean():.2f};{int(h[:, 2].max())};{h[:, 3].max():.1f}", ss,
          "task_set all, design 1 against the other 4", "0.974 (0.965 to 0.977); 4.2 (5); 2", f"same first model in {int(h[:, 4].sum())} of 5")
    N.add(12, f"one random repetition per model against one other repetition of each model: mean tau_b, 2.5% and 97.5% points of {NB} draws",
          f"{rh(d1[0], 3)} ({rh(d1[1], 3)} to {rh(d1[2], 3)})", f"{d1[0]:.6f};{d1[1]:.6f};{d1[2]:.6f}", sd,
          "task_set all, comparison one other repetition", "0.965 (0.930 to 0.997)", f"seed {SEED + OFF_C12}")
    N.add(12, "one repetition against one other, same two repetitions for every model: mean (lowest) of the ten pairs, models with another rank mean (most), largest rank shift",
          f"{rh(o[:, 0].mean(), 3)} ({rh(o[:, 0].min(), 3)}); {rh(o[:, 2].mean(), 1)} ({int(o[:, 2].max())}); {int(o[:, 3].max())}",
          f"{o[:, 0].mean():.6f};{o[:, 0].min():.6f};{o[:, 2].mean():.2f};{int(o[:, 2].max())};{o[:, 3].max():.1f}", ss,
          "task_set all, design 1 against 1", "0.959 (0.950); 5.9 (8); 3", "")
    N.add(12, "two repetitions against two others (15 splits): mean (lowest) tau_b; largest deviation of a pass rate, mean (largest), points",
          f"{rh(tt[:, 0].mean(), 3)} ({rh(tt[:, 0].min(), 3)}); {rh(tt[:, 1].mean(), 2)} ({rh(tt[:, 1].max(), 2)})",
          f"{tt[:, 0].mean():.6f};{tt[:, 0].min():.6f};{tt[:, 1].mean():.4f};{tt[:, 1].max():.4f}", ss, "task_set all, design 2 against 2",
          "0.984 (0.965)", "")
    N.add(12, "two repetitions against the other three (10 splits): mean (lowest) tau_b; largest deviation of a pass rate, mean (largest), points",
          f"{rh(t3[:, 0].mean(), 3)} ({rh(t3[:, 0].min(), 3)}); {rh(t3[:, 1].mean(), 2)} ({rh(t3[:, 1].max(), 2)})",
          f"{t3[:, 0].mean():.6f};{t3[:, 0].min():.6f};{t3[:, 1].mean():.4f};{t3[:, 1].max():.4f}", ss, "task_set all, design 2 against the other 3",
          "0.985 (0.977)", "")
    N.add(12, "one against the other four and one against one: largest deviation of a pass rate, mean (largest), points",
          f"{rh(h[:, 1].mean(), 2)} ({rh(h[:, 1].max(), 2)}); {rh(o[:, 1].mean(), 2)} ({rh(o[:, 1].max(), 2)})",
          f"{h[:, 1].mean():.4f};{h[:, 1].max():.4f};{o[:, 1].mean():.4f};{o[:, 1].max():.4f}", ss,
          "task_set all, designs 1 against the other 4 and 1 against 1", "1.97 (3.11)", "the first pair is 5/4 of 1.58 (2.49)")
    N.add(12, "value 1.58 of the budget table: mean over the five repetitions of the largest deviation among the 19 models from the five-repetition mean (points)",
          rh(per_rep_max.mean(), 2), per_rep_max.mean(), ss, "task_set all, design 1 of 5 against all five, column largest_deviation_pp_mean",
          "1.58", "per repetition: " + ", ".join(rh(x, 2) for x in per_rep_max))
    N.add(12, "largest deviation of one repetition from the five-repetition mean, any model (points)", rh(dev.max(), 1), dev.max(),
          "stability_c12_model_deviation.csv", "column largest_abs_deviation_from_mean_of_five, maximum", "2.5",
          f"{D.panel[i_max[0]]}, repetition {i_max[1] + 1}; from the mean of the other four {rh(dev_ho.max(), 1)}")
    N.add(12, "largest mean absolute deviation of a single model over its five repetitions (points)", rh(dev.mean(axis=1).max(), 2),
          dev.mean(axis=1).max(), "stability_c12_model_deviation.csv", "column mean_abs_deviation_from_mean_of_five, maximum", "0.99",
          D.panel[i_mean])
    N.add(12, f"one random repetition per model against the mean of all five, {NB} draws: mean tau_b, 2.5% and 97.5% points",
          f"{rh(d5[0], 3)} ({rh(d5[1], 3)} to {rh(d5[2], 3)})", f"{d5[0]:.6f};{d5[1]:.6f};{d5[2]:.6f}", sd,
          "task_set all, comparison all five", "", "the reference holds the compared run")
    tx = S[("all", "text")]
    N.add(12, "draws of the printed text (2,000 draws, earlier seed): mean and lowest tau_b, first place of the two top models (%)",
          f"{rh(tx[0], 2)} and {rh(tx[1], 2)}; {rh(tx[3], 0)} and {rh(tx[4], 0)}", f"{tx[0]:.6f};{tx[1]:.6f};{tx[3]:.3f};{tx[4]:.3f}", sd,
          "task_set all, comparison draws of the printed text", "0.98 and 0.94; 87 and 13", "reproduced; the lowest value depends on the seed")
    tp = S[("all", "top")]
    N.add(12, f"first place in {NB} draws of one repetition per model (%), a tie counts for both", f"{rh(tp[1], 0)} and {rh(tp[3], 0)}",
          f"{tp[1]:.3f};{tp[3]:.3f}", sd, "task_set all, columns first_place_pct_a, first_place_pct_b", "87 and 13", f"{tp[0]} and {tp[2]}")
    for sname in ("v1", "v2"):
        h1, o1 = S[(sname, "1 against the other 4")], S[(sname, "1 against 1")]
        r5 = S[(sname, "1 of 5 against all five (holds the run)")]
        d4v = S[(sname, "one repetition per model against the mean of its other four")]
        txv = S[(sname, "text")]
        N.add(12, f"{sname} tasks: one against all five, one against the other four, one against one, mean (lowest) tau_b; random draws against the other four",
              f"{rh(r5[:, 0].mean(), 3)} ({rh(r5[:, 0].min(), 3)}); {rh(h1[:, 0].mean(), 3)} ({rh(h1[:, 0].min(), 3)}); "
              f"{rh(o1[:, 0].mean(), 3)} ({rh(o1[:, 0].min(), 3)}); {rh(d4v[0], 3)} ({rh(d4v[1], 3)} to {rh(d4v[2], 3)})",
              f"{r5[:, 0].mean():.6f};{h1[:, 0].mean():.6f};{h1[:, 0].min():.6f};{o1[:, 0].mean():.6f};{o1[:, 0].min():.6f};{d4v[0]:.6f}",
              ss + " and " + sd, f"task_set {sname}",
              "0.957 (0.932); 0.949 (0.932); 0.929 (0.904)" if sname == "v1" else "0.967 (0.938); 0.955 (0.927)",
              f"draws of the printed text: mean {rh(txv[0], 2)}, lowest {rh(txv[1], 2)}, largest range of ranks {txv[2]}")


# ---------------------------------------------------------------- item 13

def perm_ratio(Y: np.ndarray, seed: int) -> dict:
    """Within-cell permutation of the five outcomes, as `perm_run` of fb3_stats_c21.py, with NPERM permutations."""
    ms = mean_squares(Y)
    a, b, n = Y.shape
    rng = np.random.default_rng(seed)
    k = Y.sum(axis=2)
    null_ss = np.zeros((NPERM, a))
    for m in range(a):
        mixed = (k[m] > 0) & (k[m] < n)
        Ym = Y[m][mixed].astype(np.int8)
        if Ym.shape[0] == 0:
            continue
        for c0 in range(0, NPERM, CHUNK):
            perm = rng.permuted(np.broadcast_to(Ym, (CHUNK,) + Ym.shape).copy(), axis=2)
            run_sum = perm.sum(axis=1, dtype=np.float64)
            null_ss[c0:c0 + CHUNK, m] = np.sum((run_sum - run_sum.mean(axis=1, keepdims=True)) ** 2, axis=1) / b
    null = null_ss.sum(axis=1) / (n - 1) / a / ms["ms_w"]
    obs = ms["ms_r"] / ms["ms_w"]
    pl = float((np.sum(null <= obs + 1e-12) + 1) / (NPERM + 1))
    pu = float((np.sum(null >= obs - 1e-12) + 1) / (NPERM + 1))
    return {"ms": ms, "ratio": obs, "mean": float(null.mean()), "sd": float(null.std(ddof=1)), "p_lower": pl, "p_upper": pu,
            "p_two": min(1.0, 2 * min(pl, pu)), "q": (float(np.percentile(null, 2.5)), float(np.percentile(null, 97.5)))}


def comment13(D: Data, N: Numbers) -> None:
    stored = {(r["outcome"], r["prompt"], r["task_set"]): r for r in csv.DictReader(open(FB3 / "stats_c21_run_term.csv", encoding="utf-8"))}
    comp = {(r["outcome"], r["prompt"], r["task_set"]): r for r in csv.DictReader(open(FB3 / "stats_c21_components.csv", encoding="utf-8"))}
    rows, keep = [], {}
    looks = [("final", "std"), ("final", "sec"), ("initial", "std"), ("initial", "sec")]
    for i, (which, p) in enumerate(looks):
        Y = np.transpose(D.stack("F" if which == "final" else "I", p).astype(float), (0, 2, 1))        # model x task x repetition
        r = perm_ratio(Y, SEED + OFF_C13 + i)
        ms = r["ms"]
        v = components(ms)
        b = ms["b"]
        run = 100.0 * Y.mean(axis=1)                               # model x repetition pass rate
        sd = run.std(axis=1, ddof=1)
        rms = float(np.sqrt(np.mean(sd ** 2)))
        formula = float(100.0 * np.sqrt(v["within"] / b))
        se_task = float(100.0 * np.sqrt((v["task"] + v["mt"]) / b))
        assert abs((rms / formula) ** 2 - r["ratio"]) < 1e-9       # the two comparisons are the same quantity
        st = stored[(which, p, "all")]
        assert abs(r["ratio"] - float(st["ratio"])) < 5e-5 and f"{formula:.3f}" == comp[(which, p, "all")]["se_rep_k1"]
        st_two = min(1.0, 2 * min(float(st["p_lower"]), float(st["p_upper"])))
        tot_formula = float(np.sqrt(se_task ** 2 + formula ** 2))
        tot_obs = float(np.sqrt(se_task ** 2 + rms ** 2))
        dif_formula = float(100.0 * np.sqrt(2 * v["mt"] / b + 2 * v["within"] / b))
        dif_obs = float(100.0 * np.sqrt(2 * v["mt"] / b + 2 * v["within"] * r["ratio"] / b))
        keep[(which, p)] = dict(r=r, rms=rms, formula=formula, sd=sd, st_two=st_two, tot_formula=tot_formula, tot_obs=tot_obs,
                                se_task=se_task, dif_formula=dif_formula, dif_obs=dif_obs)
        rows.append([which, p, b, f"{ms['ms_r']:.6f}", f"{ms['ms_w']:.6f}", f"{r['ratio']:.6f}", f"{np.sqrt(r['ratio']):.6f}",
                     f"{formula:.4f}", f"{rms:.4f}", f"{np.median(sd):.4f}", f"{sd.min():.4f}", f"{sd.max():.4f}", f"{se_task:.4f}",
                     f"{tot_formula:.4f}", f"{tot_obs:.4f}", f"{dif_formula:.4f}", f"{dif_obs:.4f}", f"{r['mean']:.4f}", f"{r['sd']:.4f}",
                     f"{r['q'][0]:.4f}", f"{r['q'][1]:.4f}", f"{r['p_lower']:.6f}", f"{r['p_upper']:.6f}", f"{r['p_two']:.6f}",
                     f"{min(1.0, len(looks) * r['p_two']):.6f}", st["p_lower"], st["p_upper"], f"{st_two:.5f}", SEED + OFF_C13 + i, NPERM])
    write_csv("stability_c13_run_term.csv",
              ["outcome", "prompt", "tasks", "ms_run", "ms_within", "ratio", "sqrt_ratio", "formula_se_one_run_pp", "rms_sd_over_runs_pp",
               "median_sd_over_runs_pp", "lowest_sd_pp", "highest_sd_pp", "se_tasks_pp", "total_se_one_run_formula_pp",
               "total_se_one_run_observed_spread_pp", "se_difference_one_run_formula_pp", "se_difference_one_run_observed_spread_pp",
               "perm_mean", "perm_sd", "perm_p2.5", "perm_p97.5", "p_lower", "p_upper", "p_two_sided", "p_two_sided_bonferroni_4",
               "stored_p_lower_5000", "stored_p_upper_5000", "stored_two_sided_5000", "seed", "permutations"], rows)
    below = sum(float(r["ratio"]) < 1 for r in stored.values())
    k, k2 = keep[("final", "std")], keep[("final", "sec")]
    f_ = "stability_c13_run_term.csv"
    N.add(13, "standard prompt: root mean square of the standard deviation over the five runs, and the formula value (points)",
          f"{rh(k['rms'], 2)} and {rh(k['formula'], 2)}", f"{k['rms']:.6f};{k['formula']:.6f}", f_,
          "row final std, columns rms_sd_over_runs_pp, formula_se_one_run_pp", "0.77 and 0.98",
          f"median {rh(float(np.median(k['sd'])), 2)}, range {rh(float(k['sd'].min()), 2)} to {rh(float(k['sd'].max()), 2)}")
    N.add(13, "squared ratio of the two values, equal to the ratio of the mean square between runs to the mean square within cells",
          rh(k["r"]["ratio"], 2), k["r"]["ratio"], f_, "row final std, column ratio", "0.61",
          f"({rh(k['rms'], 3)} / {rh(k['formula'], 3)})^2; the identity holds to 1e-9 in all four comparisons")
    N.add(13, "secure prompt: the same two values and the ratio", f"{rh(k2['rms'], 2)} and {rh(k2['formula'], 2)}; {rh(k2['r']['ratio'], 2)}",
          f"{k2['rms']:.6f};{k2['formula']:.6f};{k2['r']['ratio']:.6f}", f_, "row final sec", "1.09 and 1.08; 1.02", "")
    N.add(13, f"standard prompt: two-sided permutation p of the ratio ({NPERM} permutations), with the lower and upper tail",
          f"{fmt_p(k['r']['p_two'])} ({fmt_p(k['r']['p_lower'])}, {fmt_p(k['r']['p_upper'])})",
          f"{k['r']['p_two']:.6f};{k['r']['p_lower']:.6f};{k['r']['p_upper']:.6f}", f_, "row final std, columns p_two_sided, p_lower, p_upper",
          "0.016 (0.008, 0.99)", f"three decimals: {rh(k['r']['p_two'], 3)} ({rh(k['r']['p_lower'], 3)}, {rh(k['r']['p_upper'], 3)}); twice the smaller tail; from the stored 5,000 permutations {k['st_two']:.4f}")
    N.add(13, "number of such comparisons on all tasks (final and initial program, two prompts), and the Bonferroni value over them",
          f"{len(looks)}; {fmt_p(min(1.0, len(looks) * k['r']['p_two']))}", f"{len(looks)};{min(1.0, len(looks) * k['r']['p_two']):.6f}", f_,
          "column p_two_sided_bonferroni_4", "4; about 0.07",
          f"three decimals: {rh(min(1.0, len(looks) * k['r']['p_two']), 3)}; " + "ratios and two-sided p: " + "; ".join(f"{w} {p} {rh(keep[(w, p)]['r']['ratio'], 2)} ({fmt_p(keep[(w, p)]['r']['p_two'])})" for w, p in looks))
    N.add(13, "rows of the stored file of the earlier analysis (two outcomes, two prompts, three task sets) and rows with a ratio below one",
          f"{len(stored)}; {below}", f"{len(stored)};{below}", "reports/r3_fb3/stats_c21_run_term.csv", "column ratio", "12; 8", "")
    N.add(13, "total standard error of a pass rate from one run, with the formula value and with the observed spread (points)",
          f"{rh(k['tot_formula'], 2)} and {rh(k['tot_obs'], 2)}", f"{k['tot_formula']:.6f};{k['tot_obs']:.6f}", f_,
          "row final std, columns total_se_one_run_*", "2.31 and 2.23", f"part from the tasks {rh(k['se_task'], 2)}")
    N.add(13, "standard error of a difference of two models from one run, formula value and observed spread (points)",
          f"{rh(k['dif_formula'], 2)} and {rh(k['dif_obs'], 2)}", f"{k['dif_formula']:.6f};{k['dif_obs']:.6f}", f_,
          "row final std, columns se_difference_one_run_*", "2.37 and 2.21", "")
    N.add(13, "middle 95% of the ratio under the permutation, standard prompt", f"{rh(k['r']['q'][0], 2)} to {rh(k['r']['q'][1], 2)}",
          f"{k['r']['q'][0]:.4f};{k['r']['q'][1]:.4f}", f_, "row final std, columns perm_p2.5, perm_p97.5", "",
          f"as a root mean square: {rh(k['formula'] * np.sqrt(k['r']['q'][0]), 2)} to {rh(k['formula'] * np.sqrt(k['r']['q'][1]), 2)} points")


# ---------------------------------------------------------------- item 14

def call_times(D: Data) -> dict:
    """(slug, prompt, repetition) -> sorted array of the times of all calls, in seconds on a common clock."""
    out = {}
    for s in D.slugs:
        for p in PROMPTS:
            for k in range(1, 6):
                ts = []
                with open(RUNS / f"r3-{s}-{p}-rep{k}" / "events.jsonl", encoding="utf-8") as f:
                    for line in f:
                        if '"event": "api_call"' not in line:
                            continue
                        e = json.loads(line)
                        if e.get("event") == "api_call" and e.get("ts"):
                            ts.append(datetime.fromisoformat(e["ts"]).timestamp())
                out[(s, p, k)] = np.sort(np.array(ts))
    return out


def comment14(D: Data, N: Numbers) -> None:
    T = D.T
    H = 3600.0
    ts = call_times(D)
    t0 = min(v[0] for v in ts.values())
    t1 = max(v[-1] for v in ts.values())
    n_calls = sum(len(v) for v in ts.values())
    x = np.arange(5) - 2.0
    fam_of = {s: ("panel" if s in D.panel else "conference") for s in D.slugs}
    day = lambda t: datetime.fromtimestamp(t, tz=timezone.utc).date()      # used for counts only, never written

    # ---- timing
    trow, cfg = [], {}
    for s in D.slugs:
        m0 = min(ts[(s, p, k)][0] for p in PROMPTS for k in range(1, 6))
        for p in PROMPTS:
            st = np.array([ts[(s, p, k)][0] for k in range(1, 6)])
            en = np.array([ts[(s, p, k)][-1] for k in range(1, 6)])
            mid = np.array([np.median(ts[(s, p, k)]) for k in range(1, 6)])
            q05 = np.array([np.percentile(ts[(s, p, k)], 5) for k in range(1, 6)])
            q95 = np.array([np.percentile(ts[(s, p, k)], 95) for k in range(1, 6)])
            pairs = list(combinations(range(5), 2))
            cfg[(s, p)] = dict(
                st=st, en=en, mid=mid, ordered=bool(np.all(np.diff(mid) > 0) and np.all(np.diff(st) > 0)),
                strict=bool(np.all(st[1:] > en[:-1])),
                ov_full=sum(1 for i, j in pairs if st[j] < en[i] and st[i] < en[j]),
                ov_core=sum(1 for i, j in pairs if q05[j] < q95[i] and q05[i] < q95[j]),
                gap_mid=np.array([abs(mid[j] - mid[i]) / H for i, j in pairs]),
                same_day=sum(1 for i, j in pairs if day(mid[i]) == day(mid[j])),
                days=len({day(t) for k in range(1, 6) for t in ts[(s, p, k)][::20]} | {day(st[0]), day(en[-1])}))
            for k in range(5):
                trow.append([s, fam_of[s], p, k + 1, len(ts[(s, p, k + 1)]), f"{(st[k] - m0) / H:.3f}", f"{(mid[k] - m0) / H:.3f}",
                             f"{(en[k] - m0) / H:.3f}", f"{(q95[k] - q05[k]) / H:.3f}", f"{(st[k] - t0) / H:.3f}"])
    write_csv("stability_c14_timing.csv",
              ["model", "family", "prompt", "repetition", "calls", "first_call_hours_since_first_call_of_model",
               "median_call_hours_since_first_call_of_model", "last_call_hours_since_first_call_of_model",
               "hours_between_5th_and_95th_percentile_of_calls", "first_call_hours_since_first_call_of_study"], trow)

    # ---- permutation of the five outcomes within each combination of model, prompt and task
    rng = np.random.default_rng(SEED + OFF_C14)
    obs_tot, null_cfg, null_model, null_time, mt = {}, {}, {}, {}, {}
    for s in D.slugs:
        mid_m = np.array([np.median(np.concatenate([ts[(s, p, k)] for p in PROMPTS])) for k in range(1, 6)])
        st_m = np.array([min(ts[(s, p, k)][0] for p in PROMPTS) for k in range(1, 6)])
        en_m = np.array([max(ts[(s, p, k)][-1] for p in PROMPTS) for k in range(1, 6)])
        tx = (mid_m - mid_m.mean()) / H
        mt[s] = dict(mid=mid_m, st=st_m, en=en_m, tx=tx)
        part = []
        for p in PROMPTS:
            F = D.F[s][p]
            k = F.sum(axis=0)
            Fm = F[:, (k > 0) & (k < 5)].T.astype(np.int8)          # mixed cells x repetition
            obs_tot[(s, p)] = F.sum(axis=1).astype(float)
            nt = np.zeros((NPERM, 5))
            for c0 in range(0, NPERM, CHUNK):
                perm = rng.permuted(np.broadcast_to(Fm, (CHUNK,) + Fm.shape).copy(), axis=2)
                nt[c0:c0 + CHUNK] = perm.sum(axis=1, dtype=np.float64)
            null_cfg[(s, p)] = 100.0 * (nt @ x) / 10.0 / T            # points per repetition; constant cells add nothing
            part.append(nt)
        both = (part[0] + part[1]) / 2.0
        null_model[s] = 100.0 * (both @ x) / 10.0 / T
        null_time[s] = 100.0 * (both @ tx) / np.sum(tx * tx) / T * 24.0

    def pval(null: np.ndarray, obs: float) -> float:
        return float((np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (NPERM + 1))

    crow, cres = [], []
    for s in D.slugs:
        for p in PROMPTS:
            tot = obs_tot[(s, p)]
            sl = float(100.0 * np.sum(x * tot) / 10.0 / T)
            c = cfg[(s, p)]
            lo_k, hi_k = int(tot.argmin()), int(tot.argmax())
            low_gap = float(100.0 * (tot[lo_k] - (tot.sum() - tot[lo_k]) / 4.0) / T)
            cres.append(dict(s=s, p=p, tot=tot, slope=sl, pv=pval(null_cfg[(s, p)], sl), rng=float(100.0 * (tot.max() - tot.min()) / T),
                             lo_k=lo_k + 1, hi_k=hi_k + 1, low_gap=low_gap, d15=float(100.0 * (tot[4] - tot[0]) / T),
                             span=float((c["mid"][4] - c["mid"][0]) / H)))
    hc = holm([r["pv"] for r in cres])
    for r, q in zip(cres, hc):
        r["holm"] = float(q)
        c = cfg[(r["s"], r["p"])]
        crow.append([r["s"], fam_of[r["s"]], r["p"]] + [int(v) for v in r["tot"]]
                    + [f"{r['slope']:.4f}", f"{r['pv']:.6f}", f"{r['holm']:.6f}", f"{r['d15']:.4f}", f"{r['rng']:.4f}",
                       int(r["tot"].max() - r["tot"].min()), r["lo_k"], r["hi_k"], f"{r['low_gap']:.4f}", int(c["ordered"]),
                       int(c["strict"]), c["ov_core"], c["ov_full"], f"{r['span']:.3f}",
                       f"{(c['en'][4] - c['st'][0]) / H:.3f}", f"{np.min(np.diff(c['st'])) / H:.3f}", f"{np.max(np.diff(c['st'])) / H:.3f}",
                       int(np.sum(c["gap_mid"] < 24.0)), c["same_day"], c["days"]])
    write_csv("stability_c14_configurations.csv",
              ["model", "family", "prompt", "tasks_passed_rep1", "tasks_passed_rep2", "tasks_passed_rep3", "tasks_passed_rep4",
               "tasks_passed_rep5", "slope_pp_per_repetition", "p_unadjusted", "p_holm_52", "rep5_minus_rep1_pp",
               "largest_difference_between_two_repetitions_pp", "largest_difference_in_tasks", "repetition_with_lowest_value",
               "repetition_with_highest_value", "lowest_repetition_minus_mean_of_other_four_pp", "repetitions_in_index_order",
               "each_repetition_started_after_the_last_call_of_the_one_before", "overlapping_pairs_middle_90pct_of_calls",
               "overlapping_pairs_all_calls", "hours_median_call_rep1_to_median_call_rep5", "hours_first_call_rep1_to_last_call_rep5",
               "shortest_hours_between_starts_of_consecutive_repetitions", "longest_hours_between_starts_of_consecutive_repetitions",
               "pairs_of_repetitions_less_than_24_hours_apart_of_10", "pairs_of_repetitions_on_the_same_utc_date_of_10",
               "utc_dates_touched"], crow)

    mrow, mres = [], []
    for s in D.slugs:
        pk = 100.0 * (obs_tot[(s, "std")] + obs_tot[(s, "sec")]) / 2.0 / T
        sl = float(np.sum(x * pk) / 10.0)
        tx = mt[s]["tx"]
        slt = float(np.sum(tx * pk) / np.sum(tx * tx) * 24.0)
        nm = null_model[s]
        mres.append(dict(s=s, pk=pk, slope=sl, pv=pval(nm, sl), sd=float(nm.std(ddof=1)), slope_t=slt, pv_t=pval(null_time[s], slt),
                         span=float((mt[s]["mid"][4] - mt[s]["mid"][0]) / H), span_fl=float((mt[s]["en"][4] - mt[s]["st"][0]) / H),
                         crit=float(np.quantile(np.abs(nm), 1 - 0.05 / len(D.slugs))),
                         ordered=bool(np.all(np.diff(mt[s]["mid"]) > 0)) and all(cfg[(s, p)]["ordered"] for p in PROMPTS),
                         start=float((mt[s]["st"][0] - t0) / H),
                         pair_gap=float(np.median([abs(cfg[(s, 'std')]['mid'][k] - cfg[(s, 'sec')]['mid'][k]) / H for k in range(5)]))))
    hm = holm([r["pv"] for r in mres])
    ht = holm([r["pv_t"] for r in mres])
    for r, q, qt in zip(mres, hm, ht):
        r["holm"], r["holm_t"] = float(q), float(qt)
        mrow.append([r["s"], fam_of[r["s"]], int(r["ordered"])] + [f"{v:.4f}" for v in r["pk"]]
                    + [f"{r['slope']:.4f}", f"{r['sd']:.4f}", f"{r['pv']:.6f}", f"{r['holm']:.6f}", f"{r['crit']:.4f}",
                       f"{r['slope_t']:.4f}", f"{r['pv_t']:.6f}", f"{r['holm_t']:.6f}", f"{r['span']:.3f}", f"{r['span_fl']:.3f}",
                       f"{r['start']:.3f}", f"{r['pair_gap']:.3f}"])
    write_csv("stability_c14_models.csv",
              ["model", "family", "repetitions_in_index_order", "pass_rate_rep1", "pass_rate_rep2", "pass_rate_rep3", "pass_rate_rep4",
               "pass_rate_rep5", "slope_pp_per_repetition", "permutation_sd", "p_unadjusted", "p_holm_26",
               "smallest_absolute_slope_with_holm_p_below_0.05_at_rank_1", "slope_pp_per_24_hours", "p_time_unadjusted", "p_time_holm_26",
               "hours_median_call_rep1_to_median_call_rep5", "hours_first_call_rep1_to_last_call_rep5",
               "first_call_hours_since_first_call_of_study", "median_hours_between_the_two_prompts_of_a_repetition"], mrow)

    # ---- pooled slope and summaries
    def pooled(models: list[str], prompts=PROMPTS) -> tuple[float, float, float, float]:
        o = float(np.mean([100.0 * np.sum(x * obs_tot[(s, p)]) / 10.0 / T for s in models for p in prompts]))
        nl = np.mean([null_cfg[(s, p)] for s in models for p in prompts], axis=0)
        return o, float(nl.std(ddof=1)), pval(nl, o), len(models) * len(prompts)

    msl = np.array([r["slope"] for r in mres])
    csl = np.array([r["slope"] for r in cres])
    crg = np.array([r["rng"] for r in cres])
    cd15 = np.array([r["d15"] for r in cres])
    span_c = np.array([r["span"] for r in cres])
    span_m = np.array([r["span"] for r in mres])
    pool = pooled(D.slugs)
    by_rep = np.mean([100.0 * obs_tot[(s, p)] / T for s in D.slugs for p in PROMPTS], axis=0)
    top = sorted(cres, key=lambda r: -r["rng"])[:5]
    i_min, i_max = int(csl.argmin()), int(csl.argmax())
    j_min, j_max = int(msl.argmin()), int(msl.argmax())
    k_min, k_max = int(cd15.argmin()), int(cd15.argmax())
    q = "qwen36-35b"
    d_all = 100.0 * (obs_tot[(q, "sec")].sum() - obs_tot[(q, "std")].sum()) / (5 * T)
    keep4 = np.array([0, 1, 2, 4])
    d_wo4 = 100.0 * (obs_tot[(q, "sec")][keep4].sum() - obs_tot[(q, "std")][keep4].sum()) / (4 * T)
    d_sec_wo4 = 100.0 * (obs_tot[(q, "sec")][keep4].sum() / (4 * T) - obs_tot[(q, "std")].sum() / (5 * T))
    gaps_start = np.concatenate([np.diff(cfg[(s, p)]["st"]) / H for s in D.slugs for p in PROMPTS])
    gaps_mid = np.concatenate([np.diff(cfg[(s, p)]["mid"]) / H for s in D.slugs for p in PROMPTS])
    conf = [(s, p) for s in D.bridge for p in PROMPTS]
    cg_pairs = np.concatenate([cfg[c]["gap_mid"] for c in conf])
    cg_cons = np.concatenate([np.diff(cfg[c]["mid"]) / H for c in conf])
    all_pairs = np.concatenate([cfg[c]["gap_mid"] for c in cfg])
    conf_end = max(ts[(s, p, k)][-1] for s in D.bridge for p in PROMPTS for k in range(1, 6))
    starts = np.array([r["start"] for r in mres])
    core = np.array([float(r[8]) for r in trow])
    summ = [
        ["runs read", len(ts), ""], ["calls with a time", n_calls, ""],
        ["hours from the first to the last call of the 260 runs", f"{(t1 - t0) / H:.2f}", ""],
        ["hours from the first call of the study to the last call of a conference model", f"{(conf_end - t0) / H:.2f}", ""],
        ["first call of a model, hours after the first call of the study: lowest; median; highest",
         f"{starts.min():.2f};{np.median(starts):.2f};{starts.max():.2f}", ""],
        ["configurations whose repetitions ran in the order of their index (first call and median call)",
         sum(c["ordered"] for c in cfg.values()), "of 52"],
        ["configurations in which each repetition started after the last call of the one before",
         sum(c["strict"] for c in cfg.values()), "of 52"],
        ["pairs of repetitions of one configuration that overlap, middle 90% of the calls", sum(c["ov_core"] for c in cfg.values()), "of 520"],
        ["pairs of repetitions of one configuration that overlap, all calls", sum(c["ov_full"] for c in cfg.values()), "of 520"],
        ["models whose repetitions ran in the order of their index under both prompts", sum(r["ordered"] for r in mres), "of 26"],
        ["hours between the middle 90% of the calls of one run: median; lowest; highest",
         f"{np.median(core):.2f};{core.min():.2f};{core.max():.2f}", "260 runs"],
        ["hours from the median call of repetition 1 to that of repetition 5, per model (prompts pooled): lowest; median; highest",
         f"{span_m.min():.2f};{np.median(span_m):.2f};{span_m.max():.2f}", "26 models"],
        ["the same per configuration: lowest; median; highest", f"{span_c.min():.2f};{np.median(span_c):.2f};{span_c.max():.2f}", "52 configurations"],
        ["hours from the first call of repetition 1 to the last call of repetition 5, per model: lowest; median; highest",
         ";".join(f"{v:.2f}" for v in (min(r["span_fl"] for r in mres), float(np.median([r["span_fl"] for r in mres])), max(r["span_fl"] for r in mres))), ""],
        ["hours between the first calls of consecutive repetitions of a configuration: lowest; median; highest",
         f"{gaps_start.min():.2f};{np.median(gaps_start):.2f};{gaps_start.max():.2f}", "208 gaps"],
        ["hours between the median calls of consecutive repetitions of a configuration: lowest; median; highest",
         f"{gaps_mid.min():.2f};{np.median(gaps_mid):.2f};{gaps_mid.max():.2f}", "208 gaps"],
        ["consecutive repetitions less than 24 hours apart (median calls)", int(np.sum(gaps_mid < 24.0)), "of 208"],
        ["median hours between the two prompts of the same repetition of a model: median; highest over the models",
         f"{np.median([r['pair_gap'] for r in mres]):.2f};{max(r['pair_gap'] for r in mres):.2f}", ""],
        ["pairs of repetitions of one configuration, hours apart (median calls): lowest; median; highest",
         f"{all_pairs.min():.2f};{np.median(all_pairs):.2f};{all_pairs.max():.2f}", "520 pairs"],
        ["pairs of repetitions of one configuration less than 24 hours apart", int(np.sum(all_pairs < 24.0)), "of 520"],
        ["pairs of repetitions of one configuration with the median call on the same date (UTC)", sum(c["same_day"] for c in cfg.values()), "of 520"],
        ["conference models: consecutive repetitions, hours apart (median calls): lowest; median; highest",
         f"{cg_cons.min():.2f};{np.median(cg_cons):.2f};{cg_cons.max():.2f}", "56 gaps"],
        ["conference models: pairs of repetitions of one configuration, hours apart: lowest; median; highest",
         f"{cg_pairs.min():.2f};{np.median(cg_pairs):.2f};{cg_pairs.max():.2f}", "140 pairs"],
        ["conference models: pairs of repetitions less than 24 hours apart", int(np.sum(cg_pairs < 24.0)), "of 140"],
        ["conference models: pairs of repetitions with the median call on the same date (UTC)", sum(cfg[c]["same_day"] for c in conf), "of 140"],
        ["conference models: hours from the median call of repetition 1 to that of repetition 5, per configuration: lowest; median; highest",
         ";".join(f"{v:.2f}" for v in (min(cfg[c]["mid"][4] - cfg[c]["mid"][0] for c in conf) / H,
                                       float(np.median([cfg[c]["mid"][4] - cfg[c]["mid"][0] for c in conf])) / H,
                                       max(cfg[c]["mid"][4] - cfg[c]["mid"][0] for c in conf) / H)), "14 configurations"],
        ["mean pass rate by repetition, 52 configurations (%)", ";".join(f"{v:.4f}" for v in by_rep), ""],
        ["model slopes (prompts averaged), points per repetition: lowest; median; highest",
         f"{msl.min():.4f};{np.median(msl):.4f};{msl.max():.4f}", f"{mres[j_min]['s']};;{mres[j_max]['s']}"],
        ["model slopes below zero", int(np.sum(msl < 0)), "of 26"],
        ["models with an unadjusted p below 0.05", sum(r["pv"] < 0.05 for r in mres),
         ";".join(f"{r['s']} {r['slope']:+.3f} p={r['pv']:.4f}" for r in mres if r["pv"] < 0.05)],
        ["number expected by chance among 26 tests", f"{0.05 * 26:.2f}", ""],
        ["models with a Holm p below 0.05 (26 tests)", int(np.sum(hm < 0.05)), ""],
        ["smallest Holm p of the 26 tests", f"{hm.min():.6f}", ""],
        ["check with elapsed time as the regressor: models with an unadjusted p below 0.05; with a Holm p below 0.05",
         f"{sum(r['pv_t'] < 0.05 for r in mres)};{int(np.sum(ht < 0.05))}", "slope in points per 24 hours"],
        ["model slopes per 24 hours: lowest; median; highest",
         ";".join(f"{v:.4f}" for v in (min(r["slope_t"] for r in mres), float(np.median([r["slope_t"] for r in mres])), max(r["slope_t"] for r in mres))), ""],
        ["permutation standard deviation of a model slope: median over the models", f"{np.median([r['sd'] for r in mres]):.4f}", ""],
        ["smallest absolute slope of a model that would give a Holm p below 0.05: median over the models (points per repetition)",
         f"{np.median([r['crit'] for r in mres]):.4f}", "times four for the change from the first to the fifth repetition"],
        ["configuration slopes (by prompt), points per repetition: lowest; median; highest",
         f"{csl.min():.4f};{np.median(csl):.4f};{csl.max():.4f}", f"{cres[i_min]['s']} {cres[i_min]['p']};;{cres[i_max]['s']} {cres[i_max]['p']}"],
        ["configuration slopes below zero", int(np.sum(csl < 0)), "of 52"],
        ["configurations with an unadjusted p below 0.05; with a Holm p below 0.05 (52 tests, description)",
         f"{sum(r['pv'] < 0.05 for r in cres)};{int(np.sum(hc < 0.05))}",
         ";".join(f"{r['s']} {r['p']} {r['slope']:+.3f} p={r['pv']:.4f}" for r in cres if r["pv"] < 0.05)],
        ["pooled slope, mean of the 26 model slopes (points per repetition)", f"{pool[0]:.5f}", ""],
        ["pooled slope: permutation standard deviation", f"{pool[1]:.5f}", ""],
        ["pooled slope: 95% interval", f"{pool[0] - Z95 * pool[1]:.5f};{pool[0] + Z95 * pool[1]:.5f}", "estimate plus and minus 1.96 permutation standard deviations"],
        ["pooled slope: two-sided permutation p", f"{pool[2]:.6f}", ""],
        ["pooled change from the first to the fifth repetition (points) with 95% interval",
         f"{4 * pool[0]:.4f};{4 * (pool[0] - Z95 * pool[1]):.4f};{4 * (pool[0] + Z95 * pool[1]):.4f}", "four times the slope"],
    ]
    for lab, models, prompts in (("panel, standard prompt", D.panel, ("std",)), ("panel, secure prompt", D.panel, ("sec",)),
                                 ("conference models, standard prompt", D.bridge, ("std",)), ("conference models, secure prompt", D.bridge, ("sec",)),
                                 ("panel, both prompts", D.panel, PROMPTS), ("conference models, both prompts", D.bridge, PROMPTS)):
        g = pooled(models, prompts)
        summ.append([f"mean slope, {lab}: estimate; 95% interval; p", f"{g[0]:.5f};{g[0] - Z95 * g[1]:.5f};{g[0] + Z95 * g[1]:.5f};{g[2]:.6f}", f"{g[3]} configurations"])
    summ += [
        ["repetition 5 minus repetition 1 (points): lowest; highest", f"{cd15.min():.4f};{cd15.max():.4f}",
         f"{cres[k_min]['s']} {cres[k_min]['p']};{cres[k_max]['s']} {cres[k_max]['p']}"],
        ["largest difference between two repetitions of a configuration (points): median; highest", f"{np.median(crg):.4f};{crg.max():.4f}", ""],
    ]
    for i, r in enumerate(top):
        summ.append([f"largest difference between two repetitions, rank {i + 1}",
                     f"{r['rng']:.4f}", f"{r['s']} {r['p']}: tasks passed {'/'.join(str(int(v)) for v in r['tot'])}; lowest in repetition {r['lo_k']}, "
                     f"highest in repetition {r['hi_k']}; lowest minus mean of the other four {r['low_gap']:.2f} points"])
    summ += [
        ["configurations among the five largest differences whose lowest value is in repetition 4 under the secure prompt",
         sum(1 for r in top if r["lo_k"] == 4 and r["p"] == "sec"), ""],
        ["prompt difference of qwen36-35b, secure minus standard: all repetitions; without repetition 4 under both prompts; "
         "without repetition 4 under the secure prompt only", f"{d_all:.4f};{d_wo4:.4f};{d_sec_wo4:.4f}", "description"],
    ]
    write_csv("stability_c14_summary.csv", ["quantity", "value", "note"], summ)

    fs, fm, fc = "stability_c14_summary.csv", "stability_c14_models.csv", "stability_c14_configurations.csv"
    N.add(14, "configurations whose five repetitions ran in the order of their index; pairs of repetitions that overlap in time",
          f"{sum(c['ordered'] for c in cfg.values())} of 52; {sum(c['ov_full'] for c in cfg.values())} of 520",
          f"{sum(c['ordered'] for c in cfg.values())};{sum(c['ov_full'] for c in cfg.values())}", fs, "rows order and overlap", "52 of 52; 0 of 520",
          f"each repetition started after the last call of the one before in {sum(c['strict'] for c in cfg.values())} of 52")
    N.add(14, "hours from the first to the fifth repetition of a model (median call of each, prompts pooled): lowest to highest (median)",
          f"{rh(span_m.min(), 0)} to {rh(span_m.max(), 0)} ({rh(float(np.median(span_m)), 0)})",
          f"{span_m.min():.2f};{span_m.max():.2f};{np.median(span_m):.2f}", fm, "column hours_median_call_rep1_to_median_call_rep5", "26 to 72 (44)", "26 models")
    N.add(14, "the same per configuration", f"{rh(span_c.min(), 0)} to {rh(span_c.max(), 0)} ({rh(float(np.median(span_c)), 0)})",
          f"{span_c.min():.2f};{span_c.max():.2f};{np.median(span_c):.2f}", fc, "column hours_median_call_rep1_to_median_call_rep5", "26 to 72 (44)", "52 configurations")
    N.add(14, "hours from the first to the last call of the 260 runs; to the last call of a conference model",
          f"{rh((t1 - t0) / H, 1)}; {rh((conf_end - t0) / H, 1)}", f"{(t1 - t0) / H:.2f};{(conf_end - t0) / H:.2f}", fs, "rows 3 and 4", "91.4; 39.2", "")
    N.add(14, "slope of the pass rate of a model over the repetitions, prompts averaged: lowest to highest (points per repetition)",
          f"{rh(msl.min(), 2, True)} to {rh(msl.max(), 2, True)}", f"{msl.min():.4f};{msl.max():.4f}", fm, "column slope_pp_per_repetition", "",
          f"{mres[j_min]['s']} and {mres[j_max]['s']}; median {rh(float(np.median(msl)), 2, True)}; {int(np.sum(msl < 0))} of 26 below zero")
    N.add(14, "trend tests per model: unadjusted p below 0.05; Holm p below 0.05 over 26; smallest Holm p",
          f"{sum(r['pv'] < 0.05 for r in mres)}; {int(np.sum(hm < 0.05))}; {fmt_p(float(hm.min()))}",
          f"{sum(r['pv'] < 0.05 for r in mres)};{int(np.sum(hm < 0.05))};{hm.min():.6f}", fm, "columns p_unadjusted, p_holm_26", "none after Holm",
          "; ".join(f"{r['s']} {rh(r['slope'], 2, True)} (p = {fmt_p(r['pv'])})" for r in mres if r["pv"] < 0.05) + "; 1.3 expected by chance")
    N.add(14, "smallest slope of a model that the corrected test would detect, median over the models (points per repetition; points from the first to the fifth repetition)",
          f"{rh(float(np.median([r['crit'] for r in mres])), 1)}; {rh(4 * float(np.median([r['crit'] for r in mres])), 1)}",
          f"{np.median([r['crit'] for r in mres]):.4f}", fm, "column smallest_absolute_slope_with_holm_p_below_0.05_at_rank_1", "about 1; about 4 (for one configuration)",
          "quantile 1 - 0.05/26 of the absolute slope under the permutation")
    N.add(14, "pooled slope over the 26 models (points per repetition) with 95% interval and two-sided p",
          f"{rh(pool[0], 2, True)} ({rh(pool[0] - Z95 * pool[1], 2, True)} to {rh(pool[0] + Z95 * pool[1], 2, True)}); {fmt_p(pool[2])}",
          f"{pool[0]:.5f};{pool[0] - Z95 * pool[1]:.5f};{pool[0] + Z95 * pool[1]:.5f};{pool[2]:.6f}", fs, "rows pooled slope",
          "-0.08 (-0.16 to +0.01); 0.07", f"three decimals: {rh(pool[0], 3, True)} ({rh(pool[0] - Z95 * pool[1], 3, True)} to {rh(pool[0] + Z95 * pool[1], 3, True)}), p {rh(pool[2], 3)}; {NPERM} permutations, seed {SEED + OFF_C14}")
    N.add(14, "pooled change from the first to the fifth repetition (points) with 95% interval",
          f"{rh(4 * pool[0], 1, True)} ({rh(4 * (pool[0] - Z95 * pool[1]), 1, True)} to {rh(4 * (pool[0] + Z95 * pool[1]), 1, True)})",
          f"{4 * pool[0]:.4f};{4 * (pool[0] - Z95 * pool[1]):.4f};{4 * (pool[0] + Z95 * pool[1]):.4f}", fs, "row pooled change", "-0.3 (-0.6 to 0.0)", "")
    N.add(14, "mean pass rate over the 52 configurations in repetitions one to five (%)", ", ".join(rh(v, 1) for v in by_rep),
          ";".join(f"{v:.4f}" for v in by_rep), fs, "row mean pass rate by repetition", "64.2, 64.1, 64.0, 63.8, 63.9", "both prompts pooled")
    N.add(14, "slopes of the 52 configurations (by prompt): lowest to highest (points per repetition); unadjusted p below 0.05; Holm over 52",
          f"{rh(csl.min(), 1, True)} to {rh(csl.max(), 1, True)}; {sum(r['pv'] < 0.05 for r in cres)}; {int(np.sum(hc < 0.05))}",
          f"{csl.min():.4f};{csl.max():.4f}", fc, "columns slope_pp_per_repetition, p_unadjusted, p_holm_52", "-0.8 to +0.6; 1; 0",
          f"description; {cres[i_min]['s']} {cres[i_min]['p']} and {cres[i_max]['s']} {cres[i_max]['p']}")
    N.add(14, "largest change from the first to the fifth repetition of a configuration (points)", rh(cd15.min(), 1, True), cd15.min(), fc,
          "column rep5_minus_rep1_pp", "-2.9", f"{cres[k_min]['s']} {cres[k_min]['p']}; largest rise {rh(cd15.max(), 1, True)} ({cres[k_max]['s']} {cres[k_max]['p']})")
    N.add(14, "largest difference between two repetitions of a configuration (points): median and highest", f"{rh(float(np.median(crg)), 1)} and {rh(crg.max(), 1)}",
          f"{np.median(crg):.4f};{crg.max():.4f}", fc, "column largest_difference_between_two_repetitions_pp", "1.7 and 5.4", "")
    for i, r in enumerate(top[:3]):
        N.add(14, f"largest single-run difference, rank {i + 1}: model, prompt, tasks passed in repetitions 1 to 5, difference in points",
              f"{r['s']}, {PNAME[r['p']]}, {', '.join(str(int(v)) for v in r['tot'])}; {rh(r['rng'], 1)}",
              f"{r['rng']:.4f}", fc, f"row {r['s']} {r['p']}", "", f"lowest value in repetition {r['lo_k']}, highest in repetition {r['hi_k']}")
    N.add(14, "prompt difference of Qwen3.6 35B without repetition 4 (points), against all repetitions", f"{rh(d_wo4, 1, True)} against {rh(d_all, 1, True)}",
          f"{d_wo4:.4f};{d_all:.4f}", fs, "last row", "-4.7 against -5.5", "description; repetition 4 left out under both prompts")
    N.add(14, "hours between two consecutive repetitions of a configuration (first calls): lowest to highest (median)",
          f"{rh(gaps_start.min(), 0)} to {rh(gaps_start.max(), 0)} ({rh(float(np.median(gaps_start)), 0)})",
          f"{gaps_start.min():.2f};{gaps_start.max():.2f};{np.median(gaps_start):.2f}", fs, "row consecutive repetitions, first calls", "about 3 to 48", "208 gaps")
    N.add(14, "conference models: hours between two repetitions of a configuration, all 140 pairs: lowest to highest (median); pairs less than 24 hours apart",
          f"{rh(cg_pairs.min(), 0)} to {rh(cg_pairs.max(), 0)} ({rh(float(np.median(cg_pairs)), 0)}); {int(np.sum(cg_pairs < 24.0))} of 140",
          f"{cg_pairs.min():.2f};{cg_pairs.max():.2f};{np.median(cg_pairs):.2f};{int(np.sum(cg_pairs < 24.0))}", fs, "rows conference models", "",
          f"pairs with the median call on the same date (UTC): {sum(cfg[c]['same_day'] for c in conf)} of 140")
    N.add(14, "all models: pairs of repetitions of a configuration less than 24 hours apart; on the same date (UTC)",
          f"{int(np.sum(all_pairs < 24.0))} of 520; {sum(c['same_day'] for c in cfg.values())} of 520",
          f"{int(np.sum(all_pairs < 24.0))};{sum(c['same_day'] for c in cfg.values())}", fs, "rows pairs of repetitions", "", "")


# ---------------------------------------------------------------- item 15

def comment15(D: Data, N: Numbers) -> None:
    r2 = D.load_r2()
    v1i = np.where(D.v1)[0]
    stored = {(r["model"], r["prompt"]): r for r in csv.DictReader(open(R3 / "r3_bridge_equivalence.csv", encoding="utf-8"))}
    c19 = {(r["model"], r["prompt"]): r for r in csv.DictReader(open(FB3 / "stats_c19_bridge.csv", encoding="utf-8"))}
    res = []
    for i, s in enumerate(D.bridge):
        for p in PROMPTS:
            B = D.F[s][p][:, v1i]
            a = r2[(s, p)]
            K = B.sum(axis=0).astype(int)
            d5 = K - 5 * a.astype(int)
            d = 100.0 * d5 / 5.0
            row = 2 * i + (p == "sec")
            mo = boot_means(100 * (B.mean(axis=0) - a.astype(float)), 3300 + row, 5000)         # draws of the printed interval
            o90, o95 = pctl(mo, 90.0), pctl(mo, 95.0)
            ok = (f"{o90[0]:.2f}", f"{o90[1]:.2f}") == (stored[(s, p)]["ci90_low"], stored[(s, p)]["ci90_high"])
            mn = boot_means(d, SEED + OFF_C15 + row, NB)
            n90, n95 = pctl(mn, 90.0), pctl(mn, 95.0)
            pb = min(1.0, 2 * min(float(np.mean(mn <= 0)), float(np.mean(mn >= 0))))
            ps = signflip_exact(d5)
            n_conf, n_rer, pm = mcnemar_counts(a, K >= 3)
            se = float(d.std(ddof=1) / np.sqrt(len(d)))
            pt = float(stats.ttest_1samp(d, 0.0).pvalue) if se > 0 else float("nan")
            assert abs(ps - float(c19[(s, p)]["p_signflip_exact"])) < 1e-6 and abs(pm - float(c19[(s, p)]["p_mcnemar"])) < 1e-6
            res.append(dict(s=s, p=p, d=float(d.mean()), conf=int(a.sum()), runs=B.sum(axis=1), o90=o90, o95=o95, ok=ok, n90=n90, n95=n95,
                            pb=pb, ps=ps, pm=pm, n_conf=n_conf, n_rer=n_rer, pt=pt, nz=int(np.sum(d5 != 0)), neg=int(np.sum(d5 < 0)),
                            pos=int(np.sum(d5 > 0)), seed=SEED + OFF_C15 + row, zero_draws=float(np.mean(mo == 0))))
    hs, hm = holm([r["ps"] for r in res]), holm([r["pm"] for r in res])
    rows = []
    for r, a, b in zip(res, hs, hm):
        r["hs"], r["hm"] = float(a), float(b)
        r["zero_bound"] = int(r["o90"][0] == 0 or r["o90"][1] == 0)
        rows.append([r["s"], r["p"], r["conf"], "/".join(str(int(v)) for v in r["runs"]), f"{r['d']:.4f}", f"{r['o90'][0]:.4f}",
                     f"{r['o90'][1]:.4f}", int(r["ok"]), f"{r['o95'][0]:.4f}", f"{r['o95'][1]:.4f}", r["zero_bound"],
                     int(r["o95"][0] == 0 or r["o95"][1] == 0), f"{100 * r['zero_draws']:.2f}", f"{r['n90'][0]:.4f}", f"{r['n90'][1]:.4f}",
                     f"{r['n95'][0]:.4f}", f"{r['n95'][1]:.4f}", int(r["n90"][0] > 0 or r["n90"][1] < 0), int(r["n95"][0] > 0 or r["n95"][1] < 0),
                     r["nz"], r["neg"], r["pos"], f"{r['ps']:.6g}", f"{r['hs']:.6g}", r["n_conf"], r["n_rer"], f"{r['pm']:.6f}",
                     f"{r['hm']:.6f}", f"{r['pt']:.6f}", f"{r['pb']:.6f}", r["seed"], NB])
    write_csv("stability_c15_rows.csv",
              ["model", "prompt", "conference_run_tasks", "rerun_tasks_rep1_to_rep5", "diff_pp", "printed_ci90_low", "printed_ci90_high",
               "printed_ci90_reproduced", "ci95_low_same_draws", "ci95_high_same_draws", "printed_ci90_has_bound_of_zero",
               "ci95_same_draws_has_bound_of_zero", "resampled_means_equal_to_zero_pct", "ci90_low", "ci90_high", "ci95_low", "ci95_high",
               "ci90_excludes_zero", "ci95_excludes_zero", "tasks_with_nonzero_difference", "tasks_lower_in_rerun", "tasks_higher_in_rerun",
               "p_signflip_exact", "p_signflip_exact_holm_14", "majority_conference_only", "majority_rerun_only", "p_mcnemar",
               "p_mcnemar_holm_14", "p_t_test", "p_bootstrap", "seed", "draws"], rows)
    f_ = "stability_c15_rows.csv"
    g = next(r for r in res if r["s"] == "bridge-gemini25" and r["p"] == "sec")
    N.add(15, "Gemini 2.5 Flash, secure prompt: difference and printed 90% interval (points)",
          f"{rh(g['d'], 1, True)} ({rh(g['o90'][0], 1, True)} to {rh(g['o90'][1], 1, True)})", f"{g['d']:.4f};{g['o90'][0]:.4f};{g['o90'][1]:.4f}", f_,
          "row bridge-gemini25 sec, columns diff_pp, printed_ci90_*", "-3.9 (-7.1 to -0.8)", "seed and 5,000 draws of the earlier script, reproduced")
    N.add(15, "the same row: 95% interval on the same draws; 90% and 95% interval with the draws of this script",
          f"{rh(g['o95'][0], 1, True)} to {rh(g['o95'][1], 1, True)}; {rh(g['n90'][0], 1, True)} to {rh(g['n90'][1], 1, True)}; "
          f"{rh(g['n95'][0], 1, True)} to {rh(g['n95'][1], 1, True)}",
          f"{g['o95'][0]:.4f};{g['o95'][1]:.4f};{g['n90'][0]:.4f};{g['n90'][1]:.4f};{g['n95'][0]:.4f};{g['n95'][1]:.4f}", f_,
          "same row, columns ci95_*_same_draws, ci90_*, ci95_*", "-7.9 to -0.2", f"{NB} draws, seed {g['seed']}")
    N.add(15, "the same row: exact sign-flip test, two-sided p, unadjusted and after Holm correction over 14 rows",
          f"{fmt_p(g['ps'])} and {fmt_p(g['hs'])}", f"{g['ps']:.6g};{g['hs']:.6g}", f_, "same row, columns p_signflip_exact, p_signflip_exact_holm_14",
          "0.053 and 0.74", f"three decimals: {rh(g['ps'], 3)}; {g['nz']} tasks with a nonzero difference, {g['neg']} lower and {g['pos']} higher in the rerun")
    N.add(15, "the same row: exact McNemar test on the majority outcome, counts and p", f"{g['n_conf']} and {g['n_rer']}; {fmt_p(g['pm'])}",
          f"{g['n_conf']};{g['n_rer']};{g['pm']:.6f}", f_, "same row, columns majority_*, p_mcnemar", "11 and 5; 0.21", "")
    N.add(15, "the same row: paired t test and bootstrap p, for comparison", f"{fmt_p(g['pt'])} and {fmt_p(g['pb'])}", f"{g['pt']:.6f};{g['pb']:.6f}", f_,
          "same row, columns p_t_test, p_bootstrap", "0.047 and 0.044", "three decimals: " + rh(g["pt"], 3) + " and " + rh(g["pb"], 3))
    for r in res:
        if r["zero_bound"]:
            N.add(15, f"{r['s']}, {PNAME[r['p']]} prompt: row with an interval bound of exactly zero",
                  f"{rh(r['d'], 1, True)} ({rh(r['o90'][0], 1, True)} to {rh(r['o90'][1], 1, True)}); sign-flip p {fmt_p(r['ps'])}",
                  f"{r['d']:.4f};{r['o90'][0]:.4f};{r['o90'][1]:.4f};{r['ps']:.6g}", f_, f"row {r['s']} {r['p']}",
                  "-1.4 to +0.0" if r["p"] == "std" else "+0.0 to +1.5",
                  f"{r['nz']} tasks with a nonzero difference ({r['neg']} lower, {r['pos']} higher in the rerun); conference run {r['conf']}, "
                  f"rerun {'/'.join(str(int(v)) for v in r['runs'])}; {rh(100 * r['zero_draws'], 1)}% of the resampled means are exactly zero; "
                  f"95% interval on the same draws {rh(r['o95'][0], 1, True)} to {rh(r['o95'][1], 1, True)}")
    dd = np.array([r["d"] for r in res])
    N.add(15, "rows within one point; rows with the printed 90% interval within 3 and within 5 points; rows that reject after Holm (sign-flip; McNemar)",
          f"{int(np.sum(np.abs(dd) <= 1.0))} of 14; {sum(-3 < r['o90'][0] and r['o90'][1] < 3 for r in res)} and "
          f"{sum(-5 < r['o90'][0] and r['o90'][1] < 5 for r in res)}; {int(np.sum(hs < 0.05))}; {int(np.sum(hm < 0.05))}",
          f"{int(np.sum(np.abs(dd) <= 1.0))}", f_, "all rows", "11 of 14; 11 and 13; 0; 0",
          f"printed intervals reproduced in {sum(r['ok'] for r in res)} of 14 rows; rows whose 95% interval excludes zero ({NB} draws): "
          f"{sum(r['n95'][0] > 0 or r['n95'][1] < 0 for r in res)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", choices=["c11", "c12", "c13", "c14", "c15"], action="append",
                    help="run one part and print its numbers without writing the list of numbers")
    args = ap.parse_args()
    from fb6_inputs import files, need, primary_runs
    need("fb5_stability.py", records=files(primary_runs(), "events.jsonl"), tracked=[R3 / "r3_cells.csv"])
    D = Data()
    N = Numbers()
    parts = {"c11": comment11, "c12": comment12, "c13": comment13, "c14": comment14, "c15": comment15}
    for name, fn in parts.items():
        if not args.only or name in args.only:
            fn(D, N)
    if not args.only:
        N.write("stability_numbers.csv")
    for r in N.rows:
        print(" | ".join(str(c) for c in r))


if __name__ == "__main__":
    main()
