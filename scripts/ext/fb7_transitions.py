#!/usr/bin/env python3
"""Stability state of the initial and of the final programs, and the transitions between the two.

For each pair of configuration (model and prompt) and task, the five repetitions give five initial
programs and five final programs. The state of a set of five outcomes on the hidden tests is

    pass in all five, mixed, or fail in all five.

The script crosses the state of the initial programs with the state of the final programs (nine cells),
pooled over the 52 configurations and the 386 tasks (20,072 pairs), per configuration, per task set
(published v1, new v2), and for groups of configurations. It gives the two gross flows (mixed initially
and constant finally; constant initially and mixed finally), the pairs that are mixed for both, the
final-mixed pairs without a second call in any repetition, and the same table without the pairs that
hold a cell with a restart after a failed second call (their initial program is a replacement).

The counts describe what differs between the two programs. They do not separate the contributions of the
two calls: a second call is made only after a failed public check, and the share of mixed outcomes
depends on the pass rate, which the second call raises. The net change of the share is stored with three
intervals, each labeled by what is resampled. No test is computed.

Reads   reports/r3/r3_cells.csv, configs/r3_panel.json, tasks/categories*.json
        reports/r3_fb3/protocol_c14_cells.csv   cells with a restart that discarded a first program
        reports/r3_fb3/protocol_c7_mixed.csv, reports/r3_fb5/stability_c11_configs.csv   stored counts, for checks
        .agent_runs/r3-<model>-<prompt>-rep<k>/grades.csv   the 260 primary runs, to check r3_cells.csv
Writes  reports/r3_fb7/transitions_*.csv, NUMBERS_transitions.md

It was specified after the results of the study were known
(reports/r3_fb7/SPEC_transitions.md).

    .venv/bin/python scripts/ext/fb7_transitions.py [--no-write]        (about 5 seconds)
"""
from __future__ import annotations

import argparse
import csv
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from fb3_stats_common import PROMPTS, R3, ROOT, RUNS, Data, tf  # noqa: E402
from fb6_inputs import LENIENT_MODELS, files, need, primary_runs  # noqa: E402
from fb6_rounding import fmt  # noqa: E402
from fb7_common import Out, pct, thousands  # noqa: E402

GROUP = "transitions"
SEED = 4170529          # base seed shared with fb5_prompts.py and fb5_stability.py; every use adds a stated offset
OFF_TASKS = 1500        # draws of tasks, the 52 configurations fixed
OFF_MODELS = 1501       # draws of models, the tasks fixed
OFF_BOTH = 1502         # draws of models and of tasks
NB = 20000              # draws of the first two resampling schemes
NB_BOTH = 5000          # draws of the third
CELLS = R3 / "r3_cells.csv"
RESTARTS = ROOT / "reports" / "r3_fb3" / "protocol_c14_cells.csv"
MIXED_STORED = ROOT / "reports" / "r3_fb3" / "protocol_c7_mixed.csv"
STATES_STORED = ROOT / "reports" / "r3_fb5" / "stability_c11_configs.csv"
STATES = ("pass5", "mixed", "fail5")
CELL_NAMES = [f"{a}_to_{b}" for a in STATES for b in STATES]


def state(X: np.ndarray) -> np.ndarray:
    """X (..., 5, tasks) boolean. 0 pass in all five, 1 mixed, 2 fail in all five."""
    k = X.sum(axis=-2)
    return np.where(k == 5, 0, np.where(k == 0, 2, 1))


def nine(si: np.ndarray, sf: np.ndarray) -> np.ndarray:
    M = np.zeros((3, 3), dtype=np.int64)
    np.add.at(M, (si.ravel(), sf.ravel()), 1)
    return M


def summary(M: np.ndarray) -> dict:
    return {"pairs": int(M.sum()), "mixed_initial": int(M[1].sum()), "mixed_final": int(M[:, 1].sum()), "mixed_both": int(M[1, 1]),
            "leave": int(M[1, 0] + M[1, 2]), "leave_to_pass5": int(M[1, 0]), "leave_to_fail5": int(M[1, 2]),
            "enter": int(M[0, 1] + M[2, 1]), "enter_from_pass5": int(M[0, 1]), "enter_from_fail5": int(M[2, 1]),
            "state_differs": int(M.sum() - np.trace(M))}


SUM_HEAD = ["pairs", "mixed_initial", "mixed_final", "mixed_both", "mixed_initial_constant_final", "of_these_pass5_final", "of_these_fail5_final",
            "constant_initial_mixed_final", "of_these_pass5_initial", "of_these_fail5_initial", "state_differs",
            "mixed_initial_pct", "mixed_final_pct", "final_minus_initial_points", "mixed_initial_constant_final_pct", "constant_initial_mixed_final_pct",
            "final_mixed_already_mixed_initially_pct", "initial_mixed_still_mixed_finally_pct"]


def summary_row(M: np.ndarray) -> list:
    s = summary(M)
    n = s["pairs"]

    def share(a: int, b: int) -> str:
        return f"{100 * a / b:.4f}" if b else ""
    return ([int(x) for x in M.ravel()]
            + [n, s["mixed_initial"], s["mixed_final"], s["mixed_both"], s["leave"], s["leave_to_pass5"], s["leave_to_fail5"],
               s["enter"], s["enter_from_pass5"], s["enter_from_fail5"], s["state_differs"],
               share(s["mixed_initial"], n), share(s["mixed_final"], n), share(s["mixed_final"] - s["mixed_initial"], n),
               share(s["leave"], n), share(s["enter"], n), share(s["mixed_both"], s["mixed_final"]), share(s["mixed_both"], s["mixed_initial"])])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-write", action="store_true", help="compute and print, write nothing")
    a = ap.parse_args()
    need("fb7_transitions.py", records=files(primary_runs(), "grades.csv"), tracked=[CELLS, RESTARTS, MIXED_STORED, STATES_STORED])
    O = Out(GROUP, "fb7_transitions.py", "stability states of the initial and the final programs")

    D = Data()
    T, tasks = D.T, D.tasks
    configs = [(s, p) for s in D.slugs for p in PROMPTS]
    C = len(configs)
    cidx = {c: i for i, c in enumerate(configs)}
    arm = np.array([D.meta[s]["arm"] for s, _p in configs])
    tier = [D.meta[s].get("tier") or "conference" for s, _p in configs]
    prompt = np.array([p for _s, p in configs])
    model_of = np.array([D.slugs.index(s) for s, _p in configs])
    I = np.array([D.I[s][p] for s, p in configs])           # configurations x 5 x tasks
    F = np.array([D.F[s][p] for s, p in configs])
    R = np.zeros((C, 5, T), dtype=bool)                     # second call made
    G2 = np.zeros((C, 5, T), dtype=bool)                    # final program, second grading
    n_cells = n_g2_differs = 0
    with open(CELLS, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            c, k, i = cidx[(r["model"], r["prompt"])], int(r["rep"]) - 1, D.tidx[r["task"]]
            R[c, k, i] = r["repair_attempted"] == "1"
            second = r["final_hidden_pass_regrade"]
            G2[c, k, i] = (second == "1") if second in ("0", "1") else F[c, k, i]
            n_g2_differs += second in ("0", "1") and second != r["final_hidden_pass"]
            n_cells += 1
    # r3_cells.csv against the grades of the 260 runs
    bad = 0
    for (s, p), c in cidx.items():
        for k in range(5):
            with open(RUNS / f"r3-{s}-{p}-rep{k + 1}" / "grades.csv", encoding="utf-8", newline="") as f:
                g = {r["task"]: r for r in csv.DictReader(f)}
            if set(g) != set(tasks):
                raise SystemExit(f"task set mismatch in r3-{s}-{p}-rep{k + 1}")
            for t, i in D.tidx.items():
                bad += (tf(g[t]["attempt1_hidden_pass"]) != I[c, k, i]) + (tf(g[t]["final_hidden_pass"]) != F[c, k, i]) + (tf(g[t]["repair_attempted"]) != R[c, k, i])
    O.check("configurations", 52, C)
    O.check("tasks", 386, T)
    O.check("cells of r3_cells.csv", 100360, n_cells)
    O.check("values of r3_cells.csv that differ from grades.csv of the 260 runs (initial, final, second call)", 0, int(bad), "grades.csv")
    O.check("cells without a second call whose initial and final outcome differ", 0, int(((~R) & (I != F)).sum()))

    SI, SF = state(I), state(F)                              # configurations x tasks
    NR = R.sum(axis=1)                                       # repetitions with a second call, 0 to 5
    sets = {"all": np.ones(T, dtype=bool), "v1": D.v1, "v2": D.v2}

    # stored counts of earlier steps
    with open(MIXED_STORED, encoding="utf-8", newline="") as f:
        st1 = {(r["model"], r["prompt"]): (int(r["mixed_initial_hidden"]), int(r["mixed_final_hidden"])) for r in csv.DictReader(f)}
    with open(STATES_STORED, encoding="utf-8", newline="") as f:
        st2 = {(r["model"], r["prompt"]): (int(r["pass_in_all_5"]), int(r["mixed"]), int(r["fail_in_all_5"])) for r in csv.DictReader(f)}
    O.check("configurations whose counts of mixed tasks (initial, final) differ from protocol_c7_mixed.csv", 0,
            sum(st1[c] != (int((SI[i] == 1).sum()), int((SF[i] == 1).sum())) for c, i in cidx.items()), "reports/r3_fb3/protocol_c7_mixed.csv")
    O.check("configurations whose final states differ from stability_c11_configs.csv", 0,
            sum(st2[c] != tuple(int((SF[i] == x).sum()) for x in (0, 1, 2)) for c, i in cidx.items()), "reports/r3_fb5/stability_c11_configs.csv")

    # ---------------------------------------------------------------- per configuration and task set
    rows = []
    for (s, p), c in cidx.items():
        for name, m in sets.items():
            rows.append([s, arm[c], tier[c], p, name, int(m.sum())] + summary_row(nine(SI[c, m], SF[c, m])) + [int(R[c][:, m].sum())])
    O.csv("transitions_configs.csv", ["model", "arm", "tier", "prompt", "task_set", "tasks"] + CELL_NAMES + SUM_HEAD + ["cells_with_second_call"], rows)

    # ---------------------------------------------------------------- pooled tables
    restarted = np.zeros((C, T), dtype=bool)                 # pair holds a cell with a restart after a failed second call
    n_restart_cells = n_discarded = 0
    with open(RESTARTS, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            restarted[cidx[(r["model"], r["prompt"])], D.tidx[r["task"]]] = True
            n_restart_cells += 1
            n_discarded += int(r["discarded_programs"])
    path_models = np.array([s in LENIENT_MODELS for s, _p in configs])
    panel, conf = arm == "panel", arm != "panel"
    everything = np.ones((C, T), dtype=bool)
    groups = [("all 52 configurations", np.ones(C, dtype=bool), everything),
              ("panel, 38 configurations", panel, everything),
              ("conference models, 14 configurations", conf, everything),
              ("standard prompt, 26 configurations", prompt == "std", everything),
              ("secure prompt, 26 configurations", prompt == "sec", everything),
              ("panel, standard prompt, 19 configurations", panel & (prompt == "std"), everything),
              ("panel, secure prompt, 19 configurations", panel & (prompt == "sec"), everything),
              ("all 52, without the pairs that hold a restarted cell", np.ones(C, dtype=bool), ~restarted),
              ("all 52, only the pairs that hold a restarted cell", np.ones(C, dtype=bool), restarted),
              ("48 configurations, without the two models with replies that hold only a path", ~path_models, everything),
              ("all 52, pairs without a second call in any repetition", np.ones(C, dtype=bool), NR == 0),
              ("all 52, pairs with a second call in one to four repetitions", np.ones(C, dtype=bool), (NR > 0) & (NR < 5)),
              ("all 52, pairs with a second call in all five repetitions", np.ones(C, dtype=bool), NR == 5)]
    pooled, rows = {}, []
    for gname, cm, pm in groups:
        for sname, m in sets.items():
            keep = pm[cm][:, m]
            M = nine(SI[cm][:, m][keep], SF[cm][:, m][keep])
            pooled[(gname, sname)] = M
            rows.append([gname, sname, int(cm.sum())] + summary_row(M))
    O.csv("transitions_pooled.csv", ["group", "task_set", "configurations"] + CELL_NAMES + SUM_HEAD, rows)
    M = pooled[("all 52 configurations", "all")]
    S = summary(M)
    N = S["pairs"]

    # ---------------------------------------------------------------- direction of the net change per configuration
    rows = []
    direction = {}
    for sname, m in sets.items():
        mi, mf = (SI[:, m] == 1).sum(axis=1), (SF[:, m] == 1).sum(axis=1)
        d = mf - mi
        direction[sname] = (int((d < 0).sum()), int((d > 0).sum()), int((d == 0).sum()))
        lo, hi = int(np.argmin(d)), int(np.argmax(d))
        rows.append([sname, int(m.sum()), C, *direction[sname], f"{100 * np.median(mi) / m.sum():.4f}", f"{100 * np.median(mf) / m.sum():.4f}",
                     int(d.min()), f"{configs[lo][0]} {configs[lo][1]}", int(d.max()), f"{configs[hi][0]} {configs[hi][1]}",
                     f"{np.median(((SI[:, m] == 1) & (SF[:, m] != 1)).sum(axis=1)):.1f}", f"{np.median(((SI[:, m] != 1) & (SF[:, m] == 1)).sum(axis=1)):.1f}"])
    O.csv("transitions_direction.csv", ["task_set", "tasks", "configurations", "configurations_fewer_mixed_finally", "configurations_more_mixed_finally",
                                        "configurations_equal", "median_mixed_initial_pct_of_tasks", "median_mixed_final_pct_of_tasks",
                                        "largest_fall_tasks", "configuration_of_the_largest_fall", "largest_rise_tasks", "configuration_of_the_largest_rise",
                                        "median_tasks_mixed_initial_constant_final", "median_tasks_constant_initial_mixed_final"], rows)
    mi_all, mf_all = (SI == 1).sum(axis=1), (SF == 1).sum(axis=1)
    med_i, med_f = Fraction(float(np.median(mi_all))), Fraction(float(np.median(mf_all)))      # a whole number or a half, exact

    # ---------------------------------------------------------------- final-mixed pairs by where a second call was made
    classes = ["no second call in any repetition",
               "second call in some repetitions, both outcomes among the repetitions without one",
               "second call in some repetitions, both outcomes only among the repetitions with one",
               "second call in some repetitions, the outcome differs only between repetitions with and without one",
               "second call in all five repetitions"]
    cnt = {(k, s): 0 for k in classes for s in STATES}
    for c in range(C):
        for i in np.where(SF[c] == 1)[0]:
            r, f = R[c][:, i], F[c][:, i]
            without, with_ = f[~r], f[r]
            if r.sum() == 0:
                k = classes[0]
            elif r.sum() == 5:
                k = classes[4]
            elif 0 < without.sum() < len(without):
                k = classes[1]
            elif 0 < with_.sum() < len(with_):
                k = classes[2]
            else:
                k = classes[3]
            cnt[(k, STATES[SI[c, i]])] += 1
    rows = []
    for k in classes:
        by = [cnt[(k, s)] for s in STATES]
        rows.append([k, sum(by), f"{100 * sum(by) / S['mixed_final']:.4f}", *by])
    O.csv("transitions_final_mixed_by_second_call.csv", ["class", "final_mixed_pairs", "pct_of_final_mixed_pairs", "initial_pass5", "initial_mixed", "initial_fail5"], rows)
    no_second = sum(cnt[(classes[0], s)] for s in STATES)
    O.check("final-mixed pairs over the five classes", S["mixed_final"], sum(r[1] for r in rows))

    # ---------------------------------------------------------------- second grading of the final programs (size of grading noise)
    SG = state(G2)
    O.csv("transitions_second_grading.csv", ["cells", "cells_whose_two_gradings_differ", "pairs", "pairs_whose_final_state_differs", "mixed_final_first_grading", "mixed_final_second_grading"],
          [[n_cells, int(n_g2_differs), N, int((SG != SF).sum()), S["mixed_final"], int((SG == 1).sum())]])

    # ---------------------------------------------------------------- intervals, each labeled by what is resampled
    a_i, a_f = (SI == 1).astype(np.int64), (SF == 1).astype(np.int64)        # configurations x tasks
    both, leave, enter = a_i * a_f, a_i * (1 - a_f), (1 - a_i) * a_f
    rng = np.random.default_rng(SEED + OFF_TASKS)
    idx = rng.integers(0, T, size=(NB, T))
    bt = {k: v.sum(axis=0)[idx].sum(axis=1).astype(float) for k, v in (("mi", a_i), ("mf", a_f), ("both", both), ("leave", leave), ("enter", enter))}

    def lim(x) -> tuple[float, float]:
        lo, hi = np.percentile(x, [2.5, 97.5])
        return float(lo), float(hi)
    label_t = f"tasks drawn with replacement ({T}), the {C} configurations fixed"
    irows = []
    net_point = 100 * (S["mixed_final"] - S["mixed_initial"]) / N
    for name, point, draws in (("mixed, initial programs (% of pairs)", 100 * S["mixed_initial"] / N, 100 * bt["mi"] / N),
                               ("mixed, final programs (% of pairs)", 100 * S["mixed_final"] / N, 100 * bt["mf"] / N),
                               ("final minus initial share of mixed pairs (points)", net_point, 100 * (bt["mf"] - bt["mi"]) / N),
                               ("mixed initially and constant finally (% of pairs)", 100 * S["leave"] / N, 100 * bt["leave"] / N),
                               ("constant initially and mixed finally (% of pairs)", 100 * S["enter"] / N, 100 * bt["enter"] / N),
                               ("final-mixed pairs that are mixed initially (%)", 100 * S["mixed_both"] / S["mixed_final"], 100 * bt["both"] / bt["mf"]),
                               ("initial-mixed pairs that are mixed finally (%)", 100 * S["mixed_both"] / S["mixed_initial"], 100 * bt["both"] / bt["mi"])):
        lo, hi = lim(draws)
        irows.append([name, label_t, f"{point:.4f}", f"{lo:.4f}", f"{hi:.4f}", 95, NB, SEED + OFF_TASKS])
        if name.startswith("final minus"):
            net_tasks = (lo, hi)
    n_models = len(D.slugs)
    diff_mt = np.array([(a_f - a_i)[model_of == j].sum(axis=0) for j in range(n_models)])      # models x tasks, both prompts of a model together
    rng = np.random.default_rng(SEED + OFF_MODELS)
    per_model = diff_mt.sum(axis=1)
    bm = 100 * per_model[rng.integers(0, n_models, size=(NB, n_models))].sum(axis=1) / N
    net_models = lim(bm)
    irows.append(["final minus initial share of mixed pairs (points)", f"models drawn with replacement ({n_models}, both prompts of a model together), the tasks fixed",
                  f"{net_point:.4f}", f"{net_models[0]:.4f}", f"{net_models[1]:.4f}", 95, NB, SEED + OFF_MODELS])
    rng = np.random.default_rng(SEED + OFF_BOTH)
    bb = np.empty(NB_BOTH)
    for b in range(NB_BOTH):
        mm, tt = rng.integers(0, n_models, n_models), rng.integers(0, T, T)
        bb[b] = 100 * diff_mt[np.ix_(mm, tt)].sum() / N
    net_both = lim(bb)
    irows.append(["final minus initial share of mixed pairs (points)", "models and tasks drawn with replacement",
                  f"{net_point:.4f}", f"{net_both[0]:.4f}", f"{net_both[1]:.4f}", 95, NB_BOTH, SEED + OFF_BOTH])
    O.csv("transitions_intervals.csv", ["quantity", "what_is_resampled", "value", "low", "high", "level_pct", "draws", "seed"], irows)

    # ---------------------------------------------------------------- values for the article
    src, row1 = "transitions_pooled.csv", "row 'all 52 configurations', task set all"
    Mr = pooled[("all 52, without the pairs that hold a restarted cell", "all")]
    Sr = summary(Mr)
    n_restart_pairs = int(restarted.sum())
    O.check("cells with a restart after a failed second call", 465, n_restart_cells, "reports/r3_fb3/protocol_c14_cells.csv")
    O.check("first programs discarded in these cells", 518, n_discarded, "reports/r3_fb3/protocol_c14_cells.csv")
    M0 = pooled[("all 52, pairs without a second call in any repetition", "all")]
    O.check("pairs without a second call whose state differs", 0, summary(M0)["state_differs"])

    def count(key, quantity, n, column, prov="", note="", source=src, row=row1):
        O.num(key, quantity, thousands(n), n, source, f"{row}, {column}", prov, note)

    count("pairs", "pairs of configuration and task (52 configurations, 386 tasks)", N, "pairs", "20,072")
    count("mixed_initial", "pairs with a mixed outcome of the initial programs", S["mixed_initial"], "mixed_initial", "3,138")
    O.num("mixed_initial_pct", "the same as a share of the pairs (%)", pct(S["mixed_initial"], N), Fraction(100 * S["mixed_initial"], N), src, f"{row1}, mixed_initial_pct", "15.6")
    count("mixed_final", "pairs with a mixed outcome of the final programs", S["mixed_final"], "mixed_final", "3,047", "printed before in the Results on the repetitions")
    O.num("mixed_final_pct", "the same as a share of the pairs (%)", pct(S["mixed_final"], N), Fraction(100 * S["mixed_final"], N), src, f"{row1}, mixed_final_pct", "15.2")
    count("mixed_both", "pairs mixed for the initial and for the final programs", S["mixed_both"], "mixed_both", "2,324")
    count("leave", "pairs mixed for the initial programs and constant for the final ones", S["leave"], "mixed_initial_constant_final", "814")
    O.num("leave_pct", "the same as a share of the pairs (%)", pct(S["leave"], N), Fraction(100 * S["leave"], N), src, f"{row1}, mixed_initial_constant_final_pct", "4.1")
    count("leave_to_pass5", "of these, pass in all five repetitions with the final programs", S["leave_to_pass5"], "of_these_pass5_final", "653")
    count("leave_to_fail5", "of these, fail in all five repetitions with the final programs", S["leave_to_fail5"], "of_these_fail5_final", "161")
    count("enter", "pairs constant for the initial programs and mixed for the final ones", S["enter"], "constant_initial_mixed_final", "723")
    O.num("enter_pct", "the same as a share of the pairs (%)", pct(S["enter"], N), Fraction(100 * S["enter"], N), src, f"{row1}, constant_initial_mixed_final_pct", "3.6")
    count("enter_from_fail5", "of these, fail in all five repetitions with the initial programs", S["enter_from_fail5"], "of_these_fail5_initial", "546")
    count("enter_from_pass5", "of these, pass in all five repetitions with the initial programs", S["enter_from_pass5"], "of_these_pass5_initial", "177")
    O.num("final_mixed_already_mixed_pct", "share of the final-mixed pairs that are mixed for the initial programs (%)", pct(S["mixed_both"], S["mixed_final"]),
          Fraction(100 * S["mixed_both"], S["mixed_final"]), src, f"{row1}, final_mixed_already_mixed_initially_pct", "76.3", "the text may say 'about three quarters'")
    count("final_mixed_no_second_call", "final-mixed pairs without a second call in any repetition", no_second, "final_mixed_pairs", "859", "",
          "transitions_final_mixed_by_second_call.csv", "row 'no second call in any repetition'")
    O.num("final_mixed_no_second_call_pct", "the same as a share of the final-mixed pairs (%)", pct(no_second, S["mixed_final"]), Fraction(100 * no_second, S["mixed_final"]),
          "transitions_final_mixed_by_second_call.csv", "row 'no second call in any repetition', pct_of_final_mixed_pairs", "28.2")
    count("pairs_no_second_call", "pairs without a second call in any repetition (their two states are equal by construction)", int(M0.sum()), "pairs", "11,615", "",
          src, "row 'all 52, pairs without a second call in any repetition', task set all")
    d = direction["all"]
    drc = "transitions_direction.csv"
    O.num("configs_fewer", "configurations (of 52) with fewer mixed tasks for the final programs", str(d[0]), d[0], drc, "row all, configurations_fewer_mixed_finally", "27")
    O.num("configs_more", "configurations (of 52) with more mixed tasks for the final programs", str(d[1]), d[1], drc, "row all, configurations_more_mixed_finally", "24")
    O.num("configs_equal", "configurations (of 52) with an equal count", str(d[2]), d[2], drc, "row all, configurations_equal", "1")
    O.num("median_mixed_initial_pct", "median share of mixed tasks over the 52 configurations, initial programs (%)", fmt(100 * med_i / T, 1), 100 * med_i / T,
          drc, "row all, median_mixed_initial_pct_of_tasks", "13.5", "equals the median of reports/r3_fb3/protocol_c7_mixed.csv, share_initial_hidden_pct")
    O.num("median_mixed_final_pct", "median share of mixed tasks over the 52 configurations, final programs (%)", fmt(100 * med_f / T, 1), 100 * med_f / T,
          drc, "row all, median_mixed_final_pct_of_tasks", "13.5")
    net = Fraction(100 * (S["mixed_final"] - S["mixed_initial"]), N)
    ivs = "transitions_intervals.csv"
    O.num("net_points", "final minus initial share of mixed pairs (points). Not to be read as a direction, see the note above the table", fmt(net, 2), net,
          src, f"{row1}, final_minus_initial_points", "-0.45")
    O.num("net_interval_tasks", f"its 95% interval over tasks, with the 52 configurations fixed ({thousands(NB)} draws). To be printed only with this label and with the 27 and 24 configurations",
          f"{fmt(net_tasks[0], 2)} to {fmt(net_tasks[1], 2)}", f"{net_tasks[0]:.6f} to {net_tasks[1]:.6f}", ivs, "row 3, low and high", "-0.87 to -0.04")
    O.num("net_interval_models", f"its 95% interval over the 26 models, with the tasks fixed ({thousands(NB)} draws). Output file only",
          f"{fmt(net_models[0], 2)} to {fmt(net_models[1], 2, sign=True)}", f"{net_models[0]:.6f} to {net_models[1]:.6f}", ivs, "row 8, low and high", "-1.29 to +0.36")
    O.num("net_interval_both", f"its 95% interval over models and tasks ({thousands(NB_BOTH)} draws). Output file only",
          f"{fmt(net_both[0], 2)} to {fmt(net_both[1], 2, sign=True)}", f"{net_both[0]:.6f} to {net_both[1]:.6f}", ivs, "row 9, low and high", "-1.46 to +0.53")
    for sname, label, prov in (("v1", "published tasks (v1)", ("1,015", "888", "309", "182")), ("v2", "new tasks (v2)", ("2,123", "2,159", "505", "541"))):
        s = summary(pooled[("all 52 configurations", sname)])
        rw = f"row 'all 52 configurations', task set {sname}"
        count(f"{sname}_pairs", f"{label}: pairs", s["pairs"], "pairs", row=rw)
        count(f"{sname}_mixed_initial", f"{label}: mixed for the initial programs", s["mixed_initial"], "mixed_initial", prov[0], row=rw)
        count(f"{sname}_mixed_final", f"{label}: mixed for the final programs", s["mixed_final"], "mixed_final", prov[1], row=rw)
        count(f"{sname}_leave", f"{label}: mixed initially and constant finally", s["leave"], "mixed_initial_constant_final", prov[2], row=rw)
        count(f"{sname}_enter", f"{label}: constant initially and mixed finally", s["enter"], "constant_initial_mixed_final", prov[3], row=rw)
    rr = "row 'all 52, without the pairs that hold a restarted cell', task set all"
    O.num("restart_cells", "cells whose initial program is a replacement after a restart", thousands(n_restart_cells), n_restart_cells, "reports/r3_fb3/protocol_c14_cells.csv", "rows", "465")
    count("restart_pairs", "pairs of configuration and task that hold such a cell", n_restart_pairs, "pairs", "428", "", src, "row 'all 52, only the pairs that hold a restarted cell', task set all")
    O.num("restart_pairs_pct", "the same as a share of the pairs (%)", pct(n_restart_pairs, N), Fraction(100 * n_restart_pairs, N), src, "that row, pairs, over the pairs of the first row", "2.1")
    count("wo_restart_pairs", "without these pairs: pairs", Sr["pairs"], "pairs", "19,644", row=rr)
    count("wo_restart_mixed_initial", "without these pairs: mixed for the initial programs", Sr["mixed_initial"], "mixed_initial", "3,046", row=rr)
    count("wo_restart_mixed_final", "without these pairs: mixed for the final programs", Sr["mixed_final"], "mixed_final", "2,939", row=rr)
    count("wo_restart_mixed_both", "without these pairs: mixed for both", Sr["mixed_both"], "mixed_both", "2,253", row=rr)
    count("wo_restart_leave", "without these pairs: mixed initially and constant finally", Sr["leave"], "mixed_initial_constant_final", "793", row=rr)
    count("wo_restart_enter", "without these pairs: constant initially and mixed finally", Sr["enter"], "constant_initial_mixed_final", "686", row=rr)
    sg = "transitions_second_grading.csv"
    O.num("second_grading_cells", "cells whose two gradings of the final program differ", str(int(n_g2_differs)), int(n_g2_differs), sg, "cells_whose_two_gradings_differ", "8", "optional")
    O.num("second_grading_pairs", "pairs whose final state differs between the two gradings", str(int((SG != SF).sum())), int((SG != SF).sum()), sg, "pairs_whose_final_state_differs", "5", "optional")

    intro = ["Reading. The counts describe what differs between the initial and the final programs of a pair. They do not separate the "
             "contributions of the two calls. A second call is made only after a failed public check, and the share of mixed outcomes "
             "depends on the pass rate, which the second call raises. The net change is the difference of two totals. It falls in "
             f"{d[0]} configurations and rises in {d[1]}, and its interval includes zero when the models are resampled, so it gives no direction.", "",
             "Pooled table, all 52 configurations and 386 tasks (rows initial programs, columns final programs):", "",
             "| Initial \\ Final | Pass in all five | Mixed | Fail in all five | Total |", "|---|---|---|---|---|"]
    for i, name in enumerate(("Pass in all five", "Mixed", "Fail in all five")):
        intro.append(f"| {name} | " + " | ".join(thousands(int(x)) for x in M[i]) + f" | {thousands(int(M[i].sum()))} |")
    intro.append("| Total | " + " | ".join(thousands(int(x)) for x in M.sum(axis=0)) + f" | {thousands(N)} |")
    return O.finish(not a.no_write, intro)


if __name__ == "__main__":
    sys.exit(main())
