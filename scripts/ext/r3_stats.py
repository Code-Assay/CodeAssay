#!/usr/bin/env python3
"""Statistics for the CodeAssay r3 corpus (journal extension).

Reads   .agent_runs/r3-<slug>-<std|sec>-rep<k>/{grades.csv,events.jsonl}
        .agent_runs/r3-<slug>-<std|sec>-rep<k>/cache/ and cache/attempt1/   (stored programs of 200 bytes or less)
        configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json
        reports/r2_repair_audit.csv   (the frozen r2 corpus, per task)
Writes  reports/r3/r3_cells.csv            one row per model, prompt, repetition, task
        reports/r3/r3_runs.csv             one row per run (programs, passes, tokens, errors)
        reports/r3/r3_config_summary.csv   one row per model and prompt
        reports/r3/r3_reliability.csv      agreement across the five repetitions
        reports/r3/r3_items.csv            difficulty and discrimination per task
        reports/r3/r3_prompt_effect.csv    standard versus secure prompt per model
        reports/r3/r3_bridge.csv           r2 versus bridge on the 185 published tasks
        reports/r3/r3_pairwise.csv         pairwise model contrasts per task set
        reports/r3_stats.md                the report

Outcome. A cell is one program graded on the hidden tests. `initial` is the first
attempt, `final` is the program after at most one public-test-guided repair. `final`
is the primary outcome, as in the published study. A task with no program fails.
Each final program was graded twice on the hidden tests; the first grading is used and
the count of disagreements is reported.

Unit of analysis. Repetitions at temperature 0 are not independent samples of a
model's ability. Tests between models or prompts therefore use one value per task
(the majority outcome over the five repetitions for exact McNemar tests, the mean over
repetitions for risk differences), and intervals come from a bootstrap over tasks.
Holm correction is applied within each family of tests named in the report.

All resampling uses fixed seeds, and no timestamp is written, so a rerun on the same
corpus gives the same bytes.

Run:  .venv/bin/python scripts/ext/r3_stats.py

The script stops before it writes anything if a run record or a folder of stored programs is missing.
The stored programs are read only to count replies that hold a file path and no code, and these counts
appear only in reports/r3_stats.md. With --no-programs the stored programs are not needed: the CSV files
are written and reports/r3_stats.md is left as it is.
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from exact_ranks import codes  # noqa: E402
RUNS = ROOT / ".agent_runs"
OUT = ROOT / "reports" / "r3"
REPORT = ROOT / "reports" / "r3_stats.md"
REPS = [1, 2, 3, 4, 5]
PROMPTS = ["std", "sec"]
NBOOT = 2000
R2_SLUG = {"bridge-gpt4o": "r2-gpt4o", "bridge-gpt4omini": "r2-gpt4omini", "bridge-gpt56sol": "r2-gpt56sol",
           "bridge-haiku45": "r2-haiku45", "bridge-sonnet45": "r2-sonnet45", "bridge-sonnet5": "r2-sonnet5",
           "bridge-gemini25": "r2-gemini25"}
TIER_ORDER = {"large": 0, "medium": 1, "small": 2, "bridge": 3}


# ---------------------------------------------------------------- helpers

def tf(x) -> bool:
    return str(x) == "True"


def pct(x: float, d: int = 1) -> str:
    return f"{100 * x:.{d}f}"


def fmt_p(p: float) -> str:
    if p != p:
        return "n/a"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvals[i]))
        adj[i] = running
    return adj


def mcnemar_exact(a: np.ndarray, b: np.ndarray) -> tuple[int, int, float]:
    """a, b boolean per task. Returns (a only, b only, two-sided exact p)."""
    n10 = int(np.sum(a & ~b))
    n01 = int(np.sum(~a & b))
    n = n10 + n01
    if n == 0:
        return n10, n01, 1.0
    p = float(stats.binomtest(min(n10, n01), n, 0.5).pvalue)
    return n10, n01, p


def boot_ci_diff(x: np.ndarray, y: np.ndarray, seed: int) -> tuple[float, float]:
    """Percentile interval for mean(x - y), resampling tasks."""
    rng = np.random.default_rng(seed)
    d = x - y
    idx = rng.integers(0, len(d), size=(NBOOT, len(d)))
    m = d[idx].mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def boot_ci_mean(x: np.ndarray, seed: int) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(NBOOT, len(x)))
    m = x[idx].mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def fleiss_kappa(counts: np.ndarray, n_raters: int) -> float:
    """counts: tasks x 2 (fail, pass) over n_raters repetitions."""
    n_items = counts.shape[0]
    p_j = counts.sum(axis=0) / (n_items * n_raters)
    p_i = (np.sum(counts * counts, axis=1) - n_raters) / (n_raters * (n_raters - 1))
    p_bar = p_i.mean()
    p_e = float(np.sum(p_j * p_j))
    if p_e >= 1.0:
        return float("nan")
    return float((p_bar - p_e) / (1 - p_e))


def kendall(a, b) -> float:
    """Kendall tau-b. The values are coded first, so that equal values tie (scripts/ext/exact_ranks.py)."""
    r = stats.kendalltau(codes(a), codes(b))
    return float(r.statistic)


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


# ---------------------------------------------------------------- loading

def load_panel() -> list[dict]:
    models = json.loads((ROOT / "configs" / "r3_panel.json").read_text())["models"]
    for m in models:
        m["group"] = m["tier"] if m["arm"] == "panel" else "bridge"
    return models


def load_tasks() -> tuple[list[str], dict[str, str], dict[str, str]]:
    c1 = json.loads((ROOT / "tasks" / "categories.json").read_text())
    c2 = json.loads((ROOT / "tasks" / "categories_v2.json").read_text())
    cat = {**c1, **c2}
    tset = {**{t: "v1" for t in c1}, **{t: "v2" for t in c2}}
    return sorted(cat), cat, tset


PATH_ONLY = re.compile(r"^[\w./\\-]+\.py$")


def short_file(path: Path) -> str:
    """Classify a stored program that holds no code: 'path' (only a file path), 'text' (one short line), ''."""
    try:
        if path.stat().st_size > 200:
            return ""
        s = path.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return ""
    if PATH_ONLY.match(s):
        return "path"
    if "\n" not in s and len(s) < 80 and "def " not in s and "import" not in s:
        return "text"
    return ""


def load_run(slug: str, prompt: str, rep: int, v1_tasks: set[str]) -> tuple[dict[str, dict], dict]:
    root = RUNS / f"r3-{slug}-{prompt}-rep{rep}"
    grades = {r["task"]: r for r in csv.DictReader(open(root / "grades.csv", encoding="utf-8"))}
    ev = Counter()
    tok = Counter()
    err = Counter()
    finish = Counter()
    served = Counter()
    provider = Counter()
    first_len_noprog = 0
    wall = []
    for line in open(root / "events.jsonl", encoding="utf-8"):
        e = json.loads(line)
        kind = e.get("event")
        ev[kind] += 1
        if kind == "api_call":
            if e.get("task_id") in v1_tasks:
                tok["reasoning_v1"] += int(e.get("reasoning_tokens") or 0)
                tok["completion_v1"] += int(e.get("completion_tokens") or 0)
            tok["prompt"] += int(e.get("prompt_tokens") or 0)
            tok["completion"] += int(e.get("completion_tokens") or 0)
            tok["reasoning"] += int(e.get("reasoning_tokens") or 0)
            tok["calls_with_reasoning"] += 1 if int(e.get("reasoning_tokens") or 0) > 0 else 0
            tok["cost"] += float(e.get("cost_usd") or 0.0)
            finish[str(e.get("finish_reason"))] += 1
            if e.get("served_model"):
                served[str(e.get("served_model"))] += 1
            if e.get("serving_provider"):
                provider[str(e.get("serving_provider"))] += 1
            if str(e.get("finish_reason")) == "length":
                tok["length_stops"] += 1
                if tf(e.get("empty_code")):
                    first_len_noprog += 1
            if e.get("wall_s") is not None:
                wall.append(float(e["wall_s"]))
        elif kind == "api_error":
            err[str(e.get("error_type"))] += 1
    short = Counter()
    a1_path_tasks: set[str] = set()
    final_path_tasks: set[str] = set()
    for f in (root / "cache" / "attempt1").glob("*.py"):
        k = short_file(f)
        if k:
            short["a1_" + k] += 1
            if k == "path":
                a1_path_tasks.add(f.name.split("__")[0])
    for f in (root / "cache").glob("*.py"):
        k = short_file(f)
        if k:
            short["final_" + k] += 1
            if k == "path":
                final_path_tasks.add(f.name.split("__")[0])
            if tf(grades.get(f.name.split("__")[0], {}).get("final_hidden_pass")):
                short["final_pass"] += 1
    info = {"a1_path_tasks": a1_path_tasks, "final_path_tasks": final_path_tasks, "short": short, "events": ev, "tok": tok, "err": err, "finish": finish, "served": served, "provider": provider,
            "length_empty": first_len_noprog, "wall_median": float(np.median(wall)) if wall else float("nan")}
    return grades, info


def load_r2() -> dict[tuple[str, str], dict[str, dict]]:
    out: dict[tuple[str, str], dict[str, dict]] = defaultdict(dict)
    with open(ROOT / "reports" / "r2_repair_audit.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[(r["run"].rsplit("-", 1)[0], r["prompt"])][r["task"]] = r
    return out


# ---------------------------------------------------------------- main

def main() -> None:
    import argparse
    from fb6_inputs import files, need, primary_runs
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-programs", action="store_true",
                    help="run without the stored programs: write the CSV files only and leave reports/r3_stats.md as it is")
    args = ap.parse_args()
    runs = primary_runs()
    need("r3_stats.py", records=files(runs, "grades.csv", "events.jsonl"),
         programs=[] if args.no_programs else [r / "cache" for r in runs] + [r / "cache" / "attempt1" for r in runs],
         tracked=[ROOT / "reports" / "r2_repair_audit.csv", OUT / "r3_quality.csv"])
    models = load_panel()
    tasks, cat, tset = load_tasks()
    T = len(tasks)
    tidx = {t: i for i, t in enumerate(tasks)}
    v1 = np.array([tset[t] == "v1" for t in tasks])
    v2 = ~v1
    sets = {"all": np.ones(T, dtype=bool), "v1": v1, "v2": v2}
    slugs = [m["slug"] for m in models]
    v1_set = {t for t in tasks if tset[t] == "v1"}
    meta = {m["slug"]: m for m in models}
    panel = [s for s in slugs if meta[s]["arm"] == "panel"]
    bridge = [s for s in slugs if meta[s]["arm"] == "bridge"]

    # arrays: slug -> prompt -> (rep, task) boolean
    fin: dict[str, dict[str, np.ndarray]] = {}
    ini: dict[str, dict[str, np.ndarray]] = {}
    present: dict[str, dict[str, np.ndarray]] = {}
    repaired: dict[str, dict[str, np.ndarray]] = {}
    a1path: dict[str, dict[str, np.ndarray]] = {}
    finpath: dict[str, dict[str, np.ndarray]] = {}
    runinfo: dict[tuple[str, str, int], dict] = {}
    cells: list[list] = []
    disagreements: list[tuple[str, str]] = []
    for s in slugs:
        fin[s], ini[s], present[s], repaired[s] = {}, {}, {}, {}
        a1path[s], finpath[s] = {}, {}
        for p in PROMPTS:
            F = np.zeros((5, T), dtype=bool)
            I = np.zeros((5, T), dtype=bool)
            P = np.zeros((5, T), dtype=bool)
            R = np.zeros((5, T), dtype=bool)
            AP = np.zeros((5, T), dtype=bool)
            FP = np.zeros((5, T), dtype=bool)
            for k in REPS:
                grades, info = load_run(s, p, k, v1_set)
                if set(grades) != set(tasks):
                    raise SystemExit(f"task set mismatch in r3-{s}-{p}-rep{k}")
                runinfo[(s, p, k)] = info
                for t in info["a1_path_tasks"]:
                    AP[k - 1, tidx[t]] = True
                for t in info["final_path_tasks"]:
                    FP[k - 1, tidx[t]] = True
                for t in tasks:
                    g = grades[t]
                    i = tidx[t]
                    F[k - 1, i] = tf(g["final_hidden_pass"])
                    I[k - 1, i] = tf(g["attempt1_hidden_pass"])
                    P[k - 1, i] = tf(g["program_present"])
                    R[k - 1, i] = tf(g["repair_attempted"])
                    if g["final_hidden_pass"] != g["final_hidden_pass_regrade"]:
                        disagreements.append((f"r3-{s}-{p}-rep{k}", t))
                    cells.append([s, meta[s]["arm"], meta[s]["group"], p, k, t, tset[t], cat[t],
                                  int(P[k - 1, i]), int(I[k - 1, i]), int(F[k - 1, i]),
                                  int(tf(g["final_hidden_pass_regrade"])), int(R[k - 1, i])])
            fin[s][p], ini[s][p], present[s][p], repaired[s][p] = F, I, P, R
            a1path[s][p], finpath[s][p] = AP, FP & P
    write_csv("r3_cells.csv", ["model", "arm", "group", "prompt", "rep", "task", "task_set", "category",
                               "program_present", "initial_hidden_pass", "final_hidden_pass",
                               "final_hidden_pass_regrade", "repair_attempted"], cells)

    L: list[str] = []
    A = L.append
    A("# CodeAssay r3 statistics")
    A("")
    A("Generated by `scripts/ext/r3_stats.py` from the 260 graded r3 runs. Do not edit by hand.")
    A("")
    A(f"Corpus: {len(slugs)} models ({len(panel)} open-weight panel models, {len(bridge)} bridge models), "
      f"2 prompts, 5 repetitions, {T} tasks ({int(v1.sum())} published v1 tasks, {int(v2.sum())} new v2 tasks). "
      f"That is {len(slugs) * 2 * 5} runs and {len(cells)} graded cells.")
    A("")
    A("Outcome: `final` is the hidden-test result after at most one public-test-guided repair (primary). "
      "`initial` is the hidden-test result of the first attempt. A task with no program counts as a failure.")
    A("")

    # ------------------------------------------------------------ 1. runs
    run_rows = []
    tot = Counter()
    err_all = Counter()
    for s in slugs:
        for p in PROMPTS:
            for k in REPS:
                info = runinfo[(s, p, k)]
                F, I, P, R = fin[s][p][k - 1], ini[s][p][k - 1], present[s][p][k - 1], repaired[s][p][k - 1]
                tok = info["tok"]
                fixed = int(np.sum(~I & F))
                broken = int(np.sum(I & ~F))
                run_rows.append([f"r3-{s}-{p}-rep{k}", s, meta[s]["group"], p, k, int(P.sum()), int(I.sum()),
                                 int(F.sum()), int(R.sum()), fixed, broken, info["events"]["api_call"],
                                 info["events"]["api_error"], info["events"]["driver_reissue"],
                                 tok["prompt"], tok["completion"], tok["reasoning"], tok["length_stops"],
                                 info["length_empty"], f"{tok['cost']:.4f}", f"{info['wall_median']:.2f}",
                                 ";".join(sorted(info["provider"])), ";".join(sorted(info["served"])),
                                 ";".join(f"{a}:{b}" for a, b in sorted(info["err"].items()))])
                tot["calls"] += info["events"]["api_call"]
                tot["errors"] += info["events"]["api_error"]
                tot["reissues"] += info["events"]["driver_reissue"]
                tot["cost"] += tok["cost"]
                tot["length"] += tok["length_stops"]
                tot["noprog"] += int((~P).sum())
                err_all.update(info["err"])
    write_csv("r3_runs.csv", ["run", "model", "group", "prompt", "rep", "programs", "initial_pass", "final_pass",
                              "repairs_attempted", "repair_fail_to_pass", "repair_pass_to_fail", "api_calls",
                              "api_errors", "driver_reissues", "prompt_tokens", "completion_tokens",
                              "reasoning_tokens", "length_stops", "length_stops_without_code", "cost_usd",
                              "median_wall_s", "serving_provider", "served_model", "error_types"], run_rows)
    A("## 1. Corpus and infrastructure")
    A("")
    A(f"- API calls that returned a response: {tot['calls']}. Calls that failed at the provider or the network: "
      f"{tot['errors']}. Tasks reissued by the driver: {tot['reissues']}.")
    A("- Failed calls by error type: " + ", ".join(f"{a} {b}" for a, b in sorted(err_all.items(), key=lambda x: -x[1])) + ".")
    A(f"- Responses that stopped at the 16,384-token output limit: {tot['length']}. "
      f"Cells graded with no program: {tot['noprog']} of {len(cells)}.")
    A(f"- Cost summed from the per-call records: {tot['cost']:.2f} USD.")
    A(f"- Programs whose two hidden-test gradings disagree: {len(disagreements)} of {len(cells)} "
      "(" + ", ".join(f"{r} {t}" for r, t in disagreements) + "). The first grading is used.")
    A("")
    rows = []
    for s in slugs:
        e = Counter()
        n_noprog = 0
        n_len = 0
        n_len_empty = 0
        prov = set()
        for p in PROMPTS:
            for k in REPS:
                info = runinfo[(s, p, k)]
                e.update(info["err"])
                n_noprog += int((~present[s][p][k - 1]).sum())
                n_len += info["tok"]["length_stops"]
                n_len_empty += info["length_empty"]
                prov |= set(info["provider"])
        rows.append([s, meta[s]["group"], "; ".join(sorted(prov)), sum(e.values()), e.get("RateLimitError", 0),
                     e.get("APIConnectionError", 0), e.get("APITimeoutError", 0), n_len, n_len_empty, n_noprog])
    A("Per model, over its ten runs (3,860 cells):")
    A("")
    A(table(["model", "group", "serving provider", "failed calls", "rate limit", "connection", "timeout",
             "length stops", "length stops, no code", "cells with no program"], rows))
    A("")

    A("Stored programs that hold no code. The agent takes the first fenced block of the reply as the program, as "
      "in the published study. Some replies put the file path in a first fenced block, or the visible reply was "
      "only the path, and the stored program is then the text `src/solution.py`. `other short text` is a one-line "
      "reply such as a refusal. These cells fail the tests. Counts are over the ten runs of a model and prompt "
      "(1,930 cells); configurations with no such file are not listed.")
    A("")
    rows = []
    art_final: dict[tuple[str, str], int] = {}
    for s in slugs:
        for p in PROMPTS:
            c = Counter()
            for k in REPS:
                c.update(runinfo[(s, p, k)]["short"])
            art_final[(s, p)] = c["final_path"]
            if sum(c.values()):
                rows.append([s, p, c["a1_path"], c["a1_text"], c["final_path"], c["final_text"],
                             pct((c["final_path"] + c["final_text"]) / (5 * T))])
    A(table(["model", "prompt", "first attempt: path only", "first attempt: other short text",
             "final: path only", "final: other short text", "final, % of cells"], rows))
    A("")

    # ------------------------------------------------------------ 2. config summary
    A("## 2. Correctness per model and prompt")
    A("")
    A("Percent of tasks passed, mean over the five repetitions, with the lowest and highest repetition. "
      "`v1` is the 185 published tasks, `v2` the 201 new tasks.")
    A("")
    conf_rows = []
    md_rows = []
    mean_final: dict[tuple[str, str, str], float] = {}
    for s in slugs:
        for p in PROMPTS:
            row = [s, meta[s]["group"], p]
            mrow = [s, meta[s]["group"], p]
            for name, mask in sets.items():
                f = fin[s][p][:, mask].mean(axis=1)
                i = ini[s][p][:, mask].mean(axis=1)
                mean_final[(s, p, name)] = float(f.mean())
                row += [pct(i.mean(), 2), pct(f.mean(), 2), pct(f.min(), 2), pct(f.max(), 2), f"{100 * f.std(ddof=1):.2f}"]
                if name == "all":
                    mrow += [pct(i.mean()), pct(f.mean()), f"{pct(f.min())} to {pct(f.max())}"]
                else:
                    mrow += [pct(f.mean())]
            rp = repaired[s][p]
            fixed = int(np.sum(~ini[s][p] & fin[s][p]))
            broken = int(np.sum(ini[s][p] & ~fin[s][p]))
            row += [int(rp.sum()), fixed, broken]
            mrow += [int(rp.sum()), fixed, broken]
            conf_rows.append(row)
            md_rows.append(mrow)
    hdr = ["model", "group", "prompt"]
    for name in sets:
        hdr += [f"initial_{name}_pct", f"final_{name}_pct", f"final_{name}_min", f"final_{name}_max", f"final_{name}_sd"]
    hdr += ["repairs_attempted_5reps", "repair_fail_to_pass", "repair_pass_to_fail"]
    write_csv("r3_config_summary.csv", hdr, conf_rows)
    order = sorted(range(len(md_rows)), key=lambda j: (TIER_ORDER[md_rows[j][1]], md_rows[j][2] != "std",
                                                       -float(md_rows[j][4])))
    A(table(["model", "group", "prompt", "initial, all", "final, all", "final range over reps", "final, v1",
             "final, v2", "repairs (5 reps)", "repair fail to pass", "repair pass to fail"],
            [md_rows[j] for j in order]))
    A("")
    rows = []
    for g in ["large", "medium", "small", "bridge"]:
        ms = [s for s in slugs if meta[s]["group"] == g]
        for p in PROMPTS:
            vals = {name: np.array([mean_final[(s, p, name)] for s in ms]) for name in sets}
            rows.append([g, p, len(ms)] + [f"{pct(vals[n].mean())} ({pct(vals[n].min())} to {pct(vals[n].max())})"
                                           for n in sets])
    A("By group, mean of the model means (lowest to highest model):")
    A("")
    A(table(["group", "prompt", "models", "final, all", "final, v1", "final, v2"], rows))
    A("")

    # ------------------------------------------------------------ 3. reliability (RQ1)
    A("## 3. Reliability across repetitions (RQ1)")
    A("")
    A("Five repetitions of the same request at temperature 0 (two bridge models do not accept a temperature). "
      "For the models sent with temperature 0 the repetitions measure nondeterminism of the model as served by "
      "the pinned endpoint, not sampling variance; for the two models without a temperature setting they include "
      "sampling variance. Each model has one endpoint, so model and provider cannot be separated. `stable` is the share of tasks "
      "with the same final outcome in all five repetitions. `kappa` is Fleiss' kappa with the repetitions as raters.")
    A("")
    rel_rows = []
    md = []
    for s in slugs:
        for p in PROMPTS:
            F = fin[s][p]
            k = F.sum(axis=0)
            allp, allf = int(np.sum(k == 5)), int(np.sum(k == 0))
            mixed = T - allp - allf
            kap = fleiss_kappa(np.stack([5 - k, k], axis=1).astype(float), 5)
            I = ini[s][p]
            ki = I.sum(axis=0)
            mixed_i = int(np.sum((ki > 0) & (ki < 5)))
            per = F.sum(axis=1)
            rel_rows.append([s, meta[s]["group"], p, allp, allf, mixed, f"{(allp + allf) / T:.4f}", f"{kap:.4f}",
                             mixed_i, int(per.min()), int(per.max()), int(per.max() - per.min())])
            md.append([s, meta[s]["group"], p, allp, allf, mixed, pct((allp + allf) / T), f"{kap:.3f}", mixed_i,
                       f"{int(per.min())} to {int(per.max())}"])
    write_csv("r3_reliability.csv", ["model", "group", "prompt", "pass_all5", "fail_all5", "mixed", "stable_share",
                                     "fleiss_kappa", "mixed_initial", "final_pass_min", "final_pass_max", "range"],
              rel_rows)
    order = sorted(range(len(md)), key=lambda j: (TIER_ORDER[md[j][1]], md[j][0], md[j][2] != "std"))
    A(table(["model", "group", "prompt", "pass in all 5", "fail in all 5", "mixed", "stable %", "kappa",
             "mixed, initial", "tasks passed per rep"], [md[j] for j in order]))
    A("")
    mixed_all = np.array([float(r[5]) for r in rel_rows])
    A(f"Over the {len(rel_rows)} model and prompt configurations, the share of tasks with a mixed outcome has "
      f"median {pct(float(np.median(mixed_all)) / T)}%, lowest {pct(mixed_all.min() / T)}% and highest "
      f"{pct(mixed_all.max() / T)}%.")
    A("")
    # ranking stability over repetitions, panel, per prompt and set
    A("Ranking stability across repetitions. The panel models are ranked by tasks passed. A resample draws one repetition per "
      f"model at random ({NBOOT} draws, fixed seed) and is compared with the ranking by the five-repetition mean.")
    A("")
    rows = []
    for p in PROMPTS:
        for name, mask in sets.items():
            score = np.array([fin[s][p][:, mask].sum(axis=1) for s in panel])  # model x rep
            base = score.mean(axis=1)
            rng = np.random.default_rng(1000 + 10 * PROMPTS.index(p) + list(sets).index(name))
            taus = []
            top1 = Counter()
            rank_lo = np.full(len(panel), 10 ** 6)
            rank_hi = np.zeros(len(panel))
            for _ in range(NBOOT):
                pick = score[np.arange(len(panel)), rng.integers(0, 5, size=len(panel))]
                taus.append(kendall(base, pick))
                r = stats.rankdata(-pick, method="min")
                rank_lo = np.minimum(rank_lo, r)
                rank_hi = np.maximum(rank_hi, r)
                top1[panel[int(np.argmax(pick))]] += 1
            taus = np.array(taus)
            width = rank_hi - rank_lo
            rows.append([p, name, f"{taus.mean():.3f}", f"{np.percentile(taus, 2.5):.3f}", f"{taus.min():.3f}",
                         f"{width.mean():.2f}", int(width.max()),
                         ", ".join(f"{a} {pct(b / NBOOT)}%" for a, b in top1.most_common(3))])
    A(table(["prompt", "task set", "mean Kendall tau-b", "2.5th percentile", "lowest", "mean rank range",
             "largest rank range", "first place"], rows))
    A("")

    # ------------------------------------------------------------ 4. items (RQ2, RQ6)
    A("## 4. Item analysis (RQ2 and RQ6)")
    A("")
    A("Panel models, standard prompt. Difficulty of a task is the mean final pass over the 19 models and five "
      "repetitions. Discrimination is the Pearson correlation, over models, between a model's pass rate on the "
      "task and its pass rate on all other tasks (corrected item-total correlation). It is undefined for a task "
      "that all models always pass or always fail.")
    A("")
    M = np.array([fin[s]["std"].mean(axis=0) for s in panel])  # model x task, in [0,1]
    # whole pass counts (0 to 5) of a model on a task. The rank tests and rank correlations below use sums of
    # these counts, so that equal values tie. A mean of the shares in M is not exact.
    K = np.array([fin[s]["std"].sum(axis=0) for s in panel], dtype=np.int64)
    diff = M.mean(axis=0)
    total = M.sum(axis=1)
    disc = np.full(T, np.nan)
    for i in range(T):
        if M[:, i].std() > 0:
            disc[i] = float(np.corrcoef(M[:, i], total - M[:, i])[0, 1])
    tier_of = np.array([meta[s]["tier"] for s in panel])
    ceil_by = {g: np.all(np.array([fin[s]["std"].all(axis=0) for s in panel if meta[s]["tier"] == g]), axis=0)
               for g in ["large", "medium", "small"]}
    ceil_all = np.all(np.array([fin[s]["std"].all(axis=0) for s in panel]), axis=0)
    floor_all = np.all(np.array([~fin[s]["std"].any(axis=0) for s in panel]), axis=0)
    item_rows = []
    for i, t in enumerate(tasks):
        item_rows.append([t, tset[t], cat[t], f"{diff[i]:.4f}", "" if disc[i] != disc[i] else f"{disc[i]:.4f}",
                          int(ceil_all[i]), int(floor_all[i])] + [int(ceil_by[g][i]) for g in ["large", "medium", "small"]]
                         + [f"{M[tier_of == g, i].mean():.4f}" for g in ["large", "medium", "small"]])
    write_csv("r3_items.csv", ["task", "task_set", "category", "difficulty_mean_pass", "discrimination",
                               "passed_by_all_always", "failed_by_all_always", "ceiling_large", "ceiling_medium",
                               "ceiling_small", "pass_large", "pass_medium", "pass_small"], item_rows)
    rows = []
    for name, mask in sets.items():
        d = disc[mask]
        ok = ~np.isnan(d)
        rows.append([name, int(mask.sum()), pct(diff[mask].mean()), int(ceil_all[mask].sum()),
                     int(floor_all[mask].sum())] + [f"{int(ceil_by[g][mask].sum())} ({pct(ceil_by[g][mask].mean())}%)"
                                                    for g in ["large", "medium", "small"]]
                    + [int(ok.sum()), f"{np.nanmedian(d):.3f}", f"{np.nanmean(d):.3f}",
                       int(np.sum(d[ok] >= 0.3)), int(np.sum(d[ok] < 0.1))])
    A(table(["task set", "tasks", "mean pass %", "passed by all, always", "failed by all, always",
             "ceiling, large tier", "ceiling, medium tier", "ceiling, small tier", "tasks with discrimination",
             "median discrimination", "mean discrimination", "discrimination at least 0.3", "discrimination below 0.1"],
            rows))
    A("")
    d1, d2 = disc[v1 & ~np.isnan(disc)], disc[v2 & ~np.isnan(disc)]
    mw = stats.mannwhitneyu(d2, d1, alternative="two-sided")
    cliff = 2 * mw.statistic / (len(d1) * len(d2)) - 1
    A(f"Discrimination of v2 against v1 tasks: Mann-Whitney U = {mw.statistic:.0f}, p {fmt_p(mw.pvalue) if mw.pvalue >= 0.001 else '< 0.001'}, "
      f"Cliff's delta = {cliff:.3f} (positive means v2 higher). Tasks without a defined value are left out "
      f"({int(np.sum(v1 & np.isnan(disc)))} in v1, {int(np.sum(v2 & np.isnan(disc)))} in v2). This test treats tasks as "
      "independent although all values come from the same 19 models, so its p-value is too small. Section 9 gives "
      "a comparison that does not rest on it.")
    passes = K.sum(axis=0)                                       # passes of the panel on a task, of 95 cells
    mwd = stats.mannwhitneyu(passes[v2], passes[v1], alternative="two-sided")
    cd = 2 * mwd.statistic / (int(v1.sum()) * int(v2.sum())) - 1
    A(f"Mean pass of v2 against v1 tasks: Mann-Whitney U = {mwd.statistic:.0f}, p {fmt_p(mwd.pvalue) if mwd.pvalue >= 0.001 else '< 0.001'}, "
      f"Cliff's delta = {cd:.3f} (negative means v2 tasks are passed less often).")
    A("")
    cats = sorted(set(cat.values()))
    rows = []
    for c in cats:
        for name in ["v1", "v2"]:
            mask = sets[name] & np.array([cat[t] == c for t in tasks])
            if mask.sum() == 0:
                continue
            d = disc[mask]
            rows.append([c, name, int(mask.sum()), pct(diff[mask].mean()), int(ceil_all[mask].sum()),
                         "n/a" if np.all(np.isnan(d)) else f"{np.nanmedian(d):.3f}"]
                        + [pct(M[tier_of == g][:, mask].mean()) for g in ["large", "medium", "small"]])
    A("By category:")
    A("")
    A(table(["category", "task set", "tasks", "mean pass %", "passed by all, always", "median discrimination",
             "large tier %", "medium tier %", "small tier %"], rows))
    A("")
    # internal consistency and agreement of rankings between sets
    def kr20(X: np.ndarray) -> float:
        k = X.shape[1]
        var_items = X.var(axis=0, ddof=1).sum()
        var_total = X.sum(axis=1).var(ddof=1)
        return float(k / (k - 1) * (1 - var_items / var_total))
    A(f"Internal consistency (Cronbach's alpha over tasks, the 19 panel models as subjects, standard prompt): "
      f"all {kr20(M):.3f}, v1 {kr20(M[:, v1]):.3f}, v2 {kr20(M[:, v2]):.3f}. With several hundred tasks and models that range from about 25% to 84%, a value "
      "near 1 follows almost by construction and says little about the tasks.")
    s1, s2 = K[:, v1].sum(axis=1), K[:, v2].sum(axis=1)
    A(f"Agreement of the panel ranking on v1 with the ranking on v2: Kendall tau-b = {kendall(s1, s2):.3f}, "
      f"Spearman rho = {float(stats.spearmanr(s1, s2).statistic):.3f}.")
    A("")

    # ------------------------------------------------------------ 5. pairwise separation (RQ6)
    A("## 5. Model pairs separated by each task set (RQ6)")
    A("")
    A("Panel models, standard prompt. For each pair of models, an exact McNemar test on the per-task majority "
      "outcome (at least three of five repetitions pass), Holm-corrected over the 171 pairs within a task set.")
    A("")
    maj = {s: {p: fin[s][p].sum(axis=0) >= 3 for p in PROMPTS} for s in slugs}
    pw_rows = []
    rows = []
    for name, mask in sets.items():
        pairs = list(combinations(panel, 2))
        res = [mcnemar_exact(maj[a]["std"][mask], maj[b]["std"][mask]) for a, b in pairs]
        adj = holm([r[2] for r in res])
        for (a, b), r, q in zip(pairs, res, adj):
            pw_rows.append([name, a, b, int(maj[a]["std"][mask].sum()), int(maj[b]["std"][mask].sum()), r[0], r[1],
                            f"{r[2]:.6f}", f"{q:.6f}"])
        rows.append([name, int(mask.sum()), len(pairs), sum(1 for r in res if r[2] < 0.05), sum(1 for q in adj if q < 0.05)])
    write_csv("r3_pairwise.csv", ["task_set", "model_a", "model_b", "a_pass", "b_pass", "a_only", "b_only",
                                  "p_exact", "p_holm"], pw_rows)
    A(table(["task set", "tasks", "pairs", "p < 0.05 uncorrected", "p < 0.05 after Holm"], rows))
    A("")
    A("The two sets differ in size. Section 9 repeats the comparison at equal numbers of tasks.")
    A("")

    # ------------------------------------------------------------ 6. prompt (RQ4)
    A("## 6. Standard versus secure prompt (RQ4)")
    A("")
    A("Per model on all 386 tasks. `difference` is the secure minus standard pass rate in percentage points "
      "(mean over repetitions), with a 95% bootstrap interval over tasks. The exact McNemar test uses the "
      "per-task majority outcome. Holm correction is applied over the 19 panel models and, separately, over "
      "the 7 bridge models.")
    A("")
    pr_rows = []
    md = []
    for fam in (panel, bridge):
        res = []
        for j, s in enumerate(fam):
            x, y = fin[s]["sec"].mean(axis=0), fin[s]["std"].mean(axis=0)
            lo, hi = boot_ci_diff(x, y, 2000 + slugs.index(s))
            n_std_only, n_sec_only, pv = mcnemar_exact(maj[s]["std"], maj[s]["sec"])
            xi, yi = ini[s]["sec"].mean(axis=0), ini[s]["std"].mean(axis=0)
            res.append((s, float((x - y).mean()), lo, hi, n_std_only, n_sec_only, pv, float((xi - yi).mean())))
        adj = holm([r[6] for r in res])
        for r, q in zip(res, adj):
            s = r[0]
            pr_rows.append([s, meta[s]["group"], f"{100 * mean_final[(s, 'std', 'all')]:.2f}",
                            f"{100 * mean_final[(s, 'sec', 'all')]:.2f}", f"{100 * r[1]:.2f}", f"{100 * r[2]:.2f}",
                            f"{100 * r[3]:.2f}", r[4], r[5], f"{r[6]:.6f}", f"{q:.6f}", f"{100 * r[7]:.2f}"])
            md.append([s, meta[s]["group"], pct(mean_final[(s, "std", "all")]), pct(mean_final[(s, "sec", "all")]),
                       f"{100 * r[1]:+.1f}", f"{100 * r[2]:+.1f} to {100 * r[3]:+.1f}", r[4], r[5], fmt_p(r[6]),
                       fmt_p(q), f"{100 * r[7]:+.1f}"])
    write_csv("r3_prompt_effect.csv", ["model", "group", "std_final_pct", "sec_final_pct", "diff_pp", "ci_low",
                                       "ci_high", "std_only_tasks", "sec_only_tasks", "p_exact", "p_holm",
                                       "diff_initial_pp"], pr_rows)
    A(table(["model", "group", "standard %", "secure %", "difference", "95% interval", "standard only",
             "secure only", "p", "p (Holm)", "difference, initial"], md))
    A("")
    dpan = np.array([100 * (mean_final[(s, "sec", "all")] - mean_final[(s, "std", "all")]) for s in panel])
    # the test ranks the differences of the whole pass counts, which have the same order and the same ties
    w = stats.wilcoxon(np.array([int(fin[s]["sec"].sum()) - int(fin[s]["std"].sum()) for s in panel]))
    A(f"Across the 19 panel models the difference has mean {dpan.mean():+.2f} points and median "
      f"{np.median(dpan):+.2f} points; {int(np.sum(dpan < 0))} models are lower with the secure prompt and "
      f"{int(np.sum(dpan > 0))} higher. Wilcoxon signed-rank test over models: p = {fmt_p(float(w.pvalue))}.")
    rows = []
    for g in ["large", "medium", "small"]:
        d = np.array([float(r[4]) for r in pr_rows if r[1] == g])
        rows.append([g, len(d), f"{d.mean():+.2f}", f"{d.min():+.2f}", f"{d.max():+.2f}"])
    A("")
    A(table(["tier", "models", "mean difference", "lowest", "highest"], rows))
    A("")

    # ------------------------------------------------------------ 7. bridge (RQ5)
    A("## 7. Serving path: r2 against the bridge arm (RQ5)")
    A("")
    A("The 185 published tasks. r2 is one run per model and prompt through the vendor's own interface (Gemini "
      "through OpenRouter). The bridge arm is five repetitions through OpenRouter with the vendor's endpoint pinned. "
      "`r2 inside range` says whether the r2 count lies between the lowest and highest bridge repetition. The "
      "McNemar test compares r2 with the bridge majority outcome per task and is Holm-corrected over the 14 rows.")
    A("")
    r2 = load_r2()
    v1_tasks = [t for t in tasks if tset[t] == "v1"]
    v1_idx = np.array([tidx[t] for t in v1_tasks])
    br_rows = []
    res = []
    for s in bridge:
        for p in PROMPTS:
            rr = r2[(R2_SLUG[s], p)]
            if set(rr) != set(v1_tasks):
                raise SystemExit(f"r2 task set mismatch for {s} {p}")
            a_fin = np.array([tf(rr[t]["final_hidden_pass"]) for t in v1_tasks])
            a_ini = np.array([tf(rr[t]["attempt1_hidden_pass"]) for t in v1_tasks])
            B = fin[s][p][:, v1_idx]
            BI = ini[s][p][:, v1_idx]
            per = B.sum(axis=1)
            bm = B.sum(axis=0) >= 3
            n_r2, n_br, pv = mcnemar_exact(a_fin, bm)
            r2_reason = sum(int(rr[t]["a1_reasoning_tokens"] or 0) + int(rr[t]["a2_reasoning_tokens"] or 0) for t in v1_tasks)
            r2_comp = sum(int(rr[t]["a1_completion_tokens"] or 0) + int(rr[t]["a2_completion_tokens"] or 0) for t in v1_tasks)
            r2_rep = sum(1 for t in v1_tasks if tf(rr[t]["repair_attempted"]))
            br_rep = float(repaired[s][p][:, v1_idx].sum(axis=1).mean())
            br_noprog = int((~present[s][p][:, v1_idx]).sum())
            res.append([s, p, int(a_ini.sum()), int(a_fin.sum()), float(BI.sum(axis=1).mean()), float(per.mean()),
                        int(per.min()), int(per.max()), int(per.min()) <= int(a_fin.sum()) <= int(per.max()),
                        n_r2, n_br, pv, r2_rep, br_rep, br_noprog, r2_reason, r2_comp])
    adj = holm([r[11] for r in res])
    md = []
    for r, q in zip(res, adj):
        s, p = r[0], r[1]
        reason = np.mean([runinfo[(s, p, k)]["tok"]["reasoning"] for k in REPS])
        comp = np.mean([runinfo[(s, p, k)]["tok"]["completion"] for k in REPS])
        br_rows.append([s, p, r[2], r[3], f"{r[4]:.1f}", f"{r[5]:.1f}", r[6], r[7], int(r[8]), r[9], r[10],
                        f"{r[11]:.6f}", f"{q:.6f}", r[12], f"{r[13]:.1f}", r[14], r[15], r[16],
                        f"{reason:.0f}", f"{comp:.0f}"])
        md.append([s, p, f"{r[3]} ({pct(r[3] / 185)}%)", f"{r[5]:.1f} ({pct(r[5] / 185)}%)", f"{r[6]} to {r[7]}",
                   "yes" if r[8] else "no", f"{100 * (r[5] - r[3]) / 185:+.1f}", r[9], r[10], fmt_p(r[11]), fmt_p(q),
                   r[12], f"{r[13]:.1f}", r[14]])
    write_csv("r3_bridge.csv", ["model", "prompt", "r2_initial_pass", "r2_final_pass", "bridge_initial_mean",
                                "bridge_final_mean", "bridge_final_min", "bridge_final_max", "r2_inside_range",
                                "r2_only_tasks", "bridge_only_tasks", "p_exact", "p_holm", "r2_repairs",
                                "bridge_repairs_mean_v1", "bridge_no_program_cells_v1", "r2_reasoning_tokens_185",
                                "r2_completion_tokens_185", "bridge_reasoning_tokens_mean_386",
                                "bridge_completion_tokens_mean_386"], br_rows)
    A(table(["model", "prompt", "r2 final", "bridge final, mean", "bridge range", "r2 inside range",
             "bridge minus r2 (points)", "r2 only", "bridge only", "p", "p (Holm)", "r2 repairs",
             "bridge repairs, mean", "bridge cells with no program (5 reps)"], md))
    A("")
    A("Token use on the two paths. For six models the figures are close. Claude Sonnet 5 shows reasoning tokens "
      "on the bridge and none in r2; whether r2 recorded reasoning tokens for this model has not been established. "
      "Tokens per task on the 185 published tasks (r2 one run; bridge mean of five runs). Completion tokens "
      "include reasoning tokens and the tokens of a repair call:")
    A("")
    rows = []
    for s in bridge:
        for p in PROMPTS:
            rr = r2[(R2_SLUG[s], p)]
            a = sum(int(rr[t]["a1_reasoning_tokens"] or 0) + int(rr[t]["a2_reasoning_tokens"] or 0) for t in v1_tasks) / 185
            ac = sum(int(rr[t]["a1_completion_tokens"] or 0) + int(rr[t]["a2_completion_tokens"] or 0) for t in v1_tasks) / 185
            b = np.mean([runinfo[(s, p, k)]["tok"]["reasoning_v1"] for k in REPS]) / 185
            bc = np.mean([runinfo[(s, p, k)]["tok"]["completion_v1"] for k in REPS]) / 185
            ln = sum(runinfo[(s, p, k)]["tok"]["length_stops"] for k in REPS)
            rows.append([s, p, f"{a:.0f}", f"{b:.0f}", f"{ac:.0f}", f"{bc:.0f}", ln])
    A(table(["model", "prompt", "r2 reasoning tokens per task", "bridge reasoning tokens per task",
             "r2 completion tokens per task", "bridge completion tokens per task", "bridge length stops (5 reps)"], rows))
    A("")
    A("The length stops in the last column are counted over all 386 tasks.")
    A("")

    r2fin = {(s, p): np.array([tf(r2[(R2_SLUG[s], p)][t]["final_hidden_pass"]) for t in v1_tasks])
             for s in bridge for p in PROMPTS}
    import r3_stats_extra
    L.extend(r3_stats_extra.extra(dict(fin=fin, ini=ini, repaired=repaired, a1path=a1path, finpath=finpath,
                                       panel=panel, bridge=bridge, slugs=slugs, meta=meta, T=T, v1=v1, v2=v2,
                                       sets=sets, table=table, pct=pct, fmt_p=fmt_p, write_csv=write_csv,
                                       r2fin=r2fin, v1_idx=v1_idx)))
    import r3_stats_quality
    L.extend(r3_stats_quality.quality(dict(panel=panel, bridge=bridge, slugs=slugs, meta=meta, tasks=tasks, tidx=tidx,
                                           T=T, fin=fin, table=table, pct=pct, fmt_p=fmt_p, write_csv=write_csv)))
    if args.no_programs:
        print(f"wrote {len(list(OUT.glob('*.csv')))} csv files in {OUT.relative_to(ROOT)}; {REPORT.relative_to(ROOT)} was not written, "
              "since its counts of path-only replies need the stored programs")
        return
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {REPORT.relative_to(ROOT)} and {len(list(OUT.glob('*.csv')))} csv files in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
