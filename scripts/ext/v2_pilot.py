#!/usr/bin/env python3
"""Discrimination pilot for v2 tasks (PROCESS.md step 7).

Runs pilot models through scripts/agents/openrouter_agent.py under the r2
settings (temperature 0, 16,384 output tokens, repair once on public tests) on
v2 tasks only, grades on hidden tests with runner/codeassay_runner.py, and
writes reports/v2/pilot.md plus a `pilot` column into the register.

Pilot models are chosen OUTSIDE the evaluation panel so the gate does not select
on the dependent variable of the study. Run directories:
  .agent_runs/r3-pilot-<slug>/   (tasks/python holds copies of v2 tasks only)

Usage:
  python scripts/ext/v2_pilot.py --models m1 m2 m3 [--tasks task200 task201] [--dry-run]
Requires OPENROUTER_API_KEY in the environment (source .env first).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.v2_common import REGISTER, REPORTS, ROOT, TASKS, read_register, v2_ids  # noqa: E402
import run_agents as ra  # noqa: E402

AGENT = ROOT / "scripts" / "agents" / "openrouter_agent.py"
R2_ENV = {"OPENROUTER_TEMPERATURE": "0", "OPENROUTER_MAX_OUTPUT_TOKENS": "16384",
          "OPENROUTER_TOKEN_BUDGET": "10000000", "PYTHONHASHSEED": "0"}
DEFAULT_MODELS = ["deepseek/deepseek-chat-v3-0324", "mistralai/mistral-small-2603", "qwen/qwen3-coder-30b-a3b-instruct"]
# ibm-granite/granite-4.2-8b was dropped on 2026-09-05: it is a reasoning model that spent the whole
# 16,384-token output budget on reasoning and returned no program on 152 of 174 tasks.


def slug(model: str) -> str:
    return model.replace("/", "__").replace(":", "_")


def check_model(model: str) -> bool:
    req = urllib.request.Request(f"https://openrouter.ai/api/v1/models/{model}/endpoints",
                                 headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        eps = d.get("data", {}).get("endpoints", [])
        print(f"[pilot] {model}: {len(eps)} endpoints")
        return bool(eps)
    except Exception as e:  # noqa
        print(f"[pilot] {model}: NOT AVAILABLE ({e})")
        return False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    ap.add_argument("--tasks", nargs="*", default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report-only", action="store_true",
                    help="rebuild pilot.md and pilot.json from the results.csv of every model's run directory")
    a = ap.parse_args()
    ids = a.tasks or v2_ids()
    if a.report_only:
        write_report(a.models, ids)
        return
    for t in ids:
        if not (TASKS / t / "tests_public").exists():
            sys.exit(f"{t} has no tests_public; run scripts/ext/v2_split.py first")
    if "OPENROUTER_API_KEY" not in os.environ:
        sys.exit("OPENROUTER_API_KEY not set (set -a; . ./.env; set +a)")
    models = [m for m in a.models if check_model(m)]
    if len(models) < len(a.models):
        sys.exit("one or more pilot models are not served; choose replacements")
    if a.dry_run:
        print("dry run ok:", models, len(ids), "tasks"); return
    os.environ.update(R2_ENV)
    prior = json.load(open(REPORTS / "pilot.json")) if (REPORTS / "pilot.json").exists() else {}
    results = {m: dict(prior.get(m, {})) for m in models}
    for m in models:
        name = f"r3-pilot-{slug(m)}"
        run_root = ra.RUNS / name
        ws = run_root / "tasks" / "python"
        ws.mkdir(parents=True, exist_ok=True)
        for t in ids:
            if (ws / t).exists():
                shutil.rmtree(ws / t)
            shutil.copytree(TASKS / t, ws / t)
        import shlex
        cmd = (f"python {shlex.quote(str(AGENT))} --task {{task_dir}} --tests {{test_file}} --cache {{run_root}}/cache "
               f"--repair-once --model {m}")
        print(f"[pilot] {name}: {len(ids)} tasks")
        for t in ids:
            ra.run_agent_on_task(cmd, ws / t, TASKS / t, run_root)
        ra.score_workspace(name, run_root)
        rows = ra.load_csv(run_root / "results.csv")
        for t, row in rows.items():
            if t.startswith("task"):
                results[m][t] = float(row.get("correctness") or 0)
    write_report(models, ids)


def write_report(models: list, ids: list) -> None:
    """Rebuild the pilot report from every model's results.csv; the run directories are the source of truth."""
    results = {}
    for m in models:
        run_root = ra.RUNS / f"r3-pilot-{slug(m)}"
        rows = ra.load_csv(run_root / "results.csv") if (run_root / "results.csv").exists() else {}
        results[m] = {t: float(row.get("correctness") or 0) for t, row in rows.items() if t.startswith("task")}
    all_ids = sorted({t for m in models for t in results[m]}, key=lambda t: int(t[4:]))
    reg = read_register()
    lines = ["# v2 discrimination pilot", "", "| task | " + " | ".join(models) + " | solved by all | ceiling |", "|---|" + "---|" * (len(models) + 2)]
    ceiling = {}
    for t in all_ids:
        vals = [results[m].get(t) for m in models]
        complete = all(v is not None for v in vals)
        solved_all = complete and all(v >= 1.0 for v in vals)
        if complete:
            ceiling[t] = solved_all
        cells = " | ".join("-" if v is None else f"{v:.2f}" for v in vals)
        lines.append(f"| {t} | {cells} | {'yes' if solved_all else ('no' if complete else 'incomplete')} | {'CEILING' if solved_all else ''} |")
    n_c = sum(ceiling.values())
    lines += ["", f"{n_c}/{len(ceiling)} tasks with complete results solved by every pilot model (ceiling); {len(all_ids) - len(ceiling)} incomplete."]
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "pilot.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    json.dump(results, open(REPORTS / "pilot.json", "w"), indent=1)
    # register column
    if reg:
        rows = list(csv.DictReader(open(REGISTER, newline="", encoding="utf-8")))
        fields = list(rows[0].keys())
        if "pilot" not in fields:
            fields.append("pilot")
        for r in rows:
            if r["task_id"] in ceiling:
                r["pilot"] = "ceiling" if ceiling[r["task_id"]] else "discriminates"
        with open(REGISTER, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    print("\n".join(lines[-2:]))


if __name__ == "__main__":
    main()
