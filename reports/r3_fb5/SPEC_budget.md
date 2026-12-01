# Specification of the comparison of designs with the same number of calls (item 13)

Script: `scripts/ext/fb5_budget.py`. Outputs: `budget_components.csv`, `budget_designs.csv`,
`budget_models.csv`, `budget_values.csv`, `NUMBERS_budget.md`.

This analysis was specified after the results of the study were known.
It is exploratory.

## Question

The article compares two components of the standard error of a pass rate at the design of the study (386
tasks, one or five runs). The question here is narrower. For the same number of calls per model, what is
the standard error of a pass rate when the calls go to more tasks or to more runs, inside the range that
the study observed?

## Data

Final program, standard prompt, the 19 panel models, 386 tasks, five repetitions (`reports/r3/r3_cells.csv`),
as in the variance decomposition of the article. The variance components are computed with the functions
of `fb3_stats_c21.py` and must equal the stored values of `reports/r3_fb3/stats_c21_components.csv`
(row `final, std, all`), or the script stops.

## Designs

A design is a number of tasks b and a number of runs k. Its calls per model and prompt are b * k, counted
as initial calls. Second calls, tokens and price are not counted.

| Tasks | Runs | Calls |
|---|---|---|
| 386 | 1 | 386 |
| 193 | 2 | 386 |
| 129 | 3 | 387 |
| 77 | 5 | 385 |
| 386 | 5 | 1,930 (the design of the study, for reference) |

No design has more than 386 tasks or more than five runs.

## Values

1. Formula. With the pooled components, the standard error of the pass rate of a model is
   `100 * sqrt((s2_T + s2_MT) / b + s2_e / (b k))`, and that of the difference between two models on the
   same tasks is `100 * sqrt(2 s2_MT / b + 2 s2_e / (b k))`. These are the formulas of the article. The
   tasks are read as a sample of tasks like these.
2. Single models. For each model, from its own outcomes and without the pooled components: for every
   subset of k of the five runs, the variance (divisor 385) over the 386 tasks of the task mean over these
   runs, divided by b. The mean over the subsets is taken, then the square root. This is the standard
   error that a draw of b tasks with replacement gives, and no random draw is needed. The root mean
   square of these values over the models equals the formula value for k = 5 and differs from it by less
   than 0.005 points for k < 5. The script checks this. It is a check of the computation and no evidence
   of its own. Reported are the lowest and the highest model, and the number of models for which the
   standard error rises from 386 x 1 to 193 x 2 to 129 x 3 to 77 x 5.
3. Subsample. For the designs with fewer than 386 tasks, b tasks are drawn without replacement and k of
   the five runs are drawn without replacement, the same draw for all models, 20,000 draws, seed
   7429163 + 1 + index of the design. The standard deviation (divisor n - 1) of the pass rate of each
   model over the draws is taken, and the root mean square over the models. It is compared with the
   formula for a draw from a finite set,
   `(1 - b/386) (s2_T + s2_MT) / b + s2_e / (b k) - s2_e / (5 * 386)`.
   The first factor is the correction for a finite set of tasks. The last term is there because the runs
   are drawn from five stored runs. The design 386 x 1 has no value here, since a draw of all tasks
   without replacement has no variation from the tasks.

## What the analysis can support

- In the formula the part from repetition depends on the number of calls b * k alone, and the part from
  the tasks falls with b. At an equal number of calls the formula therefore gives a smaller standard
  error for more tasks whenever the tasks vary. The direction is a property of the formula and not an
  empirical finding. The data give the sizes, and the values of the single models show that the order
  holds for each model and not only on average.
- The comparison holds for tasks read as a sample of tasks like these. For a statement about a fixed set
  of tasks the tasks contribute no error, and repetition is the only one of the two sources.
- It counts calls. It does not count the work of building and checking a task. It is therefore no
  statement on cost and does not show which investment is better.
- It stays inside the observed range. The components are pooled over the two task sets, which differ, and
  an extrapolation beyond 386 tasks is not made.
- The pooled components describe a typical model.

## Reproduction

`.venv/bin/python scripts/ext/fb5_budget.py` from the root of the repository. About 4 seconds. Two runs gave
the same bytes for every output file.
