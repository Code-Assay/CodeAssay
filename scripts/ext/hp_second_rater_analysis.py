#!/usr/bin/env python3
"""Analysis of the check of added tests and rules by the second rater (H+).

Specification: reports/r3_hplus/SPEC.md, section 3, item 11. Run from the worktree root:
    .venv/bin/python scripts/ext/hp_second_rater_analysis.py --sheet <returned sheet> [--out <folder>]

The returned sheet (sheet.csv or sheet.xlsx, filled in by the rater) is read from the path given on the
command line. It is kept outside the repository, and this script does not copy it. Without --out the
results go to reports/r3_hplus/second_rater. Runs no test and no program.

Reads, besides the sheet: reports/r3_hplus/second_rater/sample.csv, the stored results per program
(container_tests_hidden.csv, container_hplus.csv), test_lists.csv, the readings (second_reading,
second_reading_round2, second_reading_screen), fixes, author_check/sheet.csv, hplus_rates.csv, and the stored
grades of the 260 primary runs (scripts/ext/fb3_protocol_load.py).

Writes
    result.md              the four results
    result_groups.csv      (a) verdicts per group, share of flagged items, Wilson 95% interval
    result_reversals.csv   (b) reversal cases that rest only on flagged tests, in the sample and extrapolated
    result_rates.csv       (c) pass rates of the panel models under H+ with the flagged sampled tests ignored
    result_agreement.csv   (d) verdicts of the rater against the earlier verdicts
    result_flagged.csv     only with --name-flagged: the flagged items by name, without the comments

Terms
    flagged         an item with the verdict not_stated or unclear. Every result is also given for the
                    verdict not_stated alone.
    reversal case   a distinct stored final program that passes the hidden suite in the container and fails
                    the added tests of its task
An item without a verdict stops the analysis unless --allow-missing is given. Such an item is then counted as
not rated: it is left out of the shares of (a) and (d), and in (b) and (c) its test is not ignored.

Weights of (b). A test of G1 is in the sample with certainty. A test of G2 is in the sample with the
probability n/N, with n the size of G2 and N the number of reversal tests outside G1. For a reversal case
with m failed tests outside G1, the probability that all of them are in the sample is
    p(m) = (n/N) * ((n-1)/(N-1)) * ... * ((n-m+1)/(N-m+1)),   p(0) = 1.
Estimate: the sum of 1/p(m) over the cases whose failed tests are all flagged sampled tests.
Lower value: the same sum over the cases with one failed added test only (weights 1 and N/n).
Upper value: the sum over the flagged sampled tests of w * a, with w = 1 for a test of G1 and N/n for a
test of G2, and a = the sum of 1/k over the reversal cases that fail the test (k = number of failed added
tests of the case).
A reversal case without a result per test stays in the denominator and never counts as resting on flagged
tests.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext import fb3_protocol_load as L  # noqa: E402
from ext import hp_stats as S  # noqa: E402
from ext.hp_second_rater_sample import DEST, N_G2, read_csv, reversal_cases, strata  # noqa: E402
from ext.hp_second_rater_sheet import VERDICTS, build, norm  # noqa: E402

OUT = S.OUT
GROUPS = ["G1", "G2", "G3", "G4"]
READINGS = ["second_reading", "second_reading_round2", "second_reading_screen"]
KINDS = {"flagged": {"not_stated", "unclear"}, "not_stated": {"not_stated"}}
LABEL = {"flagged": "not_stated or unclear", "not_stated": "not_stated alone"}


# ---------------------------------------------------------------- the returned sheet

def read_sheet(path: Path) -> list[dict]:
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook
        ws = load_workbook(path, read_only=True, data_only=True).worksheets[0]
        rows = [["" if v is None else str(v) for v in r] for r in ws.iter_rows(values_only=True)]
        rows = [r for r in rows if any(v.strip() for v in r)]
        head = [h.strip() for h in rows[0]]
        return [dict(zip(head, r)) for r in rows[1:]]
    try:
        text = path.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise SystemExit("the csv file is not UTF-8; save it as UTF-8, or give the xlsx file")
    head = text.split("\n", 1)[0]
    delimiter = max(",;\t", key=head.count)
    return [{(k or "").strip(): (v or "") for k, v in r.items()} for r in csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)]


def verdict_of(value: str) -> str:
    return "_".join(value.strip().lower().replace("-", " ").replace("_", " ").split())


def load_verdicts(path: Path, sample: list[dict], allow_missing: bool) -> tuple[dict[str, str], dict]:
    rows = read_sheet(path)
    need = {"item", "verdict"}
    if not rows or not need <= set(rows[0]):
        raise SystemExit("the sheet needs the columns item and verdict")
    ids = [r["item"].strip() for r in rows]
    if sorted(ids) != sorted(s["item"] for s in sample):
        raise SystemExit("the items of the sheet are not the items of sample.csv")
    by_id = {r["item"].strip(): r for r in rows}
    out, bad, changed = {}, [], []
    stored = {r["item"]: r for r in build()}
    for s in sample:
        r = by_id[s["item"]]
        v = verdict_of(r["verdict"])
        if v and v not in VERDICTS:
            bad.append(f"{s['item']}: {r['verdict']!r}")
        out[s["item"]] = v
        for col in ("task", "kind", "description", "test_or_rule"):
            if col in r and norm(r[col]) != norm(stored[s["item"]][col]):
                changed.append(s["item"])
                break
    if bad:
        raise SystemExit("verdicts that are not stated, not_stated or unclear: " + "; ".join(bad))
    missing = [i for i, v in out.items() if not v]
    if missing and not allow_missing:
        raise SystemExit(f"{len(missing)} items have no verdict ({', '.join(missing[:10])}{' ...' if len(missing) > 10 else ''}); "
                         "give --allow-missing to count them as not rated")
    info = {"rows": len(rows), "missing": missing, "changed": changed,
            "comments": sum(1 for r in rows if (r.get("comment") or "").strip()),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    return out, info


# ---------------------------------------------------------------- (a)

def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, center - half), min(1.0, center + half))


def groups_table(sample: list[dict], verdicts: dict[str, str], sizes: dict[str, int]) -> list[dict]:
    rows = []
    for g in GROUPS:
        items = [s for s in sample if s["group"] == g]
        c = Counter(verdicts[s["item"]] for s in items)
        rated = len(items) - c[""]
        row = {"group": g, "kind": "rule" if g == "G4" else "test", "population": sizes[g], "items": len(items), "rated": rated,
               "stated": c["stated"], "not_stated": c["not_stated"], "unclear": c["unclear"]}
        for name, which in KINDS.items():
            k = sum(c[v] for v in which)
            lo, hi = wilson(k, rated)
            row.update({name: k, f"{name}_share": k / rated if rated else float("nan"), f"{name}_wilson_low": lo, f"{name}_wilson_high": hi})
        rows.append(row)
    return rows


def weighted_share(rows: list[dict], name: str) -> float:
    """Share over all added tests: the shares of G1, G2 and G3 weighted by the sizes of their populations."""
    t = [r for r in rows if r["kind"] == "test"]
    return sum(r["population"] * r[f"{name}_share"] for r in t) / sum(r["population"] for r in t)


# ---------------------------------------------------------------- (b)

def weight(m: int, n_sample: int, n_population: int) -> float:
    w = 1.0
    for i in range(m):
        w *= (n_population - i) / (n_sample - i)
    return w


def reversal_estimates(cases: dict, g1: set, g2: set, n_other: int, flagged: set) -> dict:
    """cases: (task, hash) -> names of the failed added tests, or None. g1, g2 and flagged hold (task, test).
    n_other is the number of reversal tests outside G1, from which g2 was drawn."""
    n2 = len(g2)
    only = touch = 0
    estimate = lower = upper = 0.0
    by_m: Counter = Counter()
    for (task, _), names in cases.items():
        if names is None:
            continue
        tests = [(task, n) for n in names]
        hit = [t for t in tests if t in flagged]
        touch += bool(hit)
        for t in hit:
            upper += (1.0 if t in g1 else n_other / n2) / len(tests)
        if len(hit) < len(tests):
            continue
        m = sum(t not in g1 for t in tests)
        only += 1
        by_m[m] += 1
        estimate += weight(m, n2, n_other)
        if len(tests) == 1:
            lower += weight(m, n2, n_other)
    return {"cases": len(cases), "without_result": sum(v is None for v in cases.values()), "only": only, "touch": touch,
            "estimate": estimate, "lower": lower, "upper": upper, "by_m": dict(sorted(by_m.items()))}


# ---------------------------------------------------------------- (c)

def pass_arrays(C: dict, res: dict, leave_out: set, n_tests: Counter) -> tuple[dict, int]:
    """(slug, prompt) -> (5, T) boolean: the program passes the added tests when the tests in leave_out are not
    counted. A program without a result per test stays a failure unless every added test of its task is left
    out. Second value: number of distinct programs that pass the hidden suite, have no result per test, and
    belong to a task with a test in leave_out."""
    hid = S.read_results("container_tests_hidden.csv")
    tasks_out = {t for t, _ in leave_out}
    memo, open_cases = {}, 0
    for (task, h), r in res.items():
        v = S.passes_without(task, r, leave_out, n_tests, {})
        if v is None:
            open_cases += task in tasks_out and hid[(task, h)]["passed"] == "True"
            v = False
        memo[(task, h)] = v
    out = {}
    for c, g in C["G"].items():
        a = np.zeros((5, len(C["tasks"])), dtype=bool)
        for k in range(5):
            for i, t in enumerate(C["tasks"]):
                if g["program_present"][k, i]:
                    a[k, i] = True if n_tests[t] == 0 else memo[(t, g["sha256_final"][k, i])]
        out[c] = a
    return out, open_cases


def rates(C: dict, leave: dict[str, set]) -> tuple[list[dict], dict]:
    res = S.read_results("container_hplus.csv")
    n_tests = Counter(r["task"] for r in read_csv(OUT / "test_lists.csv"))
    ch = S.cell_array(C, S.read_results("container_tests_hidden.csv"))
    panel = [m["slug"] for m in C["models"] if m["arm"] == "panel"]
    v1 = np.array([C["tset"][t] == "v1" for t in C["tasks"]])
    masks = {"all": np.ones(len(v1), dtype=bool), "v1": v1, "v2": ~v1}
    arrays = {"hplus": pass_arrays(C, res, set(), n_tests)}
    for name, tests in leave.items():
        arrays[name] = pass_arrays(C, res, tests, n_tests)
    stored = {(r["model"], r["prompt"]): r for r in read_csv(OUT / "hplus_rates.csv")}
    rows, means = [], {}
    for p in L.PROMPTS:
        for s in panel:
            row = {"model": s, "prompt": p, "hidden": S.rate(ch[(s, p)]), "hplus": S.rate(ch[(s, p)] & arrays["hplus"][0][(s, p)])}
            if f"{row['hidden']:.2f}" != stored[(s, p)]["hidden_all"] or f"{row['hplus']:.2f}" != stored[(s, p)]["hplus_all"]:
                raise SystemExit(f"{s} {p}: the rates computed here differ from hplus_rates.csv")
            for name in leave:
                row[f"hplus_without_{name}"] = S.rate(ch[(s, p)] & arrays[name][0][(s, p)])
                row[f"difference_{name}"] = row[f"hplus_without_{name}"] - row["hplus"]
            rows.append(row)
        for mk_name, mk in masks.items():
            m = {"hidden": float(np.mean([S.rate(ch[(s, p)], mk) for s in panel]))}
            for name in arrays:
                m[name] = float(np.mean([S.rate(ch[(s, p)] & arrays[name][0][(s, p)], mk) for s in panel]))
            means[(p, mk_name)] = m
        m = means[(p, "all")]
        row = {"model": "mean of the 19 panel models", "prompt": p, "hidden": m["hidden"], "hplus": m["hplus"]}
        for name in leave:
            row[f"hplus_without_{name}"] = m[name]
            row[f"difference_{name}"] = m[name] - m["hplus"]
        rows.append(row)
    return rows, {"means": means, "open": {name: arrays[name][1] for name in leave}, "panel": panel}


# ---------------------------------------------------------------- (d)

def earlier_verdicts() -> tuple[dict, dict, set]:
    """Last reading by the readers, check by an author, and the tests narrowed after a flag of a reading."""
    last = {}
    for folder in READINGS:
        for f in sorted((OUT / folder).glob("*.csv")):
            for r in read_csv(f):
                last[(f.stem, r["test"])] = r["verdict"].strip()
    author = {(r["task"], r["test"]): r["verdict"].strip() for r in read_csv(OUT / "author_check" / "sheet.csv")}
    narrowed = set()
    for f in sorted((OUT / "fixes").glob("*.csv")):
        narrowed |= {(r["task"], r["test"]) for r in read_csv(f) if r["decision"].strip() == "narrowed"}
    return last, author, narrowed


def agreement(sample: list[dict], verdicts: dict[str, str]) -> list[dict]:
    last, author, narrowed = earlier_verdicts()
    tests = [s for s in sample if s["kind"] == "test"]
    rows = []
    for label, source in (("last reading by the readers", last), ("check by an author", author)):
        have = [s for s in tests if (s["task"], s["test"]) in source and verdicts[s["item"]]]
        for earlier in sorted({source[(s["task"], s["test"])] for s in have}):
            sub = [s for s in have if source[(s["task"], s["test"])] == earlier]
            c = Counter(verdicts[s["item"]] for s in sub)
            rows.append({"earlier_source": label, "earlier_verdict": earlier, "tests": len(sub), "rater_stated": c["stated"],
                         "rater_not_stated": c["not_stated"], "rater_unclear": c["unclear"], "same_verdict": c[earlier],
                         "share_same": c[earlier] / len(sub)})
    sub = [s for s in tests if (s["task"], s["test"]) in narrowed and verdicts[s["item"]]]
    c = Counter(verdicts[s["item"]] for s in sub)
    rows.append({"earlier_source": "tests narrowed after a flag of a reading (description only)", "earlier_verdict": "", "tests": len(sub),
                 "rater_stated": c["stated"], "rater_not_stated": c["not_stated"], "rater_unclear": c["unclear"], "same_verdict": "", "share_same": ""})
    return rows


# ---------------------------------------------------------------- output

def pct(x: float, digits: int = 1) -> str:
    return "n/a" if isinstance(x, float) and math.isnan(x) else f"{100 * x:.{digits}f}%"


def write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})


def main() -> None:
    ap = argparse.ArgumentParser(description="Analysis of the returned sheet of the second rater.")
    ap.add_argument("--sheet", type=Path, required=True, help="the returned sheet (csv or xlsx), kept outside the repository")
    ap.add_argument("--out", type=Path, default=DEST, help="folder for the results (default: reports/r3_hplus/second_rater)")
    ap.add_argument("--allow-missing", action="store_true", help="count items without a verdict as not rated")
    ap.add_argument("--name-flagged", action="store_true", help="also write result_flagged.csv with the flagged items by name")
    a = ap.parse_args()
    sample = read_csv(DEST / "sample.csv")
    verdicts, info = load_verdicts(a.sheet, sample, a.allow_missing)
    st = strata()
    cases = reversal_cases()
    g1, g2 = ({(s["task"], s["test"]) for s in sample if s["group"] == g} for g in ("G1", "G2"))
    if g1 != set(st["g1"]) or not g2 <= set(st["other"]) or len(g2) != N_G2:
        raise SystemExit("sample.csv does not fit the stored results")
    sampled_tests = {(s["task"], s["test"]) for s in sample if s["kind"] == "test"}
    n_rules = sum(1 for r in read_csv(OUT / "rules.csv") if r["action"] == "test" and (r["task"], r["test"]) not in sampled_tests)
    sizes = {"G1": len(st["g1"]), "G2": len(st["other"]), "G3": len(st["none"]), "G4": n_rules}
    flagged = {name: {(s["task"], s["test"]) for s in sample if s["kind"] == "test" and verdicts[s["item"]] in which} for name, which in KINDS.items()}

    ga = groups_table(sample, verdicts, sizes)
    rb = {name: reversal_estimates(cases, g1, g2, len(st["other"]), flagged[name]) for name in KINDS}
    C = L.load_corpus()
    rc, extra = rates(C, flagged)
    rd = agreement(sample, verdicts)

    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "result_groups.csv", ga)
    n_cases = rb["flagged"]["cases"]
    brows = []
    for name in KINDS:
        e = rb[name]
        for label, value in (("in the sample: every failed added test is a flagged sampled test", e["only"]),
                             ("in the sample: at least one failed added test is a flagged sampled test", e["touch"]),
                             ("extrapolated: estimate with the weights 1/p(m)", e["estimate"]),
                             ("extrapolated: lower value, cases with one failed added test", e["lower"]),
                             ("extrapolated: upper value, a case with k failed tests counts 1/k per flagged test", e["upper"])):
            brows.append({"verdicts_counted": LABEL[name], "quantity": label, "reversal_cases": value, "share_of_all_reversal_cases": value / n_cases})
    write_csv(out / "result_reversals.csv", brows)
    write_csv(out / "result_rates.csv", rc)
    write_csv(out / "result_agreement.csv", rd)
    flagged_file = out / "result_flagged.csv"
    if a.name_flagged:
        frows = [{**{k: s[k] for k in ("item", "kind", "task", "rule", "test", "group")}, "verdict": verdicts[s["item"]]}
                 for s in sample if verdicts[s["item"]] in KINDS["flagged"]]
        with open(flagged_file, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["item", "kind", "task", "rule", "test", "group", "verdict"], lineterminator="\n")
            w.writeheader()
            w.writerows(frows)

    c_all = Counter(verdicts.values())
    A = ["# Check of added tests and rules by the second rater: results", "",
         "Generated by `scripts/ext/hp_second_rater_analysis.py`. Do not edit by hand. Specification: `reports/r3_hplus/SPEC.md`, section 3, item 11. "
         "Design of the sample: `sample.md`. By the specification the suite stays version 1.0, and the check removes no test and changes no grade.", "",
         f"Returned sheet: {info['rows']} rows, SHA-256 `{info['sha256']}`. Verdicts: stated {c_all['stated']}, not_stated {c_all['not_stated']}, unclear {c_all['unclear']}, "
         f"none {c_all['']}. Rows with a comment: {info['comments']}. Items whose task, description, test or rule in the sheet differs from the stored material: {len(info['changed'])}"
         + (f" ({', '.join(info['changed'])})" if info["changed"] else "") + ".", "",
         "A flagged item is an item with the verdict `not_stated` or `unclear`. An item without a verdict is not rated. It is left out of the shares of (a) and (d), and its test is not ignored in (b) and (c).", "",
         "## (a) Items not judged as stated, by group", "",
         L.md_table(["Group", "Items of", "Population", "Items", "Rated", "stated", "not_stated", "unclear", "Flagged", "Share flagged", "Wilson 95% interval",
                     "Share `not_stated` alone", "Wilson 95% interval"],
                    [[r["group"], r["kind"] + "s", f"{r['population']:,}", r["items"], r["rated"], r["stated"], r["not_stated"], r["unclear"], r["flagged"], pct(r["flagged_share"]),
                      f"{pct(r['flagged_wilson_low'])} to {pct(r['flagged_wilson_high'])}", pct(r["not_stated_share"]),
                      f"{pct(r['not_stated_wilson_low'])} to {pct(r['not_stated_wilson_high'])}"] for r in ga]), "",
         "G1 is a full count of its 30 tests, so its interval describes no sampling error and is given for comparison only. "
         f"Share of flagged tests over all {sum(r['population'] for r in ga if r['kind'] == 'test'):,} added tests, with the shares of G1, G2 and G3 weighted by the sizes of their populations: "
         f"{pct(weighted_share(ga, 'flagged'), 2)} (`not_stated` alone: {pct(weighted_share(ga, 'not_stated'), 2)}). No interval is computed for this weighted share.", "",
         "## (b) Reversal cases that rest only on flagged tests", "",
         f"Reversal cases: {n_cases:,} distinct stored final programs that pass the hidden suite in the container and fail the added tests. Of them {rb['flagged']['without_result']} have no result per test. "
         "They stay in the denominator and never count as resting on flagged tests.", "",
         L.md_table(["Verdicts counted", "Quantity", "Reversal cases", f"Share of the {n_cases:,} cases"],
                    [[r["verdicts_counted"], r["quantity"], f"{r['reversal_cases']:,.1f}" if isinstance(r["reversal_cases"], float) else f"{r['reversal_cases']:,}",
                      pct(r["share_of_all_reversal_cases"], 2)] for r in brows]), "",
         f"Weights: 1 for a test of G1 and {sizes['G2']}/{N_G2} for a test of G2. A case with m failed tests outside G1 has the weight 1/p(m), with p(m) the probability that all m tests are in the sample "
         f"(m = 1: {weight(1, N_G2, sizes['G2']):.2f}; m = 2: {weight(2, N_G2, sizes['G2']):.1f}; m = 3: {weight(3, N_G2, sizes['G2']):,.0f}). "
         "Cases behind the estimate, by m: " + (", ".join(f"m = {m}: {n:,}" for m, n in rb["flagged"]["by_m"].items()) or "none") + ". "
         "The estimate rests on few cases with large weights when m is 2 or more, so the lower and the upper value are given beside it. No interval is computed for (b).", "",
         "## (c) Pass rates under H+ with the flagged sampled tests ignored", "",
         f"Flagged sampled tests that are ignored: {len(flagged['flagged'])} (`not_stated` alone: {len(flagged['not_stated'])}). Tests outside the sample are kept, so these rates show the effect of the flagged sampled tests alone. "
         f"Programs that pass the hidden suite, have no result per test, and belong to a task with an ignored test: {extra['open']['flagged']}. They stay failures.", ""]
    for p in L.PROMPTS:
        parts = []
        for mk in ("all", "v1", "v2"):
            m = extra["means"][(p, mk)]
            parts.append(f"{mk} {m['hidden']:.2f}%, {m['hplus']:.2f}% and {m['flagged']:.2f}% ({m['flagged'] - m['hplus']:+.2f} points; `not_stated` alone {m['not_stated']:.2f}%)")
        A.append(f"Prompt {p}, mean of the 19 panel models on the hidden suite, under H+, and under H+ with the flagged sampled tests ignored: " + "; ".join(parts) + ".")
        A.append("")
    A += [L.md_table(["Model", "Prompt", "Hidden %", "H+ %", "H+ without the flagged sampled tests %", "Difference", "H+ without the `not_stated` sampled tests %", "Difference"],
                     [[r["model"], r["prompt"], f"{r['hidden']:.2f}", f"{r['hplus']:.2f}", f"{r['hplus_without_flagged']:.2f}", f"{r['difference_flagged']:+.2f}",
                       f"{r['hplus_without_not_stated']:.2f}", f"{r['difference_not_stated']:+.2f}"] for r in rc]), "",
          "## (d) Agreement with the earlier verdicts", "",
          L.md_table(["Earlier verdict from", "Earlier verdict", "Tests", "Rater: stated", "Rater: not_stated", "Rater: unclear", "Same verdict", "Share"],
                     [[r["earlier_source"], r["earlier_verdict"], r["tests"], r["rater_stated"], r["rater_not_stated"], r["rater_unclear"], r["same_verdict"],
                       pct(r["share_same"]) if r["share_same"] != "" else ""] for r in rd]), "",
          "The earlier verdict is the last reading of a test by the readers, and for the tests of the check by an author also the verdict of that check. "
          "A rule has no earlier verdict besides its place in the rule list, so (d) covers the tests. Where every earlier verdict is `stated`, the agreement is the share of tests that the rater judges as stated, "
          "and no coefficient corrected for chance is computed.", "",
          "Tables: `result_groups.csv`, `result_reversals.csv`, `result_rates.csv`, `result_agreement.csv`."
          + (" Flagged items by name: `result_flagged.csv`." if a.name_flagged else "")]
    (out / "result.md").write_text("\n".join(A) + "\n", encoding="utf-8")
    print("\n".join(A))


if __name__ == "__main__":
    main()
