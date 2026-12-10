#!/usr/bin/env python3
"""Worker that grades programs inside the container. Started by scripts/ext/hp_container_grade.py.

It reads a job file (CSV with the columns task, hash, program, suite) and prints one JSON line per job.
The worker runs as root inside the container. Each pytest process runs as the user nobody, in a new
directory under /tmp, with an environment that holds only PATH, HOME, TMPDIR and PYTHONHASHSEED=0.
After every job all processes of nobody are stopped and the directory is removed.

Staging and command are those of run_suite in scripts/ext/r3_run.py: the src files of the task, the
program as src/solution.py, the test files of the suite in tests/, a conftest.py that puts the
directory on sys.path, and "python -m pytest -q --disable-warnings -p no:cacheprovider tests" with a
limit of 180 seconds for the process.
"""
import csv
import json
import os
import pwd
import re
import shutil
import signal
import subprocess
import sys
import time

TASKS = "/tasks"          # tasks/python of the repository, read-only
STORE = "/store"          # programs, <task>/<hash>.py, read-only
SUITES = "/suites"        # added suites, <name>/<task>/*.py, read-only (may be empty)
WORK = "/tmp/grade"
LIMIT = 180
NOBODY = pwd.getpwnam("nobody")
FAILED = re.compile(r"^(?:FAILED|ERROR) (\S+?)(?: - .*)?$", re.M)


def suite_dir(task: str, suite: str) -> str:
    if suite in ("tests_hidden", "tests_public"):
        return os.path.join(TASKS, task, suite)
    return os.path.join(SUITES, suite, task)


def kill_leftovers() -> None:
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            if os.stat(f"/proc/{pid}").st_uid == NOBODY.pw_uid:
                os.kill(int(pid), signal.SIGKILL)
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            pass


def chown_tree(root: str) -> None:
    for d, dirs, files in os.walk(root):
        os.chown(d, NOBODY.pw_uid, NOBODY.pw_gid)
        for f in files:
            os.chown(os.path.join(d, f), NOBODY.pw_uid, NOBODY.pw_gid)


def grade(n: int, task: str, program: str, suite: str) -> dict:
    dest = os.path.join(WORK, f"j{n}")
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(os.path.join(dest, "src"))
    os.makedirs(os.path.join(dest, "tests"))
    os.makedirs(os.path.join(dest, "home"))
    os.makedirs(os.path.join(dest, "tmp"))
    for f in sorted(os.listdir(os.path.join(TASKS, task, "src"))):
        if f.endswith(".py"):
            shutil.copy(os.path.join(TASKS, task, "src", f), os.path.join(dest, "src", f))
    shutil.copy(program, os.path.join(dest, "src", "solution.py"))
    sd = suite_dir(task, suite)
    tests = [f for f in sorted(os.listdir(sd)) if f.endswith(".py")]
    for f in tests:
        shutil.copy(os.path.join(sd, f), os.path.join(dest, "tests", f))
    with open(os.path.join(dest, "conftest.py"), "w", encoding="utf-8") as fh:
        fh.write("import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n")
    chown_tree(dest)
    env = {"PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"), "PYTHONHASHSEED": "0",
           "HOME": os.path.join(dest, "home"), "TMPDIR": os.path.join(dest, "tmp"), "PYTHONDONTWRITEBYTECODE": "1"}
    t0 = time.monotonic()
    out = ""
    try:
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--disable-warnings", "-p", "no:cacheprovider", "tests"],
                           cwd=dest, capture_output=True, text=True, errors="replace", timeout=LIMIT, env=env,
                           user=NOBODY.pw_uid, group=NOBODY.pw_gid, extra_groups=[], start_new_session=True)
        code, timed_out, out = p.returncode, False, p.stdout
    except subprocess.TimeoutExpired as e:
        code, timed_out = -1, True
        out = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    secs = time.monotonic() - t0
    kill_leftovers()
    shutil.rmtree(dest, ignore_errors=True)
    failed = sorted({m.split("::", 1)[1] if "::" in m else m for m in FAILED.findall(out)})
    tail = out.strip().splitlines()[-1][:200] if out.strip() else ""
    return {"passed": code == 0, "returncode": code, "timeout": timed_out, "seconds": round(secs, 3),
            "n_test_files": len(tests), "failed": failed[:60], "summary": tail}


def main() -> None:
    jobs = sys.argv[1]
    os.makedirs(WORK, exist_ok=True)
    os.chmod(WORK, 0o755)
    with open(jobs, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    print(json.dumps({"worker_start": True, "jobs": len(rows), "python": sys.version.split()[0]}), flush=True)
    for n, r in enumerate(rows):
        try:
            res = grade(n, r["task"], os.path.join(STORE, r["program"]), r["suite"])
        except Exception as e:  # a staging error is reported and never counted as a failure of the program
            res = {"passed": None, "error": f"{type(e).__name__}: {e}"[:300]}
        res.update(task=r["task"], hash=r["hash"], suite=r["suite"])
        print(json.dumps(res), flush=True)
    print(json.dumps({"worker_done": True}), flush=True)


if __name__ == "__main__":
    main()
