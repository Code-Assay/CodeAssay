#!/usr/bin/env python3
"""Sources for the numerical audit: values of the article and of the supplement that had no row in a CSV file.

Some printed values stood only in a Markdown report or were a sum, a difference or a share of values
that are stored in several files. This script computes them again from the stored grades and from
existing output files and writes them unrounded to one CSV file, so that every claim of
scripts/ext/fb5_audit.py can name a file, a row and a column. It adds no analysis and changes no
other file. The `how` column says how each value is computed.

Reads   the stored grades of the 260 primary runs under .agent_runs (scripts/ext/fb3_protocol_load.py),
        reports/r3/r3_runs.csv, reports/r3/r3_config_summary.csv,
        reports/r3_fb3/regrade_idle_results.csv, mutation_scores.csv, protocol_c13_rates.csv,
        protocol_c13_programs_without_call.csv, protocol_c14_reissue_classes.csv,
        reports/r3_fb5/audit_sources_core.csv, audit_sources_out.csv,
        reports/r3_fb6/audit_sources_tables.csv, reports/r3_itemvar/item_variance.csv,
        reports/v2/second_rater_ratings.csv, reports/r3_fb3/mutant_sample/final_classes.json, and the
        key and result files of the three checks with hidden classes in reports/r3_fb3
        (mutation_sample_check40, reading_c8_check40, reqmap_check), reports/r3_fb3/reqmap_rules.csv,
        mutation_sample_strata.csv, mutation_string_position.csv, mutation_version_facts.csv,
        pilot_repeat.csv, reports/r3_fb5/audit_table13.csv, reports/r3_fb6/table3_task_size.csv,
        reports/r2_repair_audit.csv,
        audit/v2/defect_log.csv, reports/v2/survivors.md, reports/r3_fb3/mutation_construction_rerun.csv,
        protocol_c16_publiccheck.csv, protocol_c14_models.csv, mutation_import_check.csv, the public test
        files of the v2 tasks under tasks/python, the event records of the sensitivity runs on
        the test excerpt and of the runs on the public benchmarks under .agent_runs,
        reports/v2/validation.json and the stored diff files under
        reports/v2/mutation_final/mutants. The intervals of the rule audit and of the sample of mutants use the
        functions, seeds and numbers of draws of scripts/ext/fb3_reqmap.py and scripts/ext/fb3_mutation.py.
        Further inputs of the functions at the end of the file: the event records of the 260 primary runs,
        reports/r3_fb8/call_failures_other_runs.csv (failed calls of the conference study and of the pilot,
        written by scripts/ext/fb8_call_failures.py from run folders that the results package does not hold),
        reports/v2/pilot.json, the files task.yaml of all tasks and the reference solutions of the v1 tasks
        under tasks/python, `read_task` of scripts/agents/openrouter_agent.py,
        reports/r3_fb5/quality_corrected.csv, quality_values.csv, stability_c14_timing.csv,
        stability_c14_configurations.csv, reports/r3_fb6/pubfail_numbers.csv and
        reports/r3_fb3/protocol_c15_summary.csv. The script stops with a message if one of these records is missing.
Writes  reports/r3_fb5/audit_sources_text.csv (key, value, how, inputs). No timestamp is written, so a
        second run on the same data gives the same bytes.

Run from the repository root (about half a minute):

    .venv/bin/python scripts/ext/audit_sources_text.py
"""
from __future__ import annotations

import ast
import csv
import json
import math
import re
import statistics
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402
import yaml  # noqa: E402

from agents.openrouter_agent import read_task  # noqa: E402
from ext import fb3_mutation as MU  # noqa: E402
from ext import fb3_protocol_load as L  # noqa: E402
from ext import fb3_reqmap as RQ  # noqa: E402
from ext.fb6_inputs import primary_runs  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REP = ROOT / "reports"
OUT = REP / "r3_fb5"

ROWS: list[list] = []


def put(key: str, value, how: str, inputs: str) -> None:
    ROWS.append([key, repr(float(value)) if isinstance(value, float) else str(int(value)), how, inputs])


def read(rel: str) -> list[dict]:
    with open(REP / rel, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def keyed(rel: str) -> dict[str, float]:
    return {r["key"]: float(r["value"]) for r in read(rel)}


def regrade() -> None:
    """Serial regrade of stored final programs: the values that reports/r3_fb3/regrade_idle.md gives as text."""
    rows = read("r3_fb3/regrade_idle_results.csv")
    src = "reports/r3_fb3/regrade_idle_results.csv"
    res = {(r["task"], r["hash"]): r for r in rows}
    put("regrade.programs", len(rows), "stored final programs graded again one at a time", src)
    put("regrade.differs_first", sum(r["stored_first"] in ("True", "False") and r["regrade_pass"] != r["stored_first"] for r in rows),
        "of them, programs whose serial result differs from the one stored first grading", src)
    put("regrade.two_first_results", sum(r["stored_first"] == "both" for r in rows),
        "of them, programs with two stored first results", src)
    C = L.load_corpus()
    worst, cells, differ = 0.0, 0, 0
    for (slug, prompt), g in C["G"].items():
        old = new = total = 0
        for k in range(5):
            for i, t in enumerate(C["tasks"]):
                a = bool(g["final_hidden_pass"][k, i])
                b = a
                r = res.get((t, g["sha256_final"][k, i]))
                if g["program_present"][k, i] and r is not None:
                    cells += 1
                    b = r["regrade_pass"] == "True"
                    differ += a != b
                old, new, total = old + a, new + b, total + 1
        worst = max(worst, abs(100 * new / total - 100 * old / total))
    occ: dict[tuple[str, str], list[bool]] = {}
    mixed_five = 0
    for (slug, prompt), g in C["G"].items():
        for i, t in enumerate(C["tasks"]):
            passes = int(g["final_hidden_pass"][:, i].sum())
            mixed_five += 0 < passes < 5 and bool(g["program_present"][:, i].all())
            for k in range(5):
                if g["program_present"][k, i]:
                    occ.setdefault((t, g["sha256_final"][k, i]), []).append(bool(g["final_hidden_pass"][k, i]))
    gsrc = "stored grades of the primary runs"
    block1 = sum(r["block"] == "1" for r in rows)
    put("programs.distinct", len(occ), "distinct final programs of the primary runs (task and hash)", gsrc)
    put("regrade.programs_outside_block1", len(occ) - block1, "distinct final programs outside the first block of the serial regrade", gsrc + "; " + src)
    put("programs.in_several_runs", sum(len(v) > 1 for v in occ.values()), "distinct final programs that occur in more than one run", gsrc)
    put("programs.further_gradings", sum(len(v) - 1 for v in occ.values()), "gradings of these programs beyond the first one of each", gsrc)
    put("programs.in_several_runs_two_results", sum(len(set(v)) > 1 for v in occ.values()), "of these programs, programs with different results", gsrc)
    put("mixed.combinations_with_five_programs", mixed_five, "combinations of model, prompt and task with mixed outcomes that hold five stored programs", gsrc)
    src2 = src + "; stored grades of the primary runs"
    put("regrade.cells_graded_again", cells, "cells whose final program was graded again", src2)
    put("regrade.cells_differ", differ, "of them, cells whose outcome differs from the first grading", src2)
    put("regrade.max_change_pp", worst, "largest absolute change of a pass rate of one model under one prompt when the serial result "
        "replaces the first grading", src2)


def deviations() -> None:
    out = keyed("r3_fb5/audit_sources_out.csv")
    core = keyed("r3_fb5/audit_sources_core.csv")
    tab = keyed("r3_fb6/audit_sources_tables.csv")
    put("empty.second_gemma3_12b_max_pp", 100 * out["format.no_content_call2_gemma3-12b"] / core["den.cells_config"],
        "empty second responses of Gemma 3 12B as a share of the cells of one configuration, in percent: the change of its pass rate "
        "if all of them fell under one prompt and all had passed", "reports/r3_fb5/audit_sources_out.csv; audit_sources_core.csv")
    put("second.no_text_at_limit_cells", int(tab["rule.second_no_text_cells"] - out["format.no_content_call2"]),
        "cells with a second response without text minus the cells with an empty second response: second replies that ended at the "
        "output limit without text", "reports/r3_fb6/audit_sources_tables.csv; reports/r3_fb5/audit_sources_out.csv")
    classes = read("r3_fb3/protocol_c14_reissue_classes.csv")
    no_text = [r for r in classes if r["what_the_discarded_start_held"].startswith(("first response with", "first reply at the output limit"))]
    if len(no_text) != 4:
        raise SystemExit("the classes of a first response without text have changed")
    put("restart.first_no_text_events", sum(int(r["driver_reissue_events"]) for r in no_text),
        "restart events after a first response without text: empty body, output limit without text, and a body without text "
        "(two finish reasons)", "reports/r3_fb3/protocol_c14_reissue_classes.csv")
    rates = [r for r in read("r3_fb3/protocol_c13_rates.csv") if (r["flag"], r["prompt"], r["task_set"], r["program"]) == ("N", "standard", "all", "final")]
    if len(rates) != 1:
        raise SystemExit("row of the flagged tasks not found")
    panel = int(core["den.panel"])
    cells = int(rates[0]["tasks_flagged"]) * panel * int(core["den.reps"])
    without = read("r3_fb3/protocol_c13_programs_without_call.csv")
    put("io.tasks", int(rates[0]["tasks_flagged"]), "tasks that need files or a database and carry the instruction to avoid I/O",
        "reports/r3_fb3/protocol_c13_rates.csv")
    put("io.cells", cells, "cells of these tasks for the panel under the standard prompt (tasks x 19 models x 5 repetitions)",
        "reports/r3_fb3/protocol_c13_rates.csv; reports/r3_fb5/audit_sources_core.csv")
    put("io.programs_without_call", len(without), "final programs of these cells that call no such function",
        "reports/r3_fb3/protocol_c13_programs_without_call.csv")
    put("io.programs_with_call", cells - len(without), "final programs of these cells that call such a function",
        "reports/r3_fb3/protocol_c13_rates.csv; protocol_c13_programs_without_call.csv")


def ranks_and_runs() -> None:
    cfg = [r for r in read("r3/r3_config_summary.csv") if r["prompt"] == "std" and r["group"] in ("large", "medium", "small")]
    rates = sorted((float(r["final_all_pct"]) for r in cfg), reverse=True)
    gaps = [a - b for a, b in zip(rates, rates[1:])]
    src = "reports/r3/r3_config_summary.csv"
    put("ranks.gaps", len(gaps), "gaps between adjacent ranks of the panel, standard prompt, final pass rate", src)
    put("ranks.gap_median", statistics.median(gaps), "median of these gaps in points (pass rates stored with two decimals)", src)
    put("ranks.gaps_below_2", sum(g < 2.0 for g in gaps), "gaps below 2.0 points", src)
    runs = read("r3/r3_runs.csv")
    worst = {}
    for prompt in ("std", "sec"):
        by_model: dict[str, list[float]] = {}
        for r in runs:
            if r["prompt"] == prompt and r["group"] in ("large", "medium", "small"):
                by_model.setdefault(r["model"], []).append(100 * int(r["final_pass"]) / int(r["programs"]))
        dev = 0.0
        for m, v in by_model.items():
            if len(v) != 5:
                raise SystemExit(f"{m} {prompt}: {len(v)} runs")
            for i, x in enumerate(v):
                others = [y for j, y in enumerate(v) if j != i]
                dev = max(dev, abs(x - sum(others) / 4))
        worst[prompt] = dev
        put(f"runs.{prompt}.largest_deviation_from_other_four", dev, "largest absolute difference between the pass rate of one run and the "
            f"mean of the other four runs of the same panel model, prompt {prompt}, final program", "reports/r3/r3_runs.csv")
    iv = {(r["tier"], r["task_set"]): float(r["mean_item_variance"]) for r in read("r3_itemvar/item_variance.csv")}
    put("itemvar.large_ratio_v2_v1", iv[("large", "v2")] / iv[("large", "v1")],
        "mean item variance of the v2 tasks divided by that of the v1 tasks, large tier", "reports/r3_itemvar/item_variance.csv")


def checks() -> None:
    """Counts of the second rating and of the checks of the classifications of Section 3.4."""
    rat = read("v2/second_rater_ratings.csv")
    cols = ["solution_correct", "description_clear", "tests_adequate", "realistic", "discriminative"]
    put("rating.tasks", len(rat), "tasks with a second rating", "reports/v2/second_rater_ratings.csv")
    put("rating.tasks_with_revise", sum(any(r[c].strip().lower() == "revise" for c in cols) for r in rat),
        "tasks with the answer revise to at least one of the five questions", "reports/v2/second_rater_ratings.csv")
    with open(REP / "r3_fb3" / "mutant_sample" / "final_classes.json", encoding="utf-8") as f:
        final = json.load(f)
    src = "reports/r3_fb3/mutant_sample/final_classes.json"
    put("sample.mutants", len(final), "sampled surviving mutants with two classifications", src)
    put("sample.readings_agree", sum(r["reader1"] == r["reader2"] for r in final), "of them, mutants with the same class in both classifications", src)
    put("sample.readings_differ", sum(r["reader1"] != r["reader2"] for r in final), "of them, mutants with two different classes", src)
    put("sample.import_failures", sum(r["final"] == "I" for r in final), "of them, mutants in the class of those that fail at import", src)
    put("sample.stated_behavior", sum(r["final"] == "S" for r in final), "of them, mutants that change stated behavior", src)
    key = {r["check_id"]: r for r in read("r3_fb3/mutation_sample_check40_key.csv")}
    chk = read("r3_fb3/mutation_sample_check40-fchecked.csv")
    src = "reports/r3_fb3/mutation_sample_check40_key.csv; mutation_sample_check40-fchecked.csv"
    put("check.mutants.items", len(chk), "sampled mutants classified again with the classes hidden", src)
    put("check.mutants.same_class", sum(key[r["check_id"]]["existing_class"] == r["checker_class"] for r in chk), "of them, mutants with the same class", src)
    key = {r["row"]: r for r in read("r3_fb3/reading_c8_check40_key.csv")}
    chk = read("r3_fb3/reading_c8_check40_checked.csv")
    src = "reports/r3_fb3/reading_c8_check40_key.csv; reading_c8_check40_checked.csv"
    put("check.strings.items", len(chk), "string-only survivors classified again with the classes hidden", src)
    put("check.strings.same_class", sum(key[r["row"]]["class"] == r["checker_class"] for r in chk), "of them, mutants with the same class", src)
    put("check.strings.without_difference", sum(r["class"] == "N" for r in key.values()), "of them, mutants of the class without a difference", src)
    put("check.strings.others", sum(r["class"] != "N" for r in key.values()), "of them, mutants of the other classes", src)
    rules = read("r3_fb3/reqmap_rules.csv")
    src = "reports/r3_fb3/reqmap_rules.csv"
    for ts in ("v1", "v2"):
        rs = [r for r in rules if r["set"] == ts]
        hid = sum(r["hidden"] == "yes" for r in rs)
        pub = sum(r["hidden"] != "yes" and r["public"] == "yes" for r in rs)
        put(f"reqmap.{ts}.rules", len(rs), f"rules of the sampled {ts} tasks", src)
        put(f"reqmap.{ts}.hidden_pct", 100 * hid / len(rs), f"share of these rules that a hidden test checks, {ts}", src)
        put(f"reqmap.{ts}.public_only_pct", 100 * pub / len(rs), f"share of these rules that only a public test checks, {ts}", src)
        put(f"reqmap.{ts}.no_test_pct", 100 * (len(rs) - hid - pub) / len(rs), f"share of these rules that no test checks, {ts}", src)
    key = {r["item"]: r for r in read("r3_fb3/reqmap_check_key.csv")}
    chk = read("r3_fb3/reqmap_check_done.csv")
    src = "reports/r3_fb3/reqmap_check_key.csv; reqmap_check_done.csv"
    put("check.rules.items", len(chk), "rules checked again with the result hidden", src)
    put("check.rules.same_answer", sum((key[r["item"]]["hidden"], key[r["item"]]["public"]) == (r["hidden_checks"], r["public_checks"]) for r in chk),
        "of them, rules with the same answer for both suites", src)
    put("check.rules.no_test", sum(r["stratum"] == "none" for r in key.values()), "of them, rules that no test checks", src)
    put("check.rules.others", sum(r["stratum"] != "none" for r in key.values()), "of them, other rules", src)


def mutation_scores() -> None:
    """Mutation scores from the counts of reports/r3_fb3/mutation_scores.csv, which stores the scores with four decimals."""
    src = "reports/r3_fb3/mutation_scores.csv"
    for r in read("r3_fb3/mutation_scores.csv"):
        total, detected = int(r["total"]), int(r["detected_as_reported"])
        name = f"mut.{r['task_set']}.{r['suite']}"
        vals = {"score_reported": detected / total,
                "score_time_limit_undetected": (detected - int(r["time_limit"])) / total}
        extra = r["stored_survivors_with_runner_exit_code_other_than_0_and_1"]
        if extra:
            vals["score_suspicious_and_all_exit_code_problems_detected"] = (detected + int(r["suspicious"]) + int(extra)) / total
        for col, v in vals.items():
            if abs(v - float(r[col])) > 0.00005:
                raise SystemExit(f"{name} {col}: {v} from the counts, {r[col]} stored")
            put(f"{name}.{col}", v, f"the score of the column {col}, computed from the counts of the same row and not rounded", src)


def section3() -> None:
    """Values of the sections on the benchmark that stood in Markdown reports only."""
    # rule audit: shares and intervals with the functions and seeds of scripts/ext/fb3_reqmap.py
    res = RQ.summarize(RQ.read_rules())
    src = "reports/r3_fb3/reqmap_rules.csv"
    boot = f"percentile interval of a task bootstrap, {RQ.N_BOOT} draws, seeds as in scripts/ext/fb3_reqmap.py"
    for ts in ("v1", "v2"):
        d = res[ts]
        put(f"reqmap.{ts}.tasks", d["tasks"], f"sampled {ts} tasks", src)
        put(f"reqmap.{ts}.tasks_public_only", d["tasks_public_only"], f"sampled {ts} tasks with a rule that only a public test checks", src)
        for cls, name in (("hidden", "hidden"), ("public_only", "public_only"), ("none", "no_test")):
            put(f"reqmap.{ts}.{name}_ci95_low", 100 * d["ci"][cls][0], f"lower limit of the 95% interval of the share, {ts}, {name}; {boot}", src)
            put(f"reqmap.{ts}.{name}_ci95_high", 100 * d["ci"][cls][1], f"upper limit of the 95% interval of the share, {ts}, {name}; {boot}", src)
    # sample of surviving mutants: estimate and intervals with the functions and seeds of scripts/ext/fb3_mutation.py
    strata = [r for r in read("r3_fb3/mutation_sample_strata.csv") if r["category"] != "all"]
    with open(REP / "r3_fb3" / "mutant_sample" / "final_classes.json", encoding="utf-8") as f:
        fc = json.load(f)
    N = np.array([float(r["frame_N"]) for r in strata])
    n = np.array([float(r["sampled_n"]) for r in strata])
    x = np.array([float(r["stated_behavior_x"]) for r in strata])
    W, ph = N / N.sum(), x / n
    pst = float((W * ph).sum())
    v = float((W ** 2 * (1 - n / N) * ph * (1 - ph) / (n - 1)).sum())
    lo, hi = MU.wilson(pst, pst * (1 - pst) / v)
    src = "reports/r3_fb3/mutation_sample_strata.csv"
    put("sample.estimate_pct", 100 * pst, "stratified estimate of the share of mutants that change stated behavior, in percent", src)
    put("sample.ci95_low", 100 * lo, "lower limit of the 95% interval, Wilson form with the effective sample size of the stratified design", src)
    put("sample.ci95_high", 100 * hi, "upper limit of the same interval", src)
    by_task: dict[str, list[bool]] = {}
    for r in fc:
        by_task.setdefault(r["task"], []).append(r["final"] == "S")
    tasks = sorted(by_task)
    nn = np.array([len(by_task[t]) for t in tasks])
    ss = np.array([sum(by_task[t]) for t in tasks])
    rng = np.random.default_rng(MU.SEED_BOOT)
    idx = rng.integers(0, len(tasks), (MU.BOOT_DRAWS, len(tasks)))
    est = ss[idx].sum(1) / nn[idx].sum(1)
    b = np.percentile(100 * est, [2.5, 97.5])
    src = "reports/r3_fb3/mutant_sample/final_classes.json"
    how = f"95% percentile interval of a task bootstrap, {MU.BOOT_DRAWS} draws, seed {MU.SEED_BOOT}, as in scripts/ext/fb3_mutation.py"
    put("sample.boot_ci95_low", float(b[0]), "lower limit; " + how, src)
    put("sample.boot_ci95_high", float(b[1]), "upper limit; " + how, src)
    put("sample.kappa", MU.kappa([r["reader1"] for r in fc], [r["reader2"] for r in fc]), "Cohen's kappa of the two classifications", src)
    put("sample.both_stated", sum(r["reader1"] == "S" and r["reader2"] == "S" for r in fc), "mutants that both classifications give as changes of stated behavior", src)
    other = [r for r in fc if r["final"] in ("E", "U")]
    put("sample.other_classes", len(other), "mutants whose final class is one of the two other classes (E or U)", src)
    put("sample.other_classes_agree", sum(r["reader1"] == r["reader2"] for r in other), "of them, mutants with the same class in both classifications", src)
    put("sample.final_leaves_open", sum(r["final"] == "U" for r in fc), "mutants of the final class U, a change that the description leaves open", src)
    put("sample.final_no_difference", sum(r["final"] == "E" for r in fc), "mutants of the final class E, no difference through the public interface", src)
    put("sample.tasks", len(by_task), "tasks of the sampled mutants", src)
    put("sample.max_per_task", int(nn.max()), "largest number of sampled mutants of one task", src)
    put("sample.stated_detected_by_full_suite", sum(r["final"] == "S" and not r["survives_full_suite"] for r in fc),
        "sampled mutants that change stated behavior and that the full suite detects", src)
    # string-only survivors and survivors with a stored diff
    pos = {(r["suite"], r["category"]): r for r in read("r3_fb3/mutation_string_position.csv") if r["task_set"] == "v2"}
    code = int(next(r["frame_N"] for r in read("r3_fb3/mutation_sample_strata.csv") if r["category"] == "all"))
    s_hid = int(pos[("hidden", "all")]["string_only_survivors"])
    stored = MU.stored_survivors()
    dsrc = "stored diff files of the final mutation run under reports/v2/mutation_final/mutants"
    n_hid, n_full, s_full = len(stored["tests_hidden"]), len(stored["tests"]), int(pos[("full", "all")]["string_only_survivors"])
    if n_hid != s_hid + code:
        raise SystemExit("survivors of the hidden suites with a diff are not the string-only survivors plus the sampling frame")
    put("diff.hidden.with_diff", n_hid, "survivors of the hidden suites with a stored diff", dsrc)
    put("diff.hidden.string_only_pct", 100 * s_hid / n_hid, "share of them that change only string text",
        dsrc + "; reports/r3_fb3/mutation_string_position.csv")
    put("diff.full.with_diff", n_full, "survivors of the full suites with a stored diff", dsrc)
    surv = {r["suite"]: int(r["survived"]) for r in read("r3_fb3/mutation_scores.csv") if r["task_set"] == "v2"}
    put("diff.hidden.without_diff", surv["hidden"] - n_hid, "survivors of the hidden suites without a stored diff", dsrc + "; reports/r3_fb3/mutation_scores.csv")
    put("diff.full.without_diff", surv["full"] - n_full, "survivors of the full suites without a stored diff", dsrc + "; reports/r3_fb3/mutation_scores.csv")
    strings = read("r3_fb3/reading_c8_strings.csv")
    put("strings.stated_tasks", len({r["task"] for r in strings if r["class"] == "S"}), "tasks of the string-only survivors that change stated behavior",
        "reports/r3_fb3/reading_c8_strings.csv")
    put("diff.full.string_only_pct", 100 * s_full / n_full, "share of them that change only string text",
        dsrc + "; reports/r3_fb3/mutation_string_position.csv")
    put("diff.full.code_changing", n_full - s_full, "survivors of the full suites with a stored diff that change code",
        dsrc + "; reports/r3_fb3/mutation_string_position.csv")
    # coverage of the reference solutions of the v2 tasks
    with open(REP / "v2" / "validation.json", encoding="utf-8") as f:
        val = json.load(f)
    tasks_all, _, tset = L.load_tasks()
    v2 = [t for t in tasks_all if tset[t] == "v2"]
    csrc = "reports/v2/validation.json"
    for name, col in (("combined", "stmt"), ("branch", "branch")):
        vals = [float(val[t]["coverage"][col]) for t in v2]
        put(f"coverage.v2.{name}_min", min(vals), f"lowest value over the v2 tasks, field {col} of the coverage record "
            "(the field stmt holds the combined figure of the coverage tool)", csrc)
        put(f"coverage.v2.{name}_mean", sum(vals) / len(vals), f"mean over the v2 tasks, field {col} of the coverage record", csrc)
    # construction: pilot, categories and similarity between tasks
    facts = read("r3_fb3/mutation_version_facts.csv")
    put("pilot.dropped_categories", len({r["category"] for r in facts if r["kept"] == "0"}), "categories of the drafted tasks that were dropped",
        "reports/r3_fb3/mutation_version_facts.csv")
    rep_ = read("r3_fb3/pilot_repeat.csv")
    put("pilot.repeat_ceiling_pct", 100 * sum(r["ceiling_repeat"] == "1" for r in rep_) / len(rep_),
        "share of the v2 tasks that all three pilot models pass in the repeated run, in percent", "reports/r3_fb3/pilot_repeat.csv")
    totals: dict[str, int] = {}
    for r in read("r3_fb5/audit_table13.csv"):
        if r["tier"] == "all" and r["category"] != "all":
            totals[r["category"]] = totals.get(r["category"], 0) + int(r["tasks"])
    put("categories.total_min", min(totals.values()), "smallest number of tasks of a category over both task sets", "reports/r3_fb5/audit_table13.csv")
    put("categories.total_max", max(totals.values()), "largest number of tasks of a category over both task sets", "reports/r3_fb5/audit_table13.csv")
    put("similarity.v2.within_description_max", max(float(val[t]["sim_desc"]["max"]) for t in v2),
        "highest similarity of a description of a v2 task to that of another task, field sim_desc", csrc)
    put("similarity.v2.within_solution_max", max(float(val[t]["sim_sol"]["max"]) for t in v2),
        "highest similarity of a reference solution of a v2 task to that of another task, field sim_sol", csrc)
    words = {r["task_set"]: float(r["median"]) for r in read("r3_fb6/table3_task_size.csv") if r["measure"] == "Words in the description"}
    put("size.words_ratio_v2_v1", words["v2"] / words["v1"], "median number of words of a v2 description divided by that of a v1 description",
        "reports/r3_fb6/table3_task_size.csv")
    # conference study and second rating
    r2 = read("r2_repair_audit.csv")
    runs = {r["run"] for r in r2}
    solved: dict[str, int] = {}
    for r in r2:
        solved[r["task"]] = solved.get(r["task"], 0) + (r["final_hidden_pass"] == "True")
    put("conference.runs", len(runs), "runs of the conference study (model and prompt)", "reports/r2_repair_audit.csv")
    put("conference.tasks", len(solved), "tasks of the conference study", "reports/r2_repair_audit.csv")
    put("conference.tasks_solved_in_all_runs", sum(v == len(runs) for v in solved.values()),
        "tasks whose final program passes the hidden tests in every run of the conference study", "reports/r2_repair_audit.csv")
    with open(ROOT / "audit" / "v2" / "defect_log.csv", newline="", encoding="utf-8") as f:
        log = list(csv.DictReader(f))
    src = "audit/v2/defect_log.csv"
    rb = [r for r in log if r["stage"] == "second rater"]
    kind = [r["resolution"].split(":")[0].strip().lower() for r in rb]
    if set(kind) - {"fix", "fix+dissent", "dissent"}:
        raise SystemExit("the resolutions of the second rating have a new form")
    withdrawn = sum(r["stage"] == "cross-verification" and r["resolution"].lower().startswith("dissent withdrawn") for r in log)
    put("rating.log.tasks", len({r["task_id"] for r in rb}), "tasks with claims of the second rater in the defect log", src)
    put("rating.log.claims_refused_tasks", sum(k != "fix" for k in kind), "of them, tasks with a resolution that refuses a claim in whole or in part", src)
    put("rating.log.refusals_withdrawn", withdrawn, "refusals withdrawn after the further reviews", src)
    put("rating.log.all_claims_held", sum(k == "fix" for k in kind) + withdrawn, "tasks in which every claim was accepted, at once or after "
        "a refusal was withdrawn", src)
    put("rating.log.accepted_at_once", sum(k == "fix" for k in kind), "tasks whose claims were all accepted in the adjudication", src)
    put("rating.log.accepted_in_part", sum(k == "fix+dissent" for k in kind), "tasks with some claims accepted in the adjudication", src)
    put("rating.log.not_accepted", sum(k == "dissent" for k in kind), "tasks with no claim accepted", src)
    put("rating.log.accepted_in_part_final", sum(k == "fix+dissent" for k in kind) - withdrawn,
        "tasks with some claims accepted after the refusals that were withdrawn", src)
    put("log.gate_entries", sum(r["stage"] in ("G3", "G5", "gate", "coverage") for r in log), "entries of the defect log from the automated gates", src)
    put("log.mutation_rerun_tasks_with_test", len({r["task_id"] for r in log if r["found_by"] == "mutation rerun"
                                                       and r["resolution"].lower().startswith("tests added")}),
        "tasks with an entry from the repeated mutation analysis of the changed solutions whose resolution is an added test", src)
    cat = sum(r["stage"] == "category" for r in log)
    rat = read("v2/second_rater_ratings.csv")
    put("rating.category_differ", cat, "tasks whose category the two raters gave differently", src)
    # categories of the two raters: the table of the second rater, and for the first author the same category
    # except in the entries of the defect log that name both categories
    second = {r["task_id"]: r["category_assigned"].strip().upper() for r in rat}
    first = dict(second)
    for r in log:
        if r["stage"] == "category":
            m = re.match(r"The second rater assigned ([A-Z]{3}); the author had ([A-Z]{3})\.", r["description"])
            if not m or second.get(r["task_id"]) != m.group(1):
                raise SystemExit("an entry on a category of the defect log has a new form")
            first[r["task_id"]] = m.group(2)
    ids = sorted(second)
    put("rating.category_kappa", MU.kappa([first[t] for t in ids], [second[t] for t in ids]),
        "Cohen's kappa of the categories of the two raters; the category of the first author is that of the second rater except "
        "in the entries of the defect log that name both", src + "; reports/v2/second_rater_ratings.csv")
    put("rating.category_agree", len(rat) - cat, "tasks with the same category from both raters", src + "; reports/v2/second_rater_ratings.csv")


def records() -> None:
    """Counts from records of the construction and of the runs that no CSV file holds as a row."""
    # construction stage: survivors that failed the suite when applied directly (one row per task in survivors.md)
    rows = [ln.split("|") for ln in (REP / "v2" / "survivors.md").read_text(encoding="utf-8").splitlines() if re.match(r"\| task\d", ln)]
    rec = {r[1].strip(): tuple(int(x) for x in r[2:6]) for r in rows}  # survivors, string-only, detected on direct run, code
    src = "reports/v2/survivors.md"
    put("construction.survivors_detected_on_direct_run", sum(v[2] for v in rec.values()),
        "construction-stage survivors of the full suites that failed the suite when applied directly, sum of the column of the record", src)
    det_tasks = {t for t, v in rec.items() if v[2] > 0}
    rerun = [r for r in read("r3_fb3/mutation_construction_rerun.csv")
             if r["class"] == "code" and r["patch_ok"] == "1" and r["pytest_rc"] != "0" and r["task"] in det_tasks]
    src2 = "reports/r3_fb3/mutation_construction_rerun.csv; " + src
    how = "rerun of the stored code-changing diffs of the tasks with such a survivor, diffs that apply and do not pass: "
    put("construction.rerun_not_passing", len(rerun), how + "all", src2)
    put("construction.rerun_import_failure", sum(r["pytest_rc"] == "2" for r in rerun), how + "exit code 2, a failure at import", src2)
    put("construction.rerun_failing_test", sum(r["pytest_rc"] == "1" for r in rerun), how + "exit code 1, a failing test", src2)
    put("construction.rerun_signal", sum(r["pytest_rc"] == "-1" for r in rerun), how + "ended by a signal", src2)
    # sensitivity runs on the test excerpt and runs on the public benchmarks: events of the run folders
    def events(pattern: str):
        for f in sorted((ROOT / ".agent_runs").glob(pattern)):
            with open(f, encoding="utf-8") as fh:
                for line in fh:
                    yield json.loads(line)
    calls = failed = failed_gpt = 0
    cost = 0.0
    for arm in ("sens_excerpt80", "sens_excerptfull"):
        for e in events(arm + "/*/events.jsonl"):
            if e.get("event") == "api_call":
                calls += 1
                cost += float(e.get("cost_usd") or 0.0)
            elif e.get("event") == "api_error":
                failed += 1
                failed_gpt += "gpt-oss-120b" in str(e.get("model", "")) or "gpt-oss-120b" in str(e.get("run", ""))
    esrc = ".agent_runs/sens_excerpt80/*/events.jsonl; .agent_runs/sens_excerptfull/*/events.jsonl"
    put("excerpt_runs.calls_with_reply", calls, "calls with a reply in the two arms of the rerun on the test excerpt (api_call events)", esrc)
    put("excerpt_runs.cost_usd", cost, "cost of these calls in USD, sum of the per-call records", esrc)
    put("excerpt_runs.failed_calls", failed, "calls that failed at the provider or the network in the two arms (api_error events)", esrc)
    put("excerpt_runs.failed_calls_gpt-oss-120b", failed_gpt, "of them, calls of gpt-oss-120b", esrc)
    xb = [e for e in events("xb/*/*/events.jsonl") if e.get("event") == "api_call"]
    xsrc = ".agent_runs/xb/*/*/events.jsonl"
    put("public_benchmarks.calls_with_reply", sum(bool(e.get("finish_reason")) for e in xb),
        "calls of the runs on HumanEval and MBPP that returned a reply (api_call events with a finish reason)", xsrc)
    put("public_benchmarks.calls_without_reply", sum(not e.get("finish_reason") for e in xb),
        "calls of these runs that are recorded without a finish reason, which ended at the time limit of the client", xsrc)
    put("public_benchmarks.calls_without_reply_ling30-tiny", sum(not e.get("finish_reason") and "ling" in str(e.get("model", "")).lower() for e in xb),
        "of them, calls of Ling 3.0 Tiny", xsrc)
    # public check during generation: cells whose result differs from the grading, largest count on one task
    per_task: dict[str, int] = {}
    for r in read("r3_fb3/protocol_c16_publiccheck.csv"):
        if r["quantity"].startswith(("public check failed during generation", "public check passed during generation")):
            for task, n in re.findall(r"(task\d+) (\d+)", r["detail"]):
                per_task[task] = per_task.get(task, 0) + int(n)
    put("publiccheck.differs_largest_task", max(per_task.values()), "cells whose public check during generation differs from the public "
        "result in the grading: largest number on one task, from the detail column", "reports/r3_fb3/protocol_c16_publiccheck.csv")
    c14 = {(r["model"], r["prompt"]): int(r["cells"]) for r in read("r3_fb3/protocol_c14_models.csv")}
    core = keyed("r3_fb5/audit_sources_core.csv")
    put("discarded.mistral_small_std_pct", 100 * c14[("mistral-small-32", "std")] / core["den.cells_config"],
        "cells of Mistral Small 3.2 under the standard prompt with a discarded first program, as a share of its cells",
        "reports/r3_fb3/protocol_c14_models.csv; reports/r3_fb5/audit_sources_core.csv")
    with open(REP / "r3_fb3" / "mutant_sample" / "final_classes.json", encoding="utf-8") as f:
        fc = json.load(f)
    settled = [r for r in fc if r["reader1"] != r["reader2"]]
    fsrc = "reports/r3_fb3/mutant_sample/final_classes.json"
    put("sample.settled_private_attribute", sum("private attribute" in r["how"] for r in settled),
        "settled differences in which only the value of a private attribute differs", fsrc)
    put("sample.settled_other", sum("private attribute" not in r["how"] for r in settled), "other settled differences", fsrc)
    # reasoning tokens of the two conference models that report them, per task and run
    per = [int(r["reasoning_tokens"]) / int(r["programs"]) for r in read("r3/r3_runs.csv")
           if r["model"] in ("bridge-gpt56sol", "bridge-sonnet5")]
    by_cfg: dict[tuple[str, str], list[float]] = {}
    for r in read("r3/r3_runs.csv"):
        if r["model"] in ("bridge-gpt56sol", "bridge-sonnet5"):
            by_cfg.setdefault((r["model"], r["prompt"]), []).append(int(r["reasoning_tokens"]) / int(r["programs"]))
    means = [sum(v) / len(v) for v in by_cfg.values()]
    put("reasoning.per_task_min", min(means), "reasoning tokens per task, lowest mean over the runs of a model and prompt, GPT-5.6-sol and Claude Sonnet 5",
        "reports/r3/r3_runs.csv")
    put("reasoning.per_task_max", max(means), "the same, highest mean", "reports/r3/r3_runs.csv")
    put("reasoning.runs", len(per), "runs of the two models", "reports/r3/r3_runs.csv")


def pilot_and_reruns() -> None:
    """Further values of the supplement on the pilot, on the mutation rerun and on the test excerpt."""
    facts = {r["task"]: r for r in read("r3_fb3/mutation_version_facts.csv")}
    rep_ = read("r3_fb3/pilot_repeat.csv")
    changed = lambda t: "1" in (facts[t]["description_changed_rated_to_frozen"], facts[t]["solution_changed_rated_to_frozen"],
                                facts[t]["tests_changed_rated_to_frozen"])  # noqa: E731
    src = "reports/r3_fb3/mutation_version_facts.csv; pilot_repeat.csv"
    lost = [r["task"] for r in rep_ if r["ceiling_old_pilot"] == "1" and r["ceiling_repeat"] == "0"]
    put("pilot.ceiling_not_repeated_changed", sum(changed(t) for t in lost),
        "ceiling tasks of the pilot that not all three models pass in the repeated run and whose files changed after the rating", src)
    kept = [t for t, r in facts.items() if r["kept"] == "1"]
    put("pilot.ceiling_changed", sum(changed(t) for t in kept if facts[t]["pilot_result"] == "ceiling"),
        "kept ceiling tasks of the pilot whose files changed after the rating", src)
    cols = ["pilot_hidden_equals_frozen_deepseek", "pilot_hidden_equals_frozen_mistral", "pilot_hidden_equals_frozen_qwen"]
    put("pilot.unchanged_hidden_differs", sum(not changed(t) and any(facts[t][c] == "0" for c in cols) for t in kept),
        "kept tasks without a changed file whose hidden suite in the pilot differs from the frozen one for a pilot model", src)
    odp = sum(r["category"] == "ODP" for r in facts.values())
    put("pilot.quota_odp", odp // 4, "quota of ceiling tasks of the category ODP, one quarter of its drafted tasks, rounded down", src)
    C = L.load_corpus()
    v2 = [i for i, t in enumerate(C["tasks"]) if C["tset"][t] == "v2"]
    trio = ["deepseek-v4-flash", "mistral-small-32", "qwen3-coder-next"]
    counts = []
    for k in range(5):
        ok = [all(bool(C["G"][(m, "std")]["final_hidden_pass"][k, i]) for m in trio) for i in v2]
        counts.append(sum(ok))
    gsrc = "stored grades of the primary runs"
    how = "v2 tasks that DeepSeek V4 Flash, Mistral Small 3.2 and Qwen3 Coder Next all pass in one repetition, standard prompt, final program: "
    put("pilot.panel_trio_min", min(counts), how + "lowest count over the five repetitions", gsrc)
    put("pilot.panel_trio_max", max(counts), how + "highest count", gsrc)
    put("pilot.panel_trio_min_pct", 100 * min(counts) / len(v2), how + "lowest share in percent", gsrc)
    put("pilot.panel_trio_max_pct", 100 * max(counts) / len(v2), how + "highest share in percent", gsrc)
    # mutation scores with the survivors that fail a test in the rerun counted as detected
    imp = read("r3_fb3/mutation_import_check.csv")
    extra = {"hidden": sum(r["in_hidden_list"] == "1" and r["rc_tests_hidden"] == "1" for r in imp),
             "full": sum(r["in_full_list"] == "1" and r["rc_tests"] == "1" for r in imp)}
    for r in read("r3_fb3/mutation_scores.csv"):
        if r["task_set"] == "v2":
            n = int(r["detected_as_reported"]) + int(r["suspicious"]) + int(r["stored_survivors_with_runner_exit_code_other_than_0_and_1"]) + extra[r["suite"]]
            put(f"mut.v2.{r['suite']}.score_with_rerun_failures", n / int(r["total"]), "score with the suspicious mutants, the survivors with an execution "
                "problem and the stored survivors that fail a test in the rerun counted as detected", "reports/r3_fb3/mutation_scores.csv; mutation_import_check.csv")
    # public test functions of the v2 tasks that the first 80 lines of the file show in full
    total = shown = 0
    for i in v2:
        for f in sorted((ROOT / "tasks" / "python" / C["tasks"][i] / "tests_public").glob("*.py")):
            for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                    total += 1
                    shown += node.end_lineno <= 80
    tsrc = "tasks/python/<task>/tests_public/*.py of the v2 tasks"
    put("excerpt.public_test_functions_v2", total, "public test functions of the v2 tasks", tsrc)
    put("excerpt.public_test_functions_v2_in_full", shown, "of them, functions that end within the first 80 lines of their file", tsrc)


def bound_above(x: float, nd: int) -> float:
    """Smallest number with nd decimals that is larger than x: the bound of a text that says "below" or "less than"."""
    q = Decimal(1).scaleb(-nd)
    return float((Decimal(repr(float(x))) / q).to_integral_value(rounding=ROUND_FLOOR) * q + q)


def nearest_hundred(x: float) -> int:
    """x at the nearest hundred, halves away from zero."""
    return int(Decimal(repr(float(x))).quantize(Decimal("1E2"), rounding=ROUND_HALF_UP))


def words_and_bounds() -> None:
    """Values that the text gives in words, as a bound or as an approximate number, and counts that it gives in words.

    The audit compares a printed number with a source after one rounding. These rows bring a stored value
    into the form of the text: a share in thirds, a ratio as the whole number below it, a value at the
    nearest hundred, and the nearest bound above a value. Each row names the value it starts from. The
    function runs after the other functions and reads their rows."""
    got = {r[0]: float(r[1]) for r in ROWS}
    # approximate values at the nearest hundred
    for end in ("min", "max"):
        put(f"reasoning.per_task_{end}_nearest_hundred", nearest_hundred(got[f"reasoning.per_task_{end}"]),
            f"the value of the key reasoning.per_task_{end} at the nearest hundred, for a number that the text gives as approximate", "reports/r3/r3_runs.csv")
    # bounds
    row = next(r for r in read("r3_fb6/pubfail_numbers.csv") if r["key"] == "weights_max_diff")
    put("pubfail.weights_max_diff_bound", bound_above(float(row["value_unrounded"]), 2),
        "smallest number with two decimals that is larger than the largest difference between the shares with weights 1/pi and with one "
        "common weight (key weights_max_diff), in points", "reports/r3_fb6/pubfail_numbers.csv")
    c15 = [r for r in read("r3_fb3/protocol_c15_summary.csv") if r["prompt"] == "standard" and r["rule"] in ("R2", "R3")]
    if len(c15) != 2:
        raise SystemExit("rules R2 and R3 not found in protocol_c15_summary.csv")
    pooled = max(abs(float(r["change_pp"])) for r in c15)
    csrc = "reports/r3_fb3/protocol_c15_summary.csv"
    put("second.other_rules_pooled_change_max", pooled, "largest absolute change of the pass rate of the panel under the rules R2 and R3 for the "
        "second program, standard prompt, in points", csrc)
    put("second.other_rules_pooled_change_bound", bound_above(pooled, 1), "smallest number with one decimal that is larger than that change", csrc)
    ratio = got["itemvar.large_ratio_v2_v1"]
    put("itemvar.large_ratio_v2_v1_whole_below", math.ceil(ratio) - 1, "largest whole number below the ratio of the key itemvar.large_ratio_v2_v1, "
        "for a text that says more than", "reports/r3_itemvar/item_variance.csv")
    # shares in thirds
    put("conference.tasks_solved_in_all_runs_in_thirds", 3 * got["conference.tasks_solved_in_all_runs"] / got["conference.tasks"],
        "three times the share of the tasks whose final program passes the hidden tests in every run of the conference study", "reports/r2_repair_audit.csv")
    rules = read("r3_fb3/reqmap_rules.csv")
    hidden = sum(r["hidden"] == "yes" for r in rules)
    rsrc = "reports/r3_fb3/reqmap_rules.csv"
    put("reqmap.all.rules", len(rules), "rules of the sampled tasks of both sets", rsrc)
    put("reqmap.all.hidden_pct", 100 * hidden / len(rules), "share of these rules that a hidden test checks, both sets pooled", rsrc)
    put("reqmap.all.hidden_in_thirds", 3 * hidden / len(rules), "three times that share", rsrc)
    # panel models whose corrected test of the prompt comparison is not the same under the three rules
    changed: dict[str, set[str]] = {}
    for r in read("r3_fb5/quality_values.csv"):
        m = re.match(r"^(.*): panel models whose Holm decision differs between rule A and rule [BC]$", r["quantity"])
        if m:
            changed.setdefault(m.group(1), set()).update(x.strip() for x in r["new_rounded"].split(",") if x.strip() != "none")
    names = {"logical lines": "logical_lines", "mean complexity": "mean_complexity", "style, no whitespace codes": "style_no_whitespace_codes"}
    if set(changed) != set(names):
        raise SystemExit("the rows on the three rules in quality_values.csv have a new form")
    for lab, key in names.items():
        put(f"rq2.rules.models_with_changed_decision.{key}", len(changed[lab]), "panel models whose Holm decision at 0.05 under rule B or under rule C "
            f"differs from that under rule A, {lab}, corrected measurement: " + ("; ".join(sorted(changed[lab])) or "none"), "reports/r3_fb5/quality_values.csv")
    # Semgrep findings of the highest severity: tasks on which they fall (panel, standard prompt, programs that parse and hold code)
    panel = {m["slug"] for m in L.load_panel() if m["arm"] == "panel"}
    per_task: Counter = Counter()
    with open(OUT / "quality_corrected.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["model"] in panel and r["prompt"] == "std" and r["parses"] == "1" and r["holds_code"] == "1" and int(r["semgrep_error"] or 0):
                per_task[r["task"]] += int(r["semgrep_error"])
    qsrc = "reports/r3_fb5/quality_corrected.csv"
    put("scan.semgrep_error_findings_panel_std", sum(per_task.values()), "Semgrep findings of the highest severity, panel, standard prompt, programs that parse and hold code", qsrc)
    put("scan.semgrep_error_tasks_panel_std", len(per_task), "tasks on which these findings fall: " + "; ".join(sorted(per_task)), qsrc)
    # third pass of the review of the reference solutions
    facts = read("r3_fb3/mutation_version_facts.csv")
    third = [r for r in facts if r["kept"] == "1" and r["solution_changed_rated_to_frozen"] == "1" and r["category"] in ("CAT", "DBS", "CCA")]
    put("review.third_pass_tasks", len(third), "kept v2 tasks of the categories CAT, DBS and CCA whose reference solution differs between the rated and the "
        "frozen version", "reports/r3_fb3/mutation_version_facts.csv")
    # calls of the conference study that ended without a reply, from the stored table of scripts/ext/fb8_call_failures.py
    r2 = [r for r in read("r3_fb8/call_failures_other_runs.csv") if r["study"] == "conference"]
    if len(r2) != int(got["conference.runs"]):
        raise SystemExit(f"{len(r2)} runs of the conference study in call_failures_other_runs.csv, {int(got['conference.runs'])} expected")
    put("conference.calls_without_reply", sum(int(r["calls_failed"]) for r in r2), "calls of the conference study that failed at the provider or on "
        "the network without a reply (api_error events of its runs)", "reports/r3_fb8/call_failures_other_runs.csv")
    # published tasks whose reference solution imports a module from outside the standard library
    C = L.load_corpus()
    outside = {}
    for t in C["tasks"]:
        if C["tset"][t] != "v1":
            continue
        src_dir = ROOT / "tasks" / "python" / t / "src"
        local = {p.stem for p in src_dir.glob("*.py")}
        mods = set()
        for p in sorted(src_dir.glob("*.py")):
            for node in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Import):
                    mods |= {a.name.split(".")[0] for a in node.names}
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    mods.add(node.module.split(".")[0])
        extra = sorted(mods - set(sys.stdlib_module_names) - local)
        if extra:
            outside[t] = extra
    put("tasks.v1.reference_imports_outside_standard_library", len(outside), "v1 tasks whose reference solution imports a module that is not part of the "
        "standard library of the Python version in use: " + ("; ".join(f"{t} ({', '.join(v)})" for t, v in sorted(outside.items())) or "none"),
        "tasks/python/<task>/src/*.py of the v1 tasks")


def descriptions_as_sent() -> None:
    """The description of a task as the agent sends it, against the value that a YAML reader gives.

    `read_task` in scripts/agents/openrouter_agent.py does not decode `task.yaml`. It sends the raw text of the
    file from the first `description:` to the end of the file, without the white space at both ends. This
    function calls `read_task` and counts three things over the tasks. Each count is given for all tasks
    (`all`), for the tasks with a number below 200 (`below_200`) and for the tasks from 200 on (`from_200`).

      with_escape           the raw text is a quoted YAML scalar that holds an escape sequence, which a YAML
                            reader replaces by another character: a backslash sequence in a double-quoted
                            scalar, or a doubled single quote in a single-quoted scalar. Plain scalars and
                            block scalars have no escape sequences, so they are never counted.
      with_following_field  at least one further field of the file follows the description, so the line of
                            that field is sent as part of the description. A field is a line that starts in
                            the first column with a name and a colon. For a file that is valid YAML the
                            fields found in this way must be the keys that follow `description` in the
                            mapping, or the script stops.
      invalid_yaml          `yaml.safe_load` raises an error on the file or does not return a mapping.

    The rows `style.*` say how the description is written (double-quoted, single-quoted, block scalar or
    plain). The rows `following_field.<name>` name the fields that follow and count the tasks."""
    C = L.load_corpus()
    field = re.compile(r"^([A-Za-z_][\w-]*):(?:\s|$)", re.M)
    groups: dict[str, Counter] = {g: Counter() for g in ("all", "below_200", "from_200")}
    for t in C["tasks"]:
        tdir = ROOT / "tasks" / "python" / t
        raw = read_task(tdir)[1]
        if not raw:
            raise SystemExit(f"{t}: no description found")
        c = Counter(tasks=1)
        if raw[0] == '"':
            c["style.double_quoted"] = 1
            i, n = 1, 0
            while i < len(raw) and raw[i] != '"':
                if raw[i] == "\\":
                    n, i = n + 1, i + 1
                i += 1
            c["with_escape"] = c["with_escape.double_quoted"] = int(n > 0)
        elif raw[0] == "'":
            c["style.single_quoted"] = 1
            i, n = 1, 0
            while i < len(raw):
                if raw[i] == "'":
                    if raw[i + 1:i + 2] != "'":
                        break
                    n, i = n + 1, i + 1
                i += 1
            c["with_escape"] = c["with_escape.single_quoted"] = int(n > 0)
        elif raw[0] in "|>":
            c["style.block_scalar"] = 1
        else:
            c["style.plain"] = 1
        after = field.findall(raw)
        c["with_following_field"] = int(bool(after))
        for name in set(after):
            c[f"following_field.{name}"] = 1
        try:
            doc = yaml.safe_load((tdir / "task.yaml").read_text(encoding="utf-8"))
            valid = isinstance(doc, dict)
        except yaml.YAMLError:
            valid = False
        c["invalid_yaml"] = int(not valid)
        if valid:
            keys = list(doc)
            if keys[keys.index("description") + 1:] != after:
                raise SystemExit(f"{t}: the fields after the description differ between the raw text and the mapping")
        number = int(re.sub(r"\D", "", t))
        for g in ("all", "below_200" if number < 200 else "from_200"):
            groups[g] += c
    what = {"tasks": "tasks", "with_escape": "tasks whose raw description is a quoted scalar with an escape sequence that a YAML reader decodes",
            "with_escape.double_quoted": "of them, double-quoted scalars with a backslash sequence",
            "with_escape.single_quoted": "of them, single-quoted scalars with a doubled single quote",
            "with_following_field": "tasks in which a further field of the file follows the description and is sent with it",
            "invalid_yaml": "tasks whose task.yaml is not valid YAML (yaml.safe_load fails or returns no mapping)",
            "style.double_quoted": "tasks whose description is written as a double-quoted scalar, so the quotes are sent",
            "style.single_quoted": "tasks whose description is written as a single-quoted scalar, so the quotes are sent",
            "style.block_scalar": "tasks whose description is written as a block scalar, so its indicator and its indentation are sent",
            "style.plain": "tasks whose description is written as a plain scalar"}
    names = sorted({k for g in groups.values() for k in g if k.startswith("following_field.")})
    label = {"all": "all tasks", "below_200": "tasks with a number below 200", "from_200": "tasks with a number from 200 on"}
    src = "tasks/python/<task>/task.yaml; read_task of scripts/agents/openrouter_agent.py"
    for g, cnt in groups.items():
        for k, text in what.items():
            put(f"desc_sent.{g}.{k}", cnt[k], f"{text}, {label[g]}", src)
        for k in names:
            put(f"desc_sent.{g}.{k}", cnt[k], f"tasks in which the field `{k.split('.', 1)[1]}` follows the description, {label[g]}", src)


def pilot_first_runs() -> None:
    """Tasks of the pilot that were run again after a first run without a program, by the kind of the failure.

    The counts come from the stored table reports/r3_fb8/call_failures_other_runs.csv, which
    scripts/ext/fb8_call_failures.py wrote from the event records of the pilot runs. The pilot runs are not
    part of the results package, so this script does not read them. A task counts if its first call ended
    with an `api_error` event and a later call of the task returned a reply (`api_call` event). The kind is
    the error type of the first event."""
    rows = [r for r in read("r3_fb8/call_failures_other_runs.csv") if r["study"] == "pilot"]
    models = sorted(json.loads((REP / "v2" / "pilot.json").read_text(encoding="utf-8")))
    if sorted(r["run"] for r in rows) != sorted("r3-pilot-" + m.replace("/", "__") for m in models):
        raise SystemExit("call_failures_other_runs.csv does not hold exactly the pilot runs of the models in reports/v2/pilot.json")
    total = {k: sum(int(r[k]) for r in rows) for k in ("tasks_run_again", "connection_error", "timeout", "other_error")}
    src = "reports/r3_fb8/call_failures_other_runs.csv; reports/v2/pilot.json"
    how = "tasks of the pilot whose first call failed without a reply and that were run again: "
    put("pilot.rerun.tasks", total["tasks_run_again"], how + "all", src)
    put("pilot.rerun.models", sum(int(r["tasks_run_again"]) > 0 for r in rows), "pilot models with such a task", src)
    put("pilot.rerun.first_run_connection_error", total["connection_error"], how + "first call ended with a connection error (APIConnectionError)", src)
    put("pilot.rerun.first_run_timeout", total["timeout"], how + "first call ended at the time limit of the client (APITimeoutError)", src)
    put("pilot.rerun.first_run_other_error", total["other_error"], how + "first call ended with another error", src)


def conference_rerun_pairs() -> None:
    """Pairs of repetitions of one configuration of the conference models, by the time between them.

    A configuration is a conference model under one prompt. Its five repetitions give ten pairs. The time
    of a repetition is taken in three ways from reports/r3_fb5/stability_c14_timing.csv: its first call, its
    median call and its last call. A pair counts if the two times lie less than 24 hours apart. The table
    stores hours with three decimals, so the script stops if a pair lies within 0.002 hours of 24."""
    rows = [r for r in read("r3_fb5/stability_c14_timing.csv") if r["family"] == "conference"]
    cfg: dict[tuple[str, str], list[dict]] = {}
    for r in rows:
        cfg.setdefault((r["model"], r["prompt"]), []).append(r)
    cols = {"first_call": "first_call_hours_since_first_call_of_model", "median_call": "median_call_hours_since_first_call_of_model",
            "last_call": "last_call_hours_since_first_call_of_model"}
    n, below = 0, Counter()
    for v in cfg.values():
        if len(v) != 5:
            raise SystemExit("a configuration of the conference models does not have five repetitions")
        for a, b in combinations(v, 2):
            n += 1
            for k, col in cols.items():
                d = abs(float(a[col]) - float(b[col]))
                if abs(d - 24.0) < 0.002:
                    raise SystemExit("a pair lies within 0.002 hours of 24 hours; the stored table cannot settle it")
                below[k] += d < 24.0
    stored = sum(int(r["pairs_of_repetitions_less_than_24_hours_apart_of_10"]) for r in read("r3_fb5/stability_c14_configurations.csv") if r["family"] == "conference")
    if stored != below["median_call"]:
        raise SystemExit("the count by the median call differs from stability_c14_configurations.csv")
    src = "reports/r3_fb5/stability_c14_timing.csv"
    put("bridge.pairs_of_repetitions", n, "pairs of repetitions of one configuration, conference models (ten per model and prompt)", src)
    for k in cols:
        put(f"bridge.pairs_less_than_24_hours_apart.{k}", below[k], f"of them, pairs whose two repetitions lie less than 24 hours apart, by the {k.replace('_', ' ')} "
            "of a repetition", src)


def spans_without_answer() -> None:
    """Longest span without an answered call on each day of the primary runs.

    An answered call is an `api_call` event of the 260 primary runs, which is a call that returned a
    response. The times are the time stamps of these events in UTC. The days are the UTC dates from the
    first to the last answered call, numbered from 1. For a day, the span is the longest time within the
    day in which no call was answered. The day is cut at the first and at the last answered call of the
    runs, so the time before the first call and after the last call does not count. No calendar date is
    written."""
    times = []
    for run in primary_runs():
        with open(run / "events.jsonl", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    e = json.loads(line)
                    if e.get("event") == "api_call":
                        times.append(L.epoch_s(e["ts"]))
    times.sort()
    t0, t1 = times[0], times[-1]
    day0 = datetime.fromtimestamp(t0, tz=timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    src = ".agent_runs/r3-*/events.jsonl of the 260 primary runs"
    arr = np.array(times)
    gaps = np.diff(arr)
    put("runs.answered_calls", len(times), "answered calls of the primary runs (api_call events)", src)
    put("runs.longest_span_without_answered_call_hours", float(gaps.max()) / 3600, "longest time between two consecutive answered calls of the primary runs, in hours", src)
    put("runs.longest_span_start_hours_since_first_call", float(arr[int(gaps.argmax())] - t0) / 3600, "start of that span, in hours since the first answered call", src)
    k = 0
    while True:
        lo_day = (day0 + timedelta(days=k)).timestamp()
        if lo_day > t1:
            break
        lo, hi = max(lo_day, t0), min(lo_day + 86400.0, t1)
        inside = arr[(arr >= lo) & (arr <= hi)]
        pts = np.concatenate([[lo], inside, [hi]])
        d = np.diff(pts)
        k += 1
        put(f"runs.day{k}.hours_with_runs", (hi - lo) / 3600, f"day {k} of the primary runs (UTC date), hours of the day between the first and the last answered call of the runs", src)
        put(f"runs.day{k}.answered_calls", len(inside), f"answered calls on day {k}", src)
        put(f"runs.day{k}.longest_span_without_answered_call_hours", float(d.max()) / 3600, f"longest span without an answered call on day {k}, in hours", src)
        put(f"runs.day{k}.longest_span_without_answered_call_minutes", float(d.max()) / 60, "the same span in minutes", src)
        put(f"runs.day{k}.longest_span_start_hour_of_day_utc", float(pts[int(d.argmax())] - lo_day) / 3600, f"start of that span, in hours since the start of day {k} (UTC)", src)
    put("runs.days", k, "UTC dates from the first to the last answered call of the primary runs", src)


def main() -> None:
    records()
    pilot_and_reruns()
    regrade()
    deviations()
    ranks_and_runs()
    checks()
    mutation_scores()
    section3()
    words_and_bounds()
    descriptions_as_sent()
    pilot_first_runs()
    conference_rerun_pairs()
    spans_without_answer()
    keys = [r[0] for r in ROWS]
    if len(set(keys)) != len(keys):
        raise SystemExit("a key occurs twice")
    with open(OUT / "audit_sources_text.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["key", "value", "how", "inputs"])
        w.writerows(ROWS)
    print(f"{len(ROWS)} values written to reports/r3_fb5/audit_sources_text.csv")


if __name__ == "__main__":
    main()
