#!/usr/bin/env python3
"""Build the second-rater workbooks and per-task reading bundles for v2 tasks.

Outputs (audit/v2/):
  rater_sheets/CodeAssay_v2_rater_A_author.xlsx   creator's own ratings (prefilled accept/agree)
  rater_sheets/CodeAssay_v2_second_rater_blind.xlsx    independent rater; the author's category is
                                                  NOT shown, so the rater assigns a category
                                                  from the codebook and Cohen's kappa can be
                                                  computed two-sided (the v1 check was one-sided)
  bundle/taskNNN.md                                description, reference, and full test suite
Rubric columns match the v1 review sheets so the two audits are comparable.
Usage: python scripts/ext/v2_rater_sheets.py [--batch N]
"""
from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.v2_common import AUDIT, CATEGORIES, TASKS, read_register, read_task_yaml, v2_ids  # noqa: E402

CODEBOOK = {
    "ADS": "Algorithms and Data Structures", "SPT": "String and Text Processing",
    "DPS": "Data Processing and Statistics", "FIO": "File I/O and System",
    "WNT": "Web and Networking", "CCA": "Concurrency and Async",
    "CAT": "Crypto, Auth and Tokens", "DBS": "Database and Storage",
    "TCQ": "Testing and Code Quality", "ODP": "OOP and Design Patterns",
}
RUBRIC = [
    ("solution_correct", "Does the reference solution implement exactly what the description says? accept / revise / reject"),
    ("description_clear", "Could a competent developer implement a passing solution from the description alone? accept / revise / reject"),
    ("tests_adequate", "Do the tests cover the stated rules, boundaries, and error cases, and would they fail an obviously wrong solution? accept / revise / reject"),
    ("realistic", "Is this a task a working developer would plausibly be asked to do? accept / revise / reject"),
    ("discriminative", "Does the task contain at least one rule a careless implementation would get wrong? accept / revise / reject"),
]
INSTRUCTIONS = [
    "CodeAssay v2 task review. One row per task. Rate every column; leave nothing blank.",
    "Read the task bundle first: audit/v2/bundle/<task_id>.md holds the description, the reference solution, and the full test suite.",
    "Scales: accept = fine as is; revise = keep but fix (say what in notes); reject = drop (say why).",
    "category_assigned: choose the ONE category code from the Codebook sheet that best fits. You are not shown the author's label.",
    "notes: required whenever any column is revise or reject. Quote the exact rule, line, or test you object to.",
    "Do not edit any task file. Ratings are adjudicated by the author; every dissent and its resolution is logged in audit/v2/defect_log.csv.",
    "The rubric columns are the same five used in the first review round, plus 'discriminative', which is new in v2.",
]


def bundle(t: str) -> str:
    d = TASKS / t
    y = read_task_yaml(d)
    parts = [f"# {t}: {y.get('title')}", "", "## Description", "", str(y.get("description", "")).strip(), "",
             "## Reference solution (src/solution.py)", "", "```python", (d / "src" / "solution.py").read_text(encoding="utf-8").rstrip(), "```", "",
             "## Full test suite (tests/test_solution.py)", "", "```python", (d / "tests" / "test_solution.py").read_text(encoding="utf-8").rstrip(), "```", ""]
    return "\n".join(parts)


def build(path: Path, ids: list[str], reg: dict, blind: bool) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Instructions"
    for i, line in enumerate(INSTRUCTIONS, 1):
        ws.cell(row=i, column=1, value=line).alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 120
    cb = wb.create_sheet("Codebook")
    cb.append(["code", "category"])
    for k, v in CODEBOOK.items():
        cb.append([k, v])
    cb.append([]); cb.append(["rubric column", "question"])
    for k, v in RUBRIC:
        cb.append([k, v])
    cb.column_dimensions["A"].width = 22; cb.column_dimensions["B"].width = 120
    rs = wb.create_sheet("Ratings")
    # The blind workbook omits the drafting batch (batches were drafted in category
    # blocks) and shuffles the rows with a fixed seed so task-id order cannot hint
    # at the category either. The kappa script joins the two workbooks on task_id.
    head = ["task_id", "title", "description"] if blind else ["task_id", "batch", "title", "description"]
    if not blind:
        head.append("category_author")
    order = list(ids)
    if blind:
        import random
        random.Random(20260906).shuffle(order)
    head += [k for k, _ in RUBRIC] + ["category_assigned", "notes"]
    rs.append(head)
    for c in rs[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3A5F")
    for t in order:
        y = read_task_yaml(TASKS / t)
        r = reg.get(t, {})
        row = [t, y.get("title"), str(y.get("description", "")).strip()] if blind else [t, r.get("batch", ""), y.get("title"), str(y.get("description", "")).strip()]
        if not blind:
            row.append(r.get("category", ""))
        row += (["accept"] * len(RUBRIC) + [r.get("category", "")] if not blind else [""] * len(RUBRIC) + [""])
        row.append("")
        rs.append(row)
    n = len(ids) + 1
    col = {h: i + 1 for i, h in enumerate(head)}
    dv1 = DataValidation(type="list", formula1='"accept,revise,reject"', allow_blank=True)
    dv2 = DataValidation(type="list", formula1='"' + ",".join(CATEGORIES) + '"', allow_blank=True)
    rs.add_data_validation(dv1); rs.add_data_validation(dv2)
    from openpyxl.utils import get_column_letter as L
    for k, _ in RUBRIC:
        dv1.add(f"{L(col[k])}2:{L(col[k])}{n}")
    dv2.add(f"{L(col['category_assigned'])}2:{L(col['category_assigned'])}{n}")
    rs.column_dimensions[L(col["description"])].width = 90
    rs.column_dimensions[L(col["title"])].width = 34
    rs.column_dimensions[L(col["notes"])].width = 60
    for row in rs.iter_rows(min_row=2, max_row=n):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    rs.freeze_panes = "D2"
    wb.save(path)


def main() -> None:
    reg = read_register()
    ids = v2_ids()
    if "--batch" in sys.argv:
        b = sys.argv[sys.argv.index("--batch") + 1]
        ids = [t for t in ids if reg.get(t, {}).get("batch") == b]
    (AUDIT / "bundle").mkdir(parents=True, exist_ok=True)
    for t in ids:
        (AUDIT / "bundle" / f"{t}.md").write_text(bundle(t), encoding="utf-8")
    out = AUDIT / "rater_sheets"
    out.mkdir(parents=True, exist_ok=True)
    build(out / "CodeAssay_v2_rater_A_author.xlsx", ids, reg, blind=False)
    build(out / "CodeAssay_v2_second_rater_blind.xlsx", ids, reg, blind=True)
    print(f"bundles: {len(ids)}; sheets written to {out}")


if __name__ == "__main__":
    main()
