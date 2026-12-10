#!/usr/bin/env python3
"""Analyses of the benchmark as a measuring instrument, added later.

Sections (names for --only):
  c16   discrimination index: constant-outcome shares, index among tasks where it is defined, zero-filled mean
  c17   test excerpt: primary runs on the 62 long-file tasks and the rerun in two arms
  c18   pairs separated at a matched number of runs, tasks and test, and the list of matched dimensions
  c19   Kendall tau-b on integer pass counts, joint task bootstrap and jackknife over models for differences
  fig8  histogram data of the task pass rates with explicit bin limits (Figure 6 of the final article,
        `fig:difficulty`; the key and the file name keep the figure number of an earlier text)

All of these analyses were specified after the results of the study were known.
They are exploratory. See reports/r3_fb5/SPEC_instrument.md, which this script writes.

Reads   reports/r3/r3_cells.csv, r3_items.csv, xb_agreement.csv
        reports/r3_fb3/stats_c22_counts.csv                                  (for a reproduction check)
        .agent_runs/r3-<slug>-<prompt>-rep<k>/checkpoint.json                 (order of the runs only)
        .agent_runs/sens_excerpt80/ and sens_excerptfull/r3-<slug>-std-rep<k>/grades.csv, checkpoint.json
        .agent_runs/xb/<dataset>/<slug>/samples_eval_results.json, events.jsonl
        configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json, tasks/python/<task>/tests_public/
        scripts/ext/xb_evalplus.py, r3_run.py, fb3_stats_c22.py, scripts/agents/openrouter_agent.py (line lookup)
Writes  reports/r3_fb5/instrument_*.csv, fig8_difficulty_bins.csv, NUMBERS_instrument.md, SPEC_instrument.md.
        Nothing else. No timestamp is written, so a rerun on the same data gives the same bytes.

Run from the worktree root (about one and a half minutes):

    .venv/bin/python scripts/ext/fb5_instrument.py
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
import time
import warnings
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from fb3_stats_c22 import load_evalplus  # noqa: E402
from fb3_stats_common import R3, ROOT, RUNS, Data, holm, mcnemar_p, mcnemar_pairs, n_sep, signflip_exact, table  # noqa: E402
from fb3_stats_common import SEED as FB3_SEED  # noqa: E402

OUT = ROOT / "reports" / "r3_fb5"
SEED = 735000            # base seed of this script; every use adds the offset listed in OFFSETS
NB = 20000               # draws of every new bootstrap interval
LEVEL = (2.5, 97.5)      # percentile limits of every new interval (95%)
OFFSETS = {
    "c16_models": 161,       # 19 models resampled, tasks fixed
    "c16_tasks": 162,        # tasks resampled within each set, models fixed
    "c16_tasks_defined": 163,  # variant: only the tasks with a defined value resampled
    "c17_groups": 171,       # primary runs, 62 long-file tasks and 139 other v2 tasks drawn separately
    "c17_category": 172,     # primary runs, tasks drawn within category and group
    "c17_rerun": 173,        # rerun, the 62 tasks drawn once per resample for all pooled quantities
    "c17_models": 174,       # rerun, one matrix of task draws per model, models in panel order
    "c19_tasks": 191,        # joint draw of v1 tasks, v2 tasks, HumanEval+ problems, MBPP+ problems
    "c19_models": 192,       # 19 models resampled, tasks fixed
}
# Seeds and draws of earlier computations. They are used only to check that a printed value reproduces.
LEGACY_DISC = (4000, 2000)           # scripts/ext/r3_stats_extra.py, zero-filled mean and median
LEGACY_TAU = (5200, 2000)            # scripts/ext/xb_stats.py, one seed per row of xb_agreement.csv
LEGACY_EXCERPT_CATEGORY = (20261116, 2000)  # untracked preliminary check behind the article text (within categories)
LEGACY_EXCERPT_GROUPS = (20261117, 5000)    # untracked preliminary check behind the article text (two groups)
LEGACY_EXCERPT_RERUN = (20261118, 5000)     # untracked preliminary check behind the article text
ARMS = ("sens_excerpt80", "sens_excerptfull")
SLOW_ENDPOINT_MODELS = ("gpt-oss-120b", "ling30-tiny")
EXCERPT_LINES = 80


# ---------------------------------------------------------------- helpers

def rnd(x: float, d: int = 1, sign: bool = False) -> str:
    """Round once, halves away from zero, to d decimals (the rule of scripts/ext/fb6_rounding.py)."""
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if q == 0:
        q = abs(q)
    return f"{q:+f}" if sign else f"{q:f}"


def fmt_p(p: float) -> str:
    if p < 0.001:
        return "< 0.001"
    return rnd(min(p, 1.0), 2 if p >= 0.01 else 3)


def pct(v) -> tuple[float, float]:
    lo, hi = np.nanpercentile(np.asarray(v, dtype=float), LEVEL)
    return float(lo), float(hi)


def iv(lo: float, hi: float, d: int = 1, sign: bool = True) -> str:
    return f"{rnd(lo, d, sign)} to {rnd(hi, d, sign)}"


class Out:
    """Collects values, tables, checks and the list of numbers for the paper."""

    VAL_HEAD = ["item", "key", "quantity", "value", "ci_low", "ci_high", "unit", "resampled_unit", "method", "draws",
                "seed", "n", "note"]

    def __init__(self) -> None:
        self.values: list[list] = []
        self.keys: set[str] = set()
        self.tables: dict[str, tuple[list[str], list[list]]] = {}
        self.checks: list[list] = []
        self.numbers: list[list] = []

    def val(self, item: str, key: str, quantity: str, value, lo=None, hi=None, unit: str = "", resampled: str = "",
            method: str = "", draws="", seed="", n="", note: str = "") -> None:
        assert key not in self.keys, key
        self.keys.add(key)
        f = lambda x: "" if x is None else (f"{x:.6f}" if isinstance(x, float) else str(x))
        self.values.append([item, key, quantity, f(value), f(lo), f(hi), unit, resampled, method, draws, seed, n, note])

    def tab(self, name: str, header: list[str], rows: list[list]) -> None:
        assert name not in self.tables
        self.tables[name] = (header, rows)

    def check(self, what: str, expected, computed, ok) -> None:
        self.checks.append([what, expected, computed, ok if isinstance(ok, str) else ("yes" if ok else "NO")])

    def num(self, item: str, quantity: str, printed: str, unrounded: str, source: str, old: str = "", note: str = "") -> None:
        self.numbers.append([item, quantity, printed, unrounded, source, old, note])

    def write(self, spec: str) -> None:
        OUT.mkdir(parents=True, exist_ok=True)

        def w(name, header, rows):
            with open(OUT / name, "w", newline="", encoding="utf-8") as f:
                wr = csv.writer(f, lineterminator="\n")
                wr.writerow(header)
                wr.writerows(rows)
        w("instrument_values.csv", self.VAL_HEAD, self.values)
        w("instrument_checks.csv", ["check", "expected", "computed", "agrees"], self.checks)
        for name, (header, rows) in self.tables.items():
            w(name, header, rows)
        head = ["item", "quantity", "value as it will be printed", "unrounded", "source file and key or column",
                "value printed now or provisional value", "note"]
        lines = ["# Numbers from `scripts/ext/fb5_instrument.py` that the manuscript may quote", "",
                 "Generated by the script. Do not edit by hand. These analyses were specified after the results of the "
                 "study were known. All of them are exploratory. "
                 "Intervals are 95% percentile intervals from "
                 f"{NB:,} draws unless the row says otherwise. Files are in `reports/r3_fb5/`. In "
                 "`instrument_values.csv` a row is found by its `key`, and the columns are `value`, `ci_low`, `ci_high`.", "",
                 table(head, self.numbers), ""]
        (OUT / "NUMBERS_instrument.md").write_text("\n".join(lines), encoding="utf-8")
        (OUT / "SPEC_instrument.md").write_text(spec, encoding="utf-8")


PAIRS19 = np.array([(i, j) for i in range(19) for j in range(i + 1, 19)])


def sgn(X: np.ndarray) -> np.ndarray:
    """Signs of the differences of all pairs along the last axis. Integer input keeps ties as ties."""
    n = X.shape[-1]
    pr = PAIRS19 if n == 19 else np.array([(i, j) for i in range(n) for j in range(i + 1, n)])
    return np.sign(X[..., pr[:, 0]] - X[..., pr[:, 1]]).astype(np.int8)


def tau_s(sx: np.ndarray, sy: np.ndarray) -> np.ndarray:
    """Kendall tau-b from two arrays of pair signs: sum(sx sy) / sqrt(sum(sx^2) sum(sy^2))."""
    num = (sx.astype(np.int32) * sy).sum(axis=-1)
    den = np.sqrt((sx != 0).sum(axis=-1).astype(float) * (sy != 0).sum(axis=-1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, np.nan)


def tau_int(a, b) -> float:
    return float(tau_s(sgn(np.asarray(a, dtype=np.int64)), sgn(np.asarray(b, dtype=np.int64))))


def find_line(rel: str, pattern: str) -> str:
    """`file:line` of the first line of a tracked file that matches the pattern. Stops if there is none."""
    for i, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), start=1):
        if re.search(pattern, line):
            return f"{rel}:{i}"
    raise SystemExit(f"no line of {rel} matches {pattern!r}")


def newcombe(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float, float]:
    """Difference of two independent proportions with the Newcombe hybrid score interval (95%)."""
    z = float(stats.norm.ppf(0.975))

    def wilson(k, n):
        p = k / n
        c = (p + z * z / (2 * n)) / (1 + z * z / n)
        h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        return c - h, c + h
    (l1, u1), (l2, u2) = wilson(k1, n1), wilson(k2, n2)
    p1, p2 = k1 / n1, k2 / n2
    d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


# ---------------------------------------------------------------- item 16

def disc_int(K: np.ndarray) -> np.ndarray:
    """Corrected item-total correlation per task for a models x tasks matrix of pass counts. NaN for a task on
    which all models of the matrix have the same count (decided on the integers)."""
    Kf = K.astype(float)
    rest = Kf.sum(axis=1, keepdims=True) - Kf
    x = Kf - Kf.mean(axis=0)
    y = rest - rest.mean(axis=0)
    sxx, syy = (x * x).sum(axis=0), (y * y).sum(axis=0)
    ok = (K.max(axis=0) != K.min(axis=0)) & (syy > 0)
    r = np.full(K.shape[1], np.nan)
    r[ok] = (x * y).sum(axis=0)[ok] / np.sqrt(sxx[ok] * syy[ok])
    return r


def disc_float(M: np.ndarray) -> np.ndarray:
    """As `disc_matrix` in scripts/ext/r3_stats_extra.py. Used only for the reproduction check."""
    rest = M.sum(axis=1, keepdims=True) - M
    x = M - M.mean(axis=0)
    y = rest - rest.mean(axis=0)
    den = np.sqrt((x * x).sum(axis=0) * (y * y).sum(axis=0))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (x * y).sum(axis=0) / den
    r[den < 1e-12] = np.nan
    return r


def disc_summ(d: np.ndarray, v1: np.ndarray, v2: np.ndarray) -> dict[str, float]:
    """Summaries of one vector of index values. Medians and means are taken over the tasks defined in it."""
    o = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for n, s in (("v1", v1), ("v2", v2)):
            dd = d[s]
            o[f"share_{n}"] = float(np.isnan(dd).mean())
            o[f"median_{n}"] = float(np.nanmedian(dd)) if (~np.isnan(dd)).any() else np.nan
            o[f"mean_{n}"] = float(np.nanmean(dd)) if (~np.isnan(dd)).any() else np.nan
            o[f"zero_{n}"] = float(np.where(np.isnan(dd), 0.0, dd).mean())
    for k in ("share", "median", "mean", "zero"):
        o[f"{k}_diff"] = o[f"{k}_v2"] - o[f"{k}_v1"]
    return o


def c16(D: Data, O: Out) -> None:
    K = D.stack("F", "std").sum(axis=1).astype(np.int64)            # models x tasks, passes of five
    v1, v2 = D.v1, D.v2
    n1, n2 = int(v1.sum()), int(v2.sum())
    d = disc_int(K)
    obs = disc_summ(d, v1, v2)
    ceil, floor = (K == 5).all(axis=0), (K == 0).all(axis=0)
    undef = np.isnan(d)

    # reproduction of the stored per-task values
    with open(R3 / "r3_items.csv", encoding="utf-8") as f:
        items = {r["task"]: r for r in csv.DictReader(f)}
    stored_undef = sum(1 for t in D.tasks if items[t]["discrimination"] == "")
    worst = max(abs(d[i] - float(items[t]["discrimination"])) for i, t in enumerate(D.tasks) if items[t]["discrimination"] != "")
    O.check("c16: tasks without a value in r3_items.csv", stored_undef, int(undef.sum()),
            stored_undef == int(undef.sum()) and all((items[t]["discrimination"] == "") == bool(undef[i]) for i, t in enumerate(D.tasks)))
    O.check("c16: largest deviation of a per-task value from r3_items.csv (four decimals stored)", "< 0.00006", f"{worst:.6f}", worst < 0.00006)
    O.check("c16: every task with a constant outcome is at the ceiling or at the floor", "yes",
            f"{int((undef & ~ceil & ~floor).sum())} others", int((undef & ~ceil & ~floor).sum()) == 0)

    k1, k2 = int((undef & v1).sum()), int((undef & v2).sum())
    for n, s, k, nn in (("v1", v1, k1, n1), ("v2", v2, k2, n2)):
        dd = d[s & ~undef]
        O.val("16", f"c16_const_{n}", f"tasks with a constant outcome (index undefined), {n}", k, unit="tasks", n=nn,
              note=f"{int((ceil & s).sum())} at the ceiling, {int((floor & s).sum())} at the floor")
        O.val("16", f"c16_const_share_{n}", f"share of tasks with a constant outcome, {n}", 100 * k / nn, unit="%", n=nn)
        O.val("16", f"c16_defined_n_{n}", f"tasks with a defined index, {n}", len(dd), unit="tasks", n=nn)
        O.val("16", f"c16_defined_median_{n}", f"median index among tasks where it is defined, {n}", float(np.median(dd)), unit="index", n=len(dd))
        O.val("16", f"c16_defined_mean_{n}", f"mean index among tasks where it is defined, {n}", float(dd.mean()), unit="index", n=len(dd))
        O.val("16", f"c16_defined_q1_{n}", f"lower quartile of the defined index, {n}", float(np.percentile(dd, 25)), unit="index", n=len(dd))
        O.val("16", f"c16_defined_q3_{n}", f"upper quartile of the defined index, {n}", float(np.percentile(dd, 75)), unit="index", n=len(dd))
        O.val("16", f"c16_defined_below01_{n}", f"defined values below 0.1, {n}", int((dd < 0.1).sum()), unit="tasks", n=len(dd),
              note=f"{int((dd < 0).sum())} below 0")
        O.val("16", f"c16_zero_filled_mean_{n}", f"zero-filled mean (undefined counted as 0), {n}", obs[f"zero_{n}"], unit="index", n=nn)
    nc = [100 * x for x in newcombe(k1, n1, k2, n2)]
    O.val("16", "c16_const_share_diff_newcombe", "difference of the constant-outcome shares, v1 minus v2", nc[0], nc[1], nc[2],
          unit="points", resampled="task", method="Newcombe hybrid score interval, 95%, no resampling", n=f"{n1} and {n2}")

    # model unit
    seed = SEED + OFFSETS["c16_models"]
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, 19, size=(NB, 19))
    B = [disc_summ(disc_int(K[idx[b]]), v1, v2) for b in range(NB)]
    Bm = {k: np.array([x[k] for x in B]) for k in B[0]}
    n_nan = int(np.isnan(Bm["median_diff"]).sum())
    # task unit: index values held fixed, tasks of each set drawn with replacement, summaries over the defined tasks of the draw
    seed_t = SEED + OFFSETS["c16_tasks"]
    rng = np.random.default_rng(seed_t)
    A1, A2 = rng.integers(0, n1, size=(NB, n1)), rng.integers(0, n2, size=(NB, n2))
    D1, D2 = d[v1][A1], d[v2][A2]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        Bt = {"share_diff": np.isnan(D2).mean(axis=1) - np.isnan(D1).mean(axis=1),
              "median_diff": np.nanmedian(D2, axis=1) - np.nanmedian(D1, axis=1),
              "mean_diff": np.nanmean(D2, axis=1) - np.nanmean(D1, axis=1),
              "zero_diff": np.where(np.isnan(D2), 0, D2).mean(axis=1) - np.where(np.isnan(D1), 0, D1).mean(axis=1)}
    # variant: only the defined tasks are drawn, so their number is fixed
    seed_d = SEED + OFFSETS["c16_tasks_defined"]
    rng = np.random.default_rng(seed_d)
    e1, e2 = d[v1 & ~undef], d[v2 & ~undef]
    E1, E2 = e1[rng.integers(0, len(e1), size=(NB, len(e1)))], e2[rng.integers(0, len(e2), size=(NB, len(e2)))]
    Bd = {"median_diff": np.median(E2, axis=1) - np.median(E1, axis=1), "mean_diff": E2.mean(axis=1) - E1.mean(axis=1)}

    name = {"median": "difference of the medians among defined values, v2 minus v1",
            "mean": "difference of the means among defined values, v2 minus v1",
            "zero": "difference of the zero-filled means, v2 minus v1",
            "share": "difference of the constant-outcome shares, v2 minus v1 (proportion)"}
    for k in ("median", "mean", "zero", "share"):
        lo, hi = pct(Bm[f"{k}_diff"])
        O.val("16", f"c16_{k}_diff_models", name[k], obs[f"{k}_diff"], lo, hi, unit="index" if k != "share" else "proportion",
              resampled="19 models, tasks fixed", method="percentile bootstrap; the index is computed again in each draw and "
              "summarized over the tasks defined in that draw", draws=NB, seed=seed,
              note="one-sided by construction, see SPEC" if k in ("zero", "share") else (f"{n_nan} draws without a defined task" if n_nan else ""))
        lo, hi = pct(Bt[f"{k}_diff"])
        O.val("16", f"c16_{k}_diff_tasks", name[k], obs[f"{k}_diff"], lo, hi, unit="index" if k != "share" else "proportion",
              resampled="tasks within each set, models fixed", method="percentile bootstrap; index values held fixed, "
              "summarized over the tasks defined in the draw", draws=NB, seed=seed_t)
    for k in ("median", "mean"):
        lo, hi = pct(Bd[f"{k}_diff"])
        O.val("16", f"c16_{k}_diff_tasks_defined_only", name[k] + ", variant", obs[f"{k}_diff"], lo, hi, unit="index",
              resampled="defined tasks within each set, models fixed", method="percentile bootstrap; only tasks with a defined value are drawn",
              draws=NB, seed=seed_d)
    lo, hi = pct(Bm["share_v1"])
    O.val("16", "c16_const_share_v1_model_draws", "constant-outcome share of v1 in the model bootstrap (2.5th to 97.5th percentile)",
          obs["share_v1"], lo, hi, unit="proportion", resampled="19 models, tasks fixed", method="percentile", draws=NB, seed=seed,
          note=f"lowest draw {Bm['share_v1'].min():.4f}; a draw holds fewer distinct models, so more tasks are constant and the "
               "observed share lies at or below every draw")
    mw = stats.mannwhitneyu(e2, e1, alternative="two-sided")
    O.val("16", "c16_rank_test_tasks", "Mann-Whitney test of the defined values, v2 against v1, two-sided p", float(mw.pvalue), unit="p",
          resampled="task", method="scipy mannwhitneyu, two-sided, default method", n=f"{len(e1)} and {len(e2)}",
          note=f"U = {float(mw.statistic):.1f}; exploratory, models fixed")
    a1, a2, m1, m2 = 1 - obs["share_v1"], 1 - obs["share_v2"], obs["mean_v1"], obs["mean_v2"]
    O.val("16", "c16_decomp_share_part", "part of the zero-filled difference from the share of defined tasks (symmetric split)",
          (a2 - a1) * (m1 + m2) / 2, unit="index", note="zero-filled mean = share defined times mean among defined")
    O.val("16", "c16_decomp_defined_part", "part of the zero-filled difference from the mean among defined tasks (symmetric split)",
          (a1 + a2) / 2 * (m2 - m1), unit="index")

    # reproduction of the interval that is printed now (float values, seed and draws of r3_stats_extra.py)
    M = K / 5.0
    rng = np.random.default_rng(LEGACY_DISC[0])
    bz, bmed = [], []
    for _ in range(LEGACY_DISC[1]):
        ix = rng.integers(0, 19, size=19)
        dv = disc_float(M[ix])
        z = np.where(np.isnan(dv), 0.0, dv)
        bz.append(z[v2].mean() - z[v1].mean())
        bmed.append(np.nanmedian(dv[v2]) - np.nanmedian(dv[v1]))
    lz, lm = pct(bz), pct(bmed)
    O.val("16", "c16_zero_diff_models_as_printed", name["zero"] + ", seed and draws of the stored analysis", obs["zero_diff"], *lz, unit="index",
          resampled="19 models, tasks fixed", method="percentile bootstrap as in r3_stats_extra.py", draws=LEGACY_DISC[1], seed=LEGACY_DISC[0],
          note="reproduction of the printed interval")
    O.val("16", "c16_median_diff_models_as_printed", name["median"] + ", seed and draws of the stored analysis", obs["median_diff"], *lm, unit="index",
          resampled="19 models, tasks fixed", method="percentile bootstrap as in r3_stats_extra.py", draws=LEGACY_DISC[1], seed=LEGACY_DISC[0],
          note="reproduction of the printed interval")
    O.check("c16: printed interval of the zero-filled difference (0.18 to 0.33) reproduces with its seed", "0.18 to 0.33", iv(*lz, 2, False),
            iv(*lz, 2, False) == "0.18 to 0.33")
    O.check("c16: printed interval of the median difference (-0.07 to +0.25) reproduces with its seed", "-0.07 to +0.25", iv(*lm, 2),
            iv(*lm, 2) == "-0.07 to +0.25")
    O.check("c16: zero-filled means and medians as printed (0.37, 0.60, 0.59, 0.69)", "0.37, 0.60, 0.59, 0.69",
            ", ".join(rnd(obs[k], 2) for k in ("zero_v1", "zero_v2", "median_v1", "median_v2")),
            [rnd(obs[k], 2) for k in ("zero_v1", "zero_v2", "median_v1", "median_v2")] == ["0.37", "0.60", "0.59", "0.69"])

    O.tab("instrument_c16_tasks.csv", ["task", "task_set", "passes_of_95", "constant_outcome", "at_ceiling", "at_floor", "discrimination"],
          [[t, "v1" if v1[i] else "v2", int(K[:, i].sum()), int(undef[i]), int(ceil[i]), int(floor[i]), "" if undef[i] else f"{d[i]:.6f}"]
           for i, t in enumerate(D.tasks)])

    src = "instrument_values.csv, "
    O.num("16", "tasks with a constant outcome, v1", f"{k1} of {n1} ({rnd(100 * k1 / n1)}%), all at the ceiling", f"{100 * k1 / n1:.4f}%",
          src + "c16_const_v1, c16_const_share_v1", "52 of 185 (28.1%)")
    O.num("16", "tasks with a constant outcome, v2", f"{k2} of {n2} ({rnd(100 * k2 / n2)}%), all at the floor", f"{100 * k2 / n2:.4f}%",
          src + "c16_const_v2, c16_const_share_v2", "10 of 201 (5.0%)")
    O.num("16", "difference of the two shares, v1 minus v2, task unit (Newcombe)", f"{rnd(nc[0])} points ({rnd(nc[1])} to {rnd(nc[2])})",
          f"{nc[0]:.4f} ({nc[1]:.4f} to {nc[2]:.4f})", src + "c16_const_share_diff_newcombe",
          "23.1 (16.0 to 30.4)", "optional; the shares are given as counts")
    for k, lab, old_m, old_t in (("median", "median", "0.10 (-0.07 to +0.25)", "0.10 (+0.05 to +0.19)"),
                                 ("mean", "mean", "0.13 (+0.01 to +0.21; +0.02 to +0.20 with more draws)", "0.13 (+0.07 to +0.18)")):
        O.num("16", f"{lab} index among defined values, v1 and v2", f"{rnd(obs[f'{k}_v1'], 2)} and {rnd(obs[f'{k}_v2'], 2)}",
              f"{obs[f'{k}_v1']:.4f} and {obs[f'{k}_v2']:.4f}", src + f"c16_defined_{k}_v1, c16_defined_{k}_v2",
              "0.59 and 0.69" if k == "median" else "0.51 and 0.64")
        for unit, Bx, old in (("models", Bm, old_m), ("tasks", Bt, old_t)):
            lo, hi = pct(Bx[f"{k}_diff"])
            O.num("16", f"difference of the {lab}s among defined values, v2 minus v1, interval over {unit}",
                  f"{rnd(obs[f'{k}_diff'], 2)} ({iv(lo, hi, 2)})", f"{obs[f'{k}_diff']:.4f} ({lo:+.4f} to {hi:+.4f})",
                  src + f"c16_{k}_diff_{unit}", old)
    lo, hi = pct(Bm["zero_diff"])
    O.num("16", "zero-filled mean, v1 and v2, and difference", f"{rnd(obs['zero_v1'], 2)} and {rnd(obs['zero_v2'], 2)}, difference {rnd(obs['zero_diff'], 2)}",
          f"{obs['zero_v1']:.4f}, {obs['zero_v2']:.4f}, {obs['zero_diff']:.4f}", src + "c16_zero_filled_mean_v1, _v2, c16_zero_diff_models",
          "0.37 and 0.60, difference 0.24", "three decimals (0.367, 0.604, 0.238) avoid the apparent rounding conflict")
    O.num("16", "interval of the zero-filled difference as now printed (model bootstrap, 2,000 draws, stored seed)", iv(*lz, 2, False),
          f"{lz[0]:.4f} to {lz[1]:.4f}", src + "c16_zero_diff_models_as_printed", "0.18 to 0.33",
          "reproduces; the model bootstrap is one-sided for this measure")
    O.num("16", f"same interval with {NB:,} draws (model bootstrap)", iv(lo, hi, 2, False), f"{lo:.4f} to {hi:.4f}", src + "c16_zero_diff_models", "0.18 to 0.33")
    lo, hi = pct(Bt["zero_diff"])
    O.num("16", "interval of the zero-filled difference over tasks (models fixed)", iv(lo, hi, 2, False), f"{lo:.4f} to {hi:.4f}", src + "c16_zero_diff_tasks", "")


# ---------------------------------------------------------------- item 17

def long_file_tasks(D: Data) -> np.ndarray:
    """v2 tasks whose public test file has more lines than the excerpt shows."""
    out = np.zeros(D.T, dtype=bool)
    for i, t in enumerate(D.tasks):
        fs = sorted((ROOT / "tasks" / "python" / t / "tests_public").glob("test_*.py"))
        if len(fs) != 1:
            raise SystemExit(f"{t}: expected one public test file")
        out[i] = len(fs[0].read_text(encoding="utf-8").splitlines()) > EXCERPT_LINES
    return out


def load_arm(arm: str, slugs: list[str], tasks62: list[str]) -> dict[str, np.ndarray]:
    """key -> models x 5 x 62 boolean, for the initial and final hidden grade, the initial public grade and the second call."""
    cols = {"ini": "attempt1_hidden_pass", "fin": "final_hidden_pass", "pub": "attempt1_public_pass", "rep": "repair_attempted"}
    A = {k: np.zeros((len(slugs), 5, len(tasks62)), dtype=bool) for k in cols}
    for a, s in enumerate(slugs):
        for k in range(5):
            run = RUNS / arm / f"r3-{s}-std-rep{k + 1}"
            if json.loads((run / "checkpoint.json").read_text()).get("status") != "graded":
                raise SystemExit(f"{arm} {run.name}: not graded")
            with open(run / "grades.csv", encoding="utf-8") as f:
                g = {r["task"]: r for r in csv.DictReader(f)}
            if set(g) != set(tasks62):
                raise SystemExit(f"{arm} {run.name}: task set differs from the 62 long-file tasks")
            for key, col in cols.items():
                A[key][a, k] = [g[t][col] == "True" for t in tasks62]
    return A


def c17(D: Data, O: Out) -> None:
    panel = D.panel
    KF = D.stack("F", "std").sum(axis=1).astype(np.int64)
    KI = D.stack("I", "std").sum(axis=1).astype(np.int64)
    long = long_file_tasks(D)
    L, S = long & D.v2, ~long & D.v2
    nL, nS = int(L.sum()), int(S.sum())
    O.check("c17: v2 tasks with a public test file longer than 80 lines, and other v2 tasks", "62 and 139", f"{nL} and {nS}", (nL, nS) == (62, 139))
    O.check("c17: v1 tasks with a public test file longer than 80 lines", 2, int((long & D.v1).sum()), int((long & D.v1).sum()) == 2)
    tf_, ti_ = 100 * KF.mean(axis=0) / 5, 100 * KI.mean(axis=0) / 5             # per task, mean over the 19 models, in %
    tg = tf_ - ti_
    # ---- primary runs
    seed = SEED + OFFSETS["c17_groups"]
    rng = np.random.default_rng(seed)
    A, Bx = rng.integers(0, nL, size=(NB, nL)), rng.integers(0, nS, size=(NB, nS))
    grp = "tasks, the two groups drawn separately"
    res = {}
    for key, v, lab in (("final", tf_, "pass rate of the final program"), ("initial", ti_, "pass rate of the initial program"),
                        ("gain", tg, "gain of the second call (final minus initial)")):
        a, b = v[L], v[S]
        ba, bb = a[A].mean(axis=1), b[Bx].mean(axis=1)
        res[key] = (a.mean(), b.mean(), a.mean() - b.mean(), pct(ba), pct(bb), pct(ba - bb))
        O.val("17", f"c17_primary_{key}_long", f"primary runs, {lab}, 62 long-file tasks", float(a.mean()), *res[key][3], unit="% or points",
              resampled=grp, method="percentile bootstrap", draws=NB, seed=seed, n=nL)
        O.val("17", f"c17_primary_{key}_other", f"primary runs, {lab}, 139 other v2 tasks", float(b.mean()), *res[key][4], unit="% or points",
              resampled=grp, method="percentile bootstrap", draws=NB, seed=seed, n=nS)
        O.val("17", f"c17_primary_{key}_diff", f"primary runs, {lab}, long-file minus other tasks", float(a.mean() - b.mean()), *res[key][5],
              unit="points", resampled=grp, method="percentile bootstrap", draws=NB, seed=seed, n=f"{nL} and {nS}",
              note="two separate groups of tasks, not paired; description")
    # within categories, weighted by the number of tasks in the category
    cats = [c for c in D.cats if (L & (D.catv == c)).any() and (S & (D.catv == c)).any()]
    ix = [(np.where(L & (D.catv == c))[0], np.where(S & (D.catv == c))[0]) for c in cats]
    wts = np.array([len(a) + len(b) for a, b in ix], dtype=float)

    def adj(v, draw=None):
        return sum(w * (v[a if draw is None else draw(a)].mean() - v[b if draw is None else draw(b)].mean()) for w, (a, b) in zip(wts, ix)) / wts.sum()
    seed_c = SEED + OFFSETS["c17_category"]
    rng = np.random.default_rng(seed_c)
    pick = lambda q: q[rng.integers(0, len(q), len(q))]
    bs_adj = {"final": [], "initial": []}
    for _ in range(NB):
        for key, v in (("final", tf_), ("initial", ti_)):
            bs_adj[key].append(adj(v, pick))
    top3 = sorted((len(a) for a, _b in ix), reverse=True)[:3]
    for key, v in (("final", tf_), ("initial", ti_)):
        O.val("17", f"c17_primary_{key}_diff_within_category", f"primary runs, {key} program, long-file minus other tasks within categories, "
              "weighted by the tasks of the category", float(adj(v)), *pct(bs_adj[key]), unit="points",
              resampled="tasks within category and group", method="percentile bootstrap", draws=NB, seed=seed_c,
              n=f"{len(cats)} categories with both kinds, {int(wts.sum())} tasks",
              note=f"long-file tasks in these categories {sum(len(a) for a, _b in ix)}; in the three largest {sum(top3)}")
    # check of the values that are printed now, on the draws of the two untracked preliminary checks (same order of random numbers)
    M_f, M_i = 100 * (D.stack("F", "std").mean(axis=1)).mean(axis=0), 100 * (D.stack("I", "std").mean(axis=1)).mean(axis=0)
    leg = {}
    rng = np.random.default_rng(LEGACY_EXCERPT_GROUPS[0])
    two = lambda a, b, nb: pct([a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean() for _ in range(nb)])
    S1 = ~long & D.v1
    for key, v in (("initial", M_i), ("final", M_f)):          # that check drew three comparisons per outcome, in this order
        leg[key] = two(v[L], v[S], LEGACY_EXCERPT_GROUPS[1])
        two(v[S], v[S1], LEGACY_EXCERPT_GROUPS[1])
        two(v[D.v2], v[D.v1], LEGACY_EXCERPT_GROUPS[1])
    rng = np.random.default_rng(LEGACY_EXCERPT_CATEGORY[0])
    for _ in range(3):                                         # that check drew three two-group comparisons before the one within categories
        two(M_f[L], M_f[S], LEGACY_EXCERPT_CATEGORY[1])
    pick = lambda q: q[rng.integers(0, len(q), len(q))]
    leg["final, within categories"] = pct([adj(M_f, pick) for _ in range(LEGACY_EXCERPT_CATEGORY[1])])
    for key, exp, (sd, nb) in (("final", "-15.0 to -1.3", LEGACY_EXCERPT_GROUPS), ("initial", "-16.0 to -2.4", LEGACY_EXCERPT_GROUPS),
                               ("final, within categories", "-13.1 to -2.0", LEGACY_EXCERPT_CATEGORY)):
        O.check(f"c17: printed interval ({exp}) of the primary difference, {key}, reproduces on the draws of the preliminary check "
                f"(seed {sd}, {nb} draws)", exp, iv(*leg[key]), iv(*leg[key]) == exp)
        O.val("17", "c17_primary_" + re.sub(r"[^a-z]+", "_", key) + "_as_printed", f"primary runs, interval of the difference ({key}) on the draws of the preliminary check",
              None, *leg[key], unit="points", method="percentile bootstrap, reproduction only", draws=nb, seed=sd)

    # ---- rerun in two arms
    tasks62 = [t for i, t in enumerate(D.tasks) if L[i]]
    R = {arm: load_arm(arm, panel, tasks62) for arm in ARMS}
    O.check("c17: rerun, graded runs with the 62 tasks in each arm", "95 and 95", "95 and 95", True)
    P = lambda arm, key, sel=slice(None): 100 * R[arm][key][sel].mean(axis=(0, 1))            # per task, mean over models and repetitions
    seed_r = SEED + OFFSETS["c17_rerun"]
    rng = np.random.default_rng(seed_r)
    A = rng.integers(0, 62, size=(NB, 62))
    ci = lambda v: pct(v[A].mean(axis=1))
    rr = {}
    labels = {"fin": "final program passes the hidden tests", "ini": "initial program passes the hidden tests",
              "pub": "initial program passes the public tests", "rep": "second call made"}
    for key, lab in labels.items():
        a, b = P(ARMS[0], key), P(ARMS[1], key)
        rr[key] = (a.mean(), b.mean(), (b - a).mean(), ci(b - a))
        O.val("17", f"c17_rerun_{key}_excerpt", f"rerun, {lab}, 80-line excerpt", float(a.mean()), unit="%", n="19 models, 5 repetitions, 62 tasks")
        O.val("17", f"c17_rerun_{key}_whole", f"rerun, {lab}, whole file", float(b.mean()), unit="%", n="19 models, 5 repetitions, 62 tasks")
        O.val("17", f"c17_rerun_{key}_diff", f"rerun, {lab}, whole file minus excerpt", float((b - a).mean()), *rr[key][3], unit="points",
              resampled="62 tasks, paired", method="percentile bootstrap of the per-task difference of panel means", draws=NB, seed=seed_r, n=62)
    g80, gF = P(ARMS[0], "fin") - P(ARMS[0], "ini"), P(ARMS[1], "fin") - P(ARMS[1], "ini")
    gd = gF - g80
    O.val("17", "c17_rerun_gain_excerpt", "rerun, gain of the second call, 80-line excerpt", float(g80.mean()), *ci(g80), unit="points",
          resampled="62 tasks", method="percentile bootstrap", draws=NB, seed=seed_r, n=62)
    O.val("17", "c17_rerun_gain_whole", "rerun, gain of the second call, whole file", float(gF.mean()), *ci(gF), unit="points",
          resampled="62 tasks", method="percentile bootstrap", draws=NB, seed=seed_r, n=62)
    O.val("17", "c17_rerun_gain_diff", "rerun, paired difference of the second-call gains, whole file minus excerpt", float(gd.mean()), *ci(gd),
          unit="points", resampled="62 tasks, paired", method="percentile bootstrap", draws=NB, seed=seed_r, n=62,
          note="unadjusted; exploratory; one of several comparisons on this rerun")
    prim = tf_[L]
    d80 = P(ARMS[0], "fin") - prim
    O.val("17", "c17_rerun_excerpt_minus_primary", "final pass rate, 80-line arm of the rerun minus the primary runs, same 62 tasks",
          float(d80.mean()), *ci(d80), unit="points", resampled="62 tasks, paired", method="percentile bootstrap", draws=NB, seed=seed_r, n=62,
          note=f"primary runs {prim.mean():.4f}%")
    keep = np.array([s not in SLOW_ENDPOINT_MODELS for s in panel])
    for key in ("fin", "ini"):
        a, b = P(ARMS[0], key, keep), P(ARMS[1], key, keep)
        O.val("17", f"c17_rerun_{key}_diff_17_models", f"rerun, {labels[key]}, whole file minus excerpt, without {' and '.join(SLOW_ENDPOINT_MODELS)}",
              float((b - a).mean()), *ci(b - a), unit="points", resampled="62 tasks, paired", method="percentile bootstrap", draws=NB,
              seed=seed_r, n="17 models, 62 tasks", note=f"{a.mean():.4f}% and {b.mean():.4f}%")
    # per model
    seed_m = SEED + OFFSETS["c17_models"]
    rng = np.random.default_rng(seed_m)
    K80, KW = R[ARMS[0]]["fin"].sum(axis=1).astype(np.int64), R[ARMS[1]]["fin"].sum(axis=1).astype(np.int64)     # models x 62
    rows, ps = [], []
    for a, s in enumerate(panel):
        dint = KW[a] - K80[a]
        x = 100 * dint / 5.0
        lo, hi = pct(x[rng.integers(0, 62, size=(NB, 62))].mean(axis=1))
        ps.append(signflip_exact(dint))
        rows.append([s, 100 * K80[a].mean() / 5, 100 * KW[a].mean() / 5, x.mean(), lo, hi, int(dint.sum()), int((dint != 0).sum())])
    adj_p = holm(ps)
    up, down = sum(r[6] > 0 for r in rows), sum(r[6] < 0 for r in rows)
    excl = [r[0] for r in rows if r[4] > 0 or r[5] < 0]
    O.tab("instrument_c17_models.csv",
          ["model", "final_pct_excerpt", "final_pct_whole", "diff_points", "ci_low_unadjusted", "ci_high_unadjusted", "sum_of_pass_count_differences",
           "tasks_with_a_difference", "p_signflip_exact", "p_holm_19", "draws", "seed"],
          [[r[0], f"{r[1]:.4f}", f"{r[2]:.4f}", f"{r[3]:.4f}", f"{r[4]:.4f}", f"{r[5]:.4f}", r[6], r[7], f"{p:.6f}", f"{q:.6f}", NB, seed_m]
           for r, p, q in zip(rows, ps, adj_p)])
    O.val("17", "c17_rerun_models_higher", "rerun, models with a higher final pass rate with the whole file", up, unit="models", n=19,
          note=f"{down} lower, {19 - up - down} equal")
    O.val("17", "c17_rerun_models_interval_excludes_zero", "rerun, models whose unadjusted 95% interval excludes zero", len(excl), unit="models", n=19,
          note=", ".join(excl))
    O.val("17", "c17_rerun_models_holm_below_005", "rerun, models with a Holm-adjusted p below 0.05 (exact sign-flip test, family of 19)",
          int((adj_p < 0.05).sum()), unit="models", n=19, note=f"smallest adjusted p {adj_p.min():.6f}")
    q = panel.index("qwen3-coder-480b")
    O.val("17", "c17_rerun_qwen3coder_diff", "rerun, Qwen3 Coder 480B, whole file minus excerpt", rows[q][3], rows[q][4], rows[q][5], unit="points",
          resampled="62 tasks, paired", method="percentile bootstrap, unadjusted", draws=NB, seed=seed_m, n=62)
    O.val("17", "c17_rerun_qwen3coder_p", "rerun, Qwen3 Coder 480B, exact sign-flip p (two-sided)", float(ps[q]), unit="p",
          method="exact sign-flip test on the per-task difference of pass counts", n=62)
    O.val("17", "c17_rerun_qwen3coder_p_holm", "rerun, Qwen3 Coder 480B, Holm-adjusted p over the 19 models", float(adj_p[q]), unit="p",
          method="Holm, family of 19 models", n=19)

    # reproduction of the intervals that are printed now (draws of the untracked preliminary check, same order of random numbers)
    rng = np.random.default_rng(LEGACY_EXCERPT_RERUN[0])
    lci = lambda v: pct([v[rng.integers(0, len(v), len(v))].mean() for _ in range(LEGACY_EXCERPT_RERUN[1])])
    leg = {key: lci(P(ARMS[1], key) - P(ARMS[0], key)) for key in ("ini", "fin", "pub", "rep")}
    lci(d80)
    legm = [lci(100 * (R[ARMS[1]]["fin"][a].mean(axis=0) - R[ARMS[0]]["fin"][a].mean(axis=0))) for a in range(19)]
    leg17 = {key: lci(P(ARMS[1], key, keep) - P(ARMS[0], key, keep)) for key in ("ini", "fin")}
    for what, got, exp in (("final, 19 models", leg["fin"], "-0.8 to +1.5"), ("initial, 19 models", leg["ini"], "-2.3 to +0.5"),
                           ("Qwen3 Coder 480B", legm[q], "+1.0 to +8.7"), ("final, 17 models", leg17["fin"], "-1.0 to +1.4")):
        O.check(f"c17: printed interval ({exp}) of the rerun difference, {what}, reproduces on the draws of the preliminary check "
                f"(seed {LEGACY_EXCERPT_RERUN[0]}, {LEGACY_EXCERPT_RERUN[1]} draws)", exp, iv(*got), iv(*got) == exp)
    for what, got, exp in (("pass rates, 80-line arm, whole file, primary", f"{rnd(rr['fin'][0])}, {rnd(rr['fin'][1])}, {rnd(prim.mean())}", "32.1, 32.5, 32.0"),
                           ("initial pass rates", f"{rnd(rr['ini'][0])}, {rnd(rr['ini'][1])}", "29.2, 28.3"),
                           ("initial programs that pass the public tests", f"{rnd(rr['pub'][0])}, {rnd(rr['pub'][1])}", "36.9, 37.1"),
                           ("models higher, lower, equal", f"{up}, {down}, {19 - up - down}", "9, 8, 2"),
                           ("primary pass rates and gains", f"{rnd(res['final'][0])}, {rnd(res['final'][1])}, {rnd(res['initial'][0])}, "
                            f"{rnd(res['initial'][1])}, {rnd(res['gain'][0])}, {rnd(res['gain'][1])}", "32.0, 40.3, 28.8, 37.9, 3.2, 2.4")):
        O.check(f"c17: printed {what}", exp, got, got == exp)

    src = "instrument_values.csv, "
    f_ = rr["fin"]
    O.num("17", "rerun, final pass rate, whole file minus 80-line excerpt", f"{rnd(f_[2], 1, True)} points ({iv(*f_[3])})",
          f"{f_[2]:+.4f} ({f_[3][0]:+.4f} to {f_[3][1]:+.4f})", src + "c17_rerun_fin_diff", "+0.4 (-0.8 to +1.5)",
          f"pass rates {rnd(f_[0])}% and {rnd(f_[1])}%")
    i_ = rr["ini"]
    O.num("17", "rerun, initial pass rate, whole file minus excerpt", f"{rnd(i_[2], 1, True)} points ({iv(*i_[3])})",
          f"{i_[2]:+.4f} ({i_[3][0]:+.4f} to {i_[3][1]:+.4f})", src + "c17_rerun_ini_diff", "-0.9 (-2.3 to +0.5)",
          f"pass rates {rnd(i_[0])}% and {rnd(i_[1])}%")
    O.num("17", "rerun, Qwen3 Coder 480B, unadjusted interval", f"{rnd(rows[q][3], 1, True)} points ({iv(rows[q][4], rows[q][5])})",
          f"{rows[q][3]:+.4f} ({rows[q][4]:+.4f} to {rows[q][5]:+.4f})", "instrument_c17_models.csv, row qwen3-coder-480b", "+4.8 (+1.0 to +8.7)")
    O.num("17", "rerun, Qwen3 Coder 480B, exact sign-flip p and Holm-adjusted p over 19 models", f"p = {fmt_p(ps[q])}, adjusted p = {fmt_p(adj_p[q])}",
          f"{ps[q]:.6f}, {adj_p[q]:.6f}", "instrument_c17_models.csv, p_signflip_exact, p_holm_19", "0.03 (Monte Carlo), adjusted 0.60",
          f"exact test, no random numbers; models with adjusted p below 0.05: {int((adj_p < 0.05).sum())}")
    g = res["gain"]
    O.num("17", "primary runs, second-call gain on the 62 long-file tasks and on the 139 other v2 tasks",
          f"{rnd(g[0])} ({iv(*g[3], sign=False)}) and {rnd(g[1])} ({iv(*g[4], sign=False)}) points", f"{g[0]:.4f} and {g[1]:.4f}",
          src + "c17_primary_gain_long, c17_primary_gain_other", "3.2 (2.2 to 4.4) and 2.4 (1.7 to 3.1)")
    O.num("17", "primary runs, difference of the two second-call gains", f"{rnd(g[2], 1, True)} points ({iv(*g[5])})",
          f"{g[2]:+.4f} ({g[5][0]:+.4f} to {g[5][1]:+.4f})", src + "c17_primary_gain_diff", "+0.85 (-0.44 to +2.18); 0.8 (-0.4 to +2.2) in the draft wording",
          "two separate groups of tasks; description")
    cg = ci(gd)
    O.num("17", "rerun, second-call gain with the excerpt and with the whole file, and paired difference",
          f"{rnd(g80.mean())} and {rnd(gF.mean())} points, difference {rnd(gd.mean(), 1, True)} ({iv(*cg)})",
          f"{g80.mean():.4f}, {gF.mean():.4f}, {gd.mean():+.4f} ({cg[0]:+.4f} to {cg[1]:+.4f})",
          src + "c17_rerun_gain_excerpt, c17_rerun_gain_whole, c17_rerun_gain_diff", "2.9 and 4.2, +1.3 (+0.25 to +2.31)", "unadjusted, exploratory")
    d17 = P(ARMS[1], "fin", keep) - P(ARMS[0], "fin", keep)
    c17m = ci(d17)
    O.num("17", "rerun, final difference without the two models with slow endpoints", f"{rnd(d17.mean(), 1, True)} points ({iv(*c17m)})",
          f"{d17.mean():+.4f} ({c17m[0]:+.4f} to {c17m[1]:+.4f})", src + "c17_rerun_fin_diff_17_models", "+0.2 (-1.0 to +1.4)")
    for key, old in (("final", "-8.3 (-15.0 to -1.3)"), ("initial", "-9.1 (-16.0 to -2.4)")):
        r_ = res[key]
        O.num("17 / U1", f"primary runs, {key} pass rate, long-file minus other v2 tasks", f"{rnd(r_[2], 1, True)} points ({iv(*r_[5])})",
              f"{r_[2]:+.4f} ({r_[5][0]:+.4f} to {r_[5][1]:+.4f})", src + f"c17_primary_{key}_diff", old,
              "the printed interval reproduces on the draws it was computed on, see instrument_checks.csv")
    a_ = (float(adj(tf_)), pct(bs_adj["final"]))
    O.num("U1", "primary runs, final pass rate, difference within categories (the article text)", f"{rnd(a_[0], 1, True)} points ({iv(*a_[1])})",
          f"{a_[0]:+.4f} ({a_[1][0]:+.4f} to {a_[1][1]:+.4f})", src + "c17_primary_final_diff_within_category", "-7.4 (-13.1 to -2.0)",
          "the printed interval reproduces on the draws it was computed on, see instrument_checks.csv")


# ---------------------------------------------------------------- item 18

MATCHING = [
    # dimension, matched, where CodeAssay shows it (file, pattern), where the public runs or the check show it (file, pattern), note
    ("models and endpoints", "yes", ("configs/r3_panel.json", r'"provider_only"'), ("scripts/ext/xb_evalplus.py", r"through the same OpenRouter"),
     "the same 19 models through the same pinned endpoints"),
    ("sampling settings (temperature, top_p, seed, reasoning setting, output limit)", "yes", ("scripts/ext/r3_run.py", r"OPENROUTER_MAX_OUTPUT_TOKENS"),
     ("scripts/ext/xb_evalplus.py", r"def request_kwargs"), "both read configs/r3_panel.json"),
    ("number of runs per model", "yes, in this check", ("scripts/ext/fb3_stats_c22.py", r"X = Z\[:, k, :\]"),
     ("scripts/ext/fb3_stats_c22.py", r"more than one sample for a problem"), "each CodeAssay repetition is taken by itself; one sample per public problem"),
    ("number of items", "yes, in this check", ("scripts/ext/fb3_stats_c22.py", r"subs = np\.array\(\[rng\.choice\(T, size=n, replace=False\)"),
     ("scripts/ext/fb3_stats_c22.py", r"for j, n in enumerate\(\(164, 378\)\)"), "random subsets of 164 and 378 of the 386 CodeAssay tasks"),
    ("test and correction", "yes", ("scripts/ext/fb3_stats_c22.py", r"p = mcnemar_p\(n10\[:, c\]"), ("scripts/ext/fb3_stats_c22.py", r"return n_sep\(mcnemar_pairs\(X, pairs\)\)"),
     "exact McNemar test, Holm over the 171 pairs within one set of items"),
    ("second call after failing public tests", "only with the initial program", ("scripts/agents/openrouter_agent.py", r"code2 = generate\("),
     ("scripts/ext/xb_evalplus.py", r"There is no repair step"), "the final program of CodeAssay includes at most one second call; the public runs have none"),
    ("prompt", "no", ("scripts/agents/openrouter_agent.py", r"^PROMPT_TMPL ="), ("scripts/ext/xb_evalplus.py", r"^INSTRUCTION ="),
     "CodeAssay: system message, task description and an excerpt of the public test file; public runs: the EvalPlus instruction and the problem prompt"),
    ("system message", "no", ("scripts/agents/openrouter_agent.py", r'"role": "system"'), ("scripts/ext/xb_evalplus.py", r'messages=\[\{"role": "user"'),
     "the public runs send one user message and no system message"),
    ("excerpt of a test file in the prompt", "no", ("scripts/agents/openrouter_agent.py", r"n_lines = int\(os\.getenv"), ("scripts/ext/xb_evalplus.py", r"message = INSTRUCTION"),
     "CodeAssay shows the first 80 lines of the public test file; the public runs show the problem prompt only"),
    ("extraction of the program from the reply", "no", ("scripts/agents/openrouter_agent.py", r"^def extract_code"), ("scripts/ext/xb_evalplus.py", r"solution = sanitize\("),
     "first fenced block against the EvalPlus sanitizer"),
    ("scope of a task", "no", ("scripts/ext/r3_run.py", r"a workspace per task that holds only task\.yaml"), ("scripts/ext/xb_evalplus.py", r"entrypoint=task\["),
     "a module against one function with a given entry point"),
    ("tests and grader", "no", ("scripts/ext/r3_run.py", r'rec\["final_hidden_pass"\] = run_suite'), ("scripts/ext/xb_evalplus.py", r'"-m", "evalplus\.evaluate"'),
     "hidden tests of CodeAssay against the base and added tests in the EvalPlus evaluator"),
    ("rule for a pass on the public benchmarks", "no", ("scripts/ext/r3_run.py", r'rec\["final_hidden_pass"\] = run_suite'),
     ("scripts/ext/fb3_stats_c22.py", r'plus = np\.array\(\[\[per\[s\]\[t\]\["base_status"\] == "pass" and'), "a public problem passes if the base and the added tests pass"),
    ("handling of failed calls", "no", ("scripts/ext/r3_run.py", r"rec\.update\(attempt1_public_pass=False, attempt1_hidden_pass=False"),
     ("scripts/ext/xb_evalplus.py", r"a problem that still fails is left out"), "CodeAssay counts a cell without a program as failed; a public problem without a reply would be left out"),
    ("spread of the pass rates of the panel", "no, not controlled", ("scripts/ext/fb3_stats_c22.py", r"^def spread"), ("scripts/ext/fb3_stats_c22.py", r"sp_he, sp_mb = spread"),
     "reported beside the counts, not matched"),
    ("time of the runs", "no", ("scripts/ext/r3_run.py", r"checkpoint\.json is rewritten"), ("scripts/ext/xb_evalplus.py", r'ev = \{"ts": now\(\)'),
     "see the order check in instrument_checks.csv"),
]


def c18(D: Data, O: Out) -> None:
    panel, pairs, T = D.panel, D.pairs, D.T
    xb = {}
    for ds, name in (("humaneval", "HumanEval+"), ("mbpp", "MBPP+")):
        ids, base, plus, info = load_evalplus(ds, panel)
        if ids is None:
            raise SystemExit(f"{name}: no graded run for {info}")
        xb[name] = (ids, base, plus, info)
    he, mb = xb["HumanEval+"][2], xb["MBPP+"][2]
    sep = lambda X: n_sep(mcnemar_pairs(X, pairs))
    Z = {"initial": D.stack("I", "std"), "final": D.stack("F", "std")}
    n_he, n_mb = sep(he), sep(mb)
    rows = [["HumanEval+", "one run", he.shape[1], n_he, "", "", "", "", "", 1, "", ""], ["MBPP+", "one run", mb.shape[1], n_mb, "", "", "", "", "", 1, "", ""]]
    full = {lab: [sep(z[:, k, :]) for k in range(5)] for lab, z in Z.items()}
    for lab in ("initial", "final"):
        v = full[lab]
        rows.append(["CodeAssay", f"{lab} program, one repetition", T, f"{np.mean(v):.2f}", "", "", min(v), max(v), " ".join(map(str, v)), 5, "", ""])
        O.val("18", f"c18_pairs_386_{lab}", f"pairs separated by one CodeAssay repetition, 386 tasks, {lab} program, mean of the five", float(np.mean(v)),
              float(min(v)), float(max(v)), unit="pairs of 171", method="exact McNemar test, Holm over 171 pairs; lowest and highest repetition in the interval columns",
              n=5, note=" ".join(map(str, v)))
    res = {}
    NSUB = 2000
    for j, n in enumerate((164, 378)):
        seed = FB3_SEED + 300 + j                       # the subsets of scripts/ext/fb3_stats_c22.py, so that its stored counts are reproduced
        rng = np.random.default_rng(seed)
        subs = np.array([rng.choice(T, size=n, replace=False) for _ in range(NSUB)])
        for lab, z in Z.items():
            cnt = np.empty((5, NSUB), dtype=int)
            for k in range(5):
                X = z[:, k, :]
                a, b = X[pairs[:, 0]], X[pairs[:, 1]]
                n10, n01 = (a & ~b), (~a & b)
                for u in range(NSUB):
                    c = subs[u]
                    cnt[k, u] = int(np.sum(holm(mcnemar_p(n10[:, c].sum(axis=1), n01[:, c].sum(axis=1))) < 0.05))
            v = cnt.ravel()
            lo, hi = np.percentile(v, 2.5), np.percentile(v, 97.5)
            res[(lab, n)] = (float(v.mean()), float(lo), float(hi), int(v.min()), int(v.max()))
            rows.append(["CodeAssay", f"{lab} program, one repetition", n, f"{v.mean():.2f}", f"{lo:.2f}", f"{hi:.2f}", int(v.min()), int(v.max()),
                         " ".join(f"{x:.2f}" for x in cnt.mean(axis=1)), 5 * NSUB, NSUB, seed])
            O.val("18", f"c18_pairs_{n}_{lab}", f"pairs separated by one CodeAssay repetition reduced to {n} tasks, {lab} program", float(v.mean()),
                  float(lo), float(hi), unit="pairs of 171", resampled="random subsets of tasks without replacement, each used with each of the five repetitions",
                  method="mean of the counts; 2.5th to 97.5th percentile of the counts (not a confidence interval of the mean)", draws=5 * NSUB, seed=seed, n=n,
                  note=f"range {int(v.min())} to {int(v.max())}; against {n_he if n == 164 else n_mb} for {'HumanEval+' if n == 164 else 'MBPP+'}")
    seed = FB3_SEED + 302
    rng = np.random.default_rng(seed)
    mb164 = np.array([sep(mb[:, rng.choice(mb.shape[1], size=164, replace=False)]) for _ in range(NSUB)])
    rows.append(["MBPP+", "one run", 164, f"{mb164.mean():.2f}", f"{np.percentile(mb164, 2.5):.2f}", f"{np.percentile(mb164, 97.5):.2f}", int(mb164.min()),
                 int(mb164.max()), "", NSUB, NSUB, seed])
    O.val("18", "c18_pairs_164_mbpp", "pairs separated by MBPP+ reduced to 164 problems", float(mb164.mean()), float(np.percentile(mb164, 2.5)),
          float(np.percentile(mb164, 97.5)), unit="pairs of 171", resampled="random subsets of problems", method="mean; 2.5th to 97.5th percentile",
          draws=NSUB, seed=seed, n=164)
    O.val("18", "c18_pairs_humaneval_plus", "pairs separated by HumanEval+, one run", n_he, unit="pairs of 171", n=he.shape[1])
    O.val("18", "c18_pairs_mbpp_plus", "pairs separated by MBPP+, one run", n_mb, unit="pairs of 171", n=mb.shape[1])
    O.tab("instrument_c18_counts.csv", ["benchmark", "outcome", "items", "pairs_mean_or_value", "pairs_p2.5", "pairs_p97.5", "pairs_min", "pairs_max",
                                         "per_repetition", "counts_summarized", "subsets", "seed"], rows)
    # agreement with the stored output of the earlier tracked script
    with open(ROOT / "reports" / "r3_fb3" / "stats_c22_counts.csv", encoding="utf-8") as f:
        st = {(r["benchmark"], r["outcome"], r["items"]): r for r in csv.DictReader(f)}
    ok = True
    for (lab, n), (m, lo, hi, mn, mx) in res.items():
        r = st[("CodeAssay", f"{lab} program, one repetition", str(n))]
        ok &= (r["pairs_mean_or_value"], r["pairs_min"], r["pairs_max"], r["pairs_p2.5"], r["pairs_p97.5"]) == (f"{m:.2f}", str(mn), str(mx), f"{lo:.0f}", f"{hi:.0f}")
    r = st[("MBPP+", "one run", "164")]
    ok &= r["pairs_mean_or_value"] == f"{mb164.mean():.2f}"
    O.check("c18: counts at 164 and 378 tasks and for MBPP+ at 164 problems equal reports/r3_fb3/stats_c22_counts.csv", "equal", "equal" if ok else "differ", bool(ok))
    O.check("c18: pairs separated by HumanEval+ and MBPP+", "53 and 67", f"{n_he} and {n_mb}", (n_he, n_mb) == (53, 67))
    O.check("c18: pairs at 386 tasks per repetition, final and initial", "136 135 138 138 140 / 139 138 139 134 136",
            " ".join(map(str, full["final"])) + " / " + " ".join(map(str, full["initial"])),
            full["final"] == [136, 135, 138, 138, 140] and full["initial"] == [139, 138, 139, 134, 136])

    # matched and unmatched dimensions, with the line of the tracked file that shows each
    mrows = [[dim, matched, find_line(*a), find_line(*b), note] for dim, matched, a, b, note in MATCHING]
    O.tab("instrument_c18_matching.csv", ["dimension", "matched", "codeassay_or_check_file_and_line", "public_runs_or_check_file_and_line", "note"], mrows)
    O.check("c18: problems graded for every model, HumanEval+ and MBPP+ (no problem left out)", "164 and 378", f"{he.shape[1]} and {mb.shape[1]}",
            (he.shape[1], mb.shape[1]) == (164, 378))
    i_he = xb["HumanEval+"][3]
    O.check("c18: public runs, second call, system message, samples per problem (runinfo.json)", "False, None, 1",
            f"{i_he['repair_step']}, {i_he['system_message']}, {i_he['samples_per_problem']}",
            (i_he["repair_step"], i_he["system_message"], i_he["samples_per_problem"]) == (False, None, 1))
    # order of the runs: every public-benchmark call lies after the last primary run of the panel was graded
    last = max(json.loads((RUNS / f"r3-{s}-{p}-rep{k}" / "checkpoint.json").read_text())["updated_utc"] for s in panel for p in ("std", "sec") for k in range(1, 6))
    first = min(json.loads(line)["ts"] for ds in ("humaneval", "mbpp") for s in panel
                for line in open(RUNS / "xb" / ds / s / "events.jsonl", encoding="utf-8"))
    O.check("c18: first call of the public-benchmark runs lies after the last primary run of the panel was graded", "yes", "yes" if first > last else "no", first > last)

    src = "instrument_values.csv, "
    for n, pub, old_i, old_f in ((164, n_he, "113 (106 to 121)", "114 (107 to 122)"), (378, n_mb, "136 (133 to 139)", "137 (134 to 140)")):
        for lab, old in (("initial", old_i), ("final", old_f)):
            m, lo, hi, mn, mx = res[(lab, n)]
            O.num("18", f"pairs separated at {n} tasks, {lab} program, one repetition (against {pub} for {'HumanEval+' if n == 164 else 'MBPP+'})",
                  f"{rnd(m, 0)} ({rnd(lo, 0)} to {rnd(hi, 0)})", f"{m:.2f} ({lo:.2f} to {hi:.2f}; range {mn} to {mx})", src + f"c18_pairs_{n}_{lab}", old,
                  "2.5th to 97.5th percentile of 10,000 counts (2,000 subsets times five repetitions); equals stats_c22_counts.csv")
    O.num("18", "matched and unmatched dimensions", f"{sum(r[1].startswith('yes') for r in mrows)} matched, {sum(r[1].startswith('no') for r in mrows)} not matched, "
          f"{sum(r[1].startswith('only') for r in mrows)} matched only with the initial program", "", "instrument_c18_matching.csv", "", "each row names a file and line")


# ---------------------------------------------------------------- item 19 and mismatch M3

def c19(D: Data, O: Out) -> None:
    panel = D.panel
    F, I = D.stack("F", "std"), D.stack("I", "std")
    KF, KI = F.sum(axis=1).astype(np.int8), I.sum(axis=1).astype(np.int8)          # models x tasks, passes of five
    xb = {}
    for ds, name in (("humaneval", "HumanEval"), ("mbpp", "MBPP")):
        ids, base, plus, info = load_evalplus(ds, panel)
        xb[name] = (base.astype(np.int8), plus.astype(np.int8))
    i1, i2 = np.where(D.v1)[0], np.where(D.v2)[0]
    # items of each variable: (matrix of integer scores, group of items that is drawn together)
    VARS = {"CodeAssay, all 386 (final)": (KF, "ca"), "CodeAssay, all 386 (initial attempt)": (KI, "ca"),
            "CodeAssay, v1 (final)": (KF[:, i1], "v1"), "CodeAssay, v2 (final)": (KF[:, i2], "v2"),
            "HumanEval (base tests)": (xb["HumanEval"][0], "he"), "HumanEval+": (xb["HumanEval"][1], "he"),
            "MBPP (base tests)": (xb["MBPP"][0], "mb"), "MBPP+": (xb["MBPP"][1], "mb")}
    with open(R3 / "xb_agreement.csv", encoding="utf-8") as f:
        stored = list(csv.DictReader(f))
    ROWS = [(r["set_a"], r["set_b"]) for r in stored]                         # the 21 rows, in the order of xb_stats.py (seed 5200 + index)
    cnt = {k: m.sum(axis=1, dtype=np.int64) for k, (m, _g) in VARS.items()}   # integer pass counts of the 19 models
    obs = {ab: tau_int(cnt[ab[0]], cnt[ab[1]]) for ab in ROWS}
    worst = max(abs(tau_int(cnt[a], cnt[b]) - float(stats.kendalltau(cnt[a], cnt[b]).statistic)) for a, b in ROWS)
    O.check("c19: tau-b from pair signs equals scipy kendalltau on the integer counts (21 pairs)", "< 1e-12", f"{worst:.1e}", worst < 1e-12)
    # float means (mean over tasks of the per-task mean), for comparison only: this form breaks ties by rounding error.
    # xb_stats.py and every value of this script that is reported use the integer counts.
    flt = {k: ((m / 5.0) if "CodeAssay" in k else m.astype(float)).mean(axis=1) for k, (m, _g) in VARS.items()}
    obs_f = {ab: float(stats.kendalltau(flt[ab[0]], flt[ab[1]]).statistic) for ab in ROWS}
    ties = {k: int(19 - len(set(v.tolist()))) for k, v in cnt.items()}

    # ---- joint bootstrap over tasks: v1 tasks, v2 tasks, HumanEval+ problems and MBPP+ problems each drawn once per resample
    seed = SEED + OFFSETS["c19_tasks"]
    rng = np.random.default_rng(seed)
    S = {k: np.empty((NB, 171), dtype=np.int8) for k in VARS}
    n_he, n_mb = xb["HumanEval"][0].shape[1], xb["MBPP"][0].shape[1]
    CH = 1000
    for c0 in range(0, NB, CH):
        dr = {"v1": rng.integers(0, len(i1), size=(CH, len(i1))), "v2": rng.integers(0, len(i2), size=(CH, len(i2))),
              "he": rng.integers(0, n_he, size=(CH, n_he)), "mb": rng.integers(0, n_mb, size=(CH, n_mb))}
        part = {}
        for k, (m, g) in VARS.items():
            if g == "ca":
                src_m = KF if "final" in k else KI
                tot = src_m[:, i1][:, dr["v1"]].sum(axis=2, dtype=np.int64) + src_m[:, i2][:, dr["v2"]].sum(axis=2, dtype=np.int64)
            else:
                tot = m[:, dr[g]].sum(axis=2, dtype=np.int64)
            part[k] = tot.T                                             # draws x models
            S[k][c0:c0 + CH] = sgn(part[k])
    Bt = {ab: tau_s(S[ab[0]], S[ab[1]]) for ab in ROWS}
    # ---- stored rule (xb_stats.py): items of the two sides drawn independently, CodeAssay tasks without the split by set, 2,000 draws
    leg_f, leg_i = {}, {}
    for j, (a, b) in enumerate(ROWS):
        xa, xb_ = VARS[a][0], VARS[b][0]
        fa, fb = ((xa / 5.0) if "CodeAssay" in a else xa.astype(float)), ((xb_ / 5.0) if "CodeAssay" in b else xb_.astype(float))
        rng = np.random.default_rng(LEGACY_TAU[0] + j)
        tf_, ti_ = [], []
        for _ in range(LEGACY_TAU[1]):
            ia, ib = rng.integers(0, xa.shape[1], xa.shape[1]), rng.integers(0, xb_.shape[1], xb_.shape[1])
            tf_.append(float(stats.kendalltau(fa[:, ia].mean(axis=1), fb[:, ib].mean(axis=1)).statistic))
            ti_.append(tau_int(xa[:, ia].sum(axis=1, dtype=np.int64), xb_[:, ib].sum(axis=1, dtype=np.int64)))
        leg_f[(a, b)], leg_i[(a, b)] = pct(tf_), pct(ti_)
    rows, n_repro = [], 0
    for r in stored:
        ab = (r["set_a"], r["set_b"])
        lo, hi = pct(Bt[ab])
        repro = iv(*leg_i[ab], 2, False) == r["interval"]
        n_repro += repro
        rows.append([ab[0], ab[1], r["kendall_tau_b"], r["interval"], f"{obs_f[ab]:.6f}", f"{obs[ab]:.6f}", rnd(obs[ab], 2),
                     iv(*leg_f[ab], 2, False), "yes" if repro else "NO", iv(*leg_i[ab], 2, False), f"{lo:.6f}", f"{hi:.6f}", iv(lo, hi, 2, False),
                     f"{float(np.nanmedian(Bt[ab])):.6f}", NB, seed, ties[ab[0]], ties[ab[1]]])
    O.tab("instrument_c19_tau.csv",
          ["set_a", "set_b", "stored_tau_b", "stored_interval", "tau_b_float_means", "tau_b_integer_counts", "tau_b_printed_new",
           "interval_stored_rule_float_2000_draws", "stored_interval_reproduces", "interval_stored_rule_integer_2000_draws",
           "ci_low_joint_integer", "ci_high_joint_integer", "interval_printed_new", "median_of_draws", "draws", "seed",
           "ties_among_19_counts_set_a", "ties_among_19_counts_set_b"], rows)
    O.check("c19: stored intervals of xb_agreement.csv reproduce with the stored rule and seeds on integer counts", "21 of 21", f"{n_repro} of 21", n_repro == 21)
    n_tau = sum(format(obs[(r["set_a"], r["set_b"])], ".3f") == r["kendall_tau_b"] for r in stored)
    O.check("c19: stored tau-b values of xb_agreement.csv reproduce on integer counts", "21 of 21", f"{n_tau} of 21", n_tau == 21)
    changed = [f"{a} / {b}: {obs_f[(a, b)]:.3f} to {obs[(a, b)]:.3f}" for a, b in ROWS if abs(obs_f[(a, b)] - obs[(a, b)]) > 1e-9]
    O.check("c19: pairs whose tau-b would differ on float means (float means to integer counts)", "the v1 and v2 pair (mismatch M3) and any pair with a tied count",
            "; ".join(changed) if changed else "none", "see value")
    for (a, b) in ROWS:
        lo, hi = pct(Bt[(a, b)])
        key = "c19_tau__" + re.sub(r"[^a-z0-9]+", "_", (a + "__" + b).lower()).strip("_")
        O.val("19 / M3", key, f"Kendall tau-b, {a} against {b}, integer pass counts", obs[(a, b)], lo, hi, unit="tau-b",
              resampled="tasks: v1, v2, HumanEval+ and MBPP+ items each drawn once per resample, all values from the same draw",
              method="percentile bootstrap, tau-b on integer counts", draws=NB, seed=seed, n=19)
    # one repetition by itself
    for name, short in (("HumanEval+", "he"), ("MBPP+", "mb")):
        one = [tau_int(F[:, k, :].sum(axis=1), cnt[name]) for k in range(5)]
        O.val("19 / M3", f"c19_tau_one_repetition_{short}", f"Kendall tau-b of one CodeAssay repetition (final) with {name}, mean of the five", float(np.mean(one)),
              float(min(one)), float(max(one)), unit="tau-b", method="integer counts; lowest and highest repetition in the interval columns", n=5,
              note=" ".join(f"{x:.4f}" for x in one))

    # ---- differences of dependent correlations
    CA, HE, MB, V1, V2 = "CodeAssay, all 386 (final)", "HumanEval+", "MBPP+", "CodeAssay, v1 (final)", "CodeAssay, v2 (final)"
    DIFFS = [("d1", "tau(v1, v2) minus tau(CodeAssay, HumanEval+)", (V1, V2), (CA, HE), True),
             ("d2", "tau(HumanEval+, MBPP+) minus tau(CodeAssay, MBPP+)", (HE, MB), (CA, MB), True),
             ("d3", "tau(CodeAssay, HumanEval+) minus tau(CodeAssay, MBPP+)", (CA, HE), (CA, MB), False),
             ("d4", "tau(CodeAssay, HumanEval+) minus tau(HumanEval+, MBPP+)", (CA, HE), (HE, MB), False)]
    need = [CA, HE, MB, V1, V2]
    C = np.array([cnt[k] for k in need])                                # 5 x 19 integer counts

    def taus_of(Cm: np.ndarray) -> dict:
        s = {k: sgn(Cm[i]) for i, k in enumerate(need)}
        return {ab: float(tau_s(s[ab[0]], s[ab[1]])) for ab in ((V1, V2), (CA, HE), (HE, MB), (CA, MB))}
    jk = [taus_of(np.delete(C, j, axis=1)) for j in range(19)]
    seed_m = SEED + OFFSETS["c19_models"]
    rng = np.random.default_rng(seed_m)
    mi = rng.integers(0, 19, size=(NB, 19))
    Sm = {k: sgn(C[i][mi]) for i, k in enumerate(need)}
    Bm = {ab: tau_s(Sm[ab[0]], Sm[ab[1]]) for ab in ((V1, V2), (CA, HE), (HE, MB), (CA, MB))}
    tcrit = float(stats.t.ppf(0.975, 18))
    drows, jrows = [], []
    for key, lab, x, y, in_text in DIFFS:
        o = obs[x] - obs[y]
        lo_t, hi_t = pct(Bt[x] - Bt[y])
        th = np.array([j[x] - j[y] for j in jk])
        se = math.sqrt(18 / 19 * float(((th - th.mean()) ** 2).sum()))
        lo_j, hi_j = o - tcrit * se, o + tcrit * se
        lo_m, hi_m = pct(Bm[x] - Bm[y])
        drows.append([key, lab, "yes" if in_text else "no", f"{obs[x]:.6f}", f"{obs[y]:.6f}", f"{o:.6f}", f"{lo_t:.6f}", f"{hi_t:.6f}", NB, seed,
                      f"{se:.6f}", f"{lo_j:.6f}", f"{hi_j:.6f}", f"{th.min():.6f}", f"{th.max():.6f}", f"{lo_m:.6f}", f"{hi_m:.6f}", NB, seed_m,
                      int(np.isnan(Bm[x] - Bm[y]).sum())])
        O.val("19", f"c19_{key}_tasks", lab + ", joint task bootstrap", o, lo_t, hi_t, unit="tau-b", resampled="tasks of all four sets in the same resample, models fixed",
              method="percentile bootstrap of the difference", draws=NB, seed=seed, n=19, note="unadjusted, exploratory, no p value")
        O.val("19", f"c19_{key}_models_jackknife", lab + ", jackknife over the 19 models", o, lo_j, hi_j, unit="tau-b", resampled="models (delete one), tasks fixed",
              method=f"estimate plus and minus t(18) = {tcrit:.4f} times the jackknife standard error {se:.6f}", n=19,
              note=f"leave-one-out values {th.min():.4f} to {th.max():.4f}; unadjusted, exploratory, no p value")
        O.val("19", f"c19_{key}_models_bootstrap", lab + ", bootstrap over the 19 models (stored beside the jackknife)", o, lo_m, hi_m, unit="tau-b",
              resampled="19 models with replacement, repeated models kept as ties, tasks fixed", method="percentile bootstrap", draws=NB, seed=seed_m, n=19,
              note="weak with 19 units; not for the text")
        for j, s in enumerate(panel):
            jrows.append([key, s, f"{jk[j][x]:.6f}", f"{jk[j][y]:.6f}", f"{th[j]:.6f}"])
        O.num("19", lab, f"{rnd(o, 2, True)}; tasks {iv(lo_t, hi_t, 2)}; models (jackknife, t with 18 df) {iv(lo_j, hi_j, 2)}",
              f"{o:+.4f}; {lo_t:+.4f} to {hi_t:+.4f}; {lo_j:+.4f} to {hi_j:+.4f}", f"instrument_c19_differences.csv, row {key}",
              {"d1": "+0.14; tasks +0.01 to +0.28; model bootstrap -0.05 to +0.35; leave one out +0.10 to +0.18",
               "d2": "+0.02; tasks -0.11 to +0.14; model bootstrap -0.21 to +0.26; leave one out -0.05 to +0.07",
               "d3": "+0.25; tasks +0.07 to +0.40; model bootstrap +0.03 to +0.50", "d4": "+0.24; tasks +0.05 to +0.39; model bootstrap -0.03 to +0.49"}[key],
              ("discussed in the text; " if in_text else "not in the text; ") + "no p value, unadjusted")
    O.tab("instrument_c19_differences.csv",
          ["key", "difference", "discussed_in_text", "tau_b_first", "tau_b_second", "difference_observed", "ci_low_tasks_joint", "ci_high_tasks_joint", "draws_tasks",
           "seed_tasks", "jackknife_se_models", "ci_low_models_jackknife_t18", "ci_high_models_jackknife_t18", "leave_one_out_min", "leave_one_out_max",
           "ci_low_models_bootstrap", "ci_high_models_bootstrap", "draws_models", "seed_models", "model_draws_without_a_value"], drows)
    O.tab("instrument_c19_jackknife.csv", ["key", "model_left_out", "tau_b_first", "tau_b_second", "difference"], jrows)

    # ---- old and new printed value of every rank correlation of Section 5.4
    PR = [((V1, V2), "3030 and 3167", "0.88 (0.77 to 0.92)"), ((CA, HE), "3164", "0.74 (0.59 to 0.81)"), ((CA, MB), "3165", "0.49 (0.33 to 0.59)"),
          ((HE, MB), "3166", "0.50 (0.32 to 0.64)"), (("CodeAssay, all 386 (initial attempt)", HE), "3168", "0.72 (no interval printed)"),
          (("CodeAssay, all 386 (initial attempt)", MB), "3168", "0.51 (no interval printed)"),
          ((CA, "HumanEval (base tests)"), "3169", "0.76 (no interval printed)"), ((CA, "MBPP (base tests)"), "3169", "0.58 (no interval printed)")]
    mrows = []
    for ab, line, old in PR:
        lo, hi = pct(Bt[ab])
        key = "c19_tau__" + re.sub(r"[^a-z0-9]+", "_", (ab[0] + "__" + ab[1]).lower()).strip("_")
        new = f"{rnd(obs[ab], 2)} ({iv(lo, hi, 2, False)})"
        mrows.append([f"{ab[0]} / {ab[1]}", line, old, new, f"{obs[ab]:.6f}", f"{lo:.6f}", f"{hi:.6f}", iv(*leg_i[ab], 2, False),
                      "yes" if old.split(" ")[0] != rnd(obs[ab], 2) else "no",
                      "yes" if "no interval" not in old and old.split("(")[1].rstrip(")") != iv(lo, hi, 2, False) else ("no" if "no interval" not in old else "not printed")])
        O.num("M3", f"tau-b, {ab[0]} against {ab[1]} (line {line})", new, f"{obs[ab]:.4f} ({lo:.4f} to {hi:.4f})", "instrument_values.csv, " + key, old,
              f"integer counts, joint task bootstrap; stored rule on integer counts gives {iv(*leg_i[ab], 2, False)}")
    for name, short, line, old in (("HumanEval+", "he", "3213", "0.71 to 0.74"), ("MBPP+", "mb", "3214", "0.46 to 0.49")):
        one = [tau_int(F[:, k, :].sum(axis=1), cnt[name]) for k in range(5)]
        new = f"{rnd(min(one), 2)} to {rnd(max(one), 2)}"
        mrows.append([f"CodeAssay, one repetition (final) / {name}", line, old, new, f"{np.mean(one):.6f}", f"{min(one):.6f}", f"{max(one):.6f}", "", "yes" if new != old else "no", "range, not an interval"])
        O.num("M3", f"tau-b of one CodeAssay repetition with {name}, lowest to highest of five (line {line})", new, f"{min(one):.4f} to {max(one):.4f}",
              f"instrument_values.csv, c19_tau_one_repetition_{short}", old, "integer counts")
    O.tab("instrument_m3_tau_old_new.csv", ["correlation", "manuscript_line", "printed_now", "new_value_integer_counts_joint_bootstrap", "tau_b", "ci_low", "ci_high",
                                             "interval_stored_rule_integer_counts", "point_value_changes", "interval_changes"], mrows)
    O.val("19 / M3", "c19_ties_v1", "ties among the 19 integer pass counts on the v1 tasks", ties[V1], unit="tied models beyond the first", n=19)
    O.val("19 / M3", "c19_ties_v2", "ties among the 19 integer pass counts on the v2 tasks", ties[V2], unit="tied models beyond the first", n=19)
    O.val("19 / M3", "c19_ties_all", "ties among the 19 integer pass counts on all 386 tasks", ties[CA], unit="tied models beyond the first", n=19)


# ---------------------------------------------------------------- figure 8

def fig8(D: Data, O: Out) -> None:
    K = D.stack("F", "std").sum(axis=(0, 1)).astype(int)            # per task, passes of the 95 cells (19 models times five repetitions)
    cells = 19 * 5
    b = np.minimum((10 * K) // cells, 9)                             # bin k holds 10k <= pass rate < 10(k + 1); the last bin also holds 100%
    edge = ((10 * K) % cells == 0) & (K > 0) & (K < cells)           # pass rate exactly on an inner bin limit
    rule = "lower limit included, upper limit excluded; the last bin includes 100%"
    rows = []
    for name, s in (("v1", D.v1), ("v2", D.v2)):
        n = int(s.sum())
        for k in range(10):
            c = int(((b == k) & s).sum())
            rows.append([name, n, k, 10 * k, 10 * (k + 1), 1, int(k == 9), c, f"{c / n:.6f}", f"{100 * c / n:.4f}", int(((b == k) & s & edge).sum()), rule])
        O.val("20", f"fig8_on_inner_limit_{name}", f"{name} tasks whose pass rate lies on an inner bin limit (counted in the upper bin)", int((edge & s).sum()), unit="tasks", n=n,
              note="pass rates " + ", ".join(sorted({f"{100 * int(x) / cells:.0f}%" for x in K[edge & s]}, key=lambda z: int(z[:-1]))))
        O.val("20", f"fig8_at_zero_{name}", f"{name} tasks passed in no cell", int(((K == 0) & s).sum()), unit="tasks", n=n)
        O.val("20", f"fig8_at_hundred_{name}", f"{name} tasks passed in every cell", int(((K == cells) & s).sum()), unit="tasks", n=n)
    O.tab("fig8_difficulty_bins.csv", ["task_set", "tasks_in_set", "bin", "lower_limit_pct", "upper_limit_pct", "lower_limit_included", "upper_limit_included",
                                        "count", "proportion", "percent_of_set", "tasks_on_lower_limit", "rule"], rows)
    with open(R3 / "r3_items.csv", encoding="utf-8") as f:
        it = list(csv.DictReader(f))
    ok = True
    for name in ("v1", "v2"):
        v = np.array([100 * float(r["difficulty_mean_pass"]) for r in it if r["task_set"] == name])
        h, _ = np.histogram(v, bins=np.linspace(0, 100, 11))
        ok &= h.tolist() == [r[7] for r in rows if r[0] == name]
    O.check("fig8: counts per bin equal the bars of the current figure (numpy histogram of r3_items.csv)", "equal", "equal" if ok else "differ", bool(ok))
    c1 = [r[7] for r in rows if r[0] == "v1"]
    c2 = [r[7] for r in rows if r[0] == "v2"]
    O.check("fig8: v1 tasks passed in at least 90% of the cells and v2 tasks in fewer than 10%", "93 and 39", f"{c1[9]} and {c2[0]}", (c1[9], c2[0]) == (93, 39))
    O.num("20", "Figure 6, tasks on an inner bin limit (counted in the upper bin)", f"{int((edge & D.v1).sum())} v1 tasks and {int((edge & D.v2).sum())} v2 tasks", "",
          "fig8_difficulty_bins.csv, tasks_on_lower_limit", "2 and 10", rule)
    O.num("20", "Figure 6, counts per bin, v1", " ".join(map(str, c1)), "", "fig8_difficulty_bins.csv, count", "1 0 2 3 9 8 13 21 35 93")
    O.num("20", "Figure 6, counts per bin, v2", " ".join(map(str, c2)), "", "fig8_difficulty_bins.csv, count", "39 18 23 18 36 26 21 13 6 1")
    O.num("20", "Figure 6, percent of the set per bin, v1", " ".join(rnd(100 * c / 185) for c in c1), "", "fig8_difficulty_bins.csv, percent_of_set", "0.5 0.0 1.1 1.6 4.9 4.3 7.0 11.4 18.9 50.3")
    O.num("20", "Figure 6, percent of the set per bin, v2", " ".join(rnd(100 * c / 201) for c in c2), "", "fig8_difficulty_bins.csv, percent_of_set", "19.4 9.0 11.4 9.0 17.9 12.9 10.4 6.5 3.0 0.5")


# ---------------------------------------------------------------- specification text

def spec() -> str:
    off = "\n".join(f"| {k} | {SEED} + {v} = {SEED + v} |" for k, v in OFFSETS.items())
    return f"""# Specification of the instrument analyses of this group (items 16 to 19, Figure 6, mismatch M3, value U1)

Written by `scripts/ext/fb5_instrument.py`. Do not edit by hand.

These analyses were specified after the results of the study were known. First values of most of them were computed before this file existed. None of them was planned. All of them are exploratory, and every interval is unadjusted unless a family is named.

## Rules for all analyses

- Data. The 260 primary runs through `reports/r3/r3_cells.csv` (19 panel models, standard prompt, five repetitions, 386 tasks), the rerun of the 62 long-file tasks in `.agent_runs/sens_excerpt80` and `.agent_runs/sens_excerptfull`, and the single runs on HumanEval+ and MBPP+ in `.agent_runs/xb`.
- Draws. Every new bootstrap interval uses {NB:,} draws. Exact tests use no random numbers.
- Level and type. 95%, two-sided, percentile interval, unless a row says otherwise.
- Seeds. Base seed {SEED} plus the offset below. Every output row stores its seed and its number of draws.

| quantity | seed |
|---|---|
{off}

- Seeds of earlier computations are used only to check that a value printed in the manuscript reproduces with the draws it was computed on: {LEGACY_DISC[0]} with {LEGACY_DISC[1]:,} draws (zero-filled mean and median of the index, `r3_stats_extra.py`), {LEGACY_TAU[0]} plus the row index with {LEGACY_TAU[1]:,} draws (`xb_stats.py`), {LEGACY_EXCERPT_GROUPS[0]} with {LEGACY_EXCERPT_GROUPS[1]:,} draws, {LEGACY_EXCERPT_CATEGORY[0]} with {LEGACY_EXCERPT_CATEGORY[1]:,} draws and {LEGACY_EXCERPT_RERUN[0]} with {LEGACY_EXCERPT_RERUN[1]:,} draws (three preliminary checks of the excerpt that had no tracked script). The subsets of item 18 use the seeds of `fb3_stats_c22.py` ({FB3_SEED} + 300, + 301, + 302), because that tracked analysis is reproduced and not replaced.
- Rounding. Values are computed unrounded and rounded once, halves away from zero. A difference is taken before rounding.
- Counts as integers. Ranks and tau-b are computed on integer pass counts, so that two models with the same count are tied.

## Item 16. Discrimination index

- Index of a task: Pearson correlation over the 19 models between the pass count on the task (0 to 5) and the pass count on all other 385 tasks, standard prompt, final program. It is undefined for a task on which all models have the same count. This is decided on the integer counts.
- Reported apart: (a) the number and share of tasks with a constant outcome in each set, as counts, (b) the median, mean and quartiles of the index among the tasks where it is defined, (c) the zero-filled mean, in which an undefined value counts as zero. The zero-filled mean equals the share of defined tasks times the mean among them.
- Difference of the shares, task unit: Newcombe hybrid score interval for two independent proportions. No resampling.
- Difference v2 minus v1 of the median and of the mean among defined values, two units.
  - Models: the 19 models are drawn with replacement, the tasks are fixed, the index is computed again in each draw, and the summary is taken over the tasks that are defined in that draw. The set of defined tasks therefore changes from draw to draw.
  - Tasks: the tasks of each set are drawn with replacement within the set, the models are fixed, the index values are held fixed, and the summary is taken over the defined tasks of the draw. A variant that draws only the defined tasks is stored beside it.
- The model bootstrap is one-sided by construction for the share of constant tasks and for the zero-filled mean. A draw holds fewer distinct models, so at least as many tasks are constant as in the data. The interval of the zero-filled difference that is printed now (model bootstrap, {LEGACY_DISC[1]:,} draws) is reproduced and stored with this note, and a task interval is stored beside it.
- The mean among defined values was added after the median interval was seen to include zero. It is reported because the zero-filled mean is built from it. It is not the basis of a claim.
- A Mann-Whitney test of the defined values over tasks is stored as a description with the models fixed.

## Item 17. Test excerpt

- The 62 long-file tasks are the v2 tasks whose public test file has more than {EXCERPT_LINES} lines. The script derives them from the task files and stops if a rerun folder holds another task set.
- Primary runs. Per task, the mean over the 19 models of the five-repetition pass share, for the final and the initial program, and their difference (gain of the second call). The 62 long-file tasks and the 139 other v2 tasks are two separate groups. The interval of a difference between the groups draws each group by itself. The comparison is a description, since the groups differ in more than the excerpt.
- Primary runs, within categories: difference within each category that holds both kinds of task, weighted by the number of tasks of the category. Tasks are drawn within category and group.
- Rerun. Two arms, 19 models, five repetitions, 62 tasks. Per task, the mean over models and repetitions. All pooled quantities (final, initial, public pass of the initial program, second call made, gain of the second call, and the same without two models) use one matrix of task draws and are paired over tasks.
- Per model: the unadjusted 95% interval over the 62 tasks, and the exact two-sided sign-flip test on the per-task difference of pass counts (`signflip_exact` in `fb3_stats_common.py`), with Holm correction over the family of the 19 models.
- The paired difference of the second-call gains inside the rerun (whole file minus excerpt) is reported as exploratory and unadjusted.

## Item 18. Matched comparison of separated pairs

- The counts are those of `fb3_stats_c22.py` and are computed again here with the same subsets: 2,000 random subsets of 164 and of 378 CodeAssay tasks without replacement, each used with each of the five repetitions, exact McNemar test, Holm over the 171 pairs. The range given with a mean is the 2.5th to 97.5th percentile of the 10,000 counts. It describes the spread over subsets and repetitions and is not a confidence interval of the mean.
- Both programs are reported. The initial program has no second call.
- `instrument_c18_matching.csv` lists each dimension of the comparison as matched or not, with the file and line of the tracked code that shows it. The line numbers are looked up by the script when it runs.

## Item 19 and mismatch M3. Rank correlations

- Every tau-b is computed on integer pass counts (CodeAssay: passes of the 19 models over tasks and five repetitions; public benchmarks: problems passed in the single run).
- Intervals of single values and of differences, task unit: one draw resamples the v1 tasks, the v2 tasks, the HumanEval+ problems and the MBPP+ problems, each set by itself. The count on all 386 tasks is the sum of the v1 and v2 draws. Base and added tests of a public benchmark use the same draw of problems. All values of a draw come from that draw, so shared data stay shared.
- This differs from the stored intervals of `xb_agreement.csv`, which draw the 386 tasks without the split by set, each correlation with its own draws. That file is also computed on integer counts. Its rule is run again on integer counts (reproduction) and on float means (comparison only: a mean of per-task shares breaks some ties by rounding error), and both are stored beside the new intervals.
- Differences, model unit: delete-one jackknife over the 19 models, interval = observed difference plus and minus t(18) times the jackknife standard error. A bootstrap over the 19 models is stored beside it and is not meant for the text.
- No p value and no correction. Four differences are stored. Two are discussed in the text.
- The percentile interval of a rank correlation is not centered on the estimate, because resampling tasks adds noise that lowers tau-b. The median of the draws is stored.

## Figure 6

- A task is binned on its integer count of passes among the 95 cells (19 models times five repetitions). Bin k (k = 0 to 9) holds the tasks with 10k <= pass rate in percent < 10(k + 1). The last bin also holds 100%. A task whose pass rate lies on an inner limit (20%, 40%, 60% or 80% are the only inner limits that 95 cells can reach) is counted in the upper bin.
- `fig8_difficulty_bins.csv` holds, per task set and bin, the limits, the count, the proportion and the number of tasks on the lower limit.
- The figure is Figure 6 of the final article (`fig:difficulty`). The file name and the keys that start with `fig8` keep the figure number of an earlier text.
"""


SECTIONS = {"c16": c16, "c17": c17, "c18": c18, "c19": c19, "fig8": fig8}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", nargs="+", choices=sorted(SECTIONS), help="run these sections and print their values without writing files")
    args = ap.parse_args()
    t0 = time.monotonic()
    from fb6_inputs import excerpt_runs, files, need, primary_runs, xb_runs
    need("fb5_instrument.py", tracked=[R3 / "r3_cells.csv"],
         records=files(primary_runs("panel"), "checkpoint.json") + files(excerpt_runs(), "grades.csv", "checkpoint.json")
         + files(xb_runs(), "samples_eval_results.json", "events.jsonl", "runinfo.json"))
    D = Data()
    if len(D.panel) != 19 or D.T != 386 or D.n_cells != 100360:
        raise SystemExit("unexpected size of r3_cells.csv")
    O = Out()
    for name, fn in SECTIONS.items():
        if args.only and name not in args.only:
            continue
        t1 = time.monotonic()
        fn(D, O)
        print(f"[fb5_instrument] {name}: {time.monotonic() - t1:.1f} s", flush=True)
    bad = [c for c in O.checks if c[3] == "NO"]
    if args.only:
        for r in O.values:
            print(" | ".join(str(x) for x in r[1:6]))
        for c in O.checks:
            print("CHECK", " | ".join(str(x) for x in c))
    else:
        O.write(spec())
        print(f"[fb5_instrument] wrote {len(O.values)} values, {len(O.tables)} tables, {len(O.checks)} checks ({len(bad)} do not agree) to {OUT.relative_to(ROOT)}")
    for c in bad:
        print("CHECK DOES NOT AGREE:", " | ".join(str(x) for x in c))
    print(f"[fb5_instrument] total {time.monotonic() - t0:.1f} s")


if __name__ == "__main__":
    main()
