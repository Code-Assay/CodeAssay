#!/usr/bin/env python3
"""Automated gates for v2 tasks. Reads only; never edits a task.

Per task:
  G1 task.yaml parses, has title and description; title unique across v1+v2.
  G2 src/solution.py and tests/test_solution.py exist; tests import src.solution;
     no test classes; at least 8 top-level test functions.
  G3 full suite passes on the reference (staged in a scratch dir, like
     scripts/mutation_validate.py, to avoid the basename collision).
  G4 if tests_public/ and tests_hidden/ exist: both pass, at least 2 each.
  G5 statement and branch coverage of src by the full suite (thresholds 95/90).
  G6 similarity: max difflib ratio of the description and of the solution
     against every other task (v1+v2); flag >= 0.70.
  G7 (--mutation) mutmut on tests_hidden and on tests; survivors listed.

Writes reports/v2/validation.json and reports/v2/validation.md.
Usage: python scripts/ext/v2_validate.py [--mutation] [task200 task201 ...]
"""
from __future__ import annotations

import ast
import difflib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.v2_common import (REPORTS, ROOT, TASKS, read_task_yaml, v1_ids,  # noqa: E402
                           v2_ids)
import mutation_validate as mv  # noqa: E402

PY = sys.executable
import os as _os
SCRATCH = ROOT / f".v2_scratch_{_os.getpid()}"
mv.PY = "python3.12"  # bare name: mutmut splits --runner on spaces, and the venv path has spaces
mv.SCRATCH = ROOT / f".v2_mutation_scratch_{_os.getpid()}"


def stage(task_dir: Path, tests_dir: str) -> Path:
    dest = SCRATCH / f"{task_dir.name}__{tests_dir}"
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "src").mkdir(parents=True)
    for f in (task_dir / "src").glob("*.py"):
        shutil.copy(f, dest / "src" / f.name)
    (dest / "tests").mkdir()
    for f in (task_dir / tests_dir).glob("*.py"):
        shutil.copy(f, dest / "tests" / f.name)
    (dest / "conftest.py").write_text("import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n")
    return dest


def pytest_run(work: Path, extra: list[str] | None = None, timeout: int = 300) -> tuple[bool, str, int]:
    cmd = [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"] + (extra or [])
    try:
        p = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=timeout,
                           env={**__import__("os").environ, "PYTHONHASHSEED": "0"})
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT", 0
    out = p.stdout + p.stderr
    m = re.search(r"(\d+) passed", out)
    return p.returncode == 0, out[-600:], int(m.group(1)) if m else 0


def coverage_run(work: Path) -> dict:
    subprocess.run([PY, "-m", "coverage", "run", "--branch", "--source=src", "-m", "pytest", "-q",
                    "-p", "no:cacheprovider", "tests"], cwd=work, capture_output=True, text=True, timeout=300)
    p = subprocess.run([PY, "-m", "coverage", "json", "-o", "cov.json", "-q"], cwd=work,
                       capture_output=True, text=True)
    try:
        d = json.load(open(work / "cov.json"))["totals"]
        return {"stmt": round(d["percent_covered"], 1),
                "branch": round(100.0 * d["covered_branches"] / d["num_branches"], 1) if d["num_branches"] else 100.0}
    except Exception as e:  # noqa
        return {"stmt": None, "branch": None, "error": str(e)[:100] + p.stderr[-100:]}


def mutation_with_survivors(task_dir: Path, suite: str, timeout: int = 900) -> dict:
    """mutmut on one suite; same counting rule as scripts/mutation_validate.py,
    plus the diff of every surviving mutant saved under reports/v2/mutants/."""
    import os as _os
    work = mv.stage(task_dir, suite, mv.SCRATCH)
    base = subprocess.run([mv.PY, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "tests"],
                          cwd=work, capture_output=True, text=True, timeout=300)
    if base.returncode != 0:
        shutil.rmtree(work, ignore_errors=True)
        return {"status": "baseline_failed", "error": (base.stdout or base.stderr)[-300:]}
    try:
        subprocess.run([mv.PY, "-m", "mutmut", "run", "--paths-to-mutate", "src", "--tests-dir", "tests",
                        "--no-progress", "--runner", f"{mv.PY} -m pytest -x -q -p no:cacheprovider"],
                       cwd=work, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        shutil.rmtree(work, ignore_errors=True)
        return {"status": "timeout"}
    vals = mv.read_cache(work)
    killed = vals.get("ok_killed", 0); survived = vals.get("bad_survived", 0)
    timeout_m = vals.get("bad_timeout", 0); suspicious = vals.get("ok_suspicious", 0)
    total = killed + survived + timeout_m + suspicious
    rec = {"status": "ok" if total else "no_mutants", "killed": killed, "survived": survived,
           "timeout_mutants": timeout_m, "suspicious": suspicious, "total": total,
           "score": round((killed + timeout_m) / total, 4) if total else None,
           "discriminative": total > 0 and survived == 0}
    if survived:
        ids = subprocess.run([mv.PY, "-m", "mutmut", "result-ids", "survived"], cwd=work,
                             capture_output=True, text=True).stdout.split()
        out = [f"# {task_dir.name} / {suite}: {survived} surviving mutants\n"]
        for mid in ids[:40]:
            show = subprocess.run([mv.PY, "-m", "mutmut", "show", mid], cwd=work, capture_output=True, text=True).stdout
            out.append(f"\n## mutant {mid}\n```diff\n{show.strip()}\n```\n")
        d = REPORTS / "mutants"; d.mkdir(parents=True, exist_ok=True)
        (d / f"{task_dir.name}_{suite}.md").write_text("".join(out), encoding="utf-8")
        rec["survivor_file"] = f"reports/v2/mutants/{task_dir.name}_{suite}.md"
    shutil.rmtree(work, ignore_errors=True)
    return rec


def desc_and_sol(t: str) -> tuple[str, str]:
    y = read_task_yaml(TASKS / t)
    d = f"{y.get('title','')}\n{y.get('description','')}"
    s = (TASKS / t / "src" / "solution.py").read_text(encoding="utf-8")
    return d, s


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    do_mut = "--mutation" in sys.argv
    targets = args or v2_ids()
    all_ids = v1_ids() + v2_ids()
    REPORTS.mkdir(parents=True, exist_ok=True)
    corpus = {}
    for t in all_ids:
        try:
            corpus[t] = desc_and_sol(t)
        except Exception:
            pass
    titles = {}
    for t, (d, _) in corpus.items():
        titles.setdefault(d.split("\n", 1)[0].strip().lower(), []).append(t)

    results = {}
    for t in targets:
        td = TASKS / t
        rec = {"task": t, "gates": {}, "warnings": []}
        t0 = time.time()
        # G1
        try:
            y = read_task_yaml(td)
            ok = isinstance(y, dict) and bool(y.get("title")) and bool(y.get("description"))
            dup = [o for o in titles.get(str(y.get("title", "")).strip().lower(), []) if o != t]
            rec["title"] = y.get("title")
            rec["gates"]["G1_yaml"] = ok and not dup
            if dup:
                rec["warnings"].append(f"title duplicates {dup}")
            desc = str(y.get("description", ""))
            if "—" in desc or "--" in desc:
                rec["warnings"].append("description contains a dash sequence (em dash rule)")
        except Exception as e:
            rec["gates"]["G1_yaml"] = False
            rec["warnings"].append(f"yaml: {e}"[:200])
        # G2
        tf = td / "tests" / "test_solution.py"
        sf = td / "src" / "solution.py"
        g2 = tf.exists() and sf.exists()
        if g2:
            src = tf.read_text(encoding="utf-8")
            tree = ast.parse(src)
            n_tests = sum(1 for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test"))
            has_class = any(isinstance(n, ast.ClassDef) and n.name.startswith("Test") for n in tree.body)
            imports_ok = "from src.solution import" in src or "import src.solution" in src
            rec["n_tests"] = n_tests
            g2 = imports_ok and n_tests >= 8 and not has_class
            if has_class:
                rec["warnings"].append("Test* classes present (tests must be top-level functions)")
            if n_tests < 8:
                rec["warnings"].append(f"only {n_tests} test functions (minimum 8)")
            # stdlib-only check on the solution
            stree = ast.parse(sf.read_text(encoding="utf-8"))
            mods = set()
            for n in ast.walk(stree):
                if isinstance(n, ast.Import):
                    mods.update(a.name.split(".")[0] for a in n.names)
                elif isinstance(n, ast.ImportFrom) and n.module:
                    mods.add(n.module.split(".")[0])
            import sys as _s
            nonstd = sorted(m for m in mods if m not in _s.stdlib_module_names)
            if nonstd:
                rec["warnings"].append(f"non-stdlib imports in solution: {nonstd}")
            rec["solution_lines"] = sf.read_text(encoding="utf-8").count("\n")
        rec["gates"]["G2_files"] = g2
        # G3
        if g2:
            work = stage(td, "tests")
            ok, out, n = pytest_run(work)
            rec["gates"]["G3_full_suite_passes"] = ok
            rec["full_passed"] = n
            if not ok:
                rec["warnings"].append("full suite: " + out[-300:].replace("\n", " | "))
            # G5
            rec["coverage"] = coverage_run(work)
            c = rec["coverage"]
            rec["gates"]["G5_coverage"] = (c.get("stmt") or 0) >= 95 and (c.get("branch") or 0) >= 90
            # G4
            if (td / "tests_public").exists() and (td / "tests_hidden").exists():
                g4 = True
                for sub in ("tests_public", "tests_hidden"):
                    w = stage(td, sub)
                    ok, out, n = pytest_run(w)
                    rec[f"{sub}_passed"] = n
                    if not ok or n < 2:
                        g4 = False
                        rec["warnings"].append(f"{sub}: ok={ok} n={n} " + out[-200:].replace("\n", " | "))
                rec["gates"]["G4_split_suites"] = g4
            else:
                rec["gates"]["G4_split_suites"] = None
        # G6
        if t in corpus:
            d, s = corpus[t]
            best_d = best_s = (0.0, None)
            for o, (od, os_) in corpus.items():
                if o == t:
                    continue
                rd = difflib.SequenceMatcher(None, d, od).ratio()
                if rd > best_d[0]:
                    best_d = (rd, o)
                rs = difflib.SequenceMatcher(None, s, os_).ratio()
                if rs > best_s[0]:
                    best_s = (rs, o)
            rec["sim_desc"] = {"max": round(best_d[0], 3), "task": best_d[1]}
            rec["sim_sol"] = {"max": round(best_s[0], 3), "task": best_s[1]}
            rec["gates"]["G6_similarity"] = best_d[0] < 0.70 and best_s[0] < 0.70
        # G7
        if do_mut and g2 and (td / "tests_hidden").exists():
            for suite in ("tests_hidden", "tests"):
                rec[f"mutation_{suite}"] = mutation_with_survivors(td, suite)
        rec["seconds"] = round(time.time() - t0, 1)
        rec["pass"] = all(v for v in rec["gates"].values() if v is not None)
        results[t] = rec
        flag = "PASS" if rec["pass"] else "FAIL"
        print(f"{t} {flag} tests={rec.get('n_tests')} cov={rec.get('coverage')} "
              f"sim={rec.get('sim_desc',{}).get('max')}/{rec.get('sim_sol',{}).get('max')} "
              f"{'; '.join(rec['warnings'])}")

    prev = json.load(open(REPORTS / "validation.json")) if (REPORTS / "validation.json").exists() else {}
    prev.update(results)
    prev = dict(sorted(prev.items(), key=lambda kv: (len(kv[0]), kv[0])))
    json.dump(prev, open(REPORTS / "validation.json", "w"), indent=1)
    lines = ["# v2 task validation", "", "| task | title | tests | full | public | hidden | stmt % | branch % | sim desc | sim sol | mut hidden | mut full | pass | warnings |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t, r in prev.items():
        mh = r.get("mutation_tests_hidden", {}); mf = r.get("mutation_tests", {})
        fmt = lambda m: f"{m.get('killed')}/{m.get('total')} ({m.get('score')})" if m.get("total") else "-"
        lines.append(f"| {t} | {r.get('title','')} | {r.get('n_tests','')} | {r.get('full_passed','')} | {r.get('tests_public_passed','')} | {r.get('tests_hidden_passed','')} | {r.get('coverage',{}).get('stmt','')} | {r.get('coverage',{}).get('branch','')} | {r.get('sim_desc',{}).get('max','')} ({r.get('sim_desc',{}).get('task','')}) | {r.get('sim_sol',{}).get('max','')} ({r.get('sim_sol',{}).get('task','')}) | {fmt(mh)} | {fmt(mf)} | {'yes' if r.get('pass') else 'NO'} | {'; '.join(r.get('warnings',[]))} |")
    (REPORTS / "validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    shutil.rmtree(SCRATCH, ignore_errors=True)
    n_pass = sum(1 for r in results.values() if r["pass"])
    print(f"\n{n_pass}/{len(results)} pass all gates. Report: {REPORTS / 'validation.md'}")


if __name__ == "__main__":
    main()
