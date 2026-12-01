#!/usr/bin/env python3
"""Inventory of what the run data hold and of what is missing.

Counts, for the 260 primary runs and for the other sets of runs below .agent_runs/:

  cells, cells with a program, final programs on disk (cache/*.py), initial programs of the kept start on
  disk (cache/attempt1/*.py), program files whose checksum equals the one in grades.csv, cells with a
  second call, cells whose initial and final program differ, program files that belong to no result,
  folders and files of raw replies, and the kinds of events of the call record with their fields.

Missing, with counts where a count exists:

  raw replies of the primary runs (none stored), the first programs that a restart discarded after a
  failed second call (counted again here from the call record), the text of the requests and of the
  feedback in the second request (no field of the call record holds a text), and the output of the test
  runs (grades.csv holds a pass or a failure per program).

The script reads every stored program of the primary runs once to compare checksums. It executes no
program and computes no statistic.

Reads   .agent_runs/r3-<model>-<prompt>-rep<k>/     grades.csv, events.jsonl, cache/, cache/attempt1/
        .agent_runs/sens_extract/, sens_excerpt80/, sens_excerptfull/, xb/, excluded/   the same, and raw/
        reports/r3_fb3/protocol_c14_cells.csv   stored counts of the discarded programs, for a check
Writes  reports/r3_fb7/artifact_inventory_*.csv, NUMBERS_artifact_inventory.md

It was specified after the results of the study were known
(reports/r3_fb7/SPEC_artifact_inventory.md).

    .venv/bin/python scripts/ext/fb7_artifact_inventory.py [--no-write]        (about two minutes, most of it reading files)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fb3_protocol_load import parse_starts  # noqa: E402
from fb3_stats_common import tf  # noqa: E402
from fb6_inputs import EXCERPT_ARMS, RUNS, XB_DATASETS, excerpt_runs, files, lenient_runs, models, need, primary_runs  # noqa: E402
from fb7_common import ROOT, Out, thousands  # noqa: E402

GROUP = "artifact_inventory"
RESTARTS = ROOT / "reports" / "r3_fb3" / "protocol_c14_cells.csv"
FIELDS = ["runs", "cells", "cells_with_program", "final_files", "final_files_of_cells_with_program", "final_checksum_equal", "initial_files",
          "initial_files_of_cells_with_program", "initial_checksum_equal", "cells_with_second_call", "cells_initial_differs_from_final",
          "cells_second_call_same_bytes", "program_files_of_cells_without_program", "runs_with_raw_folder", "raw_files", "raw_first_replies", "raw_second_replies",
          "cells_with_raw_first_reply", "cells_with_several_raw_first_replies"]
THREADS = 8             # the checksums are read with several threads, since most of the time is spent on opening files
TEXT_FIELDS = ("text", "raw_text", "reply", "content", "message", "messages", "prompt", "request", "feedback", "code", "stdout", "stderr", "output")


def sha16(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def by_task(folder: Path) -> dict[str, Path]:
    return {f.name.split("__")[0]: f for f in folder.glob("*.py")} if folder.is_dir() else {}


def inventory(runs: list[Path], checksums: bool, pool: ThreadPoolExecutor) -> Counter:
    c = Counter()
    for root in runs:
        if not (root / "grades.csv").is_file():
            c["runs_without_grades"] += 1
            c["final_files_of_runs_without_grades"] += len(by_task(root / "cache"))
            c["initial_files_of_runs_without_grades"] += len(by_task(root / "cache" / "attempt1"))
            continue
        c["runs"] += 1
        with open(root / "grades.csv", encoding="utf-8", newline="") as f:
            grades = list(csv.DictReader(f))
        final, initial = by_task(root / "cache"), by_task(root / "cache" / "attempt1")
        sums = dict(zip(list(final.values()) + list(initial.values()), pool.map(sha16, list(final.values()) + list(initial.values())))) if checksums else {}
        c["final_files"] += len(final)
        c["initial_files"] += len(initial)
        first_replies: Counter = Counter()
        if (root / "raw").is_dir():
            c["runs_with_raw_folder"] += 1
            for f in (root / "raw").iterdir():
                c["raw_files"] += 1
                c["raw_first_replies"] += "__attempt1__" in f.name
                c["raw_second_replies"] += "__attempt2__" in f.name
                if "__attempt1__" in f.name:
                    first_replies[f.name.split("__")[0]] += 1
        for g in grades:
            t, present, second = g["task"], tf(g["program_present"]), tf(g["repair_attempted"])
            differs = g["sha256_attempt1"] != g["sha256_final"]
            c["cells"] += 1
            c["cells_with_program"] += present
            c["cells_with_second_call"] += second
            c["cells_initial_differs_from_final"] += present and differs
            c["cells_second_call_same_bytes"] += second and not differs
            c["cells_with_raw_first_reply"] += t in first_replies
            c["cells_with_several_raw_first_replies"] += first_replies[t] > 1
            if not present:
                c["program_files_of_cells_without_program"] += (t in final) + (t in initial)
                continue
            if t in final:
                c["final_files_of_cells_with_program"] += 1
                c["final_checksum_equal"] += checksums and sums[final[t]] == g["sha256_final"]
            if t in initial:
                c["initial_files_of_cells_with_program"] += 1
                c["initial_checksum_equal"] += checksums and sums[initial[t]] == g["sha256_attempt1"]
    return c


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-write", action="store_true", help="compute and print, write nothing")
    a = ap.parse_args()
    prim, later, excerpt = primary_runs(), lenient_runs(), excerpt_runs()
    need("fb7_artifact_inventory.py", records=files(prim, "grades.csv", "events.jsonl") + files(later + excerpt, "grades.csv"),
         programs=[r / sub for r in prim + later for sub in ("cache", "cache/attempt1")], tracked=[RESTARTS])
    O = Out(GROUP, "fb7_artifact_inventory.py", "what the run data hold and what is missing")

    groups = [("primary runs", prim, True),
              ("later runs of two models with the lenient rule", later, True),
              ("excerpt reruns, excerpt of 80 lines", [r for r in excerpt if r.parent.name == EXCERPT_ARMS[0]], False),
              ("excerpt reruns, whole public test file", [r for r in excerpt if r.parent.name == EXCERPT_ARMS[1]], False),
              ("runs of the removed model", sorted(p for p in (RUNS / "excluded").glob("r3-*") if p.is_dir()), False)]
    with ThreadPoolExecutor(THREADS) as pool:
        inv = {name: inventory(runs, checksums, pool) for name, runs, checksums in groups}
    rows = [[name, "yes" if checksums else "not compared"] + [inv[name][k] if (checksums or "checksum" not in k) else "" for k in FIELDS]
            + [inv[name]["runs_without_grades"], inv[name]["final_files_of_runs_without_grades"], inv[name]["initial_files_of_runs_without_grades"]]
            for name, _runs, checksums in groups]
    O.csv("artifact_inventory_runs.csv", ["set_of_runs", "checksums_compared"] + FIELDS + ["runs_without_grades", "final_files_of_runs_without_grades", "initial_files_of_runs_without_grades"], rows)

    # runs on the two public benchmarks
    rows = []
    xb = {}
    for ds in XB_DATASETS:
        c = Counter()
        for s in models("panel"):
            root = RUNS / "xb" / ds / s
            if not root.is_dir():
                continue
            c["runs"] += 1
            c["raw_files"] += sum(1 for _ in (root / "raw").iterdir()) if (root / "raw").is_dir() else 0
            if (root / "samples.jsonl").is_file():
                with open(root / "samples.jsonl", encoding="utf-8") as f:
                    c["samples"] += sum(1 for line in f if line.strip())
            c["runs_with_evaluation_results"] += (root / "samples_eval_results.json").is_file()
        xb[ds] = c
        rows.append([ds, c["runs"], c["samples"], c["raw_files"], c["runs_with_evaluation_results"]])
    O.csv("artifact_inventory_public_benchmarks.csv", ["benchmark", "runs", "samples", "raw_reply_files", "runs_with_evaluation_results"], rows)

    # call record of the primary runs: events, their fields, and the starts that a restart discarded after a failed second call
    ev, keys = Counter(), {}
    discarded = Counter()
    disc_cells: set[tuple[str, str]] = set()
    for root in prim:
        _r3, *slug, prompt, _rep = root.name.split("-")
        with open(root / "grades.csv", encoding="utf-8", newline="") as f:
            tasks = [r["task"] for r in csv.DictReader(f)]
        by: dict[str, list[dict]] = {t: [] for t in tasks}
        with open(root / "events.jsonl", encoding="utf-8") as f:
            for line in f:
                e = json.loads(line)
                ev[e["event"]] += 1
                keys.setdefault(e["event"], set()).update(e)
                by[e["task_id"]].append(e)
        for task, evs in by.items():
            for s in parse_starts(evs)[0]:
                if s["a2"] is not None and s["a2"]["event"] == "api_error":
                    discarded["programs"] += 1
                    discarded["first_call_gave_a_program"] += s["a1"]["event"] == "api_call" and not s["a1"]["empty_code"]
                    discarded["start_ended_with_a_restart"] += s["end"] == "reissue"
                    if (root.name, task) not in disc_cells:
                        disc_cells.add((root.name, task))
                        discarded["cells"] += 1
                        discarded["cells_" + prompt] += 1
                        discarded["cells_bridge" if slug[0] == "bridge" else "cells_panel"] += 1
    O.csv("artifact_inventory_events.csv", ["event", "count", "fields"], [[k, ev[k], " ".join(sorted(keys[k]))] for k in sorted(ev)])
    all_keys = set().union(*keys.values())
    text_keys = sorted(all_keys & set(TEXT_FIELDS))
    with open(root / "grades.csv", encoding="utf-8", newline="") as f:
        grade_columns = next(csv.reader(f))

    P = inv["primary runs"]
    with open(RESTARTS, encoding="utf-8", newline="") as f:
        rs = list(csv.DictReader(f))
    O.check("primary runs", 260, P["runs"])
    O.check("cells of the primary runs", 100360, P["cells"])
    O.check("cells with a program that have their final program on disk", P["cells_with_program"], P["final_files_of_cells_with_program"])
    O.check("final programs whose checksum equals grades.csv", P["cells_with_program"], P["final_checksum_equal"])
    O.check("cells with a program that have their initial program on disk", P["cells_with_program"], P["initial_files_of_cells_with_program"])
    O.check("initial programs whose checksum equals grades.csv", P["cells_with_program"], P["initial_checksum_equal"])
    O.check("primary runs with a folder of raw replies", 0, P["runs_with_raw_folder"])
    O.check("fields of the call record that could hold a text of a request, a reply or a test run", [], text_keys)
    O.check("first programs discarded by a restart after a failed second call (stored count)", sum(int(r["discarded_programs"]) for r in rs), discarded["programs"], "reports/r3_fb3/protocol_c14_cells.csv")
    O.check("cells with such a restart (stored count)", len(rs), discarded["cells"], "reports/r3_fb3/protocol_c14_cells.csv")
    O.check("discarded starts whose first call gave a program", discarded["programs"], discarded["first_call_gave_a_program"])
    L = inv["later runs of two models with the lenient rule"]
    O.check("later runs: cells with a program that have both programs on disk, checksums equal", (L["cells_with_program"],) * 2, (L["final_checksum_equal"], L["initial_checksum_equal"]))
    O.check("later runs: cells with a stored first reply", L["cells"], L["cells_with_raw_first_reply"])

    missing = [
        ["raw replies of the primary runs", f"0 of {P['runs']} runs hold a folder of raw replies; {ev['api_call']} responses in the call record", "length of the reply and of the program, finish reason, token counts",
         "the extraction of a program from its reply cannot be checked, and no other extraction rule can be applied"],
        ["first programs discarded by a restart after a failed second call", f"{discarded['programs']} programs in {discarded['cells']} cells", "length and token counts of the discarded reply, and that it failed the public check",
         "these programs cannot be graded; results on the initial program use the program of the later start in these cells"],
        ["text of the requests and of the feedback in the second request", "no field of the call record holds a text", "can be built again from the task files and the driver",
         "whether a rebuilt feedback text equals the one sent was not verified"],
        ["output of the test runs", "grades.csv holds a pass or a failure per program: " + " ".join(grade_columns), "can be produced again from the stored programs", "none, as long as the stored programs are graded again"]]
    O.csv("artifact_inventory_missing.csv", ["kind", "count_or_state", "what_the_record_still_holds", "what_cannot_be_reconstructed"], missing)
    O.csv("artifact_inventory_discarded.csv", ["programs", "cells", "cells_standard_prompt", "cells_secure_prompt", "cells_panel", "cells_conference_models", "starts_ended_with_a_restart"],
          [[discarded["programs"], discarded["cells"], discarded["cells_std"], discarded["cells_sec"], discarded["cells_panel"], discarded["cells_bridge"], discarded["start_ended_with_a_restart"]]])

    # ---------------------------------------------------------------- values for the article
    rf, row = "artifact_inventory_runs.csv", "row 'primary runs'"

    def count(key, quantity, n, source, where, prov="", note=""):
        O.num(key, quantity, thousands(n), n, source, where, prov, note)

    count("runs", "primary runs", P["runs"], rf, f"{row}, runs", "260")
    count("cells", "cells of the primary runs", P["cells"], rf, f"{row}, cells", "100,360")
    count("cells_with_program", "cells with a program", P["cells_with_program"], rf, f"{row}, cells_with_program", "100,302")
    count("cells_without_program", "cells without a program", P["cells"] - P["cells_with_program"], rf, f"{row}, cells minus cells_with_program", "58")
    count("final_on_disk", "cells with a program whose final program is stored", P["final_files_of_cells_with_program"], rf, f"{row}, final_files_of_cells_with_program", "100,302")
    count("final_checksum", "of these, checksum equal to grades.csv", P["final_checksum_equal"], rf, f"{row}, final_checksum_equal", "100,302")
    count("initial_on_disk", "cells with a program whose initial program of the kept start is stored", P["initial_files_of_cells_with_program"], rf, f"{row}, initial_files_of_cells_with_program", "100,302")
    count("initial_checksum", "of these, checksum equal to grades.csv", P["initial_checksum_equal"], rf, f"{row}, initial_checksum_equal", "100,302",
          "the preliminary notes compared the checksum only where the two programs differ")
    count("second_calls", "cells with a second call", P["cells_with_second_call"], rf, f"{row}, cells_with_second_call", "34,013", "printed before")
    count("initial_differs", "cells whose initial and final program differ", P["cells_initial_differs_from_final"], rf, f"{row}, cells_initial_differs_from_final", "33,535", "printed before")
    count("extra_files", "program files of cells that are recorded without a program", P["program_files_of_cells_without_program"], rf, f"{row}, program_files_of_cells_without_program", "6 (3 final and 3 initial)")
    count("raw_primary", "primary runs that store raw replies", P["runs_with_raw_folder"], rf, f"{row}, runs_with_raw_folder", "0")
    count("responses", "responses in the call record of the primary runs", ev["api_call"], "artifact_inventory_events.csv", "row api_call, count", "134,982", "printed before")
    count("failed_calls", "failed calls in the call record", ev["api_error"], "artifact_inventory_events.csv", "row api_error, count", "7,889", "printed before")
    count("restart_events", "restart events in the call record", ev["driver_reissue"], "artifact_inventory_events.csv", "row driver_reissue, count", "7,758", "printed before")
    df = "artifact_inventory_discarded.csv"
    count("discarded_programs", "first programs that restarts discarded after a failed second call", discarded["programs"], df, "programs", "518", "printed before in the section on the protocol")
    count("discarded_cells", "cells with at least one such restart", discarded["cells"], df, "cells", "465", "printed before in the section on the protocol")
    count("discarded_cells_std", "of these cells, standard prompt", discarded["cells_std"], df, "cells_standard_prompt", "309")
    count("discarded_cells_sec", "of these cells, secure prompt", discarded["cells_sec"], df, "cells_secure_prompt", "156")
    count("discarded_cells_panel", "of these cells, panel", discarded["cells_panel"], df, "cells_panel", "462")
    count("discarded_cells_conference", "of these cells, conference models", discarded["cells_bridge"], df, "cells_conference_models", "3")
    row = "row 'later runs of two models with the lenient rule'"
    count("later_runs", "later runs of two models with the lenient rule", L["runs"], rf, f"{row}, runs", "20")
    count("later_cells", "their cells", L["cells"], rf, f"{row}, cells", "7,720")
    count("later_raw_files", "raw replies stored for them", L["raw_files"], rf, f"{row}, raw_files", "10,891")
    count("later_raw_first", "of these, first replies", L["raw_first_replies"], rf, f"{row}, raw_first_replies", "7,727", f"{L['cells_with_several_raw_first_replies']} cells hold more than one, from restarts")
    count("later_raw_second", "of these, second replies", L["raw_second_replies"], rf, f"{row}, raw_second_replies", "3,164")
    tot = Counter()
    for name, prov in (("excerpt reruns, excerpt of 80 lines", ("95", "5,890", "9,998", "5,890 and 5,890")), ("excerpt reruns, whole public test file", ("95", "5,890", "9,971", "5,890 and 5,890"))):
        E = inv[name]
        tag, row = ("excerpt80" if "80" in name else "excerptfull"), f"row '{name}'"
        count(f"{tag}_runs", f"{name}: runs", E["runs"], rf, f"{row}, runs", prov[0])
        count(f"{tag}_cells", f"{name}: cells", E["cells"], rf, f"{row}, cells", prov[1])
        count(f"{tag}_raw_files", f"{name}: raw replies stored", E["raw_files"], rf, f"{row}, raw_files", prov[2])
        count(f"{tag}_program_files", f"{name}: program files (final and initial)", E["final_files"] + E["initial_files"], rf, f"{row}, final_files plus initial_files", prov[3])
        for k in ("raw_files", "final_files", "initial_files"):
            tot[k] += E[k]
    count("sensitivity_raw_files", "raw replies of the two sets of sensitivity runs (later runs and excerpt reruns)", L["raw_files"] + tot["raw_files"], rf, "raw_files, rows of the later runs and the two excerpt arms", "30,860")
    count("excerpt_program_files", "program files of the excerpt reruns", tot["final_files"] + tot["initial_files"], rf, "final_files plus initial_files, rows of the two excerpt arms", "23,560")
    for ds, prov in zip(XB_DATASETS, ("3,116", "7,182")):
        count(f"{ds}_raw_files", f"runs on the public benchmark {ds}: raw replies stored ({xb[ds]['runs']} runs)", xb[ds]["raw_files"], "artifact_inventory_public_benchmarks.csv", f"row {ds}, raw_reply_files", prov)

    intro = ["Reading. For every cell of the primary runs that has a program, the run data hold the final program and the initial program of the start that was kept, "
             "each with the checksum of the grading record. Missing are the raw replies of the primary runs, the first programs that restarts discarded after a failed "
             "second call, the text of the requests and of the feedback in the second request, and the output of the test runs. The last two can be produced again "
             "from the task files, the driver and the stored programs. See `artifact_inventory_missing.csv`."]
    return O.finish(not a.no_write, intro)


if __name__ == "__main__":
    sys.exit(main())
