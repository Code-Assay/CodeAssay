#!/usr/bin/env python3
"""Sources for the numerical audit of two tables of the Methods: the rules for the final program of a cell
(tab:rules) and the record of the runs (tab:runrecord).

Both tables hold the denominators and the counts of missing programs that the Results use. Until now their
values stood in report files in Markdown or in cells of mixed text. This script counts every value of the two
tables again from the run records of the 260 primary runs and writes one row per value, so that the audit
(`scripts/ext/fb5_audit.py`) can compare the printed cells with a CSV value. Where an earlier output file
already holds the value, the claims file names that file as the first source and this file as the second.

Counted from `grades.csv` (one row per cell):
  cells, cells with and without a final program, cells with a second call, cells whose initial program
  differs from the final one (first eight bytes of the SHA-256 checksum, as stored), cells whose two gradings
  of the final program differ, cells with a final program and no second call.
Counted from `events.jsonl` (one row per call and per driver event):
  responses, responses with an empty body (no text and no finish reason), failed calls by error type, restart
  events, replies that ended at the output limit, cost as the sum over the calls, and the cases of tab:rules.
  For the cases of tab:rules the events of a cell are split into starts with `parse_starts` of
  `fb3_protocol_load.py`. The last start of a cell gives its final program. A start is a first call with what
  follows it until the driver starts the task again.

The script checks these identities and stops with exit code 1 if one fails:
  cells = cells with a program + cells without a program
  cells with a second call = cells whose second reply holds text + cells whose second response holds no text
  cells whose initial program differs from the final one = cells with a second call - cells with a second
      response without text - cells whose second program has the bytes of the first
  failed calls = sum over the error types;  failed calls = failed first calls + failed second calls
It also compares its counts with the counts that `fb3_protocol.py` wrote as text into
reports/r3_fb3/protocol_c15_rules.csv, and stops if one differs.

One more value comes from the one graded run of the model that was removed from the panel during the runs
(`.agent_runs/excluded/`): the number of tasks it passed, which Section 4.2 of the article states.

Reads   .agent_runs/r3-<model>-<prompt>-rep<k>/grades.csv and events.jsonl (260 runs),
        .agent_runs/excluded/r3-qwen35-9b-std-rep1/grades.csv, reports/r3/r3_runs.csv,
        reports/r3_fb3/protocol_c15_rules.csv
Writes  reports/r3_fb6/audit_sources_tables.csv   key, value, how, inputs

It was specified after the results of the study were known.
It adds no analysis and replaces no result.

    .venv/bin/python scripts/ext/fb6_audit_tables.py        (about one minute)
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb3_protocol_load import parse_starts  # noqa: E402
from fb6_inputs import files, need, primary_runs  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "r3_fb6" / "audit_sources_tables.csv"
RUNS_CSV = ROOT / "reports" / "r3" / "r3_runs.csv"
RULES_CSV = ROOT / "reports" / "r3_fb3" / "protocol_c15_rules.csv"
REMOVED = ROOT / ".agent_runs" / "excluded" / "r3-qwen35-9b-std-rep1" / "grades.csv"
GRADES = ".agent_runs/r3-<model>-<prompt>-rep<k>/grades.csv"
EVENTS = ".agent_runs/r3-<model>-<prompt>-rep<k>/events.jsonl"
ERROR_TYPES = ("RateLimitError", "APIConnectionError", "InternalServerError", "APITimeoutError")


def tf(x: str) -> bool:
    return x == "True"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.parse_args()
    runs = primary_runs()
    need("fb6_audit_tables.py", records=files(runs, "grades.csv", "events.jsonl") + [REMOVED], tracked=[RUNS_CSV, RULES_CSV])

    g, e = Counter(), Counter()
    cost = []
    second_fail_cells = set()
    for root in runs:
        with open(root / "grades.csv", encoding="utf-8", newline="") as f:
            grades = {r["task"]: r for r in csv.DictReader(f)}
        for r in grades.values():
            g["cells"] += 1
            present, second = tf(r["program_present"]), tf(r["repair_attempted"])
            g["with_program"] += present
            g["without_program"] += not present
            g["second_call"] += second
            g["first_final"] += present and not second
            g["initial_differs"] += second and r["sha256_attempt1"] != r["sha256_final"]
            g["second_call_same_bytes"] += second and r["sha256_attempt1"] == r["sha256_final"]
            g["gradings_differ"] += r["final_hidden_pass"] != r["final_hidden_pass_regrade"]
        by_task: dict[str, list[dict]] = {t: [] for t in grades}
        with open(root / "events.jsonl", encoding="utf-8") as f:
            for line in f:
                ev = json.loads(line)
                kind = ev["event"]
                if kind == "api_call":
                    e["responses"] += 1
                    cost.append(float(ev.get("cost_usd") or 0.0))
                    e["empty_body"] += bool(ev["empty_code"]) and ev["finish_reason"] is None
                    e["at_limit"] += ev["finish_reason"] == "length"
                elif kind == "api_error":
                    e["failed"] += 1
                    e["failed." + str(ev["error_type"])] += 1
                elif kind == "driver_reissue":
                    e["restart_events"] += 1
                by_task[ev["task_id"]].append(ev)
        for task, evs in by_task.items():
            starts, _ = parse_starts(evs)
            for s in starts:
                a1, a2 = s["a1"], s["a2"]
                if a1["event"] == "api_error":
                    e["first_failed"] += 1
                    e["first_failed_restart_events"] += s["end"] == "reissue"
                elif a1["empty_code"]:
                    e["first_empty_body_starts"] += a1["finish_reason"] is None
                else:
                    e["first_text_finish_error"] += a1["finish_reason"] == "error"
                if a2 is not None and a2["event"] == "api_error":
                    e["second_failed"] += 1
                    second_fail_cells.add((root.name, task))
            if not starts:
                continue
            last = starts[-1]
            a2 = last["a2"]
            if tf(grades[task]["program_present"]) and a2 is not None and a2["event"] == "api_call":
                if a2["empty_code"]:
                    e["second_no_text_cells"] += 1
                else:
                    e["second_text_cells"] += 1
                    e["second_text_at_limit"] += a2["finish_reason"] == "length"
                    e["second_text_finish_error"] += a2["finish_reason"] == "error"
                    e["second_text_same_bytes"] += grades[task]["sha256_attempt1"] == grades[task]["sha256_final"]

    with open(RUNS_CSV, encoding="utf-8", newline="") as f:
        per_run = [float(r["cost_usd"]) for r in csv.DictReader(f)]

    with open(REMOVED, encoding="utf-8", newline="") as f:
        removed = list(csv.DictReader(f))
    removed_pass = sum(tf(r["final_hidden_pass"]) for r in removed)

    # counts that fb3_protocol.py wrote as text: case -> whole numbers of the two count columns, in order
    with open(RULES_CSV, encoding="utf-8", newline="") as f:
        stored = {r["case"]: [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", r["responses_or_calls"] + " ; " + r["cells"])]
                  for r in csv.DictReader(f)}
    same = [("First call fails at the provider", [e["first_failed"]]),
            ("First response has an empty body (no text, no provider name)", [e["first_empty_body_starts"]]),
            ("First reply ends at the output limit without text", None),
            ("... of these, finish reason \"error\"", None),
            ("Initial program passes the public check during generation", [g["first_final"]]),
            ("Second call fails at the provider", [e["second_failed"], len(second_fail_cells)]),
            ("... of these, second program has the same bytes as the first", [e["second_text_same_bytes"]])]
    differ = [case for case, mine in same if mine is not None and stored.get(case) != mine]
    if stored["First reply ends at the output limit without text"][1] != g["without_program"]:
        differ.append("First reply ends at the output limit without text")
    if stored["Second response has an empty body"][1] + stored["Second reply ends at the output limit without text"][1] != e["second_no_text_cells"]:
        differ.append("second response without text")
    if stored["Second reply holds text, any finish reason"][1] != e["second_text_cells"]:
        differ.append("Second reply holds text, any finish reason")

    checks = [
        ("counts equal the counts in reports/r3_fb3/protocol_c15_rules.csv" + (": " + ", ".join(differ) if differ else ""), not differ),
        ("cells = with a program + without a program", g["cells"] == g["with_program"] + g["without_program"]),
        ("cells with a second call = second reply with text + second response without text",
         g["second_call"] == e["second_text_cells"] + e["second_no_text_cells"]),
        ("initial program differs = second call - no text - same bytes",
         g["initial_differs"] == g["second_call"] - e["second_no_text_cells"] - e["second_text_same_bytes"]),
        ("failed calls = sum over the error types", e["failed"] == sum(e["failed." + t] for t in ERROR_TYPES)),
        ("failed calls = failed first calls + failed second calls", e["failed"] == e["first_failed"] + e["second_failed"]),
        ("cells with a program and no second call = cells - second call - without a program",
         g["first_final"] == g["cells"] - g["second_call"] - g["without_program"]),
    ]
    bad = [name for name, ok in checks if not ok]
    if bad:
        raise SystemExit("fb6_audit_tables.py: an identity does not hold, nothing was written: " + "; ".join(bad))

    rows = [
        ("run.cells", g["cells"], "cells, one task in one run", GRADES),
        ("run.cells_with_program", g["with_program"], "cells with a final program", GRADES),
        ("run.cells_without_program", g["without_program"], "cells without a program", GRADES),
        ("run.cells_second_call", g["second_call"], "cells with a second call", GRADES),
        ("run.initial_graded_too", g["initial_differs"], "cells with a second call whose initial program differs from the final one in its checksum", GRADES),
        ("run.responses", e["responses"], "calls that returned a response (api_call events)", EVENTS),
        ("run.responses_empty_body", e["empty_body"], "responses with no text and no finish reason", EVENTS),
        ("run.failed_calls", e["failed"], "calls that failed at the provider or the network (api_error events)", EVENTS),
        ("run.failed_rate_limit", e["failed.RateLimitError"], "failed calls of the type RateLimitError", EVENTS),
        ("run.failed_connection", e["failed.APIConnectionError"], "failed calls of the type APIConnectionError", EVENTS),
        ("run.failed_server_error", e["failed.InternalServerError"], "failed calls of the type InternalServerError", EVENTS),
        ("run.failed_timeout", e["failed.APITimeoutError"], "failed calls of the type APITimeoutError", EVENTS),
        ("run.restart_events", e["restart_events"], "driver_reissue events", EVENTS),
        ("run.replies_at_limit", e["at_limit"], "responses with the finish reason length", EVENTS),
        ("run.gradings_differ", g["gradings_differ"], "cells whose two gradings of the final program differ", GRADES),
        ("run.cost_usd_calls", f"{math.fsum(cost):.6f}", "cost in USD, sum over the responses", EVENTS),
        ("run.cost_usd_runs", f"{math.fsum(per_run):.6f}", "cost in USD, sum of the column cost_usd, which holds four decimals per run (not the printed value)",
         "reports/r3/r3_runs.csv"),
        ("rule.first_program_final", g["first_final"], "cells with a final program and no second call", GRADES),
        ("rule.second_text_cells", e["second_text_cells"], "cells whose last start has a second reply with text", EVENTS + "; " + GRADES),
        ("rule.second_text_at_limit", e["second_text_at_limit"], "of these, second reply with the finish reason length", EVENTS),
        ("rule.second_text_finish_error", e["second_text_finish_error"], "of these, second reply with the finish reason error", EVENTS),
        ("rule.second_text_same_bytes", e["second_text_same_bytes"], "of these, initial and final program with the same checksum", EVENTS + "; " + GRADES),
        ("rule.second_no_text_cells", e["second_no_text_cells"], "cells with a program whose last start has a second response without text", EVENTS + "; " + GRADES),
        ("rule.second_failed_programs", e["second_failed"], "starts whose second call failed at the provider (a first program was discarded)", EVENTS),
        ("rule.second_failed_cells", len(second_fail_cells), "cells with at least one such start", EVENTS),
        ("rule.first_failed_calls", e["first_failed"], "starts whose first call failed at the provider", EVENTS),
        ("rule.first_failed_restart_events", e["first_failed_restart_events"], "of these, starts that end with a driver_reissue event", EVENTS),
        ("rule.first_empty_body_starts", e["first_empty_body_starts"], "starts whose first response has no text and no finish reason", EVENTS),
        ("rule.no_program_cells", g["without_program"], "cells without a program", GRADES),
        ("rule.first_text_finish_error", e["first_text_finish_error"], "first replies with text and the finish reason error", EVENTS),
        ("removed.tasks", len(removed), "tasks in the one graded run of the removed model, standard prompt", ".agent_runs/excluded/r3-qwen35-9b-std-rep1/grades.csv"),
        ("removed.tasks_passed", removed_pass, "of these, tasks whose final program passes the hidden tests", ".agent_runs/excluded/r3-qwen35-9b-std-rep1/grades.csv"),
        ("removed.pass_pct", f"{100 * removed_pass / len(removed):.8f}", "pass rate of that run in percent", ".agent_runs/excluded/r3-qwen35-9b-std-rep1/grades.csv"),
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["key", "value", "how", "inputs"])
        w.writerows(rows)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} values, {len(checks)} identities hold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
