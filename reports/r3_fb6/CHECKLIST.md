# Check of the numbers, item by item

This page is written by `scripts/ext/fb6_checklist.py`. It follows the items of the numerical check and names, for each, the file and the columns that show it and what was found. All files are below `reports/r3_fb6/` unless a folder is given. The checked source is `codeassay_emse_sn.tex`. The page and the checks behind it were specified after the results of the study were known.

## Result of the comparison

`reports/r3_fb5/audit_result.csv` (columns `printed`, `source`, `source_as_printed`, `match`): 3,468 numbers of the article are listed, 3,095 are compared with a value in an output file, and 3,095 agree. Not equal: 0. Not found in the source: 0. Without a source: 0. Source not readable: 0. Listed as numbers that are no results: 373.

## 1. Denominators

- `denominators.csv` (columns `denominator`, `definition`, `count`, `counted_from`, `audit_source`, `agree`): 47 denominators, each counted from the task-level tables. 41 have a source in the audit and equal it, 0 differ, 6 are not printed as a denominator of their own.
- `reports/r3_fb5/audit_result.csv`, rows of the kind `denominator`: 253 places where a denominator is printed, 253 agree.

## 2. Rules for missing and undefined values

- `MISSING_VALUES.md` and `missing_values.csv` (columns `case`, `statistic`, `rule`, `count`, `counted_from`, `script_and_line`): 40 rules in 10 groups. Every count is made by `fb6_records.py` from the tables named in the row.
- The script checks the identities listed at the end of `MISSING_VALUES.md` (cells, programs, states of each tool) and stops if one fails. All hold.
- `reports/r3_fb5/tool_status.csv` gives the state of each tool for every cell, also for the cells without a program.

## 3. Sampling weights

- `pubfail_inclusion_tests.csv` (columns `stratum`, `cell_weight`, `pi_exact`, `weight_1_over_pi`, `in_the_sample`, `class`): one row for each of the 439 failing public tests. The chance of selection of a test of the random stratum lies between 0.115890 and 0.122945.
- Second computation, made by this script from these rows alone: shares of the three classes 70.898, 17.189 and 11.913 percent. Stored estimate (`pubfail_numbers.csv`, keys `share_A`, `share_B`, `share_C`): 70.898, 17.189 and 11.913. They agree.
- `pubfail_checks.csv`: 30 checks of the script of the estimate, 30 met.
- Other samples of the article. The 100 surviving mutants were drawn by category, and their estimate is a weighted sum over the categories (`reports/r3_fb3/mutation_sample_strata.csv`, columns `frame_N`, `weight`, `sampled_n`, `share`; `reports/r3_fb3/mutation.md`, section 3.2). The serial second grading takes every program of a combination with mixed outcomes and a random sample of the others, and its counts are reported per block (`reports/r3_fb3/regrade_idle.md`). The checks of 40 items are subsamples for a second reading. These samples are outside the numerical audit, and this record did not examine their weights further.

## 4. Confidence levels

- `reports/r3_fb5/audit_claims.csv`, column `level`, against the level in the source file: 282 interval limits.
| Level (%) | Interval limits | Agree | Source has another level | Level not stated near the value |
|---|---|---|---|---|
| 90 | 44 | 44 | 0 | 0 |
| 95 | 238 | 238 | 0 | 0 |

- The audit takes the level from the name of the source column or from the level column of the source row, which the analysis script writes from its variable.

## 5. Multiplicity corrections

- `reports/r3_fb5/audit_families.csv` (columns `family`, `size`, `file`, `p_column`, `holm_column`): 61 families. The audit counts the members of each family in its file and computes the adjusted values again. Families that agree: 61. Families that differ: 0.
- Places of the source that hold the word Holm, by section or table, beside the number of families that the list states for that place:
| Section or table | Places with the word | Families stated for it |
|---|---|---|
| `sec:analysis` | 8 |  |
| `sec:rq11` | 4 | 7 |
| `sec:rq12` | 1 | 4 |
| `sec:rq2` | 5 | 10 |
| `sec:rq31` | 1 | 1 |
| `sec:rq32` | 2 | 3 |
| `sec:rq41` | 2 | 7 |
| `sec:rq42` | 1 | 2 |
| `sec:threats` | 1 |  |
| `tab:analyses` | 9 | 26 |
| `tab:budget` | 1 | 30 |

- The list of families is kept by hand. The places in Section 4, in the threats and in other sections restate a family of the Results. A list of the tests that are reported without a correction was not made.

## 6. Ranks

- `reports/r3_fb5/audit_result.csv`, rows of the kind `rank`: 142 printed ranks and rank limits, 142 agree.
- Ranks are computed on whole pass counts. `MISSING_VALUES.md`, group "Tied ranks", gives the rule for ties per statistic with the number of ties.

## 7. Rounding

- One rule: a value is computed unrounded and rounded once, in decimal arithmetic, with halves rounded away from zero. A difference is taken before rounding (`scripts/ext/fb6_rounding.py`, used by the audit and by the table code).
- `rounding_summary.csv` and `rounding_check.csv`: 1532 audited values have a rounding rule. 16 are exact ties at the printed precision, and all of them are printed as the rule gives. Printed values that the rule does not reproduce: 0.

## 8. The same value in several parts of the article

- `value_places.csv` (columns `source_file`, `source_select`, `source_column`, `places`, `places_by_part`, `printed_forms`, `all_places_agree`): 258 values are printed at more than one place, 95 of them in more than one part of the article. Values with a place that does not agree with the source: 0.
- Values printed in each part and at one or more other places:
| Part | Values |
|---|---|
| abstract | 17 |
| introduction | 13 |
| methods | 50 |
| results | 226 |
| discussion | 26 |
| threats | 43 |
| conclusion | 17 |
| appendix | 11 |

- Two places are taken as the same value if their claims share a first or a second source. A restated value that the claims file ties to another source file is compared with that file and is not grouped here.

## 9. Figures

- `figdata_<name>.csv` (columns `series`, `item`, `quantity`, `value`): the plotted values of Figures 4 to 10, written by the figure code.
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

- `seeds.csv`: 98 constants and 102 lines that create a random number generator, read from the code, and 466 values of output files with their seed, number of draws and level. Seeds of output values that are not found in the code: 0.
- Where a share of draws is printed, its Monte Carlo standard error is stored beside it (`reports/r3_fb5/correctness_c1_first_place_ties.csv`, `pubfail_intervals.csv`).

## 11. Scope of the comparison

`audit_scope.csv` counts the numeric tokens of each section as the audit counts them (digits and number words, without model names, labels and table headers) and the tokens that the claims file covers.
| Section | Numeric tokens | Claims | Listed as no result | Not in the claims file | Values compared | Agree |
|---|---|---|---|---|---|---|
| Abstract (`abstract`) | 23 | 19 | 2 | 2 | 19 | 19 |
| Introduction (`sec:intro`) | 67 | 16 | 2 | 49 | 16 | 16 |
| Background and related work (`sec:background`) | 146 | 0 | 0 | 146 | 0 | 0 |
| The extended benchmark (Section 3) (`sec:benchmark`) | 546 | 36 | 0 | 510 | 38 | 38 |
| Research questions (`sec:rqs`) | 8 | 0 | 0 | 8 | 0 | 0 |
| Models (`sec:models`) | 115 | 5 | 0 | 110 | 5 | 5 |
| Prompts and generation protocol (`sec:protocol`) | 174 | 65 | 1 | 108 | 65 | 65 |
| Grading (`sec:grading`) | 70 | 8 | 0 | 62 | 8 | 8 |
| Record of the runs (`sec:runs`) | 55 | 26 | 0 | 29 | 26 | 26 |
| Analysis (`sec:analysis`) | 228 | 22 | 4 | 202 | 22 | 22 |
| Deviations from the analysis plan (`sec:deviations`) | 39 | 13 | 3 | 23 | 13 | 13 |
| Reporting (`sec:reporting`) | 15 | 0 | 1 | 14 | 0 | 0 |
| Results (`sec:results`) | 2352 | 2051 | 301 | 0 | 2054 | 2054 |
| Discussion (`sec:discussion`) | 111 | 43 | 24 | 44 | 43 | 43 |
| Threats to validity (`sec:threats`) | 165 | 72 | 12 | 81 | 72 | 72 |
| Conclusion (`sec:conclusion`) | 37 | 21 | 13 | 3 | 21 | 21 |
| Appendix, prompt text (`app:prompts`) | 36 | 0 | 0 | 36 | 0 | 0 |
| Appendix, software versions (`app:versions`) | 14 | 0 | 0 | 14 | 0 | 0 |
| Appendix, format of the replies (`app:format`) | 470 | 459 | 5 | 6 | 459 | 459 |
| Appendix, model identifiers (`app:modelids`) | 32 | 0 | 0 | 32 | 0 | 0 |
| Appendix, code measures by model (`app:permodel`) | 238 | 234 | 3 | 1 | 234 | 234 |

- Covered value by value: the Results with their tables and figure captions, every value of the abstract, the introduction, the discussion, the threats and the conclusion that restates a result, the appendix tables of the replies and of the code measures, and 16 tables in all: `tab:bridge`, `tab:budget`, `tab:catresults`, `tab:ceilingfloor`, `tab:correctness`, `tab:crossbench`, `tab:extract`, `tab:format`, `tab:limit`, `tab:permodel`, `tab:ranks`, `tab:reliability`, `tab:rules`, `tab:runrecord`, `tab:tasksize`, `tab:toolacc`.
- Not covered value by value: Section 3 (construction of the tasks, strength of the test suites) apart from the table of task sizes, and the parts of Section 4 that state no result of the Results. Tables without audited cells: `tab:analyses`, `tab:assess`, `tab:categories`, `tab:departures`, `tab:modelids`, `tab:models`, `tab:mutants`, `tab:mutsample`, `tab:rating`, `tab:versions`. `TABLES_AND_FIGURES.md` names the source file of each of them.
- The audit compares a printed value with a value in an output file. That the output files follow from the task-level tables is shown by the rerun of the analysis chain (`CHAIN.md`, `chain_outputs.csv`, `ACCEPTANCE_TEST.md`).
- The claims file was written by the authors together with the comparison. A second reading of a sample of claims against the PDF by a person who did not write them is not part of this record.

## 12. Values that could not be reproduced

None. Every compared value agrees with its source.
