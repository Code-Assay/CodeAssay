# Grading in a container and the strengthened hidden suite (H+)

Two sensitivity analyses that were added after the primary analysis. The specification is `SPEC.md`. It was
written before any stored program was graded in a container and before any added test existed, and its
section 3 lists the later clarifications. The task files under `tasks/` are not changed by anything here.

## Files

| File or folder | Content |
|---|---|
| `SPEC.md` | specification and clarifications |
| `container_env.json` | image, flags and platform of the container |
| `container_tests_hidden.csv` | grade of every distinct final program on the hidden tests in the container |
| `container.md`, `container_rates.csv`, `container_differences.csv` | comparison with the stored grading |
| `container_reasons.csv`, `container_reasons.md` | programs whose grade differs from a stored grading, with the reason |
| `rules/<task>.txt` | rule list of a task with one variant of the reference solution per rule (341 tasks; the 45 tasks of the earlier audit are in `reports/r3_fb3`) |
| `plan/<task>.csv` | for each rule without a hidden check: the added test, or the reason for none |
| `rules.csv` | all 7,364 rules with their marks, written by `hp_rules_exec.py` |
| `../../suites/hplus/<task>/test_hplus.py` | the added tests, version 1.0 |
| `second_reading/`, `second_reading_round2/`, `second_reading_screen/` | verdicts of the readings of the added tests against the description |
| `fixes/` | log of every narrowed or removed test (`F*`: second reading, `G*`: screen on stored programs) |
| `removed_tests.csv` | the removed tests with their reason |
| `test_lists.csv` | inventory of the added tests with the two groups of the reduced suites |
| `container_hplus_reference_*.csv`, `container_hplus_variants.csv` | reference solutions and variants on the added tests in the container |
| `container_hplus.csv` | every distinct final program on the added tests in the container |
| `container_hplus_a.csv`, `container_hplus_b.csv` | second run of the programs without a result per test, on the two reduced suites |
| `screen.csv`, `screen.md` | screen of the added tests on stored programs, state before the two changes of clarification 8 |
| `mutants.csv` | stored surviving mutants of the hidden suites against the added tests |
| `hplus.md`, `hplus_rates.csv` | results under H+ |
| `author_check/` | sheet of 60 added tests (`sheet.md`) and the verdicts of the check by an author (`sheet.csv`), see clarification 10 of `SPEC.md` |

## Commands

Run from the root of the repository. The container steps need Docker.

```bash
.venv/bin/python scripts/ext/hp_container_grade.py build
.venv/bin/python scripts/ext/hp_container_grade.py run --suite tests_hidden --workers 12
.venv/bin/python scripts/ext/hp_stats.py container

.venv/bin/python scripts/ext/hp_rules_exec.py all 4        # rules.csv and the variants
.venv/bin/python scripts/ext/hp_lists.py                   # test_lists.csv
.venv/bin/python scripts/ext/hp_lists.py removed           # removed_tests.csv
.venv/bin/python scripts/ext/hp_lists.py reduced           # suites/hplus_a and suites/hplus_b
.venv/bin/python scripts/ext/hp_container_grade.py run --suite hplus --set reference --tag run1
.venv/bin/python scripts/ext/hp_container_grade.py run --suite hplus --set variants
.venv/bin/python scripts/ext/hp_container_grade.py run --suite hplus --workers 12
.venv/bin/python scripts/ext/hp_mutants.py
.venv/bin/python scripts/ext/hp_stats.py hplus             # hplus.md and hplus_rates.csv
```

`hp_stats.py screen` writes `screen.csv` again from the present results, so its output then differs from the
stored file, which shows the state before the two changes that followed the screen.

`hp_lists.py sheet` draws the sample of the check by an author. It does not write the sheet again once
`author_check/sheet.csv` holds verdicts.

The stored programs are run only inside the container. The program store that the grading script fills
(`.hp_work/store`) is copied from the stored programs of the 260 primary runs (the `cache` folder of each run
under `.agent_runs`, which the release archives hold).
