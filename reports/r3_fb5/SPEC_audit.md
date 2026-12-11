# Specification of the audit sources

This file is written by `scripts/ext/fb5_audit_sources.py`.

The numerical audit (`scripts/ext/fb5_audit.py`) compares the values that the claims file lists for the
article and for its online supplement with a value in a CSV file. The claims are listed in
`audit_claims.csv` with their locator, source and rounding rule.

Some claims had no machine-readable source, or a source with fewer decimals than the text prints.
`fb5_audit_sources.py` computes these values from the task-level table `reports/r3/r3_cells.csv`, the
program-level table `reports/r3_fb5/quality_corrected.csv`, the other stored tables and, for a few
values, the run folders. It writes them to `audit_sources_<part>.csv` and to further `audit_*.csv`
tables. Each row gives the value unrounded, how it was computed, its inputs, and the seed, the number of
draws and the level where it is a resampled value. Three more scripts write sources in the same form:
`scripts/ext/audit_sources_hplus.py` for the grading in a container and the strengthened hidden suite
(`audit_sources_hplus.csv`, `audit_hplus_rates.csv`), `scripts/ext/audit_sources_text.py` for values
that stood in a report only or that follow from several files (`audit_sources_text.csv`), and
`scripts/ext/audit_sources_r5.py` for the neighbors in the ranking, the strengthened suite per model, the
levels of the outcome, the limits from restarts, one example task and counts behind the check by the
second rater (`audit_sources_r5.csv`). The other values of that check have their sources in the stored
result tables of the check (`reports/r3_hplus/second_rater/`), which no step of the analysis chain writes.

These computations were specified after the results of the study were known.
They add no analysis and replace no result. Where a printed value came from a
planned analysis or from an earlier check, the same estimator, seed and number of draws are used, so that
the audit tests whether the printed value can be reproduced. A value that this script computes with
another seed than the printed one is not used as a source.

Intervals of rank correlations. The interval of a single Kendall tau-b (CodeAssay with HumanEval+, with
MBPP+, the two public benchmarks with each other, and the two parts of CodeAssay) has one source,
`reports/r3/xb_agreement.csv`, which resamples the tasks of each benchmark by itself. The joint rule, in
which the tasks of all sets are drawn in the same resample, is used only for the intervals of the
differences between two correlations (`instrument_c19_differences.csv`). The single intervals that the
joint rule also yields (`instrument_m3_tau_old_new.csv`) are a by-product and are not a source of a
printed value.

The counts of the excerpt check (programs that fail only tests cut or not shown by the excerpt) come from
`scripts/ext/fb5_excerpt_rerun.py`, which runs the public tests again on the stored initial programs.

The sample of failing public tests. The shares of the classes, their intervals, the chance of selection, the
coverage of the interval of the third class, the bounds for the classification and the split of the
difference between the two grades have their source in `reports/r3_fb6/pubfail_*.csv`, written by
`scripts/ext/fb6_pubfail_design.py`. `pubfail_numbers.csv` lists the same values by key and is the second
source of these claims. The files of `reports/r3_fb5/` on this sample hold the earlier estimate with one
common weight and the intervals from draws of the sampled tasks. They are the source only where the text
names these earlier values.

Three descriptions that were added later, after all results were known. The states of the initial
and the final programs and the changes between them have their source in `reports/r3_fb7/transitions_*.csv`
(`scripts/ext/fb7_transitions.py`). The pairs of models that the combined set separates in full and at 185
tasks have their source in `reports/r3_fb7/matched_count_*.csv` (`scripts/ext/fb7_matched_count.py`). The
rule of the primary runs on the stored first replies of the later runs has its source in
`reports/r3_fb7/extraction_rule_*.csv` (`scripts/ext/fb7_extraction_rule.py`). The number of first programs
that restarts discarded, where the threats repeat it, has `reports/r3_fb7/artifact_inventory_discarded.csv`
as a source (`scripts/ext/fb7_artifact_inventory.py`). Each of these scripts also writes a file
`<name>_numbers.csv` that lists its values by key. This file, or an earlier output that holds the same
value, is the second source of these claims. This script computes none of these values.

Families of tests. `audit_families.csv` lists each family with its file and its two columns. Two tables are
written by this script for families whose single p values no other output holds: `audit_r3_budget_pairs.csv`
(the 171 pairs of panel models for each subset of one or of three of the five repetitions, exact McNemar test
on the majority outcome and exact sign-flip test on the pass counts) and `audit_r4_pairs_public.csv` (the
171 pairs on HumanEval+ and on MBPP+, exact McNemar test). The script stops if a count of separated pairs
differs from the stored count that the manuscript prints (`reports/r3_fb3/stats_c19_budget.csv`,
`reports/r3_fb5/instrument_values.csv`).

Rounding rule of the audit: values are computed unrounded and rounded once, half away from zero, to the
printed precision. Differences are taken before rounding.

Scope of the audit. The claims file lists values of the article and of its online supplement: of the
abstract, of the sections of the article and of the parts of the supplement, with their tables and figure
captions. It holds 5,964 rows. 4,631 of them are compared with a value in an output file, and
1,333 are listed as numbers that are no results, such as definitions, design choices and parts of
names. The compared values have their sources in 138 files.

Tables with cells that are compared with a source (30): `tab:analyses`, `tab:assess`, `tab:bridge`, `tab:budget`, `tab:categories`, `tab:catresults`, `tab:ceilingfloor`, `tab:chronology`, `tab:container-reasons`, `tab:correctness`, `tab:crossbench`, `tab:deviations`, `tab:deviationsfull`, `tab:extract`, `tab:format`, `tab:hplus-models`, `tab:itemvar`, `tab:limit`, `tab:mutants`, `tab:mutsample`, `tab:permodel`, `tab:ranks`, `tab:rating`, `tab:reliability`, `tab:rule-example`, `tab:rules`, `tab:runrecord`, `tab:sources`, `tab:tasksize`, `tab:toolacc`.
Tables of which values of the caption only are compared: `tab:models`.
Tables whose listed numbers are all numbers that are no results: `tab:departures`, `tab:modelids`, `tab:versions`.
A table that the claims file does not name holds no listed value.

The sources of three tables are counted by scripts of their own. The size of the tasks (`tab:tasksize`)
has the source `reports/r3_fb6/table3_task_size.csv`, written by `scripts/ext/fb6_table3.py`. The rules
for the final program of a cell (`tab:rules`) and the record of the runs (`tab:runrecord`) have sources
that `scripts/ext/fb6_audit_tables.py` counts from the run records
(`reports/r3_fb6/audit_sources_tables.csv`). They hold the numbers of cells, programs and calls and the
counts of the cases without a program.

Whether the list holds every number of the text is counted by the audit itself. With the option
`--coverage-all` it lists every numeric token of the abstract, of every section of the article and of
every part of the supplement, and says for each whether the claims file holds it (`audit_tokens.csv`,
`AUDIT.md`). `reports/r3_fb6/audit_scope.csv` gives a count by section and part.
`reports/r3_fb6/TABLES_AND_FIGURES.md` names the source files of each table and figure. Plotted values of
the figures are compared by `scripts/ext/fb6_figure_check.py`, not by the audit.

The audit compares a printed value with a value in an output file. It does not run an analysis script.
That the output files follow from the task-level tables is shown by a rerun of the analysis chain
(`scripts/ext/fb6_run_chain.py`, `reports/r3_fb6/CHAIN.md`).

Parts:

- `core`: denominators, one row per configuration, and the intervals of the prompt difference with the seeds of the planned analysis.
- `rq11`: correctness: ranges in the text, size tiers, parameter counts, second call, public and hidden grade, categories.
- `q2`: code measures and the two prompts: tool counts, treatments of the path-only replies, checks of the pooled difference.
- `r3`: stability: repetitions, sources of variation, rerun of the conference models.
- `r4`: the benchmark as an instrument: ceiling and floor, discrimination, excerpt, other benchmarks.
- `prot`: matched estimate for the cells with a discarded first program, pooled over the panel.
- `xbs`: pass rates of the small tier on the two public benchmarks, unrounded.
- `out`: values restated outside the Results, replies at the output limit, and the two tables of the supplement on the form of the replies.
