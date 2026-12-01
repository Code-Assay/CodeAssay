# Repeat of the discrimination pilot on the frozen v2 tasks

Written by `scripts/ext/fb3_pilot_repeat.py` from the stored results. Per task values are in `pilot_repeat.csv`, all counts and the task lists are in `pilot_repeat.json`.

## Run

- Date of the calls (UTC): 2026-11-23.
- Tasks: the 201 v2 tasks of the tag `v2-tasks-final` (commit `4d78c241`). The script checked that `tasks/` is identical to the tag before it started.
- One run per model. Run folders: `.agent_runs/r3-pilotrep-deepseek__deepseek-chat-v3-0324/`, `.agent_runs/r3-pilotrep-mistralai__mistral-small-2603/`, `.agent_runs/r3-pilotrep-qwen__qwen3-coder-30b-a3b-instruct/`.
- Generation: `scripts/agents/openrouter_agent.py` (file sha256 `08eff7ca049dd4b4`), standard prompt, temperature 0, 16,384 output tokens, timeout 60 s, first 80 lines of the public test file in the prompt, one second call when the initial program fails the public tests, PYTHONHASHSEED=0. No top_p, seed, reasoning setting or provider list was sent.
- A task whose first call ended with an API error and no program was run again once at the end of the run.
- Grading: `run_suite` of `scripts/ext/r3_run.py`, the function of the main study, on the frozen hidden suites. Every final program was graded twice. A task counts as passed when the hidden suite ends with no failure. The grading process had no API key in its environment.

## Models and endpoints

| model | endpoints listed at the start (provider, tag, quantization, USD per million input and output tokens) | provider excluded | providers that served the calls | model name returned |
|---|---|---|---|---|
| `deepseek/deepseek-chat-v3-0324` | SiliconFlow `siliconflow/fp8` fp8 0.25 / 1 | none | SiliconFlow 295 | deepseek/deepseek-chat-v3-0324 |
| `mistralai/mistral-small-2603` | Mistral `mistral/zdr` unknown 0.15 / 0.6; Mistral `mistral/eu` unknown 0.165 / 0.66; Mistral `mistral/us` unknown 0.165 / 0.66 | Novita | Mistral 330 | mistralai/mistral-small-2603 |
| `qwen/qwen3-coder-30b-a3b-instruct` | SiliconFlow `siliconflow/fp8` fp8 0.07 / 0.28; Amazon Bedrock `amazon-bedrock/us-west-2` unknown 0.15 / 0.6 | Novita | Amazon Bedrock 302, SiliconFlow 34 | qwen/qwen3-coder-30b-a3b-instruct |

## Results per model

| model | tasks with a program | passed hidden suite (of 201) | passed with the initial program | second calls | API errors | tasks run again | old pilot, passed (same 201 tasks) | old pilot, second calls |
|---|---|---|---|---|---|---|---|---|
| `deepseek/deepseek-chat-v3-0324` | 201 | 97 | 91 | 94 | 0 | 0 | 103 | 92 |
| `mistralai/mistral-small-2603` | 201 | 66 | 58 | 129 | 0 | 0 | 69 | 125 |
| `qwen/qwen3-coder-30b-a3b-instruct` | 201 | 63 | 54 | 135 | 0 | 0 | 68 | 122 |

The two gradings of the final programs disagree on 0 programs.
`qwen/qwen3-coder-30b-a3b-instruct`: 4 replies stopped at the output limit.

## Ceiling count

- Tasks whose final program passes the hidden suite for all three models: 26 of 201.
- Of these, tasks where no model made a second call: 13. In the old pilot this count was 14 of the 36 kept ceiling tasks.
- Tasks whose initial program passes the hidden suite for all three models: 21.
- Tasks that no model passes: 78.
- Old pilot: 50 of 215 drafted tasks were at the ceiling and 36 of them are among the 201 frozen tasks (the register marks 36).
- Of the 36 old ceiling tasks, 15 are at the ceiling again and 21 are not. 11 tasks are at the ceiling now and were not in the old pilot.
- 143 of the 201 tasks have a description, public test file or hidden test file that differs from the copy in the old pilot folder. This holds for 19 of the 21 old ceiling tasks that are no longer at the ceiling and for 7 of the 11 new ones.

Old ceiling tasks no longer at the ceiling: task204, task232, task233, task234, task253, task271, task272, task277, task290, task294, task314, task347, task354, task356, task363, task380, task383, task390, task409, task413, task414.

New ceiling tasks: task203, task209, task237, task239, task242, task257, task258, task286, task300, task322, task331.

## Ceiling count per category

The quota of the old pilot is one quarter of the drafted tasks of the category, rounded down (PROCESS.md step 7). Categories are those of the register.

| category | drafted | quota | frozen tasks | old pilot ceiling, drafted | old pilot ceiling, kept | ceiling in this run | of these without a second call | above the quota |
|---|---|---|---|---|---|---|---|---|
| ADS | 11 | 2 | 10 | 3 | 2 | 0 | 0 | 0 |
| SPT | 15 | 3 | 15 | 1 | 1 | 2 | 0 | 0 |
| DPS | 18 | 4 | 18 | 4 | 4 | 2 | 0 | 0 |
| FIO | 21 | 5 | 21 | 5 | 5 | 2 | 1 | 0 |
| WNT | 24 | 6 | 24 | 3 | 3 | 1 | 0 | 0 |
| CCA | 24 | 6 | 24 | 3 | 3 | 4 | 2 | 0 |
| CAT | 25 | 6 | 22 | 9 | 6 | 4 | 3 | 0 |
| DBS | 25 | 6 | 24 | 7 | 6 | 3 | 0 | 0 |
| TCQ | 25 | 6 | 25 | 0 | 0 | 1 | 1 | 0 |
| ODP | 27 | 6 | 18 | 15 | 6 | 7 | 6 | 1 |
| all | 215 | 50 | 201 | 50 | 36 | 26 | 13 | 1 |

Categories above the quota in this run: ODP.

## Cost and tokens

| model | requests | input tokens | output tokens | cost logged by OpenRouter (USD) | calls without a logged cost | tokens at the highest listed price (USD) |
|---|---|---|---|---|---|---|
| `deepseek/deepseek-chat-v3-0324` | 295 | 357,181 | 237,563 | 0.3269 | 0 | 0.3269 |
| `mistralai/mistral-small-2603` | 330 | 420,192 | 244,030 | 0.2136 | 0 | 0.2304 |
| `qwen/qwen3-coder-30b-a3b-instruct` | 336 | 399,045 | 394,870 | 0.2843 | 0 | 0.2968 |
| all | 961 | 1,176,418 | 876,463 | 0.8248 | 0 | 0.8540 |

Requests and tokens are those of `cost_ledger.json`, which counts calls that returned a response. The token budget of the harness was set to 1,500,000 tokens per run and was not reached. The old pilot used 984 requests, 1,107,341 input and 801,597 output tokens for 215 tasks.

## Differences from the old pilot that could not be removed

1. Date. The old pilot ran from 2026-09-04 to 2026-09-05. This run was made on 2026-11-23.
2. Model snapshot. The identifiers are the same and the returned model name is the identifier in both runs. Whether the providers serve the same weights and the same serving software as in September cannot be checked from the responses.
3. Providers (calls served). `deepseek/deepseek-chat-v3-0324`: then GMICloud 137, SiliconFlow 110, Crusoe 36, DeepInfra 24; now SiliconFlow 295. `mistralai/mistral-small-2603`: then Mistral 279, Venice 61; now Mistral 330. `qwen/qwen3-coder-30b-a3b-instruct`: then SiliconFlow 317, Alibaba 20; now Amazon Bedrock 302, SiliconFlow 34. The set of endpoints that OpenRouter lists has changed since September, and quantization may differ between providers.
4. Provider exclusion. This run uses the value in the `runinfo.json` of each old run folder (none for DeepSeek, Novita for Mistral and Qwen). That file holds the setting of the last call only. From the old run scripts and the commit dates, the old DeepSeek and Mistral runs were made without an exclusion for task200 to task373 and with Novita excluded for task374 to task414, the DeepSeek rerun of 39 tasks was made without it, and the whole Qwen run had Novita excluded. Novita served no call in any old run. At the start of this run it was not among the listed endpoints of the three models, so the exclusion had no effect on routing here.
5. Harness. Since the pilot, the commits b57ba49d (2026-11-11) and 2dbb8959 (2026-11-15) added optional controls to `openrouter_agent.py` (temperature omission, top_p, seed, provider lists, reasoning, a lenient extraction rule, storage of raw replies), a file lock on the token ledger, and more logged fields (cost, routing settings). Each control is read from an environment variable, and the script removes all of these variables before it starts the harness, so the request holds the same fields as in the pilot (model, the two messages, max_tokens, temperature, timeout, and the provider exclusion where set). The working copy also has an uncommitted change. It reads the number of public test lines shown in the first call from `OPENROUTER_EXCERPT_LINES`, with a default of 80, and writes that number to `runinfo.json`. The variable was not set, the `runinfo.json` of this run records 80 lines, and 80 is the fixed value of the old code, so the change does not affect the prompt of this run.
6. Client. openai SDK 1.107.3 and Python 3.12.7 in this run; 1.107.3 and 3.12.7 in the old pilot (the same).
7. Workspace. The old pilot copied the whole task folder into the run folder and replaced the reference with a stub. This run copies only `task.yaml` and the public tests, as the main study does. The harness reads only these two, so the prompt is built from the same files.
8. Grading. The old pilot graded with `runner/codeassay_runner.py` (hidden suite run in the run folder, 60 second limit, pass when the share of passed tests is 1.0). This run grades with `run_suite` of the main study (isolated folder, 180 second limit, pass when pytest ends with no failure), so that the count can be set beside the main study. The runner was not used because it also starts tools that are not needed here, one of which may contact an outside service.
9. Reruns. The old pilot reran the 39 DeepSeek tasks that hit a connection error one day later. This run reruns such a task once at the end of the same run.
10. Order of the runs. The old runs were made one after another on two days. The three runs here were made side by side, each with one task at a time.
11. Tasks. The old pilot ran the 215 drafted tasks in their state of early September. This run uses the 201 frozen tasks; 143 of them differ from the piloted copy in the description or the tests, and the 14 dropped tasks were not run.
12. Repetition. Both pilots are single runs. Outcomes at temperature 0 can differ between two runs of the same model, so part of the difference between the two ceiling counts may come from run to run variation.
