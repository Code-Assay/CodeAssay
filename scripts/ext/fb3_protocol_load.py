#!/usr/bin/env python3
"""Loader and shared helpers for scripts/ext/fb3_protocol.py.

Reads only stored data of the 260 primary r3 runs:
    configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json
    .agent_runs/r3-<slug>-<std|sec>-rep<k>/grades.csv
    .agent_runs/r3-<slug>-<std|sec>-rep<k>/events.jsonl
Writes nothing.

The list of runs is built as scripts/ext/r3_stats.py builds it: every model of
configs/r3_panel.json, both prompts, repetitions 1 to 5.

Event model. The agent writes, per task, in this order:
    api_call or api_error with attempt 1   (the first call)
    no_program                             (when the first call gave no program text)
    repair_decision                        (result of the public check during generation)
    api_call or api_error with attempt 2   (the second call, only after a failed public check)
    repair_result                          (public result of the second program, logged, not used)
The driver writes driver_reissue when it deletes the stored programs of a task and
starts the task again. A "start" below is one pass through this sequence, opened by an
event of attempt 1. A start ends in one of three ways: a driver_reissue event follows
("reissue"), a further attempt-1 event follows without a driver_reissue event
("unlogged", a task run again when the driver process was started again), or nothing
follows ("final").
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exact_ranks import codes  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
TASKS_DIR = ROOT / "tasks" / "python"
REPS = [1, 2, 3, 4, 5]
PROMPTS = ["std", "sec"]
VARIANT = {"std": "standard", "sec": "secure"}
GRADE_BOOL = ["program_present", "repair_attempted", "attempt1_public_pass", "attempt1_hidden_pass",
              "final_public_pass", "final_hidden_pass", "final_hidden_pass_regrade"]
EVENT_KEYS = ("ts", "event", "attempt", "reason", "finish_reason", "empty_code", "code_chars", "raw_text_chars",
              "completion_tokens", "wall_s", "attempt1_public_pass", "repair_attempted", "repair_produced_code",
              "repair_public_pass", "serving_provider", "error_type")


def tf(x) -> bool:
    return str(x) == "True"


def load_panel() -> list[dict]:
    models = json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
    for m in models:
        m["group"] = m["tier"] if m["arm"] == "panel" else "bridge"
    return models


def load_tasks() -> tuple[list[str], dict[str, str], dict[str, str]]:
    c1 = json.loads((ROOT / "tasks" / "categories.json").read_text(encoding="utf-8"))
    c2 = json.loads((ROOT / "tasks" / "categories_v2.json").read_text(encoding="utf-8"))
    cat = {**c1, **c2}
    tset = {**{t: "v1" for t in c1}, **{t: "v2" for t in c2}}
    return sorted(cat), cat, tset


def cache_key(task: str, model_id: str, prompt: str) -> str:
    return f"{task}__{model_id.replace('/', '__')}__{VARIANT[prompt]}.py"


def epoch_s(ts: str) -> float:
    return datetime.fromisoformat(ts).timestamp()


def parse_starts(events: list[dict]) -> tuple[list[dict], int]:
    """Split the events of one task of one run into starts.

    Returns (starts, n_reissue_without_call). Each start is a dict with the keys
    a1 (event of the first call), noprog (bool), dec (repair_decision or None),
    a2 (event of the second call or None), res (repair_result or None),
    end ("reissue", "unlogged" or "final") and reason (reason field of the reissue event).
    n_reissue_without_call counts driver_reissue events that follow no call since the
    previous driver_reissue event.
    """
    starts: list[dict] = []
    cur: dict | None = None
    empty_reissues = 0
    for e in events:
        kind = e["event"]
        if kind in ("api_call", "api_error") and e["attempt"] == 1:
            if cur is not None:
                cur["end"] = "unlogged"
                starts.append(cur)
            cur = {"a1": e, "noprog": False, "dec": None, "a2": None, "res": None, "end": "final", "reason": ""}
        elif kind == "driver_reissue":
            if cur is None:
                empty_reissues += 1
            else:
                cur["end"] = "reissue"
                cur["reason"] = e["reason"]
                starts.append(cur)
                cur = None
        elif cur is None:
            raise SystemExit(f"event {kind} outside a start")
        elif kind == "no_program":
            cur["noprog"] = True
        elif kind == "repair_decision":
            cur["dec"] = e
        elif kind in ("api_call", "api_error") and e["attempt"] == 2:
            cur["a2"] = e
        elif kind == "repair_result":
            cur["res"] = e
        else:
            raise SystemExit(f"unknown event {kind}")
    if cur is not None:
        starts.append(cur)
    return starts, empty_reissues


def first_class(s: dict) -> str:
    """Class of the first call of a start."""
    a = s["a1"]
    if a["event"] == "api_error":
        return "first call failed at the provider"
    if a["empty_code"]:
        fr = a["finish_reason"]
        if fr is None:
            return "first response with an empty body"
        if fr == "length":
            return "first reply at the output limit without text"
        return f"first response with a body but no text (finish reason {fr})"
    return "first reply holds text"


def second_class(s: dict) -> str:
    """Class of the second call of a start whose first reply holds text."""
    if s["dec"] is None:
        return "no public check logged"
    if s["dec"]["attempt1_public_pass"]:
        return "public check passed, no second call"
    a = s["a2"]
    if a is None:
        return "public check failed, no second call logged"
    if a["event"] == "api_error":
        return "second call failed at the provider"
    if a["empty_code"]:
        return "second response with an empty body" if a["finish_reason"] is None \
            else f"second reply without text (finish reason {a['finish_reason']})"
    return "second reply holds text"


def load_corpus() -> dict:
    """Grades as arrays of shape (5 repetitions, tasks) per model and prompt, and starts per cell."""
    models = load_panel()
    tasks, cat, tset = load_tasks()
    T = len(tasks)
    tidx = {t: i for i, t in enumerate(tasks)}
    G: dict[tuple[str, str], dict[str, np.ndarray]] = {}
    S: dict[tuple[str, str, int, str], list[dict]] = {}
    empty_reissue: dict[tuple[str, str, int, str], int] = {}
    n_events: dict[str, int] = {}
    for m in models:
        s = m["slug"]
        for p in PROMPTS:
            arr = {f: np.zeros((5, T), dtype=bool) for f in GRADE_BOOL}
            arr["sha256_attempt1"] = np.full((5, T), "", dtype=object)
            arr["sha256_final"] = np.full((5, T), "", dtype=object)
            for k in REPS:
                root = RUNS / f"r3-{s}-{p}-rep{k}"
                with open(root / "grades.csv", encoding="utf-8") as f:
                    rows = {r["task"]: r for r in csv.DictReader(f)}
                if set(rows) != set(tasks):
                    raise SystemExit(f"task set mismatch in {root.name}")
                for t, r in rows.items():
                    i = tidx[t]
                    for fld in GRADE_BOOL:
                        arr[fld][k - 1, i] = tf(r[fld])
                    arr["sha256_attempt1"][k - 1, i] = r["sha256_attempt1"]
                    arr["sha256_final"][k - 1, i] = r["sha256_final"]
                by_task: dict[str, list[dict]] = {t: [] for t in tasks}
                with open(root / "events.jsonl", encoding="utf-8") as f:
                    for line in f:
                        e = json.loads(line)
                        n_events[e.get("event")] = n_events.get(e.get("event"), 0) + 1
                        t = e.get("task_id")
                        if not t:
                            raise SystemExit(f"event without task in {root.name}")
                        by_task[t].append({x: e.get(x) for x in EVENT_KEYS})
                for t in tasks:
                    st, er = parse_starts(by_task[t])
                    S[(s, p, k, t)] = st
                    empty_reissue[(s, p, k, t)] = er
            G[(s, p)] = arr
    return {"models": models, "tasks": tasks, "cat": cat, "tset": tset, "tidx": tidx, "G": G, "S": S,
            "empty_reissue": empty_reissue, "n_events": n_events}


# ---------------------------------------------------------------- statistics helpers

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
    """a, b boolean per task. Returns (a only, b only, two-sided exact p). Same as r3_stats.py."""
    n10 = int(np.sum(a & ~b))
    n01 = int(np.sum(~a & b))
    n = n10 + n01
    if n == 0:
        return n10, n01, 1.0
    return n10, n01, float(stats.binomtest(min(n10, n01), n, 0.5).pvalue)


def signflip_exact(d: np.ndarray) -> float:
    """Exact two-sided sign-flip test of sum(d) = 0 for integer differences d (one per task).

    The null distribution of the sum is the convolution of the two-point distributions
    {-|d_i|, +|d_i|}. Tasks with a difference of zero do not enter. No random numbers.
    """
    d = np.asarray(d, dtype=int)
    a = np.abs(d[d != 0])
    if a.size == 0:
        return 1.0
    total = int(a.sum())
    dist = np.zeros(2 * total + 1)
    dist[total] = 1.0
    for v in a:
        new = np.zeros_like(dist)
        new[v:] += 0.5 * dist[:-v]
        new[:-v] += 0.5 * dist[v:]
        dist = new
    obs = abs(int(d.sum()))
    support = np.abs(np.arange(-total, total + 1))
    return float(min(1.0, dist[support >= obs].sum()))


def kendall_b(a, b) -> float:
    """Kendall tau-b. The values are coded first, so that equal values tie (scripts/ext/exact_ranks.py)."""
    return float(stats.kendalltau(codes(a), codes(b)).statistic)


def fleiss_kappa(counts: np.ndarray, n_raters: int) -> float:
    """counts: tasks x 2 (fail, pass) over n_raters repetitions. Same as r3_stats.py."""
    n_items = counts.shape[0]
    p_j = counts.sum(axis=0) / (n_items * n_raters)
    p_i = (np.sum(counts * counts, axis=1) - n_raters) / (n_raters * (n_raters - 1))
    p_e = float(np.sum(p_j * p_j))
    if p_e >= 1.0:
        return float("nan")
    return float((p_i.mean() - p_e) / (1 - p_e))


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)
