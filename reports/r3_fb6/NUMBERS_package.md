# Values for the manuscript: records of the numerical check and results package

This file is written by hand. Each value names the file and the column it is read from. The values of the comparison belong to the LaTeX sources of the article and of its online supplement that the `README.md` of the package names by their checksums. They were counted again from the files after the last change of these sources. None of these values is a result of the study. All were computed after the results were known.

## Numerical audit

The claims file was written again for the final text. It lists values of the article and of its online supplement. The counts below belong to the run of the audit on the two LaTeX sources with the option `--coverage-all`, which is step 35 of the analysis chain.

| Value | As printed | Unrounded | Source |
|---|---|---|---|
| Values of the article and of the supplement listed in the claims file | 5,939 | 5939 | `reports/r3_fb5/audit_claims.csv`, rows |
| Of them found in the article, and in the supplement | 2,797, 3,142 | | `reports/r3_fb5/audit_result.csv`, `found_in` |
| Listed values that were not found in the text | 0 | 0 | `reports/r3_fb5/audit_result.csv`, `match` = not found |
| Listed values compared with a value in an output file | 4,531 | 4531 | `reports/r3_fb5/audit_claims.csv`, rows with a `rule` other than `none` |
| Of them in the article, and in the supplement | 2,116, 2,415 | | `reports/r3_fb5/audit_result.csv`, `found_in` |
| Of them equal to the source | 4,531 | 4531 | `reports/r3_fb5/audit_result.csv`, `match` = yes |
| Listed as numbers that are no results | 1,408 | 1408 | `reports/r3_fb5/audit_result.csv`, `match` = not a result |
| Numeric tokens of the text that the claims file does not hold | 47 | 47 | `reports/r3_fb5/audit_tokens.csv`, `state` = not in the claims file. `CHECKLIST.md`, section 11, gives them by section and part |
| Output files that the compared values name as a first or a second source | 136 | 136 | `reports/r3_fb5/audit_claims.csv`, `source_file` and `check_file` |
| Holm families computed again, and families that agree | 61, 61 | | `reports/r3_fb5/AUDIT.md`, section "Holm families"; `CHECKLIST.md`, section 5 |
| Tables of the article and of the supplement, and tables with cells in the audit | 32, 28 | | `tables_and_figures.csv`, `label` and `how_checked`; `CHECKLIST.md`, section 11 |
| Tables of which the audit compares values of the caption only | 1 | | `tab:models` |
| Tables without a compared value | 3 | | `tab:departures`, `tab:modelids`, `tab:versions` |

### The list of the earlier text

The rows below describe the claims file of the earlier text, which was one LaTeX file without a supplement. They are kept as a record of that list and were not counted again for the final list.

| Value | As printed | Unrounded | Source |
|---|---|---|---|
| Numbers of the article listed in the claims file | 3,469 | 3469 | `reports/r3_fb5/audit_claims.csv`, rows |
| Of them compared with a value in an output file | 3,095 | 3095 | `reports/r3_fb5/audit_claims.csv`, rows with a `rule` other than `none` |
| Of them equal to the source | 3,095 | 3095 | `reports/r3_fb5/audit_result.csv`, `match` = yes |
| Listed as numbers that are no results | 374 | 374 | `reports/r3_fb5/audit_result.csv`, `match` = not a result |
| Claims added at the stage before the last for three tables and one section of the Methods | 76 | 76 | `reports/r3_fb5/audit_claims.csv`, identifiers that start with `ttasksize`, `trules`, `trunrecord`, `cap.tab_rules`, `cap.tab_runrecord`, `models.` |
| Of them: table of task sizes, table of rules, record of the runs, section on the models | 40, 14, 17, 5 | | the same rows, by `scope` |
| Claims added at the stage before the last for sentences of the source that changed or moved | 31 | 31 | the same file, identifier `rq11.s084.1` and identifiers that start with `rq11.pfdist`, `rq32.pairs24`, `deviations.pf`, `analysis.pf`, `threats.vendor`, `threats.chain` |
| Claims removed at the stage before the last | 5 | 5 | comparison with the file of the stage before it, which had 3,306 rows. The earlier file is not part of this folder |
| Claims added at the last stage, after the Discussion, the Threats and the Conclusion were revised and three descriptions were added to the Results | 101 | 101 | `reports/r3_fb5/audit_claims.csv`, identifiers that start with `rq2.neg`, `rq2.rule`, `rq31.tr`, `rq41.mc`, `analysis.tr1`, `analysis.mc1`, `deviations.fd1`, `reporting.raw1`, `discussion.dep`, `discussion.ceil`, `discussion.tr`, `discussion.fmt`, `discussion.pr`, `threats.dep1`, `threats.set`, `threats.sel1`, `threats.xb1`, `threats.fd1`, `threats.art`, `conclusion.rules`, `conclusion.first`, `conclusion.s008`, `conclusion.close`, `conclusion.rerun`, `conclusion.lim`, and the identifiers `intro.s031.4`, `discussion.s006.1`, `discussion.s041.3`, `conclusion.s001.1`, `conclusion.s031.1` |
| Of them compared with a value in an output file, and listed as numbers that are no results | 52, 49 | | the same rows, `rule` other than `none` and `rule` = `none` |
| Of the 52: with a first source in `reports/r3_fb7/` | 45 | 45 | the same rows, `source_file` |
| Claims removed at the last stage, all of the Conclusion, whose numbers are no longer printed there | 40 | 40 | comparison with the file of the stage before, which had 3,408 rows. The earlier file is not part of this folder |
| Claims whose sentence was reworded and whose locator was written again at the last stage | 51 | 51 | the same comparison |

## Records

| Value | As printed | Unrounded | Source |
|---|---|---|---|
| Denominators counted from the task-level tables | 47 | 47 | `denominators.csv`, rows |
| Of them with a source in the audit, all equal to it | 41 | 41 | `denominators.csv`, `agree` = yes |
| Rules for missing and undefined values, and their groups | 40, 10 | | `missing_values.csv`, rows and `group` |
| Values printed at more than one place | 555 | 555 | `value_places.csv`, rows |
| Of them in more than one part of the article and the supplement | 449 | 449 | `value_places.csv`, `parts_of_the_text` above 1 |
| Of them with a place that differs from the source | 0 | 0 | `value_places.csv`, `all_places_agree` = NO |
| Constants, seed expressions and generator lines read from the code | 101, 109, 107 | | `seeds.csv`, `record` |
| Output values with a seed or a number of draws, and seeds of them not found in the code | 470, 0 | | `seeds.csv`, `record` = output value, `seed_found_in_code` |

## Figures

| Value | As printed | Unrounded | Source |
|---|---|---|---|
| Plotted values of the seven figures that show data (Figures 4 to 7 of the article and S1 to S3 of the supplement) | 746 | 746 | `figdata_*.csv`, rows (380, 78, 78, 56, 40, 38, 76) |
| Comparisons of a plotted value with a table cell, an output file or a second computation | 866 | 866 | `figure_check_summary.csv`, sum of `comparisons` |
| Of them equal | 866 | 866 | `figure_check_summary.csv`, sum of `equal` |
| Plotted values that the figure reads from a file with two decimals and a last digit of 5 | 2 | 2 | `figure_check.csv`, `note` not empty |

## Counts of the two tables of the Methods that were counted again

All values of `tab:rules` and `tab:runrecord` are in `audit_sources_tables.csv` (columns `key`, `value`). Two points for the text:

| Value | As printed | Unrounded | Source |
|---|---|---|---|
| Cost in USD, sum over the responses | 523.84 | 523.844874 | `audit_sources_tables.csv`, key `run.cost_usd_calls` |
| The same, sum of the per-run column with four decimals per run (not printed) | 523.85 | 523.845200 | `audit_sources_tables.csv`, key `run.cost_usd_runs` |
| Tasks passed in the one graded run of the removed model, of 386 | 202 (52.3%) | 52.33160622 | `audit_sources_tables.csv`, keys `removed.tasks_passed`, `removed.pass_pct` |

## Analysis chain

| Value | As printed | Unrounded | Source |
|---|---|---|---|
| Steps of the chain | 44 | 44 | `scripts/ext/fb6_run_chain.py --list` |
| Files written by a full run | 304 | 304 | `chain_outputs.csv`, distinct `file` (270 below `reports/`, 34 in the work folder) |
| Run time of a full run on the machine of the record | about 13 minutes | 796 s | log of the run of the record, also in `CHAIN.md`, section 3. A check run on the same machine after it took 788 s. With the 39 steps before the last five were added, a run took 756 s. With the 37 steps of the stage before, a run took 762 s. With the 33 steps of the stage before that, a run took 588 s. `ACCEPTANCE_TEST.md` gives the times of the test, which was made with these 33 steps |

## Ratings of the second rater

| Value | As printed | Unrounded | Source |
|---|---|---|---|
| Tasks in the table of the ratings of the second rater | 201 | 201 | `reports/v2/second_rater_ratings.csv`, rows |
| Agreement values of `reports/v2/agreement.md` computed again from the table and the workbook of the first author, and values equal | 6 lines, 6 | | output of `scripts/ext/fb6_second_rater_table.py --check`: category 199 of 201 and kappa 0.989; the five rubric columns |
| Rows of the table of that report computed again, and rows equal | 201, 201 | | the same output |

The workbook file that the second rater returned is not part of the results package. `scripts/ext/v2_kappa.py` reads it, so that script cannot be run from the package.

## Results package

The sizes of a built package are written by the builder into its `PACKAGE_REPORT.md` and `README.md`. They are not repeated here. `ACCEPTANCE_TEST.md` gives the sizes of the tested build and the result of the test.
