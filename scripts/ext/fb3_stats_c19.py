"""Item 19: exact sign-flip test on per-task differences beside the McNemar test on the majority outcome."""
from __future__ import annotations

import csv
from itertools import combinations

import numpy as np
from scipy import stats

from fb3_stats_common import (PROMPTS, R3, ROOT, SEED, Ctx, Data, fmt_p, holm, mcnemar_counts, mcnemar_pairs, n_sep,
                              signflip_exact, signflip_exact_slow, signflip_pairs, tau_b)
from fb6_inputs import changed_task_files

NB = 2000          # task draws for the 95% intervals
NSUB = 1000        # random subsets for counts at an equal number of tasks
PRELIM = {("std", "all"): (144, 138, 6, 0), ("std", "v1"): (108, 100, 8, 0), ("std", "v2"): (143, 132, 11, 0),
          ("sec", "all"): (146, 140, 6, 0), ("sec", "v1"): (112, 98, 15, 1), ("sec", "v2"): (143, 134, 9, 0)}
SETNAME = {"all": "all 386", "v1": "v1 (185 published)", "v2": "v2 (201 new)"}


def summ(v) -> str:
    v = np.asarray(v, dtype=float)
    if len(v) == 1:
        return f"{v[0]:.0f}"
    return f"{v.mean():.1f} ({np.percentile(v, 2.5):.0f} to {np.percentile(v, 97.5):.0f}; range {v.min():.0f} to {v.max():.0f})"


def changed_paths() -> list[str]:
    """Paths under tasks/python that differ between the pilot commit and the tag of the final tasks.

    The list is the stored output of `git diff --name-only d67eea10 v2-tasks-final -- tasks/python`
    (reports/r3_fb6/changed_task_files.csv, written by scripts/ext/fb6_changed_tasks.py). The script stops if it is missing.
    """
    return changed_task_files()


def run(D: Data, C: Ctx) -> None:
    panel, pairs, T = D.panel, D.pairs, D.T
    K = {p: D.stack("F", p).sum(axis=1) for p in PROMPTS}            # 19 x tasks, passes of five
    A = C.A
    A("## 1. Item 19. Pairs of models: test on the mean pass rate beside the test on the majority outcome")
    A("")
    A("Panel models (19), final program, hidden tests. For a pair of models the value of a task is the number of "
      "passes of the first model minus that of the second over the five repetitions (an integer from -5 to 5; "
      "divided by 5 it is the difference of the pass shares). The sign-flip test is exact: the null "
      "distribution of the sum is computed by convolution, tasks with a difference of zero do not enter, and the "
      "p value is two-sided. It uses no random numbers. The McNemar test is the exact test on the majority "
      "outcome (at least three of five), as in `r3_stats.py`. Holm correction is applied over the 171 pairs "
      "within one task set and one prompt, so there are six families. The interval of the mean difference is a "
      f"percentile interval from {NB} draws of the tasks of the set, the same draws for all pairs "
      f"(seed {SEED} + 100 + family index). The intervals are not corrected for multiplicity.")
    A("")

    # check of the exact function against a task-by-task convolution, and of the one-run case against McNemar
    worst = 0.0
    for i, j in pairs:
        d = K["std"][i] - K["std"][j]
        a, b = signflip_exact(d), signflip_exact_slow(d)
        worst = max(worst, abs(a - b) / max(b, 1e-300))
    F1 = D.stack("F", "std")
    worst1 = 0.0
    for k in range(5):
        X = F1[:, k, :]
        pm = mcnemar_pairs(X, pairs)
        ps = signflip_pairs(X.astype(int), pairs)
        worst1 = max(worst1, float(np.max(np.abs(pm - ps))))
    A(f"Checks of the test function. The grouped convolution and a convolution of one task at a time agree for "
      f"the 171 pairs (largest relative difference {worst:.1e}). With one repetition per model the exact sign-flip "
      f"value equals the exact McNemar value (largest absolute difference {worst1:.1e} over 171 pairs and five "
      "repetitions), so for one run per model the two tests are the same test.")
    A("")
    C.check("grouped and stepwise convolution agree", "", f"{worst:.1e}", worst < 1e-9, "internal")
    C.check("sign-flip equals McNemar with one run", "2e-16 (SPEC)", f"{worst1:.1e}", worst1 < 1e-12, "SPEC section 3")

    # ------------------------------------------------------------ the six families
    pair_rows, sum_rows, dis_rows = [], [], []
    res = {}
    for pi, p in enumerate(PROMPTS):
        for si, (sname, mask) in enumerate(D.sets.items()):
            Ks = K[p][:, mask]
            n = Ks.shape[1]
            ps = signflip_pairs(Ks, pairs)
            maj = Ks >= 3
            pm = mcnemar_pairs(maj, pairs)
            hs, hm = holm(ps), holm(pm)
            rng = np.random.default_rng(SEED + 100 + 3 * pi + si)
            idx = rng.integers(0, n, size=(NB, n))
            M = Ks / 5.0
            boot = np.stack([M[i][idx].mean(axis=1) for i in range(len(panel))])       # model x draw
            excl = 0
            for q, (i, j) in enumerate(pairs):
                bd = 100 * (boot[i] - boot[j])
                lo, hi = np.percentile(bd, [2.5, 97.5])
                ex = bool(lo > 0 or hi < 0)
                excl += ex
                n10, n01 = int(np.sum(maj[i] & ~maj[j])), int(np.sum(~maj[i] & maj[j]))
                row = [p, sname, n, panel[i], panel[j], f"{100 * M[i].mean():.2f}", f"{100 * M[j].mean():.2f}",
                       f"{100 * (M[i] - M[j]).mean():.3f}", f"{lo:.2f}", f"{hi:.2f}", int(ex),
                       int(np.sum(Ks[i] != Ks[j])), f"{ps[q]:.6g}", f"{hs[q]:.6g}", int(hs[q] < 0.05), n10, n01,
                       f"{pm[q]:.6g}", f"{hm[q]:.6g}", int(hm[q] < 0.05), int((hs[q] < 0.05) == (hm[q] < 0.05))]
                pair_rows.append(row)
                if (hs[q] < 0.05) != (hm[q] < 0.05):
                    dis_rows.append([p, sname, panel[i], panel[j], f"{100 * (M[i] - M[j]).mean():+.2f}",
                                     f"{lo:+.2f} to {hi:+.2f}", fmt_p(ps[q]), fmt_p(hs[q]), f"{n10} against {n01}",
                                     fmt_p(pm[q]), fmt_p(hm[q]),
                                     "sign-flip only" if hs[q] < 0.05 else "McNemar only"])
            sf, mc = int(np.sum(hs < 0.05)), int(np.sum(hm < 0.05))
            only_sf = int(np.sum((hs < 0.05) & (hm >= 0.05)))
            only_mc = int(np.sum((hs >= 0.05) & (hm < 0.05)))
            near = int(np.sum((hs > 0.04) & (hs < 0.06)))
            res[(p, sname)] = (sf, mc, only_sf, only_mc, excl)
            sum_rows.append([p, sname, n, sf, mc, only_sf, only_mc, int(np.sum(ps < 0.05)), int(np.sum(pm < 0.05)),
                             excl, near, " / ".join(str(x) for x in PRELIM[(p, sname)])])
            pre = PRELIM[(p, sname)]
            C.num(19, f"pairs of 171 separated, exact sign-flip test on per-task differences, Holm ({SETNAME[sname]}, {p} prompt)",
                  sf, "pairs", f"19 panel models, {p} prompt, {n} tasks, 5 repetitions",
                  "stats_c19_summary.csv, sep_signflip_holm", str(pre[0]), "" if sf == pre[0] else "differs from preliminary")
            C.num(19, f"pairs of 171 separated, exact McNemar test on the majority outcome, Holm ({SETNAME[sname]}, {p} prompt)",
                  mc, "pairs", f"19 panel models, {p} prompt, {n} tasks, 5 repetitions",
                  "stats_c19_summary.csv, sep_mcnemar_holm", str(pre[1]), "" if mc == pre[1] else "differs from preliminary")
            C.num(19, f"pairs separated by one test only: sign-flip only / McNemar only ({SETNAME[sname]}, {p} prompt)",
                  f"{only_sf} / {only_mc}", "pairs", f"19 panel models, {p} prompt, {n} tasks",
                  "stats_c19_summary.csv, only_signflip and only_mcnemar", f"{pre[2]} / {pre[3]}",
                  "" if (only_sf, only_mc) == pre[2:] else "differs from preliminary")
    for (p, sname), want in (("std", "all"), 138), (("std", "v1"), 100), (("std", "v2"), 132):
        C.check(f"McNemar pairs, {sname}, standard prompt", want, res[(p, sname)][1], res[(p, sname)][1] == want,
                "the article text")
    stored = {}
    with open(R3 / "r3_pairwise.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            stored[(r["task_set"], r["model_a"], r["model_b"])] = float(r["p_holm"])
    worst = max(abs(float(r[18]) - stored[(r[1], r[3], r[4])]) for r in pair_rows if r[0] == "std")
    C.check("McNemar Holm p of all 513 standard-prompt rows against reports/r3/r3_pairwise.csv", "0",
            f"largest difference {worst:.1e}", worst < 1e-5, "reports/r3/r3_pairwise.csv")
    C.csv("stats_c19_pairs.csv", ["prompt", "task_set", "tasks", "model_a", "model_b", "pass_a_pct", "pass_b_pct",
                                  "diff_pp", "ci95_low", "ci95_high", "ci_excludes_zero", "tasks_with_nonzero_difference",
                                  "p_signflip_exact", "p_signflip_holm", "sep_signflip", "majority_a_only",
                                  "majority_b_only", "p_mcnemar", "p_mcnemar_holm", "sep_mcnemar", "tests_agree"], pair_rows)
    C.csv("stats_c19_summary.csv", ["prompt", "task_set", "tasks", "sep_signflip_holm", "sep_mcnemar_holm",
                                    "only_signflip", "only_mcnemar", "signflip_p_below_0.05_uncorrected",
                                    "mcnemar_p_below_0.05_uncorrected", "ci95_excludes_zero",
                                    "signflip_holm_p_between_0.04_and_0.06", "preliminary_sf_mc_onlysf_onlymc"], sum_rows)
    C.csv("stats_c19_disagree.csv", ["prompt", "task_set", "model_a", "model_b", "diff_pp", "ci95", "p_signflip",
                                     "p_signflip_holm", "majority_a_only_against_b_only", "p_mcnemar", "p_mcnemar_holm",
                                     "separated_by"], dis_rows)
    A("Pairs of the 171 with a Holm-adjusted p below 0.05. The last column is the preliminary value of the "
      "specification (sign-flip, McNemar, sign-flip only, McNemar only).")
    A("")
    C.tab(["prompt", "task set", "tasks", "sign-flip, Holm", "McNemar on majority, Holm", "sign-flip only",
           "McNemar only", "sign-flip, uncorrected", "McNemar, uncorrected", "95% interval excludes zero",
           "sign-flip Holm p between 0.04 and 0.06", "preliminary"], sum_rows)
    A("Pairs on which the two tests disagree after Holm correction. `difference` is the mean pass rate of the "
      "first model minus that of the second, in points. The full list of pairs is in `stats_c19_pairs.csv`.")
    A("")
    C.tab(["prompt", "task set", "model A", "model B", "difference", "95% interval", "p sign-flip", "Holm",
           "majority: A only against B only", "p McNemar", "Holm", "separated by"], dis_rows)
    e = res[("std", "all")][4]
    C.num(19, "pairs whose uncorrected 95% task interval of the mean difference excludes zero (all 386, std)", e, "pairs",
          "19 panel models, std prompt, 386 tasks, 2,000 draws", "stats_c19_summary.csv, ci95_excludes_zero", "153",
          "" if e == 153 else "differs from preliminary (other seed)")

    # ------------------------------------------------------------ equal number of tasks
    A("### 1.1 Counts at an equal number of tasks (RQ4.1), standard prompt")
    A("")
    A(f"Each set is reduced to the same number of tasks at random, without replacement, {NSUB} times. The subsets are "
      "those of `r3_stats_extra.py` section 9 (generator seed 4100, same order of draws), so the McNemar column "
      "reproduces the values in the manuscript and both tests are computed on the same subsets. Values are the "
      "mean, the 2.5th to 97.5th percentile and the range. A single value means that the whole set was used.")
    A("")
    Kstd = K["std"]
    majstd = Kstd >= 3
    i1, i2 = np.where(D.v1)[0], np.where(D.v2)[0]
    rng = np.random.default_rng(4100)
    rows, eq = [], {}
    for n_tasks in (50, 100, 185):
        for name, pool in (("v1", i1), ("v2", i2)):
            subs = [pool] if n_tasks == len(pool) else [rng.choice(pool, size=n_tasks, replace=False) for _ in range(NSUB)]
            mc = np.array([n_sep(mcnemar_pairs(majstd[:, c], pairs)) for c in subs])
            sf = np.array([n_sep(signflip_pairs(Kstd[:, c], pairs)) for c in subs])
            eq[(name, n_tasks)] = (mc, sf)
            rows.append([name, n_tasks, len(subs), summ(sf), summ(mc), f"{np.mean(sf - mc):+.1f}",
                         f"{mc.mean():.2f}", f"{sf.mean():.2f}"])
    C.tab(["task set", "tasks used", "subsets", "sign-flip, Holm", "McNemar on majority, Holm",
           "mean difference of the counts"], [r[:6] for r in rows])
    C.csv("stats_c19_equal_size.csv", ["task_set", "tasks_used", "subsets", "signflip_summary", "mcnemar_summary",
                                       "mean_difference", "mcnemar_mean", "signflip_mean"], rows)
    mc, sf = eq[("v2", 185)]
    C.check("v2 reduced to 185 tasks, McNemar pairs, mean (2.5 to 97.5)", "131 (129 to 134)",
            f"{mc.mean():.1f} ({np.percentile(mc, 2.5):.0f} to {np.percentile(mc, 97.5):.0f})",
            round(mc.mean()) == 131 and (np.percentile(mc, 2.5), np.percentile(mc, 97.5)) == (129, 134),
            "the article text")
    C.check("50 tasks, McNemar pairs, v1 and v2 means", "33 and 80",
            f"{eq[('v1', 50)][0].mean():.1f} and {eq[('v2', 50)][0].mean():.1f}",
            round(eq[("v1", 50)][0].mean()) == 33 and round(eq[("v2", 50)][0].mean()) == 80, "the article text")
    for (name, n_tasks), (mc, sf) in eq.items():
        prelim = {("v1", 50): "39", ("v2", 50): "96", ("v1", 100): "86", ("v2", 100): "126", ("v1", 185): "107 (D), 108 (SPEC)",
                  ("v2", 185): "141"}[(name, n_tasks)]
        C.num(19, f"pairs separated by {name} at {n_tasks} tasks, exact sign-flip, Holm, mean over subsets",
              f"{sf.mean():.1f}" if len(sf) > 1 else int(sf[0]), "pairs",
              f"19 panel models, std prompt, {len(sf)} subset(s) of {n_tasks} {name} tasks",
              "stats_c19_equal_size.csv, signflip_summary", prelim,
              "the preliminary subset counts used a normal approximation and other subsets" if len(sf) > 1 else "")
        C.num(19, f"pairs separated by {name} at {n_tasks} tasks, McNemar on majority, Holm, mean over subsets",
              f"{mc.mean():.1f}" if len(mc) > 1 else int(mc[0]), "pairs",
              f"19 panel models, std prompt, {len(mc)} subset(s) of {n_tasks} {name} tasks",
              "stats_c19_equal_size.csv, mcnemar_summary",
              {("v1", 50): "33", ("v2", 50): "81 (D), 80 (manuscript)", ("v1", 100): "79", ("v2", 100): "114", ("v1", 185): "100",
               ("v2", 185): "131"}[(name, n_tasks)])

    within = D.tier[pairs[:, 0]] == D.tier[pairs[:, 1]]
    wp = pairs[within]
    rows = []
    for sname, mask in D.sets.items():
        mc = n_sep(mcnemar_pairs(majstd[:, mask], wp))
        sf = n_sep(signflip_pairs(Kstd[:, mask], wp))
        rows.append([sname, int(mask.sum()), len(wp), sf, mc])
        if sname != "all":
            C.num(19, f"same-tier pairs (of {len(wp)}) separated by {sname}, sign-flip / McNemar, Holm over these pairs",
                  f"{sf} / {mc}", "pairs", f"{len(wp)} same-tier pairs of panel models, std prompt, all {sname} tasks",
                  "stats.md section 1.1", {"v1": "24 / 17", "v2": "38 / 35"}[sname])
    A(f"Pairs of models in the same size tier ({len(wp)} pairs, Holm over these pairs, all tasks of each set):")
    A("")
    C.tab(["task set", "tasks", "pairs", "sign-flip, Holm", "McNemar on majority, Holm"], rows)
    C.check("same-tier pairs, McNemar, v1 and v2", "17 and 35", f"{rows[1][4]} and {rows[2][4]}",
            (rows[1][4], rows[2][4]) == (17, 35), "the article text")

    # ------------------------------------------------------------ other counts of pairs in the manuscript
    A("### 1.2 Other counts of separated pairs that the manuscript quotes, under both tests")
    A("")
    rows = []
    # (a) tasks whose public tests fit into the 80 lines shown at the first call
    nl = {}
    for t in D.tasks:
        fs = sorted((ROOT / "tasks" / "python" / t / "tests_public").glob("test_*.py"))
        if len(fs) != 1:
            raise SystemExit(f"expected one public test file for {t}")
        nl[t] = len(fs[0].read_text(encoding="utf-8").splitlines())
    long = np.array([nl[t] > 80 for t in D.tasks])
    fit1, fit2 = np.where(~long & D.v1)[0], np.where(~long & D.v2)[0]
    rng = np.random.default_rng(SEED + 120)
    subs = [rng.choice(fit1, size=len(fit2), replace=False) for _ in range(NSUB)]
    mc = np.array([n_sep(mcnemar_pairs(majstd[:, c], pairs)) for c in subs])
    sf = np.array([n_sep(signflip_pairs(Kstd[:, c], pairs)) for c in subs])
    a_mc, a_sf = n_sep(mcnemar_pairs(majstd[:, fit2], pairs)), n_sep(signflip_pairs(Kstd[:, fit2], pairs))
    rows.append([f"v2 tasks with public tests of at most 80 lines ({len(fit2)})", a_sf, a_mc, "124 (line 2450)"])
    rows.append([f"v1 tasks with public tests of at most 80 lines ({len(fit1)}), reduced to {len(fit2)}, {NSUB} subsets (seed {SEED} + 120)",
                 summ(sf), summ(mc), "92 on average (line 2450)"])
    C.check("v2 tasks whose public tests fit, McNemar pairs", 124, a_mc, a_mc == 124, "the article text")
    C.check("v1 fitting tasks reduced to 139, McNemar pairs, mean (other seed than the preliminary script)", 92,
            f"{mc.mean():.1f}", "yes after rounding" if round(mc.mean()) == 92 else False, "the article text")
    C.num(19, "pairs separated by the 139 v2 tasks whose public tests fit, sign-flip / McNemar", f"{a_sf} / {a_mc}", "pairs",
          "19 panel models, std prompt, 139 v2 tasks", "stats.md section 1.2", "McNemar 124 (manuscript)")
    C.num(19, "pairs separated by v1 fitting tasks reduced to 139, mean, sign-flip / McNemar", f"{sf.mean():.1f} / {mc.mean():.1f}",
          "pairs", f"19 panel models, std prompt, {NSUB} subsets of 139 of 183 v1 tasks", "stats.md section 1.2",
          "McNemar 91.8 (preliminary script r2a.py, other seed)")
    # (b) v2 tasks changed after the pilot; the list is the stored output of the git command (see changed_paths)
    out = changed_paths()
    changed = {p.split("/")[2] for p in out if p.count("/") >= 3}
    cix = np.array([D.tidx[t] for t in D.tasks if D.v2[D.tidx[t]] and t in changed])
    uix = np.array([D.tidx[t] for t in D.tasks if D.v2[D.tidx[t]] and t not in changed])
    rng = np.random.default_rng(SEED + 121)
    subs = [rng.choice(cix, size=len(uix), replace=False) for _ in range(NSUB)]
    mc = np.array([n_sep(mcnemar_pairs(majstd[:, c], pairs)) for c in subs])
    sf = np.array([n_sep(signflip_pairs(Kstd[:, c], pairs)) for c in subs])
    u_mc, u_sf = n_sep(mcnemar_pairs(majstd[:, uix], pairs)), n_sep(signflip_pairs(Kstd[:, uix], pairs))
    rows.append([f"v2 tasks not changed after the pilot ({len(uix)})", u_sf, u_mc, "100 (line 2463)"])
    rows.append([f"v2 tasks changed after the pilot ({len(cix)}), reduced to {len(uix)}, {NSUB} subsets (seed {SEED} + 121)",
                 summ(sf), summ(mc), "89 on average (line 2464)"])
    C.check("v2 tasks changed after the pilot / unchanged", "134 / 67", f"{len(cix)} / {len(uix)}",
            (len(cix), len(uix)) == (134, 67), "the article text")
    C.check("unchanged v2 tasks, McNemar pairs", 100, u_mc, u_mc == 100, "the article text")
    C.check("changed v2 tasks reduced to 67, McNemar pairs, mean (other seed than the preliminary script)", 89,
            f"{mc.mean():.1f}", "yes after rounding" if round(mc.mean()) == 89 else False, "the article text")
    C.num(19, "pairs separated by the 67 unchanged v2 tasks, sign-flip / McNemar", f"{u_sf} / {u_mc}", "pairs",
          "19 panel models, std prompt, 67 v2 tasks", "stats.md section 1.2", "McNemar 100 (manuscript)")
    C.num(19, "pairs separated by changed v2 tasks reduced to 67, mean, sign-flip / McNemar",
          f"{sf.mean():.1f} / {mc.mean():.1f}", "pairs", f"19 panel models, std prompt, {NSUB} subsets of 67 of 134 v2 tasks",
          "stats.md section 1.2", "McNemar 88.8 (preliminary script r2a.py, other seed)")
    # (c) the two models replaced by their later runs with the lenient extraction rule
    len_runs = D.load_lenient()
    Kl = Kstd.copy()
    for s in ("qwen36-35b", "ministral-14b"):
        Kl[panel.index(s)] = len_runs[(s, "std")].sum(axis=0)
    l_mc, l_sf = n_sep(mcnemar_pairs(Kl >= 3, pairs)), n_sep(signflip_pairs(Kl, pairs))
    rows.append(["all 386 tasks, Qwen3.6 35B and Ministral 14B replaced by their later runs with the lenient rule",
                 l_sf, l_mc, "140 (line 1996)"])
    C.check("pairs with the two models replaced by the later runs, McNemar", 140, l_mc, l_mc == 140, "the article text")
    C.num(19, "pairs separated when two models are replaced by their later runs (lenient rule), sign-flip / McNemar",
          f"{l_sf} / {l_mc}", "pairs", "19 panel models, std prompt, 386 tasks, 5 repetitions", "stats.md section 1.2",
          "McNemar 140 (manuscript)")
    C.tab(["tasks", "sign-flip, Holm", "McNemar on majority, Holm", "manuscript (McNemar)"], rows)

    # ------------------------------------------------------------ budget table, pair column
    A("### 1.3 Pairs separated with k of the five repetitions (Table `tab:budget`, last column)")
    A("")
    A("All subsets of k repetitions, the same repetitions for every model. The McNemar count uses the majority of "
      "the k outcomes and is defined for an odd k. The sign-flip test uses the difference of the numbers of passes "
      "over the k repetitions and is defined for every k. At k = 1 the two tests are the same test. The other "
      "columns of the table are recomputed here as well. This part reproduces the preliminary script `r2a.py`, which "
      "is not tracked.")
    A("")
    F5 = D.stack("F", "std")
    S = F5.mean(axis=2)                                   # model x repetition pass rate
    full = S.mean(axis=1)
    rows, crow = [], []
    ref = {1: ("0.976 (0.974)", "1.58 (2.49)", "137.4 (135)"), 2: ("0.990 (0.977)", "0.96 (1.17)", ""),
           3: ("0.995 (0.988)", "0.64 (0.78)", "138.6 (136)"), 4: ("", "", ""), 5: ("1", "0", "138")}
    for k in (1, 2, 3, 4, 5):
        taus, devs, mcs, sfs = [], [], [], []
        for sub in combinations(range(5), k):
            est = S[:, list(sub)].mean(axis=1)
            taus.append(tau_b(est, full))
            devs.append(100 * np.max(np.abs(est - full)))
            Kk = F5[:, list(sub), :].sum(axis=1)
            sfs.append(n_sep(signflip_pairs(Kk, pairs)))
            if k % 2 == 1:
                mcs.append(n_sep(mcnemar_pairs(Kk >= (k + 1) // 2, pairs)))
        t_ = f"{np.mean(taus):.3f} ({np.min(taus):.3f})"
        d_ = f"{np.mean(devs):.2f} ({np.max(devs):.2f})"
        m_ = f"{np.mean(mcs):.1f} ({min(mcs)})" if mcs else ""
        s_ = f"{np.mean(sfs):.1f} ({min(sfs)} to {max(sfs)})"
        rows.append([k, len(taus), t_, d_, m_, s_, " | ".join(ref[k])])
        crow.append([k, len(taus), f"{np.mean(taus):.4f}", f"{np.min(taus):.4f}", f"{np.mean(devs):.3f}", f"{np.max(devs):.3f}",
                     f"{np.mean(mcs):.2f}" if mcs else "", min(mcs) if mcs else "", max(mcs) if mcs else "",
                     f"{np.mean(sfs):.2f}", min(sfs), max(sfs)])
        if k in (1, 2, 3):
            ok = t_ == ref[k][0] and d_ == ref[k][1] and (not mcs or m_ == ref[k][2])
            C.check(f"Table tab:budget, k = {k}: tau-b, deviation, pairs", " | ".join(ref[k]), f"{t_} | {d_} | {m_}", ok,
                    "the article text")
        C.num(21, f"pairs separated with k = {k} repetitions, exact sign-flip, mean (lowest to highest subset)", s_, "pairs",
              f"19 panel models, std prompt, 386 tasks, all {len(taus)} subsets of {k} repetitions",
              "stats_c19_budget.csv, signflip_mean", "" if k != 5 else "144")
        if mcs:
            C.num(21, f"pairs separated with k = {k} repetitions, McNemar on majority, mean (lowest subset)", m_, "pairs",
                  f"19 panel models, std prompt, 386 tasks, all {len(taus)} subsets", "stats_c19_budget.csv, mcnemar_mean",
                  ref[k][2])
    C.tab(["k", "subsets", "tau-b with five, mean (lowest)", "largest deviation, mean (worst)",
           "pairs, McNemar on majority, mean (lowest)", "pairs, sign-flip, mean (range)",
           "manuscript: tau-b, deviation, pairs"], rows)
    C.csv("stats_c19_budget.csv", ["k", "subsets", "tau_mean", "tau_min", "deviation_mean", "deviation_max",
                                   "mcnemar_mean", "mcnemar_min", "mcnemar_max", "signflip_mean", "signflip_min",
                                   "signflip_max"], crow)

    # ------------------------------------------------------------ quoted p values
    quoted_p(D, C, K, len_runs)


def quoted_p(D: Data, C: Ctx, K: dict, len_runs: dict) -> None:
    """Every p value that the manuscript prints for a difference between two pass rates, under both tests."""
    A = C.A
    A("### 1.4 The p values that the manuscript prints for a difference between two pass rates")
    A("")
    A("Each value is recomputed with the exact McNemar test on the majority outcome and with the exact sign-flip "
      "test on the per-task differences. `stored sign-flip` is the Monte Carlo value with 10,000 permutations from "
      "`r3_stats_extra.py`. The source column names where the article prints the value.")
    A("")
    F, slugs = D.F, D.slugs
    # prompt contrast, 26 models
    stored_eq = {r["model"]: r for r in csv.DictReader(open(R3 / "r3_prompt_equivalence.csv", encoding="utf-8"))}
    stored_mc = {r["model"]: r for r in csv.DictReader(open(R3 / "r3_prompt_effect.csv", encoding="utf-8"))}
    rows = []
    fam_out = {}
    for fam_name, fam in (("panel", D.panel), ("bridge", D.bridge)):
        res = []
        for s in fam:
            ks, kc = F[s]["std"].sum(axis=0), F[s]["sec"].sum(axis=0)
            n_std, n_sec, pm = mcnemar_counts(ks >= 3, kc >= 3)
            res.append([s, 100 * (kc - ks).mean() / 5, n_std, n_sec, pm, signflip_exact(kc - ks)])
        hm, hs = holm([r[4] for r in res]), holm([r[5] for r in res])
        fam_out[fam_name] = (int(np.sum(hm < 0.05)), int(np.sum(hs < 0.05)))
        for r, a, b in zip(res, hm, hs):
            rows.append([r[0], fam_name, f"{r[1]:.2f}", r[2], r[3], f"{r[4]:.6f}", f"{a:.6f}", f"{r[5]:.6g}", f"{b:.6g}",
                         stored_eq[r[0]]["p_signflip"], stored_eq[r[0]]["p_holm"], stored_mc[r[0]]["p_holm"]])
    C.csv("stats_c19_prompt.csv", ["model", "family", "diff_pp_secure_minus_standard", "majority_standard_only",
                                   "majority_secure_only", "p_mcnemar", "p_mcnemar_holm", "p_signflip_exact",
                                   "p_signflip_exact_holm", "stored_p_signflip_10000", "stored_p_signflip_holm",
                                   "stored_p_mcnemar_holm"], rows)
    worst = max(abs(float(r[6]) - float(r[11])) for r in rows)
    C.check("McNemar Holm p of the prompt contrast, 26 models, against r3_prompt_effect.csv", "0", f"largest difference {worst:.1e}",
            worst < 1e-5, "reports/r3/r3_prompt_effect.csv")
    q = next(r for r in rows if r[0] == "qwen36-35b")
    A("Prompt contrast (secure minus standard), all 386 tasks, Holm over the 19 panel models and separately over "
      "the 7 conference models. Rows with an unadjusted p below 0.05 in either test:")
    A("")
    C.tab(["model", "family", "difference", "majority: standard only", "secure only", "p McNemar", "Holm",
           "p sign-flip exact", "Holm", "stored sign-flip", "stored Holm"],
          [r[:11] for r in rows if float(r[5]) < 0.05 or float(r[7]) < 0.05])
    A(f"Models with a Holm-adjusted p below 0.05: panel {fam_out['panel'][0]} by McNemar and {fam_out['panel'][1]} by "
      f"the exact sign-flip test; conference models {fam_out['bridge'][0]} and {fam_out['bridge'][1]}. All 26 rows "
      "are in `stats_c19_prompt.csv`.")
    A("")

    # rerun against the conference run, 14 rows
    r2 = D.load_r2()
    v1_idx = np.where(D.v1)[0]
    stored_b = {(r["model"], r["prompt"]): r for r in csv.DictReader(open(R3 / "r3_bridge_equivalence.csv", encoding="utf-8"))}
    stored_bm = {(r["model"], r["prompt"]): r for r in csv.DictReader(open(R3 / "r3_bridge.csv", encoding="utf-8"))}
    res = []
    for s in D.bridge:
        for p in PROMPTS:
            B = F[s][p][:, v1_idx]
            a = r2[(s, p)]
            kb = B.sum(axis=0)
            n_r2, n_br, pm = mcnemar_counts(a, kb >= 3)
            res.append([s, p, 100 * (kb / 5 - a).mean(), n_r2, n_br, pm, signflip_exact(kb - 5 * a.astype(int))])
    hm, hs = holm([r[5] for r in res]), holm([r[6] for r in res])
    brows = [[r[0], r[1], f"{r[2]:.2f}", r[3], r[4], f"{r[5]:.6f}", f"{a:.6f}", f"{r[6]:.6g}", f"{b:.6g}",
              stored_b[(r[0], r[1])]["p_signflip"], stored_b[(r[0], r[1])]["p_holm"], stored_bm[(r[0], r[1])]["p_holm"]]
             for r, a, b in zip(res, hm, hs)]
    C.csv("stats_c19_bridge.csv", ["model", "prompt", "diff_pp_rerun_minus_conference", "conference_only_tasks",
                                   "rerun_majority_only_tasks", "p_mcnemar", "p_mcnemar_holm", "p_signflip_exact",
                                   "p_signflip_exact_holm", "stored_p_signflip_10000", "stored_p_signflip_holm",
                                   "stored_p_mcnemar_holm"], brows)
    g = next(r for r in brows if r[0] == "bridge-gemini25" and r[1] == "sec")
    A("Rerun of the conference models against the conference run, 185 published tasks, Holm over the 14 rows. "
      "The per-task difference is the number of passes in the five repetitions of the rerun minus five times the "
      "outcome of the single conference run. Rows with an unadjusted p below 0.10 in either test:")
    A("")
    C.tab(["model", "prompt", "difference", "conference only", "rerun only (majority)", "p McNemar", "Holm",
           "p sign-flip exact", "Holm", "stored sign-flip", "stored Holm"],
          [r[:11] for r in brows if float(r[5]) < 0.10 or float(r[7]) < 0.10])
    A(f"Rows with a Holm-adjusted p below 0.05: {int(np.sum(hm < 0.05))} by McNemar and {int(np.sum(hs < 0.05))} by the "
      "exact sign-flip test. All 14 rows are in `stats_c19_bridge.csv`.")
    A("")

    # later runs with the lenient extraction rule
    lrows = {}
    for j, s in enumerate(("qwen36-35b", "ministral-14b")):
        ks, kc = len_runs[(s, "std")].sum(axis=0), len_runs[(s, "sec")].sum(axis=0)
        n_std, n_sec, pm = mcnemar_counts(ks >= 3, kc >= 3)
        d = (kc - ks) / 5.0
        rng = np.random.default_rng(4100 + j)                     # as r3_sens_extract.py
        bm = d[rng.integers(0, len(d), size=(2000, len(d)))].mean(axis=1)
        lrows[s] = (100 * d.mean(), 100 * np.percentile(bm, 2.5), 100 * np.percentile(bm, 97.5), n_std, n_sec, pm,
                    signflip_exact(kc - ks))

    # tests with the model as the unit
    # differences as integer counts of cells, so that equal differences are exact ties
    dpan = np.array([int(F[s]["sec"].sum()) - int(F[s]["std"].sum()) for s in D.panel])
    p_w = float(stats.wilcoxon(dpan, method="approx").pvalue)
    p_w_exact = float(stats.wilcoxon(dpan, method="exact").pvalue)
    lower, higher = int(np.sum(dpan < 0)), int(np.sum(dpan > 0))
    p_sign = float(stats.binomtest(min(lower, higher), lower + higher, 0.5).pvalue)
    signs = 1.0 - 2.0 * ((np.arange(2 ** len(dpan))[:, None] >> np.arange(len(dpan))) & 1)
    p_rand = float(np.mean(np.abs(signs @ dpan) >= abs(dpan.sum()) - 1e-9))
    pm_ = {s: F[s]["std"].mean() for s in D.panel}
    tiers = {g: np.array([pm_[s] for s in D.panel if D.meta[s]["tier"] == g]) for g in ("large", "medium", "small")}
    p_ms = float(stats.mannwhitneyu(tiers["medium"], tiers["small"], alternative="two-sided", method="exact").pvalue)
    p_lm = float(stats.mannwhitneyu(tiers["large"], tiers["medium"], alternative="two-sided", method="exact").pvalue)

    lq, lm = lrows["qwen36-35b"], lrows["ministral-14b"]
    out = [
        ["1945", "Qwen3.6 35B, secure against standard, \"Holm-corrected p = 0.019\"",
         "McNemar on the majority outcome, Holm over 19", f"{q[5]} (Holm {q[6]})", f"{float(q[7]):.2e} (Holm {float(q[8]):.2e})",
         f"{q[9]} (Holm {q[10]})"],
        ["1973", "Qwen3.6 35B, later runs, 22 against 18 tasks, \"p = 0.64, unadjusted\"", "McNemar on the majority outcome, unadjusted",
         f"{lq[5]:.4f} ({lq[3]} against {lq[4]})", f"{lq[6]:.4f}", "none stored"],
        ["1987", "Ministral 14B, later runs, 29 against 20 tasks, \"p = 0.25, unadjusted\"", "McNemar on the majority outcome, unadjusted",
         f"{lm[5]:.4f} ({lm[3]} against {lm[4]})", f"{lm[6]:.4f}", "none stored"],
        ["2298", "Gemini 2.5 Flash, secure prompt, rerun against conference run, \"uncorrected p = 0.05\"",
         "sign-flip test on the per-task differences, 10,000 permutations, unadjusted. The text does not name the test",
         f"{g[5]} (Holm {g[6]})", f"{float(g[7]):.4f} (Holm {float(g[8]):.4f})", f"{g[9]} (Holm {g[10]})"],
        ["2290", "\"no difference is significant after Holm correction\" (14 rows, rerun against conference run)",
         "holds under both tests; the text does not name the test", f"{int(np.sum(hm < 0.05))} of 14 below 0.05 after Holm",
         f"{int(np.sum(hs < 0.05))} of 14 below 0.05 after Holm", "0 of 14"],
        ["2052", "\"No conference model differs after correction\" (prompt contrast, 7 models)",
         "holds under both tests; the text does not name the test", f"{fam_out['bridge'][0]} of 7", f"{fam_out['bridge'][1]} of 7", ""],
        ["1943", "\"One model shows a difference after correction\" (prompt contrast, 19 panel models)",
         "holds under both tests", f"{fam_out['panel'][0]} of 19", f"{fam_out['panel'][1]} of 19", ""],
        ["1900", "pooled prompt difference, \"Wilcoxon signed-rank test over models, p = 0.81\"",
         "Wilcoxon signed-rank test on the 19 model differences (model as the unit). Neither of the two task-level tests",
         "does not apply", "does not apply",
         f"recomputed {p_w:.4f} with the normal approximation, which SciPy uses because three pairs of differences are "
         f"tied in size; {p_w_exact:.4f} from the exact distribution with midranks"],
        ["1924", "\"A sign test on the eleven higher and eight lower models gives p = 0.65\"", "exact sign test, model as the unit",
         "does not apply", "does not apply", f"recomputed {p_sign:.4f} ({higher} higher, {lower} lower)"],
        ["1926", "\"A randomization test that flips the sign of the 19 model differences gives p = 0.90\"",
         "sign-flip test with the model as the unit", "does not apply", "does not apply",
         f"recomputed exactly over all 2^19 sign patterns: {p_rand:.4f}"],
        ["1736", "medium against small tier, \"exact Mann-Whitney test with models as the unit, p = 0.003\"",
         "exact Mann-Whitney test on model pass rates", "does not apply", "does not apply", f"recomputed {p_ms:.4f}"],
        ["1741", "large against medium tier, \"p = 0.21\"", "exact Mann-Whitney test on model pass rates", "does not apply",
         "does not apply", f"recomputed {p_lm:.4f}"],
        ["2009", "medium against small tier under the other treatments of path-only replies, \"p = 0.010\"",
         "exact Mann-Whitney test on model pass rates under another treatment", "does not apply", "does not apply",
         "not recomputed here"],
    ]
    C.tab(["line", "printed", "test behind the printed value", "McNemar on majority", "exact sign-flip on per-task differences",
           "stored sign-flip (10,000 permutations) or other"], out)
    C.csv("stats_c19_pvalues.csv", ["line", "printed", "test_behind_printed_value", "mcnemar_majority", "signflip_exact",
                                    "stored_or_other"], out)
    A(f"Later runs with the lenient rule, secure minus standard: Qwen3.6 35B {lq[0]:+.2f} points (95% interval "
      f"{lq[1]:+.1f} to {lq[2]:+.1f}), Ministral 14B {lm[0]:+.2f} points ({lm[1]:+.1f} to {lm[2]:+.1f}). The intervals "
      "use the seeds of `r3_sens_extract.py` (4100 and 4101).")
    A("")
    C.check("Qwen3.6 35B prompt contrast, McNemar Holm p", "0.019", q[6], f"{float(q[6]):.3f}" == "0.019", "the article text")
    C.check("later runs, McNemar p, Qwen3.6 35B and Ministral 14B", "0.64 and 0.25", f"{lq[5]:.3f} and {lm[5]:.3f}",
            (f"{lq[5]:.2f}", f"{lm[5]:.2f}") == ("0.64", "0.25") and (lq[3], lq[4], lm[3], lm[4]) == (22, 18, 29, 20),
            "the article text")
    C.check("later runs, difference and interval, Qwen3.6 35B", "-3.2 (-5.6 to -0.8)", f"{lq[0]:.1f} ({lq[1]:.1f} to {lq[2]:.1f})",
            (f"{lq[0]:.1f}", f"{lq[1]:.1f}", f"{lq[2]:.1f}") == ("-3.2", "-5.6", "-0.8"), "the article text")
    C.check("model-unit tests: Wilcoxon, sign test, randomization", "0.81, 0.65, 0.90", f"{p_w:.2f}, {p_sign:.2f}, {p_rand:.2f}",
            (f"{p_w:.2f}", f"{p_sign:.2f}", f"{p_rand:.2f}") == ("0.81", "0.65", "0.90"), "the article text")
    C.check("tier tests: medium against small, large against medium", "0.003, 0.21", f"{p_ms:.3f}, {p_lm:.2f}",
            (f"{p_ms:.3f}", f"{p_lm:.2f}") == ("0.003", "0.21"), "the article text")
    C.num(19, "Qwen3.6 35B, secure against standard: exact sign-flip p, unadjusted / Holm over 19",
          f"{float(q[7]):.2e} / {float(q[8]):.2e}", "p value", "Qwen3.6 35B, both prompts, 386 tasks, 5 repetitions",
          "stats_c19_prompt.csv, p_signflip_exact and p_signflip_exact_holm", "0.0019 (Monte Carlo, Holm)",
          "the Monte Carlo value was at its floor of 1/10,001; the exact value is smaller")
    C.num(19, "Qwen3.6 35B, secure against standard: McNemar p on majority, unadjusted / Holm over 19", f"{q[5]} / {q[6]}",
          "p value", "Qwen3.6 35B, both prompts, 386 tasks, majority of 5", "stats_c19_prompt.csv, p_mcnemar and p_mcnemar_holm",
          "0.019 (manuscript)")
    C.num(19, "Gemini 2.5 Flash, secure prompt, rerun against conference run: exact sign-flip p, unadjusted / Holm over 14",
          f"{float(g[7]):.4f} / {float(g[8]):.4f}", "p value", "185 published tasks, 5 rerun repetitions against 1 conference run",
          "stats_c19_bridge.csv, p_signflip_exact", "0.05039 / 0.70553 (Monte Carlo)")
    C.num(19, "Gemini 2.5 Flash, secure prompt, rerun against conference run: McNemar p, unadjusted / Holm over 14", f"{g[5]} / {g[6]}",
          "p value", "185 published tasks, rerun majority against conference run", "stats_c19_bridge.csv, p_mcnemar", "0.210")
    C.num(19, "later runs (lenient rule), Qwen3.6 35B, secure against standard: McNemar p / exact sign-flip p, unadjusted",
          f"{lq[5]:.4f} / {lq[6]:.4f}", "p value", "Qwen3.6 35B, later runs, 386 tasks, 5 repetitions", "stats_c19_pvalues.csv",
          "0.64 (manuscript, McNemar)")
    C.num(19, "later runs (lenient rule), Ministral 14B, secure against standard: McNemar p / exact sign-flip p, unadjusted",
          f"{lm[5]:.4f} / {lm[6]:.4f}", "p value", "Ministral 14B, later runs, 386 tasks, 5 repetitions", "stats_c19_pvalues.csv",
          "0.25 (manuscript, McNemar)")
    C.num(19, "panel models with a prompt difference after Holm: McNemar / exact sign-flip",
          f"{fam_out['panel'][0]} / {fam_out['panel'][1]}", "models", "19 panel models, 386 tasks", "stats_c19_prompt.csv", "1 / 1")
