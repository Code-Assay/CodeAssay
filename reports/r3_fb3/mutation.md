# Mutation analysis: checks added after the primary analysis (items 3, 8, 9, 10)

Script: `scripts/ext/fb3_mutation.py` with the helper `scripts/ext/fb3_mutation_exec.py`. Specification: `reports/r3_fb3/SPEC_added_analyses.md`, sections 7, 10, 11 and 12. All analyses here are descriptive or sensitivity checks that were added after the primary analysis. The mutation tool was not run again.

## Reproduction of reported numbers

37 of 37 checks agree with the manuscript or the evidence reports.

| Check | Expected | Found | Agrees |
|---|---|---|---|
| rows of summary.csv that differ from the per-task JSON files | 0 | 0 | yes |
| v2 hidden suites: total, killed, time limit, suspicious, survived (Table 4) | (11971, 9187, 154, 34, 2596) | (11971, 9187, 154, 34, 2596) | yes |
| v2 hidden suites: reported score | 0.780 | 0.780 | yes |
| v2 full suites: total, killed, time limit, suspicious, survived (Table 4) | (11971, 10373, 168, 22, 1408) | (11971, 10373, 168, 22, 1408) | yes |
| v2 full suites: reported score | 0.881 | 0.881 | yes |
| v1 hidden suites: reported score | 0.748 | 0.748 | yes |
| v1 full suites: reported score | 0.826 | 0.826 | yes |
| v2 tasks in the final run | 201 | 201 | yes |
| v1 tasks with a stored result | 185 | 185 | yes |
| full suites: survivors with a stored diff, string-only, code | (1407, 1017, 390) | (1407, 1017, 390) | yes |
| hidden suites: survivors with a stored diff, string-only, code | (2515, 1252, 1263) | (2515, 1252, 1263) | yes |
| mutants stored for both suites whose diff differs between the two files | 0 | 0 | yes |
| construction stage: survivors, string-only, detected on direct run, code (survivors.md) | (1503, 1007, 133, 363) | (1503, 1007, 133, 363) | yes |
| sample: mutants | 100 | 100 | yes |
| sample: classes S, U, E, I | (76, 4, 17, 3) | (76, 4, 17, 3) | yes |
| frame under the rule copy of the sampling script equals the frame under v2_survivors.classify | True | True | yes |
| frame: code-class survivors of the hidden suites with a stored diff | 1263 | 1263 | yes |
| frame by category (Table 5) | [97, 101, 90, 123, 147, 121, 89, 142, 138, 215] | [97, 101, 90, 123, 147, 121, 89, 142, 138, 215] | yes |
| sample by category (Table 5) | [8, 8, 7, 10, 12, 9, 7, 11, 11, 17] | [8, 8, 7, 10, 12, 9, 7, 11, 11, 17] | yes |
| stated behavior by category (Table 5) | [4, 8, 6, 8, 10, 5, 4, 11, 9, 11] | [4, 8, 6, 8, 10, 5, 4, 11, 9, 11] | yes |
| sampled mutants found in the frame with the same diff | 100 | 100 | yes |
| redraw with the stored procedure and seed gives the stored sample in the stored order | True | True | yes |
| sample: plain Wilson interval, percent | 67 to 83 | 67 to 83 | yes |
| sample: design-based interval, normal form, percent | 68 to 84 | 68 to 84 | yes |
| sample: design-based interval, Wilson form, percent | 67 to 83 | 67 to 83 | yes |
| sample: tasks | 68 | 68 | yes |
| sample: task bootstrap interval, percent | 67 to 85 | 67 to 85 | yes |
| sample: readings agree | 93 | 93 | yes |
| sample: Cohen's kappa | 0.80 | 0.80 | yes |
| sample: stated-behavior mutants that the full suites detect | 70 | 70 | yes |
| check subsample: rows, of them not stated behavior | (40, 24) | (40, 24) | yes |
| drafted tasks in the register, kept tasks | (215, 201) | (215, 201) | yes |
| kept tasks equal the frozen manifest | True | True | yes |
| working tree of tasks/python equals the tag v2-tasks-final (git diff) | True | True | yes |
| kept tasks changed between the rated version and the frozen version: any, description, solution, tests, all three, unchanged | (134, 119, 103, 129, 96, 67) | (134, 119, 103, 129, 96, 67) | yes |
| kept tasks whose pilot hidden suites differ between the three models (preliminary check A: 57) | 57 | 57 | yes |
| unchanged tasks whose pilot hidden suites differ from the frozen ones (preliminary check A: 17) | 17 | 17 | yes |

## 1. Item 9. Mutation score, time limits and execution problems

### 1.1 Counts per status

Data: `reports/v2/mutation_final/summary.csv` (201 v2 tasks, both suites, checked against the 201 per-task JSON files) and, for the v1 tasks, `reports/mutation_validation_tests_hidden.json` and `reports/mutation_validation_tests.json` (185 tasks). Every row has the run status `ok` (402 of 402 v2 rows, 370 of 370 v1 rows).

| Status of the tool | v2 hidden | v2 full | v1 hidden | v1 full |
|---|---|---|---|---|
| Killed (`ok_killed`) | 9,187 | 10,373 | 2,951 | 3,256 |
| Time limit (`bad_timeout`) | 154 | 168 | 48 | 55 |
| Suspicious (`ok_suspicious`) | 34 | 22 | 40 | 13 |
| Survived (`bad_survived`) | 2,596 | 1,408 | 969 | 684 |
| Total | 11,971 | 11,971 | 4,008 | 4,008 |

The stored records hold these four statuses only. The tool has two more, `skipped` and `untested`. The project code reads the four above from the cache of the tool and sets the total to their sum (`scripts/ext/v2_validate.py`, function `mutation_with_survivors`), so a skipped or untested mutant would not appear in the records. Whether any existed cannot be seen from the stored data.

Tasks with at least one time limit: 36 (hidden) and 38 (full) of 201. Tasks with at least one suspicious mutant: 19 and 11. The five tasks with the most time limits, hidden then full: task299 18 and 20; task300 12 and 12; task301 10 and 10; task311 10 and 11; task291 9 and 9.

### 1.2 Score variants

Scores are pooled over tasks (sum of counts over the sum of totals), as in the manuscript. File: `mutation_scores.csv`.

| Variant | v2 hidden | v2 full | v1 hidden | v1 full |
|---|---|---|---|---|
| Reported: (killed + time limit) / total | 0.780 (0.7803) | 0.881 (0.8805) | 0.748 (0.7483) | 0.826 (0.8261) |
| Time limits counted as undetected: killed / total | 0.767 (0.7674) | 0.867 (0.8665) | 0.736 (0.7363) | 0.812 (0.8124) |
| Suspicious counted as detected: (killed + time limit + suspicious) / total | 0.783 (0.7831) | 0.882 (0.8824) | 0.758 (0.7582) | 0.829 (0.8293) |
| Execution problems counted as detected: (killed + time limit + suspicious + known import failures) / total | 0.786 (0.7856) | 0.885 (0.8848) | not available | not available |
| The same with every stored survivor whose test command ends with an exit code other than 0 and 1 (section 1.5) | 0.786 (0.7859) | 0.885 (0.8851) | not available | not available |

Known import failures among the stored survivors of the v2 tasks: 29 (hidden) and 29 (full), see 1.5. Stored survivors whose test command ends with an exit code other than 0 and 1 on rerun, import failures included: 33 and 33. The fourth row is the variant of the specification. The fifth row is an addition (see `DEPARTURES.md`). No survivor diff is stored for the v1 tasks, so the last two variants cannot be computed for them. For v1 the row with suspicious mutants counted as detected is the nearest available value.

Change against the reported score, in points of the score times 100: v2 hidden: time limits as undetected -1.29, execution problems as detected +0.53; v2 full: time limits as undetected -1.40, execution problems as detected +0.43; v1 hidden: time limits as undetected -1.20, suspicious as detected +1.00; v1 full: time limits as undetected -1.37, suspicious as detected +0.32.

### 1.3 The time limit rule

Installed version: mutmut 2.5.1 (`.venv/lib/python3.12/site-packages/mutmut`, also pinned in `requirements-r3.txt`).

- The project sets no time option. `scripts/ext/v2_validate.py` line 93 calls `mutmut run` with `--paths-to-mutate`, `--tests-dir`, `--no-progress` and `--runner` only.
- `.venv/lib/python3.12/site-packages/mutmut/__init__.py` line 865: `returncode = popen_streaming_output(config.test_command, callback, timeout=config.baseline_time_elapsed * 10)`. The test command is stopped when it has run for ten times the baseline time.
- The baseline is the wall time of one run of the test command on the unchanged solution, measured by the tool at the start of each run (`.venv/lib/python3.12/site-packages/mutmut/__main__.py` line 530: `baseline_time_elapsed = time() - start_time`). It includes the start of the interpreter and of pytest.
- A timer kills the process at the limit (`__init__.py` line 1041), the reading loop then raises `TimeoutError` (line 1066), and the mutant gets the status `bad_timeout` (lines 799 and 800).
- The baseline time was not stored. The per-task JSON files of the final run hold no time field. So the limit cannot be given in seconds, only as ten times the baseline of each task and suite.
- A separate limit of 900 seconds applies to the whole tool run of one task and suite (`v2_validate.py` line 82). No run reached it, since every row has the status `ok`.
- Counting rule of the project: `v2_validate.py` line 105, `"score": round((killed + timeout_m) / total, 4) if total else None`.
- The limit is a wall time, so the count of time limits depends on the load of the machine and may not repeat exactly.

### 1.4 The meaning of "suspicious"

`.venv/lib/python3.12/site-packages/mutmut/__init__.py` lines 803 to 806:

```python
        if not survived and time_elapsed > config.test_time_base + (
            config.baseline_time_elapsed * config.test_time_multiplier
        ):
            return OK_SUSPICIOUS
```

`survived` is the return value of `tests_pass` (line 866: `return returncode != 1`), so `not survived` means that the test command ended with exit code 1, which is the pytest code for a failing test. The defaults are `--test-time-multiplier 2.0` and `--test-time-base 0.0` (`.venv/lib/python3.12/site-packages/mutmut/__main__.py` lines 117 and 118), and the project does not change them. A mutant is therefore labeled suspicious when a test failed and the run took more than twice the baseline time, and less than the time limit. The help text of the tool reads: "Suspicious. Tests took a long time, but not long enough to be fatal." (`__main__.py` line 383), and the exit code list says "8 if one or more mutants caused tests to take twice as long (OK_SUSPICIOUS)" (`__init__.py` line 1294). Neither text says that the tests failed, but the code assigns the label only in that case. The caption of Table 4 in the manuscript ("whose test run was slow and did not fail") does not match the code. The 34 (hidden) and 22 (full) suspicious mutants of the v2 tasks were detected by a failing test and are counted as undetected in the reported score.

### 1.5 Import failures among the stored survivors

Why they occur: `tests_pass` returns `returncode != 1` (`__init__.py` line 866). pytest ends with exit code 2 when the test module cannot be collected, for example when the mutated solution fails at import. The tool then records the mutant as survived.

Method of preliminary check B: apply each stored survivor diff to a scratch copy of the reference solution and import the module `src.solution`. Here the same method was used with two changes. The diff is applied by a small function that checks the removed line against the source, because the stored diffs were stripped at both ends and the `patch` program refuses those that end in a blank context line. And the runner command of the tool (`python -m pytest -x -q -p no:cacheprovider`) is run on the mutant, on each suite whose stored list holds it and on both suites when the import fails, and the exit code is kept. File: `mutation_import_check.csv`.

- Distinct stored survivors (task and mutant number, both suites together): 2,561. Applied: 2,561. Not applied: 0.
- The `patch` program applied 2,515 of them, and the result is byte-identical to the result of the function in 2,515 of these 2,515 cases. The other 46 could be applied by the function only (preliminary check B left 46 unchecked).
- Import fails for 29 mutants on 14 tasks (TypeError 24, SyntaxError 4, AttributeError 1). Class by the string rule: 29 code, 0 string-only.
- Exit codes of the runner command on these mutants (hidden, full): (2, 2) for 29.
- Exit codes of the runner command on all stored survivors: hidden list (2,515 mutants) code -1 for 1, code 0 for 2,468, code 1 for 14, code 2 for 32; full list (1,407 mutants) code -1 for 1, code 0 for 1,365, code 1 for 9, code 2 for 32.
- Exit code other than 0 and 1 (the tool records these as survived although no test ran to the end): 33 for the hidden suites and 33 for the full suites. 4 and 4 of them import without error. They are: task267 mutant 1 (process ended by a signal, exit code -1), task321 mutant 1 (1 error), task325 mutant 12 (1 error), task325 mutant 9 (1 error).
- Exit code 1 on rerun (a test fails now, although the tool recorded the mutant as survived): 14 for the hidden suites and 9 for the full suites (task300 mutants 2, task301 mutants 2, task306 mutants 3, 9, 10, 13, 14, 15, task313 mutants 2, 3, 4, 5, 6, 8, 10). 23 of these 23 list entries change the first line of the solution file. The test output shows an ordinary failing assertion, and a second rerun gave the same exit codes. So the frozen tests detect these mutants today, and the stored status of the tool does not match. The reason was not found in the stored data or in the source of the tool, and the tool was not run again to look for it. If they were counted as detected as well, the scores would be 0.7871 (hidden) and 0.8859 (full).
- Stored lists that hold them (hidden list, full list): (1, 1) for 29.
- Control: the unchanged reference solution imports without error for 201 of 201 tasks.
- Tasks: task212 (2), task213 (1), task216 (1), task219 (2), task221 (2), task248 (4), task280 (2), task304 (1), task318 (2), task323 (1), task325 (5), task370 (1), task399 (2), task407 (3).

Is the count a minimum? Yes. (a) 81 survivors of the hidden suites and 1 of the full suites have no stored diff, because at most 40 diffs are stored per task and suite (`v2_validate.py` line 111; hidden: task252 (42), task275 (89), task313 (62), task382 (41), task383 (47); full: task313). (b) The import check finds failures at import of the module only. The rerun of the runner command shows whether other stored survivors end with an exit code other than 0 and 1 (see the list above). So the manuscript should say "at least 29" for import failures.

Check of the method. The count rests on execution today, on the frozen task files, with the project Python. `git diff v2-tasks-final -- tasks/python` is empty, so the files are those of the final run. An import failure does not depend on the suite, and the exit codes above agree with that. Preliminary check B found 28 import failures with 46 diffs unchecked. The count here is 29 with 0 unchecked. The exit codes come from one rerun and can differ on another machine or under load for tests that depend on timing.

### 1.6 The 133 construction-stage survivors "detected on direct run"

What the records say. `reports/v2/survivors.md` (written by `scripts/ext/v2_survivors.py`) holds one row per task with four counts, and the totals 1,503 survivors of the full suites, 1,007 string-only, 133 detected on direct run, 363 code. The 133 lie on 57 of the 199 listed tasks. The file does not name the mutants, and it stores neither an exit code nor an output. The rule (`v2_survivors.py`, `detected_when_applied`) applies the diff with `patch`, runs the full suite, and returns true for any exit code other than 0. It does not separate a failed import from a failed test. No other record of the cause was found.

History of the file (`git log`, `git show`), totals of the last row at each commit:

| Commit | Date | Survivors | String-only | Detected on direct run | Code |
|---|---|---|---|---|---|
| `db38a8d4` | 2026-09-03 14:40 | 123 | 77 | 14 | 32 |
| `816625e5` | 2026-09-04 00:43 | 346 | 220 | 20 | 106 |
| `03384e93` | 2026-09-05 17:21 | 1314 | 808 | 218 | 288 |
| `f98ba002` | 2026-09-05 18:18 | 1633 | 1011 | 257 | 365 |
| `2a92c789` | 2026-09-09 20:27 | 1503 | 1007 | 133 | 363 |

Rerun of the stored diffs. The construction-stage diffs are still stored (`reports/v2/mutants/*_tests.md`). Each of the 496 diffs that are not string-only was applied to the frozen task files with the steps of `detected_when_applied`, and the exit code was kept (`mutation_construction_rerun.csv`). This is an execution today, not a stored result.

- The per-task counts of `survivors.md` (survivors, string-only, detected) are reproduced for 184 of the 199 tasks, among them all 57 tasks with a recorded count above zero. The exit codes of the 133 detected mutants on these 57 tasks: code -1 for 1, code 1 for 101, code 2 for 31.
- Exit code 2 (the test module cannot be collected, here a failure at import of the mutated solution): 31. All 31 of them are also survivors of the final run. These are the cases that the sentence in the manuscript describes.
- Exit code 1 (a test fails): 101. Of these, 99 are not among the survivors of the full suites in the final run, so the tool itself detects them with the frozen tests, and 2 are.
- Other exit codes: code -1 for 1 (task267 mutant 1).
- On the other 15 tasks the rerun finds 20 detected mutants where the record has 0 (exit codes: code 1 for 20). For 15 of these 15 tasks the tests or the solution were last changed in the commit that holds the last `survivors.md` (`2a92c789`) or in a later one, so the record was written before the last edits.
- `patch` refused 12 of the code-class diffs. The rule counts these as not detected.

Reading. The stored data seem to give the cause for most of the 133. About a quarter (31) are failures at import that the tool lists as survivors. Most of the others (101) fail an ordinary test of the frozen suite. The diffs come from tool runs that are older than the tests in the frozen files, and the classification script was run again after tests had been added (the detected total moves between commits in the table above, while the tool was not rerun for every task). A mutant that a later test kills then fails on direct run. This points towards "killed by a test that was added after the tool run" as the main cause, not a misreport of the tool. The stored data do not hold the test files as they were at each tool run, so this cannot be shown mutant by mutant, and the split above is by today's exit code.

## 2. Item 8. The string-only class

### 2.1 The rule

`scripts/ext/v2_survivors.py`, lines 48, 51 and 55. The final run uses the same function (`scripts/ext/v2_survivors_final.py` imports `classify`).

```python
_STR = re.compile(r"""("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')""")

def strip_strings(line: str) -> str:
    return _STR.sub('""', line)

def classify(diff: str) -> str:
    minus = [l[1:] for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")]
    plus = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    if len(minus) == len(plus) and all(strip_strings(a) == strip_strings(b) for a, b in zip(minus, plus)):
        return "string"
    return "code"
```

A survivor is string-only when its removed and added lines are equal after every quoted literal on a line is replaced by `""`. The rule is applied by the script to the text of the diff. It does not look at where the literal is used.

### 2.2 Counts by position

Position is read from the syntax tree of the frozen reference solution. The changed literal is located by line and column, and its enclosing nodes are followed upwards. "Inside a raise statement" means that one of them is a `raise` statement. "Exception constructor" means that the literal is outside any `raise` statement and inside a call of an exception class (a built-in exception, a class of the solution that derives from one, or a name that ends in Error, Exception or Warning). "Elsewhere" is the rest. The split is by position and says nothing about the role of the string. A string in a `raise` statement can be a required message, and a message can be built outside it. Only survivors with a stored diff can be placed, and the stored lists of the hidden suites are cut at 40 mutants for five tasks, so a count for the hidden suites can be lower than the count for the full suites in the same category. The final run covers the 201 v2 tasks. No survivor diff is stored for the v1 tasks, so the split exists for v2 only. File: `mutation_string_position.csv`.

| Suite | String-only survivors with a diff | Inside a raise statement | Exception constructor outside raise | Elsewhere | Outside a raise statement (sum of the last two) |
|---|---|---|---|---|---|
| Hidden | 1,252 | 774 (61.8%) | 1 | 477 | 478 (38.2%), on 119 tasks |
| Full | 1,017 | 783 (77.0%) | 1 | 233 | 234 (23.0%), on 80 tasks |

Per category, v2 tasks (inside a raise statement / exception constructor outside raise / elsewhere):

| Suite | ADS | CAT | CCA | DBS | DPS | FIO | ODP | SPT | TCQ | WNT |
|---|---|---|---|---|---|---|---|---|---|---|
| Hidden | 33 / 0 / 0 | 124 / 0 / 39 | 72 / 1 / 9 | 86 / 0 / 74 | 93 / 0 / 3 | 63 / 0 / 29 | 72 / 0 / 39 | 57 / 0 / 93 | 30 / 0 / 71 | 144 / 0 / 120 |
| Full | 33 / 0 / 0 | 124 / 0 / 18 | 72 / 1 / 7 | 86 / 0 / 24 | 93 / 0 / 0 | 63 / 0 / 14 | 71 / 0 / 25 | 69 / 0 / 66 | 25 / 0 / 26 | 147 / 0 / 53 |

A second way to place the literal, by the line span of a `raise` statement (the method of preliminary check B), gives 783 inside for the full suites and 774 for the hidden suites. Preliminary check B gave 783 and 774.

Of the string-only survivors of the hidden suites, 262 are not in the stored list of the full suites of their task, so the full suite does not leave them as survivors (254 of them are outside a raise statement). For 34 the full list of the task is capped and the answer is not stored.

### 2.3 Lists for the later classification

- `mutation_string_nonraise_full.csv`: the 234 string-only survivors of the full suites outside a raise statement (1 in an exception constructor, 233 elsewhere). Columns: task, category, mutant number, position, line number, line of code, mutated line, diff.
- `mutation_string_nonraise_hidden.csv`: the same for the hidden suites, 478 rows, with a column that says whether the mutant is also in the stored list of the full suites.
- The mutants were not classified by behavior. That is a later step (SPEC section 11).

## 3. Item 10. The 76% estimate

Sample files, read from `reports/r3_fb3/mutant_sample` (`sample.json`, `final_classes.json`, `reader1_classes.json`, `reader2_classes.json`). The frame is rebuilt here from the stored diffs of the final run in the worktree. No new analysis, a restatement of an existing exploratory analysis.

### 3.1 Sampling frame

- Survivors of the hidden suites: 2,596. With a stored diff: 2,515. Without: 81 (tasks with more than 40 survivors: task252, task275, task313, task382, task383).
- Of the 2,515: 1,252 string-only (outside the frame) and 1,263 code-class. The frame is the 1,263 code-class survivors, on 189 of the 201 v2 tasks.
- Also outside the frame: the 34 suspicious mutants, the 154 time-limit mutants, and all mutants of the v1 tasks.
- All 100 sampled mutants are in the frame with the same diff. Drawing again with the stored procedure and seed (20261117) gives the stored sample in the stored order: yes.

### 3.2 Strata, weights and estimate

Stratified by the ten categories, proportional allocation with largest remainders, simple random sampling without replacement inside a category. File: `mutation_sample_strata.csv`.

| Category | Frame N | Weight | Sampled n | Stated behavior | Share |
|---|---|---|---|---|---|
| ADS | 97 | 0.0768 | 8 | 4 | 0.500 |
| CAT | 101 | 0.0800 | 8 | 8 | 1.000 |
| CCA | 90 | 0.0713 | 7 | 6 | 0.857 |
| DBS | 123 | 0.0974 | 10 | 8 | 0.800 |
| DPS | 147 | 0.1164 | 12 | 10 | 0.833 |
| FIO | 121 | 0.0958 | 9 | 5 | 0.556 |
| ODP | 89 | 0.0705 | 7 | 4 | 0.571 |
| SPT | 142 | 0.1124 | 11 | 11 | 1.000 |
| TCQ | 138 | 0.1093 | 11 | 9 | 0.818 |
| WNT | 215 | 0.1702 | 17 | 11 | 0.647 |
| All | 1,263 | 1 | 100 | 76 | 0.760 |

- Plain share: 76 of 100, 76.0%. Classes: 76 stated behavior, 4 behavior left open, 17 no observable difference, 3 fail at import.
- Weighted estimate (sum of weight times share): 75.98%.
- Design-based variance with the finite-population correction, sum over categories of W^2 (1 - n/N) p (1 - p) / (n - 1): standard error 3.99 points (4.16 without the correction).
- Design-based 95% interval, normal form: 68.2 to 83.8.
- Design-based 95% interval, Wilson form on the effective sample size (114.5): 67.4 to 82.9. The specification prefers this form.
- Plain Wilson interval for 76 of 100: 66.8 to 83.3.
- Tasks in the sample: 68 (40 with one mutant, 24 with two, 4 with three).
- Task bootstrap (tasks resampled with replacement, share recomputed, 20,000 draws, seed 20261119, percentile interval, as in the stored script): 67.0 to 84.5, standard error 4.45 points. The sample was not drawn as a sample of tasks, so this interval is an approximation for another question.
- In counts, 76% of 1,263 is about 960 mutants (interval in the Wilson form: about 851 to 1,047).
- The two readings agree for 93 of 100 (Cohen's kappa 0.80). 90 final classes are the common class of the two readings and 10 were set afterwards. The full suites detect 70 of the 76 stated-behavior mutants. No interval above includes classification error.

### 3.3 Check subsample (SPEC section 11, smaller variant)

`mutation_sample_check40.csv` holds 40 mutants: all 24 whose class is not "stated behavior" and a random 16 of the 76 others (`random.Random(20261123)`, sample of the sorted sample numbers, then one shuffle of the 40). Columns: check number, sample number, task, category, mutant number, diff, and an empty column `checker_class`. The existing class is not in that file. `mutation_sample_check40_key.csv` holds the check number, the sample number, the existing class, the stratum and its weight (1 for the 24, 76/16 = 4.75 for the 16), the two readings, and how the class was set. The checker should not open the key or the sample files before the check is done.

## 4. Item 3. Version facts

Read-only comparison of stored files and git history (`git show`, `git log`, `git diff`). Versions:

| Label | Where | Content |
|---|---|---|
| Pilot copies | `.agent_runs/r3-pilot-<model>/tasks/python/` for the three pilot models, not in git | the description and the tests that each pilot model was run and graded on |
| Quota version | commit `12cc0ef2, 2026-09-05 23:53` | the 215 drafted tasks when the pilot was recorded |
| Rated version | commit `d67eea10, 2026-09-06 00:04` | the 201 kept tasks as sent to the second rater |
| Frozen version | tag `v2-tasks-final`, commit `4d78c241, 2026-09-09 20:56` | the 201 tasks of the main runs. `git diff v2-tasks-final -- tasks/python` is empty, so the working tree holds this version. |

### 4.1 Tasks changed (manuscript: 134 of 201)

Baseline: the rated version (`d67eea10`), compared with the frozen version by `git diff --name-only d67eea10 v2-tasks-final -- tasks/python`. A task counts under description when `task.yaml` differs, under solution when a file under `src/` differs, under tests when a file under `tests/`, `tests_public/` or `tests_hidden/` differs.

| Baseline | Any change | Description | Solution | Tests | All three | Unchanged |
|---|---|---|---|---|---|---|
| Rated version `d67eea10` | 134 | 119 | 103 | 129 | 96 | 67 |
| Quota version `12cc0ef2` | 134 | 119 | 103 | 129 | 96 | 67 |

The manuscript numbers (134, 119, 103, 129, 96, and 67 unchanged) are reproduced with the rated version as baseline. The description field inside `task.yaml` differs for 119 tasks (the file differs for 119). The baseline is not what the pilot models were run on. The pilot copies hold no reference solution (their `src/solution.py` is the program of the model), so a count of changed solutions with the pilot copies as baseline cannot be made.

### 4.2 Hidden suites of the three pilot models (preliminary check A: 57 of 201)

Baseline: the pilot copies themselves, compared byte by byte (`tests_hidden/test_solution.py`).

- The hidden suite is not byte-identical across the three pilot copies for 57 of the 201 kept tasks (59 of the 215 drafted tasks). 7 of the 50 recorded ceiling tasks are among them.
- Pilot copy against the rated version, kept tasks with a different hidden suite: deepseek 32, mistral 39, qwen 18. At least one model: 57.
- Pilot copy against the frozen version: deepseek 111, mistral 115, qwen 104. At least one model: 128 of 201.
- `task.yaml` in a pilot copy differs from the rated version for 1 kept task(s).
- Pilot copies missing for 0 tasks.

### 4.3 The 67 unchanged tasks (preliminary check A: 17 of 67)

Baseline of "unchanged": the rated version (`d67eea10`). Of the 67 tasks without a change between the rated and the frozen version, 17 have a pilot hidden suite that differs from the frozen one for at least one of the three models, and 50 have pilot hidden suites identical to the frozen one for all three. Of the 36 kept ceiling tasks, 26 changed between the rated and the frozen version (manuscript: 26). File: `mutation_version_facts.csv`.

Not done here: the regrade of the stored pilot programs on common suite versions (preliminary check A: the same 50 and 36 ceiling tasks). It needs the pilot programs to be executed and is outside this script. The specification says to leave the statement out of the paper unless that regrade is rerun and stored in the worktree.

