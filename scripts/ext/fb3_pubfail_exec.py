#!/usr/bin/env python3
"""Rerun of the public suites for scripts/ext/fb3_pubfail.py (step 1).

For each distinct final program (task and content hash) behind the cells that pass the hidden
suite and fail the public suite, the complete public suite of the task is run three times.

Staging is the staging of run_suite in scripts/ext/r3_run.py: the task's src/*.py, the stored
program as src/solution.py, the suite as tests/, and a conftest.py that puts the directory on
the import path. Differences to the grading, all intended:
  * a fresh directory per run outside the repository, deleted after the run. The work directory is
    the value of the environment variable FB3_PUBFAIL_WORK, or fb3_pubfail under the system
    temporary directory;
  * no stop at the first failure is needed (the grading did not stop either), and every test
    outcome is recorded with --junitxml; the conftest.py also appends each outcome to a log
    file, which is used when the time limit is hit and no XML file exists;
  * --basetemp inside the run directory;
  * a cleaned environment: only PATH, HOME (the run directory), LANG, PYTHONHASHSEED=0 and
    TMPDIR (inside the run directory) are passed. The grading passed the whole environment.
  * the process group is killed at the 180 second limit.
The stored programs are never imported into this process. They only run in the child process.

Usage
    fb3_pubfail_exec.py [--runs 3] [--workers 6] [--limit N]

Writes reports/r3_fb3/pubfail_runs.csv and, for the reading in step 2, the first line of each
failure message to reports/r3_fb3/fb3_pubfail_messages.csv. A raw log of finished runs is kept
in WORK/results.jsonl so that an interrupted rerun can continue.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.fb3_pubfail_common import OUT, ROOT, RUNS_CSV, TASKS, distinct_programs, load_cells, task_key  # noqa: E402

WORK = Path(os.environ.get("FB3_PUBFAIL_WORK") or Path(tempfile.gettempdir()) / "fb3_pubfail").resolve()
PY = ROOT / ".venv" / "bin" / "python"
TIMEOUT = 180
MESSAGES_CSV = OUT / "fb3_pubfail_messages.csv"
RUN_DIR = re.compile(r"/\S*?/w/s\d+")     # path of a run directory in a message
REST = re.compile(re.escape(str(WORK)[:12]) + r"\S*")   # a run path that the 300 character cut left incomplete
COLLECT = "<collection>"
NO_RESULT = "<no result recorded>"

CONFTEST = '''import json, os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
_LOG = os.path.join(_HERE, "outcomes.jsonl")


def _put(rec):
    with open(_LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\\n")


def pytest_runtest_logstart(nodeid, location):
    _put({"nodeid": nodeid, "when": "start", "outcome": ""})


def pytest_runtest_logreport(report):
    _put({"nodeid": report.nodeid, "when": report.when, "outcome": report.outcome})


def pytest_collectreport(report):
    if report.failed:
        _put({"nodeid": report.nodeid, "when": "collect", "outcome": "failed"})
'''


def func_of_nodeid(nodeid: str) -> str:
    """tests/test_solution.py::TestA::test_x[1] -> TestA::test_x"""
    parts = nodeid.split("::")[1:]
    if not parts:
        return COLLECT
    return "::".join(parts).split("[")[0]


def func_of_junit(classname: str, name: str) -> str:
    """classname tests.test_solution.TestA, name test_x[1] -> TestA::test_x"""
    cls = classname.split(".")
    cls = cls[2:] if cls[:2] == ["tests", "test_solution"] else []
    if not classname or (not cls and classname != "tests.test_solution"):
        return COLLECT
    return "::".join(cls + [name.split("[")[0]])


def parse_junit(path: Path) -> tuple[dict[str, str], dict[str, str]]:
    """Returns (function -> worst outcome, function -> first line of the first failure message)."""
    rank = {"passed": 0, "skipped": 1, "failed": 2}
    out: dict[str, str] = {}
    msg: dict[str, str] = {}
    for tc in ET.parse(path).getroot().iter("testcase"):
        fn = func_of_junit(tc.get("classname") or "", tc.get("name") or "")
        bad = [c for c in tc if c.tag in ("failure", "error")]
        res = "failed" if bad else ("skipped" if any(c.tag == "skipped" for c in tc) else "passed")
        if rank[res] >= rank.get(out.get(fn, "passed"), 0):
            out[fn] = res if fn not in out or rank[res] > rank[out[fn]] else out[fn]
        if bad and fn not in msg:
            msg[fn] = " ".join((bad[0].get("message") or "").split())[:300]
    return out, msg


def parse_log(path: Path) -> dict[str, str]:
    """Outcome per function from the conftest log. A test that started and has no call or setup
    report is 'unfinished' (running when the limit was hit)."""
    started: dict[str, bool] = {}
    res: dict[str, str] = {}
    if not path.exists():
        return {}
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        nid = e["nodeid"]
        if e["when"] == "start":
            started[nid] = False
        elif e["when"] == "collect":
            res[nid] = "failed"
        else:
            if e["when"] == "teardown":
                started[nid] = True
            if e["outcome"] == "failed":
                res[nid] = "failed"
            elif e["outcome"] == "skipped" and res.get(nid) != "failed":
                res[nid] = "skipped"
            else:
                res.setdefault(nid, "passed")
    for nid, done in started.items():
        if not done and res.get(nid) != "failed":
            res[nid] = "unfinished"
    rank = {"passed": 0, "skipped": 1, "unfinished": 2, "failed": 3}
    out: dict[str, str] = {}
    for nid, r in res.items():
        fn = func_of_nodeid(nid)
        if fn not in out or rank[r] > rank[out[fn]]:
            out[fn] = r
    return out


def one_run(task: str, h: str, src: Path, run: int, slot: str) -> dict:
    dest = WORK / "w" / slot
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "src").mkdir(parents=True)
    for f in (TASKS / task / "src").glob("*.py"):
        shutil.copy(f, dest / "src" / f.name)
    shutil.copy(src, dest / "src" / "solution.py")
    (dest / "tests").mkdir()
    for f in (TASKS / task / "tests_public").glob("*.py"):
        shutil.copy(f, dest / "tests" / f.name)
    (dest / "conftest.py").write_text(CONFTEST, encoding="utf-8")
    (dest / "tmp").mkdir()
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(dest),
           "LANG": os.environ.get("LANG", "en_US.UTF-8"), "PYTHONHASHSEED": "0", "TMPDIR": str(dest / "tmp")}
    cmd = [str(PY), "-m", "pytest", "-q", "--disable-warnings", "-p", "no:cacheprovider",
           "--basetemp", str(dest / "bt"), "--junitxml", str(dest / "junit.xml"), "tests"]
    t0 = time.time()
    timed_out = False
    with open(dest / "stdout.txt", "wb") as so:
        proc = subprocess.Popen(cmd, cwd=dest, env=env, stdout=so, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, start_new_session=True)
        try:
            code = proc.wait(timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            timed_out = True
            code = ""
        try:
            os.killpg(proc.pid, signal.SIGKILL)   # also ends processes that the program left behind
        except (ProcessLookupError, PermissionError):
            pass
        if timed_out:
            proc.wait()
    wall = time.time() - t0
    log = parse_log(dest / "outcomes.jsonl")
    junit, msgs = {}, {}
    source = "log"
    if not timed_out and (dest / "junit.xml").exists():
        try:
            junit, msgs = parse_junit(dest / "junit.xml")
            source = "junitxml"
        except ET.ParseError:
            pass
    res = junit if source == "junitxml" else log
    failing = sorted(f for f, r in res.items() if r in ("failed", "unfinished"))
    unfinished = sorted(f for f, r in res.items() if r == "unfinished")
    if not failing and (timed_out or code != 0):
        failing = [NO_RESULT]
    agree = ""
    if source == "junitxml":
        agree = int(sorted(f for f, r in log.items() if r == "failed") == sorted(f for f, r in junit.items() if r == "failed"))
    tail = ""
    if failing == [NO_RESULT] or COLLECT in failing:
        tail = " ".join((dest / "stdout.txt").read_text(encoding="utf-8", errors="replace").split())[-300:]
    shutil.rmtree(dest, ignore_errors=True)
    return {"task": task, "hash": h, "run": run, "exit_code": code, "time_limit": int(timed_out),
            "n_tests": len(res), "failing": failing, "unfinished": unfinished, "source": source,
            "log_agrees": agree, "wall_s": round(wall, 2), "messages": msgs, "tail": tail}


def stage(dest: Path, task: str, src: Path, suite: str) -> dict:
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "src").mkdir(parents=True)
    for f in (TASKS / task / "src").glob("*.py"):
        shutil.copy(f, dest / "src" / f.name)
    shutil.copy(src, dest / "src" / "solution.py")
    (dest / "tests").mkdir()
    for f in (TASKS / task / suite).glob("*.py"):
        shutil.copy(f, dest / "tests" / f.name)
    (dest / "conftest.py").write_text(CONFTEST, encoding="utf-8")
    (dest / "tmp").mkdir()
    return {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(dest),
            "LANG": os.environ.get("LANG", "en_US.UTF-8"), "PYTHONHASHSEED": "0", "TMPDIR": str(dest / "tmp")}


def call(dest: Path, env: dict, args: list[str]) -> tuple[object, bool, str]:
    cmd = [str(PY), "-m", "pytest", "-q", "--disable-warnings", "-p", "no:cacheprovider",
           "--basetemp", str(dest / "bt")] + args
    timed_out = False
    with open(dest / "stdout.txt", "wb") as so:
        proc = subprocess.Popen(cmd, cwd=dest, env=env, stdout=so, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, start_new_session=True)
        try:
            code = proc.wait(timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            timed_out, code = True, ""
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        if timed_out:
            proc.wait()
    return code, timed_out, (dest / "stdout.txt").read_text(encoding="utf-8", errors="replace")


def evidence() -> None:
    """For each test of fb3_pubfail_sample.csv: take its example program, run the hidden suite (it must
    pass, by construction) and the one public test with a short traceback. Writes
    fb3_pubfail_evidence.csv with the exit codes and the traceback text of the public test."""
    cells = load_cells()
    progs = distinct_programs(cells)
    with open(OUT / "fb3_pubfail_sample.csv", encoding="utf-8") as f:
        sample = list(csv.DictReader(f))
    lock = threading.Lock()
    local = threading.local()
    counter = [0]

    def work(r):
        if not hasattr(local, "slot"):
            with lock:
                counter[0] += 1
                local.slot = f"e{counter[0]}"
        dest = WORK / "w" / local.slot
        src = progs[(r["task"], r["example_program"])][0]["path"]
        env = stage(dest, r["task"], src, "tests_hidden")
        hcode, hto, _ = call(dest, env, ["tests"])
        env = stage(dest, r["task"], src, "tests_public")
        if r["test"].startswith("<"):
            pcode, pto, text = call(dest, env, ["--tb=short", "tests"])
        else:
            pcode, pto, text = call(dest, env, ["--tb=short", "tests/test_solution.py::" + r["test"]])
        shutil.rmtree(dest, ignore_errors=True)
        text = REST.sub("<dir>", text.replace(str(dest), "<dir>"))
        return [r["task"], r["test"], r["example_program"], hcode, int(hto), pcode, int(pto), text[-3000:]]

    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        rows = list(ex.map(work, sample))
    shutil.rmtree(WORK / "w", ignore_errors=True)
    with open(OUT / "fb3_pubfail_evidence.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "test", "program", "hidden_exit_code", "hidden_time_limit", "public_test_exit_code",
                    "public_test_time_limit", "public_test_output"])
        w.writerows(rows)
    print(f"wrote fb3_pubfail_evidence.csv: {len(rows)} tests, hidden suite passes in "
          f"{sum(1 for r in rows if r[3] == 0)}, public test fails in {sum(1 for r in rows if r[5] != 0)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=None, help="only the first N programs (trial)")
    ap.add_argument("--evidence", action="store_true", help="run the example programs of the sample (step 2)")
    a = ap.parse_args()
    if a.evidence:
        evidence()
        return
    if WORK == ROOT or ROOT in WORK.parents:
        raise SystemExit("work directory must lie outside the repository")
    WORK.mkdir(parents=True, exist_ok=True)
    progs = distinct_programs(load_cells())
    keys = list(progs)[: a.limit] if a.limit else list(progs)
    raw = WORK / "results.jsonl"
    done: dict[tuple[str, str, int], dict] = {}
    if raw.exists():
        for line in raw.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            done[(r["task"], r["hash"], r["run"])] = r
    jobs = [(t, h, k) for (t, h) in keys for k in range(1, a.runs + 1) if (t, h, k) not in done]
    print(f"{len(keys)} distinct programs, {a.runs} runs each, {len(jobs)} runs to do", flush=True)
    lock = threading.Lock()
    local = threading.local()
    counter = [0]
    t0 = time.time()

    def work(job):
        t, h, k = job
        if not hasattr(local, "slot"):
            with lock:
                counter[0] += 1
                local.slot = f"s{counter[0]}"
        slot = local.slot
        r = one_run(t, h, progs[(t, h)][0]["path"], k, slot)
        with lock:
            done[(t, h, k)] = r
            with open(raw, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(r) + "\n")
            if len(done) % 200 == 0:
                print(f"  {len(done)} runs stored, {time.time() - t0:.0f} s", flush=True)

    with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
        list(ex.map(work, jobs))
    shutil.rmtree(WORK / "w", ignore_errors=True)
    if a.limit:
        print("trial run, CSV files not written")
        return
    rows = sorted((r for r in done.values() if (r["task"], r["hash"]) in progs and r["run"] <= a.runs),
                  key=lambda r: (task_key(r["task"]), r["hash"], r["run"]))
    with open(RUNS_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "hash", "run", "exit_code", "time_limit", "n_test_functions", "n_failing",
                    "failing_test_functions", "unfinished_at_limit", "outcome_source"])
        for r in rows:
            w.writerow([r["task"], r["hash"], r["run"], r["exit_code"], r["time_limit"], r["n_tests"],
                        len(r["failing"]), ";".join(r["failing"]), ";".join(r["unfinished"]), r["source"]])
    with open(MESSAGES_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "hash", "run", "test", "first_line_of_message"])
        for r in rows:
            for fn in r["failing"]:
                text = r["messages"].get(fn, "") or r["tail"]
                w.writerow([r["task"], r["hash"], r["run"], fn, REST.sub("<dir>", RUN_DIR.sub("<dir>", text))])
    print(f"wrote {RUNS_CSV.name} ({len(rows)} rows) and {MESSAGES_CSV.name}; {time.time() - t0:.0f} s")
    dis = sum(1 for r in rows if r["log_agrees"] == 0)
    print(f"runs in which the conftest log and the XML file name different failing functions: {dis}")


if __name__ == "__main__":
    main()
