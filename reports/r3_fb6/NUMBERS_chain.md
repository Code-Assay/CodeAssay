# Values for the manuscript, chain checks

The values below are copied from `table3_task_size.csv` (written by `scripts/ext/fb6_table3.py`) and `rounding_check.csv` (written by `scripts/ext/fb6_rounding_check.py`). These two files are the sources. The checks were specified after the results of the study were known (`SPEC_chain.md`). No printed value changes.

## 1. Size of the tasks (table `tab:tasksize`)

Source file `reports/r3_fb6/table3_task_size.csv`. A row is selected by `measure` and `task_set`. The values are whole numbers, so the unrounded value is the printed value. `printed in the article` was typed here from the table of the article for the comparison.

| Measure | Task set | Value from the task files | Column | Printed in the article | Equal |
|---|---|---|---|---|---|
| Words in the description | v1 | 77 (12 to 237) | median, lowest, highest | 77 (12 to 237) | yes |
| Words in the description | v2 | 260 (153 to 458) | median, lowest, highest | 260 (153 to 458) | yes |
| Lines of the reference solution | v1 | 22 (3 to 79) | median, lowest, highest | 22 (3 to 79) | yes |
| Lines of the reference solution | v2 | 60 (24 to 157) | median, lowest, highest | 60 (24 to 157) | yes |
| Public test functions, total | v1 | 799 | total | 799 | yes |
| Public test functions, total | v2 | 1,342 | total | 1,342 | yes |
| Public test functions per task | v1 | 4 (2 to 10) | median, lowest, highest | 4 (2 to 10) | yes |
| Public test functions per task | v2 | 7 (5 to 10) | median, lowest, highest | 7 (5 to 10) | yes |
| Hidden test functions, total | v1 | 898 | total | 898 | yes |
| Hidden test functions, total | v2 | 1,433 | total | 1,433 | yes |
| Hidden test functions per task | v1 | 5 (2 to 10) | median, lowest, highest | 5 (2 to 10) | yes |
| Hidden test functions per task | v2 | 7 (5 to 11) | median, lowest, highest | 7 (5 to 11) | yes |
| Test functions per task | v1 | 9 (4 to 20) | median, lowest, highest | 9 (4 to 20) | yes |
| Test functions per task | v2 | 14 (10 to 21) | median, lowest, highest | 14 (10 to 21) | yes |
| assert statements in the full suites | v1 | 1,862 | total | 1,862 | yes |
| assert statements in the full suites | v2 | 5,671 | total | 5,671 | yes |

The median of the words in the description of the v1 tasks is 77 when a block marker of the file format at the start of the description is not counted as a word, and 78 when it is counted (`SPEC_chain.md`, section 4).

## 2. Values at a rounding tie

Source file `reports/r3_fb6/rounding_check.csv`. Rule: rounded once, in decimal arithmetic, halves away from zero. `exact value` is the ratio of the two whole numbers in the columns `exact_numerator` and `exact_denominator`.

| Claim of the audit | Table, section or part | Printed | Exact value | Real tie | Rule on the exact value | Half to even would print | Format rule of Python would print | Printed equals the rule |
|---|---|---|---|---|---|---|---|---|
| rq11.s011.2 | sec:rq11 | 17.2 | 343/20 = 17.15 | yes | 17.2 | 17.2 | 17.1 | yes |
| rq11.s012.0 | part:S5.1 | 0.9 | 17/20 = 0.85 | yes | 0.9 | 0.8 | 0.8 | yes |
| t12.qwen35-397b.first | tab:ranks | 17.2 | 343/20 = 17.15 | yes | 17.2 | 17.2 | 17.1 | yes |
| t13.WNT.v1.small | tab:catresults | 51.8 | 207/4 = 51.75 | yes | 51.8 | 51.8 | 51.8 | yes |
| t13.CCA.v1.small | tab:catresults | 61.8 | 247/4 = 61.75 | yes | 61.8 | 61.8 | 61.8 | yes |
| tpermodel.qwen35-397b.logical_lines.q3 | tab:permodel | 21.1 | 421/20 = 21.05 | yes | 21.1 | 21.0 | 21.1 | yes |
| tpermodel.deepseek-v4-pro.logical_lines.q1 | tab:permodel | 8.4 | 167/20 = 8.35 | yes | 8.4 | 8.4 | 8.3 | yes |
| tpermodel.deepseek-v4-flash.logical_lines.q1 | tab:permodel | 9.0 | 179/20 = 8.95 | yes | 9.0 | 9.0 | 8.9 | yes |
| tpermodel.qwen3-coder-480b.logical_lines.q3 | tab:permodel | 17.9 | 357/20 = 17.85 | yes | 17.9 | 17.8 | 17.9 | yes |
| tpermodel.gemma4-31b.logical_lines.q3 | tab:permodel | 20.3 | 81/4 = 20.25 | yes | 20.3 | 20.2 | 20.2 | yes |
| tpermodel.qwen36-35b.mean_complexity.q3 | tab:permodel | 7.3 | 29/4 = 7.25 | yes | 7.3 | 7.2 | 7.2 | yes |
| tpermodel.qwen36-35b.logical_lines.q1 | tab:permodel | 11.0 | 219/20 = 10.95 | yes | 11.0 | 11.0 | 10.9 | yes |
| tpermodel.qwen36-35b.logical_lines.q3 | tab:permodel | 21.1 | 421/20 = 21.05 | yes | 21.1 | 21.0 | 21.1 | yes |
| tpermodel.qwen3-coder-next.logical_lines.q1 | tab:permodel | 10.0 | 199/20 = 9.95 | yes | 10.0 | 10.0 | 9.9 | yes |
| tpermodel.ministral-14b.logical_lines.q1 | tab:permodel | 9.5 | 189/20 = 9.45 | yes | 9.5 | 9.4 | 9.4 | yes |
| tpermodel.ling30-tiny.logical_lines.q3 | tab:permodel | 16.5 | 329/20 = 16.45 | yes | 16.5 | 16.4 | 16.4 | yes |
| tw.s83035 | part:S5.1 | 17.2 | 343/20 = 17.15 | yes | 17.2 | 17.2 | 17.1 | yes |

Counts (`rounding_summary.csv`):

- audited values with a rounding rule and a match: 2102
- of them: stored source ends in 5 and an unrounded second source of the audit settles the digit: 63
- values listed in rounding_check.csv (the three rules differ on the stored source, or the stored source ends in 5 without a second source): 17
- of them: exact value is a tie at the printed precision: 17
- of them: half to even on the stored source would print another digit: 8
- of them: the format rule of Python on the stored source would print another digit: 12
- of them: printed value equals the rule applied to the exact value: 17
- printed values that the rule does not reproduce: 0

## 3. Sentence on the rounding rule

Each printed value is computed from unrounded quantities and rounded once, with halves rounded away from zero, and a difference is taken before rounding.
