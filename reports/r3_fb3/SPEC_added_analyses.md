# Specification of the added analyses (written 2026-11-23, before the analyses were run)

The wording of this file was edited for the public release. The specifications, numbers and decisions are unchanged.

These analyses were added when the results of the planned analyses were known. This file fixes the question, unit, estimator, multiplicity handling and reporting of each one before the tracked scripts were written. It was written after preliminary read-only checks on the stored data, and the preliminary values of those checks are quoted below. They are not results. The results are the outputs of the tracked scripts in this folder. Any departure from this file is listed in `DEPARTURES.md` in this folder.

## 1. Main corrections to the first outline of the added analyses

1. Item 19. The sign-flip test is the right test, but it should be computed exactly and not by Monte Carlo. The per-task difference is a multiple of 0.2, so the null distribution of the sum is a short convolution. The exact value needs no seed and no number of permutations, and with one run per model it is the exact McNemar test. This was checked (preliminary check, section 3).
2. Item 19, the count of pairs. Do not replace 138 by 144 everywhere. The plan in `STUDY_DESIGN.md` named no pairwise test at all, so neither test is "planned". Report both counts, name the test at each count, and do not use the word "primary" for a test chosen after the results were known.
3. Item 21. The underdispersion that the preliminary analysis found (ratio 0.61) is present under the standard prompt only. Under the secure prompt the same ratio is 1.02 (preliminary check). The paper does not say that its formula is on the cautious side. Caching of replies is not the reason.
4. Item 21. The category-cluster interval should be reported beside the task interval, not in its place. Ten clusters per set are too few for a percentile interval, and the categories are fixed parts of the design.
5. Items 16 and 17. The stored grades already hold a stronger evaluator check than the double grading. 11,624 byte-identical programs were graded in more than one cell, in different runs, and three of them received different grades (preliminary check). This should be reported, with its limits. A full regrade on an idle machine is still the proper check and is cheap.
6. Item 7. "Bound" is not a safe label for the full-suite grade without saying which direction. The pattern "passes hidden, fails public" can only occur in cells with a second call. Within those cells it concerns 41.9% of the passing programs (preliminary check). The wording in section 6 below is what the data support.
7. Item 7. The reading sample and the requirement mapping can be one piece of work if the unit is the failing public test and not the program.
8. Item 15. Add one rule that the preliminary analyses missed and that a harness could apply: keep the second program only if it passes the public tests. It is computable from `final_public_pass`. Report "either passes" and "both pass" as the two limits for any rule that picks one of the two stored programs.
9. Item 3. Drop the distribution over all 969 triples. The statement "no item needs new model runs" in the first outline is not exact for item 3, where the first point of the item is a repeat of the pilot "if feasible".
10. Item 10. Report one interval, the design-based one, for a named finite population.

## 2. Labels used below

- Planned: named in `STUDY_DESIGN.md` section 8.
- Deviation: replaces or changes something in the plan. Belongs in Section 4.7.
- Added after the primary analysis: a sensitivity check or a further analysis that was added after the results were known. Belongs in Section 4.7 with that wording.

Almost nothing in this file is "planned". The plan in `STUDY_DESIGN.md` lists reliability, item analysis, a mixed logistic model, rank agreement, saturation and ranking strategies. It names no pairwise test, no McNemar test, no variance decomposition, no bootstrap for pass rates. Section 4.7 states this once in plain words. The preliminary analysis already notes that three plan items (saturation index, Borda ranking, top-10 overlap) have no result and no entry in Section 4.7. That gap is closed in the same edit.

General rules for every new script:

- One tracked script per analysis under `scripts/ext/`, output under a new folder such as `reports/r3_fb3/`, never into `reports/r3/`.
- One base seed per analysis, written in the script and in the output header. The seed of unit i is base plus i, with units in sorted order.
- 2,000 draws for 95% intervals, as in the paper. 5,000 for 90% intervals. 1,000 subsets for subset counts. State the number in the output.
- Every new number is derived a second time by an independent script before it enters the text. The preliminary analyses ask for the same.

## 3. Item 19. Mean pass rate against majority outcome

### Is the sign-flip test the right test?

Yes, with one change in how it is computed.

- Sign-flip test on the per-task difference of the pass share. It tests the quantity that the tables show, which is the difference of two mean pass rates over tasks with the models fixed. It uses the task as the unit, like the bootstrap of the paper. The manuscript already uses it for RQ2 and RQ3.2. Its null distribution has variance equal to the sum of squared differences, so for 386 tasks it is a valid large-sample test of a mean of zero and does not need symmetric differences.
- Task bootstrap interval of the mean difference. It carries the same information and should be reported as the interval of the effect. It is a poor source of p values for 171 pairs with Holm correction, because the smallest threshold is 0.05/171 = 0.00029 and a percentile bootstrap is not accurate that far in the tail. So the interval is the description and the sign-flip test is the test.
- Wilcoxon signed-rank test. It is not used for this comparison. It tests whether the differences are symmetric around zero, which is another hypothesis than a zero mean. The differences here take eleven values with most of the mass at zero, so the ranks are mostly ties. It would again be a test of something other than the displayed difference, which is the concern of this item.
- Mixed logistic model with task and model effects. It tests a difference in log odds given the task, not the difference in pass rates. A model with a random intercept for the task alone ignores the model-by-task component (29% of the variance), so its pairwise tests would be too optimistic. A model with that component has 7,334 random effects, many at 0 or 5 of 5. Section 4.7 already gives this reasoning and it holds. Keep it as a stated deviation. Do not add it.

### Exact computation, no Monte Carlo

The per-task difference of two models is (passes of A minus passes of B) divided by 5, an integer from -5 to 5 over 5. Under sign flips the distribution of the sum is the convolution of 386 two-point distributions. It was computed by direct convolution in a preliminary check (0.1 s for 171 pairs):

| Task set, prompt | Exact sign-flip, Holm p < 0.05 | McNemar on majority | Only sign-flip | Only McNemar |
|---|---|---|---|---|
| All 386, standard | 144 | 138 | 6 | 0 |
| v1, standard | 108 | 100 | 8 | 0 |
| v2, standard | 143 | 132 | 11 | 0 |
| All 386, secure | 146 | 140 | 6 | 0 |
| v1, secure | 112 | 98 | 15 | 1 |
| v2, secure | 143 | 134 | 9 | 0 |

The counts agree with the preliminary analysis where it gives them (144, 108, 143, 146). With one repetition per model the exact sign-flip value equals the exact McNemar value to machine precision (largest difference 2e-16 over 171 pairs).

Consequences:

- The question "how many permutations does Holm over 171 pairs need" goes away. For the record: the decisions are made at thresholds from 0.05/171 = 0.00029 down the ordered list to about 0.05/27 = 0.0019 near the 145th pair. With 10,000 permutations (the present `signflip_p`) the smallest possible value is 0.0001 and the count would depend on the seed. With 200,000 the Monte Carlo standard error is about 13% of the value at the smallest threshold and 5% at 0.0019. One pair of the 171 has a Holm-adjusted value between 0.04 and 0.06 under the standard prompt and two under the secure prompt, so a Monte Carlo count could move by one with another seed. One million permutations would be acceptable. The exact value is better and cheaper.
- The same function serves one run and five runs. The paper can then say in one sentence that one test is used throughout, and that for one run per model it is the exact McNemar test. This also gives item 22 its "same test".
- The subset analyses (1,000 subsets times 171 pairs) become feasible with the exact value. The preliminary analysis does not say how the p values of its subset table were computed. That has to be stated.
- The existing RQ2 and RQ3.2 values from `signflip_p` (10,000 permutations) should be recomputed with the exact function so that the paper has one method. The Qwen3.6 35B value of 0.0019 may change in the last digit.

### Specification

- Question. Do two panel models differ in mean pass rate on a task set?
- Unit. Task. Value per task is passes of A minus passes of B over the five repetitions, divided by 5.
- Data. `reports/r3/r3_cells.csv`, columns `model, arm, prompt, rep, task, task_set, final_hidden_pass`. Panel arm.
- Test. Exact two-sided sign-flip test on the sum of the differences, by convolution. Tasks with a difference of zero do not enter.
- Interval. Percentile interval of the mean difference from 2,000 task draws, same draws for all pairs, seed stated. Not corrected for multiplicity, and the text must say so (153 of 171 intervals exclude zero, against 144 corrected tests).
- Multiplicity. Holm over the 171 pairs within one task set and one prompt. The families are: all, v1, v2, each under each prompt. State the families in the conclusion validity paragraph.
- Resamples and seed. None for the test. 2,000 and one seed for the intervals.
- Reported. One sentence in the article text with both counts. A list of the six pairs that only the sign-flip test separates (appendix or one sentence). A second column in the RQ4.1 subset table.
- Label. Added after the primary analysis. See below.

### 138 or 144

Report both, and name one as the test for mean pass rates. Do not switch the number "in the results, the budget table and the conclusion" as the first outline proposes. Reasons:

1. The switch is made after both results are known, and it moves the count up. A reader who compares draft and plan can see this. Reporting both removes the question.
2. "Separates" is defined in the paper through the majority outcome (the article text) and is used in the subset analysis, the budget table and the cross-benchmark paragraph. Each of these has its own outcome definition. The budget table uses k of 1, 3 and 5 with a majority, which is defined for odd k only. The cross-benchmark count must use one binary outcome per item. A global replacement would break these.
3. No conclusion differs between the two tests. The order of v2 above v1 at equal size holds under both.

Rule for the text: wherever a count of pairs for five repetitions appears, give the count for the mean difference first and the majority count in brackets, each with its test named. Wherever one run per model is compared (item 22, budget table at k = 1), the two tests are the same test and one count is enough. Check that no sentence of the results makes a claim about one of the six pairs that only one test separates. This was not checked.

### How to present the change

`STUDY_DESIGN.md` section 8 names no test for pairs of models. So the honest account has three steps, and Section 4.7 gives all three:

1. The plan named a mixed logistic model and no pairwise test.
2. The first analysis used the exact McNemar test on the majority outcome. This was chosen during the analysis.
3. Later, the test on per-task differences was added, because the majority test does not test the difference that the tables show. It was added after the results of the first test were known. Both are reported, and they give the same reading.

The term "primary test" is avoided in the paper. "The test for differences in mean pass rates" says what it is without claiming a status that was not fixed in advance. The first outline says for item 19 "becomes the stated test for claims on mean pass rates", which is fine. In another place it says "primary", which is changed.

## 4. Item 21. Variance model and bootstrap

### Check of the preliminary analysis against the code

`r3_stats_extra.py` lines 303 to 327 compute the mean squares of a model-by-task layout with five repetitions per cell and the method-of-moments components exactly as the preliminary analysis writes them. The standard errors use `v_rep / b`, `v_rep / (5b)` and `(v_t + v_mt) / b`. The difference formula was recomputed by hand from its components: 2(0.07127)/386 + 2(0.03714)/1930 gives 2.02 points for five runs, and 2.37 points for one run. The preliminary analysis is correct. No arithmetic error was found.

Four points of the preliminary analysis that the paper words with care:

1. The "model" share is a variance over 19 chosen models. The text holds the models fixed. So the share describes the spread of these 19 models and is not an estimate of a population variance. Write it as a finite sum.
2. The formulas use components pooled over models. A binary outcome has a variance that depends on the pass rate, so the pooled value is an average. For a named model or pair the bootstrap value is the better one. The preliminary analysis reports 1.65 to 2.50 per model against 2.10 pooled. The text calls 2.10 and 2.02 values for a typical model and a typical pair.
3. The last component is everything that differs between repetitions of one model on one task. That includes the provider, the second call, and the two evaluators. "Repetition" as a label suggests the model alone. "Within cell" is safer.
4. The interval for the shares resamples tasks only. Say so.

### Equations the paper should print

Model, for model m = 1..a (a = 19), task t = 1..b (b = 386), repetition r = 1..n (n = 5), outcome 0 or 1:

$$Y_{mtr} = \mu + \alpha_m + T_t + (\alpha T)_{mt} + \varepsilon_{mtr}$$

with $\alpha_m$ fixed, $T_t$ and $(\alpha T)_{mt}$ random over tasks with variances $\sigma^2_T$ and $\sigma^2_{MT}$, and $\varepsilon_{mtr}$ with variance $\sigma^2_\varepsilon$ within a cell. The spread of the models is $\kappa^2_M = \sum_m \alpha_m^2/(a-1)$.

Estimators from the mean squares $MS_M$, $MS_T$, $MS_{MT}$, $MS_W$:

$$\hat\sigma^2_\varepsilon = MS_W,\quad \hat\sigma^2_{MT} = \frac{MS_{MT}-MS_W}{n},\quad \hat\sigma^2_T = \frac{MS_T-MS_{MT}}{an},\quad \hat\kappa^2_M = \frac{MS_M-MS_{MT}}{bn}$$

Variance of the mean pass rate of one model on b tasks with k runs:

$$\mathrm{Var}(\bar Y_{m}) = \frac{\sigma^2_T+\sigma^2_{MT}}{b} + \frac{\sigma^2_\varepsilon}{bk}$$

Variance of the difference of two models on the same b tasks, each with k runs:

$$\mathrm{Var}(\bar Y_{m}-\bar Y_{m'}) = \frac{2\sigma^2_{MT}}{b} + \frac{2\sigma^2_\varepsilon}{bk}$$

Then three sentences. The first term is the part from the choice of tasks and the second the part from the repetitions. The task term cancels in a difference, so a difference of two models is known more precisely than the two pass rates suggest by themselves. The formulas assume that tasks are independent draws and that a run has no shift of its own. With the estimates of the paper this gives 2.10 and 0.44 points for one model at k = 5, and 2.02 points for a difference (2.37 at k = 1).

If the run term is reported, add $R_{r(m)}$ with variance $\sigma^2_R$ to the model, and $\sigma^2_R/k$ to the first formula and $2\sigma^2_R/k$ to the second. Its estimate is zero (see below), so the printed formulas can stay as above with one sentence on the check.

### Is the category-cluster bootstrap the right dependence check?

It is a reasonable check and a weak one. Three reservations:

1. Ten clusters per set. A percentile cluster bootstrap with ten clusters is known to be unstable and tends to give intervals that are too short. The preliminary analysis says the same in one line. The paper does not print cluster intervals as if they were as reliable as the task intervals.
2. The categories are fixed. A second benchmark built by the same process would have the same ten categories. Drawing categories at random answers the question "what if other categories had been chosen", which is a wider population than the one the task bootstrap claims. Under a strict design view the categories and the two sets are strata, and stratified resampling gives a smaller standard error (preliminary analysis: 1.76 against 2.18). So the present task bootstrap, which does not stratify, already sits between the two views.
3. The intraclass correlations of 0.08 and 0.15 are for the pass rate pooled over models. Per model the median is 0.04. With about 19 tasks per category this gives a design effect near 1.7 and a standard error ratio near 1.3, which fits the 1.21 (up to 1.64) that the preliminary analysis found. The numbers are consistent.

Recommendation. Keep the task intervals as the reported intervals. Report the cluster result beside them in one sentence and one small appendix table: categories drawn whole within v1 and within v2, 2,000 draws, ratio of standard errors for a pass rate (median 1.2, largest 1.6) and for a difference of two models (median 1.15), and the statement that the rank intervals and the first-place shares change little. Add that ten clusters per set make this check imprecise. Do not replace any interval in the body. Drop the other schemes of the preliminary analysis (20 groups whole, 10 categories whole) from the paper. They measure the change of the v1 and v2 mix and would confuse.

Specification:

- Question. Do intervals widen if tasks of one category are treated as dependent?
- Unit drawn. Category within task set (10 in v1, 10 in v2), all tasks of a drawn category kept together.
- Data. `r3_cells.csv` plus `category`, `task_set`.
- Estimator. Percentile intervals and bootstrap standard errors of the pass rate per model, of the 171 pairwise differences, of the ranks, and of the pooled prompt difference.
- Multiplicity. None. It is descriptive.
- Resamples and seed. 2,000, one seed, same draws for all models.
- Reported. One sentence in 4.6, one in RQ1.1, one appendix table.
- Label. Sensitivity check added after the primary analysis.

### Dependence from the construction process

The cluster bootstrap cannot see the dependence that matters most. All 201 new tasks were drafted in the same way, from one template, from the entries of one author, and reviewed by one process. This is shared by every task in the set. No resampling inside the set can show it, because it does not vary inside the set. It is not a wider interval. It is a limit on what population the interval speaks about.

The paper states the following:

- The task intervals describe tasks that this construction process would produce, in these categories. They do not describe tasks written by other people or by another process.
- The batch of drafting is recorded and shows no dependence (intraclass correlation 0.005 in the preliminary analysis). Report this number. It is the one direct check on the drafting process that the data allow.
- No requirement families are recorded, and the similarity gate found no near-duplicates.
- Two sentences of the article should agree. The second is the accurate one.

Clusters by "kind" or "pilot result" are not added. Both are characteristics of a task, the second is a selection variable, and neither is a dependence that a reader would name.

### The mean-square ratio of 0.61

The preliminary analysis found that the pass rate of a model varies less over its five runs than independent tasks would predict, and could not find the reason. Four candidate reasons were examined in a preliminary check.

1. Caching or deterministic replies. Not the reason. Of 20,051 model-prompt-task triples with five programs, 9.8% have five byte-identical final programs and 50.6% have five different ones. The share of identical triples ranges from 0% (GPT-5.6-sol) to 45% (Llama 3.1 8B). So most replies differ between repetitions in spite of temperature 0 and a seed. Identical replies also cannot produce the effect. A cell with five identical programs adds zero to both mean squares.
2. The F approximation. It was replaced by a permutation test that shuffles the five outcomes within every model-task cell, which keeps the cell means and breaks any link between tasks within a run. The null ratio has mean 1.00 and standard deviation 0.19. The observed 0.609 has a one-sided probability of 0.006. Sixteen of 19 models are below 1, against 11.3 expected, probability 0.018. So the finding stands under the standard prompt, a little weaker than the 0.003 of the preliminary analysis.
3. The other prompt. Under the secure prompt the same ratio is 1.02, with 13 of 19 models below 1. That is what independence predicts. For the initial programs under the standard prompt the ratio is 0.77, with 12 of 19 below 1.
4. A link between task sets. The run deviations on v1 and on v2 correlate at -0.18 over the 95 runs. Small.

Reading. An effect that is present under one prompt and absent under the other, with the same models, providers, seeds and days, is unlikely to come from the provider or the harness. No mechanism was found in the record. Negative dependence between tasks within a run would need something like a fixed budget of failures per run, and nothing in the protocol works that way. The most likely reading is chance. One of three looks at the data (final standard, final secure, initial standard) gave a probability near 0.01.

The paper states that a run term was added to the model as a check, that its estimate is zero under both prompts, and that the spread over the five runs is 0.61 of the predicted value under the standard prompt and 1.02 under the secure prompt. Then: "we find no sign of a shift that is common to a run". The paper does not say that the formula is cautious or conservative. The present sentence in the article text (observed 0.70 and 0.77 against 0.98) uses the standard prompt only and gains the secure value. A reader who sees only 0.61 will ask the question that the preliminary analysis asked.

Specification for the run term: model $Y = \mu + \alpha_m + T_t + (\alpha T)_{mt} + R_{r(m)} + \varepsilon$. $MS_R = b\sum_m\sum_r(\bar y_{m\cdot r}-\bar y_{m\cdot\cdot})^2 / (a(n-1))$. Compared with $MS_W$ by the within-cell permutation test above, 5,000 permutations, one seed, for each prompt. Reported in two sentences in RQ3.1. Label: sensitivity check added after the primary analysis.

## 5. Item 22. Cross-benchmark comparison

### Is subsampling to 164 and 378 the right control?

It is the right control for the number of tasks, and that is all it controls. It should be done as the preliminary analysis did it: one repetition per model, the same test, 1,000 random subsets, mean and middle 95%. Three additions:

1. Use the exact test of section 3. With one run it is the exact McNemar test, so the method paragraph can say "the same test".
2. Say which CodeAssay outcome is the comparator. The initial program of one repetition is closest to the public runs (one call, no feedback). The final program is the outcome of the paper. Report the initial program as the equal-footing value and the final program in the same sentence. Both give about 137 at 386 tasks and about 113 to 114 at 164.
3. The public counts (53 and 67) are single realizations. The CodeAssay value has a range over repetitions and subsets and the public values have none. Say this. Do not print a range on one side and a bare number on the other without a word.

### Should the comparison control the spread of abilities?

No. State it. The spread of the 19 pass rates on a benchmark is not a nuisance to remove. It is the result of how hard the tasks are for this panel, and it is most of what the pair count measures. A control (for example a subset of CodeAssay tasks chosen to match the spread of HumanEval+) would be a constructed set that answers no question that was asked. Give the three standard deviations (18.9, 9.0, 6.1 points) and the share of items on which two models differ in one run (29%, 18%, 17%).

Two facts must stand beside the spread, because they explain part of it and neither is a merit of the tasks:

- The new tasks were selected with a pilot on three open-weight models, and relatives of these models are in the panel. A set that was tuned to leave few ceiling tasks for such models will spread such models. The paper says this in other places (the article text). It has to be said here.
- Part of the spread at the low end comes from handling of replies (path-only replies, output limit) and from the small tier at the floor on the new tasks. These are properties of the protocol and the panel.

### Is "number of separated pairs" defensible across benchmarks?

Only as a description of this panel under each protocol. The count is a function of three things: the number of items, the differences between the models on that benchmark, and the share of items on which two models disagree. It is a statement of power for 171 fixed comparisons. It is not a property of a benchmark. With a panel of 19 strong models the order of the three benchmarks could differ.

It is kept, since the paper uses it throughout, but always with its two ingredients printed beside it: the spread of the pass rates, and the standard error of a pairwise difference at the common number of items. Then a reader sees why the counts differ.

### Wording that the data support

For the results:

"With one run per model, the same test and the same number of tasks, CodeAssay separated more pairs of the 19 models than the two public benchmarks. At 164 tasks the mean count was about 114 of 171 pairs, against 53 for HumanEval+. At 378 tasks it was about 137, against 67 for MBPP+. The number of runs and the second call explain little of this difference, since one repetition and the initial program give almost the same counts as five repetitions. The pass rates of the panel are spread more widely on CodeAssay (standard deviation 18.9 points, against 9.0 and 6.1)."

For the conclusion:

"For this panel, CodeAssay separated more pairs of models than HumanEval+ and MBPP+ at the same number of tasks and with one run each. The pass rates of these models are spread more widely on CodeAssay, and the new tasks were selected with a pilot on open-weight models. The counts therefore describe how these tasks spread these models under each protocol. They do not show that the tasks or the tests of one benchmark are better, and they may differ for another panel."

Remove "less noisy" in the article text. The single-repetition result contradicts it.

Specification:

- Question. Does the difference in pair counts remain with one run, one test and equal task counts?
- Unit. Item (task or problem), one binary outcome per model.
- Data. `r3_cells.csv` (`initial_hidden_pass`, `final_hidden_pass`, panel, standard prompt) and `.agent_runs/xb/<dataset>/<slug>/samples_eval_results.json` (plus tests).
- Estimator. Count of pairs with Holm-adjusted exact test below 0.05, Holm over 171 pairs within each set. For CodeAssay: for each of 1,000 draws, one repetition per model at random and a random subset of 164 or 378 tasks. Mean and 2.5 to 97.5 percentile. Same for MBPP+ reduced to 164.
- Also reported. Standard deviation of the 19 pass rates, share of discordant items per pair (mean over pairs), per benchmark, for one run.
- Seed. One base seed, stated.
- Reported. One small table in RQ4.2 (rows: benchmark and outcome; columns: items, pairs, spread, discordant share), the two paragraphs above.
- Label. Added after the primary analysis. The rank agreement stays the planned analysis.

Four more public runs (option 3 of the preliminary analysis) are not needed. The single-repetition comparison answers the item.

## 6. Item 7. Full-suite sensitivity grade

### Selection effects in "passes hidden but fails public"

The public suite is not a neutral second measure. It was shown to the model (first 80 lines), it decided whether a second call was made, and the output of its first failing test was sent with the second call. This shapes the number in five ways.

1. The pattern is confined to second-call cells. A program that passed the public tests at the first call was kept, so it passes them at grading. Of the 2,699 panel cells, 2,695 are cells with a second call. The other 4 are public tests that gave another result at grading than during the run. So 6.1% is an average of zero in 61% of the cells and a large share in the rest. Within second-call cells, 6,434 final programs of the panel pass the hidden tests and 2,695 of them (41.9%) fail a public test (preliminary check). This is the number that describes the mechanism. The first outline and the preliminary analysis give only the 6.1%.
2. In first-call cells a public pass is weak evidence. The model saw these tests. A program can fit the shown cases and still break a rule that neither part tests. So "passes both parts" is not the same evidence as passing an unseen suite of the same size.
3. Second-call cells are selected on a failure. They hold the harder tasks and the weaker models. The second program was written with the output of one failing test, because the check stops at the first failure. Public tests later in the file were never fed back. A public failure after the second call is therefore expected to be common, and which rules it concerns depends on the order of the tests in the file.
4. The size of the drop per model follows the share of second-call cells, which runs from 9.6% (Gemma 4 31B) to 71.7% (Gemma 3 4B) under the standard prompt (preliminary check). The larger drop for the middle and lower models (1.4 to 7.1 points) is in part this arithmetic. The rank agreement of 0.965 should be read with that in mind.
5. Unstable public tests count twice. A public test that depends on timing (task297 in the preliminary analysis) can cause a second call that was not needed and then a public failure at grading.

A cleaner view of the two parts as measuring instruments is the initial program, before any feedback. Both grades are stored for every initial program. For the panel, both prompts (preliminary check): 37,530 pass both parts, 7,397 pass public and fail hidden, 3,791 fail public and pass hidden, 24,622 fail both. The 7,397 are partly an effect of having seen the public tests. The 3,791 are programs that an unseen half would have let pass while the other half catches them. This two-by-two table is printed. It needs no new grading.

### How the number must be worded

Not as "a bound" without a direction, and not as "the inflation". What can be said:

"Of the final programs of the panel that pass the hidden tests, 6.1% fail at least one public test (12.4% on the new tasks). Almost all of them come from tasks with a second call, where 41.9% of the passing programs fail a public test. A program that passed the public tests at the first call was kept, so this pattern cannot occur there. Graded on both parts, the pass rate of the panel is 56.3% in place of 60.0%. If each of these public failures reflects a rule of the description, then at least 6.1% of the programs counted as correct break a tested rule. The value is not an estimate of the pass rate under a stronger hidden suite. The model saw the public tests and received the output of one failing test, so passing them is easier than passing unseen tests of the same rules."

The phrase "at least" depends on the reading below. Until the reading is done the sentence must keep its "if".

### Is a reading needed, how large, how stratified?

Yes, a small one, because the whole interpretation rests on the public failures being real rule violations and not unstable tests, time limits, or public tests that check more than the description states.

The unit is changed. Do not sample programs. Classify failing public tests.

Step 1, automatic, no reader. Run the public suite again on the 2,108 distinct final programs behind the 2,699 cells (preliminary count), three times, without the stop at the first failure, with the 180 s limit and a cleaned environment. Record every failing test function. Drop a failure that does not repeat. This gives the list of distinct failing public tests per task and the number of cells behind each.

Step 2, reading. For a sample of failing tests, answer three questions: is the checked rule stated in the description, does any hidden test check the same rule, is the test deterministic. Sample: stratify by task set (v1 and v2) and by weight (the tests that account for the most cells, and the rest). Take all tests of the heavy stratum up to a fixed number, for example the 30 tests with the most cells, and a simple random sample of 50 from the rest, with at most two tests per task. Report the result weighted by cells, with a task-level bootstrap interval for the random part. Eighty tests at about 8 minutes each is about 11 hours for one reader.

This gives the share of the 2,699 cells in which a stated rule is broken, and it is at the same time the requirement mapping for the rules that models break in practice.

### How to sample the requirement mapping

- Largest mutant gap, or most public-fail cells. Both pick the worst tasks. The result would be read as typical and would overstate the gap. Useful only as a list of known weak tasks, labeled as such.
- Random. The only choice that supports a statement about the benchmark.

Recommendation: a random sample of tasks, stratified by task set and category, three v2 tasks per category and one or two v1 tasks per category (30 plus 15, or 20 plus 10 at the least). For each, list the rules of the description and mark for each rule whether a hidden test, a public test, both, or no test checks it. Report the share of rules that the hidden part checks, with a task bootstrap interval. If the worst cases are also wanted, give the ten tasks with the most public-fail cells in a separate sentence and call the choice purposive. The choice "tasks with the largest gap between suites" of the first outline alone would give a biased picture.

Specification of the sensitivity grade:

- Question. How do the pass rates and the order change if a program must pass both parts?
- Unit. Cell. Data: `grades.csv` of each run, `final_hidden_pass` and `final_public_pass`.
- Estimator. Pass rate per model and prompt on both parts, difference to the hidden grade, share of second-call cells per model, Kendall's tau-b between the two orders, count of pairs under the test of section 3.
- Multiplicity. Holm over 171 pairs if the pair count is given.
- Resamples. None for the rates. 2,000 task draws if an interval of the drop is wanted.
- Reported. One column in the RQ1.1 table or an appendix table, the two-by-two table of initial programs, the paragraph above.
- Label. Sensitivity check added after the primary analysis.

## 7. Item 3. Ceiling counts

The distribution of ceiling counts over all 969 triples of panel models is not a meaningful statistic for this item, and it is dropped.

- The triples are not draws from anything. The pilot used three particular open-weight models of small to medium size. A triple of three large models (median 64 ceiling tasks) is not a counterfactual pilot.
- The range from 0 to 102 mostly restates the spread of the panel, which the paper reports in other places. A reader may read "125 triples exceed 50 tasks" as a failed check of the quota, which it is not.
- It adds a table or several numbers for a claim that the paper is withdrawing.

A simpler report answers the item:

1. The claim is limited to the pilot versions. The ceiling share of the frozen tasks was not measured for the pilot models.
2. For the models of the study, the paper already has the counts under five repetitions: 0 for all 19, 16 for the large tier, 7 for the medium tier, 1 for the small tier.
3. One sentence under the pilot's own definition (three models, one run), for the three panel models closest to the pilot models: 26 to 31 of 201 over the five repetitions. It must be called an illustration with other models, chosen after the results were known.

Specification for point 3: `r3_cells.csv`, panel, standard prompt, v2 tasks, `final_hidden_pass`, count of tasks passed by all three named models within one repetition, for repetitions 1 to 5, range reported. No test, no resampling. Label: descriptive, added after the primary analysis.

On the repeat of the pilot. One point of the item is to repeat the pilot on the frozen tasks if feasible, and otherwise to treat the validation of the final tasks as incomplete. The first outline says that no item needs new model runs. For this item that is a choice and not a fact. The preliminary analysis estimates 600 to 950 calls. If the three endpoints are still served, the repeat is feasible. It would give the one number that the item asks for. It cannot change the selection. If the decision is not to repeat it, the record says "we chose not to repeat it" with the reason, and the paper states that validation of the final tasks by the pilot is incomplete. It does not suggest that the repeat was not possible unless the endpoints were checked and are gone.

Also for this item: the preliminary analysis found that the three pilot models were graded on hidden suites that are not identical for 57 of the 201 kept tasks, and that the regrade on common versions gives the same 50 and 36 tasks. If this is stated in the paper, the regrade has to be rerun in the worktree and stored. Otherwise leave it out.

## 8. Items 14 and 15. Restarts and final-program rules

### What is stored

Checked in `grades.csv`: every cell has `attempt1_public_pass`, `attempt1_hidden_pass`, `final_public_pass`, `final_hidden_pass`, `final_hidden_pass_regrade`, and the two hashes. So the hidden grade of the initial program is stored for every cell that kept one. `r3_cells.csv` carries it as `initial_hidden_pass`. Not stored: the program text and the grade of a first program that a restart discarded (518 programs in 465 cells), and the raw replies.

### Rules that pick between the two stored programs (item 15)

Computable from stored grades, panel, standard prompt, preliminary values:

| Rule | Pass rate | Largest change for one model | Tau-b with the reported order |
|---|---|---|---|
| R0. Reported: second program always replaces the first | 59.96 | | |
| R1. Initial program only | 56.51 | 15.9 points (Ministral 14B) | 0.977 |
| R2. Second program only if its reply was complete, else the first | not computed here, needs the finish reason from `events.jsonl` | small by construction | |
| R3. Second program only if it passes the public tests, else the first | 59.96 | 0.8 points | 0.985 |
| R4. Either program passes (upper limit) | 61.41 | 2.2 points | 0.977 |
| R5. Both programs pass (lower limit over second-call cells) | 55.07 | 18.0 points | 0.977 |

How they bound the effect. Any rule that keeps one of the two stored programs gives a pass rate between R5 and R4 for every model. R4 is the limit that matters for the item: no rule for choosing between the two programs could have raised the panel pass rate by more than 1.45 points, or any model by more than 2.2 points. R5 and R1 are low mainly because they give up the second call. R3 is the rule a harness could apply without seeing hidden tests, and the preliminary analysis and the first outline miss it. It changes the panel rate by 0.00 points and no model by more than 0.8.

Report for each rule: pass rate per model, the largest change, tau-b with the reported order, and the pair count under the test of section 3 for R3 only. One appendix table and two sentences. Label: sensitivity check added after the primary analysis. R1 is already in the paper as "Initial".

Truncated and empty replies:

- Second reply at the limit with text (913 cells), finish reason "error" with text (10 cells). Alternative rule: keep the first program. This is R2. Computable. The preliminary analysis found a net change of 19 passes for the 913 cells.
- Empty second response, first program kept (27 cells, 7 at the limit). Alternative: count as failure. Computable, at most 34 cells.
- First reply at the limit without text (58 cells, counted as failures). Alternative: leave the cells out. The paper already reports rates without the 927 limit cells.
- Empty first response, task restarted (70) and body without text (9). Alternative: count the cell as a failure, as the later rule does for limit replies. Computable from the events. At most 79 cells.

All of these fit in one table row each. None needs a new call.

### Restarts after a failed second call (item 14)

The 465 cells can be identified from `driver_reissue` events with a logged first program. The discarded programs cannot be graded. So only limits and an estimate are possible.

- Lower limit. The 465 cells counted as failures. Preliminary analysis: at most 0.83 points for one model and prompt.
- Upper limit. The 465 cells counted as passes. The first outline and the preliminary analysis leave this out. Without it the analysis is one-sided, since the restart may also have turned a pass into a failure. For Mistral Small 3.2 under the standard prompt (102 cells of 1,930) this limit is several points wide, and the paper says so plainly.
- Cells left out. This is not a limit. It changes the set of tasks. Report it as a third value and do not call it a bound.
- Matched estimate (preliminary analysis). It compares the 449 cells with other repetitions of the same model, prompt and task in which the initial program failed the public tests and no restart took place. It is the most informative of the four, because the lost continuation is a second call after a public failure, which is what the matched cells hold. Specify it: for each affected cell the expected final outcome is the mean final outcome of the matched cells, the difference is summed per model and prompt, and the interval comes from 2,000 draws of tasks. Sixteen cells have no match and are left out, which must be stated.

Reported: counts per model in an appendix table (cells, discarded programs), the two limits and the matched estimate per model and prompt, the effect on the order (none expected) in one sentence. Label: sensitivity check added after the primary analysis. Two sentences of the article are wrong as they stand and must change whatever the size.

One more point. A first response with an empty body that "ended near the client time limit of 300 seconds" and was restarted (70 cases) is also a reply that was replaced. The selection there is on duration. It is small, but the corrected sentence does not claim that restarts after first calls can never select.

## 9. Items 16 and 17. Evaluator and double grading

### Is eight of 100,360 enough?

Not for the sentence that the preliminary analysis proposes for RQ3.1, "the evaluator contributes little to the mixed outcomes". The two gradings ran one after the other, in the same worker, on the same machine, under the same load, with the same temporary files. They can show a failure that changes within seconds. They cannot show an effect of load, time limits, disk state or sleep that lasts for minutes, because such an effect would move both gradings together. The observation of the preliminary analysis that three of the four unexplained cells were graded in the hours after the disk-space event points in this direction.

Three more limits:

- The initial programs and all public grades were graded once.
- The public check during generation is a second evaluator with a 60 s limit. The preliminary analysis estimates about 950 checks that ran into this limit and 28 cells in which the public result during the run differs from the result at grading. This check decides whether a second call is made, so it acts on the outcome through the generation path. The double grading says nothing about it.
- The ten further gradings of the four unexplained cells have no stored output (preliminary analysis).

### A stronger check that the stored data already allow

Many programs occur in more than one cell, byte for byte, because a model repeats a reply or two models give the same program. These cells were graded in different runs, on different days, under different load. Their grades were compared in a preliminary check:

- 76,130 distinct programs by task and hash. 11,624 of them occur in more than one cell, in 35,796 cells. That is 24,172 further gradings of a program that had been graded before in another run.
- The first hidden grade differs within 3 of the 11,624 programs: two on task322 (the programs that behave randomly by design) and one on task151 (one of the four unexplained cells).
- The public grade at grading differs within 3 programs (task055, task06, task10).
- Of the 3,034 mixed triples with five stored programs, none has five identical programs. In two triples one identical program received both grades.

So across runs and days, identical programs received the same hidden grade in all but 3 of 11,624 cases. This is direct evidence on the evaluator over time, and it costs one hour. Its limit: programs that recur are probably shorter and simpler than the average, and less likely to use threads, time or random numbers. It is evidence for the recurring programs and suggests the same for the rest.

### The proper check

Regrade every distinct final program once more on an idle machine. 76,130 programs, hidden suite, one or two workers, nothing else running, a temporary directory per run, an environment without credentials, the 180 s limit, no sleep. No API call. The preliminary analysis estimates 2 to 4 hours with eight workers, so 8 to 16 hours with two. One night. About 3 to 4 hours of work for the script and the comparison. It writes a new report file and nothing else.

This regrade is part of the added analyses. It turns item 17 from "the second grade changes little" into "a third grading under controlled conditions changes n cells", and it supports the RQ3.1 sentence. The outcome to report: number of programs and cells whose grade differs from the first grading, by direction, the effect on pass rates, majority outcomes, mixed counts and the pair counts, and a majority-of-three grade as a sensitivity.

If the public suite is graded in the same pass on the initial programs (33,535 more programs that differ from the final one), the 60 s question is answered as well: how many second calls were made although the initial program passes the public tests within 180 s.

### What the paper can state

With the stored check alone: "Programs that occur in more than one cell received the same grade in all but 3 of 11,624 cases, and the two gradings of each final program differ in 8 of 100,302. No task with mixed outcomes has five identical programs. The record therefore gives no sign that grading accounts for more than a few of the 3,047 tasks with mixed outcomes. The public check during generation ran once, with a limit of 60 seconds, and its part is not measured." With the regrade the last sentence can carry a number.

Specification for item 17 as the first outline has it (second grade): `grades.csv`, `final_hidden_pass` against `final_hidden_pass_regrade`. Three alternatives: second grade, either, both. Outputs: pass rates at one decimal, changed majority outcomes, mixed counts, order of the 26 models, pair counts under both tests, the prompt test of the affected model. Rerun the tracked statistics script with a switch for the grade column into a separate folder, so that "no reported test changes" rests on a run. Label: sensitivity check added after the primary analysis. State the direction of the eight (five pass then fail, three fail then pass) and that two cells counted as failures passed 11 of 12 gradings.

## 10. Item 10. The 76% estimate

Target population to state: the 1,263 code-class survivors of the hidden suites with a stored diff, on 189 of the 201 new tasks. It is a finite list. Outside it: 1,252 string-only survivors, 81 survivors without a stored diff (the tasks with more than 40 survivors), 34 suspicious mutants, all mutants of the v1 tasks.

Interval to report: the design-based one. The sample is a stratified random sample of mutants by category with proportional allocation, without replacement. The estimator is the weighted mean of the category shares, which equals 76 of 100 under proportional allocation. Its variance is the sum over categories of $W_h^2 (1-n_h/N_h)\, p_h(1-p_h)/(n_h-1)$. Report 76% with the interval that the existing script gives for this design (68 to 84 in the normal form, 67 to 83 in the Wilson form). Pick one form and name it. The Wilson form on the effective sample size is preferred, since some strata are small. This interval is valid for the 1,263 mutants whether or not mutants of one task resemble each other. The preliminary analysis says the same and is right.

The task bootstrap interval (67 to 85) answers another question, how the share would vary over other tasks. The sample was not drawn as a sample of tasks, so it is an approximation. Give it in half a sentence or drop it. Three intervals in one paragraph raise the question of which one counts.

State in the same paragraph that no interval includes classification error, and say who classified. If the author check of item 10 is done (next section), report its result here.

After item 8 the frame is narrower than "code-changing" suggests, because functional string mutants were left out. One clause should say so.

No new computation. Label: restatement of an existing exploratory analysis.

## 11. Reading protocol for items 7, 8 and 10

A minimal protocol that a reader is likely to accept, the same for all three readings:

1. A written codebook before reading. Classes, one decision rule per class, two examples per class. Frozen after a trial on ten items that are then kept in the sample with their final class.
2. Evidence by execution where possible. For a mutant: an input on which the mutant and the reference differ, or a note that none was found after a stated search. For a failing public test: the assertion and the sentence of the description that states the rule, or "not stated". The evidence is stored with the class.
3. Two readers. At least one is an author who did not produce the first classification. Each reader works without seeing the other's class.
4. Agreement before discussion: raw agreement and Cohen's kappa with a bootstrap interval. Where one class holds most items (76% or more), add Gwet's AC1, because kappa drops when the classes are unbalanced.
5. Differences settled by discussion with a recorded reason per item. A third person decides if the two do not agree. The classes before discussion stay in the artifact.
6. The paper names who read.

Smaller variant if two full readings are not possible. One full classification, and an author who checks a random subsample without seeing the first class. The subsample should take all items of the rare classes and a random part of the common class, with the result weighted back. For the 100 mutants: all 24 that are not "stated behavior" plus 16 random of the 76, 40 in total. This must be described as a check of a subsample by one author and not as agreement between two raters. If the check finds errors, give the share and say in which direction the 76% would move.

For item 10 this also settles one open sentence of the article. The sheet of 20 is empty (preliminary analysis). Either this check is done or the sentence "One author checked the classes" is removed.

For item 8. The 234 string-only survivors of the full suites outside a `raise` statement are a complete list, so a full classification has no sampling error. At about 5 minutes each it is about 20 hours for one reader. If that is too much, take a stratified random sample of 100 by category with the finite-population correction, as for the 100 code mutants, and report an interval. The first outline says "classify the 234 by reading". It should say which of the two, and that each class rests on an executed input. The first reading of the preliminary analysis (47 of 60 "functional") was by position in the code and without execution, and the preliminary analysis says it cannot tell how many change observable behavior. That number must not enter the paper.

Classes for item 8: changes behavior that the description states; changes observable behavior that the description does not state (for example a message); no observable difference found; cannot be run.

## 12. Short specifications for the remaining computations

### Item 8. String mutants by position

- Question. How many string-only survivors lie outside an error message?
- Unit. Mutant. Data: stored diffs under `reports/v2/mutation_final/`, class from `v2_survivors_final.py`, position from the syntax tree of the reference solution.
- Estimator. Counts inside and outside a `raise` statement, per suite. Deterministic.
- Reported. Two counts per suite in one sentence or two table cells. Then the classification of section 11.
- Label. Descriptive, added after the primary analysis.
- Open choice. "Inside a raise statement" is a proxy for "message text". A string in a `raise` can be a required message, and a message can be built outside it. Say that the split is by position.

### Item 9. Mutation score variants

- Question. How much do time limits and execution problems move the score?
- Unit. Mutant. Data: `reports/v2/mutation_final/summary.csv`, and for v1 `reports/mutation_validation_tests_hidden.json` and `mutation_validation_tests.json`.
- Estimators. Reported score (killed plus time limit over total). Killed over total. Killed plus time limit plus suspicious plus known import failures over total.
- Reported. Two rows in Table 4 for both suites, the same two values for v1 in one sentence.
- Label. Sensitivity check added after the primary analysis.
- Flags. Give one "without time limits" variant. The preliminary analysis has two (time limits as undetected, and time limits removed from the denominator). The first is the simpler and the stricter one. The import-failure count of 28 is a minimum. 46 diffs could not be applied and 81 survivors have no diff, so write "at least 28". The baseline time per task was not stored, so the time limit cannot be stated in seconds, only as ten times the baseline. Time limits depend on machine load, so the count of 154 would not repeat exactly. Say so in one clause.

### Item 13. "Avoid I/O and prints"

- Question. Does any task need what the instruction tells the model to avoid, and do the programs show that models followed it?
- Unit. Task for the first part, final program for the second.
- Data. Reference solutions and tests of the 386 tasks, final programs of the panel under the standard prompt.
- Estimator. Counts by pattern search: tasks whose reference prints or reads standard input (0), tasks whose reference does file or database work (45), tasks whose tests do (75), programs on the 45 tasks with such a call (4,256 of 4,275).
- Reported. Two or three sentences in the threats. Label: descriptive check added after the primary analysis.
- Flags. Drop the comparison of pass rates between the 75 tasks and the rest. The 75 tasks lie mostly in two categories, so the difference mixes the instruction with the category, and a reader will take it as an effect. Read the 19 programs without a file call. All 19 fail, and they are the only cells where the instruction may have caused a failure. It is one hour, and without it the paragraph cannot say what they are. The pattern list must be printed in the script, since the counts depend on it.

### Item 20. Aggregation and subsets

- Question. Do the code-measure results depend on how five programs become one value, and what do the subsets hold?
- Unit. Task. Data: `reports/r3/r3_quality.csv`, `r3_cells.csv`.
- Estimators. As in the paper (Friedman with Kendall's W on the common set, Wilcoxon signed-rank with Holm per measure for the prompt contrast), repeated under three rules: mean over passing repetitions, first passing repetition, tasks with five of five passes under both prompts. Composition of each subset by task set and category, and its size per model.
- Multiplicity. As in the paper, Holm over 19 and over 7 models per measure.
- Reported. The rule in two sentences in 4.6. One appendix table of subset sizes and the share of v1 tasks per model. One sentence that the three rules give the same reading.
- Label. Clarification, plus a sensitivity check added after the primary analysis.
- Flags. The Wilcoxon test is right here, since the measures are not binary and the claim is about a shift. The subsets differ between models (93 to 339 tasks), so the 19 contrasts are not on one population. The claim should be worded per model. The 77-task script lies outside the worktree and must move in.

## 13. Summary table

| Item | Analysis | Role | From stored data | Hours | Main risk |
|---|---|---|---|---|---|
| 3 | Ceiling counts of frozen tasks under the pilot definition for three related panel models, tier counts as in the paper | descriptive, added after the primary analysis | yes | 2 | Read as validation of the quota. The three models are a choice made after the results. |
| 3 | Repeat of the pilot on the frozen tasks | optional | no, about 600 to 950 calls | 3 plus approval | Endpoints may be gone. The record must not call it infeasible without a check. |
| 7 | Grade on both parts, per model, with share of second-call cells and the two-by-two table of initial programs | sensitivity | yes | 4 | Read as an estimate of the true pass rate. The public tests were seen. |
| 7 | Rerun of public suites on 2,108 programs, classification of failing public tests | reading | yes, machine time and a reader | 3 plus 11 | Unstable tests. One reader only. |
| 7 | Requirement mapping on a random stratified sample of tasks | reading | yes | 8 to 15 | A purposive sample presented as typical. |
| 8 | Split of string-only survivors by position | descriptive | yes | 1 | Position is a proxy for the role of the string. |
| 8 | Classification of non-raise string survivors of the full suites with executed inputs | reading | yes | 8 (sample of 100) to 20 (all 234) | Classes without execution. Reader independence. |
| 9 | Score with time limits as undetected, and with execution problems as detected | sensitivity | yes | 2 | Import failures are a minimum count. Time limits depend on load. |
| 10 | Author check of 40 mutants, one named interval | check of an existing analysis | yes | 3 to 4 | The sentence on the author check stays unsupported if the check is not done. |
| 13 | Counts of tasks and programs with file or database work, reading of 19 programs | descriptive | yes | 2 | Pattern search taken as proof of no effect. |
| 14 | Restart cells: counts, two limits, matched estimate | sensitivity | yes (counts and limits). The discarded programs cannot be graded. | 6 | One-sided limit. The matched estimate rests on few cells. |
| 15 | Pass rates under rules R1 to R5 and for empty and truncated replies | sensitivity | yes | 5 | Too many columns. R4 and R5 are limits and not rules. |
| 16, 17 | Grades of identical programs across runs | sensitivity | yes | 1 | Recurring programs are simpler than the rest. |
| 16, 17 | Full regrade of distinct final programs on an idle machine | sensitivity | yes, one night of machine time, no calls | 4 | Writes a new report file. Credentials must be out of the environment. |
| 17 | Statistics under the second grade, either, both | sensitivity | yes | 3 | The second grade is not an independent repeat. |
| 19 | Exact sign-flip test on per-task differences, Holm over 171, with task intervals | test for mean pass rates, added after the primary analysis | yes | 5 | Presented as primary after the results. Count switched in some places and not in others. |
| 20 | Aggregation rules and subset composition | clarification and sensitivity | yes | 4 | Per-model subsets read as one population. |
| 21 | Equations, run term under both prompts with a permutation test | sensitivity | yes | 4 | The 0.61 reported alone, or read as "cautious". |
| 21 | Category-cluster bootstrap within task set | sensitivity | yes | 4 | Ten clusters per set. Must not replace the task intervals. |
| 22 | One repetition against the public run, same test, at 164 and 378 items, with spread and discordant share | added after the primary analysis | yes | 5 | Read as quality. Public counts have no range. |

Total without the optional pilot: about 85 to 105 hours, of which 30 to 50 are reading.

## 14. Analyses that are dropped

1. Item 3. The distribution of ceiling counts over all 969 triples, and the medians within tiers. It adds numbers for a claim that is being withdrawn.
2. Item 3. The "22 of 36" regrade as a check. The first outline already drops the reading. Either one sentence says what it is, or it is removed.
3. Item 13. The pass-rate comparison between tasks with and without file work.
4. Item 19. The Wilcoxon and paired t columns of the preliminary analysis. They were checks for the analyst. One test and one complementary test are enough.
5. Item 21. The cluster schemes that draw 20 groups or 10 categories whole, and the stratified variant. Also the cluster intervals of the variance shares. One cluster scheme, three numbers.
6. Item 21. The intraclass correlations by "kind" and "pilot result".
7. Item 22. The v1 and v2 columns of the equal-size table in RQ4.2. They belong to RQ4.1. The item asks about CodeAssay against the public benchmarks.
8. Item 22. Four more public runs.
9. Item 10. Two of the three intervals.
10. Item 9. The second "without time limits" variant.
11. Item 15. Per-model columns for the limits R4 and R5 in the body. Give the largest change and keep the table in the appendix.
12. Item 14. Per-model tables in the body. One appendix table.
13. Item 12. The descriptive check of pass rate by precision within tier (option 3 of the preliminary analysis). The first outline does not include it, and it stays out.

## 15. Choices left open by the preliminary work, or made in a way that is not followed

| Source | Choice | This specification |
|---|---|---|
| Preliminary analysis, item 19 | 200,000 Monte Carlo permutations | Use the exact distribution. |
| Preliminary analysis, item 19 | Subset counts under the mean-difference test, method of the p value not stated | State it. Exact test. |
| Preliminary analysis, item 19 | "Primary test" | Not a status that can be given after the results. Name the test by what it tests. |
| Preliminary analysis, item 21 | Lower-tail F probability 0.003 for the run term | Permutation test gives 0.006. Standard prompt only. Secure prompt 1.02. |
| Preliminary analysis, item 21 | "The formula seems to be on the cautious side" | Not supported once both prompts are seen. |
| Preliminary analysis, item 21 | Cluster intervals of first-place shares and rank intervals printed like the task ones | Ten clusters. Report ratios, not new intervals. |
| Preliminary analysis, item 22 | Final program or initial program as the comparator | Initial program as the equal-footing value, final beside it. |
| Preliminary analysis, item 22 | "The spread explains the gap" | The data are in line with it. It is not tested. Write "seems to". |
| Preliminary analysis, item 7 | "Upper bound on the inflation that the public tests can reveal" | Direction unclear. Use the wording of section 6. |
| Preliminary analysis, item 7 | Reading sample of 100 programs | Classify failing public tests, weighted by cells. |
| Preliminary analysis, item 7 | Mapping for the 31 tasks with the largest gap | Random stratified sample. Worst cases only as a labeled list. |
| Preliminary analysis, item 8 | Projection "about 180 functional literals" | From a reading without execution. Not for the paper. |
| Preliminary analysis, item 9 | Two variants without time limits | One. |
| Preliminary analysis, item 10 | Reading of "the 20 plus a random 20" | Stratify by class: all rare classes, a random part of the common class. |
| Preliminary analysis, item 14 | "Upper bound" equals all 121 passes credited to the restart | One-sided. Add the other limit. |
| Preliminary analysis, item 14 | Cells left out as a sensitivity | Fine as a value. Not a bound. |
| Preliminary analysis, item 15 | Rules (a), (b), (c) | Add the rule "second only if it passes the public tests" and the lower limit. |
| Preliminary analysis, item 16 | "8 of 100,302 and 28 of about 100,000 are the measured size of the variation" | They measure variation within one session. Add the cross-run comparison and the regrade. |
| Preliminary analysis, item 17 | "Cannot move at the reported precision" for intervals, variance shares, Fleiss kappa | Run it. The script switch is small. |
| Preliminary analysis, item 3 | Three "relatives" of the pilot models | Acceptable as an illustration if named as chosen after the results. |
| First outline, general statement | "No item needs new model runs" | True for the analyses. For item 3 it is a choice. |
| First outline, item 7 | "Label the full-suite grade as a bound" | Say which statement holds, with its condition. |
| First outline, item 14 | "These cells left out, and counted as failures" | Add counted as passes and the matched estimate. |
| First outline, item 15 | "For example, keep the first program when the second reply is truncated" | Fix the list of rules now (R1 to R5 plus the reply cases). |
| First outline, item 21 | "Add a category-cluster bootstrap" | Within task set, beside the task intervals, with the note on ten clusters. Add the run term under both prompts. |
| First outline, count of pairs | 144 replaces 138 in results, budget table and conclusion | Report both. Keep the outcome definition of each place. |
