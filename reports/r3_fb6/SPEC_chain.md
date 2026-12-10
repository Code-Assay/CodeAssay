# Specification of the chain checks

The scripts named here were written after the results of the study were known. They compute no new result of the study. They make the analysis chain run from a copy of the files without the git history, stop it when data are missing, state one rounding rule, and give the table of task sizes a machine-readable source.

## 1. Input checks (`scripts/ext/fb6_inputs.py`)

Every analysis script that reads run data calls `need` as the first step of its `main`. `need` lists the files of the run records, the folders of stored programs and the files of earlier steps that the script reads. If one is missing, or a folder of programs holds no program, the script prints what is missing and ends with exit code 1. It has written nothing at that point.

Before this change three scripts ended with exit code 0 without their data and wrote incomplete files over the stored ones (`xb_stats.py`, `r3_sens_extract.py`, and `r3_stats.py` for `reports/r3_stats.md` when only the stored programs were missing). One script did not end (`fb5_validation.py`). One script wrote "not computed" for three rows and ended with exit code 0 when the git history was missing (`fb3_stats.py`).

`r3_stats.py` reads the stored programs only to count replies that hold a file path and no code. These counts appear in `reports/r3_stats.md` and in no CSV file. With `--no-programs` the script writes its 13 CSV files and leaves `reports/r3_stats.md` as it is.

## 2. List of the task files changed after the pilot (`scripts/ext/fb6_changed_tasks.py`)

Two analyses compare the v2 tasks that were changed after the pilot with those that were not. The list of changed files is the output of

    git diff --name-only d67eea10 v2-tasks-final -- tasks/python

It is stored once in `changed_task_files.csv` (538 paths, 134 v2 tasks, one path outside a task folder). `fb3_stats_c19.py` and part `r4` of `fb5_audit_sources.py` read this file. They stop if it is missing. `fb6_changed_tasks.py --check` compares the file with the git history where the history is present.

## 3. Rounding (`scripts/ext/fb6_rounding.py`, `scripts/ext/fb6_rounding_check.py`)

One rule. A value is computed unrounded and rounded once, in decimal arithmetic, with halves rounded away from zero. A difference is taken before rounding. A share of counts enters as an exact fraction. A float enters as the shortest decimal number that gives the same float.

What each script did before, and does now:

| Script | Before | Now |
|---|---|---|
| `fb5_audit.py` | decimal, halves away from zero, on the text of the source | the same, through `fb6_rounding.round_half_away` |
| `make_tables.py` | format rule of Python on a float, which rounds the binary value | `fb6_rounding.fmt` on exact ratios of counts and on stored text |
| `fb5_correctness.py`, `fb5_prompts.py`, `fb5_quality.py`, `fb5_instrument.py` | decimal, halves away from zero, on the shortest representation of the float. The records called this "half up" | unchanged code, the wording is corrected |
| `r3_stats.py`, `r3_stats_extra.py`, `fb3_*.py`, `xb_stats.py` | format rule of Python | unchanged. Their output files are sources of the audit, which compares each printed value with them under the one rule |

`fb6_rounding_check.py` reads the result of the audit and lists every audited value for which the three rules give different digits on the stored source, and every value whose stored source ends in 5 one place below the printed precision and has no unrounded second source. For each it computes the exact value as a ratio of whole numbers (cell counts from `reports/r3/r3_cells.csv`, counts of the 2,000 draws, and quartiles of per-task means from `reports/r3_fb5/quality_corrected.csv`), says whether it is a real tie, and applies the rule. Outputs: `rounding_check.csv` and `rounding_summary.csv`. The exit code is 1 if a printed value differs from the rule on the exact value.

Scope. The check covers the values of the numerical audit, which are the values that the claims file lists for the article and its online supplement. The six table bodies that `make_tables.py` writes are covered by a comparison of bytes. Values outside the audit are not covered.

## 4. Size of the tasks (`scripts/ext/fb6_table3.py`)

The script counts, from the task files, the words of the description, the lines of the reference solution, the test functions of the public, hidden and full suite, and the `assert` statements of the full suite. The definitions are in the head of the script. Test functions are counted by parsing the test files, and a parametrized function counts once. The counts of the public and hidden test functions are compared with the stored split manifests for every task. Outputs: `table3_task_size.csv` (one row per measure and task set) and `table3_tasks.csv` (one row per task).

One definition was not recorded and was found by trial. The printed median of 77 words for the v1 tasks results when a block marker of the file format at the start of the description (`|`, `>` or `>-`, in 53 v1 tasks and 12 v2 tasks) is not counted as a word. With the marker counted the median is 78. No other value of the table depends on this.

## 5. The chain and its record (`scripts/ext/fb6_run_chain.py`)

The driver runs the steps of the chain in order, each as one command, and finds the files that a step writes by comparing the folders `reports/` and `audit/` before and after the step. `--record` stores the SHA-256 checksum of every file written in `chain_outputs.csv`. `--check` first deletes the recorded files, then runs the steps, then compares the checksums. It ends with exit code 1 if a step fails, a file differs, or a recorded file is not written again. Before the deletion it checks that the run data are present and that no source of the audit is written by a step at the audit or after it, and after a failed step it puts back every file that was not written again. With `--supplement` it hands the LaTeX source of the online supplement to the steps that read the text. The two lists that are kept by hand (`reports/r3_fb5/audit_claims.csv`, `audit_families.csv`) are inputs and are never recorded as files of a step. `CHAIN.md` lists the steps, what each reads and writes, and the steps that are not part of the chain.

## 6. Figure and table code (`scripts/ext/make_figures.py`, `scripts/ext/make_tables.py`)

Both read tracked report files and write into a folder given by `--out`. `make_tables.py` writes the bodies of six tables. `make_figures.py` writes every figure as PDF and PNG. A second run writes the same bytes. Figures 1 to 3 use Helvetica from the font file of macOS and fall back to the default font where it is absent.
