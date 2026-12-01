#!/usr/bin/env python3
"""Compare the serial regrade (fb3_regrade_idle.py) with the stored gradings of the 260 primary r3 runs.

Run from the worktree root:
    .venv/bin/python scripts/ext/fb3_regrade_idle_report.py              # report from stored files
    .venv/bin/python scripts/ext/fb3_regrade_idle_report.py --repeats 6  # also grade the differing programs again

Reads reports/r3_fb3/regrade_idle_results.csv and the grades.csv files. Writes
reports/r3_fb3/regrade_idle.md and regrade_idle_differing.csv. With --repeats, every program whose
serial result differs from a stored grading, or that has two stored results, is graded that many more
times, and the outcomes are written to regrade_idle_repeats.csv.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import statistics as st
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fb3_regrade_idle as rg  # noqa: E402

ROOT = rg.ROOT
OUT = rg.OUT
REPEATS = OUT / "regrade_idle_repeats.csv"


def pct(a: int, b: int) -> str:
    return f"{100 * a / b:.2f}%" if b else "n/a"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=0)
    a = ap.parse_args()

    from fb6_inputs import files, need, primary_runs
    need("fb3_regrade_idle_report.py", records=files(primary_runs(), "grades.csv"), tracked=[rg.RESULTS],
         programs=[r / "cache" for r in primary_runs()] if a.repeats else [])
    with open(rg.RESULTS, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    res = {(r["task"], r["hash"]): r for r in rows}
    assert len(res) == len(rows)
    progs, mixed = rg.load_programs()
    assert all(k in res for k in mixed), "block 1 is not complete"

    differing = [r for r in rows if r["regrade_pass"] != r["stored_first"] or r["regrade_pass"] != r["stored_second"]]
    with open(OUT / "regrade_idle_differing.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rg.FIELDS + ["first_run_dir"])
        w.writeheader()
        for r in differing:
            w.writerow({**r, "first_run_dir": progs[(r["task"], r["hash"])]["path"].parent.parent.name})

    if a.repeats:
        for k in [k for k in os.environ if rg.is_secret_name(k)]:
            del os.environ[k]
        from ext.r3_run import run_suite
        work = Path(tempfile.mkdtemp(prefix="fb3_regrade_rep_"))
        with open(REPEATS, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["task", "hash", "repeat", "pass", "seconds", "load_1min"])
            for r in differing:
                for i in range(1, a.repeats + 1):
                    s = time.time()
                    ok = run_suite(r["task"], "tests_hidden", progs[(r["task"], r["hash"])]["path"], work / "g")
                    w.writerow([r["task"], r["hash"], i, ok, f"{time.time() - s:.2f}", f"{os.getloadavg()[0]:.2f}"])
                    f.flush()

    # effect on cells and on majority outcomes (first grading replaced by the serial result where one exists)
    models = json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
    cells = cells_re = cells_diff = 0
    combos = combos_mixed = maj_changed = 0
    per_model = {}
    for m in models:
        for p in ("std", "sec"):
            per_task: dict[str, list] = {}
            for k in range(1, 6):
                with open(rg.RUNS / f"r3-{m['slug']}-{p}-rep{k}" / "grades.csv", encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        cells += 1
                        old = r["final_hidden_pass"] == "True"
                        new = old
                        key = (r["task"], r["sha256_final"])
                        if r["program_present"] == "True" and key in res:
                            cells_re += 1
                            new = res[key]["regrade_pass"] == "True"
                            cells_diff += old != new
                        per_task.setdefault(r["task"], []).append((old, new))
            so = sn = 0
            for t, lst in per_task.items():
                combos += 1
                o = sum(x[0] for x in lst)
                n = sum(x[1] for x in lst)
                so += o
                sn += n
                combos_mixed += 0 < o < 5
                maj_changed += (o >= 3) != (n >= 3)
            tot = 5 * len(per_task)
            per_model[(m["slug"], p)] = (100 * so / tot, 100 * sn / tot)
    max_shift = max(abs(b - a_) for a_, b in per_model.values())

    L = ["# Serial regrade of stored final programs", ""]
    L.append("Script: `scripts/ext/fb3_regrade_idle.py` (grading), `scripts/ext/fb3_regrade_idle_report.py` (this report).")
    L.append(f"Graded between {rows[0]['graded_utc']} and {rows[-1]['graded_utc']} (UTC), with two pauses, one program at a time.")
    L.append("")
    L.append(f"Distinct final programs of the 260 primary runs: {len(progs)}. Block 1 holds the {len(mixed)} programs of every "
             f"combination of model, prompt and task with mixed stored outcomes. Block 2 is a random sample of "
             f"{sum(1 for r in rows if r['block'] == '2')} of the other {len(progs) - len(mixed)} programs (seed {rg.SEED}).")
    L.append("")
    L.append("| Block | Programs | Same as first grading | Differs from first grading | Two stored first results | Differs from second grading | At the 180 s limit | Median s | Hours | Load median | Load 10% to 90% | Load max |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for b in ("1", "2"):
        R = [r for r in rows if r["block"] == b]
        t = [float(r["seconds"]) for r in R]
        ld = sorted(float(r["load_1min"]) for r in R)
        same = sum(r["regrade_pass"] == r["stored_first"] for r in R)
        both = sum(r["stored_first"] == "both" for r in R)
        d2 = sum(r["stored_second"] != "both" and r["regrade_pass"] != r["stored_second"] for r in R)
        L.append(f"| {b} | {len(R)} | {same} | {len(R) - same - both} | {both} | {d2} | {sum(v >= 179 for v in t)} | "
                 f"{st.median(t):.2f} | {sum(t) / 3600:.1f} | {st.median(ld):.2f} | {ld[len(ld) // 10]:.2f} to {ld[9 * len(ld) // 10]:.2f} | {ld[-1]:.2f} |")
    L.append("")
    to = Counter((r["stored_first"], r["regrade_pass"]) for r in rows if float(r["seconds"]) >= 179)
    L.append(f"Programs at the 180 s limit by (stored first grading, serial result): {dict(to)}.")
    L.append("")
    L.append("The 1-minute load was above 1 during the whole run, since the machine was in use. The run is serial, and it is not a run on an idle machine.")
    L.append("")
    L.append("## Effect on the stored outcomes")
    L.append("")
    L.append(f"Cells: {cells}. Cells whose final program was graded again: {cells_re}. Cells whose outcome differs from the first grading: "
             f"{cells_diff} ({pct(cells_diff, cells_re)} of the cells graded again).")
    L.append(f"Combinations of model, prompt and task: {combos}, of which {combos_mixed} have mixed stored outcomes. "
             f"Majority outcomes (at least 3 of 5) that change when the serial result replaces the first grading: {maj_changed}.")
    L.append(f"Largest change of a pass rate of one model under one prompt: {max_shift:.3f} points.")
    L.append("")
    L.append("## Programs whose serial result differs from a stored grading, or with two stored results")
    L.append("")
    rep = {}
    if REPEATS.exists():
        with open(REPEATS, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                rep.setdefault((r["task"], r["hash"]), []).append(r)
    L.append("| Task | Hash | Run of the first copy | First grading | Second grading | Serial | Serial s | Load | Further gradings (pass of n) | Of these at the limit |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    unstable = 0
    for r in differing:
        k = (r["task"], r["hash"])
        rr = rep.get(k, [])
        np_ = sum(x["pass"] == "True" for x in rr)
        unstable += bool(rr) and 0 < np_ < len(rr)
        L.append(f"| {r['task']} | {r['hash']} | {progs[k]['path'].parent.parent.name} | {r['stored_first']} | {r['stored_second']} | "
                 f"{r['regrade_pass']} | {r['seconds']} | {r['load_1min']} | {f'{np_} of {len(rr)}' if rr else 'not run'} | "
                 f"{sum(float(x['seconds']) >= 179 for x in rr) if rr else ''} |")
    L.append("")
    if rep:
        L.append(f"Of these {len(differing)} programs, {unstable} gave both outcomes in the further gradings on the same machine. "
                 "The further gradings ran right after one another, with the same code and the same fixed hash seed.")
        L.append("")
    (OUT / "regrade_idle.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
