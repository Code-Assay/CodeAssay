#!/usr/bin/env python3
"""Sources for the numerical audit of the manuscript (scripts/ext/fb5_audit.py).

Many values of the Results had no machine-readable source. They stood in a Markdown report, in the
printed output of a check script that stored nothing, or in no file at all, or they were stored with
fewer decimals than the manuscript prints. This script computes these values again from the task-level
and program-level tables and writes them to CSV files, so that every claim of the audit can name a
file, a row and a column. It was written after the results of the study were known.
It adds no analysis. Where a printed value came from a planned
analysis or from an earlier check, the same estimator, seed and number of draws are used, and the
`how` column says which. Values are written unrounded.

Parts (names for --only):
  core  denominators, one row per configuration, and the intervals of the prompt difference with the seeds of the planned analysis
  rq11  correctness: ranges in the text, size tiers, parameter counts, second call, public and hidden grade, categories
  q2    code measures and the two prompts: tool counts, treatments of the path-only replies, checks of the pooled difference
  r3    stability: repetitions, sources of variation, rerun of the conference models, and the single p values of
        the pairs of models with one and with three of the five repetitions (audit_r3_budget_pairs.csv)
  r4    the benchmark as an instrument: ceiling and floor, discrimination, excerpt, other benchmarks, and the
        single p values of the pairs of models on the two public benchmarks (audit_r4_pairs_public.csv)
  prot  matched estimate for the cells with a discarded first program, pooled over the panel
  xbs   pass rates of the small tier on the two public benchmarks, unrounded
  out   values restated outside the Results, replies at the output limit, and the two tables of the supplement on the form of the replies

Reads   reports/r3/*.csv, reports/r3_fb3/*.csv, reports/r3_fb5/*.csv (outputs of the analysis scripts),
        configs/r3_panel.json, configs/r3_model_sizes.csv (parameter counts of the panel models, input data),
        reports/v2/pilot.json (the pilot models), tasks/categories.json, tasks/categories_v2.json, and for some
        parts the run folders under .agent_runs and the task files under tasks/python (each part says which).
Writes  reports/r3_fb5/audit_sources_<part>.csv (key, value, how, inputs, seed, draws, level),
        further tables reports/r3_fb5/audit_*.csv, and SPEC_audit.md. Nothing else. No timestamp is
        written, so a second run on the same data gives the same bytes.

Run from the repository root:

    .venv/bin/python scripts/ext/fb5_audit_sources.py
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exact_ranks import codes  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
R3 = ROOT / "reports" / "r3"
FB3 = ROOT / "reports" / "r3_fb3"
OUT = ROOT / "reports" / "r3_fb5"
PROMPTS = ("std", "sec")


# ---------------------------------------------------------------- helpers

def holm(p) -> np.ndarray:
    """Holm-adjusted p values (step-down, monotone, capped at 1)."""
    p = np.asarray(p, dtype=float)
    m = len(p)
    order = np.argsort(p, kind="stable")
    adj = np.maximum.accumulate(np.minimum(1.0, p[order] * (m - np.arange(m))))
    out = np.empty(m)
    out[order] = adj
    return out


def mcnemar_exact(a: np.ndarray, b: np.ndarray) -> tuple[int, int, float]:
    """Exact two-sided McNemar test for two boolean vectors over the same tasks."""
    n10 = int(np.sum(a & ~b))
    n01 = int(np.sum(~a & b))
    if n10 + n01 == 0:
        return n10, n01, 1.0
    return n10, n01, float(stats.binomtest(min(n10, n01), n10 + n01, 0.5).pvalue)


def tau_b(a, b) -> float:
    """Kendall tau-b. The values are coded first, so that equal values tie (scripts/ext/exact_ranks.py)."""
    return float(stats.kendalltau(codes(a), codes(b)).statistic)


def boot_ci(d: np.ndarray, seed: int, level: float = 95.0, nb: int = 2000) -> tuple[float, float]:
    """Percentile interval of the mean of d over resampled tasks (the form used by the planned analyses)."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(nb, len(d)))
    m = d[idx].mean(axis=1)
    a = (100.0 - level) / 2.0
    return float(np.percentile(m, a)), float(np.percentile(m, 100.0 - a))


def fmt(v) -> str:
    if isinstance(v, (bool, np.bool_)):
        return str(int(v))
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, str):
        return v
    v = float(v)
    if v == int(v) and abs(v) < 1e15:
        return str(int(v))
    return f"{v:.10g}"


class Sheet:
    """Rows of one audit_sources_<name>.csv: key, value, how it was computed, inputs, seed, draws, level."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.rows: list[list[str]] = []
        self.keys: set[str] = set()

    def put(self, key: str, value, how: str, inputs: str = "reports/r3/r3_cells.csv", seed="", draws="", level="") -> None:
        if key in self.keys:
            raise KeyError(f"key {key} written twice")
        self.keys.add(key)
        self.rows.append([key, fmt(value), how, inputs, fmt(seed), fmt(draws), fmt(level)])

    def write(self) -> None:
        write_csv(f"audit_sources_{self.name}.csv", ["key", "value", "how", "inputs", "seed", "draws", "level"], self.rows)


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    if not name.startswith("audit_"):
        raise ValueError("this script writes only files named audit_*.csv")
    with (OUT / name).open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([fmt(x) for x in r])


class Data:
    """Task-level outcomes of the 260 runs from reports/r3/r3_cells.csv, in the order of the planned analyses."""

    def __init__(self) -> None:
        models = json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
        models = [m for m in models if m["arm"] in ("panel", "bridge")]
        self.slugs = [m["slug"] for m in models]
        self.meta = {m["slug"]: m for m in models}
        self.panel = [s for s in self.slugs if self.meta[s]["arm"] == "panel"]
        self.bridge = [s for s in self.slugs if self.meta[s]["arm"] == "bridge"]
        self.tier = {s: self.meta[s]["tier"] for s in self.panel}
        c1 = json.loads((ROOT / "tasks" / "categories.json").read_text(encoding="utf-8"))
        c2 = json.loads((ROOT / "tasks" / "categories_v2.json").read_text(encoding="utf-8"))
        self.cat = {**c1, **c2}
        self.tasks = sorted(self.cat)
        self.T = len(self.tasks)
        self.tidx = {t: i for i, t in enumerate(self.tasks)}
        self.v1 = np.array([t in c1 for t in self.tasks])
        self.v2 = ~self.v1
        self.cells = pd.read_csv(R3 / "r3_cells.csv")
        c = self.cells
        shape = (len(self.slugs), 2, 5, self.T)
        mi = c.model.map({s: i for i, s in enumerate(self.slugs)}).to_numpy()
        pi = (c.prompt == "sec").to_numpy().astype(int)
        ri = c.rep.to_numpy() - 1
        ti = c.task.map(self.tidx).to_numpy()
        self.arr = {}
        for name, col in (("fin", "final_hidden_pass"), ("ini", "initial_hidden_pass"), ("rep", "repair_attempted"),
                          ("pres", "program_present")):
            a = np.zeros(shape, dtype=bool)
            a[mi, pi, ri, ti] = c[col].to_numpy() == 1
            self.arr[name] = a
        self._quality = None

    def get(self, name: str, slug: str, prompt: str) -> np.ndarray:
        """Boolean array (5 repetitions, tasks) for one model and prompt."""
        return self.arr[name][self.slugs.index(slug), PROMPTS.index(prompt)]

    def rate(self, slug: str, prompt: str = "std", name: str = "fin", mask=None) -> float:
        a = self.get(name, slug, prompt)
        if mask is not None:
            a = a[:, mask]
        return 100.0 * float(a.mean())

    @property
    def quality(self) -> pd.DataFrame:
        if self._quality is None:
            self._quality = pd.read_csv(OUT / "quality_corrected.csv", low_memory=False)
        return self._quality


# ---------------------------------------------------------------- denominators, configurations, Table 11 intervals

def part_core(D: Data) -> None:
    S = Sheet("core")
    c = D.cells
    q = D.quality
    S.put("den.tasks", D.T, "tasks in the cell table")
    S.put("den.v1", int(D.v1.sum()), "published tasks")
    S.put("den.v2", int(D.v2.sum()), "new tasks")
    S.put("den.models", len(D.slugs), "models in the cell table")
    S.put("den.panel", len(D.panel), "panel models")
    S.put("den.conference", len(D.bridge), "conference models")
    S.put("den.pairs", len(D.panel) * (len(D.panel) - 1) // 2, "pairs of panel models")
    S.put("den.reps", int(c.rep.nunique()), "repetitions per configuration")
    S.put("den.configs", int(c.groupby(["model", "prompt"]).ngroups), "configurations (model and prompt)")
    S.put("den.panel_configs", 2 * len(D.panel), "configurations of the panel")
    S.put("den.conference_configs", 2 * len(D.bridge), "configurations of the conference models")
    S.put("den.cells_config", int(c.groupby(["model", "prompt"]).size().iloc[0]), "cells of one configuration (5 x 386)")
    S.put("den.cells_config_all_equal", int(c.groupby(["model", "prompt"]).size().nunique() == 1), "1 if every configuration has the same number of cells")
    S.put("den.cells", len(c), "cells of the 26 models")
    S.put("den.cells_panel", int((c.arm == "panel").sum()), "cells of the panel, both prompts")
    S.put("den.cells_panel_prompt", int(((c.arm == "panel") & (c.prompt == "std")).sum()), "cells of the panel under one prompt")
    S.put("den.pairs_config_task", int(c.groupby(["model", "prompt", "task"]).ngroups), "pairs of configuration and task")
    S.put("den.pairs_model_task_panel", len(D.panel) * D.T, "pairs of panel model and task under one prompt")
    S.put("den.programs", len(q), "final programs with code measures", "reports/r3_fb5/quality_corrected.csv")
    S.put("den.cells_without_program", len(c) - len(q), "cells without a final program", "reports/r3/r3_cells.csv; reports/r3_fb5/quality_corrected.csv")
    S.put("den.categories_per_set", len(set(D.cat[t] for t in D.tasks if D.v1[D.tidx[t]])), "categories in a task set", "tasks/categories.json")
    S.put("den.categories_both", len(set(D.cat[t] for t in D.tasks if D.v1[D.tidx[t]])) + len(set(D.cat[t] for t in D.tasks if D.v2[D.tidx[t]])), "category totals over both task sets", "tasks/categories.json; tasks/categories_v2.json")
    common = np.all([D.get("fin", s, "std").all(axis=0) for s in D.panel], axis=0)
    S.put("den.common52", int(common.sum()), "tasks passed by every panel model in all five repetitions, standard prompt")
    S.put("den.common52_v1", int((common & D.v1).sum()), "of these, published tasks")
    for g in ("large", "medium", "small"):
        S.put(f"den.tier.{g}", sum(1 for s in D.panel if D.tier[s] == g), f"panel models of the {g} tier", "configs/r3_panel.json")
    S.write()

    # one row per configuration, unrounded
    rows = []
    for s in D.slugs:
        for p in PROMPTS:
            f, i = D.get("fin", s, p), D.get("ini", s, p)
            x = f.sum(axis=0)
            n = 5
            P = float(((x * (x - 1) + (n - x) * (n - x - 1)) / (n * (n - 1))).mean())
            p1 = float(x.sum()) / (n * len(x))
            pe = p1 ** 2 + (1 - p1) ** 2
            kappa = (P - pe) / (1 - pe)
            runs = f.sum(axis=1)
            rows.append([s, D.meta[s]["tier"] if s in D.tier else "bridge", p, 100 * i.mean(), 100 * f.mean(),
                         100 * f[:, D.v1].mean(), 100 * f[:, D.v2].mean(), int((x == 5).sum()), int((x == 0).sum()),
                         int(((x > 0) & (x < 5)).sum()), 100 * float(((x == 0) | (x == 5)).mean()), kappa,
                         int(runs.min()), int(runs.max()), int(runs.max() - runs.min()),
                         100 * float(((x > 0) & (x < 5)).mean()),
                         100 * float(np.mean([(f[a] != f[b]).mean() for a, b in combinations(range(5), 2)]))])
    write_csv("audit_configs.csv", ["model", "group", "prompt", "initial_pct", "final_pct", "final_v1_pct", "final_v2_pct",
                                    "pass_all5", "fail_all5", "mixed", "same_in_all5_pct", "fleiss_kappa", "run_min",
                                    "run_max", "run_range", "mixed_pct", "mean_pairwise_differing_pct"], rows)

    # Table 11: difference between the prompts with the interval of the planned analysis
    # (2,000 task draws, seed 2000 + position of the model in configs/r3_panel.json)
    rows = []
    for k, s in enumerate(D.slugs):
        x = D.get("fin", s, "sec").mean(axis=0)
        y = D.get("fin", s, "std").mean(axis=0)
        d = x - y
        rng = np.random.default_rng(2000 + k)
        idx = rng.integers(0, len(d), size=(2000, len(d)))
        m = d[idx].mean(axis=1)
        d90 = 100 * d
        lo90, hi90 = boot_ci(d90, 3000 + k, 90.0, 5000)
        rows.append([s, "panel" if s in D.tier else "bridge", 100 * x.mean(), 100 * d.mean(), 100 * float(np.percentile(m, 2.5)),
                     100 * float(np.percentile(m, 97.5)), 2000 + k, 2000, lo90, hi90, 3000 + k, 5000])
    write_csv("audit_prompt.csv", ["model", "family", "secure_final_pct", "diff_pp", "ci95_low", "ci95_high", "seed_ci95",
                                   "draws_ci95", "ci90_low", "ci90_high", "seed_ci90", "draws_ci90"], rows)


# ---------------------------------------------------------------- RQ1.1 text and Table 13

MODEL_SIZES = ROOT / "configs" / "r3_model_sizes.csv"
PILOT_RESULTS = ROOT / "reports" / "v2" / "pilot.json"


def model_sizes(panel: list[str]) -> dict[str, tuple[float, float]]:
    """Total and active parameter counts of the panel models in billions, from configs/r3_model_sizes.csv.

    The counts are input data of the study and no result. The column `origin` of the file says where a
    count was read. The script stops if a panel model has no row or a row names no panel model."""
    with MODEL_SIZES.open(newline="", encoding="utf-8") as fh:
        rows = {r["model"]: (float(r["total_parameters_billion"]), float(r["active_parameters_billion"])) for r in csv.DictReader(fh)}
    if set(rows) != set(panel):
        raise SystemExit("configs/r3_model_sizes.csv does not hold exactly the panel models of configs/r3_panel.json")
    return rows


def part_rq11(D: Data) -> None:
    S = Sheet("rq11")
    c = D.cells
    P = c[c.arm == "panel"]
    pp = {s: D.rate(s) for s in D.panel}
    pb = {s: D.rate(s) for s in D.bridge}
    best = max(pp.values())
    S.put("rq11.gap_sonnet5", pb["bridge-sonnet5"] - best, "Claude Sonnet 5 minus the highest panel pass rate, standard prompt")
    S.put("rq11.gap_gpt56", pb["bridge-gpt56sol"] - best, "GPT-5.6-sol minus the highest panel pass rate, standard prompt")
    v1 = {s: D.rate(s, mask=D.v1) for s in D.panel}
    v2 = {s: D.rate(s, mask=D.v2) for s in D.panel}
    six = sorted(D.panel, key=lambda s: -v1[s])[:6]
    S.put("rq11.best6_v1_min", min(v1[s] for s in six), "lowest v1 pass rate of the six panel models with the highest v1 pass rate")
    S.put("rq11.best6_v1_max", max(v1[s] for s in six), "highest v1 pass rate of the same six models")
    S.put("rq11.best6_v1_spread", max(v1[s] for s in six) - min(v1[s] for s in six), "spread of these six v1 pass rates")
    S.put("rq11.best6_v2_min", min(v2[s] for s in six), "lowest v2 pass rate of the same six models")
    S.put("rq11.best6_v2_max", max(v2[s] for s in six), "highest v2 pass rate of the same six models")

    # rank intervals as printed in the ranking table (reports/r3_fb5/correctness_c1_first_place_ties.csv)
    ft = pd.read_csv(OUT / "correctness_c1_first_place_ties.csv")
    reach = 0
    for _, r in ft.iterrows():
        lo, hi = [int(x) for x in str(r["rank_interval_integer_counts_2000"]).split(" to ")]
        reach = max(reach, int(r["rank"]) - lo, hi - int(r["rank"]))
    S.put("rq11.rank_ci_max_reach", reach, "largest distance of an end of the 95% rank interval from the rank",
          "reports/r3_fb5/correctness_c1_first_place_ties.csv")

    # size tiers (as section 13 of the planned analyses: exact Mann-Whitney test, task bootstrap with seed 7000 + len(g1) + 3 len(g2))
    tm = {g: float(np.mean([pp[s] for s in D.panel if D.tier[s] == g])) for g in ("large", "medium", "small")}
    for g in tm:
        S.put(f"tier.mean.{g}", tm[g], f"mean of the pass rates of the {g} tier, standard prompt")
    for g1, g2 in (("large", "medium"), ("medium", "small")):
        a = np.array([pp[s] for s in D.panel if D.tier[s] == g1])
        b = np.array([pp[s] for s in D.panel if D.tier[s] == g2])
        S.put(f"tier.diff_{g1}_{g2}", a.mean() - b.mean(), "difference of the tier means")
        S.put(f"tier.p_{g1}_{g2}", float(stats.mannwhitneyu(a, b, alternative="two-sided", method="exact").pvalue), "exact Mann-Whitney test, models as the unit")
        S.put(f"tier.pairs_{g1}_ahead_{g2}", int(np.sum(a[:, None] > b[None, :])), "pairs of one model of each tier in which the larger tier is higher")
        S.put(f"tier.pairs_{g1}_{g2}", len(a) * len(b), "pairs of one model of each tier")
        dt = 100 * (np.mean([D.get("fin", s, "std").mean(axis=0) for s in D.panel if D.tier[s] == g1], axis=0)
                    - np.mean([D.get("fin", s, "std").mean(axis=0) for s in D.panel if D.tier[s] == g2], axis=0))
        seed = 7000 + len(g1) + 3 * len(g2)
        lo, hi = boot_ci(dt, seed)
        S.put(f"tier.ci95_{g1}_{g2}_low", lo, "task bootstrap of the difference of tier means, models fixed", seed=seed, draws=2000, level=95)
        S.put(f"tier.ci95_{g1}_{g2}_high", hi, "task bootstrap of the difference of tier means, models fixed", seed=seed, draws=2000, level=95)
    S.put("tier.n_large_medium", sum(1 for s in D.panel if D.tier[s] in ("large", "medium")), "models of the large and the medium tier", "configs/r3_panel.json")
    S.put("tier.n_large", sum(1 for s in D.panel if D.tier[s] == "large"), "models of the large tier", "configs/r3_panel.json")
    S.put("tier.n_small", sum(1 for s in D.panel if D.tier[s] == "small"), "models of the small tier", "configs/r3_panel.json")

    # total and active parameter count
    pr = np.array([pp[s] for s in D.panel])
    sizes = model_sizes(D.panel)
    tot = np.array([sizes[s][0] for s in D.panel], dtype=float)
    act = np.array([sizes[s][1] for s in D.panel], dtype=float)
    moe = tot != act
    src = "reports/r3/r3_cells.csv; configs/r3_model_sizes.csv"
    S.put("moe.n_moe", int(moe.sum()), "models whose active count differs from the total count", src)
    S.put("moe.n_dense", int((~moe).sum()), "models whose active count equals the total count", src)
    S.put("moe.active_min", float(act[moe].min()), "lowest active count among the mixture-of-experts models, billions", src)
    S.put("moe.active_max", float(act[moe].max()), "highest active count among the mixture-of-experts models, billions", src)
    S.put("moe.tau_total", tau_b(tot, pr), "Kendall tau-b of pass rate and total count, 19 models", src)
    S.put("moe.tau_active", tau_b(act, pr), "Kendall tau-b of pass rate and active count, 19 models", src)
    S.put("moe.tau_dense", tau_b(tot[~moe], pr[~moe]), "the same among the dense models", src)
    S.put("moe.tau_moe_total", tau_b(tot[moe], pr[moe]), "among the mixture-of-experts models, total count", src)
    S.put("moe.tau_moe_active", tau_b(act[moe], pr[moe]), "among the mixture-of-experts models, active count", src)

    # code-specific models
    for s, g in (("qwen3-coder-480b", "large"), ("qwen3-coder-next", "medium")):
        others = [x for x in D.panel if D.tier[x] == g and x != s]
        S.put(f"code.below_coder_{g}", sum(1 for x in others if pp[x] < pp[s]), f"other {g} models below {s}")
        S.put(f"code.others_{g}", len(others), f"other models of the {g} tier")

    # initial attempt and second call
    gain = {s: D.rate(s) - D.rate(s, name="ini") for s in D.panel}
    other = [gain[s] for s in D.panel if s != "ministral-14b"]
    S.put("sc.n_models_in_range", len(other), "panel models without ministral-14b")
    S.put("sc.gain_min_other", min(other), "lowest gain of the final over the initial pass rate, standard prompt, without ministral-14b")
    S.put("sc.gain_max_other", max(other), "highest such gain, without ministral-14b")
    S.put("sc.gain_ministral", gain["ministral-14b"], "gain of ministral-14b")
    oi = sorted(D.panel, key=lambda s: -D.rate(s, name="ini"))
    of = sorted(D.panel, key=lambda s: -pp[s])
    S.put("sc.rank_initial_ministral", oi.index("ministral-14b") + 1, "rank of ministral-14b by the initial attempt")
    S.put("sc.rank_final_ministral", of.index("ministral-14b") + 1, "rank of ministral-14b by the final program")
    r = P[P.repair_attempted == 1]
    h = r[r.initial_hidden_pass == 1]
    S.put("sc.second_call_cells", len(r), "panel cells with a second call, both prompts")
    S.put("sc.initial_passes_hidden", len(h), "of these, cells whose initial program passes the hidden tests")
    S.put("sc.initial_passes_hidden_pct", 100 * len(h) / len(r), "share of these cells")
    sh = r.groupby("task_set").initial_hidden_pass.mean() * 100
    S.put("sc.initial_passes_hidden_pct_v1", float(sh["v1"]), "the same share on the v1 tasks")
    S.put("sc.initial_passes_hidden_pct_v2", float(sh["v2"]), "the same share on the v2 tasks")
    bm = r.groupby("model").initial_hidden_pass.mean() * 100
    S.put("sc.initial_passes_hidden_pct_model_min", float(bm.min()), "lowest share of a model (" + bm.idxmin() + ")")
    S.put("sc.initial_passes_hidden_pct_model_max", float(bm.max()), "highest share of a model (" + bm.idxmax() + ")")
    S.put("sc.still_pass", int(h.final_hidden_pass.sum()), "of the cells whose initial program passes, cells that pass after the second call")
    S.put("sc.no_longer_pass", int((h.final_hidden_pass == 0).sum()), "of the same cells, cells that fail after the second call")
    S.put("sc.fail_to_pass", int(((r.initial_hidden_pass == 0) & (r.final_hidden_pass == 1)).sum()), "cells that the second call turns from failing to passing")
    S.put("sc.no_second_call_fail_hidden", int(((P.repair_attempted == 0) & (P.initial_hidden_pass == 0)).sum()), "panel cells without a second call whose initial program fails the hidden tests")

    # stricter grade: models whose rank changes
    rt = pd.read_csv(FB3 / "protocol_c7_rates.csv")
    x = rt[(rt.arm == "panel") & (rt.prompt == "std") & (rt.task_set == "all")].set_index("model")
    rh = x.pass_hidden.rank(ascending=False, method="min")
    rb = x.pass_hidden_and_public.rank(ascending=False, method="min")
    ch = sorted(set(int(v) for v in rh[rh != rb]) | set(int(v) for v in rb[rh != rb]))
    blocks = []
    for v in ch:
        if blocks and v == blocks[-1][1] + 1:
            blocks[-1][1] = v
        else:
            blocks.append([v, v])
    src = "reports/r3_fb3/protocol_c7_rates.csv"
    S.put("pub.models_rank_changed", int((rh != rb).sum()), "panel models whose rank differs between the hidden and the stricter grade", src)
    S.put("pub.rank_blocks", len(blocks), "runs of adjacent ranks that these models occupy", src)
    for k, (lo, hi) in enumerate(blocks, 1):
        S.put(f"pub.rank_changed_block{k}_low", lo, "first rank of the run", src)
        S.put(f"pub.rank_changed_block{k}_high", hi, "last rank of the run", src)

    # repeated public runs of the programs behind the cells that pass hidden and fail public
    pr_ = pd.read_csv(FB3 / "pubfail_runs.csv", dtype=str)
    g = pr_.groupby(["task", "hash"])
    nfail = g.apply(lambda d: int((d.n_failing.astype(int) > 0).sum()), include_groups=False)
    nrun = g.size()
    src = "reports/r3_fb3/pubfail_runs.csv"
    S.put("pf.programs", int(g.ngroups), "distinct programs (task and hash)", src)
    S.put("pf.runs_per_program", int(nrun.max()) if nrun.nunique() == 1 else -1, "runs of each program", src)
    S.put("pf.programs_not_failing_in_all_runs", int((nfail < nrun).sum()), "programs that do not fail in all runs", src)
    S.put("pf.programs_passing_in_all_runs", int((nfail == 0).sum()), "programs that pass in all runs", src)
    S.put("pf.tasks", int(pd.read_csv(FB3 / "pubfail_tests.csv").task.nunique()), "tasks with a failing public test function", "reports/r3_fb3/pubfail_tests.csv")
    key = pd.read_csv(FB3 / "pubfail_check40_key.csv", dtype=str)
    done = pd.read_csv(FB3 / "pubfail_check40_done.csv", dtype=str)
    m = key.merge(done, on="item")
    S.put("pf.check40_same_class", int((m["class"] == m["checker_class"]).sum()), "checked tests with the same class",
          "reports/r3_fb3/pubfail_check40_key.csv; reports/r3_fb3/pubfail_check40_done.csv")

    # categories: Table 13 (cells pooled within model and category, then equal weight per model)
    Ps = P[P.prompt == "std"]
    mc = Ps.groupby(["task_set", "category", "model"]).final_hidden_pass.mean() * 100
    ms = Ps.groupby(["task_set", "model"]).final_hidden_pass.mean() * 100
    ntask = Ps.drop_duplicates("task").groupby(["task_set", "category"]).size()
    rows = []
    for ts in ("v1", "v2"):
        for k in sorted(set(D.cat.values())) + ["all"]:
            for g in ("large", "medium", "small", "all"):
                ml = [s for s in D.panel if g == "all" or D.tier[s] == g]
                v = float(np.mean([(mc[ts, k, s] if k != "all" else ms[ts, s]) for s in ml]))
                rows.append([ts, k, g, v, int(ntask[ts, k]) if k != "all" else int(ntask[ts].sum()), len(ml)])
    write_csv("audit_table13.csv", ["task_set", "category", "tier", "pass_pct", "tasks", "models"], rows)
    t13 = {(r[0], r[1], r[2]): r[3] for r in rows}
    S.put("cat.v2_tasks_min", int(ntask["v2"].min()), "fewest tasks of a v2 category")
    S.put("cat.v2_tasks_max", int(ntask["v2"].max()), "most tasks of a v2 category")
    S.put("cat.v1_tasks_min", int(ntask["v1"].min()), "fewest tasks of a v1 category")
    S.put("cat.v1_tasks_max", int(ntask["v1"].max()), "most tasks of a v1 category")
    cats = sorted(set(D.cat.values()))
    larger = [k for k in cats if t13["v2", k, "large"] - t13["v2", k, "small"] > t13["v1", k, "large"] - t13["v1", k, "small"]]
    S.put("cat.larger_distance_v2", len(larger), "categories in which the distance between the large and the small tier is larger on the v2 tasks")
    S.write()


# ---------------------------------------------------------------- RQ1.2 and RQ2: text, treatments of the path-only replies

Q2_PATH_ONLY = re.compile(r"^[\w./\\-]+\.py$")       # a stored program that holds only a file path
Q2_TWO = ["ministral-14b", "qwen36-35b"]               # the two models with path-only replies
Q2_SEED_REPS = 5200          # + position of the model: interval over repetitions that hold a program (planned analysis, 2,000 draws)
Q2_SEED_CLEAN = 5400         # + position of the model + 54: interval on the tasks without a path-only final program
Q2_CLEAN_LABEL = "tasks with no path-only final program in either prompt"   # its length (54) enters the seed above
Q2_SEED_POOLED = 3219        # pooled prompt difference, 5,000 draws (planned analysis: 3200 + number of models)
Q2_SEED_TWOWAY = 20261118    # tasks and models resampled, 2,000 draws (check added after the primary analysis)
Q2_SEED_LENIENT = 4100       # + 0 for qwen36-35b, + 1 for ministral-14b: later runs with the lenient rule, 2,000 draws


def q2_short_path(path: Path) -> bool:
    try:
        if path.stat().st_size > 200:
            return False
        return bool(Q2_PATH_ONLY.match(path.read_text(encoding="utf-8", errors="replace").strip()))
    except OSError:
        return False


def q2_path_flags(D: Data, s: str, p: str) -> tuple[np.ndarray, np.ndarray]:
    """Cells whose final program, and whose initial attempt, holds only a file path (primary runs)."""
    fp = np.zeros((5, D.T), bool)
    ap = np.zeros((5, D.T), bool)
    for k in range(1, 6):
        root = RUNS / f"r3-{s}-{p}-rep{k}" / "cache"
        for f in sorted(root.glob("*.py")):
            if q2_short_path(f):
                fp[k - 1, D.tidx[f.name.split("__")[0]]] = True
        for f in sorted((root / "attempt1").glob("*.py")):
            if q2_short_path(f):
                ap[k - 1, D.tidx[f.name.split("__")[0]]] = True
    return fp, ap


def q2_lenient(D: Data, s: str, p: str) -> tuple[np.ndarray, np.ndarray]:
    """Final and initial outcome of the later runs with the lenient extraction rule."""
    F = np.zeros((5, D.T), bool)
    I = np.zeros((5, D.T), bool)
    for k in range(1, 6):
        with (RUNS / "sens_extract" / f"r3-{s}-{p}-rep{k}" / "grades.csv").open(encoding="utf-8") as fh:
            g = {r["task"]: r for r in csv.DictReader(fh)}
        if len(g) != D.T:
            raise ValueError("grades of a later run do not hold every task")
        for t in D.tasks:
            F[k - 1, D.tidx[t]] = g[t]["final_hidden_pass"] == "True"
            I[k - 1, D.tidx[t]] = g[t]["attempt1_hidden_pass"] == "True"
    return F, I


def q2_signflip_exact(d) -> float:
    """Exact two-sided sign-flip test of sum(d) = 0 for integer differences (no random numbers)."""
    d = np.asarray(d, dtype=np.int64)
    obs = abs(int(d.sum()))
    cnt = np.bincount(np.abs(d))
    dist = np.ones(1)
    for v in range(1, len(cnt)):
        n = int(cnt[v])
        if n == 0:
            continue
        comp = np.zeros(2 * v * n + 1)
        comp[::2 * v] = stats.binom.pmf(np.arange(n + 1), n, 0.5)
        dist = np.convolve(dist, comp)
    if len(dist) == 1:
        return 1.0
    tot = (len(dist) - 1) // 2
    return float(min(1.0, dist[np.abs(np.arange(-tot, tot + 1)) >= obs].sum()))


def q2_logit_prompt(D: Data) -> tuple[float, float, float]:
    """Logistic regression of the outcome of a panel cell on the prompt alone. Standard error clustered by
    model and by task, interval with a t quantile with 18 degrees of freedom, given as a difference of the
    predicted pass rates in points."""
    rows = []
    for mi, s in enumerate(D.panel):
        for pi, p in enumerate(PROMPTS):
            y = D.get("fin", s, p).sum(axis=0)
            for ti in range(D.T):
                rows.append((mi, ti, pi, y[ti]))
    R = np.array(rows)
    mi, ti, pi, y = R[:, 0], R[:, 1], R[:, 2], R[:, 3].astype(float)
    n = 5.0
    X = np.column_stack([np.ones(len(R)), pi.astype(float)])
    b = np.zeros(2)
    for _ in range(60):
        pr = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        H = X.T @ (X * (n * pr * (1 - pr))[:, None])
        step = np.linalg.solve(H + 1e-9 * np.eye(2), X.T @ (y - n * pr))
        b += step
        if np.max(np.abs(step)) < 1e-9:
            break
    pr = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
    bread = np.linalg.inv(X.T @ (X * (n * pr * (1 - pr))[:, None]) + 1e-9 * np.eye(2))
    sc = X * (y - n * pr)[:, None]

    def meat(ids: np.ndarray) -> np.ndarray:
        G = np.zeros((int(ids.max()) + 1, 2))
        np.add.at(G, ids, sc)
        return G.T @ G
    V = bread @ (meat(mi) + meat(ti) - meat(mi * D.T + ti)) @ bread
    se = float(np.sqrt(V[1, 1]))
    q = float(stats.t.ppf(0.975, len(D.panel) - 1))
    p0 = 1 / (1 + np.exp(-b[0]))

    def ame(bb: float) -> float:
        return float(100 * (1 / (1 + np.exp(-(b[0] + bb))) - p0))
    return ame(b[1]), ame(b[1] - q * se), ame(b[1] + q * se)


def part_q2(D: Data) -> None:
    S = Sheet("q2")
    cells = "reports/r3/r3_cells.csv"

    # ---- RQ1.2: values that the stored tables hold only by row
    tr = pd.read_csv(OUT / "tool_runs.csv", dtype=str, keep_default_na=False)
    fb = tr[(tr.tool == "flake8") & (tr.fallback == "1")]
    src = "reports/r3_fb5/tool_runs.csv"
    S.put("q12.flake8_runs_measured_again", len(fb), "runs on which Flake8 ended without a result and that were measured again program by program", src)
    S.put("q12.flake8_models_measured_again", int(fb.run.str.replace(r"-(std|sec)-rep\d$", "", regex=True).nunique()), "models of these runs", src)
    S.put("q12.flake8_programs_measured_again", int(fb.files_staged.astype(int).sum()), "programs of these runs", src)
    tt = pd.read_csv(OUT / "tool_table.csv", dtype=str, keep_default_na=False)
    x = tt[(tt.models == "all 26 models") & (tt.programs == "programs that pass the hidden tests") & tt.tool.str.startswith("Flake8")]
    S.put("q12.flake8_failures_among_passing", int(x.tool_failure.iloc[0]), "passing programs on which Flake8 fails", "reports/r3_fb5/tool_table.csv")
    cs = pd.read_csv(FB3 / "stats_c20_common_sets.csv").set_index("set")
    S.put("q12.common52_two_categories", int(cs.loc["S52", "ADS"] + cs.loc["S52", "DPS"]), "common tasks from the two largest categories (ADS and DPS)", "reports/r3_fb3/stats_c20_common_sets.csv")
    fr = pd.read_csv(OUT / "quality_friedman.csv")
    x = fr[(fr.measurement == "new") & fr.tasks_and_rule.str.startswith("52 tasks, mean of the five programs")]
    S.put("q12.friedman_p_max_52", float(x.p.max()), "largest Friedman p of the four measures on the 52 common tasks", "reports/r3_fb5/quality_friedman.csv")
    S.put("q12.friedman_p_limit_52", 0.001 if float(x.p.max()) < 0.001 else float(x.p.max()),
          "the same value as it prints: 0.001 stands for a value below 0.001", "reports/r3_fb5/quality_friedman.csv")
    # model means on the 52 common tasks, unrounded (the stored table holds four decimals)
    q = D.quality
    common = np.all([D.get("fin", s_, "std").all(axis=0) for s_ in D.panel], axis=0)
    t52 = [t for t in D.tasks if common[D.tidx[t]]]
    q52 = q[(q.prompt == "std") & q.model.isin(D.panel) & q.task.isin(t52)]
    for col, name in (("cc_mean", "complexity"), ("lloc", "logical_lines")):
        mm = q52.groupby(["model", "task"])[col].mean().groupby(level=0).mean()
        S.put(f"q12.{name}_model_mean_min", float(mm.min()), f"lowest model mean on the 52 common tasks ({mm.idxmin()}), mean of the five programs of a task, then mean over tasks", "reports/r3_fb5/quality_corrected.csv; reports/r3/r3_cells.csv")
        S.put(f"q12.{name}_model_mean_max", float(mm.max()), f"highest model mean on the 52 common tasks ({mm.idxmax()})", "reports/r3_fb5/quality_corrected.csv; reports/r3/r3_cells.csv")
    qm = pd.read_csv(OUT / "quality_models_common.csv")
    # models that leave whitespace on blank lines: more than half of their programs on the 52 common tasks hold the Flake8 code W293
    share = q52.flake8_codes.fillna("").str.contains(r"(?:^|;)W293:").groupby(q52.model).mean()
    five = [s_ for s_ in D.panel if share[s_] > 0.5]
    wsrc = "reports/r3_fb5/quality_corrected.csv; reports/r3/r3_cells.csv"
    S.put("q12.w293_models", len(five), "panel models for which more than half of the programs on the 52 common tasks hold the Flake8 code W293 "
          "(whitespace on a blank line), standard prompt: " + "; ".join(five), wsrc)
    S.put("q12.w293_qwen_models", sum(1 for m in five if D.meta[m]["id"].startswith("qwen/")), "of these models, models whose identifier starts with qwen/",
          wsrc + "; configs/r3_panel.json")
    S.put("q12.w293_share_min_of_these", 100 * float(min(share[s_] for s_ in five)), "lowest share of programs with W293 among these models, in percent", wsrc)
    S.put("q12.w293_share_max_of_others", 100 * float(max(share[s_] for s_ in D.panel if s_ not in five)),
          "highest share of programs with W293 among the other panel models, in percent", wsrc)
    x = qm[(qm.measurement == "new") & (qm.common_tasks == 52) & qm.model.isin(five)]
    src = "reports/r3_fb5/quality_models_common.csv"
    a = x[x.measure == "style, all codes"]["mean"]
    b = x[x.measure == "style, no whitespace codes"]["mean"]
    S.put("q12.w293_all_codes_min", float(a.min()), "lowest model mean of style findings per 100 logical lines, all codes, these five models", src)
    S.put("q12.w293_all_codes_max", float(a.max()), "highest such mean", src)
    S.put("q12.w293_no_whitespace_min", float(b.min()), "lowest model mean without the whitespace codes, these five models", src)
    S.put("q12.w293_no_whitespace_max", float(b.max()), "highest such mean", src)
    # the five models are those with the highest means with all codes
    allc = qm[(qm.measurement == "new") & (qm.common_tasks == 52) & (qm.measure == "style, all codes")].sort_values("mean", ascending=False)
    S.put("q12.w293_models_are_top5", int(set(allc.model.head(5)) == set(five)), "1 if these five models have the five highest means with all codes", src)
    S.put("q12.w293_sixth_mean", float(allc["mean"].iloc[5]), "sixth highest mean with all codes", src)

    # ---- RQ2: pooled difference with the model as the unit
    Dm = np.array([100 * (D.get("fin", s, "sec").mean(axis=0) - D.get("fin", s, "std").mean(axis=0)) for s in D.panel])
    M_, T_ = Dm.shape
    rng = np.random.default_rng(Q2_SEED_TWOWAY)
    b2 = np.array([Dm[rng.integers(0, M_, M_)][:, rng.integers(0, T_, T_)].mean() for _ in range(2000)])
    S.put("rq2.twoway_ci95_low", float(np.percentile(b2, 2.5)), "pooled prompt difference, models and tasks both resampled", cells, Q2_SEED_TWOWAY, 2000, 95)
    S.put("rq2.twoway_ci95_high", float(np.percentile(b2, 97.5)), "pooled prompt difference, models and tasks both resampled", cells, Q2_SEED_TWOWAY, 2000, 95)
    est, lo, hi = q2_logit_prompt(D)
    S.put("rq2.logit_diff", est, "logistic regression on the prompt alone, difference of the predicted pass rates", cells)
    S.put("rq2.logit_ci95_low", lo, "the same, standard error clustered by model and task, t quantile with 18 degrees of freedom", cells, level=95)
    S.put("rq2.logit_ci95_high", hi, "the same, standard error clustered by model and task, t quantile with 18 degrees of freedom", cells, level=95)
    S.put("rq2.logit_df", M_ - 1, "degrees of freedom of the t quantile (models minus one)", cells)
    dm = Dm.mean(axis=1)
    loo = [float(np.delete(Dm, i, 0).mean()) for i in range(M_)]
    S.put("rq2.leave_one_out_min", min(loo), "lowest pooled difference when one model is left out", cells)
    S.put("rq2.leave_one_out_max", max(loo), "highest pooled difference when one model is left out", cells)
    signs = 1 - 2 * ((np.arange(2 ** M_)[:, None] >> np.arange(M_)[None, :]) & 1).astype(np.int8)
    S.put("rq2.randomization_p", float((np.abs((signs * dm).mean(axis=1)) >= abs(dm.mean()) - 1e-12).mean()),
          "randomization test over all sign patterns of the 19 model differences", cells)
    lo, hi = boot_ci(Dm.mean(axis=0), Q2_SEED_POOLED, 95.0, 5000)
    S.put("rq2.pooled_ci95_low", lo, "pooled prompt difference of the panel, task bootstrap", cells, Q2_SEED_POOLED, 5000, 95)
    S.put("rq2.pooled_ci95_high", hi, "pooled prompt difference of the panel, task bootstrap", cells, Q2_SEED_POOLED, 5000, 95)

    cp = pd.read_csv(FB3 / "stats_c19_prompt.csv").set_index("model")
    pq = float(cp.loc["qwen36-35b", "p_signflip_exact_holm"])
    S.put("rq2.qwen_signflip_holm_p_limit", 0.001 if pq < 0.001 else pq, "Holm-corrected sign-flip p of qwen36-35b as it prints: 0.001 stands for a value below 0.001",
          "reports/r3_fb3/stats_c19_prompt.csv")

    # ---- RQ2: treatments of the path-only replies (table of the treatments)
    pp = {s: D.rate(s) for s in D.panel}
    rows, maj, val, lead, taskmeans, diffs = [], {}, {}, {}, {}, {}
    for s in Q2_TWO:
        idx = D.slugs.index(s)
        Fs, Fc = D.get("fin", s, "std"), D.get("fin", s, "sec")
        Ps, As = q2_path_flags(D, s, "std")
        Pc, Ac = q2_path_flags(D, s, "sec")
        Ps &= D.get("pres", s, "std")
        Pc &= D.get("pres", s, "sec")
        d = 100 * (Fc.mean(axis=0) - Fs.mean(axis=0))

        def rank_all(v: float) -> int:
            return 1 + sum(1 for m in D.panel if m != s and pp[m] > v + 1e-9)
        # 1 primary analysis
        rows.append([s, "primary analysis", D.T, 100 * Fs.mean(), 100 * Fc.mean(), d.mean(), "", "", rank_all(100 * Fs.mean()), "", ""])
        # 2 repetitions that hold a program
        ok = ((~Ps).sum(axis=0) > 0) & ((~Pc).sum(axis=0) > 0)
        ms2 = np.where(~Ps, Fs, False).sum(axis=0) / np.maximum(1, (~Ps).sum(axis=0))
        mc2 = np.where(~Pc, Fc, False).sum(axis=0) / np.maximum(1, (~Pc).sum(axis=0))
        d2 = 100 * (mc2 - ms2)[ok]
        lo, hi = boot_ci(d2, Q2_SEED_REPS + idx)
        v2 = 100 * ms2[ok].mean()
        rows.append([s, "repetitions that hold a program", int(ok.sum()), v2, 100 * mc2[ok].mean(), d2.mean(), lo, hi, rank_all(v2), Q2_SEED_REPS + idx, 2000])
        # 3 tasks without a path-only final program under either prompt; rank with all models on these tasks
        keep = ~(Ps.any(axis=0) | Pc.any(axis=0))
        seed = Q2_SEED_CLEAN + idx + len(Q2_CLEAN_LABEL)
        lo, hi = boot_ci(d[keep], seed)
        v3 = 100 * Fs[:, keep].mean()
        on_keep = {m: D.rate(m, mask=keep) for m in D.panel}
        r3 = 1 + sum(1 for m in D.panel if m != s and on_keep[m] > v3 + 1e-9)
        rows.append([s, "tasks without a path-only final program", int(keep.sum()), v3, 100 * Fc[:, keep].mean(), d[keep].mean(), lo, hi, r3, seed, 2000])
        # 4 optimistic scenario: a path-only final program counts as a pass under both prompts
        Us, Uc = Fs | Ps, Fc | Pc
        d4 = 100 * (Uc.mean(axis=0) - Us.mean(axis=0))
        rows.append([s, "optimistic scenario", D.T, 100 * Us.mean(), 100 * Uc.mean(), d4.mean(), "", "", rank_all(100 * Us.mean()), "", ""])
        # 5 later runs with the lenient rule
        Ls, LIs = q2_lenient(D, s, "std")
        Lc, LIc = q2_lenient(D, s, "sec")
        d5 = Lc.mean(axis=0) - Ls.mean(axis=0)
        seed = Q2_SEED_LENIENT + ["qwen36-35b", "ministral-14b"].index(s)
        rng = np.random.default_rng(seed)
        bm = d5[rng.integers(0, len(d5), size=(2000, len(d5)))].mean(axis=1)
        rows.append([s, "later runs with the lenient rule", D.T, 100 * Ls.mean(), 100 * Lc.mean(), 100 * d5.mean(),
                     100 * float(np.percentile(bm, 2.5)), 100 * float(np.percentile(bm, 97.5)), rank_all(100 * Ls.mean()), seed, 2000])
        maj[s] = Ls.sum(axis=0) >= 3
        if s == "ministral-14b":
            S.put("rq2.ministral_later_minus_primary_std", 100 * (Ls.mean() - Fs.mean()), "final pass rate of the later runs minus the primary runs, standard prompt", cells + "; .agent_runs/sens_extract/*/grades.csv")
            S.put("rq2.ministral_later_minus_primary_sec", 100 * (Lc.mean() - Fc.mean()), "the same under the secure prompt", cells + "; .agent_runs/sens_extract/*/grades.csv")
        taskmeans[s] = Ls
        diffs[s] = 100 * (Lc.mean(axis=0) - Ls.mean(axis=0))
        val[s] = {"reps": v2, "optimistic": 100 * Us.mean(), "later": 100 * Ls.mean()}
        if s == "ministral-14b":
            # lead over the nearer of the two models that it passes, like for like
            two_above = [m for m in D.panel if pp[s] < pp[m] < v2]
            near = max(two_above, key=lambda m: pp[m])
            lead = {"reps": v2 - pp[near], "clean": v3 - on_keep[near], "optimistic": 100 * Us.mean() - pp[near], "later": 100 * Ls.mean() - pp[near]}
            S.put("rq2.ministral_models_passed", len(two_above), "models between the primary and the other values of ministral-14b: " + "; ".join(two_above), cells)
            S.put("rq2.ministral_gap_to_second", max(pp[m] for m in two_above) - pp[s], "pass rate of the higher of these two models minus the primary pass rate of ministral-14b", cells)
            for k, v in lead.items():
                S.put(f"rq2.ministral_lead.{k}", v, f"lead of ministral-14b over {near} under the treatment ({k}); on the same tasks for the treatment 'clean'", cells + "; run folders")
            small = sorted(lead.values())
            S.put("rq2.ministral_lead_low_of_three", small[0], "lowest of the three smallest leads", cells + "; run folders")
            S.put("rq2.ministral_lead_high_of_three", small[2], "highest of the three smallest leads", cells + "; run folders")
            S.put("rq2.ministral_lead_treatments", len(small), "treatments other than the primary analysis", cells)
            S.put("rq2.ministral_lead_treatments_below_half_point", sum(1 for v in small if v < 0.5), "of these, treatments with a lead below half a point", cells)
    write_csv("audit_q2_treatments.csv", ["model", "treatment", "tasks", "standard_pct", "secure_pct", "diff_pp", "ci95_low",
                                          "ci95_high", "rank", "seed", "draws"], rows)

    # ---- both models replaced by their later runs
    pairs = list(combinations(range(len(D.panel)), 2))
    majall = np.array([maj[s] if s in maj else D.get("fin", s, "std").sum(axis=0) >= 3 for s in D.panel])
    pm = [mcnemar_exact(majall[i], majall[j])[2] for i, j in pairs]
    src = cells + "; .agent_runs/sens_extract/*/grades.csv"
    S.put("rq2.later.pairs_mcnemar", int(np.sum(holm(pm) < 0.05)), "pairs separated after Holm, exact McNemar test, two models replaced by their later runs", src)
    K = np.array([(taskmeans[s] if s in taskmeans else D.get("fin", s, "std")).sum(axis=0) for s in D.panel]).astype(np.int64)
    ps = [q2_signflip_exact(K[i] - K[j]) for i, j in pairs]
    S.put("rq2.later.pairs_signflip", int(np.sum(holm(ps) < 0.05)), "pairs separated after Holm, exact sign-flip test, two models replaced by their later runs", src)
    r = dict(pp)
    for s in Q2_TWO:
        r[s] = val[s]["later"]
    S.put("rq2.later.first_model_unchanged", int(max(r, key=r.get) == max(pp, key=pp.get)), "1 if the model with the highest pass rate is the same", src)
    D2 = Dm.copy()
    for s in Q2_TWO:
        D2[D.panel.index(s)] = diffs[s]
    lo, hi = boot_ci(D2.mean(axis=0), Q2_SEED_POOLED, 90.0, 5000)
    S.put("rq2.later.pooled_diff", float(D2.mean()), "pooled prompt difference, two models replaced by their later runs", src)
    S.put("rq2.later.pooled_ci90_low", lo, "task bootstrap", src, Q2_SEED_POOLED, 5000, 90)
    S.put("rq2.later.pooled_ci90_high", hi, "task bootstrap", src, Q2_SEED_POOLED, 5000, 90)
    # the two models are those with later runs in the stored table of step 3
    later = sorted({r_["model"] for r_ in csv.DictReader((R3 / "r3_sens_extract.csv").open(encoding="utf-8")) if r_["rule"] != "primary"})
    if later != sorted(Q2_TWO):
        raise SystemExit("the models with later runs in reports/r3/r3_sens_extract.csv are not the two models of this part")
    D17 = np.array([Dm[i] for i, s in enumerate(D.panel) if s not in later])
    lo, hi = boot_ci(D17.mean(axis=0), Q2_SEED_POOLED, 90.0, 5000)
    S.put("rq2.without_two.models", len(D17), "panel models without the models that have later runs with the lenient rule (" + "; ".join(later) + ")",
          cells + "; reports/r3/r3_sens_extract.csv")
    S.put("rq2.without_two.pooled_diff", float(D17.mean()), "pooled prompt difference without the two models", cells)
    S.put("rq2.without_two.pooled_ci90_low", lo, "task bootstrap", cells, Q2_SEED_POOLED, 5000, 90)
    S.put("rq2.without_two.pooled_ci90_high", hi, "task bootstrap", cells, Q2_SEED_POOLED, 5000, 90)

    # ---- tiers and agreement with the other benchmarks under the three treatments on all 386 tasks
    xb = pd.read_csv(R3 / "xb_models.csv").set_index("model")
    res = {}
    for tr_ in ("primary", "reps", "optimistic", "later"):
        v = dict(pp)
        if tr_ != "primary":
            for s in Q2_TWO:
                v[s] = val[s][tr_]
        Mv = [v[m] for m in D.panel if D.tier[m] == "medium"]
        Sv = [v[m] for m in D.panel if D.tier[m] == "small"]
        res[tr_] = dict(ahead=sum(a > b for a in Mv for b in Sv), pairs=len(Mv) * len(Sv),
                        p=float(stats.mannwhitneyu(Mv, Sv, alternative="two-sided", method="exact").pvalue),
                        diff=float(np.mean(Mv) - np.mean(Sv)),
                        he=tau_b([v[m] for m in D.panel], [float(xb.loc[m, "HumanEval+_%"]) for m in D.panel]),
                        mb=tau_b([v[m] for m in D.panel], [float(xb.loc[m, "MBPP+_%"]) for m in D.panel]),
                        above=sum(1 for m in D.panel if D.tier[m] == "medium" and v[m] < v["ministral-14b"]),
                        rank_q=1 + sum(1 for m in D.panel if v[m] > v["qwen36-35b"] + 1e-9),
                        rank_m=1 + sum(1 for m in D.panel if v[m] > v["ministral-14b"] + 1e-9))
    src = cells + "; run folders; reports/r3/xb_models.csv"
    write_csv("audit_q2_tiers.csv", ["treatment", "medium_ahead_pairs", "pairs_medium_small", "p_medium_small", "diff_medium_small",
                                     "tau_b_humaneval_plus", "tau_b_mbpp_plus", "medium_models_below_ministral", "rank_qwen36", "rank_ministral"],
              [[k, r_["ahead"], r_["pairs"], r_["p"], r_["diff"], r_["he"], r_["mb"], r_["above"], r_["rank_q"], r_["rank_m"]] for k, r_ in res.items()])
    other = [res[k] for k in ("reps", "optimistic", "later")]
    for name, f in (("medium_ahead_pairs", "ahead"), ("p_medium_small", "p"), ("diff_medium_small", "diff"), ("tau_humaneval_plus", "he"),
                    ("tau_mbpp_plus", "mb"), ("medium_models_below_ministral", "above")):
        S.put(f"rq2.other.{name}_min", min(o[f] for o in other), f"lowest value over the three other treatments on all 386 tasks ({name})", src)
        S.put(f"rq2.other.{name}_max", max(o[f] for o in other), f"highest value over the three other treatments on all 386 tasks ({name})", src)
    S.put("rq2.other.small_models_above_medium", 1, "small models that lie above medium models under the other treatments (ministral-14b)", src)
    S.put("rq2.primary.tau_mbpp_plus", res["primary"]["mb"], "Kendall tau-b with MBPP+ in the primary analysis", src)
    S.put("rq2.primary.tau_humaneval_plus", res["primary"]["he"], "Kendall tau-b with HumanEval+ in the primary analysis", src)
    S.write()


# ---------------------------------------------------------------- RQ3.1 and RQ3.2: values without a stored source

def part_r3(D: Data) -> None:
    S = Sheet("r3")

    # share of tasks with the same outcome in all five repetitions, as a fraction (second source of the reliability table)
    rows = []
    for s in D.slugs:
        for p in PROMPTS:
            x = D.get("fin", s, p).sum(axis=0)
            rows.append([s, p, float(((x == 0) | (x == 5)).mean())])
    write_csv("audit_r3_reliability.csv", ["model", "prompt", "same_in_all5_share"], rows)

    # panel models with fewer than 25 mixed tasks under the standard prompt, and how many of them pass less than half
    few = []
    for s in D.panel:
        x = D.get("fin", s, "std").sum(axis=0)
        if int(((x > 0) & (x < 5)).sum()) < 25:
            few.append(s)
    S.put("mixed.models_below_25", len(few), "panel models with fewer than 25 mixed tasks, standard prompt")
    S.put("mixed.models_below_25_passing_less_than_half", sum(1 for s in few if D.rate(s) < 50.0),
          "of these, models with a pass rate below 50%")
    S.put("mixed.models_range_below_10", sum(1 for s in D.panel if int(np.ptp(D.get("fin", s, "std").sum(axis=1))) < 10),
          "panel models whose number of tasks passed in a single run varies by fewer than 10, standard prompt")

    # "one task in n": reciprocal of the median share of mixed tasks
    shares, panel_shares = [], []
    for s in D.slugs:
        for p in PROMPTS:
            x = D.get("fin", s, p).sum(axis=0)
            v = float(((x > 0) & (x < 5)).mean())
            shares.append(v)
            if s in D.tier:
                panel_shares.append(v)
    S.put("mixed.one_in_n_median", 1.0 / float(np.median(shares)), "reciprocal of the median share of mixed tasks, 52 configurations")
    S.put("mixed.one_in_n_median_panel", 1.0 / float(np.median(panel_shares)), "the same over the 38 configurations of the panel")

    # rows of the comparison with the conference run in which that run differs from a repetition on more tasks
    # than two repetitions differ from each other
    be = pd.read_csv(R3 / "r3_bridge_equivalence.csv")
    src = "reports/r3/r3_bridge_equivalence.csv"
    S.put("bridge.rows", len(be), "rows (model and prompt) of the comparison with the conference run", src)
    S.put("bridge.rows_conference_differs_more", int((be.tasks_differ_r2_vs_one_rep > be.tasks_differ_between_reps).sum()),
          "rows in which the conference run differs from a repetition on more tasks than two repetitions do", src)
    S.put("bridge.rows_within_one_point", int((be.diff_pp.abs() <= 1.0).sum()), "rows with a difference of at most one point", src)
    br = pd.read_csv(R3 / "r3_bridge.csv")
    std = br[br.prompt == "std"].set_index("model")
    conf = std.r2_final_pass.rank(ascending=False, method="min")
    rer = std.bridge_final_mean.rank(ascending=False, method="min")
    untied = [m for m in std.index if int((conf == conf[m]).sum()) == 1]
    S.put("bridge.models_same_rank_standard", int(sum(conf[m] == rer[m] for m in untied)),
          "conference models without a tie in the conference run whose rank is the same in the rerun, standard prompt", "reports/r3/r3_bridge.csv")
    S.put("bridge.models_tied_first_conference_run", int((conf == 1).sum()), "models tied for the first place in the conference run, standard prompt", "reports/r3/r3_bridge.csv")

    # reasoning tokens that the rerun records for one conference model, per task on the published tasks
    # (sum over the calls of a run on these tasks, mean over the five runs, divided by the number of tasks)
    v1_tasks = {t for t in D.tasks if D.v1[D.tidx[t]]}
    for p in PROMPTS:
        per_run = []
        for k in range(1, 6):
            n = 0
            with (RUNS / f"r3-bridge-sonnet5-{p}-rep{k}" / "events.jsonl").open(encoding="utf-8") as fh:
                for line in fh:
                    e = json.loads(line)
                    if e.get("event") == "api_call" and e.get("task_id") in v1_tasks:
                        n += int(e.get("reasoning_tokens") or 0)
            per_run.append(n)
        S.put(f"bridge.sonnet5_reasoning_tokens_per_task_v1.{p}", float(np.mean(per_run)) / len(v1_tasks),
              "reasoning tokens per task on the published tasks, mean of five runs", ".agent_runs/r3-bridge-sonnet5-<prompt>-rep<k>/events.jsonl")
    S.write()

    # pairs of panel models separated with k of the five repetitions (last column of the table of the results from
    # k repetitions and the counts in its caption). Each subset of k repetitions is one family of 171 pairs for each
    # test. The unadjusted and the Holm-adjusted p values are written, so that the audit can compute the adjustment
    # again. The counts must equal reports/r3_fb3/stats_c19_budget.csv, which holds the printed values.
    F5 = np.array([D.get("fin", s, "std") for s in D.panel])      # model x repetition x task
    pairs = np.array(list(combinations(range(len(D.panel)), 2)))
    bud = {int(r["k"]): r for r in csv.DictReader((FB3 / "stats_c19_budget.csv").open(newline="", encoding="utf-8"))}
    rows = []
    for k in (1, 3):
        n_mc, n_sf = [], []
        for sub in combinations(range(5), k):
            Kk = F5[:, list(sub), :].sum(axis=1).astype(np.int64)
            maj = Kk >= (k + 1) // 2
            a, b = maj[pairs[:, 0]], maj[pairs[:, 1]]
            n10, n01 = np.sum(a & ~b, axis=1), np.sum(~a & b, axis=1)
            pm = r4_mcnemar_p(n10, n01)
            ps = np.array([r4_signflip_exact(Kk[i] - Kk[j]) for i, j in pairs])
            hm, hs = holm(pm), holm(ps)
            n_mc.append(int(np.sum(hm < 0.05)))
            n_sf.append(int(np.sum(hs < 0.05)))
            name = " ".join(str(r + 1) for r in sub)
            for q, (i, j) in enumerate(pairs):
                rows.append([k, name, D.panel[i], D.panel[j], int(n10[q]), int(n01[q]), float(pm[q]), float(hm[q]), int(hm[q] < 0.05),
                             float(ps[q]), float(hs[q]), int(hs[q] < 0.05)])
        got = [f"{np.mean(n_mc):.2f}", str(min(n_mc)), str(max(n_mc)), f"{np.mean(n_sf):.2f}", str(min(n_sf)), str(max(n_sf))]
        want = [bud[k][c] for c in ("mcnemar_mean", "mcnemar_min", "mcnemar_max", "signflip_mean", "signflip_min", "signflip_max")]
        if got != want:
            raise SystemExit(f"pairs separated with k = {k}: {got} computed, {want} in stats_c19_budget.csv")
    write_csv("audit_r3_budget_pairs.csv", ["k", "repetitions", "model_a", "model_b", "majority_a_only", "majority_b_only", "p_mcnemar",
                                            "p_mcnemar_holm", "sep_mcnemar", "p_signflip_exact", "p_signflip_holm", "sep_signflip"], rows)


# ---------------------------------------------------------------- RQ4.1 and RQ4.2

R4_SEED_CHECK = 20261117     # seed of the earlier check that first computed the intervals of the two comparisons of
                              # task groups (fitting tasks, changed tasks); its random calls are repeated in their order
R4_SEED_SUBSETS = 20261123    # base seed of the analyses added after the primary analysis (reports/r3_fb3);
                              # offsets 120 and 121 as in scripts/ext/fb3_stats_c19.py
R4_NSUB = 1000                # random subsets for a count at an equal number of tasks
R4_PILOT_COMMIT = "d67eea10"  # version of the tasks given to the second rater
R4_FINAL_TAG = "v2-tasks-final"


def r4_signflip_exact(d) -> float:
    """Exact two-sided sign-flip test of sum(d) = 0 for integer differences, by convolution over the tasks."""
    d = np.asarray(d, dtype=np.int64)
    obs = abs(int(d.sum()))
    k = np.abs(d[d != 0])
    if len(k) == 0:
        return 1.0
    dist = np.ones(1)
    for v in k:
        new = np.zeros(len(dist) + 2 * v)
        new[:len(dist)] += 0.5 * dist
        new[2 * v:] += 0.5 * dist
        dist = new
    tot = (len(dist) - 1) // 2
    s = np.abs(np.arange(-tot, tot + 1))
    return float(min(1.0, dist[s >= obs - 1e-9].sum()))


def r4_mcnemar_p(n10: np.ndarray, n01: np.ndarray) -> np.ndarray:
    n = n10 + n01
    p = np.minimum(1.0, 2.0 * stats.binom.cdf(np.minimum(n10, n01), n, 0.5))
    return np.where(n == 0, 1.0, p)


def r4_pairs_mcnemar(maj: np.ndarray, cols, pairs: np.ndarray) -> int:
    """Pairs of rows with a Holm-adjusted exact McNemar p below 0.05 on the given task columns."""
    X = maj[:, cols]
    a, b = X[pairs[:, 0]], X[pairs[:, 1]]
    return int(np.sum(holm(r4_mcnemar_p(np.sum(a & ~b, axis=1), np.sum(~a & b, axis=1))) < 0.05))


def r4_changed_paths() -> list[str]:
    """Paths under tasks/python that differ between the version given to the second rater and the final tag.

    The list is the stored output of `git diff --name-only d67eea10 v2-tasks-final -- tasks/python`
    (reports/r3_fb6/changed_task_files.csv, written by scripts/ext/fb6_changed_tasks.py). The script stops if it is missing.
    """
    from fb6_inputs import changed_task_files
    return changed_task_files()


def r4_evalplus(ds: str, slugs: list[str]) -> np.ndarray:
    """Models x problems, True where the one sample passes the base and the added tests."""
    per = {}
    for s in slugs:
        ev = json.loads((RUNS / "xb" / ds / s / "samples_eval_results.json").read_text(encoding="utf-8"))["eval"]
        if any(len(v) != 1 for v in ev.values()):
            raise SystemExit(f"{ds} {s}: more than one sample for a problem")
        per[s] = {k: v[0] for k, v in ev.items()}
    ids = sorted(set.intersection(*[set(p) for p in per.values()]))
    return np.array([[per[s][t]["base_status"] == "pass" and per[s][t]["plus_status"] == "pass" for t in ids] for s in slugs])


def part_r4(D: Data) -> None:
    S = Sheet("r4")
    P = len(D.panel)
    F5 = np.array([D.get("fin", s, "std") for s in D.panel])      # model x repetition x task
    I5 = np.array([D.get("ini", s, "std") for s in D.panel])
    F, I = F5.mean(1), I5.mean(1)
    K = F5.sum(1).astype(np.int64)                                # passes of five
    maj = K >= 3
    pairs = np.array(list(combinations(range(P), 2)))
    tv = 100 * F.mean(0)

    # ceiling and floor by group (Table of the tasks at the two ends of the scale)
    groups = [("large", [s for s in D.panel if D.tier[s] == "large"]), ("medium", [s for s in D.panel if D.tier[s] == "medium"]),
              ("small", [s for s in D.panel if D.tier[s] == "small"]), ("panel", D.panel), ("conference", D.bridge)]
    rows = []
    for g, ml in groups:
        X = np.array([D.get("fin", s, "std") for s in ml])
        ceil, floor = X.all(axis=(0, 1)), (~X).all(axis=(0, 1))
        for ts, m in (("v1", D.v1), ("v2", D.v2)):
            rows.append([g, len(ml), ts, int(m.sum()), int((ceil & m).sum()), int((floor & m).sum())])
    write_csv("audit_r4_ceiling.csv", ["group", "models", "task_set", "tasks", "ceiling", "floor"], rows)

    # pairs within a tier, Holm over these pairs
    wp = np.array([[i, j] for i, j in pairs if D.tier[D.panel[i]] == D.tier[D.panel[j]]])
    S.put("r4.tier_pairs", len(wp), "pairs of panel models of the same tier", "configs/r3_panel.json")
    for ts, m in (("v1", D.v1), ("v2", D.v2)):
        cols = np.where(m)[0]
        S.put(f"r4.tier_pairs_mcnemar_{ts}", r4_pairs_mcnemar(maj, cols, wp), "same-tier pairs separated, exact McNemar test on the majority outcome, Holm over these pairs")
        psf = [r4_signflip_exact(K[i, cols] - K[j, cols]) for i, j in wp]
        S.put(f"r4.tier_pairs_signflip_{ts}", int(np.sum(holm(psf) < 0.05)), "same-tier pairs separated, exact sign-flip test on the per-task pass counts, Holm over these pairs")

    # length of the public test file
    nl = {}
    for t in D.tasks:
        fs = sorted((ROOT / "tasks" / "python" / t / "tests_public").glob("test_*.py"))
        if len(fs) != 1:
            raise SystemExit(f"expected one public test file for {t}")
        nl[t] = len(fs[0].read_text(encoding="utf-8").splitlines())
    long = np.array([nl[t] > 80 for t in D.tasks])
    src_len = "tasks/python/<task>/tests_public/test_*.py; reports/r3/r3_cells.csv"
    S.put("r4.long_v2", int((long & D.v2).sum()), "v2 tasks whose public test file has more than 80 lines", src_len)
    S.put("r4.fit_v2", int((~long & D.v2).sum()), "v2 tasks whose public test file has at most 80 lines", src_len)
    S.put("r4.long_v1", int((long & D.v1).sum()), "v1 tasks whose public test file has more than 80 lines", src_len)
    S.put("r4.fit_v1", int((~long & D.v1).sum()), "v1 tasks whose public test file has at most 80 lines", src_len)
    cc = Counter(D.cat[t] for t in D.tasks if long[D.tidx[t]] and D.v2[D.tidx[t]])
    S.put("r4.long_v2_top3_categories", sum(v for _, v in cc.most_common(3)), "long-file v2 tasks in the three categories with the most of them", src_len)
    S.put("r4.long_v2_top_categories_n", 3, "number of categories counted in the line above", src_len)
    nfail = 0
    for s in D.panel:
        for k in range(1, 6):
            with (RUNS / f"r3-{s}-std-rep{k}" / "grades.csv").open(newline="", encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    if r["task"] in D.tidx and long[D.tidx[r["task"]]] and D.v2[D.tidx[r["task"]]] \
                            and r["program_present"] == "True" and r["attempt1_public_pass"] != "True":
                        nfail += 1
    S.put("r4.long_v2_initial_fail_public", nfail, "initial programs of the panel, standard prompt, that fail the public tests on the long-file v2 tasks",
          ".agent_runs/r3-<model>-std-rep<k>/grades.csv; tasks/python/<task>/tests_public")
    fit1, fit2 = np.where(~long & D.v1)[0], np.where(~long & D.v2)[0]
    S.put("r4.fit_v1_pct", float(tv[fit1].mean()), "pass rate of the panel on the fitting v1 tasks, standard prompt", src_len)
    S.put("r4.fit_v2_pct", float(tv[fit2].mean()), "pass rate of the panel on the fitting v2 tasks, standard prompt", src_len)
    S.put("r4.fit_diff", float(tv[fit2].mean() - tv[fit1].mean()), "difference, fitting v2 minus fitting v1 tasks", src_len)
    S.put("r4.full_diff", float(tv[D.v2].mean() - tv[D.v1].mean()), "difference, all v2 minus all v1 tasks")
    S.put("r4.fit_models_lower_on_v2", int(np.sum(F[:, fit2].mean(1) < F[:, fit1].mean(1))), "panel models with a lower pass rate on the fitting v2 tasks", src_len)
    S.put("r4.models_lower_on_v2", int(np.sum(F[:, D.v2].mean(1) < F[:, D.v1].mean(1))), "panel models with a lower pass rate on the v2 tasks")
    S.put("r4.fit_pairs_v2", r4_pairs_mcnemar(maj, fit2, pairs), "pairs separated by the fitting v2 tasks, McNemar, Holm over 171", src_len)
    rng = np.random.default_rng(R4_SEED_SUBSETS + 120)
    sub = [r4_pairs_mcnemar(maj, rng.choice(fit1, size=len(fit2), replace=False), pairs) for _ in range(R4_NSUB)]
    S.put("r4.fit_pairs_v1_reduced", float(np.mean(sub)), "pairs separated by the fitting v1 tasks reduced to the number of fitting v2 tasks, mean over subsets",
          src_len, seed=R4_SEED_SUBSETS + 120, draws=R4_NSUB)

    # tasks changed between the version given to the second rater and the final tag
    ch = {t: set() for t in D.tasks if D.v2[D.tidx[t]]}
    for p in r4_changed_paths():
        parts = p.split("/")
        if len(parts) < 4 or parts[2] not in ch:
            continue
        ch[parts[2]].add("desc" if p.endswith("task.yaml") else "sol" if "/src/" in p else "tests" if "/tests" in p else "other")
    cix = np.array([D.tidx[t] for t in ch if ch[t]])
    uix = np.array([D.tidx[t] for t in ch if not ch[t]])
    all3 = np.array([D.tidx[t] for t in ch if ch[t] == {"desc", "sol", "tests"}])
    src_git = f"git diff --name-only {R4_PILOT_COMMIT} {R4_FINAL_TAG} -- tasks/python; reports/r3/r3_cells.csv"
    S.put("r4.pilot_changed", len(cix), "v2 tasks with a changed file", src_git)
    S.put("r4.pilot_unchanged", len(uix), "v2 tasks without a changed file", src_git)
    S.put("r4.pilot_changed_pct", float(tv[cix].mean()), "pass rate of the panel on the changed tasks, standard prompt", src_git)
    S.put("r4.pilot_unchanged_pct", float(tv[uix].mean()), "pass rate of the panel on the unchanged tasks", src_git)
    S.put("r4.pilot_diff", float(tv[cix].mean() - tv[uix].mean()), "difference, changed minus unchanged", src_git)
    S.put("r4.pilot_all_three", len(all3), "tasks in which the description, the reference solution and the tests changed", src_git)
    S.put("r4.pilot_all_three_pct", float(tv[all3].mean()), "pass rate of the panel on these tasks", src_git)
    S.put("r4.pilot_pairs_unchanged", r4_pairs_mcnemar(maj, uix, pairs), "pairs separated by the unchanged tasks, McNemar, Holm over 171", src_git)
    rng = np.random.default_rng(R4_SEED_SUBSETS + 121)
    sub = [r4_pairs_mcnemar(maj, rng.choice(cix, size=len(uix), replace=False), pairs) for _ in range(R4_NSUB)]
    S.put("r4.pilot_pairs_changed_reduced", float(np.mean(sub)), "pairs separated by the changed tasks reduced to the number of unchanged tasks, mean over subsets",
          src_git, seed=R4_SEED_SUBSETS + 121, draws=R4_NSUB)

    # the two intervals for a difference between two groups of tasks. They were first computed in one random stream;
    # the calls before them are repeated so that the same draws are used (5,000 draws, each group drawn by itself).
    rng = np.random.default_rng(R4_SEED_CHECK)

    def boot2(a, b, nb=5000):
        d = [a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean() for _ in range(nb)]
        return np.percentile(d, [2.5, 97.5])
    keep = {}
    for lab, V in (("initial", I), ("final", F)):
        x = 100 * V.mean(0)
        keep[lab, "long"] = boot2(x[long & D.v2], x[~long & D.v2])
        keep[lab, "fit"] = boot2(x[~long & D.v2], x[~long & D.v1])
        keep[lab, "all"] = boot2(x[D.v2], x[D.v1])
    i1 = np.where(D.v1)[0]
    for _ in range(R4_NSUB):
        rng.choice(fit1, size=len(fit2), replace=False)
    for _ in range(R4_NSUB):
        rng.choice(i1, size=len(fit2), replace=False)
    lo, hi = boot2(tv[cix], tv[uix])
    how = "percentile interval, the two groups of tasks drawn separately, random stream of the first computation"
    S.put("r4.fit_diff_ci95_low", float(keep["final", "fit"][0]), how, src_len, seed=R4_SEED_CHECK, draws=5000, level=95)
    S.put("r4.fit_diff_ci95_high", float(keep["final", "fit"][1]), how, src_len, seed=R4_SEED_CHECK, draws=5000, level=95)
    S.put("r4.pilot_diff_ci95_low", float(lo), how, src_git, seed=R4_SEED_CHECK, draws=5000, level=95)
    S.put("r4.pilot_diff_ci95_high", float(hi), how, src_git, seed=R4_SEED_CHECK, draws=5000, level=95)

    # the two public benchmarks: problems solved by every model and by no model
    src_xb = ".agent_runs/xb/<benchmark>/<model>/samples_eval_results.json"
    rates = {}
    xb_label = {"humaneval_plus": "HumanEval+", "mbpp_plus": "MBPP+"}
    with (OUT / "instrument_values.csv").open(newline="", encoding="utf-8") as fh:
        xb_stored = {r["key"][len("c18_pairs_"):]: int(r["value"]) for r in csv.DictReader(fh) if r["key"] in ("c18_pairs_humaneval_plus", "c18_pairs_mbpp_plus")}
    xb_rows = []
    for ds, name in (("humaneval", "humaneval_plus"), ("mbpp", "mbpp_plus")):
        X = r4_evalplus(ds, D.panel)
        rates[name] = 100 * X.mean(axis=1)
        S.put(f"r4.{name}_problems", X.shape[1], "problems with a graded sample for every model", src_xb)
        S.put(f"r4.{name}_solved_by_all", int(X.all(axis=0).sum()), "problems that every panel model solves", src_xb)
        S.put(f"r4.{name}_solved_by_all_pct", 100 * float(X.all(axis=0).mean()), "share of the problems", src_xb)
        S.put(f"r4.{name}_solved_by_none", int((~X).all(axis=0).sum()), "problems that no panel model solves", src_xb)
        S.put(f"r4.{name}_min_pct", float(rates[name].min()), "lowest pass rate of a panel model", src_xb)
        S.put(f"r4.{name}_max_pct", float(rates[name].max()), "highest pass rate of a panel model", src_xb)
        S.put(f"r4.{name}_range", float(rates[name].max() - rates[name].min()), "highest minus lowest pass rate", src_xb)
        # the 171 pairs of panel models on this benchmark, one run: exact McNemar test and Holm adjustment, so that the
        # audit can compute the adjustment again. The count must equal reports/r3_fb5/instrument_values.csv.
        a, b = X[pairs[:, 0]], X[pairs[:, 1]]
        n10, n01 = np.sum(a & ~b, axis=1), np.sum(~a & b, axis=1)
        pm = r4_mcnemar_p(n10, n01)
        hm = holm(pm)
        if int(np.sum(hm < 0.05)) != xb_stored[name]:
            raise SystemExit(f"pairs separated by {name}: {int(np.sum(hm < 0.05))} computed, {xb_stored[name]} in instrument_values.csv")
        xb_rows += [[xb_label[name], X.shape[1], D.panel[i], D.panel[j], int(n10[q]), int(n01[q]), float(pm[q]), float(hm[q]), int(hm[q] < 0.05)]
                    for q, (i, j) in enumerate(pairs)]
    write_csv("audit_r4_pairs_public.csv", ["benchmark", "problems", "model_a", "model_b", "a_only", "b_only", "p_mcnemar", "p_mcnemar_holm",
                                            "sep_mcnemar"], xb_rows)
    common = np.array([D.get("fin", s, "std") for s in D.panel]).all(axis=(0, 1))
    S.put("r4.codeassay_solved_by_all_pct", 100 * float(common.mean()), "share of the 386 tasks that every panel model passes in all five repetitions")
    one = [int(F5[:, k, :].all(axis=0).sum()) for k in range(5)]
    S.put("r4.codeassay_solved_by_all_one_rep_min", min(one), "tasks passed by every panel model in one repetition, lowest of the five")
    S.put("r4.codeassay_solved_by_all_one_rep_max", max(one), "the same, highest of the five")
    rate = F.mean(1)
    S.put("r4.codeassay_sd_five_reps", 100 * float(rate.std(ddof=1)), "standard deviation of the 19 pass rates, five repetitions")
    S.put("r4.codeassay_sd_one_rep_mean", 100 * float(np.mean([F5[:, k, :].mean(1).std(ddof=1) for k in range(5)])), "the same for one repetition, mean of the five")
    S.write()


# ---------------------------------------------------------------- matched estimate for the cells with a discarded first program

PROT_SEED = 20261123     # task draws of the matched estimate in scripts/ext/fb3_protocol.py (SEED_C14)
PROT_DRAWS = 2000        # draws of that script (NBOOT)


def part_prot(D: Data) -> None:
    """Pooled matched estimate of reports/r3_fb3/protocol.md, section 4, which that report gives in its text only.

    For each cell with a discarded first program, the expected outcome is the mean outcome of the other
    repetitions of the same model, prompt and task that had a second call and no discarded program. The
    estimate is the sum of observed minus expected outcomes over the cells of a group, in points of its
    pass rate. The interval uses the same multinomial task draws as the script that wrote the report.
    """
    S = Sheet("prot")
    src = "reports/r3_fb3/protocol_c14_cells.csv; reports/r3/r3_cells.csv"
    aff = pd.read_csv(FB3 / "protocol_c14_cells.csv")
    rng = np.random.default_rng(PROT_SEED)
    W = rng.multinomial(D.T, np.full(D.T, 1.0 / D.T), size=PROT_DRAWS).astype(float)
    am = {(s, p): np.zeros((5, D.T), dtype=bool) for s in D.slugs for p in PROMPTS}
    for r in aff.itertuples():
        am[(r.model, r.prompt)][r.rep - 1, D.tidx[r.task]] = True
    groups = {"all": [(s, p) for s in D.slugs for p in PROMPTS], "panel": [(s, p) for s in D.panel for p in PROMPTS]}
    for g, cs in groups.items():
        cf, ci = np.zeros(D.T), np.zeros(D.T)
        n = nm = 0
        for s, p in cs:
            fh, ih, rp, a = D.get("fin", s, p), D.get("ini", s, p), D.get("rep", s, p), am[(s, p)]
            for k0, i in zip(*np.nonzero(a)):
                n += 1
                others = [j for j in range(5) if j != k0 and not a[j, i] and rp[j, i]]
                if others:
                    nm += 1
                    cf[i] += float(fh[k0, i]) - float(np.mean([fh[j, i] for j in others]))
                    ci[i] += float(ih[k0, i]) - float(np.mean([ih[j, i] for j in others]))
        ncell = len(cs) * 5 * D.T
        S.put(f"prot.{g}.cells", n, "cells with a discarded first program", src)
        S.put(f"prot.{g}.matched_cells", nm, "of these, cells with a matched repetition", src)
        for name, c in (("final", cf), ("initial", ci)):
            b = 100 * (W @ c) / ncell
            how = f"matched estimate, {name} programs, points of the pass rate of the group"
            S.put(f"prot.{g}.{name}_diff", 100 * c.sum() / ncell, how, src)
            S.put(f"prot.{g}.{name}_ci95_low", float(np.percentile(b, 2.5)), how + ", percentile interval over task draws", src, seed=PROT_SEED, draws=PROT_DRAWS, level=95)
            S.put(f"prot.{g}.{name}_ci95_high", float(np.percentile(b, 97.5)), how + ", percentile interval over task draws", src, seed=PROT_SEED, draws=PROT_DRAWS, level=95)
    S.write()


# ---------------------------------------------------------------- public benchmarks, small tier (unrounded)

def part_xbs(D: Data) -> None:
    """Lowest and highest pass rate of the small tier on the two public benchmarks, from the result files.

    reports/r3/xb_models.csv stores these pass rates with one decimal, which cannot settle a value that the
    text prints without decimals.
    """
    S = Sheet("xbs")
    small = [s for s in D.panel if D.tier[s] == "small"]
    src = ".agent_runs/xb/<dataset>/<slug>/samples_eval_results.json"
    rates = {ds: [100 * float(x.mean()) for x in r4_evalplus(ds, small)] for ds in ("humaneval", "mbpp")}
    both = rates["humaneval"] + rates["mbpp"]
    S.put("xbs.small_min", min(both), "lowest pass rate of a small model on HumanEval+ or MBPP+", src)
    S.put("xbs.small_max", max(both), "highest pass rate of a small model on HumanEval+ or MBPP+", src)
    S.write()


# ---------------------------------------------------------------- replies at the output limit, format of the replies,
# ---------------------------------------------------------------- and values restated outside the Results

OUT_SEED_FAMILIES = 3219     # seed of the check that leaves model families out (the seed of the pooled prompt interval)
OUT_DRAWS_FAMILIES = 2000    # task draws of that check


def out_family(slug: str) -> str:
    if slug.startswith("qwen"):
        return "qwen"
    if slug.startswith("deepseek"):
        return "deepseek"
    if "mistral" in slug or "ministral" in slug:
        return "mistral"
    return slug


def out_read_runs(D: Data):
    """Replies that ended at the output limit and responses without content, from the call records of the 260 runs.

    For each cell the reply behind the final program is the last second-call reply that holds a program, or else
    the last first-call reply, among the calls after the last restart of the task.
    """
    q = D.quality
    parses = {(r, t): p == 1 for r, t, p in zip(q["run"], q["task"], q["parses"])}
    runs = pd.read_csv(R3 / "r3_runs.csv")
    replies = []            # one dict per reply that ended at the limit
    cells = {}              # (model, prompt, rep, task) -> final program comes from such a reply, passed
    nocontent = Counter()   # (model, prompt, attempt) -> responses with an empty body
    limit_resp = Counter()  # (model, prompt) -> replies at the limit
    for r in runs.itertuples():
        root = RUNS / r.run
        ev = [json.loads(x) for x in (root / "events.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        with (root / "grades.csv").open(newline="", encoding="utf-8") as fh:
            grades = {x["task"]: x for x in csv.DictReader(fh)}
        last_restart, calls = {}, defaultdict(list)
        for i, e in enumerate(ev):
            if e.get("event") == "driver_reissue":
                last_restart[e["task_id"]] = i
            elif e.get("event") == "api_call":
                calls[e["task_id"]].append((i, e))
                if e.get("empty_code") and e.get("finish_reason") is None:
                    nocontent[(r.model, r.prompt, e["attempt"])] += 1
                if e.get("finish_reason") == "length":
                    limit_resp[(r.model, r.prompt)] += 1
        for t, g in grades.items():
            present = g["program_present"] == "True"
            eff = [(i, e) for i, e in calls.get(t, []) if i > last_restart.get(t, -1)]
            a1 = [e for _, e in eff if e["attempt"] == 1]
            a2 = [e for _, e in eff if e["attempt"] == 2]
            src = None
            if present:
                if a2 and not a2[-1].get("empty_code"):
                    src = a2[-1]
                elif a1:
                    src = a1[-1]
            passed = g["final_hidden_pass"] == "True"
            cells[(r.model, r.prompt, int(r.rep), t)] = (bool(src is not None and src.get("finish_reason") == "length"), passed,
                                                         src["attempt"] if src is not None else 0)
            for _, e in calls.get(t, []):
                if e.get("finish_reason") == "length":
                    final = src is e
                    replies.append(dict(model=r.model, prompt=r.prompt, attempt=e["attempt"], empty=bool(e.get("empty_code")),
                                        final=final, parses=bool(final and parses.get((r.run, t))), passed=bool(final and passed)))
    return replies, cells, nocontent, limit_resp


def part_out(D: Data) -> None:
    S = Sheet("out")
    c = D.cells
    q = D.quality
    runs_src = ".agent_runs/r3-*/events.jsonl and grades.csv; reports/r3_fb5/quality_corrected.csv"
    replies, cells, nocontent, limit_resp = out_read_runs(D)

    # table of the replies that ended at the output limit, one row per model
    cols = ["replies", "first_call", "second_call", "no_text", "final_program", "parses", "passes"]
    by = defaultdict(Counter)
    for x in replies:
        b = by[x["model"]]
        b["replies"] += 1
        b["first_call" if x["attempt"] == 1 else "second_call"] += 1
        b["no_text"] += x["empty"]
        b["final_program"] += x["final"]
        b["parses"] += x["parses"]
        b["passes"] += x["passed"]
    rows = [[m] + [by[m][k] for k in cols] for m in D.slugs if by[m]["replies"]]
    rows.append(["all"] + [sum(by[m][k] for m in by) for k in cols])
    write_csv("audit_out_limit.csv", ["model"] + cols, rows)
    S.put("limit.models_with_reply", len(rows) - 1, "models with a reply that ended at the output limit", runs_src)
    S.put("limit.cells_final_from_limit", sum(1 for v in cells.values() if v[0]), "cells whose final program comes from such a reply", runs_src)

    # pass rate under the standard prompt without the cells whose final program comes from a reply at the limit
    rate, rate_wo, left = {}, {}, {}
    for m in D.panel:
        v = [x for (mm, p, _, _), x in cells.items() if mm == m and p == "std"]
        rate[m] = 100 * sum(x[1] for x in v) / len(v)
        keep = [x for x in v if not x[0]]
        rate_wo[m] = 100 * sum(x[1] for x in keep) / len(keep)
        left[m] = len(v) - len(keep)
    rk = {m: i + 1 for i, m in enumerate(sorted(D.panel, key=lambda m: -rate[m]))}
    rk_wo = {m: i + 1 for i, m in enumerate(sorted(D.panel, key=lambda m: -rate_wo[m]))}
    how = "standard prompt, cells whose final program comes from a reply at the output limit left out"
    for m in D.panel:
        S.put(f"limit.{m}.pass_without", rate_wo[m], "pass rate, " + how, runs_src)
        S.put(f"limit.{m}.cells_left_out", left[m], "cells left out, " + how, runs_src)
        S.put(f"limit.{m}.change", rate_wo[m] - rate[m], "change of the pass rate, " + how, runs_src)
        S.put(f"limit.{m}.rank", rk[m], "rank among the panel models, all cells", runs_src)
        S.put(f"limit.{m}.rank_without", rk_wo[m], "rank among the panel models, " + how, runs_src)
    order = sorted(D.panel, key=lambda m: -(rate_wo[m] - rate[m]))
    S.put("limit.third_largest_change", rate_wo[order[2]] - rate[order[2]], "third largest change of a pass rate (" + order[2] + ")", runs_src)
    S.put("limit.models_rank_changed", sum(1 for m in D.panel if rk[m] != rk_wo[m]), "panel models whose rank changes", runs_src)
    S.put("limit.passes_final_from_limit", sum(1 for v in cells.values() if v[0] and v[1]), "cells whose final program comes from such a reply and passes", runs_src)

    at_limit = {k: v for k, v in cells.items() if v[0]}
    second = {k: v for k, v in at_limit.items() if v[2] == 2}
    ini_pass = {k for k in second if D.get("ini", k[0], k[1])[k[2] - 1, D.tidx[k[3]]]}
    lost = [k for k in ini_pass if not second[k][1]]
    S.put("limit.final_from_second_reply", len(second), "cells whose final program is a second reply at the limit", runs_src)
    S.put("limit.final_from_first_reply", len(at_limit) - len(second), "cells whose final program is a first reply at the limit", runs_src)
    S.put("limit.final_parses", sum(1 for x in replies if x["parses"]), "of the final programs from a reply at the limit, programs that parse", runs_src)
    S.put("limit.final_fails", sum(1 for v in at_limit.values() if not v[1]), "of these final programs, programs that fail the hidden tests", runs_src)
    S.put("limit.second_initial_passed", len(ini_pass), "cells with a second reply at the limit as final program whose initial program passes the hidden tests", runs_src + "; reports/r3/r3_cells.csv")
    S.put("limit.second_initial_passed_final_passes", len(ini_pass) - len(lost), "of these, cells whose final program passes", runs_src + "; reports/r3/r3_cells.csv")
    S.put("limit.passes_lost", len(lost), "of these, cells whose final program fails", runs_src + "; reports/r3/r3_cells.csv")
    S.put("limit.passes_lost_ling30-tiny", sum(1 for k in lost if k[0] == "ling30-tiny"), "passes lost for ling30-tiny", runs_src + "; reports/r3/r3_cells.csv")

    # calls and restarts of the primary runs
    rr = pd.read_csv(R3 / "r3_runs.csv")
    S.put("calls.failed", int(rr.api_errors.sum()), "calls that failed at the provider", "reports/r3/r3_runs.csv")
    S.put("calls.all", int(rr.api_calls.sum() + rr.api_errors.sum()), "calls with a reply and failed calls", "reports/r3/r3_runs.csv")
    S.put("calls.failed_pct", 100 * float(rr.api_errors.sum()) / float(rr.api_calls.sum() + rr.api_errors.sum()), "share of failed calls", "reports/r3/r3_runs.csv")
    S.put("calls.restart_events", int(rr.driver_reissues.sum()), "restart events logged by the driver", "reports/r3/r3_runs.csv")
    c14 = pd.read_csv(FB3 / "protocol_c14_cells.csv")
    p14 = c14[c14.arm == "panel"]
    n_panel = int((c.arm == "panel").sum())
    src14 = "reports/r3_fb3/protocol_c14_cells.csv"
    S.put("discarded.cells", len(c14), "cells in which a first program was discarded", src14)
    S.put("discarded.models", int(c14.model.nunique()), "models with such a cell", src14)
    S.put("discarded.cells_panel", len(p14), "of these cells, cells of panel models", src14)
    S.put("discarded.panel_all_fail_pp", -100 * float(p14.final_hidden_pass.sum()) / n_panel, "change of the panel pass rate if all these cells fail", src14)
    S.put("discarded.panel_all_pass_pp", 100 * float((1 - p14.final_hidden_pass).sum()) / n_panel, "change of the panel pass rate if all these cells pass", src14)

    # table of the format of the replies, one row per model and prompt
    cq = q.groupby(["model", "prompt"])
    npath = cq.apply(lambda d: int((d.content == "path").sum()), include_groups=False)
    ntext = cq.apply(lambda d: int((d.content == "text").sum()), include_groups=False)
    nparse = cq.apply(lambda d: int((d.parses == 0).sum()), include_groups=False)
    noprog = c[c.program_present == 0].groupby(["model", "prompt"]).size()
    fcols = ["no_program", "path_only", "other_short", "not_parsed", "output_limit", "no_content"]
    rows = []
    tot = {p: Counter() for p in PROMPTS}
    for m in D.slugs:
        for p in PROMPTS:
            v = [int(noprog.get((m, p), 0)), int(npath.get((m, p), 0)), int(ntext.get((m, p), 0)), int(nparse.get((m, p), 0)),
                 limit_resp[(m, p)], nocontent[(m, p, 1)] + nocontent[(m, p, 2)]]
            rows.append([m, p] + v)
            for k, x in zip(fcols, v):
                tot[p][k] += x
    for p in PROMPTS:
        rows.append(["all", p] + [tot[p][k] for k in fcols])
    write_csv("audit_out_format.csv", ["model", "prompt"] + fcols, rows)
    S.put("format.no_content", sum(nocontent.values()), "responses with an empty body, both prompts", runs_src)
    for a in (1, 2):
        S.put(f"format.no_content_call{a}", sum(v for k, v in nocontent.items() if k[2] == a), f"responses with an empty body, call {a}", runs_src)
    for p in PROMPTS:
        S.put(f"format.no_content_{p}", sum(v for k, v in nocontent.items() if k[1] == p), f"responses with an empty body, {p} prompt", runs_src)
    S.put("format.no_content_call2_gemma3-12b", sum(v for k, v in nocontent.items() if k[2] == 2 and k[0] == "gemma3-12b"),
          "second responses with an empty body, gemma3-12b", runs_src)
    g2 = {p: nocontent[("gemma3-12b", p, 2)] for p in PROMPTS}
    for p in PROMPTS:
        S.put(f"format.no_content_call2_gemma3-12b_{p}", g2[p], f"second responses with an empty body, gemma3-12b, {p} prompt", runs_src)
    S.put("format.no_content_call2_gemma3-12b_max_share_pp", 100 * max(g2.values()) / (5 * D.T),
          "the larger of these two counts as a share of the cells of one configuration (five repetitions of all tasks), in percentage "
          "points: the largest change of a pass rate of gemma3-12b under one prompt if all these cells had passed", runs_src)
    S.put("format.no_content_models", len({k[0] for k, v in nocontent.items() if v}), "models with a response with an empty body", runs_src)
    S.put("format.no_content_gemma3-12b", sum(v for k, v in nocontent.items() if k[0] == "gemma3-12b"), "responses with an empty body, gemma3-12b", runs_src)
    S.put("format.path_or_short_haiku", int(npath["bridge-haiku45"].sum() + ntext["bridge-haiku45"].sum()),
          "final programs of Claude Haiku 4.5 that are a file path or one short line", "reports/r3_fb5/quality_corrected.csv")
    S.put("format.path_haiku", int(npath["bridge-haiku45"].sum()), "of these, file paths", "reports/r3_fb5/quality_corrected.csv")
    share = {m: 100 * float(npath[m].sum() + ntext[m].sum()) / (2 * 5 * D.T) for m in D.panel}
    low = sorted(share.values())
    S.put("format.panel_models_below_2pct", sum(1 for v in low if v < 2), "panel models with fewer than 2% of final programs that are a path or one short line",
          "reports/r3_fb5/quality_corrected.csv")
    S.put("format.panel_models_2pct_or_more", sum(1 for v in low if v >= 2), "panel models with 2% or more", "reports/r3_fb5/quality_corrected.csv")
    S.put("format.no_program_cells", int(noprog.sum()), "cells without a final program")
    S.put("format.no_program_models", int(noprog.groupby(level=0).sum().gt(0).sum()), "models with such a cell")

    # panel without model families (task bootstrap in the order of the tasks in the cell table)
    xb = pd.read_csv(R3 / "xb_models.csv").set_index("model")
    order = list(dict.fromkeys(c.task))
    perm = np.array([D.tidx[t] for t in order])
    rate_std = {s: D.rate(s) for s in D.panel}
    dmat = {s: 100 * (D.get("fin", s, "sec").mean(axis=0) - D.get("fin", s, "std").mean(axis=0))[perm] for s in D.panel}
    src = "reports/r3/r3_cells.csv; reports/r3/xb_models.csv"

    def subset(tag: str, keep: list[str], what: str) -> None:
        for g in ("large", "medium", "small"):
            S.put(f"families.{tag}.mean_{g}", float(np.mean([rate_std[s] for s in keep if D.tier[s] == g])), f"mean pass rate of the {g} tier, {what}")
            S.put(f"families.{tag}.n_{g}", sum(1 for s in keep if D.tier[s] == g), f"models of the {g} tier, {what}", "configs/r3_panel.json")
        S.put(f"families.{tag}.n", len(keep), f"models, {what}", "configs/r3_panel.json")
        pr = [rate_std[s] for s in keep]
        S.put(f"families.{tag}.tau_humaneval_plus", tau_b(pr, [float(xb.loc[s, "HumanEval+_%"]) for s in keep]), f"Kendall tau-b with HumanEval+, {what}", src)
        S.put(f"families.{tag}.tau_mbpp_plus", tau_b(pr, [float(xb.loc[s, "MBPP+_%"]) for s in keep]), f"Kendall tau-b with MBPP+, {what}", src)
        d = np.array([dmat[s] for s in keep])
        rng = np.random.default_rng(OUT_SEED_FAMILIES)
        bt = [d[:, rng.integers(0, D.T, D.T)].mean() for _ in range(OUT_DRAWS_FAMILIES)]
        S.put(f"families.{tag}.prompt_diff", float(d.mean()), f"pooled prompt difference, {what}")
        S.put(f"families.{tag}.prompt_ci90_low", float(np.percentile(bt, 5)), f"task bootstrap, {what}", seed=OUT_SEED_FAMILIES, draws=OUT_DRAWS_FAMILIES, level=90)
        S.put(f"families.{tag}.prompt_ci90_high", float(np.percentile(bt, 95)), f"task bootstrap, {what}", seed=OUT_SEED_FAMILIES, draws=OUT_DRAWS_FAMILIES, level=90)
        order_all = [g for g in sorted(("large", "medium", "small"), key=lambda g: -np.mean([rate_std[s] for s in D.panel if D.tier[s] == g]))]
        order_sub = [g for g in sorted(("large", "medium", "small"), key=lambda g: -np.mean([rate_std[s] for s in keep if D.tier[s] == g]))]
        S.put(f"families.{tag}.tier_order_same", int(order_all == order_sub), f"1 if the order of the tier means is that of the whole panel, {what}")

    # the pilot models are the keys of the stored pilot results, and their families follow from their identifiers
    pilot_models = sorted(json.loads(PILOT_RESULTS.read_text(encoding="utf-8")))
    pilot = tuple(sorted({out_family(m.split("/", 1)[1]) for m in pilot_models}))
    psrc = "reports/v2/pilot.json"
    S.put("families.pilot.n_models", len(pilot_models), "pilot models, the keys of the stored pilot results: " + "; ".join(pilot_models), psrc)
    S.put("families.pilot.n_left_out", sum(1 for s in D.panel if out_family(s) in pilot), "panel models of the families of the pilot models",
          "configs/r3_panel.json; " + psrc)
    S.put("families.pilot.n_families", len(pilot), "families of the pilot models: " + "; ".join(pilot), psrc)
    subset("pilot", [s for s in D.panel if out_family(s) not in pilot], "without the Qwen, DeepSeek and Mistral families")
    S.put("families.qwen.n_left_out", sum(1 for s in D.panel if out_family(s) == "qwen"), "Qwen models in the panel", "configs/r3_panel.json")
    subset("qwen", [s for s in D.panel if out_family(s) != "qwen"], "without the four Qwen models")

    # values restated outside the Results
    comp = pd.read_csv(FB3 / "stats_c21_components.csv")
    r = comp[(comp.outcome == "final") & (comp.prompt == "std") & (comp.task_set == "all")].iloc[0]
    S.put("restated.se_tasks", 100 * float(np.sqrt((r.sigma2_task + r.sigma2_model_by_task) / r.tasks)),
          "standard error of a pass rate from the choice of tasks, from the variance components", "reports/r3_fb3/stats_c21_components.csv")
    mixed = []
    mixed_ini = []
    for s in D.slugs:
        for p in PROMPTS:
            x = D.get("fin", s, p).sum(axis=0)
            y = D.get("ini", s, p).sum(axis=0)
            mixed.append(100 * float(((x > 0) & (x < 5)).mean()))
            mixed_ini.append(100 * float(((y > 0) & (y < 5)).mean()))
    S.put("restated.mixed_median_final", float(np.median(mixed)), "median share of tasks with a mixed outcome, final program, 52 configurations")
    S.put("restated.mixed_median_initial", float(np.median(mixed_ini)), "the same for the initial program")
    S.put("restated.one_task_in", 100 / float(np.median(mixed)), "100 divided by the median share of mixed tasks")
    S.put("restated.pass_min_26", min(D.rate(s) for s in D.slugs), "lowest pass rate of the 26 models, standard prompt")
    S.put("restated.pass_max_26", max(D.rate(s) for s in D.slugs), "highest pass rate of the 26 models, standard prompt")
    S.put("restated.seed_models", sum(1 for s in D.panel if D.meta[s].get("seed") is not None), "panel models that were sent a seed", "configs/r3_panel.json")
    be = pd.read_csv(R3 / "r3_bridge_equivalence.csv")
    S.put("restated.bridge_rows_within_one_point", int((be.diff_pp.abs() <= 1).sum()), "rows whose rerun mean is within one point of the conference run",
          "reports/r3/r3_bridge_equivalence.csv")
    S.put("restated.bridge_largest_difference", float(be.diff_pp.abs().max()), "largest absolute difference of a row", "reports/r3/r3_bridge_equivalence.csv")
    small = [s for s in D.panel if D.tier[s] == "small"]
    pub = [float(xb.loc[s, k]) for s in small for k in ("HumanEval+_%", "MBPP+_%")]
    S.put("restated.small_public_min", min(pub), "lowest pass rate of a small model on HumanEval+ or MBPP+", "reports/r3/xb_models.csv")
    S.put("restated.small_public_max", max(pub), "highest pass rate of a small model on HumanEval+ or MBPP+", "reports/r3/xb_models.csv")
    S.put("restated.mbpp_plus_range", float(xb["MBPP+_%"].max() - xb["MBPP+_%"].min()), "range of the 19 pass rates on MBPP+", "reports/r3/xb_models.csv")
    S.put("restated.runs", len(pd.read_csv(R3 / "r3_runs.csv")), "primary runs", "reports/r3/r3_runs.csv")
    S.write()


# ---------------------------------------------------------------- main

PARTS = {"core": (part_core, "denominators, one row per configuration, and the intervals of the prompt difference with the seeds of the planned analysis"), "rq11": (part_rq11, "correctness: ranges in the text, size tiers, parameter counts, second call, public and hidden grade, categories"), "q2": (part_q2, "code measures and the two prompts: tool counts, treatments of the path-only replies, checks of the pooled difference"), "r3": (part_r3, "stability: repetitions, sources of variation, rerun of the conference models"), "r4": (part_r4, "the benchmark as an instrument: ceiling and floor, discrimination, excerpt, other benchmarks"), "prot": (part_prot, "matched estimate for the cells with a discarded first program, pooled over the panel"), "xbs": (part_xbs, "pass rates of the small tier on the two public benchmarks, unrounded"), "out": (part_out, "values restated outside the Results, replies at the output limit, and the two tables of the supplement on the form of the replies")}

SPEC = """# Specification of the audit sources

This file is written by `scripts/ext/fb5_audit_sources.py`.

The numerical audit (`scripts/ext/fb5_audit.py`) compares the values that the claims file lists for the
article and for its online supplement with a value in a CSV file. The claims are listed in
`audit_claims.csv` with their locator, source and rounding rule.

Some claims had no machine-readable source, or a source with fewer decimals than the text prints.
`fb5_audit_sources.py` computes these values from the task-level table `reports/r3/r3_cells.csv`, the
program-level table `reports/r3_fb5/quality_corrected.csv`, the other stored tables and, for a few
values, the run folders. It writes them to `audit_sources_<part>.csv` and to further `audit_*.csv`
tables. Each row gives the value unrounded, how it was computed, its inputs, and the seed, the number of
draws and the level where it is a resampled value. Three more scripts write sources in the same form:
`scripts/ext/audit_sources_hplus.py` for the grading in a container and the strengthened hidden suite
(`audit_sources_hplus.csv`, `audit_hplus_rates.csv`), `scripts/ext/audit_sources_text.py` for values
that stood in a report only or that follow from several files (`audit_sources_text.csv`), and
`scripts/ext/audit_sources_r5.py` for the neighbors in the ranking, the strengthened suite per model, the
levels of the outcome, the limits from restarts, one example task and counts behind the check by the
second rater (`audit_sources_r5.csv`). The other values of that check have their sources in the stored
result tables of the check (`reports/r3_hplus/second_rater/`), which no step of the analysis chain writes.

These computations were specified after the results of the study were known.
They add no analysis and replace no result. Where a printed value came from a
planned analysis or from an earlier check, the same estimator, seed and number of draws are used, so that
the audit tests whether the printed value can be reproduced. A value that this script computes with
another seed than the printed one is not used as a source.

Intervals of rank correlations. The interval of a single Kendall tau-b (CodeAssay with HumanEval+, with
MBPP+, the two public benchmarks with each other, and the two parts of CodeAssay) has one source,
`reports/r3/xb_agreement.csv`, which resamples the tasks of each benchmark by itself. The joint rule, in
which the tasks of all sets are drawn in the same resample, is used only for the intervals of the
differences between two correlations (`instrument_c19_differences.csv`). The single intervals that the
joint rule also yields (`instrument_m3_tau_old_new.csv`) are a by-product and are not a source of a
printed value.

The counts of the excerpt check (programs that fail only tests cut or not shown by the excerpt) come from
`scripts/ext/fb5_excerpt_rerun.py`, which runs the public tests again on the stored initial programs.

The sample of failing public tests. The shares of the classes, their intervals, the chance of selection, the
coverage of the interval of the third class, the bounds for the classification and the split of the
difference between the two grades have their source in `reports/r3_fb6/pubfail_*.csv`, written by
`scripts/ext/fb6_pubfail_design.py`. `pubfail_numbers.csv` lists the same values by key and is the second
source of these claims. The files of `reports/r3_fb5/` on this sample hold the earlier estimate with one
common weight and the intervals from draws of the sampled tasks. They are the source only where the text
names these earlier values.

Three descriptions that were added later, after all results were known. The states of the initial
and the final programs and the changes between them have their source in `reports/r3_fb7/transitions_*.csv`
(`scripts/ext/fb7_transitions.py`). The pairs of models that the combined set separates in full and at 185
tasks have their source in `reports/r3_fb7/matched_count_*.csv` (`scripts/ext/fb7_matched_count.py`). The
rule of the primary runs on the stored first replies of the later runs has its source in
`reports/r3_fb7/extraction_rule_*.csv` (`scripts/ext/fb7_extraction_rule.py`). The number of first programs
that restarts discarded, where the threats repeat it, has `reports/r3_fb7/artifact_inventory_discarded.csv`
as a source (`scripts/ext/fb7_artifact_inventory.py`). Each of these scripts also writes a file
`<name>_numbers.csv` that lists its values by key. This file, or an earlier output that holds the same
value, is the second source of these claims. This script computes none of these values.

Families of tests. `audit_families.csv` lists each family with its file and its two columns. Two tables are
written by this script for families whose single p values no other output holds: `audit_r3_budget_pairs.csv`
(the 171 pairs of panel models for each subset of one or of three of the five repetitions, exact McNemar test
on the majority outcome and exact sign-flip test on the pass counts) and `audit_r4_pairs_public.csv` (the
171 pairs on HumanEval+ and on MBPP+, exact McNemar test). The script stops if a count of separated pairs
differs from the stored count that the manuscript prints (`reports/r3_fb3/stats_c19_budget.csv`,
`reports/r3_fb5/instrument_values.csv`).

Rounding rule of the audit: values are computed unrounded and rounded once, half away from zero, to the
printed precision. Differences are taken before rounding.

@SCOPE@

The audit compares a printed value with a value in an output file. It does not run an analysis script.
That the output files follow from the task-level tables is shown by a rerun of the analysis chain
(`scripts/ext/fb6_run_chain.py`, `reports/r3_fb6/CHAIN.md`).

Parts:

- `core`: denominators, one row per configuration, and the intervals of the prompt difference with the seeds of the planned analysis.
- `rq11`: correctness: ranges in the text, size tiers, parameter counts, second call, public and hidden grade, categories.
- `q2`: code measures and the two prompts: tool counts, treatments of the path-only replies, checks of the pooled difference.
- `r3`: stability: repetitions, sources of variation, rerun of the conference models.
- `r4`: the benchmark as an instrument: ceiling and floor, discrimination, excerpt, other benchmarks.
- `prot`: matched estimate for the cells with a discarded first program, pooled over the panel.
- `xbs`: pass rates of the small tier on the two public benchmarks, unrounded.
- `out`: values restated outside the Results, replies at the output limit, and the two tables of the supplement on the form of the replies.
"""


def scope_text() -> str:
    """The paragraphs on the scope of the audit, with the counts of the claims file as it stands."""
    path = OUT / "audit_claims.csv"
    if not path.is_file():
        raise SystemExit("fb5_audit_sources.py: reports/r3_fb5/audit_claims.csv is missing. Nothing was written.")
    with open(path, encoding="utf-8", newline="") as f:
        claims = list(csv.DictReader(f))
    compared = [c for c in claims if c["rule"] != "none"]
    sources = {x for c in compared for x in (c["source_file"], c["check_file"]) if x}
    tables = sorted({c["scope"] for c in claims if c["scope"].startswith("tab:")})
    cells = sorted({c["scope"] for c in compared if c["locator_type"] == "table"})
    caption = sorted({c["scope"] for c in compared if c["scope"].startswith("tab:")} - set(cells))
    none = [t for t in tables if t not in cells and t not in caption]

    def names(labels: list[str]) -> str:
        return ", ".join(f"`{x}`" for x in labels) if labels else "none"
    return f"""Scope of the audit. The claims file lists values of the article and of its online supplement: of the
abstract, of the sections of the article and of the parts of the supplement, with their tables and figure
captions. It holds {len(claims):,} rows. {len(compared):,} of them are compared with a value in an output file, and
{len(claims) - len(compared):,} are listed as numbers that are no results, such as definitions, design choices and parts of
names. The compared values have their sources in {len(sources)} files.

Tables with cells that are compared with a source ({len(cells)}): {names(cells)}.
Tables of which values of the caption only are compared: {names(caption)}.
Tables whose listed numbers are all numbers that are no results: {names(none)}.
A table that the claims file does not name holds no listed value.

The sources of three tables are counted by scripts of their own. The size of the tasks (`tab:tasksize`)
has the source `reports/r3_fb6/table3_task_size.csv`, written by `scripts/ext/fb6_table3.py`. The rules
for the final program of a cell (`tab:rules`) and the record of the runs (`tab:runrecord`) have sources
that `scripts/ext/fb6_audit_tables.py` counts from the run records
(`reports/r3_fb6/audit_sources_tables.csv`). They hold the numbers of cells, programs and calls and the
counts of the cases without a program.

Whether the list holds every number of the text is counted by the audit itself. With the option
`--coverage-all` it lists every numeric token of the abstract, of every section of the article and of
every part of the supplement, and says for each whether the claims file holds it (`audit_tokens.csv`,
`AUDIT.md`). `reports/r3_fb6/audit_scope.csv` gives a count by section and part.
`reports/r3_fb6/TABLES_AND_FIGURES.md` names the source files of each table and figure. Plotted values of
the figures are compared by `scripts/ext/fb6_figure_check.py`, not by the audit."""


def need_inputs(parts: list[str]) -> None:
    """Stop before anything is written unless the run data that the chosen parts read are present."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from fb6_inputs import CHANGED_TASK_FILES, files, lenient_runs, need, primary_runs, xb_runs
    records, programs, tracked = [], [], [R3 / "r3_cells.csv", OUT / "quality_corrected.csv"]
    if "q2" in parts:
        two = primary_runs(slugs=Q2_TWO)
        programs += [r / "cache" for r in two] + [r / "cache" / "attempt1" for r in two]
        records += files(lenient_runs(), "grades.csv")
    if "r3" in parts:
        records += files(primary_runs(slugs=["bridge-sonnet5"]), "events.jsonl")
        tracked.append(FB3 / "stats_c19_budget.csv")
    if "r4" in parts:
        records += files(primary_runs("panel", prompts=("std",)), "grades.csv") + files(xb_runs(), "samples_eval_results.json")
        tracked += [CHANGED_TASK_FILES, OUT / "instrument_values.csv"]
    if "xbs" in parts:
        records += files(xb_runs(), "samples_eval_results.json")
    if "out" in parts:
        records += files(primary_runs(), "events.jsonl", "grades.csv")
        tracked.append(PILOT_RESULTS)
    if "rq11" in parts:
        tracked.append(MODEL_SIZES)
    if "q2" in parts:
        tracked.append(R3 / "r3_sens_extract.csv")
    need("fb5_audit_sources.py", records=list(dict.fromkeys(records)), programs=programs, tracked=tracked)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", nargs="*", choices=sorted(PARTS), help="parts to run (default: all)")
    args = ap.parse_args()
    need_inputs([n for n in PARTS if not args.only or n in args.only])
    scope = scope_text()
    t0 = time.time()
    D = Data()
    for name, (fn, _) in PARTS.items():
        if args.only and name not in args.only:
            continue
        t = time.time()
        fn(D)
        print(f"{name}: {time.time() - t:.1f} s")
    (OUT / "SPEC_audit.md").write_text(SPEC.replace("@SCOPE@", scope), encoding="utf-8")
    print(f"total {time.time() - t0:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
