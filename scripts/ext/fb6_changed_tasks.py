#!/usr/bin/env python3
"""Store the list of task files that changed between the pilot version and the final version of the tasks.

Two analyses compare the v2 tasks that were changed after the pilot with the v2 tasks that were not
(`fb3_stats_c19.py`, section 1.2 of reports/r3_fb3/stats.md, and part r4 of `fb5_audit_sources.py`).
Both read the list of changed files from the git history before. A copy of the files without history
could not run them. This script writes the list once to a tracked file, and both analyses read that file.

The list is the output of the read-only command

    git diff --name-only d67eea10 v2-tasks-final -- tasks/python

`d67eea10` is the commit of the task version that was given to the second rater and used in the pilot.
`v2-tasks-final` is the tag of the final task version (commit 4d78c241), on which all runs of the study
were made. The rows are kept in the order in which git prints them.

Writes  reports/r3_fb6/changed_task_files.csv   columns path, task, part
        part is `description` for task.yaml, `solution` for src/, `tests` for tests/, tests_public/ and
        tests_hidden/, and `other` for any other path

    .venv/bin/python scripts/ext/fb6_changed_tasks.py           write the file (needs the git history)
    .venv/bin/python scripts/ext/fb6_changed_tasks.py --check   compare the stored file with the git history

This script was added after the results of the study were known.
It computes no result.
"""
from __future__ import annotations

import argparse
import csv
import io
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb6_inputs import CHANGED_TASK_FILES, ROOT  # noqa: E402

PILOT_COMMIT = "d67eea10"
FINAL_TAG = "v2-tasks-final"


def git_paths() -> list[str]:
    args = ["-C", str(ROOT), "diff", "--name-only", PILOT_COMMIT, FINAL_TAG, "--", "tasks/python"]
    # On macOS the git launcher can fail when the interpreter runs under another architecture, so the
    # binary of the command line tools is tried as well.
    for git in (["git"], ["/Library/Developer/CommandLineTools/usr/bin/git"], ["arch", "-arm64", "git"]):
        try:
            r = subprocess.run(git + args, capture_output=True, text=True)
        except FileNotFoundError:
            continue
        if r.returncode == 0 and r.stdout.strip():
            return [p for p in r.stdout.split("\n") if p]
    raise SystemExit(f"the git history could not be read (git diff --name-only {PILOT_COMMIT} {FINAL_TAG} -- tasks/python). "
                     "Nothing was written.")


def part(path: str) -> str:
    if path.endswith("/task.yaml"):
        return "description"
    if "/src/" in path:
        return "solution"
    if "/tests" in path:
        return "tests"
    return "other"


def text(paths: list[str]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["path", "task", "part"])
    for p in paths:
        parts = p.split("/")
        w.writerow([p, parts[2] if len(parts) >= 4 else "", part(p) if len(parts) >= 4 else "other"])
    return buf.getvalue()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="compare the stored file with the git history and write nothing")
    a = ap.parse_args()
    new = text(git_paths())
    rel = CHANGED_TASK_FILES.relative_to(ROOT)
    if a.check:
        if not CHANGED_TASK_FILES.is_file():
            raise SystemExit(f"{rel} is missing")
        same = CHANGED_TASK_FILES.read_text(encoding="utf-8") == new
        print(f"{rel}: {'equal to' if same else 'DIFFERS from'} the git history ({new.count(chr(10)) - 1} paths)")
        sys.exit(0 if same else 1)
    CHANGED_TASK_FILES.parent.mkdir(parents=True, exist_ok=True)
    CHANGED_TASK_FILES.write_text(new, encoding="utf-8")
    tasks = {r.split(",")[1] for r in new.splitlines()[1:]} - {""}
    print(f"wrote {rel}: {new.count(chr(10)) - 1} paths in {len(tasks)} task folders")


if __name__ == "__main__":
    main()
