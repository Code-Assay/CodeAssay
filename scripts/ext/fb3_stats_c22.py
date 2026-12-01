"""Item 22: one CodeAssay repetition against the single run on HumanEval+ and MBPP+, same test, equal task numbers."""
from __future__ import annotations

import json

import numpy as np

from fb3_stats_common import RUNS, SEED, Ctx, Data, holm, mcnemar_p, mcnemar_pairs, n_sep, signflip_pairs, tau_b

NSUB = 2000
DATASETS = [("humaneval", "HumanEval+"), ("mbpp", "MBPP+")]


def load_evalplus(ds: str, slugs: list[str]):
    """As scripts/ext/xb_stats.py: one graded sample per problem and model."""
    per, missing = {}, []
    for s in slugs:
        f = RUNS / "xb" / ds / s / "samples_eval_results.json"
        if not f.exists():
            missing.append(s)
            continue
        ev = json.load(open(f, encoding="utf-8"))["eval"]
        if any(len(v) != 1 for v in ev.values()):
            raise SystemExit(f"{ds} {s}: more than one sample for a problem")
        per[s] = {k: v[0] for k, v in ev.items()}
    if missing:
        return None, None, None, missing
    ids = sorted(set.intersection(*[set(p) for p in per.values()]))
    base = np.array([[per[s][t]["base_status"] == "pass" for t in ids] for s in slugs])
    plus = np.array([[per[s][t]["base_status"] == "pass" and per[s][t]["plus_status"] == "pass" for t in ids] for s in slugs])
    info = json.loads((RUNS / "xb" / ds / slugs[0] / "runinfo.json").read_text())
    return ids, base, plus, info


def spread(X: np.ndarray, pairs: np.ndarray) -> tuple[float, float, int, int, np.ndarray]:
    """X models x items boolean. (SD of the pass rates in points, mean share of items on which two models differ in %,
    items solved by all, items solved by none, SD of the paired difference per pair)."""
    rate = X.mean(axis=1)
    a, b = X[pairs[:, 0]], X[pairs[:, 1]]
    d = a.astype(float) - b.astype(float)
    return (100 * float(rate.std(ddof=1)), 100 * float(np.mean(a != b)), int(X.all(axis=0).sum()), int((~X).all(axis=0).sum()),
            d.std(axis=1, ddof=1))


def summ(v, d: int = 1) -> str:
    v = np.asarray(v, dtype=float)
    return f"{v.mean():.{d}f} ({np.percentile(v, 2.5):.{d if d > 1 else 0}f} to {np.percentile(v, 97.5):.{d if d > 1 else 0}f}; range {v.min():.{d if d > 1 else 0}f} to {v.max():.{d if d > 1 else 0}f})"


def run(D: Data, C: Ctx) -> None:
    A = C.A
    panel, pairs, T = D.panel, D.pairs, D.T
    A("## 4. Item 22. CodeAssay with one run against the single run on HumanEval+ and MBPP+")
    A("")
    xb = {}
    for ds, name in DATASETS:
        ids, base, plus, info = load_evalplus(ds, panel)
        if ids is None:
            raise SystemExit(f"{name}: no graded run for {info}")
        xb[name] = (ids, base, plus, info)
    he, mb = xb["HumanEval+"][2], xb["MBPP+"][2]
    i_he, i_mb = xb["HumanEval+"][3], xb["MBPP+"][3]
    A(f"Models. All {len(panel)} panel models have a graded run on both public benchmarks, so every comparison in this "
      f"section uses the same 19 models and the same 171 pairs as the rest of the analysis. HumanEval+ has "
      f"{he.shape[1]} problems and MBPP+ {mb.shape[1]} problems that are graded for every model. Each model answered "
      f"each problem once (EvalPlus {i_he['evalplus_version']}, repair step {i_he['repair_step']}, system message "
      f"{i_he['system_message']}, samples per problem {i_he['samples_per_problem']}). A problem counts as passed if "
      "it passes the original and the added tests. The conference models have no run on the public benchmarks and "
      "do not enter.")
    A("")
    A("Test. One binary outcome per model and item, exact two-sided test on the per-item differences, Holm over "
      "the 171 pairs within one set of items. With one outcome per model this exact sign-flip test is the exact "
      "McNemar test (section 1), so the public benchmarks and one CodeAssay repetition are compared with the same "
      "test. For CodeAssay the standard prompt is used, and one repetition means the same repetition index for all "
      "19 models. `initial` is the first program, before any feedback from the public tests. `final` is the program "
      "after at most one second call.")
    A("")
    C.check("panel models with a graded run on HumanEval+ and MBPP+", 19, f"{he.shape[0]} and {mb.shape[0]}", he.shape[0] == 19 and mb.shape[0] == 19,
            ".agent_runs/xb/")
    C.check("problems graded for every model, HumanEval+ and MBPP+", "164 and 378", f"{he.shape[1]} and {mb.shape[1]}",
            (he.shape[1], mb.shape[1]) == (164, 378), "the article text")

    F, I = D.stack("F", "std"), D.stack("I", "std")                    # model x rep x task
    out = {"final": F, "initial": I}

    def sep(X: np.ndarray) -> int:
        return n_sep(mcnemar_pairs(X, pairs))
    # ------------------------------------------------------------ whole sets
    n_he, n_mb = sep(he), sep(mb)
    n_heb, n_mbb = sep(xb["HumanEval+"][1]), sep(xb["MBPP+"][1])
    C.check("pairs separated by HumanEval+ and MBPP+", "53 and 67", f"{n_he} and {n_mb}", (n_he, n_mb) == (53, 67), "the article text")
    maj5 = n_sep(mcnemar_pairs(F.sum(axis=1) >= 3, pairs))
    sf5 = n_sep(signflip_pairs(F.sum(axis=1), pairs))
    C.check("pairs separated by CodeAssay, majority of five", 138, maj5, maj5 == 138, "the article text")
    full = {lab: [sep(Z[:, k, :]) for k in range(5)] for lab, Z in out.items()}
    sp = {lab: [spread(Z[:, k, :], pairs) for k in range(5)] for lab, Z in out.items()}
    sp_he, sp_mb = spread(he, pairs), spread(mb, pairs)
    C.check("Table tab:budget, pairs with one repetition, mean (lowest)", "137.4 (135)", f"{np.mean(full['final']):.1f} ({min(full['final'])})",
            f"{np.mean(full['final']):.1f} ({min(full['final'])})" == "137.4 (135)", "the article text")
    all5 = int(F.all(axis=(0, 1)).sum())
    C.check("items solved by every model: HumanEval+, MBPP+, CodeAssay in all five repetitions", "58 (35.4%), 121 (32.0%), 52 (13.5%)",
            f"{sp_he[2]} ({100 * sp_he[2] / 164:.1f}%), {sp_mb[2]} ({100 * sp_mb[2] / 378:.1f}%), {all5} ({100 * all5 / T:.1f}%)",
            (sp_he[2], sp_mb[2], all5) == (58, 121, 52), "the article text")
    C.check("items solved by no model: HumanEval+ and MBPP+", "4 and 40", f"{sp_he[3]} and {sp_mb[3]}", (sp_he[3], sp_mb[3]) == (4, 40),
            "the article text")
    r5 = F.mean(axis=(1, 2))
    t_he, t_mb, t_x = tau_b(r5, he.mean(axis=1)), tau_b(r5, mb.mean(axis=1)), tau_b(he.mean(axis=1), mb.mean(axis=1))
    C.check("Kendall tau-b of the five-run CodeAssay order with HumanEval+ and MBPP+, and between the two", "0.74, 0.49, 0.50",
            f"{t_he:.2f}, {t_mb:.2f}, {t_x:.2f}", (f"{t_he:.2f}", f"{t_mb:.2f}", f"{t_x:.2f}") == ("0.74", "0.49", "0.50"),
            "the article text")

    # ------------------------------------------------------------ subsets
    A(f"Equal task numbers. CodeAssay is reduced to 164 and to 378 tasks, and MBPP+ to 164 problems, by {NSUB} random "
      f"subsets without replacement (seeds {SEED} + 300 for CodeAssay at 164, + 301 at 378, + 302 for MBPP+). Each "
      "CodeAssay subset is used with each of the five repetitions and with both outcomes, so a CodeAssay value at a "
      f"reduced size summarizes {5 * NSUB} counts. Values are the mean, the 2.5th to 97.5th percentile and the range. "
      "The public counts at their full size are single values and have no range.")
    A("")
    sub_counts, sub_tau, sub_sd, rand_counts, sub_by_rep = {}, {}, {}, {}, {}
    ref_rate = {164: he.mean(axis=1), 378: mb.mean(axis=1)}
    for j, n in enumerate((164, 378)):
        rng = np.random.default_rng(SEED + 300 + j)
        subs = np.array([rng.choice(T, size=n, replace=False) for _ in range(NSUB)])
        pick = rng.integers(0, 5, size=(NSUB, len(panel)))            # for the variant with one repetition per model at random
        for lab, Z in out.items():
            cnt = np.empty((5, NSUB), dtype=int)
            tau = np.empty((5, NSUB))
            sd = np.empty((5, NSUB))
            for k in range(5):
                X = Z[:, k, :]
                a, b = X[pairs[:, 0]], X[pairs[:, 1]]
                n10, n01 = (a & ~b), (~a & b)
                for u in range(NSUB):
                    c = subs[u]
                    p = mcnemar_p(n10[:, c].sum(axis=1), n01[:, c].sum(axis=1))
                    cnt[k, u] = int(np.sum(holm(p) < 0.05))
                    rate = X[:, c].mean(axis=1)
                    tau[k, u] = tau_b(rate, ref_rate[n])
                    sd[k, u] = 100 * rate.std(ddof=1)
            rc = np.empty(NSUB, dtype=int)
            for u in range(NSUB):
                X = Z[np.arange(len(panel)), pick[u], :][:, subs[u]]
                rc[u] = sep(X)
            sub_counts[(lab, n)], sub_tau[(lab, n)], sub_sd[(lab, n)], rand_counts[(lab, n)] = cnt.ravel(), tau.ravel(), sd.ravel(), rc
            sub_by_rep[(lab, n)] = cnt.mean(axis=1)
    rng = np.random.default_rng(SEED + 302)
    mb164 = np.array([sep(mb[:, rng.choice(mb.shape[1], size=164, replace=False)]) for _ in range(NSUB)])
    rng = np.random.default_rng(SEED + 302)
    mb164_sd = np.array([100 * mb[:, rng.choice(mb.shape[1], size=164, replace=False)].mean(axis=1).std(ddof=1) for _ in range(NSUB)])

    def reps(v, d=0):
        v = np.asarray(v, dtype=float)
        return f"{v.mean():.1f} ({v.min():.{d}f} to {v.max():.{d}f} over the five repetitions)"
    rows, crows = [], []

    def add(bench, outcome, items, pairs_txt, sd_txt, disc_txt, note, raw):
        rows.append([bench, outcome, items, pairs_txt, sd_txt, disc_txt, note])
        crows.append([bench, outcome, items] + raw)
    for lab in ("initial", "final"):
        v = full[lab]
        sds, dis = [s[0] for s in sp[lab]], [s[1] for s in sp[lab]]
        add("CodeAssay", f"{lab} program, one repetition", 386, reps(v), reps(sds, 1), reps(dis, 1), "five values, one per repetition",
            [f"{np.mean(v):.2f}", min(v), max(v), "", "", f"{np.mean(sds):.2f}", f"{np.mean(dis):.2f}", " ".join(str(x) for x in v)])
    for n in (378, 164):
        for lab in ("initial", "final"):
            v = sub_counts[(lab, n)]
            add("CodeAssay", f"{lab} program, one repetition", n, summ(v), f"{sub_sd[(lab, n)].mean():.1f}", "",
                f"{NSUB} subsets times five repetitions; means of the five repetitions {sub_by_rep[(lab, n)].min():.1f} to {sub_by_rep[(lab, n)].max():.1f}",
                [f"{v.mean():.2f}", int(v.min()), int(v.max()), f"{np.percentile(v, 2.5):.0f}", f"{np.percentile(v, 97.5):.0f}",
                 f"{sub_sd[(lab, n)].mean():.2f}", "", " ".join(f"{x:.2f}" for x in sub_by_rep[(lab, n)])])
    add("HumanEval+", "one run", 164, str(n_he), f"{sp_he[0]:.1f}", f"{sp_he[1]:.1f}", "single value",
        [n_he, "", "", "", "", f"{sp_he[0]:.2f}", f"{sp_he[1]:.2f}", ""])
    add("MBPP+", "one run", 378, str(n_mb), f"{sp_mb[0]:.1f}", f"{sp_mb[1]:.1f}", "single value",
        [n_mb, "", "", "", "", f"{sp_mb[0]:.2f}", f"{sp_mb[1]:.2f}", ""])
    add("MBPP+", "one run", 164, summ(mb164), f"{mb164_sd.mean():.1f}", "", f"{NSUB} subsets",
        [f"{mb164.mean():.2f}", int(mb164.min()), int(mb164.max()), f"{np.percentile(mb164, 2.5):.0f}", f"{np.percentile(mb164, 97.5):.0f}",
         f"{mb164_sd.mean():.2f}", "", ""])
    sd5 = 100 * float(r5.std(ddof=1))
    add("CodeAssay, for reference", "final program, five repetitions, sign-flip test on per-task differences", 386, str(sf5), f"{sd5:.1f}", "",
        "section 1", [sf5, "", "", "", "", f"{sd5:.2f}", "", ""])
    add("CodeAssay, for reference", "final program, five repetitions, McNemar test on the majority outcome", 386, str(maj5), f"{sd5:.1f}", "",
        "as in the manuscript", [maj5, "", "", "", "", f"{sd5:.2f}", "", ""])
    C.tab(["benchmark", "outcome", "items", "pairs separated of 171", "SD of the 19 pass rates (points)",
           "items on which two models differ, mean over pairs (%)", "basis"], rows)
    C.csv("stats_c22_counts.csv", ["benchmark", "outcome", "items", "pairs_mean_or_value", "pairs_min", "pairs_max", "pairs_p2.5", "pairs_p97.5",
                                   "sd_pass_rates_points", "discordant_share_pct", "per_repetition"], crows)
    A(f"With the base tests only, HumanEval separates {n_heb} pairs and MBPP {n_mbb}.")
    A("")
    # variant of the specification: one repetition per model at random
    rows = [[lab, n, summ(rand_counts[(lab, n)])] for n in (164, 378) for lab in ("initial", "final")]
    A("The specification names a second design, in which each model contributes one repetition drawn at random for "
      f"each subset. On the same {NSUB} subsets this gives:")
    A("")
    C.tab(["outcome", "tasks", "pairs separated of 171"], rows)

    # per repetition
    prow = []
    for lab in ("initial", "final"):
        for k in range(5):
            s = sp[lab][k]
            prow.append([lab, k + 1, full[lab][k], f"{s[0]:.2f}", f"{s[1]:.2f}", s[2], s[3],
                         f"{sub_counts[(lab, 164)].reshape(5, NSUB)[k].mean():.2f}", f"{sub_counts[(lab, 378)].reshape(5, NSUB)[k].mean():.2f}",
                         f"{tau_b(out[lab][:, k, :].mean(axis=1), he.mean(axis=1)):.3f}", f"{tau_b(out[lab][:, k, :].mean(axis=1), mb.mean(axis=1)):.3f}"])
    A("Per repetition, CodeAssay, standard prompt:")
    A("")
    C.tab(["outcome", "repetition", "pairs at 386", "SD of pass rates", "discordant items (%)", "solved by all", "solved by none",
           "pairs at 164, mean", "pairs at 378, mean", "tau-b with HumanEval+", "tau-b with MBPP+"], prow)
    C.csv("stats_c22_per_rep.csv", ["outcome", "repetition", "pairs_386", "sd_pass_rates", "discordant_share_pct", "solved_by_all",
                                    "solved_by_none", "pairs_164_mean", "pairs_378_mean", "tau_b_humaneval_plus", "tau_b_mbpp_plus"], prow)

    # standard error of a pairwise difference at a common number of items
    rows = []
    for name, sdd in (("CodeAssay, initial, one repetition (mean of five)", np.mean([s[4] for s in sp["initial"]], axis=0)),
                      ("CodeAssay, final, one repetition (mean of five)", np.mean([s[4] for s in sp["final"]], axis=0)),
                      ("HumanEval+", sp_he[4]), ("MBPP+", sp_mb[4])):
        rows.append([name, f"{100 * np.median(sdd) / np.sqrt(164):.2f}", f"{100 * np.median(sdd) / np.sqrt(378):.2f}"])
    A("Standard error of the difference between two models in one run, at a common number of items: the SD over items of "
      "the paired difference, divided by the square root of the number of items. Median over the 171 pairs, in points.")
    A("")
    C.tab(["benchmark", "at 164 items", "at 378 items"], rows)
    C.csv("stats_c22_spread.csv", ["benchmark", "se_pair_difference_at_164_items", "se_pair_difference_at_378_items"], rows)

    # tau-b
    rows = []
    for lab, Z in out.items():
        rate5 = Z.mean(axis=(1, 2))
        for name, X, n in (("HumanEval+", he, 164), ("MBPP+", mb, 378)):
            one = [tau_b(Z[:, k, :].mean(axis=1), X.mean(axis=1)) for k in range(5)]
            st = sub_tau[(lab, n)]
            rows.append([lab, name, f"{tau_b(rate5, X.mean(axis=1)):.3f}", f"{np.mean(one):.3f} ({min(one):.3f} to {max(one):.3f})",
                         f"{st.mean():.3f} ({np.percentile(st, 2.5):.2f} to {np.percentile(st, 97.5):.2f}; range {st.min():.2f} to {st.max():.2f})", n])
    A("Kendall tau-b between the order of the 19 models on CodeAssay and on a public benchmark. `one repetition` is the "
      "mean and the range over the five repetitions at 386 tasks. The last column reduces CodeAssay to the size of the "
      f"public benchmark ({NSUB} subsets times five repetitions).")
    A("")
    C.tab(["CodeAssay outcome", "benchmark", "five-repetition mean", "one repetition, 386 tasks", "one repetition, CodeAssay at the size of the benchmark",
           "that size"], rows)
    C.csv("stats_c22_tau.csv", ["codeassay_outcome", "benchmark", "tau_b_five_repetition_mean", "tau_b_one_repetition_386", "tau_b_one_repetition_equal_size",
                                "equal_size"], rows)
    A(f"HumanEval+ with MBPP+: tau-b {t_x:.3f}.")
    A("")

    # ------------------------------------------------------------ numbers
    pre_full = {"final": "136, 135, 138, 138, 140, mean 137.4", "initial": "139, 138, 139, 134, 136, mean 137.2"}
    pre_sub = {("final", 164): "113.8 (107 to 122)", ("initial", 164): "113.1 (106 to 121)", ("final", 378): "137.1 (133 to 141)",
               ("initial", 378): "136.5 (133 to 140)"}
    for lab in ("initial", "final"):
        v = full[lab]
        C.num(22, f"pairs separated by one CodeAssay repetition at 386 tasks, {lab} program: the five values and their mean",
              f"{', '.join(str(x) for x in v)}, mean {np.mean(v):.1f}", "pairs", "19 panel models, std prompt, 386 tasks, repetitions 1 to 5",
              "stats_c22_per_rep.csv, pairs_386", pre_full[lab],
              "" if f"{', '.join(str(x) for x in v)}, mean {np.mean(v):.1f}" == pre_full[lab] else "differs from preliminary")
        for n in (164, 378):
            v = sub_counts[(lab, n)]
            C.num(22, f"pairs separated by one CodeAssay repetition at {n} tasks, {lab} program: mean (2.5 to 97.5; range)", summ(v), "pairs",
                  f"19 panel models, std prompt, {NSUB} subsets of {n} tasks times 5 repetitions", "stats_c22_counts.csv",
                  pre_sub[(lab, n)], "the preliminary value drew one repetition per model at random, 1,000 subsets")
            v = rand_counts[(lab, n)]
            C.num(22, f"same, with one repetition per model drawn at random (design of the specification), {lab} program, {n} tasks", summ(v), "pairs",
                  f"19 panel models, std prompt, {NSUB} subsets of {n} tasks", "stats.md section 4", pre_sub[(lab, n)])
    C.num(22, "pairs separated by HumanEval+ / MBPP+ (plus tests), one run", f"{n_he} / {n_mb}", "pairs", "19 panel models, 164 / 378 problems",
          "stats_c22_counts.csv", "53 / 67")
    C.num(22, "pairs separated by HumanEval / MBPP with the base tests only", f"{n_heb} / {n_mbb}", "pairs", "19 panel models, 164 / 378 problems",
          "stats.md section 4", "58 / 83")
    C.num(22, "pairs separated by MBPP+ reduced to 164 problems: mean (2.5 to 97.5; range)", summ(mb164), "pairs",
          f"19 panel models, {NSUB} subsets of 164 of 378 problems", "stats_c22_counts.csv", "30.4 (17 to 44)")
    for lab in ("initial", "final"):
        sds, dis = [s[0] for s in sp[lab]], [s[1] for s in sp[lab]]
        C.num(22, f"SD of the 19 pass rates in one CodeAssay repetition, {lab} program: mean (range over repetitions)",
              f"{np.mean(sds):.1f} ({min(sds):.1f} to {max(sds):.1f})", "points", "19 panel models, std prompt, 386 tasks", "stats_c22_per_rep.csv, sd_pass_rates",
              "18.9 (five-repetition mean, final)")
        C.num(22, f"share of tasks on which two models differ in one CodeAssay repetition, {lab} program: mean (range)",
              f"{np.mean(dis):.1f} ({min(dis):.1f} to {max(dis):.1f})", "%", "171 pairs, std prompt, 386 tasks", "stats_c22_per_rep.csv, discordant_share_pct",
              "29" if lab == "final" else "")
    C.num(22, "SD of the 19 pass rates, CodeAssay five-repetition mean / HumanEval+ / MBPP+", f"{sd5:.1f} / {sp_he[0]:.1f} / {sp_mb[0]:.1f}", "points",
          "19 panel models", "stats_c22_counts.csv, sd_pass_rates_points", "18.9 / 9.0 / 6.1")
    C.num(22, "share of items on which two models differ, HumanEval+ / MBPP+", f"{sp_he[1]:.1f} / {sp_mb[1]:.1f}", "%", "171 pairs, one run",
          "stats_c22_counts.csv, discordant_share_pct", "18 / 17")
    for lab in ("final", "initial"):
        al, no = [s[2] for s in sp[lab]], [s[3] for s in sp[lab]]
        C.num(22, f"tasks solved by every model / by no model in one CodeAssay repetition, {lab} program: range over repetitions",
              f"{min(al)} to {max(al)} ({100 * np.mean(al) / T:.1f}% on average) / {min(no)} to {max(no)}", "tasks", "19 panel models, std prompt, 386 tasks",
              "stats_c22_per_rep.csv", "61 to 65 (16.3%) / 18 to 25" if lab == "final" else "")
    pre_tau = {("final", "HumanEval+"): "0.71 to 0.74", ("final", "MBPP+"): "0.46 to 0.49", ("initial", "HumanEval+"): "0.70 to 0.74",
               ("initial", "MBPP+"): "0.47 to 0.52"}
    pre_taus = {("final", "HumanEval+"): "0.73 (0.68 to 0.78), one repetition per model at random", ("final", "MBPP+"): "0.47 (0.45 to 0.50)",
                ("initial", "HumanEval+"): "", ("initial", "MBPP+"): ""}
    for r in rows:
        C.num(22, f"tau-b of CodeAssay ({r[0]} program) with {r[1]}: five-repetition mean; one repetition, mean (range)", f"{r[2]}; {r[3]}", "tau-b",
              "19 panel models, std prompt, 386 tasks", "stats_c22_tau.csv", pre_tau[(r[0], r[1])])
        C.num(22, f"tau-b of CodeAssay ({r[0]} program, one repetition, reduced to {r[5]} tasks) with {r[1]}: mean (2.5 to 97.5; range)", r[4], "tau-b",
              f"19 panel models, std prompt, {NSUB} subsets times 5 repetitions", "stats_c22_tau.csv", pre_taus[(r[0], r[1])])
