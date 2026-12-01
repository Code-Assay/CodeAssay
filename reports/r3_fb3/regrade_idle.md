# Serial regrade of stored final programs

Script: `scripts/ext/fb3_regrade_idle.py` (grading), `scripts/ext/fb3_regrade_idle_report.py` (this report).
Graded between 2026-11-24T02:52:51+00:00 and 2026-11-24T19:27:42+00:00 (UTC), with two pauses, one program at a time.

Distinct final programs of the 260 primary runs: 76130. Block 1 holds the 13982 programs of every combination of model, prompt and task with mixed stored outcomes. Block 2 is a random sample of 5000 of the other 62148 programs (seed 20261124).

| Block | Programs | Same as first grading | Differs from first grading | Two stored first results | Differs from second grading | At the 180 s limit | Median s | Hours | Load median | Load 10% to 90% | Load max |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 13982 | 13974 | 5 | 3 | 2 | 188 | 0.39 | 11.3 | 3.80 | 2.51 to 5.58 | 50.93 |
| 2 | 5000 | 5000 | 0 | 0 | 0 | 55 | 0.38 | 3.4 | 3.56 | 2.32 to 5.14 | 9.09 |

Programs at the 180 s limit by (stored first grading, serial result): {('False', 'False'): 242, ('True', 'False'): 1}.

The 1-minute load was above 1 during the whole run, since the machine was in use. The run is serial, and it is not a run on an idle machine.

## Effect on the stored outcomes

Cells: 100360. Cells whose final program was graded again: 22046. Cells whose outcome differs from the first grading: 8 (0.04% of the cells graded again).
Combinations of model, prompt and task: 20072, of which 3047 have mixed stored outcomes. Majority outcomes (at least 3 of 5) that change when the serial result replaces the first grading: 1.
Largest change of a pass rate of one model under one prompt: 0.052 points.

## Programs whose serial result differs from a stored grading, or with two stored results

| Task | Hash | Run of the first copy | First grading | Second grading | Serial | Serial s | Load | Further gradings (pass of n) | Of these at the limit |
|---|---|---|---|---|---|---|---|---|---|
| task392 | 029e8396cfab129b | r3-gemma4-31b-sec-rep1 | True | True | False | 0.42 | 2.59 | 3 of 6 | 0 |
| task322 | b771f68deb602071 | r3-mistral-small-32-sec-rep1 | both | False | False | 0.36 | 5.15 | 2 of 6 | 0 |
| task151 | df4c4cf6529a4bee | r3-llama33-70b-std-rep2 | both | True | True | 0.45 | 4.38 | 6 of 6 | 0 |
| task143 | 68f939721634f93e | r3-llama33-70b-sec-rep2 | True | False | False | 0.33 | 5.31 | 1 of 6 | 0 |
| task260 | 0307d611f95fadc2 | r3-deepseek-v4-pro-sec-rep3 | False | True | True | 0.35 | 2.62 | 5 of 6 | 1 |
| task260 | e7d882d3d6f609c4 | r3-deepseek-v4-pro-sec-rep2 | True | True | False | 180.03 | 3.38 | 3 of 6 | 3 |
| task322 | 94b2ba9551191a13 | r3-mistral-small-32-sec-rep3 | both | both | True | 0.46 | 2.78 | 2 of 6 | 0 |
| task054 | ca5a4dee0c330b2c | r3-bridge-gemini25-std-rep5 | False | True | True | 0.39 | 3.16 | 6 of 6 | 0 |

Of these 8 programs, 6 gave both outcomes in the further gradings on the same machine. The further gradings ran right after one another, with the same code and the same fixed hash seed.

