# Specification of the count of input-check constructs (item 10)

Script: `scripts/ext/fb5_validation.py`. Outputs: `validation_programs.csv`, `validation_models.csv`,
`validation_pooled.csv`, `validation_share.csv`, `validation_values.csv`, `NUMBERS_validation.md`.

This analysis was specified after the results of the study were known.
It is exploratory. It is a description and carries no test and no p value.

## Question

Under the secure prompt the passing programs are longer and, for most models, more complex
(`quality_prompt_pooled.csv`). The prompt asks the model to validate all inputs. The question is whether
the programs hold more of the syntax constructs that input checks are usually written with. The count
cannot show what a statement checks, whether the check is needed or correct, or that these statements are
the cause of the change in length or complexity.

## Programs

The stored final programs of the 19 panel models, both prompts, five repetitions, 386 tasks, that parse as
Python and hold code (columns `parses` and `holds_code` of `quality_corrected.csv`). These are 71,884
programs, of which 43,955 pass the hidden tests. The source of each program is the file in the `cache`
folder of its run.

## Constructs

Each program is parsed with `ast.parse` of the Python standard library and every node of the tree is
visited once (`ast.walk`). Nested functions, classes and methods are included.

| Name | Definition |
|---|---|
| `raise` | number of `ast.Raise` nodes |
| `isinstance` | number of `ast.Call` nodes whose `func` is an `ast.Name` with the identifier `isinstance` |
| `guard` | number of `ast.If` nodes whose `body` holds exactly one statement and that statement is an `ast.Raise` or an `ast.Return` node. An `elif` is an `ast.If` node and is counted by the same rule. An `else` branch does not matter |
| `guard_raise` | the `guard` nodes whose one statement is `ast.Raise` |
| `guard_return` | the `guard` nodes whose one statement is `ast.Return` |
| `guard_no_else` | the `guard` nodes with an empty `orelse` |
| `if` | number of `ast.If` nodes |
| `statements` | number of nodes that are an instance of `ast.stmt` |
| `check_statements` | statements that belong to the constructs, each counted once: every `ast.Raise` node, every `guard` node, and the return statement of every `guard_return` node |
| `lloc` | logical lines as stored in `quality_corrected.csv` (Radon). Carried along so that the comparison can be checked against `quality_prompt_pooled.csv` |

The constructs overlap. A guard clause that raises is counted under `raise`, `guard` and `guard_raise`,
and an `isinstance` call often stands in the condition of a guard clause. The counts are therefore not
added to each other. Only `check_statements` counts each statement once.

A guard clause with a single `return` is also the usual form of a base case or an early exit, so
`guard_return` is less specific to input checks than `guard_raise`. The article names the two apart.

## Comparison of the prompts

The rules are those of the code measures of the article (`fb5_quality.py`, `Quality.diff`).

- Value of a task for one model and one prompt: the mean of the count over the final programs that pass
  the hidden tests (one to five programs).
- A model is compared on the tasks that have a value under both prompts.
- Value of a model: the mean over these tasks of secure minus standard.
- Value of the panel: the unweighted mean over the 19 models.
- Interval: 95% percentile interval from 20,000 draws of the 386 tasks with replacement, the models held
  fixed, the same draws for all models and all constructs. In each draw the mean of every model is
  recomputed on its tasks in the draw. Seed 5318407 + 1.
- The intervals of the single models are unadjusted.
- The same is computed on the v1 tasks and on the v2 tasks, with the interval of v1 minus v2 from the same
  draws. A draw in which a model has no task of a set leaves that model out of the mean of that draw, and
  the number of such draws is stored.
- Reported for each construct: the mean under the standard prompt on the same tasks, the difference, its
  interval, the number of models with a positive difference, and the number of models whose unadjusted
  interval lies above zero.

Second program set, as a check: all final programs that parse and hold code, whether they pass or not,
with the same rules (program set `parse_and_code`). It includes failing programs, so it is not the set of
the code measures of the article.

Check of the computation: for `lloc` the difference must equal the stored value of
`quality_prompt_pooled.csv` (+5.4266). The interval differs in the third decimal, since the seed differs.

## Share of the added statements

`validation_share.csv` gives the added `check_statements` as a share of the added `statements`, both as
means over the models. Both are counts of statement nodes of the same tree, so the share needs no
assumption. Its interval comes from the same task draws.

The share is a share of statements and not of logical lines. Radon counts logical lines by another rule,
and the mean increase differs (+5.01 statements against +5.43 logical lines). A share of the logical lines
would need an assumption about the number of logical lines of each construct, and it is not computed.

## Limits

- A syntax count does not read the programs. A `raise` can report a state of the computation and not an
  invalid input.
- The comparison conditions on the tasks that a model solves under both prompts.
- No test is made and no correction is applied.

## Reproduction

`.venv/bin/python scripts/ext/fb5_validation.py` from the root of the repository, after `fb5_tools.py`.
About one minute with 8 processes. Two runs gave the same bytes for every output file.
