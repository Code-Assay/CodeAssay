#!/usr/bin/env python3
"""Raw code-quality measurements for the r3 corpus (journal extension).

Applies the same tools, versions, arguments and definitions as the published r2
measurement (scripts/remeasure_quality.py, whose functions are imported, not copied)
to the final program of every graded r3 cell:

  style       flake8 violations per 100 logical lines (all codes, and without the
              whitespace-only codes W291, W293, W391, E303)
  complexity  raw mean and maximum cyclomatic complexity (radon)
  security    Bandit and Semgrep (p/python, p/security-audit) finding counts by severity

A cell graded as "no program" is not measured. Nothing here calls a model API. Semgrep
downloads its two public rule sets.

Output
  reports/r3/quality/<run>.csv   one row per task, written when a run is finished
  reports/r3/r3_quality.csv      all runs, written when every run has its file

A run whose file exists is skipped, so the command can be stopped and started again.

Run:  .venv/bin/python scripts/ext/r3_quality.py [--workers 3] [--semgrep scan|skip]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import json
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import remeasure_quality as RQ  # noqa: E402

RUNS = ROOT / ".agent_runs"
OUT = ROOT / "reports" / "r3"
PER_RUN = OUT / "quality"
FIELDS = ["run", "model", "prompt", "rep", "task", "final_hidden_pass", "parses",
          "flake8_total", "flake8_ws", "flake8_nonws", "flake8_codes",
          "raw_loc", "lloc", "sloc", "cc_mean", "cc_max", "cc_blocks",
          "style_per100_lloc", "style_nonws_per100_lloc",
          "bandit_total", "bandit_high", "bandit_medium", "bandit_low", "bandit_tests",
          "semgrep_total", "semgrep_error", "semgrep_warning", "semgrep_info", "semgrep_rules"]


def run_list() -> list[tuple[str, str, str, int]]:
    models = json.loads((ROOT / "configs" / "r3_panel.json").read_text())["models"]
    return [(f"r3-{m['slug']}-{p}-rep{k}", m["slug"], p, k) for m in models for p in ("std", "sec") for k in range(1, 6)]


def measure_run(run: str, slug: str, prompt: str, rep: int, semgrep: str) -> str:
    out_file = PER_RUN / f"{run}.csv"
    if out_file.exists():
        return f"{run}: present, skipped"
    root = RUNS / run
    grades = {r["task"]: r for r in csv.DictReader(open(root / "grades.csv", encoding="utf-8"))}
    with tempfile.TemporaryDirectory(prefix="r3q_") as tmp:
        dest = Path(tmp) / run.replace(".", "_")
        dest.mkdir()
        mapping: dict[str, str] = {}
        for f in sorted((root / "cache").glob("*.py")):
            task = f.name.split("__")[0]
            if task not in grades or grades[task]["program_present"] != "True":
                continue
            shutil.copy(f, dest / f"{task}.py")
            mapping[f"{task}.py"] = task
        fl = RQ.measure_flake8(dest, mapping)
        bd = RQ.measure_bandit(dest, mapping)
        rd = RQ.measure_radon(dest, mapping)
        sg: dict[str, dict] = {t: {"sev": Counter(), "rules": Counter()} for t in mapping.values()}
        if semgrep == "scan":
            for ruleset in RQ.SEMGREP_RULESETS:
                findings, scanned = RQ.semgrep_scan(dest, ruleset)
                if scanned != len(mapping):
                    raise SystemExit(f"semgrep scanned {scanned} of {len(mapping)} files in {run} ({ruleset})")
                for r in findings:
                    task = mapping.get(r["file"])
                    if task is None:
                        continue
                    sg[task]["sev"][str(r["severity"]).upper()] += 1
                    sg[task]["rules"][r["check_id"]] += 1
        rows = []
        for task in sorted(mapping.values()):
            c = fl[task]
            ws = sum(c[k] for k in RQ.WHITESPACE_CODES)
            total = sum(c.values())
            r = rd[task]
            lloc = r["lloc"]
            b = bd[task]
            s = sg[task]
            rows.append({
                "run": run, "model": slug, "prompt": prompt, "rep": rep, "task": task,
                "final_hidden_pass": int(grades[task]["final_hidden_pass"] == "True"),
                "parses": int(RQ.parses(dest / f"{task}.py")),
                "flake8_total": total, "flake8_ws": ws, "flake8_nonws": total - ws,
                "flake8_codes": RQ.counter_str(c),
                "raw_loc": r["loc"], "lloc": lloc, "sloc": r["sloc"],
                "cc_mean": "" if r["cc_mean"] is None else f"{r['cc_mean']:.4f}",
                "cc_max": "" if r["cc_max"] is None else r["cc_max"], "cc_blocks": r["cc_blocks"],
                "style_per100_lloc": "" if not lloc else f"{100 * total / lloc:.4f}",
                "style_nonws_per100_lloc": "" if not lloc else f"{100 * (total - ws) / lloc:.4f}",
                "bandit_total": b["total"], "bandit_high": b["sev"].get("HIGH", 0),
                "bandit_medium": b["sev"].get("MEDIUM", 0), "bandit_low": b["sev"].get("LOW", 0),
                "bandit_tests": RQ.counter_str(b["tests"]),
                "semgrep_total": "" if semgrep != "scan" else sum(s["sev"].values()),
                "semgrep_error": "" if semgrep != "scan" else s["sev"].get("ERROR", 0),
                "semgrep_warning": "" if semgrep != "scan" else s["sev"].get("WARNING", 0),
                "semgrep_info": "" if semgrep != "scan" else s["sev"].get("INFO", 0),
                "semgrep_rules": "" if semgrep != "scan" else RQ.counter_str(s["rules"]),
            })
    tmp_file = out_file.with_suffix(".tmp")
    with open(tmp_file, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tmp_file.replace(out_file)
    return f"{run}: {len(rows)} programs measured"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--semgrep", choices=["scan", "skip"], default="scan")
    ap.add_argument("--only", default="", help="measure only runs whose name contains this text")
    a = ap.parse_args()
    runs = [r for r in run_list() if a.only in r[0]]
    from ext.fb6_inputs import need
    todo = [r[0] for r in runs if not (PER_RUN / f"{r[0]}.csv").exists()]      # a run with a stored file is not measured again
    need("r3_quality.py", records=[RUNS / r / "grades.csv" for r in todo], programs=[RUNS / r / "cache" for r in todo])
    PER_RUN.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
        for msg in ex.map(lambda r: measure_run(*r, a.semgrep), runs):
            print(msg, flush=True)
    files = [PER_RUN / f"{r[0]}.csv" for r in run_list()]
    if all(f.exists() for f in files):
        with open(OUT / "r3_quality.csv", "w", newline="", encoding="utf-8") as out:
            w = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
            w.writeheader()
            for f in files:
                w.writerows(csv.DictReader(open(f, encoding="utf-8")))
        print(f"wrote {OUT / 'r3_quality.csv'}")
    else:
        print(f"{sum(f.exists() for f in files)} of {len(files)} runs measured; combined file not written")


if __name__ == "__main__":
    main()
