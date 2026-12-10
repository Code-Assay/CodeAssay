"""Item 20: how five programs become one value per task, what the subsets hold, and whether the rule matters."""
from __future__ import annotations

import csv
import warnings
from decimal import ROUND_HALF_EVEN, Decimal
from fractions import Fraction

import numpy as np
from scipy import stats

from fb3_stats_common import PROMPTS, R3, Ctx, Data, holm

MEASURES = [("style_nonws_per100_lloc", "style, no whitespace codes"), ("style_per100_lloc", "style, all codes"),
            ("cc_mean", "mean complexity"), ("lloc", "logical lines")]
RULES = [("A", "mean over the passing repetitions; task enters with at least one pass under each prompt (as reported)"),
         ("B", "first passing repetition; task enters with at least one pass under each prompt"),
         ("C", "mean of the five repetitions; task enters only with five of five passes under both prompts")]


STYLE_COUNT = {"style_per100_lloc": "flake8_total", "style_nonws_per100_lloc": "flake8_nonws"}


def exact_value(r: dict, m: str) -> Fraction:
    """Exact value of measure m for the program of row r, from the whole numbers of the row.

    The measurement files store a measure with four decimals. Logical lines are a whole number. Mean
    complexity is the sum of the complexities of the blocks divided by the number of blocks (`cc_blocks`),
    so the sum is the stored mean times the number of blocks, rounded to a whole number. A style value is
    100 times a count of findings divided by the logical lines. The script stops if the fraction does not
    print as the stored value."""
    if m == "lloc":
        v = Fraction(int(r["lloc"]))
    elif m == "cc_mean":
        blocks = int(r["cc_blocks"])
        v = Fraction(int((Decimal(r["cc_mean"]) * blocks).to_integral_value(rounding=ROUND_HALF_EVEN)), blocks)
    else:
        v = Fraction(100 * int(r[STYLE_COUNT[m]]), int(r["lloc"]))
    if f"{float(v):.4f}" != f"{float(r[m]):.4f}":
        raise SystemExit(f"the exact value of {m} ({v}) does not print as the stored value {r[m]} ({r['run']}, {r['task']})")
    return v


def exact_task_values(E: np.ndarray, first: bool = False) -> np.ndarray:
    """E is (5, tasks) and holds a fraction or None. Per task the exact mean over the repetitions that hold a
    value, or with `first` the value of the first such repetition. None if no repetition holds a value."""
    out = np.empty(E.shape[1], dtype=object)
    for i in range(E.shape[1]):
        v = [x for x in E[:, i] if x is not None]
        out[i] = None if not v else (v[0] if first else sum(v, Fraction(0)) / len(v))
    return out


def tie_index(d) -> np.ndarray:
    """Whole numbers with the signs, the order and the ties of the differences d: 0 for a difference of zero,
    and for every other difference the position of its size among the distinct sizes, with its sign. A rank
    test gives the same result on these numbers as on the differences, since it uses only signs and ranks."""
    size = {v: k + 1 for k, v in enumerate(sorted({abs(v) for v in d if v != 0}))}
    return np.array([0 if v == 0 else (size[abs(v)] if v > 0 else -size[abs(v)]) for v in d], dtype=float)


def wilcoxon_pratt(x: np.ndarray, y: np.ndarray, xe: np.ndarray, ye: np.ndarray) -> dict:
    """Paired Wilcoxon signed-rank test (Pratt) with the matched-pairs rank-biserial correlation, as in
    scripts/rev_stats_v2.py `paired_wilcoxon`.

    x and y hold the task values as floats (NaN where a task has no value). They give the number of pairs,
    the mean and the median of the differences. xe and ye hold the same values as exact fractions (see
    `exact_task_values`). The zero differences and the ranks of the test are taken from the exact
    differences xe - ye, so that equal differences tie. A difference of two float means is not exact, and
    equal differences then come out as slightly different numbers that get different ranks."""
    ok = ~(np.isnan(x) | np.isnan(y))
    d = x[ok] - y[ok]
    n = len(d)
    out = {"n": n, "mean_diff": float(d.mean()) if n else float("nan"),
           "median_diff": float(np.median(d)) if n else float("nan"), "p": 1.0, "r_rb": 0.0}
    if any(v is None for v in xe[ok]) or any(v is None for v in ye[ok]):
        raise SystemExit("a task has a float value and no exact value")
    de = [a - b for a, b in zip(xe[ok], ye[ok])]
    if n == 0 or all(v == 0 for v in de):
        return out
    r = tie_index(de)
    out["p"] = float(stats.wilcoxon(r, zero_method="pratt").pvalue)
    ranks = stats.rankdata(np.abs(r))
    out["r_rb"] = float((ranks[r > 0].sum() - ranks[r < 0].sum()) / (n * (n + 1) / 2))
    return out


def nanmean0(V: np.ndarray) -> np.ndarray:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        return np.nanmean(V, axis=0)


def first_valid(V: np.ndarray) -> np.ndarray:
    """Value of the first repetition that holds a value, per task. NaN if none."""
    ok = ~np.isnan(V)
    first = np.argmax(ok, axis=0)
    out = V[first, np.arange(V.shape[1])]
    out[~ok.any(axis=0)] = np.nan
    return out


def friedman(X: np.ndarray, E: np.ndarray) -> tuple[int, float, float, float]:
    """X task x model as floats, E the same values as exact fractions. (tasks, chi-square, p, Kendall's W).

    A task without a value for a model is left out. The ranks within a task come from the exact values, so
    that equal values of two models tie. The test gets whole numbers with the order and the ties of the
    exact values, since it uses only the ranks within a task."""
    E = E[~np.isnan(X).any(axis=1)]
    if any(v is None for v in E.ravel()):
        raise SystemExit("a task has a float value and no exact value")
    place = {v: k for k, v in enumerate(sorted(set(E.ravel())))}
    R = np.array([[place[v] for v in row] for row in E], dtype=float)
    fr = stats.friedmanchisquare(*[R[:, j] for j in range(R.shape[1])])
    return R.shape[0], float(fr.statistic), float(fr.pvalue), float(fr.statistic / (R.shape[0] * (R.shape[1] - 1)))


def run(D: Data, C: Ctx) -> None:
    A = C.A
    panel, bridge, slugs, T = D.panel, D.bridge, D.slugs, D.T
    A("## 2. Item 20. Code measures: from five programs to one value per task, and the subsets")
    A("")
    # ------------------------------------------------------------ data
    vals = {m: {(s, p): np.full((5, T), np.nan) for s in slugs for p in PROMPTS} for m, _ in MEASURES}
    exact = {m: {(s, p): np.full((5, T), None, dtype=object) for s in slugs for p in PROMPTS} for m, _ in MEASURES}
    n_rows = n_pass = n_pass_nomeasure = 0
    with open(R3 / "r3_quality.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_rows += 1
            if r["final_hidden_pass"] != "1":
                continue
            n_pass += 1
            k, i = int(r["rep"]) - 1, D.tidx[r["task"]]
            if D.F[r["model"]][r["prompt"]][k, i] != 1:
                raise SystemExit("r3_quality.csv and r3_cells.csv disagree on a passing cell")
            for m, _ in MEASURES:
                if r[m] != "":
                    vals[m][(r["model"], r["prompt"])][k, i] = float(r[m])
                    exact[m][(r["model"], r["prompt"])][k, i] = exact_value(r, m)
                elif m == "cc_mean":
                    n_pass_nomeasure += 1
    K = {(s, p): D.F[s][p].sum(axis=0) for s in slugs for p in PROMPTS}
    n_pass_cells = int(sum(K[k].sum() for k in K))
    A("The rule in `r3_stats_quality.py`, read from the code and reproduced here:")
    A("")
    A("- A program enters a style or complexity value only if it is the final program of a cell and passes the hidden tests.")
    A("- For one model, one prompt and one task, the value of a measure is the mean over the repetitions whose "
      "final program passes (one to five programs). A task with no passing program has no value.")
    A("- Comparison of models (RQ1.2): the tasks that every panel model passes in all five repetitions under the "
      "standard prompt. On these tasks every value is the mean of five programs. Friedman test with tasks as blocks "
      "and the 19 models as treatments, Kendall's W as effect size. The ranks within a task come from exact values, "
      "so that equal values of two models tie.")
    A("- Comparison of prompts (RQ2): per model, the tasks with a value under both prompts, which means at least one "
      "passing repetition under each prompt. Paired Wilcoxon signed-rank test (Pratt) over these tasks, Holm over "
      "the 19 panel models and separately over the 7 conference models, per measure.")
    A("- The static-analysis counts are taken over all final programs, passing or not, and are not tested.")
    A("")
    A(f"`r3_quality.csv` holds {n_rows} measured programs, of which {n_pass} pass the hidden tests. `r3_cells.csv` holds "
      f"{n_pass_cells} passing cells. Passing programs without a complexity value: {n_pass_nomeasure}.")
    A("")
    C.check("measured programs in r3_quality.csv", 100302, n_rows, n_rows == 100302, "the article text")

    def value(m: str, s: str, p: str, rule: str) -> np.ndarray:
        V = vals[m][(s, p)]
        return first_valid(V) if rule == "B" else nanmean0(V)

    def value_exact(m: str, s: str, p: str, rule: str) -> np.ndarray:
        return exact_task_values(exact[m][(s, p)], first=rule == "B")

    def task_mask(s: str, rule: str) -> np.ndarray:
        if rule == "C":
            return (K[(s, "std")] == 5) & (K[(s, "sec")] == 5)
        return (K[(s, "std")] >= 1) & (K[(s, "sec")] >= 1)

    # ------------------------------------------------------------ common sets
    kp = np.array([K[(s, "std")] for s in panel])
    kq = np.array([K[(s, "sec")] for s in panel])
    diff = kp.mean(axis=0) / 5.0                                  # panel pass rate per task, standard prompt
    sets = {"S52": ("every panel model passes in all five repetitions, standard prompt (as reported)", np.all(kp == 5, axis=0)),
            "S77": ("every panel model passes in at least one repetition, standard prompt", np.all(kp >= 1, axis=0)),
            "S30": ("every panel model passes in all five repetitions under both prompts", np.all(kp == 5, axis=0) & np.all(kq == 5, axis=0)),
            "S61": ("every panel model passes in at least one repetition under both prompts", np.all(kp >= 1, axis=0) & np.all(kq >= 1, axis=0))}
    A("### 2.1 Commonly solved tasks")
    A("")
    rows, crows = [], []
    for key, (lab, mask) in sets.items():
        bycat = [f"{c} {int((mask & (D.catv == c)).sum())}" for c in D.cats]
        rows.append([key, lab, int(mask.sum()), int((mask & D.v1).sum()), int((mask & D.v2).sum()),
                     f"{100 * diff[mask].mean():.1f}", f"{100 * diff[mask].min():.1f}", ", ".join(bycat)])
        crows.append([key, lab, int(mask.sum()), int((mask & D.v1).sum()), int((mask & D.v2).sum()),
                      f"{100 * diff[mask].mean():.2f}", f"{100 * diff[mask].min():.2f}"]
                     + [int((mask & (D.catv == c)).sum()) for c in D.cats])
    rows.append(["", "all v1 tasks, for comparison", int(D.v1.sum()), int(D.v1.sum()), 0, f"{100 * diff[D.v1].mean():.1f}",
                 f"{100 * diff[D.v1].min():.1f}", ", ".join(f"{c} {int((D.v1 & (D.catv == c)).sum())}" for c in D.cats)])
    rows.append(["", "all 386 tasks, for comparison", T, int(D.v1.sum()), int(D.v2.sum()), f"{100 * diff.mean():.1f}",
                 f"{100 * diff.min():.1f}", ", ".join(f"{c} {int((D.catv == c).sum())}" for c in D.cats)])
    C.tab(["set", "definition", "tasks", "v1", "v2", "panel pass rate of these tasks, standard prompt (%)",
           "lowest task (%)", "tasks by category"], rows)
    C.csv("stats_c20_common_sets.csv", ["set", "definition", "tasks", "v1", "v2", "panel_pass_pct", "lowest_task_pct"]
          + list(D.cats), crows)
    m52, m77 = sets["S52"][1], sets["S77"][1]
    top2 = sorted(((int((m52 & (D.catv == c)).sum()), c) for c in D.cats), reverse=True)[:2]
    C.check("commonly solved tasks (five of five), all v1", "52, all v1", f"{int(m52.sum())}, v1 {int((m52 & D.v1).sum())}",
            int(m52.sum()) == 52 and int((m52 & D.v1).sum()) == 52, "the article text")
    C.check("tasks passed by every panel model at least once", 77, int(m77.sum()), int(m77.sum()) == 77, "the article text")
    C.num(20, "commonly solved tasks (every panel model, five of five, standard prompt): tasks / of these v1", f"{int(m52.sum())} / {int((m52 & D.v1).sum())}",
          "tasks", "19 panel models, std prompt, 5 repetitions", "stats_c20_common_sets.csv, row S52", "52 / 52")
    C.num(20, "share of the 52 common tasks in the two largest categories",
          f"{top2[0][1]} {top2[0][0]} and {top2[1][1]} {top2[1][0]}, together {100 * (top2[0][0] + top2[1][0]) / m52.sum():.0f}%", "tasks",
          "52 common tasks", "stats_c20_common_sets.csv, row S52", "ADS 18, DPS 11, 56%")
    C.num(20, "tasks passed by every panel model in at least one repetition: tasks / v1 / v2",
          f"{int(m77.sum())} / {int((m77 & D.v1).sum())} / {int((m77 & D.v2).sum())}", "tasks", "19 panel models, std prompt",
          "stats_c20_common_sets.csv, row S77", "77 / 76 / 1")
    C.num(20, "panel pass rate of the 77 tasks, and of the least solved one", f"{100 * diff[m77].mean():.1f} / {100 * diff[m77].min():.1f}",
          "%", "19 panel models, std prompt, 77 tasks", "stats_c20_common_sets.csv, row S77", "98.7 / 89.5")

    # ------------------------------------------------------------ Friedman under the rules
    A("### 2.2 Comparison of models on common tasks (Friedman test, Kendall's W), by rule")
    A("")
    A("Standard prompt, 19 panel models. On the 52 tasks every model has five passing programs, so the first passing "
      "repetition is repetition 1. The third rule needs five of five passes under both prompts for every model, which "
      "leaves 30 tasks. The 77-task rows repeat the analysis of the preliminary script `g_quality_subsets.py`, which is "
      "not tracked.")
    A("")
    cases = [("S52", "A", "52 tasks, mean of the five programs (as reported)"), ("S52", "B", "52 tasks, first passing repetition (repetition 1)"),
             ("S30", "A", "30 tasks with five of five under both prompts, mean of the five programs"),
             ("S77", "A", "77 tasks, mean over the passing repetitions"), ("S77", "B", "77 tasks, first passing repetition")]
    rows, W = [], {}
    for m, lab in MEASURES[:3]:
        for key, rule, clab in cases:
            mask = sets[key][1]
            X = np.array([value(m, s, "std", rule)[mask] for s in panel]).T
            n, chi, p, w = friedman(X, np.array([value_exact(m, s, "std", rule)[mask] for s in panel], dtype=object).T)
            mu = np.nanmean(X, axis=0)
            W[(m, key, rule)] = w
            rows.append([lab, clab, n, f"{chi:.1f}", f"{p:.2e}", f"{w:.3f}", f"{panel[int(np.argmin(mu))]} {mu.min():.2f}",
                         f"{panel[int(np.argmax(mu))]} {mu.max():.2f}"])
    C.tab(["measure", "tasks and rule", "tasks", "Friedman chi-square (18 df)", "p", "Kendall's W", "lowest model mean",
           "highest model mean"], rows)
    C.csv("stats_c20_friedman.csv", ["measure", "tasks_and_rule", "tasks", "chi_square", "p", "kendall_w", "lowest_model_mean",
                                     "highest_model_mean"], rows)
    got = tuple(f"{W[(m, 'S52', 'A')]:.2f}" for m in ("style_per100_lloc", "style_nonws_per100_lloc", "cc_mean"))
    C.check("Kendall's W on the 52 tasks: style all codes, style without whitespace codes, complexity", "0.51, 0.17, 0.06",
            ", ".join(got), got == ("0.51", "0.17", "0.06"), "the article text")
    got = tuple(f"{W[(m, 'S77', 'A')]:.2f}" for m in ("style_per100_lloc", "style_nonws_per100_lloc", "cc_mean"))
    C.check("Kendall's W on the 77 tasks (preliminary script g_quality_subsets.py)", "0.54, 0.17, 0.07", ", ".join(got),
            got == ("0.54", "0.17", "0.07"), "the article text")
    for m, lab in MEASURES[:3]:
        C.num(20, f"Kendall's W, {lab}: 52 tasks mean of five / 52 tasks repetition 1 / 30 tasks / 77 tasks mean / 77 tasks first passing",
              " / ".join(f"{W[(m, k, r)]:.3f}" for k, r, _ in cases), "W", "19 panel models, std prompt",
              "stats_c20_friedman.csv, kendall_w",
              {"style_per100_lloc": "0.51 / 0.49 / n.a. / 0.54 / n.a.", "style_nonws_per100_lloc": "0.17 / 0.19 / n.a. / 0.17 / n.a.",
               "cc_mean": "0.06 / 0.06 / n.a. / 0.07 / n.a."}[m])

    # spread over the five programs of a cell on the common set
    rows = []
    for m, lab in MEASURES:
        X5 = np.array([vals[m][(s, "std")][:, m52] for s in panel])                 # model x rep x task
        ident = float(np.mean(X5.max(axis=1) == X5.min(axis=1)))
        within = float(np.mean(X5.std(axis=1, ddof=1)))
        between = float(np.mean(X5.mean(axis=1).std(axis=0, ddof=1)))
        rows.append([lab, f"{100 * ident:.1f}", f"{within:.2f}", f"{between:.2f}"])
    A("Spread of a measure over the five programs of one model on one task, on the 52 tasks, against the spread "
      "between the models:")
    A("")
    C.tab(["measure", "model-task combinations with five equal values (%)", "mean SD over the five programs",
           "mean SD between models"], rows)

    # ------------------------------------------------------------ per-model subsets of the prompt comparison
    A("### 2.3 The subset of each model in the comparison of prompts")
    A("")
    A("`tasks` is the number of tasks with at least one passing repetition under each prompt, which is the subset "
      "that the reported test uses. `five of five` is the number of tasks that pass in all repetitions under both "
      "prompts. `programs per task` is the mean number of passing programs behind a task value. `one program` counts "
      "the tasks whose value under at least one prompt rests on a single program.")
    A("")
    rows, crows = [], []
    for s in slugs:
        a, c = task_mask(s, "A"), task_mask(s, "C")
        ks, kc = K[(s, "std")], K[(s, "sec")]
        one = int(np.sum(a & ((ks == 1) | (kc == 1))))
        base = [s, D.meta[s]["tier"] if s in panel else "conference", int(a.sum()), int((a & D.v1).sum()), int((a & D.v2).sum()),
                f"{100 * (a & D.v1).sum() / a.sum():.1f}", int(c.sum()), f"{100 * (c & D.v1).sum() / c.sum():.1f}",
                f"{ks[a].mean():.2f}", f"{kc[a].mean():.2f}", one, f"{100 * diff[a].mean():.1f}"]
        rows.append(base)
        crows.append(base + [int((a & (D.catv == cc)).sum()) for cc in D.cats])
    C.tab(["model", "tier", "tasks", "v1", "v2", "v1 share (%)", "five of five", "v1 share of these (%)",
           "programs per task, standard", "secure", "one program", "panel pass rate of the subset (%)"], rows)
    C.csv("stats_c20_subsets.csv", ["model", "tier", "tasks_at_least_one_pass_both_prompts", "v1", "v2", "v1_share_pct",
                                    "tasks_five_of_five_both_prompts", "v1_share_of_five_of_five_pct",
                                    "passing_programs_per_task_std", "passing_programs_per_task_sec",
                                    "tasks_resting_on_one_program", "panel_pass_pct_of_subset"] + list(D.cats), crows)
    pn = [r for r in rows if r[0] in panel]
    lo, hi = min(pn, key=lambda r: r[2]), max(pn, key=lambda r: r[2])
    sh = [float(r[5]) for r in pn]
    ff = [r[6] for r in pn]
    C.num(20, "size of the prompt-comparison subset of a panel model, smallest and largest", f"{lo[2]} ({lo[0]}) to {hi[2]} ({hi[0]})",
          "tasks", "19 panel models, both prompts, tasks with at least one pass under each", "stats_c20_subsets.csv, column 3",
          "93 (Gemma 3 4B) to 339 (Qwen3.5 397B)")
    C.num(20, "share of v1 tasks in that subset, lowest and highest panel model", f"{min(sh):.1f} to {max(sh):.1f}", "%",
          "19 panel models", "stats_c20_subsets.csv, v1_share_pct", "52.8 to 97.8")
    sm = [float(r[5]) for r in pn if r[1] == "small"]
    C.num(20, "share of v1 tasks in that subset, small tier", f"{min(sm):.1f} to {max(sm):.1f}", "%", "5 small panel models",
          "stats_c20_subsets.csv, v1_share_pct", "74.5 to 97.8")
    C.num(20, "tasks with five of five passes under both prompts, lowest and highest panel model", f"{min(ff)} to {max(ff)}", "tasks",
          "19 panel models", "stats_c20_subsets.csv, tasks_five_of_five_both_prompts", "76 to 295")
    pp = [float(r[8]) for r in pn] + [float(r[9]) for r in pn]
    C.num(20, "mean number of passing programs behind a task value, range over panel models and prompts", f"{min(pp):.2f} to {max(pp):.2f}",
          "programs", "19 panel models, both prompts", "stats_c20_subsets.csv", "4.1 to 4.9")

    # ------------------------------------------------------------ prompt contrast under the rules
    A("### 2.4 Comparison of prompts under three rules (secure minus standard)")
    A("")
    for key, lab in RULES:
        A(f"- Rule {key}: {lab}.")
    A("")
    stored = {(r["measure"], r["model"]): r for r in csv.DictReader(open(R3 / "r3_quality_prompt.csv", encoding="utf-8"))}
    crows, srows = [], []
    res = {}
    for m, lab in (MEASURES[3], MEASURES[2], MEASURES[0]):
        for rule, _ in RULES:
            for fam_name, fam in (("panel", panel), ("conference", bridge)):
                out = []
                for s in fam:
                    mask = task_mask(s, rule)
                    x = np.where(mask, value(m, s, "sec", rule), np.nan)
                    y = np.where(mask, value(m, s, "std", rule), np.nan)
                    out.append(wilcoxon_pratt(x, y, value_exact(m, s, "sec", rule), value_exact(m, s, "std", rule)))
                adj = holm([w["p"] for w in out])
                for s, w, q in zip(fam, out, adj):
                    res[(m, rule, s)] = (w, q)
                    crows.append([m, rule, s, fam_name, w["n"], f"{w['mean_diff']:.4f}", f"{w['median_diff']:.4f}",
                                  f"{w['r_rb']:.4f}", f"{w['p']:.6g}", f"{q:.6g}"])
                d = np.array([w["mean_diff"] for w in out])
                sig = adj < 0.05
                ns = [w["n"] for w in out]
                srows.append([lab, rule, fam_name, f"{min(ns)} to {max(ns)}", int(np.sum(d > 0)), int(np.sum(d < 0)),
                              int(np.sum(sig)), int(np.sum(sig & (d > 0))), int(np.sum(sig & (d < 0))), f"{d.mean():+.2f}",
                              f"{d.min():+.2f}", f"{d.max():+.2f}"])
    three = (MEASURES[0], MEASURES[2], MEASURES[3])
    worst_p = max(abs(res[(m, "A", s)][1] - float(stored[(m, s)]["p_holm"])) for m, _ in three for s in slugs)
    worst_d = max(abs(res[(m, "A", s)][0]["mean_diff"] - float(stored[(m, s)]["mean_diff"])) for m, _ in three for s in slugs)
    same_n = all(res[(m, "A", s)][0]["n"] == int(stored[(m, s)]["tasks"]) for m, _ in three for s in slugs)
    C.check("rule A against reports/r3/r3_quality_prompt.csv (78 rows: tasks, mean difference, Holm p)", "equal",
            f"task counts equal: {same_n}; largest difference of the mean {worst_d:.1e}, of the Holm p {worst_p:.1e}",
            same_n and worst_d < 1e-4 and worst_p < 1e-5, "reports/r3/r3_quality_prompt.csv")
    A("The zero differences and the ranks of each test are taken from exact differences. A task value is a fraction of "
      "whole numbers (logical lines, findings, and the sum of the complexities of the blocks), so equal differences tie. "
      "`r3_stats_quality.py` uses the same function, and its file `r3_quality_prompt.csv` is compared with rule A in the "
      "check at the end of this report.")
    A("")
    C.tab(["measure", "rule", "family", "tasks per model", "models higher with secure", "lower", "Holm p < 0.05",
           "of these higher", "of these lower", "mean difference over models", "lowest", "highest"], srows)
    C.csv("stats_c20_rules.csv", ["measure", "rule", "family", "tasks_per_model", "models_higher_with_secure", "models_lower",
                                  "holm_p_below_0.05", "significant_higher", "significant_lower", "mean_difference_over_models",
                                  "lowest_model", "highest_model"], srows)
    C.csv("stats_c20_prompt_by_rule.csv", ["measure", "rule", "model", "family", "tasks", "mean_diff", "median_diff", "r_rb",
                                           "p", "p_holm"], crows)

    def srow(lab: str, rule: str, fam: str) -> list:
        return next(r for r in srows if r[0] == lab and r[1] == rule and r[2] == fam)
    a = srow("logical lines", "A", "panel")
    b = srow("mean complexity", "A", "panel")
    c = srow("style, no whitespace codes", "A", "panel")
    C.check("logical lines, panel: models higher with secure, mean difference", "19 of 19, +5.4", f"{a[4]} of 19, {a[9]}",
            a[4] == 19 and a[9] == "+5.43", "the article text")
    C.check("mean complexity, panel: models higher, mean difference", "17 of 19, +0.69", f"{b[4]} of 19, {b[9]}",
            b[4] == 17 and b[9] == "+0.69", "the article text")
    C.check("style findings, panel: models that rise and fall", "11 and 8", f"{c[4]} and {c[5]}", (c[4], c[5]) == (11, 8),
            "the article text")
    g = res[("lloc", "A", "bridge-gpt56sol")][0]["mean_diff"], res[("lloc", "A", "bridge-sonnet5")][0]["mean_diff"]
    C.check("logical lines, GPT-5.6-sol and Claude Sonnet 5", "+14.3 and +17.2", f"{g[0]:+.1f} and {g[1]:+.1f}",
            (f"{g[0]:+.1f}", f"{g[1]:+.1f}") == ("+14.3", "+17.2"), "the article text")
    prelim = {("logical lines", "A"): "19 / 19 / +5.43", ("logical lines", "B"): "19 / 19 / +5.49", ("logical lines", "C"): "19 / 19 / +5.51",
              ("mean complexity", "A"): "17 / 17 / +0.69", ("mean complexity", "B"): "16 / 16 / +0.71", ("mean complexity", "C"): "18 / 17 / +0.90",
              ("style, no whitespace codes", "A"): "11 / 12 / +1.69", ("style, no whitespace codes", "B"): "12 / 11 / +1.74",
              ("style, no whitespace codes", "C"): "10 / 11 / +1.82"}
    for lab in ("logical lines", "mean complexity", "style, no whitespace codes"):
        for rule, _ in RULES:
            r = srow(lab, rule, "panel")
            v = f"{r[4]} / {r[6]} / {r[9]}"
            C.num(20, f"{lab}, rule {rule}, panel: models higher with secure / Holm p < 0.05 / mean difference over models", v,
                  "models / models / units of the measure", f"19 panel models, both prompts, {r[3]} tasks per model",
                  "stats_c20_rules.csv", prelim[(lab, rule)], "" if v == prelim[(lab, rule)] else "differs from preliminary")
    # how many single models change their reading between the rules
    rows = []
    for m, lab in (MEASURES[3], MEASURES[2], MEASURES[0]):
        for rule in ("B", "C"):
            sign = sum(1 for s in panel if np.sign(res[(m, rule, s)][0]["mean_diff"]) != np.sign(res[(m, "A", s)][0]["mean_diff"]))
            dec = [s for s in panel if (res[(m, rule, s)][1] < 0.05) != (res[(m, "A", s)][1] < 0.05)]
            rows.append([lab, f"A against {rule}", sign, len(dec), ", ".join(dec)])
    A("Panel models whose result differs between the reported rule and another rule:")
    A("")
    C.tab(["measure", "rules", "models with another sign of the mean difference", "models with another Holm decision", "these models"], rows)
