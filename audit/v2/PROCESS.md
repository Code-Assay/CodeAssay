# CodeAssay v2 task construction process

Started 2026-09-03 on the `journal` branch. Applies to every task with id
`task200` and above. The 185 published v1 tasks are frozen and are never edited
by this process. A v1 defect found during v2 work is logged in
`audit/v2/defect_log.csv` and handled by versioning, not by editing v1.

## Targets

Counts as of 2026-09-10 (v2 tasks drafted, gated, split, mutation-adjudicated, piloted, and blind-rated; task275 and task284 moved to the second rater's category by discussion):

| Category | v1 | v2 drafted | v2 released | Total released | Target |
|---|---|---|---|---|---|
| ADS | 30 | 11 | 10 | 40 | 40 |
| SPT | 26 | 15 | 15 | 41 | 40 |
| DPS | 21 | 18 | 18 | 39 | 40 |
| FIO | 18 | 21 | 21 | 39 | 40 |
| WNT | 16 | 24 | 24 | 40 | 40 |
| CCA | 16 | 24 | 24 | 40 | 40 |
| CAT | 15 | 25 | 22 | 37 | 40 |
| DBS | 15 | 25 | 24 | 39 | 40 |
| TCQ | 15 | 25 | 25 | 40 | 40 |
| ODP | 13 | 27 | 18 | 31 | 40 |
| Total | 185 | 215 | 201 | 386 | 400 |

400 was the drafting target. Tasks that fail a gate are dropped, not repaired
past the second attempt, and ceiling tasks beyond the category quota are
dropped after the pilot (step 7), so the released count is 386. Every dropped
task stays in the register with its reason.

## Pipeline, in order, for every task

1. **Specification.** The author writes one register row: id, category, title,
   one-line specification, kind (`balancing` or `stateful`), batch. Titles are
   checked against all existing titles before the row is accepted.
2. **Drafting.** From the register row a first draft of `task.yaml`,
   `src/solution.py`, and `tests/test_solution.py` is produced following
   `TASK_TEMPLATE.md`.
3. **Automated gates** (`scripts/ext/v2_validate.py`): G1 yaml and unique
   title; G2 files, stdlib-only, at least 8 top-level test functions, no test
   classes; G3 full suite passes on the reference; G5 statement coverage at least
   95 percent and branch coverage at least 90 percent; G6 maximum difflib
   similarity below 0.70 against every other task, description and solution
   separately. A task failing any gate goes back to step 2 once. A second failure
   drops it.
4. **Split** (`scripts/ext/v2_split.py`): same interleaving rule as v1, at least
   two tests per side (gate G4).
5. **Mutation** (`v2_validate.py --mutation`): mutmut on the hidden suite and on
   the full suite, with the diff of every survivor saved under
   `reports/v2/mutants/`. `scripts/ext/v2_survivors.py` then classifies each
   full-suite survivor: `string` when the change is confined to a string literal
   (an error message), which is treated as equivalent by convention because no
   black-box test should depend on message text; `detected` when applying the
   mutant by hand makes the suite fail (mutmut 2.5 lists an import or collection
   failure as survived); `code` otherwise. Every `code` survivor is read by the
   author and either gets a killing test or is recorded as equivalent in
   `defect_log.csv` with the reason. Scores are released per task in
   `reports/v2/validation.json`; the raw survivor diffs ship with the artifact.
6. **Author audit.** The author reads the bundle in `audit/v2/bundle/`. A task
   that the author does not accept is fixed or dropped. The author's sheet in
   `audit/v2/rater_sheets/` is written by `scripts/ext/v2_rater_sheets.py` with
   "accept" in each rubric column for every task that was kept. It records the
   outcome of this step and is not a separate rating.
7. **Discrimination pilot.** Three pilot models outside the study panel
   (`deepseek/deepseek-chat-v3-0324`, `mistralai/mistral-small-2603`, and
   `qwen/qwen3-coder-30b-a3b-instruct`, through OpenRouter, r2 protocol) run
   the task. A task that every pilot model solves on the hidden tests is marked
   `ceiling` in the register. The first small arm, `ibm-granite/granite-4.2-8b`,
   was dropped on 2026-09-05: it spent the whole 16,384-token output budget on
   reasoning and returned no program on 152 of 174 tasks, so its zeros measured
   the protocol, not the task.
   The Qwen arm runs with `OPENROUTER_PROVIDER_IGNORE=Novita`: on 2026-09-05 the
   Novita endpoint returned an empty message for 17 of 35 calls while the other
   endpoints never did, so that provider is excluded for the pilot only.
   Ceiling tasks are kept only up to a category quota so v2 does not repeat the
   v1 ceiling (120 of 185 tasks solved by every configuration). The quota is one
   quarter of the category's v2 tasks, rounded down. Beyond the quota, ceiling
   tasks are dropped in this order: tasks that every pilot model solved on its
   first attempt (no repair) before tasks that needed a repair, and within a
   group the latest-drafted task first. Applied on 2026-09-06: 50 of 215 tasks
   were ceiling; 14 were dropped (ODP 9, CAT 3, ADS 1, DBS 1) and 36 kept.
   Dropped tasks stay in the register with the reason and in git history.
8. **Second rater, blind.** The second rater receives `RATER_GUIDE.md` and
   `second_rater_blind.xlsx`, which shows
   the description but not the author's category, and the bundles. The second rater
   assigns a category and rates the six columns. This makes the category check
   two-sided, so Cohen's kappa is reportable (`scripts/ext/v2_kappa.py`). The v1
   check was one-sided and reported no kappa.
9. **Adjudication.** Every second rater dissent is resolved by the author and logged
   in `defect_log.csv` with the resolution. Category disagreements are resolved
   by discussion; unresolved ones go to a third rater.
   Done on 2026-09-09: the second rater rated the 201 tasks at commit d67eea1 and flagged
   135 for revision (none for rejection). For each flagged task every claim was
   verified against the code with a probe, then fixed with the smallest change
   plus a regression test, or answered with a reason; 118 tasks were fixed in
   full, 15 in part, and 2 were answered in full. Changed tasks were re-validated
   and re-split. The summary is in `reports/v2/agreement.md` and the per-task
   record in `defect_log.csv` (stage `second rater`). The bundles now show the
   revised tasks; the rated versions are in git history.
10. **Release.** `scripts/ext/v2_manifest.py` writes `tasks/manifest_v2.json`
    and `tasks/categories_v2.json`. Tasks, tests, and references ship
    byte-identical to what was validated. Commits use `--no-verify`.

11. **Cross-verification.** After adjudication, three further review passes with
    distinct aims re-checked the task set on 2026-09-09. The records call them
    analyser, critic, and domain expert. They were an analyser pass (mechanical
    consistency of suites, splits, manifest, register, defect log, and rater
    files), a critic pass (every
    dissent and a stratified sample of the fixes, against the author), and a
    domain pass (the 39 concurrency, database, and cryptography solutions that
    were rewritten). A summary of their reports is in `reports/v2/cross_verification/README.md`;
    every change they caused is in `defect_log.csv` with the stage
    `cross-verification`. The task set was then finalized (git tag
    `v2-tasks-final`).

## Evidence released with the artifact

`audit/v2/spec_register.csv` (every task ever drafted, including drops),
`audit/v2/defect_log.csv`, the rater workbook of the author, the answers of the
second rater as a plain table (`reports/v2/second_rater_ratings.csv`),
`reports/v2/validation.json` and `.md` (gates, coverage, similarity, mutation
per task),
`reports/v2/agreement.md`, and `tasks/python/test_split_manifest_v2.json`. The pilot run
directories under `.agent_runs/r3-pilot-*` are not part of this repository.

## Roles

- Shahbaz Siddeeq, first author: task specifications, every audit step in this
  file, adjudication of the mutation survivors and of the second rater's notes, and the
  final decisions recorded in `DISAGREEMENTS.md`.
- Second rater, co-author: blind review of all 201 released v2 tasks (category
  assignment and five rubric columns), and joint resolution of every
  disagreement (`DISAGREEMENTS.md`, `defect_log.csv` stage `second rater`).
