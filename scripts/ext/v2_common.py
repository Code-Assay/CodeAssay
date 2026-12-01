"""Shared helpers for the CodeAssay v2 task pipeline (journal extension).

v2 tasks are the directories tasks/python/taskNNN with NNN >= 200. The 185
published v1 tasks are never touched by any script in scripts/ext/.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TASKS = ROOT / "tasks" / "python"
AUDIT = ROOT / "audit" / "v2"
REPORTS = ROOT / "reports" / "v2"
REGISTER = AUDIT / "spec_register.csv"
V1_MANIFEST = ROOT / "tasks" / "manifest.json"
V1_CATEGORIES = ROOT / "tasks" / "categories.json"
V2_MANIFEST = ROOT / "tasks" / "manifest_v2.json"
V2_CATEGORIES = ROOT / "tasks" / "categories_v2.json"
V2_SPLIT_MANIFEST = TASKS / "test_split_manifest_v2.json"
V2_START = 200
CATEGORIES = ["ADS", "SPT", "DPS", "FIO", "WNT", "CCA", "CAT", "DBS", "TCQ", "ODP"]


def task_num(name: str) -> int | None:
    m = re.fullmatch(r"task(\d+)", name)
    return int(m.group(1)) if m else None


def v1_ids() -> list[str]:
    return sorted(json.load(open(V1_MANIFEST)).keys(), key=lambda t: (len(t), t))


def v2_ids() -> list[str]:
    out = []
    for p in TASKS.iterdir():
        n = task_num(p.name)
        if p.is_dir() and n is not None and n >= V2_START:
            out.append(p.name)
    return sorted(out, key=lambda t: (len(t), t))


def read_register() -> dict[str, dict]:
    if not REGISTER.exists():
        return {}
    rows = {}
    with open(REGISTER, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["task_id"]] = r
    return rows


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_task_yaml(task_dir: Path) -> dict:
    import yaml
    return yaml.safe_load((task_dir / "task.yaml").read_text(encoding="utf-8"))
