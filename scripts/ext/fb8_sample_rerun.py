#!/usr/bin/env python3
"""Grading and tool measurement again on a random sample of the stored programs.

Part 1, grading. A random sample of cells that have a program is drawn from the 260 primary runs
(fixed seed, size --cells, default 1000). The stored final program of each cell is graded again on
the hidden tests with `run_suite` of `scripts/ext/r3_run.py`, the function of the study, one program
at a time. The result is compared with the stored first grading (`final_hidden_pass` of grades.csv).

Part 2, tools. A random sample of runs is drawn with the same seed (size --runs, default 10). Flake8,
Bandit and Radon measure every stored final program of these runs again with `measure_run` of
`scripts/ext/fb5_tools.py`. The values are compared with `reports/r3_fb5/quality_corrected.csv`.
Semgrep is not run again here, since its rule sets come from a registry that gives them no version.

What the check shows: for the sampled programs, the stored grade and the stored tool values are
obtained again on the same machine with the same software. It is a check of repeatability on a
sample. It does not show that the tests or the tools are correct.

Nothing here calls a model API. Variables whose names look like a key or token are removed from the
environment before the first program is run.

Reads   configs/r3_panel.json, .agent_runs/r3-<model>-<prompt>-rep<k>/grades.csv and cache/*.py,
        the task files, reports/r3_fb5/quality_corrected.csv.
Writes  reports/r3_fb8/sample_rerun_grading.csv, sample_rerun_tools.csv and SAMPLE_RERUN.md.
        No timestamp and no duration is written.

Run from the repository root (about one hour, most of it for programs that run into the limit of
180 seconds):

    .venv/bin/python scripts/ext/fb8_sample_rerun.py

The script is not a step of `fb6_run_chain.py`, because of its duration. Its outputs are stored.
The exit code is 0 also when a value differs. Differences are listed in the outputs.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
OUT = ROOT / "reports" / "r3_fb8"
SEED = 8
VARIANT = {"std": "standard", "sec": "secure"}
SECRET = ("KEY", "TOKEN", "SECRET", "PASSWORD", "CREDENTIAL")


def sha16(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cells", type=int, default=1000, help="size of the sample of cells for the grading")
    ap.add_argument("--runs", type=int, default=10, help="size of the sample of runs for the tools")
    a = ap.parse_args()
    models = [m for m in json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
              if m["arm"] in ("panel", "bridge")]
    runs, cells = [], []
    for m in models:
        for p in ("std", "sec"):
            for k in range(1, 6):
                run = f"r3-{m['slug']}-{p}-rep{k}"
                runs.append((run, m["slug"], p, k))
                with open(RUNS / run / "grades.csv", encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        if r["program_present"] == "True":
                            path = RUNS / run / "cache" / f"{r['task']}__{m['id'].replace('/', '__')}__{VARIANT[p]}.py"
                            cells.append((run, r["task"], r["sha256_final"], r["final_hidden_pass"], path))
    assert len(runs) == 260
    rng = random.Random(SEED)
    sample = sorted(rng.sample(cells, a.cells))
    tool_runs = sorted(rng.sample(runs, a.runs))

    for k in [k for k in os.environ if any(s in k.upper() for s in SECRET)]:
        del os.environ[k]
    work = Path(tempfile.mkdtemp(prefix="fb8_rerun_"))
    tmp = work / "tmp"
    tmp.mkdir()
    os.environ["TMPDIR"] = str(tmp)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    from ext.r3_run import run_suite

    OUT.mkdir(parents=True, exist_ok=True)
    g_rows = []
    for i, (run, task, h, stored, path) in enumerate(sample, 1):
        if sha16(path) != h:
            sys.exit(f"hash of the stored program differs from grades.csv: {run} {task}")
        ok = run_suite(task, "tests_hidden", path, work / "g")
        g_rows.append([run, task, h, stored, str(bool(ok)), "yes" if str(bool(ok)) == stored else "NO"])
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(exist_ok=True)
        if i % 100 == 0:
            print(f"[grading] {i} of {len(sample)}, differing so far: {sum(r[5] == 'NO' for r in g_rows)}", flush=True)
    with (OUT / "sample_rerun_grading.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["run", "task", "hash_of_the_final_program", "stored_first_grading", "grading_again", "equal"])
        w.writerows(g_rows)

    os.environ["TMPDIR"] = str(work)
    import ext.fb5_tools as T
    with (ROOT / "reports" / "r3_fb5" / "quality_corrected.csv").open(newline="", encoding="utf-8") as fh:
        stored_q = {(r["run"], r["task"]): r for r in csv.DictReader(fh)}
    cols = [c for c in next(iter(stored_q.values())) if not c.startswith("semgrep")]
    t_rows, n_prog, n_val, n_diff = [], 0, 0, 0
    per_col = Counter()
    for j, (run, slug, p, k) in enumerate(tool_runs, 1):
        res = T.measure_run((run, slug, p, k, "skip", str(work)))
        d = 0
        for row in res["rows"]:
            old = stored_q[(run, row["task"])]
            if row["bandit_status"] != "analyzed":      # as in fb5_tools.py: no Bandit value for a program that Bandit could not analyze
                for c in T.BANDIT_COLS:
                    row[c] = ""
            n_prog += 1
            for c in cols:
                n_val += 1
                if str(row[c]) != old[c]:
                    d += 1
                    per_col[c] += 1
                    t_rows.append([run, row["task"], c, old[c], str(row[c])])
        n_diff += d
        print(f"[tools] {j} of {len(tool_runs)} {run}: {len(res['rows'])} programs, values differing: {d}", flush=True)
    shutil.rmtree(work, ignore_errors=True)
    with (OUT / "sample_rerun_tools.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["run", "task", "column", "stored_value", "value_again"])
        w.writerows(t_rows)

    g_bad = [r for r in g_rows if r[5] == "NO"]
    L = ["# Grading and tool measurement again on a random sample", "",
         "Generated by `scripts/ext/fb8_sample_rerun.py`. Do not edit by hand.", "",
         "The check repeats the grading and the tool measurement for a random sample of the stored programs, on the machine",
         "of the study and with the software of the study. It shows whether the stored values are obtained again for the",
         "sample. It does not show that the tests or the tools are correct.", "",
         "## Grading", "",
         f"Cells with a program in the 260 primary runs: {len(cells):,}. Cells drawn (seed {SEED}): {len(sample):,}.",
         f"Stored first grading of the drawn cells: {sum(r[3] == 'True' for r in g_rows):,} passes and {sum(r[3] == 'False' for r in g_rows):,} failures.",
         f"Cells whose grading again differs from the stored first grading: {len(g_bad):,}.", ""]
    if g_bad:
        L += ["| Run | Task | Stored | Again |", "|---|---|---|---|"] + [f"| {r[0]} | {r[1]} | {r[3]} | {r[4]} |" for r in g_bad] + [""]
    L += ["## Tools", "",
          f"Runs drawn (seed {SEED}): {len(tool_runs)} of 260. Programs measured again with Flake8, Bandit and Radon: {n_prog:,}.",
          f"Values compared with `reports/r3_fb5/quality_corrected.csv` ({len(cols)} columns per program): {n_val:,}. Values differing: {n_diff:,}.",
          "Semgrep was not run again.", ""]
    if per_col:
        L += ["| Column | Values differing |", "|---|---|"] + [f"| {c} | {v:,} |" for c, v in sorted(per_col.items())] + [""]
    L += ["Runs drawn: " + ", ".join(r[0] for r in tool_runs) + ".", ""]
    (OUT / "SAMPLE_RERUN.md").write_text("\n".join(L), encoding="utf-8")
    print(f"grading: {len(sample)} cells, differing {len(g_bad)}; tools: {n_val} values, differing {n_diff}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
