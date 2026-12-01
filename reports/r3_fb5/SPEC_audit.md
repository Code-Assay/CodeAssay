# Specification of the audit sources

This file is written by `scripts/ext/fb5_audit_sources.py`.

The numerical audit (`scripts/ext/fb5_audit.py`) compares every numeric claim of the Results of the
manuscript, of its tables and captions, and of the places that restate these values, with a value in
a CSV file. The claims are listed in `audit_claims.csv` with their locator, source and rounding rule.

Some claims had no machine-readable source, or a source with fewer decimals than the manuscript prints.
`fb5_audit_sources.py` computes these values from the task-level table `reports/r3/r3_cells.csv`, the
program-level table `reports/r3_fb5/quality_corrected.csv`, the other stored tables and, for a few
values, the run folders. It writes them to `audit_sources_<part>.csv` and to further `audit_*.csv`
tables. Each row gives the value unrounded, how it was computed, its inputs, and the seed, the number of
draws and the level where it is a resampled value.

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

Scope of the audit. The claims file covers, value by value:

- the Results, with every table, every figure caption and every sentence that holds a number;
- the values of the abstract, the introduction, the discussion, the threats and the conclusion that
  restate a result, and the values of Sections 4.3 to 4.8 that a result repeats or rests on;
- the appendix tables on the format of the replies, on the replies at the output limit, and on the
  code measures by model;
- three tables of the earlier sections: the size of the tasks (`tab:tasksize`, source
  `reports/r3_fb6/table3_task_size.csv`, written by `scripts/ext/fb6_table3.py`), the rules for the
  final program of a cell (`tab:rules`) and the record of the runs (`tab:runrecord`). The sources of the
  last two are counted from the run records by `scripts/ext/fb6_audit_tables.py`
  (`reports/r3_fb6/audit_sources_tables.csv`). They hold the numbers of cells, programs and calls and
  the counts of the cases without a program.

It does not cover value by value: the other numbers of Section 3 (construction of the tasks, ratings,
mutation analysis, similarity to public benchmarks), the other tables of Sections 3 and 4, the table
of software versions and the table of model identifiers. `reports/r3_fb6/TABLES_AND_FIGURES.md` names
the source file of each of these tables. `reports/r3_fb6/audit_scope.csv` counts, section by section,
the numeric tokens of the source and the tokens that the claims file covers. Plotted values of the
figures are compared by `scripts/ext/fb6_figure_check.py`, not by the audit.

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
- `out`: values restated outside the Results, replies at the output limit, and the appendix tables.
