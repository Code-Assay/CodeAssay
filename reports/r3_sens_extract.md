# Rerun with the lenient extraction rule (sensitivity analysis)

Primary: first fenced block of the reply. Lenient: lines that hold only a file path are dropped and the first fenced block that parses as Python is taken. The lenient runs are new calls to the same endpoints. Only complete repetitions are used.

| model | rule | prompt | repetitions | initial % | final % | final min | final max | final v1 % | final v2 % | path-only first attempts | path-only final programs | other short final programs | repairs attempted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen36-35b | primary | std | 5 | 70.73 | 73.83 | 73.06 | 74.35 | 96.54 | 52.94 | 85 | 53 | 0 | 486 |
| qwen36-35b | primary | sec | 5 | 58.60 | 68.29 | 63.99 | 69.43 | 91.46 | 46.97 | 365 | 126 | 0 | 705 |
| qwen36-35b | lenient | std | 5 | 69.02 | 73.16 | 72.02 | 74.35 | 94.49 | 53.53 | 75 | 46 | 0 | 497 |
| qwen36-35b | lenient | sec | 5 | 59.64 | 70.00 | 68.65 | 72.02 | 92.32 | 49.45 | 364 | 132 | 0 | 703 |
| ministral-14b | primary | std | 5 | 29.64 | 45.54 | 45.34 | 45.85 | 74.59 | 18.81 | 455 | 137 | 0 | 1288 |
| ministral-14b | primary | sec | 5 | 39.02 | 45.08 | 42.49 | 46.37 | 70.05 | 22.09 | 104 | 60 | 0 | 1078 |
| ministral-14b | lenient | std | 5 | 46.99 | 49.07 | 47.15 | 50.52 | 80.22 | 20.40 | 1 | 1 | 0 | 970 |
| ministral-14b | lenient | sec | 5 | 43.58 | 46.79 | 45.85 | 48.70 | 73.41 | 22.29 | 0 | 0 | 0 | 994 |

Secure minus standard, final program, mean over the complete repetitions, bootstrap over tasks. McNemar on the per-task majority outcome, unadjusted.

| model | rule | repetitions | difference (points) | 95% interval | standard only | secure only | p | difference, initial |
|---|---|---|---|---|---|---|---|---|
| qwen36-35b | primary | 5 | -5.54 | -8.0 to -3.3 | 40 | 15 | 0.001 | -12.12 |
| qwen36-35b | lenient | 5 | -3.16 | -5.6 to -0.8 | 22 | 18 | 0.636 | -9.38 |
| ministral-14b | primary | 5 | -0.47 | -3.5 to +2.5 | 33 | 32 | 1.000 | +9.38 |
| ministral-14b | lenient | 5 | -2.28 | -5.0 to +0.4 | 29 | 20 | 0.253 | -3.42 |
