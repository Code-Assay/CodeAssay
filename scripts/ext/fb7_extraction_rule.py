#!/usr/bin/env python3
"""The primary and the lenient extraction rule applied to the same stored first replies.

The 20 later runs of two models (Ministral 14B and Qwen3.6 35B, .agent_runs/sens_extract) used the
lenient rule and stored the raw reply of every call. The primary runs did not store raw replies. This
script applies both rules of `extract_code` (scripts/agents/openrouter_agent.py, imported, not copied) to
the stored first replies of the later runs and reports, per model and prompt:

  rule, calls fixed      the pass rate of the initial program on the hidden tests under the lenient rule
                         (the stored grade) and under the primary rule on the same replies. Under the primary
                         rule a reply that gives only a file path is a failure, a reply that gives the same
                         text as the lenient rule takes the stored grade, and a reply that gives another text
                         is not graded, so the value is a range.
  sets of runs, rule fixed   that value minus the pass rate of the initial program in the primary runs. This is
                         the difference between the two sets of runs under the same rule. It holds the
                         variation between calls and anything else that differs between the two sets.

Only the initial program can be compared. For the final program the second calls that the primary rule
would have made were not made. No stored program is executed, no test is computed, no p value is given.

The script also counts the replies that hold only a file path: in the primary runs from the stored
programs, by task set, and in the later runs under each rule.

Reads   .agent_runs/sens_extract/r3-<model>-<prompt>-rep<k>/   grades.csv, raw/*.txt, cache/, cache/attempt1/
        .agent_runs/r3-<model>-<prompt>-rep<k>/                  grades.csv, cache/, cache/attempt1/   (the two models)
        reports/r3/r3_sens_extract.csv                           stored values, for checks
Writes  reports/r3_fb7/extraction_rule_*.csv, NUMBERS_extraction_rule.md

It was specified after the results of the study were known
(reports/r3_fb7/SPEC_extraction_rule.md).

    .venv/bin/python scripts/ext/fb7_extraction_rule.py [--no-write]        (about one to two minutes, most of it reading files)
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import warnings
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agents"))

from fb3_stats_common import PROMPTS, R3, RUNS, Data, tf  # noqa: E402
from fb6_inputs import LENIENT_MODELS, files, lenient_runs, need, primary_runs  # noqa: E402
from fb6_rounding import fmt  # noqa: E402
from fb7_common import ROOT, Out, pct, thousands  # noqa: E402
from openrouter_agent import extract_code  # noqa: E402
from r3_stats import PATH_ONLY, short_file  # noqa: E402

GROUP = "extraction_rule"
MODELS = ("ministral-14b", "qwen36-35b")                 # order of the text
NAMES = {"ministral-14b": "Ministral 14B", "qwen36-35b": "Qwen3.6 35B"}
PROMPT_NAMES = {"std": "standard", "sec": "secure"}
STORED = R3 / "r3_sens_extract.csv"
SAME_PROGRAM, SAME_PATH, PATH_PROGRAM, OTHER = ("same text, a program", "same text, only a file path", "primary rule gives only a file path, lenient rule a program",
                                                 "primary rule gives another text")
CLASSES = (SAME_PROGRAM, SAME_PATH, PATH_PROGRAM, OTHER)


def rule(text: str, lenient: bool) -> str:
    """`extract_code` under the primary rule or under the lenient rule. The function reads the rule from the environment."""
    old = os.environ.pop("OPENROUTER_EXTRACT", None)
    try:
        if lenient:
            os.environ["OPENROUTER_EXTRACT"] = "lenient"
        with warnings.catch_warnings():                 # the lenient rule parses the reply, and a reply can hold an invalid escape sequence
            warnings.simplefilter("ignore", SyntaxWarning)
            return extract_code(text)
    finally:
        os.environ.pop("OPENROUTER_EXTRACT", None)
        if old is not None:
            os.environ["OPENROUTER_EXTRACT"] = old


def only_path(text: str) -> bool:
    """The test of `short_file` in r3_stats.py, applied to a text and not to a file."""
    return len(text.encode("utf-8")) <= 200 and bool(PATH_ONLY.match(text.strip()))


def by_task(folder: Path) -> dict[str, Path]:
    return {f.name.split("__")[0]: f for f in folder.glob("*.py")}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-write", action="store_true", help="compute and print, write nothing")
    a = ap.parse_args()
    later, prim = lenient_runs(), primary_runs(slugs=LENIENT_MODELS)
    need("fb7_extraction_rule.py", records=files(later + prim, "grades.csv"),
         programs=[r / sub for r in later + prim for sub in ("cache", "cache/attempt1")], tracked=[STORED])
    no_raw = [r for r in later if not (r / "raw").is_dir() or not any((r / "raw").glob("*__attempt1__*.txt"))]
    if no_raw:
        raise SystemExit(f"fb7_extraction_rule.py: the input data are not complete. Nothing was written.\n  {len(no_raw)} of {len(later)} later runs hold no "
                         f"raw replies, the first is {no_raw[0].relative_to(ROOT)}/raw. The raw replies of the later runs are not part of the code repository.")
    O = Out(GROUP, "fb7_extraction_rule.py", "two extraction rules on the same first replies")
    D = Data()
    v1 = {t for t, i in D.tidx.items() if D.v1[i]}
    N = 5 * D.T

    with open(STORED, encoding="utf-8", newline="") as f:
        stored = {(r["model"], r["rule"], r["prompt"]): r for r in csv.DictReader(f)}

    reply_rows, pass_rows, run_rows, path_rows, kept_rows = [], [], [], [], []
    res: dict[tuple[str, str], dict] = {}
    for s in MODELS:
        for p in PROMPTS:
            c = Counter()
            cls = {1: Counter(), 2: Counter()}
            per_run = []
            path_tasks_later = {"primary": Counter(), "lenient": Counter()}
            for k in range(1, 6):
                root = RUNS / "sens_extract" / f"r3-{s}-{p}-rep{k}"
                with open(root / "grades.csv", encoding="utf-8", newline="") as f:
                    grades = {r["task"]: r for r in csv.DictReader(f)}
                if set(grades) != set(D.tasks):
                    raise SystemExit(f"task set mismatch in {root.name}")
                initial, final = by_task(root / "cache" / "attempt1"), by_task(root / "cache")
                raws: dict[tuple[str, int], list[tuple[int, Path]]] = {}
                for f in (root / "raw").glob("*.txt"):
                    task, att, n = f.stem.split("__")
                    raws.setdefault((task, int(att.removeprefix("attempt"))), []).append((int(n), f))
                run = Counter()
                for task, g in grades.items():
                    c["cells"] += 1
                    lst = sorted(raws.get((task, 1), []), reverse=True)
                    if not lst:
                        c["cells without a stored first reply"] += 1
                        continue
                    c["cells with several stored first replies"] += len(lst) > 1
                    c["stored first replies"] += len(lst)
                    stored_initial = read(initial[task]).strip() if task in initial else None
                    c["cells with a stored initial program"] += stored_initial is not None
                    # the reply of the start that was kept: the last one whose program under the lenient rule is the stored initial program
                    pick = next((j for j, (_n, f) in enumerate(lst) if rule(read(f), True).strip() == stored_initial), None)
                    c["kept first reply found by its program"] += pick is not None
                    c["kept first reply is the last stored one"] += pick == 0
                    text = read(lst[pick or 0][1])
                    pr, le = rule(text, False), rule(text, True)
                    ok = tf(g["attempt1_hidden_pass"])
                    if pr == le:
                        kind = SAME_PATH if only_path(pr) else SAME_PROGRAM
                    else:
                        kind = PATH_PROGRAM if only_path(pr) else OTHER
                    cls[1][kind] += 1
                    c["lenient rule gives only a file path, primary rule does not"] += only_path(le) and not only_path(pr)
                    c["a stored initial program that is only a file path passes"] += only_path(le) and ok
                    for name, text_ in (("primary", pr), ("lenient", le)):
                        if only_path(text_):
                            path_tasks_later[name][task] += 1
                    run["lenient"] += ok
                    run["primary_low"] += ok and kind in (SAME_PROGRAM, SAME_PATH)
                    run["primary_high"] += (ok and kind in (SAME_PROGRAM, SAME_PATH)) or kind == OTHER
                    c["passing initial programs that the primary rule stores as a path"] += ok and kind == PATH_PROGRAM
                    # second reply of the kept start
                    lst2 = sorted(raws.get((task, 2), []), reverse=True)
                    c["cells with a second call"] += tf(g["repair_attempted"])
                    if lst2:
                        c["cells with a stored second reply"] += 1
                        c["stored second replies"] += len(lst2)
                        stored_final = read(final[task]).strip() if task in final else None
                        pick2 = next((j for j, (_n, f) in enumerate(lst2) if rule(read(f), True).strip() == stored_final), None)
                        c["kept second reply found by its program"] += pick2 is not None
                        t2 = read(lst2[pick2 or 0][1])
                        p2, l2 = rule(t2, False), rule(t2, True)
                        cls[2][(SAME_PATH if only_path(p2) else SAME_PROGRAM) if p2 == l2 else (PATH_PROGRAM if only_path(p2) else OTHER)] += 1
                per_run.append(run)
                for name, key in (("lenient rule (stored grade)", "lenient"), ("primary rule on the same replies, lower value", "primary_low"),
                                  ("primary rule on the same replies, upper value", "primary_high")):
                    run_rows.append([s, p, "later runs", name, k, D.T, run[key], f"{100 * run[key] / D.T:.4f}"])
            # primary runs of the same model and prompt
            pc = Counter()
            prim_run = []
            path_tasks_prim = Counter()
            for k in range(1, 6):
                root = RUNS / f"r3-{s}-{p}-rep{k}"
                with open(root / "grades.csv", encoding="utf-8", newline="") as f:
                    grades = {r["task"]: r for r in csv.DictReader(f)}
                if set(grades) != set(D.tasks):
                    raise SystemExit(f"task set mismatch in {root.name}")
                ip = {t for t, f in by_task(root / "cache" / "attempt1").items() if short_file(f) == "path"}
                fp = {t for t, f in by_task(root / "cache").items() if short_file(f) == "path" and tf(grades[t]["program_present"])}
                n_ok = sum(tf(g["attempt1_hidden_pass"]) for g in grades.values())
                prim_run.append(n_ok)
                pc["initial_pass"] += n_ok
                pc["initial_path"] += len(ip)
                pc["initial_path_v1"] += len(ip & v1)
                pc["final_path"] += len(fp)
                pc["final_path_initial_path"] += len(fp & ip)
                pc["final_path_initial_program"] += len(fp - ip)
                pc["path_program_passes"] += sum(tf(grades[t]["attempt1_hidden_pass"]) for t in ip) + sum(tf(grades[t]["final_hidden_pass"]) for t in fp)
                path_tasks_prim.update(ip)
                run_rows.append([s, p, "primary runs", "primary rule (stored grade)", k, D.T, n_ok, f"{100 * n_ok / D.T:.4f}"])

            for att in (1, 2):
                n = sum(cls[att].values())
                reply_rows.append([s, p, "first" if att == 1 else "second", n] + [cls[att][x] for x in CLASSES]
                                  + [cls[att][SAME_PROGRAM] + cls[att][SAME_PATH], cls[att][SAME_PATH] + cls[att][PATH_PROGRAM]])
            tot = {key: sum(r[key] for r in per_run) for key in ("lenient", "primary_low", "primary_high")}
            low, high = Fraction(100 * tot["primary_low"], N), Fraction(100 * tot["primary_high"], N)
            len_pct, prim_pct = Fraction(100 * tot["lenient"], N), Fraction(100 * pc["initial_pass"], N)
            runs_low = [100 * r["primary_low"] / D.T for r in per_run]
            runs_prim = [100 * x / D.T for x in prim_run]
            pass_rows.append([s, p, N, tot["lenient"], f"{float(len_pct):.4f}", tot["primary_low"], tot["primary_high"], f"{float(low):.4f}", f"{float(high):.4f}",
                              cls[1][OTHER], pc["initial_pass"], f"{float(prim_pct):.4f}",
                              f"{float(len_pct - high):.4f}", f"{float(len_pct - low):.4f}", f"{float(low - prim_pct):.4f}", f"{float(high - prim_pct):.4f}",
                              f"{min(runs_low):.4f}", f"{max(runs_low):.4f}", f"{min(runs_prim):.4f}", f"{max(runs_prim):.4f}",
                              c["passing initial programs that the primary rule stores as a path"]])
            n_primary_path = cls[1][SAME_PATH] + cls[1][PATH_PROGRAM]
            for label, cnt_tasks, total in (("primary runs, stored initial programs", path_tasks_prim, pc["initial_path"]),
                                            ("later runs, primary rule on the stored first replies", path_tasks_later["primary"], n_primary_path),
                                            ("later runs, lenient rule (stored initial programs)", path_tasks_later["lenient"], sum(path_tasks_later["lenient"].values()))):
                on_v1 = sum(n for t, n in cnt_tasks.items() if t in v1)
                path_rows.append([s, p, label, N, total, on_v1, total - on_v1, len(cnt_tasks), sum(n == 5 for n in cnt_tasks.values())])
            kept_rows.append([s, p] + [c[x] for x in ("cells", "cells without a stored first reply", "stored first replies", "cells with several stored first replies",
                                                      "cells with a stored initial program", "kept first reply found by its program", "kept first reply is the last stored one",
                                                      "cells with a second call", "cells with a stored second reply", "stored second replies", "kept second reply found by its program")])
            res[(s, p)] = dict(c=c, cls=cls, tot=tot, low=low, high=high, len_pct=len_pct, prim_pct=prim_pct, pc=pc, n_primary_path=n_primary_path,
                               runs_low=runs_low, runs_prim=runs_prim, lenient_path=sum(path_tasks_later["lenient"].values()),
                               qwen_v2_path=pc["initial_path"] - pc["initial_path_v1"])
            # checks
            st_l, st_p = stored[(s, "lenient", p)], stored[(s, "primary", p)]
            src = "reports/r3/r3_sens_extract.csv"
            O.check(f"{s} {p}: cells of the later runs", N, c["cells"])
            O.check(f"{s} {p}: cells of the later runs without a stored first reply", 0, c["cells without a stored first reply"])
            O.check(f"{s} {p}: first replies whose program under the lenient rule is the stored initial program", N, c["kept first reply found by its program"])
            O.check(f"{s} {p}: second replies whose program under the lenient rule is the stored final program", c["cells with a stored second reply"], c["kept second reply found by its program"])
            O.check(f"{s} {p}: cells with a second call and cells with a stored second reply", c["cells with a second call"], c["cells with a stored second reply"])
            O.check(f"{s} {p}: later runs, initial pass rate under the lenient rule (stored)", st_l["initial_%"], f"{float(len_pct):.2f}", src)
            O.check(f"{s} {p}: later runs, stored initial programs that are only a path (stored)", int(st_l["path-only_first_attempts"]), res[(s, p)]["lenient_path"], src)
            O.check(f"{s} {p}: primary runs, initial pass rate (stored)", st_p["initial_%"], f"{float(prim_pct):.2f}", src)
            O.check(f"{s} {p}: primary runs, initial programs that are only a path (stored)", int(st_p["path-only_first_attempts"]), pc["initial_path"], src)
            O.check(f"{s} {p}: primary runs, final programs that are only a path (stored)", int(st_p["path-only_final_programs"]), pc["final_path"], src)
            O.check(f"{s} {p}: programs that are only a path and pass the hidden tests", 0, pc["path_program_passes"] + c["a stored initial program that is only a file path passes"])
            O.check(f"{s} {p}: replies for which the lenient rule gives a path and the primary rule does not", 0, c["lenient rule gives only a file path, primary rule does not"])

    O.csv("extraction_rule_replies.csv", ["model", "prompt", "reply", "replies_of_the_kept_start", "same_text_a_program", "same_text_only_a_path",
                                          "primary_only_a_path_lenient_a_program", "primary_another_text", "same_text_under_both_rules", "primary_rule_gives_only_a_path"], reply_rows)
    O.csv("extraction_rule_initial_pass.csv",
          ["model", "prompt", "cells", "passes_lenient_rule", "pct_lenient_rule", "passes_primary_rule_low", "passes_primary_rule_high", "pct_primary_rule_low", "pct_primary_rule_high",
           "replies_not_graded_under_primary_rule", "passes_primary_runs", "pct_primary_runs", "rule_effect_points_low", "rule_effect_points_high",
           "later_minus_primary_runs_same_rule_points_low", "later_minus_primary_runs_same_rule_points_high",
           "later_runs_primary_rule_lowest_run_pct", "later_runs_primary_rule_highest_run_pct", "primary_runs_lowest_run_pct", "primary_runs_highest_run_pct",
           "passing_initial_programs_stored_as_a_path_by_the_primary_rule"], pass_rows)
    O.csv("extraction_rule_runs.csv", ["model", "prompt", "set_of_runs", "rule", "repetition", "cells", "initial_passes", "initial_pass_pct"], run_rows)
    O.csv("extraction_rule_paths.csv", ["model", "prompt", "replies", "cells", "only_a_path", "on_published_tasks", "on_new_tasks", "tasks_with_at_least_one", "tasks_with_five_of_five"], path_rows)
    O.csv("extraction_rule_kept_reply.csv", ["model", "prompt", "cells", "cells_without_first_reply", "stored_first_replies", "cells_with_several_first_replies",
                                             "cells_with_stored_initial_program", "kept_first_reply_found_by_its_program", "kept_first_reply_is_the_last_stored_one",
                                             "cells_with_second_call", "cells_with_stored_second_reply", "stored_second_replies", "kept_second_reply_found_by_its_program"], kept_rows)
    final_rows = [[s, p, res[(s, p)]["pc"]["final_path"], res[(s, p)]["pc"]["final_path_initial_path"], res[(s, p)]["pc"]["final_path_initial_program"]] for s in MODELS for p in PROMPTS]
    O.csv("extraction_rule_final_paths.csv", ["model", "prompt", "final_programs_only_a_path", "of_these_initial_program_also_a_path", "of_these_initial_program_not_a_path"], final_rows)

    # ---------------------------------------------------------------- values for the article
    ip, rp, pp, fp = "extraction_rule_initial_pass.csv", "extraction_rule_replies.csv", "extraction_rule_paths.csv", "extraction_rule_final_paths.csv"
    q = [res[("qwen36-35b", p)] for p in PROMPTS]
    same = sum(x["cls"][1][SAME_PROGRAM] + x["cls"][1][SAME_PATH] for x in q)
    same_path = sum(x["cls"][1][SAME_PATH] for x in q)
    O.num("qwen_first_replies", "Qwen3.6 35B, later runs: first replies (both prompts)", thousands(2 * N), 2 * N, rp, "rows qwen36-35b, first, replies_of_the_kept_start", "3,860")
    O.num("qwen_same_text", "of these, both rules give the same text", thousands(same), same, rp, "rows qwen36-35b, first, same_text_under_both_rules", "3,845")
    O.num("qwen_same_text_path", "of these, the same text is only a file path", thousands(same_path), same_path, rp, "rows qwen36-35b, first, same_text_only_a_path", "",
          "so the two rules take the same program from the difference of the two values")
    O.num("qwen_same_program", "both rules take the same program", thousands(same - same_path), same - same_path, rp, "rows qwen36-35b, first, same_text_a_program", "")
    for s in MODELS:
        for p in PROMPTS:
            r = res[(s, p)]
            tag, who, row = f"{s.split('-')[0]}_{p}", f"{NAMES[s]}, {PROMPT_NAMES[p]} prompt", f"row {s} {p}"
            prov = {("ministral-14b", "std"): ("47.0", "30.4 to 30.6", "29.6", "446 or 445", "455"), ("ministral-14b", "sec"): ("43.6", "39.4", "39.0", "100", "104"),
                    ("qwen36-35b", "std"): ("69.0", "69.0 to 69.2", "", "75", "85"), ("qwen36-35b", "sec"): ("59.6", "59.0 to 59.6", "", "364", "365")}[(s, p)]
            O.num(f"{tag}_lenient", f"{who}: initial pass rate, later runs, lenient rule (%)", fmt(r["len_pct"], 1), r["len_pct"], ip, f"{row}, pct_lenient_rule", prov[0], "printed before")
            printed = fmt(r["low"], 1) if r["low"] == r["high"] else f"{fmt(r['low'], 1)} to {fmt(r['high'], 1)}"
            O.num(f"{tag}_primary_rule", f"{who}: initial pass rate, the same replies under the primary rule (%)", printed,
                  f"{float(r['low']):.6f}" if r["low"] == r["high"] else f"{float(r['low']):.6f} to {float(r['high']):.6f}", ip, f"{row}, pct_primary_rule_low and _high", prov[1],
                  f"{r['cls'][1][OTHER]} replies give another text under the primary rule and are not graded" if r["cls"][1][OTHER] else "")
            O.num(f"{tag}_primary_runs", f"{who}: initial pass rate, primary runs (%)", fmt(r["prim_pct"], 1), r["prim_pct"], ip, f"{row}, pct_primary_runs", prov[2], "printed before")
            lo, hi = r["len_pct"] - r["high"], r["len_pct"] - r["low"]
            O.num(f"{tag}_rule_effect", f"{who}: lenient rule minus primary rule on the same replies (points)",
                  fmt(lo, 1, sign=True) if lo == hi else f"{fmt(lo, 1, sign=True)} to {fmt(hi, 1, sign=True)}",
                  f"{float(lo):.6f}" if lo == hi else f"{float(lo):.6f} to {float(hi):.6f}", ip, f"{row}, rule_effect_points_low and _high")
            lo, hi = r["low"] - r["prim_pct"], r["high"] - r["prim_pct"]
            O.num(f"{tag}_sets_of_runs", f"{who}: later runs minus primary runs under the primary rule, the difference between the two sets of runs (points)",
                  fmt(lo, 1, sign=True) if lo == hi else f"{fmt(lo, 1, sign=True)} to {fmt(hi, 1, sign=True)}",
                  f"{float(lo):.6f}" if lo == hi else f"{float(lo):.6f} to {float(hi):.6f}", ip, f"{row}, later_minus_primary_runs_same_rule_points_low and _high", "",
                  f"single runs: later runs {fmt(min(r['runs_low']), 1)} to {fmt(max(r['runs_low']), 1)} (lower value), primary runs {fmt(min(r['runs_prim']), 1)} to {fmt(max(r['runs_prim']), 1)}")
            O.num(f"{tag}_path_later", f"{who}: first replies of the later runs for which the primary rule gives only a file path", thousands(r["n_primary_path"]), r["n_primary_path"],
                  rp, f"{row}, first, primary_rule_gives_only_a_path", prov[3],
                  f"in {r['cls'][1][PATH_PROGRAM]} of them the lenient rule finds a program, in {r['cls'][1][SAME_PATH]} both rules give the path")
            O.num(f"{tag}_path_primary", f"{who}: initial programs of the primary runs that are only a file path", thousands(r["pc"]["initial_path"]), r["pc"]["initial_path"],
                  pp, f"{row}, primary runs, only_a_path", prov[4], "printed before")
    for s, p, prov in (("ministral-14b", "std", "90"), ("qwen36-35b", "std", "49"), ("ministral-14b", "sec", "51"), ("qwen36-35b", "sec", "101")):
        r = res[(s, p)]["pc"]
        O.num(f"{s.split('-')[0]}_{p}_final_path_after_program", f"{NAMES[s]}, {PROMPT_NAMES[p]} prompt, primary runs: final programs that are only a path where the initial program was not a path "
              f"(of {r['final_path']} final programs that are only a path)", str(r["final_path_initial_program"]), r["final_path_initial_program"], fp, f"row {s} {p}, of_these_initial_program_not_a_path", prov,
              "optional, for the sentence on the final programs that are a path")
    r = res[("qwen36-35b", "sec")]
    O.num("qwen_sec_path_new_tasks", "Qwen3.6 35B, secure prompt, primary runs: initial programs that are only a path on the new tasks", str(r["qwen_v2_path"]), r["qwen_v2_path"],
          pp, "row qwen36-35b sec, primary runs, on_new_tasks", "329", f"of {r['pc']['initial_path']}; optional")
    m = res[("ministral-14b", "std")]
    intro = ["Reading. The rule effect holds the calls fixed: both rules are applied to the same stored first replies of the later runs. It is measured on the later "
             "replies and is assumed, not shown, to be similar for the replies of the primary runs, which were not stored. The difference between the two sets of "
             "runs under the same rule holds the variation between calls and anything else that differs between the two sets, such as the time of the runs. "
             "Only the initial program is compared. No test was computed.", "",
             f"On the count of replies that hold only a path (Ministral 14B, standard prompt, later runs). The primary rule gives only a file path for {m['n_primary_path']} "
             f"first replies. In {m['cls'][1][PATH_PROGRAM]} of them the lenient rule finds a program. In {m['cls'][1][SAME_PATH]} the reply holds nothing but the path, so both rules give the path. "
             f"The count that compares with the {m['pc']['initial_path']} initial programs of the primary runs that are only a path is {m['n_primary_path']}."]
    return O.finish(not a.no_write, intro)


if __name__ == "__main__":
    sys.exit(main())
