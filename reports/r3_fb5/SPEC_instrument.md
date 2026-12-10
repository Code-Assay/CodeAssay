# Specification of the instrument analyses of this group (items 16 to 19, Figure 6, mismatch M3, value U1)

Written by `scripts/ext/fb5_instrument.py`. Do not edit by hand.

These analyses were specified after the results of the study were known. First values of most of them were computed before this file existed. None of them was planned. All of them are exploratory, and every interval is unadjusted unless a family is named.

## Rules for all analyses

- Data. The 260 primary runs through `reports/r3/r3_cells.csv` (19 panel models, standard prompt, five repetitions, 386 tasks), the rerun of the 62 long-file tasks in `.agent_runs/sens_excerpt80` and `.agent_runs/sens_excerptfull`, and the single runs on HumanEval+ and MBPP+ in `.agent_runs/xb`.
- Draws. Every new bootstrap interval uses 20,000 draws. Exact tests use no random numbers.
- Level and type. 95%, two-sided, percentile interval, unless a row says otherwise.
- Seeds. Base seed 735000 plus the offset below. Every output row stores its seed and its number of draws.

| quantity | seed |
|---|---|
| c16_models | 735000 + 161 = 735161 |
| c16_tasks | 735000 + 162 = 735162 |
| c16_tasks_defined | 735000 + 163 = 735163 |
| c17_groups | 735000 + 171 = 735171 |
| c17_category | 735000 + 172 = 735172 |
| c17_rerun | 735000 + 173 = 735173 |
| c17_models | 735000 + 174 = 735174 |
| c19_tasks | 735000 + 191 = 735191 |
| c19_models | 735000 + 192 = 735192 |

- Seeds of earlier computations are used only to check that a value printed in the manuscript reproduces with the draws it was computed on: 4000 with 2,000 draws (zero-filled mean and median of the index, `r3_stats_extra.py`), 5200 plus the row index with 2,000 draws (`xb_stats.py`), 20261117 with 5,000 draws, 20261116 with 2,000 draws and 20261118 with 5,000 draws (three preliminary checks of the excerpt that had no tracked script). The subsets of item 18 use the seeds of `fb3_stats_c22.py` (20261123 + 300, + 301, + 302), because that tracked analysis is reproduced and not replaced.
- Rounding. Values are computed unrounded and rounded once, halves away from zero. A difference is taken before rounding.
- Counts as integers. Ranks and tau-b are computed on integer pass counts, so that two models with the same count are tied.

## Item 16. Discrimination index

- Index of a task: Pearson correlation over the 19 models between the pass count on the task (0 to 5) and the pass count on all other 385 tasks, standard prompt, final program. It is undefined for a task on which all models have the same count. This is decided on the integer counts.
- Reported apart: (a) the number and share of tasks with a constant outcome in each set, as counts, (b) the median, mean and quartiles of the index among the tasks where it is defined, (c) the zero-filled mean, in which an undefined value counts as zero. The zero-filled mean equals the share of defined tasks times the mean among them.
- Difference of the shares, task unit: Newcombe hybrid score interval for two independent proportions. No resampling.
- Difference v2 minus v1 of the median and of the mean among defined values, two units.
  - Models: the 19 models are drawn with replacement, the tasks are fixed, the index is computed again in each draw, and the summary is taken over the tasks that are defined in that draw. The set of defined tasks therefore changes from draw to draw.
  - Tasks: the tasks of each set are drawn with replacement within the set, the models are fixed, the index values are held fixed, and the summary is taken over the defined tasks of the draw. A variant that draws only the defined tasks is stored beside it.
- The model bootstrap is one-sided by construction for the share of constant tasks and for the zero-filled mean. A draw holds fewer distinct models, so at least as many tasks are constant as in the data. The interval of the zero-filled difference that is printed now (model bootstrap, 2,000 draws) is reproduced and stored with this note, and a task interval is stored beside it.
- The mean among defined values was added after the median interval was seen to include zero. It is reported because the zero-filled mean is built from it. It is not the basis of a claim.
- A Mann-Whitney test of the defined values over tasks is stored as a description with the models fixed.

## Item 17. Test excerpt

- The 62 long-file tasks are the v2 tasks whose public test file has more than 80 lines. The script derives them from the task files and stops if a rerun folder holds another task set.
- Primary runs. Per task, the mean over the 19 models of the five-repetition pass share, for the final and the initial program, and their difference (gain of the second call). The 62 long-file tasks and the 139 other v2 tasks are two separate groups. The interval of a difference between the groups draws each group by itself. The comparison is a description, since the groups differ in more than the excerpt.
- Primary runs, within categories: difference within each category that holds both kinds of task, weighted by the number of tasks of the category. Tasks are drawn within category and group.
- Rerun. Two arms, 19 models, five repetitions, 62 tasks. Per task, the mean over models and repetitions. All pooled quantities (final, initial, public pass of the initial program, second call made, gain of the second call, and the same without two models) use one matrix of task draws and are paired over tasks.
- Per model: the unadjusted 95% interval over the 62 tasks, and the exact two-sided sign-flip test on the per-task difference of pass counts (`signflip_exact` in `fb3_stats_common.py`), with Holm correction over the family of the 19 models.
- The paired difference of the second-call gains inside the rerun (whole file minus excerpt) is reported as exploratory and unadjusted.

## Item 18. Matched comparison of separated pairs

- The counts are those of `fb3_stats_c22.py` and are computed again here with the same subsets: 2,000 random subsets of 164 and of 378 CodeAssay tasks without replacement, each used with each of the five repetitions, exact McNemar test, Holm over the 171 pairs. The range given with a mean is the 2.5th to 97.5th percentile of the 10,000 counts. It describes the spread over subsets and repetitions and is not a confidence interval of the mean.
- Both programs are reported. The initial program has no second call.
- `instrument_c18_matching.csv` lists each dimension of the comparison as matched or not, with the file and line of the tracked code that shows it. The line numbers are looked up by the script when it runs.

## Item 19 and mismatch M3. Rank correlations

- Every tau-b is computed on integer pass counts (CodeAssay: passes of the 19 models over tasks and five repetitions; public benchmarks: problems passed in the single run).
- Intervals of single values and of differences, task unit: one draw resamples the v1 tasks, the v2 tasks, the HumanEval+ problems and the MBPP+ problems, each set by itself. The count on all 386 tasks is the sum of the v1 and v2 draws. Base and added tests of a public benchmark use the same draw of problems. All values of a draw come from that draw, so shared data stay shared.
- This differs from the stored intervals of `xb_agreement.csv`, which draw the 386 tasks without the split by set, each correlation with its own draws. That file is also computed on integer counts. Its rule is run again on integer counts (reproduction) and on float means (comparison only: a mean of per-task shares breaks some ties by rounding error), and both are stored beside the new intervals.
- Differences, model unit: delete-one jackknife over the 19 models, interval = observed difference plus and minus t(18) times the jackknife standard error. A bootstrap over the 19 models is stored beside it and is not meant for the text.
- No p value and no correction. Four differences are stored. Two are discussed in the text.
- The percentile interval of a rank correlation is not centered on the estimate, because resampling tasks adds noise that lowers tau-b. The median of the draws is stored.

## Figure 6

- A task is binned on its integer count of passes among the 95 cells (19 models times five repetitions). Bin k (k = 0 to 9) holds the tasks with 10k <= pass rate in percent < 10(k + 1). The last bin also holds 100%. A task whose pass rate lies on an inner limit (20%, 40%, 60% or 80% are the only inner limits that 95 cells can reach) is counted in the upper bin.
- `fig8_difficulty_bins.csv` holds, per task set and bin, the limits, the count, the proportion and the number of tasks on the lower limit.
- The figure is Figure 6 of the final article (`fig:difficulty`). The file name and the keys that start with `fig8` keep the figure number of an earlier text.
