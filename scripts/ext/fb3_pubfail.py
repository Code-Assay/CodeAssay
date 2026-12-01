#!/usr/bin/env python3
"""Item 7. Programs that pass the hidden suite and fail the public suite.

Specification: reports/r3_fb3/SPEC_added_analyses.md, sections 6 and 11.

Step 1 (rerun). The complete public suite of the task is run three times on each distinct
final program behind the cells of the 19 panel models (both prompts, five repetitions) whose
stored grade is "hidden pass, public fail". The execution is in fb3_pubfail_exec.py.

Step 2 (classification). A sample of failing public tests is classified by reading and
execution (codebook in reports/r3_fb3/pubfail_codebook.md). The classes are stored in
reports/r3_fb3/pubfail_classes.csv. This script draws the sample, checks that the class file
covers the sample, and computes every summary of the report from the CSV files.

Commands
    fb3_pubfail.py rerun [--runs 3] [--workers 6]   run the public suites, write pubfail_runs.csv
    fb3_pubfail.py tests                             write pubfail_tests.csv from pubfail_runs.csv
    fb3_pubfail.py sample                            write fb3_pubfail_sample.csv (the 80 tests)
    fb3_pubfail.py report                            write pubfail.md, pubfail_check40.csv and its key

The commands tests, sample and report read pubfail_runs.csv and the stored grades. They run no
program and are deterministic. Seed of every random step: 20261123 plus a stated offset.

Definitions
    program        distinct pair of task and content hash of a stored final program
    test           a test function of the public suite of a task (parameter sets are merged)
    repeated       the test fails in all three runs of a program
    not repeated   the test fails in one or two of the three runs of a program
    cells of a test          cells whose program fails the test in all three runs
    share of a cell          a cell with k repeated failing tests gives 1/k to each of them, so
                             that the shares of all tests sum to the number of covered cells
"""
from __future__ import annotations

import ast
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.fb3_pubfail_common import (CHECK_CSV, CHECK_KEY_CSV, CLASSES_CSV, OUT, REPORT_MD, RUNS_CSV, SEED,  # noqa: E402
                                    TASKS, TESTS_CSV, distinct_programs, load_cells, md_table, task_key,
                                    task_sets)

SAMPLE_CSV = OUT / "fb3_pubfail_sample.csv"
N_HEAVY = 30
N_RANDOM = 50
MAX_PER_TASK = 2
N_BOOT = 5000
PSEUDO = ("<collection>", "<no result recorded>")
CLASSES = ["A", "B", "C", "D"]
SET_NAME = {"v1": "published tasks", "v2": "new tasks"}


# ---------------------------------------------------------------- step 1

def load_runs() -> dict[tuple[str, str], list[dict]]:
    runs: dict[tuple[str, str], list[dict]] = defaultdict(list)
    with open(RUNS_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r["failing"] = [x for x in r["failing_test_functions"].split(";") if x]
            runs[(r["task"], r["hash"])].append(r)
    return runs


def step1() -> dict:
    """Everything of step 1 as plain data, computed from pubfail_runs.csv and the stored grades."""
    cells = load_cells()
    progs = distinct_programs(cells)
    runs = load_runs()
    tset = task_sets()
    if set(runs) != set(progs):
        raise SystemExit("pubfail_runs.csv does not hold the programs of the stored grades")
    n_runs = {len(v) for v in runs.values()}
    if len(n_runs) != 1:
        raise SystemExit("unequal number of runs per program")
    R = n_runs.pop()
    status: dict[tuple[str, str], str] = {}
    rep_tests: dict[tuple[str, str], list[str]] = {}      # tests failing in all runs
    part_tests: dict[tuple[str, str], list[str]] = {}     # tests failing in some runs only
    for key, rr in runs.items():
        nfail = sum(1 for r in rr if r["failing"])
        status[key] = "all" if nfail == R else ("none" if nfail == 0 else "some")
        cnt = Counter(t for r in rr for t in r["failing"])
        rep_tests[key] = sorted(t for t, n in cnt.items() if n == R)
        part_tests[key] = sorted(t for t, n in cnt.items() if n < R)
    per_test: dict[tuple[str, str], dict] = {}
    for key, cs in progs.items():
        task = key[0]
        k = len(rep_tests[key])
        for t in rep_tests[key]:
            d = per_test.setdefault((task, t), {"p_all": 0, "c_all": 0, "share": 0.0, "p_part": 0, "c_part": 0})
            d["p_all"] += 1
            d["c_all"] += len(cs)
            d["share"] += len(cs) / k
        for t in part_tests[key]:
            d = per_test.setdefault((task, t), {"p_all": 0, "c_all": 0, "share": 0.0, "p_part": 0, "c_part": 0})
            d["p_part"] += 1
            d["c_part"] += len(cs)
    frame = sorted((k for k, d in per_test.items() if d["c_all"] > 0),
                   key=lambda k: (-per_test[k]["c_all"], task_key(k[0]), k[1]))
    return {"cells": cells, "progs": progs, "runs": runs, "tset": tset, "R": R, "status": status,
            "rep_tests": rep_tests, "part_tests": part_tests, "per_test": per_test, "frame": frame}


def write_tests(S: dict) -> None:
    rank = {k: i + 1 for i, k in enumerate(S["frame"])}
    with open(TESTS_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "task_set", "test", "programs_fail_all_runs", "cells_fail_all_runs",
                    "cell_share_fail_all_runs", "programs_fail_some_runs", "cells_fail_some_runs",
                    "rank_by_cells"])
        for k in sorted(S["per_test"], key=lambda k: (task_key(k[0]), k[1])):
            d = S["per_test"][k]
            w.writerow([k[0], S["tset"][k[0]], k[1], d["p_all"], d["c_all"], f"{d['share']:.4f}", d["p_part"],
                        d["c_part"], rank.get(k, "")])


def pct(a: float, b: float) -> str:
    return f"{100 * a / b:.1f}" if b else "n/a"


def step1_section(S: dict) -> str:
    cells, progs, status, tset = S["cells"], S["progs"], S["status"], S["tset"]
    per_test, frame, R = S["per_test"], S["frame"], S["R"]
    L: list[str] = []
    L.append("## 1. Rerun of the public suites")
    L.append("")
    L.append(f"The stored grades of the 19 panel models (both prompts, five repetitions) hold {len(cells):,} cells "
             f"whose final program passes the hidden suite and fails the public suite. They hold {len(progs):,} "
             f"distinct programs (task and content hash) on {len({k[0] for k in progs})} tasks. The complete public "
             f"suite of the task was run {R} times on each program, each run in a fresh directory outside the "
             "repository, with a 180 second limit, `PYTHONHASHSEED=0`, no cache plugin, and an environment that "
             "holds only `PATH`, `HOME`, `LANG`, `PYTHONHASHSEED` and `TMPDIR`. The staging is the one of the "
             "grading (`run_suite` in `scripts/ext/r3_run.py`). The grading passed the whole environment and used "
             "the default temporary directory. Runs are in `pubfail_runs.csv`, tests in `pubfail_tests.csv`.")
    L.append("")
    rows = []
    for name, sel in (("All", None), ("Published tasks (185)", "v1"), ("New tasks (201)", "v2")):
        ks = [k for k in progs if sel is None or tset[k[0]] == sel]
        n = len(ks)
        nc = sum(len(progs[k]) for k in ks)
        st = Counter(status[k] for k in ks)
        cst = Counter()
        for k in ks:
            cst[status[k]] += len(progs[k])
        rows.append([name, f"{nc:,}", f"{n:,}", f"{st['all']:,} ({pct(st['all'], n)}%)", f"{st['some']:,}",
                     f"{st['none']:,}", f"{cst['all']:,} ({pct(cst['all'], nc)}%)", f"{cst['some']:,}",
                     f"{cst['none']:,}"])
    L.append(md_table(["Task set", "Cells", "Distinct programs", f"Programs failing in all {R} runs",
                       "Programs failing in some runs", "Programs failing in no run",
                       f"Cells of programs failing in all {R} runs", "Cells, some runs", "Cells, no run"], rows))
    L.append("")
    runs_flat = [r for rr in S["runs"].values() for r in rr]
    n_limit = sum(1 for r in runs_flat if r["time_limit"] == "1")
    n_coll = sum(1 for r in runs_flat if "<collection>" in r["failing"])
    n_nores = sum(1 for r in runs_flat if "<no result recorded>" in r["failing"])
    ec = Counter(r["exit_code"] if r["time_limit"] == "0" else "limit" for r in runs_flat)
    L.append(f"Runs: {len(runs_flat):,}. Exit codes: " +
             ", ".join(f"{k} in {v:,} runs" for k, v in sorted(ec.items())) +
             f". Runs at the time limit: {n_limit}. Runs with a collection error: {n_coll}. Runs that failed "
             f"without a recorded test outcome: {n_nores}.")
    L.append("")
    lim: dict[str, list] = {}
    for k, rr in S["runs"].items():
        nl = sum(1 for r in rr if r["time_limit"] == "1")
        if nl:
            d = lim.setdefault(k[0], [0, 0, 0, 0, Counter()])
            d[0] += 1
            d[1] += nl
            d[2] += int(nl == R)
            d[3] += len(progs[k])
            d[4].update(t for r in rr for t in r["unfinished_at_limit"].split(";") if t)
    L.append("Runs at the time limit by task. A test that was running when the limit was reached counts as failing "
             "in that run.")
    L.append("")
    L.append(md_table(["Task", "Set", "Programs with a run at the limit", "Their cells", "Runs at the limit",
                       f"Programs at the limit in all {R} runs", "Test running at the limit (runs)"],
                      [[t, tset[t], d[0], d[3], d[1], d[2], "; ".join(f"{a} ({b})" for a, b in sorted(d[4].items()))]
                       for t, d in sorted(lim.items(), key=lambda x: task_key(x[0]))]) if lim else "None.")
    L.append("")
    unstable = sorted((k for k in progs if status[k] != "all"), key=lambda k: (task_key(k[0]), k[1]))
    n_none = sum(1 for k in unstable if status[k] == "none")
    n_some = sum(1 for k in unstable if status[k] == "some")
    L.append(f"Unstable cases. Programs that pass the public suite in all {R} runs although the stored grade is a "
             f"public failure: {n_none}. Programs that fail in some runs only: {n_some}. They are listed below. A "
             "program of the first kind has no repeated failing test and is not covered by the classification of "
             "step 2.")
    L.append("")
    rows = []
    for k in unstable:
        rr = S["runs"][k]
        fails = Counter(t for r in rr for t in r["failing"])
        rows.append([k[0], tset[k[0]], k[1], len(progs[k]), status[k],
                     "; ".join(f"{t} ({n} of {R})" for t, n in sorted(fails.items())) or "none",
                     sum(1 for r in rr if r["time_limit"] == "1")])
    L.append(md_table(["Task", "Set", "Program", "Cells", "Fails in runs", "Failing tests (runs)",
                       "Runs at the limit"], rows) if rows else "None.")
    L.append("")
    covered = [k for k in progs if S["rep_tests"][k]]
    n_cov = sum(len(progs[k]) for k in covered)
    part_only = [k for k in progs if not S["rep_tests"][k] and S["part_tests"][k]]
    L.append(f"Cells covered. {n_cov:,} of the {len(cells):,} cells ({pct(n_cov, len(cells))}%) belong to a "
             f"program with at least one test that fails in all {R} runs ({len(covered):,} programs). "
             f"Cells of programs whose failures did not repeat in all runs: "
             f"{sum(len(progs[k]) for k in part_only)}. Cells of programs that failed in no run: "
             f"{sum(len(progs[k]) for k in progs if status[k] == 'none')}.")
    L.append("")
    ntest = Counter(len(S["rep_tests"][k]) for k in covered)
    ctest = Counter()
    for k in covered:
        ctest[len(S["rep_tests"][k])] += len(progs[k])
    L.append("Repeated failing tests per program: " +
             ", ".join(f"{n} test{'s' if n > 1 else ''} in {ntest[n]:,} program{'s' if ntest[n] > 1 else ''} "
                       f"({ctest[n]:,} cell{'s' if ctest[n] > 1 else ''})"
                       for n in sorted(ntest)) + ".")
    L.append("")
    rows = []
    for name, sel in (("All", None), ("Published tasks (185)", "v1"), ("New tasks (201)", "v2")):
        fr = [k for k in frame if sel is None or tset[k[0]] == sel]
        allt = [k for k in per_test if sel is None or tset[k[0]] == sel]
        rows.append([name, len(fr), len({k[0] for k in fr}),
                     sum(1 for k in allt if per_test[k]["c_all"] == 0),
                     f"{sum(per_test[k]['c_all'] for k in fr):,}",
                     f"{sum(per_test[k]['share'] for k in fr):,.0f}"])
    L.append(md_table(["Task set", "Distinct tests that fail in all runs of at least one program", "Tasks",
                       "Tests that fail only in some runs", "Pairs of cell and repeated failing test",
                       "Covered cells"], rows))
    L.append("")
    n_pseudo = sum(1 for k in frame if k[1] in PSEUDO)
    if n_pseudo:
        L.append(f"{n_pseudo} of the entries are not test functions. `<collection>` means that the test file could "
                 "not be collected with the program (for example a name that the program does not define). "
                 "`<no result recorded>` means a failed run without a test outcome.")
        L.append("")
    top = frame[:N_HEAVY]
    top_set = set(top)
    cells_top = sum(len(progs[k]) for k in covered if any((k[0], t) in top_set for t in S["rep_tests"][k]))
    share_top = sum(per_test[k]["share"] for k in top)
    L.append(f"Concentration. The {N_HEAVY} tests with the most cells (ties broken by task and test name) fail in "
             f"all runs in {cells_top:,} cells, which is {pct(cells_top, len(cells))}% of the {len(cells):,} cells "
             f"and {pct(cells_top, n_cov)}% of the covered cells. With each cell split evenly over its repeated "
             f"failing tests their share is {share_top:.1f} cells ({pct(share_top, n_cov)}% of the covered cells). "
             f"The {N_HEAVY} tests lie on {len({k[0] for k in top})} tasks, "
             f"{sum(1 for k in top if tset[k[0]] == 'v1')} on published and "
             f"{sum(1 for k in top if tset[k[0]] == 'v2')} on new tasks. The test at rank {N_HEAVY} has "
             f"{per_test[top[-1]]['c_all']} cells.")
    L.append("")
    rows = [[i + 1, k[0], tset[k[0]], k[1], per_test[k]["p_all"], per_test[k]["c_all"],
             f"{per_test[k]['share']:.1f}"] for i, k in enumerate(top)]
    L.append(md_table(["Rank", "Task", "Set", "Test", "Programs", "Cells", "Cell share"], rows))
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------- step 2, sample

def draw_sample(S: dict) -> list[dict]:
    """Heavy stratum: the N_HEAVY tests with the most cells. Random stratum: the other tests are put in
    sorted order (task, test), shuffled with random.Random(SEED), and taken in that order; a test is
    skipped when MAX_PER_TASK tests of its task are already taken in the random stratum; stop at N_RANDOM."""
    frame, per_test, tset = S["frame"], S["per_test"], S["tset"]
    out = [{"task": k[0], "test": k[1], "stratum": "heavy"} for k in frame[:N_HEAVY]]
    rest = sorted(frame[N_HEAVY:], key=lambda k: (task_key(k[0]), k[1]))
    rng = random.Random(SEED)
    rng.shuffle(rest)
    taken: Counter = Counter()
    for k in rest:
        if sum(1 for r in out if r["stratum"] == "random") == N_RANDOM:
            break
        if taken[k[0]] >= MAX_PER_TASK:
            continue
        taken[k[0]] += 1
        out.append({"task": k[0], "test": k[1], "stratum": "random"})
    for r in out:
        d = per_test[(r["task"], r["test"])]
        r.update(task_set=tset[r["task"]], cells=d["c_all"], cell_share=d["share"], programs=d["p_all"])
    return out


def write_sample(S: dict) -> None:
    smp = draw_sample(S)
    with open(SAMPLE_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "task_set", "test", "stratum", "programs", "cells", "cell_share", "example_program"])
        for r in smp:
            ex = sorted(k[1] for k in S["progs"] if k[0] == r["task"] and r["test"] in S["rep_tests"][k])
            # example: the program with the fewest repeated failing tests, then the smallest hash
            ex.sort(key=lambda h: (len(S["rep_tests"][(r["task"], h)]), h))
            w.writerow([r["task"], r["task_set"], r["test"], r["stratum"], r["programs"], r["cells"],
                        f"{r['cell_share']:.4f}", ex[0]])
    print(f"wrote {SAMPLE_CSV.name}: {len(smp)} tests")


# ---------------------------------------------------------------- step 2, summaries

def load_classes(S: dict) -> list[dict]:
    smp = {(r["task"], r["test"]): r for r in draw_sample(S)}
    with open(CLASSES_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    got = {(r["task"], r["test"]) for r in rows}
    if got != set(smp) or len(rows) != len(smp):
        raise SystemExit(f"pubfail_classes.csv does not match the sample: missing {sorted(set(smp) - got)[:5]}, "
                         f"extra {sorted(got - set(smp))[:5]}")
    for r in rows:
        s = smp[(r["task"], r["test"])]
        if r["class"] not in CLASSES:
            raise SystemExit(f"unknown class {r['class']} for {r['task']} {r['test']}")
        if r["stratum"] != s["stratum"] or int(r["cells"]) != s["cells"]:
            raise SystemExit(f"stratum or cells differ from the sample for {r['task']} {r['test']}")
        r.update(task_set=s["task_set"], cell_share=s["cell_share"], cells_n=s["cells"])
        alt = r.get("class_if_doubt_resolved_other_way", "")
        if alt and alt not in CLASSES:
            raise SystemExit(f"unknown alternative class {alt} for {r['task']} {r['test']}")
        r["alt"] = alt or r["class"]
    return rows


def estimate(S: dict, rows: list[dict], sel: str | None, measure: str) -> dict:
    """Share of the covered cells per class. measure: 'cell_share' (each cell split evenly over its
    repeated failing tests) or 'cells_n' (pairs of cell and test).

    Heavy stratum: observed in full. Random stratum: the sampled tests of a task stand for all tests of
    that task outside the heavy stratum (weight = total of the task / total of its sampled tests), and
    the sampled tasks stand for all tasks (ratio estimator: class total over the sampled tasks divided
    by the total over the sampled tasks, times the known total of the random stratum). The interval
    resamples the sampled tasks with replacement, N_BOOT draws, percentile 2.5 and 97.5; the heavy
    stratum is held fixed."""
    per_test, frame, tset = S["per_test"], S["frame"], S["tset"]
    key = "share" if measure == "cell_share" else "c_all"
    ok = lambda t: sel is None or tset[t] == sel   # noqa: E731
    heavy = [r for r in rows if r["stratum"] == "heavy" and ok(r["task"])]
    rnd = [r for r in rows if r["stratum"] == "random" and ok(r["task"])]
    heavy_keys = set(frame[:N_HEAVY])
    rest = [k for k in frame if k not in heavy_keys and ok(k[0])]
    W_rest = sum(per_test[k][key] for k in rest)
    W_task: dict[str, float] = defaultdict(float)
    for k in rest:
        W_task[k[0]] += per_test[k][key]
    H = {c: sum(r[measure] for r in heavy if r["class"] == c) for c in CLASSES}
    W_heavy = sum(r[measure] for r in heavy)
    tasks = sorted({r["task"] for r in rnd}, key=task_key)
    tot = np.zeros(len(tasks))
    cls = np.zeros((len(tasks), len(CLASSES)))
    for i, t in enumerate(tasks):
        rs = [r for r in rnd if r["task"] == t]
        sw = sum(r[measure] for r in rs)
        tot[i] = W_task[t]
        for r in rs:
            cls[i, CLASSES.index(r["class"])] += W_task[t] * r[measure] / sw
    total = W_heavy + W_rest

    def shares(idx) -> np.ndarray:
        if len(tasks) == 0 or W_rest == 0:
            est_r = np.zeros(len(CLASSES))
        else:
            est_r = W_rest * cls[idx].sum(axis=0) / tot[idx].sum()
        v = (np.array([H[c] for c in CLASSES]) + est_r) / total
        return np.append(v, v[0] + v[1])          # A, B, C, D, A or B

    point = shares(np.arange(len(tasks)))
    rng = np.random.default_rng(SEED + (0 if sel is None else (1 if sel == "v1" else 2)))
    boot = np.array([shares(rng.integers(0, len(tasks), len(tasks))) for _ in range(N_BOOT)]) if len(tasks) else None
    lo = np.percentile(boot, 2.5, axis=0) if boot is not None else point
    hi = np.percentile(boot, 97.5, axis=0) if boot is not None else point
    # plain weighted share within the random sample, without the per-task expansion (sensitivity)
    sw = sum(r[measure] for r in rnd)
    plain_r = np.array([sum(r[measure] for r in rnd if r["class"] == c) for c in CLASSES]) / sw if sw else np.zeros(4)
    plain = (np.array([H[c] for c in CLASSES]) + W_rest * plain_r) / total
    return {"total": total, "W_heavy": W_heavy, "W_rest": W_rest, "n_heavy": len(heavy), "n_rnd": len(rnd),
            "n_tasks_rnd": len(tasks), "n_rest": len(rest), "point": point, "lo": lo, "hi": hi,
            "plain": np.append(plain, plain[0] + plain[1]),
            "heavy_share": np.array([H[c] for c in CLASSES]) / W_heavy if W_heavy else np.zeros(4)}


def test_source(task: str, test: str) -> str:
    """Source text of a public test function (with its decorators). Empty for an entry that is not a function."""
    path = TASKS / task / "tests_public" / "test_solution.py"
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    parts = test.split("::")
    body = tree.body
    node = None
    for i, p in enumerate(parts):
        node = next((n for n in body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                     and n.name == p), None)
        if node is None:
            return ""
        body = node.body
    lines = text.split("\n")
    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
    return "\n".join(lines[start - 1: node.end_lineno])


def write_check40(rows: list[dict]) -> int:
    """40 of the classified tests for a check by an author: all tests of classes C and D, at most 20
    (if there are more, 20 of them drawn at random), the rest drawn at random from the other tests.
    random.Random(SEED + 10) on the tests in sorted order (task, test); the 40 are shuffled at the end."""
    rng = random.Random(SEED + 10)
    srt = sorted(rows, key=lambda r: (task_key(r["task"]), r["test"]))
    rare = [r for r in srt if r["class"] in ("C", "D")]
    if len(rare) > 20:
        rare = rng.sample(rare, 20)
    ids = {(r["task"], r["test"]) for r in rare}
    others = [r for r in srt if (r["task"], r["test"]) not in ids]
    pick = rare + rng.sample(others, 40 - len(rare))
    rng.shuffle(pick)
    with open(CHECK_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["item", "task", "test", "test_source", "checker_class"])
        for i, r in enumerate(pick, 1):
            w.writerow([i, r["task"], r["test"], test_source(r["task"], r["test"]), ""])
    with open(CHECK_KEY_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["item", "task", "test", "stratum", "class", "in_check_because"])
        for i, r in enumerate(pick, 1):
            w.writerow([i, r["task"], r["test"], r["stratum"], r["class"],
                        "class C or D" if (r["task"], r["test"]) in ids else "random"])
    return len(rare)


def fmt(e: dict, i: int) -> str:
    return f"{100 * e['point'][i]:.1f} ({100 * e['lo'][i]:.1f} to {100 * e['hi'][i]:.1f})"


def step2_section(S: dict, rows: list[dict], n_rare: int) -> str:
    L: list[str] = []
    tset = S["tset"]
    L.append("## 2. Classification of failing public tests")
    L.append("")
    L.append(f"Unit: a public test function that fails in all {S['R']} runs of at least one program "
             f"({len(S['frame'])} tests). Sample: the {N_HEAVY} tests with the most cells (heavy stratum, all "
             f"taken) and {N_RANDOM} of the other {len(S['frame']) - N_HEAVY} tests (random stratum). Rule of the "
             f"random stratum: the other tests are sorted by task and test name, shuffled with "
             f"`random.Random({SEED})`, and taken in that order; a test is skipped when {MAX_PER_TASK} tests of "
             f"its task are already taken; the draw stops at {N_RANDOM}. The strata were not split by task set "
             "before the draw. The codebook is `pubfail_codebook.md`, the classes with their evidence are in "
             "`pubfail_classes.csv`.")
    L.append("")
    L.append("Classes. A: the program breaks a rule that the description states and that no hidden test checks. "
             "B: the program breaks a stated rule that a hidden test also checks, in a way that the program "
             "passes. C: the public test checks something that the description does not state. D: the test is "
             "unstable or depends on the environment or the time limit.")
    L.append("")
    hdr = ["Stratum", "Task set", "Tests"] + CLASSES + ["Cells of the tests", "Cells in A", "Cells in B",
                                                         "Cells in C", "Cells in D"]
    trs = []
    for st in ("heavy", "random"):
        for name, sel in (("all", None), ("published", "v1"), ("new", "v2")):
            rs = [r for r in rows if r["stratum"] == st and (sel is None or r["task_set"] == sel)]
            c = Counter(r["class"] for r in rs)
            trs.append([st, name, len(rs)] + [c[x] for x in CLASSES] + [f"{sum(r['cells_n'] for r in rs):,}"] +
                       [sum(r["cells_n"] for r in rs if r["class"] == x) for x in CLASSES])
    L.append(md_table(hdr, trs))
    L.append("")
    basis = Counter(r["basis"] for r in rows)
    L.append("Basis of the classes: " + ", ".join(f"{k} {v}" for k, v in sorted(basis.items())) + ".")
    L.append("")
    L.append("Estimate for all failing tests, weighted by cells. Each covered cell is split evenly over its "
             "repeated failing tests, so the shares refer to the covered cells. The heavy stratum is observed in "
             "full. In the random stratum the sampled tests of a task stand for all tests of that task outside "
             "the heavy stratum, and the sampled tasks stand for all tasks (ratio estimator). The interval is a "
             f"percentile interval (2.5 and 97.5) over {N_BOOT:,} draws of the sampled tasks with replacement, "
             f"seed {SEED} for all tasks, {SEED + 1} for the published and {SEED + 2} for the new tasks. The "
             "heavy stratum is held fixed. The interval does not cover errors of the classification.")
    L.append("")
    hdr = ["Task set", "Covered cells", "In the heavy stratum", "Tests read (heavy, random)",
           "Tasks in the random sample", "A %", "A or B %", "B %", "C %", "D %"]
    trs = []
    ests = {}
    for name, sel in (("All", None), ("Published tasks", "v1"), ("New tasks", "v2")):
        e = estimate(S, rows, sel, "cell_share")
        ests[sel] = e
        trs.append([name, f"{e['total']:,.0f}", f"{e['W_heavy']:.0f} ({pct(e['W_heavy'], e['total'])}%)",
                    f"{e['n_heavy']}, {e['n_rnd']} of {e['n_rest']}", e["n_tasks_rnd"],
                    fmt(e, 0), fmt(e, 4), fmt(e, 1), fmt(e, 2), fmt(e, 3)])
    L.append(md_table(hdr, trs))
    L.append("")
    zero = [c for c in CLASSES if not any(r["class"] == c for r in rows)]
    n_r = sum(1 for r in rows if r["stratum"] == "random")
    L.append("Where a class has no test in the sample of a task set, the bootstrap gives the same value in every "
             "draw and the interval is a single point. This is a limit of the method and does not show that the "
             "share is zero." +
             (f" No test of class {' or '.join(zero)} is in the sample. With none in {n_r} random tests, the "
              f"one-sided 95% upper limit for the share of such tests among the tests outside the heavy stratum is "
              f"{100 * (1 - 0.05 ** (1 / n_r)):.1f}% (exact binomial, counted in tests and not in cells, without "
              "regard to the limit of two tests per task)." if zero else "") +
             " The estimate for the published tasks rests on few random tests and few tasks, as the table shows, "
             "and its interval should be read with that in mind.")
    L.append("")
    L.append("The same estimate with pairs of cell and failing test as the weight (a cell with two failing tests "
             "counts twice), and the plain weighted share of the random sample without the expansion per task:")
    L.append("")
    hdr = ["Task set", "Weight", "A %", "A or B %", "B %", "C %", "D %"]
    trs = []
    for name, sel in (("All", None), ("Published tasks", "v1"), ("New tasks", "v2")):
        e2 = estimate(S, rows, sel, "cells_n")
        trs.append([name, "pairs of cell and test", fmt(e2, 0), fmt(e2, 4), fmt(e2, 1), fmt(e2, 2), fmt(e2, 3)])
        e = ests[sel]
        trs.append([name, "split cells, no expansion per task"] + [f"{100 * e['plain'][i]:.1f}" for i in (0, 4, 1, 2, 3)])
    L.append(md_table(hdr, trs))
    L.append("")
    doubt = [r for r in rows if r["alt"] != r["class"]]
    alt_rows = [{**r, "class": r["alt"]} for r in rows]
    L.append(f"Tests with a recorded doubt. For {len(doubt)} of the {len(rows)} tests the reader recorded a doubt "
             "between two classes. The codebook resolves a doubt between A and B as B and a doubt between a stated "
             "rule and C as C. The column `class_if_doubt_resolved_other_way` of `pubfail_classes.csv` holds the "
             "other class. The next table gives the shares when every doubt is resolved the other way, and the "
             "shares when only the doubts between C and a stated rule, or only the doubts with class D, are "
             "resolved the other way. Point estimates, split cells, all tasks.")
    L.append("")
    L.append(md_table(["Task", "Test", "Stratum", "Cells", "Class", "Other class"],
                      [[r["task"], r["test"], r["stratum"], r["cells_n"], r["class"], r["alt"]] for r in doubt]))
    L.append("")
    variants = [("As classified", rows), ("Every doubt the other way", alt_rows),
                ("Doubts between C and a stated rule the other way",
                 [{**r, "class": r["alt"]} if "C" in (r["class"], r["alt"]) else r for r in rows]),
                ("Doubts with class D the other way",
                 [{**r, "class": r["alt"]} if "D" in (r["class"], r["alt"]) else r for r in rows])]
    trs = []
    for name, rr in variants:
        ev = estimate(S, rr, None, "cell_share")
        trs.append([name] + [f"{100 * ev['point'][i]:.1f}" for i in (0, 4, 1, 2, 3)])
    L.append(md_table(["Classes", "A %", "A or B %", "B %", "C %", "D %"], trs))
    L.append("")
    e = ests[None]
    n_cells = len(S["cells"])
    L.append(f"In terms of all {n_cells:,} cells. The covered cells are {e['total']:,.0f} of {n_cells:,} "
             f"({pct(e['total'], n_cells)}%). Multiplied by this coverage, the estimated share of all cells is "
             f"{100 * e['point'][0] * e['total'] / n_cells:.1f}% in class A, "
             f"{100 * e['point'][4] * e['total'] / n_cells:.1f}% in A or B, "
             f"{100 * e['point'][2] * e['total'] / n_cells:.1f}% in C and "
             f"{100 * e['point'][3] * e['total'] / n_cells:.1f}% in D. The cells that are not covered "
             f"({n_cells - e['total']:.0f}) belong to programs without a test that fails in all runs (section 1). "
             "They are not part of the shares above.")
    L.append("")
    L.append(f"Check by an author. `pubfail_check40.csv` holds 40 of the 80 classified tests with the source of "
             f"the test and an empty column `checker_class`: the {n_rare} tests of classes C and D and "
             f"{40 - n_rare} of the other tests drawn at random (`random.Random({SEED + 10})`), in shuffled "
             "order. The classes are in `pubfail_check40_key.csv`. The check has not been done.")
    L.append("")
    return "\n".join(L)


def need_inputs(script: str) -> None:
    """Stop before anything is written unless the stored grades and the stored programs of the panel are present."""
    from ext.fb6_inputs import files, need, primary_runs
    runs = primary_runs("panel")
    need(script, records=files(runs, "grades.csv"), programs=[r / "cache" for r in runs], tracked=[RUNS_CSV])


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "rerun":
        from ext import fb3_pubfail_exec
        sys.argv = [sys.argv[0]] + sys.argv[2:]
        fb3_pubfail_exec.main()
        return
    if cmd not in ("tests", "sample", "report"):
        raise SystemExit(__doc__)
    need_inputs("fb3_pubfail.py")
    S = step1()
    write_tests(S)
    if cmd == "tests":
        print(step1_section(S))
        return
    if cmd == "sample":
        write_sample(S)
        return
    head = ("# Item 7. Programs that pass the hidden suite and fail the public suite\n\n"
            "Written by `scripts/ext/fb3_pubfail.py report` from `pubfail_runs.csv`, `pubfail_classes.csv` and the "
            "stored grades. Specification: `SPEC_added_analyses.md`, sections 6 and 11. Added after the primary analysis. "
            "Departures from the specification are listed at the end.\n\n")
    parts = [head, step1_section(S)]
    if CLASSES_CSV.exists():
        rows = load_classes(S)
        n_rare = write_check40(rows)
        parts.append(step2_section(S, rows, n_rare))
    notes = OUT / "fb3_pubfail_notes.md"
    if notes.exists():
        parts.append(notes.read_text(encoding="utf-8"))
    REPORT_MD.write_text("\n".join(parts).rstrip("\n") + "\n", encoding="utf-8")
    print(f"wrote {REPORT_MD.name}")


if __name__ == "__main__":
    main()
