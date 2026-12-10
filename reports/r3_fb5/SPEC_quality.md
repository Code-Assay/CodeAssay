# Specification of the tool checks and of the statistics of the code measures (items 5, 6 and 10)

These analyses were specified after the results of the study were known. First values of most of them had been computed before this file was written. None of them was planned in `STUDY_DESIGN.md`. All of them are exploratory, apart from the correction in section 2, which repairs a measurement error and is no analysis.

Scripts: `scripts/ext/fb5_tools.py` (sections 1 to 3) and `scripts/ext/fb5_quality.py` (sections 4 to 6). Outputs: `reports/r3_fb5/`. Nothing in `reports/r3/` is changed.

## 1. State of each tool for each program (item 5)

Unit: the final program of a cell. 260 runs, 100,360 cells, 100,302 cells with a stored program.

The tools, their versions, their arguments and the two Semgrep rule sets are those of `scripts/ext/r3_quality.py`. They are imported from `scripts/remeasure_quality.py`, not copied. The installed versions are compared with the versions of the study and written to `tool_versions.csv`. Each run is copied to a temporary directory outside the repository, as in the study, and the tools read the copies.

For every program and tool one of four states is stored in `tool_status.csv`.

| State | Meaning |
|---|---|
| analyzed | the tool processed the file and returned a result |
| parse_failure | the tool reported that it could not parse the file |
| tool_failure | the tool ended with an error that is no parse error |
| missing | the tool gave no value and no error |

How a state is found, per tool:

- Python parser. `ast.parse` on the text of the program, as in the study.
- Flake8. One process per run, as in the study, with `--benchmark` added, which prints the number of files processed. The run is complete if the error stream holds no traceback, the return code is 0 or 1, and the number of files processed equals the number of staged files. The return code alone is not used, since Flake8 also returns 1 when it reports findings. If the run is not complete, every file of the run is checked in a process of its own. A file whose process shows a traceback or another return code is a tool failure and has no style value. A file with the code E999 is a parse failure.
- Radon. `radon.raw.analyze` for the line counts and `radon.complexity.cc_visit` for complexity, as in the study. Every exception is kept. A syntax or tokenizer error is a parse failure. Any other exception is a tool failure. A program without a function or class has no complexity value and is stored as missing.
- Bandit. One process per run, as in the study. A file in the `errors` list of the JSON output is a parse failure if the reason names a syntax error, and a tool failure otherwise. A file in the `metrics` block and not in the `errors` list is analyzed. No JSON output is a tool failure for the run.
- Semgrep. One process per run and rule set, as in the study (`--quiet --json --config <rule set>`), with `--metrics=off`, `--disable-version-check` and `--time` added. A file in `paths.scanned` is analyzed. A file with an entry of a parsing type in the `errors` list is a parse failure. Semgrep still matches rules on the part of such a file that it could parse. Any other error entry is a tool failure. The state of a program is the worse state of the two rule sets. Semgrep stops a rule on a file after 5 seconds, which depends on the load of the machine. A scan whose error list holds a timeout is repeated with `--timeout 0`, and the repeated scan is used.

Whether a program holds code. A stored program that consists only of a file path, or of one line of text shorter than 80 characters without `def` and `import`, holds no code. This is the rule `short_file` of `r3_stats.py`. Such a text can parse as a Python expression.

The Semgrep registry gives a rule set no version number. `semgrep_rulesets.csv` stores the SHA-256 of each rule set file as served by the registry before and after the scans, the number of rules that Semgrep ran, and the SHA-256 of the sorted rule identifiers. `semgrep_rules.csv` lists the identifiers. Semgrep sends nothing about the scanned files with these options.

## 2. Corrected measurements (item 5)

`quality_corrected.csv` holds the columns of `reports/r3/r3_quality.csv` from the rerun, plus the state columns. Two rules differ from the stored file. A program that Flake8 could not process has empty style columns. A program that Bandit did not analyze has empty Bandit columns, where the stored file has zero.

The rerun is compared with the stored file value by value, before the Bandit columns are emptied (`tool_compare_stored.csv`, `tool_compare_rows.csv`). Expected before the run: only the Flake8 columns of the four runs `r3-gemma3-4b-std-rep1` to `rep4` differ. For Semgrep the expectation was open, since the registry may have changed the rule sets since the study. If the Semgrep findings of the rerun differ from the stored findings, the size of the difference is reported and neither set replaces the other without a decision of the authors.

## 3. Table per tool and scanner rates (item 5)

`tool_table.csv` gives, per tool, the programs analyzed, the parse failures, the tool failures and the missing values, for all final programs and for the passing programs. `tool_table_by_config.csv` gives the programs left out per model and prompt.

Denominator of every scanner rate: the programs that parse (`ast.parse`) and hold code. Numerator: the findings on these programs. Findings that Semgrep reports on a file that Python cannot parse do not enter. `scanner_rates.csv` gives the rates per model and prompt under three denominators (all measured programs as printed before, programs that parse, programs that parse and hold code), the number of programs left out, and the two limits of the share of programs with a Bandit finding of medium or high severity (no left-out program has a finding, every left-out program has one). `scanner_values.csv` gives each scanner value of the manuscript under the old and the new denominator. The rates are descriptive. No test is added. The set of programs behind a rate differs by model and prompt.

Style, complexity and length keep their rule: programs that pass the hidden tests, one value per model, prompt and task as the mean over the passing repetitions.

## 4. Comparison of models on common tasks (item 6)

Data: standard prompt, 19 panel models, the 52 tasks that every panel model passes in all five repetitions, and the 77 tasks that every panel model passes at least once. Value per model and task: mean over the passing programs.

- Friedman test with tasks as blocks, 18 degrees of freedom, and Kendall's W, for four measures: style findings per 100 logical lines with all codes, the same without the four whitespace codes, mean cyclomatic complexity, and logical lines. The test for logical lines is new.
- Post hoc, exploratory, chosen after the omnibus results were known. One method: the paired Wilcoxon signed-rank test over the 52 tasks for each of the 171 pairs of models. Zero differences are dropped. The p value comes from the normal approximation with tie correction and without continuity correction. It is 1 when all differences are zero. Holm correction over the 171 pairs, one family per measure, which gives 684 tests in four families. Reported: the number of pairs with a Holm p below 0.05 per measure. Single pairs are not named as findings.
- Ties. The Friedman test, the post hoc tests and the tests of section 5 take their ranks from exact values. A task value is a fraction of whole numbers (logical lines, findings, and the sum of the complexities of the blocks), so equal values and equal differences tie, and a difference is zero only if it is exactly zero. Means, medians and intervals use the float values.
- Description: median, first and third quartile, and mean of the 52 task values for each model and measure (`quality_models_common.csv`, also for the 77 tasks).

## 5. Comparison of prompts for the code measures (item 10)

Estimand: for each model, the mean over its tasks with a passing program under both prompts of the task value under the secure prompt minus the task value under the standard prompt. Then the unweighted mean over the 19 panel models, and separately over the 7 conference models. Measures: logical lines, mean complexity, style without the whitespace codes.

- Test, as before: paired Wilcoxon signed-rank test with the Pratt rule per model, Holm over the 19 panel models and over the 7 conference models, per measure.
- Interval: 95% percentile interval from 20,000 draws of the 386 tasks with replacement. One draw is used for all models, and each model mean is computed on its tasks in the draw. The models are held fixed. The same draws give an unadjusted interval for each model.
- By task set: the same mean on the v1 tasks and on the v2 tasks of each model, with intervals from the same draws, and the difference v1 minus v2. A model without a task of a set in a draw is left out of the mean of that draw. The number of such draws is stored.
- The comparison conditions on tasks that pass under both prompts. That set depends on the prompt. The difference describes solved tasks.
- No reading of the programs and no count of syntax elements is part of this analysis.

## 6. Earlier values that the correction changes

Every statistic is computed twice with the same code, on the stored and on the corrected measurement (`quality_values.csv`, columns old and new). The values on the stored measurement are compared with `reports/r3/r3_quality_prompt.csv`, `reports/r3_fb3/stats_c20_friedman.csv` and `reports/r3_fb3/stats_c20_rules.csv` (`quality_checks.csv`). The three rules of `fb3_stats_c20.py` for the step from five programs to one value are repeated on the corrected values (`quality_rules.csv`).

## 7. Seeds, draws, rounding

Base seed 6170243 in `fb5_quality.py`. Offset 1: the task draws of section 5, used for all measures and both groups of models. 20,000 draws. Each output row with an interval stores seed and draws. Values are computed unrounded and rounded once, halves away from zero, to the printed precision. A p value is printed with two decimals from 0.01 upward, with three below, and as "< 0.001" below that.
