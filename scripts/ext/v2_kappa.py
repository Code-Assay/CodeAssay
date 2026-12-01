#!/usr/bin/env python3
"""Two-sided agreement between rater A (author) and second rater (blind) on v2 tasks.

Reads the two workbooks in audit/v2/rater_sheets/, computes Cohen's kappa on
category_assigned (10 codes) and raw agreement plus kappa on each rubric column
(accept/revise/reject collapsed to accept vs not). Writes reports/v2/agreement.md.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.v2_common import AUDIT, REPORTS  # noqa: E402


def kappa(a: list, b: list) -> float | None:
    n = len(a)
    if n == 0:
        return None
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def read(path: Path) -> dict:
    ws = load_workbook(path)["Ratings"]
    head = [c.value for c in ws[1]]
    rows = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0]:
            row = dict(zip(head, r))
            # ratings and category codes are compared case-insensitively and without padding
            for k in ("solution_correct", "description_clear", "tests_adequate", "realistic", "discriminative", "category_assigned"):
                if row.get(k) is not None:
                    row[k] = str(row[k]).strip().upper() if k == "category_assigned" else str(row[k]).strip().lower()
            rows[r[0]] = row
    return rows


def main() -> None:
    a = read(AUDIT / "rater_sheets" / "CodeAssay_v2_rater_A_author.xlsx")
    b = read(AUDIT / "rater_sheets" / "CodeAssay_v2_second_rater_blind.xlsx")
    ids = [t for t in a if t in b and b[t].get("category_assigned")]
    lines = [f"# v2 rater agreement ({len(ids)} tasks rated by both)", ""]
    ka = kappa([a[t]["category_assigned"] for t in ids], [b[t]["category_assigned"] for t in ids])
    agree = sum(1 for t in ids if a[t]["category_assigned"] == b[t]["category_assigned"])
    lines.append(f"- category: raw agreement {agree}/{len(ids)}, Cohen's kappa {ka}")
    for col in ("solution_correct", "description_clear", "tests_adequate", "realistic", "discriminative"):
        xa = [(a[t].get(col) == "accept") for t in ids]
        xb = [(b[t].get(col) == "accept") for t in ids]
        nb = Counter(b[t].get(col) for t in ids)
        lines.append(f"- {col}: raw agreement {sum(1 for x, y in zip(xa, xb) if x == y)}/{len(ids)}, kappa {kappa(xa, xb)}; second rater: accept {nb.get('accept', 0)}, revise {nb.get('revise', 0)}, reject {nb.get('reject', 0)}")
    lines.append("")
    lines.append("| task | A category | B category | B flags | B notes |")
    lines.append("|---|---|---|---|---|")
    for t in ids:
        flags = [c for c in ("solution_correct", "description_clear", "tests_adequate", "realistic", "discriminative") if b[t].get(c) != "accept"]
        lines.append(f"| {t} | {a[t]['category_assigned']} | {b[t]['category_assigned']} | {', '.join(flags)} | {str(b[t].get('notes') or '').replace('|', '/')} |")
    REPORTS.mkdir(parents=True, exist_ok=True)
    out = REPORTS / "agreement.md"
    extra = ""
    if out.exists():
        # keep hand-written sections (for example the adjudication summary) between the
        # agreement lines and the per-task table
        text = out.read_text(encoding="utf-8")
        start, end = text.find("\n## "), text.find("\n| task |")
        if 0 <= start < end:
            extra = text[start:end].rstrip("\n") + "\n"
    head = lines[:lines.index("")+1] if "" in lines else lines
    body_start = next(i for i, l in enumerate(lines) if l.startswith("| task |"))
    out.write_text("\n".join(lines[:body_start]).rstrip("\n") + "\n" + extra + "\n" + "\n".join(lines[body_start:]) + "\n", encoding="utf-8")
    print("\n".join(lines[:8]))


if __name__ == "__main__":
    main()
