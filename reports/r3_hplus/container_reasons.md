# Reasons for the container differences

The 52 programs of `container_differences.csv` belong to 10 tasks. Each was read with its hidden test and run 10 to 60 times in the image without network. The evidence per program is in `container_reasons.csv`.

| Reason group | Programs | Tasks |
|---|---|---|
| Scheduling or timing race | 40 | 4 |
| Time limit in a test | 3 | 1 |
| Time zone | 6 | 2 |
| File system (path layout) | 1 | 1 |
| Other (random choice in the program) | 1 | 1 |
| Not determined | 1 | 1 |

Forty programs have a race whose outcome seems to depend on the scheduler. In task092 (33) the wrapped function runs outside the lock, and the test asserts one call under 16 threads. Each gave both outcomes in 20 container runs (452 passes of 660). In task263 (5) callbacks run after the lock is released. Four passed all 20 unchanged runs and failed all 10 when the test callback paused. The fifth failed 14 of 20. In task260 (1) a counter is read after the lock is released, and all 30 runs with a yield there hung. In task392 (1) a waiting worker misses the limit flag, and 9 of 30 runs under load failed. Probes without stored code showed a second thread in the window in all 30 trials with the study's interpreter, and in 11 and 0 in the container.

Three task292 programs rebuild the heap on every update, and the test allows 2.0 s. Container runs took 1.83 to 1.96 s, and all 30 failed with half a CPU.

Six programs read a date without a zone as local time (task250 one, task379 five). They passed all 10 runs under UTC and failed all 10 with TZ=Europe/Helsinki.

The task05 program rejects an absolute path only when resolving changes it. `/etc` is a link on macOS and a directory in the container, where the test failed all 10 times.

The task143 program partitions its input in place around a random pivot. It passed 18 of 60 container runs, and the stored gradings disagree.

For task054 no reason was determined. Its program has no clock, random source or thread and passed all 40 container runs. Only the stored first grading failed, and no test output was kept. Which platform property changes the thread switches was not separated. No difference was traced to SQLite, installed packages or file name case.
