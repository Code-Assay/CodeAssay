# CodeAssay v2 second-rater guide

You are the second rater. You review the 201 new (v2) tasks of the CodeAssay benchmark
independently of the author. Your ratings are compared with the author's and
reported in the paper as inter-rater agreement (Cohen's kappa). Nothing you
write changes a task directly; the author adjudicates every disagreement and
logs the resolution.

## What you receive

- `audit/v2/rater_sheets/CodeAssay_v2_second_rater_blind.xlsx`. One row per task.
  It shows the task id, title, and description. It does not show the author's
  category or the drafting batch, on purpose, and the rows are in a fixed
  random order rather than by task id, because tasks were drafted in category
  blocks.
- `audit/v2/bundle/<task_id>.md`, one file per task, holding the description,
  the reference solution, and the full test suite. Read the bundle before you
  rate the row.
- This guide.

You do not need to run anything. If you want to, every task runs with
`cd tasks/python/<task_id> && PYTHONPATH=. python -m pytest tests`.

## What you rate, per task

The workbook has a `Codebook` sheet with the category codes and the six rubric
questions. For every row fill in all seven cells.

1. `category_assigned`. Pick one of the ten category codes that best fits the
   task as described. Use only the description and the code; do not guess what
   the author intended.

| Code | Category |
|---|---|
| ADS | Algorithms and Data Structures |
| SPT | String and Text Processing |
| DPS | Data Processing and Statistics |
| FIO | File I/O and System |
| WNT | Web and Networking |
| CCA | Concurrency and Async |
| CAT | Crypto, Auth and Tokens |
| DBS | Database and Storage |
| TCQ | Testing and Code Quality |
| ODP | OOP and Design Patterns |

2. Six rubric columns, each rated `accept`, `revise`, or `reject`:

| Column | Question |
|---|---|
| `solution_correct` | Does the reference solution implement exactly what the description says? |
| `description_clear` | Could a competent developer implement a passing solution from the description alone? |
| `tests_adequate` | Do the tests cover the stated rules, boundaries, and error cases, and would they fail an obviously wrong solution? |
| `realistic` | Is this a task a working developer would plausibly be asked to do? |
| `discriminative` | Does the task contain at least one rule a careless implementation would get wrong? |
| `notes` | Free text. Required whenever you rate `revise` or `reject`: say what is wrong and, if you can, which line of the description, solution, or test. |

Scales: `accept` means fine as is. `revise` means keep the task but something
must be fixed. `reject` means the task should be dropped.

## How to work

- Rate in the order the rows appear. Do not skip rows; a blank cell counts as a
  missing rating.
- Rate what is in front of you, not what a better version of the task could
  be. A description that is complete but long is `accept`.
- For `tests_adequate`, look for the rules named in the description (error
  types, boundaries, ordering, the worked example) and check that a test exists
  for each. You are not asked to find every possible gap; the suites were also
  mutation-tested.
- For `discriminative`, ask whether a hurried implementation that ignores one
  sentence of the description would still pass. If yes, rate `reject` and name
  the sentence.
- Do not look at the author workbook, the register, or the defect log while
  rating. Do not edit any task file.
- Budget: about five minutes per task, so 15 to 20 hours for all 201. Work in
  sessions of at most 25 tasks so the later ratings are as careful as the
  first ones. Keep the row order as it is.

## What happens with your ratings

1. The author runs `scripts/ext/v2_kappa.py`, which writes
   `reports/v2/agreement.md`: Cohen's kappa on the category assignment (ten
   codes, two sided) and, for each rubric column, raw agreement and kappa on
   accept versus not accept.
2. Every row where you and the author disagree is adjudicated by the author and
   logged in `audit/v2/defect_log.csv` with the resolution. A `revise` that the
   author accepts leads to a change in the task, which is then re-validated and
   re-split. A `reject` that the author accepts drops the task.
3. Category disagreements are resolved by discussion between you and the
   author. Anything still unresolved goes to a third rater.
4. Your ratings are released with the artifact, so please keep the
   sheet structure unchanged and write only in the rating cells.

## Returning the workbook

Send back the `.xlsx` file with the same name. If you want to add a general
comment, put it in a row below the last task in the `notes` column.
