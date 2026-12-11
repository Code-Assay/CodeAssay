#!/usr/bin/env python3
"""Sources for the numerical audit: neighbors in the ranking, the strengthened suite per model, levels of the
outcome, limits from restarts, the gain of the second call, the I/O tasks, constant outcomes, one example task,
and counts behind the check of a sample of added tests and rules by the second rater.

Every value is computed from stored data and written unrounded to one CSV file. The script adds no analysis
of its own. Where a value repeats a stored one, the script compares the two and stops if they differ. All
values hold for the 19 panel models under the standard prompt unless a row says otherwise. A cell is one
model, one repetition and one task, so the panel has 19 x 5 x 386 = 36,670 cells under one prompt. It was
written after the results of the study were known.

Part 1, keys `adjacent.*` and `pairs.*`. The ranking is the order of the panel models by the number of
passed cells (final program, hidden tests, five repetitions), as in the ranking table of the article
(reports/r3_fb5/correctness_c1_first_place_ties.csv, column rank). For each pair of adjacent ranks:
  diff_pp       pass rate of the higher model minus that of the lower one, in points
  ci95_low/high 2.5th and 97.5th percentile of that difference over 20,000 draws of the 386 tasks with
                replacement. The draws are those of the interval of the two leading models in
                fb5_correctness.py: one generator with the seed FB5_SEED + OFF_TOP_PAIR_CI, ten blocks of 2,000
                draws, and the same draws for every pair. The script stops unless the first pair gives the
                stored interval (reports/r3_fb5/correctness_c1_top_pair.csv).
  sep_signflip, sep_mcnemar   1 if the pair is separated after Holm correction over the 171 pairs under the
                exact sign-flip test or under the exact McNemar test (reports/r3_fb3/stats_c19_pairs.csv,
                standard prompt, all tasks), with the Holm-adjusted p values beside them.
  Over all 171 pairs and for each test: the smallest absolute difference of a separated pair and the largest
  absolute difference of a pair that is not separated.

Part 2, keys `hplus.*`. Grades in the container (reports/r3_hplus/container_tests_hidden.csv and
container_hplus.csv, joined to the cells by the checksum of the final program). Per model: pass rate on the
hidden tests, pass rate under H+ (hidden tests and added tests), the drop (hidden minus H+), the rank under
each grade (order of the pass rates, as in hp_stats.py), and a 95% interval of the drop. One more key gives
the largest difference of a model between the pass rate in the container and the stored one. The interval uses
the draws of the interval of the panel mean in hp_stats.py: one generator with the seed of that script, 10,000
draws of the 386 tasks, the draws of the standard prompt, the same draws for every model, percentiles 2.5 and
97.5. The script stops unless the panel mean gives the stored interval (reports/r3_fb5/audit_sources_hplus.csv).

Part 3, keys `levels.*`. Counts of cells and their share of the 36,670 cells:
  program          the cell holds a stored final program (grades, program_present)
  parses_and_code  the final program parses as Python and holds code (reports/r3_fb5/quality_corrected.csv,
                   parses = 1 and holds_code = 1, the denominator of the tool analysis; the script stops unless
                   the count equals the column parse_and_code of reports/r3_fb5/tool_table_by_config.csv)
  initial_hidden   the initial program passes the hidden tests (stored first grading)
  final_hidden     the final program passes the hidden tests (stored first grading, the pass rate of the study)
  final_hidden_and_public   the final program passes the hidden and the public tests (stored gradings)
  container_hidden the final program passes the hidden tests in the container
  hplus            the final program passes H+ in the container

Part 4, keys `restart.*`. A restart after a failed second call discarded the first program of a cell
(reports/r3_fb3/protocol_c14_cells.csv). Lower limit of a model: every such cell counts as failed. Upper
limit: every such cell counts as passed. All other cells keep their grade. Best rank of a model: its rank
when it stands at its upper limit and every other model at its lower limit. Worst rank: the reverse. A rank
is 1 plus the number of models with a strictly higher pass rate. The printed rank interval is the column
rank_interval_integer_counts_2000 of reports/r3_fb5/correctness_c1_first_place_ties.csv.

Part 5, keys `gain.*`. Final minus initial pass rate on the hidden tests, in points, per model.

Part 6, keys `io.*`. Tasks whose reference solution calls a file, database, logging or network function
(reports/r3_fb3/protocol_c13_tasks.csv, column ref_rule_N) against the other tasks, by task set: number of
tasks and pass rate of the panel, final program. The script stops unless the rates print as in
reports/r3_fb3/protocol_c13_rates.csv.

Part 7, keys `constant.*`. A task has a constant outcome if all 19 models have the same number of passes
on it. Counts and shares by task set, the difference v1 minus v2 in points and its 95% interval (Newcombe
hybrid score interval from the two Wilson intervals, no resampling). The script stops unless the values
equal reports/r3_fb5/instrument_values.csv (keys c16_const_*).

Part 8, keys `example.task069.*`. For one task of the rule audit: whether a hidden and a public test check
rule 3 and rule 4 (reports/r3_hplus/rules.csv, 1 = yes), the distinct stored final programs of the task (all
26 models, both prompts), those that pass the hidden tests in the container and the public tests in every
cell that holds them, and of these the programs that fail each added test (container_hplus.csv).

Part 9, keys `rater.*`. Counts behind the check by the second rater. The results of that check are stored
records (reports/r3_hplus/second_rater/, written by hp_second_rater_analysis.py from the returned sheet, which
is not part of the repository). This part reads the stored sample and three result tables and counts from the
stored results of the container runs. A reversal case is a distinct stored final program that passes the hidden
suite in the container and fails the added tests of its task, as in hp_second_rater_sample.py. Keys: the
number of reversal cases, the failures of an added test by a reversal case, the share of these failures that
falls on the tests of the first group of the sample, the added tests with and without such a failure, the
reversal cases whose failed tests are all flagged sampled tests, and the share of flagged tests weighted by
the sizes of the three groups of tests. The script stops unless the sizes of the groups, the number of added
tests and the stored count and share of the reversal cases agree with these counts.

Reads   the stored grades and event records of the 260 primary runs (scripts/ext/fb3_protocol_load.py) and the
        tracked files named above.
Writes  reports/r3_fb5/audit_sources_r5.csv (key, value, how, inputs, seed, draws, level). No timestamp is
        written, so a second run on the same data gives the same bytes.

The script stops with a message before it writes anything when the run records or a stored table are missing.

Run from the repository root (about one minute):

    .venv/bin/python scripts/ext/audit_sources_r5.py
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext import fb3_protocol_load as L  # noqa: E402
from ext import fb5_correctness as FC  # noqa: E402
from ext import hp_stats as H  # noqa: E402
from ext.fb6_inputs import files, need, primary_runs  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REP = ROOT / "reports"
OUT = REP / "r3_fb5"
EXAMPLE = "task069"
GRADES = "stored grades of the primary runs"
# outputs of earlier steps of the chain and stored tables that this script reads
TRACKED = ["r3_fb3/stats_c19_pairs.csv", "r3_fb3/protocol_c13_tasks.csv", "r3_fb3/protocol_c13_rates.csv", "r3_fb3/protocol_c14_cells.csv",
           "r3_fb3/protocol_c14_models.csv", "r3_fb3/reqmap_rules.csv", "r3_fb5/correctness_c1_first_place_ties.csv",
           "r3_fb5/correctness_c1_top_pair.csv", "r3_fb5/quality_corrected.csv", "r3_fb5/tool_table_by_config.csv", "r3_fb5/instrument_values.csv",
           "r3_fb5/audit_sources_hplus.csv", "r3_hplus/hplus_rates.csv", "r3_hplus/rules.csv", "r3_hplus/container_tests_hidden.csv",
           "r3_hplus/container_hplus.csv", "r3_hplus/test_lists.csv", "r3_hplus/second_rater/sample.csv",
           "r3_hplus/second_rater/result_groups.csv", "r3_hplus/second_rater/result_reversals.csv",
           "r3_hplus/second_rater/result_flagged.csv"]

ROWS: list[list] = []


def put(key: str, value, how: str, inputs: str, seed="", draws="", level="") -> None:
    ROWS.append([key, repr(float(value)) if isinstance(value, (float, np.floating)) else str(int(value)), how, inputs,
                 seed, draws, level])


def read(rel: str) -> list[dict]:
    with open(REP / rel, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def stop(text: str) -> None:
    raise SystemExit("audit_sources_r5.py: " + text)


def ranks_of(rate: dict, ms: list[str]) -> dict:
    """Rank 1 for the highest value, in the order of hp_stats.py (ties in the order of the panel)."""
    return {s: i + 1 for i, s in enumerate(H.order(rate, ms))}


# ---------------------------------------------------------------- part 1

def adjacent(panel: list[str], K: dict, T: int) -> dict:
    total = {s: int(K[s].sum()) for s in panel}
    if len(set(total.values())) != len(panel):
        stop("two panel models have the same number of passed cells; the ranking has a tie")
    order = sorted(panel, key=lambda s: -total[s])
    rank = {s: i + 1 for i, s in enumerate(order)}
    ties = {r["model"]: r for r in read("r3_fb5/correctness_c1_first_place_ties.csv")}
    if any(int(ties[s]["rank"]) != rank[s] for s in panel):
        stop("the ranking differs from correctness_c1_first_place_ties.csv")
    seed = FC.FB5_SEED + FC.OFF_TOP_PAIR_CI
    rng = np.random.default_rng(seed)
    D = np.array([K[order[i]] - K[order[i + 1]] for i in range(len(order) - 1)])      # pair x task, passes of five
    boot = np.empty((len(D), FC.NB_NEW))
    for s0 in range(0, FC.NB_NEW, 2000):
        ix = rng.integers(0, T, size=(2000, T))
        boot[:, s0:s0 + 2000] = 100 * D[:, ix].mean(axis=2) / 5
    lo, hi = np.percentile(boot, 2.5, axis=1), np.percentile(boot, 97.5, axis=1)
    top = {r["quantity"]: r["value"] for r in read("r3_fb5/correctness_c1_top_pair.csv")}
    if (f"{lo[0]:.4f}", f"{hi[0]:.4f}") != (top["95% interval, 20,000 draws, low"], top["95% interval, 20,000 draws, high"]):
        stop("the interval of the two leading models does not reproduce correctness_c1_top_pair.csv")
    pairs = {frozenset((r["model_a"], r["model_b"])): r for r in read("r3_fb3/stats_c19_pairs.csv")
             if r["prompt"] == "std" and r["task_set"] == "all"}
    if len(pairs) != len(panel) * (len(panel) - 1) // 2:
        stop("stats_c19_pairs.csv does not hold 171 pairs for the standard prompt and all tasks")
    for r in pairs.values():
        if (float(r["p_signflip_holm"]) < 0.05) != (r["sep_signflip"] == "1") or (float(r["p_mcnemar_holm"]) < 0.05) != (r["sep_mcnemar"] == "1"):
            stop("a separation flag of stats_c19_pairs.csv does not follow from its Holm p value")
    src = GRADES + "; reports/r3_fb3/stats_c19_pairs.csv"
    n_sep = Counter()
    for i in range(len(order) - 1):
        a, b = order[i], order[i + 1]
        r = pairs[frozenset((a, b))]
        k = f"adjacent.r{i + 1:02d}"
        who = f"rank {i + 1} ({a}) and rank {i + 2} ({b})"
        put(k + ".diff_pp", 100 * float(D[i].mean()) / 5, f"pass rate of the higher model minus that of the lower one, {who}, in points", GRADES)
        put(k + ".ci95_low", lo[i], f"lower limit of its 95% interval over tasks, {who}", GRADES, seed, FC.NB_NEW, 95)
        put(k + ".ci95_high", hi[i], f"upper limit of its 95% interval over tasks, {who}", GRADES, seed, FC.NB_NEW, 95)
        put(k + ".p_signflip_holm", float(r["p_signflip_holm"]), f"Holm-adjusted p of the exact sign-flip test over the 171 pairs, {who}", "reports/r3_fb3/stats_c19_pairs.csv")
        put(k + ".sep_signflip", int(r["sep_signflip"]), f"1 if this p value is below 0.05, {who}", "reports/r3_fb3/stats_c19_pairs.csv")
        put(k + ".p_mcnemar_holm", float(r["p_mcnemar_holm"]), f"Holm-adjusted p of the exact McNemar test over the 171 pairs, {who}", "reports/r3_fb3/stats_c19_pairs.csv")
        put(k + ".sep_mcnemar", int(r["sep_mcnemar"]), f"1 if this p value is below 0.05, {who}", "reports/r3_fb3/stats_c19_pairs.csv")
        n_sep["signflip"] += r["sep_signflip"] == "1"
        n_sep["mcnemar"] += r["sep_mcnemar"] == "1"
        n_sep["both"] += r["sep_signflip"] == "1" and r["sep_mcnemar"] == "1"
        n_sep["ci"] += lo[i] > 0 or hi[i] < 0
    put("adjacent.pairs", len(order) - 1, "pairs of adjacent ranks", GRADES)
    put("adjacent.separated_signflip", n_sep["signflip"], "adjacent pairs separated after Holm correction over the 171 pairs, exact sign-flip test", src)
    put("adjacent.separated_mcnemar", n_sep["mcnemar"], "adjacent pairs separated after Holm correction over the 171 pairs, exact McNemar test", src)
    put("adjacent.separated_both", n_sep["both"], "adjacent pairs separated under both tests", src)
    put("adjacent.ci_excludes_zero", n_sep["ci"], "adjacent pairs whose unadjusted 95% interval excludes zero", GRADES, seed, FC.NB_NEW, 95)
    diff = {p: abs(100 * float((K[min(p, key=panel.index)] - K[max(p, key=panel.index)]).mean()) / 5) for p in pairs}
    for test in ("signflip", "mcnemar"):
        sep = [p for p, r in pairs.items() if r["sep_" + test] == "1"]
        non = [p for p, r in pairs.items() if r["sep_" + test] != "1"]
        s_, n_ = min(sep, key=diff.get), max(non, key=diff.get)
        name = "exact sign-flip test" if test == "signflip" else "exact McNemar test"
        put(f"pairs.{test}.separated", len(sep), f"pairs of the 171 separated after Holm correction, {name}", src)
        put(f"pairs.{test}.smallest_diff_separated", diff[s_], f"smallest absolute difference of a separated pair, {name}, in points: "
            + " and ".join(sorted(s_, key=panel.index)), src)
        put(f"pairs.{test}.largest_diff_not_separated", diff[n_], f"largest absolute difference of a pair that is not separated, {name}, in points: "
            + " and ".join(sorted(n_, key=panel.index)), src)
    return rank


# ---------------------------------------------------------------- part 2

def hplus_per_model(C: dict, panel: list[str]) -> tuple[dict, dict]:
    tasks = C["tasks"]
    T = len(tasks)
    ch = H.cell_array(C, H.read_results("container_tests_hidden.csv"))
    res = H.read_results("container_hplus.csv")
    with_tests = {d.name for d in H.SUITE.iterdir() if (d / "test_hplus.py").exists()}
    hp = {}
    for s in panel:
        g = C["G"][(s, "std")]
        a = np.zeros((5, T), dtype=bool)
        for k in range(5):
            for i, t in enumerate(tasks):
                if g["program_present"][k, i]:
                    a[k, i] = True if t not in with_tests else res[(t, g["sha256_final"][k, i])]["passed"] == "True"
        hp[s] = ch[(s, "std")] & a
    hid = {s: ch[(s, "std")] for s in panel}
    r_hid, r_hp = {s: H.rate(hid[s]) for s in panel}, {s: H.rate(hp[s]) for s in panel}
    stored = {r["model"]: r for r in read("r3_hplus/hplus_rates.csv") if r["prompt"] == "std"}
    if any((f"{r_hid[s]:.2f}", f"{r_hp[s]:.2f}") != (stored[s]["hidden_all"], stored[s]["hplus_all"]) for s in panel):
        stop("a pass rate does not print as in hplus_rates.csv")
    rng = np.random.default_rng(H.SEED)
    idx = rng.integers(0, T, size=(H.NBOOT, T))                      # the draws of the standard prompt in hp_stats.py
    per = {s: 100 * (hid[s].mean(axis=0) - hp[s].mean(axis=0)) for s in panel}           # drop per task, in points
    panel_task = np.mean([per[s] for s in panel], axis=0)
    bm = panel_task[idx].mean(axis=1)
    plo, phi = float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))
    ref = {r["key"]: float(r["value"]) for r in read("r3_fb5/audit_sources_hplus.csv")}
    if abs(plo - ref["hp.std.panel.drop_ci95_low"]) > 1e-9 or abs(phi - ref["hp.std.panel.drop_ci95_high"]) > 1e-9:
        stop("the interval of the panel mean does not reproduce audit_sources_hplus.csv")
    src = "reports/r3_hplus/container_tests_hidden.csv; container_hplus.csv; " + GRADES
    put("hplus.panel.drop_pp", float(panel_task.mean()), "mean over the panel of the pass rate on the hidden tests minus that under H+, in points", src)
    put("hplus.panel.drop_ci95_low", plo, "lower limit of its 95% interval over tasks", src, H.SEED, H.NBOOT, 95)
    put("hplus.panel.drop_ci95_high", phi, "upper limit of its 95% interval over tasks", src, H.SEED, H.NBOOT, 95)
    k_hid, k_hp = ranks_of(r_hid, panel), ranks_of(r_hp, panel)
    for s in panel:
        b = per[s][idx].mean(axis=1)
        put(f"hplus.{s}.hidden_pct", r_hid[s], f"pass rate of {s} on the hidden tests in the container", src)
        put(f"hplus.{s}.hplus_pct", r_hp[s], f"pass rate of {s} under H+", src)
        put(f"hplus.{s}.drop_pp", r_hid[s] - r_hp[s], f"hidden minus H+ for {s}, in points", src)
        put(f"hplus.{s}.drop_ci95_low", float(np.percentile(b, 2.5)), f"lower limit of the 95% interval of the drop of {s} over tasks", src, H.SEED, H.NBOOT, 95)
        put(f"hplus.{s}.drop_ci95_high", float(np.percentile(b, 97.5)), f"upper limit of the 95% interval of the drop of {s} over tasks", src, H.SEED, H.NBOOT, 95)
        put(f"hplus.{s}.rank_hidden", k_hid[s], f"rank of {s} by the pass rate on the hidden tests in the container", src)
        put(f"hplus.{s}.rank_hplus", k_hp[s], f"rank of {s} by the pass rate under H+", src)
    drop = {s: r_hid[s] - r_hp[s] for s in panel}
    low = {s: float(np.percentile(per[s][idx].mean(axis=1), 2.5)) for s in panel}
    put("hplus.drop_min", min(drop.values()), "smallest drop of a panel model, in points (" + min(panel, key=drop.get) + ")", src)
    put("hplus.drop_max", max(drop.values()), "largest drop of a panel model, in points (" + max(panel, key=drop.get) + ")", src)
    put("hplus.drop_ci95_low_min", min(low.values()), "lowest lower limit of the 95% interval of the drop of a panel model, in points ("
        + min(panel, key=low.get) + ")", src, H.SEED, H.NBOOT, 95)
    put("hplus.models_drop_ci_above_zero", sum(v > 0 for v in low.values()), "panel models whose 95% interval of the drop lies above zero", src, H.SEED, H.NBOOT, 95)
    moved = [s for s in panel if k_hid[s] != k_hp[s]]
    put("hplus.ranks_changed", len(moved), "panel models whose rank under H+ differs from their rank on the hidden tests in the container: " + "; ".join(moved), src)
    put("hplus.rank_shift_max", max(abs(k_hid[s] - k_hp[s]) for s in panel), "largest change of a rank, in places", src)
    first = {s: H.rate(C["G"][(s, "std")]["final_hidden_pass"]) for s in panel}           # the pass rate of the study
    far = max(panel, key=lambda s: abs(r_hid[s] - first[s]))
    put("hplus.hidden_container_minus_stored_absmax", abs(r_hid[far] - first[far]),
        "largest absolute difference of a panel model between the pass rate on the hidden tests in the container and "
        f"the pass rate of the stored first grading, in points ({far})", src)
    if (len(moved), max(abs(k_hid[s] - k_hp[s]) for s in panel)) != (int(ref["hp.std.rank_changed.panel"]), int(ref["hp.std.rank_shift_max.panel"])):
        stop("the rank changes differ from audit_sources_hplus.csv")
    return hid, hp


# ---------------------------------------------------------------- parts 3 to 7

def levels(C: dict, panel: list[str], hid: dict, hp: dict) -> None:
    G = {s: C["G"][(s, "std")] for s in panel}
    cells = sum(G[s]["program_present"].size for s in panel)
    code = Counter()
    with open(OUT / "quality_corrected.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["prompt"] == "std" and r["model"] in G:
                code["rows"] += 1
                code["ok"] += r["parses"] == "1" and r["holds_code"] == "1"
    n = {"program": sum(int(G[s]["program_present"].sum()) for s in panel),
         "parses_and_code": code["ok"],
         "initial_hidden": sum(int(G[s]["attempt1_hidden_pass"].sum()) for s in panel),
         "final_hidden": sum(int(G[s]["final_hidden_pass"].sum()) for s in panel),
         "final_hidden_and_public": sum(int((G[s]["final_hidden_pass"] & G[s]["final_public_pass"]).sum()) for s in panel),
         "container_hidden": sum(int(hid[s].sum()) for s in panel),
         "hplus": sum(int(hp[s].sum()) for s in panel)}
    if code["rows"] != n["program"]:
        stop("quality_corrected.csv does not hold one row per stored final program of the panel")
    tool = [r for r in read("r3_fb5/tool_table_by_config.csv") if r["arm"] == "panel" and r["prompt"] == "std"]
    if (sum(int(r["programs"]) for r in tool), sum(int(r["parse_and_code"]) for r in tool)) != (n["program"], n["parses_and_code"]):
        stop("the counts of programs differ from reports/r3_fb5/tool_table_by_config.csv")
    what = {"program": ("cells with a stored final program", GRADES),
            "parses_and_code": ("cells whose final program parses as Python and holds code", "reports/r3_fb5/quality_corrected.csv"),
            "initial_hidden": ("cells whose initial program passes the hidden tests", GRADES),
            "final_hidden": ("cells whose final program passes the hidden tests", GRADES),
            "final_hidden_and_public": ("cells whose final program passes the hidden and the public tests", GRADES),
            "container_hidden": ("cells whose final program passes the hidden tests in the container", "reports/r3_hplus/container_tests_hidden.csv; " + GRADES),
            "hplus": ("cells whose final program passes H+ in the container", "reports/r3_hplus/container_hplus.csv; container_tests_hidden.csv; " + GRADES)}
    put("levels.cells", cells, "cells of the panel under the standard prompt", GRADES)
    for k, (text, src) in what.items():
        put(f"levels.{k}.cells", n[k], text, src)
        put(f"levels.{k}.pct", 100 * n[k] / cells, "their share of the cells of the panel, in percent", src)


def restarts(C: dict, panel: list[str], rank: dict) -> None:
    G = {s: C["G"][(s, "std")]["final_hidden_pass"] for s in panel}
    n_cells = G[panel[0]].size
    rows = [r for r in read("r3_fb3/protocol_c14_cells.csv") if r["arm"] == "panel" and r["prompt"] == "std"]
    cnt, passed, progs = Counter(r["model"] for r in rows), Counter(), Counter()
    for r in rows:
        passed[r["model"]] += r["final_hidden_pass"] == "1"
        progs[r["model"]] += int(r["discarded_programs"])
    base = {s: int(G[s].sum()) for s in panel}
    lo = {s: 100 * (base[s] - passed[s]) / n_cells for s in panel}
    hi = {s: 100 * (base[s] + cnt[s] - passed[s]) / n_cells for s in panel}
    stored = {r["model"]: r for r in read("r3_fb3/protocol_c14_models.csv") if r["prompt"] == "std"}
    for s in panel:
        if s in stored and (f"{lo[s]:.2f}", f"{hi[s]:.2f}") != (stored[s]["final_lower_limit_pct"], stored[s]["final_upper_limit_pct"]):
            stop(f"the limits of {s} do not print as in protocol_c14_models.csv")
        if s not in stored and cnt[s]:
            stop(f"{s} has cells with a discarded program and no row in protocol_c14_models.csv")
    ties = {r["model"]: r for r in read("r3_fb5/correctness_c1_first_place_ties.csv")}
    src = "reports/r3_fb3/protocol_c14_cells.csv; " + GRADES
    out, moved, change = [], [], {}
    for s in panel:
        best = 1 + sum(lo[o] > hi[s] for o in panel if o != s)
        worst = 1 + sum(hi[o] > lo[s] for o in panel if o != s)
        a, b = (int(x) for x in ties[s]["rank_interval_integer_counts_2000"].split(" to "))
        change[s] = max(hi[s] - 100 * base[s] / n_cells, 100 * base[s] / n_cells - lo[s])
        put(f"restart.{s}.cells", cnt[s], f"cells of {s} in which a restart after a failed second call discarded a first program", src)
        put(f"restart.{s}.lower_pct", lo[s], f"lowest pass rate of {s}: every such cell counts as failed", src)
        put(f"restart.{s}.upper_pct", hi[s], f"highest pass rate of {s}: every such cell counts as passed", src)
        put(f"restart.{s}.best_rank", best, f"best rank of {s}: it stands at its upper limit and every other model at its lower limit (reported rank {rank[s]})", src)
        put(f"restart.{s}.worst_rank", worst, f"worst rank of {s}: it stands at its lower limit and every other model at its upper limit", src)
        if (best, worst) != (rank[s], rank[s]):
            moved.append(s)
        if best < a or worst > b:
            out.append(s)
    top = max(panel, key=change.get)
    put("restart.cells", sum(cnt[s] for s in panel), "cells of the panel under the standard prompt with a discarded first program", src)
    put("restart.discarded_programs", sum(progs[s] for s in panel), "first programs discarded in these cells", src)
    put("restart.models_with_cells", sum(cnt[s] > 0 for s in panel), "panel models with such a cell", src)
    put("restart.models_rank_could_change", len(moved), "panel models whose best or worst rank differs from their reported rank: " + ("; ".join(moved) or "none"), src)
    put("restart.models_outside_printed_rank_interval", len(out), "of them, models whose best or worst rank lies outside their printed 95% rank interval: "
        + ("; ".join(out) or "none"), src + "; reports/r3_fb5/correctness_c1_first_place_ties.csv")
    put("restart.largest_change_pp", change[top], f"largest possible change of a pass rate between the reported value and a limit, in points ({top})", src)
    put("restart.largest_rise_pp", max(hi[s] - 100 * base[s] / n_cells for s in panel), "largest possible rise of a pass rate, in points ("
        + max(panel, key=lambda s: hi[s] - 100 * base[s] / n_cells) + ")", src)
    put("restart.largest_fall_pp", max(100 * base[s] / n_cells - lo[s] for s in panel), "largest possible fall of a pass rate, in points ("
        + max(panel, key=lambda s: 100 * base[s] / n_cells - lo[s]) + ")", src)


def gains(C: dict, panel: list[str]) -> None:
    g = {s: 100 * float(C["G"][(s, "std")]["final_hidden_pass"].mean() - C["G"][(s, "std")]["attempt1_hidden_pass"].mean()) for s in panel}
    for s in panel:
        put(f"gain.{s}.final_minus_initial_pp", g[s], f"final minus initial pass rate of {s} on the hidden tests, in points", GRADES)
    top = max(panel, key=g.get)
    rest = [g[s] for s in panel if s != top]
    put("gain.min", min(g.values()), "lowest value over the 19 panel models (" + min(panel, key=g.get) + ")", GRADES)
    put("gain.max", g[top], f"highest value over the 19 panel models ({top})", GRADES)
    put("gain.min_without_the_highest", min(rest), f"lowest value over the 18 models without {top}", GRADES)
    put("gain.max_without_the_highest", max(rest), f"highest value over the 18 models without {top}", GRADES)


def io_tasks(C: dict, panel: list[str]) -> None:
    tasks, tset = C["tasks"], C["tset"]
    flag = {r["task"]: r["ref_rule_N"] == "1" for r in read("r3_fb3/protocol_c13_tasks.csv")}
    F = np.array([C["G"][(s, "std")]["final_hidden_pass"] for s in panel])                 # model x rep x task
    stored = {(r["task_set"], r["program"]): r for r in read("r3_fb3/protocol_c13_rates.csv") if r["flag"] == "N" and r["prompt"] == "standard"}
    src = "reports/r3_fb3/protocol_c13_tasks.csv; " + GRADES
    for name in ("v1", "v2"):
        a = np.array([tset[t] == name and flag[t] for t in tasks])
        b = np.array([tset[t] == name and not flag[t] for t in tasks])
        pa, pb = 100 * float(F[:, :, a].mean()), 100 * float(F[:, :, b].mean())
        r = stored[(name, "final")]
        if (int(a.sum()), int(b.sum()), f"{pa:.2f}", f"{pb:.2f}") != (int(r["tasks_flagged"]), int(r["tasks_other"]), r["pass_flagged_pct"], r["pass_other_pct"]):
            stop(f"the rates of the {name} tasks do not print as in protocol_c13_rates.csv")
        put(f"io.{name}.flagged_tasks", int(a.sum()), f"{name} tasks whose reference solution calls a file, database, logging or network function", src)
        put(f"io.{name}.other_tasks", int(b.sum()), f"the other {name} tasks", src)
        put(f"io.{name}.flagged_pct", pa, f"pass rate of the panel on these flagged {name} tasks, final program, hidden tests", src)
        put(f"io.{name}.other_pct", pb, f"pass rate of the panel on the other {name} tasks", src)
        put(f"io.{name}.diff_pp", pa - pb, "flagged minus other, in points", src)


def wilson(k: int, n: int, z: float) -> tuple[float, float]:
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def constant(C: dict, panel: list[str]) -> None:
    tasks, tset = C["tasks"], C["tset"]
    K = np.array([C["G"][(s, "std")]["final_hidden_pass"].sum(axis=0) for s in panel])
    same = (K == K[0]).all(axis=0)
    z = float(stats.norm.ppf(0.975))
    k, n, p, w = {}, {}, {}, {}
    for name in ("v1", "v2"):
        m = np.array([tset[t] == name for t in tasks])
        k[name], n[name] = int((same & m).sum()), int(m.sum())
        p[name], w[name] = k[name] / n[name], wilson(k[name], n[name], z)
    d = p["v1"] - p["v2"]
    lo = d - np.sqrt((p["v1"] - w["v1"][0]) ** 2 + (w["v2"][1] - p["v2"]) ** 2)
    hi = d + np.sqrt((w["v1"][1] - p["v1"]) ** 2 + (p["v2"] - w["v2"][0]) ** 2)
    ref = {r["key"]: r for r in read("r3_fb5/instrument_values.csv")}
    nc = ref["c16_const_share_diff_newcombe"]
    got = (100 * d, 100 * lo, 100 * hi)
    if (k["v1"], k["v2"]) != (int(ref["c16_const_v1"]["value"]), int(ref["c16_const_v2"]["value"])) or \
            any(abs(a - float(b)) > 1e-5 for a, b in zip(got, (nc["value"], nc["ci_low"], nc["ci_high"]))):
        stop("the constant outcomes do not reproduce instrument_values.csv")
    for name in ("v1", "v2"):
        put(f"constant.{name}.tasks", k[name], f"{name} tasks on which all 19 panel models have the same number of passes (of {n[name]} tasks)", GRADES)
        put(f"constant.{name}.share_pct", 100 * p[name], "their share of the tasks of the set, in percent", GRADES)
    put("constant.diff_pp", got[0], "share of the v1 tasks minus that of the v2 tasks, in points", GRADES)
    put("constant.diff_ci95_low", got[1], "lower limit of its 95% interval, Newcombe hybrid score interval, no resampling", GRADES, level=95)
    put("constant.diff_ci95_high", got[2], "upper limit of that interval", GRADES, level=95)


# ---------------------------------------------------------------- part 8

def example(C: dict) -> None:
    rules = {r["rule"]: r for r in read("r3_hplus/rules.csv") if r["task"] == EXAMPLE}
    audited = {r["task"] for r in read("r3_fb3/reqmap_rules.csv")}
    src = "reports/r3_hplus/rules.csv"
    put(f"example.{EXAMPLE}.in_rule_audit", int(EXAMPLE in audited), "1 if the task is one of the tasks of the rule audit", "reports/r3_fb3/reqmap_rules.csv")
    for n in ("3", "4"):
        r = rules[n]
        put(f"example.{EXAMPLE}.rule{n}.hidden", int(r["hidden"] == "yes"), f"1 if a hidden test checks rule {n} of the task: {r['quote']}", src)
        put(f"example.{EXAMPLE}.rule{n}.public", int(r["public"] == "yes"), f"1 if a public test checks rule {n}", src)
        put(f"example.{EXAMPLE}.rule{n}.added_tests", len([x for x in r["test"].split(",") if x.strip()]), f"added tests for rule {n}: {r['test']}", src)
    hid, res, pub = H.read_results("container_tests_hidden.csv"), H.read_results("container_hplus.csv"), H.public_pass_of(C)
    progs = [key for key in res if key[0] == EXAMPLE]
    both = [key for key in progs if hid[key]["passed"] == "True" and pub.get(key, False)]
    fails, unknown = Counter(), 0
    for key in both:
        r = res[key]
        if r["passed"] == "True":
            continue
        names = H.failed_names(r)
        if r["timeout"] == "True" or r["returncode"] != "1" or not names:
            unknown += 1
            continue
        fails.update(set(names))
    psrc = "reports/r3_hplus/container_hplus.csv; container_tests_hidden.csv; " + GRADES
    put(f"example.{EXAMPLE}.programs", len(progs), "distinct stored final programs of the task, all 26 models and both prompts", psrc)
    put(f"example.{EXAMPLE}.programs_pass_hidden_and_public", len(both), "of them, programs that pass the hidden tests in the container and the public tests "
        "in every cell that holds them", psrc)
    put(f"example.{EXAMPLE}.programs_without_test_results", unknown, "of these, programs whose run on the added tests gave no result per test", psrc)
    for t in sorted(x["test"] for x in H.test_lists() if x["task"] == EXAMPLE):
        put(f"example.{EXAMPLE}.fail.{t}", fails[t], f"of these, programs that fail the added test {t}", psrc)
    put(f"example.{EXAMPLE}.fail_any_added_test", sum(res[key]["passed"] != "True" for key in both), "of these, programs that fail at least one added test", psrc)


# ---------------------------------------------------------------- part 9

def rater() -> None:
    hid, res = H.read_results("container_tests_hidden.csv"), H.read_results("container_hplus.csv")
    cases = {}                                  # (task, checksum) -> failed added tests, or None without a result per test
    for key, r in res.items():
        if hid[key]["passed"] != "True" or r["passed"] == "True":
            continue
        names = H.failed_names(r)
        known = r["timeout"] != "True" and r["returncode"] == "1" and bool(names)
        cases[key] = sorted(set(names)) if known else None
    fails = Counter((task, n) for (task, _), names in cases.items() for n in names or [])
    tests = {(r["task"], r["test"]) for r in read("r3_hplus/test_lists.csv")}
    if any(t not in tests for t in fails):
        stop("a failed test is not in test_lists.csv")
    sample = read("r3_hplus/second_rater/sample.csv")
    first = {(r["task"], r["test"]) for r in sample if r["group"] == "G1"}
    groups = {r["group"]: r for r in read("r3_hplus/second_rater/result_groups.csv")}
    of_tests = [g for g in groups.values() if g["kind"] == "test"]
    sizes = (len(first), len(fails) - len(first), len(tests) - len(fails))
    if tuple(int(groups[g]["population"]) for g in ("G1", "G2", "G3")) != sizes or sum(int(g["population"]) for g in of_tests) != len(tests):
        stop("the sizes of the groups of tests differ from the stored results of the container runs")
    flagged = {(r["task"], r["test"]) for r in read("r3_hplus/second_rater/result_flagged.csv") if r["kind"] == "test"}
    only = sum(1 for (task, _), names in cases.items() if names and all((task, n) in flagged for n in names))
    stored = next(r for r in read("r3_hplus/second_rater/result_reversals.csv")
                  if r["verdicts_counted"] == "not_stated or unclear" and r["quantity"].startswith("in the sample: every failed added test"))
    if int(stored["reversal_cases"]) != only or f"{only / len(cases):.6g}" != stored["share_of_all_reversal_cases"]:
        stop("the reversal cases that rest on flagged tests differ from result_reversals.csv")
    csrc = "reports/r3_hplus/container_tests_hidden.csv; container_hplus.csv"
    ssrc = csrc + "; reports/r3_hplus/second_rater/sample.csv"
    put("rater.reversal_cases", len(cases), "distinct stored final programs that pass the hidden suite in the container and fail the added tests of their task", csrc)
    put("rater.failures", sum(fails.values()), "failures of an added test by such a program, from the stored results per test", csrc)
    put("rater.failures_first_group", sum(fails[t] for t in first), "of them, failures of a test of the first group of the sample", ssrc)
    put("rater.failures_first_group_pct", 100 * sum(fails[t] for t in first) / sum(fails.values()), "their share of the failures, in percent", ssrc)
    put("rater.tests_with_failure", len(fails), "added tests that at least one such program fails", csrc)
    put("rater.tests_without_failure", len(tests) - len(fails), "added tests that no such program fails", csrc + "; reports/r3_hplus/test_lists.csv")
    put("rater.cases_only_flagged_tests", only, "such programs whose failed added tests are all flagged sampled tests",
        csrc + "; reports/r3_hplus/second_rater/result_flagged.csv")
    put("rater.flagged_share_weighted_pct", 100 * sum(int(g["population"]) * int(g["flagged"]) / int(g["rated"]) for g in of_tests) / len(tests),
        "share of flagged tests over all added tests, with the shares of the three groups of tests weighted by the sizes of their populations, in percent",
        "reports/r3_hplus/second_rater/result_groups.csv; reports/r3_hplus/test_lists.csv")


def main() -> None:
    need("audit_sources_r5.py", records=files(primary_runs(), "grades.csv", "events.jsonl"), tracked=[REP / f for f in TRACKED])
    C = L.load_corpus()
    panel = [m["slug"] for m in C["models"] if m["arm"] == "panel"]
    T = len(C["tasks"])
    K = {s: C["G"][(s, "std")]["final_hidden_pass"].sum(axis=0).astype(np.int64) for s in panel}
    rank = adjacent(panel, K, T)
    hid, hp = hplus_per_model(C, panel)
    levels(C, panel, hid, hp)
    restarts(C, panel, rank)
    gains(C, panel)
    io_tasks(C, panel)
    constant(C, panel)
    example(C)
    rater()
    keys = [r[0] for r in ROWS]
    if len(set(keys)) != len(keys):
        stop("a key occurs twice")
    with open(OUT / "audit_sources_r5.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["key", "value", "how", "inputs", "seed", "draws", "level"])
        w.writerows(ROWS)
    print(f"{len(ROWS)} values written to reports/r3_fb5/audit_sources_r5.csv")


if __name__ == "__main__":
    main()
