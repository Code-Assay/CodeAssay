#!/usr/bin/env python3
"""Helpers for fb3_mutation.py: parsing of stored survivor diffs and the two checks that
need a mutant to be applied to a scratch copy of a reference solution.

Nothing here runs the mutation tool and nothing writes into the repository. Every mutant
is applied in a temporary directory (tempfile, so TMPDIR decides where) that is removed
afterwards.

Check 1 (final run). Each distinct stored survivor of reports/v2/mutation_final/mutants/
is applied to a copy of the reference solution and the module is imported. The command
that the tool used as test runner is then run on each suite whose stored list holds the
mutant (on both suites when the import fails), and the pytest exit code is recorded.

Check 2 (construction stage). Each code-class diff of reports/v2/mutants/*_tests.md is
applied and run in the way scripts/ext/v2_survivors.py (detected_when_applied) did it,
and the pytest exit code is recorded.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TASKS = ROOT / "tasks" / "python"
PY = sys.executable
WORKERS = 6
CONFTEST = "import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n"
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"}
NOPYC = shutil.ignore_patterns("__pycache__", ".pytest_cache")


def blocks(path: Path):
    """Yield (mutant id, diff text) for one stored survivor file. Same split as v2_survivors.py."""
    for b in re.split(r"\n## mutant ", path.read_text(encoding="utf-8"))[1:]:
        mid, _, rest = b.partition("\n")
        diff = rest.split("```diff", 1)[1].split("```", 1)[0] if "```diff" in rest else rest
        yield mid.strip(), diff


def changed_lines(diff: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    minus = tuple(l[1:] for l in diff.splitlines() if l.startswith("-") and not l.startswith("---"))
    plus = tuple(l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
    return minus, plus


class DiffError(Exception):
    pass


def apply_diff(source: str, diff: str) -> tuple[str, int]:
    """Apply a stored one-hunk diff to the source text. Returns the new text and the
    1-based number of the first changed line of the original. The removed lines must match
    the source exactly. Context lines are compared without trailing whitespace, because the
    stored diffs were stripped at both ends, which removes a trailing blank context line and
    makes the `patch` program refuse some of them."""
    m = re.search(r"^@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@.*$", diff, re.M)
    if not m:
        raise DiffError("no hunk header")
    if len(re.findall(r"^@@ ", diff, re.M)) != 1:
        raise DiffError("more than one hunk")
    body = diff[m.end():].strip("\n").split("\n")
    lines = source.split("\n")
    i = int(m.group(1)) - 1
    out = lines[:i]
    first = None
    for l in body:
        if l.startswith("\\"):
            continue
        if l.startswith("-"):
            if i >= len(lines) or lines[i] != l[1:]:
                raise DiffError(f"removed line does not match source line {i + 1}")
            if first is None:
                first = i + 1
            i += 1
        elif l.startswith("+"):
            out.append(l[1:])
        else:
            if i >= len(lines) or lines[i].rstrip() != l[1:].rstrip():
                raise DiffError(f"context does not match source line {i + 1}")
            out.append(lines[i])
            i += 1
    if first is None:
        raise DiffError("no removed line")
    return "\n".join(out + lines[i:]), first


def _last(text: str) -> str:
    t = text.strip().splitlines()
    # the run time is removed so that a rerun writes the same bytes
    return re.sub(r" in \d+\.\d+s( \(\d+:\d+:\d+\))?", "", t[-1])[:160] if t else ""


def import_check(item: tuple[str, str, str, tuple]) -> dict:
    """item = (task, mutant id, diff, suites whose stored list holds the mutant).
    Apply, compare with `patch`, import the module, run the runner command."""
    task, mid, diff, listed = item
    rec = {"task": task, "mutant": mid, "applied": 0, "patch_ok": "", "same_as_patch": "", "first_line": "",
           "import_status": "", "error": "", "rc_tests_hidden": "", "rc_tests": "", "runner_last_line": ""}
    src = (TASKS / task / "src" / "solution.py").read_text(encoding="utf-8")
    try:
        new, first = apply_diff(src, diff)
    except DiffError as e:
        rec["import_status"] = "not_applied"
        rec["error"] = str(e)
        return rec
    rec["applied"] = 1
    rec["first_line"] = first
    work = Path(tempfile.mkdtemp(prefix="fb3mut_"))
    try:
        shutil.copytree(TASKS / task / "src", work / "p" / "src", ignore=NOPYC)
        p = subprocess.run(["patch", "-p0", "--silent", "--batch"], cwd=work / "p", input=diff, capture_output=True, text=True)
        rec["patch_ok"] = int(p.returncode == 0)
        if p.returncode == 0:
            rec["same_as_patch"] = int((work / "p" / "src" / "solution.py").read_text(encoding="utf-8") == new)
        shutil.copytree(TASKS / task / "src", work / "src", ignore=NOPYC)
        (work / "src" / "solution.py").write_text(new, encoding="utf-8")
        (work / "conftest.py").write_text(CONFTEST)
        try:
            r = subprocess.run([PY, "-c", "import sys; sys.path.insert(0, '.'); import src.solution"], cwd=work,
                               capture_output=True, text=True, timeout=60, env=ENV)
        except subprocess.TimeoutExpired:
            rec["import_status"] = "import_timeout"
            return rec
        if r.returncode == 0:
            rec["import_status"] = "ok"
        else:
            rec["import_status"] = "import_fail"
            rec["error"] = _last(r.stderr)
        # The runner command of the tool (v2_validate.py, mutation_with_survivors), on each suite
        # whose stored list holds the mutant, and on both suites when the import fails.
        for suite in ("tests_hidden", "tests"):
            if suite not in listed and rec["import_status"] == "ok":
                continue
            if (work / "tests").exists():
                shutil.rmtree(work / "tests")
            shutil.copytree(TASKS / task / suite, work / "tests", ignore=NOPYC)
            try:
                t = subprocess.run([PY, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider"], cwd=work,
                                   capture_output=True, text=True, timeout=300, env=ENV)
                rec["rc_" + suite] = t.returncode
                if t.returncode != 0:
                    rec["runner_last_line"] = _last(t.stdout + t.stderr)
            except subprocess.TimeoutExpired:
                rec["rc_" + suite] = "timeout"
        return rec
    finally:
        shutil.rmtree(work, ignore_errors=True)


def baseline_import(task: str) -> int:
    r = subprocess.run([PY, "-c", "import sys; sys.path.insert(0, '.'); import src.solution"], cwd=TASKS / task,
                       capture_output=True, text=True, timeout=60, env=ENV)
    return r.returncode


def construction_rerun(item: tuple[str, str, str]) -> dict:
    """item = (task, mutant id, diff). Same steps as detected_when_applied of v2_survivors.py
    on the full suite, with the exit code kept. The frozen task files are used."""
    task, mid, diff = item
    rec = {"task": task, "mutant": mid, "patch_ok": 0, "pytest_rc": "", "last_line": ""}
    work = Path(tempfile.mkdtemp(prefix="fb3surv_"))
    try:
        shutil.copytree(TASKS / task / "src", work / "src", ignore=NOPYC)
        shutil.copytree(TASKS / task / "tests", work / "tests", ignore=NOPYC)
        (work / "conftest.py").write_text(CONFTEST)
        p = subprocess.run(["patch", "-p0", "--silent", "--batch"], cwd=work, input=diff, capture_output=True, text=True)
        if p.returncode != 0:
            return rec
        rec["patch_ok"] = 1
        try:
            r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests"], cwd=work,
                               capture_output=True, text=True, timeout=300, env=ENV)
        except subprocess.TimeoutExpired:
            rec["pytest_rc"] = "timeout"
            return rec
        rec["pytest_rc"] = r.returncode
        rec["last_line"] = _last(r.stdout + r.stderr)
        return rec
    finally:
        shutil.rmtree(work, ignore_errors=True)


def pmap(fn, items):
    with ThreadPoolExecutor(WORKERS) as ex:
        return list(ex.map(fn, items))
