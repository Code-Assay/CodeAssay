"""Additional analyses for scripts/ext/r3_stats.py (sections 8 to 14 of reports/r3_stats.md).

These were added after the first report. They are computed on the same
arrays as the main script and use fixed seeds.

  8   equivalence statements for the prompt contrast and for r2 against the bridge arm
  9   v1 against v2 with floor counts, a bootstrap over models, and equal-size subsamples
  10  how much five repetitions add (convergence and variance components)
  11  sensitivity of two models to stored programs that hold only a file path
  12  ranking uncertainty from the sampling of tasks
  13  size tiers
  14  deviations from the analysis plan
"""
from __future__ import annotations

from itertools import combinations

import numpy as np
from scipy import stats

from exact_ranks import codes

NB = 2000
MARGINS = [2.0, 3.0, 5.0]


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * pvals[i]))
        adj[i] = run
    return adj


def holm_matrix(p: np.ndarray) -> np.ndarray:
    """Holm adjustment along the last axis."""
    m = p.shape[-1]
    order = np.argsort(p, axis=-1)
    sp = np.take_along_axis(p, order, axis=-1)
    adj = np.minimum(1.0, sp * (m - np.arange(m)))
    adj = np.maximum.accumulate(adj, axis=-1)
    out = np.empty_like(adj)
    np.put_along_axis(out, order, adj, axis=-1)
    return out


def mcnemar_p(n10: np.ndarray, n01: np.ndarray) -> np.ndarray:
    """Two-sided exact McNemar p for arrays of discordant counts (binomial with p = 0.5)."""
    n = n10 + n01
    lo = np.minimum(n10, n01)
    p = np.minimum(1.0, 2.0 * stats.binom.cdf(lo, n, 0.5))
    return np.where(n == 0, 1.0, p)


def boot_ci(d: np.ndarray, seed: int, level: float = 95.0, nb: int = NB) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(nb, len(d)))
    m = d[idx].mean(axis=1)
    a = (100.0 - level) / 2.0
    return float(np.percentile(m, a)), float(np.percentile(m, 100.0 - a))


def signflip_p(d: np.ndarray, seed: int, n: int = 10000) -> float:
    """Two-sided sign-flip permutation test for mean(d) = 0 with tasks as the unit."""
    rng = np.random.default_rng(seed)
    obs = abs(d.mean())
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n, len(d)))
    perm = np.abs((signs * d).mean(axis=1))
    return float((np.sum(perm >= obs - 1e-12) + 1) / (n + 1))


def disc_matrix(M: np.ndarray) -> np.ndarray:
    """Corrected item-total correlation per task for a models x tasks matrix. NaN where undefined."""
    total = M.sum(axis=1, keepdims=True)
    rest = total - M
    x = M - M.mean(axis=0)
    y = rest - rest.mean(axis=0)
    num = (x * y).sum(axis=0)
    den = np.sqrt((x * x).sum(axis=0) * (y * y).sum(axis=0))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = num / den
    r[den < 1e-12] = np.nan
    return r


def separated_pairs(maj: np.ndarray, cols: np.ndarray, pairs: np.ndarray) -> int:
    """Number of model pairs with Holm-adjusted exact McNemar p < 0.05 on the given task columns."""
    X = maj[:, cols]
    a = X[pairs[:, 0]]
    b = X[pairs[:, 1]]
    n10 = np.sum(a & ~b, axis=1)
    n01 = np.sum(~a & b, axis=1)
    return int(np.sum(holm_matrix(mcnemar_p(n10, n01)[None, :])[0] < 0.05))


def kendall(a, b) -> float:
    """Kendall tau-b. The values are coded first, so that equal values tie (scripts/ext/exact_ranks.py)."""
    return float(stats.kendalltau(codes(a), codes(b)).statistic)


def extra(c: dict) -> list[str]:
    fin, ini, repaired = c["fin"], c["ini"], c["repaired"]
    a1path, finpath = c["a1path"], c["finpath"]
    panel, bridge, slugs, meta = c["panel"], c["bridge"], c["slugs"], c["meta"]
    T, v1, v2, sets = c["T"], c["v1"], c["v2"], c["sets"]
    table, pct, fmt_p, write_csv = c["table"], c["pct"], c["fmt_p"], c["write_csv"]
    r2fin = c["r2fin"]            # (slug, prompt) -> boolean array over the 185 v1 tasks
    v1_idx = c["v1_idx"]
    L: list[str] = []
    A = L.append

    # ------------------------------------------------------------ 8. equivalence
    A("## 8. Equivalence statements (prompt contrast and serving path)")
    A("")
    A("A non-significant test does not show that two conditions are the same. This section reports, for each "
      "contrast, the 90% bootstrap interval over tasks of the difference in pass rate (5,000 resamples). "
      "The two conditions are called equivalent within a margin when the whole interval lies inside it, which "
      "corresponds to two one-sided tests at the 5% level. The main margin is 3 percentage points; 2 and 5 are "
      "shown beside it. The margins were set after the data were collected. The reported difference is tested "
      "with a two-sided sign-flip permutation test on the per-task differences (10,000 permutations), with "
      "Holm correction within the family.")
    A("")
    A("### 8.1 Secure minus standard prompt, all 386 tasks")
    A("")
    rows_csv = []
    for fam_name, fam in (("panel", panel), ("bridge", bridge)):
        res = []
        for s in fam:
            d = 100 * (fin[s]["sec"].mean(axis=0) - fin[s]["std"].mean(axis=0))
            lo, hi = boot_ci(d, 3000 + slugs.index(s), 90.0, 5000)
            res.append([s, float(d.mean()), lo, hi, signflip_p(d, 3100 + slugs.index(s))])
        adj = holm([r[4] for r in res])
        for r, q in zip(res, adj):
            rows_csv.append([r[0], fam_name, f"{r[1]:.2f}", f"{r[2]:.2f}", f"{r[3]:.2f}", f"{r[4]:.5f}", f"{q:.5f}"]
                            + [int(-m < r[2] and r[3] < m) for m in MARGINS])
    write_csv("r3_prompt_equivalence.csv", ["model", "family", "diff_pp", "ci90_low", "ci90_high", "p_signflip",
                                            "p_holm", "equiv_2pp", "equiv_3pp", "equiv_5pp"], rows_csv)
    A(table(["model", "family", "difference", "90% interval", "p (sign-flip)", "p (Holm)", "within 2", "within 3",
             "within 5"],
            [[r[0], r[1], f"{float(r[2]):+.1f}", f"{float(r[3]):+.1f} to {float(r[4]):+.1f}", fmt_p(float(r[5])),
              fmt_p(float(r[6]))] + ["yes" if x else "no" for x in r[7:]] for r in rows_csv]))
    A("")
    for fam_name, fam in (("panel", panel), ("bridge", bridge)):
        d = 100 * np.mean([fin[s]["sec"].mean(axis=0) - fin[s]["std"].mean(axis=0) for s in fam], axis=0)
        lo, hi = boot_ci(d, 3200 + len(fam), 90.0, 5000)
        lo95, hi95 = boot_ci(d, 3200 + len(fam), 95.0, 5000)
        n = [sum(1 for r in rows_csv if r[1] == fam_name and r[7 + j]) for j in range(3)]
        A(f"Pooled over the {len(fam)} {fam_name} models (per-task mean over models): difference {d.mean():+.2f} points, "
          f"90% interval {lo:+.2f} to {hi:+.2f}, 95% interval {lo95:+.2f} to {hi95:+.2f}. Models inside the margin: "
          f"{n[0]} of {len(fam)} at 2 points, {n[1]} at 3 points, {n[2]} at 5 points.")
    A("")
    A("### 8.2 Bridge arm minus r2, the 185 published tasks")
    A("")
    A("`difference` is the bridge pass rate (mean of five repetitions) minus the single r2 run. The last two "
      "columns count tasks with a different outcome: r2 against one bridge repetition (mean over the five), and "
      "one bridge repetition against another (mean over the ten pairs). If the serving path made no difference, "
      "the two counts would be about equal. The r2 run is also about three months older than the bridge runs, "
      "so serving path and calendar time cannot be separated.")
    A("")
    rows = []
    res = []
    for s in bridge:
        for p in ("std", "sec"):
            B = fin[s][p][:, v1_idx]
            a = r2fin[(s, p)]
            d = 100 * (B.mean(axis=0) - a.astype(float))
            lo, hi = boot_ci(d, 3300 + 2 * bridge.index(s) + (p == "sec"), 90.0, 5000)
            pv = signflip_p(d, 3400 + 2 * bridge.index(s) + (p == "sec"))
            dis_r2 = float(np.mean([np.sum(B[k] != a) for k in range(5)]))
            dis_br = float(np.mean([np.sum(B[i] != B[j]) for i, j in combinations(range(5), 2)]))
            res.append([s, p, float(d.mean()), lo, hi, pv, dis_r2, dis_br])
    adj = holm([r[5] for r in res])
    csv_rows = []
    for r, q in zip(res, adj):
        eq = [int(-m < r[3] and r[4] < m) for m in MARGINS]
        csv_rows.append([r[0], r[1], f"{r[2]:.2f}", f"{r[3]:.2f}", f"{r[4]:.2f}", f"{r[5]:.5f}", f"{q:.5f}"] + eq
                        + [f"{r[6]:.1f}", f"{r[7]:.1f}"])
        rows.append([r[0], r[1], f"{r[2]:+.1f}", f"{r[3]:+.1f} to {r[4]:+.1f}", fmt_p(r[5]), fmt_p(q)]
                    + ["yes" if x else "no" for x in eq] + [f"{r[6]:.1f}", f"{r[7]:.1f}"])
    write_csv("r3_bridge_equivalence.csv", ["model", "prompt", "diff_pp", "ci90_low", "ci90_high", "p_signflip",
                                            "p_holm", "equiv_2pp", "equiv_3pp", "equiv_5pp",
                                            "tasks_differ_r2_vs_one_rep", "tasks_differ_between_reps"], csv_rows)
    A(table(["model", "prompt", "difference", "90% interval", "p (sign-flip)", "p (Holm)", "within 2", "within 3",
             "within 5", "tasks differing, r2 against a repetition", "tasks differing, between repetitions"], rows))
    A("")
    n = [sum(1 for r in csv_rows if r[7 + j]) for j in range(3)]
    more = sum(1 for r in res if r[6] > r[7])
    A(f"Rows inside the margin: {n[0]} of 14 at 2 points, {n[1]} at 3 points, {n[2]} at 5 points. In {more} of 14 rows "
      "r2 differs from a bridge repetition on more tasks than two bridge repetitions differ from each other.")
    A("")
    A("Section 7 also says whether the r2 count lies inside the range of the five bridge repetitions. A sixth "
      "run that behaves like the five falls inside their range with probability about two thirds, so that column "
      "is a description, not a test.")
    A("")

    # ------------------------------------------------------------ 9. v1 against v2
    A("## 9. Published (v1) against new (v2) tasks: a fair comparison (RQ6)")
    A("")
    A("Panel models, standard prompt. Section 4 compares discrimination with a Mann-Whitney test that treats "
      "tasks as independent, although every value comes from the same 19 models, and it leaves out tasks with no "
      "variance. This section reports floor and ceiling counts together, an interval from a bootstrap over the 19 "
      "models, and the number of model pairs separated at equal numbers of tasks. No panel model was used to "
      "select the v2 tasks: the three pilot models used for the ceiling quota are outside the panel.")
    A("")
    rows = []
    for g in ["large", "medium", "small", "bridge"]:
        ms = [s for s in slugs if meta[s]["group"] == g]
        allpass = np.all(np.array([fin[s]["std"].all(axis=0) for s in ms]), axis=0)
        allfail = np.all(np.array([~fin[s]["std"].any(axis=0) for s in ms]), axis=0)
        rows.append([g, len(ms), int(allpass[v1].sum()), int(allfail[v1].sum()), int(allpass[v2].sum()),
                     int(allfail[v2].sum())])
    A("Tasks passed by every model of a group in all five repetitions (ceiling) and failed by every model in all "
      "five (floor):")
    A("")
    A(table(["group", "models", "ceiling, v1 (of 185)", "floor, v1", "ceiling, v2 (of 201)", "floor, v2"], rows))
    A("")
    M = np.array([fin[s]["std"].mean(axis=0) for s in panel])
    d = disc_matrix(M)

    def summaries(dv: np.ndarray) -> tuple[float, float, float, float]:
        z = np.where(np.isnan(dv), 0.0, dv)
        return (float(z[v2].mean() - z[v1].mean()), float(np.nanmedian(dv[v2]) - np.nanmedian(dv[v1])),
                float(z[v1].mean()), float(z[v2].mean()))
    obs = summaries(d)
    rng = np.random.default_rng(4000)
    bm, bmed = [], []
    for _ in range(NB):
        idx = rng.integers(0, len(panel), size=len(panel))
        s_ = summaries(disc_matrix(M[idx]))
        bm.append(s_[0])
        bmed.append(s_[1])
    mid = (np.array([m_.mean() for m_ in M.T]) >= 0.2) & (np.array([m_.mean() for m_ in M.T]) <= 0.8)
    A(f"Mean discrimination with undefined values counted as 0: v1 {obs[2]:.3f}, v2 {obs[3]:.3f}, difference "
      f"{obs[0]:+.3f} (95% interval from {NB} resamples of the 19 models: {np.percentile(bm, 2.5):+.3f} to "
      f"{np.percentile(bm, 97.5):+.3f}). Median discrimination among tasks with a defined value: difference "
      f"{obs[1]:+.3f} (95% interval {np.nanpercentile(bmed, 2.5):+.3f} to {np.nanpercentile(bmed, 97.5):+.3f}). "
      f"Restricted to tasks with a mean pass between 20% and 80%: median {np.nanmedian(d[v1 & mid]):.3f} for v1 "
      f"({int((v1 & mid).sum())} tasks) and {np.nanmedian(d[v2 & mid]):.3f} for v2 ({int((v2 & mid).sum())} tasks).")
    A("")
    tier = np.array([meta[s]["tier"] for s in panel])
    Mc = M.copy()
    for g in ["large", "medium", "small"]:
        Mc[tier == g] -= M[tier == g].mean(axis=0)
    dc = disc_matrix(Mc)
    A(f"With each model's pass rate centered within its size tier, so that differences between tiers do not count, "
      f"the median discrimination is {np.nanmedian(dc[v1]):.3f} for v1 and {np.nanmedian(dc[v2]):.3f} for v2. "
      "A single value rests on 19 models and is imprecise.")
    A("")
    maj = np.array([fin[s]["std"].sum(axis=0) >= 3 for s in panel])
    pairs = np.array(list(combinations(range(len(panel)), 2)))
    within = np.array([tier[i] == tier[j] for i, j in pairs])
    i1, i2 = np.where(v1)[0], np.where(v2)[0]
    rng = np.random.default_rng(4100)
    rows = []
    for n_tasks in (50, 100, 185):
        out = {}
        for name, pool in (("v1", i1), ("v2", i2)):
            if n_tasks == len(pool):
                vals = np.array([separated_pairs(maj, pool, pairs)])
            else:
                vals = np.array([separated_pairs(maj, rng.choice(pool, size=n_tasks, replace=False), pairs)
                                 for _ in range(1000)])
            out[name] = vals
        rows.append([n_tasks] + [f"{out[k].mean():.1f}" + ("" if len(out[k]) == 1 else
                                 f" ({np.percentile(out[k], 2.5):.0f} to {np.percentile(out[k], 97.5):.0f})")
                                 for k in ("v1", "v2")])
    A("Model pairs separated (exact McNemar on the majority outcome, Holm over the 171 pairs) when each set is "
      "reduced to the same number of tasks. Values are the mean over 1,000 random subsamples with the 2.5th to "
      "97.5th percentile; a single value means the whole set was used.")
    A("")
    A(table(["tasks used", "pairs separated, v1", "pairs separated, v2"], rows))
    A("")
    wp = pairs[within]
    A(f"Of the {int(within.sum())} pairs of models in the same size tier, v1 separates "
      f"{separated_pairs(maj, i1, wp)} and v2 separates {separated_pairs(maj, i2, wp)} (Holm over these pairs, "
      "all tasks of each set).")
    A("")

    # ------------------------------------------------------------ 10. repetitions
    A("## 10. What five repetitions add (RQ1)")
    A("")
    A("Panel models, standard prompt, final outcome. For every subset of k repetitions, the table gives the "
      "largest difference, over the 19 models, between the pass rate from the subset and the pass rate from all "
      "five, and Kendall tau-b between the two rankings. The five-repetition value contains the subset, which "
      "favors agreement.")
    A("")
    S = np.array([fin[s]["std"].mean(axis=1) for s in panel])            # model x rep pass rate
    full = S.mean(axis=1)
    # whole pass counts of a model in a repetition. The rankings are compared on sums of these counts, so that
    # models with the same number of passes tie. A mean of pass rates is not exact.
    Sk = np.array([fin[s]["std"].sum(axis=1) for s in panel], dtype=np.int64)
    full_k = Sk.sum(axis=1)
    rows = []
    for k in range(1, 5):
        devs, taus = [], []
        for sub in combinations(range(5), k):
            est = S[:, list(sub)].mean(axis=1)
            devs.append(100 * np.max(np.abs(est - full)))
            taus.append(kendall(Sk[:, list(sub)].sum(axis=1), full_k))
        rows.append([k, len(devs), f"{np.mean(devs):.2f}", f"{np.max(devs):.2f}", f"{np.mean(taus):.3f}", f"{np.min(taus):.3f}"])
    A(table(["k", "subsets", "largest deviation, mean over subsets (points)", "largest deviation, worst subset",
             "mean tau-b", "lowest tau-b"], rows))
    A("")
    A("Variance components from the expected mean squares of a model by task design with five repetitions per "
      "cell, on the 0/1 outcome. This is a linear decomposition of a binary outcome and is descriptive.")
    A("")
    rows = []
    comp_all = None
    for name, mask in sets.items():
        Y = np.array([fin[s]["std"][:, mask] for s in panel]).astype(float)   # model x rep x task
        Y = np.transpose(Y, (0, 2, 1))                                        # model x task x rep
        a, b, n = Y.shape
        cell = Y.mean(axis=2)
        gm = cell.mean()
        ms_m = b * n * np.sum((cell.mean(axis=1) - gm) ** 2) / (a - 1)
        ms_t = a * n * np.sum((cell.mean(axis=0) - gm) ** 2) / (b - 1)
        inter = cell - cell.mean(axis=1, keepdims=True) - cell.mean(axis=0, keepdims=True) + gm
        ms_mt = n * np.sum(inter ** 2) / ((a - 1) * (b - 1))
        ms_w = np.sum((Y - cell[:, :, None]) ** 2) / (a * b * (n - 1))
        v_rep = ms_w
        v_mt = max(0.0, (ms_mt - ms_w) / n)
        v_m = max(0.0, (ms_m - ms_mt) / (b * n))
        v_t = max(0.0, (ms_t - ms_mt) / (a * n))
        tot = v_rep + v_mt + v_m + v_t
        se_rep1 = 100 * np.sqrt(v_rep / b)
        se_rep5 = 100 * np.sqrt(v_rep / (b * 5))
        se_task = 100 * np.sqrt((v_t + v_mt) / b)
        g1 = v_m / (v_m + v_mt / b + v_rep / b)
        g5 = v_m / (v_m + v_mt / b + v_rep / (b * 5))
        rows.append([name, b, pct(v_m / tot), pct(v_t / tot), pct(v_mt / tot), pct(v_rep / tot), f"{se_rep1:.2f}",
                     f"{se_rep5:.2f}", f"{se_task:.2f}", f"{g1:.4f}", f"{g5:.4f}"])
        if name == "all":
            comp_all = (se_rep1, se_rep5, se_task)
    A(table(["task set", "tasks", "model %", "task %", "model by task %", "repetition %",
             "SE of a model mean from repetitions, k=1 (points)", "same, k=5", "SE from task sampling (points)",
             "generalizability, k=1", "generalizability, k=5"], rows))
    A("")
    A(f"On all tasks, repetition noise contributes {comp_all[1]:.2f} points to the standard error of a model's pass "
      f"rate with five repetitions ({comp_all[0]:.2f} with one), against {comp_all[2]:.2f} points from the sampling of "
      "tasks. Repetition noise is sizeable for a single cell and small for model means and rankings.")
    A("")
    byrep = [100 * np.mean([fin[s][p][k] for s in slugs for p in ("std", "sec")]) for k in range(5)]
    A("Mean pass rate over all 52 configurations by repetition index: " + ", ".join(f"{x:.1f}" for x in byrep) + ".")
    A("")

    # ------------------------------------------------------------ 11. path-only sensitivity
    A("## 11. Sensitivity to stored programs that hold only a file path")
    A("")
    A("Two panel models are affected (section 1). For `ministral-14b` the reply holds a program after a first "
      "fenced block with the path, so the program was discarded by the extraction rule. For `qwen36-35b` the call "
      "records show a reply of a few tokens, so no program was returned. Every such first attempt fails the "
      "public tests and triggers the repair call, which then acts as a first attempt. The primary analysis keeps "
      "these cells as failures. The rows below show how the prompt contrast changes under other treatments.")
    A("")
    rows = []
    for s in ("qwen36-35b", "ministral-14b"):
        Fs, Fc = fin[s]["std"], fin[s]["sec"]
        Ps, Pc = finpath[s]["std"], finpath[s]["sec"]
        As, Ac = a1path[s]["std"], a1path[s]["sec"]
        d = 100 * (Fc.mean(axis=0) - Fs.mean(axis=0))
        lo, hi = boot_ci(d, 5000 + slugs.index(s))
        ms_, mc_ = Fs.sum(axis=0) >= 3, Fc.sum(axis=0) >= 3
        n10, n01 = int(np.sum(ms_ & ~mc_)), int(np.sum(~ms_ & mc_))
        rows.append([s, "primary, all cells", T, f"{d.mean():+.2f}", f"{lo:+.1f} to {hi:+.1f}",
                     f"{n10} against {n01}", fmt_p(float(mcnemar_p(np.array([n10]), np.array([n01]))[0])),
                     fmt_p(signflip_p(d, 5100 + slugs.index(s)))])
        ok = ((~Ps).sum(axis=0) > 0) & ((~Pc).sum(axis=0) > 0)
        with np.errstate(invalid="ignore"):
            ms2 = np.where(~Ps, Fs, False).sum(axis=0) / np.maximum(1, (~Ps).sum(axis=0))
            mc2 = np.where(~Pc, Fc, False).sum(axis=0) / np.maximum(1, (~Pc).sum(axis=0))
        d2 = 100 * (mc2 - ms2)[ok]
        lo, hi = boot_ci(d2, 5200 + slugs.index(s))
        rows.append([s, "mean over repetitions that hold code", int(ok.sum()), f"{d2.mean():+.2f}",
                     f"{lo:+.1f} to {hi:+.1f}", "", "", fmt_p(signflip_p(d2, 5300 + slugs.index(s)))])
        for label, keep in (("tasks with no path-only final program in either prompt", ~(Ps.any(axis=0) | Pc.any(axis=0))),
                            ("tasks never path-only at any stage", ~(Ps.any(axis=0) | Pc.any(axis=0) | As.any(axis=0) | Ac.any(axis=0)))):
            d3 = d[keep]
            lo, hi = boot_ci(d3, 5400 + slugs.index(s) + len(label))
            n10, n01 = int(np.sum(ms_[keep] & ~mc_[keep])), int(np.sum(~ms_[keep] & mc_[keep]))
            rows.append([s, label, int(keep.sum()), f"{d3.mean():+.2f}", f"{lo:+.1f} to {hi:+.1f}",
                         f"{n10} against {n01}", fmt_p(float(mcnemar_p(np.array([n10]), np.array([n01]))[0])),
                         fmt_p(signflip_p(d3, 5500 + slugs.index(s) + len(label)))])
        d4 = 100 * ((Fc | Pc).mean(axis=0) - (Fs | Ps).mean(axis=0))
        rows.append([s, "bound: every path-only final program counted as a pass", T, f"{d4.mean():+.2f}", "", "", "", ""])
    A(table(["model", "treatment", "tasks", "secure minus standard (points)", "95% interval",
             "standard only against secure only (majority)", "p (McNemar, unadjusted)", "p (sign-flip, unadjusted)"], rows))
    A("")
    rows = []
    for s in ("qwen36-35b", "ministral-14b"):
        for p in ("std", "sec"):
            ap, fp = a1path[s][p], finpath[s][p]
            I, F = ini[s][p], fin[s][p]
            code = ~ap
            rows.append([s, p, int(ap.sum()), int(fp.sum()), int(fp[:, v2].sum()), int(ap.all(axis=0).sum()),
                         pct(I.mean()), pct(I[code].mean()), pct(F.mean()), pct(F[~fp].mean()),
                         int(np.sum(ap & F)), pct(repaired[s][p][ap].mean() if ap.sum() else 0.0)])
    A(table(["model", "prompt", "path-only first attempts", "path-only final programs", "of these on v2 tasks",
             "tasks path-only in all 5 first attempts", "initial pass %, all cells",
             "initial pass %, first attempts that hold code", "final pass %, all cells",
             "final pass %, final programs that hold code", "path-only first attempts that pass in the end",
             "path-only first attempts followed by a repair %"], rows))
    A("")
    gains = []
    for s in panel:
        gains.append((s, 100 * (fin[s]["std"].mean() - ini[s]["std"].mean())))
    g_other = [g for s, g in gains if s != "ministral-14b"]
    g_min = [g for s, g in gains if s == "ministral-14b"][0]
    A(f"Gain from the repair step under the standard prompt (final minus initial): {g_min:.1f} points for "
      f"`ministral-14b`, against {min(g_other):.1f} to {max(g_other):.1f} points for the other 18 panel models. Most of "
      "the `ministral-14b` gain is recovery from the format problem.")
    order_i = sorted(panel, key=lambda s: -ini[s]["std"].mean())
    order_f = sorted(panel, key=lambda s: -fin[s]["std"].mean())
    A(f"Rank of `ministral-14b` among the 19 panel models, standard prompt: {order_i.index('ministral-14b') + 1} by the "
      f"initial attempt and {order_f.index('ministral-14b') + 1} by the final program. Rank of `qwen36-35b`: "
      f"{order_i.index('qwen36-35b') + 1} and {order_f.index('qwen36-35b') + 1}.")
    A("")

    # ------------------------------------------------------------ 12. ranking and task sampling
    A("## 12. Ranking uncertainty from the sampling of tasks")
    A("")
    A("Panel models, standard prompt, pass rate as the mean over five repetitions. Section 3 varies only the "
      f"repetitions. Here the tasks are resampled with replacement ({NB} resamples) and the rank of each model is recorded.")
    A("")
    Mfull = {name: np.array([fin[s]["std"].mean(axis=0) for s in panel])[:, mask] for name, mask in sets.items()}
    # whole pass counts (0 to 5) of a model on a task. Ranks and rank correlations use sums of these counts, so
    # that models with the same number of passes tie. With the method min, tied models share the lower rank.
    Kfull = {name: np.array([fin[s]["std"].sum(axis=0) for s in panel], dtype=np.int64)[:, mask] for name, mask in sets.items()}
    X = Mfull["all"]
    XK = Kfull["all"]
    rng = np.random.default_rng(6000)
    ranks = np.empty((NB, len(panel)))
    for b_ in range(NB):
        idx = rng.integers(0, T, size=T)
        ranks[b_] = stats.rankdata(-XK[:, idx].sum(axis=1), method="min")
    base_rank = stats.rankdata(-XK.sum(axis=1), method="min")
    order = np.argsort(base_rank)
    A(table(["model", "tier", "pass %", "rank", "95% rank interval", "share of resamples at rank 1"],
            [[panel[i], meta[panel[i]]["tier"], pct(X[i].mean()), int(base_rank[i]),
              f"{int(np.percentile(ranks[:, i], 2.5))} to {int(np.percentile(ranks[:, i], 97.5))}",
              pct(float(np.mean(ranks[:, i] == 1))) + "%"] for i in order]))
    A("")
    A("Kendall tau-b between the ranking from a random subsample of n tasks (500 draws, without replacement) and "
      "the ranking from the whole pool. The whole pool contains the subsample.")
    A("")
    rng = np.random.default_rng(6100)
    rows = []
    for name in ("all", "v1", "v2"):
        Xp = Kfull[name]
        ref = Xp.sum(axis=1)
        row = [name, Xp.shape[1]]
        for n_tasks in (25, 50, 100, 150, 185):
            if n_tasks > Xp.shape[1]:
                row.append("n/a")
                continue
            if n_tasks == Xp.shape[1]:
                row.append("1.000")
                continue
            taus = [kendall(Xp[:, rng.choice(Xp.shape[1], size=n_tasks, replace=False)].sum(axis=1), ref) for _ in range(500)]
            row.append(f"{np.mean(taus):.3f}")
        halves = []
        for _ in range(500):
            perm = rng.permutation(Xp.shape[1])
            h = Xp.shape[1] // 2
            halves.append(kendall(Xp[:, perm[:h]].sum(axis=1), Xp[:, perm[h:2 * h]].sum(axis=1)))
        row.append(f"{np.mean(halves):.3f}")
        rows.append(row)
    A(table(["pool", "tasks", "n = 25", "n = 50", "n = 100", "n = 150", "n = 185", "split-half tau-b"], rows))
    A("")

    # ------------------------------------------------------------ 13. tiers
    A("## 13. Size tiers")
    A("")
    A("The tiers hold 7, 7 and 5 models that were chosen, not sampled. Statements about tiers describe these 19 "
      "models. Two views are given: models as the unit (exact Mann-Whitney test on the 19 pass rates) and tasks as "
      "the unit with the models fixed (difference of tier means per task, 95% bootstrap interval over tasks). "
      "Standard prompt, all 386 tasks.")
    A("")
    pm = {s: fin[s]["std"].mean() for s in panel}
    rows = []
    for g1, g2 in (("large", "medium"), ("medium", "small"), ("large", "small")):
        a = np.array([pm[s] for s in panel if meta[s]["tier"] == g1])
        b = np.array([pm[s] for s in panel if meta[s]["tier"] == g2])
        mw = stats.mannwhitneyu(a, b, alternative="two-sided", method="exact")
        dt = 100 * (np.mean([fin[s]["std"].mean(axis=0) for s in panel if meta[s]["tier"] == g1], axis=0)
                    - np.mean([fin[s]["std"].mean(axis=0) for s in panel if meta[s]["tier"] == g2], axis=0))
        lo, hi = boot_ci(dt, 7000 + len(g1) + 3 * len(g2))
        rows.append([f"{g1} minus {g2}", f"{100 * (a.mean() - b.mean()):+.1f}", fmt_p(float(mw.pvalue)),
                     f"{int(np.sum(a[:, None] > b[None, :]))} of {len(a) * len(b)}", f"{lo:+.1f} to {hi:+.1f}"])
    A(table(["contrast", "difference of tier means (points)", "p, models as unit",
             "model pairs where the larger tier is higher", "95% interval, tasks as unit"], rows))
    A("")
    code = [s for s in panel if meta[s]["type"] == "code"]
    A("Code-specialized models in the panel: " + ", ".join(f"{s} ({meta[s]['tier']}, {pct(pm[s])}%)" for s in code)
      + ". Two models do not support a comparison of specializations.")
    A("")

    # ------------------------------------------------------------ 14. deviations
    A("## 14. Deviations from the analysis plan in STUDY_DESIGN.md, section 8")
    A("")
    A("- Mixed-effects logistic model: not fitted. Per-model contrasts use paired task-level tests, and pooled "
      "contrasts use a bootstrap over tasks. A cell-level model would need a model-by-task term, because the five "
      "repetitions of a cell are strongly correlated.")
    A("- Two-parameter IRT fit: not fitted. With 19 panel models as persons and 386 tasks the item parameters "
      "are not identified with useful precision. Classical item statistics are reported, with a bootstrap over models.")
    A("- Every final program was graded twice, as planned. The first grading is used.")
    A("- Equivalence margins (section 8) and the sensitivity analyses of section 11 were added after the data "
      "were collected.")
    A("- The cross-benchmark comparison (RQ3 of the design) is not part of this report.")
    A("")
    return L
