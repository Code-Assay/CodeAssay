# Specification of the records of the numerical check and of the results package

This file is written by hand. It states what each script of this group computes and how. All of it was specified after the results of the study were known. No script of this group computes a result of the article, and none changes a stored result.

## 1. Sources of the audit for two tables of the Methods (`scripts/ext/fb6_audit_tables.py`)

Output: `audit_sources_tables.csv` (key, value, how, inputs).

The table of rules for the final program of a cell (`tab:rules`) and the record of the runs (`tab:runrecord`) hold the numbers of cells, programs and calls and the counts of the cases without a program. The script counts each of their values again from the run records of the 260 primary runs.

- From `grades.csv`, one row per cell: cells, cells with and without a final program, cells with a second call, cells whose initial program differs from the final one (by the stored first 16 hexadecimal digits of the SHA-256 checksum), cells whose two gradings differ, cells with a final program and no second call.
- From `events.jsonl`, one row per call and driver event: responses, responses with an empty body (no text and no finish reason), failed calls by error type, restart events, replies at the output limit, and the cost as the sum over the responses.
- For the cases of `tab:rules` the events of a cell are split into starts with `parse_starts` of `fb3_protocol_load.py`. A start is a first call with what follows it until the driver starts the task again. The last start of a cell gives its final program.
- One value comes from the one graded run of the model that was removed from the panel: the number of tasks it passed.

Checks inside the script, each of which stops it: six identities between the counts, and equality with the counts that `fb3_protocol.py` stored as text in `reports/r3_fb3/protocol_c15_rules.csv`.

The cost. The printed value is the sum over the responses. The sum of the per-run column of `reports/r3/r3_runs.csv`, which holds four decimals per run, is stored beside it and is 0.0003 higher. It is not a source of a printed value.

## 2. Claims added to the audit (`reports/r3_fb5/audit_claims.csv`)

76 claims were added by hand: the cells of `tab:tasksize` (source `table3_task_size.csv`), of `tab:rules` and of `tab:runrecord` (source `audit_sources_tables.csv`, with an earlier output file as second source where one holds the value as a number), the numbers in the captions of the last two tables, and two sentences of the section on the models that state counts of the run record. The scope of the audit is stated in `reports/r3_fb5/SPEC_audit.md`.

Later at the same stage the source of the article changed in some sentences. 31 more claims were added by hand for the new or moved sentences (identifiers `rq11.s084.1` and those that start with `rq11.pfdist`, `rq32.pairs24`, `deviations.pf`, `analysis.pf`, `threats.vendor`, `threats.chain`), and 5 claims were removed, since their sentences changed or moved. The file then had 3,408 rows. 32 families were added to `reports/r3_fb5/audit_families.csv`, which now lists 61. Their single p values are in two files that the step `audit_sources` of the chain writes (`audit_r3_budget_pairs.csv`, `audit_r4_pairs_public.csv`).

At a later stage the Discussion, the Threats and the Conclusion were revised, and three descriptions were added to the Results (steps 23 to 26 of the chain, outputs in `reports/r3_fb7/`). 101 claims were added by hand for the new and the changed sentences, 52 of them with a source and 49 as numbers that are no results. 40 claims of the Conclusion were removed, since their numbers are no longer printed there, and the locators of 51 claims were written again for reworded sentences. The file then had 3,469 rows. No family was added. `NUMBERS_package.md` lists the identifiers.

For the final text the claims file was written again. The article became shorter and has an online supplement, and the list covers both. It has 5,939 rows: 4,531 values that are compared with a value in an output file, and 1,408 numbers that are listed as no results. The audit searches a claim in the article first and then in the supplement (`fb5_audit.py --supplement`). With `--coverage-all` it counts, for every section of the article and every part of the supplement, the numeric tokens that the list does not hold. Two scripts write further sources for the list, `scripts/ext/audit_sources_hplus.py` and `scripts/ext/audit_sources_text.py`. The list of families was not changed and has 61 families. The three paragraphs above describe the list of the earlier text.

## 3. Plotted values of the figures (`scripts/ext/make_figures.py --data`, `scripts/ext/fb6_figure_check.py`)

Outputs: `figdata_<name>.csv` for the seven figures that show data (Figures 4 to 7 of the article and S1 to S3 of the supplement), `figure_check.csv`, `figure_check_summary.csv`.

The figure code writes each value that it hands to a drawing call, in full. The check compares each plotted value with the table cell that prints the same quantity. The cell is named by its claim in the claims file, and the comparison uses the source file, the selection, the column and the rounding rule of that claim. Two things must hold: the plotted value equals the source value as a number, and the plotted value, rounded once with halves away from zero, equals the value that the claims file records as printed.

- Where the file that the figure reads stores a value rounded with a last digit of 5 one place below the printed precision, the printed cell follows the unrounded second source of the claim, as in the audit. The check accepts this case if the second source rounds to the printed value and lies within half a unit of the stored precision of the plotted value. It writes a note. Two plotted values are of this kind.
- The figure of the categories (`fig:categories`, Figure S1) gives categories by model, and the table gives categories by tier. They share the means over the models of a tier and over all 19 models. The mean of the plotted values is taken at eight decimals, the precision of the source of the table. Each of the 380 cells is also computed again from `reports/r3/r3_cells.csv` as an exact ratio of counts and must agree within one part in a billion, since the figure code takes a float mean.
- The figure of the tasks by their mean pass rate (`fig:difficulty`, Figure 6) is compared with its bin file and with a count from `r3_cells.csv` under the stated bin rule (lower limit included, the last bar includes 100%).

## 4. Rules for missing values and denominators (`scripts/ext/fb6_records.py`)

Outputs: `missing_values.csv`, `MISSING_VALUES.md`, `denominators.csv`.

- Every count is made by the script from the task-level table (`r3_cells.csv`), the program-level table (`tool_status.csv`) and the other stored tables named in the row. Counts that exist only in the run records are read from `audit_sources_tables.csv`.
- The line of a script is found by a search for a piece of the code. The first line that holds the piece is cited. If the piece is not found the script stops.
- A grading run at the time limit is not stored per cell. The record says so and gives the count of the serial second grading, with the rule of its report (179 seconds or more).
- A denominator is counted here and compared with the source that the audit uses for it. The script stops if the two differ.
- The column that says where the final text prints a count is kept by hand. It names sections, tables and figures of the article by their labels and marks parts, tables and figures of the supplement. `not printed` marks a count that the final text does not print. The checklist stops if a named place is no label of the two sources.

## 5. Seeds and numbers of draws (`scripts/ext/fb6_seeds.py`)

Output: `seeds.csv`.

The script reads the syntax tree of each analysis script. It lists the module-level constants whose names mark a seed, an offset or a number of draws, every line that creates a random number generator, and every place where a seed is formed as an argument or a local variable. The value of a seed is given where it follows from constants and whole numbers alone. Otherwise the expression is given with its fixed part, which is its value with every loop index set to zero. It then lists every row of an output file with a column for a seed or a number of draws, and states where that seed is found in the code. The script that writes the output file is searched first.

## 6. Link record (`scripts/ext/fb6_link_record.py`)

Outputs: `tables_and_figures.csv`, `TABLES_AND_FIGURES.md`.

One entry per table and figure of the article and of its online supplement, by LaTeX label. The entries are kept by hand in the script: the short name, the output files, the printed values that come from a file where a table collects values from several files, the function, the description of how a table body came into the source, what was compared by hand, and the remarks. The role `source of the audit` of a file and the words `numerical audit` of an entry are read from the claims file. A file that the claims file names for a label and that the entry does not list is added. The labels and their numbers are read from the two LaTeX sources, the numbers of the supplement with the prefix that it sets. The step that writes a file is read from `chain_outputs.csv`. For the six table bodies that the table code writes, the script counts the generated rows that stand in the source unchanged. The counts of the plotted values are read from `figure_check_summary.csv`. The script stops if a label of the text has no entry, if an entry has no label in the text, if a named file does not exist, or if an entry gives the role `source of the audit` to a file that the claims file does not name.

## 7. Checklist (`scripts/ext/fb6_checklist.py`)

Outputs: `CHECKLIST.md`, `value_places.csv`, `audit_scope.csv`.

- The text is the article and its online supplement. A claim is searched as the audit searches it: in the article first, then in the supplement.
- `value_places.csv`: claims that share a first or a second source are taken as places of the same value. The part of the text of a place is found from its position in the source. The parts of the supplement are read from its headings.
- `audit_scope.csv`: numeric tokens of each section of the article and of each part of the supplement, counted with the token function of the audit, and the tokens that a claim covers.
- The tables with compared cells, with compared values of the caption only, and without a compared value are read from the claims file. The checklist stops if `tables_and_figures.csv` gives another group for a table.
- The three weighted shares of the sample of failing public tests are computed a second time from the rows of `pubfail_inclusion_tests.csv`: the census is taken as it is, and the random stratum enters as a ratio of weighted sums scaled to its known total. The result must equal the stored estimate at three decimals.
- Places with the word Holm are counted by section and set beside the number of families that the hand-kept list states for the section.

## 8. Results package (`scripts/ext/fb6_package.py`, `scripts/ext/fb6_package_scan.py`)

The builder copies a fixed list of folders and of files from the run folders into a folder outside the repository, applies two replacement rules to the copies of text files (the account identifier of the model provider, and paths and the user name of the machine of the study), leaves out the files named by its rules, scans for keys and tokens, and writes `README.md`, `PACKAGE_REPORT.md` and `SHA256SUMS`. Task files and stored programs are copied byte for byte. The scan script reads every text file of a built package and counts matches of its built-in kinds and of further kinds given in a file outside the repository.

`ACCEPTANCE_TEST.md` is the log of a rerun of the chain from a built package in a new environment.
