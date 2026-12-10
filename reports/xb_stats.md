# CodeAssay against HumanEval+ and MBPP+ (RQ4.2)

Panel models, standard prompt. CodeAssay pass rates are means over five repetitions. On the EvalPlus benchmarks each model answered every problem once, with the EvalPlus instruction and post-processing and no repair step. `base` uses the original tests, `plus` the original and the added tests.

| model | tier | CodeAssay final % | CodeAssay rank | CodeAssay initial % | v1 % | v2 % | HumanEval base % | HumanEval+ % | HumanEval+ rank | HumanEval empty programs | MBPP base % | MBPP+ % | MBPP+ rank | MBPP empty programs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma4-31b | medium | 83.8 | 1 | 82.6 | 97.4 | 71.2 | 97.0 | 93.9 | 1 | 0 | 91.8 | 78.6 | 3 | 0 |
| qwen35-397b | large | 82.4 | 2 | 79.2 | 96.1 | 69.8 | 96.3 | 90.9 | 3 | 0 | 92.1 | 75.4 | 8 | 0 |
| deepseek-v4-pro | large | 80.4 | 3 | 77.5 | 95.7 | 66.3 | 96.3 | 92.1 | 2 | 0 | 93.7 | 80.4 | 1 | 0 |
| gpt-oss-120b | large | 79.2 | 4 | 76.4 | 95.7 | 64.0 | 89.0 | 85.4 | 9 | 0 | 87.8 | 69.0 | 14 | 0 |
| deepseek-v4-flash | large | 78.1 | 5 | 74.7 | 94.7 | 62.9 | 93.3 | 89.0 | 7 | 0 | 92.3 | 74.9 | 9 | 0 |
| qwen36-35b | medium | 73.8 | 6 | 70.7 | 96.5 | 52.9 | 95.1 | 90.9 | 3 | 0 | 92.1 | 77.5 | 4 | 0 |
| qwen3-coder-480b | large | 70.8 | 7 | 68.5 | 92.3 | 51.0 | 96.3 | 89.6 | 5 | 0 | 92.3 | 78.8 | 2 | 0 |
| qwen3-coder-next | medium | 69.7 | 8 | 66.3 | 93.0 | 48.4 | 93.3 | 89.0 | 7 | 0 | 92.3 | 76.5 | 6 | 0 |
| gpt-oss-20b | medium | 69.6 | 9 | 66.2 | 93.3 | 47.8 | 90.2 | 83.5 | 11 | 0 | 86.5 | 70.1 | 13 | 0 |
| mistral-large-2512 | large | 68.0 | 10 | 64.6 | 90.1 | 47.8 | 93.9 | 89.6 | 5 | 0 | 86.2 | 73.8 | 12 | 0 |
| llama4-maverick | large | 58.0 | 11 | 56.3 | 88.2 | 30.2 | 87.8 | 81.7 | 14 | 0 | 89.9 | 75.7 | 7 | 0 |
| nemotron35-lightning | medium | 54.4 | 12 | 49.3 | 84.9 | 26.4 | 86.6 | 82.3 | 13 | 0 | 89.9 | 76.7 | 5 | 0 |
| llama33-70b | medium | 48.7 | 13 | 46.9 | 77.6 | 22.1 | 84.1 | 78.0 | 15 | 0 | 88.9 | 74.1 | 11 | 0 |
| mistral-small-32 | medium | 46.3 | 14 | 44.7 | 77.1 | 17.9 | 87.2 | 84.1 | 10 | 0 | 75.9 | 64.3 | 17 | 0 |
| ministral-14b | small | 45.5 | 15 | 29.6 | 74.6 | 18.8 | 87.8 | 83.5 | 11 | 0 | 76.5 | 63.2 | 18 | 0 |
| gemma3-12b | small | 39.3 | 16 | 37.1 | 72.3 | 8.9 | 84.8 | 75.6 | 17 | 0 | 86.2 | 74.3 | 10 | 0 |
| ling30-tiny | small | 38.2 | 17 | 35.2 | 72.0 | 7.2 | 78.7 | 76.8 | 16 | 0 | 77.8 | 65.9 | 16 | 0 |
| llama31-8b | small | 27.6 | 18 | 24.4 | 55.8 | 1.6 | 67.7 | 61.6 | 19 | 0 | 68.8 | 58.5 | 19 | 0 |
| gemma3-4b | small | 25.4 | 19 | 23.6 | 50.9 | 2.0 | 69.5 | 63.4 | 18 | 0 | 79.1 | 67.5 | 15 | 0 |

Spread of the 19 models on each set. `solved by all` counts items that every model passed (for CodeAssay in every repetition), `solved by none` items that no model passed. Pairs of models are compared with the exact McNemar test (171 pairs; CodeAssay by majority outcome).

| set | items | lowest % | highest % | median % | solved by all | solved by all % | solved by none | pairs p < 0.05 | pairs p < 0.05 after Holm |
|---|---|---|---|---|---|---|---|---|---|
| CodeAssay, all 386 (final) | 386 | 25.4 | 83.8 | 68.0 | 52 | 13.5 | 10 | 151 | 138 |
| CodeAssay, v1 (final) | 185 | 50.9 | 97.4 | 90.1 | 52 | 28.1 | 0 | 121 | 100 |
| CodeAssay, v2 (final) | 201 | 1.6 | 71.2 | 47.8 | 0 | 0.0 | 10 | 144 | 132 |
| HumanEval (base tests) | 164 | 67.7 | 97.0 | 89.0 | 71 | 43.3 | 2 | 103 | 58 |
| HumanEval+ | 164 | 61.6 | 93.9 | 84.1 | 58 | 35.4 | 4 | 99 | 53 |
| MBPP (base tests) | 378 | 68.8 | 93.7 | 88.9 | 178 | 47.1 | 7 | 113 | 83 |
| MBPP+ | 378 | 58.5 | 80.4 | 74.3 | 121 | 32.0 | 40 | 104 | 67 |

Agreement of the model order (19 models). Kendall tau-b and Spearman rho are computed on whole pass counts. The interval for Kendall tau-b comes from resampling the items of both sets independently (2000 resamples); it reflects the sampling of items and not of models.

| set A | set B | Kendall tau-b | 95% interval | Spearman | Pearson |
|---|---|---|---|---|---|
| CodeAssay, all 386 (final) | HumanEval (base tests) | 0.760 | 0.59 to 0.82 | 0.907 | 0.906 |
| CodeAssay, all 386 (final) | HumanEval+ | 0.740 | 0.59 to 0.81 | 0.898 | 0.905 |
| CodeAssay, all 386 (final) | MBPP (base tests) | 0.577 | 0.49 to 0.70 | 0.789 | 0.810 |
| CodeAssay, all 386 (final) | MBPP+ | 0.485 | 0.33 to 0.59 | 0.689 | 0.697 |
| CodeAssay, all 386 (initial attempt) | HumanEval (base tests) | 0.736 | 0.58 to 0.80 | 0.891 | 0.873 |
| CodeAssay, all 386 (initial attempt) | HumanEval+ | 0.716 | 0.56 to 0.79 | 0.880 | 0.868 |
| CodeAssay, all 386 (initial attempt) | MBPP (base tests) | 0.601 | 0.51 to 0.72 | 0.797 | 0.828 |
| CodeAssay, all 386 (initial attempt) | MBPP+ | 0.509 | 0.37 to 0.61 | 0.707 | 0.727 |
| CodeAssay, v1 (final) | HumanEval (base tests) | 0.720 | 0.55 to 0.80 | 0.886 | 0.941 |
| CodeAssay, v1 (final) | HumanEval+ | 0.712 | 0.56 to 0.81 | 0.885 | 0.937 |
| CodeAssay, v1 (final) | MBPP (base tests) | 0.537 | 0.46 to 0.69 | 0.746 | 0.825 |
| CodeAssay, v1 (final) | MBPP+ | 0.469 | 0.32 to 0.60 | 0.668 | 0.721 |
| CodeAssay, v2 (final) | HumanEval (base tests) | 0.792 | 0.60 to 0.83 | 0.914 | 0.861 |
| CodeAssay, v2 (final) | HumanEval+ | 0.748 | 0.59 to 0.82 | 0.903 | 0.861 |
| CodeAssay, v2 (final) | MBPP (base tests) | 0.597 | 0.50 to 0.71 | 0.797 | 0.779 |
| CodeAssay, v2 (final) | MBPP+ | 0.493 | 0.35 to 0.60 | 0.696 | 0.665 |
| HumanEval (base tests) | MBPP (base tests) | 0.538 | 0.44 to 0.70 | 0.739 | 0.797 |
| HumanEval (base tests) | MBPP+ | 0.558 | 0.37 to 0.68 | 0.712 | 0.746 |
| HumanEval+ | MBPP (base tests) | 0.488 | 0.39 to 0.68 | 0.691 | 0.744 |
| HumanEval+ | MBPP+ | 0.503 | 0.32 to 0.64 | 0.657 | 0.688 |
| CodeAssay, v1 (final) | CodeAssay, v2 (final) | 0.888 | 0.77 to 0.92 | 0.969 | 0.917 |

Largest rank differences, CodeAssay (final, all tasks) against HumanEval+ (ties get the lower rank number).

| model | tier | CodeAssay rank | HumanEval+ rank |
|---|---|---|---|
| mistral-large-2512 | large | 10 | 5 |
| gpt-oss-120b | large | 4 | 9 |
| mistral-small-32 | medium | 14 | 10 |
| ministral-14b | small | 15 | 11 |
| llama4-maverick | large | 11 | 14 |
| qwen36-35b | medium | 6 | 3 |

HumanEval+: 164 problems graded for every model; problems per model in the result files: 164 to 164.

Largest rank differences, CodeAssay (final, all tasks) against MBPP+ (ties get the lower rank number).

| model | tier | CodeAssay rank | MBPP+ rank |
|---|---|---|---|
| gpt-oss-120b | large | 4 | 14 |
| nemotron35-lightning | medium | 12 | 5 |
| qwen35-397b | large | 2 | 8 |
| gemma3-12b | small | 16 | 10 |
| qwen3-coder-480b | large | 7 | 2 |
| deepseek-v4-flash | large | 5 | 9 |

MBPP+: 378 problems graded for every model; problems per model in the result files: 378 to 378.

