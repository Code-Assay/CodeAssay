#!/usr/bin/env python3
"""Sources for the numerical audit: grading in a container and the strengthened hidden suite (H+).

The reports reports/r3_hplus/container.md and hplus.md give most of their values as text. This script
computes the same values again from the stored grades and from the result tables of the container, with
the functions, the seed and the number of draws of scripts/ext/hp_stats.py, and writes them unrounded to
CSV files, so that every claim of scripts/ext/fb5_audit.py can name a file, a row and a column. It adds
no analysis and changes no file under reports/r3_hplus.

Reads   the stored grades of the 260 primary runs under .agent_runs (scripts/ext/fb3_protocol_load.py),
        reports/r3_hplus/container_tests_hidden.csv, container_hplus.csv, container_hplus_a.csv,
        container_hplus_b.csv, container_differences.csv, container_reasons.csv, rules.csv,
        test_lists.csv, removed_tests.csv, mutants.csv, screen.csv, author_check/sheet.csv,
        the folders plan, fixes, second_reading and second_reading_screen of reports/r3_hplus,
        reports/r3_fb3/reqmap_rules.csv, and the folder names under suites/hplus.
Writes  reports/r3_fb5/audit_sources_hplus.csv (key, value, how, inputs, seed, draws, level),
        reports/r3_fb5/audit_hplus_rates.csv (one row per model and prompt, unrounded).
        No timestamp is written, so a second run on the same data gives the same bytes.

Run from the repository root (about a minute):

    .venv/bin/python scripts/ext/audit_sources_hplus.py
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext import fb3_protocol_load as L  # noqa: E402
from ext import hp_stats as H  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HP = ROOT / "reports" / "r3_hplus"
OUT = ROOT / "reports" / "r3_fb5"
REASONS = {"scheduling or timing race": "race", "time zone": "time_zone", "time limit in a test": "time_limit",
           "file system (path layout)": "file_system", "other (random choice in the program)": "random_choice",
           "not determined": "not_determined"}

ROWS: list[list] = []


def put(key: str, value, how: str, inputs: str, seed="", draws="", level="") -> None:
    ROWS.append([key, repr(float(value)) if isinstance(value, (float, np.floating)) else str(int(value)), how, inputs,
                 seed, draws, level])


def read(name: str) -> list[dict]:
    with open(HP / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def discordant(a: dict, b: dict, ms: list[str]) -> int:
    """Pairs of models that the two sets of pass rates order in opposite ways."""
    n = 0
    for i, x in enumerate(ms):
        for y in ms[i + 1:]:
            n += (a[x] - a[y]) * (b[x] - b[y]) < 0
    return n


def container(C: dict) -> dict:
    src = "reports/r3_hplus/container_tests_hidden.csv; stored grades of the primary runs"
    res = H.read_results("container_tests_hidden.csv")
    models = C["models"]
    slugs = [m["slug"] for m in models]
    panel = [m["slug"] for m in models if m["arm"] == "panel"]
    ch = H.cell_array(C, res)
    put("cont.programs", len(res), "distinct final programs graded on the hidden tests in the container", src)
    put("cont.timeouts", sum(r["timeout"] == "True" for r in res.values()), "of them, programs that reached the time limit in the container", src)
    first = [r for r in res.values() if r["stored_first"] in ("True", "False") and r["passed"] != r["stored_first"]]
    second = [r for r in res.values() if r["stored_second"] in ("True", "False") and r["passed"] != r["stored_second"]]
    both = [r for r in res.values() if r["stored_first"] in ("True", "False") and r["stored_first"] == r["stored_second"]
            and r["passed"] != r["stored_first"]]
    put("cont.differ_first", len(first), "programs whose container grade differs from the stored first grading", src)
    put("cont.differ_second", len(second), "programs whose container grade differs from the stored second grading", src)
    put("cont.differ_both", len(both), "programs whose container grade differs from both stored gradings, which agree", src)
    put("cont.differ_both_pass", sum(r["passed"] == "True" for r in both), "of them, programs that pass in the container", src)
    put("cont.differ_both_fail", sum(r["passed"] == "False" for r in both), "of them, programs that fail in the container", src)
    by_task = Counter(r["task"] for r in both)
    put("cont.differ_both_tasks", len(by_task), "tasks of the programs that differ from both stored gradings", src)
    put("cont.differ_both_largest_task", max(by_task.values()), "largest number of these programs in one task", src)
    diff = read("container_differences.csv")
    put("cont.differ_any", len(diff), "programs whose container grade differs from a stored grading", "reports/r3_hplus/container_differences.csv")
    put("cont.differ_any_tasks", len({r["task"] for r in diff}), "tasks of these programs", "reports/r3_hplus/container_differences.csv")
    st, co = {p: {} for p in L.PROMPTS}, {p: {} for p in L.PROMPTS}
    rows, cells = [], 0
    for m in models:
        for p in L.PROMPTS:
            g = C["G"][(m["slug"], p)]
            a, b = H.rate(g["final_hidden_pass"]), H.rate(ch[(m["slug"], p)])
            st[p][m["slug"]], co[p][m["slug"]] = a, b
            n = int((g["final_hidden_pass"] != ch[(m["slug"], p)]).sum())
            cells += n
            rows.append([m["slug"], m["arm"], p, repr(a), repr(b), repr(b - a), repr(abs(b - a)), n])
    put("cont.cells_differ", cells, "cells whose container grade differs from the stored first grade, 26 models and both prompts", src)
    put("cont.max_change", max(float(r[6]) for r in rows),
        "largest absolute change of a pass rate of a model and prompt, container grade in place of the stored first grade", src)
    put("cont.max_change_panel", max(float(r[6]) for r in rows if r[1] == "panel"), "the same for the panel models", src)
    for p in L.PROMPTS:
        for name, ms in (("panel", panel), ("all", slugs)):
            put(f"cont.tau.{p}.{name}", L.kendall_b([st[p][s] for s in ms], [co[p][s] for s in ms]),
                f"Kendall tau-b between the stored and the container pass rates, prompt {p}, {len(ms)} models", src)
            put(f"cont.same_order.{p}.{name}", int(H.order(st[p], ms) == H.order(co[p], ms)),
                f"1 if the order of the {len(ms)} models is the same under both grades, prompt {p}", src)
            put(f"cont.discordant_pairs.{p}.{name}", discordant(st[p], co[p], ms),
                f"pairs of models in opposite order under the two grades, prompt {p}, {len(ms)} models", src)
    for p in L.PROMPTS:
        put(f"cont.panel_mean.{p}.stored", float(np.mean([st[p][s] for s in panel])), f"mean pass rate of the panel, stored grade, prompt {p}", src)
        put(f"cont.panel_mean.{p}.container", float(np.mean([co[p][s] for s in panel])), f"mean pass rate of the panel, container grade, prompt {p}", src)
    rs = read("container_reasons.csv")
    rsrc = "reports/r3_hplus/container_reasons.csv"
    for group, slug in REASONS.items():
        sel = [r for r in rs if r["reason_group"] == group]
        put(f"reasons.{slug}.programs", len(sel), f"programs with the reason group: {group}", rsrc)
        put(f"reasons.{slug}.tasks", len({r["task"] for r in sel}), f"tasks of the programs with the reason group: {group}", rsrc)
    known = [r for r in rs if r["reason_group"] in REASONS]
    put("reasons.total.programs", len(rs), "programs with a reason", rsrc)
    put("reasons.total.tasks", len({r["task"] for r in rs}), "tasks of these programs", rsrc)
    put("reasons.unknown_group", len(rs) - len(known), "programs whose reason group is none of the six groups", rsrc)
    race = Counter(r["task"] for r in rs if r["reason_group"] == "scheduling or timing race")
    put("reasons.race.largest_task", max(race.values()), "largest number of programs with a race in one task", rsrc)
    return ch


def suite() -> None:
    rules = read("rules.csv")
    src = "reports/r3_hplus/rules.csv"
    audit = list(csv.DictReader(open(ROOT / "reports" / "r3_fb3" / "reqmap_rules.csv", newline="", encoding="utf-8")))
    audit_tasks = {r["task"] for r in audit}
    tasks = {r["task"] for r in rules}
    put("suite.tasks", len(tasks), "tasks with a rule list", src)
    put("suite.tasks_audit", len(audit_tasks & tasks), "of them, tasks of the earlier audit", src + "; reports/r3_fb3/reqmap_rules.csv")
    put("suite.tasks_other", len(tasks - audit_tasks), "of them, tasks with a new rule list", src + "; reports/r3_fb3/reqmap_rules.csv")
    in_audit = [r for r in rules if r["task"] in audit_tasks]
    put("suite.rules_audit_tasks", len(in_audit), "rules of the tasks of the earlier audit", src)
    put("suite.rules_other_tasks", len(rules) - len(in_audit), "rules of the tasks with a new rule list", src)
    old = {(r["task"], r["rule"]): (r["hidden"], r["public"]) for r in audit}
    put("suite.audit_marks_differ", sum(old.get((r["task"], r["rule"])) != (r["hidden"], r["public"]) for r in in_audit),
        "of them, rules whose marks for the hidden and the public suite differ from the earlier audit", src + "; reports/r3_fb3/reqmap_rules.csv")
    for s in ("all", "v1", "v2"):
        rs = [r for r in rules if s == "all" or r["set"] == s]
        h = sum(r["hidden"] == "yes" for r in rs)
        hp = sum(r["hplus"] == "yes" for r in rs)
        put(f"suite.rules.{s}", len(rs), f"rules, task set {s}", src)
        put(f"suite.hidden.{s}", h, f"rules checked by a hidden test, task set {s}", src)
        put(f"suite.hidden_pct.{s}", 100 * h / len(rs), f"share of the rules checked by a hidden test, task set {s}", src)
        put(f"suite.hplus.{s}", hp, f"rules checked under H+, task set {s}", src)
        put(f"suite.hplus_pct.{s}", 100 * hp / len(rs), f"share of the rules checked under H+, task set {s}", src)
    not_hidden = [r for r in rules if r["hidden"] != "yes"]
    put("suite.not_hidden", len(not_hidden), "rules that no hidden test checks", src)
    put("suite.public_only", sum(r["public"] == "yes" for r in not_hidden), "of them, rules checked by a public test", src)
    put("suite.no_test", sum(r["public"] != "yes" for r in not_hidden), "of them, rules checked by no test", src)
    none = [r for r in not_hidden if r["action"] == "none"]
    put("suite.none.all", len(none), "rules without a hidden check that got no added test", src)
    for reason in ("time_limit", "no_input", "two_readings"):
        put(f"suite.none.{reason}", sum(r["reason"] == reason for r in none), f"of them, rules with the reason {reason}", src)
    ref = 0
    for f in sorted((HP / "plan").glob("*.csv")):
        with open(f, newline="", encoding="utf-8") as fh:
            ref += sum(1 for r in csv.DictReader(fh) if r["action"] == "none" and (r.get("note") or "").startswith("reference:"))
    put("suite.none.no_input_reference", ref, "rules without an added test that the reference solution does not follow", "reports/r3_hplus/plan/*.csv")
    removed = read("removed_tests.csv")
    by_rule = {(r["task"], r["rule"]): r for r in rules}
    after = sum(1 for r in removed if by_rule.get((r["task"], r["rule"]), {}).get("reason") == "two_readings"
                and by_rule[(r["task"], r["rule"])]["action"] == "none")
    two = sum(r["reason"] == "two_readings" for r in none)
    put("suite.none.two_readings_after_readings", after, "rules with the reason two_readings whose added test was removed after a reading",
        src + "; reports/r3_hplus/removed_tests.csv")
    put("suite.none.two_readings_construction", two - after, "rules with the reason two_readings that never had an added test in the final log",
        src + "; reports/r3_hplus/removed_tests.csv")
    with_test = [r for r in rules if r["action"] == "test"]
    put("suite.rules_with_test", len(with_test), "rules with an added test", src)
    put("suite.rules_with_test_executed", sum(r["basis"] == "executed" for r in with_test), "of them, rules with a variant that was executed", src)
    put("suite.rules_with_test_read", sum(r["basis"] != "executed" for r in with_test), "of them, rules that were mapped by reading", src)
    tl = read("test_lists.csv")
    tsrc = "reports/r3_hplus/test_lists.csv"
    put("suite.added_tests", len(tl), "added tests", tsrc)
    put("suite.added_tests.v1", sum(r["set"] == "v1" for r in tl), "added tests in v1 tasks", tsrc)
    put("suite.added_tests.v2", sum(r["set"] == "v2" for r in tl), "added tests in v2 tasks", tsrc)
    put("suite.tasks_with_tests", len({r["task"] for r in tl}), "tasks with an added test", tsrc)
    put("suite.tasks_without_tests", len(tasks) - len({r["task"] for r in tl}), "tasks without an added test", src + "; " + tsrc)
    put("suite.tests_annotation_only", sum(r["annotation_only"] == "yes" for r in tl), "added tests whose rule is only a return annotation", tsrc)
    put("suite.tests_scheduling_or_wait", sum(r["scheduling_or_wait"] == "yes" for r in tl), "added tests that use a thread, a sleep, a timeout or a wait", tsrc)
    # readings
    verdicts = Counter()
    for f in sorted((HP / "second_reading").glob("*.csv")):
        with open(f, newline="", encoding="utf-8") as fh:
            verdicts.update(r["verdict"] for r in csv.DictReader(fh))
    ssrc = "reports/r3_hplus/second_reading/*.csv"
    put("reading.tests", sum(verdicts.values()), "added tests read a second time", ssrc)
    put("reading.not_stated", verdicts["not_stated"], "of them, tests with the verdict not_stated", ssrc)
    put("reading.unclear", verdicts["unclear"], "of them, tests with the verdict unclear", ssrc)
    put("reading.flagged", verdicts["not_stated"] + verdicts["unclear"], "of them, tests with one of the two verdicts", ssrc)
    fixes = {"F": [], "G": []}
    for f in sorted((HP / "fixes").glob("*.csv")):
        with open(f, newline="", encoding="utf-8") as fh:
            fixes[f.name[0]] += list(csv.DictReader(fh))
    fsrc = "reports/r3_hplus/fixes/*.csv"
    flagged = [r for r in fixes["F"] if r["second_reading"] in ("unclear", "not_stated")]
    put("reading.narrowed", sum(r["decision"] == "narrowed" for r in flagged), "flagged tests of the second reading that were narrowed", fsrc)
    put("reading.removed", sum(r["decision"] == "removed" for r in flagged), "flagged tests of the second reading that were removed", fsrc)
    put("reading.narrowed_not_flagged", sum(r["decision"] == "narrowed" and r["second_reading"] == "stated" for r in fixes["F"]),
        "tests with the verdict stated that were narrowed with a flagged test", fsrc)
    put("screen.removed", sum(r["decision"] == "removed" for r in fixes["G"]), "tests removed after the screen on stored programs", fsrc)
    put("screen.narrowed", sum(r["decision"] == "narrowed" for r in fixes["G"]), "tests narrowed after the screen on stored programs", fsrc)
    put("fixes.narrowed", sum(r["decision"] == "narrowed" for k in fixes for r in fixes[k]), "tests narrowed in all", fsrc)
    put("fixes.narrowed_not_flagged", sum(r["decision"] == "narrowed" and r["second_reading"] == "stated" for k in fixes for r in fixes[k]),
        "of them, tests that were narrowed without a flag of their own", fsrc)
    again = Counter()
    for f in sorted((HP / "second_reading_screen").glob("*.csv")):
        with open(f, newline="", encoding="utf-8") as fh:
            again.update(r["verdict"] for r in csv.DictReader(fh))
    put("screen.tests_read", sum(again.values()), "added tests read again after the screen", "reports/r3_hplus/second_reading_screen/*.csv")
    put("screen.flagged", again["not_stated"] + again["unclear"], "of them, tests with the verdict not_stated or unclear",
        "reports/r3_hplus/second_reading_screen/*.csv")
    put("reading.flagged_all", verdicts["not_stated"] + verdicts["unclear"] + again["not_stated"] + again["unclear"],
        "tests flagged in the second reading or in the reading after the screen", ssrc + "; reports/r3_hplus/second_reading_screen/*.csv")
    put("fixes.removed", sum(r["decision"] == "removed" for k in fixes for r in fixes[k]), "tests removed in all", fsrc)
    put("fixes.removed_log", len(removed), "rows of the log of removed tests", "reports/r3_hplus/removed_tests.csv")
    # author check
    sheet = list(csv.DictReader(open(HP / "author_check" / "sheet.csv", newline="", encoding="utf-8")))
    asrc = "reports/r3_hplus/author_check/sheet.csv"
    put("author.tests", len(sheet), "added tests in the sheet of the check by an author", asrc)
    put("author.v1", sum(r["set"] == "v1" for r in sheet), "of them, tests of v1 tasks", asrc)
    put("author.v2", sum(r["set"] == "v2" for r in sheet), "of them, tests of v2 tasks", asrc)
    put("author.stated", sum(r["verdict"] == "stated" for r in sheet), "of them, tests with the verdict stated", asrc)
    put("author.upper_share_pct", 100 * (1 - 0.05 ** (1 / len(sheet))),
        "upper limit of a one-sided 95% interval for the share of flagged tests when none of the sampled tests is flagged, 1 - 0.05^(1/n)", asrc)
    # mutants
    mu = read("mutants.csv")
    msrc = "reports/r3_hplus/mutants.csv"
    ok = [r for r in mu if r["applied"] == "yes" and r["hidden_exit"] == "0"]
    det = [r for r in ok if r["detected_by_added_tests"] == "yes"]
    put("mut.all", len(mu), "stored surviving mutants of the hidden suites that were run against the added tests", msrc)
    put("mut.tasks", len({r["task"] for r in mu}), "tasks of these mutants", msrc)
    put("mut.hidden_not_passed", sum(r["applied"] == "yes" and r["hidden_exit"] != "0" for r in mu), "mutants on which the hidden suite did not pass in this run", msrc)
    put("mut.survive_hidden", len(ok), "mutants that survive the hidden suite in this run", msrc)
    put("mut.detected", len(det), "of them, mutants that an added test detects", msrc)
    put("mut.detected_pct", 100 * len(det) / len(ok), "share of them that an added test detects", msrc)
    put("mut.detected_time_limit", sum(r["hplus_exit"] == "-1" for r in det), "of the detected mutants, mutants detected through the time limit", msrc)
    put("mut.still_survive", len(ok) - len(det), "mutants that survive the hidden suite and the added tests", msrc)


def screen(C: dict) -> None:
    hid = H.read_results("container_tests_hidden.csv")
    res = H.read_results("container_hplus.csv")
    pub = H.public_pass_of(C)
    now = {r["task"] for r in H.test_lists()}
    base = fail = 0
    for (task, h), r in res.items():
        if task not in now or hid[(task, h)]["passed"] != "True" or not pub.get((task, h), False):
            continue
        base += 1
        fail += r["passed"] != "True"
    src = "reports/r3_hplus/container_hplus.csv; container_tests_hidden.csv; test_lists.csv; stored grades on the public tests"
    put("screen.programs_now", base, "distinct final programs of the tasks with an added test in version 1.0 that pass the hidden suite in the container "
        "and the public tests by the stored grade", src)
    put("screen.programs_fail_added_now", fail, "of them, programs that fail at least one added test of version 1.0", src)
    sc = read("screen.csv")
    # state at the time of the screen: screen.csv holds the tasks and tests of that time. A task that lost its added tests
    # after the screen enters with the counts of screen.csv, which is possible when it had one added test.
    per_task = {}
    for r in sc:
        per_task.setdefault(r["task"], []).append(r)
    base_then, fail_then = sum(int(v[0]["programs_that_pass_both_suites"]) for v in per_task.values()), fail
    for task, v in per_task.items():
        if task in now:
            continue
        if len(v) != 1:
            raise SystemExit(f"{task} had several added tests at the time of the screen and has none now")
        fail_then += int(v[0]["of_them_fail_this_test"]) + int(v[0]["of_them_without_test_results"])
    put("screen.programs", base_then, "distinct final programs in the screen: programs that pass the hidden suite in the container and the public tests "
        "by the stored grade, tasks with an added test at the time of the screen", "reports/r3_hplus/screen.csv")
    put("screen.programs_fail_added", fail_then, "of them, programs that fail at least one added test: the present results for the tasks with an added "
        "test in version 1.0, and the count of screen.csv for a task whose one added test was removed after the screen. The results of a task "
        "whose test was narrowed after the screen are the present ones, since the earlier ones are not stored", src + "; screen.csv")
    again = sum(bool(r["read_again"]) for r in sc)
    put("screen.tests", len(sc), "added tests at the time of the screen", "reports/r3_hplus/screen.csv")
    put("screen.read_again", again, "added tests that were read again after the screen", "reports/r3_hplus/screen.csv")
    put("screen.read_again_pct", 100 * again / len(sc), "share of the added tests that were read again", "reports/r3_hplus/screen.csv")


def hplus(C: dict, ch: dict) -> None:
    res = H.read_results("container_hplus.csv")
    models, tasks, tset = C["models"], C["tasks"], C["tset"]
    slugs = [m["slug"] for m in models]
    panel = [m["slug"] for m in models if m["arm"] == "panel"]
    conf = [s for s in slugs if s not in panel]
    with_tests = {d.name for d in H.SUITE.iterdir() if (d / "test_hplus.py").exists()}
    src = "reports/r3_hplus/container_hplus.csv; container_tests_hidden.csv; stored grades of the primary runs"
    put("hp.tasks_with_tests", len(with_tests), "tasks with a file of added tests", "suites/hplus")
    put("hp.programs", len(res), "distinct final programs graded on the added tests", "reports/r3_hplus/container_hplus.csv")
    hid_res = H.read_results("container_tests_hidden.csv")
    open_ = Counter()
    for (task, h), r in res.items():
        if r["passed"] == "True" or hid_res[(task, h)]["passed"] != "True":
            continue
        if r["timeout"] == "True" or r["returncode"] != "1" or not H.failed_names(r):
            open_[task] += 1
    put("hp.no_result", sum(open_.values()), "programs that pass the hidden tests and whose run on the added tests gave no result per test", src)
    put("hp.no_result_tasks", len(open_), "tasks of these programs", src)
    put("hp.no_result_largest_task", max(open_.values()), "largest number of these programs in one task", src)
    added = {}
    for c, g in C["G"].items():
        a = np.zeros((5, len(tasks)), dtype=bool)
        for k in range(5):
            for i, t in enumerate(tasks):
                if not g["program_present"][k, i]:
                    continue
                if t not in with_tests:
                    a[k, i] = True
                    continue
                a[k, i] = res[(t, g["sha256_final"][k, i])]["passed"] == "True"
        added[c] = a
    hp = {c: ch[c] & added[c] for c in ch}
    v1 = np.array([tset[t] == "v1" for t in tasks])
    masks = {"all": np.ones(len(tasks), dtype=bool), "v1": v1, "v2": ~v1}
    R = {s: {p: {} for p in L.PROMPTS} for s in ("hid", "hp")}
    rows = []
    for m in models:
        for p in L.PROMPTS:
            c = (m["slug"], p)
            row = [m["slug"], m["arm"], m.get("tier", ""), p]
            for mk in masks.values():
                a, b = H.rate(ch[c], mk), H.rate(hp[c], mk)
                row += [repr(a), repr(b), repr(b - a)]
            R["hid"][p][m["slug"]], R["hp"][p][m["slug"]] = H.rate(ch[c]), H.rate(hp[c])
            rows.append(row)
    with open(OUT / "audit_hplus_rates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["model", "arm", "tier", "prompt", "hidden_all", "hplus_all", "diff_all", "hidden_v1", "hplus_v1", "diff_v1",
                    "hidden_v2", "hplus_v2", "diff_v2"])
        w.writerows(rows)
    # counts of separated pairs on the hidden tests: container grade against the stored grade
    worst, printed = 0, 0
    for p in L.PROMPTS:
        for name, mk in masks.items():
            a = H.pair_counts({s: ch[(s, p)] for s in panel}, panel, mk)
            b = H.pair_counts({s: C["G"][(s, p)]["final_hidden_pass"] for s in panel}, panel, mk)
            d = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
            put(f"hp.{p}.pairs.{name}.diff_container_stored", d, "largest difference between a count of separated pairs on the hidden tests with "
                f"the container grade and with the stored grade, over the two tests, prompt {p}, tasks {name}", src)
            worst = max(worst, d)
            if p == "std" or name == "all":
                printed = max(printed, d)
    put("hp.pairs.max_diff_container_stored", worst, "largest of these differences over the two prompts and the three task sets", src)
    put("hp.pairs.max_diff_container_stored_std_and_sec_all", printed, "largest of these differences over the standard prompt with the three task "
        "sets and the secure prompt with all tasks", src)
    rng = np.random.default_rng(H.SEED)  # one generator for both prompts, in the order of hp_stats.py
    boot = f"task bootstrap, {H.NBOOT} draws, seed {H.SEED}, percentile interval, as in scripts/ext/hp_stats.py"
    for p in L.PROMPTS:
        d = {s: R["hp"][p][s] - R["hid"][p][s] for s in slugs}
        per_task = np.mean([hp[(s, p)].mean(axis=0) - ch[(s, p)].mean(axis=0) for s in panel], axis=0) * 100
        idx = rng.integers(0, len(per_task), size=(H.NBOOT, len(per_task)))
        bm = per_task[idx].mean(axis=1)
        for name, mk in masks.items():
            put(f"hp.{p}.panel.hidden_{name}", float(np.mean([H.rate(ch[(s, p)], mk) for s in panel])),
                f"mean pass rate of the panel on the hidden tests in the container, prompt {p}, tasks {name}", src)
            put(f"hp.{p}.panel.hplus_{name}", float(np.mean([H.rate(hp[(s, p)], mk) for s in panel])),
                f"mean pass rate of the panel under H+, prompt {p}, tasks {name}", src)
        put(f"hp.{p}.panel.drop_all", float(-per_task.mean()), f"hidden minus H+, mean of the panel over all tasks, prompt {p}", src)
        put(f"hp.{p}.panel.drop_ci95_low", float(-np.percentile(bm, 97.5)), f"lower limit of the 95% interval of this difference; {boot}", src,
            H.SEED, H.NBOOT, 95)
        put(f"hp.{p}.panel.drop_ci95_high", float(-np.percentile(bm, 2.5)), f"upper limit of the 95% interval of this difference; {boot}", src,
            H.SEED, H.NBOOT, 95)
        put(f"hp.{p}.panel.drop_min", float(min(-d[s] for s in panel)), f"smallest drop of a panel model, prompt {p}", src)
        put(f"hp.{p}.panel.drop_max", float(max(-d[s] for s in panel)), f"largest drop of a panel model, prompt {p}", src)
        put(f"hp.{p}.conference.drop_min", float(min(-d[s] for s in conf)), f"smallest drop of a conference model, prompt {p}", src)
        put(f"hp.{p}.conference.drop_max", float(max(-d[s] for s in conf)), f"largest drop of a conference model, prompt {p}", src)
        for name, ms in (("panel", panel), ("all", slugs)):
            o1, o2 = H.order(R["hid"][p], ms), H.order(R["hp"][p], ms)
            put(f"hp.{p}.tau.{name}", L.kendall_b([R["hid"][p][s] for s in ms], [R["hp"][p][s] for s in ms]),
                f"Kendall tau-b between the pass rates on the hidden tests and under H+, prompt {p}, {len(ms)} models", src)
            put(f"hp.{p}.rank_changed.{name}", sum(o1.index(s) != o2.index(s) for s in ms), f"models whose rank changes, prompt {p}, {len(ms)} models", src)
            put(f"hp.{p}.rank_shift_max.{name}", max(abs(o1.index(s) - o2.index(s)) for s in ms), f"largest change of a rank, prompt {p}, {len(ms)} models", src)
        for name, mk in masks.items():
            s1, m1 = H.pair_counts({s: ch[(s, p)] for s in panel}, panel, mk)
            s2, m2 = H.pair_counts({s: hp[(s, p)] for s in panel}, panel, mk)
            how = f"pairs of panel models separated after Holm correction over the 171 pairs, prompt {p}, tasks {name}"
            put(f"hp.{p}.pairs.{name}.signflip_hidden", s1, how + ", sign-flip test, hidden tests in the container", src)
            put(f"hp.{p}.pairs.{name}.signflip_hplus", s2, how + ", sign-flip test, H+", src)
            put(f"hp.{p}.pairs.{name}.mcnemar_hidden", m1, how + ", McNemar test, hidden tests in the container", src)
            put(f"hp.{p}.pairs.{name}.mcnemar_hplus", m2, how + ", McNemar test, H+", src)
            a = [H.rate(ch[(s, p)], mk) for s in panel]
            b = [H.rate(hp[(s, p)], mk) for s in panel]
            put(f"hp.{p}.sd.{name}.hidden", float(np.std(a, ddof=1)), f"standard deviation of the 19 pass rates, hidden tests in the container, prompt {p}, tasks {name}", src)
            put(f"hp.{p}.sd.{name}.hplus", float(np.std(b, ddof=1)), f"standard deviation of the 19 pass rates, H+, prompt {p}, tasks {name}", src)
            put(f"hp.{p}.range.{name}.hidden", float(max(a) - min(a)), f"range of the 19 pass rates, hidden tests in the container, prompt {p}, tasks {name}", src)
            put(f"hp.{p}.range.{name}.hplus", float(max(b) - min(b)), f"range of the 19 pass rates, H+, prompt {p}, tasks {name}", src)
        sc = [100 * C["G"][(s, p)]["repair_attempted"].mean() for s in panel]
        dr = [R["hid"][p][s] - R["hp"][p][s] for s in panel]
        hr = [R["hid"][p][s] for s in panel]
        put(f"hp.{p}.tau_drop_second_call", L.kendall_b(dr, sc), f"Kendall tau-b between the drop under H+ and the share of cells with a second call, 19 panel models, prompt {p}", src)
        put(f"hp.{p}.tau_drop_hidden", L.kendall_b(dr, hr), f"Kendall tau-b between the drop under H+ and the pass rate on the hidden tests, 19 panel models, prompt {p}", src)
        both = {s: C["G"][(s, p)]["final_hidden_pass"] & C["G"][(s, p)]["final_public_pass"] for s in panel}
        put(f"hp.{p}.both_mean", float(np.mean([H.rate(both[s]) for s in panel])), f"mean pass rate of the panel on the hidden and the public tests together, stored grades, prompt {p}", src)
        put(f"hp.{p}.cells_hplus_not_both", sum(int((hp[(s, p)] & ~both[s]).sum()) for s in panel), f"cells of the panel that pass H+ and fail a public test, prompt {p}", src)
        put(f"hp.{p}.cells_both_not_hplus", sum(int((both[s] & ~hp[(s, p)]).sum()) for s in panel), f"cells of the panel that pass both stored suites and fail H+, prompt {p}", src)
    # reduced suites
    tl = H.test_lists()
    n_tests = Counter(r["task"] for r in tl)
    groups = {"a": ("without the tests whose rule is only a return annotation", {(r["task"], r["test"]) for r in tl if r["annotation_only"] == "yes"}),
              "b": ("without the tests that use a thread, a sleep, a timeout or a wait", {(r["task"], r["test"]) for r in tl if r["scheduling_or_wait"] == "yes"})}
    for key, (label, leave) in groups.items():
        again = H.read_results(f"container_hplus_{key}.csv")
        rsrc = src + f"; reports/r3_hplus/container_hplus_{key}.csv; test_lists.csv"
        put(f"hp.reduced.{key}.tests_left_out", len(leave), f"added tests left out, suite {label}", "reports/r3_hplus/test_lists.csv")
        put(f"hp.reduced.{key}.programs_run_again", len(again), f"programs run a second time on the suite {label}", f"reports/r3_hplus/container_hplus_{key}.csv")
        memo, unknown = {}, 0
        for (task, h), r in res.items():
            v = H.passes_without(task, r, leave, n_tests, again)
            if v is None:
                unknown += hid_res[(task, h)]["passed"] == "True"
                v = False
            memo[(task, h)] = v
        put(f"hp.reduced.{key}.programs_without_result", unknown, f"programs that pass the hidden suite and still have no result, suite {label}", rsrc)
        red = {}
        for c, g in C["G"].items():
            a = np.zeros((5, len(tasks)), dtype=bool)
            for k in range(5):
                for i, t in enumerate(tasks):
                    if g["program_present"][k, i]:
                        a[k, i] = True if t not in with_tests else memo[(t, g["sha256_final"][k, i])]
            red[c] = ch[c] & a
        for p in L.PROMPTS:
            r_r = {s: H.rate(red[(s, p)]) for s in panel}
            put(f"hp.reduced.{key}.{p}.mean", float(np.mean(list(r_r.values()))), f"mean pass rate of the panel, suite {label}, prompt {p}", rsrc)
            put(f"hp.reduced.{key}.{p}.tau_hplus", L.kendall_b([R["hp"][p][s] for s in panel], [r_r[s] for s in panel]),
                f"Kendall tau-b with the pass rates under H+, suite {label}, prompt {p}", rsrc)
            put(f"hp.reduced.{key}.{p}.same_order", int(H.order(R["hp"][p], panel) == H.order(r_r, panel)),
                f"1 if the order of the panel is the same as under H+, suite {label}, prompt {p}", rsrc)


def reference_runs() -> None:
    """Runs of the added tests on the reference solutions in the container (files container_hplus_reference_run<k>.csv)."""
    files = sorted(HP.glob("container_hplus_reference_run*.csv"))
    if not files:
        raise SystemExit("no file container_hplus_reference_run<k>.csv found")
    all_pass, tasks = 0, set()
    for f in files:
        rows = read(f.name)
        tasks.add(len(rows))
        all_pass += all(r["passed"] == "True" for r in rows)
    if len(tasks) != 1:
        raise SystemExit("the runs of the reference solutions do not hold the same number of tasks")
    src = "reports/r3_hplus/container_hplus_reference_run*.csv"
    put("reference.runs", len(files), "runs of the added tests on the reference solutions in the container", src)
    put("reference.runs_all_pass", all_pass, "of them, runs in which the reference solution of every task passes the added tests", src)
    put("reference.tasks_per_run", tasks.pop(), "reference solutions in one run", src)


def main() -> None:
    C = L.load_corpus()
    ch = container(C)
    suite()
    screen(C)
    hplus(C, ch)
    reference_runs()
    keys = [r[0] for r in ROWS]
    if len(set(keys)) != len(keys):
        raise SystemExit("a key occurs twice")
    with open(OUT / "audit_sources_hplus.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["key", "value", "how", "inputs", "seed", "draws", "level"])
        w.writerows(ROWS)
    print(f"{len(ROWS)} values written to reports/r3_fb5/audit_sources_hplus.csv")


if __name__ == "__main__":
    main()
