#!/usr/bin/env python3
"""Item 8, classification of the 234 string-only survivors of the full suites that lie
outside a raise statement (SPEC_added_analyses.md, sections 11 and 12).

Input
  reports/r3_fb3/mutation_string_nonraise_full.csv   the list (written by fb3_mutation.py)
  reports/r3_fb3/reading_c8_snippets.json            one entry per mutant, key "task:mutant id":
      class     S, U, N or X (codebook: reports/r3_fb3/reading_c8_codebook.md)
      snippet   Python code that uses the public interface named in the task description
      sentence  for S, the text of the description that states the rule (must occur in the
                description word for word), otherwise "not stated"
      reason    one line
      tags      optional list: "reading" (an S that rests on a stated reading of the
                description), "message_text" (a U where only the text of an error
                message or of an exception differs)
  reports/r3_fb3/mutation_import_check.csv           exit code of the full suite when the runner
                                                     command was run again on each stored survivor
                                                     (written by fb3_mutation.py, read only)

What the script does for every mutant
  1. The stored diff is applied to a copy of the reference solution in a temporary
     directory (apply_diff of fb3_mutation_exec.py). Nothing under tasks/ is written.
  2. The mutated module is imported in a subprocess. A failure gives class X.
  3. The snippet is run against the reference and against the mutant, each in its own
     subprocess and its own empty working directory, with a time limit. The result is
     what the snippet prints, plus one line "RAISED <type>: <message>" if an exception
     leaves the snippet.
  4. The class of the data file is checked against the two results. S and U need two
     different results. N needs two equal results. X needs a failed apply or import.
     S needs a sentence that occurs in the description. Any violation is listed and the
     exit code is 1, so no class can stand without an execution that supports it.

Output (reports/r3_fb3/)
  reading_c8_strings.csv        one row per mutant
  reading_c8.md                 counts and the list of S mutants by task
  reading_c8_check40.csv        40 rows for a blind check by an author, no class
  reading_c8_check40_key.csv    the classes of those 40 rows

The mutation tool is not run. No network. Only reference solutions and their mutants are
executed. Two runs write the same bytes.

  python scripts/ext/fb3_reading_c8.py                 full run, writes the four files
  python scripts/ext/fb3_reading_c8.py --only task250  run and print some tasks, write nothing
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb3_mutation_exec import DiffError, apply_diff  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TASKS = ROOT / "tasks" / "python"
OUT = ROOT / "reports" / "r3_fb3"
LIST = OUT / "mutation_string_nonraise_full.csv"
SNIPPETS = OUT / "reading_c8_snippets.json"
RERUN = OUT / "mutation_import_check.csv"
TAGS = ("reading", "message_text")
PY = sys.executable
WORKERS = 6
TIME_LIMIT = 30          # seconds per subprocess
CHECK_SEED = 20261123    # seed of the check subsample
CHECK_ROWS = 40
CHECK_RARE_MAX = 15
CLASSES = ["S", "U", "N", "X"]
CLASS_TEXT = {
    "S": "changes behavior that the description states",
    "U": "changes observable behavior that the description does not state",
    "N": "no observable difference found",
    "X": "cannot be run",
}
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0", "PYTHONIOENCODING": "utf-8"}
NOPYC = shutil.ignore_patterns("__pycache__", ".pytest_cache")

# The snippet runs with the working directory on the path, as the tests do, so that
# "from src.solution import ..." finds the copy. An exception that leaves the snippet is
# printed as one line.
HARNESS = r'''
import sys
sys.path.insert(0, ".")
code = open("_snippet.py", encoding="utf-8").read()
try:
    exec(compile(code, "snippet", "exec"), {"__name__": "__snippet__"})
except BaseException as e:
    print("RAISED %s: %s" % (type(e).__name__, e))
'''


def norm(text: str) -> str:
    return " ".join(text.split())


def description(task: str) -> str:
    import yaml
    return yaml.safe_load((TASKS / task / "task.yaml").read_text(encoding="utf-8"))["description"]


def run_snippet(task: str, solution_text: str, snippet: str) -> str:
    work = Path(tempfile.mkdtemp(prefix="fb3c8_"))
    try:
        shutil.copytree(TASKS / task / "src", work / "src", ignore=NOPYC)
        (work / "src" / "solution.py").write_text(solution_text, encoding="utf-8")
        (work / "_harness.py").write_text(HARNESS, encoding="utf-8")
        (work / "_snippet.py").write_text(snippet, encoding="utf-8")
        try:
            r = subprocess.run([PY, "_harness.py"], cwd=work, capture_output=True, text=True,
                               timeout=TIME_LIMIT, env=ENV, encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            return "TIME LIMIT"
        out = r.stdout.strip()
        if r.returncode != 0:
            last = (r.stderr.strip().splitlines() or [""])[-1]
            out = (out + "\n" if out else "") + f"EXIT {r.returncode}: {last}"
        return out
    finally:
        shutil.rmtree(work, ignore_errors=True)


def import_error(task: str, solution_text: str) -> str:
    """Empty string when the module imports, else the last line of the error."""
    return_value = run_snippet(task, solution_text, "import src.solution\nprint('import ok')")
    return "" if return_value == "import ok" else return_value


def one_line(text: str) -> str:
    return text.replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n")


def process(item: tuple[dict, dict | None]) -> dict:
    row, entry = item
    task, mid = row["task"], row["mutant_id"]
    rec = {"task": task, "mutant_id": mid, "category": row["category"],
           "changed_line": row["line_of_code"].strip(), "mutated_line": row["mutated_line"].strip(),
           "class": "", "description_sentence": "", "result_reference": "", "result_mutant": "",
           "results_differ": "", "reason": "", "tags": "", "full_suite_rerun_exit_code": row.get("rerun", ""),
           "problems": []}
    if entry is None:
        rec["problems"].append("no entry in the data file")
        return rec
    cls = entry.get("class", "")
    rec["class"] = cls
    rec["description_sentence"] = entry.get("sentence", "") or "not stated"
    rec["reason"] = norm(entry.get("reason", ""))
    tags = entry.get("tags", [])
    rec["tags"] = " ".join(tags)
    if any(t not in TAGS for t in tags) or ("reading" in tags and cls != "S") or ("message_text" in tags and cls != "U"):
        rec["problems"].append("tags do not fit the class")
    if cls not in CLASSES:
        rec["problems"].append(f"unknown class {cls!r}")
    if not rec["reason"]:
        rec["problems"].append("no reason")
    source = (TASKS / task / "src" / "solution.py").read_text(encoding="utf-8")
    try:
        mutated, _ = apply_diff(source, row["diff"])
    except DiffError as e:
        rec["result_mutant"] = f"diff not applied: {e}"
        if cls != "X":
            rec["problems"].append("diff not applied, class must be X")
        return rec
    err = import_error(task, mutated)
    if err:
        rec["result_reference"] = "import ok" if not import_error(task, source) else "import fails"
        rec["result_mutant"] = one_line(err)
        if cls != "X":
            rec["problems"].append("import of the mutant fails, class must be X")
        return rec
    if cls == "X":
        rec["problems"].append("class X, but the diff applies and the mutant imports")
    snippet = entry.get("snippet", "")
    if not snippet.strip():
        rec["problems"].append("no snippet")
        return rec
    ref = run_snippet(task, source, snippet)
    mut = run_snippet(task, mutated, snippet)
    rec["result_reference"], rec["result_mutant"] = one_line(ref), one_line(mut)
    differ = ref != mut
    rec["results_differ"] = "yes" if differ else "no"
    if not ref:
        rec["problems"].append("the snippet prints nothing on the reference")
    if ref == "TIME LIMIT":
        rec["problems"].append("time limit on the reference")
    if cls in ("S", "U") and not differ:
        rec["problems"].append(f"class {cls} without an executed difference")
    if cls == "N" and differ:
        rec["problems"].append("class N, but the results differ")
    if cls == "S":
        if norm(rec["description_sentence"]) not in norm(description(task)):
            rec["problems"].append("the sentence does not occur in the description")
    elif rec["description_sentence"] != "not stated":
        rec["problems"].append("a sentence is given for a class other than S")
    return rec


def load() -> tuple[list[dict], dict]:
    with open(LIST, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    entries = json.loads(SNIPPETS.read_text(encoding="utf-8")) if SNIPPETS.exists() else {}
    rerun = {}
    if RERUN.exists():
        with open(RERUN, newline="", encoding="utf-8") as f:
            rerun = {(r["task"], r["mutant"]): r["rc_tests"] for r in csv.DictReader(f)}
    for r in rows:
        r["rerun"] = rerun.get((r["task"], r["mutant_id"]), "")
    return rows, entries


def write_csv(path: Path, header: list[str], rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def task_key(t: str) -> tuple[int, str]:
    return (len(t), t)


def write_report(recs: list[dict]) -> None:
    n = len(recs)
    by_class = Counter(r["class"] for r in recs)
    cats = sorted({r["category"] for r in recs})
    tasks = sorted({r["task"] for r in recs}, key=task_key)
    L = ["# Item 8. Classification of the string-only survivors outside a raise statement", ""]
    L += ["Written by `scripts/ext/fb3_reading_c8.py`. Do not edit by hand.", ""]
    L += [f"The list is `mutation_string_nonraise_full.csv`: {n} string-only survivors of the full suites "
          f"outside a raise statement, on {len(tasks)} of the 201 new tasks. All {n} were classified, so there is "
          "no sampling error. The classes and their rules are in `reading_c8_codebook.md`. This is one "
          "classification by one reader. The check of a subsample by an author (`reading_c8_check40.csv`) "
          "is not done yet.", ""]
    L += ["Each mutant was applied to a copy of the reference solution. A short snippet that uses the public "
          "interface named in the task description was run on the reference and on the mutant. The snippets "
          "are in `reading_c8_snippets.json` and both results are in `reading_c8_strings.csv`. Every S and "
          "every U rests on two different results recorded by the script. Every N rests on a snippet that "
          "gave the same result on both, with the search described in the reason column. An N says that "
          "no difference was found. It does not say that none exists.", ""]
    L += ["## Counts per class", "", "| Class | Meaning | Mutants | Share | Tasks |", "|---|---|---|---|---|"]
    for c in CLASSES:
        k = by_class.get(c, 0)
        nt = len({r["task"] for r in recs if r["class"] == c})
        L.append(f"| {c} | {CLASS_TEXT[c]} | {k} | {100 * k / n:.1f}% | {nt} |")
    L += [f"| Total | | {n} | 100.0% | {len(tasks)} |", ""]
    obs = by_class.get("S", 0) + by_class.get("U", 0)
    L += [f"S and U together: {obs} of {n} ({100 * obs / n:.1f}%) change a result that can be seen through "
          "the public interface.", ""]
    L += ["## Counts per category", "", "| Category | " + " | ".join(CLASSES) + " | Total | Tasks | Tasks with S |",
          "|---|" + "---|" * (len(CLASSES) + 3)]
    for cat in cats:
        sub = [r for r in recs if r["category"] == cat]
        cc = Counter(r["class"] for r in sub)
        L.append(f"| {cat} | " + " | ".join(str(cc.get(c, 0)) for c in CLASSES)
                 + f" | {len(sub)} | {len({r['task'] for r in sub})} | {len({r['task'] for r in sub if r['class'] == 'S'})} |")
    L.append("| Total | " + " | ".join(str(by_class.get(c, 0)) for c in CLASSES)
             + f" | {n} | {len(tasks)} | {len({r['task'] for r in recs if r['class'] == 'S'})} |")
    L += ["", "## Notes on the classes", ""]
    s_all = [r for r in recs if r["class"] == "S"]
    u_all = [r for r in recs if r["class"] == "U"]
    s_read = [r for r in s_all if "reading" in r["tags"].split()]
    u_msg = [r for r in u_all if "message_text" in r["tags"].split()]
    L += [f"- Of the {len(s_all)} S mutants, {len(s_read)} rest on a reading of the description that the reason column "
          f"states (tag `reading`), for example that 'try' covers the except* form. If these were counted as U, "
          f"S would be {len(s_all) - len(s_read)} and U would be {len(u_all) + len(s_read)}. They lie on "
          f"{len({r['task'] for r in s_read})} tasks: "
          + ", ".join(f"{r['task']}:{r['mutant_id']}" for r in s_read) + ".",
          f"- Of the {len(u_all)} U mutants, {len(u_msg)} change only the text of an error message or of an exception "
          f"(tag `message_text`), with the exception type that the description asks for unchanged. The other "
          f"{len(u_all) - len(u_msg)} are: " + ", ".join(f"{r['task']}:{r['mutant_id']}" for r in u_all if r not in u_msg) + ".",
          "- The snippets were run with the Python version given below. Some results depend on it: the "
          "except* form needs Python 3.11 or later, and the message of an error raised by the standard library "
          "can differ between versions and platforms.",
          f"- Python: {sys.version_info.major}.{sys.version_info.minor}. Platform: {sys.platform}.", ""]
    L += ["## Full suite on the mutants when run again", "",
          "The list holds mutants that the mutation tool stored as survivors of the full suite. `mutation.md` section "
          "1.5 reports that for some stored survivors the full suite fails when the runner command is run again on "
          "the mutant. The exit code of that rerun is copied from `mutation_import_check.csv` into the column "
          "`full_suite_rerun_exit_code` (0 all tests pass, 1 a test fails).", "",
          "| Class | Exit code 0 | Exit code 1 | Other or missing |", "|---|---|---|---|"]
    for c in CLASSES + ["Total"]:
        sub = recs if c == "Total" else [r for r in recs if r["class"] == c]
        z = sum(r["full_suite_rerun_exit_code"] == "0" for r in sub)
        o = sum(r["full_suite_rerun_exit_code"] == "1" for r in sub)
        L.append(f"| {c} | {z} | {o} | {len(sub) - z - o} |")
    det = [r for r in recs if r["full_suite_rerun_exit_code"] == "1"]
    L += ["", "Mutants with exit code 1 on rerun: " + (", ".join(f"{r['task']}:{r['mutant_id']} ({r['class']})" for r in det) or "none")
          + ". The frozen full suite detects these today, so they are survivors in the stored status of the tool only.", ""]
    L += ["## Tasks concerned", ""]
    for c in CLASSES:
        ts = sorted({r["task"] for r in recs if r["class"] == c}, key=task_key)
        L.append(f"- Tasks with at least one {c} mutant: {len(ts)}." + (" " + ", ".join(ts) + "." if ts else ""))
    only_n = [t for t in tasks if all(r["class"] == "N" for r in recs if r["task"] == t)]
    L += [f"- Tasks where every listed mutant is N: {len(only_n)}.", ""]
    L += ["## S mutants by task", "",
          "For each mutant: the number, the changed line, the text of the description that states the rule, "
          "and the two results.", ""]
    for t in tasks:
        sub = [r for r in recs if r["task"] == t and r["class"] == "S"]
        if not sub:
            continue
        L += [f"### {t} ({sub[0]['category']}, {len(sub)} S)", ""]
        for r in sub:
            L += [f"- Mutant {r['mutant_id']}. `{r['mutated_line'][:200]}`",
                  f"  - Description: \"{norm(r['description_sentence'])}\"",
                  f"  - Reference: `{r['result_reference'][:200]}`",
                  f"  - Mutant: `{r['result_mutant'][:200]}`",
                  f"  - {r['reason']}"]
        L.append("")
    rare, n_rare, n_rare_taken, n_other, n_other_taken = check_plan(recs)
    L += ["## Check subsample", "",
          f"`reading_c8_check40.csv` holds {n_rare_taken + n_other_taken} mutants in shuffled order, with the diff and "
          f"without the class, the description sentence and the reason. The class with the fewest mutants is {rare} "
          f"({n_rare}). The rule is to take all of them up to {CHECK_RARE_MAX}, so {n_rare_taken} of {n_rare} were "
          + ("taken" if n_rare_taken == n_rare else "drawn at random")
          + f", and {n_other_taken} of the {n_other} mutants of the other classes were drawn at random (seed {CHECK_SEED}, "
          "set in the script). The two parts have different sampling fractions, so a result of the check has to be "
          "weighted back per part. The classes of these rows are in `reading_c8_check40_key.csv`. The column "
          "`checker_class` is empty until an author fills it. This is a check of a subsample by one person and "
          "not agreement between two raters.", ""]
    (OUT / "reading_c8.md").write_text("\n".join(L), encoding="utf-8")


def rarest(recs: list[dict]) -> str:
    """The class with the fewest mutants among the classes that occur."""
    by_class = Counter(r["class"] for r in recs)
    return min((c for c in CLASSES if by_class.get(c, 0) > 0), key=lambda c: (by_class[c], CLASSES.index(c)))


def check_plan(recs: list[dict]) -> tuple[str, int, int, int, int]:
    rare = rarest(recs)
    n_rare = sum(r["class"] == rare for r in recs)
    n_rare_taken = min(n_rare, CHECK_RARE_MAX)
    n_other = len(recs) - n_rare
    return rare, n_rare, n_rare_taken, n_other, min(n_other, CHECK_ROWS - n_rare_taken)


def write_check(recs: list[dict], rows: list[dict]) -> None:
    diff = {(r["task"], r["mutant_id"]): r["diff"] for r in rows}
    rng = random.Random(CHECK_SEED)
    rare, n_rare, n_rare_taken, n_other, n_other_taken = check_plan(recs)
    rare_items = [r for r in recs if r["class"] == rare]
    if len(rare_items) > CHECK_RARE_MAX:
        rare_items = rng.sample(rare_items, CHECK_RARE_MAX)
    others = [r for r in recs if r["class"] != rare]
    picked = rare_items + rng.sample(others, min(len(others), CHECK_ROWS - len(rare_items)))
    rng.shuffle(picked)
    out = [{"row": i + 1, "task": r["task"], "mutant_id": r["mutant_id"], "category": r["category"],
            "diff": diff[(r["task"], r["mutant_id"])], "checker_class": "", "class": r["class"],
            "stratum": (f"class {rare}, {n_rare_taken} of {n_rare}" if r["class"] == rare
                        else f"other classes, {n_other_taken} of {n_other}")}
           for i, r in enumerate(picked)]
    write_csv(OUT / "reading_c8_check40.csv", ["row", "task", "mutant_id", "category", "diff", "checker_class"], out)
    write_csv(OUT / "reading_c8_check40_key.csv", ["row", "task", "mutant_id", "class", "stratum"], out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="tasks to run and print, nothing is written")
    a = ap.parse_args()
    rows, entries = load()
    if a.only:
        rows = [r for r in rows if r["task"] in a.only]
    items = [(r, entries.get(f"{r['task']}:{r['mutant_id']}")) for r in rows]
    with ThreadPoolExecutor(WORKERS) as ex:
        recs = list(ex.map(process, items))
    bad = [r for r in recs if r["problems"]]
    if a.only:
        for r in recs:
            print(f"{r['task']}:{r['mutant_id']} [{r['class']}] {r['mutated_line'][:150]}")
            print(f"   ref: {r['result_reference'][:400]}\n   mut: {r['result_mutant'][:400]}")
            for p in r["problems"]:
                print(f"   PROBLEM: {p}")
        return 1 if bad else 0
    keys = {f"{r['task']}:{r['mutant_id']}" for r in rows}
    extra = sorted(set(entries) - keys)
    for r in bad:
        print(f"PROBLEM {r['task']}:{r['mutant_id']}: {'; '.join(r['problems'])}")
    for k in extra:
        print(f"PROBLEM {k}: entry in the data file, but not in the list")
    if bad or extra:
        print(f"{len(bad) + len(extra)} problems, nothing written")
        return 1
    write_csv(OUT / "reading_c8_strings.csv",
              ["task", "mutant_id", "category", "changed_line", "mutated_line", "class", "description_sentence",
               "result_reference", "result_mutant", "results_differ", "reason", "tags", "full_suite_rerun_exit_code"], recs)
    write_report(recs)
    write_check(recs, rows)
    c = Counter(r["class"] for r in recs)
    print(f"{len(recs)} mutants: " + ", ".join(f"{k} {c.get(k, 0)}" for k in CLASSES)
          + f"; tasks with S: {len({r['task'] for r in recs if r['class'] == 'S'})}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
