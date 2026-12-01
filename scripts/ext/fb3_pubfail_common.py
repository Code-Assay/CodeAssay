#!/usr/bin/env python3
"""Shared helpers for scripts/ext/fb3_pubfail.py (item 7, programs that pass the hidden
suite and fail the public suite).

Reads stored data only:
    configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json
    .agent_runs/r3-<slug>-<std|sec>-rep<k>/grades.csv
    .agent_runs/r3-<slug>-<std|sec>-rep<k>/cache/<task>__<model>__<variant>.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
TASKS = ROOT / "tasks" / "python"
OUT = ROOT / "reports" / "r3_fb3"
REPS = [1, 2, 3, 4, 5]
PROMPTS = ["std", "sec"]
VARIANT = {"std": "standard", "sec": "secure"}
SEED = 20261123

RUNS_CSV = OUT / "pubfail_runs.csv"
TESTS_CSV = OUT / "pubfail_tests.csv"
CLASSES_CSV = OUT / "pubfail_classes.csv"
REPORT_MD = OUT / "pubfail.md"
CHECK_CSV = OUT / "pubfail_check40.csv"
CHECK_KEY_CSV = OUT / "pubfail_check40_key.csv"


def panel_models() -> list[dict]:
    models = json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
    return [m for m in models if m["arm"] == "panel"]


def task_sets() -> dict[str, str]:
    c1 = json.loads((ROOT / "tasks" / "categories.json").read_text(encoding="utf-8"))
    c2 = json.loads((ROOT / "tasks" / "categories_v2.json").read_text(encoding="utf-8"))
    return {**{t: "v1" for t in c1}, **{t: "v2" for t in c2}}


def task_key(t: str) -> tuple[int, str]:
    return (len(t), t)


def cache_key(task: str, model_id: str, prompt: str) -> str:
    return f"{task}__{model_id.replace('/', '__')}__{VARIANT[prompt]}.py"


def load_cells() -> list[dict]:
    """Cells of the 19 panel models, both prompts, five repetitions, whose final program passes the
    hidden suite and fails the public suite in the stored grades. One dict per cell with the path of
    the stored final program and its hash (first 16 hex digits of SHA-256, as in grades.csv)."""
    cells = []
    for m in panel_models():
        for p in PROMPTS:
            for k in REPS:
                run = RUNS / f"r3-{m['slug']}-{p}-rep{k}"
                with open(run / "grades.csv", encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        if r["final_hidden_pass"] == "True" and r["final_public_pass"] == "False":
                            path = run / "cache" / cache_key(r["task"], m["id"], p)
                            if not path.exists():
                                raise SystemExit(f"stored program missing: {path}")
                            h = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
                            if h != r["sha256_final"]:
                                raise SystemExit(f"hash of the stored program differs from grades.csv: {path}")
                            cells.append({"slug": m["slug"], "prompt": p, "rep": k, "task": r["task"], "hash": h,
                                          "path": path, "second_call": r["repair_attempted"] == "True"})
    cells.sort(key=lambda c: (task_key(c["task"]), c["hash"], c["slug"], c["prompt"], c["rep"]))
    return cells


def distinct_programs(cells: list[dict]) -> dict[tuple[str, str], list[dict]]:
    """(task, hash) -> cells, in sorted order of task and hash."""
    out: dict[tuple[str, str], list[dict]] = {}
    for c in cells:
        out.setdefault((c["task"], c["hash"]), []).append(c)
    return out


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)
