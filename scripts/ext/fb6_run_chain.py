#!/usr/bin/env python3
"""Run the analysis chain in its order and compare every file it writes with the stored checksums.

The chain is the set of scripts that compute the statistics of the article from stored data. It does not
call a model, grade a program, run an analysis tool or run a mutant. Those steps are listed in
reports/r3_fb6/CHAIN.md with their run times, and their outputs are inputs of the chain.

Each step is one command. A step must end with exit code 0. The files that a step writes are found by
comparing the folders `reports/` and `audit/` before and after the step. The two lists that are kept by hand
(reports/r3_fb5/audit_claims.csv and audit_families.csv) are inputs. They are never recorded as files of a step.

    .venv/bin/python scripts/ext/fb6_run_chain.py --list
        print the steps and what each needs

    .venv/bin/python scripts/ext/fb6_run_chain.py --check [--manuscript FILE [--supplement FILE]] [--work DIR] [--without-programs]
        delete every file that the stored record names for the steps that will run, run the steps, and compare
        the checksum of every file written with reports/r3_fb6/chain_outputs.csv. Exit code 1 if a step fails,
        if a file differs, or if a recorded file was not written again. The deletion comes first, so that a
        file left from an earlier run cannot pass. Before anything is deleted the driver checks that the run
        data are present, and that no source of the audit is written by a step at the audit or after it.
        The deleted files are kept in a temporary folder until the run ends, and a file that was not
        written again is put back when a step fails.

    .venv/bin/python scripts/ext/fb6_run_chain.py --record --manuscript FILE [--supplement FILE] --work DIR
        run all steps and write reports/r3_fb6/chain_outputs.csv (step, file, SHA-256) again

Options
    --manuscript FILE    LaTeX source of the article. The steps audit, link_record and checklist read it.
                         Without it these three steps are skipped.
    --supplement FILE    LaTeX source of the online supplement of the article. It is handed to the same three
                         steps. Without it the steps audit and checklist read the article alone, and the step
                         link_record is skipped, since its entries cover both files. A record that was written
                         with a supplement is checked with the same two files.
    --work DIR           folder outside the repository for the table and figure files. Without it these two
                         steps are skipped. The checksums of the PNG and PDF files hold for the platform and
                         the library versions of the record (see the first lines of chain_outputs.csv).
    --without-programs   skip the steps that read the stored programs, and build the task-level tables with
                         `r3_stats.py --no-programs`. Steps that are skipped keep their stored outputs.
    --log FILE           write the run log there (default: chain_run_log.txt in the work folder, or no file)

In a run with --record the record is written after every step, with the steps so far, and once more at the end.
The steps seeds and link_record read from it which step writes which output file.

Run data. The steps marked `records` need the run records below .agent_runs/ and the steps marked
`programs` need the stored programs. Each script stops with a message and exit code 1 before it writes
anything when its data are missing, and the chain stops at that step.

This driver was written after the results of the study were known. It computes no result.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb6_inputs import CHANGED_TASK_FILES, excerpt_runs, files, lenient_runs, need, primary_runs, xb_runs  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "reports" / "r3_fb6" / "chain_outputs.csv"
WATCH = ("reports", "audit")
# inputs of the chain that are kept by hand. If one changes while a step runs, it is not recorded as a file of the step.
KEPT_BY_HAND = [ROOT / "reports" / "r3_fb5" / "audit_claims.csv", ROOT / "reports" / "r3_fb5" / "audit_families.csv"]
EXT = "scripts/ext/"

# name, command (after the interpreter), needs, what it computes
# needs: tracked = files of the repository only; records = run records; programs = stored programs as well
STEPS = [
    ("cells", EXT + "r3_stats.py", "programs", "task-level table r3_cells.csv, one row per run, per configuration and per task, main report"),
    ("public_benchmarks", EXT + "xb_stats.py", "records", "agreement with HumanEval+ and MBPP+"),
    ("lenient_runs", EXT + "r3_sens_extract.py", "programs", "later runs of two models with the lenient extraction rule"),
    ("stats_added_later", EXT + "fb3_stats.py", "records", "sign-flip tests, budget of repetitions, variance components, equal-size comparison"),
    ("protocol", EXT + "fb3_protocol.py", "programs", "second call, public and hidden grade, restarts, replies at the limit"),
    ("public_fail_tests", EXT + "fb3_pubfail.py tests", "programs", "failing public tests of programs that pass the hidden suite"),
    ("public_fail_sample", EXT + "fb3_pubfail.py sample", "programs", "the sample of 80 tests, drawn again"),
    ("public_fail_report", EXT + "fb3_pubfail.py report", "programs", "report on the classified sample"),
    ("regrade_report", EXT + "fb3_regrade_idle_report.py", "records", "comparison of the serial second grading with the stored grades"),
    ("rule_audit_report", EXT + "fb3_reqmap_report.py", "tracked", "report on the rules of the descriptions and their tests"),
    ("derived_values", EXT + "fb4_numbers.py", "tracked", "derived values of the mutation scores and of the two readings"),
    ("tool_tables", EXT + "fb5_tools.py --report-only", "tracked", "tables of the tool measurements from the stored measurements"),
    ("quality", EXT + "fb5_quality.py", "tracked", "code measures on common tasks and under the two prompts"),
    ("correctness", EXT + "fb5_correctness.py", "tracked", "first place with ties, rank intervals, tiers"),
    ("public_fail_estimate", EXT + "fb5_pubfail_estimate.py", "programs", "shares of the classes of failing public tests"),
    ("public_fail_design", EXT + "fb6_pubfail_design.py", "programs", "the same shares with exact inclusion probabilities and repeated-draw intervals"),
    ("prompts", EXT + "fb5_prompts.py", "programs", "prompt difference under several treatments"),
    ("stability", EXT + "fb5_stability.py", "records", "repetitions, time between calls, rerun of the conference models"),
    ("instrument", EXT + "fb5_instrument.py", "records", "ceiling and floor, excerpt reruns, matched comparison with the public benchmarks"),
    ("budget", EXT + "fb5_budget.py", "tracked", "designs at an equal number of calls"),
    ("input_checks", EXT + "fb5_validation.py", "programs", "counts of input-check constructs in the passing programs"),
    ("table_task_size", EXT + "fb6_table3.py", "tracked", "size of the tasks from the task files"),
    ("transitions", EXT + "fb7_transitions.py", "records", "stability states of the initial and the final programs and the transitions between them"),
    ("matched_count", EXT + "fb7_matched_count.py", "tracked", "pairs of models separated by the combined set at 185 tasks"),
    ("extraction_rule", EXT + "fb7_extraction_rule.py", "programs", "two extraction rules on the stored first replies of the later runs (needs their raw replies as well)"),
    ("artifact_inventory", EXT + "fb7_artifact_inventory.py", "programs", "counts of what the run data hold and of what is missing"),
    ("item_variance", EXT + "item_variance.py", "tracked", "mean pass rate and mean item variance of the tasks by tier"),
    ("container_stats", EXT + "hp_stats.py container", "records", "grades in a container against the stored grades, from the stored results of the container runs"),
    ("hplus_stats", EXT + "hp_stats.py hplus", "records", "pass rates under the strengthened hidden suite, from the stored results of the container runs"),
    ("independent", EXT + "fb8_independent.py", "records", "second computation of main values from the grade files, without the analysis scripts"),
    ("audit_sources", EXT + "fb5_audit_sources.py", "programs", "unrounded sources of the numerical audit"),
    ("audit_tables", EXT + "fb6_audit_tables.py", "records", "sources of the audit for the table of rules and the record of the runs, counted from the run records"),
    ("audit_sources_hplus", EXT + "audit_sources_hplus.py", "records", "sources of the audit for the grades in a container and the strengthened hidden suite"),
    ("audit_sources_text", EXT + "audit_sources_text.py", "records", "sources of the audit for values that stood in a report only or follow from several files"),
    ("audit_sources_r5", EXT + "audit_sources_r5.py", "records",
     "sources of the audit for neighbors in the ranking, the strengthened suite per model, levels of the outcome and limits from restarts"),
    ("audit", EXT + "fb5_audit.py --manuscript {manuscript} [--supplement {supplement}] --coverage-all", "tracked",
     "comparison of the printed values with the sources, and the numbers of the text that the claims file does not hold"),
    ("rounding_check", EXT + "fb6_rounding_check.py", "tracked", "values at a rounding tie, from exact counts and the result of the audit"),
    ("tables", EXT + "make_tables.py --out {work}/tables", "tracked", "bodies of six tables"),
    ("figures", EXT + "make_figures.py --out {work}/figures --data reports/r3_fb6", "tracked", "the figures, and the plotted values of the seven figures that show data"),
    ("figure_check", EXT + "fb6_figure_check.py", "tracked", "plotted values against the table cells and output files they stand for"),
    ("records", EXT + "fb6_records.py", "tracked", "rules for missing values with their counts, and the denominators"),
    ("seeds", EXT + "fb6_seeds.py", "tracked", "seeds and numbers of draws, read from the code and the output files"),
    ("link_record", EXT + "fb6_link_record.py --manuscript {manuscript} --supplement {supplement} --tables {work}/tables", "tracked", "record that links each table and figure to its output files and scripts"),
    ("checklist", EXT + "fb6_checklist.py --manuscript {manuscript} [--supplement {supplement}]", "tracked", "the items of the numerical check one by one, values printed at several places, scope of the audit"),
    ("list_check", EXT + "fb8_list_check.py", "tracked", "the list of reported values against the output files, without the source of the article"),
]
# A part of a command in square brackets is used only when the option is given (--supplement).
# The step independent stands before the audit, since the claims file names its output file as a source.
# The step audit_sources_r5 stands before the audit for the same reason, and before the step tables, whose code reads its file.
# Not a step: scripts/ext/v2_kappa.py (agreement of the two raters). It keeps a section of the stored file
# reports/v2/agreement.md that was written by hand, so it cannot write that file again after a deletion.
# Not steps: the other scripts scripts/ext/hp_*.py and `hp_stats.py screen`. They grade programs in a container, run
# tests, or write a stored file that shows an earlier state (reports/r3_fb6/CHAIN.md, sections 5 and 6).
# In a run without the stored programs the first step builds the CSV files only, and the audit sources leave out part q2.
HPLUS = ROOT / "reports" / "r3_hplus"
HPLUS_INPUTS = [HPLUS / n for n in ("container_tests_hidden.csv", "container_hplus.csv", "container_hplus_a.csv", "container_hplus_b.csv", "rules.csv",
                                    "test_lists.csv", "removed_tests.csv", "mutants.csv", "screen.csv", "container_reasons.csv")]
# stored results of the check of a sample by the second rater. No step writes them (reports/r3_fb6/CHAIN.md, section 5).
HPLUS_INPUTS += [HPLUS / "second_rater" / n for n in ("sample.csv", "result_groups.csv", "result_reversals.csv", "result_rates.csv", "result_flagged.csv")]
WITHOUT_PROGRAMS = {"cells": EXT + "r3_stats.py --no-programs",
                    "audit_sources": EXT + "fb5_audit_sources.py --only core rq11 r3 r4 prot xbs out"}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def snapshot(folders: list[Path]) -> dict[Path, tuple[int, int]]:
    out = {}
    for base in folders:
        if base.is_dir():
            for p in base.rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts:
                    st = p.stat()
                    out[p] = (st.st_mtime_ns, st.st_size)
    return out


def versions() -> str:
    import numpy
    import scipy
    try:
        import matplotlib
        mpl = matplotlib.__version__
    except ImportError:
        mpl = "not installed"
    return (f"Python {platform.python_version()}, NumPy {numpy.__version__}, SciPy {scipy.__version__}, matplotlib {mpl}, "
            f"{platform.system()} {platform.machine()}")


def need_run_data(without_programs: bool) -> None:
    """Stop before anything is deleted or written unless the run data of the steps are present."""
    runs, later = primary_runs(), lenient_runs()
    records = (files(runs, "grades.csv", "events.jsonl") + files(primary_runs("panel"), "checkpoint.json") + files(later, "grades.csv")
               + files(excerpt_runs(), "grades.csv", "checkpoint.json") + files(xb_runs(), "samples_eval_results.json", "events.jsonl", "runinfo.json"))
    programs = [] if without_programs else [r / sub for r in runs + later for sub in ("cache", "cache/attempt1")]
    need("fb6_run_chain.py", records=records, programs=programs, tracked=[CHANGED_TASK_FILES] + HPLUS_INPUTS)


def late_sources(steps: list[str], rec_writes: dict[str, list[str]]) -> list[str]:
    """Sources of the audit that, by the stored record, a step writes at the audit or after it."""
    if "audit" not in steps:
        return []
    late = {f: st for st in steps[steps.index("audit"):] for f in rec_writes.get(st, [])}
    named = set()
    for path, columns in zip(KEPT_BY_HAND, (("source_file", "check_file"), ("file",))):
        if path.is_file():
            with open(path, encoding="utf-8", newline="") as f:
                named.update(r[c] for r in csv.DictReader(f) for c in columns if r.get(c))
    return sorted(f"{f} (step {late[f]})" for f in named if f in late)


def read_record() -> tuple[dict[str, list[str]], dict[str, str]]:
    """(step -> files it writes, file -> checksum of the file after the last step that writes it)."""
    writes: dict[str, list[str]] = {}
    final: dict[str, str] = {}
    if RECORD.is_file():
        with open(RECORD, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(line for line in f if not line.startswith("#")):
                writes.setdefault(r["step"], []).append(r["file"])
                final[r["file"]] = r["sha256"]
    return writes, final


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--record", action="store_true")
    ap.add_argument("--manuscript", type=Path)
    ap.add_argument("--supplement", type=Path)
    ap.add_argument("--work", type=Path)
    ap.add_argument("--without-programs", action="store_true")
    ap.add_argument("--log", type=Path)
    a = ap.parse_args()

    if a.list:
        for i, (name, cmd, needs, what) in enumerate(STEPS, 1):
            print(f"{i:>2}  {name:<22} {needs:<9} {cmd:<52} {what}")
        return 0
    if a.record and (a.without_programs or not a.manuscript or not a.work):
        raise SystemExit("--record needs --manuscript and --work and all steps")
    if a.supplement and not a.manuscript:
        raise SystemExit("--supplement needs --manuscript")
    work = a.work.resolve() if a.work else None
    if work and (work == ROOT or ROOT in work.parents):
        raise SystemExit("--work must be a folder outside the repository")
    for given in (a.manuscript, a.supplement):
        if given and not given.is_file():
            raise SystemExit(f"{given} is not a file")

    plan = []
    for name, cmd, needs, _what in STEPS:
        if a.without_programs and name in WITHOUT_PROGRAMS:
            cmd, needs = WITHOUT_PROGRAMS[name], "records"
        cmd = cmd.replace("[", "").replace("]", "") if a.supplement else re.sub(r" \[[^\]]*\]", "", cmd)
        skip = ""
        if "{manuscript}" in cmd and not a.manuscript:
            skip = "no --manuscript"
        if "{supplement}" in cmd and not a.supplement:
            skip = (skip + ", " if skip else "") + "no --supplement"
        if "{work}" in cmd and not work:
            skip = (skip + ", " if skip else "") + "no --work"
        if skip:
            pass
        elif a.without_programs and needs == "programs":
            skip = "needs the stored programs"
        plan.append((name, [x.format(manuscript=a.manuscript.resolve() if a.manuscript else "", supplement=a.supplement.resolve() if a.supplement else "",
                                     work=work or "") for x in cmd.split(" ")], skip))

    rec_writes, rec_final = read_record()
    if a.check and not rec_final:
        raise SystemExit(f"{RECORD.relative_to(ROOT)} is missing, so there is nothing to compare with")
    need_run_data(a.without_programs)
    late = late_sources([name for name, _cmd, skip in plan if not skip], rec_writes)
    if late:
        raise SystemExit("the claims file or the list of families names a source that a step writes at the audit or after it, so the audit would not find it "
                         "after the deletion. Move the step before the audit. Nothing was deleted or written.\n  " + "\n  ".join(late))
    folders = [ROOT / w for w in WATCH] + ([work] if work else [])
    log_path = a.log or (work / "chain_run_log.txt" if work else None)
    log = [f"analysis chain, {'check' if a.check else 'record'}, {versions()}",
           "steps skipped: " + (", ".join(f"{n} ({s})" for n, _c, s in plan if s) or "none")]
    print("\n".join(log), flush=True)

    def rel(p: Path) -> str:
        return str(p.relative_to(ROOT)) if ROOT in p.parents else "<work>/" + str(p.relative_to(work))

    def absolute(name: str) -> Path | None:
        if name.startswith("<work>/"):
            return work / name[len("<work>/"):] if work else None
        return ROOT / name

    # A step writes all of its files again, except the two steps that write a part of them without the programs.
    full = [n for n, _c, skip in plan if not skip and not (a.without_programs and n in WITHOUT_PROGRAMS)]
    writers: dict[str, list[str]] = {}
    for step, fs in rec_writes.items():
        for f in fs:
            writers.setdefault(f, []).append(step)
    # files that this run must write again: every step that the record names as a writer of the file runs in full
    expected = sorted(f for f, steps in writers.items() if all(st in full for st in steps))

    # 1. delete them first, so that a file left from an earlier run cannot pass. They are kept until the run ends.
    backup: dict[Path, Path] = {}
    keep = Path(tempfile.mkdtemp(prefix="chain_deleted_")) if a.check else None
    if a.check:
        for i, f in enumerate(expected):
            p = absolute(f)
            if p is not None and p.is_file() and p != RECORD:
                backup[p] = keep / f"{i:04d}_{p.name}"
                shutil.move(str(p), str(backup[p]))
        log.append(f"deleted before the run: {len(backup)} files")
        print(log[-1], flush=True)

    def write_record() -> None:
        with open(RECORD, "w", encoding="utf-8", newline="") as f:
            f.write(f"# written by scripts/ext/fb6_run_chain.py --record. {versions()}\n")
            f.write("# sha256 is the checksum of the file at the end of the chain. A file that two steps write has two rows.\n")
            f.write("# <work>/ stands for the folder given by --work. The checksums there hold for this platform and these versions.\n")
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["step", "file", "sha256"])
            for name, _cmd, _skip in plan:
                w.writerows([name, fn, sha(absolute(fn))] for fn in written.get(name, {}) if absolute(fn).is_file())

    # 2. run
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    written: dict[str, dict[str, str]] = {}
    failed = ""
    t_all = time.time()
    for name, cmd, skip in plan:
        if skip:
            continue
        if work:
            work.mkdir(parents=True, exist_ok=True)
        before = snapshot(folders)
        t0 = time.time()
        try:
            p = subprocess.run([sys.executable, *cmd], cwd=ROOT, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
        except KeyboardInterrupt:
            failed = name
            log.append(f"{name:<22} interrupted")
            print(log[-1], flush=True)
            break
        secs = time.time() - t0
        after = snapshot(folders)
        files = sorted(f for f in after if before.get(f) != after[f] and f != RECORD and f != log_path and f not in KEPT_BY_HAND)
        edited = [f.name for f in KEPT_BY_HAND if before.get(f) != after.get(f)]
        written[name] = {rel(f): sha(f) for f in files}
        shown = " ".join("<manuscript>" if a.manuscript and x == str(a.manuscript.resolve()) else "<supplement>" if a.supplement and x == str(a.supplement.resolve())
                         else x.replace(str(work), "<work>") if work else x for x in cmd)
        line = f"{name:<22} exit {p.returncode}  {secs:6.1f} s  {len(files):>3} files  {shown}"
        log.append(line)
        print(line, flush=True)
        if edited:
            log.append(f"    changed from outside while the step ran, not recorded: {', '.join(edited)}")
            print(log[-1], flush=True)
        if a.record and p.returncode == 0:
            write_record()      # the record so far, since the step link_record reads which step writes which file
        if p.returncode != 0:
            failed = name
            tail = (p.stderr.strip() or p.stdout.strip()).splitlines()[-6:]
            log += ["    " + x for x in tail]
            print("\n".join("    " + x for x in tail), flush=True)
            break
    log.append(f"total {time.time() - t_all:.0f} s")
    if keep is not None:
        if failed:                                   # put back what the stopped run did not write again
            lost = [p for p in backup if not p.exists()]
            for p in lost:
                shutil.move(str(backup[p]), str(p))
            log.append(f"put back after the failed step: {len(lost)} files")
        shutil.rmtree(keep, ignore_errors=True)

    # 3. compare or record. The checksum of a file is taken at the end, after the last step that writes it.
    done = len(log)
    status = 0
    if failed:
        log.append(f"STOPPED at step {failed}")
        status = 1
    elif a.record:
        write_record()
        log.append(f"wrote {RECORD.relative_to(ROOT)}: {len({f for v in written.values() for f in v})} files of {len(written)} steps")
    else:
        got = {f for v in written.values() for f in v}
        n_same, problems = 0, []
        for f in sorted(set(expected) | got):
            p = absolute(f)
            if f not in got:
                problems.append(f"not written again: {f}")
            elif f not in rec_final:
                problems.append(f"written but not in the record: {f}")
            elif sha(p) != rec_final[f]:
                problems.append(f"differs from the record: {f}")
            else:
                n_same += 1
        log.append(f"files written: {len(got)}; equal to the record: {n_same}; problems: {len(problems)}")
        log += ["    " + x for x in problems]
        status = 1 if problems else 0
    print("\n".join(log[done - 1:]), flush=True)
    if log_path:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text("\n".join(log) + "\n", encoding="utf-8")
    return status


if __name__ == "__main__":
    sys.exit(main())
