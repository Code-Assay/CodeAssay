"""Code-quality section of reports/r3_stats.md (section 15), from reports/r3/r3_quality.csv.

Definitions follow the published r2 analysis (scripts/rev_stats_v2.py):
  style        flake8 violations per 100 logical lines, without the whitespace-only codes (primary)
               and with all codes
  complexity   raw mean cyclomatic complexity per program (primary), raw maximum (secondary)
  security     Bandit and Semgrep finding counts by severity, descriptive only, not tested
Quality is compared only on tasks that both sides of a comparison solved. The paired test is the
Wilcoxon signed-rank test with the Pratt convention and the matched-pairs rank-biserial
correlation computed under the same convention (`wilcoxon_pratt` in fb3_stats_c20.py, which
repeats `paired_wilcoxon` of the r2 script on exact values).

A program enters a quality value only if it passed the hidden tests. For one model, prompt and
task, the value is the mean over the repetitions that passed. The means and the tables use float
values. The Friedman test and the Wilcoxon test take their ranks from exact values (fractions of
the whole numbers of a row, see `exact_value` in fb3_stats_c20.py), so that equal values tie.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb3_stats_c20 import exact_task_values, exact_value, friedman, wilcoxon_pratt  # noqa: E402

MEASURES = [("style_nonws_per100_lloc", "style, no whitespace codes"), ("style_per100_lloc", "style, all codes"),
            ("cc_mean", "mean complexity"), ("cc_max", "maximum complexity"), ("lloc", "logical lines")]
RANKED = ("style_nonws_per100_lloc", "style_per100_lloc", "cc_mean", "lloc")      # measures that enter a rank test


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * pvals[i]))
        adj[i] = run
    return adj


def quality(c: dict) -> list[str]:
    path = ROOT / "reports" / "r3" / "r3_quality.csv"
    L: list[str] = []
    A = L.append
    A("## 15. Code quality (conference RQ1 and RQ2, revisited)")
    A("")
    if not path.exists():
        A("`reports/r3/r3_quality.csv` is missing. Run `scripts/ext/r3_quality.py` first.")
        A("")
        return L
    panel, bridge, slugs, meta = c["panel"], c["bridge"], c["slugs"], c["meta"]
    tasks, tidx, T, fin = c["tasks"], c["tidx"], c["T"], c["fin"]
    table, pct, fmt_p, write_csv = c["table"], c["pct"], c["fmt_p"], c["write_csv"]

    # sums over passing repetitions, per model, prompt, task
    acc = {m: {s: {p: np.zeros(T) for p in ("std", "sec")} for s in slugs} for m, _ in MEASURES}
    cnt = {m: {s: {p: np.zeros(T) for p in ("std", "sec")} for s in slugs} for m, _ in MEASURES}
    exact = {m: {s: {p: np.full((5, T), None, dtype=object) for p in ("std", "sec")} for s in slugs} for m in RANKED}
    sec_counts: dict[tuple[str, str], Counter] = defaultdict(Counter)
    bandit_tests: dict[str, Counter] = {"std": Counter(), "sec": Counter()}
    semgrep_rules: dict[str, Counter] = {"std": Counter(), "sec": Counter()}
    n_rows = 0
    n_noparse = 0
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_rows += 1
            s, p, i = r["model"], r["prompt"], tidx[r["task"]]
            n_noparse += r["parses"] != "1"
            k = sec_counts[(s, p)]
            k["programs"] += 1
            for col in ("bandit_high", "bandit_medium", "bandit_low", "semgrep_error", "semgrep_warning"):
                k[col] += int(r[col] or 0)
            k["with_bandit_medium_or_high"] += int(r["bandit_high"] or 0) + int(r["bandit_medium"] or 0) > 0
            if meta[s]["arm"] == "panel":
                for part in filter(None, r["bandit_tests"].split(";")):
                    code, n = part.rsplit(":", 1)
                    bandit_tests[p][code] += int(n)
                for part in filter(None, r["semgrep_rules"].split(";")):
                    code, n = part.rsplit(":", 1)
                    semgrep_rules[p][code.split(".")[-1]] += int(n)
            if r["final_hidden_pass"] != "1":
                continue
            for m, _ in MEASURES:
                if r[m] != "":
                    acc[m][s][p][i] += float(r[m])
                    cnt[m][s][p][i] += 1
                    if m in RANKED:
                        exact[m][s][p][int(r["rep"]) - 1, i] = exact_value(r, m)
    val = {m: {s: {p: np.where(cnt[m][s][p] > 0, acc[m][s][p] / np.maximum(1, cnt[m][s][p]), np.nan)
                   for p in ("std", "sec")} for s in slugs} for m, _ in MEASURES}
    val_exact = {m: {s: {p: exact_task_values(exact[m][s][p]) for p in ("std", "sec")} for s in slugs} for m in RANKED}

    A(f"Measured programs: {n_rows} (every graded cell that holds a program). Programs that do not parse as "
      f"Python: {n_noparse}. Style and complexity are reported for programs that pass the hidden tests. For one "
      "model, prompt and task the value is the mean over the passing repetitions.")
    A("")

    # 15.1 descriptive
    A("### 15.1 Per model, on the tasks each model solved")
    A("")
    A("The task sets differ between models, and a stronger model also solves harder tasks, so the rows are not "
      "comparable with each other. They describe each model's passing programs.")
    A("")
    rows, csv_rows = [], []
    for s in slugs:
        for p in ("std", "sec"):
            n = int(np.sum(~np.isnan(val["cc_mean"][s][p])))
            v = [np.nanmean(val[m][s][p]) for m, _ in MEASURES]
            csv_rows.append([s, meta[s]["group"], p, n] + [f"{x:.3f}" for x in v])
            rows.append([s, meta[s]["group"], p, n, f"{v[0]:.2f}", f"{v[1]:.2f}", f"{v[2]:.2f}", f"{v[3]:.2f}", f"{v[4]:.1f}"])
    write_csv("r3_quality_per_model.csv", ["model", "group", "prompt", "tasks_solved_at_least_once"] + [m for m, _ in MEASURES], csv_rows)
    A(table(["model", "group", "prompt", "tasks solved at least once"] + [lab for _, lab in MEASURES], rows))
    A("")

    # 15.2 common set
    common = np.all(np.array([fin[s]["std"].all(axis=0) for s in panel]), axis=0)
    common26 = np.all(np.array([fin[s][p].all(axis=0) for s in slugs for p in ("std", "sec")]), axis=0)
    A("### 15.2 Models compared on a common set of tasks, standard prompt")
    A("")
    A(f"The common set is the {int(common.sum())} tasks that every panel model passed in all five repetitions under the "
      f"standard prompt. All of them are published v1 tasks and they are the easiest tasks of the benchmark, so "
      f"the comparison says nothing about quality on harder tasks. ({int(common26.sum())} tasks are passed by all 26 "
      "models under both prompts in all repetitions.) The Friedman test compares the 19 models over these tasks; "
      "Kendall's W is its effect size.")
    A("")
    rows = []
    for m, lab in MEASURES[:3]:
        X = np.array([val[m][s]["std"][common] for s in panel]).T        # task x model
        E = np.array([val_exact[m][s]["std"][common] for s in panel], dtype=object).T
        n_tasks, chi, p_fr, w = friedman(X, E)
        X = X[~np.isnan(X).any(axis=1)]
        means = X.mean(axis=0)
        lo, hi = int(np.argmin(means)), int(np.argmax(means))
        rows.append([lab, n_tasks, f"{chi:.1f}", fmt_p(p_fr), f"{w:.3f}",
                     f"{panel[lo]} {means[lo]:.2f}", f"{panel[hi]} {means[hi]:.2f}"])
    A(table(["measure", "tasks", "Friedman chi-square (18 df)", "p", "Kendall's W", "lowest model mean", "highest model mean"], rows))
    A("")
    rows = []
    for s in panel:
        rows.append([s, meta[s]["tier"]] + [f"{np.nanmean(val[m][s]['std'][common]):.2f}" for m, _ in MEASURES[:3]]
                    + [f"{np.nanmean(val['lloc'][s]['std'][common]):.1f}"])
    A(table(["model", "tier", "style, no whitespace codes", "style, all codes", "mean complexity", "logical lines"], rows))
    A("")

    # 15.3 prompt effect
    A("### 15.3 Secure against standard prompt, within each model")
    A("")
    A("For each model, the tasks it solved at least once under both prompts. `difference` is the mean of secure "
      "minus standard. The test is the paired Wilcoxon signed-rank test (Pratt), with the matched-pairs "
      "rank-biserial correlation `r`. Holm correction is applied per measure over the 19 panel models and, "
      "separately, over the 7 bridge models.")
    A("")
    csv_rows = []
    out_rows = {s: [s, meta[s]["group"]] for s in slugs}
    summary = []
    for m, lab in (MEASURES[0], MEASURES[2], MEASURES[4]):
        for fam in (panel, bridge):
            res = []
            for s in fam:
                x, y = val[m][s]["sec"], val[m][s]["std"]
                w = wilcoxon_pratt(x, y, val_exact[m][s]["sec"], val_exact[m][s]["std"])
                res.append((s, w))
            adj = holm([w["p"] for _, w in res])
            for (s, w), q in zip(res, adj):
                csv_rows.append([m, s, meta[s]["group"], w["n"], f"{w['mean_diff']:.4f}", f"{w['median_diff']:.4f}",
                                 f"{w['r_rb']:.4f}", f"{w['p']:.6f}", f"{q:.6f}"])
                if m == MEASURES[0][0]:
                    out_rows[s].append(w["n"])
                out_rows[s] += [f"{w['mean_diff']:+.2f}", f"{w['r_rb']:+.2f}", fmt_p(q)]
            if fam is panel:
                d = [w["mean_diff"] for _, w in res]
                summary.append(f"{lab}: {sum(1 for x in d if x > 0)} of 19 panel models higher with the secure prompt, "
                               f"{sum(1 for q in adj if q < 0.05)} significant after Holm, mean difference over models {np.mean(d):+.2f}")
    write_csv("r3_quality_prompt.csv", ["measure", "model", "group", "tasks", "mean_diff", "median_diff", "r_rb",
                                        "p", "p_holm"], csv_rows)
    A(table(["model", "group", "tasks", "style: difference", "r", "p (Holm)", "complexity: difference", "r", "p (Holm)",
             "logical lines: difference", "r", "p (Holm)"], [out_rows[s] for s in slugs]))
    A("")
    for line in summary:
        A("- " + line + ".")
    A("")

    # 15.4 security, descriptive
    A("### 15.4 Static-analysis findings, descriptive")
    A("")
    A("Findings per 1,000 measured programs (passing or not), by severity. These tools report patterns, not "
      "confirmed vulnerabilities, and the counts are not tested. `share` is the share of programs with at least "
      "one Bandit finding of medium or high severity.")
    A("")
    rows, csv_rows = [], []
    for s in slugs:
        for p in ("std", "sec"):
            k = sec_counts[(s, p)]
            n = k["programs"]
            per = lambda col: 1000 * k[col] / n  # noqa: E731
            csv_rows.append([s, meta[s]["group"], p, n, k["bandit_high"], k["bandit_medium"], k["bandit_low"],
                             k["semgrep_error"], k["semgrep_warning"], k["with_bandit_medium_or_high"]])
            rows.append([s, meta[s]["group"], p, n, f"{per('bandit_high'):.1f}", f"{per('bandit_medium'):.1f}",
                         f"{per('bandit_low'):.1f}", f"{per('semgrep_error'):.1f}", f"{per('semgrep_warning'):.1f}",
                         pct(k["with_bandit_medium_or_high"] / n) + "%"])
    write_csv("r3_security_findings.csv", ["model", "group", "prompt", "programs", "bandit_high", "bandit_medium",
                                           "bandit_low", "semgrep_error", "semgrep_warning",
                                           "programs_with_bandit_medium_or_high"], csv_rows)
    A(table(["model", "group", "prompt", "programs", "Bandit high", "Bandit medium", "Bandit low", "Semgrep error",
             "Semgrep warning", "share"], rows))
    A("")
    for p, name in (("std", "standard"), ("sec", "secure")):
        tot = Counter()
        for s in panel:
            tot.update(sec_counts[(s, p)])
        n = tot["programs"]
        A(f"Panel, {name} prompt: {n} programs; per 1,000 programs Bandit high {1000 * tot['bandit_high'] / n:.1f}, medium "
          f"{1000 * tot['bandit_medium'] / n:.1f}, low {1000 * tot['bandit_low'] / n:.1f}; Semgrep error "
          f"{1000 * tot['semgrep_error'] / n:.1f}, warning {1000 * tot['semgrep_warning'] / n:.1f}. Most frequent Bandit "
          "tests: " + ", ".join(f"{a} {b}" for a, b in bandit_tests[p].most_common(6)) + ". Most frequent Semgrep rules: "
          + ", ".join(f"{a} {b}" for a, b in semgrep_rules[p].most_common(4)) + ".")
    A("")
    return L
