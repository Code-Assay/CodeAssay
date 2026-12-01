# Item 7. Programs that pass the hidden suite and fail the public suite

Written by `scripts/ext/fb3_pubfail.py report` from `pubfail_runs.csv`, `pubfail_classes.csv` and the stored grades. Specification: `SPEC_added_analyses.md`, sections 6 and 11. Added after the primary analysis. Departures from the specification are listed at the end.


## 1. Rerun of the public suites

The stored grades of the 19 panel models (both prompts, five repetitions) hold 2,699 cells whose final program passes the hidden suite and fails the public suite. They hold 2,108 distinct programs (task and content hash) on 217 tasks. The complete public suite of the task was run 3 times on each program, each run in a fresh directory outside the repository, with a 180 second limit, `PYTHONHASHSEED=0`, no cache plugin, and an environment that holds only `PATH`, `HOME`, `LANG`, `PYTHONHASHSEED` and `TMPDIR`. The staging is the one of the grading (`run_suite` in `scripts/ext/r3_run.py`). The grading passed the whole environment and used the default temporary directory. Runs are in `pubfail_runs.csv`, tests in `pubfail_tests.csv`.

| Task set | Cells | Distinct programs | Programs failing in all 3 runs | Programs failing in some runs | Programs failing in no run | Cells of programs failing in all 3 runs | Cells, some runs | Cells, no run |
|---|---|---|---|---|---|---|---|---|
| All | 2,699 | 2,108 | 2,107 (100.0%) | 0 | 1 | 2,698 (100.0%) | 0 | 1 |
| Published tasks (185) | 892 | 546 | 545 (99.8%) | 0 | 1 | 891 (99.9%) | 0 | 1 |
| New tasks (201) | 1,807 | 1,562 | 1,562 (100.0%) | 0 | 0 | 1,807 (100.0%) | 0 | 0 |

Runs: 6,324. Exit codes: 0 in 3 runs, 1 in 6,172 runs, limit in 149 runs. Runs at the time limit: 149. Runs with a collection error: 0. Runs that failed without a recorded test outcome: 0.

Runs at the time limit by task. A test that was running when the limit was reached counts as failing in that run.

| Task | Set | Programs with a run at the limit | Their cells | Runs at the limit | Programs at the limit in all 3 runs | Test running at the limit (runs) |
|---|---|---|---|---|---|---|
| task089 | v1 | 2 | 5 | 6 | 2 | test_wrong_exception_propagates (6) |
| task092 | v1 | 25 | 55 | 75 | 25 | test_recursion_does_not_deadlock (75) |
| task130 | v1 | 3 | 7 | 9 | 3 | test_concurrent_writers_no_lost_updates (9) |
| task175 | v1 | 1 | 3 | 3 | 1 | test_await_times_out_while_count_positive (3) |
| task179 | v1 | 1 | 1 | 3 | 1 | test_unknown_account_raises_keyerror (3) |
| task263 | v2 | 1 | 1 | 3 | 1 | test_wait_for_times_out_and_zero_timeout_checks_once (3) |
| task265 | v2 | 12 | 12 | 36 | 12 | test_close_wakes_waiters_and_discards_a_resource_created_during_close (36) |
| task297 | v2 | 4 | 4 | 11 | 3 | test_large_index_is_fast (11) |
| task388 | v2 | 1 | 1 | 3 | 1 | test_source_exception_propagates (3) |

Unstable cases. Programs that pass the public suite in all 3 runs although the stored grade is a public failure: 1. Programs that fail in some runs only: 0. They are listed below. A program of the first kind has no repeated failing test and is not covered by the classification of step 2.

| Task | Set | Program | Cells | Fails in runs | Failing tests (runs) | Runs at the limit |
|---|---|---|---|---|---|---|
| task06 | v1 | e840ea5b149ddfde | 1 | none | none | 0 |

Cells covered. 2,698 of the 2,699 cells (100.0%) belong to a program with at least one test that fails in all 3 runs (2,107 programs). Cells of programs whose failures did not repeat in all runs: 0. Cells of programs that failed in no run: 1.

Repeated failing tests per program: 1 test in 1,651 programs (2,097 cells), 2 tests in 326 programs (431 cells), 3 tests in 49 programs (60 cells), 4 tests in 53 programs (63 cells), 5 tests in 24 programs (43 cells), 6 tests in 3 programs (3 cells), 7 tests in 1 program (1 cell).

| Task set | Distinct tests that fail in all runs of at least one program | Tasks | Tests that fail only in some runs | Pairs of cell and repeated failing test | Covered cells |
|---|---|---|---|---|---|
| All | 439 | 216 | 0 | 3,631 | 2,698 |
| Published tasks (185) | 107 | 71 | 0 | 1,001 | 891 |
| New tasks (201) | 332 | 145 | 0 | 2,630 | 1,807 |

Concentration. The 30 tests with the most cells (ties broken by task and test name) fail in all runs in 1,001 cells, which is 37.1% of the 2,699 cells and 37.1% of the covered cells. With each cell split evenly over its repeated failing tests their share is 937.6 cells (34.8% of the covered cells). The 30 tests lie on 23 tasks, 12 on published and 18 on new tasks. The test at rank 30 has 30 cells.

| Rank | Task | Set | Test | Programs | Cells | Cell share |
|---|---|---|---|---|---|---|
| 1 | task339 | v2 | test_absolute_and_relative_tolerance_boundaries | 76 | 93 | 24.8 |
| 2 | task339 | v2 | test_close_tolerance_defaults_and_validation | 76 | 93 | 24.8 |
| 3 | task339 | v2 | test_assert_close_message_lines | 63 | 80 | 18.3 |
| 4 | task339 | v2 | test_ints_accepted_by_assert_close | 63 | 80 | 18.3 |
| 5 | task125 | v1 | test_bool_steps_raises | 28 | 69 | 69.0 |
| 6 | task092 | v1 | test_recursion_does_not_deadlock | 25 | 55 | 55.0 |
| 7 | task274 | v2 | test_diff_treats_list_and_tuple_values_alike | 54 | 55 | 53.5 |
| 8 | task309 | v2 | test_negative_or_bool_max_distance_raises | 29 | 50 | 50.0 |
| 9 | task305 | v2 | test_invalid_width_and_words | 33 | 48 | 47.5 |
| 10 | task181 | v1 | test_total_area_returns_float | 28 | 47 | 35.0 |
| 11 | task394 | v2 | test_nan_ttl_is_rejected_and_a_non_suspending_loader_gives_hits | 38 | 45 | 26.2 |
| 12 | task278 | v2 | test_bool_value_raises_type_error | 25 | 44 | 32.5 |
| 13 | task413 | v2 | test_percentile_extremes_do_not_overflow_or_produce_nan | 35 | 42 | 30.5 |
| 14 | task394 | v2 | test_waiter_cancellation_does_not_break_the_shared_load | 34 | 41 | 20.7 |
| 15 | task140 | v1 | test_tiebreak_smallest_start_with_leading_zeros | 20 | 38 | 38.0 |
| 16 | task161 | v1 | test_type_errors | 24 | 38 | 38.0 |
| 17 | task277 | v2 | test_truncated_archive_raises_archive_error | 34 | 36 | 29.5 |
| 18 | task12 | v1 | test_known_tree_exact_digest | 30 | 34 | 33.5 |
| 19 | task059 | v1 | test_n_zero | 26 | 34 | 33.5 |
| 20 | task183 | v1 | test_malformed_name_raises | 20 | 34 | 34.0 |
| 21 | task052 | v1 | test_duplicate_words_not_self_paired | 19 | 33 | 33.0 |
| 22 | task160 | v1 | test_type_errors | 25 | 33 | 28.7 |
| 23 | task229 | v2 | test_abort_inside_caller_transaction_leaves_transaction_open | 33 | 33 | 33.0 |
| 24 | task365 | v2 | test_comments_blank_lines_and_export_prefix | 33 | 33 | 31.0 |
| 25 | task339 | v2 | test_assert_close_errors | 18 | 32 | 6.3 |
| 26 | task181 | v1 | test_invalid_dimensions | 16 | 31 | 19.0 |
| 27 | task186 | v1 | test_nested_function_measured_separately | 24 | 31 | 28.0 |
| 28 | task348 | v2 | test_bool_ttl_is_rejected_and_writes_nothing | 15 | 30 | 10.7 |
| 29 | task348 | v2 | test_ttl_and_value_validation | 15 | 30 | 10.7 |
| 30 | task383 | v2 | test_invalid_lastmod_and_changefreq_raise_value_error | 28 | 30 | 24.5 |

## 2. Classification of failing public tests

Unit: a public test function that fails in all 3 runs of at least one program (439 tests). Sample: the 30 tests with the most cells (heavy stratum, all taken) and 50 of the other 409 tests (random stratum). Rule of the random stratum: the other tests are sorted by task and test name, shuffled with `random.Random(20261123)`, and taken in that order; a test is skipped when 2 tests of its task are already taken; the draw stops at 50. The strata were not split by task set before the draw. The codebook is `pubfail_codebook.md`, the classes with their evidence are in `pubfail_classes.csv`.

Classes. A: the program breaks a rule that the description states and that no hidden test checks. B: the program breaks a stated rule that a hidden test also checks, in a way that the program passes. C: the public test checks something that the description does not state. D: the test is unstable or depends on the environment or the time limit.

| Stratum | Task set | Tests | A | B | C | D | Cells of the tests | Cells in A | Cells in B | Cells in C | Cells in D |
|---|---|---|---|---|---|---|---|---|---|---|---|
| heavy | all | 30 | 25 | 2 | 3 | 0 | 1,372 | 1129 | 107 | 136 | 0 |
| heavy | published | 12 | 10 | 2 | 0 | 0 | 477 | 370 | 107 | 0 | 0 |
| heavy | new | 18 | 15 | 0 | 3 | 0 | 895 | 759 | 0 | 136 | 0 |
| random | all | 50 | 37 | 10 | 3 | 0 | 275 | 194 | 55 | 26 | 0 |
| random | published | 12 | 7 | 5 | 0 | 0 | 77 | 58 | 19 | 0 | 0 |
| random | new | 38 | 30 | 5 | 3 | 0 | 198 | 136 | 36 | 26 | 0 |

Basis of the classes: executed 80.

Estimate for all failing tests, weighted by cells. Each covered cell is split evenly over its repeated failing tests, so the shares refer to the covered cells. The heavy stratum is observed in full. In the random stratum the sampled tests of a task stand for all tests of that task outside the heavy stratum, and the sampled tasks stand for all tasks (ratio estimator). The interval is a percentile interval (2.5 and 97.5) over 5,000 draws of the sampled tasks with replacement, seed 20261123 for all tasks, 20261124 for the published and 20261125 for the new tasks. The heavy stratum is held fixed. The interval does not cover errors of the classification.

| Task set | Covered cells | In the heavy stratum | Tests read (heavy, random) | Tasks in the random sample | A % | A or B % | B % | C % | D % |
|---|---|---|---|---|---|---|---|---|---|
| All | 2,698 | 938 (34.8%) | 30, 50 of 409 | 46 | 77.3 (68.1 to 84.5) | 90.5 (84.4 to 95.1) | 13.2 (7.6 to 20.8) | 9.5 (4.9 to 15.6) | 0.0 (0.0 to 0.0) |
| Published tasks | 891 | 445 (49.9%) | 12, 12 of 95 | 11 | 74.8 (58.9 to 84.4) | 100.0 (100.0 to 100.0) | 25.2 (15.6 to 41.1) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| New tasks | 1,807 | 493 (27.3%) | 18, 38 of 314 | 35 | 78.1 (66.0 to 87.0) | 86.5 (78.0 to 92.7) | 8.4 (2.0 to 17.6) | 13.5 (7.3 to 22.0) | 0.0 (0.0 to 0.0) |

Where a class has no test in the sample of a task set, the bootstrap gives the same value in every draw and the interval is a single point. This is a limit of the method and does not show that the share is zero. No test of class D is in the sample. With none in 50 random tests, the one-sided 95% upper limit for the share of such tests among the tests outside the heavy stratum is 5.8% (exact binomial, counted in tests and not in cells, without regard to the limit of two tests per task). The estimate for the published tasks rests on few random tests and few tasks, as the table shows, and its interval should be read with that in mind.

The same estimate with pairs of cell and failing test as the weight (a cell with two failing tests counts twice), and the plain weighted share of the random sample without the expansion per task:

| Task set | Weight | A % | A or B % | B % | C % | D % |
|---|---|---|---|---|---|---|
| All | pairs of cell and test | 80.9 (72.3 to 87.3) | 92.5 (87.3 to 96.3) | 11.6 (6.4 to 18.8) | 7.5 (3.7 to 12.7) | 0.0 (0.0 to 0.0) |
| All | split cells, no expansion per task | 70.9 | 88.1 | 17.2 | 11.9 | 0.0 |
| Published tasks | pairs of cell and test | 72.2 (55.2 to 84.7) | 100.0 (100.0 to 100.0) | 27.8 (15.3 to 44.8) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| Published tasks | split cells, no expansion per task | 77.8 | 100.0 | 22.2 | 0.0 | 0.0 |
| New tasks | pairs of cell and test | 83.1 (73.0 to 90.3) | 90.1 (83.5 to 94.8) | 7.0 (1.7 to 14.9) | 9.9 (5.2 to 16.5) | 0.0 (0.0 to 0.0) |
| New tasks | split cells, no expansion per task | 66.6 | 81.3 | 14.8 | 18.7 | 0.0 |

Tests with a recorded doubt. For 12 of the 80 tests the reader recorded a doubt between two classes. The codebook resolves a doubt between A and B as B and a doubt between a stated rule and C as C. The column `class_if_doubt_resolved_other_way` of `pubfail_classes.csv` holds the other class. The next table gives the shares when every doubt is resolved the other way, and the shares when only the doubts between C and a stated rule, or only the doubts with class D, are resolved the other way. Point estimates, split cells, all tasks.

| Task | Test | Stratum | Cells | Class | Other class |
|---|---|---|---|---|---|
| task274 | test_diff_treats_list_and_tuple_values_alike | heavy | 55 | C | A |
| task305 | test_invalid_width_and_words | heavy | 48 | C | A |
| task140 | test_tiebreak_smallest_start_with_leading_zeros | heavy | 38 | B | A |
| task12 | test_known_tree_exact_digest | heavy | 34 | A | C |
| task177 | test_peak_concurrency_never_exceeds_capacity | random | 2 | B | D |
| task328 | test_subscription_ids_increase_from_one | random | 1 | A | C |
| task356 | test_keys_sorted_across_shards_and_counts_shape | random | 9 | C | A |
| task402 | test_line_format_is_sorted_json_with_ts | random | 1 | A | C |
| task355 | test_default_batch_is_ten_and_batch_one_is_allowed | random | 10 | C | A |
| task188 | test_method_with_unannotated_second_param | random | 2 | B | A |
| task132 | test_order_with_variable_work | random | 7 | B | D |
| task371 | test_parse_is_case_insensitive_and_trims | random | 3 | B | A |

| Classes | A % | A or B % | B % | C % | D % |
|---|---|---|---|---|---|
| As classified | 77.3 | 90.5 | 13.2 | 9.5 | 0.0 |
| Every doubt the other way | 81.4 | 90.5 | 9.1 | 8.3 | 1.2 |
| Doubts between C and a stated rule the other way | 78.5 | 91.7 | 13.2 | 8.3 | 0.0 |
| Doubts with class D the other way | 77.3 | 89.3 | 11.9 | 9.5 | 1.2 |

In terms of all 2,699 cells. The covered cells are 2,698 of 2,699 (100.0%). Multiplied by this coverage, the estimated share of all cells is 77.3% in class A, 90.5% in A or B, 9.5% in C and 0.0% in D. The cells that are not covered (1) belong to programs without a test that fails in all runs (section 1). They are not part of the shares above.

Check by an author. `pubfail_check40.csv` holds 40 of the 80 classified tests with the source of the test and an empty column `checker_class`: the 6 tests of classes C and D and 34 of the other tests drawn at random (`random.Random(20261133)`), in shuffled order. The classes are in `pubfail_check40_key.csv`. The check has not been done.

## 3. Examples per class

All examples are rows of `pubfail_classes.csv`. The count of cells is the number of cells in which the test fails in all three runs.

Class A, stated rule without a hidden test.

- task092, `test_recursion_does_not_deadlock`, 55 cells. The description says that the wrapped function runs once per argument set "even when fn is recursive (it must not deadlock)". The 25 programs do not return from a memoized recursive function. All 75 runs ended at the 180 second limit. No hidden test uses a recursive function.
- task339, four tests of `assert_close`, 93 cells for the two largest. The description gives the signature `assert_close(a, b, rel=1e-9, abs=0.0)` and the error to raise. In 61 of the 76 programs the parameter `abs` hides the built-in function that the program then calls, so the call raises TypeError. No hidden test calls `assert_close`.
- task059, `test_n_zero`, 34 cells. "tail(path, n) returns the last n lines of a file as a list". For n = 0 the 26 programs return the whole file. The hidden tests use n = 3, n = 10 and n = -1.

Class B, stated rule with a weaker hidden test.

- task125, `test_bool_steps_raises`, 69 cells. "a non-integer (for example 1.5, or a bool) or a negative value raises ValueError". The programs accept `True`. The hidden test of this rule passes 1.5 only.
- task140, `test_tiebreak_smallest_start_with_leading_zeros`, 38 cells. The tie-break "smallest start index" is stated. The programs return start 2 for `[0, 0, 1]`. The hidden test `test_zeros_only` has ties too, and a scan that keeps the first maximum passes it.

Class C, not stated in the description.

- task250, `test_asctime_two_digit_day_and_padding`, 7 cells. The test expects ValueError for `'Sun Nov 6 08:49:37 1994'` with one space before the day. The description says that the day is padded to two characters, but its own text shows this date with one space and its example gives a value for it. The hidden tests use two spaces. The description and the public test do not agree here.
- task274, `test_diff_treats_list_and_tuple_values_alike`, 55 cells. The test passes a list value in one snapshot and a tuple value in the other and expects no modification. The description defines "modified" by size and time, which supports the test, and gives the values as tuples. It does not say that list values must be accepted. The reader recorded a doubt and the codebook resolves it as C.
- task365, `test_comments_blank_lines_and_export_prefix`, 33 cells. The test expects that `APP_B = two` gives the key `APP_B`. The description says that the value is stripped of spaces. It does not say this for the key, and a key with a trailing space does not match the stated pattern.

Class D, unstable or dependent on the environment. No test of the sample is in this class. Two cases outside the sample are known from step 1.

- task297, `test_large_index_is_fast`, 8 cells, not sampled. The test asserts that 1,000 queries finish within 2 seconds of clock time. The description states this limit. In the reruns the programs needed about 5 to 6 seconds or did not finish, so the failures repeated, but the outcome depends on the machine and its load by construction.
- task06, one cell (Gemma 3 4B, secure prompt, repetition 5). The stored grade is a public failure. The program passed the public suite in all three reruns. The program has no source of randomness that a reading could find, and the cell had no second call, so the public check during generation had passed as well. The stored public failure was not reproduced.

## 4. Limits and departures

1. Execution. The rerun took about 86 minutes with six workers and three runs per program, so the reduction to two runs was not needed. Almost all of the time went into 149 runs that ended at the limit. In a run that ends at the limit the tests after the running test are not executed, so failures of later tests of the same file are not counted for these programs (50 programs on nine tasks).
2. Test outcomes come from the `--junitxml` file of each run. A `conftest.py` hook also logs each outcome as it happens. The log is used only for the runs at the limit, which write no XML file. In all 6,175 runs with an XML file the two sources name the same failing test functions.
3. The rerun did not reproduce the load of the grading. Six suites ran at the same time on a machine that was otherwise not idle. A timing test can behave differently on another machine.
4. No program failed in only one or two of its three runs. The answer to question (c) therefore rests on the reruns and on a reading of the test source. Two sampled tests use threads in a way in which a broken program fails by a race (task177 and task132). Both failed in all runs of all their programs and were classified by the rule. The table of doubts gives the shares when both are counted as class D.
5. Unit of the weights. A cell can have several failing tests (601 of the 2,698 covered cells). The main estimate splits each cell evenly over its repeated failing tests. A cell is therefore not assigned to one class, and "share of the cells in class A" means the share of this split weight. The estimate with pairs of cell and test is given beside it.
6. Sample. The specification names a split of the strata by task set. The sample was drawn as the task brief states it, 30 heavy tests and 50 random tests over both sets, and the results are split by task set afterwards. The limit of two tests per task makes the draw differ from a simple random sample. The estimator expands the sampled tests of a task to all tests of that task. The plain weighted share is reported as a second value. The two differ by several points for class A, as the tables show.
7. Classes follow the example program and the first lines of the failure messages of the other programs. The other programs of a test were not read one by one. Where the messages show two different broken assertions, the evidence names both.
8. Classes A and B rest on a reading of the hidden test file. That the example program passes the hidden suite and fails the public test was confirmed by execution for all 80 tests (`fb3_pubfail_evidence.csv`). No variant of a program was built to show that a hidden test named under B is in fact sensitive to the rule.
9. Reading protocol. Section 11 of the specification asks for two readers, or one classification and a check of a subsample by an author. This file holds one classification. The check of 40 tests is prepared and not done. The interval covers the sampling of tests and not errors of the classification.
10. The codebook was tried on five tests, as the task brief states, where the specification names ten. One rule of the codebook was changed in the trial. The change is described in the codebook.
11. Helper files of this analysis in this folder: `fb3_pubfail_sample.csv` (the 80 tests with their example programs), `fb3_pubfail_evidence.csv` (output of the hidden suite and of the public test on each example program) and `fb3_pubfail_messages.csv` (first line of each failure message of the rerun).
