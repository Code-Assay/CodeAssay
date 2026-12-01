#!/usr/bin/env python3
"""Derived values that the article quotes.

Run from the worktree root:  .venv/bin/python scripts/ext/fb4_numbers.py
Reads tracked files only and writes reports/r3_fb4/NUMBERS.md.

1. Mutation scores of the v2 tasks under a third counting choice: suspicious mutants, stored survivors
   whose test command ends without a verdict, and stored survivors that fail a test in the rerun are all
   counted as detected. The first two counts are in reports/r3_fb3/mutation_scores.csv. The third count
   (14 for the hidden suites, 9 for the full suites) is in reports/r3_fb3/mutation.md, section 1.5, and is
   read from that file here.
2. Agreement of the two classifications of the sample of 100 surviving mutants, by class
   (reports/r3_fb3/mutant_sample/reader1_classes.json and reader2_classes.json).
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FB3 = ROOT / "reports" / "r3_fb3"
OUT = ROOT / "reports" / "r3_fb4"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = {(r["task_set"], r["suite"]): r for r in csv.DictReader(open(FB3 / "mutation_scores.csv", encoding="utf-8"))}
    text = (FB3 / "mutation.md").read_text(encoding="utf-8")
    m = re.search(r"Exit code 1 on rerun .*?: (\d+) for the hidden suites and (\d+) for the full suites", text)
    assert m, "count of survivors that fail a test in the rerun not found"
    rerun = {"hidden": int(m.group(1)), "full": int(m.group(2))}
    L = ["# Derived values that the article quotes", "",
         "Written by `scripts/ext/fb4_numbers.py` from tracked files.", "",
         "## Mutation scores of the v2 tasks under a third counting choice", "",
         "| Suite | Total | Detected as reported | Suspicious | Stored survivors without a verdict | Stored survivors that fail a test in the rerun | Detected under this choice | Score |",
         "|---|---|---|---|---|---|---|---|"]
    for suite in ("hidden", "full"):
        r = rows[("v2", suite)]
        tot, det, sus = int(r["total"]), int(r["detected_as_reported"]), int(r["suspicious"])
        nov = int(r["stored_survivors_with_runner_exit_code_other_than_0_and_1"])
        d = det + sus + nov + rerun[suite]
        L.append(f"| {suite} | {tot} | {det} | {sus} | {nov} | {rerun[suite]} | {d} | {d / tot:.4f} |")
    a = {x["id"]: x["class"] for x in json.load(open(FB3 / "mutant_sample" / "reader1_classes.json", encoding="utf-8"))}
    b = {x["id"]: x["class"] for x in json.load(open(FB3 / "mutant_sample" / "reader2_classes.json", encoding="utf-8"))}
    assert len(a) == 100 and a.keys() == b.keys()
    pairs = Counter((a[k], b[k]) for k in a)
    same = sum(v for (x, y), v in pairs.items() if x == y)
    s_both = pairs[("S", "S")]
    s_any = sum(v for (x, y), v in pairs.items() if "S" in (x, y))
    rest = 100 - s_any
    rest_same = sum(v for (x, y), v in pairs.items() if x == y and x != "S")
    L += ["", "## The two classifications of the sample of 100 surviving mutants", "",
          f"Pairs of classes (first, second): {dict(sorted(pairs.items()))}.", "",
          f"Same class in both: {same} of 100. Class S (stated behavior) in both: {s_both}; class S in at least one: {s_any}.",
          f"Mutants outside class S in both: {rest}, of which the two classifications agree for {rest_same}."]
    (OUT / "NUMBERS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
