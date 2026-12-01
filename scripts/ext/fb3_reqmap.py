#!/usr/bin/env python3
"""Requirement mapping for a random sample of tasks (analysis added after the primary analysis).

Specification: reports/r3_fb3/SPEC_added_analyses.md, section 6, part
"How to sample the requirement mapping", and section 11.

Subcommands
  sample    print the sample of tasks (default). Reads only the two category
            files, never a task description, a solution or a test.
  summary   read reports/r3_fb3/reqmap_rules.csv and print the summaries
            that reports/r3_fb3/reqmap.md quotes (the report itself is written
            from the same functions by scripts/ext/fb3_reqmap_report.py).
  check     write reports/r3_fb3/reqmap_check.csv and reqmap_check_key.csv,
            the sheet for a later check by an author.

Sampling rule
  Strata are task set (v1: the 185 published tasks, v2: the 201 new tasks)
  crossed with the ten categories. Categories are taken in alphabetical
  order. Tasks inside a stratum are taken in the order (length of id, id).
  v2: three tasks per category, simple random sample without replacement.
      Stratum i (i = 0..9) uses random.Random(SEED + i).
  v1: fifteen tasks. Every category gets one task. Five categories get a
      second task. These five are a simple random sample without
      replacement of the ten categories, drawn with random.Random(SEED + 20).
      Stratum i (i = 0..9) uses random.Random(SEED + 10 + i) and draws one or
      two tasks without replacement.
  No task is replaced after the draw.

The bootstrap resamples tasks with replacement inside each task set, 5,000
draws, random.Random(SEED + 100) for v1 and random.Random(SEED + 101) for v2,
percentile interval.
"""
from __future__ import annotations

import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "r3_fb3"
V1_CATEGORIES = ROOT / "tasks" / "categories.json"
V2_CATEGORIES = ROOT / "tasks" / "categories_v2.json"
RULES_CSV = OUT / "reqmap_rules.csv"
CHECK_CSV = OUT / "reqmap_check.csv"
CHECK_KEY_CSV = OUT / "reqmap_check_key.csv"

SEED = 20261123
N_V2_PER_CATEGORY = 3
N_V1_CATEGORIES_WITH_TWO = 5
N_BOOT = 5000
N_CHECK = 40
MAX_NONE_IN_CHECK = 15


def _key(t: str):
    return (len(t), t)


def draw_sample() -> list[dict]:
    """Return the sample as a list of dicts (task, set, category)."""
    v1 = json.load(open(V1_CATEGORIES))
    v2 = json.load(open(V2_CATEGORIES))
    cats = sorted(set(v1.values()) | set(v2.values()))
    assert len(cats) == 10, cats
    out = []
    for i, c in enumerate(cats):
        pool = sorted([t for t, k in v2.items() if k == c], key=_key)
        pick = random.Random(SEED + i).sample(pool, N_V2_PER_CATEGORY)
        out += [{"task": t, "set": "v2", "category": c} for t in sorted(pick, key=_key)]
    two = set(random.Random(SEED + 20).sample(cats, N_V1_CATEGORIES_WITH_TWO))
    for i, c in enumerate(cats):
        pool = sorted([t for t, k in v1.items() if k == c], key=_key)
        n = 2 if c in two else 1
        pick = random.Random(SEED + 10 + i).sample(pool, n)
        out += [{"task": t, "set": "v1", "category": c} for t in sorted(pick, key=_key)]
    return out


def cmd_sample() -> None:
    v1 = json.load(open(V1_CATEGORIES))
    v2 = json.load(open(V2_CATEGORIES))
    s = draw_sample()
    print(f"seed {SEED}")
    print("stratum sizes (category: v1 tasks, v2 tasks)")
    for c in sorted(set(v1.values())):
        print(f"  {c}: {sum(k == c for k in v1.values())}, {sum(k == c for k in v2.values())}")
    print("task,set,category")
    for r in s:
        print(f"{r['task']},{r['set']},{r['category']}")
    print(f"v2 tasks: {sum(r['set'] == 'v2' for r in s)}, v1 tasks: {sum(r['set'] == 'v1' for r in s)}")


# ---------------------------------------------------------------- summaries

def read_rules() -> list[dict]:
    with open(RULES_CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        assert r["hidden"] in ("yes", "no") and r["public"] in ("yes", "no"), r
        assert r["basis"] in ("executed", "read"), r
    return rows


def cls(r: dict) -> str:
    if r["hidden"] == "yes":
        return "hidden"
    return "public_only" if r["public"] == "yes" else "none"


def _shares(per_task: dict[str, dict[str, int]], tasks: list[str]) -> dict[str, float]:
    tot = {"hidden": 0, "public_only": 0, "none": 0}
    for t in tasks:
        for k in tot:
            tot[k] += per_task[t][k]
    n = sum(tot.values())
    return {k: v / n for k, v in tot.items()}


def _pct(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    pos = q * (len(xs) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)


def summarize(rows: list[dict], kind: str | None = None) -> dict:
    """Counts, shares and task bootstrap intervals per task set.

    kind=None takes every rule, kind="behavior" leaves the worked examples out.
    The bootstrap draws the tasks of a set with replacement and pools their rules.
    """
    res = {}
    for j, s in enumerate(("v1", "v2")):
        tasks = sorted({r["task"] for r in rows if r["set"] == s}, key=_key)
        rs = [r for r in rows if r["set"] == s and (kind is None or r["kind"] == kind)]
        per = {t: {"hidden": 0, "public_only": 0, "none": 0} for t in tasks}
        for r in rs:
            per[r["task"]][cls(r)] += 1
        point = _shares(per, tasks)
        rng = random.Random(SEED + 100 + j)
        draws = {k: [] for k in point}
        for _ in range(N_BOOT):
            bs = [tasks[rng.randrange(len(tasks))] for _ in tasks]
            sh = _shares(per, bs)
            for k in sh:
                draws[k].append(sh[k])
        res[s] = {
            "tasks": len(tasks),
            "rules": len(rs),
            "counts": {k: sum(per[t][k] for t in tasks) for k in point},
            "share": point,
            "ci": {k: (_pct(draws[k], 0.025), _pct(draws[k], 0.975)) for k in point},
            "tasks_public_only": sum(per[t]["public_only"] > 0 for t in tasks),
            "tasks_none": sum(per[t]["none"] > 0 for t in tasks),
            "tasks_either": sum(per[t]["public_only"] + per[t]["none"] > 0 for t in tasks),
            "tasks_all_hidden": sum(per[t]["public_only"] + per[t]["none"] == 0 for t in tasks),
            "executed": sum(r["basis"] == "executed" for r in rs),
            "executed_by_class": {k: sum(r["basis"] == "executed" and cls(r) == k for r in rs) for k in point},
            "rules_per_task_min": min(sum(per[t].values()) for t in tasks),
            "rules_per_task_max": max(sum(per[t].values()) for t in tasks),
            "rules_per_task_median": sorted(sum(per[t].values()) for t in tasks)[len(tasks) // 2],
            "task_share_hidden_min": min(per[t]["hidden"] / sum(per[t].values()) for t in tasks),
        }
    return res


LABELS = (("hidden", "checked by a hidden test"),
          ("public_only", "checked by a public test only"),
          ("none", "checked by no test"))


def cmd_summary() -> None:
    rows = read_rules()
    sample = {r["task"]: r for r in draw_sample()}
    in_csv = {r["task"] for r in rows}
    assert in_csv == set(sample), (sorted(in_csv - set(sample)), sorted(set(sample) - in_csv))
    for r in rows:
        assert r["set"] == sample[r["task"]]["set"] and r["category"] == sample[r["task"]]["category"], r
        assert r["kind"] in ("behavior", "example"), r
    print(f"seed {SEED}; bootstrap of tasks within set, {N_BOOT} draws, percentile 95% interval, "
          f"random.Random({SEED + 100}) for v1 and random.Random({SEED + 101}) for v2")
    for kind, title in ((None, "ALL RULES"), ("behavior", "WITHOUT THE WORKED EXAMPLES")):
        res = summarize(rows, kind)
        print(f"\n== {title}")
        for s in ("v1", "v2"):
            d = res[s]
            print(f"\n{s}: {d['tasks']} tasks, {d['rules']} rules "
                  f"({d['rules_per_task_min']} to {d['rules_per_task_max']} per task, "
                  f"median {d['rules_per_task_median']})")
            for k, label in LABELS:
                lo, hi = d["ci"][k]
                print(f"  {label}: {d['counts'][k]} of {d['rules']} = {100 * d['share'][k]:.1f}% "
                      f"[{100 * lo:.1f}, {100 * hi:.1f}]; marks resting on execution: "
                      f"{d['executed_by_class'][k]}")
            print(f"  tasks with at least one rule that only a public test checks: {d['tasks_public_only']}")
            print(f"  tasks with at least one rule that no test checks: {d['tasks_none']}")
            print(f"  tasks with at least one rule of either kind: {d['tasks_either']}")
            print(f"  tasks with every rule checked by a hidden test: {d['tasks_all_hidden']}")
            print(f"  lowest share of hidden-checked rules in one task: {100 * d['task_share_hidden_min']:.1f}%")
            print(f"  marks resting on execution: {d['executed']} of {d['rules']}")
    print("\n== PER TASK (all rules): task, set, category, rules, hidden, public only, none")
    for t in sample:
        rs = [r for r in rows if r["task"] == t]
        c = [sum(cls(r) == k for r in rs) for k, _ in LABELS]
        print(f"  {t},{sample[t]['set']},{sample[t]['category']},{len(rs)},{c[0]},{c[1]},{c[2]}")
    print("\n== NOTES THAT HOLD 'partial:' (by reading, not complete)")
    for s in ("v1", "v2"):
        n = sum(r["set"] == s and "partial:" in r["note"] for r in rows)
        print(f"  {s}: {n} rules")
    exec_csv = OUT / "fb3_reqmap_exec.csv"
    if exec_csv.exists():
        with open(exec_csv, newline="", encoding="utf-8") as f:
            ex = [r for r in csv.DictReader(f) if r["variant"] == "yes"]
        same = sum((r["read_hidden"] == ("yes" if r["hidden_failed"] else "no"))
                   and (r["read_public"] == ("yes" if r["public_failed"] else "no")) for r in ex)
        same_h = sum(r["read_hidden"] == ("yes" if r["hidden_failed"] else "no") for r in ex)
        print(f"\n== READING AGAINST EXECUTION\n  executed rules: {len(ex)}; both marks of the reader equal "
              f"the run: {same}; hidden mark equal: {same_h}")
    for k, label in (("public_only", "RULES THAT ONLY A PUBLIC TEST CHECKS"),
                     ("none", "RULES THAT NO TEST CHECKS")):
        print(f"\n== {label}")
        for r in rows:
            if cls(r) == k:
                print(f"  {r['task']} ({r['set']}, {r['category']}) rule {r['rule']} [{r['kind']}, {r['basis']}]: "
                      f"{r['quote']} | {r['tests']}")


def cmd_check() -> None:
    rows = read_rules()
    rng = random.Random(SEED)
    none = [r for r in rows if cls(r) == "none"]
    take_none = none if len(none) <= MAX_NONE_IN_CHECK else rng.sample(none, MAX_NONE_IN_CHECK)
    ids = {(r["task"], r["rule"]) for r in take_none}
    rest = [r for r in rows if (r["task"], r["rule"]) not in ids]
    picked = take_none + rng.sample(rest, N_CHECK - len(take_none))
    rng.shuffle(picked)
    with open(CHECK_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item", "task", "quote", "hidden_checks", "public_checks"])
        for i, r in enumerate(picked, 1):
            w.writerow([i, r["task"], r["quote"], "", ""])
    with open(CHECK_KEY_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item", "task", "rule", "hidden", "public", "tests", "basis", "stratum"])
        for i, r in enumerate(picked, 1):
            w.writerow([i, r["task"], r["rule"], r["hidden"], r["public"], r["tests"], r["basis"],
                        "none" if (r["task"], r["rule"]) in ids else "random"])
    print(f"wrote {CHECK_CSV.name} and {CHECK_KEY_CSV.name}: {len(picked)} rules, "
          f"{len(take_none)} of the {len(none)} rules marked none, {N_CHECK - len(take_none)} drawn at random "
          f"from the other {len(rest)}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sample"
    {"sample": cmd_sample, "summary": cmd_summary, "check": cmd_check}[cmd]()
