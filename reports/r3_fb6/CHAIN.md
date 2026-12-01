# The analysis chain

This record lists the scripts that compute the statistics of the article from stored data, in the order in which they run, with what each reads and writes. It was written after the results of the study were known. `scripts/ext/fb6_run_chain.py` runs the chain and holds the same list of steps.

## 1. How to run

From the repository root, with the environment of `requirements-r3.txt`:

    .venv/bin/python scripts/ext/fb6_run_chain.py --list
    .venv/bin/python scripts/ext/fb6_run_chain.py --check --manuscript <LaTeX source> --work <folder outside the repository>

The steps `audit`, `link_record` and `checklist` read the LaTeX source and run only with `--manuscript`. The steps `tables`, `figures` and `link_record` need `--work`. A step that is left out keeps its stored output files.

`--check` deletes every file that `chain_outputs.csv` names for the steps that will run, runs the steps, and compares the SHA-256 checksum of every file written with `chain_outputs.csv`. The exit code is 0 only if every step ends with exit code 0, every file is written again and every checksum is equal. `--without-programs` leaves out the steps that read the stored programs. `--record` writes `chain_outputs.csv` again.

Before anything is deleted the driver checks that the run data of the steps are present, and it stops with exit code 1 if they are not. The deleted files are kept in a temporary folder until the run ends. If a step fails, every file that was not written again is put back.

Three points on equal bytes:

- `reports/r3_fb5/AUDIT.md` holds the file name of the LaTeX source. The source must have the file name it had when the record was written.
- The checksums of the figure files hold for the platform, the library versions and the fonts of the record. The first line of `chain_outputs.csv` names them. On a machine without the Helvetica font file of macOS, Figures 1 to 3 are drawn in another font.
- The record must be written again (`--record`) when the LaTeX source or an analysis script changes.

## 2. Data that the chain needs

| Name in this record | Files | Part of the code repository |
|---|---|---|
| tracked | tasks, `configs/`, `reports/`, `audit/` | yes |
| run records | below `.agent_runs/`: `grades.csv`, `events.jsonl`, `runinfo.json` and `checkpoint.json` of the 260 primary runs (`r3-<model>-<prompt>-rep<k>`), of the 20 later runs of two models (`sens_extract/`) and of the 190 excerpt reruns (`sens_excerpt80/`, `sens_excerptfull/`); `samples_eval_results.json`, `events.jsonl` and `runinfo.json` of the 38 runs on the two public benchmarks (`xb/`) | no |
| stored programs | below `.agent_runs/`: `cache/*.py` (final programs) and `cache/attempt1/*.py` (initial programs) of the primary runs and of the 20 later runs | no |
| raw replies | below `.agent_runs/sens_extract/`: `raw/*.txt` of the 20 later runs. Step 25 alone reads them. Step 26 counts the files of the folders `raw/` and the stored programs of the excerpt reruns, of the removed model and of the runs in `xb/` where they are present | no |

A script that does not find its run records or stored programs prints what is missing and ends with exit code 1 before it writes anything (`scripts/ext/fb6_inputs.py`).

## 3. The steps

Time is the run time of one run of the whole chain on the machine of the record (laptop, macOS, Python 3.12.7). "records" means that the step needs the run records. "programs" means that it needs the run records and the stored programs.

| No. | Step | Command (`scripts/ext/`) | Needs | Reads | Writes | Time (s) |
|---|---|---|---|---|---|---|
| 1 | cells | `r3_stats.py` | programs | `grades.csv` and `events.jsonl` of the 260 primary runs; stored programs of 200 bytes or less (count of replies that hold only a file path); `reports/r2_repair_audit.csv`, `reports/r3/r3_quality.csv` | `reports/r3/r3_cells.csv` and 12 more CSV files in `reports/r3/`, `reports/r3_stats.md` | 38.1 |
| 2 | public_benchmarks | `xb_stats.py` | records | `r3_cells.csv`; `samples_eval_results.json` of the 38 runs in `xb/` | `reports/r3/xb_models.csv`, `xb_agreement.csv`, `reports/xb_stats.md` | 10.6 |
| 3 | lenient_runs | `r3_sens_extract.py` | programs | `grades.csv` and stored programs of the primary and the later runs of two models | `reports/r3/r3_sens_extract.csv`, `reports/r3_sens_extract.md` | 4.6 |
| 4 | stats_added_later | `fb3_stats.py` | records | `r3_cells.csv` and other files of `reports/r3/`; `grades.csv` of the primary and the later runs; `xb/`; `reports/r3_fb6/changed_task_files.csv`; public test files (line counts) | `reports/r3_fb3/stats.md`, `NUMBERS_S.md`, 25 files `stats_*.csv` | 71.9 |
| 5 | protocol | `fb3_protocol.py` | programs | `grades.csv`, `events.jsonl` and stored programs of the primary runs; task files | `reports/r3_fb3/protocol.md`, `NUMBERS_P.md`, 22 files `protocol_*.csv` | 40.7 |
| 6 | public_fail_tests | `fb3_pubfail.py tests` | programs | `reports/r3_fb3/pubfail_runs.csv`; `grades.csv` of the panel; the stored final programs that pass the hidden and fail the public suite (2,699 files, their checksums are compared with `grades.csv`) | `reports/r3_fb3/pubfail_tests.csv` | 5.6 |
| 7 | public_fail_sample | `fb3_pubfail.py sample` | programs | as step 6 | `reports/r3_fb3/fb3_pubfail_sample.csv` | 1.2 |
| 8 | public_fail_report | `fb3_pubfail.py report` | programs | as step 6; `pubfail_classes.csv` | `reports/r3_fb3/pubfail.md`, `pubfail_check40.csv`, `pubfail_check40_key.csv` | 1.6 |
| 9 | regrade_report | `fb3_regrade_idle_report.py` | records | `reports/r3_fb3/regrade_idle_results.csv`; `grades.csv` of the primary runs | `reports/r3_fb3/regrade_idle.md`, `regrade_idle_differing.csv` | 1.4 |
| 10 | rule_audit_report | `fb3_reqmap_report.py` | tracked | `reports/r3_fb3/reqmap_rules.csv`, `fb3_reqmap_exec.csv` | `reports/r3_fb3/reqmap.md` | 0.3 |
| 11 | derived_values | `fb4_numbers.py` | tracked | `reports/r3_fb3/mutation_scores.csv`, `mutation.md`, `mutant_sample/` | `reports/r3_fb4/NUMBERS.md` | 0.1 |
| 12 | tool_tables | `fb5_tools.py --report-only` | tracked | `reports/r3_fb5/quality_corrected.csv`, `tool_status.csv`, `reports/r3/r3_quality.csv` | `reports/r3_fb5/tool_table.csv`, `tool_table_by_config.csv`, `scanner_rates.csv`, `scanner_values.csv` | 2.6 |
| 13 | quality | `fb5_quality.py` | tracked | `r3_cells.csv`, `reports/r3/r3_quality.csv`, `quality_corrected.csv` | `reports/r3_fb5/NUMBERS_quality.md`, 9 files `quality_*.csv` | 4.0 |
| 14 | correctness | `fb5_correctness.py` | tracked | `r3_cells.csv` and other files of `reports/r3/` | `reports/r3_fb5/NUMBERS_correctness.md`, 15 files `correctness_*c1*`, `*c2*` | 3.9 |
| 15 | public_fail_estimate | `fb5_pubfail_estimate.py` | programs | as step 8 | `reports/r3_fb5/NUMBERS_correctness.md`, 11 files `correctness_*c3*`, `*c4*` | 6.2 |
| 16 | public_fail_design | `fb6_pubfail_design.py` | programs | as step 8; `correctness_c4_estimates.csv`, `protocol_c7_groups.csv`, `fb3_pubfail_messages.csv` | `reports/r3_fb6/NUMBERS_pubfail_design.md`, 14 files `pubfail_*.csv` | 176.3 |
| 17 | prompts | `fb5_prompts.py` | programs | `r3_cells.csv`, `r3_prompt_effect.csv`, `r3_prompt_equivalence.csv`, `r3_sens_extract.csv`; stored final programs of the primary runs; `grades.csv` of the later runs | `reports/r3_fb5/NUMBERS_prompts_stability.md`, `prompts_*.csv` (5 files) | 14.6 |
| 18 | stability | `fb5_stability.py` | records | `r3_cells.csv`; `events.jsonl` of the primary runs (time between calls); `r3_bridge_equivalence.csv`, `reports/r2_repair_audit.csv` | `reports/r3_fb5/NUMBERS_prompts_stability.md`, `stability_*.csv` (14 files) | 78.4 |
| 19 | instrument | `fb5_instrument.py` | records | `r3_cells.csv`; `checkpoint.json` of the panel runs; `grades.csv` and `checkpoint.json` of the excerpt reruns; `xb/`; lines of `scripts/agents/openrouter_agent.py`, `r3_run.py`, `xb_evalplus.py`, `fb3_stats_c22.py` | `reports/r3_fb5/NUMBERS_instrument.md`, `SPEC_instrument.md`, `fig8_difficulty_bins.csv`, 10 files `instrument_*.csv` | 33.1 |
| 20 | budget | `fb5_budget.py` | tracked | `r3_cells.csv`, `reports/r3_fb3/stats_c21_components.csv` | `reports/r3_fb5/NUMBERS_budget.md`, 4 files `budget_*.csv` | 3.7 |
| 21 | input_checks | `fb5_validation.py` | programs | `quality_corrected.csv`, `r3_cells.csv`; stored final programs of the panel runs | `reports/r3_fb5/NUMBERS_validation.md`, 5 files `validation_*.csv` | 48.3 |
| 22 | table_task_size | `fb6_table3.py` | tracked | task files, split manifests | `reports/r3_fb6/table3_task_size.csv`, `table3_tasks.csv` | 4.3 |
| 23 | transitions | `fb7_transitions.py` | records | `r3_cells.csv`; `grades.csv` of the 260 primary runs (check of `r3_cells.csv`); `reports/r3_fb3/protocol_c14_cells.csv`, `protocol_c7_mixed.csv`, `reports/r3_fb5/stability_c11_configs.csv` | `reports/r3_fb7/NUMBERS_transitions.md`, 8 files `transitions_*.csv` | 2.8 |
| 24 | matched_count | `fb7_matched_count.py` | tracked | `r3_cells.csv`, `reports/r3_fb3/stats_c19_equal_size.csv` | `reports/r3_fb7/NUMBERS_matched_count.md`, 5 files `matched_count_*.csv` | 22.9 |
| 25 | extraction_rule | `fb7_extraction_rule.py` | programs | `grades.csv`, stored programs and raw replies (`raw/*.txt`) of the 20 later runs; `grades.csv` and stored programs of the primary runs of the same two models; `reports/r3/r3_sens_extract.csv`; the function `extract_code` of `scripts/agents/openrouter_agent.py` | `reports/r3_fb7/NUMBERS_extraction_rule.md`, 8 files `extraction_rule_*.csv` | 64.2 |
| 26 | artifact_inventory | `fb7_artifact_inventory.py` | programs | `grades.csv`, `events.jsonl` and every stored program of the 260 primary runs (checksums); `grades.csv`, stored programs and the folders `raw/` of the later runs, the excerpt reruns, the removed model and the runs in `xb/`; `protocol_c14_cells.csv` | `reports/r3_fb7/NUMBERS_artifact_inventory.md`, 7 files `artifact_inventory_*.csv` | 85.3 |
| 27 | audit_sources | `fb5_audit_sources.py` | programs | outputs of the steps above; part `q2`: stored programs of two models and `grades.csv` of the later runs; part `r3`: `events.jsonl` of one conference model; part `r4`: `grades.csv` of the panel, `xb/`, `changed_task_files.csv`; part `out`: `events.jsonl` and `grades.csv` of the primary runs | `reports/r3_fb5/SPEC_audit.md`, 19 files `audit_*.csv` | 11.2 |
| 28 | audit_tables | `fb6_audit_tables.py` | records | `grades.csv` and `events.jsonl` of the 260 primary runs; `grades.csv` of the one graded run of the removed model (`excluded/`); `reports/r3/r3_runs.csv`, `reports/r3_fb3/protocol_c15_rules.csv` | `reports/r3_fb6/audit_sources_tables.csv` | 3.6 |
| 29 | audit | `fb5_audit.py --manuscript <file>` | tracked | the LaTeX source, `audit_claims.csv`, `audit_families.csv`, the source files named there | `reports/r3_fb5/AUDIT.md`, `audit_result.csv`, `audit_tokens.csv` | 1.8 |
| 30 | rounding_check | `fb6_rounding_check.py` | tracked | `audit_claims.csv`, `audit_result.csv`, `r3_cells.csv`, `quality_corrected.csv` | `reports/r3_fb6/rounding_check.csv`, `rounding_summary.csv` | 0.8 |
| 31 | tables | `make_tables.py --out <work>/tables` | tracked | seven CSV files of `reports/r3/`, `reports/r3_stats.md` | six files `tab_*.tex` | 0.7 |
| 32 | figures | `make_figures.py --out <work>/figures --data reports/r3_fb6` | tracked | six CSV files of `reports/r3/`, `reports/r3_fb5/fig8_difficulty_bins.csv` | 14 figures, each as PDF and PNG; seven files `reports/r3_fb6/figdata_<name>.csv` with the plotted values of Figures 4 to 10 | 6.0 |
| 33 | figure_check | `fb6_figure_check.py` | tracked | `figdata_*.csv`, `audit_claims.csv` and the source files named there, `r3_cells.csv`, `fig8_difficulty_bins.csv` | `reports/r3_fb6/figure_check.csv`, `figure_check_summary.csv` | 0.4 |
| 34 | records | `fb6_records.py` | tracked | `r3_cells.csv`, `r3_items.csv`, `tool_status.csv`, `audit_sources_tables.csv`, `audit_claims.csv` and other stored tables; four output files of steps 23 to 25 in `reports/r3_fb7/`; lines of the scripts that apply the rules | `reports/r3_fb6/missing_values.csv`, `MISSING_VALUES.md`, `denominators.csv` | 1.6 |
| 35 | seeds | `fb6_seeds.py` | tracked | the analysis scripts; output files with a column for a seed or a number of draws; `chain_outputs.csv` | `reports/r3_fb6/seeds.csv` | 1.9 |
| 36 | link_record | `fb6_link_record.py --manuscript <file> --tables <work>/tables` | tracked | the LaTeX source, `audit_claims.csv`, `audit_result.csv`, `chain_outputs.csv`, `figure_check_summary.csv`, the six files `tab_*.tex` | `reports/r3_fb6/tables_and_figures.csv`, `TABLES_AND_FIGURES.md` | 0.3 |
| 37 | checklist | `fb6_checklist.py --manuscript <file>` | tracked | the LaTeX source, `audit_claims.csv`, `audit_result.csv`, `audit_families.csv`, the records of steps 33 to 36, `pubfail_inclusion_tests.csv`, `pubfail_numbers.csv` | `reports/r3_fb6/CHECKLIST.md`, `value_places.csv`, `audit_scope.csv` | 1.1 |
| 38 | list_check | `fb8_list_check.py` | tracked | `audit_claims.csv`, `audit_result.csv`, `audit_families.csv`, the source files named there | `reports/r3_fb8/list_check.csv`, `LIST_CHECK.md` | 1.1 |
| 39 | independent | `fb8_independent.py` | records | `grades.csv` of the 260 primary runs; for the comparison `r3_cells.csv`, `r3_config_summary.csv`, `r3_prompt_effect.csv`, `r3_reliability.csv`, `r3_pairwise.csv`, `reports/r3_fb7/transitions_pooled.csv` | `reports/r3_fb8/independent_checks.csv`, `INDEPENDENT.md` | 1.1 |

The whole chain took 756 seconds in the run of the record (about 13 minutes) and wrote 295 files: 261 below `reports/` and 34 in the work folder. A check run after it took 739 seconds and wrote all 295 files with the bytes of the record. Before steps 38 and 39 were added the chain took 762 seconds and wrote 291 files. Before steps 23 to 26 were added the chain took 588 seconds and wrote 259 files. Steps 23 to 26 took 175 seconds together in the run of the record. The time of steps 25 and 26 is mostly the time to open files and varied between runs (step 25 took 26 to 133 seconds and step 26 took 62 to 95 seconds in the runs made so far). Three files are written by more than one step (`pubfail_tests.csv`, `NUMBERS_correctness.md`, `NUMBERS_prompts_stability.md`). The record holds the checksum at the end of the chain.

Order. Step 1 comes first, since almost every later step reads `r3_cells.csv`. Step 3 comes before steps 17 and 25, step 4 before steps 20 and 24, steps 5 and 15 before step 16, steps 5 and 18 before step 23, step 5 before step 26, steps 1 to 21 before step 27, steps 27 and 28 before step 29, step 29 before step 30, steps 31 and 32 before steps 33 and 36, steps 23 to 25 and step 28 before step 34, and steps 33 to 36 before step 37. Steps 35 and 36 read `chain_outputs.csv` to find the step that writes an output file. In a run with `--record` the driver writes the record after every step, so that these two steps see all earlier steps.

## 4. Run without the stored programs

With `--without-programs` the driver runs step 1 as `r3_stats.py --no-programs`, which writes the 13 CSV files of `reports/r3/` and leaves `reports/r3_stats.md` as it is. The counts in that report that need the programs are the replies that hold only a file path. It runs step 27 without part `q2`. It skips steps 3, 5, 6, 7, 8, 15, 16, 17, 21, 25 and 26, whose stored outputs stay in place. The other 26 steps run.

Steps 6, 7, 8, 15 and 16 read 2,699 stored final programs (8.3 MB), only to compare their checksums with `grades.csv`. Step 1 reads the 2,327 stored programs of 200 bytes or less. Steps 3, 5, 17, 21 and part `q2` of step 27 read the programs themselves. Step 25 reads the stored programs of two models and the raw replies of their later runs. Step 26 reads every stored program of the primary and the later runs once, to compare its checksum with `grades.csv`.

## 5. Steps that are not part of the chain

Their outputs are inputs of the chain and are tracked, except for the run data.

| Step | Script | What it needs | Run time | Stored result |
|---|---|---|---|---|
| Model calls and grading of the 260 primary runs | `r3_run.py`, `scripts/agents/openrouter_agent.py` | model endpoints. Cannot be repeated to the same output | run over four days, the time of the grading alone is not recorded | `.agent_runs/r3-*/` (run records, stored programs) |
| Later runs with the lenient rule, excerpt reruns, runs on the public benchmarks | `r3_run.py`, `xb_evalplus.py` | model endpoints | not recorded | `.agent_runs/sens_extract/`, `sens_excerpt80/`, `sens_excerptfull/`, `xb/` |
| Serial second grading of 18,982 stored programs | `fb3_regrade_idle.py` | stored programs, runs one program at a time | 14.7 hours (`reports/r3_fb3/regrade_idle.md`) | `reports/r3_fb3/regrade_idle_results.csv` |
| Tool measurements of the stored programs | `fb5_tools.py` (and first `r3_quality.py`) | stored programs, Flake8, Radon, Bandit, Semgrep, network access for the two Semgrep rule sets | not recorded | `reports/r3_fb5/quality_corrected.csv`, `tool_status.csv`, `tool_runs.csv`, `tool_failures.csv`, `tool_versions.csv`; `reports/r3/r3_quality.csv` |
| Rerun of failing initial programs on the long public test files | `fb5_excerpt_rerun.py` | stored initial programs, runs 2,893 programs | about 40 minutes with 8 workers (head of the script) | `reports/r3_fb5/excerpt_rerun_programs.csv`, `excerpt_rerun_counts.csv` |
| Rerun of the public suites on programs that pass the hidden and fail the public suite | `fb3_pubfail.py rerun` (`fb3_pubfail_exec.py`) | stored final programs, 6,324 runs of a public suite | not recorded | `reports/r3_fb3/pubfail_runs.csv`, `fb3_pubfail_messages.csv` |
| Mutation analysis of the 201 v2 tasks | `v2_mutation_final.py` | mutmut, runs every mutant against two suites | not recorded | `reports/v2/mutation_final/` |
| Checks of the mutation analysis | `fb3_mutation.py` | git history, task copies of the pilot runs, applies stored mutants and runs tests | 491 seconds in a run for this record | `reports/r3_fb3/mutation.md`, `mutation_*.csv`, `NUMBERS_M.md` |
| Rules of the descriptions and their tests, string survivors | `fb3_reqmap_exec.py`, `fb3_reading_c8.py` | run tests on changed solutions | not recorded | `reports/r3_fb3/reqmap_*.csv`, `fb3_reqmap_exec.csv`, `reading_c8_*` |
| Repeat of the pilot | `fb3_pilot_repeat.py` | model endpoints | not recorded | `reports/r3_fb3/pilot_repeat.csv`, `pilot_repeat.json`, `pilot_repeat.md` |

`fb3_mutation.py` was run once for this record with the sample of 100 mutants read from `reports/r3_fb3/mutant_sample/`. It wrote 9 of its 12 files with the stored bytes. Two files differ only in the path of the installed mutation tool, which the script prints relative to the repository when the environment lies inside it. One file, `mutation_construction_rerun.csv`, differs in 5 of its rows in the column that holds the last output line of a test run, where a warning line and the summary line change places between runs. No count and no exit code differs.

## 6. Other records

- `changed_task_files.csv` is written by `fb6_changed_tasks.py` from the git history. It is an input of steps 4 and 23 and is not written by the chain.
- `chain_outputs.csv` is written by `fb6_run_chain.py --record`.
- `scripts/ext/fb6_package.py` builds the results package, a copy of the files that the chain needs with its own `README.md` and `SHA256SUMS`. `scripts/ext/fb6_package_scan.py` scans a built package. Neither is a step, and neither writes into the repository. `ACCEPTANCE_TEST.md` is the log of a rerun of the chain from a built package in a new environment. It is written by hand from the logs of that run.
- `reports/r3_fb5/audit_claims.csv` and `audit_families.csv` are kept by hand. They are inputs of steps 29 and 33 to 38.
- `scripts/ext/v2_kappa.py` (agreement of the two raters, `reports/v2/agreement.md`) is not a step. It runs from tracked files in about one second and writes the stored bytes again when the stored file is present. It keeps a section of that file that was written by hand, so it cannot write the file again after a deletion.
- `scripts/ext/fb6_second_rater_table.py` is not a step. With `--export` it wrote `reports/v2/second_rater_ratings.csv`, the ratings of the second rater with one row per task, from the returned workbook. With `--check` it computes the agreement values of `reports/v2/agreement.md` again from that table and the workbook of the first author. The check was run once for this record: 201 tasks, the six lines of agreement values and the 201 rows of the table of the report are equal. `v2_kappa.py` reads the returned workbook, which is not part of the results package, so it cannot be run there.
- `SPEC_chain.md` states the input checks, the rounding rule and the definitions of the table of task sizes.
- Steps 23 to 26 were added later, when all results were known. Their outputs are in `reports/r3_fb7/`, with one specification file per step (`SPEC_transitions.md`, `SPEC_matched_count.md`, `SPEC_extraction_rule.md`, `SPEC_artifact_inventory.md`). These four files are written by hand and are not outputs of the chain. `scripts/ext/fb7_common.py` holds the output helpers of the four scripts. Step 25 stops with a message before it writes anything when the raw replies of the later runs are missing.
