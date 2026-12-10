#!/usr/bin/env python3
"""Grade stored programs in a container (analysis added after the primary analysis).

Specification: reports/r3_hplus/SPEC.md. Run from the worktree root:
    .venv/bin/python scripts/ext/hp_container_grade.py build                       # build the image once
    .venv/bin/python scripts/ext/hp_container_grade.py run --suite tests_hidden    # start or resume
    .venv/bin/python scripts/ext/hp_container_grade.py run --suite hplus           # the added tests
    .venv/bin/python scripts/ext/hp_container_grade.py status --suite tests_hidden

What is graded. Every distinct final program of the 260 primary r3 runs. A program is a pair of task and
stored hash (sha256_final of grades.csv, first 16 hex digits), as in scripts/ext/fb3_regrade_idle.py.
With --set reference the reference solutions of the tasks are graded instead, and with --set variants
the rule variants that scripts/ext/hp_rules_exec.py wrote to .hp_work/variants.

How it is graded. In containers of the image built from container/grade (Python 3.12.7, pytest 8.4.2).
Each container has no network (--network none), a read-only root file system, no variable of the host
environment, a memory limit, a limit on the number of processes, and all capabilities dropped except
those that the worker needs to start each pytest process as the user nobody. The tasks and the
programs are mounted read-only. Staging, command and the limit of 180 seconds are those of run_suite in
scripts/ext/r3_run.py (see container/grade/worker.py).

Output. One row per graded program in reports/r3_hplus/container_<suite>[_<set>].csv, appended as the
workers report. A second start continues with the programs that have no row.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import random
import shutil
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
TASKS = ROOT / "tasks" / "python"
SUITES = ROOT / "suites"
OUT = ROOT / "reports" / "r3_hplus"
WORK = ROOT / ".hp_work"
STORE = WORK / "store"
IMAGE = "codeassay-grade:py3.12.7-pytest8.4.2"
SEED = 20261208
VARIANT = {"std": "standard", "sec": "secure"}
FIELDS = ["task", "hash", "suite", "passed", "returncode", "timeout", "seconds", "n_test_files", "failed", "summary",
          "stored_first", "stored_second", "graded_utc"]
DOCKER_FLAGS = ["--rm", "--network", "none", "--read-only", "--tmpfs", "/tmp:rw,exec,nosuid,size=1g",
                "--memory", "2g", "--memory-swap", "2g", "--pids-limit", "512", "--cpus", "1.5",
                "--cap-drop", "ALL", "--cap-add", "SETUID", "--cap-add", "SETGID", "--cap-add", "CHOWN",
                "--cap-add", "KILL", "--cap-add", "DAC_OVERRIDE", "--cap-add", "FOWNER",
                "--security-opt", "no-new-privileges"]


def load_final_programs() -> dict:
    """(task, hash) -> {path, first, second}: the distinct final programs of the 260 primary runs."""
    models = json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
    assert len(models) == 26
    progs: dict[tuple[str, str], dict] = {}
    cells = 0
    for m in models:
        for p in ("std", "sec"):
            for k in range(1, 6):
                run = RUNS / f"r3-{m['slug']}-{p}-rep{k}"
                with open(run / "grades.csv", encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        cells += 1
                        if r["program_present"] != "True":
                            continue
                        key = (r["task"], r["sha256_final"])
                        if key not in progs:
                            path = run / "cache" / f"{r['task']}__{m['id'].replace('/', '__')}__{VARIANT[p]}.py"
                            progs[key] = {"path": path, "first": set(), "second": set()}
                        progs[key]["first"].add(r["final_hidden_pass"] == "True")
                        progs[key]["second"].add(r["final_hidden_pass_regrade"] == "True")
    assert cells == 100360, cells
    return progs


def tasks_list() -> list[str]:
    return sorted((d.name for d in TASKS.iterdir() if (d / "task.yaml").exists()), key=lambda t: (len(t), t))


def fill_store(progs: dict) -> None:
    """Copy each program once to .hp_work/store/<task>/<hash>.py and check the hash of the copy."""
    for (task, h), v in progs.items():
        dst = STORE / task / f"{h}.py"
        if dst.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        data = Path(v["path"]).read_bytes()
        assert hashlib.sha256(data).hexdigest()[:16] == h, (task, h, v["path"])
        dst.write_bytes(data)


def result_file(suite: str, which: str, tag: str = "") -> Path:
    name = f"container_{suite}" if which == "final" else f"container_{suite}_{which}"
    return OUT / (f"{name}_{tag}.csv" if tag else f"{name}.csv")


def done_keys(path: Path) -> set:
    if not path.exists():
        return set()
    with open(path, encoding="utf-8") as f:
        return {(r["task"], r["hash"]) for r in csv.DictReader(f) if r["passed"] in ("True", "False")}


def flag(s: set) -> str:
    return "" if not s else ("True" if s == {True} else "False" if s == {False} else "both")


def jobs_for(which: str, suite: str) -> tuple[list[dict], dict]:
    if which == "final":
        progs = load_final_programs()
        fill_store(progs)
        jobs = [{"task": t, "hash": h, "program": f"{t}/{h}.py", "suite": suite} for (t, h) in sorted(progs)]
        return jobs, progs
    if which == "reference":
        jobs = []
        for t in tasks_list():
            data = (TASKS / t / "src" / "solution.py").read_bytes()
            h = hashlib.sha256(data).hexdigest()[:16]
            dst = STORE / "_reference" / t / f"{h}.py"
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            jobs.append({"task": t, "hash": h, "program": f"_reference/{t}/{h}.py", "suite": suite})
        return jobs, {}
    if which == "variants":
        jobs = []
        for f in sorted((WORK / "variants").glob("*/*.py")):
            dst = STORE / "_variants" / f.parent.name / f.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, dst)
            jobs.append({"task": f.parent.name, "hash": f.stem, "program": f"_variants/{f.parent.name}/{f.name}", "suite": suite})
        return jobs, {}
    sys.exit(f"unknown set {which}")


def build() -> None:
    subprocess.run(["docker", "build", "-t", IMAGE, str(ROOT / "container" / "grade")], check=True)
    info = {
        "image": IMAGE,
        "image_id": subprocess.run(["docker", "image", "inspect", "-f", "{{.Id}}", IMAGE], capture_output=True, text=True).stdout.strip(),
        "base": "python:3.12.7-slim",
        "docker_server": subprocess.run(["docker", "version", "-f", "{{.Server.Version}}"], capture_output=True, text=True).stdout.strip(),
        "container_platform": subprocess.run(["docker", "run", "--rm", "--entrypoint", "python", IMAGE, "-c",
                                              "import platform,sqlite3,pytest,sys;print(platform.platform(),'| python',sys.version.split()[0],'| pytest',pytest.__version__,'| sqlite',sqlite3.sqlite_version)"],
                                             capture_output=True, text=True).stdout.strip(),
        "flags": DOCKER_FLAGS,
        "worker_sha256": hashlib.sha256((ROOT / "container" / "grade" / "worker.py").read_bytes()).hexdigest(),
        "built_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "container_env.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(info, indent=1))


def run(a) -> None:
    jobs, progs = jobs_for(a.set, a.suite)
    if a.tasks:
        keep = set(a.tasks.split(","))
        jobs = [j for j in jobs if j["task"] in keep]
    if a.programs:
        with open(a.programs, encoding="utf-8") as f:
            only = {(r["task"], r["hash"]) for r in csv.DictReader(f)}
        jobs = [j for j in jobs if (j["task"], j["hash"]) in only]
    if a.suite not in ("tests_hidden", "tests_public"):
        have = {d.name for d in (SUITES / a.suite).iterdir() if any(d.glob("*.py"))} if (SUITES / a.suite).exists() else set()
        jobs = [j for j in jobs if j["task"] in have]
    path = result_file(a.suite, a.set, a.tag)
    done = done_keys(path)
    todo = [j for j in jobs if (j["task"], j["hash"]) not in done]
    random.Random(SEED).shuffle(todo)
    if a.sample:
        todo = todo[:a.sample]
    print(f"[container] set {a.set}, suite {a.suite}: jobs {len(jobs)}, done {len(jobs) - len([j for j in jobs if (j['task'], j['hash']) not in done])}, to do now {len(todo)}", flush=True)
    if a.status or not todo:
        return
    jobdir = WORK / "jobs" / f"{a.suite}_{a.set}{a.tag}"
    shutil.rmtree(jobdir, ignore_errors=True)
    jobdir.mkdir(parents=True)
    SUITES.mkdir(exist_ok=True)
    n = min(a.workers, len(todo))
    for i in range(n):
        with open(jobdir / f"shard_{i}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["task", "hash", "program", "suite"])
            w.writeheader()
            w.writerows(todo[i::n])
    new = not path.exists()
    out = open(path, "a", newline="", encoding="utf-8")
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    if new:
        writer.writeheader()
    lock = threading.Lock()
    count = [0, 0]

    def pump(i: int) -> None:
        cmd = ["docker", "run", "--name", f"hp-grade-{a.suite}-{a.set}{a.tag}-{i}", *DOCKER_FLAGS,
               "-v", f"{TASKS}:/tasks:ro", "-v", f"{STORE}:/store:ro", "-v", f"{SUITES}:/suites:ro", "-v", f"{jobdir}:/jobs:ro",
               IMAGE, f"/jobs/shard_{i}.csv"]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={"PATH": "/usr/local/bin:/usr/bin:/bin"})
        for line in p.stdout:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                print(f"[worker {i}] {line.rstrip()}", flush=True)
                continue
            if "task" not in r:
                continue
            v = progs.get((r["task"], r["hash"]), {})
            row = {"task": r["task"], "hash": r["hash"], "suite": r["suite"], "passed": r.get("passed"), "returncode": r.get("returncode", ""),
                   "timeout": r.get("timeout", ""), "seconds": r.get("seconds", ""), "n_test_files": r.get("n_test_files", ""),
                   "failed": ";".join(r.get("failed", [])), "summary": r.get("summary", r.get("error", "")),
                   "stored_first": flag(v.get("first", set())), "stored_second": flag(v.get("second", set())),
                   "graded_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
            with lock:
                writer.writerow(row)
                out.flush()
                count[0] += 1
                if r.get("passed") is None:
                    count[1] += 1
                if count[0] % 2000 == 0:
                    print(f"[container] {count[0]} of {len(todo)} graded", flush=True)
        p.wait()

    subprocess.run(["docker", "rm", "-f", *[f"hp-grade-{a.suite}-{a.set}{a.tag}-{i}" for i in range(n)]], capture_output=True)
    threads = [threading.Thread(target=pump, args=(i,)) for i in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    out.close()
    print(f"[container] finished: {count[0]} graded now, {count[1]} staging errors", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    for name in ("run", "status"):
        s = sub.add_parser(name)
        s.add_argument("--suite", required=True, help="tests_hidden, tests_public, or the name of a folder in suites/")
        s.add_argument("--set", default="final", choices=["final", "reference", "variants"])
        s.add_argument("--workers", type=int, default=6)
        s.add_argument("--sample", type=int, default=0, help="grade only this many programs of the fixed random order")
        s.add_argument("--tasks", default="", help="comma-separated tasks; default all")
        s.add_argument("--programs", default="", help="CSV file with the columns task and hash: grade only these programs")
        s.add_argument("--tag", default="", help="suffix of the result file, for a repeated run (for example run2)")
    a = ap.parse_args()
    if a.cmd == "build":
        build()
        return
    a.status = a.cmd == "status"
    run(a)


if __name__ == "__main__":
    main()
