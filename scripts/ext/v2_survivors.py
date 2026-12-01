#!/usr/bin/env python3
"""Classify surviving mutants recorded by v2_validate.py --mutation.

Reads reports/v2/mutants/<task>_<suite>.md and labels each mutant:
  string   the +/- lines differ only inside a string literal (an error
           message or a label), which no black-box test should depend on;
           recorded as equivalent by convention, as in the v1 audit
  detected the mutant fails the suite when applied by hand (mutmut 2.5 lists
           an import or collection failure as survived); counted as detected
  code     anything else; must be reviewed by the author, who either adds a
           test or records the mutant as equivalent in the defect log
Writes reports/v2/survivors.md (per task counts) and
reports/v2/survivors_review.md (every 'code' diff, for the author).
Usage: python scripts/ext/v2_survivors.py [--suite tests|tests_hidden]
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.v2_common import REPORTS, TASKS  # noqa: E402
PY = sys.executable


def detected_when_applied(task: str, suite: str, diff: str) -> bool:
    """Apply the mutant to a scratch copy and run the suite; True when pytest
    exits non-zero (an import or collection error counts as detected)."""
    work = Path(tempfile.mkdtemp(prefix="v2surv_"))
    try:
        shutil.copytree(TASKS / task / "src", work / "src")
        shutil.copytree(TASKS / task / suite, work / "tests")
        (work / "conftest.py").write_text("import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n")
        p = subprocess.run(["patch", "-p0", "--silent", "--batch"], cwd=work, input=diff, capture_output=True, text=True)
        if p.returncode != 0:
            return False
        r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests"], cwd=work,
                           capture_output=True, text=True, timeout=300)
        return r.returncode != 0
    finally:
        shutil.rmtree(work, ignore_errors=True)

_STR = re.compile(r"""("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')""")


def strip_strings(line: str) -> str:
    return _STR.sub('""', line)


def classify(diff: str) -> str:
    minus = [l[1:] for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")]
    plus = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    if len(minus) == len(plus) and all(strip_strings(a) == strip_strings(b) for a, b in zip(minus, plus)):
        return "string"
    return "code"


def main() -> None:
    suite = "tests"
    if "--suite" in sys.argv:
        suite = sys.argv[sys.argv.index("--suite") + 1]
    files = sorted((REPORTS / "mutants").glob(f"*_{suite}.md"))
    summary = ["# Surviving mutants (" + suite + ")", "", "| task | survivors | string-only | detected on re-run | code (review) |", "|---|---|---|---|---|"]
    review = ["# Surviving mutants that need author review (" + suite + ")", ""]
    tot = {"string": 0, "code": 0, "detected": 0}
    for f in files:
        task = f.name.split("_")[0]
        text = f.read_text(encoding="utf-8")
        blocks = re.split(r"\n## mutant ", text)[1:]
        counts = {"string": 0, "code": 0, "detected": 0}
        for b in blocks:
            mid, _, rest = b.partition("\n")
            diff = rest.split("```diff", 1)[1].split("```", 1)[0] if "```diff" in rest else rest
            kind = classify(diff)
            if kind == "code" and detected_when_applied(task, suite, diff):
                kind = "detected"
            counts[kind] += 1
            if kind == "code":
                review.append(f"## {task} mutant {mid.strip()}\n```diff\n{diff.strip()}\n```\n")
        for k in tot:
            tot[k] += counts[k]
        summary.append(f"| {task} | {len(blocks)} | {counts['string']} | {counts['detected']} | {counts['code']} |")
    summary.append(f"| total | {sum(tot.values())} | {tot['string']} | {tot['detected']} | {tot['code']} |")
    (REPORTS / "survivors.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    (REPORTS / "survivors_review.md").write_text("\n".join(review) + "\n", encoding="utf-8")
    print("\n".join(summary[-3:]))
    print(f"review file: {REPORTS / 'survivors_review.md'} ({tot['code']} diffs)")


if __name__ == "__main__":
    main()
