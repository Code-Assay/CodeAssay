#!/usr/bin/env python3
"""Status of every measurement tool for every final program of the 260 r3 runs, and corrected measurements.

Specification: reports/r3_fb5/SPEC_quality.md. This check was added when the results of the study
were known.

Why. `scripts/ext/r3_quality.py` (through `scripts/remeasure_quality.py`) kept only the standard output of
Flake8, did not read the error list of Bandit, hid every Radon exception and stored no parse error of
Semgrep. A program that a tool could not analyze was therefore stored as a program without findings.
This script runs the same tools with the same arguments on the same stored programs and records, for
every program and tool, one of four states:

  analyzed        the tool processed the file and returned a result
  parse_failure   the tool reported that it could not parse the file (Semgrep: could parse it in part)
  tool_failure    the tool ended with an error that is no parse error (a crash)
  missing         the tool gave no value and no error (for example no function or class for complexity)

Semgrep stops a rule on a file after 5 seconds. Under load this happens for a few large files and is
not the same from one run to the next. A scan with such a timeout is repeated without a time limit, and
the repeated scan is used. Which scans were repeated is printed and not stored, since it differs between runs.

A crash is read from the error stream and from the output of the tool, because Flake8 and Bandit also end
with return code 1 when they report findings. Flake8 runs once per run with `--benchmark`, which prints
the number of files it processed. A run counts as complete only if the error stream holds no traceback,
the return code is 0 or 1, and that number equals the number of staged files. Otherwise every file of the
run is checked in a process of its own, so that one file that makes Flake8 crash does not remove the
values of the others.

It also records whether a program holds code. A stored program that consists only of a file path, or of
one short line of text, holds no code (rule `short_file` of `r3_stats.py`, repeated here).

Nothing here calls a model API. With `--semgrep scan` Semgrep downloads its two public rule sets from the
Semgrep registry, as in the study. It runs with `--metrics=off` and `--disable-version-check`, so it
sends nothing about the scanned files. The registry gives a rule set no version number. The script
stores the SHA-256 of each rule set file and the list of the rule identifiers that Semgrep ran.

Reads   .agent_runs/r3-<slug>-<std|sec>-rep<k>/cache/*.py and grades.csv   (the stored programs; read only)
        reports/r3/r3_quality.csv                                           (stored measurements, to compare)
        configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json
Writes  only below reports/r3_fb5/:
        quality_corrected.csv        one row per measured program, the columns of r3_quality.csv plus status
        tool_status.csv              one row per cell (also the cells without a program), state per tool
        tool_runs.csv                one row per run and tool process: return code, error stream, files
        tool_failures.csv            every parse failure and tool failure with the message of the tool
        tool_compare_stored.csv      per column, how many programs differ from r3_quality.csv
        tool_compare_rows.csv        every value that differs from r3_quality.csv
        tool_table.csv               the table per tool (analyzed, parse failures, tool failures, missing)
        tool_table_by_config.csv     programs left out of the scanner denominator, per model and prompt
        semgrep_rulesets.csv         rule sets: number of rules, SHA-256, Semgrep version
        semgrep_rules.csv            the rule identifiers that Semgrep ran
        scanner_rates.csv            scanner rates per model and prompt under three denominators
        scanner_values.csv           every scanner value of the manuscript, old and new denominator
        r2_tool_check.csv            with --r2-check only: the three local tools again on the r2 programs

No timestamp and no absolute path is written, so a second run on the same data and the same rule sets
gives the same bytes.

Run from the worktree root (measure one run first to see the time):

    .venv/bin/python scripts/ext/fb5_tools.py --only r3-gemma3-4b-std-rep1 --dry
    .venv/bin/python scripts/ext/fb5_tools.py --workers 4
    .venv/bin/python scripts/ext/fb5_tools.py --report-only     # tables again from the files written before
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures as cf
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import warnings
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import remeasure_quality as RQ  # noqa: E402  (tool paths, arguments and rule sets of the study)

from radon.complexity import cc_visit  # noqa: E402
from radon.raw import analyze as raw_analyze  # noqa: E402

RUNS = ROOT / ".agent_runs"
R3 = ROOT / "reports" / "r3"
OUT = ROOT / "reports" / "r3_fb5"
PROMPTS = ("std", "sec")
EXPECTED = {"flake8": "7.3.0", "radon": "6.0.1", "bandit": "1.8.6", "semgrep": "1.172.0", "python": "3.12.7"}
REGISTRY = "https://semgrep.dev/c/"
STATES = ("analyzed", "parse_failure", "tool_failure", "missing")

# columns of reports/r3/r3_quality.csv, in its order
QFIELDS = ["run", "model", "prompt", "rep", "task", "final_hidden_pass", "parses",
           "flake8_total", "flake8_ws", "flake8_nonws", "flake8_codes",
           "raw_loc", "lloc", "sloc", "cc_mean", "cc_max", "cc_blocks",
           "style_per100_lloc", "style_nonws_per100_lloc",
           "bandit_total", "bandit_high", "bandit_medium", "bandit_low", "bandit_tests",
           "semgrep_total", "semgrep_error", "semgrep_warning", "semgrep_info", "semgrep_rules"]
STATUS_FIELDS = ["content", "holds_code", "flake8_status", "radon_raw_status", "radon_cc_status",
                 "bandit_status", "semgrep_status"]
FLAKE8_COLS = ["flake8_total", "flake8_ws", "flake8_nonws", "flake8_codes", "style_per100_lloc",
               "style_nonws_per100_lloc"]
BANDIT_COLS = ["bandit_total", "bandit_high", "bandit_medium", "bandit_low", "bandit_tests"]
SEMGREP_COLS = ["semgrep_total", "semgrep_error", "semgrep_warning", "semgrep_info", "semgrep_rules"]

PATH_ONLY = re.compile(r"^[\w./\\-]+\.py$")


# ---------------------------------------------------------------- helpers

def short_file(path: Path) -> str:
    """Class of a stored program that holds no code. Same rule as r3_stats.py: 'path', 'text' or ''."""
    if path.stat().st_size > 200:
        return ""
    s = path.read_text(encoding="utf-8", errors="replace").strip()
    if PATH_ONLY.match(s):
        return "path"
    if "\n" not in s and len(s) < 80 and "def " not in s and "import" not in s:
        return "text"
    return ""


def run_list() -> list[tuple[str, str, str, int]]:
    models = json.loads((ROOT / "configs" / "r3_panel.json").read_text())["models"]
    return [(f"r3-{m['slug']}-{p}-rep{k}", m["slug"], p, k) for m in models for p in PROMPTS for k in range(1, 6)]


def clean(text: str, stage: Path) -> str:
    """Error text without the staging directory, the repository path and the home directory."""
    for a, b in ((str(stage), "<stage>"), (str(stage.resolve()), "<stage>"), (str(ROOT), "<root>"),
                 (str(Path.home()), "<home>")):
        text = text.replace(a, b)
    # Paths of installed packages differ between machines; keep only the part below site-packages.
    text = re.sub(r"<home>/[^\"\n]*?/site-packages/", "<site-packages>/", text)
    return text


def stderr_class(err: str) -> str:
    if not err.strip():
        return "empty"
    if "Traceback (most recent call last)" in err:
        return "traceback"
    lines = [x for x in err.splitlines() if x.strip()]
    if all("Warning" in x or "WARNING" in x or "warn" in x for x in lines):
        return "warnings only"
    return "other text"


def last_line(err: str) -> str:
    lines = [x.strip() for x in err.splitlines() if x.strip()]
    return lines[-1][:300] if lines else ""


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def stderr_record(err: str, stage: Path) -> tuple[str, str, str]:
    """(class, last line, SHA-256) of an error stream. Warnings of parallel workers arrive in no fixed order,
    so the lines are sorted before hashing, and the last line is kept only for a traceback."""
    text = clean(err, stage)
    kind = stderr_class(text)
    return kind, last_line(text) if kind == "traceback" else "", sha("\n".join(sorted(text.splitlines())))


def versions() -> dict[str, str]:
    def first(cmd: list[str]) -> str:
        p = subprocess.run(cmd, capture_output=True, text=True)
        out = (p.stdout or p.stderr).strip().splitlines()
        return out[-1].strip() if out else ""
    import radon
    fl = " ".join(subprocess.run([str(RQ.FLAKE8), "--version"], capture_output=True, text=True).stdout.split())
    bd = subprocess.run([str(RQ.BANDIT), "--version"], capture_output=True, text=True).stdout.splitlines()
    return {"python": ".".join(str(x) for x in sys.version_info[:3]),
            "flake8": fl.split()[0] if fl else "", "flake8_plugins": fl,
            "radon": radon.__version__,
            "bandit": bd[0].split()[-1] if bd else "",
            "semgrep": first([RQ.semgrep_bin(), "--version"])}


# ---------------------------------------------------------------- tools

def flake8_parse(stdout: str) -> tuple[dict[str, Counter], int | None]:
    """Findings per file name, and the number of files that Flake8 says it processed."""
    out: dict[str, Counter] = defaultdict(Counter)
    files = None
    for line in stdout.splitlines():
        if "\t" in line:
            path, code = line.rsplit("\t", 1)
            out[Path(path).name][code.strip()] += 1
        else:
            m = re.match(r"^(\d+)\s+total files processed$", line.strip())
            if m:
                files = int(m.group(1))
    return out, files


def flake8_one(path: Path) -> tuple[str, int, Counter, str]:
    cmd = [str(RQ.FLAKE8), *RQ.FLAKE8_ARGS, "--format=%(path)s\t%(code)s", str(path)]
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT))
    found, _ = flake8_parse(p.stdout)
    return path.name, p.returncode, found.get(path.name, Counter()), p.stderr


def run_flake8(dest: Path, names: list[str]) -> tuple[dict[str, dict], dict]:
    """One Flake8 process for the run, as in the study, plus `--benchmark`. File by file after a crash."""
    cmd = [str(RQ.FLAKE8), *RQ.FLAKE8_ARGS, "--benchmark", "--format=%(path)s\t%(code)s", str(dest)]
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT))
    found, files = flake8_parse(p.stdout)
    complete = p.returncode in (0, 1) and "Traceback" not in p.stderr and files == len(names)
    kind, last, digest = stderr_record(p.stderr, dest.parent)
    info = {"tool": "flake8", "process": "one process for the run", "returncode": p.returncode,
            "stderr_class": kind, "stderr_last_line": last, "stderr_sha256": digest, "files_staged": len(names),
            "files_reported": "" if files is None else files, "complete": int(complete), "fallback": 0,
            "failures": []}
    res: dict[str, dict] = {}
    if complete:
        for n in names:
            res[n] = {"state": "analyzed", "codes": found.get(n, Counter()), "detail": ""}
    else:
        info["fallback"] = 1
        info["failures"].append(("<run>", "tool_failure", clean(p.stderr, dest.parent)[-4000:]))
        with cf.ThreadPoolExecutor(max_workers=6) as ex:
            for name, rc, codes, err in ex.map(flake8_one, [dest / n for n in names]):
                if rc in (0, 1) and "Traceback" not in err:
                    res[name] = {"state": "analyzed", "codes": codes, "detail": ""}
                else:
                    res[name] = {"state": "tool_failure", "codes": None, "detail": last_line(clean(err, dest.parent))}
                    info["failures"].append((name, "tool_failure", clean(err, dest.parent)[-4000:]))
    for n in names:
        if res[n]["state"] == "analyzed" and res[n]["codes"].get("E999", 0):
            res[n]["state"] = "parse_failure"
            res[n]["detail"] = "E999"
    return res, info


def run_bandit(dest: Path, names: list[str]) -> tuple[dict[str, dict], dict]:
    p = subprocess.run([str(RQ.BANDIT), "-r", str(dest), "-f", "json", "-q"], capture_output=True, text=True)
    kind, last, digest = stderr_record(p.stderr, dest.parent)
    info = {"tool": "bandit", "process": "one process for the run", "returncode": p.returncode,
            "stderr_class": kind, "stderr_last_line": last, "stderr_sha256": digest, "files_staged": len(names),
            "files_reported": "",
            "complete": 0, "fallback": 0, "failures": []}
    res = {n: {"state": "missing", "sev": Counter(), "tests": Counter(), "total": 0, "detail": ""} for n in names}
    try:
        data = json.loads(p.stdout)
    except json.JSONDecodeError:
        for n in names:
            res[n]["state"] = "tool_failure"
            res[n]["detail"] = "no JSON output"
        info["failures"].append(("<run>", "tool_failure", clean(p.stderr, dest.parent)[-4000:]))
        return res, info
    in_metrics = {Path(k).name for k in data.get("metrics", {}) if k != "_totals"}
    for n in names:
        if n in in_metrics:
            res[n]["state"] = "analyzed"
    for e in data.get("errors", []):
        n = Path(e.get("filename", "")).name
        if n not in res:
            continue
        reason = str(e.get("reason", ""))
        res[n]["state"] = "parse_failure" if "syntax error" in reason.lower() else "tool_failure"
        res[n]["detail"] = reason[:300]
        info["failures"].append((n, res[n]["state"], reason[:4000]))
    for r in data.get("results", []):
        n = Path(r.get("filename", "")).name
        if n in res:
            res[n]["total"] += 1
            res[n]["sev"][r.get("issue_severity", "UNDEFINED")] += 1
            res[n]["tests"][r.get("test_id", "")] += 1
    info["files_reported"] = len(in_metrics & set(names))
    info["complete"] = int(all(res[n]["state"] != "missing" for n in names))
    return res, info


def run_radon(dest: Path, names: list[str]) -> dict[str, dict]:
    """Line counts and cyclomatic complexity, as in the study, with the exception of each failure kept."""
    out = {}
    for n in names:
        src = (dest / n).read_text(encoding="utf-8", errors="replace")
        rec = {"loc": None, "lloc": None, "sloc": None, "cc_mean": None, "cc_max": None, "cc_blocks": 0,
               "raw_state": "analyzed", "raw_detail": "", "cc_state": "analyzed", "cc_detail": ""}
        try:
            r = raw_analyze(src)
            rec.update(loc=r.loc, lloc=r.lloc, sloc=r.sloc)
        except (SyntaxError, IndentationError) as e:
            rec["raw_state"], rec["raw_detail"] = "parse_failure", type(e).__name__
        except Exception as e:  # noqa: BLE001  (the tokenizer raises TokenError for an unfinished file)
            name = type(e).__name__
            rec["raw_state"] = "parse_failure" if name == "TokenError" else "tool_failure"
            rec["raw_detail"] = f"{name}: {str(e)[:200]}"
        try:
            vals = [b.complexity for b in cc_visit(src)]
            rec["cc_blocks"] = len(vals)
            if vals:
                rec["cc_mean"] = sum(vals) / len(vals)
                rec["cc_max"] = max(vals)
            else:
                rec["cc_state"], rec["cc_detail"] = "missing", "no function or class"
        except SyntaxError as e:
            rec["cc_state"], rec["cc_detail"] = "parse_failure", type(e).__name__
        except Exception as e:  # noqa: BLE001
            rec["cc_state"], rec["cc_detail"] = "tool_failure", f"{type(e).__name__}: {str(e)[:200]}"
        out[n] = rec
    return out


def semgrep_error_kind(e: dict) -> tuple[str, str]:
    """(state, short label) of one entry of the Semgrep error list."""
    t = e.get("type")
    label = t[0] if isinstance(t, list) and t else str(t)
    msg = str(e.get("message", ""))
    if label in ("PartialParsing", "Syntax error", "Lexical error", "ParseError", "OtherParseError",
                 "AstBuilderError") or "Syntax error" in msg:
        return "parse_failure", label
    return "tool_failure", label


def run_semgrep(dest: Path, names: list[str], ruleset: str) -> tuple[dict[str, dict], dict]:
    """One rule set over the staged run. The command of the study plus --metrics=off, no version check, --time."""
    base = [RQ.semgrep_bin(), "--quiet", "--json", "--metrics=off", "--disable-version-check", "--time"]

    def scan(extra: list[str]):
        data, p = None, None
        for attempt in range(4):
            p = subprocess.run(base + extra + ["--config", ruleset, str(dest)], capture_output=True, text=True)
            try:
                data = json.loads(p.stdout)
                break
            except json.JSONDecodeError:
                time.sleep(5 * (attempt + 1))
        if data is None:
            raise SystemExit(f"semgrep produced no JSON for {dest.name}/{ruleset}: {p.stderr[:400]}")
        return data, p

    data, p = scan([])
    repeated = 0
    if any(semgrep_error_kind(e)[1] == "Timeout" for e in data.get("errors", [])):
        # The limit of 5 seconds per rule and file depends on the load of the machine. The scan is repeated
        # without a time limit, and the repeated scan is the one that is used.
        data, p = scan(["--timeout", "0"])
        repeated = 1
    scanned = {Path(x).name for x in data.get("paths", {}).get("scanned", [])}
    rules = sorted(x["id"] if isinstance(x, dict) else str(x) for x in data.get("time", {}).get("rules", []))
    res = {n: {"state": "analyzed" if n in scanned else "missing", "sev": Counter(), "rules": Counter(),
               "detail": ""} for n in names}
    info = {"tool": f"semgrep {ruleset}", "process": "one process for the run", "returncode": p.returncode,
            "stderr_class": "not read (--quiet)", "stderr_last_line": "", "stderr_sha256": "",
            "files_staged": len(names), "files_reported": len(scanned & set(names)),
            "complete": int(scanned >= set(names)), "fallback": repeated, "failures": [], "rules": rules,
            "version": data.get("version", "")}
    for e in data.get("errors", []):
        n = Path(str(e.get("path", ""))).name
        state, label = semgrep_error_kind(e)
        if n not in res:
            info["failures"].append(("<run>", state, clean(str(e.get("message", "")), dest.parent)[:4000]))
            if state == "tool_failure":
                info["complete"] = 0
            continue
        if res[n]["state"] != "tool_failure":
            res[n]["state"] = state
        res[n]["detail"] = label
        info["failures"].append((n, state, f"{label}: " + clean(str(e.get("message", "")), dest.parent)[:1000]))
    for r in data.get("results", []):
        n = Path(r.get("path", "")).name
        if n in res:
            res[n]["sev"][str(r.get("extra", {}).get("severity", "")).upper()] += 1
            res[n]["rules"][r.get("check_id", "")] += 1
    return res, info


# ---------------------------------------------------------------- one run

def worst(a: str, b: str) -> str:
    order = {"analyzed": 0, "parse_failure": 1, "missing": 2, "tool_failure": 3}
    return a if order[a] >= order[b] else b


def measure_run(args: tuple) -> dict:
    run, slug, prompt, rep, semgrep, stage_dir = args
    warnings.simplefilter("ignore", SyntaxWarning)   # escape sequences in the stored programs
    root = RUNS / run
    with open(root / "grades.csv", encoding="utf-8") as f:
        grades = {r["task"]: r for r in csv.DictReader(f)}
    with tempfile.TemporaryDirectory(prefix="fb5q_", dir=stage_dir) as tmp:
        dest = Path(tmp) / run.replace(".", "_")
        dest.mkdir()
        mapping: dict[str, str] = {}
        for f in sorted((root / "cache").glob("*.py")):
            task = f.name.split("__")[0]
            if task not in grades or grades[task]["program_present"] != "True":
                continue
            shutil.copy(f, dest / f"{task}.py")
            mapping[f"{task}.py"] = task
        names = sorted(mapping)
        fl, fl_info = run_flake8(dest, names)
        bd, bd_info = run_bandit(dest, names)
        rd = run_radon(dest, names)
        infos = [fl_info, bd_info]
        sg = {n: {"state": "not run", "sev": Counter(), "rules": Counter(), "detail": []} for n in names}
        if semgrep == "scan":
            for n in names:
                sg[n]["state"] = "analyzed"
            for ruleset in RQ.SEMGREP_RULESETS:
                res, info = run_semgrep(dest, names, ruleset)
                infos.append(info)
                for n in names:
                    sg[n]["state"] = worst(sg[n]["state"], res[n]["state"])
                    sg[n]["sev"].update(res[n]["sev"])
                    sg[n]["rules"].update(res[n]["rules"])
                    if res[n]["detail"]:
                        sg[n]["detail"].append(f"{ruleset} {res[n]['detail']}")
        rows, status = [], []
        for n in names:
            task = mapping[n]
            path = dest / n
            try:
                ast.parse(path.read_text(encoding="utf-8", errors="replace"))
                parses, parse_detail = 1, ""
            except SyntaxError as e:
                parses, parse_detail = 0, f"SyntaxError: {str(e.msg)[:120]}"
            except Exception as e:  # noqa: BLE001  (for example a null byte: ValueError)
                parses, parse_detail = 0, f"{type(e).__name__}: {str(e)[:120]}"
            short = short_file(path)
            content = short or "code"
            c = fl[n]["codes"]
            r = rd[n]
            lloc = r["lloc"]
            b, s = bd[n], sg[n]
            row = {"run": run, "model": slug, "prompt": prompt, "rep": rep, "task": task,
                   "final_hidden_pass": int(grades[task]["final_hidden_pass"] == "True"), "parses": parses,
                   "raw_loc": "" if r["loc"] is None else r["loc"], "lloc": "" if lloc is None else lloc,
                   "sloc": "" if r["sloc"] is None else r["sloc"],
                   "cc_mean": "" if r["cc_mean"] is None else f"{r['cc_mean']:.4f}",
                   "cc_max": "" if r["cc_max"] is None else r["cc_max"], "cc_blocks": r["cc_blocks"]}
            if c is None:
                for k in FLAKE8_COLS:
                    row[k] = ""
            else:
                ws = sum(c[k] for k in RQ.WHITESPACE_CODES)
                total = sum(c.values())
                row.update({"flake8_total": total, "flake8_ws": ws, "flake8_nonws": total - ws,
                            "flake8_codes": RQ.counter_str(c),
                            "style_per100_lloc": "" if not lloc else f"{100 * total / lloc:.4f}",
                            "style_nonws_per100_lloc": "" if not lloc else f"{100 * (total - ws) / lloc:.4f}"})
            row.update({"bandit_total": b["total"], "bandit_high": b["sev"].get("HIGH", 0),
                        "bandit_medium": b["sev"].get("MEDIUM", 0), "bandit_low": b["sev"].get("LOW", 0),
                        "bandit_tests": RQ.counter_str(b["tests"])})
            if semgrep == "scan":
                row.update({"semgrep_total": sum(s["sev"].values()), "semgrep_error": s["sev"].get("ERROR", 0),
                            "semgrep_warning": s["sev"].get("WARNING", 0), "semgrep_info": s["sev"].get("INFO", 0),
                            "semgrep_rules": RQ.counter_str(s["rules"])})
            else:
                row.update({k: "" for k in SEMGREP_COLS})
            st = {"content": content, "holds_code": int(content == "code"),
                  "flake8_status": fl[n]["state"], "radon_raw_status": r["raw_state"],
                  "radon_cc_status": r["cc_state"], "bandit_status": b["state"], "semgrep_status": s["state"]}
            row.update(st)
            rows.append(row)
            status.append({"run": run, "model": slug, "prompt": prompt, "rep": rep, "task": task,
                           "program_present": 1, "final_hidden_pass": row["final_hidden_pass"], "content": content,
                           "parses": parses, "parse_detail": parse_detail, **{k: st[k] for k in STATUS_FIELDS[2:]},
                           "flake8_detail": fl[n]["detail"], "radon_raw_detail": r["raw_detail"],
                           "radon_cc_detail": r["cc_detail"], "bandit_detail": b["detail"],
                           "semgrep_detail": "; ".join(s["detail"])})
        for task in sorted(set(grades) - set(mapping.values())):
            status.append({"run": run, "model": slug, "prompt": prompt, "rep": rep, "task": task,
                           "program_present": 0, "final_hidden_pass": int(grades[task]["final_hidden_pass"] == "True"),
                           "content": "none", "parses": "", "parse_detail": "",
                           **{k: "no program" for k in STATUS_FIELDS[2:]}, "flake8_detail": "", "radon_raw_detail": "",
                           "radon_cc_detail": "", "bandit_detail": "", "semgrep_detail": ""})
    return {"run": run, "rows": rows, "status": status, "infos": infos}


# ---------------------------------------------------------------- output of the measurement

def write_csv(name: str, header: list[str], rows: list) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([r.get(h, "") for h in header] if isinstance(r, dict) else r)


def ruleset_digest(ruleset: str) -> tuple[str, int]:
    """SHA-256 and size of the rule set file that the registry serves. Sends nothing but the request."""
    req = urllib.request.Request(REGISTRY + ruleset, headers={"User-Agent": "curl/8"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    return hashlib.sha256(body).hexdigest(), len(body)


def measure(a: argparse.Namespace) -> None:
    v = versions()
    for k, want in EXPECTED.items():
        note = "as in the study" if v[k] == want else f"DIFFERS from the study ({want})"
        print(f"version {k}: {v[k]} ({note})", flush=True)
    runs = [r for r in run_list() if a.only in r[0]]
    from ext.fb6_inputs import need
    need("fb5_tools.py", records=[RUNS / r[0] / "grades.csv" for r in runs], programs=[RUNS / r[0] / "cache" for r in runs])
    before = {}
    if a.semgrep == "scan":
        before = {rs: ruleset_digest(rs) for rs in RQ.SEMGREP_RULESETS}
    t0 = time.time()
    results = []
    jobs = [(*r, a.semgrep, a.stage_dir or None) for r in runs]
    with cf.ProcessPoolExecutor(max_workers=a.workers) as ex:
        for i, res in enumerate(ex.map(measure_run, jobs), 1):
            results.append(res)
            flags = [f"{x['tool']} not complete" for x in res["infos"] if not x["complete"]]
            print(f"[{i}/{len(jobs)}] {res['run']}: {len(res['rows'])} programs, {time.time() - t0:.0f} s"
                  + ("  ! " + "; ".join(flags) if flags else ""), flush=True)
    print(f"measurement time: {time.time() - t0:.0f} s for {len(jobs)} runs with {a.workers} workers", flush=True)
    if a.dry:
        for res in results:
            for x in res["infos"]:
                print(res["run"], x["tool"], "rc", x["returncode"], x["stderr_class"], "files", x["files_reported"],
                      "of", x["files_staged"], "complete", x["complete"], "fallback", x["fallback"],
                      "failures", len(x["failures"]))
        print("dry run: nothing written")
        return
    if a.only:
        raise SystemExit("--only without --dry writes nothing: the output files must cover all 260 runs")
    rows = [r for res in results for r in res["rows"]]
    status = [r for res in results for r in res["status"]]

    # comparison with the stored measurement, on the values as the tools returned them
    with open(R3 / "r3_quality.csv", encoding="utf-8") as f:
        stored = {(r["run"], r["task"]): r for r in csv.DictReader(f)}
    if set(stored) != {(r["run"], r["task"]) for r in rows}:
        raise SystemExit("the measured programs are not the programs of r3_quality.csv")
    diff_rows, per_col, per_col_runs = [], Counter(), defaultdict(set)
    for r in rows:
        s = stored[(r["run"], r["task"])]
        for col in QFIELDS:
            if a.semgrep != "scan" and col in SEMGREP_COLS:
                continue
            if str(r[col]) != s[col]:
                per_col[col] += 1
                per_col_runs[col].add(r["run"])
                diff_rows.append([r["run"], r["task"], r["final_hidden_pass"], col, s[col], r[col],
                                  r["flake8_status"] if col in FLAKE8_COLS else ""])
    write_csv("tool_compare_stored.csv", ["column", "programs_compared", "programs_that_differ", "runs_with_a_difference",
                                          "runs"],
              [[c, len(rows) if not (a.semgrep != "scan" and c in SEMGREP_COLS) else 0, per_col[c],
                len(per_col_runs[c]), " ".join(sorted(per_col_runs[c])) if len(per_col_runs[c]) <= 8 else "more than 8"]
               for c in QFIELDS])
    write_csv("tool_compare_rows.csv", ["run", "task", "final_hidden_pass", "column", "stored", "rerun", "flake8_status"],
              diff_rows)

    # corrected file: a program that a tool did not analyze has a missing value, not zero findings
    for r in rows:
        if r["bandit_status"] != "analyzed":
            for k in BANDIT_COLS:
                r[k] = ""
    write_csv("quality_corrected.csv", QFIELDS + STATUS_FIELDS, rows)
    write_csv("tool_status.csv", ["run", "model", "prompt", "rep", "task", "program_present", "final_hidden_pass",
                                  "content", "parses", "parse_detail"] + STATUS_FIELDS[2:]
              + ["flake8_detail", "radon_raw_detail", "radon_cc_detail", "bandit_detail", "semgrep_detail"], status)
    run_rows, fail_rows, rule_sets = [], [], {}
    for res in results:
        for x in res["infos"]:
            rs = x["tool"].split(" ", 1)[1] if x["tool"].startswith("semgrep ") else ""
            rules_hash = sha("\n".join(x["rules"])) if rs else ""
            run_rows.append([res["run"], x["tool"], x["process"], x["returncode"], x["stderr_class"],
                             x["stderr_last_line"], x["stderr_sha256"], x["files_staged"], x["files_reported"],
                             x["complete"], "" if rs else x["fallback"], len(x.get("rules", [])) if rs else "",
                             rules_hash])
            if rs and x["fallback"]:
                print(f"{res['run']}: {x['tool']} repeated without a time limit after a timeout", flush=True)
            for name, state, text in x["failures"]:
                fail_rows.append([res["run"], x["tool"], name.removesuffix(".py"), state, " ".join(text.split())[-1500:]])
            if rs:
                rule_sets.setdefault(rs, {}).setdefault((rules_hash, x["version"]), []).append((res["run"], x["rules"]))
    write_csv("tool_runs.csv", ["run", "tool", "process", "returncode", "stderr_class", "stderr_last_line",
                                "stderr_sha256", "files_staged", "files_reported", "complete", "fallback",
                                "semgrep_rules_run", "semgrep_rule_ids_sha256"], run_rows)
    write_csv("tool_failures.csv", ["run", "tool", "task_or_run", "state", "message"], fail_rows)
    if a.semgrep == "scan":
        after = {rs: ruleset_digest(rs) for rs in RQ.SEMGREP_RULESETS}
        rs_rows, id_rows = [], []
        for rs in RQ.SEMGREP_RULESETS:
            for (h, ver), members in sorted(rule_sets[rs].items()):
                rs_rows.append([rs, ver, len(members), len(members[0][1]), h, before[rs][0], before[rs][1],
                                "yes" if before[rs] == after[rs] else "NO"])
            first = sorted(rule_sets[rs].items())[0][1][0][1]
            id_rows += [[rs, x] for x in first]
        write_csv("semgrep_rulesets.csv", ["ruleset", "semgrep_version", "runs", "rules_run", "rule_ids_sha256",
                                           "registry_file_sha256", "registry_file_bytes",
                                           "registry_file_same_before_and_after"], rs_rows)
        write_csv("semgrep_rules.csv", ["ruleset", "rule_id"], id_rows)
    write_csv("tool_versions.csv", ["software", "installed", "study"],
              [[k, v[k], EXPECTED[k]] for k in EXPECTED] + [["flake8 plugins", v["flake8_plugins"], ""]])


# ---------------------------------------------------------------- tables and scanner rates

def load(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(x: str) -> int:
    return int(x) if x not in ("", None) else 0


def report() -> None:
    meta = {m["slug"]: m for m in json.loads((ROOT / "configs" / "r3_panel.json").read_text())["models"]}
    slugs = list(meta)
    panel = [s for s in slugs if meta[s]["arm"] == "panel"]
    cat = {**json.loads((ROOT / "tasks" / "categories.json").read_text()),
           **json.loads((ROOT / "tasks" / "categories_v2.json").read_text())}
    status = load(OUT / "tool_status.csv")
    new = load(OUT / "quality_corrected.csv")
    old = load(R3 / "r3_quality.csv")
    semgrep_run = any(r["semgrep_status"] not in ("not run", "no program") for r in status)

    # ---- table per tool
    groups = {"all 26 models": set(slugs), "panel (19 models)": set(panel),
              "conference models (7)": set(slugs) - set(panel)}
    tools = [("Python parser (ast.parse)", None), ("Flake8 (style findings)", "flake8_status"),
             ("Radon, line counts", "radon_raw_status"), ("Radon, cyclomatic complexity", "radon_cc_status"),
             ("Bandit", "bandit_status"), ("Semgrep (two rule sets)", "semgrep_status")]
    trows = []
    for gname, members in groups.items():
        for scope in ("all final programs", "programs that pass the hidden tests"):
            sel = [r for r in status if r["model"] in members and r["program_present"] == "1"
                   and (scope == "all final programs" or r["final_hidden_pass"] == "1")]
            cells = sum(1 for r in status if r["model"] in members
                        and (scope == "all final programs" or r["final_hidden_pass"] == "1"))
            for label, col in tools:
                if col is None:
                    c = Counter("analyzed" if r["parses"] == "1" else "parse_failure" for r in sel)
                else:
                    c = Counter(r[col] for r in sel)
                nocode = sum(1 for r in sel if r["content"] != "code"
                             and (r["parses"] == "1" if col is None else r[col] == "analyzed"))
                trows.append([gname, scope, label, cells, cells - len(sel), len(sel), c["analyzed"], c["parse_failure"],
                              c["tool_failure"], c["missing"], c["not run"], nocode, c["analyzed"] - nocode])
    write_csv("tool_table.csv", ["models", "programs", "tool", "cells", "cells_without_program", "programs_measured",
                                 "analyzed", "parse_failure", "tool_failure", "missing", "not_run",
                                 "analyzed_but_no_code", "analyzed_and_holds_code"], trows)

    # ---- left out of the scanner denominator, per model and prompt
    by = defaultdict(Counter)
    for r in status:
        k = by[(r["model"], r["prompt"])]
        k["cells"] += 1
        if r["program_present"] != "1":
            k["no_program"] += 1
            continue
        k["programs"] += 1
        if r["parses"] != "1":
            k["not_parsed"] += 1
        elif r["content"] != "code":
            k["parsed_no_code"] += 1
            k["parsed_path"] += r["content"] == "path"
            k["parsed_text"] += r["content"] == "text"
        else:
            k["parse_and_code"] += 1
        k["not_parsed_no_code"] += r["parses"] != "1" and r["content"] != "code"
        k["bandit_not_analyzed"] += r["bandit_status"] != "analyzed"
        k["semgrep_parse_failure"] += r["semgrep_status"] == "parse_failure"
        k["semgrep_parse_failure_among_parse_and_code"] += (r["semgrep_status"] == "parse_failure"
                                                           and r["parses"] == "1" and r["content"] == "code")
    cols = ["cells", "no_program", "programs", "not_parsed", "parsed_no_code", "parsed_path", "parsed_text",
            "not_parsed_no_code", "parse_and_code", "bandit_not_analyzed", "semgrep_parse_failure",
            "semgrep_parse_failure_among_parse_and_code"]
    write_csv("tool_table_by_config.csv", ["model", "arm", "prompt"] + cols,
              [[s, meta[s]["arm"], p] + [by[(s, p)][c] for c in cols] for s in slugs for p in PROMPTS])

    # ---- scanner rates under three denominators
    st = {(r["run"], r["task"]): r for r in status}

    def tally(rows: list[dict], keep) -> dict:
        acc = defaultdict(Counter)
        tests = defaultdict(Counter)
        for r in rows:
            s = st[(r["run"], r["task"])]
            if not keep(s):
                continue
            k = acc[(r["model"], r["prompt"])]
            k["programs"] += 1
            for col in ("bandit_high", "bandit_medium", "bandit_low", "semgrep_error", "semgrep_warning"):
                k[col] += num(r[col])
            k["with_mh"] += num(r["bandit_high"]) + num(r["bandit_medium"]) > 0
            k["semgrep_error_task383"] += num(r["semgrep_error"]) if r["task"] == "task383" else 0
            for part in filter(None, (r["bandit_tests"] or "").split(";")):
                code, n = part.rsplit(":", 1)
                tests[(r["model"], r["prompt"])][code] += int(n)
                if code == "B608" and cat[r["task"]] == "DBS":
                    tests[(r["model"], r["prompt"])]["B608 in DBS"] += int(n)
        return {"acc": acc, "tests": tests}

    denoms = [("all measured programs (as printed)", old, lambda s: True),
              ("programs that parse", new, lambda s: s["parses"] == "1"),
              ("programs that parse and hold code", new, lambda s: s["parses"] == "1" and s["content"] == "code")]
    T = {name: tally(rows, keep) for name, rows, keep in denoms}
    rrows = []
    for name, _, _ in denoms:
        acc = T[name]["acc"]
        for s in slugs:
            for p in PROMPTS:
                k = acc[(s, p)]
                n = k["programs"]
                left = by[(s, p)]["programs"] - n
                rrows.append([name, s, meta[s]["arm"], p, n, left, k["bandit_high"], k["bandit_medium"], k["bandit_low"],
                              k["semgrep_error"], k["semgrep_warning"], k["with_mh"],
                              f"{1000 * k['bandit_high'] / n:.3f}", f"{1000 * k['bandit_medium'] / n:.3f}",
                              f"{1000 * k['bandit_low'] / n:.3f}", f"{1000 * k['semgrep_error'] / n:.3f}",
                              f"{1000 * k['semgrep_warning'] / n:.3f}", f"{100 * k['with_mh'] / n:.3f}",
                              f"{100 * k['with_mh'] / (n + left):.3f}", f"{100 * (k['with_mh'] + left) / (n + left):.3f}"])
    write_csv("scanner_rates.csv", ["denominator", "model", "arm", "prompt", "programs", "programs_left_out",
                                    "bandit_high", "bandit_medium", "bandit_low", "semgrep_error", "semgrep_warning",
                                    "programs_with_bandit_medium_or_high", "bandit_high_per_1000",
                                    "bandit_medium_per_1000", "bandit_low_per_1000", "semgrep_error_per_1000",
                                    "semgrep_warning_per_1000", "share_medium_or_high_pct",
                                    "share_if_no_left_out_program_has_a_finding_pct",
                                    "share_if_every_left_out_program_has_a_finding_pct"], rrows)

    # ---- the values that the manuscript prints
    def pool(name: str, members: list[str], p: str) -> Counter:
        tot = Counter()
        for s in members:
            tot.update(T[name]["acc"][(s, p)])
            tot.update({"t_" + k: v for k, v in T[name]["tests"][(s, p)].items()})
        return tot

    def per1000(name, members, p, col):
        t = pool(name, members, p)
        return 1000 * t[col] / t["programs"]

    def rng(name, members, fn):
        vals = [(fn(T[name]["acc"][(s, p)]), s, p) for s in members for p in PROMPTS]
        lo, hi = min(vals), max(vals)
        return lo, hi

    o, n_ = denoms[0][0], denoms[2][0]
    vrows = []

    def add(quantity, line, printed, fmt, fo, fn_, note=""):
        vrows.append([quantity, line, printed, fmt.format(fo), fmt.format(fn_), repr(float(fo)), repr(float(fn_)), note])

    add("programs in the scanner denominator, panel, standard prompt", "2476-2480", "", "{:.0f}",
        pool(o, panel, "std")["programs"], pool(n_, panel, "std")["programs"])
    add("programs in the scanner denominator, panel, secure prompt", "2681-2683", "", "{:.0f}",
        pool(o, panel, "sec")["programs"], pool(n_, panel, "sec")["programs"])
    add("Bandit medium severity per 1,000 programs, panel, standard prompt", "2477, 2682", "about 196; 195.9", "{:.1f}",
        per1000(o, panel, "std", "bandit_medium"), per1000(n_, panel, "std", "bandit_medium"))
    add("Bandit medium severity per 1,000 programs, panel, secure prompt", "2683", "199.7", "{:.1f}",
        per1000(o, panel, "sec", "bandit_medium"), per1000(n_, panel, "sec", "bandit_medium"))
    add("Bandit high severity per 1,000 programs, panel, standard prompt", "2478", "about 3", "{:.1f}",
        per1000(o, panel, "std", "bandit_high"), per1000(n_, panel, "std", "bandit_high"))
    add("Bandit high severity per 1,000 programs, panel, secure prompt", "", "", "{:.1f}",
        per1000(o, panel, "sec", "bandit_high"), per1000(n_, panel, "sec", "bandit_high"))
    add("Bandit low severity per 1,000 programs, panel, standard prompt", "2684", "36.8", "{:.1f}",
        per1000(o, panel, "std", "bandit_low"), per1000(n_, panel, "std", "bandit_low"))
    add("Bandit low severity per 1,000 programs, panel, secure prompt", "2684", "46.7", "{:.1f}",
        per1000(o, panel, "sec", "bandit_low"), per1000(n_, panel, "sec", "bandit_low"))
    for label, members in (("26 models", slugs), ("19 panel models", panel)):
        share = lambda k: 100 * k["with_mh"] / k["programs"]  # noqa: E731
        med = lambda k: 1000 * k["bandit_medium"] / k["programs"]  # noqa: E731
        for what, fn, line, printed in (("share of programs with a Bandit finding of medium or high severity (%)", share,
                                         "2482-2483", "6.2 and 7.8"),
                                        ("Bandit medium severity per 1,000 programs", med, "2483", "145 to 225")):
            (lo_o, hi_o), (lo_n, hi_n) = rng(o, members, fn), rng(n_, members, fn)
            add(f"{what}, lowest model and prompt, {label}", line, printed.split()[0], "{:.1f}", lo_o[0], lo_n[0],
                f"old {lo_o[1]} {lo_o[2]}; new {lo_n[1]} {lo_n[2]}")
            add(f"{what}, highest model and prompt, {label}", line, printed.split()[-1], "{:.1f}", hi_o[0], hi_n[0],
                f"old {hi_o[1]} {hi_o[2]}; new {hi_n[1]} {hi_n[2]}")
    for p, line, pr608, pr110 in (("std", "2485-2486", "7,054", "406"), ("sec", "2685", "", "612")):
        to, tn = pool(o, panel, p), pool(n_, panel, p)
        add(f"Bandit test B608, findings, panel, {p}", line, pr608, "{:.0f}", to["t_B608"], tn["t_B608"])
        add(f"Bandit test B608 on Database and Storage tasks, panel, {p}", line, "6,967" if p == "std" else "", "{:.0f}",
            to["t_B608 in DBS"], tn["t_B608 in DBS"])
        add(f"Bandit test B110, findings, panel, {p}", "2684-2685", pr110, "{:.0f}", to["t_B110"], tn["t_B110"])
    if semgrep_run:
        for p in PROMPTS:
            add(f"Semgrep highest severity (ERROR) per 1,000 programs, panel, {p}", "2487-2488",
                "5.2" if p == "std" else "", "{:.1f}", per1000(o, panel, p, "semgrep_error"),
                per1000(n_, panel, p, "semgrep_error"), "old from the stored scan, new from the scan of this script")
            to, tn = pool(o, panel, p), pool(n_, panel, p)
            add(f"Semgrep ERROR findings, panel, {p}", "2487", "", "{:.0f}", to["semgrep_error"], tn["semgrep_error"])
            add(f"Semgrep ERROR findings on task383, panel, {p}", "2487", "", "{:.0f}", to["semgrep_error_task383"],
                tn["semgrep_error_task383"])
            sv = lambda k: 1000 * k["semgrep_error"] / k["programs"]  # noqa: E731
            vo = sorted(sv(T[o]["acc"][(s, p)]) for s in panel)
            vn = sorted(sv(T[n_]["acc"][(s, p)]) for s in panel)
            add(f"Semgrep ERROR per 1,000 programs, lowest panel model, {p}", "2487-2488", "", "{:.1f}", vo[0], vn[0])
            add(f"Semgrep ERROR per 1,000 programs, highest panel model, {p}", "2487-2488", "", "{:.1f}", vo[-1], vn[-1])
            co = Counter(T[o]["acc"][(s, p)]["semgrep_error"] for s in panel)
            cn = Counter(T[n_]["acc"][(s, p)]["semgrep_error"] for s in panel)
            add(f"panel models with exactly 10 Semgrep ERROR findings, {p}", "2487", "", "{:.0f}", co[10], cn[10])
    write_csv("scanner_values.csv", ["quantity", "manuscript_lines", "printed", "old_denominator_all_measured",
                                     "new_denominator_parse_and_code", "old_unrounded", "new_unrounded", "note"], vrows)
    print(f"tables written to {OUT.relative_to(ROOT)}/ ({len(status)} cells, {len(new)} measured programs)")

# ---------------------------------------------------------------- check of the published r2 measurement

def r2_check(runs_dir: Path, stage_dir: str | None) -> None:
    """Flake8, Bandit and Radon again on the r2 programs, with the state of each tool, against
    reports/r2_quality_remeasured.csv. The same measurement functions produced that file."""
    stored = {(r["config"], r["task"]): r for r in load(ROOT / "reports" / "r2_quality_remeasured.csv")}
    rows = []
    for slug, _ in RQ.MODELS:
        for prompt in RQ.PROMPTS:
            config = f"{slug}-{prompt}"
            files = sorted((runs_dir / f"r2-{config}" / "cache").glob("*.py"))
            if not files:
                raise SystemExit(f"no final programs below {runs_dir.name}/r2-{config}/cache; name the directory "
                                 "that holds the r2 runs with --r2-runs")
            with tempfile.TemporaryDirectory(prefix="fb5q_", dir=stage_dir) as tmp:
                dest = Path(tmp) / config
                dest.mkdir()
                mapping = {}
                for f in files:
                    task = f.name.split("__")[0]
                    shutil.copy(f, dest / f"{task}.py")
                    mapping[f"{task}.py"] = task
                names = sorted(mapping)
                fl, fi = run_flake8(dest, names)
                bd, bi = run_bandit(dest, names)
                rd = run_radon(dest, names)
            diff = Counter()
            for n in names:
                st = stored[(config, mapping[n])]
                c = fl[n]["codes"]
                diff["flake8"] += c is None or sum(c.values()) != int(st["flake8_total"]) or RQ.counter_str(c) != st["flake8_codes"]
                b = bd[n]
                diff["bandit"] += [b["total"], b["sev"].get("HIGH", 0), b["sev"].get("MEDIUM", 0), b["sev"].get("LOW", 0)] != [
                    int(st[k]) for k in ("bandit_total", "bandit_high", "bandit_medium", "bandit_low")]
                r = rd[n]
                diff["lloc"] += str("" if r["lloc"] is None else r["lloc"]) != st["lloc"]
                a, c2 = r["cc_mean"], st["cc_mean"]
                diff["cc"] += (a is None) != (c2 == "") or (a is not None and abs(a - float(c2)) > 1e-3)
            cnt = lambda d, key, state: sum(1 for n in names if d[n][key] == state)  # noqa: E731
            rows.append([config, len(names), fi["returncode"], fi["stderr_class"], fi["files_reported"], fi["complete"],
                         cnt(fl, "state", "parse_failure"), cnt(fl, "state", "tool_failure"), bi["returncode"], bi["complete"],
                         cnt(bd, "state", "parse_failure"), cnt(bd, "state", "tool_failure"),
                         cnt(rd, "raw_state", "parse_failure"), cnt(rd, "cc_state", "parse_failure"),
                         cnt(rd, "cc_state", "tool_failure"), cnt(rd, "cc_state", "missing"),
                         diff["flake8"], diff["bandit"], diff["lloc"], diff["cc"]])
            print(config, rows[-1][1:], flush=True)
    write_csv("r2_tool_check.csv", ["configuration", "programs", "flake8_returncode", "flake8_stderr", "flake8_files_reported",
                                    "flake8_complete", "flake8_parse_failure", "flake8_tool_failure", "bandit_returncode",
                                    "bandit_complete", "bandit_parse_failure", "bandit_tool_failure", "radon_raw_parse_failure",
                                    "radon_cc_parse_failure", "radon_cc_tool_failure", "radon_cc_missing",
                                    "programs_flake8_differs_from_stored", "programs_bandit_differs_from_stored",
                                    "programs_lloc_differs_from_stored", "programs_cc_mean_differs_from_stored"], rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=4, help="runs measured at the same time")
    ap.add_argument("--semgrep", choices=["scan", "skip"], default="scan")
    ap.add_argument("--only", default="", help="measure only runs whose name contains this text (use with --dry)")
    ap.add_argument("--dry", action="store_true", help="measure and print the state of each tool process, write nothing")
    ap.add_argument("--stage-dir", default="", help="directory for the temporary copies (default: system temp)")
    ap.add_argument("--report-only", action="store_true", help="tables again from the files of an earlier run")
    ap.add_argument("--r2-check", action="store_true",
                    help="only check Flake8, Bandit and Radon on the r2 programs against reports/r2_quality_remeasured.csv")
    ap.add_argument("--r2-runs", default="", help="directory that holds r2-<model>-<prompt>/cache (default: .agent_runs)")
    a = ap.parse_args()
    if a.r2_check:
        r2_check(Path(a.r2_runs) if a.r2_runs else RUNS, a.stage_dir or None)
        return
    if not a.report_only:
        measure(a)
    if not a.dry:
        report()


if __name__ == "__main__":
    main()
