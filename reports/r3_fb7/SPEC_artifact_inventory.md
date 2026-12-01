# Specification: what the run data hold and what is missing

Script: `scripts/ext/fb7_artifact_inventory.py`. Outputs: `reports/r3_fb7/artifact_inventory_*.csv` and `NUMBERS_artifact_inventory.md`.

Run from the root of the repository: `.venv/bin/python scripts/ext/fb7_artifact_inventory.py` (option `--no-write` computes and prints only). Run time about 62 seconds with eight threads for the checksums (62 to 95 seconds as a step of the chain), and 7 to 9 minutes in a first form that read the files one after the other. Two runs wrote the same bytes, and the same bytes as the first form.

## Status

This inventory was specified after the results of the study were known. First counts had been made in scratch form before this specification and the script were written. It is a count of files and records. It computes no statistic and no test.

## Question

Which outputs of the runs are stored, and which are not, so that the sentences of the article on the content of the artifact can be checked against counts.

## Units

- Run: one folder below `.agent_runs/` with a file `grades.csv`.
- Cell: one row of `grades.csv`, a task in a run.
- Cell with a program: `program_present` is true.
- Final program: the file `cache/<task>__...py`. Initial program of the start that was kept: the file `cache/attempt1/<task>__...py`.
- Raw reply: a file `raw/<task>__attempt<n>__<start>.txt`.

## Sets of runs

1. The 260 primary runs (`r3-<model>-<prompt>-rep<k>`).
2. The 20 later runs of two models with the lenient extraction rule (`sens_extract/`).
3. The excerpt reruns, 95 runs with the excerpt of 80 lines (`sens_excerpt80/`) and 95 with the whole public test file (`sens_excerptfull/`).
4. The runs of the removed model (`excluded/`). One of the two was graded.
5. The 38 runs on the two public benchmarks (`xb/`), counted by samples and raw files.

## Counts per set (`artifact_inventory_runs.csv`)

Runs, cells, cells with a program, final and initial program files, the files that belong to a cell with a program, the files whose SHA-256 checksum (first 16 hexadecimal digits) equals the one in `grades.csv`, cells with a second call, cells whose initial and final program differ, cells with a second call and the same bytes, program files of cells that are recorded without a program, runs with a folder of raw replies, raw files in total and by first and second replies, cells with a stored first reply, and cells with more than one. Checksums are compared for the primary runs and the later runs. For the excerpt reruns and the removed model the files are counted only.

## Call record of the primary runs

- `artifact_inventory_events.csv`: the kinds of events of `events.jsonl` with their counts and the names of their fields. The script checks that no field has a name of a text of a request, a reply, a feedback or a test run (the list `TEXT_FIELDS` of the script). The record holds the length of the reply and of the program, not the text.
- `artifact_inventory_discarded.csv`: the starts whose second call failed at the provider, counted again from the events with `parse_starts` of `scripts/ext/fb3_protocol_load.py`. Such a start had a first program, and the restart of the task discarded it. Counts: programs, cells, cells by prompt and by group of models.

## What is missing (`artifact_inventory_missing.csv`)

Four rows: the raw replies of the primary runs, the first programs that restarts discarded, the text of the requests and of the feedback in the second request, and the output of the test runs. Each row gives the count or state, what the record still holds, and what cannot be reconstructed. The last column is a statement by hand in the script and not a computed value.

## Checks in the script

The script stops before it writes anything if a check fails (`artifact_inventory_checks.csv`): 260 primary runs and 100,360 cells; every cell with a program has its final and its initial program on disk with the checksum of `grades.csv`; no primary run has a folder of raw replies; no field of the call record has a name of a text; the discarded programs and their cells equal the stored counts of `reports/r3_fb3/protocol_c14_cells.csv` (the same counts stand in `reports/r3_fb6/audit_sources_tables.csv`, keys `rule.second_failed_programs` and `rule.second_failed_cells`); every discarded start had a first call with a program; in the later runs both programs of every cell are on disk with equal checksums, and every cell has a stored first reply.

## Limits

The inventory describes the run folders. A package or an archive built from them can hold less. Whether a stored initial program of a restarted cell equals a discarded one cannot be seen from the files.
