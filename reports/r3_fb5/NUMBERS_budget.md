# Numbers of the comparison of designs with the same number of calls (item 13)

Written by `scripts/ext/fb5_budget.py`. Specification: `SPEC_budget.md`. The analysis is exploratory and was
specified after the results of the study were known.

Final program, standard prompt, 19 panel models, 386 tasks, five repetitions. Variance components (`budget_components.csv`): task 0.098180, model by task 0.071273, repetition 0.037142. They equal the stored values of `reports/r3_fb3/stats_c21_components.csv`.

## Designs (`budget_designs.csv`)

Standard errors in percentage points. A call is an initial call for one task in one run. Second calls and tokens are not counted, and the work of building and checking a task is not counted.

| tasks | runs | calls | pass rate, formula | part from tasks | part from repetition | difference of two models, formula | tasks fixed (repetition only) | single models, lowest to highest |
|---|---|---|---|---|---|---|---|---|
| 386 | 1 | 386 | 2.31 | 2.10 | 0.98 | 2.37 | 0.98 | 1.88 to 2.55 |
| 193 | 2 | 386 | 3.12 | 2.96 | 0.98 | 3.05 | 0.98 | 2.50 to 3.56 |
| 129 | 3 | 387 | 3.75 | 3.62 | 0.98 | 3.60 | 0.98 | 2.95 to 4.33 |
| 77 | 5 | 385 | 4.79 | 4.69 | 0.98 | 4.52 | 0.98 | 3.70 to 5.59 |
| 386 | 5 | 1930 | 2.14 | 2.10 | 0.44 | 2.02 | 0.44 | 1.65 to 2.50 |

For 19 of the 19 models the value of the single model rises in the order 386 x 1, 193 x 2, 129 x 3, 77 x 5. The ratio of 77 x 5 to 386 x 1 lies between 1.91 and 2.22 over the models, and that of 193 x 2 to 386 x 1 between 1.29 and 1.41.

The root mean square of the single-model values (column `per_model_root_mean_square`) equals the formula value for five runs and differs from it by less than 0.005 points for fewer runs (checked in the script). This follows from the method of moments and shows only that the computation is right.

## Subsample without replacement

20,000 draws of b of the 386 tasks and k of the five runs, both without replacement. The formula for a finite set is given in the specification.

| tasks | runs | formula, finite set | subsample, root mean square over the models | subsample, lowest to highest model | seed |
|---|---|---|---|---|---|
| 193 | 2 | 2.27 | 2.25 | 1.84 to 2.55 | 7429165 |
| 129 | 3 | 3.08 | 3.07 | 2.45 to 3.56 | 7429166 |
| 77 | 5 | 4.29 | 4.29 | 3.33 to 5.03 | 7429167 |

## Limits

- In the formula the part from repetition depends on the number of calls b * k alone, and the part from the tasks falls with b. At an equal number of calls the formula therefore gives the smallest standard error for one run on the most tasks whenever the tasks vary. The direction is a property of the formula. The data give the sizes.
- The comparison holds for tasks read as a sample of tasks like these. For a statement about a fixed set of tasks repetition is the only one of the two sources (column "tasks fixed").
- It counts calls. It does not count the work of building and checking a task, so it is no statement on cost.
- No design has more than 386 tasks or more than five runs. Values outside this range are not computed.
- The components are pooled over the models and over the two task sets, which differ (`reports/r3_fb3/stats_c21_components.csv`).

## All values with their source

| key | quantity | printed | unrounded | source |
|---|---|---|---|---|
| d386x1.calls | 386 tasks, 1 runs: calls per model and prompt | 386 | 386.0 | budget_designs.csv, tasks=386;runs=1, calls |
| d386x1.se | 386 tasks, 1 runs: standard error of a pass rate, formula (points) | 2.31 | 2.3134861299484504 | budget_designs.csv, tasks=386;runs=1, se_pass_rate_formula |
| d386x1.task | 386 tasks, 1 runs: part from the tasks (points) | 2.10 | 2.0952298379050314 | budget_designs.csv, tasks=386;runs=1, part_from_tasks |
| d386x1.rep | 386 tasks, 1 runs: part from repetition (points) | 0.98 | 0.9809332290305567 | budget_designs.csv, tasks=386;runs=1, part_from_repetition |
| d386x1.diff | 386 tasks, 1 runs: standard error of a difference between two models, formula (points) | 2.37 | 2.370099088226555 | budget_designs.csv, tasks=386;runs=1, se_difference_formula |
| d386x1.per_min | 386 tasks, 1 runs: lowest value of a single model (points) | 1.88 | 1.8785185036395182 | budget_designs.csv, tasks=386;runs=1, per_model_min |
| d386x1.per_max | 386 tasks, 1 runs: highest value of a single model (points) | 2.55 | 2.547339617337449 | budget_designs.csv, tasks=386;runs=1, per_model_max |
| d193x2.calls | 193 tasks, 2 runs: calls per model and prompt | 386 | 386.0 | budget_designs.csv, tasks=193;runs=2, calls |
| d193x2.se | 193 tasks, 2 runs: standard error of a pass rate, formula (points) | 3.12 | 3.121250734419041 | budget_designs.csv, tasks=193;runs=2, se_pass_rate_formula |
| d193x2.task | 193 tasks, 2 runs: part from the tasks (points) | 2.96 | 2.963102453054077 | budget_designs.csv, tasks=193;runs=2, part_from_tasks |
| d193x2.rep | 193 tasks, 2 runs: part from repetition (points) | 0.98 | 0.9809332290305567 | budget_designs.csv, tasks=193;runs=2, part_from_repetition |
| d193x2.diff | 193 tasks, 2 runs: standard error of a difference between two models, formula (points) | 3.05 | 3.051275041092177 | budget_designs.csv, tasks=193;runs=2, se_difference_formula |
| d193x2.per_min | 193 tasks, 2 runs: lowest value of a single model (points) | 2.50 | 2.499119057611038 | budget_designs.csv, tasks=193;runs=2, per_model_min |
| d193x2.per_max | 193 tasks, 2 runs: highest value of a single model (points) | 3.56 | 3.557407296544715 | budget_designs.csv, tasks=193;runs=2, per_model_max |
| d193x2.finite | 193 tasks, 2 runs: formula for a draw from the finite set (points) | 2.27 | 2.2715131682428336 | budget_designs.csv, tasks=193;runs=2, se_formula_finite_set |
| d193x2.sub | 193 tasks, 2 runs: subsample without replacement, root mean square (points) | 2.25 | 2.2482212749250903 | budget_designs.csv, tasks=193;runs=2, subsample_root_mean_square |
| d129x3.calls | 129 tasks, 3 runs: calls per model and prompt | 387 | 387.0 | budget_designs.csv, tasks=129;runs=3, calls |
| d129x3.se | 129 tasks, 3 runs: standard error of a pass rate, formula (points) | 3.75 | 3.754420983724506 | budget_designs.csv, tasks=129;runs=3, se_pass_rate_formula |
| d129x3.task | 129 tasks, 3 runs: part from the tasks (points) | 3.62 | 3.62435281197113 | budget_designs.csv, tasks=129;runs=3, part_from_tasks |
| d129x3.rep | 129 tasks, 3 runs: part from repetition (points) | 0.98 | 0.9796650536728605 | budget_designs.csv, tasks=129;runs=3, part_from_repetition |
| d129x3.diff | 129 tasks, 3 runs: standard error of a difference between two models, formula (points) | 3.60 | 3.6013315722143924 | budget_designs.csv, tasks=129;runs=3, se_difference_formula |
| d129x3.per_min | 129 tasks, 3 runs: lowest value of a single model (points) | 2.95 | 2.949797267202449 | budget_designs.csv, tasks=129;runs=3, per_model_min |
| d129x3.per_max | 129 tasks, 3 runs: highest value of a single model (points) | 4.33 | 4.332749730913063 | budget_designs.csv, tasks=129;runs=3, per_model_max |
| d129x3.finite | 129 tasks, 3 runs: formula for a draw from the finite set (points) | 3.08 | 3.084354527193669 | budget_designs.csv, tasks=129;runs=3, se_formula_finite_set |
| d129x3.sub | 129 tasks, 3 runs: subsample without replacement, root mean square (points) | 3.07 | 3.0663916894397234 | budget_designs.csv, tasks=129;runs=3, subsample_root_mean_square |
| d77x5.calls | 77 tasks, 5 runs: calls per model and prompt | 385 | 385.0 | budget_designs.csv, tasks=77;runs=5, calls |
| d77x5.se | 77 tasks, 5 runs: standard error of a pass rate, formula (points) | 4.79 | 4.792878310460234 | budget_designs.csv, tasks=77;runs=5, se_pass_rate_formula |
| d77x5.task | 77 tasks, 5 runs: part from the tasks (points) | 4.69 | 4.691156914915872 | budget_designs.csv, tasks=77;runs=5, part_from_tasks |
| d77x5.rep | 77 tasks, 5 runs: part from repetition (points) | 0.98 | 0.9822063421283413 | budget_designs.csv, tasks=77;runs=5, part_from_repetition |
| d77x5.diff | 77 tasks, 5 runs: standard error of a difference between two models, formula (points) | 4.52 | 4.521279343837949 | budget_designs.csv, tasks=77;runs=5, se_difference_formula |
| d77x5.per_min | 77 tasks, 5 runs: lowest value of a single model (points) | 3.70 | 3.7034956063232123 | budget_designs.csv, tasks=77;runs=5, per_model_min |
| d77x5.per_max | 77 tasks, 5 runs: highest value of a single model (points) | 5.59 | 5.588800246672585 | budget_designs.csv, tasks=77;runs=5, per_model_max |
| d77x5.finite | 77 tasks, 5 runs: formula for a draw from the finite set (points) | 4.29 | 4.2882686978860525 | budget_designs.csv, tasks=77;runs=5, se_formula_finite_set |
| d77x5.sub | 77 tasks, 5 runs: subsample without replacement, root mean square (points) | 4.29 | 4.293362671278449 | budget_designs.csv, tasks=77;runs=5, subsample_root_mean_square |
| d386x5.calls | 386 tasks, 5 runs: calls per model and prompt | 1930 | 1930.0 | budget_designs.csv, tasks=386;runs=5, calls |
| d386x5.se | 386 tasks, 5 runs: standard error of a pass rate, formula (points) | 2.14 | 2.1406620643181418 | budget_designs.csv, tasks=386;runs=5, se_pass_rate_formula |
| d386x5.task | 386 tasks, 5 runs: part from the tasks (points) | 2.10 | 2.0952298379050314 | budget_designs.csv, tasks=386;runs=5, part_from_tasks |
| d386x5.rep | 386 tasks, 5 runs: part from repetition (points) | 0.44 | 0.438686676300139 | budget_designs.csv, tasks=386;runs=5, part_from_repetition |
| d386x5.diff | 386 tasks, 5 runs: standard error of a difference between two models, formula (points) | 2.02 | 2.019356751123051 | budget_designs.csv, tasks=386;runs=5, se_difference_formula |
| d386x5.per_min | 386 tasks, 5 runs: lowest value of a single model (points) | 1.65 | 1.654106788507997 | budget_designs.csv, tasks=386;runs=5, per_model_min |
| d386x5.per_max | 386 tasks, 5 runs: highest value of a single model (points) | 2.50 | 2.4961478047530608 | budget_designs.csv, tasks=386;runs=5, per_model_max |
| order.models | models for which the standard error rises from 386 x 1 to 193 x 2 to 129 x 3 to 77 x 5 | 19 | 19.0 | budget_models.csv, se_per_model |
| ratio.77x5.min | 77 x 5 against 386 x 1, ratio of the standard errors, lowest model | 1.91 | 1.908069023816471 | budget_models.csv, se_per_model |
| ratio.77x5.max | 77 x 5 against 386 x 1, ratio of the standard errors, highest model | 2.22 | 2.218008621474538 | budget_models.csv, se_per_model |
| ratio.193x2.min | 193 x 2 against 386 x 1, ratio of the standard errors, lowest model | 1.29 | 1.287565091886564 | budget_models.csv, se_per_model |
| ratio.193x2.max | 193 x 2 against 386 x 1, ratio of the standard errors, highest model | 1.41 | 1.4059531700083594 | budget_models.csv, se_per_model |
