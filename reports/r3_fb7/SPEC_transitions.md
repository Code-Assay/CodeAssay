# Specification: stability states of the initial and the final programs

Script: `scripts/ext/fb7_transitions.py`. Outputs: `reports/r3_fb7/transitions_*.csv` and `NUMBERS_transitions.md`.

Run from the root of the repository: `.venv/bin/python scripts/ext/fb7_transitions.py` (option `--no-write` computes and prints only). Run time about 3 seconds. Two runs wrote the same bytes.

## Status

This analysis was specified after the results of the study were known. First values had been computed in scratch form before this specification and the script were written. The analysis is a description. It holds no test of a hypothesis and no p value. Nothing here replaces a planned result of the study.

## Question

The article reports the share of tasks with a mixed outcome over the five repetitions for the initial and for the final programs. Equal shares are a net value. The question is how many pairs of configuration and task change their state between the initial and the final programs.

## Estimand and unit

Unit: a pair of configuration (model and prompt) and task. There are 52 configurations and 386 tasks, so 20,072 pairs. Each pair has five initial programs and five final programs, one of each per repetition, graded on the hidden tests.

State of five outcomes: pass in all five, mixed (one to four passes), fail in all five.

Estimand: the table that crosses the state of the initial programs (rows) with the state of the final programs (columns), pooled over all pairs. From it:

- pairs mixed for the initial programs, pairs mixed for the final programs, pairs mixed for both;
- the two gross flows: mixed initially and constant finally, constant initially and mixed finally, each split by the constant state;
- the final-mixed pairs without a second call in any repetition.

The initial outcome is `initial_hidden_pass` and the final outcome is `final_hidden_pass` of `reports/r3/r3_cells.csv`. In a cell without a second call the two programs are the same file and the two outcomes are equal.

## Tables

- `transitions_pooled.csv`: the nine cells and the derived counts for all 52 configurations, the panel (38), the conference models (14), each prompt, the panel by prompt, each of them for all tasks, the published tasks (v1) and the new tasks (v2). Further rows: all 52 without the pairs that hold a restarted cell, only those pairs, the 48 configurations without the two models with replies that hold only a file path, and the pairs by the number of repetitions with a second call (none, one to four, five).
- `transitions_configs.csv`: the same columns per configuration and task set (156 rows).
- `transitions_direction.csv`: per task set, the number of configurations with fewer, more and equally many mixed tasks for the final programs, the medians of the two shares over the configurations, and the largest fall and rise.
- `transitions_final_mixed_by_second_call.csv`: the final-mixed pairs in five classes by where a second call was made, crossed with the initial state.
- `transitions_second_grading.csv`: the state of the final programs under the second grading of `r3_cells.csv` (`final_hidden_pass_regrade`), as a yardstick for grading noise.
- `transitions_intervals.csv`: see below.

## Restarted cells

In 465 cells a restart after a failed second call discarded a first program (`reports/r3_fb3/protocol_c14_cells.csv`, 518 programs). The initial program of such a cell is the program of the later start. A pair is marked when it holds at least one such cell. The pooled table is given again without the marked pairs.

## Intervals

No interval belongs to the gross flows in the text. The net change (share of mixed pairs for the final programs minus the share for the initial programs, in points) is stored with three percentile intervals at the 95% level. Each row of the file names what is resampled:

1. tasks drawn with replacement (386), the 52 configurations fixed, 20,000 draws, seed 4170529 + 1500. The same draw of tasks is used for every configuration and for both programs. Six further quantities have this interval in the file.
2. models drawn with replacement (26, both prompts of a model together), the tasks fixed, 20,000 draws, seed 4170529 + 1501.
3. models and tasks drawn with replacement, 5,000 draws, seed 4170529 + 1502.

The first interval describes the choice of tasks only. If it is printed, it carries the label "over tasks, with the 52 configurations fixed", and the same sentence gives the number of configurations in which the count falls and in which it rises. The seeds were fixed before the script was run in the repository, and the values are printed as they came out.

## Reading

Allowed: the counts describe what differs between the initial and the final programs of a pair.

Three limits belong to every use of the counts.

- They do not separate the contributions of the two calls.
- A second call is made only when the initial program fails the public check, so it depends on the outcome of the first call.
- The share of mixed outcomes depends on the pass rate, and the second call raises the pass rate. Part of the flows reflects that shift. The net change falls on the published tasks and rises on the new tasks (`transitions_pooled.csv`).

Not supported by this analysis: that the second call lowers or raises the share of mixed outcomes, that it contributes little, or any use of the equal medians as evidence.

## Checks in the script

The script stops before it writes anything if a check fails (`transitions_checks.csv`): 52 configurations, 386 tasks and 100,360 cells; the initial outcome, the final outcome and the flag of the second call of `r3_cells.csv` equal to `grades.csv` of the 260 runs; no cell without a second call with two different outcomes; the counts of mixed tasks per configuration equal to `reports/r3_fb3/protocol_c7_mixed.csv`; the final states per configuration equal to `reports/r3_fb5/stability_c11_configs.csv`; 465 restarted cells and 518 discarded programs; no change of state in a pair without a second call.

## Rounding

Shares of counts are rounded once from the exact fraction, halves away from zero (`scripts/ext/fb6_rounding.py`). Limits of intervals are rounded with the same rule from the float.
