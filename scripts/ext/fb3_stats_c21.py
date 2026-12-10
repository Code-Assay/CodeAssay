"""Item 21: variance components, standard errors, the run term, and a category-cluster bootstrap."""
from __future__ import annotations

import csv

import numpy as np
from scipy import stats

from exact_ranks import codes
from fb3_stats_common import PROMPTS, ROOT, SEED, Ctx, Data

NB = 2000           # draws for 95% intervals and standard errors
NB90 = 5000         # draws for the pooled prompt difference (90% interval), as in the manuscript
NPERM = 5000        # within-cell permutations for the run term
NB_LONG = 20000     # a longer run for the intervals of the shares, to show the Monte Carlo error of 2,000 draws
PNAME = {"std": "standard", "sec": "secure"}


def mean_squares(Y: np.ndarray) -> dict:
    """Y model x task x repetition (0/1). Mean squares of the crossed layout with replication, and the run term."""
    a, b, n = Y.shape
    cell = Y.mean(axis=2)
    gm = cell.mean()
    ms_m = b * n * np.sum((cell.mean(axis=1) - gm) ** 2) / (a - 1)
    ms_t = a * n * np.sum((cell.mean(axis=0) - gm) ** 2) / (b - 1)
    inter = cell - cell.mean(axis=1, keepdims=True) - cell.mean(axis=0, keepdims=True) + gm
    ms_mt = n * np.sum(inter ** 2) / ((a - 1) * (b - 1))
    ss_w = np.sum((Y - cell[:, :, None]) ** 2)
    ms_w = ss_w / (a * b * (n - 1))
    run = Y.mean(axis=1)                                             # model x repetition
    ss_r_m = b * np.sum((run - run.mean(axis=1, keepdims=True)) ** 2, axis=1)
    ms_r = ss_r_m.sum() / (a * (n - 1))
    ms_res = (ss_w - ss_r_m.sum()) / (a * (b - 1) * (n - 1))
    ms_w_m = np.sum((Y - cell[:, :, None]) ** 2, axis=(1, 2)) / (b * (n - 1))
    return {"a": a, "b": b, "n": n, "ms_m": ms_m, "ms_t": ms_t, "ms_mt": ms_mt, "ms_w": ms_w, "ms_r": ms_r, "ms_res": ms_res,
            "ms_r_model": ss_r_m / (n - 1), "ms_w_model": ms_w_m}


def components(ms: dict) -> dict:
    a, b, n = ms["a"], ms["b"], ms["n"]
    raw = {"model": (ms["ms_m"] - ms["ms_mt"]) / (b * n), "task": (ms["ms_t"] - ms["ms_mt"]) / (a * n),
           "mt": (ms["ms_mt"] - ms["ms_w"]) / n, "within": ms["ms_w"]}
    v = {k: max(0.0, x) for k, x in raw.items()}
    tot = sum(v.values())
    v["share"] = np.array([100 * v[k] / tot for k in ("model", "task", "mt", "within")])
    v["raw"] = raw
    v["run"] = (ms["ms_r"] - ms["ms_res"]) / b                     # run variance with the run term in the model
    return v


def shares_only(Y: np.ndarray) -> np.ndarray:
    return components(mean_squares(Y))["share"]


def icc_oneway(y: np.ndarray, lab: np.ndarray) -> float:
    gs = sorted(set(lab))
    n = np.array([np.sum(lab == g) for g in gs])
    means = np.array([y[lab == g].mean() for g in gs])
    N, k = len(y), len(gs)
    msb = np.sum(n * (means - y.mean()) ** 2) / (k - 1)
    msw = sum(np.sum((y[lab == g] - y[lab == g].mean()) ** 2) for g in gs) / (N - k)
    n0 = (N - np.sum(n ** 2) / N) / (k - 1)
    return float((msb - msw) / (msb + (n0 - 1) * msw))


def perm_run(Y: np.ndarray, seed: int) -> dict:
    """Within-cell permutation test of the run term. The five outcomes of every model-task cell are shuffled,
    which keeps the cell means and removes any link between tasks within a run. Only cells with a mixed outcome
    change under a shuffle, so only these are permuted."""
    ms = mean_squares(Y)
    a, b, n = Y.shape
    rng = np.random.default_rng(seed)
    k = Y.sum(axis=2)
    null_ss = np.zeros((NPERM, a))
    for m in range(a):
        mixed = (k[m] > 0) & (k[m] < n)
        Ym = Y[m][mixed]                                             # mixed cells x repetition
        if Ym.shape[0] == 0:
            continue
        order = rng.random((NPERM,) + Ym.shape).argsort(axis=2)
        perm = np.take_along_axis(np.broadcast_to(Ym, (NPERM,) + Ym.shape), order, axis=2)
        run_sum = perm.sum(axis=1)                                   # permutation x repetition, constant part left out
        null_ss[:, m] = np.sum((run_sum - run_sum.mean(axis=1, keepdims=True)) ** 2, axis=1) / b
    null_ms_model = null_ss / (n - 1)
    null_ratio = null_ms_model.sum(axis=1) / a / ms["ms_w"]
    obs = ms["ms_r"] / ms["ms_w"]
    below_obs = int(np.sum(ms["ms_r_model"] < ms["ms_w_model"]))
    null_below = np.sum(null_ms_model < ms["ms_w_model"][None, :], axis=1)
    return {"ms": ms, "ratio": obs, "null_mean": float(null_ratio.mean()), "null_sd": float(null_ratio.std(ddof=1)),
            "p_lower": float((np.sum(null_ratio <= obs) + 1) / (NPERM + 1)),
            "p_upper": float((np.sum(null_ratio >= obs) + 1) / (NPERM + 1)),
            "below": below_obs, "null_below_mean": float(null_below.mean()),
            "p_below": float((np.sum(null_below >= below_obs) + 1) / (NPERM + 1))}


def run(D: Data, C: Ctx) -> None:
    A = C.A
    panel, pairs, T = D.panel, D.pairs, D.T
    A("## 3. Item 21. Variance model, standard errors, run term and category-cluster bootstrap")
    A("")
    A("Model of the specification, for model m = 1..a (a = 19), task t = 1..b, repetition r = 1..n (n = 5), outcome 0 or 1: "
      "Y_mtr = mu + alpha_m + T_t + (alpha T)_mt + e_mtr, with alpha_m fixed, T_t and (alpha T)_mt random over tasks, and "
      "e_mtr the variation within a cell. The spread of the models is kappa2_M = sum of alpha_m squared over (a - 1). "
      "Estimators from the mean squares: sigma2_e = MS_W, sigma2_MT = (MS_MT - MS_W)/n, sigma2_T = (MS_T - MS_MT)/(a n), "
      "kappa2_M = (MS_M - MS_MT)/(b n). An estimate below zero is set to zero (none occurs unless stated). "
      "Var(mean of one model, b tasks, k runs) = (sigma2_T + sigma2_MT)/b + sigma2_e/(b k). "
      "Var(difference of two models) = 2 sigma2_MT/b + 2 sigma2_e/(b k). The decomposition is linear on a binary "
      "outcome and is descriptive. The components are pooled over the 19 models, so the standard errors are values "
      "for a typical model and a typical pair.")
    A("")

    # ------------------------------------------------------------ components
    comp_rows, md_rows, se_rows = [], [], []
    keep = {}
    for which, wlab in (("F", "final"), ("I", "initial")):
        for p in PROMPTS:
            Yall = np.transpose(D.stack(which, p).astype(float), (0, 2, 1))        # model x task x rep
            for sname, mask in D.sets.items():
                Y = Yall[:, mask, :]
                ms = mean_squares(Y)
                v = components(ms)
                b = ms["b"]
                keep[(which, p, sname)] = (Y, ms, v)
                se1 = 100 * np.sqrt(v["within"] / b)
                se = {k: 100 * np.sqrt(v["within"] / (b * k)) for k in (1, 2, 3, 5)}
                se_task = 100 * np.sqrt((v["task"] + v["mt"]) / b)
                tot = {k: 100 * np.sqrt((v["task"] + v["mt"]) / b + v["within"] / (b * k)) for k in (1, 5)}
                dif = {k: 100 * np.sqrt(2 * v["mt"] / b + 2 * v["within"] / (b * k)) for k in (1, 5)}
                dif_task = 100 * np.sqrt(2 * v["mt"] / b)
                trunc = [k for k, x in v["raw"].items() if x < 0]
                comp_rows.append([wlab, p, sname, b, f"{ms['ms_m']:.6f}", f"{ms['ms_t']:.6f}", f"{ms['ms_mt']:.6f}",
                                  f"{ms['ms_w']:.6f}", f"{v['model']:.6f}", f"{v['task']:.6f}", f"{v['mt']:.6f}",
                                  f"{v['within']:.6f}"] + [f"{x:.2f}" for x in v["share"]]
                                 + [f"{se[1]:.3f}", f"{se[2]:.3f}", f"{se[3]:.3f}", f"{se[5]:.3f}", f"{se_task:.3f}",
                                    f"{tot[1]:.3f}", f"{tot[5]:.3f}", f"{dif_task:.3f}", f"{dif[1]:.3f}", f"{dif[5]:.3f}",
                                    ";".join(trunc)])
                if which == "F":
                    md_rows.append([PNAME[p], sname, b] + [f"{x:.1f}" for x in v["share"]]
                                   + [f"{v['model']:.5f}", f"{v['task']:.5f}", f"{v['mt']:.5f}", f"{v['within']:.5f}"])
                    se_rows.append([PNAME[p], sname, b, f"{se[1]:.2f}", f"{se[5]:.2f}", f"{se_task:.2f}", f"{tot[1]:.2f}",
                                    f"{tot[5]:.2f}", f"{dif_task:.2f}", f"{dif[1]:.2f}", f"{dif[5]:.2f}"])
                del se1
    C.csv("stats_c21_components.csv",
          ["outcome", "prompt", "task_set", "tasks", "ms_model", "ms_task", "ms_model_by_task", "ms_within", "kappa2_model",
           "sigma2_task", "sigma2_model_by_task", "sigma2_within", "share_model_pct", "share_task_pct",
           "share_model_by_task_pct", "share_within_pct", "se_rep_k1", "se_rep_k2", "se_rep_k3", "se_rep_k5", "se_tasks",
           "se_model_total_k1", "se_model_total_k5", "se_diff_tasks", "se_diff_k1", "se_diff_k5", "truncated_at_zero"], comp_rows)
    A("Components and shares, final program, 19 panel models, both prompts. The model share is the spread of these "
      "19 chosen models and not an estimate of a population variance.")
    A("")
    C.tab(["prompt", "task set", "tasks", "model %", "task %", "model by task %", "within cell %", "kappa2_M", "sigma2_T",
           "sigma2_MT", "sigma2_e"], md_rows)
    A("Standard errors in percentage points. `from repetition` is 100 sqrt(sigma2_e/(b k)). `from tasks` is "
      "100 sqrt((sigma2_T + sigma2_MT)/b). `one model` adds the two. `difference` is the standard error of the "
      "difference of two models on the same tasks, where the task term cancels.")
    A("")
    C.tab(["prompt", "task set", "tasks", "from repetition, k = 1", "k = 5", "from tasks", "one model, k = 1", "one model, k = 5",
           "difference, task part", "difference, k = 1", "difference, k = 5"], se_rows)
    Y, ms, v = keep[("F", "std", "all")]
    sh = tuple(f"{x:.1f}" for x in v["share"])
    C.check("variance shares, standard prompt, all tasks", "14.7, 40.5, 29.4, 15.3", ", ".join(sh),
            sh == ("14.7", "40.5", "29.4", "15.3"), "the article text")
    se = [f"{100 * np.sqrt(v['within'] / (386 * k)):.2f}" for k in (1, 2, 3, 5)] + [f"{100 * np.sqrt((v['task'] + v['mt']) / 386):.2f}"]
    C.check("standard error from repetition (k = 1, 2, 3, 5) and from tasks", "0.98, 0.69, 0.57, 0.44; 2.10", ", ".join(se),
            se == ["0.98", "0.69", "0.57", "0.44", "2.10"], "the article text and Table tab:budget")
    C.check("mean within-cell variance s2_w", "0.0371", f"{v['within']:.4f}", f"{v['within']:.4f}" == "0.0371", "the article text")
    for p in PROMPTS:
        _, ms_, v_ = keep[("F", p, "all")]
        pre = {"std": ("69.13 / 9.72 / 0.3935 / 0.03714", "0.03561 / 0.09818 / 0.07127 / 0.03714", "14.7 / 40.5 / 29.4 / 15.3",
                       "0.98 / 0.44 / 2.10", "2.37 / 2.02"), "sec": ("", "", "", "", "")}[p]
        smp = f"19 panel models, {p} prompt, 386 tasks, 5 repetitions, final program"
        C.num(21, f"mean squares MS_M / MS_T / MS_MT / MS_W ({PNAME[p]} prompt)",
              f"{ms_['ms_m']:.2f} / {ms_['ms_t']:.2f} / {ms_['ms_mt']:.4f} / {ms_['ms_w']:.5f}", "variance of a 0/1 outcome", smp,
              "stats_c21_components.csv, ms_*", pre[0])
        C.num(21, f"components kappa2_M / sigma2_T / sigma2_MT / sigma2_e ({PNAME[p]} prompt)",
              f"{v_['model']:.5f} / {v_['task']:.5f} / {v_['mt']:.5f} / {v_['within']:.5f}", "variance of a 0/1 outcome", smp,
              "stats_c21_components.csv, kappa2_model to sigma2_within", pre[1])
        C.num(21, f"shares model / task / model by task / within cell ({PNAME[p]} prompt)", " / ".join(f"{x:.1f}" for x in v_["share"]),
              "%", smp, "stats_c21_components.csv, share_*", pre[2])
        b = 386
        C.num(21, f"standard error of one model: from repetition k = 1 / k = 5 / from tasks ({PNAME[p]} prompt)",
              f"{100 * np.sqrt(v_['within'] / b):.2f} / {100 * np.sqrt(v_['within'] / (5 * b)):.2f} / {100 * np.sqrt((v_['task'] + v_['mt']) / b):.2f}",
              "points", smp, "stats_c21_components.csv, se_rep_k1, se_rep_k5, se_tasks", pre[3])
        C.num(21, f"standard error of the difference of two models, k = 1 / k = 5 ({PNAME[p]} prompt)",
              f"{100 * np.sqrt(2 * (v_['mt'] + v_['within']) / b):.2f} / {100 * np.sqrt(2 * (v_['mt'] + v_['within'] / 5) / b):.2f}",
              "points", smp, "stats_c21_components.csv, se_diff_k1 and se_diff_k5", pre[4])
        C.num(21, f"standard error of one model with both terms, k = 1 / k = 5 ({PNAME[p]} prompt)",
              f"{100 * np.sqrt((v_['task'] + v_['mt'] + v_['within']) / b):.2f} / {100 * np.sqrt((v_['task'] + v_['mt'] + v_['within'] / 5) / b):.2f}",
              "points", smp, "stats_c21_components.csv, se_model_total_k1 and se_model_total_k5", "")

    # direct values per model and per pair, without the pooled components
    rows = []
    for p in PROMPTS:
        Yp = keep[("F", p, "all")][0]
        cell = Yp.mean(axis=2)
        direct = 100 * np.sqrt(cell.var(axis=1, ddof=1) / T)
        dd = np.array([100 * np.sqrt((cell[i] - cell[j]).var(ddof=1) / T) for i, j in pairs])
        rows.append([PNAME[p], f"{np.median(direct):.2f} ({direct.min():.2f} to {direct.max():.2f})",
                     f"{np.median(dd):.2f} ({dd.min():.2f} to {dd.max():.2f})"])
        if p == "std":
            C.num(21, "direct standard error over tasks of the five-run pass rate, per model: median (lowest to highest)", rows[-1][1],
                  "points", "19 panel models, std prompt, 386 tasks", "stats.md section 3", "2.16 (1.65 to 2.50)")
            C.num(21, "direct standard error over tasks of the difference of two five-run pass rates, per pair: median (lowest to highest)",
                  rows[-1][2], "points", "171 pairs of panel models, std prompt, 386 tasks", "stats.md section 3", "",
                  "compare with 2.02 from the pooled components")
    A("The same standard errors computed for each model and each pair from the task values, sqrt(s2/b), where s2 is "
      "the variance over tasks of the five-run value. Median with the lowest and highest:")
    A("")
    C.tab(["prompt", "one model (19 models)", "difference of two models (171 pairs)"], rows)

    # ------------------------------------------------------------ intervals of the shares (task bootstrap)
    A("### 3.1 Intervals of the shares from a bootstrap over tasks")
    A("")
    A(f"{NB} draws of the tasks with replacement, models fixed, percentile interval (seed {SEED} + 200 + index). The "
      "manuscript values come from the preliminary script `r2a.py`, which is not tracked and used another stream of random "
      "numbers, so the bounds can differ in the last digit.")
    A("")
    rows, crows = [], []
    ref = {("std", "all"): "12.6 to 17.0; 36.7 to 44.6; 27.8 to 31.0; 14.1 to 16.6"}
    labs = ("model", "task", "model by task", "within cell")
    for j, (p, sname) in enumerate([(p, s) for p in PROMPTS for s in D.sets]):
        Y = keep[("F", p, sname)][0]
        b = Y.shape[1]
        rng = np.random.default_rng(SEED + 200 + j)
        bs = np.array([shares_only(Y[:, rng.integers(0, b, b), :]) for _ in range(NB)])
        lo, hi = np.percentile(bs, 2.5, axis=0), np.percentile(bs, 97.5, axis=0)
        est = keep[("F", p, sname)][2]["share"]
        txt = "; ".join(f"{lo[i]:.1f} to {hi[i]:.1f}" for i in range(4))
        rows.append([PNAME[p], sname, b] + [f"{est[i]:.1f} ({lo[i]:.1f} to {hi[i]:.1f})" for i in range(4)] + [ref.get((p, sname), "")])
        crows += [[p, sname, b, labs[i], f"{est[i]:.2f}", f"{lo[i]:.2f}", f"{hi[i]:.2f}"] for i in range(4)]
        if (p, sname) == ("std", "all"):
            want = np.array([12.6, 17.0, 36.7, 44.6, 27.8, 31.0, 14.1, 16.6])
            got = np.array([x for i in range(4) for x in (lo[i], hi[i])])
            worst = float(np.max(np.abs(np.round(got, 1) - want)))
            rng2 = np.random.default_rng(SEED + 209)
            bl = np.array([shares_only(Y[:, rng2.integers(0, b, b), :]) for _ in range(NB_LONG)])
            l2, h2 = np.percentile(bl, 2.5, axis=0), np.percentile(bl, 97.5, axis=0)
            txt_long = "; ".join(f"{l2[i]:.1f} to {h2[i]:.1f}" for i in range(4))
            worst_long = float(np.max(np.abs(np.round([x for i in range(4) for x in (l2[i], h2[i])], 1) - want)))
            C.check("95% intervals of the four shares (preliminary script r2a.py, other random numbers; not expected to be equal digit for digit)",
                    ref[(p, sname)], f"{txt} with {NB} draws; {txt_long} with {NB_LONG} draws",
                    "yes" if worst == 0.0 else f"close, largest difference of a bound {worst:.1f} points ({worst_long:.1f} with {NB_LONG} draws)",
                    "the article text")
            C.num(21, "95% task-bootstrap intervals of the shares: model; task; model by task; within cell (standard prompt)", txt, "%",
                  "19 panel models, std prompt, 386 tasks, 2,000 draws", "stats_c21_shares_ci.csv", ref[(p, sname)],
                  f"largest difference to the manuscript bounds {worst:.1f} points (other seed)")
            C.num(21, f"the same intervals with {NB_LONG} draws", txt_long, "%", f"19 panel models, std prompt, 386 tasks, {NB_LONG} draws",
                  "stats.md section 3.1", ref[(p, sname)], f"largest difference to the manuscript bounds {worst_long:.1f} points")
            long_note = (f"With {NB_LONG} draws (seed {SEED} + 209) the intervals under the standard prompt on all tasks are {txt_long}. "
                         f"The largest difference between a bound of the manuscript and this script is {worst:.1f} points with {NB} draws "
                         f"and {worst_long:.1f} points with {NB_LONG} draws. Bounds from {NB} draws move by a few tenths of a point between seeds.")
        if (p, sname) == ("sec", "all"):
            C.num(21, "95% task-bootstrap intervals of the shares (secure prompt)", txt, "%",
                  "19 panel models, sec prompt, 386 tasks, 2,000 draws", "stats_c21_shares_ci.csv", "")
    C.tab(["prompt", "task set", "tasks", "model %", "task %", "model by task %", "within cell %", "manuscript intervals"], rows)
    C.csv("stats_c21_shares_ci.csv", ["prompt", "task_set", "tasks", "component", "share_pct", "ci95_low", "ci95_high"], crows)
    A(long_note)
    A("")

    # ------------------------------------------------------------ run term
    A("### 3.2 Run term")
    A("")
    A("A run term R_r(m), nested in the model, is added to the model. MS_R = b times the sum over models and runs of "
      "the squared deviation of the pass rate of a run from the mean of its model, divided by a(n - 1). Under the "
      "model without a run term MS_R and MS_W have the same expectation, so their ratio is near 1. The ratio is "
      f"compared with its distribution under {NPERM} within-cell permutations (seed {SEED} + 210 + index). "
      "`p lower` is the share of permutations with a ratio at or below the observed one, counted as (count + 1) / "
      "(permutations + 1). `models below 1` counts the models whose own ratio is below 1. The estimate of the run "
      "variance is (MS_R - MS_residual)/b, where MS_residual is the within-cell mean square after the run sums of "
      "squares are taken out.")
    A("")
    rows, crows = [], []
    perm = {}
    j = 0
    for which, wlab in (("F", "final"), ("I", "initial")):
        for p in PROMPTS:
            for sname in D.sets:
                Y = keep[(which, p, sname)][0]
                r = perm_run(Y, SEED + 210 + j)
                j += 1
                ms = r["ms"]
                v_run = (ms["ms_r"] - ms["ms_res"]) / ms["b"]
                perm[(which, p, sname)] = r
                rows.append([wlab, PNAME[p], sname, f"{ms['ms_r']:.5f}", f"{ms['ms_w']:.5f}", f"{r['ratio']:.3f}",
                             f"{r['null_mean']:.2f} ({r['null_sd']:.2f})", f"{r['p_lower']:.4f}", f"{r['p_upper']:.4f}",
                             f"{r['below']} of 19 ({r['null_below_mean']:.1f}; p {r['p_below']:.3f})", f"{v_run:.2e}",
                             "0" if v_run <= 0 else f"{v_run:.2e}"])
                crows.append([wlab, p, sname, ms["b"], f"{ms['ms_r']:.6f}", f"{ms['ms_w']:.6f}", f"{ms['ms_res']:.6f}",
                              f"{r['ratio']:.4f}", f"{r['null_mean']:.4f}", f"{r['null_sd']:.4f}", f"{r['p_lower']:.5f}",
                              f"{r['p_upper']:.5f}", r["below"], f"{r['null_below_mean']:.2f}", f"{r['p_below']:.5f}",
                              f"{v_run:.4e}"])
    C.tab(["outcome", "prompt", "task set", "MS_R", "MS_W", "ratio", "ratio under permutation, mean (SD)", "p lower", "p upper",
           "models below 1 (expected; p)", "run variance, estimate", "after truncation"], rows)
    C.csv("stats_c21_run_term.csv", ["outcome", "prompt", "task_set", "tasks", "ms_run", "ms_within", "ms_residual", "ratio",
                                     "perm_mean", "perm_sd", "p_lower", "p_upper", "models_below_1", "perm_models_below_1_mean",
                                     "p_models_below", "run_variance_estimate"], crows)
    pre = {("F", "std"): ("0.609", "0.006", "16"), ("F", "sec"): ("1.02", "", "13"), ("I", "std"): ("0.77", "", "12"), ("I", "sec"): ("", "", "")}
    for (which, p), (pr, pp, pb) in pre.items():
        r = perm[(which, p, "all")]
        wl = "final" if which == "F" else "initial"
        smp = f"19 panel models, {p} prompt, 386 tasks, 5 repetitions, {wl} program, {NPERM} permutations"
        C.num(21, f"run term: ratio MS_R / MS_W ({wl} program, {PNAME[p]} prompt)", f"{r['ratio']:.2f}", "ratio", smp,
              "stats_c21_run_term.csv, ratio", pr)
        C.num(21, f"run term: lower-tail and upper-tail permutation probability ({wl} program, {PNAME[p]} prompt)",
              f"{r['p_lower']:.4f} / {r['p_upper']:.4f}", "p value, one-sided", smp, "stats_c21_run_term.csv, p_lower and p_upper", pp,
              "" if not pp else "the preliminary value used count / permutations and another seed")
        C.num(21, f"run term: models with a ratio below 1, and the mean count under permutation ({wl} program, {PNAME[p]} prompt)",
              f"{r['below']} of 19 ({r['null_below_mean']:.1f})", "models", smp, "stats_c21_run_term.csv, models_below_1", pb)
        ms = r["ms"]
        C.num(21, f"run term: estimate of the run variance before truncation at zero ({wl} program, {PNAME[p]} prompt)",
              f"{(ms['ms_r'] - ms['ms_res']) / ms['b']:.2e}", "variance of a 0/1 outcome", smp, "stats_c21_run_term.csv, run_variance_estimate",
              "-3.8e-05" if (which, p) == ("F", "std") else "")
    # per model, and with one model left out (not asked for in the specification; added to show what drives the pooled ratio)
    rows, crows = [], []
    for p in PROMPTS:
        Yp = keep[("F", p, "all")][0]
        ms = keep[("F", p, "all")][1]
        ratio_m = ms["ms_r_model"] / ms["ms_w_model"]
        loo = []
        for m, s in enumerate(panel):
            m2 = mean_squares(np.delete(Yp, m, axis=0))
            loo.append(m2["ms_r"] / m2["ms_w"])
            crows.append([p, s, f"{ms['ms_r_model'][m]:.6f}", f"{ms['ms_w_model'][m]:.6f}", f"{ratio_m[m]:.3f}", f"{loo[-1]:.3f}"])
        lo_i, hi_i = int(np.argmin(loo)), int(np.argmax(loo))
        rows.append([PNAME[p], f"{ms['ms_r'] / ms['ms_w']:.3f}", f"{np.median(ratio_m):.2f} ({ratio_m.min():.2f} to {ratio_m.max():.2f})",
                     f"{panel[int(np.argmax(ratio_m))]} {ratio_m.max():.2f}", f"{loo[lo_i]:.3f} (without {panel[lo_i]})",
                     f"{loo[hi_i]:.3f} (without {panel[hi_i]})"])
        C.num(21, f"run term: ratio with one model left out, lowest and highest ({PNAME[p]} prompt, final program)",
              f"{loo[lo_i]:.2f} (without {panel[lo_i]}) to {loo[hi_i]:.2f} (without {panel[hi_i]})", "ratio",
              f"18 of the 19 panel models, {p} prompt, 386 tasks", "stats_c21_run_term_models.csv, ratio_without_this_model", "",
              "not in the specification")
    A("The pooled ratio is a mean over models. Ratio of each model, and the pooled ratio when one model is left out "
      "(final program, all tasks). This breakdown is not part of the specification.")
    A("")
    C.tab(["prompt", "pooled ratio", "ratio per model, median (range)", "model with the highest ratio", "lowest pooled ratio with one model left out",
           "highest"], rows)
    C.csv("stats_c21_run_term_models.csv", ["prompt", "model", "ms_run_model", "ms_within_model", "ratio", "ratio_without_this_model"], crows)

    # observed spread over the five runs against the formula
    rows = []
    for p in PROMPTS:
        Y = keep[("F", p, "all")][0]
        ms = keep[("F", p, "all")][1]
        S = Y.mean(axis=1)                                            # model x run
        sd = 100 * S.std(axis=1, ddof=1)
        pred = 100 * np.sqrt(ms["ms_w_model"] / T)
        pooled = 100 * np.sqrt(ms["ms_w"] / T)
        rows.append([PNAME[p], f"{np.median(sd):.2f} ({sd.min():.2f} to {sd.max():.2f})", f"{np.sqrt(np.mean(sd ** 2)):.2f}",
                     f"{pooled:.2f}", f"{np.median(pred):.2f} ({pred.min():.2f} to {pred.max():.2f})",
                     f"{np.sqrt(np.mean(sd ** 2)) / pooled:.2f}"])
        if p == "std":
            got = (f"{np.median(sd):.2f}", f"{sd.min():.2f}", f"{sd.max():.2f}", f"{np.sqrt(np.mean(sd ** 2)):.2f}")
            C.check("SD of the pass rate over the five repetitions: median (range), root mean square (preliminary scripts r2a.py, cf.py)",
                    "0.70 (0.22 to 1.43), 0.77", f"{got[0]} ({got[1]} to {got[2]}), {got[3]}", got == ("0.70", "0.22", "1.43", "0.77"),
                    "the article text")
        C.num(21, f"SD of the pass rate over the five runs, median (range) and root mean square over models, against the formula value ({PNAME[p]} prompt)",
              f"{rows[-1][1]}; {rows[-1][2]}; formula {rows[-1][3]}", "points", f"19 panel models, {p} prompt, 386 tasks",
              "stats.md section 3.2", "0.70 (0.22 to 1.43); 0.77; 0.98" if p == "std" else "")
    A("Spread of the pass rate of a model over its five runs, against the value of the formula for one run. The ratio "
      "of the root mean square to the formula value is the square root of the mean-square ratio above.")
    A("")
    C.tab(["prompt", "observed SD, median (range over models)", "root mean square", "formula, pooled", "formula per model, median (range)",
           "root mean square over formula"], rows)
    Y = keep[("F", "std", "all")][0]
    d1 = Y[:, D.v1, :].sum(axis=1)
    d2 = Y[:, D.v2, :].sum(axis=1)
    d1, d2 = d1 - d1.mean(axis=1, keepdims=True), d2 - d2.mean(axis=1, keepdims=True)
    r12 = float(np.corrcoef(d1.ravel(), d2.ravel())[0, 1])
    A(f"The deviations of a run from the mean of its model on the v1 tasks and on the v2 tasks correlate at {r12:+.2f} "
      "over the 95 runs of the panel under the standard prompt.")
    A("")
    C.num(21, "correlation of the run deviations on v1 and on v2", f"{r12:+.2f}", "correlation", "95 runs (19 panel models, std prompt)",
          "stats.md section 3.2", "-0.18")

    # ------------------------------------------------------------ bootstraps
    cluster_bootstrap(D, C)


def cluster_bootstrap(D: Data, C: Ctx) -> None:
    A = C.A
    panel, pairs, T = D.panel, D.pairs, D.T
    A("### 3.3 Categories drawn whole within each task set, beside the task bootstrap")
    A("")
    A("The task bootstrap draws 386 tasks with replacement. For the pass rates and ranks it uses the draws of "
      "`r3_stats_extra.py` section 12 (seed 6000), so the task column equals the values behind Table `tab:ranks`. The "
      "cluster bootstrap draws 10 of the 10 categories with replacement within v1 and, separately, within v2, and "
      "keeps all tasks of a drawn category together (seed {0} + 220). The number of tasks then varies between draws, "
      "so the pass rate of a draw is computed with the set weights held at 185 and 201 of 386. A second column gives "
      "the value when the drawn tasks are pooled without fixed weights, which also lets the mix of v1 and v2 tasks "
      "vary. A third reference draws tasks within v1 and within v2 (seed {0} + 221). {1} draws each, the same draws "
      "for all models. Ten clusters per set are few, so the cluster values are imprecise and are given as ratios to "
      "the task values.".format(SEED, NB))
    A("")
    i1, i2 = np.where(D.v1)[0], np.where(D.v2)[0]
    n1, n2 = len(i1), len(i2)
    g1 = [np.where(D.v1 & (D.catv == c))[0] for c in D.cats]
    g2 = [np.where(D.v2 & (D.catv == c))[0] for c in D.cats]
    rngc = np.random.default_rng(SEED + 220)
    pick1 = rngc.integers(0, 10, size=(NB90, 10))
    pick2 = rngc.integers(0, 10, size=(NB90, 10))

    def cluster(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """X rows x tasks. (rows x draws) with fixed set weights, and pooled."""
        s1 = np.stack([X[:, g].sum(axis=1) for g in g1], axis=1)       # rows x category
        s2 = np.stack([X[:, g].sum(axis=1) for g in g2], axis=1)
        c1 = np.array([len(g) for g in g1])
        c2 = np.array([len(g) for g in g2])
        S1, S2 = s1[:, pick1].sum(axis=2), s2[:, pick2].sum(axis=2)    # rows x draws
        N1, N2 = c1[pick1].sum(axis=1), c2[pick2].sum(axis=1)
        return (n1 * S1 / N1 + n2 * S2 / N2) / T, (S1 + S2) / (N1 + N2)

    M = D.stack("F", "std").mean(axis=1)                               # model x task, five-run value
    rng = np.random.default_rng(6000)
    tb = np.empty((NB, len(panel)))
    for b_ in range(NB):
        tb[b_] = M[:, rng.integers(0, T, size=T)].mean(axis=1)
    tb = tb.T                                                          # model x draw
    cf, cp = cluster(M)
    cf, cp = cf[:, :NB], cp[:, :NB]
    rngs = np.random.default_rng(SEED + 221)
    j1, j2 = rngs.integers(0, n1, size=(NB, n1)), rngs.integers(0, n2, size=(NB, n2))
    st = np.stack([(n1 * M[m][i1][j1].mean(axis=1) + n2 * M[m][i2][j2].mean(axis=1)) / T for m in range(len(panel))])

    def se(x):
        return 100 * x.std(axis=1, ddof=1)

    def width(x):
        return 100 * (np.percentile(x, 97.5, axis=1) - np.percentile(x, 2.5, axis=1))
    rows = []
    for m, s in enumerate(panel):
        rows.append([s, f"{100 * M[m].mean():.2f}", f"{se(tb)[m]:.3f}", f"{se(cf)[m]:.3f}", f"{se(cp)[m]:.3f}", f"{se(st)[m]:.3f}",
                     f"{width(tb)[m]:.2f}", f"{width(cf)[m]:.2f}", f"{se(cf)[m] / se(tb)[m]:.3f}", f"{width(cf)[m] / width(tb)[m]:.3f}",
                     f"{se(cp)[m] / se(tb)[m]:.3f}"])
    C.csv("stats_c21_bootstrap_models.csv", ["model", "pass_pct", "se_task", "se_cluster_fixed_weights", "se_cluster_pooled",
                                             "se_tasks_within_set", "ci95_width_task", "ci95_width_cluster_fixed_weights",
                                             "se_ratio_cluster_to_task", "width_ratio_cluster_to_task",
                                             "se_ratio_cluster_pooled_to_task"], rows)

    def mmm(x, d=2):
        return f"{np.median(x):.{d}f} ({np.min(x):.{d}f} to {np.max(x):.{d}f})"
    # pairs
    def pair_stats(x):
        d = 100 * (x[pairs[:, 0]] - x[pairs[:, 1]])
        lo, hi = np.percentile(d, 2.5, axis=1), np.percentile(d, 97.5, axis=1)
        return d.std(axis=1, ddof=1), hi - lo, (lo > 0) | (hi < 0)
    pt, pc, pp = pair_stats(tb), pair_stats(cf), pair_stats(cp)
    prow = [[panel[i], panel[j], f"{100 * (M[i].mean() - M[j].mean()):.3f}", f"{pt[0][q]:.3f}", f"{pc[0][q]:.3f}", f"{pt[1][q]:.2f}",
             f"{pc[1][q]:.2f}", int(pt[2][q]), int(pc[2][q]), f"{pc[0][q] / pt[0][q]:.3f}", f"{pc[1][q] / pt[1][q]:.3f}"]
            for q, (i, j) in enumerate(pairs)]
    C.csv("stats_c21_bootstrap_pairs.csv", ["model_a", "model_b", "diff_pp", "se_task", "se_cluster", "ci95_width_task",
                                            "ci95_width_cluster", "ci_excludes_zero_task", "ci_excludes_zero_cluster",
                                            "se_ratio", "width_ratio"], prow)
    # ranks
    def rank_stats(x):
        # the values of a draw are coded first, so that models with the same value share a rank (exact_ranks.py)
        r = np.stack([stats.rankdata(-codes(x[:, b_]), method="min") for b_ in range(x.shape[1])])       # draw x model
        lo = np.percentile(r, 2.5, axis=0).astype(int)
        hi = np.percentile(r, 97.5, axis=0).astype(int)
        return lo, hi, np.mean(r == 1, axis=0)
    base_rank = stats.rankdata(-D.stack("F", "std").sum(axis=(1, 2)), method="min").astype(int)        # ranks on whole pass counts
    rt, rc = rank_stats(tb), rank_stats(cf)
    order = np.argsort(base_rank)
    rrows = [[panel[i], base_rank[i], f"{rt[0][i]} to {rt[1][i]}", f"{rc[0][i]} to {rc[1][i]}", f"{100 * rt[2][i]:.1f}",
              f"{100 * rc[2][i]:.1f}"] for i in order]
    top = [int(order[0]), int(order[1])]
    C.check("share of draws in which a model is at rank 1 in the task bootstrap, first and second model. Models with the same "
            "pass count share the rank, so a draw with a tie at the top counts for both",
            "81.3 and 17.8 in an earlier form that ranked float means, in which rounding error broke such ties",
            f"{100 * rt[2][top[0]]:.1f} and {100 * rt[2][top[1]]:.1f}", "ranks on exact values, not compared",
            "reports/r3_fb5/correctness_c1_first_place_ties.csv holds the shares under the tie rule of the article")
    reach = int(max(np.max(base_rank - rt[0]), np.max(rt[1] - base_rank)))
    C.check("95% rank interval reaches at most two places from the rank", 2, reach, reach == 2, "the article text")
    # pooled prompt difference
    Dt = 100 * np.mean([D.F[s]["sec"].mean(axis=0) - D.F[s]["std"].mean(axis=0) for s in panel], axis=0)
    rngp = np.random.default_rng(3219)                                 # as r3_stats_extra.py section 8
    pb = Dt[rngp.integers(0, T, size=(NB90, T))].mean(axis=1)
    pcf, pcp = cluster(Dt[None, :])
    pcf, pcp = pcf[0], pcp[0]
    t90, t95 = np.percentile(pb, [5, 95]), np.percentile(pb, [2.5, 97.5])
    c90, c95 = np.percentile(pcf, [5, 95]), np.percentile(pcf, [2.5, 97.5])
    C.check("pooled prompt difference of the panel, 90% and 95% task interval", "-0.06; -0.81 to +0.62; -0.94 to +0.74",
            f"{Dt.mean():+.2f}; {t90[0]:+.2f} to {t90[1]:+.2f}; {t95[0]:+.2f} to {t95[1]:+.2f}",
            (f"{Dt.mean():+.2f}", f"{t90[0]:+.2f}", f"{t90[1]:+.2f}", f"{t95[0]:+.2f}", f"{t95[1]:+.2f}") == ("-0.06", "-0.81", "+0.62", "-0.94", "+0.74"),
            "the article text")

    srows = [
        ["standard error of a pass rate, 19 models (points)", mmm(se(tb)), mmm(se(cf)), mmm(se(cp)), mmm(se(st))],
        ["ratio to the task bootstrap, standard error", "1", mmm(se(cf) / se(tb)), mmm(se(cp) / se(tb)), mmm(se(st) / se(tb))],
        ["ratio to the task bootstrap, width of the 95% interval", "1", mmm(width(cf) / width(tb)), mmm(width(cp) / width(tb)),
         mmm(width(st) / width(tb))],
        ["standard error of a difference of two models, 171 pairs (points)", mmm(pt[0]), mmm(pc[0]), mmm(pp[0]), ""],
        ["ratio to the task bootstrap, standard error of a difference", "1", mmm(pc[0] / pt[0]), mmm(pp[0] / pt[0]), ""],
        ["ratio to the task bootstrap, width of the 95% interval of a difference", "1", mmm(pc[1] / pt[1]), mmm(pp[1] / pt[1]), ""],
        ["pairs whose 95% interval of the difference excludes zero (of 171)", int(pt[2].sum()), int(pc[2].sum()), int(pp[2].sum()), ""],
        ["widest 95% rank interval (places from low to high end)", int(np.max(rt[1] - rt[0])), int(np.max(rc[1] - rc[0])), "", ""],
        ["models with the same 95% rank interval as under the task bootstrap", "", int(np.sum((rt[0] == rc[0]) & (rt[1] == rc[1]))), "", ""],
        [f"first place, {panel[top[0]]} and {panel[top[1]]} (%)", f"{100 * rt[2][top[0]]:.1f} and {100 * rt[2][top[1]]:.1f}",
         f"{100 * rc[2][top[0]]:.1f} and {100 * rc[2][top[1]]:.1f}", "", ""],
        [f"pooled prompt difference of the panel, 90% interval ({NB90} draws; task draws with seed 3219 as in the manuscript)",
         f"{t90[0]:+.2f} to {t90[1]:+.2f}", f"{c90[0]:+.2f} to {c90[1]:+.2f}", f"{np.percentile(pcp, 5):+.2f} to {np.percentile(pcp, 95):+.2f}", ""],
        ["pooled prompt difference, 95% interval", f"{t95[0]:+.2f} to {t95[1]:+.2f}", f"{c95[0]:+.2f} to {c95[1]:+.2f}",
         f"{np.percentile(pcp, 2.5):+.2f} to {np.percentile(pcp, 97.5):+.2f}", ""],
        ["pooled prompt difference, standard error (points)", f"{pb.std(ddof=1):.3f}", f"{pcf.std(ddof=1):.3f}", f"{pcp.std(ddof=1):.3f}", ""],
        ["pooled prompt difference, ratio of the width of the 90% interval", "1", f"{(c90[1] - c90[0]) / (t90[1] - t90[0]):.2f}",
         f"{(np.percentile(pcp, 95) - np.percentile(pcp, 5)) / (t90[1] - t90[0]):.2f}", ""],
    ]
    A("Values are the median with the lowest and highest over the 19 models or the 171 pairs.")
    A("")
    C.tab(["quantity", "task bootstrap", "categories whole within set, set weights fixed", "categories whole within set, pooled",
           "tasks within set"], srows)
    C.csv("stats_c21_bootstrap_summary.csv", ["quantity", "task_bootstrap", "cluster_fixed_set_weights", "cluster_pooled", "tasks_within_set"], srows)
    A("Ranks under the two bootstraps:")
    A("")
    C.tab(["model", "rank", "95% rank interval, task bootstrap", "categories whole within set", "first place %, task bootstrap",
           "categories whole within set"], rrows)
    smp = "19 panel models, std prompt, 386 tasks, 2,000 draws, 10 categories within v1 and within v2"
    C.check("task-bootstrap standard error of a pass rate, median (range) (preliminary script r2a.py, other random stream)", "2.17 (1.69 to 2.52)",
            mmm(se(tb)), "yes" if mmm(se(tb)) == "2.17 (1.69 to 2.52)" else "close, largest difference "
            f"{max(abs(np.median(se(tb)) - 2.17), abs(se(tb).min() - 1.69), abs(se(tb).max() - 2.52)):.2f} points",
            "the article text")
    C.num(21, "task-bootstrap standard error of a pass rate, median (lowest to highest model)", mmm(se(tb)), "points",
          "19 panel models, std prompt, 386 tasks, 2,000 draws (seed 6000)", "stats_c21_bootstrap_models.csv, se_task", "2.17 (1.69 to 2.52) manuscript; 2.18 (D)")
    C.num(21, "cluster-bootstrap standard error of a pass rate, set weights fixed, median (lowest to highest model)", mmm(se(cf)), "points", smp,
          "stats_c21_bootstrap_models.csv, se_cluster_fixed_weights", "2.46")
    C.num(21, "ratio of standard errors of a pass rate, cluster to task, median (lowest to highest)", mmm(se(cf) / se(tb)), "ratio", smp,
          "stats_c21_bootstrap_models.csv, se_ratio_cluster_to_task", "1.21 (max 1.64)")
    C.num(21, "ratio of 95% interval widths of a pass rate, cluster to task, median (lowest to highest)", mmm(width(cf) / width(tb)), "ratio", smp,
          "stats_c21_bootstrap_models.csv, width_ratio_cluster_to_task", "")
    C.num(21, "same ratio of standard errors when the drawn tasks are pooled without fixed set weights", mmm(se(cp) / se(tb)), "ratio", smp,
          "stats_c21_bootstrap_models.csv, se_ratio_cluster_pooled_to_task", "3.16 / 2.18 at the median")
    C.num(21, "ratio of standard errors of a difference of two models, cluster to task, median (lowest to highest)", mmm(pc[0] / pt[0]), "ratio",
          "171 pairs; " + smp, "stats_c21_bootstrap_pairs.csv, se_ratio", "1.15 (0.84 to 1.57)")
    C.num(21, "ratio of 95% interval widths of a difference of two models, cluster to task, median (lowest to highest)", mmm(pc[1] / pt[1]), "ratio",
          "171 pairs; " + smp, "stats_c21_bootstrap_pairs.csv, width_ratio", "")
    C.num(21, "pairs whose 95% interval of the difference excludes zero, task / cluster", f"{int(pt[2].sum())} / {int(pc[2].sum())}", "pairs",
          "171 pairs; " + smp, "stats_c21_bootstrap_summary.csv", "153 / 154")
    C.num(21, "first place of the two leading models, task / cluster bootstrap",
          f"{100 * rt[2][top[0]]:.1f} and {100 * rt[2][top[1]]:.1f} / {100 * rc[2][top[0]]:.1f} and {100 * rc[2][top[1]]:.1f}", "% of draws", smp,
          "stats_c21_bootstrap_summary.csv", "80.7 and 19.0 / 78.6 and 20.9 (D, other seed)")
    C.num(21, "widest 95% rank interval, task / cluster; models with an unchanged interval",
          f"{int(np.max(rt[1] - rt[0]))} / {int(np.max(rc[1] - rc[0]))} places; {int(np.sum((rt[0] == rc[0]) & (rt[1] == rc[1])))} of 19", "places; models",
          smp, "stats_c21_bootstrap_summary.csv", "3 / 3")
    C.num(21, "pooled prompt difference of the panel, 90% interval, task / cluster", f"{t90[0]:+.2f} to {t90[1]:+.2f} / {c90[0]:+.2f} to {c90[1]:+.2f}",
          "points", "19 panel models, both prompts, 386 tasks, 5,000 draws", "stats_c21_bootstrap_summary.csv", "-0.79 to +0.64 / -0.73 to +0.62 (D, 2,000 draws)")
    C.num(21, "pooled prompt difference, ratio of the width of the 90% interval, cluster to task", f"{(c90[1] - c90[0]) / (t90[1] - t90[0]):.2f}", "ratio",
          "19 panel models, both prompts, 386 tasks, 5,000 draws", "stats_c21_bootstrap_summary.csv", "")

    # intraclass correlations
    y = M.mean(axis=0)
    icc1, icc2 = icc_oneway(y[D.v1], D.catv[D.v1]), icc_oneway(y[D.v2], D.catv[D.v2])
    per = [icc_oneway(M[m][mk], D.catv[mk]) for m in range(len(panel)) for mk in (D.v1, D.v2)]
    reg = {r["task_id"]: r for r in csv.DictReader(open(ROOT / "audit" / "v2" / "spec_register.csv", encoding="utf-8"))}
    idx2 = np.array([i for i, t in enumerate(D.tasks) if D.v2[i] and t in reg])
    batch = np.array([reg[D.tasks[i]]["batch"] for i in idx2])
    icc_b = icc_oneway(y[idx2], batch)
    A(f"Intraclass correlation of the task pass rate (mean over the 19 models and five repetitions, one-way estimator) "
      f"by category: {icc1:.2f} within v1 and {icc2:.2f} within v2. For the pass rate of a single model the median over "
      f"the 38 combinations of model and set is {np.median(per):.2f} ({min(per):.2f} to {max(per):.2f}). By the drafting "
      f"batch recorded in `audit/v2/spec_register.csv` ({len(idx2)} of the 201 v2 tasks have an entry, {len(set(batch))} batches): {icc_b:.3f}.")
    A("")
    C.num(21, "intraclass correlation of the task pass rate by category, within v1 / within v2", f"{icc1:.2f} / {icc2:.2f}", "ICC",
          "panel mean pass rate per task, std prompt", "stats.md section 3.3", "0.08 / 0.15")
    C.num(21, "intraclass correlation by category for single models, median (range)", f"{np.median(per):.2f} ({min(per):.2f} to {max(per):.2f})", "ICC",
          "19 panel models times two sets, std prompt", "stats.md section 3.3", "0.04 (-0.03 to 0.19)")
    C.num(21, "intraclass correlation of the task pass rate by drafting batch, v2 tasks", f"{icc_b:.3f}", "ICC",
          f"{len(idx2)} v2 tasks with a register entry, {len(set(batch))} batches", "stats.md section 3.3", "0.005")
