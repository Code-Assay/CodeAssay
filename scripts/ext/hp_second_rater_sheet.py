#!/usr/bin/env python3
"""Sheet for the check of added tests and rules by the second rater (H+).

Specification: reports/r3_hplus/SPEC.md, section 3, item 11. Run from the worktree root:
    .venv/bin/python scripts/ext/hp_second_rater_sheet.py --count            # size of the material, writes nothing
    .venv/bin/python scripts/ext/hp_second_rater_sheet.py --out <folder>     # sheet.csv and sheet.xlsx
    .venv/bin/python scripts/ext/hp_second_rater_sheet.py --out <folder> --pack   # zip of the guide and the sheets

Reads reports/r3_hplus/second_rater/sample.csv, rules.csv, the task descriptions and the added test files.
Runs no test and no program.

The folder must lie outside the repository, since the material of the rater and the returned sheet are not
part of the repository. The script never writes over a sheet. If sheet.csv or sheet.xlsx exists in the folder
it stops, so that a returned sheet cannot be lost. The same holds for the zip file.

One row per item, in the order of the item ids:
    item          id of the item
    kind          test or rule
    task          id of the task
    description   the description of the task, as the rule lists quote it: the decoded `description` field of
                  task.yaml, or the text after `description:` where the file is not strict YAML or where a
                  quote of a rule stands only in that text (SPEC 3.4)
    test_or_rule  for a test: the import lines of its test file, the helpers and constants of the file that
                  the test uses, and the test function; for a rule: the quote of the rule
    verdict       empty
    comment       empty
The sheet shows no group, no earlier verdict, no result of a program and no name of a model.
"""
from __future__ import annotations

import argparse
import ast
import csv
import math
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.hp_second_rater_sample import DEST, read_csv  # noqa: E402
from ext.hp_stats import OUT, ROOT, SUITE  # noqa: E402

TASKS = ROOT / "tasks" / "python"
FIELDS = ["item", "kind", "task", "description", "test_or_rule", "verdict", "comment"]
VERDICTS = ["stated", "not_stated", "unclear"]
QUESTION = {
    "test": "Does the description state what the test asserts?",
    "rule": "Does the description state the rule as quoted?",
}
OPTIONS = {
    "stated": "test: every assertion follows from the description; rule: the description states the quoted text as a behavior that a program must have",
    "not_stated": "test: at least one assertion needs something the description does not state; rule: the quoted text is not in the description, or it is not a statement of required behavior",
    "unclear": "the description can be read in two ways, and the test or the rule holds under one reading only",
}
PACK = ["GUIDE.md", "sheet.csv", "sheet.xlsx"]
ZIP_NAME = "second_rater_check_hplus.zip"


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def description(task: str, quotes: list[str]) -> str:
    """The description as the rule lists quote it (see the module text)."""
    import yaml
    raw = (TASKS / task / "task.yaml").read_text(encoding="utf-8")
    after_key = re.search(r"^description:[ \t]*(.+)", raw, re.S | re.M).group(1).strip()
    try:
        text = str(yaml.safe_load(raw)["description"]).strip()
    except yaml.YAMLError:
        text = after_key
    else:
        flat = norm(text)
        if any(norm(p) not in flat for q in quotes for p in q.split("[...]")):
            text = after_key
    flat = norm(text)
    missing = [q for q in quotes if any(norm(p) not in flat for p in q.split("[...]"))]
    if missing:
        raise SystemExit(f"{task}: quote not in the description: {missing[0][:70]!r}")
    if re.search(r"^title:", text, re.M):
        raise SystemExit(f"{task}: the text after the key holds a second key")
    return text


def test_text(task: str, test: str) -> str:
    """Import lines, the helpers and constants of the file that the test uses (also through other helpers),
    and the test function."""
    src = (SUITE / task / "test_hplus.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    imports, helpers, fn = [], {}, None
    for n in tree.body:
        seg = ast.get_source_segment(src, n) or ""
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            imports.append(seg)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if n.decorator_list:
                raise SystemExit(f"{task}: {n.name} has a decorator, which this script does not copy")
            if n.name == test:
                fn = seg
            elif not n.name.startswith("test_"):
                helpers[n.name] = (n.lineno, seg)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            for t in ast.walk(n):
                if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store):
                    helpers[t.id] = (n.lineno, seg)
        else:
            raise SystemExit(f"{task}: statement of a kind that this script does not copy, line {n.lineno}")
    if fn is None:
        raise SystemExit(f"{task}: no test {test}")
    seen, todo = set(), [fn]
    while todo:
        text = todo.pop()
        for name, (_, seg) in helpers.items():
            if name not in seen and re.search(rf"\b{re.escape(name)}\b", text):
                seen.add(name)
                todo.append(seg)
    used = [seg for _, seg in sorted({helpers[n] for n in seen})]
    return "\n".join(imports) + "\n\n\n" + "\n\n\n".join(used + [fn])


def build() -> list[dict]:
    sample = read_csv(DEST / "sample.csv")
    quotes: dict[str, dict[str, str]] = {}
    for r in read_csv(OUT / "rules.csv"):
        quotes.setdefault(r["task"], {})[r["rule"]] = r["quote"]
    rows = []
    for s in sample:
        task = s["task"]
        desc = description(task, list(quotes[task].values()))
        text = test_text(task, s["test"]) if s["kind"] == "test" else quotes[task][s["rule"]]
        rows.append({"item": s["item"], "kind": s["kind"], "task": task, "description": desc, "test_or_rule": text,
                     "verdict": "", "comment": ""})
    if [r["item"] for r in rows] != sorted(r["item"] for r in rows) or len({r["item"] for r in rows}) != len(rows):
        raise SystemExit("sample.csv is not in the order of the item ids")
    return rows


def words(texts) -> int:
    return sum(len(x.split()) for x in texts)


def count(rows: list[dict]) -> str:
    tests = [r for r in rows if r["kind"] == "test"]
    rules = [r for r in rows if r["kind"] == "rule"]
    once = {r["task"]: r["description"] for r in rows}
    return "\n".join([
        f"items: {len(rows)} ({len(tests)} tests, {len(rules)} rules) from {len(once)} tasks",
        f"words of the descriptions, one per item: {words(r['description'] for r in rows):,} "
        f"(tests {words(r['description'] for r in tests):,}, rules {words(r['description'] for r in rules):,})",
        f"words of the descriptions, one per task: {words(once.values()):,}",
        f"words of the test code: {words(r['test_or_rule'] for r in tests):,} in {sum(r['test_or_rule'].count(chr(10)) + 1 for r in tests):,} lines",
        f"words of the quoted rules: {words(r['test_or_rule'] for r in rules):,}",
    ])


def write_csv(rows: list[dict], path: Path) -> None:
    with open(path, "x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def lines_needed(text: str, per_line: int) -> int:
    return sum(max(1, math.ceil(len(line) / per_line)) for line in text.split("\n"))


def write_xlsx(rows: list[dict], path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    wb.properties.creator = "CodeAssay"
    ws = wb.active
    ws.title = "items"
    widths = {"item": 7, "kind": 6, "task": 9, "description": 95, "test_or_rule": 95, "verdict": 13, "comment": 45}
    top = Alignment(wrap_text=True, vertical="top")
    plain, mono, bold = Font(name="Calibri", size=10), Font(name="Courier New", size=9), Font(name="Calibri", size=10, bold=True)
    ws.append(FIELDS)
    for i, name in enumerate(FIELDS, 1):
        c = ws.cell(row=1, column=i)
        c.font, c.alignment, c.fill = bold, top, PatternFill("solid", fgColor="DDDDDD")
        ws.column_dimensions[c.column_letter].width = widths[name]
    for k, r in enumerate(rows, 2):
        for i, name in enumerate(FIELDS, 1):
            c = ws.cell(row=k, column=i, value=r[name] or None)
            c.alignment = top
            c.font = mono if name == "test_or_rule" and r["kind"] == "test" else plain
            if c.data_type == "f":
                c.data_type = "s"  # text that starts with an equals sign stays text
        need = max(lines_needed(r["description"], 105), lines_needed(r["test_or_rule"], 100 if r["kind"] == "test" else 105))
        ws.row_dimensions[k].height = min(409, max(30, 13 * need + 6))
    dv = DataValidation(type="list", formula1='"' + ",".join(VERDICTS) + '"', allow_blank=True, showErrorMessage=True,
                        errorTitle="verdict", error="Please choose stated, not_stated or unclear.")
    ws.add_data_validation(dv)
    dv.add(f"F2:F{len(rows) + 1}")
    ws.freeze_panes = "A2"
    op = wb.create_sheet("options")
    op.column_dimensions["A"].width, op.column_dimensions["B"].width = 14, 150
    for row in ([("kind", "question")] + [(k, v) for k, v in QUESTION.items()] + [("", ""), ("verdict", "meaning")] + [(k, v) for k, v in OPTIONS.items()]):
        op.append(row)
    for row in op.iter_rows():
        for c in row:
            c.alignment, c.font = top, bold if c.value in ("kind", "question", "verdict", "meaning") else plain
    if path.exists():
        raise SystemExit(f"{path.name} exists and is not written again")
    wb.save(path)


def outside_repository(folder: Path) -> Path:
    folder = folder.expanduser().resolve()
    if folder == ROOT or ROOT in folder.parents:
        raise SystemExit("the folder lies inside the repository; the sheet of the rater is kept outside it")
    return folder


def pack(folder: Path) -> None:
    target = folder / ZIP_NAME
    if target.exists():
        raise SystemExit(f"{ZIP_NAME} exists and is not written again")
    missing = [n for n in PACK if not (folder / n).exists()]
    if missing:
        raise SystemExit("missing in the folder: " + ", ".join(missing))
    with open(folder / "sheet.csv", encoding="utf-8-sig", newline="") as f:
        if any((r.get("verdict") or "").strip() for r in csv.DictReader(f)):
            raise SystemExit("sheet.csv holds verdicts; the package is made from the empty sheet")
    from openpyxl import load_workbook
    ws = load_workbook(folder / "sheet.xlsx", read_only=True)["items"]
    col = FIELDS.index("verdict")
    if any(row[col] not in (None, "") for row in ws.iter_rows(min_row=2, values_only=True)):
        raise SystemExit("sheet.xlsx holds verdicts; the package is made from the empty sheet")
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED) as z:
        for n in PACK:
            z.write(folder / n, f"{ZIP_NAME[:-4]}/{n}")
    print(f"wrote {ZIP_NAME} with " + ", ".join(PACK))


def main() -> None:
    ap = argparse.ArgumentParser(description="Sheet for the check by the second rater. Never writes over an existing sheet.")
    ap.add_argument("--out", type=Path, help="folder outside the repository")
    ap.add_argument("--count", action="store_true", help="print the size of the material and write nothing")
    ap.add_argument("--pack", action="store_true", help="zip GUIDE.md, sheet.csv and sheet.xlsx of the folder")
    a = ap.parse_args()
    if a.count:
        print(count(build()))
        return
    if a.out is None:
        ap.error("give --out <folder>, or --count")
    folder = outside_repository(a.out)
    if a.pack:
        pack(folder)
        return
    existing = [n for n in ("sheet.csv", "sheet.xlsx") if (folder / n).exists()]
    if existing:
        raise SystemExit(", ".join(existing) + f" exist in {folder.name} and are not written again")
    rows = build()
    folder.mkdir(parents=True, exist_ok=True)
    write_csv(rows, folder / "sheet.csv")
    write_xlsx(rows, folder / "sheet.xlsx")
    print(count(rows))
    print(f"wrote sheet.csv and sheet.xlsx in {folder.name} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
