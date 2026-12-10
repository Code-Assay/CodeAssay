#!/usr/bin/env python3
"""Compare every plotted value of the seven figures that show data with the table cell or output file it stands for.

The figure code (`scripts/ext/make_figures.py --data reports/r3_fb6`) writes one file per figure with the
values it hands to the drawing calls (`figdata_<name>.csv`). This script reads these files and compares

  each plotted value   with the value of the table cell that prints the same quantity. The cell is named by
                       its claim in reports/r3_fb5/audit_claims.csv, and the comparison uses the source file,
                       the selection, the column and the rounding rule of that claim. Two things are compared:
                       the plotted value with the source value of the claim (equal as numbers), and the
                       plotted value, rounded once under the rule of scripts/ext/fb6_rounding.py, with the
                       value that the claims file records as printed in the table;
  where no table       with a second computation from the task-level table reports/r3/r3_cells.csv
  prints the value     (fig:categories, cells of the heat map; fig:difficulty, bars), as exact ratios of counts.

The figures are named by their LaTeX labels. The numbers are those of the final text: 4 to 7 in the article and
S1 to S3 in the online supplement (reports/r3_fb6/TABLES_AND_FIGURES.md).

Figure  label            compared with
  S1    fig:categories   each of the 380 cells with r3_cells.csv; the mean over the models of a tier and over
                         all 19 models with the 80 cells of tab:catresults (the table gives categories by tier,
                         the figure gives categories by model, so they share these means)
  4     fig:prompt       difference and both interval limits with tab:correctness
  5     fig:stability    the three segments with tab:reliability
  S2    fig:bridge       conference run, mean, lowest and highest run with tab:bridge
  6     fig:difficulty   bar heights and counts with reports/r3_fb5/fig8_difficulty_bins.csv and with a count
                         from r3_cells.csv (the name of that file keeps the figure number of an earlier text)
  S3    fig:v1v2         both points with tab:correctness
  7     fig:crossbench   the three pass rates with tab:crossbench

Reads   reports/r3_fb6/figdata_*.csv, reports/r3_fb5/audit_claims.csv and the source files named there,
        reports/r3/r3_cells.csv, reports/r3_fb5/fig8_difficulty_bins.csv
Writes  reports/r3_fb6/figure_check.csv           one row per comparison
        reports/r3_fb6/figure_check_summary.csv   one row per figure and kind of comparison

The exit code is 1 if a value differs, if a plotted value has no comparison, or if a figure has another number
of plotted values than expected. This check was specified after the results of the study were known.
It computes no result of the article.

    .venv/bin/python scripts/ext/fb6_figure_check.py        (about 2 seconds)
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb5_audit import compare, parse_printed, source_value  # noqa: E402
from fb6_rounding import round_half_away  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "r3_fb6"
FB5 = ROOT / "reports" / "r3_fb5"
CELLS = ROOT / "reports" / "r3" / "r3_cells.csv"
BINS = FB5 / "fig8_difficulty_bins.csv"
FIGURES = {"categories": ("fig:categories", 380), "prompt": ("fig:prompt", 78), "stability": ("fig:stability", 78),
           "bridge": ("fig:bridge", 56), "difficulty": ("fig:difficulty", 40), "v1v2": ("fig:v1v2", 38),
           "crossbench": ("fig:crossbench", 76)}
CATS = ["ADS", "SPT", "DPS", "FIO", "WNT", "CCA", "CAT", "DBS", "TCQ", "ODP"]
TOL = Decimal("0.000001")     # for a mean of plotted values against a source that is stored with eight decimals


def read(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def claim_of(short: str, r: dict[str, str]) -> str:
    """Claim of the table cell that prints the plotted value."""
    m, q, s = r["item"], r["quantity"], r["series"]
    if short == "prompt":
        return f"t11.{m}." + {"difference in points": "diff", "lower limit of the interval": "ci_low", "upper limit of the interval": "ci_high"}[q]
    if short == "stability":
        return f"t15.{m}." + {"Pass in all five runs": "pass_all5", "Mixed outcome": "mixed", "Fail in all five runs": "fail_all5"}[s]
    if short == "bridge":
        p = {"Standard prompt": "std", "Secure prompt": "sec"}[s]
        return f"t17.{m}.{p}." + {"conference run, tasks passed": "conf", "rerun, mean of five runs": "mean", "rerun, lowest run": "min", "rerun, highest run": "max"}[q]
    if short == "v1v2":
        return f"t11.{m}." + {"v1 tasks": "v1", "v2 tasks": "v2"}[s]
    if short == "crossbench":
        return f"t19.{m}." + ("CodeAssay_final_%" if q.startswith("CodeAssay") else s + "_%")
    raise KeyError(short)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.parse_args()
    data = {short: OUT / f"figdata_{short}.csv" for short in FIGURES}
    missing = [str(p.relative_to(ROOT)) for p in list(data.values()) + [FB5 / "audit_claims.csv", CELLS, BINS] if not p.is_file()]
    if missing:
        raise SystemExit("fb6_figure_check.py: input files are missing, nothing was written: " + ", ".join(missing)
                         + ". The files figdata_*.csv are written by make_figures.py --data reports/r3_fb6.")
    claims = {c["claim_id"]: c for c in read(FB5 / "audit_claims.csv")}
    out, problems = [], []

    def add(short, r, kind, with_what, source, printed, as_printed, ok, note=""):
        out.append([FIGURES[short][0], r["series"], r["item"], r["quantity"], r["value"], kind, with_what, source, printed, as_printed, "yes" if ok else "NO", note])
        if not ok:
            problems.append(f"{FIGURES[short][0]} {r['series']} {r['item']} {r['quantity']}: plotted {r['value']}, {with_what} gives {source} (printed {printed})")

    def against_claim(short, r, cid, value=None, tol=Decimal(0), label=None):
        """Compare a plotted value (or a mean of plotted values) with the source and the printed value of a claim."""
        if cid not in claims:
            problems.append(f"{FIGURES[short][0]}: no claim {cid} in the claims file")
            return
        c = claims[cid]
        v = Decimal(r["value"]) if value is None else value
        sv, _text, _row = source_value(c["source_file"], c["source_select"], c["source_column"])
        pv, nd, less = parse_printed(c["printed"])
        _ok, _shown, _note = compare(pv, nd, less, sv, _text, c["rule"])
        for step in c["rule"].split("|")[:-1]:          # the prefixes of the rule, applied to the source as the audit applies them
            sv = {"x100": sv * 100, "x0.01": sv / 100, "neg": -sv, "abs": abs(sv)}[step]
        shown = round_half_away(v, nd)
        same_print, note = shown == round_half_away(pv, nd), ""
        if not same_print and abs(v - sv) <= tol and c["check_file"]:
            # The file that the figure reads stores this value rounded, with a last digit of 5 one place below the
            # printed precision. The table cell follows the unrounded second source of the claim, as in the audit.
            cv, _t, _r = source_value(c["check_file"], c["check_select"], c["check_column"])
            stored = Decimal(1).scaleb(_text.strip().lstrip("+-")[::-1].find(".") * -1) if "." in _text else Decimal(1)
            if round_half_away(cv, nd) == round_half_away(pv, nd) and abs(cv - sv) <= stored / 2:
                same_print = True
                note = (f"the plotted value is stored with {max(0, -stored.as_tuple().exponent)} decimals and ends in 5; the unrounded second source "
                        f"{c['check_file']} ({c['check_column']}) holds {_t} and prints as the table")
        ok = abs(v - sv) <= tol and same_print
        add(short, r if label is None else dict(r, **label), "table cell", f"{c['scope']}, claim {cid}, {c['source_file']} ({c['source_select']}; {c['source_column']})",
            format(sv.normalize(), "f") if sv == sv.to_integral_value() else str(sv), c["printed"], str(shown), ok, note)

    # counts of the task-level table: panel models, standard prompt
    passes, n = defaultdict(int), defaultdict(int)          # (model, task set, category) -> passed cells, cells
    task_pass, task_set, tier = defaultdict(int), {}, {}
    with open(CELLS, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["arm"] == "panel" and r["prompt"] == "std":
                k = (r["model"], r["task_set"], r["category"])
                passes[k] += int(r["final_hidden_pass"])
                n[k] += 1
                task_pass[r["task"]] += int(r["final_hidden_pass"])
                task_set[r["task"]] = r["task_set"]
                tier[r["model"]] = r["group"]

    for short, (label, expected) in FIGURES.items():
        rows = read(data[short])
        if len(rows) != expected:
            problems.append(f"{label}: {len(rows)} plotted values, expected {expected}")
        if short == "categories":
            cell = {}
            for r in rows:
                cat = r["quantity"].rsplit(" ", 1)[1]
                k = (r["item"], r["series"], cat)
                exact = Fraction(100 * passes[k], n[k]) if n.get(k) else None
                cell[k] = Decimal(r["value"])
                ok = exact is not None and abs(Fraction(r["value"]) - exact) < Fraction(1, 10 ** 9)   # a float mean differs from the exact ratio in its last digit
                add(short, r, "second computation", f"reports/r3/r3_cells.csv, {passes[k]} of {n[k]} cells passed", f"{float(exact)!r}" if exact is not None else "", "", "", ok)
            for ts in ("v1", "v2"):
                for cat in CATS:
                    for t in ("large", "medium", "small", "all"):
                        ms = sorted(m for m in tier if t in ("all", tier[m]))
                        # the mean of the plotted floats, at eight decimals, the precision of the source of the table
                        mean = round_half_away(sum(cell[(m, ts, cat)] for m in ms) / Decimal(len(ms)), 8)
                        against_claim(short, {"series": ts, "item": f"mean of the {len(ms)} models of the tier {t}" if t != "all" else "mean of the 19 models",
                                              "quantity": f"pass rate in percent, category {cat}", "value": str(mean)}, f"t13.{cat}.{ts}.{t}", value=mean, tol=TOL)
        elif short == "difficulty":
            bins = {(b["task_set"], f"{b['lower_limit_pct']} to {b['upper_limit_pct']}"): b for b in read(BINS)}
            count = Counter()
            for task, k in task_pass.items():               # bin b holds 10b <= pass rate < 10(b + 1), the last bin also holds 100%
                b = min((10 * k) // 95, 9)
                count[(task_set[task], f"{10 * b} to {10 * b + 10}")] += 1
            size = Counter(task_set.values())
            for r in rows:
                b = bins[(r["series"], r["item"])]
                c = count[(r["series"], r["item"])]
                if r["quantity"].startswith("tasks"):
                    add(short, r, "output file", "reports/r3_fb5/fig8_difficulty_bins.csv, count", b["count"], "", "", int(r["value"]) == int(b["count"]))
                    add(short, r, "second computation", "reports/r3/r3_cells.csv, tasks by passed cells of 95", str(c), "", "", int(r["value"]) == c)
                else:
                    add(short, r, "output file", "reports/r3_fb5/fig8_difficulty_bins.csv, percent_of_set", b["percent_of_set"], "", "", Decimal(r["value"]) == Decimal(b["percent_of_set"]))
                    exact = round_half_away(Fraction(100 * c, size[r["series"]]), 4)
                    add(short, r, "second computation", f"reports/r3/r3_cells.csv, {c} of {size[r['series']]} tasks, four decimals", str(exact), "", "", Decimal(r["value"]) == exact)
        else:
            for r in rows:
                against_claim(short, r, claim_of(short, r))

    head = ["figure", "series", "item", "quantity", "plotted_value", "kind_of_comparison", "compared_with", "value_there", "printed_in_the_table",
            "plotted_value_as_printed", "equal", "note"]
    with open(OUT / "figure_check.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(out)
    summ = defaultdict(Counter)
    for row in out:
        summ[(row[0], row[5])][row[10]] += 1
    with open(OUT / "figure_check_summary.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["figure", "plotted_values", "kind_of_comparison", "comparisons", "equal", "not_equal"])
        for short, (label, _e) in FIGURES.items():
            for (lab, kind), c in summ.items():
                if lab == label:
                    w.writerow([label, len(read(data[short])), kind, sum(c.values()), c.get("yes", 0), c.get("NO", 0)])
    not_equal = sum(1 for r in out if r[10] != "yes")
    print(f"{len(out)} comparisons for {sum(len(read(p)) for p in data.values())} plotted values of {len(FIGURES)} figures, not equal: "
          f"{not_equal}, other problems: {len(problems) - not_equal}")
    for p in problems[:20]:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
