#!/usr/bin/env python3
"""Sample of added tests and rules for the check by the second rater (H+).

Specification: reports/r3_hplus/SPEC.md, section 3, item 11. Run from the worktree root:
    .venv/bin/python scripts/ext/hp_second_rater_sample.py

Reads stored files only (reports/r3_hplus/container_tests_hidden.csv, container_hplus.csv, test_lists.csv,
rules.csv, author_check/sheet.csv). Runs no test and no program.

Writes reports/r3_hplus/second_rater/sample.csv (one row per item) and sample.md (the counts of the design).
If sample.csv exists it is not written again. The script then draws the sample anew, compares it with the
stored file, writes sample.md again if the two are equal, and ends with exit code 1 if they differ.

Terms
    reversal case   a distinct stored final program (task and hash) that passes the hidden suite in the
                    container and fails the added tests of its task
    reversal test   an added test that at least one reversal case fails, by the stored result per test
A reversal case whose run on the added tests gave no result per test (time limit, or a run that did not end
with test results) is counted as a case, and its failed tests are not known.

Groups
    G1  the 30 reversal tests that the most reversal cases fail (ties at the cut go by task and test name)
    G2  40 tests drawn at random from the other reversal tests
    G3  30 tests drawn at random from the added tests that no reversal case fails
    G4  40 rules drawn at random from the rules with an added test whose test is not in G1 to G3, by task
        set (tasks below 200 and tasks from 200 on) in proportion to the number of such rules
The draws are made in this order with one generator (random.Random, seed below). Each population is sorted
by task and then by test name or rule number before its draw. The 140 items are then shuffled with the same
generator, and the item ids S001 to S140 follow the shuffled order.

Columns of sample.csv
    item, kind (test or rule), task, rule, test, group, author_check
For a test, rule holds the rule numbers of the test (test_lists.csv). For a rule, test holds the name of its
added test. author_check is yes if the test (for a rule: its added test) is one of the 60 tests of the check
by an author. The columns group and author_check are for the analysis and are not shown to the rater.
"""
from __future__ import annotations

import csv
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.hp_stats import OUT, failed_names, read_results  # noqa: E402

SEED = 2729
N_G1, N_G2, N_G3, N_G4 = 30, 40, 30, 40
DEST = OUT / "second_rater"
FIELDS = ["item", "kind", "task", "rule", "test", "group", "author_check"]


def task_key(task: str) -> tuple[int, str]:
    return (len(task), task)


def task_set(task: str) -> str:
    return "v1" if int(task[4:]) < 200 else "v2"


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def reversal_cases() -> dict[tuple[str, str], list[str] | None]:
    """(task, hash) -> names of the failed added tests, or None if the run gave no result per test."""
    hid = read_results("container_tests_hidden.csv")
    out = {}
    for key, r in read_results("container_hplus.csv").items():
        if hid[key]["passed"] != "True" or r["passed"] == "True":
            continue
        names = failed_names(r)
        known = r["timeout"] != "True" and r["returncode"] == "1" and bool(names)
        out[key] = sorted(set(names)) if known else None
    return out


def strata() -> dict:
    """Counts per added test and the three strata of the added tests."""
    tests = sorted(((r["task"], r["test"]) for r in read_csv(OUT / "test_lists.csv")), key=lambda t: (task_key(t[0]), t[1]))
    cases = reversal_cases()
    fails: Counter = Counter()
    for (task, _), names in cases.items():
        for n in names or []:
            fails[(task, n)] += 1
    listed = set(tests)
    stray = sorted(t for t in fails if t not in listed)
    if stray:
        raise SystemExit(f"failed tests that are not in test_lists.csv: {stray[:5]}")
    ranked = sorted(fails, key=lambda t: (-fails[t], task_key(t[0]), t[1]))
    g1 = ranked[:N_G1]
    in_g1 = set(g1)
    other = [t for t in tests if t in fails and t not in in_g1]
    none = [t for t in tests if t not in fails]
    return {"tests": tests, "cases": cases, "fails": fails, "g1": g1, "other": other, "none": none}


def draw() -> tuple[list[dict], dict]:
    s = strata()
    rules = [r for r in read_csv(OUT / "rules.csv") if r["action"] == "test"]
    rules_of = {(r["task"], r["test"]): r["rules"] for r in read_csv(OUT / "test_lists.csv")}
    author = {(r["task"], r["test"]) for r in read_csv(OUT / "author_check" / "sheet.csv")}
    rng = random.Random(SEED)
    picked = [("G1", t) for t in s["g1"]]
    picked += [("G2", t) for t in rng.sample(s["other"], N_G2)]
    picked += [("G3", t) for t in rng.sample(s["none"], N_G3)]
    taken = {t for _, t in picked}
    if len(taken) != N_G1 + N_G2 + N_G3:
        raise SystemExit("a test stands in two groups")
    items = [{"kind": "test", "task": t[0], "rule": rules_of[t], "test": t[1], "group": g,
              "author_check": "yes" if t in author else "no"} for g, t in picked]
    eligible = sorted((r for r in rules if (r["task"], r["test"]) not in taken), key=lambda r: (task_key(r["task"]), int(r["rule"])))
    by_set = {k: [r for r in eligible if task_set(r["task"]) == k] for k in ("v1", "v2")}
    n_v1 = round(N_G4 * len(by_set["v1"]) / len(eligible))
    for k, n in (("v1", n_v1), ("v2", N_G4 - n_v1)):
        for r in rng.sample(by_set[k], n):
            items.append({"kind": "rule", "task": r["task"], "rule": r["rule"], "test": r["test"], "group": "G4",
                          "author_check": "yes" if (r["task"], r["test"]) in author else "no"})
    rng.shuffle(items)
    for i, it in enumerate(items, 1):
        it["item"] = f"S{i:03d}"
    info = {"strata": s, "rules_with_test": len(rules), "eligible": {k: len(v) for k, v in by_set.items()},
            "g4": {"v1": n_v1, "v2": N_G4 - n_v1}}
    return items, info


def design_text(items: list[dict], info: dict) -> str:
    s = info["strata"]
    cases, fails = s["cases"], s["fails"]
    known = {k: v for k, v in cases.items() if v is not None}
    in_g1 = set(s["g1"])
    pairs = sum(fails.values())
    pairs_g1 = sum(fails[t] for t in s["g1"])
    any_g1 = sum(1 for (task, _), names in known.items() if any((task, n) in in_g1 for n in names))
    only_g1 = sum(1 for (task, _), names in known.items() if all((task, n) in in_g1 for n in names))
    one = sum(1 for names in known.values() if len(names) == 1)
    cut = fails[s["g1"][-1]]
    tied = [t for t in fails if fails[t] == cut]
    n_tests = len(s["tests"])
    by_group = Counter(it["group"] for it in items)
    sets = Counter((it["group"], task_set(it["task"])) for it in items)
    lines = [
        "# Sample for the check by the second rater", "",
        "Generated by `scripts/ext/hp_second_rater_sample.py`. Do not edit by hand. Specification: `reports/r3_hplus/SPEC.md`, section 3, item 11.", "",
        f"Seed: {SEED}. Added tests: {n_tests:,}. Rules with an added test: {info['rules_with_test']:,}.", "",
        f"Reversal cases (distinct stored final programs that pass the hidden suite in the container and fail the added tests): {len(cases):,}. "
        f"Of them {len(cases) - len(known)} gave no result per test on the added tests, and {len(known):,} name their failed tests. "
        f"Of these, {one:,} fail one added test and {len(known) - one:,} fail more than one.", "",
        f"Reversal tests (added tests that at least one reversal case fails): {len(fails)}. Failures of an added test by a reversal case: {pairs:,}.", "",
        f"G1, the {N_G1} reversal tests with the most reversal cases: {pairs_g1:,} of the {pairs:,} failures ({100 * pairs_g1 / pairs:.1f}%). "
        f"Reversal cases that fail at least one of these tests: {any_g1:,} of {len(cases):,} ({100 * any_g1 / len(cases):.1f}%). "
        f"Reversal cases that fail no other added test: {only_g1:,} ({100 * only_g1 / len(cases):.1f}%). "
        f"The counts of the {N_G1} tests go from {fails[s['g1'][0]]} to {cut}. Tests with the count {cut}: {len(tied)}, of them in G1: {sum(t in in_g1 for t in tied)} (by task and test name).", "",
        "| Group | Population | Size of the population | Items | Of v1 tasks | Of v2 tasks | Weight of an item |",
        "|---|---|---|---|---|---|---|",
        f"| G1 | the {N_G1} reversal tests with the most reversal cases | {len(s['g1'])} | {by_group['G1']} | {sets[('G1', 'v1')]} | {sets[('G1', 'v2')]} | 1 |",
        f"| G2 | the other reversal tests | {len(s['other'])} | {by_group['G2']} | {sets[('G2', 'v1')]} | {sets[('G2', 'v2')]} | {len(s['other'])}/{N_G2} |",
        f"| G3 | added tests that no reversal case fails | {len(s['none']):,} | {by_group['G3']} | {sets[('G3', 'v1')]} | {sets[('G3', 'v2')]} | {len(s['none'])}/{N_G3} |",
        f"| G4 | rules with an added test whose test is not in G1 to G3 | {sum(info['eligible'].values()):,} ({info['eligible']['v1']} v1, {info['eligible']['v2']:,} v2) | {by_group['G4']} | "
        f"{sets[('G4', 'v1')]} | {sets[('G4', 'v2')]} | {info['eligible']['v1']}/{info['g4']['v1']} (v1), {info['eligible']['v2']}/{info['g4']['v2']} (v2) |", "",
        f"Tasks with at least one item: {len({it['task'] for it in items})}. Items whose test is one of the 60 tests of the check by an author: "
        f"{sum(it['author_check'] == 'yes' for it in items)} (tests {sum(it['author_check'] == 'yes' and it['kind'] == 'test' for it in items)}, "
        f"rules {sum(it['author_check'] == 'yes' and it['kind'] == 'rule' for it in items)}).", "",
        "List of the items: `sample.csv`. The columns `group` and `author_check` are for the analysis and are not shown to the rater.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    items, info = draw()
    rows = [{k: it[k] for k in FIELDS} for it in items]
    text = design_text(items, info)
    target = DEST / "sample.csv"
    if target.exists():
        same = read_csv(target) == rows
        if same:
            (DEST / "sample.md").write_text(text, encoding="utf-8")
        print(text)
        print("sample.csv exists and is not written again. The sample drawn now is " + ("equal to it." if same else "NOT equal to it."))
        sys.exit(0 if same else 1)
    DEST.mkdir(parents=True, exist_ok=True)
    with open(target, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (DEST / "sample.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"wrote {target.relative_to(OUT.parents[1])} ({len(rows)} items) and sample.md")


if __name__ == "__main__":
    main()
