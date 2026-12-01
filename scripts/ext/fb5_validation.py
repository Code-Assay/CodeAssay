#!/usr/bin/env python3
"""Counts of syntax constructs that are typical of input checks, under the two prompts (item 10).

Specification: reports/r3_fb5/SPEC_validation.md. This analysis was specified after the results of the
study were known. It is exploratory and it is a
description. It carries no test.

Every stored final program of the 19 panel models that parses as Python and holds code is parsed with
the `ast` module of the standard library, and these nodes are counted:

  raise          `ast.Raise` nodes (raise statements)
  isinstance     `ast.Call` nodes whose function is the plain name `isinstance`
  guard          `ast.If` nodes whose body is exactly one statement, and that statement is `ast.Raise` or
                 `ast.Return` (an `elif` is an `ast.If` node and is counted in the same way; an `else`
                 branch does not matter)
  guard_raise    the guard nodes whose one statement is `ast.Raise`
  guard_return   the guard nodes whose one statement is `ast.Return`
  guard_no_else  the guard nodes without an `else` or `elif` branch
  if             all `ast.If` nodes
  statements     all nodes that are an instance of `ast.stmt`
  check_statements  statements that belong to the constructs above, each counted once: every raise
                 statement, every guard node, and the return statement of every guard_return node

The comparison of the prompts follows the code measures of the article (fb5_quality.py): for one model,
one prompt and one task the value is the mean over the final programs that pass the hidden tests; a model
is compared on the tasks with at least one passing program under each prompt; the value of a model is the
mean over these tasks of secure minus standard; the value of the panel is the unweighted mean over the
19 models. Intervals are 95% percentile intervals from 20,000 draws of the 386 tasks with the models
held fixed, the same draws for all models and constructs. The same is computed on the v1 and the v2 tasks
and, as a second program set, on all final programs that parse and hold code, whether they pass or not.

Reads   reports/r3/r3_cells.csv, reports/r3_fb5/quality_corrected.csv,
        .agent_runs/r3-<slug>-<std|sec>-rep<k>/cache/*.py   (the stored programs; read only)
Writes  only below reports/r3_fb5/: validation_programs.csv, validation_models.csv,
        validation_pooled.csv, validation_share.csv, validation_values.csv, NUMBERS_validation.md

No timestamp is written, so a second run on the same data gives the same bytes.

Run from the worktree root, after fb5_tools.py (about one minute with 8 workers):

    .venv/bin/python scripts/ext/fb5_validation.py
"""
from __future__ import annotations

import argparse
import ast
import csv
import sys
import warnings
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from fb3_stats_c20 import nanmean0  # noqa: E402
from fb3_stats_common import PROMPTS, ROOT, RUNS, Data, table  # noqa: E402
from fb5_quality import boot_means, pct, rnd  # noqa: E402

OUT = ROOT / "reports" / "r3_fb5"
SEED = 5318407          # base seed of this script; every use adds a stated offset
OFF_TASKS = 1           # task draws of the comparison of prompts (one set of draws for all constructs and sets)
NB = 20000              # bootstrap draws
CONSTRUCTS = [("raise", "raise statements"), ("isinstance", "isinstance calls"),
              ("guard", "guard clauses (if with a single raise or return)"),
              ("guard_raise", "guard clauses with a single raise"), ("guard_return", "guard clauses with a single return"),
              ("guard_no_else", "guard clauses without an else branch"), ("if", "if statements"),
              ("statements", "statements"), ("check_statements", "statements in raise statements and guard clauses"),
              ("lloc", "logical lines (stored value of the code measures)")]
COUNTED = [c for c, _ in CONSTRUCTS if c != "lloc"]
PRINTED = ("raise", "isinstance", "guard", "guard_raise")
SETS = [("passing", "final programs that pass the hidden tests"),
        ("parse_and_code", "final programs that parse and hold code")]
SCOPES = ("all tasks", "v1 tasks", "v2 tasks")


def count_constructs(source: str) -> dict[str, int] | None:
    """Counts of one program, or None if it does not parse."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(source)
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return None
    c = dict.fromkeys(COUNTED, 0)
    for node in ast.walk(tree):
        if isinstance(node, ast.stmt):
            c["statements"] += 1
        if isinstance(node, ast.Raise):
            c["raise"] += 1
            c["check_statements"] += 1
        elif isinstance(node, ast.If):
            c["if"] += 1
            if len(node.body) == 1 and isinstance(node.body[0], (ast.Raise, ast.Return)):
                c["guard"] += 1
                c["check_statements"] += 1
                if isinstance(node.body[0], ast.Raise):
                    c["guard_raise"] += 1
                else:
                    c["guard_return"] += 1
                    c["check_statements"] += 1
                if not node.orelse:
                    c["guard_no_else"] += 1
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "isinstance":
            c["isinstance"] += 1
    return c


def count_run(args: tuple[str, list[str]]) -> list[tuple]:
    run, tasks = args
    files = {f.name.split("__")[0]: f for f in sorted((RUNS / run / "cache").glob("*.py"))}
    out = []
    for task in tasks:
        f = files.get(task)
        if f is None:
            raise RuntimeError(f"{run}: no stored program for {task}")
        c = count_constructs(f.read_text(encoding="utf-8", errors="replace"))
        if c is None:
            raise RuntimeError(f"{run} {task}: the program does not parse, against quality_corrected.csv")
        out.append((run, task, c))
    return out


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def boot_weights(T: int) -> np.ndarray:
    """NB draws of the tasks with replacement, as counts per task (draws x tasks)."""
    rng = np.random.default_rng(SEED + OFF_TASKS)
    idx = rng.integers(0, T, size=(NB, T))
    W = np.zeros((NB, T))
    np.add.at(W, (np.repeat(np.arange(NB), T), idx.ravel()), 1.0)
    return W


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=8, help="processes that parse the programs (default 8)")
    a = ap.parse_args()
    warnings.simplefilter("ignore", category=RuntimeWarning)
    from fb6_inputs import need, primary_runs
    need("fb5_validation.py", programs=[r / "cache" for r in primary_runs("panel")])
    D = Data()
    src = OUT / "quality_corrected.csv"
    if not src.exists():
        raise SystemExit("reports/r3_fb5/quality_corrected.csv is missing. Run scripts/ext/fb5_tools.py first.")

    # ---- the programs: panel, parse and hold code
    meta: dict[tuple[str, str], dict] = {}
    by_run: dict[str, list[str]] = {}
    with open(src, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["model"] not in D.panel or r["parses"] != "1" or r["holds_code"] != "1":
                continue
            meta[(r["run"], r["task"])] = r
            by_run.setdefault(r["run"], []).append(r["task"])
    jobs = [(run, sorted(by_run[run])) for run in sorted(by_run)]
    # every program must be there before the worker processes start: an error inside a worker would not end the pool
    for run, tasks in jobs:
        have = {f.name.split("__")[0] for f in (RUNS / run / "cache").glob("*.py")}
        gone = [t for t in tasks if t not in have]
        if gone:
            raise SystemExit(f"fb5_validation.py: {run} holds no stored program for {len(gone)} tasks, the first is {gone[0]}. Nothing was written.")
    with Pool(a.workers) as pool:
        counted = [x for part in pool.map(count_run, jobs) for x in part]
    counted.sort(key=lambda x: (x[0], x[1]))

    # vals[set][construct][(model, prompt)] is (5, tasks), NaN where the program is not in the set
    vals = {s: {c: {(m, p): np.full((5, D.T), np.nan) for m in D.panel for p in PROMPTS} for c, _ in CONSTRUCTS}
            for s, _ in SETS}
    prog_rows = []
    n_set = dict.fromkeys([s for s, _ in SETS], 0)
    for run, task, c in counted:
        r = meta[(run, task)]
        k, i, key = int(r["rep"]) - 1, D.tidx[task], (r["model"], r["prompt"])
        passed = r["final_hidden_pass"] == "1"
        if passed != bool(D.F[r["model"]][r["prompt"]][k, i]):
            raise SystemExit("quality_corrected.csv and r3_cells.csv disagree on a passing cell")
        if passed and r["lloc"] == "":
            raise SystemExit("a passing program has no stored value for logical lines")
        full = dict(c, lloc=float(r["lloc"]) if r["lloc"] != "" else np.nan)
        for s in ("passing", "parse_and_code"):
            if s == "passing" and not passed:
                continue
            n_set[s] += 1
            for cname, _ in CONSTRUCTS:
                vals[s][cname][key][k, i] = full[cname]
        prog_rows.append([run, r["model"], r["prompt"], r["rep"], task, "v1" if D.v1[i] else "v2", int(passed), r["lloc"]]
                         + [c[x] for x in COUNTED])
    write_csv("validation_programs.csv", ["run", "model", "prompt", "rep", "task", "task_set", "final_hidden_pass", "lloc"]
              + COUNTED, prog_rows)

    # ---- secure minus standard
    W = boot_weights(D.T)
    masks = {"all tasks": np.ones(D.T, dtype=bool), "v1 tasks": D.v1, "v2 tasks": D.v2}
    mrows, prows, R = [], [], {}
    for s, slab in SETS:
        for cname, clab in CONSTRUCTS:
            V = {key: nanmean0(x) for key, x in vals[s][cname].items()}          # task value: mean over the programs
            Dm = np.array([V[(m, "sec")] - V[(m, "std")] for m in D.panel])       # NaN unless a value under both prompts
            Sm = np.array([np.where(np.isnan(Dm[j]), np.nan, V[(m, "std")]) for j, m in enumerate(D.panel)])
            point, boots = {}, {}
            for k, mk in masks.items():
                point[k] = np.array([np.nanmean(Dm[j][mk]) if (~np.isnan(Dm[j][mk])).any() else np.nan
                                     for j in range(len(D.panel))])
                boots[k] = boot_means(W, Dm, mk)
            ci_model = [pct(boots["all tasks"][:, j]) for j in range(len(D.panel))]
            for j, m in enumerate(D.panel):
                nv = {k: int((~np.isnan(Dm[j][mk])).sum()) for k, mk in masks.items()}
                mrows.append([s, cname, m, D.meta[m]["tier"], nv["all tasks"], f"{np.nanmean(Sm[j]):.4f}",
                              f"{point['all tasks'][j]:.4f}", f"{ci_model[j][0]:.4f}", f"{ci_model[j][1]:.4f}",
                              nv["v1 tasks"], "" if np.isnan(point["v1 tasks"][j]) else f"{point['v1 tasks'][j]:.4f}",
                              nv["v2 tasks"], "" if np.isnan(point["v2 tasks"][j]) else f"{point['v2 tasks'][j]:.4f}",
                              SEED + OFF_TASKS, NB])
            base = float(np.mean([np.nanmean(Sm[j]) for j in range(len(D.panel))]))
            for k, mk in masks.items():
                est = float(np.nanmean(point[k]))
                lo, hi = pct(np.nanmean(boots[k], axis=1))
                bk = float(np.mean([np.nanmean(Sm[j][mk]) for j in range(len(D.panel)) if (~np.isnan(Sm[j][mk])).any()]))
                above = sum(lo_ > 0 for lo_, hi_ in ci_model) if k == "all tasks" else ""
                below = sum(hi_ < 0 for lo_, hi_ in ci_model) if k == "all tasks" else ""
                R[(s, cname, k)] = {"est": est, "lo": lo, "hi": hi, "base": bk, "pos": int((point[k] > 0).sum()),
                                    "neg": int((point[k] < 0).sum()), "models": int((~np.isnan(point[k])).sum()),
                                    "min": float(np.nanmin(point[k])), "max": float(np.nanmax(point[k])),
                                    "argmin": D.panel[int(np.nanargmin(point[k]))], "argmax": D.panel[int(np.nanargmax(point[k]))],
                                    "above": above, "below": below}
                prows.append([s, cname, clab, k, R[(s, cname, k)]["models"], f"{bk:.4f}", f"{est:.4f}", f"{lo:.4f}", f"{hi:.4f}",
                              R[(s, cname, k)]["pos"], R[(s, cname, k)]["neg"], above, below,
                              "" if k != "all tasks" else len(D.panel) - above - below,
                              f"{R[(s, cname, k)]['min']:.4f}", R[(s, cname, k)]["argmin"], f"{R[(s, cname, k)]['max']:.4f}",
                              R[(s, cname, k)]["argmax"], f"{100 * est / bk:.2f}",
                              int(np.isnan(boots[k]).any(axis=1).sum()), SEED + OFF_TASKS, NB])
            est = float(np.nanmean(point["v1 tasks"]) - np.nanmean(point["v2 tasks"]))
            lo, hi = pct(np.nanmean(boots["v1 tasks"], axis=1) - np.nanmean(boots["v2 tasks"], axis=1))
            R[(s, cname, "v1 minus v2")] = {"est": est, "lo": lo, "hi": hi}
            prows.append([s, cname, clab, "v1 minus v2", len(D.panel), "", f"{est:.4f}", f"{lo:.4f}", f"{hi:.4f}", "", "", "",
                          "", "", "", "", "", "", "", "", SEED + OFF_TASKS, NB])
            R[(s, cname, "boot")] = np.nanmean(boots["all tasks"], axis=1)
    write_csv("validation_models.csv",
              ["program_set", "construct", "model", "tier", "tasks", "standard_prompt_mean", "mean_diff", "ci95_low", "ci95_high",
               "v1_tasks", "v1_mean_diff", "v2_tasks", "v2_mean_diff", "seed", "draws"], mrows)
    write_csv("validation_pooled.csv",
              ["program_set", "construct", "construct_label", "tasks", "models", "standard_prompt_mean_over_models",
               "mean_over_models", "ci95_low", "ci95_high", "models_higher_with_secure", "models_lower_with_secure",
               "model_intervals_above_zero", "model_intervals_below_zero", "model_intervals_with_zero", "lowest_model_diff",
               "lowest_model", "highest_model_diff", "highest_model", "relative_change_pct", "draws_where_a_model_has_no_task",
               "seed", "draws"], prows)

    # ---- share of the added statements that belong to the constructs
    # Both counts are counts of `ast.stmt` nodes, so the share needs no assumption about how a construct
    # maps to logical lines. The stored logical lines are given beside the statements for comparison only.
    srows, SH = [], {}
    for s, _ in SETS:
        for k in SCOPES:
            num, den, ll = R[(s, "check_statements", k)]["est"], R[(s, "statements", k)]["est"], R[(s, "lloc", k)]["est"]
            row = {"num": num, "den": den, "lloc": ll, "share": 100 * num / den}
            if k == "all tasks":
                b = 100 * R[(s, "check_statements", "boot")] / R[(s, "statements", "boot")]
                row["lo"], row["hi"] = pct(b)
            SH[(s, k)] = row
            srows.append([s, k, f"{num:.4f}", f"{den:.4f}", f"{row['share']:.2f}",
                          f"{row['lo']:.2f}" if "lo" in row else "", f"{row['hi']:.2f}" if "hi" in row else "", f"{ll:.4f}",
                          SEED + OFF_TASKS if "lo" in row else "", NB if "lo" in row else ""])
    write_csv("validation_share.csv",
              ["program_set", "tasks", "added_check_statements", "added_statements", "share_pct", "ci95_low", "ci95_high",
               "added_logical_lines", "seed", "draws"], srows)

    # ---- values meant for the article
    V = []

    def add(key: str, quantity: str, value: float, nd: int, source: str, sign: bool = False) -> None:
        V.append([key, quantity, rnd(value, nd, sign) if nd > 0 else str(int(round(value))), repr(float(value)), source])

    add("programs.passing", "passing final programs of the panel that were parsed", n_set["passing"], 0,
        "validation_programs.csv, rows with final_hidden_pass = 1")
    add("programs.parse_and_code", "final programs of the panel that parse and hold code", n_set["parse_and_code"], 0,
        "validation_programs.csv, all rows")
    for s, _ in SETS:
        for cname in PRINTED + ("if", "statements", "check_statements", "lloc"):
            for k in SCOPES:
                x = R[(s, cname, k)]
                srcsel = f"validation_pooled.csv, program_set={s};construct={cname};tasks={k}"
                tag = f"{s}.{cname}.{k.split()[0]}"
                add(tag + ".std", f"{cname}, {k}, mean per program under the standard prompt", x["base"], 2,
                    srcsel + ", standard_prompt_mean_over_models")
                add(tag + ".diff", f"{cname}, {k}, secure minus standard, mean over the models", x["est"], 2,
                    srcsel + ", mean_over_models", True)
                add(tag + ".lo", f"{cname}, {k}, lower bound of the 95% interval", x["lo"], 2, srcsel + ", ci95_low", True)
                add(tag + ".hi", f"{cname}, {k}, upper bound of the 95% interval", x["hi"], 2, srcsel + ", ci95_high", True)
                add(tag + ".pos", f"{cname}, {k}, models with a positive difference", x["pos"], 0,
                    srcsel + ", models_higher_with_secure")
                if k == "all tasks":
                    add(tag + ".above", f"{cname}, {k}, models whose unadjusted 95% interval lies above zero", x["above"], 0,
                        srcsel + ", model_intervals_above_zero")
            x = R[(s, cname, "v1 minus v2")]
            srcsel = f"validation_pooled.csv, program_set={s};construct={cname};tasks=v1 minus v2"
            add(f"{s}.{cname}.v1_minus_v2.diff", f"{cname}, v1 minus v2", x["est"], 2, srcsel + ", mean_over_models", True)
            add(f"{s}.{cname}.v1_minus_v2.lo", f"{cname}, v1 minus v2, lower bound", x["lo"], 2, srcsel + ", ci95_low", True)
            add(f"{s}.{cname}.v1_minus_v2.hi", f"{cname}, v1 minus v2, upper bound", x["hi"], 2, srcsel + ", ci95_high", True)
        for k in SCOPES:
            x = SH[(s, k)]
            add(f"{s}.share.{k.split()[0]}", f"share of the added statements that are check statements, {k} (percent)",
                x["share"], 1, f"validation_share.csv, program_set={s};tasks={k}, share_pct")
            if "lo" in x:
                add(f"{s}.share.{k.split()[0]}.lo", "lower bound of its 95% interval", x["lo"], 1,
                    f"validation_share.csv, program_set={s};tasks={k}, ci95_low")
                add(f"{s}.share.{k.split()[0]}.hi", "upper bound of its 95% interval", x["hi"], 1,
                    f"validation_share.csv, program_set={s};tasks={k}, ci95_high")
    write_csv("validation_values.csv", ["key", "quantity", "printed", "unrounded", "source"], V)

    # ---- NUMBERS file
    L = ["# Numbers of the count of input-check constructs (item 10)", "",
         "Written by `scripts/ext/fb5_validation.py`. Specification: `SPEC_validation.md`. All values are",
         "exploratory descriptions that were specified after the results of the study were known.",
         "A count of syntax nodes does not show what a statement checks, whether",
         "the check is needed, or that it is the cause of a change in another measure.", "",
         f"Programs parsed: {n_set['parse_and_code']:,} final programs of the 19 panel models that parse and hold code, of",
         f"which {n_set['passing']:,} pass the hidden tests. Intervals: 95% percentile, {NB:,} draws of the 386 tasks, models",
         f"held fixed, seed {SEED + OFF_TASKS}.", ""]
    for s, slab in SETS:
        L += [f"## Program set: {slab}", "",
              "Mean count per program, secure minus standard. Per model the mean is taken over the tasks with a value under "
              "both prompts, then the unweighted mean over the 19 models (`validation_pooled.csv`).", ""]
        for k in SCOPES:
            L += [f"{k.capitalize()}:", "",
                  table(["construct", "standard prompt", "secure minus standard", "95% interval", "models higher",
                         "model intervals above zero", "lowest and highest model", "unrounded"],
                        [[clab, rnd(R[(s, c, k)]["base"], 2), rnd(R[(s, c, k)]["est"], 2, True),
                          f"{rnd(R[(s, c, k)]['lo'], 2, True)} to {rnd(R[(s, c, k)]['hi'], 2, True)}",
                          f"{R[(s, c, k)]['pos']} of {R[(s, c, k)]['models']}", R[(s, c, k)]["above"],
                          f"{rnd(R[(s, c, k)]['min'], 2, True)} ({R[(s, c, k)]['argmin']}) to "
                          f"{rnd(R[(s, c, k)]['max'], 2, True)} ({R[(s, c, k)]['argmax']})",
                          f"{R[(s, c, k)]['est']:.4f} ({R[(s, c, k)]['lo']:.4f} to {R[(s, c, k)]['hi']:.4f})"]
                         for c, clab in CONSTRUCTS]), ""]
        L += ["V1 minus v2:", "",
              table(["construct", "difference", "95% interval"],
                    [[clab, rnd(R[(s, c, "v1 minus v2")]["est"], 2, True),
                      f"{rnd(R[(s, c, 'v1 minus v2')]['lo'], 2, True)} to {rnd(R[(s, c, 'v1 minus v2')]['hi'], 2, True)}"]
                     for c, clab in CONSTRUCTS]), "",
              "Share of the added statements that are raise statements or belong to a guard clause (`validation_share.csv`). "
              "Numerator and denominator are counts of statement nodes, so the share is a share of statements. It is not a "
              "share of the logical lines, which another tool counts by another rule.", "",
              table(["tasks", "added check statements", "added statements", "share (%)", "95% interval", "added logical lines"],
                    [[k, rnd(SH[(s, k)]["num"], 2, True), rnd(SH[(s, k)]["den"], 2, True), rnd(SH[(s, k)]["share"], 1),
                      f"{rnd(SH[(s, k)]['lo'], 1)} to {rnd(SH[(s, k)]['hi'], 1)}" if "lo" in SH[(s, k)] else "",
                      rnd(SH[(s, k)]["lloc"], 2, True)] for k in SCOPES]), ""]
    L += ["## All values with their source", "", table(["key", "quantity", "printed", "unrounded", "source"], V), ""]
    (OUT / "NUMBERS_validation.md").write_text("\n".join(L), encoding="utf-8")
    x = R[("passing", "lloc", "all tasks")]
    print(f"wrote {OUT.relative_to(ROOT)}/validation_*.csv and NUMBERS_validation.md; "
          f"programs {n_set['parse_and_code']} ({n_set['passing']} passing); "
          f"logical lines {x['est']:+.4f} ({x['lo']:+.4f} to {x['hi']:+.4f}), expected +5.4266 (+5.0372 to +5.8196)")


if __name__ == "__main__":
    main()
