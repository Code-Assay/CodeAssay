#!/usr/bin/env python3
"""Build the results package: a folder that holds what is needed to compute the statistics of the article again.

    .venv/bin/python scripts/ext/fb6_package.py --out <folder outside the repository> [--manuscript FILE [--supplement FILE]]
                                                [--without-programs] [--archive FILE.zip]

The package keeps the layout of the repository, so that every script runs in it unchanged. It holds

  scripts/, runner/     the analysis scripts with the modules they import, the driver of the runs, the figure and table code
  configs/, tasks/      the configuration of the runs and the 386 tasks with their public and hidden tests
  suites/hplus/         the added tests of the strengthened hidden suite, which two steps of the analysis chain name
  reports/              the task-level and program-level tables, the output files of every analysis and their reports,
                        the records of the numerical check (reports/r3_fb6/), the construction reports (reports/v2/)
  audit/v2/             the construction records of the v2 tasks
  .agent_runs/          the run records that the analysis chain reads, the stored programs, and the raw replies of the runs
                        that stored them (see run_files below)
  requirements-r3.txt, requirements-xb.txt, LICENSE
  README.md, PACKAGE_REPORT.md, SHA256SUMS        written by this script

It never copies the manuscript. With --manuscript it records the name and the SHA-256 checksum of the LaTeX source that
the stored result of the numerical audit belongs to, and with --supplement the same for the LaTeX source of the online
supplement.

Rules applied to the copies. The files of the repository are not changed.
  left out   cache and system files; working scripts and working notes of the authors, which are no record of the study
             (LEFT_OUT below, each with its reason); every file whose name marks a manuscript source; the workbook
             file returned by the second rater, whose ratings are the table reports/v2/second_rater_ratings.csv
  scrubbed   in every text file outside the task files, the stored programs and the raw replies:
               1 the account identifier of the model provider, which stands in the text of error messages in the event
                 records, is replaced by the fixed text org_REMOVED
               2 absolute paths of the machine on which the study ran are replaced by <repository>, <home>, <tmp> or
                 /Users/<user>, and the user name of that machine by <user>
  scanned    every text file for API keys and tokens. A hit outside the task files, the stored programs and the raw
             replies stops the build. A hit inside them is reported, since tasks and generated text can hold made-up
             keys. A raw reply that holds the account identifier, a path of the machine of the study or its user name
             stops the build, since a raw reply is not changed.
  unchanged  task files, the added tests in suites/, stored programs and raw replies. The checksums of the programs
             are compared with the grade files by the analysis chain.

The script prints a report of what it copied, scrubbed and left out, and writes the same report into the package.
It was written after the results of the study were known.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb6_inputs import excerpt_runs, lenient_runs, primary_runs, xb_runs  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TREES = ["scripts", "runner", "configs", "tasks", "suites/hplus", "reports", "audit"]
FILES = ["requirements-r3.txt", "requirements-xb.txt", "LICENSE"]
RECORDS = ("grades.csv", "events.jsonl", "runinfo.json", "checkpoint.json")
XB_RECORDS = ("samples_eval_results.json", "events.jsonl", "runinfo.json")
XB_SAMPLES = "samples.jsonl"                 # the programs of a run on a public benchmark, one line per problem
PROGRAMS = "stored programs"
RAW_SENSITIVITY = "raw replies of the two sets of sensitivity runs"
RAW_PUBLIC = "raw replies and sample files of the runs on the two public benchmarks"
SKIP = re.compile(r"(^|/)__pycache__/|\.pyc$|(^|/)\.DS_Store$|\.lock$")
# path pattern -> reason. Files that match are left out and listed in the report.
LEFT_OUT = [
    (r"^scripts/ext/review_checks/", "working scripts of earlier checks. No analysis script imports or runs them, and several hold paths of the machine of the authors"),
    (r"^scripts/ext/v2_consistency_checks\.py$", "a check script with fixed paths of the machine of the authors. No analysis script uses it"),
    (r"(^|/)WORKING_NOTES[^/]*$", "working notes of the authors, no record of the study"),
    (r"(^|/)codeassay_emse[^/]*\.(tex|pdf)$", "manuscript"),
    (r"^audit/v2/rater_sheets/CodeAssay_v2_second_rater_blind\.xlsx$", "the workbook file returned by the second rater. Its ratings are distributed as the table `reports/v2/second_rater_ratings.csv`"),
]
TEXT_SUFFIX = {".py", ".md", ".csv", ".json", ".jsonl", ".txt", ".log", ".sh", ".yaml", ".yml", ".tex", ".cfg", ".toml", ".ini", ".xml", ".html", ".cff", ""}
PROTECTED = re.compile(r"^tasks/|^suites/|^\.agent_runs/.*/(?:cache|raw)/")   # copied byte for byte, scanned only
RAW = re.compile(r"^\.agent_runs/.*/raw/")
ACCOUNT = [(re.compile(r"org_[A-Za-z0-9]{12,}"), "org_REMOVED"),
           (re.compile(r"""(['"]user_id['"]\s*:\s*['"])(?!org_REMOVED)[^'"]+(['"])"""), r"\1org_REMOVED\2")]
SECRETS = [("key of a model provider", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}")),
           ("bearer token", re.compile(r"Bearer\s+[A-Za-z0-9._\-]{20,}")),
           ("token of a code host", re.compile(r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}")),
           ("key of a cloud provider", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
           ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
           ("assigned key", re.compile(r"""(?i)\bapi[_-]?key\b\s*[=:]\s*['"][A-Za-z0-9_\-]{24,}['"]"""))]


def path_rules() -> list[tuple[re.Pattern, str, str]]:
    """Replacement rules for paths of this machine. The names are read from the machine, none is written here."""
    home = Path.home()
    rules = []
    for p, text in ((ROOT, "<repository>"), (ROOT.parent, "<parent>"), (home, "<home>")):
        for variant in {str(p), str(p.resolve())}:
            rules.append((re.compile(re.escape(variant)), text, "path"))
    rules.append((re.compile(r"/(?:private/)?var/folders/[^\s\"'`,;:)\]]+"), "<tmp>", "path"))
    rules.append((re.compile(r"/(?:private/)?tmp/[A-Za-z0-9_.\-]*-\d+/[^\s\"'`,;:)\]]+"), "<tmp>", "path"))
    users = "/" + "Users" + "/"          # written in two pieces, so that the rule does not match its own source
    rules.append((re.compile(users + r"(?!<user>)[^/\s\"'`,;:)\]]+"), users + "<user>", "path"))
    if len(home.name) >= 4:
        rules.append((re.compile(r"(?<![A-Za-z0-9])" + re.escape(home.name) + r"(?![A-Za-z0-9])"), "<user>", "user name"))
    return rules


def run_files(with_programs: bool, with_raw: bool | None = None):
    """(source, group) of the run data: the files that the scripts read.

    with_programs  the stored programs (cache/*.py, cache/attempt1/*.py)
    with_raw       the raw replies (raw/*.txt) of the runs that stored them, and the sample files of the runs on the
                   public benchmarks. Default: as with_programs.
    """
    with_raw = with_programs if with_raw is None else with_raw

    def one(folder: Path, names, group: str, raw_group: str | None):
        for name in names:
            if (folder / name).is_file():
                yield folder / name, group
        if with_programs:
            for sub in ("cache", "cache/attempt1"):
                if (folder / sub).is_dir():
                    for f in sorted((folder / sub).glob("*.py")):
                        yield f, PROGRAMS
        if with_raw and raw_group and (folder / "raw").is_dir():
            for f in sorted((folder / "raw").glob("*.txt")):
                yield f, raw_group
    for r in primary_runs():
        yield from one(r, RECORDS, "run records of the 260 primary runs", None)
    for r in lenient_runs():
        yield from one(r, RECORDS, "run records of the 20 later runs of two models", RAW_SENSITIVITY)
    for r in excerpt_runs():
        yield from one(r, RECORDS, "run records of the 190 excerpt reruns", RAW_SENSITIVITY)
    for r in xb_runs():
        yield from one(r, XB_RECORDS + ((XB_SAMPLES,) if with_raw else ()), "run records of the 38 runs on the two public benchmarks", RAW_PUBLIC)
    removed = ROOT / ".agent_runs" / "excluded"
    if removed.is_dir():
        for r in sorted(p for p in removed.iterdir() if p.is_dir()):
            yield from one(r, RECORDS, "run records of the model that was removed from the panel", None)


def is_text(rel: str, data: bytes) -> bool:
    if Path(rel).suffix.lower() not in TEXT_SUFFIX or b"\x00" in data[:4096]:
        return False
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def readme_text(ms_line: str, programs_line: str, check_flags: str, sums_line: str, count_line: str, audit: str) -> str:
    """Text of the README.md of the package."""
    return f"""# CodeAssay, results package of the journal study

{ms_line}

## What this package is

The outcomes, scripts and output files behind the tables and figures of the article and of its online supplement, with the records that link each table and figure to its script. The statistics can be computed again from the stored outcomes with one command. The folders keep the layout of the code repository, so that every script runs unchanged.

## Contents

| Folder or file | Content |
|---|---|
| `reports/r3/` | Task-level tables: one row per model, prompt, repetition and task (`r3_cells.csv`), one row per run, one row per task, the first program-level measurements, the outcomes on the two public benchmarks |
| `reports/r3_fb5/` | Program-level tables (`quality_corrected.csv`, `tool_status.csv`), output files of the analyses, the numerical audit (`audit_claims.csv`, `audit_result.csv`, `AUDIT.md`, `SPEC_audit.md`) |
| `reports/r3_fb3/`, `reports/r3_fb4/` | Output files of the analyses on the protocol, the test suites, the failing public tests and the second grading, with the classified samples |
| `reports/r3_fb7/` | Output files of the analyses that were added last: stability states and transitions, the combined set at 185 tasks, the two extraction rules on the stored first replies, and the inventory of what the run data hold and what is missing (`NUMBERS_artifact_inventory.md`) |
| `reports/r3_fb8/` | The check of the list of reported values against the output files, a second computation of main values from the grade files, and the rerun of a sample of gradings and tool measurements |
| `reports/r3_hplus/`, `suites/hplus/` | Two sensitivity analyses that were added after the primary analysis: the grading of the stored final programs in a container, and the strengthened hidden suite with its added tests, its rule lists and the stored results of the container runs (`reports/r3_hplus/README.md`) |
| `reports/r3_itemvar/` | Mean pass rate and mean item variance of the tasks by tier |
| `reports/r3_fb6/` | `TABLES_AND_FIGURES.md` (table or figure, output file, script), `MISSING_VALUES.md`, `denominators.csv`, `seeds.csv`, `CHECKLIST.md` (the items of the check one by one), `value_places.csv`, `audit_scope.csv`, the plotted values of the figures and their check, the estimate from the sample of failing public tests, `CHAIN.md`, `chain_outputs.csv`, `ACCEPTANCE_TEST.md` |
| `reports/v2/`, `audit/v2/` | Construction reports and records of the v2 tasks. The ratings of the second rater are the table `reports/v2/second_rater_ratings.csv`, with one row per task |
| `scripts/ext/` | The analysis scripts, the driver of the analysis chain (`fb6_run_chain.py`), the figure and table code |
| `scripts/agents/`, `scripts/`, `runner/` | The driver of the model calls and the helper modules that the analysis scripts import |
| `tasks/`, `configs/` | The 386 tasks with their public and hidden tests, and the configuration of the runs |
| `.agent_runs/` | Run data. For each run the grades with the public outcomes and the program checksums, the record of every call, the run settings and the checkpoint. {programs_line} The folder name starts with a dot and may be hidden in a file browser |
| `requirements-r3.txt`, `requirements-xb.txt` | Environment of the runs and the analyses, and environment of the runs on the public benchmarks |
| `PACKAGE_REPORT.md` | What was copied, changed in the copies and left out |
| `SHA256SUMS` | Checksum of every file |

{count_line}

## Requirements

Python 3.12 and the packages of `requirements-r3.txt`. The commands below need no network access after the installation and no account with a model provider. They call no model.

## Commands

Run the commands in the folder that holds this file.

    shasum -a 256 -c SHA256SUMS                      # or: sha256sum -c SHA256SUMS
    python3.12 -m venv .venv
    .venv/bin/pip install -r requirements-r3.txt
    .venv/bin/python scripts/ext/fb6_run_chain.py --list
    .venv/bin/python scripts/ext/fb6_run_chain.py {check_flags} --work <folder outside the package>
    .venv/bin/python scripts/ext/fb5_audit.py --manuscript <article.tex> --supplement <supplement.tex> --coverage-all --out-dir <existing folder outside the package>

The fifth command reruns the analysis chain. It deletes every output file that the chain writes, runs the steps in their order, and compares the checksum of every file written with `reports/r3_fb6/chain_outputs.csv`. It prints one line per step and ends with exit code 0 only if every step ends without error and every file is equal. With `--manuscript <article.tex> --supplement <supplement.tex>` it also runs the three steps that read the LaTeX sources of the article and of its online supplement. Their stored outputs are reproduced only for the sources named above, under the same file names.

The sixth command compares the printed values of the article and of its online supplement with the output files. It ends with exit code 0 if every listed value is found and agrees. The claims file holds short pieces of sentences as locators, so a source with changed sentences gives "not found" for the claims concerned. This comparison needs the LaTeX sources of the article and of the supplement. They are not part of the package, so the comparison cannot be repeated from the package alone. Its stored result is in `reports/r3_fb5/`.

`reports/r3_fb6/TABLES_AND_FIGURES.md` names the script and the output file behind each table and figure of the article and of its supplement.

One more command checks the agreement of the two raters. It reads the table of the ratings of the second rater and the workbook of the first author, computes the agreement values again, and compares them with `reports/v2/agreement.md`. It ends with exit code 0 only if every value is equal.

    .venv/bin/python scripts/ext/fb6_second_rater_table.py --check

## What to expect

{sums_line} (`reports/r3_fb6/CHAIN.md` gives the time of each step). The audit takes a few seconds. The checksums of the figure files hold for the platform, the library versions and the fonts named in the first line of `chain_outputs.csv`. On another platform a float sum can differ in its last digit. The values then agree at the printed precision, and the checksums of some files do not. `reports/r3_fb6/ACCEPTANCE_TEST.md` is the log of a rerun from a build of this package with the stored programs, on the machine of the study.

## What was not run again

The calls to the models, the grading of the programs, the measurements of the analysis tools, the mutation analysis, the serial second grading, the reruns of stored programs, the grading in a container and the checks of the added tests are not steps of the chain. Their stored results are its inputs. `reports/r3_fb6/CHAIN.md`, section 5, lists these steps with their scripts, what they need and their run times where recorded.

## Scope of the comparison

{audit} `reports/r3_fb5/SPEC_audit.md` states the scope of the list and names the tables with compared cells. `reports/r3_fb6/CHECKLIST.md`, section 11, gives the counts by section of the article and by part of the supplement, with the numbers of the text that the list does not hold.

## What is not included

- The manuscript.
- The raw replies of the primary runs. They were not stored, so the way a program was taken from a reply cannot be checked for these runs.
- The first programs that a restart discarded after a failed second call. They were not kept. `reports/r3_fb7/NUMBERS_artifact_inventory.md` gives their number.
- The output of the test runs. The grading stored a pass or a failure for each program. The output can be produced again from the stored programs.
- The text of the requests. No run stored it. The first request of a task can be built again from the task files and the driver. The second request also needs a new public check of the stored initial program.
- The files that build the image for the grading in a container, and the two reduced suites of the added tests. The grading in a container is not a step of the chain. Its stored results are in `reports/r3_hplus/`.
- From the run folders: the working folders of the tasks, the cost ledgers, the logs and command files of the driver, the trial runs made before each set of sensitivity runs, the pilot runs of the task construction. No step of the chain reads them.
- The run folders of the conference study, which are part of the published conference artifact. The chain reads their outcomes from `reports/r2_repair_audit.csv`.
- The workbook file that the second rater returned. Its ratings are in `reports/v2/second_rater_ratings.csv`. Some construction records and two scripts (`scripts/ext/v2_kappa.py`, `scripts/ext/v2_rater_sheets.py`) name the workbook. `v2_kappa.py` reads it and cannot be run from the package. The check command above stands in for it.
- The sheet that the second rater returned for the check of a sample of the added tests and rules. Its results are in `reports/r3_hplus/second_rater/`. `scripts/ext/hp_second_rater_analysis.py` reads the sheet and cannot be run from the package.
- Working scripts of earlier checks and working notes of the authors, which are no record of the study. `PACKAGE_REPORT.md` lists each file.

## Changes made to the records for this package

Two rules were applied to the copies of text files, outside the task files, the stored programs and the raw replies. The account identifier of the model provider, which stands in the text of error messages in the event records, was replaced by `org_REMOVED`. Absolute paths and the user name of the machine of the study were replaced by `<repository>`, `<home>`, `<tmp>`, `/Users/<user>` and `<user>`. No other value was changed. `PACKAGE_REPORT.md` lists the files and the number of replacements. That no result depends on the replaced text is shown by the rerun of the chain from the package, which gives the stored checksums.

## License

See `LICENSE`.
"""


def audit_line() -> str:
    """Sentences on the stored result of the numerical audit, counted from reports/r3_fb5/audit_result.csv."""
    with open(ROOT / "reports" / "r3_fb5" / "audit_result.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    match = Counter(r["match"] for r in rows)
    place = Counter((r.get("found_in") or "").split(",")[0] for r in rows)
    compared = len(rows) - match.get("not a result", 0)
    where = (f"of the article and of its online supplement, {place.get('article', 0):,} in the article and {place.get('supplement', 0):,} in the supplement"
             if place.get("supplement") else "of the article")
    return (f"The stored result of the numerical audit lists {len(rows):,} values {where}. {compared:,} of them are compared with a value in an output file, "
            f"and {match.get('yes', 0):,} agree. {match.get('not a result', 0):,} are listed as numbers that are no results.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True, type=Path, help="folder for the package, outside the repository; it must not exist or be empty")
    ap.add_argument("--manuscript", type=Path, help="LaTeX source that the stored audit result belongs to; only its name and checksum are recorded")
    ap.add_argument("--supplement", type=Path, help="LaTeX source of the online supplement that the stored audit result belongs to; only its name and checksum are recorded")
    ap.add_argument("--without-programs", action="store_true", help="leave out the stored programs and the raw replies")
    ap.add_argument("--archive", type=Path, help="also write the package as a zip file with this name")
    a = ap.parse_args()
    out = a.out.resolve()
    if out == ROOT or ROOT in out.parents:
        raise SystemExit("--out must be a folder outside the repository")
    if a.supplement and not a.manuscript:
        raise SystemExit("--supplement needs --manuscript")
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty")
    for need in ("reports/v2/second_rater_ratings.csv", "reports/r3_fb6/CHAIN.md", "reports/r3_fb6/chain_outputs.csv", "reports/r3_fb6/TABLES_AND_FIGURES.md", "reports/r3_fb6/MISSING_VALUES.md",
                 "reports/r3_fb6/CHECKLIST.md", "reports/r3_fb5/AUDIT.md", "requirements-r3.txt"):
        if not (ROOT / need).is_file():
            raise SystemExit(f"{need} is missing. Run the analysis chain first (scripts/ext/fb6_run_chain.py).")

    # ---- 1. list
    todo: list[tuple[Path, str, str]] = []
    left: dict[str, list[str]] = defaultdict(list)
    for tree in TREES:
        for p in sorted((ROOT / tree).rglob("*")):
            if not p.is_file() or p.is_symlink():
                continue
            rel = p.relative_to(ROOT).as_posix()
            if SKIP.search(rel):
                continue
            reason = next((why for rx, why in LEFT_OUT if re.search(rx, rel)), None)
            if reason:
                left[reason].append(rel)
                continue
            parts = rel.split("/")
            todo.append((p, rel, tree + "/" if tree not in ("reports", "audit") else "/".join(parts[:2]) + "/" if len(parts) > 2 else tree + "/ (single files)"))
    for f in FILES:
        if (ROOT / f).is_file():
            todo.append((ROOT / f, f, "requirement files and license"))
    for src, group in run_files(not a.without_programs):
        todo.append((src, src.relative_to(ROOT).as_posix(), group))

    # ---- 2. copy, scrub, scan
    rules = path_rules()
    groups = defaultdict(lambda: [0, 0])
    scrubbed: dict[str, Counter] = {}
    protected_hits: dict[str, Counter] = {}
    secrets: list[tuple[str, str, bool]] = []
    raw_strict: list[tuple[str, str]] = []
    sums: dict[str, str] = {}
    for src, rel, group in todo:
        data = src.read_bytes()
        if is_text(rel, data):
            text = data.decode("utf-8")
            guarded = bool(PROTECTED.search(rel))
            for name, rx in SECRETS:
                if rx.search(text):
                    secrets.append((rel, name, guarded))
            c = Counter()
            new = text
            for rx, repl in ACCOUNT:
                new, k = rx.subn(repl, new)
                c["account identifier"] += k
            for rx, repl, kind in rules:
                new, k = rx.subn(repl, new)
                c[kind] += k
            c = +c
            if c and RAW.search(rel):
                raw_strict.append((rel, ", ".join(f"{k} {v}" for k, v in sorted(c.items()))))
            if c and guarded:
                protected_hits[rel] = c            # reported, not changed
            elif c:
                scrubbed[rel] = c
                data = new.encode("utf-8")
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        sums[rel] = hashlib.sha256(data).hexdigest()
        groups[group][0] += 1
        groups[group][1] += len(data)
    if raw_strict:
        for rel, what in raw_strict[:40]:
            print(f"raw reply with a match of a scrub rule ({what}): {rel}")
        raise SystemExit(f"fb6_package.py: the build stops. {len(raw_strict)} raw replies hold the account identifier, a path of this machine or its "
                         f"user name. Raw replies are not changed. The folder {out} is incomplete and must be deleted.")
    fatal = [s for s in secrets if not s[2]]
    if fatal:
        for rel, name, _g in fatal:
            print(f"possible secret ({name}) in {rel}")
        raise SystemExit("fb6_package.py: the build stops. A possible key or token was found outside the task files, the stored programs and the raw replies. "
                         f"The folder {out} is incomplete and must be deleted.")

    # ---- 3. report, README, checksums
    total_files, total_bytes = sum(v[0] for v in groups.values()), sum(v[1] for v in groups.values())
    prog = [sum(groups.get(g, [0, 0])[i] for g in (PROGRAMS, RAW_SENSITIVITY, RAW_PUBLIC)) for i in (0, 1)]
    xb_samples = sum(1 for _s, rel, _g in todo if rel.endswith("/" + XB_SAMPLES))
    prog = [prog[0] + xb_samples, prog[1] + sum(len((out / rel).read_bytes()) for _s, rel, _g in todo if rel.endswith("/" + XB_SAMPLES))]
    n_prog, n_raw_s, n_raw_p = (groups.get(g, [0, 0])[0] for g in (PROGRAMS, RAW_SENSITIVITY, RAW_PUBLIC))
    mb = lambda b: f"{b / 1e6:.1f}"      # noqa: E731
    by_rule = Counter()
    for c in scrubbed.values():
        for k, v in c.items():
            by_rule[k] += v
    R = ["# Report of the package build", "",
         "Written by `scripts/ext/fb6_package.py`. Sizes are sizes of the files, without the overhead of the file system.", "",
         "## Copied", "", "| Group | Files | Size (MB) |", "|---|---|---|"]
    R += [f"| {g} | {v[0]:,} | {mb(v[1])} |" for g, v in sorted(groups.items())]
    R += [f"| all | {total_files:,} | {mb(total_bytes)} |", "",
          f"Without the stored programs, the raw replies and the sample files of the runs on the public benchmarks the package holds "
          f"{total_files - prog[0]:,} files and {mb(total_bytes - prog[1])} MB.", "",
          "## Changed in the copies", "",
          "| Rule | Files | Replacements |", "|---|---|---|"]
    for kind in ("account identifier", "path", "user name"):
        R.append(f"| {kind} | {sum(1 for c in scrubbed.values() if c.get(kind))} | {by_rule.get(kind, 0):,} |")
    ev = [r for r in scrubbed if r.endswith("events.jsonl")]
    other = sorted(r for r in scrubbed if not r.endswith("events.jsonl"))
    R += ["", f"Event records with a replacement: {len(ev)} files. Other files with a replacement:", ""]
    R += [f"- `{r}`: " + ", ".join(f"{k} {v}" for k, v in sorted(scrubbed[r].items())) for r in other] or ["None."]
    R += ["", "## Task files, stored programs and raw replies with a match of a rule (not changed)", ""]
    R += [f"- `{r}`: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) for r, c in sorted(protected_hits.items())] or ["None."]
    R += ["", "## Left out", ""]
    for reason, fs in left.items():
        R += [f"{reason[0].upper() + reason[1:]} (files: {len(fs)}):", ""] + [f"- `{f}`" for f in fs] + [""]
    R += ["Not copied from the run folders: the working folders of the tasks, the cost ledgers, the logs and command files of the driver, the trial runs "
          "made before each set of sensitivity runs, the pilot runs of the task construction, and the run folders of the conference study, "
          "which are part of the published conference artifact. No analysis script of the chain reads them.", "",
          "## Scan for keys and tokens", ""]
    R += [f"- `{rel}`: {name} (task file, stored program or raw reply, not changed)" for rel, name, _g in sorted(secrets)] or ["No match."]
    R.append("")
    (out / "PACKAGE_REPORT.md").write_text("\n".join(R), encoding="utf-8")

    ms_line = "The stored result of the numerical audit (`reports/r3_fb5/AUDIT.md`) belongs to the LaTeX source named there. The source is not part of the package."
    if a.manuscript:
        ms_line = (f"The stored result of the numerical audit belongs to the LaTeX source `{a.manuscript.name}` with the SHA-256 checksum "
                   f"`{hashlib.sha256(a.manuscript.read_bytes()).hexdigest()}`. The source is not part of the package.")
    if a.manuscript and a.supplement:
        ms_line = (f"The stored result of the numerical audit belongs to the LaTeX source of the article `{a.manuscript.name}` with the SHA-256 checksum "
                   f"`{hashlib.sha256(a.manuscript.read_bytes()).hexdigest()}` and to the LaTeX source of its online supplement `{a.supplement.name}` with the "
                   f"SHA-256 checksum `{hashlib.sha256(a.supplement.read_bytes()).hexdigest()}`. The two sources are not part of the package.")
    programs_line = (f"The stored programs are included ({n_prog:,} files: the final program and the initial program of the kept start, for the primary runs, the later runs "
                     f"of two models, the excerpt reruns and the removed model). The raw replies of the two sets of sensitivity runs are included as well ({n_raw_s:,} files in "
                     f"`raw/` of the later runs and of the excerpt reruns), and the raw replies and sample files of the runs on the two public benchmarks ({n_raw_p:,} raw replies)."
                     if not a.without_programs else
                     "The stored programs and the raw replies are not included. Run the chain with `--without-programs`. The steps that read them then keep their stored output files (`CHAIN.md`, section 4).")
    check_flags = "--check" if not a.without_programs else "--check --without-programs"
    took = re.search(r"The whole chain took (\d+) seconds in the run in which the times of the table were measured", (ROOT / "reports" / "r3_fb6" / "CHAIN.md").read_text(encoding="utf-8"))
    if not took:
        raise SystemExit("reports/r3_fb6/CHAIN.md does not state the run time of the chain. Nothing more was written.")
    chain_min = round(int(took.group(1)) / 60)
    sums_line = (f"The first command reads all {total_files + 2:,} files that `SHA256SUMS` lists and took between 7 and 11 minutes in the runs on the laptop of the acceptance test. The chain took about {chain_min} minutes on the laptop of the study"
                 if not a.without_programs else
                 f"The first command takes less than a minute. With the stored programs the chain took about {chain_min} minutes on the laptop of the study. Without them fewer steps run and it takes less time")
    count_line = (f"The package holds {total_files + 3:,} files. {total_files:,} of them are copies of files of the repository, {mb(total_bytes)} MB in all"
                  + (f" ({total_files - prog[0]:,} files and {mb(total_bytes - prog[1])} MB without the stored programs, the raw replies and the sample files)" if not a.without_programs else "")
                  + ". The other three are this file, `PACKAGE_REPORT.md` and `SHA256SUMS`.")
    readme = readme_text(ms_line, programs_line, check_flags, sums_line, count_line, audit_line())
    (out / "README.md").write_text(readme, encoding="utf-8")
    for name in ("README.md", "PACKAGE_REPORT.md"):
        sums[name] = hashlib.sha256((out / name).read_bytes()).hexdigest()
    (out / "SHA256SUMS").write_text("".join(f"{h}  {rel}\n" for rel, h in sorted(sums.items())), encoding="utf-8")

    if a.archive:
        with zipfile.ZipFile(a.archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for rel in sorted(list(sums) + ["SHA256SUMS"]):
                info = zipfile.ZipInfo(rel, date_time=(2000, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, (out / rel).read_bytes())
        print(f"archive: {a.archive} ({mb(os.path.getsize(a.archive))} MB)")

    print("\n".join(R))
    print(f"package: {out}  ({total_files + 3:,} files, {mb(total_bytes)} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
