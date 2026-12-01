# Specification of the analyses for items 7 to 9 and 11 to 15

Scripts: `scripts/ext/fb5_prompts.py` (items 7, 8, 9) and `scripts/ext/fb5_stability.py` (items 11 to 15). Outputs: `reports/r3_fb5/prompts_*.csv`, `stability_*.csv`, and `NUMBERS_prompts_stability.md`.

These analyses were specified after the results of the study were known. First values of most of them were computed before this file existed. None of them was planned. All of them are exploratory. Every interval is unadjusted unless a family is named. None replaces a result of the primary analysis.

## Rules for all analyses

- Data. The 260 primary runs through `reports/r3/r3_cells.csv` (26 models, two prompts, five repetitions, 386 tasks, 100,360 cells). Final outcome on the hidden tests unless stated. A configuration is one model under one prompt (52 configurations). The panel has 19 models, the conference models are 7.
- Draws. Every new bootstrap interval uses 20,000 draws of the tasks with replacement, percentile, 95%. Every new permutation test uses 100,000 permutations and p = (b + 1) / (B + 1), two-sided. Exact tests use no random numbers.
- Seeds. Base seed 4170529 plus the offset in the table below. Where a printed value is reproduced, the seed and the number of draws of the script that produced it are used, and this is stated at the value.
- Counts as integers. Ranks and Kendall's tau_b are computed on integer pass counts, so that ties are ties.
- Rounding. Values are computed unrounded and rounded once, halves away from zero, to the printed precision. Interval bounds have the decimals of the estimate. A p value has two decimals from 0.01 upward and three below. A Holm p is capped at 1.00. Where the preliminary checks quote a p value with three decimals, the three-decimal form is given in the note column of the list of numbers.
- Times. The call records give the time of every call. Only differences of times are used and written. No output holds a calendar date.

| Quantity | Seed | Draws or permutations |
|---|---|---|
| Item 7, interval of one model | 4170529 + 700 + index of the model in `configs/r3_panel.json` | 20,000 |
| Item 7, pooled difference | 4170529 + 730 (panel), + 731 (conference models) | 20,000 |
| Item 7, printed intervals | 2000 + index (95%), 3000 + index (90%), 3200 + number of models (pooled), earlier scripts | 2,000, 5,000, 5,000 |
| Item 8, limits of one model | 4170529 + 740 + index of the model | 20,000 |
| Item 9 | 4170529 + 780, 781 (later runs of the two models), 782, 783 (their primary runs) | 20,000 |
| Item 12, draws of one repetition per model | 4170529 + 1100 (all tasks), 1101 (v1), 1102 (v2) | 20,000 |
| Item 12, draws of the printed text | 1000, 1001, 1002 (`r3_stats.py`) | 2,000 |
| Item 13, permutation of the run term | 4170529 + 1200 (final, standard), 1201 (final, secure), 1202 (initial, standard), 1203 (initial, secure) | 100,000 |
| Item 14, permutation for the trend | 4170529 + 1300 | 100,000 |
| Item 15, interval of one row | 4170529 + 1400 + row (model order, standard before secure) | 20,000 |
| Item 15, printed intervals | 3300 + row (`r3_stats_extra.py`) | 5,000 |

## Item 7. Prompt differences of the single models

Value of a task for a model: share of the five repetitions that pass under the secure prompt minus that share under the standard prompt, in points. The difference of a model is the mean over the 386 tasks.

Reported, for the panel and for the conference models:

- the lowest and the highest difference over the models;
- the number of models whose printed unadjusted 95% interval excludes zero (values of `reports/r3/r3_prompt_effect.csv`, 2,000 draws), the same count with 20,000 draws, and the number expected by chance (0.05 times the number of models);
- the number of models for which the test rejects at 0.05 after Holm correction within the family (19 panel models, 7 conference models), for the exact sign-flip test on the per-task sums and for the exact McNemar test on the majority outcome;
- the number of models whose printed 90% interval lies within 2, 3 and 5 points of zero (`reports/r3/r3_prompt_equivalence.csv`, 5,000 draws, strict inequality), and the same with 20,000 draws;
- the pooled difference (mean over the models of the per-task differences) with the printed 90% interval and a 20,000-draw interval.

The script recomputes the printed intervals on their own draws and compares them with the stored files. It compares the exact tests with `reports/r3_fb3/stats_c19_prompt.csv`. No heterogeneity statistic is computed, since the models share the tasks.

## Item 8. Limits of the difference when unresolved outcomes are assigned in opposite directions

Unresolved cell. A cell whose stored final program holds only a file path (`short_file` of `r3_stats.py` returns `path`) and that has a program. In the primary analysis such a cell is a failure. No such cell passes. A second, wider set is stored for the record. It adds final programs of one short line of text and cells without a program.

For a model with N = 1,930 cells per prompt, F the passing cells and U the unresolved cells:

- lower limit = rate of F under the secure prompt minus rate of (F or U) under the standard prompt;
- upper limit = rate of (F or U) under the secure prompt minus rate of F under the standard prompt.

For the path-only set this is the primary difference minus 100 u_std / N and plus 100 u_sec / N. Every assignment of the unresolved cells gives a difference between the two limits. The limits are no confidence limits.

Outer range. The tasks are resampled 20,000 times, the same draws for both limits. The outer range runs from the 2.5% point of the lower limit to the 97.5% point of the upper limit. It covers the whole set of possible differences with at least 95% and is slightly wide.

Also stored: the difference when every unresolved cell counts as a pass under both prompts, with the two pass rates and a 95% interval. This scenario is not a limit of the difference.

Reported for every model with at least one unresolved cell.

## Item 9. The two tests on the later runs

Data: the later runs of Qwen3.6 35B and Ministral 14B with the lenient extraction rule (`.agent_runs/sens_extract`), five repetitions per prompt.

- Test on the means: exact two-sided sign-flip test on the per-task difference of the number of passes (secure minus standard). Unadjusted.
- Test on the majority outcome: exact two-sided McNemar test on the tasks that pass in at least three of five repetitions. Unadjusted.
- Intervals: difference of the mean pass rates, and difference in the share of tasks passed in most repetitions, each with a 95% interval over tasks.

The same values are stored for the primary runs of the two models.

## Item 11. Mixed outcomes

A task has a mixed outcome for a configuration if it passes in one to four of the five repetitions.

- Median, lowest and highest share over the 52 configurations, and the medians of the 38 and the 14 configurations.
- Pooled share: mixed pairs of configuration and task over all 52 times 386 pairs, and the same for the two groups of models.
- By difficulty of the task. The difficulty is the number of passes among the 95 cells of the panel under the standard prompt (19 models, five repetitions). Steps of ten points and of twenty points are formed on this integer count. The lower limit belongs to the step, and the last step holds 100%. For each step: number of tasks, and share of mixed cells among the cells of the panel under the standard prompt and among the cells of all 52 configurations.
- For the record: the share of mixed outcomes among the tasks that a configuration passes at least once. This value still depends on the pass rate.

Description only. No test.

## Item 12. Rankings from parts of the five repetitions

Panel models, standard prompt, integer number of tasks passed per model and repetition. All tasks, and the v1 and the v2 tasks alone.

Draws. One repetition is drawn for each model, 20,000 times. tau_b is computed between the drawn counts and (a) the sum of the other four repetitions of each model, (b) one other repetition of each model, drawn at random, and (c) the sum of all five, which holds the drawn run. Reported: the mean and the 2.5% and 97.5% points of the draws. The lowest draw is not reported, since it depends on the seed. The share of draws in which a model has the highest count is stored, and a tie counts for every model at the top.

Splits with the same repetitions for every model:

- one repetition against the other four (5 splits);
- one against one (10 pairs);
- two against two (15 splits);
- two against the other three (10 splits);
- for reference, k of the five against all five (the stored design, which holds the compared runs).

For each split: tau_b, the largest absolute difference between the two pass rates over the 19 models, the number of models with another rank (average ranks for ties), the largest rank shift, and whether the first model is the same. Reported per design: mean, lowest and highest.

A column "k against the other 5 minus k" is not formed. tau_b is symmetric, so one against four equals four against one and two against three equals three against two. The values share the same five runs. No interval for tau_b is formed from them.

Per model: the pass rate in each repetition, the mean absolute deviation and the largest deviation from the five-repetition mean, and the same from the mean of the other four repetitions, which is 5/4 of the former.

The script checks its values for k of five against `reports/r3_fb3/stats_c19_budget.csv` and reproduces the 2,000 draws of the printed text.

## Item 13. Observed spread over the runs against the formula

For each of four comparisons on all tasks (final and initial program, standard and secure prompt), panel models:

- formula value 100 sqrt(MS_W / 386), with MS_W the mean square within the cells;
- root mean square over the 19 models of the standard deviation of the five run pass rates;
- ratio MS_R / MS_W of the mean square between the runs of a model to MS_W. The script asserts that the squared ratio of the two values above equals this ratio;
- permutation test: the five outcomes of each combination of model and task are permuted, independently over tasks, 100,000 times. Lower-tail p, upper-tail p, and the two-sided p as twice the smaller tail, capped at 1. A Bonferroni value over the four comparisons is given.

The stored values of the earlier script (5,000 permutations, `reports/r3_fb3/stats_c21_run_term.csv`) are written beside the new ones. No design comparison for other numbers of tasks or runs is computed.

## Item 14. Order, elapsed time and trend of the repetitions

Times. All call events of `events.jsonl` in the 260 runs. Per run: first call, median call, last call. Written as hours since the first call of the model. Per configuration and per model (both prompts pooled): order of the repetitions, overlap, hours from the median call of repetition 1 to that of repetition 5, hours between repetitions.

Trend test.

- Unit: the model, with the two prompts averaged. p_k is the mean of the two pass rates in repetition k.
- Statistic: least-squares slope on the repetition index, sum over k of (k - 3) p_k / 10, in points per repetition.
- Null distribution: the five outcomes are permuted within each combination of model, prompt and task, independently over tasks. Two-sided.
- Family: 26 models, Holm.
- Check: the same test with the median call time of the repetition as the regressor, in points per 24 hours. This is a check and no second family.
- Power: for each model, the quantile 1 - 0.05/26 of the absolute slope under the permutation is stored. It is the smallest slope that could give a Holm p below 0.05.

Pooled slope: mean of the 26 model slopes, same permutations, with a 95% interval as the estimate plus and minus 1.96 permutation standard deviations, and a two-sided p.

Description without a test: the slopes of the 52 configurations (their p values and a Holm correction over 52 are stored for comparison with the preliminary checks), the change from the first to the fifth repetition, and the largest difference between two repetitions of a configuration with the model, the prompt and the repetitions concerned. The prompt difference of Qwen3.6 35B is also given without repetition 4.

For the phrase "two runs of the same day": hours between any two repetitions of a configuration, the number of pairs less than 24 hours apart, and the number of pairs whose median calls fall on the same date in UTC. Only counts are written.

## Item 15. Rerun of the conference models against the conference run

Per row (7 models, 2 prompts), 185 published tasks. Value of a task: number of passes in the five repetitions of the rerun minus five times the outcome of the conference run.

- Printed 90% interval, recomputed on its own draws, and the 95% interval on the same draws.
- 90% and 95% intervals with 20,000 draws.
- Exact two-sided sign-flip test, unadjusted and with Holm correction over the 14 rows. Exact McNemar test on the majority outcome, the same.
- For comparison: paired t test, and a bootstrap p as twice the smaller share of resampled means on either side of zero.
- Number of tasks with a nonzero difference and their direction, whether a printed bound is exactly zero, and the share of resampled means that are exactly zero.

The interval is a percentile bootstrap interval. It is not obtained by inverting the sign-flip test.
