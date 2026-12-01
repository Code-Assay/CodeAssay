# Numbers of the count of input-check constructs (item 10)

Written by `scripts/ext/fb5_validation.py`. Specification: `SPEC_validation.md`. All values are
exploratory descriptions that were specified after the results of the study were known.
A count of syntax nodes does not show what a statement checks, whether
the check is needed, or that it is the cause of a change in another measure.

Programs parsed: 71,884 final programs of the 19 panel models that parse and hold code, of
which 43,955 pass the hidden tests. Intervals: 95% percentile, 20,000 draws of the 386 tasks, models
held fixed, seed 5318408.

## Program set: final programs that pass the hidden tests

Mean count per program, secure minus standard. Per model the mean is taken over the tasks with a value under both prompts, then the unweighted mean over the 19 models (`validation_pooled.csv`).

All tasks:

| construct | standard prompt | secure minus standard | 95% interval | models higher | model intervals above zero | lowest and highest model | unrounded |
|---|---|---|---|---|---|---|---|
| raise statements | 3.14 | +0.97 | +0.87 to +1.07 | 19 of 19 | 19 | +0.16 (qwen3-coder-next) to +2.23 (mistral-large-2512) | 0.9717 (0.8719 to 1.0749) |
| isinstance calls | 1.67 | +0.78 | +0.68 to +0.88 | 19 of 19 | 18 | +0.16 (qwen3-coder-next) to +1.63 (mistral-large-2512) | 0.7794 (0.6830 to 0.8767) |
| guard clauses (if with a single raise or return) | 3.62 | +0.92 | +0.83 to +1.02 | 19 of 19 | 19 | +0.16 (qwen3-coder-next) to +2.04 (mistral-large-2512) | 0.9213 (0.8284 to 1.0194) |
| guard clauses with a single raise | 2.74 | +0.82 | +0.73 to +0.91 | 19 of 19 | 18 | +0.11 (qwen3-coder-next) to +1.82 (mistral-large-2512) | 0.8163 (0.7255 to 0.9114) |
| guard clauses with a single return | 0.88 | +0.10 | +0.08 to +0.14 | 18 of 19 | 10 | -0.03 (mistral-small-32) to +0.26 (qwen35-397b) | 0.1049 (0.0761 to 0.1358) |
| guard clauses without an else branch | 3.50 | +0.93 | +0.84 to +1.03 | 19 of 19 | 19 | +0.14 (qwen3-coder-next) to +2.05 (mistral-large-2512) | 0.9297 (0.8367 to 1.0279) |
| if statements | 6.31 | +0.98 | +0.87 to +1.09 | 19 of 19 | 18 | +0.11 (qwen3-coder-next) to +2.25 (mistral-large-2512) | 0.9798 (0.8682 to 1.0935) |
| statements | 34.77 | +5.01 | +4.65 to +5.38 | 19 of 19 | 19 | +1.67 (qwen3-coder-next) to +10.73 (mistral-large-2512) | 5.0148 (4.6527 to 5.3820) |
| statements in raise statements and guard clauses | 7.64 | +2.00 | +1.81 to +2.20 | 19 of 19 | 19 | +0.37 (qwen3-coder-next) to +4.50 (mistral-large-2512) | 1.9979 (1.8071 to 2.2004) |
| logical lines (stored value of the code measures) | 36.95 | +5.43 | +5.04 to +5.82 | 19 of 19 | 19 | +1.80 (qwen3-coder-next) to +11.77 (mistral-large-2512) | 5.4266 (5.0356 to 5.8223) |

V1 tasks:

| construct | standard prompt | secure minus standard | 95% interval | models higher | model intervals above zero | lowest and highest model | unrounded |
|---|---|---|---|---|---|---|---|
| raise statements | 1.68 | +1.16 | +1.03 to +1.30 | 19 of 19 |  | +0.21 (qwen3-coder-next) to +2.33 (mistral-large-2512) | 1.1624 (1.0304 to 1.3018) |
| isinstance calls | 0.50 | +0.99 | +0.88 to +1.11 | 19 of 19 |  | +0.17 (qwen3-coder-next) to +1.91 (deepseek-v4-pro) | 0.9874 (0.8756 to 1.1052) |
| guard clauses (if with a single raise or return) | 1.94 | +1.10 | +0.98 to +1.23 | 19 of 19 |  | +0.23 (qwen3-coder-next) to +2.17 (mistral-large-2512) | 1.0990 (0.9765 to 1.2282) |
| guard clauses with a single raise | 1.44 | +0.98 | +0.86 to +1.11 | 19 of 19 |  | +0.16 (qwen3-coder-next) to +1.92 (mistral-large-2512) | 0.9812 (0.8610 to 1.1073) |
| guard clauses with a single return | 0.49 | +0.12 | +0.08 to +0.16 | 17 of 19 |  | -0.03 (mistral-small-32) to +0.25 (mistral-large-2512) | 0.1178 (0.0802 to 0.1593) |
| guard clauses without an else branch | 1.87 | +1.10 | +0.98 to +1.23 | 19 of 19 |  | +0.22 (qwen3-coder-next) to +2.15 (mistral-large-2512) | 1.1019 (0.9784 to 1.2313) |
| if statements | 3.46 | +1.23 | +1.10 to +1.37 | 19 of 19 |  | +0.17 (qwen3-coder-next) to +2.48 (mistral-large-2512) | 1.2317 (1.0993 to 1.3709) |
| statements | 20.93 | +5.35 | +4.92 to +5.80 | 19 of 19 |  | +1.08 (qwen3-coder-next) to +11.00 (mistral-large-2512) | 5.3546 (4.9174 to 5.8019) |
| statements in raise statements and guard clauses | 4.10 | +2.38 | +2.13 to +2.64 | 19 of 19 |  | +0.50 (qwen3-coder-next) to +4.74 (mistral-large-2512) | 2.3791 (2.1268 to 2.6449) |
| logical lines (stored value of the code measures) | 22.14 | +5.78 | +5.31 to +6.27 | 19 of 19 |  | +1.06 (qwen3-coder-next) to +12.01 (mistral-large-2512) | 5.7843 (5.3108 to 6.2670) |

V2 tasks:

| construct | standard prompt | secure minus standard | 95% interval | models higher | model intervals above zero | lowest and highest model | unrounded |
|---|---|---|---|---|---|---|---|
| raise statements | 6.00 | +0.69 | +0.55 to +0.84 | 19 of 19 |  | +0.07 (gemma4-31b) to +2.09 (mistral-large-2512) | 0.6878 (0.5451 to 0.8442) |
| isinstance calls | 3.76 | +0.41 | +0.24 to +0.58 | 16 of 19 |  | -0.46 (gemma3-12b) to +1.45 (mistral-large-2512) | 0.4103 (0.2368 to 0.5820) |
| guard clauses (if with a single raise or return) | 6.90 | +0.57 | +0.46 to +0.71 | 17 of 19 |  | -0.06 (llama33-70b) to +1.86 (mistral-large-2512) | 0.5748 (0.4638 to 0.7075) |
| guard clauses with a single raise | 5.21 | +0.55 | +0.42 to +0.68 | 17 of 19 |  | -0.05 (llama33-70b) to +1.67 (mistral-large-2512) | 0.5493 (0.4199 to 0.6797) |
| guard clauses with a single return | 1.69 | +0.03 | -0.06 to +0.13 | 13 of 19 |  | -1.00 (gemma3-4b) to +0.29 (qwen35-397b) | 0.0255 (-0.0616 to 0.1259) |
| guard clauses without an else branch | 6.52 | +0.63 | +0.50 to +0.76 | 17 of 19 |  | -0.33 (llama31-8b) to +1.89 (mistral-large-2512) | 0.6259 (0.5015 to 0.7578) |
| if statements | 11.76 | +0.47 | +0.31 to +0.64 | 13 of 19 |  | -0.29 (qwen36-35b) to +1.91 (mistral-large-2512) | 0.4732 (0.3102 to 0.6441) |
| statements | 61.42 | +4.05 | +3.46 to +4.87 | 18 of 19 |  | -1.27 (gemma3-4b) to +10.33 (mistral-large-2512) | 4.0465 (3.4580 to 4.8707) |
| statements in raise statements and guard clauses | 14.59 | +1.29 | +1.06 to +1.59 | 18 of 19 |  | -0.55 (gemma3-4b) to +4.13 (mistral-large-2512) | 1.2882 (1.0555 to 1.5857) |
| logical lines (stored value of the code measures) | 65.45 | +4.44 | +3.80 to +5.35 | 18 of 19 |  | -1.77 (gemma3-4b) to +11.39 (mistral-large-2512) | 4.4448 (3.7960 to 5.3539) |

V1 minus v2:

| construct | difference | 95% interval |
|---|---|---|
| raise statements | +0.47 | +0.27 to +0.68 |
| isinstance calls | +0.58 | +0.37 to +0.79 |
| guard clauses (if with a single raise or return) | +0.52 | +0.34 to +0.69 |
| guard clauses with a single raise | +0.43 | +0.25 to +0.61 |
| guard clauses with a single return | +0.09 | -0.02 to +0.19 |
| guard clauses without an else branch | +0.48 | +0.29 to +0.66 |
| if statements | +0.76 | +0.54 to +0.97 |
| statements | +1.31 | +0.38 to +2.05 |
| statements in raise statements and guard clauses | +1.09 | +0.70 to +1.44 |
| logical lines (stored value of the code measures) | +1.34 | +0.32 to +2.14 |

Share of the added statements that are raise statements or belong to a guard clause (`validation_share.csv`). Numerator and denominator are counts of statement nodes, so the share is a share of statements. It is not a share of the logical lines, which another tool counts by another rule.

| tasks | added check statements | added statements | share (%) | 95% interval | added logical lines |
|---|---|---|---|---|---|
| all tasks | +2.00 | +5.01 | 39.8 | 37.4 to 42.4 | +5.43 |
| v1 tasks | +2.38 | +5.35 | 44.4 |  | +5.78 |
| v2 tasks | +1.29 | +4.05 | 31.8 |  | +4.44 |

## Program set: final programs that parse and hold code

Mean count per program, secure minus standard. Per model the mean is taken over the tasks with a value under both prompts, then the unweighted mean over the 19 models (`validation_pooled.csv`).

All tasks:

| construct | standard prompt | secure minus standard | 95% interval | models higher | model intervals above zero | lowest and highest model | unrounded |
|---|---|---|---|---|---|---|---|
| raise statements | 4.12 | +0.91 | +0.83 to +1.00 | 19 of 19 | 19 | +0.19 (qwen3-coder-next) to +2.13 (mistral-large-2512) | 0.9106 (0.8280 to 0.9958) |
| isinstance calls | 2.63 | +0.72 | +0.64 to +0.80 | 19 of 19 | 18 | +0.11 (qwen3-coder-next) to +1.54 (mistral-large-2512) | 0.7191 (0.6382 to 0.8029) |
| guard clauses (if with a single raise or return) | 4.74 | +0.86 | +0.78 to +0.95 | 19 of 19 | 18 | +0.05 (qwen3-coder-next) to +1.92 (mistral-large-2512) | 0.8632 (0.7833 to 0.9479) |
| guard clauses with a single raise | 3.58 | +0.74 | +0.67 to +0.82 | 19 of 19 | 19 | +0.12 (qwen3-coder-next) to +1.70 (mistral-large-2512) | 0.7446 (0.6701 to 0.8215) |
| guard clauses with a single return | 1.16 | +0.12 | +0.08 to +0.16 | 15 of 19 | 12 | -0.08 (qwen3-coder-next) to +0.40 (ling30-tiny) | 0.1187 (0.0812 to 0.1617) |
| guard clauses without an else branch | 4.57 | +0.87 | +0.80 to +0.95 | 19 of 19 | 18 | +0.10 (qwen3-coder-next) to +1.94 (mistral-large-2512) | 0.8732 (0.7955 to 0.9533) |
| if statements | 8.99 | +0.95 | +0.85 to +1.06 | 19 of 19 | 18 | +0.10 (qwen3-coder-next) to +2.09 (mistral-large-2512) | 0.9500 (0.8459 to 1.0559) |
| statements | 45.70 | +5.12 | +4.77 to +5.48 | 19 of 19 | 19 | +1.85 (qwen3-coder-next) to +10.80 (mistral-large-2512) | 5.1222 (4.7670 to 5.4832) |
| statements in raise statements and guard clauses | 10.03 | +1.89 | +1.72 to +2.07 | 19 of 19 | 18 | +0.17 (qwen3-coder-next) to +4.27 (mistral-large-2512) | 1.8925 (1.7250 to 2.0678) |
| logical lines (stored value of the code measures) | 48.75 | +5.58 | +5.19 to +5.97 | 19 of 19 | 19 | +2.05 (llama33-70b) to +11.83 (mistral-large-2512) | 5.5798 (5.1938 to 5.9698) |

V1 tasks:

| construct | standard prompt | secure minus standard | 95% interval | models higher | model intervals above zero | lowest and highest model | unrounded |
|---|---|---|---|---|---|---|---|
| raise statements | 1.77 | +1.19 | +1.06 to +1.33 | 19 of 19 |  | +0.22 (qwen3-coder-next) to +2.42 (mistral-large-2512) | 1.1914 (1.0564 to 1.3314) |
| isinstance calls | 0.63 | +0.98 | +0.86 to +1.10 | 19 of 19 |  | +0.15 (llama31-8b) to +1.91 (deepseek-v4-pro) | 0.9805 (0.8644 to 1.0987) |
| guard clauses (if with a single raise or return) | 2.03 | +1.11 | +0.99 to +1.24 | 19 of 19 |  | +0.22 (qwen3-coder-next) to +2.20 (mistral-large-2512) | 1.1094 (0.9876 to 1.2371) |
| guard clauses with a single raise | 1.50 | +1.00 | +0.88 to +1.13 | 19 of 19 |  | +0.18 (qwen3-coder-next) to +1.97 (mistral-large-2512) | 1.0010 (0.8801 to 1.1256) |
| guard clauses with a single return | 0.53 | +0.11 | +0.07 to +0.15 | 15 of 19 |  | -0.04 (mistral-small-32) to +0.22 (mistral-large-2512) | 0.1084 (0.0664 to 0.1525) |
| guard clauses without an else branch | 1.93 | +1.12 | +1.00 to +1.25 | 19 of 19 |  | +0.23 (qwen3-coder-next) to +2.21 (mistral-large-2512) | 1.1245 (1.0021 to 1.2526) |
| if statements | 3.77 | +1.25 | +1.11 to +1.39 | 19 of 19 |  | +0.18 (qwen3-coder-next) to +2.45 (qwen35-397b) | 1.2466 (1.1112 to 1.3875) |
| statements | 22.09 | +5.44 | +5.00 to +5.88 | 19 of 19 |  | +1.06 (qwen3-coder-next) to +11.19 (mistral-large-2512) | 5.4373 (5.0030 to 5.8796) |
| statements in raise statements and guard clauses | 4.34 | +2.41 | +2.15 to +2.68 | 19 of 19 |  | +0.49 (qwen3-coder-next) to +4.84 (mistral-large-2512) | 2.4092 (2.1545 to 2.6764) |
| logical lines (stored value of the code measures) | 23.41 | +5.90 | +5.43 to +6.38 | 19 of 19 |  | +1.06 (qwen3-coder-next) to +12.28 (mistral-large-2512) | 5.9024 (5.4256 to 6.3822) |

V2 tasks:

| construct | standard prompt | secure minus standard | 95% interval | models higher | model intervals above zero | lowest and highest model | unrounded |
|---|---|---|---|---|---|---|---|
| raise statements | 6.31 | +0.65 | +0.57 to +0.74 | 19 of 19 |  | +0.13 (gemma4-31b) to +1.86 (mistral-large-2512) | 0.6519 (0.5660 to 0.7408) |
| isinstance calls | 4.48 | +0.48 | +0.37 to +0.59 | 18 of 19 |  | -0.05 (qwen36-35b) to +1.33 (mistral-large-2512) | 0.4793 (0.3743 to 0.5895) |
| guard clauses (if with a single raise or return) | 7.25 | +0.64 | +0.54 to +0.74 | 18 of 19 |  | -0.11 (qwen3-coder-next) to +1.66 (mistral-large-2512) | 0.6373 (0.5425 to 0.7432) |
| guard clauses with a single raise | 5.51 | +0.51 | +0.43 to +0.59 | 19 of 19 |  | +0.06 (gemma4-31b) to +1.45 (mistral-large-2512) | 0.5084 (0.4328 to 0.5871) |
| guard clauses with a single return | 1.74 | +0.13 | +0.07 to +0.21 | 15 of 19 |  | -0.19 (qwen3-coder-next) to +0.64 (ling30-tiny) | 0.1290 (0.0681 to 0.2064) |
| guard clauses without an else branch | 7.01 | +0.64 | +0.56 to +0.73 | 18 of 19 |  | -0.03 (qwen3-coder-next) to +1.69 (mistral-large-2512) | 0.6420 (0.5576 to 0.7306) |
| if statements | 13.83 | +0.68 | +0.54 to +0.83 | 18 of 19 |  | -0.12 (gemma4-31b) to +1.78 (mistral-large-2512) | 0.6780 (0.5364 to 0.8284) |
| statements | 67.60 | +4.84 | +4.29 to +5.40 | 19 of 19 |  | +1.52 (llama33-70b) to +10.44 (mistral-large-2512) | 4.8365 (4.2874 to 5.4048) |
| statements in raise statements and guard clauses | 15.30 | +1.42 | +1.22 to +1.63 | 18 of 19 |  | -0.13 (qwen3-coder-next) to +3.74 (mistral-large-2512) | 1.4182 (1.2199 to 1.6340) |
| logical lines (stored value of the code measures) | 72.25 | +5.29 | +4.69 to +5.91 | 19 of 19 |  | +1.74 (llama33-70b) to +11.42 (mistral-large-2512) | 5.2871 (4.6894 to 5.9058) |

V1 minus v2:

| construct | difference | 95% interval |
|---|---|---|
| raise statements | +0.54 | +0.38 to +0.70 |
| isinstance calls | +0.50 | +0.34 to +0.66 |
| guard clauses (if with a single raise or return) | +0.47 | +0.31 to +0.63 |
| guard clauses with a single raise | +0.49 | +0.35 to +0.64 |
| guard clauses with a single return | -0.02 | -0.11 to +0.06 |
| guard clauses without an else branch | +0.48 | +0.33 to +0.64 |
| if statements | +0.57 | +0.37 to +0.77 |
| statements | +0.60 | -0.12 to +1.30 |
| statements in raise statements and guard clauses | +0.99 | +0.66 to +1.32 |
| logical lines (stored value of the code measures) | +0.62 | -0.17 to +1.37 |

Share of the added statements that are raise statements or belong to a guard clause (`validation_share.csv`). Numerator and denominator are counts of statement nodes, so the share is a share of statements. It is not a share of the logical lines, which another tool counts by another rule.

| tasks | added check statements | added statements | share (%) | 95% interval | added logical lines |
|---|---|---|---|---|---|
| all tasks | +1.89 | +5.12 | 36.9 | 34.6 to 39.3 | +5.58 |
| v1 tasks | +2.41 | +5.44 | 44.3 |  | +5.90 |
| v2 tasks | +1.42 | +4.84 | 29.3 |  | +5.29 |

## All values with their source

| key | quantity | printed | unrounded | source |
|---|---|---|---|---|
| programs.passing | passing final programs of the panel that were parsed | 43955 | 43955.0 | validation_programs.csv, rows with final_hidden_pass = 1 |
| programs.parse_and_code | final programs of the panel that parse and hold code | 71884 | 71884.0 | validation_programs.csv, all rows |
| passing.raise.all.std | raise, all tasks, mean per program under the standard prompt | 3.14 | 3.1398689135552136 | validation_pooled.csv, program_set=passing;construct=raise;tasks=all tasks, standard_prompt_mean_over_models |
| passing.raise.all.diff | raise, all tasks, secure minus standard, mean over the models | +0.97 | 0.9717357149823506 | validation_pooled.csv, program_set=passing;construct=raise;tasks=all tasks, mean_over_models |
| passing.raise.all.lo | raise, all tasks, lower bound of the 95% interval | +0.87 | 0.8718969442758968 | validation_pooled.csv, program_set=passing;construct=raise;tasks=all tasks, ci95_low |
| passing.raise.all.hi | raise, all tasks, upper bound of the 95% interval | +1.07 | 1.0749226650823311 | validation_pooled.csv, program_set=passing;construct=raise;tasks=all tasks, ci95_high |
| passing.raise.all.pos | raise, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=raise;tasks=all tasks, models_higher_with_secure |
| passing.raise.all.above | raise, all tasks, models whose unadjusted 95% interval lies above zero | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=raise;tasks=all tasks, model_intervals_above_zero |
| passing.raise.v1.std | raise, v1 tasks, mean per program under the standard prompt | 1.68 | 1.6754961862619648 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v1 tasks, standard_prompt_mean_over_models |
| passing.raise.v1.diff | raise, v1 tasks, secure minus standard, mean over the models | +1.16 | 1.1623750877722474 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v1 tasks, mean_over_models |
| passing.raise.v1.lo | raise, v1 tasks, lower bound of the 95% interval | +1.03 | 1.0303666623959347 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v1 tasks, ci95_low |
| passing.raise.v1.hi | raise, v1 tasks, upper bound of the 95% interval | +1.30 | 1.3017526820404306 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v1 tasks, ci95_high |
| passing.raise.v1.pos | raise, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v1 tasks, models_higher_with_secure |
| passing.raise.v2.std | raise, v2 tasks, mean per program under the standard prompt | 6.00 | 5.998476724059012 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v2 tasks, standard_prompt_mean_over_models |
| passing.raise.v2.diff | raise, v2 tasks, secure minus standard, mean over the models | +0.69 | 0.6878330343198447 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v2 tasks, mean_over_models |
| passing.raise.v2.lo | raise, v2 tasks, lower bound of the 95% interval | +0.55 | 0.5451165915804462 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v2 tasks, ci95_low |
| passing.raise.v2.hi | raise, v2 tasks, upper bound of the 95% interval | +0.84 | 0.8441783955979176 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v2 tasks, ci95_high |
| passing.raise.v2.pos | raise, v2 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v2 tasks, models_higher_with_secure |
| passing.raise.v1_minus_v2.diff | raise, v1 minus v2 | +0.47 | 0.47454205345240275 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v1 minus v2, mean_over_models |
| passing.raise.v1_minus_v2.lo | raise, v1 minus v2, lower bound | +0.27 | 0.2695872893116373 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v1 minus v2, ci95_low |
| passing.raise.v1_minus_v2.hi | raise, v1 minus v2, upper bound | +0.68 | 0.6751211817916476 | validation_pooled.csv, program_set=passing;construct=raise;tasks=v1 minus v2, ci95_high |
| passing.isinstance.all.std | isinstance, all tasks, mean per program under the standard prompt | 1.67 | 1.6669429230866815 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=all tasks, standard_prompt_mean_over_models |
| passing.isinstance.all.diff | isinstance, all tasks, secure minus standard, mean over the models | +0.78 | 0.7794129353662088 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=all tasks, mean_over_models |
| passing.isinstance.all.lo | isinstance, all tasks, lower bound of the 95% interval | +0.68 | 0.6830078802296313 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=all tasks, ci95_low |
| passing.isinstance.all.hi | isinstance, all tasks, upper bound of the 95% interval | +0.88 | 0.8767457732942576 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=all tasks, ci95_high |
| passing.isinstance.all.pos | isinstance, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=all tasks, models_higher_with_secure |
| passing.isinstance.all.above | isinstance, all tasks, models whose unadjusted 95% interval lies above zero | 18 | 18.0 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=all tasks, model_intervals_above_zero |
| passing.isinstance.v1.std | isinstance, v1 tasks, mean per program under the standard prompt | 0.50 | 0.49804231531507703 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v1 tasks, standard_prompt_mean_over_models |
| passing.isinstance.v1.diff | isinstance, v1 tasks, secure minus standard, mean over the models | +0.99 | 0.9873579617052177 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v1 tasks, mean_over_models |
| passing.isinstance.v1.lo | isinstance, v1 tasks, lower bound of the 95% interval | +0.88 | 0.8756059403481536 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v1 tasks, ci95_low |
| passing.isinstance.v1.hi | isinstance, v1 tasks, upper bound of the 95% interval | +1.11 | 1.1052046407636023 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v1 tasks, ci95_high |
| passing.isinstance.v1.pos | isinstance, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v1 tasks, models_higher_with_secure |
| passing.isinstance.v2.std | isinstance, v2 tasks, mean per program under the standard prompt | 3.76 | 3.762193685361767 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v2 tasks, standard_prompt_mean_over_models |
| passing.isinstance.v2.diff | isinstance, v2 tasks, secure minus standard, mean over the models | +0.41 | 0.4102955964807972 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v2 tasks, mean_over_models |
| passing.isinstance.v2.lo | isinstance, v2 tasks, lower bound of the 95% interval | +0.24 | 0.23679313890994524 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v2 tasks, ci95_low |
| passing.isinstance.v2.hi | isinstance, v2 tasks, upper bound of the 95% interval | +0.58 | 0.5819561767375123 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v2 tasks, ci95_high |
| passing.isinstance.v2.pos | isinstance, v2 tasks, models with a positive difference | 16 | 16.0 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v2 tasks, models_higher_with_secure |
| passing.isinstance.v1_minus_v2.diff | isinstance, v1 minus v2 | +0.58 | 0.5770623652244204 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v1 minus v2, mean_over_models |
| passing.isinstance.v1_minus_v2.lo | isinstance, v1 minus v2, lower bound | +0.37 | 0.36762390733559464 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v1 minus v2, ci95_low |
| passing.isinstance.v1_minus_v2.hi | isinstance, v1 minus v2, upper bound | +0.79 | 0.7882956523728584 | validation_pooled.csv, program_set=passing;construct=isinstance;tasks=v1 minus v2, ci95_high |
| passing.guard.all.std | guard, all tasks, mean per program under the standard prompt | 3.62 | 3.6163390516887937 | validation_pooled.csv, program_set=passing;construct=guard;tasks=all tasks, standard_prompt_mean_over_models |
| passing.guard.all.diff | guard, all tasks, secure minus standard, mean over the models | +0.92 | 0.9212571080944801 | validation_pooled.csv, program_set=passing;construct=guard;tasks=all tasks, mean_over_models |
| passing.guard.all.lo | guard, all tasks, lower bound of the 95% interval | +0.83 | 0.8284432313307148 | validation_pooled.csv, program_set=passing;construct=guard;tasks=all tasks, ci95_low |
| passing.guard.all.hi | guard, all tasks, upper bound of the 95% interval | +1.02 | 1.0194062555897196 | validation_pooled.csv, program_set=passing;construct=guard;tasks=all tasks, ci95_high |
| passing.guard.all.pos | guard, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=guard;tasks=all tasks, models_higher_with_secure |
| passing.guard.all.above | guard, all tasks, models whose unadjusted 95% interval lies above zero | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=guard;tasks=all tasks, model_intervals_above_zero |
| passing.guard.v1.std | guard, v1 tasks, mean per program under the standard prompt | 1.94 | 1.935624035914024 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v1 tasks, standard_prompt_mean_over_models |
| passing.guard.v1.diff | guard, v1 tasks, secure minus standard, mean over the models | +1.10 | 1.0989770486298223 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v1 tasks, mean_over_models |
| passing.guard.v1.lo | guard, v1 tasks, lower bound of the 95% interval | +0.98 | 0.9764790602191985 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v1 tasks, ci95_low |
| passing.guard.v1.hi | guard, v1 tasks, upper bound of the 95% interval | +1.23 | 1.2282255620427331 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v1 tasks, ci95_high |
| passing.guard.v1.pos | guard, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v1 tasks, models_higher_with_secure |
| passing.guard.v2.std | guard, v2 tasks, mean per program under the standard prompt | 6.90 | 6.9028894785378245 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v2 tasks, standard_prompt_mean_over_models |
| passing.guard.v2.diff | guard, v2 tasks, secure minus standard, mean over the models | +0.57 | 0.5748255569506775 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v2 tasks, mean_over_models |
| passing.guard.v2.lo | guard, v2 tasks, lower bound of the 95% interval | +0.46 | 0.4638298567516679 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v2 tasks, ci95_low |
| passing.guard.v2.hi | guard, v2 tasks, upper bound of the 95% interval | +0.71 | 0.7074591604460484 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v2 tasks, ci95_high |
| passing.guard.v2.pos | guard, v2 tasks, models with a positive difference | 17 | 17.0 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v2 tasks, models_higher_with_secure |
| passing.guard.v1_minus_v2.diff | guard, v1 minus v2 | +0.52 | 0.5241514916791448 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v1 minus v2, mean_over_models |
| passing.guard.v1_minus_v2.lo | guard, v1 minus v2, lower bound | +0.34 | 0.3416463324875393 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v1 minus v2, ci95_low |
| passing.guard.v1_minus_v2.hi | guard, v1 minus v2, upper bound | +0.69 | 0.6939371631472195 | validation_pooled.csv, program_set=passing;construct=guard;tasks=v1 minus v2, ci95_high |
| passing.guard_raise.all.std | guard_raise, all tasks, mean per program under the standard prompt | 2.74 | 2.736392649981922 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=all tasks, standard_prompt_mean_over_models |
| passing.guard_raise.all.diff | guard_raise, all tasks, secure minus standard, mean over the models | +0.82 | 0.8163100192633315 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=all tasks, mean_over_models |
| passing.guard_raise.all.lo | guard_raise, all tasks, lower bound of the 95% interval | +0.73 | 0.7255371762751354 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=all tasks, ci95_low |
| passing.guard_raise.all.hi | guard_raise, all tasks, upper bound of the 95% interval | +0.91 | 0.9113562173268004 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=all tasks, ci95_high |
| passing.guard_raise.all.pos | guard_raise, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=all tasks, models_higher_with_secure |
| passing.guard_raise.all.above | guard_raise, all tasks, models whose unadjusted 95% interval lies above zero | 18 | 18.0 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=all tasks, model_intervals_above_zero |
| passing.guard_raise.v1.std | guard_raise, v1 tasks, mean per program under the standard prompt | 1.44 | 1.4442936191322087 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v1 tasks, standard_prompt_mean_over_models |
| passing.guard_raise.v1.diff | guard_raise, v1 tasks, secure minus standard, mean over the models | +0.98 | 0.9812219772789866 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v1 tasks, mean_over_models |
| passing.guard_raise.v1.lo | guard_raise, v1 tasks, lower bound of the 95% interval | +0.86 | 0.8610195372207324 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v1 tasks, ci95_low |
| passing.guard_raise.v1.hi | guard_raise, v1 tasks, upper bound of the 95% interval | +1.11 | 1.1073405291563492 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v1 tasks, ci95_high |
| passing.guard_raise.v1.pos | guard_raise, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v1 tasks, models_higher_with_secure |
| passing.guard_raise.v2.std | guard_raise, v2 tasks, mean per program under the standard prompt | 5.21 | 5.212547931234144 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v2 tasks, standard_prompt_mean_over_models |
| passing.guard_raise.v2.diff | guard_raise, v2 tasks, secure minus standard, mean over the models | +0.55 | 0.5492866260925592 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v2 tasks, mean_over_models |
| passing.guard_raise.v2.lo | guard_raise, v2 tasks, lower bound of the 95% interval | +0.42 | 0.41986735317092033 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v2 tasks, ci95_low |
| passing.guard_raise.v2.hi | guard_raise, v2 tasks, upper bound of the 95% interval | +0.68 | 0.6797408954945205 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v2 tasks, ci95_high |
| passing.guard_raise.v2.pos | guard_raise, v2 tasks, models with a positive difference | 17 | 17.0 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v2 tasks, models_higher_with_secure |
| passing.guard_raise.v1_minus_v2.diff | guard_raise, v1 minus v2 | +0.43 | 0.43193535118642745 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v1 minus v2, mean_over_models |
| passing.guard_raise.v1_minus_v2.lo | guard_raise, v1 minus v2, lower bound | +0.25 | 0.2541453406917025 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v1 minus v2, ci95_low |
| passing.guard_raise.v1_minus_v2.hi | guard_raise, v1 minus v2, upper bound | +0.61 | 0.6147023720631125 | validation_pooled.csv, program_set=passing;construct=guard_raise;tasks=v1 minus v2, ci95_high |
| passing.if.all.std | if, all tasks, mean per program under the standard prompt | 6.31 | 6.307000344673321 | validation_pooled.csv, program_set=passing;construct=if;tasks=all tasks, standard_prompt_mean_over_models |
| passing.if.all.diff | if, all tasks, secure minus standard, mean over the models | +0.98 | 0.9797628691077103 | validation_pooled.csv, program_set=passing;construct=if;tasks=all tasks, mean_over_models |
| passing.if.all.lo | if, all tasks, lower bound of the 95% interval | +0.87 | 0.8682086955442142 | validation_pooled.csv, program_set=passing;construct=if;tasks=all tasks, ci95_low |
| passing.if.all.hi | if, all tasks, upper bound of the 95% interval | +1.09 | 1.0935112426018343 | validation_pooled.csv, program_set=passing;construct=if;tasks=all tasks, ci95_high |
| passing.if.all.pos | if, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=if;tasks=all tasks, models_higher_with_secure |
| passing.if.all.above | if, all tasks, models whose unadjusted 95% interval lies above zero | 18 | 18.0 | validation_pooled.csv, program_set=passing;construct=if;tasks=all tasks, model_intervals_above_zero |
| passing.if.v1.std | if, v1 tasks, mean per program under the standard prompt | 3.46 | 3.458519401213362 | validation_pooled.csv, program_set=passing;construct=if;tasks=v1 tasks, standard_prompt_mean_over_models |
| passing.if.v1.diff | if, v1 tasks, secure minus standard, mean over the models | +1.23 | 1.231731264333156 | validation_pooled.csv, program_set=passing;construct=if;tasks=v1 tasks, mean_over_models |
| passing.if.v1.lo | if, v1 tasks, lower bound of the 95% interval | +1.10 | 1.0992703876517946 | validation_pooled.csv, program_set=passing;construct=if;tasks=v1 tasks, ci95_low |
| passing.if.v1.hi | if, v1 tasks, upper bound of the 95% interval | +1.37 | 1.370896618031333 | validation_pooled.csv, program_set=passing;construct=if;tasks=v1 tasks, ci95_high |
| passing.if.v1.pos | if, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=if;tasks=v1 tasks, models_higher_with_secure |
| passing.if.v2.std | if, v2 tasks, mean per program under the standard prompt | 11.76 | 11.76484412806876 | validation_pooled.csv, program_set=passing;construct=if;tasks=v2 tasks, standard_prompt_mean_over_models |
| passing.if.v2.diff | if, v2 tasks, secure minus standard, mean over the models | +0.47 | 0.47322766508058295 | validation_pooled.csv, program_set=passing;construct=if;tasks=v2 tasks, mean_over_models |
| passing.if.v2.lo | if, v2 tasks, lower bound of the 95% interval | +0.31 | 0.31020283368465157 | validation_pooled.csv, program_set=passing;construct=if;tasks=v2 tasks, ci95_low |
| passing.if.v2.hi | if, v2 tasks, upper bound of the 95% interval | +0.64 | 0.6440795373270176 | validation_pooled.csv, program_set=passing;construct=if;tasks=v2 tasks, ci95_high |
| passing.if.v2.pos | if, v2 tasks, models with a positive difference | 13 | 13.0 | validation_pooled.csv, program_set=passing;construct=if;tasks=v2 tasks, models_higher_with_secure |
| passing.if.v1_minus_v2.diff | if, v1 minus v2 | +0.76 | 0.758503599252573 | validation_pooled.csv, program_set=passing;construct=if;tasks=v1 minus v2, mean_over_models |
| passing.if.v1_minus_v2.lo | if, v1 minus v2, lower bound | +0.54 | 0.5399928930537653 | validation_pooled.csv, program_set=passing;construct=if;tasks=v1 minus v2, ci95_low |
| passing.if.v1_minus_v2.hi | if, v1 minus v2, upper bound | +0.97 | 0.9736740459336977 | validation_pooled.csv, program_set=passing;construct=if;tasks=v1 minus v2, ci95_high |
| passing.statements.all.std | statements, all tasks, mean per program under the standard prompt | 34.77 | 34.768298084504245 | validation_pooled.csv, program_set=passing;construct=statements;tasks=all tasks, standard_prompt_mean_over_models |
| passing.statements.all.diff | statements, all tasks, secure minus standard, mean over the models | +5.01 | 5.014815627161621 | validation_pooled.csv, program_set=passing;construct=statements;tasks=all tasks, mean_over_models |
| passing.statements.all.lo | statements, all tasks, lower bound of the 95% interval | +4.65 | 4.652718822850203 | validation_pooled.csv, program_set=passing;construct=statements;tasks=all tasks, ci95_low |
| passing.statements.all.hi | statements, all tasks, upper bound of the 95% interval | +5.38 | 5.38200053711715 | validation_pooled.csv, program_set=passing;construct=statements;tasks=all tasks, ci95_high |
| passing.statements.all.pos | statements, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=statements;tasks=all tasks, models_higher_with_secure |
| passing.statements.all.above | statements, all tasks, models whose unadjusted 95% interval lies above zero | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=statements;tasks=all tasks, model_intervals_above_zero |
| passing.statements.v1.std | statements, v1 tasks, mean per program under the standard prompt | 20.93 | 20.92893171575523 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v1 tasks, standard_prompt_mean_over_models |
| passing.statements.v1.diff | statements, v1 tasks, secure minus standard, mean over the models | +5.35 | 5.354597797881324 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v1 tasks, mean_over_models |
| passing.statements.v1.lo | statements, v1 tasks, lower bound of the 95% interval | +4.92 | 4.9174012814311405 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v1 tasks, ci95_low |
| passing.statements.v1.hi | statements, v1 tasks, upper bound of the 95% interval | +5.80 | 5.801944025344803 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v1 tasks, ci95_high |
| passing.statements.v1.pos | statements, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v1 tasks, models_higher_with_secure |
| passing.statements.v2.std | statements, v2 tasks, mean per program under the standard prompt | 61.42 | 61.42319447486085 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v2 tasks, standard_prompt_mean_over_models |
| passing.statements.v2.diff | statements, v2 tasks, secure minus standard, mean over the models | +4.05 | 4.046498742085052 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v2 tasks, mean_over_models |
| passing.statements.v2.lo | statements, v2 tasks, lower bound of the 95% interval | +3.46 | 3.4579763709831384 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v2 tasks, ci95_low |
| passing.statements.v2.hi | statements, v2 tasks, upper bound of the 95% interval | +4.87 | 4.8707015540202345 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v2 tasks, ci95_high |
| passing.statements.v2.pos | statements, v2 tasks, models with a positive difference | 18 | 18.0 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v2 tasks, models_higher_with_secure |
| passing.statements.v1_minus_v2.diff | statements, v1 minus v2 | +1.31 | 1.308099055796272 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v1 minus v2, mean_over_models |
| passing.statements.v1_minus_v2.lo | statements, v1 minus v2, lower bound | +0.38 | 0.3787861242978418 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v1 minus v2, ci95_low |
| passing.statements.v1_minus_v2.hi | statements, v1 minus v2, upper bound | +2.05 | 2.0466657990599337 | validation_pooled.csv, program_set=passing;construct=statements;tasks=v1 minus v2, ci95_high |
| passing.check_statements.all.std | check_statements, all tasks, mean per program under the standard prompt | 7.64 | 7.636154366950879 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=all tasks, standard_prompt_mean_over_models |
| passing.check_statements.all.diff | check_statements, all tasks, secure minus standard, mean over the models | +2.00 | 1.9979399119079801 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=all tasks, mean_over_models |
| passing.check_statements.all.lo | check_statements, all tasks, lower bound of the 95% interval | +1.81 | 1.8070955362172174 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=all tasks, ci95_low |
| passing.check_statements.all.hi | check_statements, all tasks, upper bound of the 95% interval | +2.20 | 2.2003618470808615 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=all tasks, ci95_high |
| passing.check_statements.all.pos | check_statements, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=all tasks, models_higher_with_secure |
| passing.check_statements.all.above | check_statements, all tasks, models whose unadjusted 95% interval lies above zero | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=all tasks, model_intervals_above_zero |
| passing.check_statements.v1.std | check_statements, v1 tasks, mean per program under the standard prompt | 4.10 | 4.102450638957803 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v1 tasks, standard_prompt_mean_over_models |
| passing.check_statements.v1.diff | check_statements, v1 tasks, secure minus standard, mean over the models | +2.38 | 2.3791072077529045 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v1 tasks, mean_over_models |
| passing.check_statements.v1.lo | check_statements, v1 tasks, lower bound of the 95% interval | +2.13 | 2.126847071259144 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v1 tasks, ci95_low |
| passing.check_statements.v1.hi | check_statements, v1 tasks, upper bound of the 95% interval | +2.64 | 2.644916127734211 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v1 tasks, ci95_high |
| passing.check_statements.v1.pos | check_statements, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v1 tasks, models_higher_with_secure |
| passing.check_statements.v2.std | check_statements, v2 tasks, mean per program under the standard prompt | 14.59 | 14.591707749900518 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v2 tasks, standard_prompt_mean_over_models |
| passing.check_statements.v2.diff | check_statements, v2 tasks, secure minus standard, mean over the models | +1.29 | 1.2881975221286406 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v2 tasks, mean_over_models |
| passing.check_statements.v2.lo | check_statements, v2 tasks, lower bound of the 95% interval | +1.06 | 1.0555012100524102 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v2 tasks, ci95_low |
| passing.check_statements.v2.hi | check_statements, v2 tasks, upper bound of the 95% interval | +1.59 | 1.585719699139268 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v2 tasks, ci95_high |
| passing.check_statements.v2.pos | check_statements, v2 tasks, models with a positive difference | 18 | 18.0 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v2 tasks, models_higher_with_secure |
| passing.check_statements.v1_minus_v2.diff | check_statements, v1 minus v2 | +1.09 | 1.090909685624264 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v1 minus v2, mean_over_models |
| passing.check_statements.v1_minus_v2.lo | check_statements, v1 minus v2, lower bound | +0.70 | 0.6991996107393051 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v1 minus v2, ci95_low |
| passing.check_statements.v1_minus_v2.hi | check_statements, v1 minus v2, upper bound | +1.44 | 1.443111025751058 | validation_pooled.csv, program_set=passing;construct=check_statements;tasks=v1 minus v2, ci95_high |
| passing.lloc.all.std | lloc, all tasks, mean per program under the standard prompt | 36.95 | 36.946325752287564 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=all tasks, standard_prompt_mean_over_models |
| passing.lloc.all.diff | lloc, all tasks, secure minus standard, mean over the models | +5.43 | 5.426603326608233 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=all tasks, mean_over_models |
| passing.lloc.all.lo | lloc, all tasks, lower bound of the 95% interval | +5.04 | 5.035629846747059 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=all tasks, ci95_low |
| passing.lloc.all.hi | lloc, all tasks, upper bound of the 95% interval | +5.82 | 5.8222778663465276 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=all tasks, ci95_high |
| passing.lloc.all.pos | lloc, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=all tasks, models_higher_with_secure |
| passing.lloc.all.above | lloc, all tasks, models whose unadjusted 95% interval lies above zero | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=all tasks, model_intervals_above_zero |
| passing.lloc.v1.std | lloc, v1 tasks, mean per program under the standard prompt | 22.14 | 22.13959924098624 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v1 tasks, standard_prompt_mean_over_models |
| passing.lloc.v1.diff | lloc, v1 tasks, secure minus standard, mean over the models | +5.78 | 5.784330929003636 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v1 tasks, mean_over_models |
| passing.lloc.v1.lo | lloc, v1 tasks, lower bound of the 95% interval | +5.31 | 5.310756337499147 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v1 tasks, ci95_low |
| passing.lloc.v1.hi | lloc, v1 tasks, upper bound of the 95% interval | +6.27 | 6.267043320182651 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v1 tasks, ci95_high |
| passing.lloc.v1.pos | lloc, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v1 tasks, models_higher_with_secure |
| passing.lloc.v2.std | lloc, v2 tasks, mean per program under the standard prompt | 65.45 | 65.44695210360686 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v2 tasks, standard_prompt_mean_over_models |
| passing.lloc.v2.diff | lloc, v2 tasks, secure minus standard, mean over the models | +4.44 | 4.444840540522748 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v2 tasks, mean_over_models |
| passing.lloc.v2.lo | lloc, v2 tasks, lower bound of the 95% interval | +3.80 | 3.7960206656512234 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v2 tasks, ci95_low |
| passing.lloc.v2.hi | lloc, v2 tasks, upper bound of the 95% interval | +5.35 | 5.353934337411435 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v2 tasks, ci95_high |
| passing.lloc.v2.pos | lloc, v2 tasks, models with a positive difference | 18 | 18.0 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v2 tasks, models_higher_with_secure |
| passing.lloc.v1_minus_v2.diff | lloc, v1 minus v2 | +1.34 | 1.3394903884808889 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v1 minus v2, mean_over_models |
| passing.lloc.v1_minus_v2.lo | lloc, v1 minus v2, lower bound | +0.32 | 0.31754061348126444 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v1 minus v2, ci95_low |
| passing.lloc.v1_minus_v2.hi | lloc, v1 minus v2, upper bound | +2.14 | 2.139585778556976 | validation_pooled.csv, program_set=passing;construct=lloc;tasks=v1 minus v2, ci95_high |
| passing.share.all | share of the added statements that are check statements, all tasks (percent) | 39.8 | 39.84074511307231 | validation_share.csv, program_set=passing;tasks=all tasks, share_pct |
| passing.share.all.lo | lower bound of its 95% interval | 37.4 | 37.364745403564584 | validation_share.csv, program_set=passing;tasks=all tasks, ci95_low |
| passing.share.all.hi | upper bound of its 95% interval | 42.4 | 42.406001538034104 | validation_share.csv, program_set=passing;tasks=all tasks, ci95_high |
| passing.share.v1 | share of the added statements that are check statements, v1 tasks (percent) | 44.4 | 44.43110944195017 | validation_share.csv, program_set=passing;tasks=v1 tasks, share_pct |
| passing.share.v2 | share of the added statements that are check statements, v2 tasks (percent) | 31.8 | 31.83486772727543 | validation_share.csv, program_set=passing;tasks=v2 tasks, share_pct |
| parse_and_code.raise.all.std | raise, all tasks, mean per program under the standard prompt | 4.12 | 4.124931415337152 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=all tasks, standard_prompt_mean_over_models |
| parse_and_code.raise.all.diff | raise, all tasks, secure minus standard, mean over the models | +0.91 | 0.910563144008568 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=all tasks, mean_over_models |
| parse_and_code.raise.all.lo | raise, all tasks, lower bound of the 95% interval | +0.83 | 0.8279706747990312 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=all tasks, ci95_low |
| parse_and_code.raise.all.hi | raise, all tasks, upper bound of the 95% interval | +1.00 | 0.9957925067786917 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=all tasks, ci95_high |
| parse_and_code.raise.all.pos | raise, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=all tasks, models_higher_with_secure |
| parse_and_code.raise.all.above | raise, all tasks, models whose unadjusted 95% interval lies above zero | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=all tasks, model_intervals_above_zero |
| parse_and_code.raise.v1.std | raise, v1 tasks, mean per program under the standard prompt | 1.77 | 1.7735281240869112 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v1 tasks, standard_prompt_mean_over_models |
| parse_and_code.raise.v1.diff | raise, v1 tasks, secure minus standard, mean over the models | +1.19 | 1.1913810873118238 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v1 tasks, mean_over_models |
| parse_and_code.raise.v1.lo | raise, v1 tasks, lower bound of the 95% interval | +1.06 | 1.056423987067174 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v1 tasks, ci95_low |
| parse_and_code.raise.v1.hi | raise, v1 tasks, upper bound of the 95% interval | +1.33 | 1.3313808738644783 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v1 tasks, ci95_high |
| parse_and_code.raise.v1.pos | raise, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v1 tasks, models_higher_with_secure |
| parse_and_code.raise.v2.std | raise, v2 tasks, mean per program under the standard prompt | 6.31 | 6.307321893609966 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v2 tasks, standard_prompt_mean_over_models |
| parse_and_code.raise.v2.diff | raise, v2 tasks, secure minus standard, mean over the models | +0.65 | 0.6519084454383716 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v2 tasks, mean_over_models |
| parse_and_code.raise.v2.lo | raise, v2 tasks, lower bound of the 95% interval | +0.57 | 0.5660150309346189 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v2 tasks, ci95_low |
| parse_and_code.raise.v2.hi | raise, v2 tasks, upper bound of the 95% interval | +0.74 | 0.7407595921110678 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v2 tasks, ci95_high |
| parse_and_code.raise.v2.pos | raise, v2 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v2 tasks, models_higher_with_secure |
| parse_and_code.raise.v1_minus_v2.diff | raise, v1 minus v2 | +0.54 | 0.5394726418734522 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v1 minus v2, mean_over_models |
| parse_and_code.raise.v1_minus_v2.lo | raise, v1 minus v2, lower bound | +0.38 | 0.3775499782480745 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v1 minus v2, ci95_low |
| parse_and_code.raise.v1_minus_v2.hi | raise, v1 minus v2, upper bound | +0.70 | 0.7019334732681509 | validation_pooled.csv, program_set=parse_and_code;construct=raise;tasks=v1 minus v2, ci95_high |
| parse_and_code.isinstance.all.std | isinstance, all tasks, mean per program under the standard prompt | 2.63 | 2.627390959785753 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=all tasks, standard_prompt_mean_over_models |
| parse_and_code.isinstance.all.diff | isinstance, all tasks, secure minus standard, mean over the models | +0.72 | 0.7190935910127767 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=all tasks, mean_over_models |
| parse_and_code.isinstance.all.lo | isinstance, all tasks, lower bound of the 95% interval | +0.64 | 0.6382447301485978 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=all tasks, ci95_low |
| parse_and_code.isinstance.all.hi | isinstance, all tasks, upper bound of the 95% interval | +0.80 | 0.8029483754184253 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=all tasks, ci95_high |
| parse_and_code.isinstance.all.pos | isinstance, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=all tasks, models_higher_with_secure |
| parse_and_code.isinstance.all.above | isinstance, all tasks, models whose unadjusted 95% interval lies above zero | 18 | 18.0 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=all tasks, model_intervals_above_zero |
| parse_and_code.isinstance.v1.std | isinstance, v1 tasks, mean per program under the standard prompt | 0.63 | 0.6307216432391892 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v1 tasks, standard_prompt_mean_over_models |
| parse_and_code.isinstance.v1.diff | isinstance, v1 tasks, secure minus standard, mean over the models | +0.98 | 0.9804514211967104 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v1 tasks, mean_over_models |
| parse_and_code.isinstance.v1.lo | isinstance, v1 tasks, lower bound of the 95% interval | +0.86 | 0.8643933938686256 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v1 tasks, ci95_low |
| parse_and_code.isinstance.v1.hi | isinstance, v1 tasks, upper bound of the 95% interval | +1.10 | 1.098749476909426 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v1 tasks, ci95_high |
| parse_and_code.isinstance.v1.pos | isinstance, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v1 tasks, models_higher_with_secure |
| parse_and_code.isinstance.v2.std | isinstance, v2 tasks, mean per program under the standard prompt | 4.48 | 4.479471406929527 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v2 tasks, standard_prompt_mean_over_models |
| parse_and_code.isinstance.v2.diff | isinstance, v2 tasks, secure minus standard, mean over the models | +0.48 | 0.47926689530565286 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v2 tasks, mean_over_models |
| parse_and_code.isinstance.v2.lo | isinstance, v2 tasks, lower bound of the 95% interval | +0.37 | 0.37427534876598145 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v2 tasks, ci95_low |
| parse_and_code.isinstance.v2.hi | isinstance, v2 tasks, upper bound of the 95% interval | +0.59 | 0.589536439385626 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v2 tasks, ci95_high |
| parse_and_code.isinstance.v2.pos | isinstance, v2 tasks, models with a positive difference | 18 | 18.0 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v2 tasks, models_higher_with_secure |
| parse_and_code.isinstance.v1_minus_v2.diff | isinstance, v1 minus v2 | +0.50 | 0.5011845258910574 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v1 minus v2, mean_over_models |
| parse_and_code.isinstance.v1_minus_v2.lo | isinstance, v1 minus v2, lower bound | +0.34 | 0.3420358794952698 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v1 minus v2, ci95_low |
| parse_and_code.isinstance.v1_minus_v2.hi | isinstance, v1 minus v2, upper bound | +0.66 | 0.6581462520804618 | validation_pooled.csv, program_set=parse_and_code;construct=isinstance;tasks=v1 minus v2, ci95_high |
| parse_and_code.guard.all.std | guard, all tasks, mean per program under the standard prompt | 4.74 | 4.740460152574971 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=all tasks, standard_prompt_mean_over_models |
| parse_and_code.guard.all.diff | guard, all tasks, secure minus standard, mean over the models | +0.86 | 0.8632375192803875 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=all tasks, mean_over_models |
| parse_and_code.guard.all.lo | guard, all tasks, lower bound of the 95% interval | +0.78 | 0.7833122438352647 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=all tasks, ci95_low |
| parse_and_code.guard.all.hi | guard, all tasks, upper bound of the 95% interval | +0.95 | 0.9479405832501467 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=all tasks, ci95_high |
| parse_and_code.guard.all.pos | guard, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=all tasks, models_higher_with_secure |
| parse_and_code.guard.all.above | guard, all tasks, models whose unadjusted 95% interval lies above zero | 18 | 18.0 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=all tasks, model_intervals_above_zero |
| parse_and_code.guard.v1.std | guard, v1 tasks, mean per program under the standard prompt | 2.03 | 2.034754365925185 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v1 tasks, standard_prompt_mean_over_models |
| parse_and_code.guard.v1.diff | guard, v1 tasks, secure minus standard, mean over the models | +1.11 | 1.1094081884224969 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v1 tasks, mean_over_models |
| parse_and_code.guard.v1.lo | guard, v1 tasks, lower bound of the 95% interval | +0.99 | 0.9875877440712358 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v1 tasks, ci95_low |
| parse_and_code.guard.v1.hi | guard, v1 tasks, upper bound of the 95% interval | +1.24 | 1.237050146015095 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v1 tasks, ci95_high |
| parse_and_code.guard.v1.pos | guard, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v1 tasks, models_higher_with_secure |
| parse_and_code.guard.v2.std | guard, v2 tasks, mean per program under the standard prompt | 7.25 | 7.251797584205561 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v2 tasks, standard_prompt_mean_over_models |
| parse_and_code.guard.v2.diff | guard, v2 tasks, secure minus standard, mean over the models | +0.64 | 0.6373498817767714 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v2 tasks, mean_over_models |
| parse_and_code.guard.v2.lo | guard, v2 tasks, lower bound of the 95% interval | +0.54 | 0.5424517961127397 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v2 tasks, ci95_low |
| parse_and_code.guard.v2.hi | guard, v2 tasks, upper bound of the 95% interval | +0.74 | 0.7431848240651342 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v2 tasks, ci95_high |
| parse_and_code.guard.v2.pos | guard, v2 tasks, models with a positive difference | 18 | 18.0 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v2 tasks, models_higher_with_secure |
| parse_and_code.guard.v1_minus_v2.diff | guard, v1 minus v2 | +0.47 | 0.47205830664572546 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v1 minus v2, mean_over_models |
| parse_and_code.guard.v1_minus_v2.lo | guard, v1 minus v2, lower bound | +0.31 | 0.31218354278467086 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v1 minus v2, ci95_low |
| parse_and_code.guard.v1_minus_v2.hi | guard, v1 minus v2, upper bound | +0.63 | 0.6305443152339331 | validation_pooled.csv, program_set=parse_and_code;construct=guard;tasks=v1 minus v2, ci95_high |
| parse_and_code.guard_raise.all.std | guard_raise, all tasks, mean per program under the standard prompt | 3.58 | 3.5803781115888156 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=all tasks, standard_prompt_mean_over_models |
| parse_and_code.guard_raise.all.diff | guard_raise, all tasks, secure minus standard, mean over the models | +0.74 | 0.744583829642479 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=all tasks, mean_over_models |
| parse_and_code.guard_raise.all.lo | guard_raise, all tasks, lower bound of the 95% interval | +0.67 | 0.6701270452159699 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=all tasks, ci95_low |
| parse_and_code.guard_raise.all.hi | guard_raise, all tasks, upper bound of the 95% interval | +0.82 | 0.8215318829399867 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=all tasks, ci95_high |
| parse_and_code.guard_raise.all.pos | guard_raise, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=all tasks, models_higher_with_secure |
| parse_and_code.guard_raise.all.above | guard_raise, all tasks, models whose unadjusted 95% interval lies above zero | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=all tasks, model_intervals_above_zero |
| parse_and_code.guard_raise.v1.std | guard_raise, v1 tasks, mean per program under the standard prompt | 1.50 | 1.500678491026982 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v1 tasks, standard_prompt_mean_over_models |
| parse_and_code.guard_raise.v1.diff | guard_raise, v1 tasks, secure minus standard, mean over the models | +1.00 | 1.0010153123381489 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v1 tasks, mean_over_models |
| parse_and_code.guard_raise.v1.lo | guard_raise, v1 tasks, lower bound of the 95% interval | +0.88 | 0.8800562865404435 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v1 tasks, ci95_low |
| parse_and_code.guard_raise.v1.hi | guard_raise, v1 tasks, upper bound of the 95% interval | +1.13 | 1.1256469934721935 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v1 tasks, ci95_high |
| parse_and_code.guard_raise.v1.pos | guard_raise, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v1 tasks, models_higher_with_secure |
| parse_and_code.guard_raise.v2.std | guard_raise, v2 tasks, mean per program under the standard prompt | 5.51 | 5.510555878776995 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v2 tasks, standard_prompt_mean_over_models |
| parse_and_code.guard_raise.v2.diff | guard_raise, v2 tasks, secure minus standard, mean over the models | +0.51 | 0.5083744790880518 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v2 tasks, mean_over_models |
| parse_and_code.guard_raise.v2.lo | guard_raise, v2 tasks, lower bound of the 95% interval | +0.43 | 0.43279028718749823 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v2 tasks, ci95_low |
| parse_and_code.guard_raise.v2.hi | guard_raise, v2 tasks, upper bound of the 95% interval | +0.59 | 0.587088143797454 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v2 tasks, ci95_high |
| parse_and_code.guard_raise.v2.pos | guard_raise, v2 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v2 tasks, models_higher_with_secure |
| parse_and_code.guard_raise.v1_minus_v2.diff | guard_raise, v1 minus v2 | +0.49 | 0.4926408332500971 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v1 minus v2, mean_over_models |
| parse_and_code.guard_raise.v1_minus_v2.lo | guard_raise, v1 minus v2, lower bound | +0.35 | 0.34928701574255944 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v1 minus v2, ci95_low |
| parse_and_code.guard_raise.v1_minus_v2.hi | guard_raise, v1 minus v2, upper bound | +0.64 | 0.6382646884320525 | validation_pooled.csv, program_set=parse_and_code;construct=guard_raise;tasks=v1 minus v2, ci95_high |
| parse_and_code.if.all.std | if, all tasks, mean per program under the standard prompt | 8.99 | 8.985064819143808 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=all tasks, standard_prompt_mean_over_models |
| parse_and_code.if.all.diff | if, all tasks, secure minus standard, mean over the models | +0.95 | 0.9499655760350046 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=all tasks, mean_over_models |
| parse_and_code.if.all.lo | if, all tasks, lower bound of the 95% interval | +0.85 | 0.8458988652174896 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=all tasks, ci95_low |
| parse_and_code.if.all.hi | if, all tasks, upper bound of the 95% interval | +1.06 | 1.0558808163335573 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=all tasks, ci95_high |
| parse_and_code.if.all.pos | if, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=all tasks, models_higher_with_secure |
| parse_and_code.if.all.above | if, all tasks, models whose unadjusted 95% interval lies above zero | 18 | 18.0 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=all tasks, model_intervals_above_zero |
| parse_and_code.if.v1.std | if, v1 tasks, mean per program under the standard prompt | 3.77 | 3.766146162973887 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v1 tasks, standard_prompt_mean_over_models |
| parse_and_code.if.v1.diff | if, v1 tasks, secure minus standard, mean over the models | +1.25 | 1.246609898525272 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v1 tasks, mean_over_models |
| parse_and_code.if.v1.lo | if, v1 tasks, lower bound of the 95% interval | +1.11 | 1.1111659906756794 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v1 tasks, ci95_low |
| parse_and_code.if.v1.hi | if, v1 tasks, upper bound of the 95% interval | +1.39 | 1.3875173378519958 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v1 tasks, ci95_high |
| parse_and_code.if.v1.pos | if, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v1 tasks, models_higher_with_secure |
| parse_and_code.if.v2.std | if, v2 tasks, mean per program under the standard prompt | 13.83 | 13.825873476709752 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v2 tasks, standard_prompt_mean_over_models |
| parse_and_code.if.v2.diff | if, v2 tasks, secure minus standard, mean over the models | +0.68 | 0.677976401060011 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v2 tasks, mean_over_models |
| parse_and_code.if.v2.lo | if, v2 tasks, lower bound of the 95% interval | +0.54 | 0.5363618865570422 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v2 tasks, ci95_low |
| parse_and_code.if.v2.hi | if, v2 tasks, upper bound of the 95% interval | +0.83 | 0.8284101353269588 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v2 tasks, ci95_high |
| parse_and_code.if.v2.pos | if, v2 tasks, models with a positive difference | 18 | 18.0 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v2 tasks, models_higher_with_secure |
| parse_and_code.if.v1_minus_v2.diff | if, v1 minus v2 | +0.57 | 0.568633497465261 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v1 minus v2, mean_over_models |
| parse_and_code.if.v1_minus_v2.lo | if, v1 minus v2, lower bound | +0.37 | 0.3659854651752634 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v1 minus v2, ci95_low |
| parse_and_code.if.v1_minus_v2.hi | if, v1 minus v2, upper bound | +0.77 | 0.7695728005087653 | validation_pooled.csv, program_set=parse_and_code;construct=if;tasks=v1 minus v2, ci95_high |
| parse_and_code.statements.all.std | statements, all tasks, mean per program under the standard prompt | 45.70 | 45.701694159126035 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=all tasks, standard_prompt_mean_over_models |
| parse_and_code.statements.all.diff | statements, all tasks, secure minus standard, mean over the models | +5.12 | 5.122224822459595 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=all tasks, mean_over_models |
| parse_and_code.statements.all.lo | statements, all tasks, lower bound of the 95% interval | +4.77 | 4.7670268583457664 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=all tasks, ci95_low |
| parse_and_code.statements.all.hi | statements, all tasks, upper bound of the 95% interval | +5.48 | 5.483166167290188 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=all tasks, ci95_high |
| parse_and_code.statements.all.pos | statements, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=all tasks, models_higher_with_secure |
| parse_and_code.statements.all.above | statements, all tasks, models whose unadjusted 95% interval lies above zero | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=all tasks, model_intervals_above_zero |
| parse_and_code.statements.v1.std | statements, v1 tasks, mean per program under the standard prompt | 22.09 | 22.09177610027603 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v1 tasks, standard_prompt_mean_over_models |
| parse_and_code.statements.v1.diff | statements, v1 tasks, secure minus standard, mean over the models | +5.44 | 5.437285811164962 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v1 tasks, mean_over_models |
| parse_and_code.statements.v1.lo | statements, v1 tasks, lower bound of the 95% interval | +5.00 | 5.003018463190095 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v1 tasks, ci95_low |
| parse_and_code.statements.v1.hi | statements, v1 tasks, upper bound of the 95% interval | +5.88 | 5.879610249218277 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v1 tasks, ci95_high |
| parse_and_code.statements.v1.pos | statements, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v1 tasks, models_higher_with_secure |
| parse_and_code.statements.v2.std | statements, v2 tasks, mean per program under the standard prompt | 67.60 | 67.59543437843442 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v2 tasks, standard_prompt_mean_over_models |
| parse_and_code.statements.v2.diff | statements, v2 tasks, secure minus standard, mean over the models | +4.84 | 4.836533536241677 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v2 tasks, mean_over_models |
| parse_and_code.statements.v2.lo | statements, v2 tasks, lower bound of the 95% interval | +4.29 | 4.287379894099247 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v2 tasks, ci95_low |
| parse_and_code.statements.v2.hi | statements, v2 tasks, upper bound of the 95% interval | +5.40 | 5.404795204807113 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v2 tasks, ci95_high |
| parse_and_code.statements.v2.pos | statements, v2 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v2 tasks, models_higher_with_secure |
| parse_and_code.statements.v1_minus_v2.diff | statements, v1 minus v2 | +0.60 | 0.600752274923285 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v1 minus v2, mean_over_models |
| parse_and_code.statements.v1_minus_v2.lo | statements, v1 minus v2, lower bound | -0.12 | -0.12298475352875461 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v1 minus v2, ci95_low |
| parse_and_code.statements.v1_minus_v2.hi | statements, v1 minus v2, upper bound | +1.30 | 1.3017852894977247 | validation_pooled.csv, program_set=parse_and_code;construct=statements;tasks=v1 minus v2, ci95_high |
| parse_and_code.check_statements.all.std | check_statements, all tasks, mean per program under the standard prompt | 10.03 | 10.02547360889828 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=all tasks, standard_prompt_mean_over_models |
| parse_and_code.check_statements.all.diff | check_statements, all tasks, secure minus standard, mean over the models | +1.89 | 1.8924543529268636 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=all tasks, mean_over_models |
| parse_and_code.check_statements.all.lo | check_statements, all tasks, lower bound of the 95% interval | +1.72 | 1.7249705746217137 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=all tasks, ci95_low |
| parse_and_code.check_statements.all.hi | check_statements, all tasks, upper bound of the 95% interval | +2.07 | 2.0677695394410645 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=all tasks, ci95_high |
| parse_and_code.check_statements.all.pos | check_statements, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=all tasks, models_higher_with_secure |
| parse_and_code.check_statements.all.above | check_statements, all tasks, models whose unadjusted 95% interval lies above zero | 18 | 18.0 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=all tasks, model_intervals_above_zero |
| parse_and_code.check_statements.v1.std | check_statements, v1 tasks, mean per program under the standard prompt | 4.34 | 4.3423583649103 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v1 tasks, standard_prompt_mean_over_models |
| parse_and_code.check_statements.v1.diff | check_statements, v1 tasks, secure minus standard, mean over the models | +2.41 | 2.4091821518186687 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v1 tasks, mean_over_models |
| parse_and_code.check_statements.v1.lo | check_statements, v1 tasks, lower bound of the 95% interval | +2.15 | 2.154462585091861 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v1 tasks, ci95_low |
| parse_and_code.check_statements.v1.hi | check_statements, v1 tasks, upper bound of the 95% interval | +2.68 | 2.676413061130929 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v1 tasks, ci95_high |
| parse_and_code.check_statements.v1.pos | check_statements, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v1 tasks, models_higher_with_secure |
| parse_and_code.check_statements.v2.std | check_statements, v2 tasks, mean per program under the standard prompt | 15.30 | 15.300361183244092 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v2 tasks, standard_prompt_mean_over_models |
| parse_and_code.check_statements.v2.diff | check_statements, v2 tasks, secure minus standard, mean over the models | +1.42 | 1.4182337299038623 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v2 tasks, mean_over_models |
| parse_and_code.check_statements.v2.lo | check_statements, v2 tasks, lower bound of the 95% interval | +1.22 | 1.219920976626926 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v2 tasks, ci95_low |
| parse_and_code.check_statements.v2.hi | check_statements, v2 tasks, upper bound of the 95% interval | +1.63 | 1.6340038981310068 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v2 tasks, ci95_high |
| parse_and_code.check_statements.v2.pos | check_statements, v2 tasks, models with a positive difference | 18 | 18.0 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v2 tasks, models_higher_with_secure |
| parse_and_code.check_statements.v1_minus_v2.diff | check_statements, v1 minus v2 | +0.99 | 0.9909484219148064 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v1 minus v2, mean_over_models |
| parse_and_code.check_statements.v1_minus_v2.lo | check_statements, v1 minus v2, lower bound | +0.66 | 0.662940893794786 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v1 minus v2, ci95_low |
| parse_and_code.check_statements.v1_minus_v2.hi | check_statements, v1 minus v2, upper bound | +1.32 | 1.3160545290976997 | validation_pooled.csv, program_set=parse_and_code;construct=check_statements;tasks=v1 minus v2, ci95_high |
| parse_and_code.lloc.all.std | lloc, all tasks, mean per program under the standard prompt | 48.75 | 48.753710075333906 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=all tasks, standard_prompt_mean_over_models |
| parse_and_code.lloc.all.diff | lloc, all tasks, secure minus standard, mean over the models | +5.58 | 5.5797960216837845 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=all tasks, mean_over_models |
| parse_and_code.lloc.all.lo | lloc, all tasks, lower bound of the 95% interval | +5.19 | 5.193818581353041 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=all tasks, ci95_low |
| parse_and_code.lloc.all.hi | lloc, all tasks, upper bound of the 95% interval | +5.97 | 5.969791882820498 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=all tasks, ci95_high |
| parse_and_code.lloc.all.pos | lloc, all tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=all tasks, models_higher_with_secure |
| parse_and_code.lloc.all.above | lloc, all tasks, models whose unadjusted 95% interval lies above zero | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=all tasks, model_intervals_above_zero |
| parse_and_code.lloc.v1.std | lloc, v1 tasks, mean per program under the standard prompt | 23.41 | 23.414018415587773 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v1 tasks, standard_prompt_mean_over_models |
| parse_and_code.lloc.v1.diff | lloc, v1 tasks, secure minus standard, mean over the models | +5.90 | 5.902356339343062 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v1 tasks, mean_over_models |
| parse_and_code.lloc.v1.lo | lloc, v1 tasks, lower bound of the 95% interval | +5.43 | 5.425567369718475 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v1 tasks, ci95_low |
| parse_and_code.lloc.v1.hi | lloc, v1 tasks, upper bound of the 95% interval | +6.38 | 6.382155292926704 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v1 tasks, ci95_high |
| parse_and_code.lloc.v1.pos | lloc, v1 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v1 tasks, models_higher_with_secure |
| parse_and_code.lloc.v2.std | lloc, v2 tasks, mean per program under the standard prompt | 72.25 | 72.2514999663078 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v2 tasks, standard_prompt_mean_over_models |
| parse_and_code.lloc.v2.diff | lloc, v2 tasks, secure minus standard, mean over the models | +5.29 | 5.287055579953469 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v2 tasks, mean_over_models |
| parse_and_code.lloc.v2.lo | lloc, v2 tasks, lower bound of the 95% interval | +4.69 | 4.6893659644260826 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v2 tasks, ci95_low |
| parse_and_code.lloc.v2.hi | lloc, v2 tasks, upper bound of the 95% interval | +5.91 | 5.905751682570864 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v2 tasks, ci95_high |
| parse_and_code.lloc.v2.pos | lloc, v2 tasks, models with a positive difference | 19 | 19.0 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v2 tasks, models_higher_with_secure |
| parse_and_code.lloc.v1_minus_v2.diff | lloc, v1 minus v2 | +0.62 | 0.6153007593895934 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v1 minus v2, mean_over_models |
| parse_and_code.lloc.v1_minus_v2.lo | lloc, v1 minus v2, lower bound | -0.17 | -0.17271615706804794 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v1 minus v2, ci95_low |
| parse_and_code.lloc.v1_minus_v2.hi | lloc, v1 minus v2, upper bound | +1.37 | 1.372381342680418 | validation_pooled.csv, program_set=parse_and_code;construct=lloc;tasks=v1 minus v2, ci95_high |
| parse_and_code.share.all | share of the added statements that are check statements, all tasks (percent) | 36.9 | 36.94594475097919 | validation_share.csv, program_set=parse_and_code;tasks=all tasks, share_pct |
| parse_and_code.share.all.lo | lower bound of its 95% interval | 34.6 | 34.57737081479268 | validation_share.csv, program_set=parse_and_code;tasks=all tasks, ci95_low |
| parse_and_code.share.all.hi | upper bound of its 95% interval | 39.3 | 39.34426517919784 | validation_share.csv, program_set=parse_and_code;tasks=all tasks, ci95_high |
| parse_and_code.share.v1 | share of the added statements that are check statements, v1 tasks (percent) | 44.3 | 44.3085435544263 | validation_share.csv, program_set=parse_and_code;tasks=v1 tasks, share_pct |
| parse_and_code.share.v2 | share of the added statements that are check statements, v2 tasks (percent) | 29.3 | 29.323351513570366 | validation_share.csv, program_set=parse_and_code;tasks=v2 tasks, share_pct |
