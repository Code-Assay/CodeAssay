# Specification: two extraction rules on the same first replies

Script: `scripts/ext/fb7_extraction_rule.py`. Outputs: `reports/r3_fb7/extraction_rule_*.csv` and `NUMBERS_extraction_rule.md`.

Run from the root of the repository: `.venv/bin/python scripts/ext/fb7_extraction_rule.py` (option `--no-write` computes and prints only). Run time 26 to 36 seconds in two runs alone and 57 to 133 seconds as a step of the chain, most of it opening files. Two runs wrote the same bytes.

## Status

This analysis was specified after the results of the study were known. First values had been computed in scratch form before this specification and the script were written. The analysis is a description. It holds no test of a hypothesis and no p value. Nothing here replaces a planned result of the study.

## Question

Two models (Ministral 14B and Qwen3.6 35B) were run again with a lenient extraction rule. The later runs are new calls. A difference between the later and the primary runs therefore mixes the effect of the rule with whatever differs between two sets of runs. The later runs store the raw reply of every call, so both rules can be applied to the same replies. The primary runs did not store raw replies.

## Data

The 20 later runs (`.agent_runs/sens_extract/`, two models, two prompts, five repetitions, 386 tasks) with `grades.csv`, the stored programs and `raw/<task>__attempt<n>__<start>.txt`. The ten primary runs of each of the two models with `grades.csv` and the stored programs.

The two rules are the two branches of `extract_code` in `scripts/agents/openrouter_agent.py`. The script imports the function and does not copy it. The primary rule takes the first fenced block of the reply, or the whole reply when there is none. The lenient rule drops lines that hold only a file path and takes the first fenced block that parses as Python and holds a definition, an import or an assignment.

A text is "only a file path" by the test of `short_file` in `scripts/ext/r3_stats.py`: at most 200 bytes and one path that ends in `.py`.

The reply of the start that was kept. A cell can hold more than one stored first reply when the task was started again. The script takes the last stored reply whose program under the lenient rule equals the stored initial program. It checks that such a reply exists for every cell (7,720 first replies) and for every second reply against the stored final program.

## Estimand 1: rule, calls fixed

Unit: the first reply of a cell, 1,930 per model and prompt.

The share of initial programs that pass the hidden tests

- under the lenient rule: the stored grade of the later runs (`attempt1_hidden_pass`);
- under the primary rule applied to the same replies: a reply for which the primary rule gives only a file path counts as a failure; a reply for which both rules give the same text takes the stored grade; a reply for which the primary rule gives another text is not graded, so the share is a range from "all of them fail" to "all of them pass".

No stored program is executed.

## Estimand 2: sets of runs, rule fixed

Estimand 1 under the primary rule, minus the pass rate of the initial program in the primary runs of the same model and prompt. Name: the difference between the two sets of runs under the same rule. It holds the variation between calls and anything else that differs between the two sets, such as the time of the runs or the state of the endpoint. It must not be called the variation between calls alone.

As a yardstick the file gives the lowest and the highest single run of each set under the same rule. No interval and no test.

## Scope

- Only the initial program is compared. For the final program the second calls that the primary rule would have made were not made.
- The rule effect is measured on the replies of the later runs. That it is similar for the replies of the primary runs is assumed and not shown. The counts of replies that hold only a path under the primary rule are close in the two sets of runs, which supports the assumption for Ministral 14B.
- Nothing is said on the other 24 models.

## Count of replies that hold only a path

For Ministral 14B under the standard prompt the primary rule gives only a file path for 446 first replies of the later runs. In 445 of them the lenient rule finds a program. In one the reply holds nothing but the path, so both rules give the path and the stored initial program of the later run is the path. Two scratch computations gave 446 and 445 for this reason: one counted every reply for which the primary rule gives a path, the other counted such a reply as "same text under both rules" when the lenient rule gave the path as well. The count that compares with the initial programs of the primary runs that are only a path (455) is 446.

For Qwen3.6 35B the two rules give the same text for 3,845 of the 3,860 first replies. In 439 of these the text is only a file path, since the reply holds nothing else. In 3,406 it is a program.

## Files

- `extraction_rule_replies.csv`: first and second replies of the kept start by class (same text and a program; same text and only a path; primary rule a path and lenient rule a program; primary rule another text).
- `extraction_rule_initial_pass.csv`: per model and prompt, the passes and shares under each rule, the primary runs, the two differences, and the lowest and highest single run of each set.
- `extraction_rule_runs.csv`: the initial pass rate of every run under each rule.
- `extraction_rule_paths.csv`: replies and programs that are only a path, by task set, for the primary runs and for the later runs under each rule.
- `extraction_rule_final_paths.csv`: final programs of the primary runs that are only a path, by whether the initial program was a path as well.
- `extraction_rule_kept_reply.csv`: counts behind the choice of the kept reply.
- `extraction_rule_checks.csv`, `extraction_rule_numbers.csv`, `NUMBERS_extraction_rule.md`.

## Checks in the script

Per model and prompt (`extraction_rule_checks.csv`): 1,930 cells, each with a stored first reply; the lenient rule gives the stored initial program for every first reply and the stored final program for every second reply; the initial pass rates and the counts of programs that are only a path equal to `reports/r3/r3_sens_extract.csv`; no program that is only a path passes the hidden tests; no reply for which the lenient rule gives a path and the primary rule does not.

## Rounding

Shares are rounded once from the exact fraction, halves away from zero (`scripts/ext/fb6_rounding.py`). A difference is taken before rounding.

## What a reader needs

The raw replies of the 20 later runs. They are not part of the code repository.
