#!/usr/bin/env python3
"""Share of string-only survivors in the final mutation run (reports/v2/mutation_final/).

Uses the classification rule of v2_survivors.py: a survivor is string-only when its removed and
added lines differ only inside string literals. Mutants are not applied again, so the class
"detected on re-run" of the construction phase is not separated here. Reads the survivor diffs,
writes reports/v2/mutation_final/survivors.md and changes nothing else.

    .venv/bin/python scripts/ext/v2_survivors_final.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.v2_common import ROOT  # noqa: E402
from ext.v2_survivors import classify  # noqa: E402

OUT = ROOT / "reports" / "v2" / "mutation_final"


def main() -> None:
    summ = list(csv.DictReader(open(OUT / "summary.csv", encoding="utf-8")))
    md = ["# Survivors of the final mutation run, by class", "",
          "| suite | mutants | survived (summary.csv) | survivor diffs | string-only | code | string-only share |",
          "|---|---|---|---|---|---|---|"]
    for suite in ("tests_hidden", "tests"):
        rows = [r for r in summ if r["suite"] == suite]
        total = sum(int(r["total"]) for r in rows)
        surv = sum(int(r["survived"]) for r in rows)
        n = {"string": 0, "code": 0}
        for f in sorted((OUT / "mutants").glob(f"*_{suite}.md")):
            for b in re.split(r"\n## mutant ", f.read_text(encoding="utf-8"))[1:]:
                rest = b.partition("\n")[2]
                diff = rest.split("```diff", 1)[1].split("```", 1)[0] if "```diff" in rest else rest
                n[classify(diff)] += 1
        k = n["string"] + n["code"]
        md.append(f"| {suite} | {total} | {surv} | {k} | {n['string']} | {n['code']} | {100 * n['string'] / k:.1f}% |")
    (OUT / "survivors.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
