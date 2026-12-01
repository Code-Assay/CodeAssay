# Specification of the added analyses on correctness (RQ1.1)

Scripts: `scripts/ext/fb5_correctness.py` (sections 1 and 2) and `scripts/ext/fb5_pubfail_estimate.py` (sections 3 and 4). Outputs: `reports/r3_fb5/correctness_*.csv` and `NUMBERS_correctness.md`.

## Status

These analyses were specified after the results of the study were known. First values of most of them had been computed before this file was written. All of them are exploratory. Every interval is unadjusted unless a family is named. No analysis here replaces a planned result. Section 3 replaces the estimate of an earlier added analysis (`reports/r3_fb3/pubfail.md`), and the earlier values stay in that file and in `correctness_c4_estimators_compared.csv`.

The scripts read tracked tables and the stored grades. They run no program and call no model. They write only into `reports/r3_fb5/`. A second run gives the same files byte for byte.

## Common rules

- Seeds. Base 5170931 with a fixed offset per quantity, listed below. Draws that reproduce a stored value keep the seed of the script that produced it.
- New bootstrap intervals use 20,000 draws, percentile, 95%, unless stated.
- Values are computed unrounded and rounded once, halves away from zero.
- Exact tests stay exact (`signflip_exact` of `fb3_stats_common.py`, exact McNemar).

| Quantity | Seed | Draws |
|---|---|---|
| First-place shares of the manuscript (task bootstrap) | 6000 (`r3_stats_extra.py` section 12) | 2,000 |
| Interval of the top pair, stored form | 20261123 + 100 (`fb3_stats_c19.py`) | 2,000 |
| Interval of the top pair, check | 5170931 + 12 | 20,000 |
| Long run of the first-place shares | 5170931 + 11 | 200,000 in 100 blocks |
| Category draws | 20261123 + 220 (`fb3_stats_c21.py`) | 2,000 (5,000 for the pooled prompt difference) |
| Pooled prompt difference, task draws | 3219 and 3207 (`r3_stats_extra.py` section 8) | 5,000 |
| Failing public tests, all tasks | 5170931 + 41 | 20,000 |
| Failing public tests, v1 and v2 | 5170931 + 42 and + 43 | 20,000 |
| Simulation of the draw rule | 5170931 + 44 | 100,000 |
| Failing public tests, single tests as the unit (check) | 5170931 + 45 | 20,000 |
| Failing public tests, pairs of cell and test as the weight | 5170931 + 46 | 20,000 |

## 1. The two leading models

Data: `reports/r3/r3_cells.csv`, 19 panel models, standard prompt, 386 tasks, final program, hidden tests.

Direct comparison. The value of a task is the number of passes of Gemma 4 31B minus that of Qwen3.5 397B over the five repetitions. Estimate: mean difference in points. Test: exact two-sided sign-flip test. Family: the existing family of 171 pairs of panel models under the standard prompt on all tasks, Holm. No family of one is formed, since the pair was chosen because it is at the top. The unadjusted and the Holm value are both given. The interval is the stored one (percentile, 2,000 task draws) and is unadjusted. A 20,000-draw interval is stored as a check. The exact McNemar test on the majority outcome is given beside it. The script compares its values with `reports/r3_fb3/stats_c19_pairs.csv`.

First-place shares. The share is the share of task resamples in which a model has the highest pass rate, with the 19 models held fixed. The script reproduces the 2,000 draws of the manuscript. Tie rule: ranks use the method "min", so a tie at the top counts for every tied model, and the shares can add to more than 100%. Monte Carlo standard error: the binomial value sqrt(p (1 - p) / 2000), and the standard deviation of the share over 100 blocks of 2,000 draws from a separate long run. The long run uses integer pass counts, so that ties are exact. Its shares are stored and are not meant for print while the 2,000-draw values stay.

First-place shares with an explicit tie rule. The same 2,000 draws (seed 6000) are ranked on integer pass counts, so that ties are exact. A draw with two or more models at the top is counted as a tie and credited to no model. Reported per model of the ranking table: the share of draws in which it is alone in first place, the rank interval on integer counts, and the printed values beside them. The share of tied draws and the binomial Monte Carlo standard errors are given. The generator is continued to 20,000 draws for comparison. Outputs: `correctness_c1_first_place_ties.csv` and `correctness_c1_first_place_ties_summary.csv`.

The same rule is applied to the 2,000 category draws of section 2 (seed 20261123 + 220). The pass rate of a draw, multiplied by the numbers of drawn tasks of the two sets, is an integer that is compared between the models, so ties are exact. Output: `correctness_c2_first_place_category_ties.csv`.

## 2. Resampling by category, and the batch correlation

Clusters. Ten categories in each task set, 20 in all. One draw takes 10 of the 10 categories with replacement within v1 and within v2 and keeps all tasks of a category together. The pass rate of a draw holds the set weights at 185 and 201 of 386. The draws are those of `fb3_stats_c21.py`, so the printed ratios and shares are reproduced. The category standard error of a quantity is the standard deviation over the first 2,000 draws. For the pooled prompt difference it is taken over 5,000 draws, as in the stored summary.

Interval. No percentile interval is used for a single comparison. The category interval is the estimate plus or minus t(18) times the category standard error times sqrt(10/9). The factor corrects the bootstrap variance of ten clusters, which is too small by 9/10. For 90% intervals the 95% point of t(18) is used. For a comparison on the 185 published tasks alone there are ten clusters and 9 degrees of freedom. The percentile form is stored beside it for comparison with the earlier files.

A standard error from 18 degrees of freedom has a relative standard deviation of about 17%. Ratios of category to task standard errors for single models or pairs are therefore noisy, and a ratio below one is not read as negative dependence.

Reported as counts.

- Of the 171 pairs, the number whose 95% interval excludes zero under the task bootstrap (seed 6000), under the category percentile form, and under the category t form. The pairs whose reading changes are listed.
- The same for the 18 pairs of adjacent ranks.
- Rank intervals (percentile over the draws) that differ between the two schemes.
- Prompt difference of each of the 26 models. The task interval is the printed one (`reports/r3/r3_prompt_effect.csv`). The category interval is the t form. Models whose relation to zero changes are named.
- Pooled prompt difference of the panel, 90% and 95%.
- Counts of models inside the exploratory margins of 2, 3 and 5 points. Task form: the stored 90% intervals (`r3_prompt_equivalence.csv`, `r3_bridge_equivalence.csv`). Category form: the t interval at 90%.
- Tipping factor. For a difference d with task standard error s (standard deviation of the per-task difference over the square root of the number of tasks), the factor is |d| / (1.96 s). It is the factor by which the task standard error would have to grow for a 95% interval to reach zero. It needs no cluster draw. It is compared with the largest ratio of category to task standard errors seen for a model and for a pair.
- Exact sign-flip test on the 20 category totals. The per-task integer differences are summed within each category of each set, and the sign of each total is flipped. Holm over the 171 pairs, and over the 19 panel models and the 7 conference models for the prompt. With 20 units the smallest possible two-sided p is 2 / 2^20, and the test has little power after correction over 171 pairs. It is reported so that every computed alternative is on record. It is not proposed as a replacement of the task-level tests.

Intraclass correlation. Value per task: pass rate averaged over the 19 models and five repetitions, standard prompt. Groups: the five drafting batches of the 201 v2 tasks (`audit/v2/spec_register.csv`). Estimator: one-way random effects with unbalanced groups, ICC = (MSB - MSW) / (MSB + (n0 - 1) MSW), n0 = (N - sum n_i^2 / N) / (k - 1). Interval: inversion of the F distribution of MSB / MSW with k - 1 and N - k degrees of freedom and n0 in place of a common group size. The same is computed after the category means are removed, since each category was drafted in two batches, and for the categories within each set.

## 3. Failing public tests, estimator

Sample, unchanged (`fb3_pubfail.py`, lines 262 to 282). Frame: 439 public tests that fail in all three reruns of at least one program. The 30 tests with the most cells are a census. From the other 409 tests, 50 were drawn by a shuffle with at most two tests per task. They lie on 46 tasks.

Target. The share of the 2,698 covered cells in each class, where a cell is split evenly over its repeated failing tests. Let x be the split-cell weight of a test, H_c the weight of class c in the census, W_R the known weight of the 409 tests, W = H + W_R, and s the random sample.

share_c = [ H_c + W_R * sum over s of x 1(class = c) / sum over s of x ] / W

This is a stratified estimator with a ratio estimate in the random stratum, scaled to the known cell total of that stratum. The sampled tests carry equal weights. A simulation of the draw rule (100,000 repetitions) gives the inclusion probability of a test by the number of tests of its task, to show how far the cap of two per task moves it from 50 / 409. The three shares add to 100%.

The earlier estimator let a sampled test stand for all tests of its task. With one sampled test in 42 of 46 tasks this estimates a share of tests within the task and not a share of cells. It is reproduced by a call to `fb3_pubfail.estimate` and kept as superseded.

Interval. 20,000 draws of the 46 sampled tasks with replacement, tests of a task kept together, census held fixed, percentile. No finite population correction is applied (50 of 409 tests), so the interval is slightly wide. Check: linearization of the ratio with task clusters and t(45). Also stored: the interval when single tests are drawn, the range when one sampled test is left out, the effective number of sampled tests, and the share of draws without a third-class test in the random part.

Both strata are reported separately (census shares, and the ratio in the random stratum with its interval). Estimates within v1 and within v2 use the same estimator inside the task set.

Other forms that were computed are stored in `correctness_c4_estimators_compared.csv`: the earlier estimator, the same with tasks weighted by inverse simulated probability, the ratio with inverse simulated probabilities of the tests, the weight 409/50 with estimated and with known total, the estimate post-stratified by task set, each stratum alone, pairs of cell and test as the weight, and the unweighted share of tests.

Classification. The interval covers sampling only. Two bounds are computed.

- Recorded doubt. For 12 of the 80 tests a second class is stored (`class_if_doubt_resolved_other_way`). The estimate is recomputed with every doubt resolved the other way, with the doubts resolved so that the third class is smallest, and so that it is largest.
- Other programs of the same test. The classified program of a test is the stored program that fails the test in all three runs and has the fewest repeated failing tests, with ties broken by the smallest hash (`fb3_pubfail.py` lines 291 to 293, `pubfail_codebook.md` line 14). The classification also had the description, the source of the public test, the hidden test file, and the first line of the failure message of every other program that fails the test (`pubfail_codebook.md` lines 11 to 15 and 36). The other programs were not read (`pubfail.md` line 183). The script reduces the first message line of each failing program to an error type (assertion, expected error not raised, name of the raised exception, no message at the time limit). It reports the design-weighted share of the split-cell weight that shows the error type of the classified program, and the estimate when the remaining weight is all moved to the third class, or moved out of it. The split-cell weight of each program is used (its cells divided by its number of repeated failing tests). The same error type does not show the same broken rule, so these are bounds under the assumption that cells with the same error type share the class.

## 4. Split of the difference between the two grades

The difference is 100 times the number of cells that pass the hidden tests and fail a public test over all cells of the panel under both prompts (`reports/r3_fb3/protocol_c7_groups.csv`). It is treated as fixed. The part attributed to a broken stated rule is the difference times the share of the first and second class. The part attributed to public tests beyond the description is the difference times the share of the third class. The sampling interval of the shares and the two classification bounds of section 3 are carried to points. The split is approximate, since the shares are shares of a split weight and a cell that fails several tests is divided over them. The same is given for the v2 tasks with the estimate within v2. No split per model is computed.
