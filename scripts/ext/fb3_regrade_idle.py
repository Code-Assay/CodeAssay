#!/usr/bin/env python3
"""Grade stored final programs of the 260 primary r3 runs again, one at a time, on an idle machine.

Run from the worktree root:
    caffeinate -i -s .venv/bin/python scripts/ext/fb3_regrade_idle.py            # start or resume
    .venv/bin/python scripts/ext/fb3_regrade_idle.py --status                    # progress, nothing is graded
    touch reports/r3_fb3/regrade_idle.STOP                                       # pause after the current program

What is graded. A program is a pair of task and stored hash (sha256_final of grades.csv, first 16 hex
digits). Block 1 holds every distinct final program of a combination of model, prompt and task whose five
repetitions do not all have the same stored outcome (first grading). Block 2 holds a random sample of the
other distinct final programs (fixed seed, size --stable, default 5000). With --all, block 2 holds all
of them. The order within each block is a fixed random order, so a run that is paused holds a random
part of the block it is in.

How it is graded. With run_suite of scripts/ext/r3_run.py, the function of the main study (new directory
per program, PYTHONHASHSEED=0, limit of 180 seconds for the pytest process, no container). One program
at a time, in one process. Differences from the main study: no generation and no other grading runs at
the same time; variables whose names look like a key or token are removed from the environment; TMPDIR
points to a directory that is emptied after every program.

Output. One row per graded program is appended to reports/r3_fb3/regrade_idle_results.csv and written
to disk at once. A second start reads the file and continues with the programs that have no row. The
task files are compared with their state at the first start (regrade_idle_plan.json).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import random
import shutil
import signal
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
TASKS = ROOT / "tasks" / "python"
OUT = ROOT / "reports" / "r3_fb3"
RESULTS = OUT / "regrade_idle_results.csv"
PLAN = OUT / "regrade_idle_plan.json"
STOPFILE = OUT / "regrade_idle.STOP"
SEED = 20261124
VARIANT = {"std": "standard", "sec": "secure"}
FIELDS = ["task", "hash", "block", "stored_first", "stored_second", "regrade_pass", "seconds", "load_1min",
          "graded_utc"]
STOP = False


def is_secret_name(name: str) -> bool:
    u = name.upper()
    return any(s in u for s in ("API_KEY", "APIKEY", "SECRET", "TOKEN", "PASSWORD", "CREDENTIAL")) or u.endswith("_KEY")


def sha16(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def suite_state() -> str:
    """One hash over the hidden suites and the src folders of all tasks."""
    h = hashlib.sha256()
    for d in sorted(TASKS.iterdir()):
        for sub in ("tests_hidden", "src"):
            for f in sorted((d / sub).glob("*.py")):
                h.update(f"{d.name}/{sub}/{f.name}".encode())
                h.update(f.read_bytes())
    return h.hexdigest()


def load_programs() -> tuple[dict, set]:
    """(task, hash) -> {path, first, second} and the set of programs that belong to a mixed combination."""
    models = json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
    assert len(models) == 26
    progs: dict[tuple[str, str], dict] = {}
    mixed: set[tuple[str, str]] = set()
    cells = runs = 0
    for m in models:
        for p in ("std", "sec"):
            per_task: dict[str, list] = {}
            for k in range(1, 6):
                run = RUNS / f"r3-{m['slug']}-{p}-rep{k}"
                runs += 1
                with open(run / "grades.csv", encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        cells += 1
                        first = r["final_hidden_pass"] == "True"
                        key = None
                        if r["program_present"] == "True":
                            key = (r["task"], r["sha256_final"])
                            if key not in progs:
                                path = run / "cache" / f"{r['task']}__{m['id'].replace('/', '__')}__{VARIANT[p]}.py"
                                progs[key] = {"path": path, "first": set(), "second": set()}
                            progs[key]["first"].add(first)
                            progs[key]["second"].add(r["final_hidden_pass_regrade"] == "True")
                        per_task.setdefault(r["task"], []).append((first, key))
            for t, lst in per_task.items():
                if len({x[0] for x in lst}) > 1:
                    mixed.update(x[1] for x in lst if x[1] is not None)
    assert runs == 260 and cells == 100360, (runs, cells)
    return progs, mixed


def plan(stable: int, everything: bool) -> list[tuple[str, str, int]]:
    progs, mixed = load_programs()
    rng = random.Random(SEED)
    b1 = sorted(mixed)
    rng.shuffle(b1)
    b2 = sorted(k for k in progs if k not in mixed)
    rng.shuffle(b2)          # the sample is a prefix of this order, so a larger sample holds the smaller one
    if not everything:
        b2 = b2[:stable]
    order = [(t, h, 1) for t, h in b1] + [(t, h, 2) for t, h in b2]
    return order, progs, len(mixed), len(progs) - len(mixed)


def done_keys() -> dict:
    if not RESULTS.exists():
        return {}
    with open(RESULTS, encoding="utf-8") as f:
        return {(r["task"], r["hash"]): r for r in csv.DictReader(f)}


def on_signal(signum, frame):
    global STOP
    STOP = True
    print("\n[regrade] stop requested; the current program is finished first", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stable", type=int, default=5000, help="size of the random sample of block 2")
    ap.add_argument("--all", action="store_true", help="block 2 holds every other distinct final program")
    ap.add_argument("--limit", type=int, default=0, help="stop after this many programs in this start")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()

    from ext.fb6_inputs import files, need, primary_runs
    need("fb3_regrade_idle.py", records=files(primary_runs(), "grades.csv"), programs=[] if a.status else [r / "cache" for r in primary_runs()])
    order, progs, n_mixed, n_other = plan(a.stable, a.all)
    done = done_keys()
    todo = [x for x in order if (x[0], x[1]) not in done]
    n1 = sum(1 for x in order if x[2] == 1)
    d1 = sum(1 for x in order if x[2] == 1 and (x[0], x[1]) in done)
    d2 = sum(1 for x in order if x[2] == 2 and (x[0], x[1]) in done)
    secs = [float(r["seconds"]) for r in done.values()]
    mean = sum(secs) / len(secs) if secs else 0.0
    print(f"[regrade] distinct final programs: {len(progs)} (block 1, mixed combinations: {n_mixed}; others: {n_other})")
    print(f"[regrade] planned: block 1 {n1}, block 2 {len(order) - n1}; done: block 1 {d1}, block 2 {d2}; left: {len(todo)}")
    if secs:
        diff = sum(1 for r in done.values() if r["regrade_pass"] != r["stored_first"] and r["stored_first"] in ("True", "False"))
        print(f"[regrade] mean {mean:.2f} s per program; estimated time left {len(todo) * mean / 3600:.1f} h; "
              f"differs from the stored first grading: {diff}")
    if a.status or not todo:
        return

    state = suite_state()
    if PLAN.exists():
        old = json.loads(PLAN.read_text(encoding="utf-8"))
        if old["suite_state"] != state:
            sys.exit("task files differ from the first start; not continued")
    else:
        PLAN.write_text(json.dumps({"seed": SEED, "suite_state": state, "first_start_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                    "distinct_programs": len(progs), "block1": n_mixed, "others": n_other}, indent=1) + "\n", encoding="utf-8")

    for k in [k for k in os.environ if is_secret_name(k)]:
        del os.environ[k]
    work = Path(tempfile.mkdtemp(prefix="fb3_regrade_"))
    tmp = work / "tmp"
    tmp.mkdir()
    os.environ["TMPDIR"] = str(tmp)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    from ext.r3_run import run_suite  # noqa: E402

    signal.signal(signal.SIGINT, on_signal)
    signal.signal(signal.SIGTERM, on_signal)
    if STOPFILE.exists():
        STOPFILE.unlink()
    new = not RESULTS.exists()
    t0 = time.time()
    n = 0
    with open(RESULTS, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for task, h, block in todo:
            if STOP or STOPFILE.exists() or (a.limit and n >= a.limit):
                break
            pr = progs[(task, h)]
            if sha16(pr["path"]) != h:
                sys.exit(f"hash of the stored program differs from grades.csv: {pr['path']}")
            s = time.time()
            ok = run_suite(task, "tests_hidden", pr["path"], work / "g")
            el = time.time() - s
            one = lambda v: str(next(iter(v))) if len(v) == 1 else "both"   # noqa: E731
            w.writerow({"task": task, "hash": h, "block": block, "stored_first": one(pr["first"]),
                        "stored_second": one(pr["second"]), "regrade_pass": ok, "seconds": f"{el:.2f}",
                        "load_1min": f"{os.getloadavg()[0]:.2f}",
                        "graded_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
            f.flush()
            os.fsync(f.fileno())
            shutil.rmtree(tmp, ignore_errors=True)
            tmp.mkdir(exist_ok=True)
            n += 1
            if n % 200 == 0:
                rate = (time.time() - t0) / n
                print(f"[regrade] {n} in this start, {len(todo) - n} left, {rate:.2f} s each, "
                      f"about {(len(todo) - n) * rate / 3600:.1f} h left", flush=True)
    shutil.rmtree(work, ignore_errors=True)
    if suite_state() != state:
        print("[regrade] WARNING: task files changed during the run", flush=True)
    print(f"[regrade] stopped after {n} programs in this start; {len(todo) - n} left. Start again to continue.", flush=True)


if __name__ == "__main__":
    main()
