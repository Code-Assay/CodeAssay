#!/usr/bin/env python3
"""Table of the ratings of the second rater on the 201 v2 tasks, and a check of the agreement values against it.

    .venv/bin/python scripts/ext/fb6_second_rater_table.py --export --workbook FILE.xlsx
        read the sheet `Ratings` of the workbook that the second rater returned and write
        reports/v2/second_rater_ratings.csv

    .venv/bin/python scripts/ext/fb6_second_rater_table.py --check
        compute the agreement of the two raters from that table and from the workbook of the first author
        (audit/v2/rater_sheets/CodeAssay_v2_rater_A_author.xlsx) and compare it with reports/v2/agreement.md

The table has one row per task, in the order of the returned workbook, with the columns

    task_id, category_assigned, solution_correct, description_clear, tests_adequate, realistic, discriminative, notes

The values are the cell values of the returned workbook. The columns `title` and `description` of the workbook are
not copied, since they repeat the task files. Rows without a task identifier are not copied. The table holds no
property of the workbook file.

The returned workbook is not distributed. The table is the form in which the ratings are distributed.

Check. The agreement values are computed with the rules of scripts/ext/v2_kappa.py, which wrote the stored report:
the category codes are compared in upper case, the ratings in lower case and without surrounding blanks, and for
each rubric column the rating is reduced to accept against not accept. The check compares

    1 the number of tasks rated by both
    2 for the category and for each of the five rubric columns: raw agreement, kappa, and for the rubric columns the
      numbers of accept, revise and reject of the second rater
    3 for each task of the table of the report: both categories, the columns that the second rater did not accept,
      and the note of the second rater

The exit code is 0 only if every value is equal. The check reads no workbook of the second rater.

This script was written after the results of the study were known.
It computes no result of the article.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "reports" / "v2" / "second_rater_ratings.csv"
REPORT = ROOT / "reports" / "v2" / "agreement.md"
FIRST = ROOT / "audit" / "v2" / "rater_sheets" / "CodeAssay_v2_rater_A_author.xlsx"
RUBRIC = ("solution_correct", "description_clear", "tests_adequate", "realistic", "discriminative")
COLUMNS = ("task_id", "category_assigned") + RUBRIC + ("notes",)


def kappa(a: list, b: list) -> float | None:
    """Cohen's kappa, rounded to three decimals as in v2_kappa.py. None if the expected agreement is 1."""
    n = len(a)
    if n == 0:
        return None
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def norm(row: dict) -> dict:
    out = dict(row)
    for k in RUBRIC + ("category_assigned",):
        v = out.get(k)
        if v is not None and v != "":
            out[k] = str(v).strip().upper() if k == "category_assigned" else str(v).strip().lower()
        else:
            out[k] = None
    return out


def sheet_rows(path: Path) -> list[dict]:
    from openpyxl import load_workbook
    ws = load_workbook(path, read_only=True)["Ratings"]
    rows = ws.iter_rows(values_only=True)
    head = list(next(rows))
    return [dict(zip(head, r)) for r in rows if r and r[0]]


def export(workbook: Path) -> int:
    rows = sheet_rows(workbook)
    missing = [c for c in COLUMNS if c not in rows[0]]
    if missing:
        raise SystemExit(f"fb6_second_rater_table.py: the sheet has no column {missing}")
    ids = [r["task_id"] for r in rows]
    if len(set(ids)) != len(ids):
        raise SystemExit("fb6_second_rater_table.py: a task identifier occurs twice in the sheet")
    TABLE.parent.mkdir(parents=True, exist_ok=True)
    with open(TABLE, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow(["" if r[c] is None else str(r[c]) for c in COLUMNS])
    print(f"wrote {TABLE.relative_to(ROOT)}: {len(rows)} tasks, {len(COLUMNS)} columns")
    return 0


LINE = re.compile(r"^- (\w+): raw agreement (\d+)/(\d+), (?:Cohen's )?kappa ([^;\s]+)(?:; [^:]*: accept (\d+), revise (\d+), reject (\d+))?\s*$")


def check() -> int:
    for need in (TABLE, REPORT, FIRST):
        if not need.is_file():
            raise SystemExit(f"fb6_second_rater_table.py: {need.relative_to(ROOT)} is missing")
    with open(TABLE, encoding="utf-8", newline="") as f:
        b = {r["task_id"]: norm(r) | {"notes": r["notes"]} for r in csv.DictReader(f)}
    a = {r["task_id"]: norm(r) for r in sheet_rows(FIRST)}
    ids = [t for t in a if t in b and b[t].get("category_assigned")]

    # computed values, in the form of the lines of the report
    computed: dict[str, tuple] = {}
    agree = sum(1 for t in ids if a[t]["category_assigned"] == b[t]["category_assigned"])
    computed["category"] = (agree, len(ids), str(kappa([a[t]["category_assigned"] for t in ids], [b[t]["category_assigned"] for t in ids])), None, None, None)
    for col in RUBRIC:
        xa = [a[t].get(col) == "accept" for t in ids]
        xb = [b[t].get(col) == "accept" for t in ids]
        nb = Counter(b[t].get(col) for t in ids)
        computed[col] = (sum(1 for x, y in zip(xa, xb) if x == y), len(ids), str(kappa(xa, xb)), nb.get("accept", 0), nb.get("revise", 0), nb.get("reject", 0))

    text = REPORT.read_text(encoding="utf-8").splitlines()
    stored: dict[str, tuple] = {}
    stored_rows: dict[str, list[str]] = {}
    n_title = None
    for line in text:
        m = re.match(r"^# .*\((\d+) tasks rated by both\)", line)
        if m:
            n_title = int(m.group(1))
        m = LINE.match(line)
        if m and m.group(1) not in stored:
            g = m.groups()
            stored[g[0]] = (int(g[1]), int(g[2]), g[3]) + tuple(int(x) if x is not None else None for x in g[4:7])
        if re.match(r"^\| task\d+ \|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|", 4)]
            stored_rows[cells[0]] = cells[1:]

    bad = 0
    print(f"tasks rated by both: computed {len(ids)}, report {n_title}  {'equal' if n_title == len(ids) else 'DIFFERENT'}")
    bad += n_title != len(ids)
    print("measure              computed (agree, n, kappa, accept, revise, reject)      report")
    for name in ("category",) + RUBRIC:
        same = stored.get(name) == computed[name]
        bad += not same
        print(f"{name:<20} {str(computed[name]):<50} {str(stored.get(name)):<50} {'equal' if same else 'DIFFERENT'}")
    diff_rows = []
    for t in ids:
        flags = ", ".join(c for c in RUBRIC if b[t].get(c) != "accept")
        want = [a[t]["category_assigned"], b[t]["category_assigned"], flags, str(b[t].get("notes") or "").replace("|", "/").strip()]
        if stored_rows.get(t) != want:
            diff_rows.append(t)
    extra = sorted(set(stored_rows) - set(ids))
    print(f"rows of the table of the report: {len(stored_rows)}; rows equal to the computed row: {len(ids) - len(diff_rows)} of {len(ids)}; "
          f"rows of the report without a task of the table: {len(extra)}")
    for t in diff_rows[:5]:
        print(f"    different: {t}")
    bad += bool(diff_rows) + bool(extra)
    print("RESULT: " + ("every value is equal" if not bad else "at least one value is different"))
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--export", action="store_true")
    mode.add_argument("--check", action="store_true")
    ap.add_argument("--workbook", type=Path, help="the returned workbook of the second rater (for --export)")
    a = ap.parse_args()
    if a.export:
        if not a.workbook or not a.workbook.is_file():
            raise SystemExit("--export needs --workbook FILE")
        return export(a.workbook)
    return check()


if __name__ == "__main__":
    sys.exit(main())
