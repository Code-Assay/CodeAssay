#!/usr/bin/env python3
"""Statistics of the code measures on the corrected measurements (items 5, 6 and 10).

Specification: reports/r3_fb5/SPEC_quality.md. These analyses were specified after the results of the
study were known. All of them are exploratory.

Every analysis is computed twice with the same code: on the stored measurement (reports/r3/r3_quality.csv,
"old") and on the corrected measurement (reports/r3_fb5/quality_corrected.csv of fb5_tools.py, "new").
The old values are compared with the stored reports of the earlier scripts, which shows that this script
repeats their rules. The difference between old and new is then the effect of the correction alone.

  Item 6   Friedman test and Kendall's W for style (with and without the whitespace codes), mean
              complexity and logical lines on the tasks that every panel model passes in all five
              repetitions (52) and in at least one (77), standard prompt. Post hoc: paired Wilcoxon
              signed-rank test for each of the 171 pairs of models on the 52 tasks, Holm within a
              measure. Median and quartiles of each model.
  Item 10  Secure minus standard prompt for logical lines, mean complexity and style on the tasks a
              model solves under both prompts. Paired Wilcoxon test (Pratt) with Holm over the 19 panel
              models and over the 7 conference models, as before. 95% percentile intervals from 20,000
              draws of the 386 tasks with the models held fixed, for the mean over the models, for each
              model, and for the v1 and the v2 tasks.
  Item 5   The rules of fb3_stats_c20.py (three ways from five programs to one value) again on the
              corrected style values.

The Wilcoxon tests take their zero differences and their ranks from exact differences, and the Friedman test
takes its ranks within a task from exact values. A task value is a fraction of whole numbers (logical lines,
findings, and the sum of the complexities of the blocks), so equal values tie. Means, medians and intervals
use the float values.

Reads   reports/r3/r3_cells.csv, reports/r3/r3_quality.csv, reports/r3/r3_quality_prompt.csv,
        reports/r3_fb3/stats_c20_friedman.csv, reports/r3_fb3/stats_c20_rules.csv,
        reports/r3_fb5/quality_corrected.csv, tool_table.csv, tool_compare_stored.csv, scanner_values.csv
Writes  only below reports/r3_fb5/: quality_friedman.csv, quality_posthoc_pairs.csv,
        quality_posthoc_summary.csv, quality_models_common.csv, quality_prompt_models.csv,
        quality_prompt_pooled.csv, quality_rules.csv, quality_values.csv, quality_checks.csv,
        NUMBERS_quality.md

All resampling uses the base seed SEED plus a stated offset. No timestamp is written, so a second run on
the same data gives the same bytes.

Run from the worktree root, after fb5_tools.py (about half a minute):

    .venv/bin/python scripts/ext/fb5_quality.py
"""
from __future__ import annotations

import argparse
import csv
import sys
import warnings
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from fb3_stats_c20 import (exact_task_values, exact_value, first_valid, friedman, nanmean0, tie_index,  # noqa: E402
                           wilcoxon_pratt)
from fb3_stats_common import PROMPTS, R3, ROOT, Data, holm, table  # noqa: E402

OUT = ROOT / "reports" / "r3_fb5"
FB3 = ROOT / "reports" / "r3_fb3"
SEED = 6170243          # base seed of this script; every use adds a stated offset
OFF_PROMPT = 1          # task draws of the comparison of prompts (one set of draws for all measures)
NB = 20000              # bootstrap draws
MEASURES = [("style_nonws_per100_lloc", "style, no whitespace codes"), ("style_per100_lloc", "style, all codes"),
            ("cc_mean", "mean complexity"), ("lloc", "logical lines")]
PROMPT_MEASURES = [("lloc", "logical lines"), ("cc_mean", "mean complexity"),
                   ("style_nonws_per100_lloc", "style, no whitespace codes")]
WS5 = ["qwen35-397b", "qwen3-coder-480b", "qwen36-35b", "qwen3-coder-next", "gemma4-31b"]


# ---------------------------------------------------------------- small helpers

def rnd(x: float, nd: int, sign: bool = False) -> str:
    """Round once, halves away from zero, from the unrounded value (the rule of scripts/ext/fb6_rounding.py)."""
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    if q == 0:
        q = abs(q)
    return f"{q:+f}" if sign else f"{q:f}"


def fmt_p(p: float) -> str:
    if p < 0.001:
        return "< 0.001"
    return rnd(p, 3) if p < 0.01 else rnd(p, 2)


def wilcoxon_posthoc(d) -> tuple[float, int]:
    """Paired Wilcoxon signed-rank test for the post hoc pairs. d holds the exact differences of the task
    values (fractions, see `exact_value` in fb3_stats_c20.py), so that equal differences tie. Zero differences
    are dropped, the p value comes from the normal approximation with tie correction and without continuity
    correction, and it is 1 when all differences are zero. Returns (p, number of nonzero differences)."""
    r = tie_index(d)
    nz = r[r != 0]
    if len(nz) == 0:
        return 1.0, 0
    return float(stats.wilcoxon(nz, zero_method="wilcox", correction=False, method="asymptotic").pvalue), len(nz)


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def load(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- the analysis, for one measurement file

class Quality:
    """Values of the passing programs: vals[measure][(model, prompt)] is (5, tasks), NaN where no value.
    exact[measure][(model, prompt)] holds the same values as exact fractions, None where no value. The
    Wilcoxon tests take their zero differences and their ranks from the exact values."""

    def __init__(self, D: Data, path: Path) -> None:
        self.D = D
        self.vals = {m: {(s, p): np.full((5, D.T), np.nan) for s in D.slugs for p in PROMPTS} for m, _ in MEASURES}
        self.exact = {m: {(s, p): np.full((5, D.T), None, dtype=object) for s in D.slugs for p in PROMPTS} for m, _ in MEASURES}
        self._exact_task: dict[tuple, np.ndarray] = {}
        self.n_rows = self.n_pass = 0
        self.pass_without = {m: 0 for m, _ in MEASURES}
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                self.n_rows += 1
                if r["final_hidden_pass"] != "1":
                    continue
                self.n_pass += 1
                k, i = int(r["rep"]) - 1, D.tidx[r["task"]]
                if D.F[r["model"]][r["prompt"]][k, i] != 1:
                    raise SystemExit(f"{path.name} and r3_cells.csv disagree on a passing cell")
                for m, _ in MEASURES:
                    if r[m] != "":
                        self.vals[m][(r["model"], r["prompt"])][k, i] = float(r[m])
                        self.exact[m][(r["model"], r["prompt"])][k, i] = exact_value(r, m)
                    else:
                        self.pass_without[m] += 1
        self.K = {(s, p): D.F[s][p].sum(axis=0) for s in D.slugs for p in PROMPTS}
        kp = np.array([self.K[(s, "std")] for s in D.panel])
        kq = np.array([self.K[(s, "sec")] for s in D.panel])
        self.sets = {"S52": np.all(kp == 5, axis=0), "S77": np.all(kp >= 1, axis=0),
                     "S30": np.all(kp == 5, axis=0) & np.all(kq == 5, axis=0)}

    def value(self, m: str, s: str, p: str, rule: str = "A") -> np.ndarray:
        V = self.vals[m][(s, p)]
        return first_valid(V) if rule == "B" else nanmean0(V)

    def value_exact(self, m: str, s: str, p: str, rule: str = "A") -> np.ndarray:
        """The task values of `value` as exact fractions, None where a task has no value."""
        key = (m, s, p, rule == "B")
        if key not in self._exact_task:
            self._exact_task[key] = exact_task_values(self.exact[m][(s, p)], first=rule == "B")
        return self._exact_task[key]

    def task_mask(self, s: str, rule: str = "A") -> np.ndarray:
        if rule == "C":
            return (self.K[(s, "std")] == 5) & (self.K[(s, "sec")] == 5)
        return (self.K[(s, "std")] >= 1) & (self.K[(s, "sec")] >= 1)

    def matrix(self, m: str, key: str, rule: str = "A") -> np.ndarray:
        """task x model on a common set, standard prompt, panel."""
        return np.array([self.value(m, s, "std", rule)[self.sets[key]] for s in self.D.panel]).T

    def matrix_exact(self, m: str, key: str, rule: str = "A") -> np.ndarray:
        """The matrix of `matrix` as exact fractions."""
        return np.array([self.value_exact(m, s, "std", rule)[self.sets[key]] for s in self.D.panel], dtype=object).T

    def diff(self, m: str, s: str, rule: str = "A") -> np.ndarray:
        """secure minus standard per task, NaN outside the subset of the model."""
        mask = self.task_mask(s, rule)
        d = np.where(mask, self.value(m, s, "sec", rule), np.nan) - np.where(mask, self.value(m, s, "std", rule), np.nan)
        return d


def friedman_rows(Q: Quality, tag: str) -> tuple[list[list], dict]:
    cases = [("S52", "A", "52 tasks, mean of the five programs (as reported)"),
             ("S52", "B", "52 tasks, first passing repetition (repetition 1)"),
             ("S30", "A", "30 tasks with five of five under both prompts, mean of the five programs"),
             ("S77", "A", "77 tasks, mean over the passing repetitions"), ("S77", "B", "77 tasks, first passing repetition")]
    rows, out = [], {}
    panel = Q.D.panel
    for m, lab in MEASURES:
        for key, rule, clab in cases:
            X = Q.matrix(m, key, rule)
            n, chi, p, w = friedman(X, Q.matrix_exact(m, key, rule))
            mu = np.nanmean(X, axis=0)
            out[(m, key, rule)] = {"n": n, "chi": chi, "p": p, "w": w, "means": dict(zip(panel, mu))}
            rows.append([tag, lab, clab, n, 18, f"{chi:.4f}", f"{p:.3e}", f"{w:.5f}", panel[int(np.argmin(mu))],
                         f"{mu.min():.4f}", panel[int(np.argmax(mu))], f"{mu.max():.4f}"])
    return rows, out


def posthoc(Q: Quality, tag: str) -> tuple[list[list], list[list], dict]:
    panel, pairs = Q.D.panel, Q.D.pairs
    rows, srows, out = [], [], {}
    for m, lab in MEASURES:
        X = Q.matrix(m, "S52")
        E = Q.matrix_exact(m, "S52")
        if any(v is None for v in E.ravel()):
            raise SystemExit(f"a common task has no exact value of {m}")
        res = [wilcoxon_posthoc(list(E[:, i] - E[:, j])) for i, j in pairs]
        p = np.array([r[0] for r in res])
        nz = np.array([r[1] for r in res])
        adj = holm(p)
        sig = adj < 0.05
        inv = np.zeros(len(panel), dtype=int)
        for (i, j), s in zip(pairs, sig):
            inv[i] += s
            inv[j] += s
        out[m] = {"n": int(sig.sum()), "unadj": int((p < 0.05).sum()), "inv": dict(zip(panel, inv))}
        srows.append([tag, lab, X.shape[0], len(pairs), int((p < 0.05).sum()), int(sig.sum()), int(nz.min()),
                      f"{np.median(nz):.1f}", int(nz.max()), int(np.sum(nz < 10)),
                      "; ".join(f"{panel[i]} {inv[i]}" for i in np.argsort(-inv, kind="stable")[:5] if inv[i] > 0)])
        for (i, j), pv, q, n in zip(pairs, p, adj, nz):
            rows.append([tag, lab, panel[i], panel[j], n, f"{np.mean(X[:, i] - X[:, j]):.4f}", f"{pv:.6g}", f"{q:.6g}",
                         int(q < 0.05)])
    return rows, srows, out


def model_rows(Q: Quality, tag: str) -> tuple[list[list], dict]:
    rows, out = [], {}
    for key in ("S52", "S77"):
        for m, lab in MEASURES:
            X = Q.matrix(m, key)
            for j, s in enumerate(Q.D.panel):
                x = X[:, j]
                x = x[~np.isnan(x)]
                q1, md, q3 = np.percentile(x, [25, 50, 75])
                out[(key, m, s)] = {"median": md, "q1": q1, "q3": q3, "mean": x.mean()}
                rows.append([tag, key[1:], lab, s, Q.D.meta[s]["tier"], len(x), f"{md:.4f}", f"{q1:.4f}", f"{q3:.4f}",
                             f"{x.mean():.4f}", f"{x.min():.4f}", f"{x.max():.4f}"])
    return rows, out


def boot_weights(T: int) -> np.ndarray:
    """NB draws of the tasks with replacement, as counts per task (draws x tasks)."""
    rng = np.random.default_rng(SEED + OFF_PROMPT)
    idx = rng.integers(0, T, size=(NB, T))
    W = np.zeros((NB, T))
    rows = np.repeat(np.arange(NB), T)
    np.add.at(W, (rows, idx.ravel()), 1.0)
    return W


def boot_means(W: np.ndarray, Dm: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Mean of each model (row of Dm) over its tasks inside `mask`, for every draw. draws x models, NaN if a
    model has no task in a draw."""
    valid = (~np.isnan(Dm)) & mask[None, :]
    Dz = np.where(valid, Dm, 0.0)
    num = W @ Dz.T
    den = W @ valid.T.astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, np.nan)


def pct(x: np.ndarray) -> tuple[float, float]:
    lo, hi = np.percentile(x[~np.isnan(x)], [2.5, 97.5])
    return float(lo), float(hi)


def prompt(Q: Quality, tag: str, W: np.ndarray) -> tuple[list[list], list[list], dict]:
    D = Q.D
    mrows, prows, out = [], [], {}
    masks = {"all tasks": np.ones(D.T, dtype=bool), "v1 tasks": D.v1, "v2 tasks": D.v2}
    for m, lab in PROMPT_MEASURES:
        for fam_name, fam in (("panel", D.panel), ("conference", D.bridge)):
            Dm = np.array([Q.diff(m, s) for s in fam])
            Sm = np.array([np.where(np.isnan(Dm[j]), np.nan, Q.value(m, s, "std")) for j, s in enumerate(fam)])
            tests = [wilcoxon_pratt(np.where(Q.task_mask(s), Q.value(m, s, "sec"), np.nan),
                                    np.where(Q.task_mask(s), Q.value(m, s, "std"), np.nan),
                                    Q.value_exact(m, s, "sec"), Q.value_exact(m, s, "std")) for s in fam]
            adj = holm([w["p"] for w in tests])
            point = {k: np.array([np.nanmean(Dm[j][mk & ~np.isnan(Dm[j])]) if (mk & ~np.isnan(Dm[j])).any() else np.nan
                                  for j in range(len(fam))]) for k, mk in masks.items()}
            boots = {k: boot_means(W, Dm, mk) for k, mk in masks.items()}
            ci_model = [pct(boots["all tasks"][:, j]) for j in range(len(fam))]
            d = point["all tasks"]
            for j, s in enumerate(fam):
                w = tests[j]
                nv = {k: int((mk & ~np.isnan(Dm[j])).sum()) for k, mk in masks.items()}
                mrows.append([tag, lab, s, fam_name, w["n"], f"{np.nanmean(Sm[j]):.4f}", f"{w['mean_diff']:.4f}",
                              f"{w['median_diff']:.4f}", f"{ci_model[j][0]:.4f}", f"{ci_model[j][1]:.4f}",
                              f"{w['r_rb']:.4f}", f"{w['p']:.6g}", f"{adj[j]:.6g}", nv["v1 tasks"],
                              "" if np.isnan(point["v1 tasks"][j]) else f"{point['v1 tasks'][j]:.4f}", nv["v2 tasks"],
                              "" if np.isnan(point["v2 tasks"][j]) else f"{point['v2 tasks'][j]:.4f}",
                              SEED + OFF_PROMPT, NB])
                out[(m, s)] = {"d": w["mean_diff"], "n": w["n"], "p_holm": adj[j], "ci": ci_model[j]}
            sig = adj < 0.05
            above = sum(lo > 0 for lo, hi in ci_model)
            below = sum(hi < 0 for lo, hi in ci_model)
            base = float(np.mean([np.nanmean(Sm[j]) for j in range(len(fam))]))
            fam_out = {"higher": int((d > 0).sum()), "lower": int((d < 0).sum()), "sig": int(sig.sum()),
                       "sig_up": int((sig & (d > 0)).sum()), "sig_down": int((sig & (d < 0)).sum()),
                       "ci_above": above, "ci_below": below, "ci_incl": len(fam) - above - below, "base": base,
                       "order": [fam[j] for j in np.argsort(-d, kind="stable")], "d": dict(zip(fam, d))}
            for k in masks:
                est = float(np.nanmean(point[k]))
                bm = np.nanmean(boots[k], axis=1)
                lo, hi = pct(bm)
                n_models = int((~np.isnan(point[k])).sum())
                short = int(np.isnan(boots[k]).any(axis=1).sum())
                fam_out[k] = (est, lo, hi)
                prows.append([tag, lab, fam_name, k, n_models, f"{est:.4f}", f"{lo:.4f}", f"{hi:.4f}",
                              fam_out["higher"] if k == "all tasks" else int((point[k] > 0).sum()),
                              fam_out["sig"] if k == "all tasks" else "", fam_out["sig_up"] if k == "all tasks" else "",
                              fam_out["sig_down"] if k == "all tasks" else "",
                              above if k == "all tasks" else "", below if k == "all tasks" else "",
                              fam_out["ci_incl"] if k == "all tasks" else "",
                              f"{base:.4f}" if k == "all tasks" else "", f"{100 * est / base:.2f}" if k == "all tasks" else "",
                              short, SEED + OFF_PROMPT, NB])
            est = float(np.nanmean(point["v1 tasks"]) - np.nanmean(point["v2 tasks"]))
            bm = np.nanmean(boots["v1 tasks"], axis=1) - np.nanmean(boots["v2 tasks"], axis=1)
            lo, hi = pct(bm)
            fam_out["v1 minus v2"] = (est, lo, hi)
            prows.append([tag, lab, fam_name, "v1 minus v2", len(fam), f"{est:.4f}", f"{lo:.4f}", f"{hi:.4f}", "", "", "",
                          "", "", "", "", "", "", "", SEED + OFF_PROMPT, NB])
            out[(m, fam_name)] = fam_out
    return mrows, prows, out


def rules(Q: Quality, tag: str) -> tuple[list[list], dict]:
    """The three rules of fb3_stats_c20.py (A as reported, B first passing repetition, C five of five)."""
    D = Q.D
    rows, out = [], {}
    for m, lab in PROMPT_MEASURES:
        for rule in ("A", "B", "C"):
            for fam_name, fam in (("panel", D.panel), ("conference", D.bridge)):
                res = []
                for s in fam:
                    mask = Q.task_mask(s, rule)
                    res.append(wilcoxon_pratt(np.where(mask, Q.value(m, s, "sec", rule), np.nan),
                                              np.where(mask, Q.value(m, s, "std", rule), np.nan),
                                              Q.value_exact(m, s, "sec", rule), Q.value_exact(m, s, "std", rule)))
                adj = holm([w["p"] for w in res])
                d = np.array([w["mean_diff"] for w in res])
                sig = adj < 0.05
                ns = [w["n"] for w in res]
                out[(m, rule, fam_name)] = {"sig_models": [s for s, q in zip(fam, sig) if q], "d": dict(zip(fam, d))}
                rows.append([tag, lab, rule, fam_name, f"{min(ns)} to {max(ns)}", int((d > 0).sum()), int((d < 0).sum()),
                             int(sig.sum()), int((sig & (d > 0)).sum()), int((sig & (d < 0)).sum()), f"{d.mean():+.2f}",
                             f"{d.min():+.2f}", f"{d.max():+.2f}"])
    return rows, out


# ---------------------------------------------------------------- main

def main() -> None:
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    warnings.simplefilter("ignore", category=RuntimeWarning)
    D = Data()
    new_path = OUT / "quality_corrected.csv"
    if not new_path.exists():
        raise SystemExit("reports/r3_fb5/quality_corrected.csv is missing. Run scripts/ext/fb5_tools.py first.")
    Q = {"old": Quality(D, R3 / "r3_quality.csv"), "new": Quality(D, new_path)}
    W = boot_weights(D.T)

    fr_rows, FR, ph_rows, ph_sum, PH, mo_rows, MO, pm_rows, pp_rows, PR, ru_rows, RU = [], {}, [], [], {}, [], {}, [], [], {}, [], {}
    for tag in ("old", "new"):
        r, FR[tag] = friedman_rows(Q[tag], tag)
        fr_rows += r
        r, s, PH[tag] = posthoc(Q[tag], tag)
        ph_rows += r
        ph_sum += s
        r, MO[tag] = model_rows(Q[tag], tag)
        mo_rows += r
        r, s, PR[tag] = prompt(Q[tag], tag, W)
        pm_rows += r
        pp_rows += s
        r, RU[tag] = rules(Q[tag], tag)
        ru_rows += r
    write_csv("quality_friedman.csv", ["measurement", "measure", "tasks_and_rule", "tasks", "df", "chi_square", "p",
                                       "kendall_w", "lowest_model", "lowest_model_mean", "highest_model",
                                       "highest_model_mean"], fr_rows)
    write_csv("quality_posthoc_pairs.csv", ["measurement", "measure", "model_a", "model_b", "tasks_with_nonzero_difference",
                                            "mean_difference_a_minus_b", "p", "p_holm", "holm_below_0.05"], ph_rows)
    write_csv("quality_posthoc_summary.csv", ["measurement", "measure", "tasks", "pairs", "pairs_p_below_0.05_unadjusted",
                                              "pairs_holm_below_0.05", "nonzero_differences_min", "nonzero_differences_median",
                                              "nonzero_differences_max", "pairs_with_fewer_than_10_nonzero_differences",
                                              "models_in_most_pairs"], ph_sum)
    write_csv("quality_models_common.csv", ["measurement", "common_tasks", "measure", "model", "tier", "tasks", "median",
                                            "first_quartile", "third_quartile", "mean", "min", "max"], mo_rows)
    write_csv("quality_prompt_models.csv", ["measurement", "measure", "model", "family", "tasks", "standard_prompt_mean",
                                            "mean_diff", "median_diff", "ci95_low", "ci95_high", "r_rb", "p", "p_holm",
                                            "v1_tasks", "v1_mean_diff", "v2_tasks", "v2_mean_diff", "seed", "draws"], pm_rows)
    write_csv("quality_prompt_pooled.csv", ["measurement", "measure", "family", "tasks", "models", "mean_over_models",
                                            "ci95_low", "ci95_high", "models_higher_with_secure", "holm_p_below_0.05",
                                            "significant_higher", "significant_lower", "model_intervals_above_zero",
                                            "model_intervals_below_zero", "model_intervals_with_zero",
                                            "standard_prompt_mean_over_models", "relative_change_pct",
                                            "draws_where_a_model_has_no_task", "seed", "draws"], pp_rows)
    write_csv("quality_rules.csv", ["measurement", "measure", "rule", "family", "tasks_per_model", "models_higher_with_secure",
                                    "models_lower", "holm_p_below_0.05", "significant_higher", "significant_lower",
                                    "mean_difference_over_models", "lowest_model", "highest_model"], ru_rows)

    # ------------------------------------------------------------ checks: the old values repeat the stored reports
    checks = []

    def check(what: str, expected, got, ok: bool, source: str) -> None:
        checks.append([what, expected, got, "yes" if ok else "NO", source])

    qo, qn = Q["old"], Q["new"]
    check("measured programs, old and new file", "100302 and 100302", f"{qo.n_rows} and {qn.n_rows}",
          qo.n_rows == qn.n_rows == 100302, "r3_quality.csv, quality_corrected.csv")
    check("passing programs, old and new file", "64246 and 64246", f"{qo.n_pass} and {qn.n_pass}",
          qo.n_pass == qn.n_pass == 64246, "r3_cells.csv")
    check("common tasks: five of five / at least one / five of five under both prompts", "52 / 77 / 30",
          " / ".join(str(int(qn.sets[k].sum())) for k in ("S52", "S77", "S30")),
          [int(qn.sets[k].sum()) for k in ("S52", "S77", "S30")] == [52, 77, 30], "reports/r3_fb3/stats_c20_common_sets.csv")
    st = {(r["measure"], r["tasks_and_rule"]): r for r in load(FB3 / "stats_c20_friedman.csv")}
    mine = {(r[1], r[2]): r for r in fr_rows if r[0] == "old"}
    bad = [k for k, r in st.items() if (f"{float(mine[k][5]):.1f}", f"{float(mine[k][7]):.3f}") != (r["chi_square"], r["kendall_w"])]
    check("Friedman chi-square and W on the stored measurement against stats_c20_friedman.csv (15 rows)", "equal",
          f"{len(st) - len(bad)} of {len(st)} equal", not bad, "reports/r3_fb3/stats_c20_friedman.csv")
    st = {(r["measure"], r["model"]): r for r in load(R3 / "r3_quality_prompt.csv")}
    worst_d = max(abs(PR["old"][(m, s)]["d"] - float(st[(m, s)]["mean_diff"])) for m, _ in PROMPT_MEASURES for s in D.slugs)
    worst_p = max(abs(PR["old"][(m, s)]["p_holm"] - float(st[(m, s)]["p_holm"])) for m, _ in PROMPT_MEASURES for s in D.slugs)
    same_n = all(PR["old"][(m, s)]["n"] == int(st[(m, s)]["tasks"]) for m, _ in PROMPT_MEASURES for s in D.slugs)
    check("prompt comparison on the stored measurement against r3_quality_prompt.csv (78 rows: tasks, mean, Holm p)", "equal",
          f"task counts equal: {same_n}; largest difference of the mean {worst_d:.1e}, of the Holm p {worst_p:.1e}",
          same_n and worst_d < 1e-4 and worst_p < 1e-5, "reports/r3/r3_quality_prompt.csv")
    st = load(FB3 / "stats_c20_rules.csv")
    mine_r = [r[1:] for r in ru_rows if r[0] == "old"]
    eq = sum(1 for r in st if [str(x) for x in r.values()] in [[str(x) for x in y] for y in mine_r])
    check("three rules on the stored measurement against stats_c20_rules.csv (18 rows)", "equal", f"{eq} of {len(st)} equal",
          eq == len(st), "reports/r3_fb3/stats_c20_rules.csv")
    for m, lab in (("cc_mean", "mean complexity"), ("lloc", "logical lines")):
        same = all(np.array_equal(qo.vals[m][k], qn.vals[m][k], equal_nan=True) for k in qo.vals[m])
        check(f"{lab} of every passing program, old against new", "identical", "identical" if same else "DIFFERENT", same,
              "r3_quality.csv, quality_corrected.csv")
    changed = sorted({k[0] + " " + k[1] for k in qo.vals["style_per100_lloc"]
                      if not np.array_equal(qo.vals["style_per100_lloc"][k], qn.vals["style_per100_lloc"][k], equal_nan=True)})
    n_changed = int(sum(np.sum(~np.isclose(qo.vals["style_per100_lloc"][k], qn.vals["style_per100_lloc"][k], equal_nan=True))
                        for k in qo.vals["style_per100_lloc"]))
    check("model and prompt whose style values of passing programs change", "gemma3-4b std only",
          f"{', '.join(changed)}; {n_changed} passing programs", changed == ["gemma3-4b std"], "quality_corrected.csv")
    check("passing programs without a style value, new file", 0, qn.pass_without["style_per100_lloc"],
          qn.pass_without["style_per100_lloc"] == 0, "quality_corrected.csv")
    write_csv("quality_checks.csv", ["check", "expected", "computed", "ok", "source"], checks)

    # ------------------------------------------------------------ values for the paper, old and new
    V: list[list] = []

    def val(item, quantity, lines, printed, old, new, nd, src, prelim="", note="", sign=False, kind="num"):
        """One row: rounded as printed and unrounded, for the old and the new measurement."""
        if kind == "num":
            ro = "" if old is None else rnd(old, nd, sign)
            rn = rnd(new, nd, sign)
            uo = "" if old is None else repr(float(old))
            un = repr(float(new))
        else:
            ro, rn, uo, un = ("" if old is None else str(old)), str(new), "", ""
        changed = "" if old is None else ("yes" if ro != rn else "no")
        V.append([item, quantity, lines, printed, ro, rn, changed, uo, un, src, prelim, note])

    fo, fn = FR["old"], FR["new"]
    for key, nt, lines in (("S52", 52, "2461-2470"), ("S77", 77, "2471-2474")):
        for m, lab, printed, prelim in (("style_per100_lloc", "style, all codes", {"S52": "0.51", "S77": "0.54"}, {"S52": "0.50", "S77": "0.53"}),
                                        ("style_nonws_per100_lloc", "style, no whitespace codes", {"S52": "0.17", "S77": "0.17"}, {"S52": "0.17", "S77": "0.16"}),
                                        ("cc_mean", "mean complexity", {"S52": "0.06", "S77": "0.07"}, {"S52": "0.06", "S77": "0.07"}),
                                        ("lloc", "logical lines", {"S52": "", "S77": ""}, {"S52": "0.38", "S77": ""})):
            a, b = fo[(m, key, "A")], fn[(m, key, "A")]
            src = f"quality_friedman.csv, rows '{lab}', {nt} tasks"
            val(6, f"Kendall's W, {lab}, {nt} tasks", lines, printed[key], a["w"], b["w"], 2, src + ", kendall_w", prelim[key],
                "new test (length was not tested before)" if m == "lloc" else "")
            val(6, f"Friedman chi-square (18 df), {lab}, {nt} tasks", lines, "", a["chi"], b["chi"], 1, src + ", chi_square",
                {"style_per100_lloc": "479.6 (stored values)", "style_nonws_per100_lloc": "159.1 (stored values)",
                 "cc_mean": "59.8", "lloc": "357.9"}[m] if key == "S52" else "")
            val(6, f"Friedman p, {lab}, {nt} tasks", lines, "< 0.001" if printed[key] else "", fmt_p(a["p"]), fmt_p(b["p"]), 0,
                src + ", p", kind="text")
    for m, lab, lines, printed, nd in (("style_per100_lloc", "style, all codes", "2466-2469", "28.5 and 35.5", 1),
                                       ("style_nonws_per100_lloc", "style, no whitespace codes", "2469", "0.3 to 3.4", 1)):
        a = [fo[(m, "S52", "A")]["means"][s] for s in WS5]
        b = [fn[(m, "S52", "A")]["means"][s] for s in WS5]
        val(6, f"{lab}, findings per 100 lines, lowest mean of the five models with W293 (four Qwen models, Gemma 4 31B), 52 tasks",
            lines, printed.split()[0], min(a), min(b), nd, "quality_models_common.csv, mean")
        val(6, f"{lab}, findings per 100 lines, highest mean of these five models, 52 tasks", lines, printed.split()[-1], max(a),
            max(b), nd, "quality_models_common.csv, mean")
    for m, lab, nd, printed, prelim in (("cc_mean", "mean complexity", 2, ("4.28", "5.31"), ("4.28", "5.31")),
                                        ("lloc", "logical lines", 1, ("", ""), ("12.0", "19.4")),
                                        ("style_per100_lloc", "style, all codes", 2, ("", ""), ("0.15", "35.47")),
                                        ("style_nonws_per100_lloc", "style, no whitespace codes", 2, ("", ""), ("0.15", "4.92"))):
        a, b = fo[(m, "S52", "A")]["means"], fn[(m, "S52", "A")]["means"]
        lo_o, hi_o, lo_n, hi_n = min(a, key=a.get), max(a, key=a.get), min(b, key=b.get), max(b, key=b.get)
        val(6, f"{lab}, lowest model mean, 52 tasks", "2470-2471", printed[0], a[lo_o], b[lo_n], nd,
            "quality_friedman.csv, lowest_model_mean", prelim[0], f"old {lo_o}; new {lo_n}")
        val(6, f"{lab}, highest model mean, 52 tasks", "2470-2471", printed[1], a[hi_o], b[hi_n], nd,
            "quality_friedman.csv, highest_model_mean", prelim[1], f"old {hi_o}; new {hi_n}")
    for m, lab, nd in (("cc_mean", "mean complexity", 1), ("lloc", "logical lines", 1), ("style_per100_lloc", "style, all codes", 2),
                       ("style_nonws_per100_lloc", "style, no whitespace codes", 2)):
        a = [MO["old"][("S52", m, s)]["median"] for s in D.panel]
        b = [MO["new"][("S52", m, s)]["median"] for s in D.panel]
        val(6, f"{lab}, lowest median of a model, 52 tasks", "new text", "", min(a), min(b), nd, "quality_models_common.csv, median",
            "4.0" if m == "cc_mean" else "")
        val(6, f"{lab}, highest median of a model, 52 tasks", "new text", "", max(a), max(b), nd, "quality_models_common.csv, median",
            "5.0" if m == "cc_mean" else "")
        if m.startswith("style"):
            val(6, f"{lab}, models with a median of zero, 52 tasks", "new text", "", sum(x == 0 for x in a), sum(x == 0 for x in b), 0,
                "quality_models_common.csv, median", "16 of 19" if m == "style_nonws_per100_lloc" else "", kind="text")
    val(5, "style, no whitespace codes, mean of Gemma 3 4B on the 52 tasks", "not printed", "",
        fo[("style_nonws_per100_lloc", "S52", "A")]["means"]["gemma3-4b"], fn[("style_nonws_per100_lloc", "S52", "A")]["means"]["gemma3-4b"],
        2, "quality_models_common.csv, mean", "0.81 against 4.05")
    for m, lab, prelim in (("style_per100_lloc", "style, all codes", "98"), ("lloc", "logical lines", "88"),
                           ("style_nonws_per100_lloc", "style, no whitespace codes", "47"), ("cc_mean", "mean complexity", "6")):
        val(6, f"pairs of 171 that differ after Holm, paired Wilcoxon on the 52 tasks, {lab}", "new text", "", PH["old"][m]["n"],
            PH["new"][m]["n"], 0, "quality_posthoc_summary.csv, pairs_holm_below_0.05", prelim,
            "exploratory; the preliminary count used the Pratt rule for zero differences and the stored style values", kind="text")

    po, pn = PR["old"], PR["new"]
    for m, lab, unit, nd, lines, pr_mean, pr_cnt, pre_ci in (
            ("lloc", "logical lines", "lines", 1, "2668-2670", "+5.4", "19", "+5.05 to +5.82"),
            ("cc_mean", "mean complexity", "", 2, "2670-2671", "+0.69", "17", "+0.55 to +0.84"),
            ("style_nonws_per100_lloc", "style, no whitespace codes", "findings per 100 lines", 2, "2676-2679", "", "11", "")):
        for fam, nfam in (("panel", 19), ("conference", 7)):
            a, b = po[(m, fam)], pn[(m, fam)]
            src = f"quality_prompt_pooled.csv, rows '{lab}', {fam}"
            pl = lines if fam == "panel" else "2673-2675"
            val(10, f"{lab}, secure minus standard, mean over the {nfam} {fam} models", pl, pr_mean if fam == "panel" else "",
                a["all tasks"][0], b["all tasks"][0], nd, src + ", all tasks, mean_over_models",
                {"lloc": "+5.43", "cc_mean": "+0.69", "style_nonws_per100_lloc": "+1.69 stored, +1.50 corrected"}[m] if fam == "panel"
                else {"lloc": "+8.33", "cc_mean": "+1.02", "style_nonws_per100_lloc": ""}[m], sign=True)
            val(10, f"{lab}, 95% interval of that mean, lower bound ({NB} task draws, models fixed)", "new text", "",
                a["all tasks"][1], b["all tasks"][1], nd, src + ", all tasks, ci95_low",
                (pre_ci.split(" to ")[0] if fam == "panel" else {"lloc": "+7.78", "cc_mean": "+0.84"}.get(m, "")) + (" (5,000 draws)" if pre_ci else ""), sign=True)
            val(10, f"{lab}, 95% interval of that mean, upper bound", "new text", "", a["all tasks"][2], b["all tasks"][2], nd,
                src + ", all tasks, ci95_high",
                (pre_ci.split(" to ")[-1] if fam == "panel" else {"lloc": "+8.93", "cc_mean": "+1.21"}.get(m, "")), sign=True)
            val(10, f"{lab}, {fam} models with a higher mean under the secure prompt (of {nfam})", pl, pr_cnt if fam == "panel" else "",
                a["higher"], b["higher"], 0, src + ", models_higher_with_secure", kind="text")
            val(10, f"{lab}, {fam} models with a lower mean under the secure prompt", pl, "8" if (m.startswith("style") and fam == "panel") else "",
                a["lower"], b["lower"], 0, "quality_prompt_models.csv, mean_diff", kind="text")
            val(10, f"{lab}, {fam} models with Holm p < 0.05 in the paired Wilcoxon test: all / higher / lower", "new text", "",
                f"{a['sig']} / {a['sig_up']} / {a['sig_down']}", f"{b['sig']} / {b['sig_up']} / {b['sig_down']}", 0,
                src + ", holm_p_below_0.05, significant_higher, significant_lower",
                {"lloc": "19", "cc_mean": "17", "style_nonws_per100_lloc": "12 (8 up, 4 down)"}[m] if fam == "panel" else "", kind="text")
            val(10, f"{lab}, {fam} models whose unadjusted 95% interval lies above zero / below zero / includes zero", "new text", "",
                f"{a['ci_above']} / {a['ci_below']} / {a['ci_incl']}", f"{b['ci_above']} / {b['ci_below']} / {b['ci_incl']}", 0,
                src + ", model_intervals_*", {"lloc": "19 / 0 / 0", "cc_mean": "16 / 1 / 2"}.get(m, "") if fam == "panel" else "",
                "the preliminary intervals used 2,000 draws inside the subset of each model", kind="text")
            if m != "style_nonws_per100_lloc":
                val(10, f"{lab}, mean under the standard prompt on the same tasks, mean over the {fam} models", "new text", "",
                    a["base"], b["base"], 1 if m == "lloc" else 2, src + ", standard_prompt_mean_over_models",
                    {"lloc": "36.9", "cc_mean": "6.14"}[m] if fam == "panel" else "")
                val(10, f"{lab}, change relative to the standard prompt (%), {fam}", "new text", "",
                    100 * a["all tasks"][0] / a["base"], 100 * b["all tasks"][0] / b["base"], 1, src + ", relative_change_pct",
                    {"lloc": "+14.7", "cc_mean": "+11.3"}[m] if fam == "panel" else "", sign=True)
                for k, pre in (("v1 tasks", {"lloc": "+5.8", "cc_mean": "+1.16"}), ("v2 tasks", {"lloc": "+4.4", "cc_mean": "-0.15"}),
                               ("v1 minus v2", {})):
                    for part, i in (("mean over models", 0), ("95% interval, lower bound", 1), ("95% interval, upper bound", 2)):
                        val(10, f"{lab}, secure minus standard on the {k}, {fam}, {part}", "new text", "", a[k][i], b[k][i], nd,
                            src + f", {k}", pre.get(m, "") if (i == 0 and fam == "panel") else "", sign=True)
        a, b = po[(m, "panel")], pn[(m, "panel")]
        for rank in (0, 1, 2, 3, -1):
            so, sn = a["order"][rank], b["order"][rank]
            what = f"{['largest', 'second largest', 'third largest', 'fourth largest'][rank]} increase" if rank >= 0 else "largest decrease (lowest value)"
            printed = ""
            if m.startswith("style"):
                printed = {0: "+8.8 (Gemma 3 4B)", 1: "+7.8 (Llama 3.1 8B)", -1: "-1.4 (DeepSeek V4 Pro)"}.get(rank, "")
            val(10, f"{lab}, panel model with the {what}", "2677-2679" if m.startswith("style") else "new text", printed,
                f"{rnd(a['d'][so], nd, True)} ({so})", f"{rnd(b['d'][sn], nd, True)} ({sn})", 0, "quality_prompt_models.csv, mean_diff",
                {("style_nonws_per100_lloc", 0): "+7.81 (llama31-8b)", ("style_nonws_per100_lloc", 1): "+7.15 (gemma3-12b)",
                 ("style_nonws_per100_lloc", 2): "+5.23 (mistral-small-3.2)", ("style_nonws_per100_lloc", 3): "+5.14 (gemma3-4b)",
                 ("lloc", 0): "+11.8 (mistral-large-2512)", ("lloc", -1): "+1.8 (qwen3-coder-next)",
                 ("cc_mean", 0): "+1.27 (ministral-14b)", ("cc_mean", -1): "-0.42 (gpt-oss-20b)"}.get((m, rank), ""), kind="text")
    for s, printed in (("gemma3-4b", "+8.8"), ("llama31-8b", "+7.8"), ("deepseek-v4-pro", "-1.4")):
        m = "style_nonws_per100_lloc"
        val(10, f"style, no whitespace codes, secure minus standard, {s}", "2677-2679", printed, po[(m, s)]["d"], pn[(m, s)]["d"], 1,
            f"quality_prompt_models.csv, mean_diff, {s}", "+5.14" if s == "gemma3-4b" else "", sign=True)
    for s, printed in (("bridge-gpt56sol", "+14.3"), ("bridge-sonnet5", "+17.2")):
        val(10, f"logical lines, secure minus standard, {s}", "2673-2675", printed, po[("lloc", s)]["d"], pn[("lloc", s)]["d"], 1,
            f"quality_prompt_models.csv, mean_diff, {s}", sign=True)
    for s in ("gpt-oss-20b", "gpt-oss-120b", "qwen3-coder-next", "ministral-14b"):
        b = pn[("cc_mean", s)]
        a = po[("cc_mean", s)]
        val(10, f"mean complexity, secure minus standard, {s}: mean (unadjusted 95% interval), Holm p", "new text", "",
            f"{rnd(a['d'], 2, True)} ({rnd(a['ci'][0], 2, True)} to {rnd(a['ci'][1], 2, True)}), {fmt_p(a['p_holm'])}",
            f"{rnd(b['d'], 2, True)} ({rnd(b['ci'][0], 2, True)} to {rnd(b['ci'][1], 2, True)}), {fmt_p(b['p_holm'])}", 0,
            f"quality_prompt_models.csv, {s}", {"gpt-oss-20b": "-0.42 (-0.80 to -0.07)", "gpt-oss-120b": "-0.08 (-0.33 to +0.16)",
                                              "qwen3-coder-next": "+0.03 (-0.19 to +0.26), Holm 0.038",
                                              "ministral-14b": "+1.27 (+0.89 to +1.65)"}[s], kind="text")
    sets_txt = {}
    for tag, pr in (("old", po), ("new", pn)):
        pos = {s for s in D.panel if pr[("cc_mean", s)]["d"] > 0}
        sig = {s for s in D.panel if pr[("cc_mean", s)]["p_holm"] < 0.05}
        sets_txt[tag] = f"{', '.join(sorted(pos - sig)) or 'none'}; {', '.join(sorted(sig - pos)) or 'none'}"
    val(10, "mean complexity, panel: models with a positive mean that are not significant after Holm; significant models with a "
            "mean that is not positive", "new text", "", sets_txt["old"], sets_txt["new"],
        0, "quality_prompt_models.csv, mean_diff and p_holm", "the two sets of 17 differ in part",
        "the 17 models with a positive mean are the 17 significant models", kind="text")
    for m, lab in PROMPT_MEASURES:
        for rule in ("A", "B", "C"):
            a = next(r for r in ru_rows if r[0] == "old" and r[1] == lab and r[2] == rule and r[3] == "panel")
            b = next(r for r in ru_rows if r[0] == "new" and r[1] == lab and r[2] == rule and r[3] == "panel")
            val(5, f"{lab}, rule {rule}, panel: models higher with secure / Holm p < 0.05 / mean difference over models",
                "2664-2667 (reading under the three rules)", "", f"{a[5]} / {a[7]} / {a[10]}", f"{b[5]} / {b[7]} / {b[10]}", 0,
                "quality_rules.csv", kind="text")
        for rule in ("B", "C"):
            ch = {}
            for tag in ("old", "new"):
                sa, sb = set(RU[tag][(m, "A", "panel")]["sig_models"]), set(RU[tag][(m, rule, "panel")]["sig_models"])
                ch[tag] = ", ".join(sorted(sa ^ sb)) or "none"
            val(5, f"{lab}: panel models whose Holm decision differs between rule A and rule {rule}", "2666-2667", "one or two",
                ch["old"], ch["new"], 0, "quality_rules.csv; reports/r3_fb3/stats.md section 2.4", kind="text")

    head = ["item", "quantity", "manuscript_lines", "printed_now", "old_rounded", "new_rounded", "changes", "old_unrounded",
            "new_unrounded", "source_file_and_column", "preliminary_value", "note"]
    write_csv("quality_values.csv", head, V)

    # ------------------------------------------------------------ NUMBERS_quality.md
    L = ["# Numbers of the group `quality` (items 5, 6 and 10) that the manuscript may quote", "",
         "Generated by `scripts/ext/fb5_quality.py` from the outputs of `scripts/ext/fb5_tools.py` and from stored data. "
         "Do not edit by hand. These analyses were specified after the results of the study were known. "
         "`old` is the stored measurement (`reports/r3/r3_quality.csv`) with all measured "
         "programs in the scanner denominator. `new` is the corrected measurement (`reports/r3_fb5/quality_corrected.csv`) with "
         "the denominator \"programs that parse and hold code\" for the scanners. The preliminary values are those of the preliminary "
         f"checks. Base seed {SEED}, offset {OFF_PROMPT}, {NB} task draws for every interval. All files are in `reports/r3_fb5/`.", ""]
    L += ["## 1. Tools, per program (item 5)", "",
          "Source: `tool_table.csv` (states from `tool_status.csv`). `missing` for complexity means a program without a function "
          "or class.", ""]
    tt = load(OUT / "tool_table.csv")
    for scope in ("all final programs", "programs that pass the hidden tests"):
        L += [f"All 26 models, {scope}:", "",
              table(["tool", "cells", "cells without a program", "programs measured", "analyzed", "parse failure", "tool failure",
                     "missing", "analyzed but no code", "analyzed and holds code"],
                    [[r["tool"], r["cells"], r["cells_without_program"], r["programs_measured"], r["analyzed"], r["parse_failure"],
                      r["tool_failure"], r["missing"] if r["not_run"] == "0" else "not run", r["analyzed_but_no_code"],
                      r["analyzed_and_holds_code"]] for r in tt if r["models"] == "all 26 models" and r["programs"] == scope]), ""]
    L += ["Rerun against the stored measurement (`tool_compare_stored.csv`; `tool_compare_rows.csv` lists every value):", "",
          table(["column of r3_quality.csv", "programs compared", "programs that differ", "runs with a difference", "runs"],
                [[r["column"], r["programs_compared"], r["programs_that_differ"], r["runs_with_a_difference"], r["runs"]]
                 for r in load(OUT / "tool_compare_stored.csv") if r["programs_that_differ"] != "0"] or [["none", "", 0, 0, ""]]), ""]
    L += ["## 2. Scanner values (item 5)", "",
          "Source: `scanner_values.csv`, computed by `fb5_tools.py` from `scanner_rates.csv`. Old: all measured programs. "
          "New: programs that parse and hold code.", "",
          table(["quantity", "manuscript lines", "printed now", "old", "new", "old unrounded", "new unrounded", "note"],
                [[r["quantity"], r["manuscript_lines"], r["printed"], r["old_denominator_all_measured"],
                  r["new_denominator_parse_and_code"], r["old_unrounded"], r["new_unrounded"], r["note"]]
                 for r in load(OUT / "scanner_values.csv")]), ""]
    L += ["## 3. Code measures (items 5, 6 and 10)", "", "Source: `quality_values.csv`.", "",
          table(["item", "quantity", "manuscript lines", "printed now", "old", "new", "changes", "old unrounded", "new unrounded",
                 "source file and column", "preliminary value", "note"], V), ""]
    L += ["## 4. Checks", "", table(["check", "expected", "computed", "ok", "source"], checks), ""]
    (OUT / "NUMBERS_quality.md").write_text("\n".join(L), encoding="utf-8")
    bad = [c for c in checks if c[3] != "yes"]
    print(f"wrote {OUT.relative_to(ROOT)}/quality_*.csv and NUMBERS_quality.md; checks failed: {len(bad)}")
    for c in bad:
        print("  CHECK FAILED:", c)


if __name__ == "__main__":
    main()
