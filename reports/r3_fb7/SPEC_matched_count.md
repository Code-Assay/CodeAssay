# Specification: pairs of models separated at a matched number of tasks

Script: `scripts/ext/fb7_matched_count.py`. Outputs: `reports/r3_fb7/matched_count_*.csv` and `NUMBERS_matched_count.md`.

Run from the root of the repository: `.venv/bin/python scripts/ext/fb7_matched_count.py` (option `--no-write` computes and prints only). Run time about 21 seconds. Two runs wrote the same bytes.

## Status

This analysis was specified after the results of the study were known. First values had been computed in scratch form before this specification and the script were written. The analysis is a description. It adds no test of a hypothesis and prints no p value. Nothing here replaces a planned result of the study.

## Question

The article counts the pairs of panel models that the published set (185 tasks) and the new set (201 tasks) separate, and it reduces the new set to 185 tasks. The combined set has 386 tasks. The question is how many pairs the combined set separates at 185 tasks.

## Estimand

The number of the 171 pairs of the 19 panel models, under the standard prompt, that a random subset of 185 of the 386 tasks separates.

Rule, the same as for the stored counts of the two parts (`scripts/ext/fb3_stats_c19.py`):

- outcome of a model on a task: the majority of the five repetitions of the final program on the hidden tests (at least three passes);
- test: exact two-sided McNemar test for each pair;
- correction: Holm over the 171 pairs, level 5%;
- subsets: 1,000, drawn without replacement.

## Draw

Simple random subsets of 185 of the 386 tasks, the same kind of draw as for the new set. Generator `numpy.random.default_rng(4170529 + 1700)`, one `choice` call per subset. As a check, 1,000 subsets with the two parts in proportion (89 published and 96 new tasks), seed 4170529 + 1701. The seeds and the number of subsets were fixed before the script was run in the repository, and the values are printed as they came out.

## Summary of the subsets

The mean over the 1,000 subsets and the range of their middle 95% (2.5th to 97.5th percentile), with the smallest and the largest count in the file. The range is no confidence interval. The three sets are not comparable in it: the published set at 185 tasks is the whole set and has one value, the new set is 185 of 201 tasks, and the combined set is 185 of 386. The text must not call the combined set significantly below the new set.

## Further counts in the files

- The same counts with the exact sign-flip test on the number of passes of five (`signflip_pairs` of `fb3_stats_common.py`), Holm over 171, on the same subsets.
- The counts among the 52 pairs of models of one size tier, with Holm over these 52 pairs, under both tests.
- The stored subsets of the new set at 185 tasks, drawn again with their generator (seed 4100), so that all values come from one script. The script checks the two stored means.
- The number of the 1,000 combined subsets that separate at least as many pairs as the full new set, and more than the published set.

## Not computed

No count by class of pair (small with small, large with large and so on) over the 171 pairs. Such counts change with the family of the correction. No statement for other panels of models.

## Files

- `matched_count_full_sets.csv`: the three full sets, four counts each.
- `matched_count_subsets.csv`: one row per subset (2,000 rows), with the number of published tasks in it and the four counts.
- `matched_count_summary.csv`: mean, percentiles, minimum and maximum per draw and measure.
- `matched_count_checks.csv`, `matched_count_numbers.csv`, `NUMBERS_matched_count.md`.

## Rounding

Means are rounded once, halves away from zero (`scripts/ext/fb6_rounding.py`). Percentiles of counts are whole numbers or halves and are rounded with the same rule.
