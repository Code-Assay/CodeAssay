#!/usr/bin/env python3
"""Store the counts of failed calls of the runs that the analysis chain does not hold.

Two statements of the supplement rest on the event records of runs outside the 260 primary runs: the calls
of the conference study that ended without a reply, and the tasks of the pilot that were run again after a
first call without a reply. The results package holds neither the run folders of the conference study nor
those of the pilot, so a step of the chain could not count these events there. This script counts them
once from the run folders and writes one small table. `scripts/ext/audit_sources_text.py` reads that table.

One row per run folder:
  study                conference (the folders `.agent_runs/r2-*`) or pilot (the folders
                       `.agent_runs/r3-pilot-<model>` of the models named in reports/v2/pilot.json)
  run                  name of the run folder
  calls_with_reply     `api_call` events
  calls_failed         `api_error` events: calls that failed at the provider or on the network without a reply
  tasks_run_again      tasks whose first call is an `api_error` event and that have a later `api_call` event
  connection_error     of these tasks, tasks whose first event has the error type APIConnectionError
  timeout              of these tasks, tasks whose first event has the error type APITimeoutError
  other_error          of these tasks, tasks with another error type

Writes  reports/r3_fb8/call_failures_other_runs.csv

    .venv/bin/python scripts/ext/fb8_call_failures.py           write the file (needs the run folders)
    .venv/bin/python scripts/ext/fb8_call_failures.py --check   compare the stored file with the run folders

The run folders of the conference study are part of the published conference artifact. The pilot runs are
not published. This script was added after the results of the study were known. It is not a step of the
analysis chain, and it computes no result of the analysis.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
OUT = ROOT / "reports" / "r3_fb8" / "call_failures_other_runs.csv"
HEAD = ["study", "run", "calls_with_reply", "calls_failed", "tasks_run_again", "connection_error", "timeout", "other_error"]


def count(folder: Path) -> list[int]:
    """Counts of one run folder, in the order of the columns after `run`."""
    first: dict[str, dict] = {}
    again: set[str] = set()
    n = Counter()
    with open(folder / "events.jsonl", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            e = json.loads(line)
            if e.get("event") not in ("api_call", "api_error"):
                continue
            n[e["event"]] += 1
            t = e["task_id"]
            if t not in first:
                first[t] = e
            elif first[t]["event"] == "api_error" and e["event"] == "api_call":
                again.add(t)
    kinds = Counter(first[t].get("error_type") for t in again)
    other = sum(v for k, v in kinds.items() if k not in ("APIConnectionError", "APITimeoutError"))
    return [n["api_call"], n["api_error"], len(again), kinds["APIConnectionError"], kinds["APITimeoutError"], other]


def table() -> str:
    folders = [("conference", f) for f in sorted(RUNS.glob("r2-*")) if (f / "events.jsonl").is_file()]
    pilot = sorted(json.loads((ROOT / "reports" / "v2" / "pilot.json").read_text(encoding="utf-8")))
    folders += [("pilot", RUNS / ("r3-pilot-" + m.replace("/", "__"))) for m in pilot]
    missing = [f.name for _s, f in folders if not (f / "events.jsonl").is_file()]
    if missing or not any(s == "conference" for s, _f in folders):
        raise SystemExit("fb8_call_failures.py: event records not found: " + (", ".join(missing) or ".agent_runs/r2-*/events.jsonl"))
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(HEAD)
    for study, f in folders:
        w.writerow([study, f.name] + count(f))
    return buf.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="compare the stored file with the run folders and write nothing")
    args = ap.parse_args()
    text = table()
    if args.check:
        same = OUT.is_file() and OUT.read_text(encoding="utf-8") == text
        print("the stored file equals the counts from the run folders" if same else "the stored file DIFFERS from the counts from the run folders")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({text.count(chr(10)) - 1} run folders)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
