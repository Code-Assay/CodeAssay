#!/usr/bin/env python3
"""Mutation analysis checks added after the primary analysis (items 3, 8, 9 and 10).

Specification: reports/r3_fb3/SPEC_added_analyses.md, sections 7, 10, 11 and 12.

Reads   reports/v2/mutation_final/summary.csv, task*.json, mutants/*.md   final mutation run, 201 v2 tasks
        reports/mutation_validation_tests_hidden.json, mutation_validation_tests.json   v1 tasks
        reports/v2/survivors.md, reports/v2/mutants/*_tests.md             construction stage
        tasks/python/, tasks/categories_v2.json, tasks/manifest_v2.json, audit/v2/spec_register.csv
        .agent_runs/r3-pilot-*/tasks/python/                               task copies of the pilot runs
        the installed mutmut package (source text and version)
        git history, read only (git show, git log, git diff)
        reports/r3_fb3/mutant_sample/                                      the classified sample of 100 mutants
Writes  reports/r3_fb3/mutation.md                         the report
        reports/r3_fb3/mutation_scores.csv                 counts and score variants per task set and suite
        reports/r3_fb3/mutation_import_check.csv           one row per distinct stored survivor of the final run
        reports/r3_fb3/mutation_construction_rerun.csv     one row per code-class diff of the construction stage
        reports/r3_fb3/mutation_string_position.csv        string-only survivors by suite, category and position
        reports/r3_fb3/mutation_string_nonraise_full.csv   string-only survivors of the full suites outside a raise statement
        reports/r3_fb3/mutation_string_nonraise_hidden.csv the same for the hidden suites
        reports/r3_fb3/mutation_sample_strata.csv          strata of the sample of 100
        reports/r3_fb3/mutation_sample_check40.csv         check subsample, without the existing class
        reports/r3_fb3/mutation_sample_check40_key.csv     key of the check subsample
        reports/r3_fb3/mutation_version_facts.csv          one row per drafted v2 task
        reports/r3_fb3/NUMBERS_M.md                        numbers that the manuscript may quote

Run from the worktree root:
    .venv/bin/python scripts/ext/fb3_mutation.py
    .venv/bin/python scripts/ext/fb3_mutation.py --reuse-exec   (reads the two execution CSV files of an earlier run)

The mutation tool is not run. Two checks apply stored mutants to a scratch copy of a
reference solution in a temporary directory (see fb3_mutation_exec.py): the import check of
the final survivors, and the rerun of the construction-stage diffs. They are needed because
neither count is stored. Seeds: SEED_CHECK for the check subsample, SEED_SAMPLE and SEED_BOOT
are the seeds of the stored sample scripts and are used to reproduce their output. No
timestamp is written, so a rerun on the same data gives the same bytes, with one limit: the
exit code of a mutant whose test depends on timing can differ between runs.
"""
from __future__ import annotations

import ast
import builtins
import csv
import hashlib
import importlib.metadata
import importlib.util
import inspect
import json
import math
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext import fb3_mutation_exec as X  # noqa: E402
from ext import v2_survivors  # noqa: E402
from ext.v2_survivors import classify  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TASKS = ROOT / "tasks" / "python"
FINAL = ROOT / "reports" / "v2" / "mutation_final"
OUT = ROOT / "reports" / "r3_fb3"
SAMPLE_DIR = OUT / "mutant_sample"
SUITES = ("tests_hidden", "tests")
SNAME = {"tests_hidden": "hidden", "tests": "full"}
RATED, QUOTA, FROZEN = "d67eea10", "12cc0ef2", "v2-tasks-final"
PILOT = ["deepseek__deepseek-chat-v3-0324", "mistralai__mistral-small-2603", "qwen__qwen3-coder-30b-a3b-instruct"]
SEED_SAMPLE = 20261117   # seed of the stored sampling script (r2d_sample.py)
SEED_BOOT = 20261119     # seed of the stored task bootstrap (r4_mutant_cluster.py)
BOOT_DRAWS = 20000       # draws of the stored task bootstrap
SEED_CHECK = 20261123    # seed of the check subsample written here
CAP = 40                 # at most 40 survivor diffs are stored per task and suite (v2_validate.py)

# The git launcher in /usr/bin fails under an x86_64 interpreter on an arm64 machine, so the
# binary of the command line tools is called directly when it exists.
_CLT_GIT = Path("/Library/Developer/CommandLineTools/usr/bin/git")
GIT = str(_CLT_GIT) if _CLT_GIT.exists() else "git"

CHECKS: list[tuple[str, object, object]] = []   # (what, expected, found)
NUM: list[dict] = []


def check(what: str, expected, found) -> None:
    CHECKS.append((what, expected, found))


def num(item, quantity, value, unit, sample, where, prelim="", note="") -> None:
    NUM.append(dict(item=item, quantity=quantity, value=value, unit=unit, sample=sample, where=where,
                    prelim=prelim, note=note))


def git(*args: str) -> bytes:
    assert args[0] in ("show", "log", "diff"), "read-only git commands only"
    return subprocess.run([GIT, *args], cwd=ROOT, capture_output=True, check=True).stdout


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def source_line(path: Path, pattern: str, nth: int = 0) -> tuple[int, str]:
    """1-based line number and text of the nth line of a file that contains the pattern."""
    hits = [(i, l.rstrip("\n")) for i, l in enumerate(path.read_text(encoding="utf-8").split("\n"), 1) if pattern in l]
    return hits[nth]


def tnum(t: str) -> int:
    return int(t[4:])


def f3(x: float) -> str:
    return f"{x:.3f}"


def f4(x: float) -> str:
    return f"{x:.4f}"


# ------------------------------------------------------------------ item 9

def load_final() -> dict:
    rows = read_csv(FINAL / "summary.csv")
    for r in rows:
        for k in ("total", "killed", "survived", "timeout_mutants", "suspicious"):
            r[k] = int(r[k])
    # summary.csv against the per-task files it was built from
    bad = 0
    for r in rows:
        j = json.loads((FINAL / f"{r['task']}.json").read_text())[r["suite"]]
        if any(j[k] != r[k] for k in ("total", "killed", "survived", "timeout_mutants", "suspicious")) or j["status"] != r["status"]:
            bad += 1
    check("rows of summary.csv that differ from the per-task JSON files", 0, bad)
    return {s: [r for r in rows if r["suite"] == s] for s in SUITES}


def totals(rows: list[dict]) -> dict:
    return {k: sum(int(r[k]) for r in rows) for k in ("total", "killed", "timeout_mutants", "suspicious", "survived")}


def stored_survivors() -> dict:
    """(suite) -> {(task, mutant id): diff} from the stored diff files of the final run."""
    out = {s: {} for s in SUITES}
    for s in SUITES:
        for f in sorted((FINAL / "mutants").glob(f"*_{s}.md"), key=lambda p: tnum(p.name.split("_")[0])):
            t = f.name.split("_")[0]
            for mid, d in X.blocks(f):
                out[s][(t, mid)] = d
    return out


def run_import_check(surv: dict, reuse: bool) -> list[dict]:
    path = OUT / "mutation_import_check.csv"
    if reuse and path.exists():
        return read_csv(path)
    distinct = {}
    for s in SUITES:
        for k, d in surv[s].items():
            distinct.setdefault(k, d)
    items = [(t, m, d, tuple(s for s in SUITES if (t, m) in surv[s]))
             for (t, m), d in sorted(distinct.items(), key=lambda kv: (tnum(kv[0][0]), int(kv[0][1])))]
    res = X.pmap(X.import_check, items)
    hdr = ["task", "mutant", "in_hidden_list", "in_full_list", "class", "applied", "patch_ok", "same_as_patch", "first_line",
           "import_status", "error", "rc_tests_hidden", "rc_tests", "runner_last_line"]
    rows = []
    for (t, m, d, _), r in zip(items, res):
        rows.append([t, m, int((t, m) in surv["tests_hidden"]), int((t, m) in surv["tests"]), classify(d), r["applied"],
                     r["patch_ok"], r["same_as_patch"], r["first_line"], r["import_status"], r["error"],
                     r["rc_tests_hidden"], r["rc_tests"], r["runner_last_line"]])
    write_csv(path.name, hdr, rows)
    return read_csv(path)


def run_construction(reuse: bool) -> list[dict]:
    path = OUT / "mutation_construction_rerun.csv"
    if reuse and path.exists():
        return read_csv(path)
    items = []
    for f in sorted((ROOT / "reports" / "v2" / "mutants").glob("*_tests.md"), key=lambda p: tnum(p.name.split("_")[0])):
        t = f.name.split("_")[0]
        for mid, d in X.blocks(f):
            items.append((t, mid, d, classify(d)))
    code = [(t, m, d) for t, m, d, k in items if k == "code"]
    res = {(r["task"], r["mutant"]): r for r in X.pmap(X.construction_rerun, code)}
    fin = defaultdict(set)
    for f in sorted((FINAL / "mutants").glob("*_tests.md")):
        for mid, d in X.blocks(f):
            fin[f.name.split("_")[0]].add(X.changed_lines(d))
    hdr = ["task", "mutant", "class", "patch_ok", "pytest_rc", "last_line", "same_change_survives_final_full_suite"]
    rows = []
    for t, m, d, k in items:
        r = res.get((t, m), {})
        rows.append([t, m, k, r.get("patch_ok", ""), r.get("pytest_rc", ""), r.get("last_line", ""),
                     int(X.changed_lines(d) in fin[t])])
    write_csv(path.name, hdr, rows)
    return read_csv(path)


# ------------------------------------------------------------------ item 8

def exception_names(tree: ast.Module) -> set[str]:
    names = {n for n in dir(builtins) if isinstance(getattr(builtins, n), type) and issubclass(getattr(builtins, n), BaseException)}
    grew = True
    while grew:
        grew = False
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name not in names:
                bases = {getattr(b, "id", getattr(b, "attr", "")) for b in node.bases}
                if bases & names:
                    names.add(node.name)
                    grew = True
    return names


_EXC_SUFFIX = re.compile(r"(Error|Exception|Warning)$")


def position(task: str, diff: str) -> dict:
    """Position of the changed literal in the syntax tree of the reference solution."""
    src = (TASKS / task / "src" / "solution.py").read_text(encoding="utf-8")
    _, first = X.apply_diff(src, diff)
    minus, plus = X.changed_lines(diff)
    k = next(i for i, (a, b) in enumerate(zip(minus, plus)) if a != b)
    line_no, a, b = first + k, minus[k], plus[k]
    col = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    bcol = len(a[:col].encode("utf-8"))
    tree = ast.parse(src)
    parent = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            parent[c] = n
    pos = (line_no, bcol)
    inside = [n for n in ast.walk(tree) if hasattr(n, "lineno") and hasattr(n, "end_lineno")
              and (n.lineno, n.col_offset) <= pos < (n.end_lineno, n.end_col_offset)]
    if not inside:
        raise RuntimeError(f"{task}: no node at line {line_no}")
    node = max(inside, key=lambda n: (n.lineno, n.col_offset, -n.end_lineno, -n.end_col_offset))
    exc = exception_names(tree)
    in_raise = in_ctor = False
    n = node
    while n is not None:
        if isinstance(n, ast.Raise):
            in_raise = True
        if isinstance(n, ast.Call):
            name = getattr(n.func, "id", getattr(n.func, "attr", "")) or ""
            if name in exc or _EXC_SUFFIX.search(name):
                in_ctor = True
        n = parent.get(n)
    span = any(isinstance(n, ast.Raise) and n.lineno <= line_no <= n.end_lineno for n in ast.walk(tree))
    pos_label = "raise_statement" if in_raise else "exception_constructor" if in_ctor else "elsewhere"
    return dict(position=pos_label, line_no=line_no, line=a, mutated=b, raise_by_line_span=span)


# ------------------------------------------------------------------ item 10

def wilson(p: float, n: float, z: float = 1.959963984540054) -> tuple[float, float]:
    cen = (p + z * z / (2 * n)) / (1 + z * z / n)
    hw = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return cen - hw, cen + hw


def kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return (po - pe) / (1 - pe)


_STR_SAMPLE = re.compile(r"""('''.*?'''|\"\"\".*?\"\"\"|'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*")""", re.S)


def classify_sample_script(diff: str) -> str:
    """The copy of the rule in the stored sampling script (r2d_sample.py). Its pattern also covers
    triple-quoted strings. Used only to redraw the sample."""
    minus, plus = X.changed_lines(diff)
    same = len(minus) == len(plus) and all(_STR_SAMPLE.sub('""', x) == _STR_SAMPLE.sub('""', y) for x, y in zip(minus, plus))
    return "string" if same else "code"


# ------------------------------------------------------------------ main

def main() -> None:
    reuse = "--reuse-exec" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    md: list[str] = []
    cat = json.loads((ROOT / "tasks" / "categories_v2.json").read_text())
    manifest = sorted(json.loads((ROOT / "tasks" / "manifest_v2.json").read_text()), key=tnum)
    cats = sorted(set(cat[t] for t in manifest))

    # ================================================================ 1. item 9
    fin = load_final()
    surv = stored_survivors()
    statuses = Counter(r["status"] for s in SUITES for r in fin[s])
    tot = {s: totals(fin[s]) for s in SUITES}
    v1 = {}
    for s, fn in (("tests_hidden", "mutation_validation_tests_hidden.json"), ("tests", "mutation_validation_tests.json")):
        d = json.loads((ROOT / "reports" / fn).read_text())
        v1[s] = dict(rows=d, **totals(d), tasks=len(d), statuses=Counter(r["status"] for r in d))

    imp = run_import_check(surv, reuse)
    imp_fail = [r for r in imp if r["import_status"] == "import_fail"]
    imp_by_suite = {s: [r for r in imp_fail if r["rc_" + s] not in ("0", "1")] for s in SUITES}   # the tool counts only exit code 1 as a failing test
    IF = {s: len(imp_by_suite[s]) for s in SUITES}
    LISTCOL = {"tests_hidden": "in_hidden_list", "tests": "in_full_list"}
    # every stored survivor whose runner command ends with an exit code other than 0 and 1 on rerun
    ep_rows = {s: [r for r in imp if r["rc_" + s] not in ("", "0", "1") and (r[LISTCOL[s]] == "1" or r["import_status"] == "import_fail")] for s in SUITES}
    EP = {s: len(ep_rows[s]) for s in SUITES}
    rc_listed = {s: Counter(r["rc_" + s] for r in imp if r[LISTCOL[s]] == "1") for s in SUITES}
    fail_now = {s: [r for r in imp if r[LISTCOL[s]] == "1" and r["rc_" + s] == "1"] for s in SUITES}
    not_applied = [r for r in imp if r["import_status"] == "not_applied"]
    base_fail = sum(1 for t in manifest if X.baseline_import(t) != 0)

    def variants(t: dict, known_imp: int | None, known_ep: int | None = None) -> dict:
        T, K, TO, SU = t["total"], t["killed"], t["timeout_mutants"], t["suspicious"]
        v = dict(reported=(K + TO) / T, killed_only=(K) / T, susp_detected=(K + TO + SU) / T)
        v["exec_detected"] = (K + TO + SU + known_imp) / T if known_imp is not None else None
        v["exec_all_detected"] = (K + TO + SU + known_ep) / T if known_ep is not None else None
        return v

    var = {("v2", s): variants(tot[s], IF[s], EP[s]) for s in SUITES}
    var.update({("v1", s): variants(v1[s], None) for s in SUITES})
    rows = []
    for ts in ("v2", "v1"):
        for s in SUITES:
            t = tot[s] if ts == "v2" else v1[s]
            v = var[(ts, s)]
            rows.append([ts, SNAME[s], len(fin[s]) if ts == "v2" else v1[s]["tasks"], t["total"], t["killed"], t["timeout_mutants"],
                         t["suspicious"], t["survived"], IF[s] if ts == "v2" else "", EP[s] if ts == "v2" else "",
                         t["killed"] + t["timeout_mutants"],
                         f4(v["reported"]), f4(v["killed_only"]), f4(v["susp_detected"]),
                         f4(v["exec_detected"]) if v["exec_detected"] is not None else "",
                         f4(v["exec_all_detected"]) if v["exec_all_detected"] is not None else ""])
    write_csv("mutation_scores.csv", ["task_set", "suite", "tasks", "total", "killed", "time_limit", "suspicious", "survived",
                                       "known_import_failures_among_stored_survivors",
                                       "stored_survivors_with_runner_exit_code_other_than_0_and_1", "detected_as_reported",
                                       "score_reported", "score_time_limit_undetected", "score_suspicious_detected",
                                       "score_suspicious_and_import_failures_detected",
                                       "score_suspicious_and_all_exit_code_problems_detected"], rows)

    for s, exp in (("tests_hidden", (11971, 9187, 154, 34, 2596, "0.780")), ("tests", (11971, 10373, 168, 22, 1408, "0.881"))):
        t = tot[s]
        check(f"v2 {SNAME[s]} suites: total, killed, time limit, suspicious, survived (Table 4)", exp[:5],
              (t["total"], t["killed"], t["timeout_mutants"], t["suspicious"], t["survived"]))
        check(f"v2 {SNAME[s]} suites: reported score", exp[5], f3(var[("v2", s)]["reported"]))
    check("v1 hidden suites: reported score", "0.748", f3(var[("v1", "tests_hidden")]["reported"]))
    check("v1 full suites: reported score", "0.826", f3(var[("v1", "tests")]["reported"]))
    check("v2 tasks in the final run", 201, len(fin["tests"]))
    check("v1 tasks with a stored result", 185, v1["tests"]["tasks"])

    mm = ROOT / ".venv" / "lib" / "python3.12" / "site-packages" / "mutmut"
    mm = Path(importlib.util.find_spec("mutmut").origin).parent if importlib.util.find_spec("mutmut") else mm
    mver = importlib.metadata.version("mutmut")
    rel = mm.relative_to(ROOT) if mm.is_relative_to(ROOT) else mm
    L_to = source_line(mm / "__init__.py", "timeout=config.baseline_time_elapsed * 10")
    L_ret = source_line(mm / "__init__.py", "return returncode != 1")
    L_exc = source_line(mm / "__init__.py", "except TimeoutError:")
    L_bad = source_line(mm / "__init__.py", "return BAD_TIMEOUT")
    L_su1 = source_line(mm / "__init__.py", "if not survived and time_elapsed > config.test_time_base + (")
    L_su3 = source_line(mm / "__init__.py", "return OK_SUSPICIOUS")
    L_raise = source_line(mm / "__init__.py", "raise TimeoutError(")
    L_timer = source_line(mm / "__init__.py", "timer = Timer(timeout, kill, [process])")
    L_mult = source_line(mm / "__main__.py", "'--test-time-multiplier', default=2.0")
    L_base = source_line(mm / "__main__.py", "'--test-time-base', default=0.0")
    L_help = source_line(mm / "__main__.py", "Suspicious.")
    L_bt = source_line(mm / "__main__.py", "baseline_time_elapsed = time() - start_time")
    L_exit8 = source_line(mm / "__init__.py", "8 if one or more mutants")
    vv = ROOT / "scripts" / "ext" / "v2_validate.py"
    L_run = source_line(vv, '"-m", "mutmut", "run"')
    L_score = source_line(vv, '"score": round((killed + timeout_m) / total, 4)')
    L_lim = source_line(vv, "def mutation_with_survivors(task_dir: Path, suite: str, timeout: int = 900)")
    L_cap = source_line(vv, "for mid in ids[:40]:")
    help_text = re.sub(r"\s+", " ", L_help[1].replace("{suspicious}", "")).strip()
    susp_text = "\n".join((mm / "__init__.py").read_text(encoding="utf-8").split("\n")[L_su1[0] - 1:L_su3[0]])
    has_baseline = any("baseline" in k or "seconds" in k for s in SUITES for k in json.loads((FINAL / f"{manifest[0]}.json").read_text())[s])

    diffs_n = {s: len(surv[s]) for s in SUITES}
    nodiff = {s: tot[s]["survived"] - diffs_n[s] for s in SUITES}
    capped = {s: sorted([r["task"] for r in fin[s] if r["survived"] > CAP], key=tnum) for s in SUITES}
    cls = {s: Counter(classify(d) for d in surv[s].values()) for s in SUITES}
    check("full suites: survivors with a stored diff, string-only, code", (1407, 1017, 390), (diffs_n["tests"], cls["tests"]["string"], cls["tests"]["code"]))
    check("hidden suites: survivors with a stored diff, string-only, code", (2515, 1252, 1263),
          (diffs_n["tests_hidden"], cls["tests_hidden"]["string"], cls["tests_hidden"]["code"]))
    same_id_same_diff = sum(1 for k in surv["tests"] if k in surv["tests_hidden"] and X.changed_lines(surv["tests"][k]) != X.changed_lines(surv["tests_hidden"][k]))
    check("mutants stored for both suites whose diff differs between the two files", 0, same_id_same_diff)

    # construction stage
    con = run_construction(reuse)
    recrows = [l.split("|") for l in (ROOT / "reports" / "v2" / "survivors.md").read_text().splitlines() if re.match(r"\| task\d", l)]
    rec = {r[1].strip(): tuple(int(x) for x in r[2:6]) for r in recrows}   # survivors, string, detected, code
    rec_tot = tuple(sum(v[i] for v in rec.values()) for i in range(4))
    check("construction stage: survivors, string-only, detected on direct run, code (survivors.md)", (1503, 1007, 133, 363), rec_tot)
    by = defaultdict(Counter)
    for r in con:
        c = by[r["task"]]
        c["n"] += 1
        c["string"] += r["class"] == "string"
        if r["class"] == "code":
            nz = r["patch_ok"] == "1" and r["pytest_rc"] != "0"
            c["det"] += nz
    same_tasks = [t for t in rec if (by[t]["n"], by[t]["string"], by[t]["det"]) == rec[t][:3]]
    diff_tasks = sorted([t for t in rec if t not in same_tasks], key=tnum)
    rec_det_tasks = [t for t in rec if rec[t][2] > 0]
    in_rec = [r for r in con if r["class"] == "code" and r["patch_ok"] == "1" and r["pytest_rc"] != "0" and r["task"] in rec_det_tasks]
    out_rec = [r for r in con if r["class"] == "code" and r["patch_ok"] == "1" and r["pytest_rc"] != "0" and r["task"] not in rec_det_tasks]
    rc_in = Counter(r["pytest_rc"] for r in in_rec)
    rc_in_final = Counter((r["pytest_rc"], r["same_change_survives_final_full_suite"]) for r in in_rec)
    patch_failed = sum(1 for r in con if r["class"] == "code" and r["patch_ok"] != "1")
    hist = []
    for line in git("log", "--format=%h %ad", "--date=format:%Y-%m-%d %H:%M", "--reverse", "--", "reports/v2/survivors.md").decode().splitlines():
        h, when = line.split(" ", 1)
        last = git("show", f"{h}:reports/v2/survivors.md").decode().strip().splitlines()[-1]
        hist.append((h, when, [x.strip() for x in last.split("|")[2:6]]))
    surv_commit = hist[-1][0]
    surv_time = git("log", "-1", "--format=%at", surv_commit).decode().strip()
    late = {}
    for t in diff_tasks:
        l = git("log", "-1", "--format=%h %at %ad", "--date=format:%Y-%m-%d %H:%M", "--", f"tasks/python/{t}/tests/test_solution.py",
                f"tasks/python/{t}/src/solution.py").decode().strip().split(" ", 2)
        late[t] = (l[0], int(l[1]) >= int(surv_time), l[2])

    md += ["# Mutation analysis: checks added after the primary analysis (items 3, 8, 9, 10)", "",
           "Script: `scripts/ext/fb3_mutation.py` with the helper `scripts/ext/fb3_mutation_exec.py`. "
           "Specification: `reports/r3_fb3/SPEC_added_analyses.md`, sections 7, 10, 11 and 12. "
           "All analyses here are descriptive or sensitivity checks that were added after the primary analysis. The mutation tool was not run again.", "",
           "REPRODUCTION_PLACEHOLDER", "",
           "## 1. Item 9. Mutation score, time limits and execution problems", "",
           "### 1.1 Counts per status", "",
           "Data: `reports/v2/mutation_final/summary.csv` (201 v2 tasks, both suites, checked against the 201 per-task JSON files) and, "
           "for the v1 tasks, `reports/mutation_validation_tests_hidden.json` and `reports/mutation_validation_tests.json` (185 tasks). "
           f"Every row has the run status `ok` ({statuses['ok']} of {sum(statuses.values())} v2 rows, {v1['tests']['statuses']['ok'] + v1['tests_hidden']['statuses']['ok']} of 370 v1 rows).", "",
           "| Status of the tool | v2 hidden | v2 full | v1 hidden | v1 full |", "|---|---|---|---|---|"]
    lab = (("killed", "Killed (`ok_killed`)"), ("timeout_mutants", "Time limit (`bad_timeout`)"), ("suspicious", "Suspicious (`ok_suspicious`)"),
           ("survived", "Survived (`bad_survived`)"), ("total", "Total"))
    for k, name in lab:
        md.append(f"| {name} | {tot['tests_hidden'][k]:,} | {tot['tests'][k]:,} | {v1['tests_hidden'][k]:,} | {v1['tests'][k]:,} |")
    md += ["",
           "The stored records hold these four statuses only. The tool has two more, `skipped` and `untested`. The project code reads the four "
           "above from the cache of the tool and sets the total to their sum (`scripts/ext/v2_validate.py`, function `mutation_with_survivors`), "
           "so a skipped or untested mutant would not appear in the records. Whether any existed cannot be seen from the stored data.", "",
           f"Tasks with at least one time limit: {sum(r['timeout_mutants'] > 0 for r in fin['tests_hidden'])} (hidden) and {sum(r['timeout_mutants'] > 0 for r in fin['tests'])} (full) of 201. "
           f"Tasks with at least one suspicious mutant: {sum(r['suspicious'] > 0 for r in fin['tests_hidden'])} and {sum(r['suspicious'] > 0 for r in fin['tests'])}. "
           "The five tasks with the most time limits, hidden then full: "
           + "; ".join(f"{r['task']} {r['timeout_mutants']} and {next(x['timeout_mutants'] for x in fin['tests'] if x['task'] == r['task'])}"
                       for r in sorted(fin["tests_hidden"], key=lambda r: (-r["timeout_mutants"], tnum(r["task"])))[:5]) + ".", ""]

    md += ["### 1.2 Score variants", "",
           "Scores are pooled over tasks (sum of counts over the sum of totals), as in the manuscript. File: `mutation_scores.csv`.", "",
           "| Variant | v2 hidden | v2 full | v1 hidden | v1 full |", "|---|---|---|---|---|"]

    def row(name, key, digits=3):
        cells = []
        for ts in ("v2", "v1"):
            for s in SUITES:
                v = var[(ts, s)][key]
                cells.append("not available" if v is None else f"{v:.{digits}f} ({v:.4f})")
        return f"| {name} | " + " | ".join(cells) + " |"
    md += [row("Reported: (killed + time limit) / total", "reported"),
           row("Time limits counted as undetected: killed / total", "killed_only"),
           row("Suspicious counted as detected: (killed + time limit + suspicious) / total", "susp_detected"),
           row("Execution problems counted as detected: (killed + time limit + suspicious + known import failures) / total", "exec_detected"),
           row("The same with every stored survivor whose test command ends with an exit code other than 0 and 1 (section 1.5)", "exec_all_detected"), "",
           f"Known import failures among the stored survivors of the v2 tasks: {IF['tests_hidden']} (hidden) and {IF['tests']} (full), see 1.5. "
           f"Stored survivors whose test command ends with an exit code other than 0 and 1 on rerun, import failures included: {EP['tests_hidden']} and {EP['tests']}. "
           "The fourth row is the variant of the specification. The fifth row is an addition (see `DEPARTURES.md`). "
           "No survivor diff is stored for the v1 tasks, so the last two variants cannot be computed for them. "
           "For v1 the row with suspicious mutants counted as detected is the nearest available value.", "",
           "Change against the reported score, in points of the score times 100: "
           + "; ".join(f"{ts} {SNAME[s]}: time limits as undetected {100 * (var[(ts, s)]['killed_only'] - var[(ts, s)]['reported']):+.2f}, "
                       + (f"execution problems as detected {100 * (var[(ts, s)]['exec_detected'] - var[(ts, s)]['reported']):+.2f}" if var[(ts, s)]["exec_detected"] is not None
                          else f"suspicious as detected {100 * (var[(ts, s)]['susp_detected'] - var[(ts, s)]['reported']):+.2f}")
                       for ts in ("v2", "v1") for s in SUITES) + ".", ""]

    md += ["### 1.3 The time limit rule", "",
           f"Installed version: mutmut {mver} (`{rel}`, also pinned in `requirements-r3.txt`).", "",
           f"- The project sets no time option. `scripts/ext/v2_validate.py` line {L_run[0]} calls `mutmut run` with `--paths-to-mutate`, `--tests-dir`, `--no-progress` and `--runner` only.",
           f"- `{rel}/__init__.py` line {L_to[0]}: `{L_to[1].strip()}`. The test command is stopped when it has run for ten times the baseline time.",
           f"- The baseline is the wall time of one run of the test command on the unchanged solution, measured by the tool at the start of each run (`{rel}/__main__.py` line {L_bt[0]}: `{L_bt[1].strip()}`). It includes the start of the interpreter and of pytest.",
           f"- A timer kills the process at the limit (`__init__.py` line {L_timer[0]}), the reading loop then raises `TimeoutError` (line {L_raise[0]}), and the mutant gets the status `bad_timeout` (lines {L_exc[0]} and {L_bad[0]}).",
           f"- The baseline time was not stored. The per-task JSON files of the final run hold {'a' if has_baseline else 'no'} time field. So the limit cannot be given in seconds, only as ten times the baseline of each task and suite.",
           f"- A separate limit of 900 seconds applies to the whole tool run of one task and suite (`v2_validate.py` line {L_lim[0]}). No run reached it, since every row has the status `ok`.",
           f"- Counting rule of the project: `v2_validate.py` line {L_score[0]}, `{L_score[1].strip().rstrip(',')}`.",
           "- The limit is a wall time, so the count of time limits depends on the load of the machine and may not repeat exactly.", ""]

    md += ["### 1.4 The meaning of \"suspicious\"", "",
           f"`{rel}/__init__.py` lines {L_su1[0]} to {L_su3[0]}:", "", "```python", susp_text, "```", "",
           f"`survived` is the return value of `tests_pass` (line {L_ret[0]}: `{L_ret[1].strip()}`), so `not survived` means that the test command ended with exit code 1, which is the pytest code for a failing test. "
           f"The defaults are `--test-time-multiplier 2.0` and `--test-time-base 0.0` (`{rel}/__main__.py` lines {L_mult[0]} and {L_base[0]}), and the project does not change them. "
           "A mutant is therefore labeled suspicious when a test failed and the run took more than twice the baseline time, and less than the time limit. "
           f"The help text of the tool reads: \"{help_text}\" (`__main__.py` line {L_help[0]}), and the exit code list says \"{L_exit8[1].strip().lstrip('* ')}\" (`__init__.py` line {L_exit8[0]}). "
           "Neither text says that the tests failed, but the code assigns the label only in that case. "
           "The caption of Table 4 in the manuscript (\"whose test run was slow and did not fail\") does not match the code. "
           f"The {tot['tests_hidden']['suspicious']} (hidden) and {tot['tests']['suspicious']} (full) suspicious mutants of the v2 tasks were detected by a failing test and are counted as undetected in the reported score.", ""]

    n_distinct = len(imp)
    n_applied = sum(r["applied"] == "1" for r in imp)
    patch_ok = sum(r["patch_ok"] == "1" for r in imp)
    patch_same = sum(r["same_as_patch"] == "1" for r in imp)
    errs = Counter(r["error"].split(":")[0] for r in imp_fail)
    rc_pairs = Counter((r["rc_tests_hidden"], r["rc_tests"]) for r in imp_fail)
    imp_tasks = sorted({r["task"] for r in imp_fail}, key=tnum)
    imp_lists = Counter((r["in_hidden_list"], r["in_full_list"]) for r in imp_fail)
    imp_class = Counter(r["class"] for r in imp_fail)
    md += ["### 1.5 Import failures among the stored survivors", "",
           f"Why they occur: `tests_pass` returns `returncode != 1` (`__init__.py` line {L_ret[0]}). pytest ends with exit code 2 when the test module cannot be collected, "
           "for example when the mutated solution fails at import. The tool then records the mutant as survived.", "",
           "Method of preliminary check B: apply each stored survivor diff to a scratch copy of the reference solution and import the module `src.solution`. "
           "Here the same method was used with two changes. The diff is applied by a small function that checks the removed line against the source, "
           "because the stored diffs were stripped at both ends and the `patch` program refuses those that end in a blank context line. "
           "And the runner command of the tool (`python -m pytest -x -q -p no:cacheprovider`) is run on the mutant, on each suite whose stored list holds it and on both suites when the import fails, and the exit code is kept. "
           "File: `mutation_import_check.csv`.", "",
           f"- Distinct stored survivors (task and mutant number, both suites together): {n_distinct:,}. Applied: {n_applied:,}. Not applied: {len(not_applied)}.",
           f"- The `patch` program applied {patch_ok:,} of them, and the result is byte-identical to the result of the function in {patch_same:,} of these {patch_ok:,} cases. "
           f"The other {n_applied - patch_ok} could be applied by the function only (preliminary check B left 46 unchecked).",
           f"- Import fails for {len(imp_fail)} mutants on {len(imp_tasks)} tasks ({', '.join(f'{k} {v}' for k, v in sorted(errs.items(), key=lambda kv: -kv[1]))}). "
           f"Class by the string rule: {imp_class['code']} code, {imp_class['string']} string-only.",
           "- Exit codes of the runner command on these mutants (hidden, full): " + ", ".join(f"({a}, {b}) for {v}" for (a, b), v in sorted(rc_pairs.items())) + ".",
           "- Exit codes of the runner command on all stored survivors: "
           + "; ".join(f"{SNAME[s]} list ({diffs_n[s]:,} mutants) " + ", ".join(f"code {k} for {v:,}" for k, v in sorted(rc_listed[s].items())) for s in SUITES) + ".",
           f"- Exit code other than 0 and 1 (the tool records these as survived although no test ran to the end): {EP['tests_hidden']} for the hidden suites and {EP['tests']} for the full suites. "
           f"{EP['tests_hidden'] - IF['tests_hidden']} and {EP['tests'] - IF['tests']} of them import without error. They are: "
           + (", ".join(sorted({f"{r['task']} mutant {r['mutant']} ({r['runner_last_line'] or 'process ended by a signal, exit code ' + r['rc_tests']})" for s in SUITES for r in ep_rows[s] if r["import_status"] != "import_fail"})) or "none") + ".",
           f"- Exit code 1 on rerun (a test fails now, although the tool recorded the mutant as survived): {len(fail_now['tests_hidden'])} for the hidden suites and {len(fail_now['tests'])} for the full suites"
           + (" (" + ", ".join(f"{t} mutants {', '.join(sorted({r['mutant'] for s in SUITES for r in fail_now[s] if r['task'] == t}, key=int))}"
                               for t in sorted({r['task'] for s in SUITES for r in fail_now[s]}, key=tnum)) + "). "
              + f"{sum(r['first_line'] == '1' for s in SUITES for r in fail_now[s])} of these {len(fail_now['tests_hidden']) + len(fail_now['tests'])} list entries change the first line of the solution file. "
              "The test output shows an ordinary failing assertion, and a second rerun gave the same exit codes. So the frozen tests detect these mutants today, and the stored status of the tool does not match. "
              "The reason was not found in the stored data or in the source of the tool, and the tool was not run again to look for it. "
              f"If they were counted as detected as well, the scores would be {(tot['tests_hidden']['killed'] + tot['tests_hidden']['timeout_mutants'] + tot['tests_hidden']['suspicious'] + EP['tests_hidden'] + len(fail_now['tests_hidden'])) / tot['tests_hidden']['total']:.4f} (hidden) "
              f"and {(tot['tests']['killed'] + tot['tests']['timeout_mutants'] + tot['tests']['suspicious'] + EP['tests'] + len(fail_now['tests'])) / tot['tests']['total']:.4f} (full)."
              if fail_now["tests_hidden"] or fail_now["tests"] else "."),
           f"- Stored lists that hold them (hidden list, full list): " + ", ".join(f"({a}, {b}) for {v}" for (a, b), v in sorted(imp_lists.items())) + ".",
           (f"- Control: the unchanged reference solution imports without error for {201 - base_fail} of 201 tasks." if base_fail is not None else "- Control run skipped (`--reuse-exec`)."),
           f"- Tasks: {', '.join(f'{t} ({sum(r['task'] == t for r in imp_fail)})' for t in imp_tasks)}.", "",
           f"Is the count a minimum? Yes. (a) {nodiff['tests_hidden']} survivors of the hidden suites and {nodiff['tests']} of the full suites have no stored diff, because at most {CAP} diffs are stored per task and suite "
           f"(`v2_validate.py` line {L_cap[0]}; hidden: {', '.join(f'{t} ({next(r['survived'] for r in fin['tests_hidden'] if r['task'] == t)})' for t in capped['tests_hidden'])}; full: {', '.join(capped['tests'])}). "
           "(b) The import check finds failures at import of the module only. The rerun of the runner command shows whether other stored survivors end with an exit code other than 0 and 1 (see the list above). "
           f"So the manuscript should say \"at least {IF['tests_hidden']}\" for import failures.", "",
           "Check of the method. The count rests on execution today, on the frozen task files, with the project Python. `git diff v2-tasks-final -- tasks/python` is empty, "
           "so the files are those of the final run. An import failure does not depend on the suite, and the exit codes above agree with that. "
           f"Preliminary check B found 28 import failures with 46 diffs unchecked. The count here is {len(imp_fail)} with {len(not_applied)} unchecked. The exit codes come from one rerun and can differ on another machine or under load for tests that depend on timing.", ""]

    md += ["### 1.6 The 133 construction-stage survivors \"detected on direct run\"", "",
           "What the records say. `reports/v2/survivors.md` (written by `scripts/ext/v2_survivors.py`) holds one row per task with four counts, and the totals "
           f"{rec_tot[0]:,} survivors of the full suites, {rec_tot[1]:,} string-only, {rec_tot[2]} detected on direct run, {rec_tot[3]} code. "
           f"The {rec_tot[2]} lie on {len(rec_det_tasks)} of the {len(rec)} listed tasks. The file does not name the mutants, and it stores neither an exit code nor an output. "
           "The rule (`v2_survivors.py`, `detected_when_applied`) applies the diff with `patch`, runs the full suite, and returns true for any exit code other than 0. "
           "It does not separate a failed import from a failed test. No other record of the cause was found.", "",
           "History of the file (`git log`, `git show`), totals of the last row at each commit:", "",
           "| Commit | Date | Survivors | String-only | Detected on direct run | Code |", "|---|---|---|---|---|---|"]
    md += [f"| `{h}` | {when} | {v[0]} | {v[1]} | {v[2]} | {v[3]} |" for h, when, v in hist]
    md += ["",
           "Rerun of the stored diffs. The construction-stage diffs are still stored (`reports/v2/mutants/*_tests.md`). Each of the "
           f"{sum(r['class'] == 'code' for r in con)} diffs that are not string-only was applied to the frozen task files with the steps of `detected_when_applied`, and the exit code was kept "
           "(`mutation_construction_rerun.csv`). This is an execution today, not a stored result.", "",
           f"- The per-task counts of `survivors.md` (survivors, string-only, detected) are reproduced for {len(same_tasks)} of the {len(rec)} tasks, among them all {len(rec_det_tasks)} tasks with a recorded count above zero. "
           f"The exit codes of the {len(in_rec)} detected mutants on these {len(rec_det_tasks)} tasks: "
           + ", ".join(f"code {k} for {v}" for k, v in sorted(rc_in.items(), key=lambda kv: kv[0])) + ".",
           f"- Exit code 2 (the test module cannot be collected, here a failure at import of the mutated solution): {rc_in.get('2', 0)}. "
           f"All {rc_in_final.get(('2', '1'), 0)} of them are also survivors of the final run. These are the cases that the sentence in the manuscript describes.",
           f"- Exit code 1 (a test fails): {rc_in.get('1', 0)}. Of these, {rc_in_final.get(('1', '0'), 0)} are not among the survivors of the full suites in the final run, "
           f"so the tool itself detects them with the frozen tests, and {rc_in_final.get(('1', '1'), 0)} are.",
           "- Other exit codes: " + (", ".join(f"code {k} for {v} ({', '.join(r['task'] + ' mutant ' + r['mutant'] for r in in_rec if r['pytest_rc'] == k)})" for k, v in sorted(rc_in.items()) if k not in ("1", "2")) or "none") + ".",
           f"- On the other {len(diff_tasks)} tasks the rerun finds {len(out_rec)} detected mutants where the record has 0 "
           f"(exit codes: {', '.join(f'code {k} for {v}' for k, v in sorted(Counter(r['pytest_rc'] for r in out_rec).items()))}). "
           f"For {sum(v[1] for v in late.values())} of these {len(diff_tasks)} tasks the tests or the solution were last changed in the commit that holds the last `survivors.md` (`{surv_commit}`) or in a later one, so the record was written before the last edits.",
           f"- `patch` refused {patch_failed} of the code-class diffs. The rule counts these as not detected.", "",
           "Reading. The stored data seem to give the cause for most of the 133. "
           f"About a quarter ({rc_in.get('2', 0)}) are failures at import that the tool lists as survivors. "
           f"Most of the others ({rc_in.get('1', 0)}) fail an ordinary test of the frozen suite. "
           "The diffs come from tool runs that are older than the tests in the frozen files, and the classification script was run again after tests had been added "
           "(the detected total moves between commits in the table above, while the tool was not rerun for every task). "
           "A mutant that a later test kills then fails on direct run. This points towards \"killed by a test that was added after the tool run\" as the main cause, not a misreport of the tool. "
           "The stored data do not hold the test files as they were at each tool run, so this cannot be shown mutant by mutant, and the split above is by today's exit code.", ""]

    # ================================================================ 2. item 8
    src_cls = inspect.getsource(v2_survivors.classify)
    ln_cls = inspect.getsourcelines(v2_survivors.classify)[1]
    L_str = source_line(Path(v2_survivors.__file__), "_STR = re.compile")
    ln_strip = inspect.getsourcelines(v2_survivors.strip_strings)[1]
    posrows = {s: [] for s in SUITES}
    for s in SUITES:
        for (t, m), d in surv[s].items():
            if classify(d) != "string":
                continue
            p = position(t, d)
            p.update(task=t, mutant=m, category=cat[t], diff=d.strip("\n"))
            if s == "tests_hidden":
                p["full"] = "unknown" if t in capped["tests"] else "yes" if (t, m) in surv["tests"] else "no"
            posrows[s].append(p)
    POS = ("raise_statement", "exception_constructor", "elsewhere")
    pc = {s: Counter(p["position"] for p in posrows[s]) for s in SUITES}
    rows = []
    for s in SUITES:
        for c in cats + ["all"]:
            sel = [p for p in posrows[s] if c == "all" or p["category"] == c]
            k = Counter(p["position"] for p in sel)
            rows.append(["v2", SNAME[s], c, len(sel), k["raise_statement"], k["exception_constructor"], k["elsewhere"],
                         k["exception_constructor"] + k["elsewhere"], len({p["task"] for p in sel if p["position"] != "raise_statement"}),
                         len({p["task"] for p in sel if p["position"] == "elsewhere"})])
    write_csv("mutation_string_position.csv", ["task_set", "suite", "category", "string_only_survivors", "inside_raise_statement",
                                                "exception_constructor_outside_raise", "elsewhere", "outside_raise_statement",
                                                "tasks_with_one_outside_raise", "tasks_with_one_elsewhere"], rows)
    for s, fn in (("tests", "mutation_string_nonraise_full.csv"), ("tests_hidden", "mutation_string_nonraise_hidden.csv")):
        sel = sorted([p for p in posrows[s] if p["position"] != "raise_statement"], key=lambda p: (tnum(p["task"]), int(p["mutant"])))
        hdr = ["task", "category", "mutant_id", "position", "line_no", "line_of_code", "mutated_line", "diff"]
        if s == "tests_hidden":
            hdr.append("also_survives_full_suite")
        write_csv(fn, hdr, [[p["task"], p["category"], p["mutant"], p["position"], p["line_no"], p["line"].strip(), p["mutated"].strip(), p["diff"]]
                            + ([p["full"]] if s == "tests_hidden" else []) for p in sel])
    span = {s: sum(p["raise_by_line_span"] for p in posrows[s]) for s in SUITES}
    hid_killed_full = [p for p in posrows["tests_hidden"] if p["full"] == "no"]

    md += ["## 2. Item 8. The string-only class", "",
           "### 2.1 The rule", "",
           f"`scripts/ext/v2_survivors.py`, lines {L_str[0]}, {ln_strip} and {ln_cls}. The final run uses the same function (`scripts/ext/v2_survivors_final.py` imports `classify`).", "",
           "```python", L_str[1], "", inspect.getsource(v2_survivors.strip_strings).rstrip(), "", src_cls.rstrip(), "```", "",
           "A survivor is string-only when its removed and added lines are equal after every quoted literal on a line is replaced by `\"\"`. "
           "The rule is applied by the script to the text of the diff. It does not look at where the literal is used.", "",
           "### 2.2 Counts by position", "",
           "Position is read from the syntax tree of the frozen reference solution. The changed literal is located by line and column, and its enclosing nodes are followed upwards. "
           "\"Inside a raise statement\" means that one of them is a `raise` statement. \"Exception constructor\" means that the literal is outside any `raise` statement and inside a call of an exception class "
           "(a built-in exception, a class of the solution that derives from one, or a name that ends in Error, Exception or Warning). \"Elsewhere\" is the rest. "
           "The split is by position and says nothing about the role of the string. A string in a `raise` statement can be a required message, and a message can be built outside it. "
           "Only survivors with a stored diff can be placed, and the stored lists of the hidden suites are cut at 40 mutants for five tasks, "
           "so a count for the hidden suites can be lower than the count for the full suites in the same category. The final run covers the 201 v2 tasks. No survivor diff is stored for the v1 tasks, so the split exists for v2 only. "
           "File: `mutation_string_position.csv`.", "",
           "| Suite | String-only survivors with a diff | Inside a raise statement | Exception constructor outside raise | Elsewhere | Outside a raise statement (sum of the last two) |", "|---|---|---|---|---|---|"]
    for s in SUITES:
        n = len(posrows[s])
        md.append(f"| {SNAME[s].capitalize()} | {n:,} | {pc[s]['raise_statement']} ({100 * pc[s]['raise_statement'] / n:.1f}%) | {pc[s]['exception_constructor']} | {pc[s]['elsewhere']} | "
                  f"{n - pc[s]['raise_statement']} ({100 * (n - pc[s]['raise_statement']) / n:.1f}%), on {len({p['task'] for p in posrows[s] if p['position'] != 'raise_statement'})} tasks |")
    md += ["", "Per category, v2 tasks (inside a raise statement / exception constructor outside raise / elsewhere):", "",
           "| Suite | " + " | ".join(cats) + " |", "|---|" + "---|" * len(cats)]
    for s in SUITES:
        cells = []
        for c in cats:
            k = Counter(p["position"] for p in posrows[s] if p["category"] == c)
            cells.append(f"{k['raise_statement']} / {k['exception_constructor']} / {k['elsewhere']}")
        md.append(f"| {SNAME[s].capitalize()} | " + " | ".join(cells) + " |")
    md += ["",
           f"A second way to place the literal, by the line span of a `raise` statement (the method of preliminary check B), gives {span['tests']} inside for the full suites and {span['tests_hidden']} for the hidden suites. "
           "Preliminary check B gave 783 and 774.", "",
           f"Of the string-only survivors of the hidden suites, {len(hid_killed_full)} are not in the stored list of the full suites of their task, so the full suite does not leave them as survivors "
           f"({sum(p['position'] != 'raise_statement' for p in hid_killed_full)} of them are outside a raise statement). "
           f"For {sum(p['full'] == 'unknown' for p in posrows['tests_hidden'])} the full list of the task is capped and the answer is not stored.", "",
           "### 2.3 Lists for the later classification", "",
           f"- `mutation_string_nonraise_full.csv`: the {len(posrows['tests']) - pc['tests']['raise_statement']} string-only survivors of the full suites outside a raise statement "
           f"({pc['tests']['exception_constructor']} in an exception constructor, {pc['tests']['elsewhere']} elsewhere). Columns: task, category, mutant number, position, line number, line of code, mutated line, diff.",
           f"- `mutation_string_nonraise_hidden.csv`: the same for the hidden suites, {len(posrows['tests_hidden']) - pc['tests_hidden']['raise_statement']} rows, with a column that says whether the mutant is also in the stored list of the full suites.",
           "- The mutants were not classified by behavior. That is a later step (SPEC section 11).", ""]

    # ================================================================ 3. item 10
    sample = json.loads((SAMPLE_DIR / "sample.json").read_text())
    fc = json.loads((SAMPLE_DIR / "final_classes.json").read_text())
    r1 = {x["id"]: x["class"] for x in json.loads((SAMPLE_DIR / "reader1_classes.json").read_text())}
    r2 = {x["id"]: x["class"] for x in json.loads((SAMPLE_DIR / "reader2_classes.json").read_text())}
    final = {x["id"]: x["final"] for x in fc}
    check("sample: mutants", 100, len(sample))
    check("sample: classes S, U, E, I", (76, 4, 17, 3), tuple(Counter(final.values())[k] for k in "SUEI"))
    # frame, from the stored diffs of the final run
    pool = [dict(task=t, mutant=m, category=cat[t], diff=d) for (t, m), d in surv["tests_hidden"].items() if classify(d) == "code"]
    pool2 = [(t, m) for (t, m), d in surv["tests_hidden"].items() if classify_sample_script(d) == "code"]
    check("frame under the rule copy of the sampling script equals the frame under v2_survivors.classify", True, pool2 == [(p["task"], p["mutant"]) for p in pool])
    Nh = Counter(p["category"] for p in pool)
    nh = Counter(s["category"] for s in sample)
    xh = Counter(s["category"] for s in sample if final[s["id"]] == "S")
    Nt = len(pool)
    check("frame: code-class survivors of the hidden suites with a stored diff", 1263, Nt)
    check("frame by category (Table 5)", [97, 101, 90, 123, 147, 121, 89, 142, 138, 215], [Nh[c] for c in cats])
    check("sample by category (Table 5)", [8, 8, 7, 10, 12, 9, 7, 11, 11, 17], [nh[c] for c in cats])
    check("stated behavior by category (Table 5)", [4, 8, 6, 8, 10, 5, 4, 11, 9, 11], [xh[c] for c in cats])
    frame_tasks = len({p["task"] for p in pool})
    keyset = {(p["task"], p["mutant"]): p for p in pool}
    in_frame = sum((s["task"], s["mutant"]) in keyset and keyset[(s["task"], s["mutant"])]["diff"].strip() == s["diff"].strip() for s in sample)
    check("sampled mutants found in the frame with the same diff", 100, in_frame)
    # redraw with the stored procedure and seed
    random.seed(SEED_SAMPLE)
    byc = defaultdict(list)
    for p in pool:
        byc[p["category"]].append(p)
    quota = {c: len(v) * 100 / Nt for c, v in byc.items()}
    take = {c: int(q) for c, q in quota.items()}
    for c in sorted(quota, key=lambda c: -(quota[c] - take[c]))[: 100 - sum(take.values())]:
        take[c] += 1
    redraw = []
    for c in sorted(byc):
        redraw += random.sample(byc[c], take[c])
    random.shuffle(redraw)
    same_draw = [(p["task"], p["mutant"]) for p in redraw] == [(s["task"], s["mutant"]) for s in sorted(sample, key=lambda s: s["id"])]
    check("redraw with the stored procedure and seed gives the stored sample in the stored order", True, same_draw)
    # estimates
    W = np.array([Nh[c] / Nt for c in cats]); n_ = np.array([nh[c] for c in cats], float); x_ = np.array([xh[c] for c in cats], float); N_ = np.array([Nh[c] for c in cats], float)
    p_ = x_ / n_
    pst = float((W * p_).sum())
    v_fpc = float((W ** 2 * (1 - n_ / N_) * p_ * (1 - p_) / (n_ - 1)).sum())
    v_no = float((W ** 2 * p_ * (1 - p_) / (n_ - 1)).sum())
    z = 1.959963984540054
    se = math.sqrt(v_fpc)
    normal = (pst - z * se, pst + z * se)
    neff = pst * (1 - pst) / v_fpc
    wil_eff = wilson(pst, neff)
    wil_plain = wilson(0.76, 100)
    # task bootstrap, as in the stored script r4_mutant_cluster.py
    bt = defaultdict(list)
    for x in fc:
        bt[x["task"]].append(x["final"] == "S")
    tasks_s = sorted(bt)
    nn = np.array([len(bt[t]) for t in tasks_s]); ss = np.array([sum(bt[t]) for t in tasks_s])
    rng = np.random.default_rng(SEED_BOOT)
    idx = rng.integers(0, len(tasks_s), (BOOT_DRAWS, len(tasks_s)))
    est = ss[idx].sum(1) / nn[idx].sum(1)
    boot = tuple(float(v) for v in np.percentile(100 * est, [2.5, 97.5]))
    per_task = Counter(Counter(s["task"] for s in sample).values())
    agree = sum(r1[i] == r2[i] for i in r1)
    kap = kappa([r1[i] for i in sorted(r1)], [r2[i] for i in sorted(r1)])
    full_kills_S = sum(1 for x in fc if x["final"] == "S" and not x["survives_full_suite"])
    how = Counter(x["how"] if x["how"] == "readers agree" else "settled" for x in fc)
    check("sample: plain Wilson interval, percent", "67 to 83", f"{100 * wil_plain[0]:.0f} to {100 * wil_plain[1]:.0f}")
    check("sample: design-based interval, normal form, percent", "68 to 84", f"{100 * normal[0]:.0f} to {100 * normal[1]:.0f}")
    check("sample: design-based interval, Wilson form, percent", "67 to 83", f"{100 * wil_eff[0]:.0f} to {100 * wil_eff[1]:.0f}")
    check("sample: tasks", 68, len(tasks_s))
    check("sample: task bootstrap interval, percent", "67 to 85", f"{boot[0]:.0f} to {boot[1]:.0f}")
    check("sample: readings agree", 93, agree)
    check("sample: Cohen's kappa", "0.80", f"{kap:.2f}")
    check("sample: stated-behavior mutants that the full suites detect", 70, full_kills_S)
    write_csv("mutation_sample_strata.csv", ["category", "frame_N", "weight", "sampled_n", "stated_behavior_x", "share", "sampling_fraction"],
              [[c, Nh[c], f"{Nh[c] / Nt:.6f}", nh[c], xh[c], f"{xh[c] / nh[c]:.4f}", f"{nh[c] / Nh[c]:.4f}"] for c in cats]
              + [["all", Nt, "1.000000", 100, 76, f"{pst:.4f}", f"{100 / Nt:.4f}"]])
    # check subsample
    rngc = random.Random(SEED_CHECK)
    non_s = sorted(i for i, k in final.items() if k != "S")
    s_ids = sorted(i for i, k in final.items() if k == "S")
    drawn = sorted(rngc.sample(s_ids, 16))
    order = non_s + drawn
    rngc.shuffle(order)
    by_id = {s["id"]: s for s in sample}
    fc_id = {x["id"]: x for x in fc}
    write_csv("mutation_sample_check40.csv", ["check_id", "sample_id", "task", "category", "mutant_id", "diff", "checker_class"],
              [[k, i, by_id[i]["task"], by_id[i]["category"], by_id[i]["mutant"], by_id[i]["diff"].strip("\n"), ""] for k, i in enumerate(order, 1)])
    write_csv("mutation_sample_check40_key.csv", ["check_id", "sample_id", "task", "mutant_id", "existing_class", "stratum", "weight", "reading_1", "reading_2", "how_set"],
              [[k, i, by_id[i]["task"], by_id[i]["mutant"], final[i], "all_not_stated_behavior" if final[i] != "S" else "random_16_of_76",
                "1" if final[i] != "S" else "4.75", r1[i], r2[i], fc_id[i]["how"]] for k, i in enumerate(order, 1)])
    check("check subsample: rows, of them not stated behavior", (40, 24), (len(order), len(non_s)))

    hid_string = cls["tests_hidden"]["string"]
    md += ["## 3. Item 10. The 76% estimate", "",
           f"Sample files, read from `{SAMPLE_DIR.relative_to(ROOT)}` (`sample.json`, `final_classes.json`, `reader1_classes.json`, `reader2_classes.json`). "
           "The frame is rebuilt here from the stored diffs of the final run in the worktree. No new analysis, a restatement of an existing exploratory analysis.", "",
           "### 3.1 Sampling frame", "",
           f"- Survivors of the hidden suites: {tot['tests_hidden']['survived']:,}. With a stored diff: {diffs_n['tests_hidden']:,}. Without: {nodiff['tests_hidden']} "
           f"(tasks with more than {CAP} survivors: {', '.join(capped['tests_hidden'])}).",
           f"- Of the {diffs_n['tests_hidden']:,}: {hid_string:,} string-only (outside the frame) and {Nt:,} code-class. The frame is the {Nt:,} code-class survivors, on {frame_tasks} of the 201 v2 tasks.",
           f"- Also outside the frame: the {tot['tests_hidden']['suspicious']} suspicious mutants, the {tot['tests_hidden']['timeout_mutants']} time-limit mutants, and all mutants of the v1 tasks.",
           f"- All 100 sampled mutants are in the frame with the same diff. Drawing again with the stored procedure and seed ({SEED_SAMPLE}) gives the stored sample in the stored order: {'yes' if same_draw else 'no'}.", "",
           "### 3.2 Strata, weights and estimate", "",
           "Stratified by the ten categories, proportional allocation with largest remainders, simple random sampling without replacement inside a category. File: `mutation_sample_strata.csv`.", "",
           "| Category | Frame N | Weight | Sampled n | Stated behavior | Share |", "|---|---|---|---|---|---|"]
    md += [f"| {c} | {Nh[c]} | {Nh[c] / Nt:.4f} | {nh[c]} | {xh[c]} | {xh[c] / nh[c]:.3f} |" for c in cats]
    md += [f"| All | {Nt:,} | 1 | 100 | 76 | 0.760 |", "",
           f"- Plain share: 76 of 100, 76.0%. Classes: 76 stated behavior, 4 behavior left open, 17 no observable difference, 3 fail at import.",
           f"- Weighted estimate (sum of weight times share): {100 * pst:.2f}%.",
           f"- Design-based variance with the finite-population correction, sum over categories of W^2 (1 - n/N) p (1 - p) / (n - 1): standard error {100 * se:.2f} points "
           f"({100 * math.sqrt(v_no):.2f} without the correction).",
           f"- Design-based 95% interval, normal form: {100 * normal[0]:.1f} to {100 * normal[1]:.1f}.",
           f"- Design-based 95% interval, Wilson form on the effective sample size ({neff:.1f}): {100 * wil_eff[0]:.1f} to {100 * wil_eff[1]:.1f}. The specification prefers this form.",
           f"- Plain Wilson interval for 76 of 100: {100 * wil_plain[0]:.1f} to {100 * wil_plain[1]:.1f}.",
           f"- Tasks in the sample: {len(tasks_s)} ({per_task[1]} with one mutant, {per_task[2]} with two, {per_task[3]} with three).",
           f"- Task bootstrap (tasks resampled with replacement, share recomputed, {BOOT_DRAWS:,} draws, seed {SEED_BOOT}, percentile interval, as in the stored script): {boot[0]:.1f} to {boot[1]:.1f}, standard error {100 * est.std():.2f} points. "
           "The sample was not drawn as a sample of tasks, so this interval is an approximation for another question.",
           f"- In counts, 76% of {Nt:,} is about {round(pst * Nt):,} mutants (interval in the Wilson form: about {round(wil_eff[0] * Nt):,} to {round(wil_eff[1] * Nt):,}).",
           f"- The two readings agree for {agree} of 100 (Cohen's kappa {kap:.2f}). {how['readers agree']} final classes are the common class of the two readings and {how['settled']} were set afterwards. "
           f"The full suites detect {full_kills_S} of the 76 stated-behavior mutants. No interval above includes classification error.", "",
           "### 3.3 Check subsample (SPEC section 11, smaller variant)", "",
           f"`mutation_sample_check40.csv` holds 40 mutants: all {len(non_s)} whose class is not \"stated behavior\" and a random 16 of the 76 others "
           f"(`random.Random({SEED_CHECK})`, sample of the sorted sample numbers, then one shuffle of the 40). Columns: check number, sample number, task, category, mutant number, diff, and an empty column `checker_class`. "
           "The existing class is not in that file. `mutation_sample_check40_key.csv` holds the check number, the sample number, the existing class, the stratum and its weight "
           "(1 for the 24, 76/16 = 4.75 for the 16), the two readings, and how the class was set. The checker should not open the key or the sample files before the check is done.", ""]

    # ================================================================ 4. item 3, version facts
    reg = {r["task_id"]: r for r in read_csv(ROOT / "audit" / "v2" / "spec_register.csv")}
    drafted = sorted(reg, key=tnum)
    kept = [t for t in drafted if reg[t]["status"] != "dropped"]
    check("drafted tasks in the register, kept tasks", (215, 201), (len(drafted), len(kept)))
    check("kept tasks equal the frozen manifest", True, kept == manifest)
    tree_equals_tag = subprocess.run([GIT, "diff", "--quiet", FROZEN, "--", "tasks/python"], cwd=ROOT).returncode == 0
    check("working tree of tasks/python equals the tag v2-tasks-final (git diff)", True, tree_equals_tag)

    def changed(base: str) -> dict:
        ch = {t: set() for t in kept}
        for p in git("diff", "--name-only", base, FROZEN, "--", "tasks/python").decode().splitlines():
            parts = p.split("/")
            if len(parts) < 4 or parts[2] not in ch:
                continue
            ch[parts[2]].add("desc" if p.endswith("task.yaml") else "sol" if "/src/" in p else "tests" if parts[3].startswith("tests") else "other")
        return ch
    ch = changed(RATED)
    chq = changed(QUOTA)

    def counts(c: dict) -> tuple:
        return (sum(1 for v in c.values() if v), sum("desc" in v for v in c.values()), sum("sol" in v for v in c.values()),
                sum("tests" in v for v in c.values()), sum({"desc", "sol", "tests"} <= v for v in c.values()), sum(1 for v in c.values() if not v))
    cr, cq = counts(ch), counts(chq)
    check("kept tasks changed between the rated version and the frozen version: any, description, solution, tests, all three, unchanged",
          (134, 119, 103, 129, 96, 67), cr)
    unchanged = [t for t in kept if not ch[t]]

    def sha(b: bytes | None) -> str:
        return hashlib.sha1(b).hexdigest() if b is not None else "missing"

    def show(rev: str, path: str) -> bytes | None:
        r = subprocess.run([GIT, "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True)
        return r.stdout if r.returncode == 0 else None

    def pilot_file(m: str, t: str, f: str) -> bytes | None:
        p = ROOT / ".agent_runs" / f"r3-pilot-{m}" / "tasks" / "python" / t / f
        return p.read_bytes() if p.exists() else None
    HID, PUB, FULL, YAML = "tests_hidden/test_solution.py", "tests_public/test_solution.py", "tests/test_solution.py", "task.yaml"
    desc_field_changed = 0
    vrows = []
    stat = Counter()
    per_model = {m: Counter() for m in PILOT}
    for t in drafted:
        k = t in kept
        ph = [sha(pilot_file(m, t, HID)) for m in PILOT]
        py = [sha(pilot_file(m, t, YAML)) for m in PILOT]
        rated_h = sha(show(RATED, f"tasks/python/{t}/{HID}")) if k else ""
        rated_y = show(RATED, f"tasks/python/{t}/{YAML}") if k else None
        final_h = sha((TASKS / t / HID).read_bytes()) if k else ""
        final_y = (TASKS / t / YAML).read_bytes() if k else None
        same3 = len(set(ph)) == 1
        stat["drafted_hidden_differs_between_models"] += not same3
        if "missing" in ph:
            stat["missing_pilot_copy"] += 1
        if k:
            stat["kept_hidden_differs_between_models"] += not same3
            stat["kept_hidden_differs_between_models_and_ceiling"] += (not same3) and reg[t]["pilot"] == "ceiling"
            any_final = any(h != final_h for h in ph)
            any_rated = any(h != rated_h for h in ph)
            stat["kept_final_hidden_differs_from_a_pilot_copy"] += any_final
            stat["kept_rated_hidden_differs_from_a_pilot_copy"] += any_rated
            stat["kept_desc_differs_from_rated_in_a_pilot_copy"] += any(y != sha(rated_y) for y in py)
            if yaml.safe_load(rated_y).get("description") != yaml.safe_load(final_y).get("description"):
                desc_field_changed += 1
            for m, h in zip(PILOT, ph):
                per_model[m]["vs_rated"] += h != rated_h
                per_model[m]["vs_final"] += h != final_h
            if not ch[t]:
                stat["unchanged_pilot_hidden_differs_from_final"] += any_final
                stat["unchanged_pilot_hidden_identical_all_three"] += not any_final
            if reg[t]["pilot"] == "ceiling":
                stat["kept_ceiling"] += 1
                stat["kept_ceiling_changed_after_rating"] += bool(ch[t])
        else:
            any_final = any_rated = ""
        if reg[t]["pilot"] == "ceiling":
            stat["drafted_ceiling"] += 1
            stat["drafted_ceiling_hidden_differs_between_models"] += not same3
        vrows.append([t, reg[t]["category"], int(k), reg[t]["pilot"], int("desc" in ch[t]) if k else "", int("sol" in ch[t]) if k else "",
                      int("tests" in ch[t]) if k else "", int(same3)] + [int(h == rated_h) if k else "" for h in ph] + [int(h == final_h) if k else "" for h in ph])
    short = ["deepseek", "mistral", "qwen"]
    write_csv("mutation_version_facts.csv", ["task", "category", "kept", "pilot_result", "description_changed_rated_to_frozen", "solution_changed_rated_to_frozen",
                                              "tests_changed_rated_to_frozen", "pilot_hidden_suite_identical_across_three_models"]
              + [f"pilot_hidden_equals_rated_{m}" for m in short] + [f"pilot_hidden_equals_frozen_{m}" for m in short], vrows)
    check("kept tasks whose pilot hidden suites differ between the three models (preliminary check A: 57)", 57, stat["kept_hidden_differs_between_models"])
    check("unchanged tasks whose pilot hidden suites differ from the frozen ones (preliminary check A: 17)", 17, stat["unchanged_pilot_hidden_differs_from_final"])
    dates = {r: git("log", "-1", "--format=%h, %ad", "--date=format:%Y-%m-%d %H:%M", r).decode().strip() for r in (QUOTA, RATED, FROZEN)}

    md += ["## 4. Item 3. Version facts", "",
           "Read-only comparison of stored files and git history (`git show`, `git log`, `git diff`). Versions:", "",
           "| Label | Where | Content |", "|---|---|---|",
           "| Pilot copies | `.agent_runs/r3-pilot-<model>/tasks/python/` for the three pilot models, not in git | the description and the tests that each pilot model was run and graded on |",
           f"| Quota version | commit `{dates[QUOTA]}` | the 215 drafted tasks when the pilot was recorded |",
           f"| Rated version | commit `{dates[RATED]}` | the 201 kept tasks as sent to the second rater |",
           f"| Frozen version | tag `{FROZEN}`, commit `{dates[FROZEN]}` | the 201 tasks of the main runs. `git diff {FROZEN} -- tasks/python` is empty, so the working tree holds this version. |", "",
           "### 4.1 Tasks changed (manuscript: 134 of 201)", "",
           f"Baseline: the rated version (`{RATED}`), compared with the frozen version by `git diff --name-only {RATED} {FROZEN} -- tasks/python`. "
           "A task counts under description when `task.yaml` differs, under solution when a file under `src/` differs, under tests when a file under `tests/`, `tests_public/` or `tests_hidden/` differs.", "",
           "| Baseline | Any change | Description | Solution | Tests | All three | Unchanged |", "|---|---|---|---|---|---|---|",
           f"| Rated version `{RATED}` | {cr[0]} | {cr[1]} | {cr[2]} | {cr[3]} | {cr[4]} | {cr[5]} |",
           f"| Quota version `{QUOTA}` | {cq[0]} | {cq[1]} | {cq[2]} | {cq[3]} | {cq[4]} | {cq[5]} |", "",
           f"The manuscript numbers (134, 119, 103, 129, 96, and 67 unchanged) are reproduced with the rated version as baseline. The description field inside `task.yaml` differs for {desc_field_changed} tasks "
           f"(the file differs for {cr[1]}). The baseline is not what the pilot models were run on. The pilot copies hold no reference solution (their `src/solution.py` is the program of the model), "
           "so a count of changed solutions with the pilot copies as baseline cannot be made.", "",
           "### 4.2 Hidden suites of the three pilot models (preliminary check A: 57 of 201)", "",
           "Baseline: the pilot copies themselves, compared byte by byte (`tests_hidden/test_solution.py`).", "",
           f"- The hidden suite is not byte-identical across the three pilot copies for {stat['kept_hidden_differs_between_models']} of the 201 kept tasks ({stat['drafted_hidden_differs_between_models']} of the 215 drafted tasks). "
           f"{stat['drafted_ceiling_hidden_differs_between_models']} of the {stat['drafted_ceiling']} recorded ceiling tasks are among them.",
           "- Pilot copy against the rated version, kept tasks with a different hidden suite: "
           + ", ".join(f"{s} {per_model[m]['vs_rated']}" for s, m in zip(short, PILOT)) + f". At least one model: {stat['kept_rated_hidden_differs_from_a_pilot_copy']}.",
           "- Pilot copy against the frozen version: " + ", ".join(f"{s} {per_model[m]['vs_final']}" for s, m in zip(short, PILOT))
           + f". At least one model: {stat['kept_final_hidden_differs_from_a_pilot_copy']} of 201.",
           f"- `task.yaml` in a pilot copy differs from the rated version for {stat['kept_desc_differs_from_rated_in_a_pilot_copy']} kept task(s).",
           f"- Pilot copies missing for {stat['missing_pilot_copy']} tasks.", "",
           "### 4.3 The 67 unchanged tasks (preliminary check A: 17 of 67)", "",
           f"Baseline of \"unchanged\": the rated version (`{RATED}`). Of the {len(unchanged)} tasks without a change between the rated and the frozen version, "
           f"{stat['unchanged_pilot_hidden_differs_from_final']} have a pilot hidden suite that differs from the frozen one for at least one of the three models, and "
           f"{stat['unchanged_pilot_hidden_identical_all_three']} have pilot hidden suites identical to the frozen one for all three. "
           f"Of the {stat['kept_ceiling']} kept ceiling tasks, {stat['kept_ceiling_changed_after_rating']} changed between the rated and the frozen version (manuscript: 26). "
           "File: `mutation_version_facts.csv`.", "",
           "Not done here: the regrade of the stored pilot programs on common suite versions (preliminary check A: the same 50 and 36 ceiling tasks). "
           "It needs the pilot programs to be executed and is outside this script. The specification says to leave the statement out of the paper unless that regrade is rerun and stored in the worktree.", ""]

    # ================================================================ numbers
    S9 = "201 v2 tasks, final mutation run, 11,971 mutants per suite"
    for s in SUITES:
        t, v, sn = tot[s], var[("v2", s)], SNAME[s]
        col = f"mutation_scores.csv, row v2 {sn}"
        num(9, f"Killed, {sn} suites", f"{t['killed']:,}", "mutants", S9, col + ", column killed", "9,187" if s == "tests_hidden" else "10,373")
        num(9, f"Time limit, {sn} suites", t["timeout_mutants"], "mutants", S9, col + ", column time_limit", "154" if s == "tests_hidden" else "168")
        num(9, f"Suspicious, {sn} suites", t["suspicious"], "mutants", S9, col + ", column suspicious", "34" if s == "tests_hidden" else "22")
        num(9, f"Survived, {sn} suites", f"{t['survived']:,}", "mutants", S9, col + ", column survived", "2,596" if s == "tests_hidden" else "1,408")
        num(9, f"Reported score, {sn} suites", f3(v["reported"]), "share", S9, col + ", column score_reported", "0.780" if s == "tests_hidden" else "0.881")
        num(9, f"Score with time limits counted as undetected, {sn} suites", f3(v["killed_only"]), "share", S9, col + ", column score_time_limit_undetected", "0.767" if s == "tests_hidden" else "0.867")
        num(9, f"Score with suspicious mutants counted as detected, {sn} suites", f3(v["susp_detected"]), "share", S9, col + ", column score_suspicious_detected", "0.783" if s == "tests_hidden" else "0.882")
        num(9, f"Score with suspicious mutants and known import failures counted as detected, {sn} suites", f3(v["exec_detected"]), "share", S9,
            col + ", column score_suspicious_and_import_failures_detected", "not given as one value (0.7827 and 0.8829 for import failures alone)",
            "The specification defines this variant with both kinds together.")
        num(9, f"Known import failures among stored survivors, {sn} suites (a minimum)", IF[s], "mutants", f"{n_distinct:,} distinct stored survivors of the final run, v2 tasks",
            "mutation_import_check.csv, column import_status", "28", "" if IF[s] == 28 else "Differs from preliminary check B, which left 46 diffs unchecked.")
        num(9, f"Stored survivors whose test command ends with an exit code other than 0 and 1, {sn} suites (a minimum)", EP[s], "mutants", f"{n_distinct:,} distinct stored survivors of the final run, v2 tasks",
            "mutation_import_check.csv, columns rc_tests_hidden and rc_tests", "", "Addition, see DEPARTURES.md. One rerun.")
        num(9, f"Score with suspicious mutants and all such survivors counted as detected, {sn} suites", f3(v["exec_all_detected"]), "share", S9,
            col + ", column score_suspicious_and_all_exit_code_problems_detected", "", "Addition, see DEPARTURES.md.")
        num(9, f"Stored survivors that fail a test on rerun, {sn} suites", len(fail_now[s]), "mutants", f"{diffs_n[s]:,} stored survivors of the {sn} suites, v2 tasks",
            f"mutation_import_check.csv, column rc_{s}", "", "Not in the reports. Cause not found. One rerun, repeated once.")
        num(9, f"Tasks with a time limit, {sn} suites", sum(r["timeout_mutants"] > 0 for r in fin[s]), "tasks", S9, "mutation.md, section 1.1", "36" if s == "tests_hidden" else "38")
    S9v1 = "185 v1 tasks, stored conference mutation results, 4,008 mutants per suite"
    for s in SUITES:
        t, v, sn = v1[s], var[("v1", s)], SNAME[s]
        col = f"mutation_scores.csv, row v1 {sn}"
        num(9, f"v1 reported score, {sn} suites", f3(v["reported"]), "share", S9v1, col + ", column score_reported", "0.748" if s == "tests_hidden" else "0.826")
        num(9, f"v1 score with time limits counted as undetected, {sn} suites", f3(v["killed_only"]), "share", S9v1, col + ", column score_time_limit_undetected", "0.736" if s == "tests_hidden" else "0.812")
        num(9, f"v1 score with suspicious mutants counted as detected, {sn} suites", f3(v["susp_detected"]), "share", S9v1, col + ", column score_suspicious_detected", "", "No survivor diffs are stored for v1, so import failures are not known.")
        num(9, f"v1 time limit and suspicious, {sn} suites", f"{t['timeout_mutants']} and {t['suspicious']}", "mutants", S9v1, col, "48 and 40" if s == "tests_hidden" else "55 and 13")
    num(9, "Time limit of the tool", "10 times the baseline run time of the suite", "rule", f"mutmut {mver}", f"mutation.md, section 1.3 ({rel}/__init__.py line {L_to[0]})", "same")
    num(9, "Suspicious: a test failed and the run took more than 2 times the baseline", "2 times the baseline", "rule", f"mutmut {mver}", f"mutation.md, section 1.4 ({rel}/__init__.py lines {L_su1[0]} to {L_su3[0]})", "same")
    num(9, "Construction-stage survivors detected on direct run", rec_tot[2], "mutants", f"{len(rec)} tasks listed in reports/v2/survivors.md, full suites", "mutation.md, section 1.6", "133")
    num(9, "Of the 133, exit code 2 (failure at import) on rerun", rc_in.get("2", 0), "mutants", "rerun of the stored construction-stage diffs on the frozen files", "mutation_construction_rerun.csv, column pytest_rc", "not recorded", "Execution today, not a stored result.")
    num(9, "Of the 133, exit code 1 (a test fails) on rerun", rc_in.get("1", 0), "mutants", "same", "mutation_construction_rerun.csv, column pytest_rc", "not recorded", "Execution today, not a stored result.")
    num(9, "Of those with exit code 1, not a survivor of the final run", rc_in_final.get(("1", "0"), 0), "mutants", "same", "mutation_construction_rerun.csv, last column", "not recorded")
    S8 = "string-only survivors with a stored diff, final run, 201 v2 tasks"
    for s in SUITES:
        sn = SNAME[s]
        n = len(posrows[s])
        num(8, f"String-only survivors, {sn} suites", f"{n:,}", "mutants", S8, f"mutation_string_position.csv, row {sn} all", "1,017" if s == "tests" else "1,252")
        num(8, f"Inside a raise statement, {sn} suites", pc[s]["raise_statement"], "mutants", S8, f"mutation_string_position.csv, row {sn} all, column inside_raise_statement", "783" if s == "tests" else "774",
            "" if pc[s]["raise_statement"] == (783 if s == "tests" else 774) else "Placed by syntax-tree ancestor, preliminary check B placed by line span.")
        num(8, f"Outside a raise statement, {sn} suites", n - pc[s]["raise_statement"], "mutants", S8, f"mutation_string_position.csv, row {sn} all, column outside_raise_statement; list in mutation_string_nonraise_{sn}.csv",
            "234" if s == "tests" else "478")
        num(8, f"Of these, in an exception constructor outside raise, {sn} suites", pc[s]["exception_constructor"], "mutants", S8, f"mutation_string_position.csv, row {sn} all", "")
        num(8, f"Outside a raise statement and outside an exception constructor, {sn} suites", pc[s]["elsewhere"], "mutants", S8, f"mutation_string_position.csv, row {sn} all, column elsewhere", "")
        num(8, f"Tasks with a string-only survivor outside a raise statement, {sn} suites", len({p["task"] for p in posrows[s] if p["position"] != "raise_statement"}), "tasks", S8,
            f"mutation_string_position.csv, row {sn} all", "80" if s == "tests" else "119")
    S10 = "code-class survivors of the hidden suites with a stored diff, final run, v2 tasks"
    num(10, "Sampling frame", f"{Nt:,}", "mutants", S10, "mutation_sample_strata.csv, row all", "1,263")
    num(10, "Tasks in the frame", frame_tasks, "tasks", S10, "mutation.md, section 3.1", "189")
    num(10, "Hidden-suite survivors without a stored diff", nodiff["tests_hidden"], "mutants", "survivors of the hidden suites, v2 tasks", "mutation.md, section 3.1", "81")
    num(10, "String-only survivors of the hidden suites, outside the frame", f"{hid_string:,}", "mutants", "survivors of the hidden suites with a stored diff", "mutation.md, section 3.1", "1,252")
    num(10, "Share that changes stated behavior", "76 of 100 (76.0)", "percent", "stratified sample of 100 from the frame", "mutation_sample_strata.csv", "76")
    num(10, "Weighted estimate", f"{100 * pst:.1f}", "percent", "same", "mutation.md, section 3.2", "76.0")
    num(10, "Design-based 95% interval with finite-population correction, Wilson form", f"{100 * wil_eff[0]:.0f} to {100 * wil_eff[1]:.0f}", "percent", "same", "mutation.md, section 3.2", "67 to 83")
    num(10, "Design-based 95% interval with finite-population correction, normal form", f"{100 * normal[0]:.0f} to {100 * normal[1]:.0f}", "percent", "same", "mutation.md, section 3.2", "68 to 84")
    num(10, "Tasks in the sample", len(tasks_s), "tasks", "same", "mutation.md, section 3.2", "68")
    num(10, "Task bootstrap 95% interval", f"{boot[0]:.0f} to {boot[1]:.0f}", "percent", f"same, {BOOT_DRAWS:,} draws, seed {SEED_BOOT}", "mutation.md, section 3.2", "67 to 85")
    num(10, "Check subsample", "40 (24 not stated behavior, 16 random of 76)", "mutants", f"sample of 100, seed {SEED_CHECK}", "mutation_sample_check40.csv", "40")
    S3 = "201 kept v2 tasks"
    num(3, "Tasks changed between the rated and the frozen version", cr[0], "tasks", S3 + f", baseline rated version {RATED}", "mutation.md, section 4.1", "134")
    num(3, "Description, solution, tests changed, all three, unchanged", f"{cr[1]}, {cr[2]}, {cr[3]}, {cr[4]}, {cr[5]}", "tasks", S3 + f", baseline rated version {RATED}", "mutation.md, section 4.1", "119, 103, 129, 96, 67")
    num(3, "Tasks whose hidden suite differs between the three pilot copies", stat["kept_hidden_differs_between_models"], "tasks", S3 + ", baseline pilot copies", "mutation_version_facts.csv, column pilot_hidden_suite_identical_across_three_models", "57")
    num(3, "The same over the drafted tasks", stat["drafted_hidden_differs_between_models"], "tasks", "215 drafted v2 tasks", "mutation_version_facts.csv", "59")
    num(3, "Unchanged tasks whose pilot hidden suite differs from the frozen one for at least one model", stat["unchanged_pilot_hidden_differs_from_final"], "tasks", f"{len(unchanged)} tasks unchanged since the rated version", "mutation.md, section 4.3", "17")
    num(3, "Kept tasks whose frozen hidden suite differs from at least one pilot copy", stat["kept_final_hidden_differs_from_a_pilot_copy"], "tasks", S3, "mutation.md, section 4.2", "128")
    num(3, "Pilot hidden suite differs from the rated version, per model", ", ".join(str(per_model[m]["vs_rated"]) for m in PILOT), "tasks", S3 + ", DeepSeek, Mistral, Qwen", "mutation.md, section 4.2", "32, 39, 18")

    nm = ["# Numbers from `scripts/ext/fb3_mutation.py` (letter M)", "",
          "One row per number that the manuscript may quote. \"Preliminary\" is the value in the evidence reports A and B or in the present manuscript.", "",
          "| Item | Quantity | Value | Unit | Sample | Output file and place | Preliminary | Note |", "|---|---|---|---|---|---|---|---|"]
    for r in NUM:
        note = r["note"]
        pre = str(r["prelim"])
        if pre and pre not in ("same", "not recorded") and not note and pre.replace(",", "") != str(r["value"]).replace(",", "") and not str(r["value"]).startswith(pre):
            note = "Differs from the preliminary value."
        nm.append(f"| {r['item']} | {r['quantity']} | {r['value']} | {r['unit']} | {r['sample']} | {r['where']} | {pre} | {note} |")
    (OUT / "NUMBERS_M.md").write_text("\n".join(nm) + "\n", encoding="utf-8")

    bad = [c for c in CHECKS if c[1] != c[2]]
    rep = ["## Reproduction of reported numbers", "",
           f"{len(CHECKS) - len(bad)} of {len(CHECKS)} checks agree with the manuscript or the evidence reports."
           + (" The rows marked NO differ." if bad else ""), "",
           "| Check | Expected | Found | Agrees |", "|---|---|---|---|"]
    rep += [f"| {w} | {e} | {f} | {'yes' if e == f else 'NO'} |" for w, e, f in CHECKS]
    i = md.index("REPRODUCTION_PLACEHOLDER")
    md[i:i + 1] = rep
    (OUT / "mutation.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{len(CHECKS) - len(bad)} of {len(CHECKS)} checks agree")
    for w, e, f in bad:
        print("MISMATCH:", w, "| expected", e, "| found", f)
    print("wrote", OUT / "mutation.md")


if __name__ == "__main__":
    main()
