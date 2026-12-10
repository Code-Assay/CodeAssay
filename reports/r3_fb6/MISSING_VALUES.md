# Rules for missing and undefined values

This file is written by `scripts/ext/fb6_records.py`. The same rows are in `missing_values.csv`.

## Scope

How each case without a regular value enters each statistic of the article. One row per case and statistic, with the number of cases and the line of the script that applies the rule. The numbers are counted by the script from the task-level and program-level tables each time it runs. The record was written after the results of the study were known. It describes the rules of the analysis as it was run and changes none of them.

## Columns

| Column | Content |
|---|---|
| Case | Kind of missing or undefined value |
| Statistic | Statistic that the rule concerns |
| Rule | What the value is set to, or that the unit is left out |
| Count | Number of cases |
| Counted from | File and filter that give the count |
| Script and line | Where the rule is applied |
| Printed in the final text | Where the final text prints the count. A label of a section, table or figure of the article stands alone. A part, table or figure of the online supplement is marked `supplement`. `not printed` means that the final text does not print the count. Where the text states the rule without the count, the places of the rule follow in brackets. The column is kept by hand and was read against the final text of the article and of its supplement |


## Cells without a program

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| First reply at the output limit without a program, so that the cell has no final program | Pass rate (initial and final), outcomes over the five repetitions, ranks | The cell counts as a failure | 58 of 100,360 cells (bridge-sonnet5 sec 27, bridge-sonnet5 std 31); none passes | reports/r3/r3_cells.csv, program_present = 0 | `scripts/ext/r3_run.py:448` | sec:protocol; supplement, part S4.3; supplement, part S4.4; supplement, tab:rules; supplement, tab:deviationsfull; supplement, tab:runrecord; supplement, tab:format (by prompt) |
| The same cells | Code measures and the table of the analysis tools | No value. The cell is not among the programs that are measured | 58 cells; measured programs 100,302 | reports/r3_fb5/tool_status.csv, program_present = 0 | `scripts/ext/fb5_tools.py:399` | sec:rq12; supplement, part S5.1; supplement, tab:toolacc |

## Calls that failed at the provider

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| First call fails at the provider or the network | All outcomes | The driver starts the task again. No reply exists, and no outcome is lost | 7,371 failed first calls, 7,057 of them followed by a logged restart event; 7,889 failed calls in all (5,905 rate limit, 1,778 connection, 192 server error, 14 timeout) | reports/r3_fb6/audit_sources_tables.csv, keys rule.first_failed_calls, rule.first_failed_restart_events, run.failed_* | `scripts/ext/r3_run.py:407` | sec:protocol; supplement, part S4.3; supplement, tab:rules; supplement, tab:deviationsfull; supplement, tab:runrecord (the count of the failed first calls is not printed) |
| Second call fails at the provider | Pass rate (initial and final) | The whole task starts again and the first program is discarded. The cell takes the programs of the later start | 518 discarded programs in 465 cells | reports/r3_fb6/audit_sources_tables.csv, keys rule.second_failed_programs, rule.second_failed_cells | `scripts/ext/r3_run.py:315` | sec:protocol; tab:deviations; sec:threats; supplement, part S4.3; supplement, tab:rules; supplement, tab:deviationsfull |
| Response with an empty body (no text and no finish reason) | All outcomes | After a first call the task starts again. After a second call the initial program stays the final program | 97 responses, 70 after a first call and 27 after a second call; cells whose second response holds no text: 33 | reports/r3_fb6/audit_sources_tables.csv, keys run.responses_empty_body, rule.first_empty_body_starts, rule.second_no_text_cells | `scripts/agents/openrouter_agent.py:567` | tab:deviations; supplement, part S4.2; supplement, part S4.3; supplement, part SC; supplement, tab:rules; supplement, tab:deviationsfull; supplement, tab:runrecord; supplement, tab:format (by prompt) |

## Time limits

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| Grading run that exceeds 180 seconds | Pass rate (initial and final) | The program fails | Not stored per cell in the first grading, which keeps pass or fail only. In the serial second grading of 18,982 programs, 243 ran for 179 seconds or more, and 242 of them are failures in the first grading | reports/r3_fb3/regrade_idle_results.csv, seconds >= 179 (the rule of fb3_regrade_idle_report.py) | `scripts/ext/r3_run.py:431` | not printed (rule: sec:grading; supplement, part S4.4) |
| Public check during generation that exceeds 60 seconds | Second call | The check counts as failed, and the second call follows | Not stored as a count of its own. Cells whose check failed during generation while the initial program passes the public tests at grading: 22 | reports/r3_fb3/protocol_c16_publiccheck.csv, row 2 | `scripts/agents/openrouter_agent.py:176` | not printed (rule: sec:grading; supplement, part S4.4; supplement, tab:deviationsfull) |
| Mutant whose test run reaches the time limit | Mutation score of the v2 tasks | Counted as detected in the reported score, and as undetected in one alternative score | 154 of 11,971 mutants against the hidden suites, 168 against the full suites | reports/r3_fb3/mutation_scores.csv, task_set = v2, column time_limit | `scripts/ext/fb3_mutation.py:350` | tab:mutants |

## Programs that do not parse

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| Final program that the Python parser rejects | Pass rate | Graded like every program | 1,132 of 100,302 programs; 0 of them pass | reports/r3_fb5/tool_status.csv, parses = 0 | `scripts/ext/r3_run.py:430` | sec:rq12; supplement, part S5.1; supplement, tab:toolacc; supplement, tab:format (by prompt) |
| The same programs | Style, complexity and length | These measures use passing programs only, so no such program enters | 0 of the 64,246 passing programs do not parse | reports/r3_fb5/tool_status.csv, parses = 0 and final_hidden_pass = 1 | `scripts/ext/fb5_quality.py:134` | not printed (rule: sec:analysis; supplement, part S4.6; supplement, part S5.1) |
| The same programs | Rates of scanner findings | Left out of the denominator. A program without a result is not counted as a program without findings | denominator 98,761 programs that parse and hold code; left out 1,541 (1,132 do not parse, 409 parse and hold no code) | reports/r3_fb5/tool_status.csv, parses = 1 and content = code | `scripts/ext/fb5_tools.py:669` | sec:rq12; supplement, part S5.1; supplement, tab:toolacc |

## Replies that hold only a path or a line of text

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| Stored final program that is only a file path | Pass rate | Graded as stored, so the cell fails in the primary analysis | 397 programs; 0 pass | reports/r3_fb5/tool_status.csv, content = path | `scripts/ext/r3_stats.py:175` | supplement, tab:format (by prompt, 197 and 200) |
| Stored final program that is one short line of text and no code | Pass rate | Graded as stored | 64 programs; 0 pass | reports/r3_fb5/tool_status.csv, content = text | `scripts/ext/r3_stats.py:175` | supplement, tab:format (by prompt, 37 and 27) |
| Both kinds | Rates of scanner findings | Hold no code and are left out of the denominator, also where the text parses as a Python expression | 461 programs, 409 of them parse | reports/r3_fb5/tool_status.csv, content in (path, text) | `scripts/ext/fb5_tools.py:463` | sec:rq12; supplement, part S5.1; supplement, tab:toolacc |
| Path-only replies of two models | Difference between the prompts | The primary analysis keeps the stored outcome. Limits of the difference and three other treatments are reported beside it | see reports/r3_fb5/prompts_c8_limits.csv and audit_q2_treatments.csv (one row per model and treatment) | `reports/r3_fb5/prompts_c8_limits.csv` | `scripts/ext/fb5_prompts.py:304` | sec:rq2; supplement, part S5.2; supplement, tab:extract |
| First reply of a later run for which the rule of the primary runs gives another text than the stored program | Initial pass rate of the later runs under the rule of the primary runs | The text was not graded. The pass rate is given as a range, from all such replies counted as failures to all counted as passes | of 1,930 first replies per model and prompt: ministral-14b std 4, ministral-14b sec 0, qwen36-35b std 3, qwen36-35b sec 12 | reports/r3_fb7/extraction_rule_initial_pass.csv, replies_not_graded_under_primary_rule | `scripts/ext/fb7_extraction_rule.py:162` | supplement, part S5.2 (the four replies of one model under the standard prompt) |

## Failures of an analysis tool

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| Flake8: no result for a program | Code measure of the tool | A program that Flake8 could not process has no style value | analyzed 99,166, parse failure 1,132, tool failure 4, missing 0; among the 64,246 passing programs not analyzed: 0 | reports/r3_fb5/tool_status.csv, column flake8_status | `scripts/ext/fb5_tools.py:98` | supplement, tab:toolacc |
| Radon, line counts: no result for a program | Code measure of the tool | A program that Radon could not tokenize has no line counts | analyzed 99,970, parse failure 332, tool failure 0, missing 0; among the 64,246 passing programs not analyzed: 0 | reports/r3_fb5/tool_status.csv, column radon_raw_status | `scripts/ext/fb5_tools.py:98` | supplement, tab:toolacc |
| Radon, complexity: no result for a program | Code measure of the tool | A program without a function or a class has no complexity value (state missing). A parse failure gives no value | analyzed 98,727, parse failure 1,132, tool failure 0, missing 443; among the 64,246 passing programs not analyzed: 0 | reports/r3_fb5/tool_status.csv, column radon_cc_status | `scripts/ext/fb5_tools.py:98` | supplement, tab:toolacc |
| Bandit: no result for a program | Code measure of the tool | A program that Bandit did not analyze has no Bandit value. It is not counted as a program without findings | analyzed 99,170, parse failure 1,132, tool failure 0, missing 0; among the 64,246 passing programs not analyzed: 0 | reports/r3_fb5/tool_status.csv, column bandit_status | `scripts/ext/fb5_tools.py:98` | supplement, tab:toolacc |
| Semgrep: no result for a program | Code measure of the tool | A file that Semgrep parsed in part keeps the state parse failure. Findings on a file that Python cannot parse do not enter a rate | analyzed 99,286, parse failure 1,016, tool failure 0, missing 0; among the 64,246 passing programs not analyzed: 0 | reports/r3_fb5/tool_status.csv, column semgrep_status | `scripts/ext/fb5_tools.py:98` | supplement, tab:toolacc |

## Two gradings that differ

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| Final program whose two gradings on the hidden tests differ | Pass rate | The first grading is used | 8 of 100,302 programs | reports/r3/r3_cells.csv, final_hidden_pass != final_hidden_pass_regrade | `scripts/ext/r3_stats.py:315` | sec:grading; tab:deviations; supplement, part S4.4; supplement, tab:deviationsfull; supplement, tab:runrecord |

## Tied ranks

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| Models with the same number of passed cells | Rank columns of the ranking table and of the table of the other benchmarks | Ranks are computed on whole pass counts. Tied models share the lower rank number (method min) | tied models beyond the first among the 19 panel models: all tasks 0, v1 1, v2 1; in the rank columns of the other benchmarks: CodeAssay 0, HumanEval+ 4, MBPP+ 0 | reports/r3/r3_cells.csv (panel, standard prompt); reports/r3/xb_models.csv | `scripts/ext/xb_stats.py:135` | not printed (rule: sec:rq42) |
| Bootstrap draw in which two models share the first place | Share of draws in which a model is first | The draw is counted as a tie and credited to no model | 17 of 2,000 draws | reports/r3_fb5/correctness_c1_first_place_ties_summary.csv, row 1 | `scripts/ext/fb5_correctness.py:281` | supplement, part S5.1 (as 0.9% of the 2,000 resamples) |
| Bootstrap draw with tied models | Rank intervals | Ranks of a draw are computed with the method min on whole pass counts | see the row above | `reports/r3_fb5/correctness_c1_first_place_ties.csv` | `scripts/ext/fb3_stats_c21.py:460` | not printed |
| Tied models in a rank correlation | Kendall tau | The variant tau-b is used, which corrects for ties, on whole pass counts | ties as in the first row of this group (0, 1, 1) | reports/r3_fb5/instrument_values.csv, keys c19_ties_* | `scripts/ext/fb3_stats_common.py:135` | not printed (rule: sec:analysis; supplement, part S4.6) |
| Pairs of values with a difference of zero | Wilcoxon signed-rank tests of the code measures | Post hoc tests leave zero differences out. The tests between the prompts keep them in the ranking (Pratt) | see reports/r3_fb5/quality_posthoc_summary.csv and quality_prompt_models.csv | `reports/r3_fb5/quality_posthoc_summary.csv` | `scripts/ext/fb5_quality.py:101` | not printed (rule: supplement, part S4.6) |

## Undefined indices

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| Task with the same outcome in every cell of the panel | Discrimination index of a task | Undefined. The task is left out of the median and the mean of the index and is reported apart | 52 v1 tasks and 10 v2 tasks | reports/r3/r3_items.csv, discrimination empty | `scripts/ext/r3_stats.py:564` | sec:rq41; supplement, part S5.4 |
| Configuration whose expected agreement is 1 | Fleiss kappa over the five repetitions | Undefined, written as nan | 0 of 52 configurations | reports/r3/r3_reliability.csv, fleiss_kappa empty or nan | `scripts/ext/r3_stats.py:130` | not printed |
| Program without a function or a class | Mean cyclomatic complexity | No value | 443 programs | reports/r3_fb5/tool_status.csv, radon_cc_status = missing | `scripts/ext/fb5_tools.py:307` | supplement, tab:toolacc |
| Model and task without a passing program | Style, complexity and length per model | No value for this model and task. The comparison of the models uses the tasks that every panel model passes | 52 tasks passed by every panel model in all five repetitions, 77 passed by every panel model at least once | reports/r3/r3_cells.csv (panel, standard prompt) | `scripts/ext/fb5_quality.py:149` | sec:rq12; supplement, part S4.7; supplement, part S5.1; supplement, tab:permodel |

## Statistics computed on a subset

| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |
|---|---|---|---|---|---|---|
| Programs that fail the hidden tests | Style, complexity and length | Left out. One value per model, prompt and task, as the mean over the passing repetitions | 64,246 passing programs of 100,302 (43,955 of the panel) | reports/r3_fb5/tool_status.csv, final_hidden_pass = 1 | `scripts/ext/fb5_quality.py:134` | sec:rq11 (the count of the panel); supplement, part S5.1 (the count of the panel) |
| Tasks that not every panel model passes | Comparison of the models on the code measures | Left out | 52 of 386 tasks are used, all of them v1 tasks: 52 | reports/r3/r3_cells.csv (panel, standard prompt) | `scripts/ext/fb5_quality.py:149` | sec:rq12; supplement, part S5.1; supplement, tab:permodel |
| v2 tasks | Rerun of the conference models | Left out. The comparison uses the published tasks, which the conference run covers | 185 of 386 tasks, 7 models | reports/r3/r3_cells.csv, arm = bridge, task_set = v1 | `scripts/ext/r3_stats.py:249` | sec:rq32; tab:bridge; supplement, fig:bridge |
| Failing public tests outside the sample | Shares of the classes of failing public tests | Estimated from a sample. The tests with the most cells are all taken, the others are drawn with at most two per task, and each test is weighted by the inverse of its chance of selection | 80 of 439 tests (heavy 30, random 50) | reports/r3_fb3/pubfail_tests.csv, pubfail_classes.csv; weights in reports/r3_fb6/pubfail_inclusion_tests.csv | `scripts/ext/fb3_pubfail.py:269` | tab:assess; sec:analysis; sec:rq11; supplement, part S4.6; supplement, part S5.1 |
| Programs outside the serial second grading | Agreement of two gradings under serial conditions | All programs of a combination with mixed outcomes, and a random sample of the others | 18,982 programs: block 1 13,982, block 2 5,000 | `reports/r3_fb3/regrade_idle_results.csv` | `scripts/ext/fb3_regrade_idle.py:113` | sec:grading; tab:deviations; sec:threats; supplement, part S4.4 (with the two blocks); supplement, part S4.7; supplement, tab:deviationsfull |
| Programs that fail or hold no code | Counts of input checks under the two prompts | Left out | 71,884 programs of the panel are used | reports/r3_fb5/validation_programs.csv, rows | `scripts/ext/fb5_validation.py:63` | not printed (rule: supplement, part S4.6) |
| Pairs of configuration and task that hold a cell whose initial program is a replacement after a restart | States of the initial and the final programs over the five repetitions | Kept. The counts without these pairs are reported beside the counts of all pairs | 428 of 20,072 pairs | reports/r3_fb7/transitions_pooled.csv, row of the pairs that hold a restarted cell, task set all | `scripts/ext/fb7_transitions.py:188` | sec:rq31 (the 20,072 pairs); supplement, part S5.3 |
| Tasks outside a random subset of the combined set | Pairs of models separated at an equal number of tasks | Left out of the subset. The mean and the middle 95% of the counts over the subsets are reported | 1,000 subsets of 185 of the 386 tasks, drawn without replacement | reports/r3_fb7/matched_count_summary.csv, row combined, simple random | `scripts/ext/fb7_matched_count.py:95` | sec:rq41; supplement, part S4.6; supplement, part S5.4 |
| The one graded run of the model that was removed from the panel | All statistics | In no statistic. Its count is stated once | 202 of 386 tasks passed | reports/r3_fb6/audit_sources_tables.csv, keys removed.* | `scripts/ext/fb6_audit_tables.py:64` | supplement, part S4.2 |

## Identities that the script checks

- Cells: 100,360 = 100,302 with a final program + 58 without.
- Programs: 100,302 = 99,170 that parse + 1,132 that do not parse.
- Programs that parse: 99,170 = 98,761 that hold code + 409 that hold no code.
- Programs by content: 100,302 = 99,841 code + 397 path + 64 text.
- For each of the five tool columns: programs = analyzed + parse failure + tool failure + missing.
- The cell table, the tool table and the counts from the run records give the same numbers of cells, programs, cells without a program, cells with a second call, and programs with two differing gradings.
- The ties among the 19 pass counts equal the stored values of `instrument_values.csv`.

The script stops without writing if one of them fails.
