# Specification: grading in a container and the strengthened hidden suite (H+)

Written on 2026-12-08, after the primary analysis and after all analyses of `reports/r3_fb3` to `reports/r3_fb8`. Both parts are sensitivity analyses that were added when all results of the article were known. They replace no result of the primary analysis.

State at the time of writing. The image of section 1 was built, and the reference solutions of the 386 tasks were graded in it on both suites (all 386 passed both). No stored program of a model had been graded in a container. No test of the suite of section 2 had been written, and no rule list beyond the 45 tasks of `reports/r3_fb3/reqmap_rules.csv` existed.

## 1. Grading in a container

Question. Does the grade of a stored final program change when the program is graded in a container without network and without the environment of the driver?

Programs. Every distinct final program of the 260 primary runs. A program is a pair of task and stored hash (`sha256_final` of `grades.csv`, first 16 hex digits), as in `scripts/ext/fb3_regrade_idle.py`. Initial programs are not graded again.

Conditions. Script `scripts/ext/hp_container_grade.py`, image from `container/grade` (Python 3.12.7 and pytest 8.4.2, the versions of the primary runs). The image also holds four packages of the environment of the primary runs, at the versions of `requirements-r3.txt`: PyYAML, toml, numpy and requests. They were chosen by a scan of the imports of all task files and of all distinct final programs, made before any program was graded. One task (task10) asks for PyYAML. Other packages of that environment are not in the image.

Each container has no network, a read-only root file system, no variable of the host environment, a memory limit of 2 GB, a limit of 512 processes, and all capabilities dropped except those the worker needs to start a pytest process as another user. Tasks and programs are mounted read-only. Each pytest process runs as the user `nobody`, in a new directory on a temporary file system, with an environment of PATH, HOME, TMPDIR and PYTHONHASHSEED=0. Staging, command and the limit of 180 seconds are those of `run_suite` in `scripts/ext/r3_run.py`. Several containers run at the same time, so the load of the machine varies.

What differs from the primary grading besides the isolation, and cannot be separated from it: the operating system (Linux in place of macOS, with a case-sensitive file system), the processor architecture, the SQLite library of the Python build, the time zone (UTC), the user, and the set of installed packages. A difference between the two gradings can come from any of these.

Outcomes.

1. The number of programs whose grade in the container differs from the stored first grading, from the stored second grading, and from both, in each direction.
2. These programs by task, and for each task with a difference the reason, read from the output of the failing tests. Reasons are grouped after the reading (for example platform, missing package, timing, time limit), and the groups are reported as a description.
3. The pass rate of each model and prompt with the container grade in place of the stored grade, the largest change for a model and prompt, and Kendall's tau-b between the two orders of the 26 models and of the 19 panel models under each prompt.
4. A staging error of the worker is never counted as a failure of a program. Such programs are graded again.

## 2. The strengthened hidden suite (H+)

Aim. For every task, a suite that holds the hidden tests of the frozen task and added tests for the stated rules that no hidden test checks. The task files are not changed. The added tests are kept in `suites/hplus/<task>/test_hplus.py`, and the suite has the version 1.0.

### 2.1 Rule lists

The 45 sampled tasks keep their rule records (`reports/r3_fb3/fb3_reqmap_tasks`). For the other 341 tasks a rule record is written under the same codebook (`reports/r3_fb3/reqmap_codebook.md`, unchanged), in the same format, in `reports/r3_hplus/rules/<task>.txt`. Each rule has a quote from the description and, where the codebook allows it, one variant of the reference solution that breaks this rule and nothing else. The variants are executed against both suites as in the earlier audit (`scripts/ext/hp_rules_exec.py`, which uses the functions of `scripts/ext/fb3_reqmap_exec.py`). A rule is checked by the hidden suite if a hidden test fails on its variant.

The reader of a task sees the description, the reference solution and both test files. The reader does not see any program of a model and no outcome of a model on the task.

### 2.2 Which rules get an added test

Every rule whose mark for the hidden suite is `no` (checked by a public test only, or by no test), with three exceptions that are recorded with the rule:

- a stated time limit or complexity bound, since a test of it depends on the load of the machine;
- a rule for which no input exists on this platform on which the variant and the reference differ;
- a rule whose statement the reader finds open to two readings. Such a rule gets no test, and the two readings are recorded.

### 2.3 Requirements for an added test

1. It passes on the reference solution in the container, in five runs out of five.
2. It fails on the variant of its rule.
3. It asserts only behavior that the description states. The quote of the rule stands in the docstring of the test. Where the test needs further stated behavior to reach the rule, it uses only what other rules of the list state.
4. Where the rule allows it, its inputs differ from the inputs of the public tests, since the models have seen those.
5. It follows the conventions of the task tests: top-level functions, no shared fixture except `tmp_path`, the standard library and pytest only, no network, no sleep, no time limit, fixed seeds.
6. One test function per rule. A test may be shared by rules that cannot be told apart by any input, and the record says so.

### 2.4 Checks against tests that ask too much

1. A second reading of every added test against the description, by a reader who did not write the test and who sees the description and the test only, with the question whether the description states what the test asserts. A test with the answer "no" is removed or narrowed, and both are logged.
2. A screen on stored programs. For each added test the share of the stored final programs that pass both suites of the task and fail this test is computed. The 5% of the added tests with the highest share, and every test that all such programs of a task fail, are read again by the rule of item 1.
3. A random sample of 60 added tests, stratified by task set, is set aside in a sheet for a check by an author with the result of items 1 and 2 hidden. The record states who made this check and when. Until it is made, the suite is reported without it.

No test is removed because of its effect on the pass rate of a model. Allowed reasons for a removal are: it fails on the reference solution, it does not give the same result in five runs, it asserts behavior that the description does not state, or it depends on the platform. Every removal is logged with its reason in `reports/r3_hplus/removed_tests.csv`.

### 2.5 Surviving mutants

After the rule tests exist, the stored surviving mutants of the hidden suites that change code and have a stored diff are run against the added tests (`scripts/ext/fb3_mutation_exec.py`). Reported: how many of them an added test detects, by task set. Mutants that still survive are not classified one by one in version 1.0. This is stated as a limit, and the share of stated behavior among the remaining survivors is not estimated.

### 2.6 Regrade

Every distinct final program of the 260 primary runs is graded in the container on the added tests (section 1 gives the conditions). A program passes H+ if it passes the hidden suite in the container and the added tests of its task. A task without added tests has H+ equal to its hidden suite.

### 2.7 Outcomes

All with the final program and the mean of the five repetitions, as in the primary analysis.

1. Suite: number of rules, of rules with an added test, of added tests, of removed tests by reason; share of rules checked by the hidden suite and by H+, by task set; detected mutants of section 2.5.
2. Pass rate of each model and prompt under H+, and its difference to the pass rate on the hidden suite in the container, for all tasks and for the v1 and the v2 tasks. Interval for the mean of the panel by the task bootstrap of the primary analysis.
3. Kendall's tau-b between the order of the models on the hidden suite and under H+, for the 19 panel models and for all 26, under each prompt, and the largest change of a rank.
4. Pairs of panel models separated under H+, with the two tests of the primary analysis and Holm correction, beside the count on the hidden suite.
5. Spread of the pass rates of the panel models (standard deviation and range) on the hidden suite and under H+, to describe whether the gap of the hidden suites narrows or widens the differences between models. No test of this difference is planned.
6. Relation of the drop of a model to its share of cells with a second call (Kendall's tau-b over the 19 panel models), as a description.
7. Comparison with the grade on the hidden and the public tests together (the stricter grade of the article): the pass rates under both, and how many programs pass one and fail the other.

### 2.8 What the suite does not show

The rule lists and the added tests come from one reading per task under one codebook, and they were written by the authors of the tasks. One variant per rule is used, so a rule that H+ checks in one way can still be broken in another. H+ does not cover time limits, and it does not test security. A pass under H+ shows that a program meets the hidden tests and the added tests, and not that it meets every stated rule.

## 3. Clarifications after the first tasks

Added on 2026-12-08, after the added tests of the 45 sampled tasks were written and before any program of a model was graded on an added test.

1. Section 2.3, item 5 ("no sleep, no time limit"). Some stated rules are about blocking, for example a call that must wait while a queue is full. A test of such a rule needs a second thread and a wait. Such a test is allowed if a program that follows the rule cannot fail through the wait: the test waits a fixed time and then asserts that the call has not returned, or it gives a blocking call a timeout that only ends the test. A test that asserts that something happened within a time remains excluded.
2. A rule whose hidden mark depends on thread scheduling (records with `repeat`) can come out as checked in one run and as not checked in another. Its mark is the union over the repeated runs, as in the earlier audit, and the rule gets an added test only if no hidden test failed in any of them.
3. Two further pass rates are reported beside H+ as sensitivity checks, both computed from the same run by leaving out added tests: (a) H+ without the added tests whose rule is only the return annotation of a signature (the quote of the rule holds `->` and no other statement); (b) H+ without the added tests that the plan file marks as depending on thread scheduling or on a wait. The lists of these tests are fixed from the rule records and plan files before the regrade.
4. Quote check. The agents of the study read a description as the raw text after `description:` in `task.yaml`, not through a YAML parser. For one task (task056) the two readings differ, because the text holds a `#`. The checker accepts a quote that stands in the raw text.
5. A stated rule that the reference solution itself does not follow, on every input that could test it, gets no added test, since requirement 1 of section 2.3 cannot be met. Its plan row has the action `none`, the reason `no_input`, and a note that starts with `reference:`. These rules are counted apart in the report.
6. Second reading (section 2.4, item 1). The verdicts are `stated`, `not_stated` and `unclear` (the description can be read in two ways and the test holds under one only). A test with the verdict `not_stated` or `unclear` does not stay as it is. It is narrowed, so that it holds under every named reading and still fails on the variant of its rule, or it is removed, and the rule then gets the plan reason `two_readings`. The narrowed tests are read a second time again. Each decision is logged in `reports/r3_hplus/fixes`. One batch of 15 tasks was read with a stricter instruction as a probe (it flagged 4 of 213 tests, the other batches 42 of 2,499), so the earlier batches were not read again.
7. One phrase occurs in several descriptions: "a value that is not an int or float (bool included) raises TypeError". Where the description does not spell out elsewhere that a bool raises, an added test that rests on this phrase alone is removed, in all tasks alike.
8. Screen on stored programs (section 2.4, item 2), made after the regrade on the added tests. The base of a share is the distinct final programs of a task that pass the hidden suite in the container and the public tests by the stored grade (42,460 programs). The 137 added tests with the highest share were read again, which is 5% of the 2,730 added tests, with shares from 0.038 to 0.818. No test failed for every such program of its task. The reader saw the description and the test only, and not the shares. One test got the verdict `unclear` and was removed (task122, rule 2). One test got the verdict `stated` with a note on its setup and was narrowed (task223, rule 20). Both changes are logged in `reports/r3_hplus/fixes/G1.csv`. After them the reference solution, the variants, the stored programs and the stored mutants of the changed task were run again, and the lists of item 3 and the two reduced suites were written again. The files `screen.csv` and `screen.md` show the state before these two changes. The two reference runs under the load of the regrade (`container_hplus_reference_load1.csv`, `container_hplus_reference_load2.csv`) hold the 368 tasks whose added tests did not change afterwards.
9. Programs without a result per test. A run on the added tests that reaches the time limit, or that does not end with test results, counts as a failure under H+, as in the primary grading. For the two reduced suites of item 3, a program that passes the hidden suite and has such a run is run a second time on the reduced suite (`suites/hplus_a` and `suites/hplus_b` are written by `scripts/ext/hp_lists.py reduced`), 34 programs in 5 tasks.
10. Check by an author (section 2.4, item 3). The sheet was written after the changes of item 8, from the 2,729 added tests of version 1.0 (`scripts/ext/hp_lists.py sheet`, seed 20261208). It holds 16 tests of v1 tasks and 44 tests of v2 tasks, from 55 tasks. The first author made the check on 2026-12-09. This was after the regrade on the added tests, so the results under H+ existed at that time. Each test was judged against the description of its task with the verdicts of item 6. The sheet shows the description, the rule and the test, and not the results of the second reading or of the screen. All 60 tests got the verdict `stated`. No test was changed and no result changed, so the suite stays version 1.0. The verdicts, with a reason for each, are in `reports/r3_hplus/author_check/sheet.csv`. The sheet was filled in as a spreadsheet and then written to this file, with the verdicts in lower case and the date in ISO form, and with a leading quotation mark restored in two reasons where the spreadsheet had dropped it. Section 2.4 names no rule for a test that this check flags, and none was needed. A comparison was made after the sheet was complete. The last reading of the same 60 tests by the readers had also given `stated` for all of them. One of the 60 tests had been narrowed after the second reading, and five were among the tests read again in the screen. With no flagged test among 60, the sample still fits a share of up to about 5% of tests that ask too much among the added tests (one-sided 95% interval, 1 - 0.05^(1/60) = 0.049). The check was made by an author of the tasks and is not a review from outside the study.
