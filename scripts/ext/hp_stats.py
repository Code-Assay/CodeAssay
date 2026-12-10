#!/usr/bin/env python3
"""Statistics of the grading in a container and of the strengthened hidden suite (H+).

Specification: reports/r3_hplus/SPEC.md (outcomes of sections 1 and 2.7). Run from the worktree root:
    .venv/bin/python scripts/ext/hp_stats.py container     # needs reports/r3_hplus/container_tests_hidden.csv
    .venv/bin/python scripts/ext/hp_stats.py screen        # needs also container_hplus.csv and test_lists.csv
    .venv/bin/python scripts/ext/hp_stats.py hplus         # needs also rules.csv, mutants.csv, removed_tests.csv

Reads the stored grades of the 260 primary runs (scripts/ext/fb3_protocol_load.py) and the results of
scripts/ext/hp_container_grade.py. Writes reports/r3_hplus/container.md, hplus.md and the CSV files that
the two reports name. A cell without a program is a failure under every grade.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext import fb3_protocol_load as L  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "r3_hplus"
SUITE = ROOT / "suites" / "hplus"
NBOOT = 10000
SEED = 20261208


def read_results(name: str) -> dict:
    out = {}
    with open(OUT / name, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["passed"] in ("True", "False"):
                out[(r["task"], r["hash"])] = r
    return out


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def cell_array(C: dict, res: dict, default_missing=None) -> dict:
    """(slug, prompt) -> (5, T) boolean: the program of the cell passes according to res."""
    out, missing = {}, 0
    tasks = C["tasks"]
    for c, g in C["G"].items():
        a = np.zeros((5, len(tasks)), dtype=bool)
        for k in range(5):
            for i, t in enumerate(tasks):
                if not g["program_present"][k, i]:
                    continue
                r = res.get((t, g["sha256_final"][k, i]))
                if r is None:
                    missing += 1
                    a[k, i] = bool(default_missing)
                else:
                    a[k, i] = r["passed"] == "True"
        out[c] = a
    if missing and default_missing is None:
        raise SystemExit(f"{missing} cells have a program without a result; the run is not complete")
    return out


def rate(a: np.ndarray, mask: np.ndarray | None = None) -> float:
    return 100.0 * float(a[:, mask].mean() if mask is not None else a.mean())


def order(rates: dict, ms: list[str]) -> list[str]:
    return sorted(ms, key=lambda s: (-rates[s], ms.index(s)))


def pair_counts(passes: dict, panel: list[str], mask: np.ndarray) -> tuple[int, int]:
    pairs = list(combinations(panel, 2))
    k = {s: passes[s][:, mask].sum(axis=0) for s in panel}
    ps = [L.signflip_exact(k[a] - k[b]) for a, b in pairs]
    pm = [L.mcnemar_exact(k[a] >= 3, k[b] >= 3)[2] for a, b in pairs]
    return sum(p < 0.05 for p in L.holm(ps)), sum(p < 0.05 for p in L.holm(pm))


def test_lists() -> list[dict]:
    with open(OUT / "test_lists.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def failed_names(r: dict) -> list[str]:
    return [n.split("::")[-1].split("[")[0] for n in r["failed"].split(";") if n]


def passes_without(task: str, r: dict, leave_out: set, n_tests: dict, again: dict) -> bool | None:
    """Does the program pass the added tests of its task when the tests in leave_out are not counted?
    None: the run gave no result per test (time limit, or it did not end with test results) and no run on the
    reduced suite exists."""
    if r["passed"] == "True":
        return True
    if n_tests[task] == sum(1 for (t, _) in leave_out if t == task):
        return True  # every added test of the task is left out
    names = failed_names(r)
    if r["timeout"] == "True" or r["returncode"] != "1" or not names:
        e = again.get((task, r["hash"]))
        return None if e is None else e["passed"] == "True"
    return all((task, n) in leave_out for n in names)


def public_pass_of(C: dict) -> dict:
    """(task, hash) -> True if the stored grade on the public tests is a pass in every cell with this program."""
    out = {}
    for g in C["G"].values():
        for k in range(5):
            for i, t in enumerate(C["tasks"]):
                if g["program_present"][k, i]:
                    key = (t, g["sha256_final"][k, i])
                    out[key] = out.get(key, True) and bool(g["final_public_pass"][k, i])
    return out


def screen(C: dict) -> None:
    """SPEC 2.4, item 2: for each added test, the share of the stored final programs that pass both suites
    of the task and fail this test."""
    hid = read_results("container_tests_hidden.csv")
    res = read_results("container_hplus.csv")
    pub = public_pass_of(C)
    tests = test_lists()
    per_task = defaultdict(list)
    for r in tests:
        per_task[r["task"]].append(r["test"])
    base, unknown, fails = Counter(), Counter(), Counter()
    for (task, h), r in res.items():
        if hid[(task, h)]["passed"] != "True" or not pub.get((task, h), False):
            continue
        base[task] += 1
        if r["passed"] == "True":
            continue
        names = failed_names(r)
        if r["timeout"] == "True" or r["returncode"] != "1" or not names:
            unknown[task] += 1  # the failing test is not known (time limit, or the run did not end with test results)
            continue
        for n in names:
            fails[(task, n)] += 1
    rows = []
    for r in tests:
        n = base[r["task"]]
        f = fails[(r["task"], r["test"])]
        rows.append({"task": r["task"], "set": r["set"], "test": r["test"], "programs_that_pass_both_suites": n,
                     "of_them_fail_this_test": f, "share": f"{f / n:.4f}" if n else "",
                     "of_them_without_test_results": unknown[r["task"]]})
    with_share = sorted([r for r in rows if r["share"]], key=lambda r: (-float(r["share"]), r["task"], r["test"]))
    k = -(-len(rows) * 5 // 100)  # 5% of the added tests, rounded up
    cut = float(with_share[k - 1]["share"]) if len(with_share) >= k else 0.0
    for r in rows:
        why = []
        if r["share"] and float(r["share"]) >= cut and float(r["share"]) > 0:
            why.append("top_5_percent")
        if r["programs_that_pass_both_suites"] and r["of_them_fail_this_test"] == r["programs_that_pass_both_suites"]:
            why.append("all_fail")
        r["read_again"] = ";".join(why)
    with open(OUT / "screen.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    again = [r for r in rows if r["read_again"]]
    nz = sum(1 for r in rows if r["of_them_fail_this_test"])
    A = ["# Screen of the added tests on stored programs", "",
         "Generated by `scripts/ext/hp_stats.py screen`. Do not edit by hand. Specification: `reports/r3_hplus/SPEC.md`, section 2.4, item 2.", "",
         f"Added tests: {len(rows):,}. Distinct final programs that pass the hidden suite in the container and the public tests by the stored grade: {sum(base.values()):,}. "
         f"Of them {sum(unknown.values()):,} gave no result per test on the added tests (time limit, or a run without test results).", "",
         f"Added tests that at least one such program fails: {nz:,}. Share at the 5% cut: {cut:.4f}. Tests to read again: {len(again)} "
         f"({sum('top_5_percent' in r['read_again'] for r in again)} in the 5% with the highest share, {sum('all_fail' in r['read_again'] for r in again)} that every such program of the task fails).", "",
         "Full table: `screen.csv`."]
    (OUT / "screen.md").write_text("\n".join(A) + "\n", encoding="utf-8")
    print("\n".join(A[4:]))


def container(C: dict) -> dict:
    res = read_results("container_tests_hidden.csv")
    models, tasks = C["models"], C["tasks"]
    slugs = [m["slug"] for m in models]
    panel = [m["slug"] for m in models if m["arm"] == "panel"]
    ch = cell_array(C, res)
    A = []
    A.append("# Grading in a container: comparison with the stored grading")
    A.append("")
    A.append("Generated by `scripts/ext/hp_stats.py container`. Do not edit by hand. Specification: `reports/r3_hplus/SPEC.md`, section 1. "
             "Conditions of the container: `reports/r3_hplus/container_env.json`.")
    A.append("")
    n = len(res)
    first_only = [r for r in res.values() if r["stored_first"] in ("True", "False") and r["passed"] != r["stored_first"]]
    second_only = [r for r in res.values() if r["stored_second"] in ("True", "False") and r["passed"] != r["stored_second"]]
    mixed = [r for r in res.values() if "both" in (r["stored_first"], r["stored_second"])]
    both = [r for r in res.values() if r["stored_first"] in ("True", "False") and r["stored_first"] == r["stored_second"] and r["passed"] != r["stored_first"]]
    up = sum(r["passed"] == "True" for r in both)
    A.append(f"Distinct final programs graded in the container: {n:,}. Programs with a time limit reached in the container: {sum(r['timeout'] == 'True' for r in res.values())}.")
    A.append("")
    A.append(f"- differ from the stored first grading: {len(first_only)}")
    A.append(f"- differ from the stored second grading: {len(second_only)}")
    A.append(f"- differ from both stored gradings, which agree with each other: {len(both)} ({up} pass in the container and failed before, {len(both) - up} fail in the container and passed before)")
    A.append(f"- programs whose stored gradings are not the same in all cells or between the two gradings, and are left out of the three counts where no single stored value exists: {len(mixed)}")
    A.append("")
    by_task = Counter(r["task"] for r in both)
    A.append(f"The {len(both)} programs that differ from both stored gradings belong to {len(by_task)} tasks.")
    A.append("")
    A.append(L.md_table(["Task", "Programs", "Pass in the container", "Fail in the container"],
                        [[t, c, sum(r["passed"] == "True" for r in both if r["task"] == t), sum(r["passed"] == "False" for r in both if r["task"] == t)]
                         for t, c in by_task.most_common()]))
    A.append("")
    write_csv("container_differences.csv", ["task", "hash", "stored_first", "stored_second", "container", "timeout", "failed_tests", "summary"],
              [[r["task"], r["hash"], r["stored_first"], r["stored_second"], r["passed"], r["timeout"], r["failed"], r["summary"]]
               for r in sorted(first_only + [x for x in second_only if x not in first_only], key=lambda r: (r["task"], r["hash"]))])
    rows, big = [], (0.0, "", "")
    st, co = {"std": {}, "sec": {}}, {"std": {}, "sec": {}}
    for m in models:
        for p in L.PROMPTS:
            g = C["G"][(m["slug"], p)]
            a, b = rate(g["final_hidden_pass"]), rate(ch[(m["slug"], p)])
            st[p][m["slug"]], co[p][m["slug"]] = a, b
            rows.append([m["slug"], m["arm"], p, f"{a:.2f}", f"{b:.2f}", f"{b - a:+.2f}", int((g["final_hidden_pass"] != ch[(m["slug"], p)]).sum())])
            if abs(b - a) > abs(big[0]):
                big = (b - a, m["slug"], p)
    write_csv("container_rates.csv", ["model", "arm", "prompt", "stored_pct", "container_pct", "difference_pp", "cells_that_differ"], rows)
    A.append("## Pass rates")
    A.append("")
    A.append(f"Largest change of a pass rate of a model and prompt with the container grade in place of the stored first grade: {big[0]:+.2f} points ({big[1]}, {big[2]}). "
             f"Cells whose grade differs: {sum(r[6] for r in rows):,} of 100,360.")
    A.append("")
    trow = []
    for p in L.PROMPTS:
        for name, ms in (("19 panel models", panel), ("26 models", slugs)):
            tau = L.kendall_b([st[p][s] for s in ms], [co[p][s] for s in ms])
            trow.append([p, name, f"{tau:.4f}", "yes" if order(st[p], ms) == order(co[p], ms) else "no"])
    A.append(L.md_table(["Prompt", "Models", "Kendall tau-b, stored against container", "Same order"], trow))
    A.append("")
    pp = np.mean([st["std"][s] for s in panel]), np.mean([co["std"][s] for s in panel])
    A.append(f"Mean pass rate of the panel under the standard prompt: {pp[0]:.2f}% stored, {pp[1]:.2f}% in the container. Full table: `container_rates.csv`. Programs that differ: `container_differences.csv`.")
    A.append("")
    (OUT / "container.md").write_text("\n".join(A) + "\n", encoding="utf-8")
    print("\n".join(A[4:14]))
    print(f"largest change {big}; wrote container.md, container_rates.csv, container_differences.csv")
    return ch


def hplus(C: dict, ch: dict) -> None:
    res = read_results("container_hplus.csv")
    models, tasks, tset = C["models"], C["tasks"], C["tset"]
    slugs = [m["slug"] for m in models]
    panel = [m["slug"] for m in models if m["arm"] == "panel"]
    with_tests = {d.name for d in SUITE.iterdir() if (d / "test_hplus.py").exists()}
    # added tests: a program of a task without added tests passes them by definition
    added = {}
    for c, g in C["G"].items():
        a = np.zeros((5, len(tasks)), dtype=bool)
        for k in range(5):
            for i, t in enumerate(tasks):
                if not g["program_present"][k, i]:
                    continue
                if t not in with_tests:
                    a[k, i] = True
                    continue
                r = res.get((t, g["sha256_final"][k, i]))
                if r is None:
                    raise SystemExit(f"no result on the added tests for {t} {g['sha256_final'][k, i]}")
                a[k, i] = r["passed"] == "True"
        added[c] = a
    hp = {c: ch[c] & added[c] for c in ch}
    v1 = np.array([tset[t] == "v1" for t in tasks])
    masks = {"all": np.ones(len(tasks), dtype=bool), "v1": v1, "v2": ~v1}
    A = ["# The strengthened hidden suite (H+): results", "",
         "Generated by `scripts/ext/hp_stats.py hplus`. Do not edit by hand. Specification: `reports/r3_hplus/SPEC.md`, section 2.7. "
         "The hidden grade in this report is the grade on the hidden suite in the container (`container.md`).", ""]
    # 1. suite
    rules = list(csv.DictReader(open(OUT / "rules.csv", encoding="utf-8")))
    A.append("## 1. The suite")
    A.append("")
    srow = []
    for s in ("v1", "v2", "all"):
        rs = [r for r in rules if s == "all" or r["set"] == s]
        nt = len({r["task"] for r in rs})
        h = sum(r["hidden"] == "yes" for r in rs)
        hpn = sum(r["hplus"] == "yes" for r in rs)
        srow.append([s, nt, len(rs), h, f"{100 * h / len(rs):.1f}", sum(r["action"] == "test" for r in rs), sum(r["action"] == "none" for r in rs),
                     hpn, f"{100 * hpn / len(rs):.1f}"])
    A.append(L.md_table(["Task set", "Tasks", "Rules", "Checked by a hidden test", "%", "Rules with an added test", "Rules without one (reason recorded)",
                         "Checked under H+", "%"], srow))
    A.append("")
    reasons = Counter(r["reason"] for r in rules if r["action"] == "none")
    ref = 0
    for f in sorted((OUT / "plan").glob("*.csv")):
        with open(f, encoding="utf-8") as fh:
            ref += sum(1 for r in csv.DictReader(fh) if r["action"] == "none" and (r.get("note") or "").startswith("reference:"))
    A.append("Rules without an added test, by reason: " + ", ".join(f"{k} {v}" for k, v in sorted(reasons.items())) +
             f". Of the rules with the reason no_input, {ref} are rules that the reference solution itself does not follow (SPEC 3.5).")
    A.append("")
    tl = test_lists()
    A.append(f"Added tests: {len(tl):,} in {len({r['task'] for r in tl})} tasks ({sum(r['set'] == 'v1' for r in tl):,} in v1 tasks, {sum(r['set'] == 'v2' for r in tl):,} in v2 tasks). "
             f"Tests whose rule is only a return annotation: {sum(r['annotation_only'] == 'yes' for r in tl)}. Tests that use a thread, a sleep, a timeout or a wait: {sum(r['scheduling_or_wait'] == 'yes' for r in tl)}.")
    A.append("")
    if (OUT / "removed_tests.csv").exists():
        rem = list(csv.DictReader(open(OUT / "removed_tests.csv", encoding="utf-8")))
        by = Counter((r["stage"], r["reason"]) for r in rem)
        A.append(f"Removed tests: {len(rem)}. By stage and reason: " + ", ".join(f"{s}, {k}: {v}" for (s, k), v in sorted(by.items())) + ". Log: `removed_tests.csv`.")
        A.append("")
    if (OUT / "mutants.csv").exists():
        mu = list(csv.DictReader(open(OUT / "mutants.csv", encoding="utf-8")))
        ok = [r for r in mu if r["applied"] == "yes" and r["hidden_exit"] == "0"]
        det = [r for r in ok if r["detected_by_added_tests"] == "yes"]
        A.append(f"Stored surviving mutants of the hidden suites that change code and have a stored diff: {len(mu):,} in {len({r['task'] for r in mu})} tasks (v2 tasks only). "
                 f"Diff not applied: {sum(r['applied'] != 'yes' for r in mu)}. Detected by the hidden suite in this run: {sum(r['applied'] == 'yes' and r['hidden_exit'] != '0' for r in mu)}. "
                 f"Survive the hidden suite in this run: {len(ok):,}. Of them detected by an added test: {len(det):,} ({100 * len(det) / max(1, len(ok)):.1f}%), "
                 f"in a task without added tests: {sum(r['detected_by_added_tests'] == 'no added tests' for r in ok)}. Table: `mutants.csv`.")
        A.append("")
    # 2. pass rates
    A.append("## 2. Pass rates")
    A.append("")
    rows = []
    R = {s: {p: {} for p in L.PROMPTS} for s in ("hid", "hp")}
    for m in models:
        for p in L.PROMPTS:
            c = (m["slug"], p)
            row = [m["slug"], m["arm"], m.get("tier", ""), p]
            for name, mk in masks.items():
                a, b = rate(ch[c], mk), rate(hp[c], mk)
                row += [f"{a:.2f}", f"{b:.2f}", f"{b - a:+.2f}"]
            R["hid"][p][m["slug"]], R["hp"][p][m["slug"]] = rate(ch[c]), rate(hp[c])
            rows.append(row)
    write_csv("hplus_rates.csv", ["model", "arm", "tier", "prompt", "hidden_all", "hplus_all", "diff_all", "hidden_v1", "hplus_v1", "diff_v1",
                                  "hidden_v2", "hplus_v2", "diff_v2"], rows)
    rng = np.random.default_rng(SEED)
    for p in L.PROMPTS:
        d = {s: R["hp"][p][s] - R["hid"][p][s] for s in panel}
        lo, hi = min(d, key=d.get), max(d, key=d.get)
        per_task = np.mean([hp[(s, p)].mean(axis=0) - ch[(s, p)].mean(axis=0) for s in panel], axis=0) * 100
        idx = rng.integers(0, len(per_task), size=(NBOOT, len(per_task)))
        bm = per_task[idx].mean(axis=1)
        parts = []
        for name, mk in masks.items():
            parts.append(f"{name} {np.mean([rate(ch[(s, p)], mk) for s in panel]):.2f}% and {np.mean([rate(hp[(s, p)], mk) for s in panel]):.2f}%")
        A.append(f"Prompt {p}, mean of the 19 panel models, hidden suite and H+: " + "; ".join(parts) +
                 f". Difference over all tasks {per_task.mean():+.2f} points (95% interval over tasks {np.percentile(bm, 2.5):+.2f} to {np.percentile(bm, 97.5):+.2f}). "
                 f"Single panel models: {d[lo]:+.2f} ({lo}) to {d[hi]:+.2f} ({hi}).")
        A.append("")
    # 3. orders
    A.append("## 3. Order of the models")
    A.append("")
    trow = []
    for p in L.PROMPTS:
        for name, ms in (("19 panel models", panel), ("26 models", slugs)):
            o1, o2 = order(R["hid"][p], ms), order(R["hp"][p], ms)
            shift = max(abs(o1.index(s) - o2.index(s)) for s in ms)
            moved = sum(o1.index(s) != o2.index(s) for s in ms)
            trow.append([p, name, f"{L.kendall_b([R['hid'][p][s] for s in ms], [R['hp'][p][s] for s in ms]):.4f}", moved, shift])
    A.append(L.md_table(["Prompt", "Models", "Kendall tau-b, hidden against H+", "Models whose rank changes", "Largest change of a rank"], trow))
    A.append("")
    # 4. pairs
    A.append("## 4. Separated pairs of panel models (of 171, Holm correction)")
    A.append("")
    prow = []
    for p in L.PROMPTS:
        for name, mk in masks.items():
            s1, m1 = pair_counts({s: ch[(s, p)] for s in panel}, panel, mk)
            s2, m2 = pair_counts({s: hp[(s, p)] for s in panel}, panel, mk)
            prow.append([p, name, s1, s2, m1, m2])
    A.append(L.md_table(["Prompt", "Tasks", "Sign-flip test, hidden", "Sign-flip test, H+", "McNemar test, hidden", "McNemar test, H+"], prow))
    A.append("")
    # 5. spread
    A.append("## 5. Spread of the pass rates of the panel models")
    A.append("")
    sprow = []
    for p in L.PROMPTS:
        for name, mk in masks.items():
            a = [rate(ch[(s, p)], mk) for s in panel]
            b = [rate(hp[(s, p)], mk) for s in panel]
            sprow.append([p, name, f"{np.std(a, ddof=1):.2f}", f"{np.std(b, ddof=1):.2f}", f"{max(a) - min(a):.2f}", f"{max(b) - min(b):.2f}"])
    A.append(L.md_table(["Prompt", "Tasks", "SD, hidden", "SD, H+", "Range, hidden", "Range, H+"], sprow))
    A.append("")
    # 6. relation to the second call
    A.append("## 6. Drop of a model and its share of cells with a second call")
    A.append("")
    for p in L.PROMPTS:
        sc = [100 * C["G"][(s, p)]["repair_attempted"].mean() for s in panel]
        dr = [R["hid"][p][s] - R["hp"][p][s] for s in panel]
        hr = [R["hid"][p][s] for s in panel]
        A.append(f"Prompt {p}: Kendall tau-b between the drop under H+ and the share of cells with a second call {L.kendall_b(dr, sc):+.3f}; "
                 f"between the drop and the pass rate on the hidden suite {L.kendall_b(dr, hr):+.3f} (19 panel models).")
    A.append("")
    # 7. stricter grade of the article
    A.append("## 7. H+ and the grade on the hidden and the public tests together")
    A.append("")
    for p in L.PROMPTS:
        both = {s: C["G"][(s, p)]["final_hidden_pass"] & C["G"][(s, p)]["final_public_pass"] for s in panel}
        n_hp_not_both = sum(int((hp[(s, p)] & ~both[s]).sum()) for s in panel)
        n_both_not_hp = sum(int((both[s] & ~hp[(s, p)]).sum()) for s in panel)
        A.append(f"Prompt {p}, 19 panel models: mean pass rate {np.mean([rate(both[s]) for s in panel]):.2f}% on the hidden and the public tests together (stored grades) and "
                 f"{np.mean([R['hp'][p][s] for s in panel]):.2f}% under H+. Cells that pass H+ and fail a public test: {n_hp_not_both:,}. "
                 f"Cells that pass both stored suites and fail H+: {n_both_not_hp:,}.")
    A.append("")
    # 8. sensitivity (SPEC 3.3)
    A.append("## 8. H+ without two groups of added tests")
    A.append("")
    tl = test_lists()
    n_tests = Counter(r["task"] for r in tl)
    hid_res = read_results("container_tests_hidden.csv")
    groups = {"a": ("without the tests whose rule is only a return annotation", {(r["task"], r["test"]) for r in tl if r["annotation_only"] == "yes"}),
              "b": ("without the tests that use a thread, a sleep, a timeout or a wait", {(r["task"], r["test"]) for r in tl if r["scheduling_or_wait"] == "yes"})}
    srows = []
    for key, (label, leave) in groups.items():
        again = read_results(f"container_hplus_{key}.csv") if (OUT / f"container_hplus_{key}.csv").exists() else {}
        memo, unknown = {}, 0
        for (task, h), r in res.items():
            v = passes_without(task, r, leave, n_tests, again)
            if v is None:
                # only a program that passes the hidden suite can pass the reduced suite, so only these count as open
                unknown += hid_res[(task, h)]["passed"] == "True"
                v = False
            memo[(task, h)] = v
        red = {}
        for c, g in C["G"].items():
            a = np.zeros((5, len(tasks)), dtype=bool)
            for k in range(5):
                for i, t in enumerate(tasks):
                    if g["program_present"][k, i]:
                        a[k, i] = True if t not in with_tests else memo[(t, g["sha256_final"][k, i])]
            red[c] = ch[c] & a
        for p in L.PROMPTS:
            m_h = np.mean([rate(ch[(s, p)]) for s in panel])
            m_hp = np.mean([rate(hp[(s, p)]) for s in panel])
            m_r = np.mean([rate(red[(s, p)]) for s in panel])
            r_r = {s: rate(red[(s, p)]) for s in panel}
            tau = L.kendall_b([R["hp"][p][s] for s in panel], [r_r[s] for s in panel])
            tau_h = L.kendall_b([R["hid"][p][s] for s in panel], [r_r[s] for s in panel])
            srows.append([label, len(leave), p, f"{m_h:.2f}", f"{m_hp:.2f}", f"{m_r:.2f}", f"{m_r - m_hp:+.2f}", f"{tau:.4f}", f"{tau_h:.4f}", unknown])
    A.append(L.md_table(["Suite", "Tests left out", "Prompt", "Hidden, panel mean %", "H+, panel mean %", "Reduced suite, panel mean %", "Reduced minus H+",
                         "Kendall tau-b with H+", "Kendall tau-b with hidden", "Programs that pass the hidden suite and count as failed without a result"], srows))
    A.append("")
    A.append("A program passes the reduced suite if it passes the hidden suite in the container and every added test that is not left out. For a program that passes the hidden suite and whose run "
             "on the added tests gave no result per test (time limit, or a run that did not end with test results), the result comes from a second run on the reduced suite "
             "(`container_hplus_a.csv`, `container_hplus_b.csv`).")
    A.append("")
    A.append("Full table of the pass rates: `hplus_rates.csv`.")
    (OUT / "hplus.md").write_text("\n".join(A) + "\n", encoding="utf-8")
    print("\n".join(A))


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd not in ("container", "screen", "hplus"):
        sys.exit(__doc__)
    C = L.load_corpus()
    if cmd == "screen":
        screen(C)
        return
    ch = container(C)
    if cmd == "hplus":
        hplus(C, ch)


if __name__ == "__main__":
    main()
