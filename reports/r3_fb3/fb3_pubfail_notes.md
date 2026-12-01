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
