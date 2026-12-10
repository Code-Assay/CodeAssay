# Acceptance test of the results package

This file is written by hand from the logs of one test run. It records what was run, on what, with which versions, how long each step took, and what was found. The test was specified after the results of the study were known.

This file describes an earlier state of the package. The analysis chain had 33 steps then, the article was one LaTeX file without a supplement, and the claims file of the audit had 3,408 rows. The numbers below belong to that state. The test was not repeated for the present chain.

## What was tested

A package built by `scripts/ext/fb6_package.py` into a folder outside the repository, with the stored programs. The analysis chain was run from inside that folder only, and every file it wrote was compared with the checksums of the package.

| Item | Value |
|---|---|
| Package | 223,383 files, 1,079.6 MB. Of these, 217,412 files and 713.1 MB are stored programs. `SHA256SUMS` lists 223,382 files, all but itself. The package holds the table of the ratings of the second rater (`reports/v2/second_rater_ratings.csv`) and not the workbook file that the second rater returned |
| Build time | 786 seconds |
| LaTeX source for the steps that read it | `codeassay_emse_sn.tex`, SHA-256 `ac0d4be9ad0b814598e67b39a70cd6f3edb6df2fdb07e90cd9a8b4e9fffc43fb`. This is the source that the `README.md` of the package names. The source lay outside the package |
| Machine | laptop, Apple M3 Pro, 11 cores, macOS 26.7.2. The Python interpreter is an x86_64 build, so the platform reports `x86_64` |
| Environment | a virtual environment outside the repository and outside the package, made with Python 3.12.7 and `pip install -r requirements-r3.txt` (pip 24.2). It was made for the first run of this test on the same day and was used again here. It was not made anew for this run. Before this run, `pip freeze` of the environment was compared with `requirements-r3.txt` and equals its 157 package lines |
| Versions | Python 3.12.7, NumPy 2.3.3, SciPy 1.17.1, matplotlib 3.10.6, pandas 2.3.2 |

## Steps and results

| No. | Step | Command, run inside the package | Result | Time |
|---|---|---|---|---|
| 1 | Checksums of the package as built | `shasum -a 256 -c SHA256SUMS` | 223,382 files, all equal | 552 s |
| 2 | Driver without the run data. The folder `.agent_runs` was moved away for this step | `fb6_run_chain.py --check --manuscript <source> --work <folder>` | exit code 1 before anything was deleted. The message names 1,224 missing files of the run records and 560 missing folders of stored programs. No file below `reports/` and `audit/` changed | not timed |
| 3 | Chain, first run. Every recorded output file is deleted first | `fb6_run_chain.py --check --manuscript <source> --work <folder>` | all 33 steps exit code 0. 259 files written, 259 equal to `chain_outputs.csv`, 0 problems | 559 s |
| 4 | Checksums of the package after the first run | `shasum -a 256 -c SHA256SUMS` | 223,382 files, all equal. So every file that the chain wrote again has the bytes of the shipped copy | not timed |
| 5 | Chain, second run, into a second work folder | as step 3 | all 33 steps exit code 0. 259 files written, 259 equal, 0 problems | 554 s |
| 6 | Checksums of the package after the second run | `shasum -a 256 -c SHA256SUMS` | 223,382 files, all equal | not timed |
| 7 | Work folders of the two runs (6 table bodies, 14 figures as PDF and PNG) | checksums of the 34 files | equal between the two runs and equal to `chain_outputs.csv` | |
| 8 | Files in the package that `SHA256SUMS` does not list, after both runs | file list against `SHA256SUMS` | none | |
| 9 | Numerical audit, with its outputs written to a folder outside the package | `fb5_audit.py --manuscript <source> --out-dir <folder>` | exit code 0. 3,408 claims: 3,080 agree, 328 are numbers that are no results. 61 Holm families checked, 0 failed. `audit_result.csv`, `audit_tokens.csv` and `AUDIT.md` equal the copies in the package | 3 s |
| 10 | Workbook files in the package | search for files with the suffix `.xlsx` | one file, `audit/v2/rater_sheets/CodeAssay_v2_rater_A_author.xlsx`, the workbook of the first author | |
| 11 | Agreement of the two raters, from the table of the ratings of the second rater and the workbook of the first author | `fb6_second_rater_table.py --check` | exit code 0. 201 tasks rated by both. Category: 199 of 201 equal, kappa 0.989. The six lines of agreement values and the 201 rows of the table of `reports/v2/agreement.md` are equal to the computed values | below 1 s |
| 12 | Checksums of the package at the end | `shasum -a 256 -c SHA256SUMS` | 223,382 files, all equal | not timed |

The whole test took 56 minutes (3,331 seconds). Steps 4, 6 and 12 were not timed one by one. Each reads the same files as step 1. In three earlier runs of this test on the same machine, on earlier builds, step 1 took 637, 545 and 406 seconds.

Run time of the steps of the chain in the first run, in seconds: cells 25.3, public_benchmarks 10.3, lenient_runs 2.9, stats_added_later 68.6, protocol 42.7, public_fail_tests 7.8, public_fail_sample 0.9, public_fail_report 1.6, regrade_report 1.1, rule_audit_report 0.3, derived_values 0.0, tool_tables 2.5, quality 3.6, correctness 3.8, public_fail_estimate 5.4, public_fail_design 164.6, prompts 5.8, stability 74.2, instrument 32.2, budget 3.6, input_checks 42.9, table_task_size 10.2, audit_sources 20.6, audit_tables 6.5, audit 2.1, rounding_check 0.8, tables 0.7, figures 7.6, figure_check 0.4, records 1.7, seeds 2.4, link_record 0.3, checklist 1.0.

## What the test shows

- The package seems to hold everything that the chain reads. No step failed for a missing file, and the commands name only the LaTeX source and the work folder outside the package. The test did not trace file access, so a read of a file outside the package that happens to exist on this machine would not have been noticed.
- The output files follow from the stored outcomes: 225 files below `reports/` and 34 table and figure files were written again with the stored bytes, twice, in an environment built from the requirement file.
- The replacements made in the copies (the account identifier of the model provider in the event records, and paths of the machine of the study in 15 other files) change no output of the chain.
- A run without the run data stops before it deletes or writes anything.
- The agreement values of the two raters follow from the table of the ratings of the second rater and the workbook of the first author. The workbook file that the second rater returned is not needed for them and is not in the package.

## What the test does not show

- It was run on the machine that made the stored outputs, by the person who built the package. A run on a second machine or by a second person was not made. On another platform a float sum can differ in its last digit, and the checksums of the figure files hold for this platform, these library versions and these fonts.
- The environment was not installed anew for this run. That the requirement file installs without error was seen once, on the same day, when the environment was made.
- The steps outside the chain were not run again: the calls to the models, the grading, the measurements of the analysis tools, the mutation analysis, the serial second grading, and the reruns of stored programs (`CHAIN.md`, section 5). A sample rerun of the grading from the stored programs is not part of the package.
- The audit result belongs to the LaTeX source named above. If the source changes, the audit must be made again and the record of the chain must be written again (`fb6_run_chain.py --record`), since three steps read the source.
- The package of the test held the earlier version of this file. A package built afterwards differs from the tested one in this file and in `SHA256SUMS`, which holds its checksum. `README.md` and `PACKAGE_REPORT.md` state sizes with one decimal and can differ too. The two lists of checksums were compared after the later build.
- `scripts/ext/v2_kappa.py`, which wrote `reports/v2/agreement.md`, reads the workbook file of the second rater and was not run. Step 11 computes the same values with the same rules from the table.
- The build without the stored programs was not put through this test.
- The environment of the runs on the two public benchmarks (`requirements-xb.txt`) was not built. No step of the chain needs it.
