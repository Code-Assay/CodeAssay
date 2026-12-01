# Specification: failing public tests, sampling design, weights and intervals

Script: `scripts/ext/fb6_pubfail_design.py`. Outputs: `reports/r3_fb6/pubfail_*.csv` and `NUMBERS_pubfail_design.md`.

Run from the root of the repository: `.venv/bin/python scripts/ext/fb6_pubfail_design.py` (option `--no-write` computes and prints only).

## Status

These analyses were specified after the results of the study were known. The classes of the 80 sampled tests, the estimate of the earlier round and its intervals were known when this specification was written. First values of most quantities below had been computed in scratch form before the script was written. The analyses are exploratory. No interval is adjusted for multiplicity. Nothing here replaces a planned result of the study.

The script first checks that its inputs are present (`need_inputs` of `fb3_pubfail.py` and `need` of `fb6_inputs.py`) and stops before it writes anything if they are not. It reads `reports/r3_fb3/pubfail_runs.csv`, `pubfail_classes.csv`, `fb3_pubfail_sample.csv`, `fb3_pubfail_messages.csv`, `protocol_c7_groups.csv` and the stored grades, through `step1`, `draw_sample` and `load_classes` of `scripts/ext/fb3_pubfail.py`. It reads the stored estimate of the earlier round in `reports/r3_fb5/` for comparison only. It runs no program and calls no model. It writes only into `reports/r3_fb6/`. The script `fb5_pubfail_estimate.py` and its outputs are unchanged and remain the record of the earlier estimate.

## 1. The sampling design

Source: `draw_sample` in `scripts/ext/fb3_pubfail.py`, seed 20261123.

- Population: 439 public test functions that fail in all three reruns of at least one program, on 216 tasks. The study variable of a test is its cell weight x. A cell with k repeated failing tests gives 1/k to each of them. The weights sum to W = 2,698 covered cells.
- Certainty stratum: the 30 tests with the most cells (ties by task and test name), on 23 tasks, weight 937.633. Every one of them is in the sample. It is a census and has no sampling error.
- Random stratum: the other N = 409 tests on 207 tasks, weight W_R = 1,760.367. Tasks by their number of tests in this stratum: 89 with one, 60 with two, 40 with three, 13 with four, 3 with five, 1 with six, 1 with seven.
- Draw: the 409 tests are sorted by task and test, shuffled once, and read in that order. A test is skipped when two tests of its task are already taken. The reading stops when 50 tests are taken. Tests of the certainty stratum do not count toward the limit of two.
- Equivalent statement: a test can be taken if it is among the first two tests of its task in the shuffled order. The sample is the first 50 such tests. There are always 325 such tests, so the size is fixed at n = 50. The design is of fixed size, without replacement, with unequal probabilities.
- Real draw: 51 positions read, 1 test skipped, 50 tests on 46 tasks (42 tasks with one test, 4 with two).

## 2. Inclusion probabilities

First order. Give each of the 409 tests an independent uniform time, so that the shuffled order is the order of the times. A test at time u, in a task with m tests, is taken if at most one other test of its task is earlier and fewer than 50 tests were taken before u. With S(u) the number of tests taken before u from the other 206 tasks, S(u) is the sum over those tasks of min(Bin(m_s, u), 2), and

    pi(m) = integral over (0, 1) of [ (1-u)^(m-1) P(S(u) <= 49) + (m-1) u (1-u)^(m-2) P(S(u) <= 48) ] du.

The distribution of S(u) is a convolution of 206 three-point distributions. The integrand is a polynomial of degree at most 408. The integral is computed with 260 Gauss-Legendre nodes, which is exact for this degree up to rounding. The probability depends only on m.

Second order. For two tests of one task with m tests, pi_ij = 2 times the integral of v (1-v)^(m-2) P(S(v) <= 48) dv. For tests i and j of different tasks with a and b tests, with i at time u before j at time v, K the number of other tests of the task of i before v, c the number of other tests of the task of j before v (0 or 1), and S'' over the other 205 tasks, the integrand is P(c) times [ P(K = 0) P(S'' <= 48 - c) + P(K >= 1, at most one other test of the task of i before u) P(S'' <= 47 - c) ], integrated over u < v, plus the same term with the roles exchanged. The inner integral over u uses 8 nodes, which is exact.

Checks, all enforced by the script: the 409 values of pi sum to 50 within 1e-9. For every test the sum of pi_ij over the other 408 tests equals 49 pi_i within 1e-8. The pi_ij of all ordered pairs sum to 2,450. pi_i pi_j minus pi_ij is positive for every pair. Two simulations are compared with the exact values: 2,000,000 draws of a vectorized form of the rule (seed 6170931 + 1), for single tests and for all 83,436 pairs, and 200,000 literal replays of the loop of `draw_sample` with `random.Random` shuffles (seed 6170931 + 2).

Files: `pubfail_inclusion_exact.csv` (by number of tests of the task), `pubfail_inclusion_tests.csv` (439 rows, one per test, with stratum, cell weight, pi, weight 1/pi, sample flag and class, so that the three shares can be recomputed from this file alone), `pubfail_inclusion_pairs.csv`, `pubfail_inclusion_rowsums.csv`, `pubfail_draw_rule.csv` (tests skipped and tasks sampled per repetition).

## 3. Estimand and estimator

Estimand: the share of the W covered cells that belongs to class c, with the classes of the tests taken as given. It is a quantity of the finite population of 439 tests.

Estimator, stratified, with a Hajek ratio in the random stratum scaled to its known total:

    share_c = [ H_c + W_R * ( sum over s of x_k 1(class_k = c) / pi_k ) / ( sum over s of x_k / pi_k ) ] / W

H_c is the cell weight of class c in the certainty stratum, which enters with weight one. s is the random sample of 50 tests and pi_k the exact probability of section 2.

Stored beside it in `pubfail_estimators_weighted.csv`: the estimate of the earlier round with one common weight for the 50 tests (asserted equal to `reports/r3_fb5/correctness_c4_estimates.csv`), the estimate with the simulated probability of each single test, and the Horvitz-Thompson total over the known W. The last one is not a share. It does not add to 100, since the sampled tests are heavier than the mean of the 409, and it is stored only.

Carried through with weights 1/pi, in `pubfail_bounds_weighted.csv` and `pubfail_split_weighted.csv`: the bounds for the 12 recorded classification doubts, the bound for programs with another error type than the classified program, the share of the cell weight with the error type of the classified program, and the split of the difference between the two grades (share times the difference of `protocol_c7_groups.csv`, row "Panel, both prompts"). Each of these has the value with one common weight beside it, asserted equal to the stored value of the earlier round.

## 4. Intervals

Level 95%, two-sided, equal tails, for every interval.

### 4.1 Main interval: the draw rule repeated

1. Keep the 207 tasks, the cell weights of all 409 tests, the exact pi and the classes of the 50 sampled tests.
2. Build 2,000 pseudo-populations (seed 6170931 + 5). In each, every one of the 359 tests outside the sample gets a class drawn independently, with the estimated shares of the random stratum as probabilities (68.974%, 20.267%, 10.759%).
3. Repeat the draw rule 20,000 times (seed 6170931 + 4). The same 20,000 inclusion patterns are used for all pseudo-populations. Compute the estimator of section 3 in each repetition on each pseudo-population.
4. Pool the deviations (estimate minus the truth of the pseudo-population) over all pseudo-populations. The interval is the point estimate plus the 2.5% and the 97.5% point of the pooled deviations.
5. Clip each limit to the logical range of the class. The floor of a class is its weight in the certainty stratum plus the weight of its sampled tests in the random stratum, divided by W. The ceiling is 100% minus the floors of the other two classes. For the first and second class together the floor is the sum of the two floors and the ceiling is 100% minus the floor of the third class.
6. Monte Carlo standard error of a limit, in two forms. First form: the standard deviation of the limit over 20 batches of 100 pseudo-populations, each with all 20,000 patterns, divided by the square root of 20. The script requires at most 0.05 points. This form leaves out the error that comes from the patterns, since all batches share them. Second form: 20 batches that share neither populations nor patterns (100 populations and 1,000 patterns each), again the standard deviation divided by the square root of 20. It is the value to quote, and the script requires at most 0.10 points. Both are computed before clipping.

Assumption: among the tests outside the sample the class does not depend on the cell weight beyond what the weighted shares say. The interval is approximate. Section 4.4 gives its measured coverage.

### 4.2 Comparison and stress cases

All in `pubfail_intervals.csv`, with the standard error, the limits before and after clipping, the floor, the Monte Carlo error where computed, the number of populations and repetitions, and the seed.

| Case | Content | Seed | Size |
|---|---|---|---|
| Last round | Task bootstrap, one common weight. Reproduces the eight stored limits | 5170972 | 20,000 draws of the 46 sampled tasks |
| S1 | The same task bootstrap with weights 1/pi. Its Monte Carlo error is the standard deviation of each limit over 100 further runs, which are also pooled | 5170972; 6170931 + 3 | 20,000; 100 times 20,000 |
| S2 | Draw rule repeated. Each test outside the sample gets the cell weight and the class of a sampled test (donor drawn with probability proportional to 1/pi). This form does not use the known weights | 6170931 + 6 (rule), + 7 | 200 populations, 100,000 repetitions |
| S3 | Draw rule repeated, known weights, class of a sampled test (hot deck) | + 6, + 8 | 200, 100,000 |
| S4 | Draw rule repeated, known weights, class of one of the five sampled tests nearest in cell weight | + 6, + 9 | 200, 100,000 |
| S5 | Draw rule repeated, known weights, one class per task (sampled tasks keep the class of their first sampled test) | + 6, + 10 | 200, 100,000 |
| S6 | Each of S2 to S5 and the main kind, with the draw rule replaced by simple random sampling of 50 tests. The ratio of the variances is the design effect of the limit of two per task (`pubfail_design_effect.csv`) | + 6 | 200, 100,000 |
| S7 | Sen-Yates-Grundy variance of the linearized ratio with the exact pi_ij, and the linearization for simple random sampling with the finite population correction. Interval with t(49), clipped. A cross-check, not for print | none | |
| S8 | The main procedure under the two extreme resolutions of the 12 recorded doubts (third class smallest, third class largest) | 6170931 + 11, + 12 | 500 populations, 20,000 repetitions |

### 4.3 Classification doubt

Doubt about a class is not sampling error and stays outside the intervals, as bounds. S8 gives the main interval under each extreme resolution. The joint range of the third class is the lower limit under the smallest resolution to the upper limit under the largest one.

### 4.4 Coverage under the real draw rule

Four kinds of truth (the main kind P1 and the kinds of S2, S3 and S4, here P2 to P4), seeds 6170931 + 13 to + 16. For each kind: 20 truth populations and 100 samples drawn from each with the real rule, 2,000 samples in all. On each sample four intervals are formed with the data of that sample only: the main procedure (10 pseudo-populations, 4,000 repetitions, clipped), the task bootstrap with weights 1/pi (2,000 draws), the Sen-Yates-Grundy interval and the linearization with the finite population correction (both with t(49), clipped). `pubfail_coverage.csv` gives, per kind of truth, interval and class, the share of samples whose interval holds the truth, the share with the truth below and above it, the mean width, and the binomial standard error of the coverage.

These values are conditional on pseudo-populations built around the one observed sample. They are a diagnosis of the procedures and not a guarantee.

## 5. Arithmetic, seeds, rounding

- Base seed 6170931 with the offsets named above, `numpy.random.default_rng(seed)`. The literal replay uses `random.Random(6170931 + 2)`. The task bootstrap of the earlier round keeps its seed 5170972 on purpose, so that its limits can be compared one to one.
- All arithmetic in float64. Probabilities are written with six decimals and percentages with three, so that the files are identical on a second run on the same platform. The NumPy and SciPy versions are written into `pubfail_checks.csv`.
- Values for the manuscript are rounded once, half away from zero, from the unrounded value (`rnd` of `fb5_correctness.py`, the rule of `fb6_rounding.py`).

## 6. Checks and exit code

`pubfail_checks.csv` lists every check with the expected and the computed value. The script ends with code 1 if a check is not met. One check compares the values of the manuscript that are expected to keep their printed digits (the three shares, the split, the bounds, the lowest and highest chance of selection) with the stored values of the earlier round. The interval limits are expected to change and are marked in `NUMBERS_pubfail_design.md`.

## 7. What the values can support

- The chance of selection is exact for this draw rule. The shares with weights 1/pi and with one common weight are the same to the first decimal.
- The limit of two per task changes the variance of the shares by a few percent at most (two routes, `pubfail_design_effect.csv`).
- The intervals are approximate. The main interval rests on an imputation of the classes of 359 tests. With three tests of the third class among the 50, the main interval held the true share of the third class less often than 95% of the time in the coverage runs, and the misses lay mostly above the upper limit.
- The values do not show that the third class is smaller than the second. `pubfail_design_summary.csv` gives the share of repetitions in which it was.
- No interval covers errors of the classification.

## 8. Run time and files

About 3 minutes for the whole script. The two final runs took 203 and 170 seconds of wall time on a laptop, with less than two cores in use, and gave the same 15 output files byte for byte. About one third of the time is the simulation of the draw rule and the literal replay, and about one minute is the coverage step. The largest memory use, measured in one run, was 2.0 GB.

Output files: `pubfail_inclusion_exact.csv`, `pubfail_inclusion_tests.csv`, `pubfail_inclusion_pairs.csv`, `pubfail_inclusion_rowsums.csv`, `pubfail_draw_rule.csv`, `pubfail_estimators_weighted.csv`, `pubfail_bounds_weighted.csv`, `pubfail_split_weighted.csv`, `pubfail_intervals.csv`, `pubfail_design_effect.csv`, `pubfail_coverage.csv`, `pubfail_design_summary.csv`, `pubfail_checks.csv`, `pubfail_numbers.csv`, `NUMBERS_pubfail_design.md`. This file is written by hand.
