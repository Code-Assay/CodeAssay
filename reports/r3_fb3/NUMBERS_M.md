# Numbers from `scripts/ext/fb3_mutation.py` (letter M)

One row per number that the manuscript may quote. "Preliminary" is the value in the evidence reports A and B or in the present manuscript.

| Item | Quantity | Value | Unit | Sample | Output file and place | Preliminary | Note |
|---|---|---|---|---|---|---|---|
| 9 | Killed, hidden suites | 9,187 | mutants | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 hidden, column killed | 9,187 |  |
| 9 | Time limit, hidden suites | 154 | mutants | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 hidden, column time_limit | 154 |  |
| 9 | Suspicious, hidden suites | 34 | mutants | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 hidden, column suspicious | 34 |  |
| 9 | Survived, hidden suites | 2,596 | mutants | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 hidden, column survived | 2,596 |  |
| 9 | Reported score, hidden suites | 0.780 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 hidden, column score_reported | 0.780 |  |
| 9 | Score with time limits counted as undetected, hidden suites | 0.767 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 hidden, column score_time_limit_undetected | 0.767 |  |
| 9 | Score with suspicious mutants counted as detected, hidden suites | 0.783 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 hidden, column score_suspicious_detected | 0.783 |  |
| 9 | Score with suspicious mutants and known import failures counted as detected, hidden suites | 0.786 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 hidden, column score_suspicious_and_import_failures_detected | not given as one value (0.7827 and 0.8829 for import failures alone) | The specification defines this variant with both kinds together. |
| 9 | Known import failures among stored survivors, hidden suites (a minimum) | 29 | mutants | 2,561 distinct stored survivors of the final run, v2 tasks | mutation_import_check.csv, column import_status | 28 | Differs from preliminary check B, which left 46 diffs unchecked. |
| 9 | Stored survivors whose test command ends with an exit code other than 0 and 1, hidden suites (a minimum) | 33 | mutants | 2,561 distinct stored survivors of the final run, v2 tasks | mutation_import_check.csv, columns rc_tests_hidden and rc_tests |  | Addition, see DEPARTURES.md. One rerun. |
| 9 | Score with suspicious mutants and all such survivors counted as detected, hidden suites | 0.786 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 hidden, column score_suspicious_and_all_exit_code_problems_detected |  | Addition, see DEPARTURES.md. |
| 9 | Stored survivors that fail a test on rerun, hidden suites | 14 | mutants | 2,515 stored survivors of the hidden suites, v2 tasks | mutation_import_check.csv, column rc_tests_hidden |  | Not in the reports. Cause not found. One rerun, repeated once. |
| 9 | Tasks with a time limit, hidden suites | 36 | tasks | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation.md, section 1.1 | 36 |  |
| 9 | Killed, full suites | 10,373 | mutants | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 full, column killed | 10,373 |  |
| 9 | Time limit, full suites | 168 | mutants | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 full, column time_limit | 168 |  |
| 9 | Suspicious, full suites | 22 | mutants | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 full, column suspicious | 22 |  |
| 9 | Survived, full suites | 1,408 | mutants | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 full, column survived | 1,408 |  |
| 9 | Reported score, full suites | 0.881 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 full, column score_reported | 0.881 |  |
| 9 | Score with time limits counted as undetected, full suites | 0.867 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 full, column score_time_limit_undetected | 0.867 |  |
| 9 | Score with suspicious mutants counted as detected, full suites | 0.882 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 full, column score_suspicious_detected | 0.882 |  |
| 9 | Score with suspicious mutants and known import failures counted as detected, full suites | 0.885 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 full, column score_suspicious_and_import_failures_detected | not given as one value (0.7827 and 0.8829 for import failures alone) | The specification defines this variant with both kinds together. |
| 9 | Known import failures among stored survivors, full suites (a minimum) | 29 | mutants | 2,561 distinct stored survivors of the final run, v2 tasks | mutation_import_check.csv, column import_status | 28 | Differs from preliminary check B, which left 46 diffs unchecked. |
| 9 | Stored survivors whose test command ends with an exit code other than 0 and 1, full suites (a minimum) | 33 | mutants | 2,561 distinct stored survivors of the final run, v2 tasks | mutation_import_check.csv, columns rc_tests_hidden and rc_tests |  | Addition, see DEPARTURES.md. One rerun. |
| 9 | Score with suspicious mutants and all such survivors counted as detected, full suites | 0.885 | share | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation_scores.csv, row v2 full, column score_suspicious_and_all_exit_code_problems_detected |  | Addition, see DEPARTURES.md. |
| 9 | Stored survivors that fail a test on rerun, full suites | 9 | mutants | 1,407 stored survivors of the full suites, v2 tasks | mutation_import_check.csv, column rc_tests |  | Not in the reports. Cause not found. One rerun, repeated once. |
| 9 | Tasks with a time limit, full suites | 38 | tasks | 201 v2 tasks, final mutation run, 11,971 mutants per suite | mutation.md, section 1.1 | 38 |  |
| 9 | v1 reported score, hidden suites | 0.748 | share | 185 v1 tasks, stored conference mutation results, 4,008 mutants per suite | mutation_scores.csv, row v1 hidden, column score_reported | 0.748 |  |
| 9 | v1 score with time limits counted as undetected, hidden suites | 0.736 | share | 185 v1 tasks, stored conference mutation results, 4,008 mutants per suite | mutation_scores.csv, row v1 hidden, column score_time_limit_undetected | 0.736 |  |
| 9 | v1 score with suspicious mutants counted as detected, hidden suites | 0.758 | share | 185 v1 tasks, stored conference mutation results, 4,008 mutants per suite | mutation_scores.csv, row v1 hidden, column score_suspicious_detected |  | No survivor diffs are stored for v1, so import failures are not known. |
| 9 | v1 time limit and suspicious, hidden suites | 48 and 40 | mutants | 185 v1 tasks, stored conference mutation results, 4,008 mutants per suite | mutation_scores.csv, row v1 hidden | 48 and 40 |  |
| 9 | v1 reported score, full suites | 0.826 | share | 185 v1 tasks, stored conference mutation results, 4,008 mutants per suite | mutation_scores.csv, row v1 full, column score_reported | 0.826 |  |
| 9 | v1 score with time limits counted as undetected, full suites | 0.812 | share | 185 v1 tasks, stored conference mutation results, 4,008 mutants per suite | mutation_scores.csv, row v1 full, column score_time_limit_undetected | 0.812 |  |
| 9 | v1 score with suspicious mutants counted as detected, full suites | 0.829 | share | 185 v1 tasks, stored conference mutation results, 4,008 mutants per suite | mutation_scores.csv, row v1 full, column score_suspicious_detected |  | No survivor diffs are stored for v1, so import failures are not known. |
| 9 | v1 time limit and suspicious, full suites | 55 and 13 | mutants | 185 v1 tasks, stored conference mutation results, 4,008 mutants per suite | mutation_scores.csv, row v1 full | 55 and 13 |  |
| 9 | Time limit of the tool | 10 times the baseline run time of the suite | rule | mutmut 2.5.1 | mutation.md, section 1.3 (.venv/lib/python3.12/site-packages/mutmut/__init__.py line 865) | same |  |
| 9 | Suspicious: a test failed and the run took more than 2 times the baseline | 2 times the baseline | rule | mutmut 2.5.1 | mutation.md, section 1.4 (.venv/lib/python3.12/site-packages/mutmut/__init__.py lines 803 to 806) | same |  |
| 9 | Construction-stage survivors detected on direct run | 133 | mutants | 199 tasks listed in reports/v2/survivors.md, full suites | mutation.md, section 1.6 | 133 |  |
| 9 | Of the 133, exit code 2 (failure at import) on rerun | 31 | mutants | rerun of the stored construction-stage diffs on the frozen files | mutation_construction_rerun.csv, column pytest_rc | not recorded | Execution today, not a stored result. |
| 9 | Of the 133, exit code 1 (a test fails) on rerun | 101 | mutants | same | mutation_construction_rerun.csv, column pytest_rc | not recorded | Execution today, not a stored result. |
| 9 | Of those with exit code 1, not a survivor of the final run | 99 | mutants | same | mutation_construction_rerun.csv, last column | not recorded |  |
| 8 | String-only survivors, hidden suites | 1,252 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row hidden all | 1,252 |  |
| 8 | Inside a raise statement, hidden suites | 774 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row hidden all, column inside_raise_statement | 774 |  |
| 8 | Outside a raise statement, hidden suites | 478 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row hidden all, column outside_raise_statement; list in mutation_string_nonraise_hidden.csv | 478 |  |
| 8 | Of these, in an exception constructor outside raise, hidden suites | 1 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row hidden all |  |  |
| 8 | Outside a raise statement and outside an exception constructor, hidden suites | 477 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row hidden all, column elsewhere |  |  |
| 8 | Tasks with a string-only survivor outside a raise statement, hidden suites | 119 | tasks | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row hidden all | 119 |  |
| 8 | String-only survivors, full suites | 1,017 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row full all | 1,017 |  |
| 8 | Inside a raise statement, full suites | 783 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row full all, column inside_raise_statement | 783 |  |
| 8 | Outside a raise statement, full suites | 234 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row full all, column outside_raise_statement; list in mutation_string_nonraise_full.csv | 234 |  |
| 8 | Of these, in an exception constructor outside raise, full suites | 1 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row full all |  |  |
| 8 | Outside a raise statement and outside an exception constructor, full suites | 233 | mutants | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row full all, column elsewhere |  |  |
| 8 | Tasks with a string-only survivor outside a raise statement, full suites | 80 | tasks | string-only survivors with a stored diff, final run, 201 v2 tasks | mutation_string_position.csv, row full all | 80 |  |
| 10 | Sampling frame | 1,263 | mutants | code-class survivors of the hidden suites with a stored diff, final run, v2 tasks | mutation_sample_strata.csv, row all | 1,263 |  |
| 10 | Tasks in the frame | 189 | tasks | code-class survivors of the hidden suites with a stored diff, final run, v2 tasks | mutation.md, section 3.1 | 189 |  |
| 10 | Hidden-suite survivors without a stored diff | 81 | mutants | survivors of the hidden suites, v2 tasks | mutation.md, section 3.1 | 81 |  |
| 10 | String-only survivors of the hidden suites, outside the frame | 1,252 | mutants | survivors of the hidden suites with a stored diff | mutation.md, section 3.1 | 1,252 |  |
| 10 | Share that changes stated behavior | 76 of 100 (76.0) | percent | stratified sample of 100 from the frame | mutation_sample_strata.csv | 76 |  |
| 10 | Weighted estimate | 76.0 | percent | same | mutation.md, section 3.2 | 76.0 |  |
| 10 | Design-based 95% interval with finite-population correction, Wilson form | 67 to 83 | percent | same | mutation.md, section 3.2 | 67 to 83 |  |
| 10 | Design-based 95% interval with finite-population correction, normal form | 68 to 84 | percent | same | mutation.md, section 3.2 | 68 to 84 |  |
| 10 | Tasks in the sample | 68 | tasks | same | mutation.md, section 3.2 | 68 |  |
| 10 | Task bootstrap 95% interval | 67 to 85 | percent | same, 20,000 draws, seed 20261119 | mutation.md, section 3.2 | 67 to 85 |  |
| 10 | Check subsample | 40 (24 not stated behavior, 16 random of 76) | mutants | sample of 100, seed 20261123 | mutation_sample_check40.csv | 40 |  |
| 3 | Tasks changed between the rated and the frozen version | 134 | tasks | 201 kept v2 tasks, baseline rated version d67eea10 | mutation.md, section 4.1 | 134 |  |
| 3 | Description, solution, tests changed, all three, unchanged | 119, 103, 129, 96, 67 | tasks | 201 kept v2 tasks, baseline rated version d67eea10 | mutation.md, section 4.1 | 119, 103, 129, 96, 67 |  |
| 3 | Tasks whose hidden suite differs between the three pilot copies | 57 | tasks | 201 kept v2 tasks, baseline pilot copies | mutation_version_facts.csv, column pilot_hidden_suite_identical_across_three_models | 57 |  |
| 3 | The same over the drafted tasks | 59 | tasks | 215 drafted v2 tasks | mutation_version_facts.csv | 59 |  |
| 3 | Unchanged tasks whose pilot hidden suite differs from the frozen one for at least one model | 17 | tasks | 67 tasks unchanged since the rated version | mutation.md, section 4.3 | 17 |  |
| 3 | Kept tasks whose frozen hidden suite differs from at least one pilot copy | 128 | tasks | 201 kept v2 tasks | mutation.md, section 4.2 | 128 |  |
| 3 | Pilot hidden suite differs from the rated version, per model | 32, 39, 18 | tasks | 201 kept v2 tasks, DeepSeek, Mistral, Qwen | mutation.md, section 4.2 | 32, 39, 18 |  |
