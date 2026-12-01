# Requirement mapping for a random sample of tasks

Analysis added after the primary analysis (item 7). Written on 2026-11-23. Specification: `SPEC_added_analyses.md`, section 6, part "How to sample the requirement mapping", and section 11. Codebook: `reqmap_codebook.md`. This file is written by `scripts/ext/fb3_reqmap_report.py` from `reqmap_rules.csv`, and `python3 scripts/ext/fb3_reqmap.py summary` prints the same numbers.

## Question

The test functions of each task were assigned to the public and the hidden suite in turn, by their position in the source file. This does not guarantee that the hidden suite checks every rule that the description states. For a random sample of tasks, this analysis lists the rules of each description and marks for each rule whether a hidden test checks it, only a public test checks it, or no test checks it.

## Sample

The sample holds 45 tasks, 30 of the 201 new tasks (v2) and 15 of the 185 published tasks (v1). The seed is 20261123. The strata are the task set crossed with the ten categories.

- v2. Three tasks per category, drawn without replacement.
- v1. One task per category, and a second task in five categories. The five categories were drawn at random from the ten with the same base seed and are DBS, DPS, FIO, SPT and WNT. The exact streams are in the header of `scripts/ext/fb3_reqmap.py`.

The sample was drawn from `tasks/categories.json` and `tasks/categories_v2.json` alone, before any description, solution or test was opened. No task was replaced after the draw. `python3 scripts/ext/fb3_reqmap.py sample` repeats the draw.

| Category | v1 tasks | v2 tasks |
|---|---|---|
| ADS | task026 | task291, task296, task299 |
| CAT | task069 | task232, task237, task372 |
| CCA | task176 | task254, task264, task388 |
| DBS | task077, task121 | task223, task349, task350 |
| DPS | task04, task14 | task279, task287, task288 |
| FIO | task061, task154 | task269, task401, task406 |
| ODP | task123 | task200, task318, task323 |
| SPT | task02, task051 | task301, task308, task311 |
| TCQ | task134 | task332, task334, task337 |
| WNT | task087, task090 | task243, task252, task385 |

## Method in short

A rule is a single statement of behavior in the description that an implementation could ignore on its own. Qualifiers of a statement and named input classes are rules of their own. The worked example of a description is one rule. A suite checks a rule if at least one of its tests fails for an implementation that breaks this rule and nothing else. This implementation is one variant of the reference solution per rule, stored with the rule in `fb3_reqmap_tasks/taskNNN.txt`. `scripts/ext/fb3_reqmap_exec.py` applies each variant in a temporary directory and runs both suites on it. A mark has the basis `executed` when it is the result of such a run, and `read` when no variant was run.

The codebook was tried on task291, task026 and task269 and then fixed. These three tasks are in the sample.

## Results

All rules. Count, share, and 95% interval of the share.

| Set | Tasks | Rules | Rules per task | Checked by a hidden test | Checked by a public test only | Checked by no test |
|---|---|---|---|---|---|---|
| v1 | 15 | 121 | 4 to 15, median 8 | 76 (62.8%, 52.6 to 73.1) | 28 (23.1%, 15.7 to 30.8) | 17 (14.0%, 7.9 to 21.0) |
| v2 | 30 | 690 | 13 to 38, median 22 | 448 (64.9%, 60.8 to 69.2) | 196 (28.4%, 24.6 to 32.1) | 46 (6.7%, 4.1 to 9.1) |

Without the worked examples. Count, share, and 95% interval of the share.

| Set | Tasks | Rules | Rules per task | Checked by a hidden test | Checked by a public test only | Checked by no test |
|---|---|---|---|---|---|---|
| v1 | 15 | 108 | 3 to 14, median 7 | 71 (65.7%, 56.6 to 75.0) | 26 (24.1%, 16.1 to 32.7) | 11 (10.2%, 4.7 to 16.2) |
| v2 | 30 | 660 | 12 to 37, median 21 | 418 (63.3%, 59.1 to 67.7) | 196 (29.7%, 25.8 to 33.5) | 46 (7.0%, 4.3 to 9.5) |

The intervals are percentile intervals of a task bootstrap. The tasks of a set are drawn with replacement and their rules are pooled, 5,000 draws, `random.Random(20261223)` for v1 and `random.Random(20261224)` for v2. The bootstrap treats the tasks of a set as one simple random sample and does not use the strata. The shares are not weighted by the size of the categories.

Number of tasks, all rules.

| Set | Tasks | With at least one rule that only a public test checks | With at least one rule that no test checks | With at least one rule of either kind | With every rule checked by a hidden test |
|---|---|---|---|---|---|
| v1 | 15 | 12 | 10 | 14 | 1 |
| v2 | 30 | 30 | 17 | 30 | 0 |

The lowest share of hidden-checked rules in one task is 33.3% in v1 and 45.9% in v2.

Per task (all rules).

| Task | Set | Category | Rules | Hidden | Public only | None |
|---|---|---|---|---|---|---|
| task291 | v2 | ADS | 17 | 11 | 6 | 0 |
| task296 | v2 | ADS | 15 | 9 | 6 | 0 |
| task299 | v2 | ADS | 16 | 9 | 7 | 0 |
| task232 | v2 | CAT | 28 | 19 | 7 | 2 |
| task237 | v2 | CAT | 15 | 13 | 2 | 0 |
| task372 | v2 | CAT | 27 | 14 | 11 | 2 |
| task254 | v2 | CCA | 17 | 15 | 2 | 0 |
| task264 | v2 | CCA | 21 | 16 | 3 | 2 |
| task388 | v2 | CCA | 14 | 8 | 6 | 0 |
| task223 | v2 | DBS | 23 | 16 | 6 | 1 |
| task349 | v2 | DBS | 20 | 14 | 5 | 1 |
| task350 | v2 | DBS | 27 | 20 | 3 | 4 |
| task279 | v2 | DPS | 22 | 17 | 5 | 0 |
| task287 | v2 | DPS | 22 | 15 | 5 | 2 |
| task288 | v2 | DPS | 21 | 11 | 9 | 1 |
| task269 | v2 | FIO | 26 | 19 | 3 | 4 |
| task401 | v2 | FIO | 21 | 15 | 5 | 1 |
| task406 | v2 | FIO | 28 | 21 | 7 | 0 |
| task200 | v2 | ODP | 13 | 11 | 2 | 0 |
| task318 | v2 | ODP | 20 | 12 | 8 | 0 |
| task323 | v2 | ODP | 37 | 19 | 16 | 2 |
| task301 | v2 | SPT | 21 | 15 | 6 | 0 |
| task308 | v2 | SPT | 23 | 15 | 6 | 2 |
| task311 | v2 | SPT | 29 | 19 | 9 | 1 |
| task332 | v2 | TCQ | 37 | 17 | 14 | 6 |
| task334 | v2 | TCQ | 19 | 11 | 5 | 3 |
| task337 | v2 | TCQ | 38 | 21 | 11 | 6 |
| task243 | v2 | WNT | 31 | 17 | 8 | 6 |
| task252 | v2 | WNT | 23 | 13 | 10 | 0 |
| task385 | v2 | WNT | 19 | 16 | 3 | 0 |
| task026 | v1 | ADS | 6 | 4 | 2 | 0 |
| task069 | v1 | CAT | 8 | 3 | 1 | 4 |
| task176 | v1 | CCA | 12 | 7 | 3 | 2 |
| task077 | v1 | DBS | 11 | 5 | 3 | 3 |
| task121 | v1 | DBS | 9 | 7 | 2 | 0 |
| task04 | v1 | DPS | 5 | 2 | 3 | 0 |
| task14 | v1 | DPS | 6 | 5 | 1 | 0 |
| task061 | v1 | FIO | 7 | 3 | 3 | 1 |
| task154 | v1 | FIO | 15 | 12 | 2 | 1 |
| task123 | v1 | ODP | 7 | 5 | 1 | 1 |
| task02 | v1 | SPT | 8 | 4 | 3 | 1 |
| task051 | v1 | SPT | 9 | 3 | 4 | 2 |
| task134 | v1 | TCQ | 8 | 7 | 0 | 1 |
| task087 | v1 | WNT | 6 | 6 | 0 | 0 |
| task090 | v1 | WNT | 4 | 3 | 0 | 1 |

## Basis of the marks

781 of the 811 marks rest on execution (115 of 121 in v1, 666 of 690 in v2). Of the 287 rules that are not checked by a hidden test, 284 rest on execution. The other 3 are worked examples of v1 tasks that were marked by reading.

The 30 marks by reading are 27 worked examples and 3 other rules (a time limit in task291 rule 11, and rules 1 and 14 of task264, whose variants loop or block until the 180 s limit).

The reader wrote a mark for every rule before the run. For the 781 executed rules, both marks of the reader equal the run in 766 cases, and the hidden mark equals the run in 773 cases. In 7 of the 8 other cases the reader had marked the rule as checked by a hidden test and the run showed that it is not, in 1 the reverse. In the final file the run decides.

6 rules have tests that depend on threads or on a time limit. Their variants were run five times. In each case every run gave the same mark.

| Task | Rule | Runs | Runs with a failing hidden test | Runs with a failing public test |
|---|---|---|---|---|
| task254 | 16 | 5 | 5 | 0 |
| task264 | 3 | 5 | 5 | 5 |
| task264 | 18 | 5 | 0 | 5 |
| task301 | 17 | 5 | 0 | 5 |
| task176 | 8 | 5 | 5 | 5 |
| task176 | 11 | 5 | 5 | 0 |

The mark of task301 rule 17 (public only) rests on a public test with a time limit of one second and may depend on the speed of the machine.

## Worked examples

- v1. 13 of the 15 sampled tasks have a worked example. A hidden test repeats it in 5 tasks, only a public test in 2, no test in 6.
- v2. 30 of the 30 sampled tasks have a worked example. A hidden test repeats it in 30 tasks, only a public test in 0, no test in 0.

For an example the mark asks for a test with the same arguments. An example that no test repeats can still be covered by tests of the general rules with other arguments.

## What these numbers can and cannot support

- The sample is random within set and category, so the shares describe the two task sets and not a selection of weak tasks. The intervals are wide for v1, with 15 tasks.
- One reader listed the rules. The number of rules depends on how finely a sentence is split, and the codebook splits finely. A coarser split would give fewer rules and may give a higher share of rules that the hidden suite checks, because a rule with several parts counts as checked when one part is.
- One variant per rule. A rule marked as checked by a hidden test is checked in at least one way. 21 notes (the word `partial:` in the note column) name a stated part of such a rule that no hidden test exercises. These notes come from reading and are not complete.
- A rule marked `none` is a rule for which no test of either suite failed on the variant. For each of these rules the note names an input on which the variant and the reference differ. Two exceptions are stated in their notes: task269 rule 8 (two file names that differ only in case, which the file system of this machine cannot hold) and task264 rule 13 (a lock whose absence was not observable in the runs made).
- A rule that only a public test checks is not graded, since the hidden suite alone decides the grade. The model saw the first 80 lines of the public tests and received the output of the first failing public test with the second call, so some of these rules were shown to it as tests.
- The analysis does not say how often programs of the models break these rules. That is the subject of the reading of failing public tests in section 6 of the specification.
- No second reader has marked the rules yet. `reqmap_check.csv` holds 40 rules for a check by an author (15 of the 63 rules marked `none`, drawn at random, and 25 drawn at random from all other rules, seed 20261123). The key is in `reqmap_check_key.csv`.

## Observations outside the question

- task311. The description as stored states one leading space in the third call of the worked example. The reference solution and the hidden test give three (note of rule 29).
- task323. The description does not name the exception for a ratio that is not an int. The public test expects TypeError (note of rule 25).
- task252. A hidden test rejects a bool opcode, which the description does not state (reported by the reading, not a rule of the list).
- task069. `task.yaml` is not strict YAML (an unquoted colon in the description). The quote check reads the text after the key in that case.

## Departures from the task as specified

- `reqmap_rules.csv` has two columns more than asked for, `kind` (behavior or example) and `note`.
- The option to run a variant five times was added to `fb3_reqmap_exec.py` after the main pass, for the six rules in the table above. The codebook text was not changed.
- In task372 rule 13 ("several v1 values may appear") the variant keeps the last value. A variant that keeps the first value would fail hidden tests. The rule is marked `none` under the variant that was chosen before the run, and the note says so.
- The same reader made the three trial tasks and the main pass. The main pass was done in five parts by task, each under the fixed codebook.

## How to reproduce

```
python3 scripts/ext/fb3_reqmap.py sample          # the draw
python3 scripts/ext/fb3_reqmap_exec.py all <dir>  # runs every variant, writes fb3_reqmap_exec.csv and reqmap_rules.csv
python3 scripts/ext/fb3_reqmap.py summary         # counts, shares, intervals, lists
python3 scripts/ext/fb3_reqmap_report.py          # this file
python3 scripts/ext/fb3_reqmap.py check           # the check sheet and its key
```

`<dir>` is a work directory outside the repository. The run takes about 20 minutes. Every quote in the record files is compared with the description during the run.

## Rules that only a public test checks (224)

Quotes longer than 150 characters are cut here. The full quote, the failing tests and the note are in `reqmap_rules.csv`.

| Task | Set | Category | Rule | Kind | Basis | Quote |
|---|---|---|---|---|---|---|
| task291 | v2 | ADS | 5 | behavior | executed | taken from a separately kept list of element values rather than as a difference of prefix sums, so it stays exact for floats of mixed magnitude |
| task291 | v2 | ADS | 8 | behavior | executed | raises ValueError when lo > hi |
| task291 | v2 | ADS | 12 | behavior | executed | add raises ValueError when the element would become negative |
| task291 | v2 | ADS | 13 | behavior | executed | Every index argument must be an int [...] otherwise IndexError |
| task291 | v2 | ADS | 14 | behavior | executed | (bool excluded) |
| task291 | v2 | ADS | 15 | behavior | executed | in 0 .. size-1, otherwise IndexError |
| task296 | v2 | ADS | 9 | behavior | executed | a negative weight |
| task296 | v2 | ADS | 10 | behavior | executed | a negative value |
| task296 | v2 | ADS | 11 | behavior | executed | a duplicate name |
| task296 | v2 | ADS | 12 | behavior | executed | or an item that is not a (str, int, int) triple |
| task296 | v2 | ADS | 13 | behavior | executed | with non-bool ints |
| task296 | v2 | ADS | 14 | behavior | executed | An empty items list returns (0, []) |
| task299 | v2 | ADS | 2 | behavior | executed | a 20,000 character input must finish within 2 seconds, so do not compare whole suffixes |
| task299 | v2 | ADS | 6 | behavior | executed | choosing the leftmost occurrence among equally long candidates |
| task299 | v2 | ADS | 7 | behavior | executed | or '' when no character repeats |
| task299 | v2 | ADS | 12 | behavior | executed | an empty text returns [] from suffix_array |
| task299 | v2 | ADS | 13 | behavior | executed | and lcp_array |
| task299 | v2 | ADS | 14 | behavior | executed | '' from longest_repeated_substring |
| task299 | v2 | ADS | 15 | behavior | executed | and 0 from count_occurrences |
| task232 | v2 | CAT | 13 | behavior | executed | and with "?" otherwise |
| task232 | v2 | CAT | 15 | behavior | executed | It raises TypeError if `secret` is not bytes or bytearray |
| task232 | v2 | CAT | 16 | behavior | executed | and ValueError if `expires_at` is negative |
| task232 | v2 | CAT | 17 | behavior | executed | returns False when the expires or sig piece is missing |
| task232 | v2 | CAT | 18 | behavior | executed | or appears more than once |
| task232 | v2 | CAT | 20 | behavior | executed | at most 20 [...] (longer digit strings return False rather than being converted) |
| task232 | v2 | CAT | 27 | behavior | executed | it raises TypeError only when `secret` is not bytes or bytearray |
| task237 | v2 | CAT | 4 | behavior | executed | It raises TypeError if seed is not bytes or bytearray |
| task237 | v2 | CAT | 5 | behavior | executed | and ValueError if n < 1 |
| task372 | v2 | CAT | 3 | behavior | executed | HMAC-SHA256 under secret |
| task372 | v2 | CAT | 4 | behavior | executed | of the bytes str(timestamp).encode() |
| task372 | v2 | CAT | 5 | behavior | executed | + b'.' + body |
| task372 | v2 | CAT | 10 | behavior | executed | whitespace around pairs is stripped |
| task372 | v2 | CAT | 11 | behavior | executed | a pair without '=' is ignored |
| task372 | v2 | CAT | 12 | behavior | executed | unknown keys are ignored |
| task372 | v2 | CAT | 19 | behavior | executed | abs( |
| task372 | v2 | CAT | 21 | behavior | executed | A non-str header [...] raises TypeError |
| task372 | v2 | CAT | 22 | behavior | executed | or a non-bytes body or secret, raises TypeError |
| task372 | v2 | CAT | 23 | behavior | executed | a tolerance that is negative |
| task372 | v2 | CAT | 26 | behavior | executed | A t value longer than 20 digits is treated as malformed and gives False rather than being converted |
| task254 | v2 | CCA | 1 | behavior | executed | The constructor raises ValueError if limit < 1 |
| task254 | v2 | CCA | 2 | behavior | executed | or window_seconds <= 0 |
| task264 | v2 | CCA | 15 | behavior | executed | An exception raised by fn propagates out of update |
| task264 | v2 | CCA | 16 | behavior | executed | and that update then installs nothing, so the reference keeps whatever object it holds at that moment |
| task264 | v2 | CCA | 18 | behavior | executed | retrying when another thread changed the tuple in between [...] 8 threads each pushing 500 items and then popping 500 items see all 4,000 items exactl [...] |
| task388 | v2 | CCA | 4 | behavior | executed | raises TypeError when any element of stages is not callable |
| task388 | v2 | CCA | 5 | behavior | executed | both checks happen before anything is read from source |
| task388 | v2 | CCA | 6 | behavior | executed | When stages is empty, the function returns every item of source as a list in order |
| task388 | v2 | CCA | 8 | behavior | executed | because every queue is bounded, a fast stage can never be more than buffer items ahead of the next stage plus the one result it is waiting to put |
| task388 | v2 | CCA | 10 | behavior | executed | End of input is signaled with a private sentinel object that is not None, so None is a valid item and a valid stage result |
| task388 | v2 | CCA | 11 | behavior | executed | When source [...] raises an exception [...] the same exception is raised from run_pipeline |
| task223 | v2 | DBS | 5 | behavior | executed | or when the row is already soft-deleted |
| task223 | v2 | DBS | 6 | behavior | executed | restore(row_id: int) -> None sets deleted_at back to NULL |
| task223 | v2 | DBS | 8 | behavior | executed | and KeyError when no row has that id |
| task223 | v2 | DBS | 18 | behavior | executed | ordered by id ascending |
| task223 | v2 | DBS | 21 | behavior | executed | The table name must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the constructor raises ValueError |
| task223 | v2 | DBS | 22 | behavior | executed | delete, restore, and purge each commit the connection after writing, so no transaction is left open |
| task349 | v2 | DBS | 9 | behavior | executed | an empty rows list returns all-zero counts |
| task349 | v2 | DBS | 15 | behavior | executed | a sqlite3.Error raised while processing a row rolls back only that row's savepoint |
| task349 | v2 | DBS | 16 | behavior | executed | and appends (index, str(error)) to errors |
| task349 | v2 | DBS | 18 | behavior | executed | The connection must have no open transaction when upsert_rows is called; otherwise sqlite3.OperationalError is raised before any row is processed |
| task349 | v2 | DBS | 19 | behavior | executed | and the caller's transaction is left open |
| task350 | v2 | DBS | 8 | behavior | executed | in sequence order |
| task350 | v2 | DBS | 14 | behavior | executed | and rowid is used when the referenced table has no primary key |
| task350 | v2 | DBS | 22 | behavior | executed | (a row that is an orphan under several foreign keys counts once) |
| task279 | v2 | DPS | 4 | behavior | executed | a bool [...] raises TypeError |
| task279 | v2 | DPS | 5 | behavior | executed | or any other type raises TypeError |
| task279 | v2 | DPS | 17 | behavior | executed | merge(other: RunningStats) -> RunningStats returns a new accumulator equal to one that received both sample sets, computed with the parallel formula: [...] |
| task279 | v2 | DPS | 18 | behavior | executed | min and max are the smaller and larger of the two |
| task279 | v2 | DPS | 21 | behavior | executed | merge with an argument that is not a RunningStats raises TypeError |
| task287 | v2 | DPS | 3 | behavior | executed | in first-appearance order |
| task287 | v2 | DPS | 16 | behavior | executed | iterations < 1 |
| task287 | v2 | DPS | 17 | behavior | executed | or a point that is not a pair |
| task287 | v2 | DPS | 18 | behavior | executed | of finite numbers |
| task287 | v2 | DPS | 19 | behavior | executed | (NaN or infinity raises ValueError) |
| task288 | v2 | DPS | 4 | behavior | executed | sf(x) -> float returns 1 - cdf(x) |
| task288 | v2 | DPS | 6 | behavior | executed | when p is a whole number the result is exactly sorted[p] with no interpolation term, so an infinite neighbor does not change it |
| task288 | v2 | DPS | 9 | behavior | executed | each distinct sample value |
| task288 | v2 | DPS | 11 | behavior | executed | Properties n (sample count) |
| task288 | v2 | DPS | 12 | behavior | executed | min |
| task288 | v2 | DPS | 13 | behavior | executed | max |
| task288 | v2 | DPS | 16 | behavior | executed | a NaN sample |
| task288 | v2 | DPS | 17 | behavior | executed | or q outside [0, 1] |
| task288 | v2 | DPS | 20 | behavior | executed | (bool included) |
| task269 | v2 | FIO | 14 | behavior | executed | unless show_hidden is True |
| task269 | v2 | FIO | 20 | behavior | executed | 0 shows only the root line |
| task269 | v2 | FIO | 22 | behavior | executed | a negative value raises ValueError |
| task401 | v2 | FIO | 2 | behavior | executed | without following symbolic links |
| task401 | v2 | FIO | 5 | behavior | executed | Files are grouped in three stages, each only within a group from the previous stage: by size; then by the sha256 of the first 4096 bytes; then by the [...] |
| task401 | v2 | FIO | 17 | behavior | executed | and changes nothing |
| task401 | v2 | FIO | 18 | behavior | executed | with action 'hardlink' it replaces every duplicate beyond the first file of each group by a hard link to that first file |
| task401 | v2 | FIO | 19 | behavior | executed | and returns the bytes reclaimed |
| task406 | v2 | FIO | 9 | behavior | executed | followed by ASCII digits |
| task406 | v2 | FIO | 10 | behavior | executed | leading zeros are not preserved, so '{01..03}' gives ['1', '2', '3'] |
| task406 | v2 | FIO | 11 | behavior | executed | a body like '{+1..3}' is not a range and is kept literally |
| task406 | v2 | FIO | 12 | behavior | executed | An empty alternative is allowed ('a{,b}' gives ['a', 'ab']) |
| task406 | v2 | FIO | 16 | behavior | executed | and duplicates |
| task406 | v2 | FIO | 18 | behavior | executed | of distinct relative paths |
| task406 | v2 | FIO | 27 | behavior | executed | a missing root raises FileNotFoundError |
| task200 | v2 | ODP | 10 | behavior | executed | a dark checkbox renders '{x} ' + label when checked |
| task200 | v2 | ODP | 11 | behavior | executed | and '{ } ' + label when not checked |
| task318 | v2 | ODP | 1 | behavior | executed | x and y must be int or float [...] (TypeError otherwise) |
| task318 | v2 | ODP | 2 | behavior | executed | and not bool |
| task318 | v2 | ODP | 4 | behavior | executed | label must be str (TypeError) |
| task318 | v2 | ODP | 6 | behavior | executed | or new, raises AttributeError |
| task318 | v2 | ODP | 7 | behavior | executed | and deleting an attribute raises AttributeError |
| task318 | v2 | ODP | 11 | behavior | executed | and the new values are validated like the constructor |
| task318 | v2 | ODP | 14 | behavior | executed | comparing with a non-Point returns False |
| task318 | v2 | ODP | 19 | behavior | executed | repr gives the form Point(x=1.0, y=2.0, label='a') |
| task323 | v2 | ODP | 1 | behavior | executed | class CurrencyMismatch(ValueError) |
| task323 | v2 | ODP | 2 | behavior | executed | amount must be int [...] (TypeError) |
| task323 | v2 | ODP | 3 | behavior | executed | and not bool |
| task323 | v2 | ODP | 4 | behavior | executed | currency must be str (TypeError) |
| task323 | v2 | ODP | 5 | behavior | executed | of exactly three |
| task323 | v2 | ODP | 6 | behavior | executed | uppercase |
| task323 | v2 | ODP | 8 | behavior | executed | and nothing else, so a trailing newline is invalid (ValueError) |
| task323 | v2 | ODP | 10 | behavior | executed | or deleting any attribute raises AttributeError |
| task323 | v2 | ODP | 13 | behavior | executed | + and - between two Money values with the same currency return a new Money |
| task323 | v2 | ODP | 14 | behavior | executed | different currencies raise CurrencyMismatch |
| task323 | v2 | ODP | 22 | behavior | executed | and raise CurrencyMismatch otherwise |
| task323 | v2 | ODP | 25 | behavior | executed | ratios must be a non-empty list of ints |
| task323 | v2 | ODP | 26 | behavior | executed | (bool raises TypeError) |
| task323 | v2 | ODP | 28 | behavior | executed | with a sum > 0, else ValueError |
| task323 | v2 | ODP | 32 | behavior | executed | or text that is not a decimal number raises ValueError |
| task323 | v2 | ODP | 36 | behavior | executed | repr gives Money(1234, 'EUR') |
| task301 | v2 | SPT | 7 | behavior | executed | if the innermost open marker is '*', the position is read as a single '*' that closes it |
| task301 | v2 | SPT | 9 | behavior | executed | em for '*') |
| task301 | v2 | SPT | 13 | behavior | executed | and no square bracket in the url |
| task301 | v2 | SPT | 17 | behavior | executed | the look-ahead for ']' and ')' stops at the next '[' (and, for ')', at the next ']'), so the whole render is linear in the length of the text even for [...] |
| task301 | v2 | SPT | 18 | behavior | executed | every other & < > in ordinary text is escaped |
| task301 | v2 | SPT | 20 | behavior | executed | an empty string returns '' |
| task308 | v2 | SPT | 10 | behavior | executed | and an empty text returns a list holding one empty string |
| task308 | v2 | SPT | 15 | behavior | executed | an empty sep |
| task308 | v2 | SPT | 16 | behavior | executed | a sep that is a bracket |
| task308 | v2 | SPT | 18 | behavior | executed | a brackets string of odd length |
| task308 | v2 | SPT | 19 | behavior | executed | or a character that appears in both brackets and quotes |
| task308 | v2 | SPT | 21 | behavior | executed | ignoring quotes (every character counts, brackets inside quotes still count) |
| task311 | v2 | SPT | 8 | behavior | executed | a CSI sequence whose next character after the parameter and intermediate bytes is not a final byte (for example a non-ASCII character) is malformed: t [...] |
| task311 | v2 | SPT | 12 | behavior | executed | 0 for control characters (categories Cc |
| task311 | v2 | SPT | 13 | behavior | executed | and Cf) |
| task311 | v2 | SPT | 14 | behavior | executed | for combining characters (unicodedata.combining(ch) != 0) |
| task311 | v2 | SPT | 22 | behavior | executed | and split evenly for 'center' |
| task311 | v2 | SPT | 23 | behavior | executed | with the extra space on the right |
| task311 | v2 | SPT | 24 | behavior | executed | an unknown align raises ValueError |
| task311 | v2 | SPT | 25 | behavior | executed | and so does a text whose display width already exceeds width |
| task311 | v2 | SPT | 26 | behavior | executed | width < 0 [...] raises ValueError |
| task332 | v2 | TCQ | 2 | behavior | executed | function and method |
| task332 | v2 | TCQ | 4 | behavior | executed | including definitions inside if |
| task332 | v2 | TCQ | 7 | behavior | executed | try, |
| task332 | v2 | TCQ | 11 | behavior | executed | or 'Arguments:' |
| task332 | v2 | TCQ | 14 | behavior | executed | optionally prefixed by one or two asterisks |
| task332 | v2 | TCQ | 17 | behavior | executed | or at a line indented no more than the 'Args:' line |
| task332 | v2 | TCQ | 19 | behavior | executed | keyword-only |
| task332 | v2 | TCQ | 20 | behavior | executed | *args |
| task332 | v2 | TCQ | 21 | behavior | executed | and **kwargs names |
| task332 | v2 | TCQ | 23 | behavior | executed | and cls |
| task332 | v2 | TCQ | 25 | behavior | executed | and names that start with an underscore |
| task332 | v2 | TCQ | 27 | behavior | executed | (asterisks removed) |
| task332 | v2 | TCQ | 30 | behavior | executed | each group in source order of the names |
| task332 | v2 | TCQ | 32 | behavior | executed | <func> is the qualified name (Class.method |
| task334 | v2 | TCQ | 4 | behavior | executed | but not inside a function [...] nested in it |
| task334 | v2 | TCQ | 6 | behavior | executed | a bare raise (no expression) is fine |
| task334 | v2 | TCQ | 7 | behavior | executed | and raise X from e [...] is fine |
| task334 | v2 | TCQ | 8 | behavior | executed | or raise X from None is fine |
| task334 | v2 | TCQ | 10 | behavior | executed | whose body consists only of |
| task337 | v2 | TCQ | 1 | behavior | executed | a def [...] whose name starts with test_ |
| task337 | v2 | TCQ | 2 | behavior | executed | or async def |
| task337 | v2 | TCQ | 4 | behavior | executed | or directly inside a class |
| task337 | v2 | TCQ | 6 | behavior | executed | (qualified as Class.test_name) |
| task337 | v2 | TCQ | 8 | behavior | executed | lambda expressions |
| task337 | v2 | TCQ | 14 | behavior | executed | or asyncio |
| task337 | v2 | TCQ | 15 | behavior | executed | signal 'random' when a call's callee is the attribute random |
| task337 | v2 | TCQ | 16 | behavior | executed | randint |
| task337 | v2 | TCQ | 20 | behavior | executed | earlier |
| task337 | v2 | TCQ | 22 | behavior | executed | (earlier meaning a smaller line number) |
| task337 | v2 | TCQ | 35 | behavior | executed | then signal |
| task243 | v2 | WNT | 3 | behavior | executed | and lowercases each directive name |
| task243 | v2 | WNT | 4 | behavior | executed | value may be wrapped in double quotes, which are removed |
| task243 | v2 | WNT | 17 | behavior | executed | Any other directive is stored as True when it has no value |
| task243 | v2 | WNT | 18 | behavior | executed | and as its raw string value otherwise |
| task243 | v2 | WNT | 20 | behavior | executed | Empty items produced by consecutive commas are ignored |
| task243 | v2 | WNT | 23 | behavior | executed | otherwise it selects the lifetime as s-maxage when shared is True |
| task243 | v2 | WNT | 28 | behavior | executed | age_seconds must be an int [...] otherwise ValueError |
| task243 | v2 | WNT | 30 | behavior | executed | age_seconds < 0 raises ValueError |
| task252 | v2 | WNT | 5 | behavior | executed | big-endian |
| task252 | v2 | WNT | 8 | behavior | executed | the MASK bit is set |
| task252 | v2 | WNT | 9 | behavior | executed | the key follows the length |
| task252 | v2 | WNT | 10 | behavior | executed | and the payload is XORed byte by byte with key[i % 4] |
| task252 | v2 | WNT | 14 | behavior | executed | and TypeError when payload is not bytes |
| task252 | v2 | WNT | 15 | behavior | executed | (a bytearray is not accepted) |
| task252 | v2 | WNT | 18 | behavior | executed | with the payload unmasked |
| task252 | v2 | WNT | 19 | behavior | executed | It raises ValueError when data is shorter than the frame requires |
| task252 | v2 | WNT | 20 | behavior | executed | when any RSV bit is set |
| task252 | v2 | WNT | 22 | behavior | executed | or when the length uses a longer form than necessary (for example the 126 form for a length below 126, or the 127 form for a length below 65536) |
| task385 | v2 | WNT | 4 | behavior | executed | now must be an int [...] otherwise ValueError |
| task385 | v2 | WNT | 5 | behavior | executed | that is not a bool |
| task385 | v2 | WNT | 7 | behavior | executed | Counts are kept per (key, window start) |
| task026 | v1 | ADS | 3 | behavior | executed | Permutations are taken by position, not by value, so duplicate elements produce duplicate tuples |
| task026 | v1 | ADS | 6 | example | executed | Example: permutations([1,2,3]) -> [(1,2,3),(1,3,2),(2,1,3),(2,3,1),(3,1,2),(3,2,1)] |
| task069 | v1 | CAT | 3 | behavior | executed | JWT segments omit base64 '=' padding, so the decoder must re-add padding before decoding |
| task176 | v1 | CCA | 7 | behavior | executed | get(timeout: float \| None = None) returns and removes the oldest item |
| task176 | v1 | CCA | 9 | behavior | executed | and raises TimeoutError if timeout seconds elapse first |
| task176 | v1 | CCA | 12 | example | read | Example: q = BoundedBlockingQueue(1); q.put('a') returns True and size() is 1; a second thread calling q.put('b') blocks; once the first thread calls [...] |
| task077 | v1 | DBS | 1 | behavior | executed | creates a new SQLite table whose columns are the header names |
| task077 | v1 | DBS | 2 | behavior | executed | (every column typed TEXT) |
| task077 | v1 | DBS | 5 | behavior | executed | table_name [...] must be a valid identifier matching [A-Za-z_][A-Za-z0-9_]* [...] any name that is not a valid identifier raises ValueError |
| task121 | v1 | DBS | 5 | behavior | executed | (empty list when the page is past the end) |
| task121 | v1 | DBS | 7 | behavior | executed | or page [...] < 1 |
| task04 | v1 | DPS | 2 | behavior | executed | Rows whose `col` value is non-numeric (cannot be parsed as a float) are skipped |
| task04 | v1 | DPS | 4 | behavior | executed | absent from the header |
| task04 | v1 | DPS | 5 | behavior | executed | or contains only non-numeric values |
| task14 | v1 | DPS | 5 | behavior | executed | Raises KeyError if the `key` column is absent from the header |
| task061 | v1 | FIO | 3 | behavior | executed | Returns 0 for an empty directory |
| task061 | v1 | FIO | 5 | behavior | executed | if `path` exists but is not a directory (e.g. a regular file), raise NotADirectoryError |
| task061 | v1 | FIO | 6 | behavior | executed | Symbolic links are neither followed nor counted (only real regular files contribute) |
| task154 | v1 | FIO | 10 | behavior | executed | raises FileNotFoundError if `path` does not exist |
| task154 | v1 | FIO | 11 | behavior | executed | concatenates the raw bytes of each file in `parts`, in the given order, into a single new file at `dest` |
| task123 | v1 | ODP | 2 | behavior | executed | 'rectangle' (width, height) |
| task02 | v1 | SPT | 4 | behavior | executed | and is collapsed |
| task02 | v1 | SPT | 5 | behavior | executed | and leading/trailing whitespace is ignored |
| task02 | v1 | SPT | 6 | behavior | executed | A string that is empty [...] returns "" |
| task051 | v1 | SPT | 1 | behavior | executed | lowercases the whole text [...] Everything else becomes lowercase |
| task051 | v1 | SPT | 4 | behavior | executed | ! |
| task051 | v1 | SPT | 5 | behavior | executed | or ? |
| task051 | v1 | SPT | 7 | behavior | executed | quotes |

## Rules that no test checks (63)

Quotes longer than 150 characters are cut here. The full quote, the failing tests and the note are in `reqmap_rules.csv`.

| Task | Set | Category | Rule | Kind | Basis | Quote |
|---|---|---|---|---|---|---|
| task232 | v2 | CAT | 1 | behavior | executed | each of the form name=value with no decoding |
| task232 | v2 | CAT | 10 | behavior | executed | UTF-8 |
| task372 | v2 | CAT | 13 | behavior | executed | several v1 values may appear |
| task372 | v2 | CAT | 25 | behavior | executed | or not an int raises ValueError |
| task264 | v2 | CCA | 12 | behavior | executed | read-only |
| task264 | v2 | CCA | 13 | behavior | executed | Every operation runs under one lock owned by the reference, so get, set, compare_and_set and get_and_set are each atomic |
| task223 | v2 | DBS | 20 | behavior | executed | list_deleted() [...] ordered by id ascending |
| task349 | v2 | DBS | 5 | behavior | executed | rows must be dicts |
| task350 | v2 | DBS | 12 | behavior | executed | in primary key order, one per foreign key column |
| task350 | v2 | DBS | 13 | behavior | executed | (ValueError when the primary key has fewer columns) |
| task350 | v2 | DBS | 16 | behavior | executed | then foreign key id |
| task350 | v2 | DBS | 20 | behavior | executed | inside one transaction |
| task287 | v2 | DPS | 2 | behavior | executed | where distinct_points is the list of unique points |
| task287 | v2 | DPS | 9 | behavior | executed | the loop stops after iterations rounds |
| task288 | v2 | DPS | 19 | behavior | executed | a sample that is not an int or float [...] raises TypeError |
| task269 | v2 | FIO | 4 | behavior | executed | os.path.normpath(root) |
| task269 | v2 | FIO | 7 | behavior | executed | name.lower() |
| task269 | v2 | FIO | 8 | behavior | executed | with ties broken by the exact name |
| task269 | v2 | FIO | 10 | behavior | executed | it is grouped with the files |
| task401 | v2 | FIO | 13 | behavior | executed | min_size must be an int |
| task323 | v2 | ODP | 7 | behavior | executed | ASCII letters A to Z |
| task323 | v2 | ODP | 20 | behavior | executed | (decimal ROUND_HALF_EVEN applied to Decimal(amount) * Decimal(str(factor))) |
| task308 | v2 | SPT | 6 | behavior | executed | a quoted segment starts at a quote character and ends at the next unescaped occurrence of the same character |
| task308 | v2 | SPT | 17 | behavior | executed | or quote character |
| task311 | v2 | SPT | 28 | behavior | executed | Non-str input raises TypeError |
| task332 | v2 | TCQ | 5 | behavior | executed | for, |
| task332 | v2 | TCQ | 6 | behavior | executed | while, |
| task332 | v2 | TCQ | 8 | behavior | executed | and with blocks) |
| task332 | v2 | TCQ | 9 | behavior | executed | a line whose stripped text is exactly |
| task332 | v2 | TCQ | 15 | behavior | executed | continuation lines that do not match this shape are ignored |
| task332 | v2 | TCQ | 36 | behavior | executed | non-str source raises TypeError |
| task334 | v2 | TCQ | 5 | behavior | executed | or class definition nested in it |
| task334 | v2 | TCQ | 14 | behavior | executed | or any combination of those |
| task334 | v2 | TCQ | 18 | behavior | executed | non-str source raises TypeError |
| task337 | v2 | TCQ | 5 | behavior | executed | at module level or directly inside a class |
| task337 | v2 | TCQ | 11 | behavior | executed | or async def, including the methods of a nested class) |
| task337 | v2 | TCQ | 17 | behavior | executed | choice |
| task337 | v2 | TCQ | 18 | behavior | executed | or shuffle on the name random |
| task337 | v2 | TCQ | 21 | behavior | executed | in the same test body |
| task337 | v2 | TCQ | 25 | behavior | executed | datetime.utcnow |
| task243 | v2 | WNT | 7 | behavior | executed | and stale-while-revalidate |
| task243 | v2 | WNT | 11 | behavior | executed | The directives no-cache [...] are stored as True whether or not a value is present |
| task243 | v2 | WNT | 12 | behavior | executed | no-store |
| task243 | v2 | WNT | 13 | behavior | executed | must-revalidate |
| task243 | v2 | WNT | 15 | behavior | executed | public |
| task243 | v2 | WNT | 16 | behavior | executed | and immutable |
| task069 | v1 | CAT | 2 | behavior | executed | base64url-encoded |
| task069 | v1 | CAT | 4 | behavior | executed | Raises ValueError if the token has no '.' |
| task069 | v1 | CAT | 5 | behavior | executed | the segment is not valid base64url |
| task069 | v1 | CAT | 8 | example | executed | Example: decode_jwt_header("eyJhbGciOiJIUzI1NiJ9.payload.sig") -> {"alg": "HS256"} |
| task176 | v1 | CCA | 5 | behavior | executed | timeout=None waits forever |
| task176 | v1 | CCA | 6 | behavior | executed | timeout=0 tries once without blocking |
| task077 | v1 | DBS | 7 | behavior | executed | and are double-quoted when interpolated |
| task077 | v1 | DBS | 10 | behavior | executed | A CSV with only a header and no columns returns 0 |
| task077 | v1 | DBS | 11 | example | read | Example: csv_to_sqlite("data.csv", "out.db", "records") -> 42 |
| task061 | v1 | FIO | 7 | example | read | Example: dir_size("/tmp/mydir") -> 1024 |
| task154 | v1 | FIO | 3 | behavior | executed | with os.makedirs(exist_ok=True) |
| task123 | v1 | ODP | 4 | behavior | executed | an .area() -> float method |
| task02 | v1 | SPT | 8 | example | executed | Example: reverse_words("  hello   world ") -> "world hello" |
| task051 | v1 | SPT | 8 | behavior | executed | or other non-letter characters (which are left unchanged and preserved in place) |
| task051 | v1 | SPT | 9 | example | executed | Example: normalize_case("hello world. HOW ARE YOU?") -> "Hello world. How are you?" |
| task134 | v1 | TCQ | 2 | behavior | executed | in source order (by line then column) |
| task090 | v1 | WNT | 4 | example | executed | Example: guess_mime("index.HTML") -> "text/html" |
