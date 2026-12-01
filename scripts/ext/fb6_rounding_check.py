#!/usr/bin/env python3
"""Check that one rounding rule reproduces every printed value of the numerical audit.

The rule is the one of scripts/ext/fb6_rounding.py: a value is computed unrounded and rounded once, in
decimal arithmetic, with halves rounded away from zero. Two other rules were in use or were named in
the records: rounding halves to the even digit, and the format rule of Python, which rounds the binary
value of a float. This script finds every audited value for which the three rules give different
digits, and every value whose stored source ends in 5 one place below the printed precision. For each
of them it computes the exact value as a ratio of whole numbers from the task-level and program-level
tables, and reports whether the value is a real tie and what the rule prints.

Reads   reports/r3_fb5/audit_claims.csv, audit_result.csv        (claims, rules, printed and source values)
        reports/r3/r3_cells.csv                                    (counts behind two shares of the category table)
        reports/r3_fb5/quality_corrected.csv                       (program-level values behind seven quartiles)
        reports/r3_fb5/correctness_c1_first_place_ties.csv, correctness_c1_first_place_ties_summary.csv
        configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json
Writes  reports/r3_fb6/rounding_check.csv       one row per value for which the rules differ or the source ends in 5
        reports/r3_fb6/rounding_summary.csv     counts

The exit code is 1 if a printed value differs from what the rule prints from the exact value.

    .venv/bin/python scripts/ext/fb6_rounding_check.py

This check was specified after the results of the study were known.
It uses no random numbers.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb6_rounding import fmt, round_half_away  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FB5 = ROOT / "reports" / "r3_fb5"
OUT = ROOT / "reports" / "r3_fb6"
DRAWS = 2000            # draws behind the first-place shares (reports/r3_fb5/correctness_c1_first_place_ties.csv)
COMMON = 52             # tasks that every panel model passed in all five repetitions under the standard prompt
MEASURE_COL = {"logical lines": "lloc", "mean complexity": "cc_mean"}
QUARTILE = {"first_quartile": Fraction(1, 4), "median": Fraction(1, 2), "third_quartile": Fraction(3, 4)}


def read(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def source_decimal(text: str, rule: str) -> Decimal:
    """The stored source after the prefixes of the rule (as in fb5_audit.py)."""
    v = Decimal(text.strip())
    for step in rule.split("|")[:-1]:
        v = {"x100": v * 100, "x0.01": v / 100, "neg": -v, "abs": abs(v)}[step]
    return v


def selector(text: str) -> dict:
    return dict(part.split("=", 1) for part in text.split(";"))


# ---------------------------------------------------------------- exact values

class Exact:
    """Exact values of the candidates, as fractions, from the task-level and program-level tables."""

    def __init__(self) -> None:
        models = json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
        self.panel = [m["slug"] for m in models if m["arm"] == "panel"]
        self.cells = [r for r in read(ROOT / "reports" / "r3" / "r3_cells.csv") if r["arm"] == "panel" and r["prompt"] == "std"]
        self._common = None
        self._quality = None

    def category_share(self, sel: dict) -> tuple[Fraction, str]:
        rows = [r for r in self.cells if r["task_set"] == sel["task_set"] and r["category"] == sel["category"]
                and (sel["tier"] == "all" or r["group"] == sel["tier"])]
        k = sum(int(r["final_hidden_pass"]) for r in rows)
        return Fraction(100 * k, len(rows)), f"{k} of {len(rows)} cells in reports/r3/r3_cells.csv"

    def common_tasks(self) -> list[str]:
        if self._common is None:
            n = {}
            for r in self.cells:
                n[(r["model"], r["task"])] = n.get((r["model"], r["task"]), 0) + int(r["final_hidden_pass"])
            tasks = sorted({r["task"] for r in self.cells})
            self._common = [t for t in tasks if all(n[(m, t)] == 5 for m in self.panel)]
            if len(self._common) != COMMON:
                raise SystemExit(f"{len(self._common)} common tasks, expected {COMMON}")
        return self._common

    def quartile(self, sel: dict, column: str) -> tuple[Fraction, str]:
        """Quartile of the per-task values of one model on the common tasks, by linear interpolation between order
        statistics (the default of numpy.percentile). The value of a task is the mean over its five programs."""
        if self._quality is None:
            keep = set(self.common_tasks())
            self._quality = [r for r in read(FB5 / "quality_corrected.csv")
                             if r["prompt"] == "std" and r["final_hidden_pass"] == "1" and r["task"] in keep and r["model"] in self.panel]
        col = MEASURE_COL[sel["measure"]]
        per_task: dict[str, list[Fraction]] = {}
        for r in self._quality:
            if r["model"] != sel["model"]:
                continue
            if col == "cc_mean":
                # the table stores the mean over the blocks of a program with four decimals; the exact mean is a whole
                # number divided by the number of blocks
                blocks = int(r["cc_blocks"])
                total = round(Decimal(r["cc_mean"]) * blocks)
                if abs(Decimal(total) / blocks - Decimal(r["cc_mean"])) > Decimal("0.00006"):
                    raise SystemExit(f"cc_mean of {r['run']} {r['task']} is not a ratio of whole numbers")
                v = Fraction(total, blocks)
            else:
                v = Fraction(int(r[col]))
            per_task.setdefault(r["task"], []).append(v)
        if len(per_task) != COMMON or any(len(v) != 5 for v in per_task.values()):
            raise SystemExit(f"{sel['model']}: the common tasks do not hold five values each")
        x = sorted(sum(v, Fraction(0)) / 5 for v in per_task.values())
        pos = QUARTILE[column] * (len(x) - 1)
        lo = pos.numerator // pos.denominator
        val = x[lo] + (pos - lo) * (x[min(lo + 1, len(x) - 1)] - x[lo])
        return val, f"{column} of {len(x)} task values (means of five programs) in reports/r3_fb5/quality_corrected.csv, column {col}"

    def draws_share(self, source_text: str) -> tuple[Fraction, str]:
        """A share of the 2,000 draws is a whole number of draws divided by 2,000."""
        m = re.match(r"^(\d+) \(([\d.]+)%\)$", source_text.strip())
        if m:
            k = int(m.group(1))
            if Fraction(100 * k, DRAWS) != Fraction(Decimal(m.group(2))):
                raise SystemExit("count and share of the draws disagree")
        else:
            f = Fraction(Decimal(source_text.strip())) * DRAWS / 100
            if f.denominator != 1:
                raise SystemExit(f"{source_text} is not a whole number of {DRAWS} draws")
            k = int(f)
        return Fraction(100 * k, DRAWS), f"{k} of {DRAWS} draws"


def exact_value(E: Exact, claim: dict, source_text: str) -> tuple[Fraction | None, str]:
    f, col = claim["source_file"], claim["source_column"]
    if f.endswith("audit_table13.csv"):
        return E.category_share(selector(claim["source_select"]))
    if f.endswith("quality_models_common.csv") and col in QUARTILE:
        sel = selector(claim["source_select"])
        if sel.get("measurement") == "new" and sel.get("common_tasks") == str(COMMON) and sel.get("measure") in MEASURE_COL:
            return E.quartile(sel, col)
    if f.endswith("correctness_c1_first_place_ties.csv") and col == "alone_first_pct_2000":
        return E.draws_share(source_text)
    if f.endswith("correctness_c1_first_place_ties_summary.csv"):
        return E.draws_share(source_text)
    return None, ""


# ---------------------------------------------------------------- main

def main() -> None:
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    need = [FB5 / "audit_claims.csv", FB5 / "audit_result.csv", FB5 / "quality_corrected.csv", ROOT / "reports" / "r3" / "r3_cells.csv"]
    gone = [str(p.relative_to(ROOT)) for p in need if not p.is_file()]
    if gone:
        raise SystemExit("fb6_rounding_check.py: input files are missing, nothing was written: " + ", ".join(gone))
    claims = {r["claim_id"]: r for r in read(FB5 / "audit_claims.csv")}
    results = read(FB5 / "audit_result.csv")
    E = Exact()
    rows, n_round, n_settled = [], 0, 0
    for r in results:
        c = claims[r["claim_id"]]
        m = re.match(r"^(round|p)\((\d+)\)$", c["rule"].split("|")[-1])
        if not m or r["match"] != "yes" or "printed as an upper limit" in r["note"]:
            continue
        n = int(m.group(2))
        try:
            src = source_decimal(r["source"], c["rule"])
        except (InvalidOperation, ValueError):
            src = None                                   # the source is text with the value inside, see exact_value
        n_round += 1
        printed = r["printed"].replace(",", "").replace("+", "").strip()
        if src is not None:
            away = format(round_half_away(src, n), "f")
            even = format(src.quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_EVEN), "f")
            binary = f"{float(src):.{n}f}"
        else:
            away = even = binary = ""
        ends5 = "source is stored rounded and ends in 5" in r["note"]
        if "settled by the second source" in r["note"]:
            n_settled += 1                               # an unrounded second source of the audit already settles the digit
            continue
        if away == even == binary and not ends5 and src is not None:
            continue
        ex, how = exact_value(E, c, r["source"])
        if ex is None:
            rows.append([r["claim_id"], c["scope"], r["printed"], r["source"], away, even, binary, "", "", "", "", "", "no exact source in this script"])
            continue
        scaled = ex * 10 ** n
        tie = (2 * scaled).denominator == 1 and scaled.denominator != 1
        rule = fmt(ex, n)
        rows.append([r["claim_id"], c["scope"], r["printed"], r["source"], away, even, binary, ex.numerator, ex.denominator,
                     format(Decimal(ex.numerator) / Decimal(ex.denominator), "f"), "yes" if tie else "no", rule,
                     "yes" if Decimal(rule) == Decimal(printed) else "NO", how])
    head = ["claim_id", "scope", "printed", "stored_source", "half_away_from_zero_on_stored_source", "half_to_even_on_stored_source",
            "python_format_on_stored_source", "exact_numerator", "exact_denominator", "exact_value", "exact_tie",
            "rule_on_exact_value", "printed_equals_rule", "exact_value_from"]
    rows = [r + [""] * (len(head) - len(r)) for r in rows]
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "rounding_check.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    bad = [r for r in rows if r[12] != "yes"]
    summary = [["audited values with a rounding rule and a match", n_round],
               ["of them: stored source ends in 5 and an unrounded second source of the audit settles the digit", n_settled],
               ["values listed in rounding_check.csv (the three rules differ on the stored source, or the stored source ends in 5 without a second source)", len(rows)],
               ["of them: exact value is a tie at the printed precision", sum(1 for r in rows if r[10] == "yes")],
               ["of them: half to even on the stored source would print another digit", sum(1 for r in rows if r[4] != r[5])],
               ["of them: the format rule of Python on the stored source would print another digit", sum(1 for r in rows if r[4] != r[6])],
               ["of them: printed value equals the rule applied to the exact value", sum(1 for r in rows if r[12] == "yes")],
               ["printed values that the rule does not reproduce", len(bad)]]
    with open(OUT / "rounding_summary.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["quantity", "value"])
        w.writerows(summary)
    for q, v in summary:
        print(f"{v:>6}  {q}")
    for r in rows:
        print(" | ".join(str(x) for x in r[:13]))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
