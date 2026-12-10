# Check of the numbers, item by item

This page is written by `scripts/ext/fb6_checklist.py`. It follows the items of the numerical check and names, for each, the file and the columns that show it and what was found. All files are below `reports/r3_fb6/` unless a folder is given. The checked source is `codeassay_emse_sn_floor.tex`, with the online supplement `codeassay_emse_sn_floor_supplement.tex`. The page and the checks behind it were specified after the results of the study were known.

## Result of the comparison

`reports/r3_fb5/audit_result.csv` (columns `printed`, `source`, `source_as_printed`, `match`): 5,952 numbers of the article and the supplement are listed, 4,556 are compared with a value in an output file, and 4,556 agree. Not equal: 0. Not found in the source: 0. Without a source: 0. Source not readable: 0. Listed as numbers that are no results: 1396.

## 1. Denominators

- `denominators.csv` (columns `denominator`, `definition`, `count`, `counted_from`, `audit_source`, `agree`): 47 denominators, each counted from the task-level tables. 41 have a source in the audit and equal it, 0 differ, 6 are not printed as a denominator of their own.
- `reports/r3_fb5/audit_result.csv`, rows of the kind `denominator`: 480 places where a denominator is printed, 480 agree.

## 2. Rules for missing and undefined values

- `MISSING_VALUES.md` and `missing_values.csv` (columns `case`, `statistic`, `rule`, `count`, `counted_from`, `script_and_line`): 40 rules in 10 groups. Every count is made by `fb6_records.py` from the tables named in the row.
- The script checks the identities listed at the end of `MISSING_VALUES.md` (cells, programs, states of each tool) and stops if one fails. All hold.
- The column `printed_in_the_final_text` says where the final text prints each count. It is kept by hand. It names 33 places of the article and 69 places of the supplement, and every one of them is a label of the two sources. 9 rows are marked `not printed`.
- `reports/r3_fb5/tool_status.csv` gives the state of each tool for every cell, also for the cells without a program.

## 3. Sampling weights

- `pubfail_inclusion_tests.csv` (columns `stratum`, `cell_weight`, `pi_exact`, `weight_1_over_pi`, `in_the_sample`, `class`): one row for each of the 439 failing public tests. The chance of selection of a test of the random stratum lies between 0.115890 and 0.122945.
- Second computation, made by this script from these rows alone: shares of the three classes 70.898, 17.189 and 11.913 percent. Stored estimate (`pubfail_numbers.csv`, keys `share_A`, `share_B`, `share_C`): 70.898, 17.189 and 11.913. They agree.
- `pubfail_checks.csv`: 30 checks of the script of the estimate, 30 met.
- Other samples of the article. The 100 surviving mutants were drawn by category, and their estimate is a weighted sum over the categories (`reports/r3_fb3/mutation_sample_strata.csv`, columns `frame_N`, `weight`, `sampled_n`, `share`; `reports/r3_fb3/mutation.md`, section 3.2). The serial second grading takes every program of a combination with mixed outcomes and a random sample of the others, and its counts are reported per block (`reports/r3_fb3/regrade_idle.md`). The checks of 40 items are subsamples for a second reading. These samples are outside the numerical audit, and this record did not examine their weights further.

## 4. Confidence levels

- `reports/r3_fb5/audit_claims.csv`, column `level`, against the level in the source file: 305 interval limits.
| Level (%) | Interval limits | Agree | Source has another level | Level not stated near the value |
|---|---|---|---|---|
| 90 | 48 | 48 | 0 | 0 |
| 95 | 257 | 256 | 0 | 1 |

- The audit takes the level from the name of the source column or from the level column of the source row, which the analysis script writes from its variable.

## 5. Multiplicity corrections

- `reports/r3_fb5/audit_families.csv` (columns `family`, `size`, `file`, `p_column`, `holm_column`): 61 families. The audit counts the members of each family in its file and computes the adjusted values again. Families that agree: 61. Families that differ: 0.
- Places of the source that hold the word Holm, by section or table, beside the number of families that the list states for that place:
| Section or table | Places with the word | Families stated for it |
|---|---|---|
| `part:S4.6` | 8 |  |
| `part:S5.1` | 5 |  |
| `part:S5.2` | 2 |  |
| `part:S5.3` | 2 |  |
| `part:S5.4` | 2 |  |
| `sec:analysis` | 2 |  |
| `sec:rq11` | 3 | 7 |
| `sec:rq2` | 4 | 10 |
| `sec:rq31` | 2 | 1 |
| `sec:rq32` | 2 | 3 |
| `sec:rq41` | 2 | 7 |
| `sec:rq42` | 1 | 2 |
| `sec:threats` | 1 |  |
| `tab:analyses` | 9 | 26 |

- The list of families is kept by hand. The places in Section 4, in the threats, in other sections and in the supplement restate a family of the Results. A list of the tests that are reported without a correction was not made.

## 6. Ranks

- `reports/r3_fb5/audit_result.csv`, rows of the kind `rank`: 145 printed ranks and rank limits, 145 agree.
- Ranks are computed on whole pass counts. `MISSING_VALUES.md`, group "Tied ranks", gives the rule for ties per statistic with the number of ties.

## 7. Rounding

- One rule: a value is computed unrounded and rounded once, in decimal arithmetic, with halves rounded away from zero. A difference is taken before rounding (`scripts/ext/fb6_rounding.py`, used by the audit and by the table code).
- `rounding_summary.csv` and `rounding_check.csv`: 2107 audited values have a rounding rule. 17 are exact ties at the printed precision, and all of them are printed as the rule gives. Printed values that the rule does not reproduce: 0.

## 8. The same value in several parts of the article and the supplement

- `value_places.csv` (columns `source_file`, `source_select`, `source_column`, `places`, `places_by_part`, `printed_forms`, `all_places_agree`): 557 values are printed at more than one place, 451 of them in more than one part of the article and the supplement. Values with a place that does not agree with the source: 0.
- Values printed in each part and at one or more other places:
| Part | Values |
|---|---|
| abstract | 19 |
| introduction | 17 |
| methods | 189 |
| results | 332 |
| discussion | 53 |
| threats | 26 |
| conclusion | 18 |
| other | 3 |
| supplement, methods | 189 |
| supplement, results | 277 |
| supplement, threats | 1 |
| supplement, appendix | 69 |

- Two places are taken as the same value if their claims share a first or a second source. A restated value that the claims file ties to another source file is compared with that file and is not grouped here.

## 9. Figures

- `figdata_<name>.csv` (columns `series`, `item`, `quantity`, `value`): the plotted values of the 7 figures that show data, written by the figure code. `TABLES_AND_FIGURES.md` gives the number of each figure.
- `figure_check.csv` and `figure_check_summary.csv`, written by `fb6_figure_check.py`:
| Figure | Plotted values | Compared with | Comparisons | Equal | Not equal |
|---|---|---|---|---|---|
| `fig:categories` | 380 | second computation | 380 | 380 | 0 |
| `fig:categories` | 380 | table cell | 80 | 80 | 0 |
| `fig:prompt` | 78 | table cell | 78 | 78 | 0 |
| `fig:stability` | 78 | table cell | 78 | 78 | 0 |
| `fig:bridge` | 56 | table cell | 56 | 56 | 0 |
| `fig:difficulty` | 40 | output file | 40 | 40 | 0 |
| `fig:difficulty` | 40 | second computation | 40 | 40 | 0 |
| `fig:v1v2` | 38 | table cell | 38 | 38 | 0 |
| `fig:crossbench` | 76 | table cell | 76 | 76 | 0 |

- Two plotted values are read from a file that stores them with two decimals and a last digit of 5. The table prints the rounded unrounded value. The difference is below 0.005 points (`figure_check.csv`, column `note`).
- The image files are written again by the analysis chain and compared by checksum (`chain_outputs.csv`).

## 10. Seeds and numbers of draws

- `seeds.csv`: 101 constants and 107 lines that create a random number generator, read from the code, and 470 values of output files with their seed, number of draws and level. Seeds of output values that are not found in the code: 0.
- Where a share of draws is printed, its Monte Carlo standard error is stored beside it (`reports/r3_fb5/correctness_c1_first_place_ties.csv`, `pubfail_intervals.csv`).

## 11. Scope of the comparison

`audit_scope.csv` counts the numeric tokens of each section of the article and of each part of the supplement as the audit counts them (digits and number words, without model names, labels and table headers) and the tokens that the claims file covers.
| Section or part | Numeric tokens | Claims | Listed as no result | Not in the claims file | Values compared | Agree |
|---|---|---|---|---|---|---|
| Abstract (`abstract`) | 25 | 21 | 4 | 0 | 21 | 21 |
| Introduction (`sec:intro`) | 61 | 24 | 37 | 0 | 24 | 24 |
| Background and related work (`sec:background`) | 131 | 0 | 131 | 0 | 0 | 0 |
| The extended benchmark (Section 3) (`sec:benchmark`) | 388 | 309 | 75 | 4 | 311 | 311 |
| Research questions (`sec:rqs`) | 6 | 4 | 2 | 0 | 4 | 4 |
| Models (`sec:models`) | 70 | 12 | 58 | 0 | 12 | 12 |
| Prompts and generation protocol (`sec:protocol`) | 108 | 77 | 31 | 0 | 77 | 77 |
| Grading (`sec:grading`) | 26 | 16 | 10 | 0 | 16 | 16 |
| Record of the runs (`sec:runs`) | 11 | 2 | 9 | 0 | 2 | 2 |
| Analysis (`sec:analysis`) | 100 | 46 | 54 | 0 | 46 | 46 |
| Deviations from the plan, checks, reporting (`sec:deviations`) | 20 | 8 | 10 | 2 | 8 | 8 |
| Results (`sec:results`) | 1611 | 1457 | 154 | 0 | 1459 | 1459 |
| Discussion (`sec:discussion`) | 122 | 74 | 48 | 0 | 74 | 74 |
| Threats to validity (`sec:threats`) | 83 | 46 | 37 | 0 | 46 | 46 |
| Conclusion (`sec:conclusion`) | 28 | 20 | 8 | 0 | 20 | 20 |
| Supplement, S3.2 Construction (`part:S3.2`) | 148 | 91 | 49 | 8 | 91 | 91 |
| Supplement, S3.4 Strength of the Test Suites (`part:S3.4`) | 153 | 123 | 30 | 0 | 123 | 123 |
| Supplement, S4.2 Models (`part:S4.2`) | 78 | 15 | 55 | 8 | 15 | 15 |
| Supplement, S4.3 Prompts and Generation Protocol (`part:S4.3`) | 209 | 169 | 34 | 6 | 169 | 169 |
| Supplement, S4.4 Grading (`part:S4.4`) | 42 | 22 | 16 | 4 | 22 | 22 |
| Supplement, S4.5 Record of the Runs (`part:S4.5`) | 56 | 34 | 18 | 4 | 34 | 34 |
| Supplement, S4.6 Analysis (`part:S4.6`) | 169 | 50 | 119 | 0 | 50 | 50 |
| Supplement, S4.7 Deviations from the Plan, Checks, Reporting (`part:S4.7`) | 75 | 27 | 38 | 10 | 27 | 27 |
| Supplement, S5.1 RQ1: Performance of the Models (`part:S5.1`) | 291 | 230 | 61 | 0 | 230 | 230 |
| Supplement, S5.2 RQ2: Standard and Secure Prompt (`part:S5.2`) | 288 | 239 | 49 | 0 | 240 | 240 |
| Supplement, S5.3 RQ3: Stability of the Results (`part:S5.3`) | 210 | 145 | 65 | 0 | 145 | 145 |
| Supplement, S5.4 RQ4: The Benchmark as a Measuring Instrument (`part:S5.4`) | 244 | 199 | 45 | 0 | 199 | 199 |
| Supplement, S7 Threats to Validity (`part:S7`) | 10 | 3 | 7 | 0 | 3 | 3 |
| Supplement, SA Prompt Text (`part:SA`) | 36 | 0 | 36 | 0 | 0 | 0 |
| Supplement, SB Software Versions (`part:SB`) | 13 | 0 | 13 | 0 | 0 | 0 |
| Supplement, SC Format of the Replies (`part:SC`) | 470 | 459 | 11 | 0 | 459 | 459 |
| Supplement, SD Model Identifiers (`part:SD`) | 31 | 0 | 31 | 0 | 0 | 0 |
| Supplement, SE Code Measures by Model (`part:SE`) | 238 | 234 | 4 | 0 | 234 | 234 |
| Supplement, SF Sensitivity Analyses Added after the Primary Analysis (`part:SF`) | 432 | 392 | 40 | 0 | 392 | 392 |

- Claims found in the text: 5,952 of 5,952, 2,798 in the article and 3,154 in the supplement.
- Tables with cells that the audit compares with a source: 28 of 32: `tab:analyses`, `tab:assess`, `tab:bridge`, `tab:budget`, `tab:categories`, `tab:catresults`, `tab:ceilingfloor`, `tab:container-reasons`, `tab:correctness`, `tab:crossbench`, `tab:deviations`, `tab:deviationsfull`, `tab:extract`, `tab:format`, `tab:hplus-models`, `tab:itemvar`, `tab:limit`, `tab:mutants`, `tab:mutsample`, `tab:permodel`, `tab:ranks`, `tab:rating`, `tab:reliability`, `tab:rules`, `tab:runrecord`, `tab:sources`, `tab:tasksize`, `tab:toolacc`.
- Tables of which the audit compares values of the caption only: `tab:models`.
- Tables without a compared value: `tab:departures`, `tab:modelids`, `tab:versions`. `TABLES_AND_FIGURES.md` names the source file of each table and gives the same three groups in its line Checked.
- Sections and parts with numeric tokens of which the claims file covers none: none.
- The audit compares a printed value with a value in an output file. That the output files follow from the task-level tables is shown by the rerun of the analysis chain (`CHAIN.md`, `chain_outputs.csv`, `ACCEPTANCE_TEST.md`).
- The claims file was written by the authors together with the comparison. A second reading of a sample of claims against the PDF by a person who did not write them is not part of this record.

## 12. Values that could not be reproduced

None. Every compared value agrees with its source.
