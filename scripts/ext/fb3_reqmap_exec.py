#!/usr/bin/env python3
"""Execution helper for the requirement mapping (scripts/ext/fb3_reqmap.py).

Each sampled task has a record file reports/r3_fb3/fb3_reqmap_tasks/taskNNN.txt
that lists the rules of the description, the mark of the reader, and for most
rules a variant of the reference solution that breaks only that rule. This
script applies each variant to a copy of the reference solution in a temporary
directory outside the repository and runs the hidden and the public suite on
it. Nothing under tasks/ is written.

Record file format (one block per rule):

    === rule 3
    kind: behavior            (behavior or example)
    quote: text taken from the description
    read: hidden=no public=yes
    read_tests: hidden: -; public: test_name
    note: optional free text
    repeat: 5                 (optional: run the variant this many times and
                               take the union of the failing tests; used for
                               rules whose tests depend on threads or timing)
    --- find
    <text that occurs exactly once in src/solution.py>
    --- replace
    <text that takes its place>
    --- end

A rule can have several find/replace pairs. A block "--- append" ... "--- end"
adds text at the end of the solution file. A rule without a variant keeps the
mark of the reader (basis "read").

Usage
    fb3_reqmap_exec.py run task291 task026     run and print, for work in progress
    fb3_reqmap_exec.py all [workdir]           run every record file one after
                                               the other, write fb3_reqmap_exec.csv
                                               and reqmap_rules.csv

Environment of each test run: PYTHONHASHSEED=0, no bytecode files, pytest
without the cache plugin, no stop at the first failure, 180 s limit per suite.
"""
from __future__ import annotations

import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.fb3_reqmap import OUT, ROOT, RULES_CSV, draw_sample  # noqa: E402

TASKS = ROOT / "tasks" / "python"
RECORDS = OUT / "fb3_reqmap_tasks"
EXEC_CSV = OUT / "fb3_reqmap_exec.csv"
TIMEOUT = 180
PY = sys.executable


def parse_record(path: Path) -> list[dict]:
    rules, cur, mode, buf = [], None, None, []
    lines = path.read_text(encoding="utf-8").split("\n")

    def flush():
        nonlocal mode, buf
        if mode == "find":
            cur["hunks"].append(["\n".join(buf), None])
        elif mode == "replace":
            cur["hunks"][-1][1] = "\n".join(buf)
        elif mode == "append":
            cur["append"].append("\n".join(buf))
        mode, buf = None, []

    for ln in lines:
        if ln.startswith("=== rule "):
            flush()
            cur = {"rule": int(ln.split()[2]), "kind": "", "quote": "", "read": "", "read_tests": "",
                   "note": "", "repeat": "1", "hunks": [], "append": []}
            rules.append(cur)
        elif ln.rstrip() in ("--- find", "--- replace", "--- append", "--- end"):
            flush()
            mode = ln.rstrip()[4:]
            if mode == "end":
                mode = None
        elif mode:
            buf.append(ln)
        elif cur is not None and re.match(r"(kind|quote|read|read_tests|note|repeat): ?", ln):
            k, v = ln.split(":", 1)
            cur[k] = v.strip()
        elif ln.strip() and not ln.startswith("task:") and not ln.startswith("#"):
            raise ValueError(f"{path.name}: cannot parse line: {ln!r}")
    flush()
    for r in rules:
        m = re.fullmatch(r"hidden=(yes|no) public=(yes|no)", r["read"])
        if not m:
            raise ValueError(f"{path.name} rule {r['rule']}: bad read line {r['read']!r}")
        r["read_hidden"], r["read_public"] = m.groups()
        if r["kind"] not in ("behavior", "example"):
            raise ValueError(f"{path.name} rule {r['rule']}: bad kind")
        if not r["quote"]:
            raise ValueError(f"{path.name} rule {r['rule']}: no quote")
        for h in r["hunks"]:
            if h[1] is None:
                raise ValueError(f"{path.name} rule {r['rule']}: find without replace")
    if [r["rule"] for r in rules] != list(range(1, len(rules) + 1)):
        raise ValueError(f"{path.name}: rules are not numbered 1..n")
    return rules


def make_variant(src: str, rule: dict, name: str) -> str:
    out = src
    for find, rep in rule["hunks"]:
        if out.count(find) != 1:
            raise ValueError(f"{name} rule {rule['rule']}: find text occurs {out.count(find)} times: {find[:60]!r}")
        out = out.replace(find, rep)
    for a in rule["append"]:
        out = out.rstrip("\n") + "\n\n\n" + a + "\n"
    if out == src:
        raise ValueError(f"{name} rule {rule['rule']}: variant equals the reference")
    compile(out, f"{name}-rule{rule['rule']}", "exec")
    return out


def run_suite(work: Path, suite: str) -> tuple[list[str], int, str]:
    """Return (failing test names, number of tests that ran, status)."""
    env = {**os.environ, "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}
    env.pop("PYTEST_ADDOPTS", None)
    try:
        p = subprocess.run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=no", "-rfE", suite],
                           cwd=work, env=env, capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return ["TIMEOUT"], 0, "timeout"
    out = p.stdout
    failed = []
    for m in re.finditer(r"^(FAILED|ERROR) (\S+?)(?: - .*)?$", out, re.M):
        ident = m.group(2)
        nm = ident.split("::", 1)[1] if "::" in ident else "COLLECTION"
        nm = re.sub(r"\[.*\]$", "", nm)
        if nm not in failed:
            failed.append(nm)
    m = re.search(r"(\d+) passed", out)
    n_pass = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) failed", out)
    n_fail = int(m.group(1)) if m else 0
    if "COLLECTION" in failed or p.returncode not in (0, 1):
        return failed or ["COLLECTION"], n_pass + n_fail, "collection_error"
    return failed, n_pass + n_fail, "ok"


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def check_quotes(task: str, rules: list[dict]) -> list[str]:
    """Every piece of a quote (pieces are separated by [...]) must stand in the description."""
    import yaml
    raw = (TASKS / task / "task.yaml").read_text(encoding="utf-8")
    try:
        desc = _norm(yaml.safe_load(raw)["description"])
    except yaml.YAMLError:
        # a few published task files are not strict YAML; the harness reads the text after the key
        desc = _norm(raw.split("description:", 1)[1])
    bad = []
    for r in rules:
        pos = 0
        for piece in r["quote"].split("[...]"):
            piece = _norm(piece)
            if not piece:
                continue
            i = desc.find(piece, pos)
            if i < 0:
                i = desc.find(piece)
                if i < 0:
                    bad.append(f"{task} rule {r['rule']}: not in the description: {piece[:70]!r}")
                    break
            pos = i + len(piece)
    return bad


def run_task(task: str, workroot: Path) -> list[dict]:
    rules = parse_record(RECORDS / f"{task}.txt")
    for msg in check_quotes(task, rules):
        print("  QUOTE", msg)
    tdir = TASKS / task
    work = workroot / task
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    for sub in ("src", "tests_hidden", "tests_public"):
        shutil.copytree(tdir / sub, work / sub, ignore=shutil.ignore_patterns("__pycache__"))
    ref = (tdir / "src" / "solution.py").read_text(encoding="utf-8")
    base = {}
    for s in ("tests_hidden", "tests_public"):
        failed, n, status = run_suite(work, s)
        base[s] = n
        if failed or status != "ok" or n == 0:
            raise RuntimeError(f"{task}: the reference solution does not pass {s}: {failed} {status}")
    rows = []
    for r in rules:
        row = {"task": task, "rule": r["rule"], "read_hidden": r["read_hidden"], "read_public": r["read_public"],
               "variant": "yes" if (r["hunks"] or r["append"]) else "no", "status": "", "hidden_failed": "",
               "public_failed": "", "n_hidden": base["tests_hidden"], "n_public": base["tests_public"],
               "runs": "", "hidden_fail_runs": "", "public_fail_runs": ""}
        if row["variant"] == "yes":
            (work / "src" / "solution.py").write_text(make_variant(ref, r, task), encoding="utf-8")
            n_rep = int(r["repeat"])
            hf, pf, hs, ps, hruns, pruns = [], [], "ok", "ok", 0, 0
            for _ in range(n_rep):
                h1, _, hs1 = run_suite(work, "tests_hidden")
                p1, _, ps1 = run_suite(work, "tests_public")
                hf += [x for x in h1 if x not in hf]
                pf += [x for x in p1 if x not in pf]
                hruns += bool(h1)
                pruns += bool(p1)
                hs = hs1 if hs1 != "ok" else hs
                ps = ps1 if ps1 != "ok" else ps
            row["runs"], row["hidden_fail_runs"], row["public_fail_runs"] = n_rep, hruns, pruns
            row["status"] = hs if hs != "ok" else ps
            row["hidden_failed"] = ", ".join(hf)
            row["public_failed"] = ", ".join(pf)
        rows.append({**row, "_rule": r})
    (work / "src" / "solution.py").write_text(ref, encoding="utf-8")
    return rows


def final_row(row: dict, meta: dict) -> dict:
    r = row["_rule"]
    if row["variant"] == "yes":
        if row["status"] == "collection_error":
            raise RuntimeError(f"{row['task']} rule {row['rule']}: the variant cannot be imported")
        hidden = "yes" if row["hidden_failed"] else "no"
        public = "yes" if row["public_failed"] else "no"
        tests = f"hidden: {row['hidden_failed'] or '-'}; public: {row['public_failed'] or '-'}"
        basis = "executed"
    else:
        hidden, public, tests, basis = r["read_hidden"], r["read_public"], r["read_tests"], "read"
    return {"task": row["task"], "set": meta["set"], "category": meta["category"], "rule": row["rule"],
            "quote": r["quote"], "hidden": hidden, "public": public, "tests": tests, "basis": basis,
            "kind": r["kind"], "note": r["note"]}


def _short(names: str) -> str:
    xs = names.split(", ") if names else []
    if not xs:
        return "-"
    return xs[0] + (f" (+{len(xs) - 1})" if len(xs) > 1 else "")


def show(rows: list[dict]) -> None:
    for row in rows:
        r = row["_rule"]
        if row["variant"] == "yes":
            eh = "yes" if row["hidden_failed"] else "no"
            ep = "yes" if row["public_failed"] else "no"
            flag = "" if (eh, ep) == (r["read_hidden"], r["read_public"]) else "   <-- differs from the reading"
            if row["status"] != "ok":
                flag += f"   <-- {row['status']}"
            print(f"  rule {row['rule']:>2} exec hidden={eh} public={ep} "
                  f"(read {r['read_hidden']}/{r['read_public']}) "
                  f"H: {_short(row['hidden_failed'])} P: {_short(row['public_failed'])}{flag}")
        else:
            print(f"  rule {row['rule']:>2} read hidden={r['read_hidden']} public={r['read_public']} (no variant)")


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "run":
        workroot = Path(tempfile.mkdtemp(prefix="fb3_reqmap_"))
        for t in sys.argv[2:]:
            print(f"{t} (work in {workroot})")
            show(run_task(t, workroot))
        shutil.rmtree(workroot, ignore_errors=True)
    elif cmd == "all":
        workroot = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(tempfile.mkdtemp(prefix="fb3_reqmap_"))
        assert ROOT not in workroot.resolve().parents, "the work directory must be outside the repository"
        sample = draw_sample()
        exec_rows, final = [], []
        for meta in sample:
            rows = run_task(meta["task"], workroot)
            print(meta["task"])
            show(rows)
            for row in rows:
                final.append(final_row(row, meta))
                exec_rows.append({k: v for k, v in row.items() if k != "_rule"})
        with open(EXEC_CSV, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(exec_rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(exec_rows)
        with open(RULES_CSV, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(final[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(final)
        print(f"wrote {EXEC_CSV.name} and {RULES_CSV.name}: {len(final)} rules")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
