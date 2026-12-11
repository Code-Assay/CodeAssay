#!/usr/bin/env python3
"""Record that links every table and figure of the article and of its supplement to its output files and scripts.

One entry per table and per figure, named by its LaTeX label and a short name. Numbers of tables and figures
can shift, so the label is the key. The number in the text is given beside it.

What is kept by hand, and what is read from files
  kept by hand (ENTRIES below)           for each label: the short name, the output files and, for a table that
                                         collects values from several files, the printed values that come from
                                         each file, the role of a file that the audit does not read, the
                                         function that computes the values, how the body of the table came into
                                         the source, what was compared by hand, and remarks
  kept by hand (STORED below)            the script or the origin of an output file that no step of the chain
                                         writes (results of steps that are not run again, records kept by hand)
  from the two LaTeX sources             the labels of all tables and figures, in the order of the floats, with
                                         their numbers: 1, 2 and so on in the article, and with the prefix that
                                         the supplement sets (S1, S2 and so on)
  from reports/r3_fb6/chain_outputs.csv  for each output file: the step of the analysis chain that writes it
  from scripts/ext/fb6_run_chain.py      for each step: its command and the data it needs
  from reports/r3_fb6/figure_check_summary.csv   for the figures that show data: plotted values and comparisons
  from the generated table bodies        for the six bodies that `make_tables.py` writes: the number of rows
                                         that stand in the LaTeX source as generated
  from reports/r3_fb5/audit_claims.csv   the role `source of the audit`: a file has it for a label if a claim of
                                         the label that is compared with a source names the file as first or
                                         second source. Such a file is added to the entry if the entry does not
                                         list it. The words `numerical audit` in the line Checked: a table or
                                         figure has them if the claims file holds compared values for its label,
                                         and `caption, numerical audit` if all of them stand in the caption.

The script stops with exit code 1 and writes nothing if a label of the two sources has no entry, if an entry has
no label in the sources, if a label stands in both sources, if a float with a caption has no label, if an output
file has no known writer, if a file named here does not exist, or if an entry gives the role `source of the audit`
to a file that the claims file does not name for the label. The two files that this script writes are an
exception: an entry may name them, their writer is this step, and they need not exist before the step runs.

Reads   see above
Writes  reports/r3_fb6/tables_and_figures.csv   one row per label and output file
        reports/r3_fb6/TABLES_AND_FIGURES.md    the same content for reading

It was written after the results of the study were known.

    .venv/bin/python scripts/ext/fb6_link_record.py --manuscript <article> --supplement <supplement> --tables <folder with tab_*.tex>
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb5_audit import strip_comments, unwrap  # noqa: E402
from fb6_run_chain import STEPS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FB5, FB6 = ROOT / "reports" / "r3_fb5", ROOT / "reports" / "r3_fb6"

# roles of an output file
AUDIT, OUTSIDE, PRINTED, PLOTTED = "source of the audit", "source outside the audit", "source of the printed values", "plotted values"
TYPED = "typed from the output file"
NOBODY = "typed from the output files; no script of the repository writes the body"
# label: name, files as (path, role) or (path, role, printed values from it), function, body, checked, and optional
# script (for the overview, where it differs from the function), picture and data (figures), remark
ENTRIES = {
    "tab:categories": {
        "name": "Tasks per category",
        "files": [
            ("tasks/categories.json", OUTSIDE),
            ("tasks/categories_v2.json", OUTSIDE),
        ],
        "function": "none, counts of the task lists",
        "body": TYPED,
        "checked": "not audited value by value",
    },
    "tab:tasksize": {
        "name": "Size of the tasks",
        "files": [
            ("reports/r3_fb6/table3_task_size.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "fb6_table3.py: main",
        "body": TYPED,
        "checked": "numerical audit",
        "remark": "A block marker of the task file format at the start of a description is not counted as a word (reports/r3_fb6/SPEC_chain.md). The names fb6_table3.py and table3_task_size.csv keep the table number of an earlier text.",
    },
    "tab:mutants": {
        "name": "Mutation analysis of the v2 tasks",
        "files": [
            ("reports/r3_fb3/mutation_scores.csv", OUTSIDE),
        ],
        "function": "fb3_mutation.py (not a step of the chain); v2_mutation_final.py",
        "body": TYPED,
        "checked": "not audited value by value",
    },
    "tab:assess": {
        "name": "Ratings and classifications with their checks",
        "files": [
            ("reports/r3_fb3/mutation_sample_check40.csv", OUTSIDE),
            ("reports/r3_fb3/pubfail_check40.csv", OUTSIDE),
            ("reports/r3_fb3/reading_c8_check40.csv", OUTSIDE),
            ("reports/r3_fb3/reqmap_check.csv", OUTSIDE),
            ("reports/v2/agreement.md", OUTSIDE),
            ("reports/r3_hplus/rules.csv", OUTSIDE),
            ("reports/r3_hplus/test_lists.csv", OUTSIDE),
            ("reports/r3_hplus/fixes/F1.csv", OUTSIDE),
            ("reports/r3_hplus/fixes/F2.csv", OUTSIDE),
            ("reports/r3_hplus/fixes/F3.csv", OUTSIDE),
            ("reports/r3_hplus/fixes/G1.csv", OUTSIDE),
            ("reports/r3_hplus/removed_tests.csv", OUTSIDE),
            ("reports/r3_hplus/author_check/sheet.csv", OUTSIDE),
            ("reports/r3_hplus/second_rater/result_groups.csv", AUDIT),
        ],
        "function": "fb3_pubfail.py report; fb3_reqmap_report.py; fb3_mutation.py; fb3_reading_c8.py; for the row on the other 341 tasks hp_rules_exec.py, "
                    "hp_lists.py and hp_second_rater_analysis.py",
        "body": TYPED,
        "checked": "not audited value by value; for this record the counts of the row on the other 341 tasks were compared with the files of reports/r3_hplus, and all agree (6,553 rules, 2,729 added tests, 47 tests flagged, 35 narrowed, 4 of them without a flag, 16 removed, 60 of 60 stated)",
        "remark": "The row on the rules of the other 341 tasks and the added tests is new in the final text. Its counts come from rules.csv (rules of the tasks outside the 45 of reports/r3_fb3/reqmap_rules.csv), test_lists.csv, the four logs in fixes, removed_tests.csv and author_check/sheet.csv. The last cell of that row also gives the result of the check of a sample by the second rater, "
                  "from second_rater/result_groups.csv.",
    },
    "tab:models": {
        "name": "Models of the panel and of the conference study",
        "files": [
            ("configs/r3_panel.json", OUTSIDE),
        ],
        "function": "none, design values",
        "body": "typed from the configuration",
        "checked": "not audited value by value",
    },
    "tab:deviations": {
        "name": "Deviations of the runs with a computed change of a pass rate",
        "script": "several, see the entry",
        "files": [
            ("reports/r3_fb5/audit_sources_out.csv", PRINTED, "465 cells, 16 models, 462 panel cells, -0.16 and +0.47; 27 and 22 cells; 927 and 910 cells; 44.4% and 57.5%; 913 cells"),
            ("reports/r3_fb6/audit_sources_tables.csv", PRINTED, "518 programs; 33 cells; 8 of 100,302 programs"),
            ("reports/r3_fb3/protocol_c14_models.csv", PRINTED, "largest fall 0.83 and largest rise 4.56"),
            ("reports/r3_fb3/protocol_c15_summary.csv", PRINTED, "59.96%, 60.00% and 59.96%; +0.3 and +0.8; tau-b 1.00 and 0.985"),
            ("reports/r3_fb3/protocol_c15_rules.csv", PRINTED, "6 cells whose second reply ended at the output limit without text"),
            ("reports/r3/r3_config_summary.csv", PRINTED, "38.2% and 54.4%"),
            ("reports/r3/r3_sens_extract.csv", PRINTED, "455 and 85, 104 and 365 (column path-only_first_attempts, primary rule)"),
            ("reports/r3_fb3/protocol_c17_alternatives.csv", PRINTED, "at most 0.10 points; order of the 26 models unchanged"),
            ("reports/r3_fb3/regrade_idle_results.csv", PRINTED, "5 of 18,982 programs"),
            ("reports/r3_fb3/regrade_idle.md", PRINTED, "at most 0.05 points (0.052 in the report)"),
            ("reports/r3_fb5/audit_sources_r4.csv", PRINTED, "62 new and 2 published test files"),
            ("reports/r3_fb5/instrument_values.csv", PRINTED, "+0.4 points and the interval -0.8 to +1.6 (row c17_rerun_fin_diff)"),
            ("reports/r3_hplus/container.md", PRINTED, "49 of 76,130 programs; at most 0.31 points"),
            ("reports/r3_hplus/container_rates.csv", PRINTED, "0.26 points for a panel model"),
        ],
        "function": "none for the table as a whole; the values come from fb3_protocol.py, fb5_audit_sources.py: part_out and part_r4, fb6_audit_tables.py, r3_stats.py, r3_sens_extract.py, fb3_regrade_idle.py with fb3_regrade_idle_report.py, fb5_instrument.py, and hp_stats.py: container",
        "body": NOBODY,
        "checked": "for this record each count and each change of a pass rate in the table was compared with the file named for it, and all agree",
        "remark": "The table has no single output file. It collects values from the files above. The bound of 1.1 points for Gemma 3 12B is stored in no file. It follows from 22 cells of the 1,930 cells of one model and prompt. The rows are also rows of `tab:deviationsfull`, except the row on the grade in a container.",
    },
    "tab:analyses": {
        "name": "List of the analyses",
        "function": "none, a list",
        "body": "typed",
        "checked": "not audited value by value",
        "remark": "The family sizes are compared through reports/r3_fb5/audit_families.csv.",
    },
    "tab:correctness": {
        "name": "Correctness of the 26 models",
        "files": [
            ("reports/r3_fb5/audit_configs.csv", AUDIT),
            ("reports/r3/r3_config_summary.csv", AUDIT),
            ("reports/r3/r3_prompt_effect.csv", AUDIT),
            ("reports/r3_fb5/audit_prompt.csv", AUDIT),
            ("reports/r3/r3_reliability.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "r3_stats.py: main; fb5_audit_sources.py: part_core",
        "body": "generated by make_tables.py: correctness and pasted; a dagger was then added to two model names",
        "checked": "numerical audit",
    },
    "tab:ranks": {
        "name": "Ranking of the panel models",
        "files": [
            ("reports/r3_fb5/correctness_c1_first_place_ties.csv", AUDIT),
            ("reports/r3/r3_config_summary.csv", AUDIT),
            ("reports/r3_fb5/audit_configs.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_r5.csv", AUDIT),
            ("reports/r3_fb5/audit_hplus_rates.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_hplus.csv", AUDIT),
        ],
        "function": "r3_stats.py with r3_stats_extra.py; fb5_correctness.py (tie rule); audit_sources_r5.py: adjacent and hplus_per_model (the columns "
                    "Diff. to next, H+, Drop and Rank H+)",
        "body": "generated by make_tables.py: ranks; the header was then reworded, and a dagger was added to one model name. The first-place column was at first "
                "edited by hand to the tie rule, and the table code now writes these values from correctness_c1_first_place_ties.csv",
        "checked": "numerical audit",
        "remark": "The four columns Diff. to next, H+, Drop and Rank H+ were added last. The table code rounds them once from the unrounded values of audit_sources_r5.csv. "
                  "Drop is the difference to the grade on the hidden tests in the container, so Pass minus H+ can differ from it in the last digit.",
    },
    "tab:catresults": {
        "name": "Pass rate by category and size tier",
        "files": [
            ("reports/r3_fb5/audit_table13.csv", AUDIT),
        ],
        "function": "fb5_audit_sources.py: part_rq11",
        "body": "generated by make_tables.py: categories and pasted",
        "checked": "numerical audit",
        "remark": "The file audit_table13.csv keeps the table number of an earlier draft in its name.",
    },
    "tab:reliability": {
        "name": "Outcomes over five repetitions",
        "files": [
            ("reports/r3/r3_reliability.csv", AUDIT),
            ("reports/r3_fb5/audit_configs.csv", AUDIT),
            ("reports/r3_fb5/audit_r3_reliability.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "r3_stats.py: main; fb5_audit_sources.py: part_core, part_r3",
        "body": "generated by make_tables.py: reliability; the header was then edited by hand",
        "checked": "numerical audit",
    },
    "tab:budget": {
        "name": "Results from k of the five repetitions",
        "files": [
            ("reports/r3_fb5/stability_c12_summary.csv", AUDIT),
            ("reports/r3_fb3/stats_c19_budget.csv", AUDIT),
            ("reports/r3_fb3/stats_c21_components.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "fb3_stats.py with fb3_stats_c19.py and fb3_stats_c21.py; fb5_stability.py",
        "body": TYPED,
        "checked": "numerical audit",
    },
    "tab:bridge": {
        "name": "Conference run and rerun on the published tasks",
        "files": [
            ("reports/r3/r3_bridge_equivalence.csv", AUDIT),
            ("reports/r3/r3_bridge.csv", AUDIT),
            ("reports/r3_fb5/stability_c15_rows.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "r3_stats.py with r3_stats_extra.py; fb5_stability.py",
        "body": "generated by make_tables.py: bridge; two rows were then edited by hand",
        "checked": "numerical audit",
    },
    "tab:ceilingfloor": {
        "name": "Tasks at the ceiling and at the floor",
        "files": [
            ("reports/r3_fb5/audit_r4_ceiling.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "fb5_audit_sources.py: part_r4",
        "body": TYPED,
        "checked": "numerical audit",
    },
    "tab:itemvar": {
        "name": "Mean pass rate and mean item variance of the tasks by tier",
        "files": [
            ("reports/r3_itemvar/item_variance.csv", PRINTED),
        ],
        "function": "item_variance.py: main",
        "body": "typed from the output file; no script of the repository writes the body",
        "checked": "for this record the 15 printed values were compared with the file, and all equal the stored value rounded once",
        "remark": "The script reads reports/r3/r3_cells.csv (final program, standard prompt, 19 panel models).",
    },
    "tab:crossbench": {
        "name": "CodeAssay beside HumanEval+ and MBPP+",
        "files": [
            ("reports/r3/xb_models.csv", AUDIT),
            ("reports/r3_fb5/audit_configs.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "xb_stats.py: main",
        "body": "generated by make_tables.py: crossbench and pasted",
        "checked": "numerical audit",
    },
    "tab:sources": {
        "name": "Changes of the pass rate from a repeated run and from choices of the protocol",
        "script": "several, see the entry",
        "files": [
            ("reports/r3_fb5/stability_c12_summary.csv", PRINTED, "1.97 on average and at most 3.1 (row all, 1 against the other 4)"),
            ("reports/r3_fb5/stability_c14_summary.csv", PRINTED, "5.4 for one model under the secure prompt (the note of the row on the largest difference between two repetitions gives -5.38 against the mean of the other four)"),
            ("reports/r3_fb3/protocol_c15_summary.csv", PRINTED, "59.96% against 56.51%; other rules below 0.1 and at most 0.8"),
            ("reports/r3_fb5/audit_sources_rq11.csv", PRINTED, "1.2 to 5.1 for 18 models; 15.9 for Ministral 14B"),
            ("reports/r3_fb3/protocol_c7_groups.csv", PRINTED, "59.93% against 56.25%"),
            ("reports/r3_fb3/protocol_c7_rates.csv", PRINTED, "1.4 to 7.1"),
            ("reports/r3_hplus/hplus.md", PRINTED, "60.02% against 54.17%"),
            ("reports/r3_hplus/hplus_rates.csv", PRINTED, "3.4 to 10.1"),
            ("reports/r3_fb5/prompts_c7_summary.csv", PRINTED, "-0.06; -5.5 to +2.5"),
            ("reports/r3_fb7/extraction_rule_initial_pass.csv", PRINTED, "16.4 to 16.6 for Ministral 14B; -0.2 to 0.0 for Qwen3.6 35B"),
            ("reports/r3/r3_sens_extract.csv", PRINTED, "45.5% to 49.1% and 45.1% to 46.8%"),
            ("reports/r3/r3_config_summary.csv", PRINTED, "38.2%"),
            ("reports/r3_fb5/audit_sources_out.csv", PRINTED, "44.4%; -0.16 to +0.47"),
            ("reports/r3_fb3/protocol_c14_models.csv", PRINTED, "-0.83 and +4.56"),
        ],
        "function": "none for the table as a whole; the values come from fb5_stability.py, fb3_protocol.py, fb5_audit_sources.py: part_rq11 and part_out, hp_stats.py: hplus, fb5_prompts.py, fb7_extraction_rule.py, r3_sens_extract.py, and r3_stats.py",
        "body": NOBODY,
        "checked": "for this record each count and each change of a pass rate in the table was compared with the file named for it, and all agree",
        "remark": "The table has no single output file. It collects values from the files above. Its column Scope names the table or section of the article that reports each value.",
    },
    "fig:overview": {
        "name": "Overview of the evaluation and four properties of its result",
        "picture": "fig_overview4",
        "function": "make_figures.py: overview",
        "body": "drawing without data, at the width of one column (221 pt)",
        "checked": "no data",
    },
    "fig:construction": {
        "name": "Construction of the v2 tasks",
        "picture": "fig_construction",
        "files": [
            ("audit/v2/defect_log.csv", OUTSIDE),
            ("audit/v2/spec_register.csv", OUTSIDE),
            ("reports/v2/agreement.md", OUTSIDE),
        ],
        "function": "make_figures.py: construction",
        "body": "drawing; the counts in the boxes are typed in the figure code",
        "checked": "no data",
        "remark": "The counts in the boxes are not compared by a script.",
    },
    "fig:protocol": {
        "name": "Generation and grading of one task",
        "picture": "fig_protocol",
        "function": "make_figures.py: protocol",
        "body": "drawing without data",
        "checked": "no data",
    },
    "fig:prompt": {
        "name": "Difference between the two prompts",
        "picture": "fig_prompt_col",
        "data": "reports/r3/r3_prompt_effect.csv",
        "files": [
            ("reports/r3_fb6/figdata_prompt.csv", PLOTTED),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "make_figures.py: prompt_effect",
        "body": "drawn from reports/r3/r3_prompt_effect.csv",
        "checked": "caption, numerical audit",
    },
    "fig:stability": {
        "name": "Outcomes of the tasks over five repetitions",
        "picture": "fig_stability_col",
        "data": "reports/r3/r3_reliability.csv",
        "files": [
            ("reports/r3_fb6/figdata_stability.csv", PLOTTED),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "make_figures.py: stability",
        "body": "drawn from reports/r3/r3_reliability.csv",
        "checked": "caption, numerical audit",
    },
    "fig:difficulty": {
        "name": "Tasks by their mean pass rate",
        "picture": "fig_difficulty",
        "data": "reports/r3_fb5/fig8_difficulty_bins.csv",
        "files": [
            ("reports/r3_fb6/figdata_difficulty.csv", PLOTTED),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "make_figures.py: difficulty; fb5_instrument.py: fig8",
        "body": "drawn from reports/r3_fb5/fig8_difficulty_bins.csv",
        "checked": "caption, numerical audit",
        "remark": "The names fig8 and fig8_difficulty_bins.csv keep the figure number of an earlier text.",
    },
    "fig:crossbench": {
        "name": "CodeAssay against the two public benchmarks",
        "picture": "fig_crossbench",
        "data": "reports/r3/xb_models.csv",
        "files": [
            ("reports/r3_fb6/figdata_crossbench.csv", PLOTTED),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "make_figures.py: crossbench",
        "body": "drawn from reports/r3/xb_models.csv",
        "checked": "caption, numerical audit",
    },
    "tab:rating": {
        "name": "Ratings of the two raters",
        "files": [
            ("reports/v2/agreement.md", OUTSIDE),
        ],
        "function": "v2_kappa.py",
        "body": TYPED,
        "checked": "not audited value by value",
        "remark": "One section of agreement.md was written by hand and is kept by the script, so the file is not generated in full.",
    },
    "tab:mutsample": {
        "name": "Sample of 100 surviving mutants",
        "files": [
            ("reports/r3_fb3/mutant_sample/final_classes.json", OUTSIDE),
            ("reports/r3_fb3/mutation_sample_strata.csv", OUTSIDE),
        ],
        "function": "fb3_mutation.py (not a step of the chain)",
        "body": TYPED,
        "checked": "not audited value by value",
    },
    "tab:rule-example": {
        "name": "One audited task with two stated rules and an added test",
        "files": [
            ("reports/r3_fb5/audit_sources_r5.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
            ("reports/r3_hplus/rules.csv", PRINTED, "the two rule texts and the tests that check them (task069, rules 3 and 4)"),
            ("tasks/python/task069/task.yaml", PRINTED, "the title of the task"),
            ("tasks/python/task069/tests_public/test_solution.py", PRINTED, "the names of the two public tests and the token without a dot"),
            ("suites/hplus/task069/test_hplus.py", PRINTED, "the name of the added test and what it passes"),
        ],
        "function": "audit_sources_r5.py: example",
        "body": TYPED,
        "checked": "numerical audit; the rule texts, the test names and the token were compared with the named files when the entry was written",
    },
    "tab:departures": {
        "name": "Departures from the selection rule of the panel",
        "files": [
            ("reports/r3_fb3/DEPARTURES.md", OUTSIDE),
        ],
        "function": "none, a record of decisions",
        "body": "typed from the record",
        "checked": "not audited value by value",
    },
    "tab:rules": {
        "name": "Rules for the final program of a cell",
        "files": [
            ("reports/r3_fb6/audit_sources_tables.csv", AUDIT),
            ("reports/r3_fb3/protocol_c14_reissue_classes.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_out.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
            ("reports/r3_fb3/protocol_c15_rules.csv", OUTSIDE),
        ],
        "function": "fb6_audit_tables.py: main; fb3_protocol.py",
        "body": TYPED,
        "checked": "numerical audit",
        "remark": "fb6_audit_tables.py counts the cases again from the run records and compares them with the counts that fb3_protocol.py stored as text.",
    },
    "tab:deviationsfull": {
        "name": "All deviations of the runs",
        "script": "several, see the entry",
        "files": [
            ("reports/r3_fb5/audit_sources_out.csv", PRINTED, "7,889 of 142,871 calls; 58 cells; 465 cells, 16 models, 462 panel cells, -0.16 and +0.47; 27 and 22 cells; 927 and 910 cells; 44.4% and 57.5%; 913 cells"),
            ("reports/r3_fb6/audit_sources_tables.csv", PRINTED, "7,057 restart events; 518 programs; 33 cells; 8 of 100,302 programs"),
            ("reports/r3_fb3/protocol_c14_models.csv", PRINTED, "largest fall 0.83 and largest rise 4.56"),
            ("reports/r3_fb3/protocol_c15_summary.csv", PRINTED, "59.96%, 60.00% and 59.96%; +0.3 and +0.8; tau-b 1.00 and 0.985"),
            ("reports/r3_fb3/protocol_c15_rules.csv", PRINTED, "6 cells whose second reply ended at the output limit without text"),
            ("reports/r3/r3_config_summary.csv", PRINTED, "38.2% and 54.4%"),
            ("reports/r3/r3_sens_extract.csv", PRINTED, "455 and 85, 104 and 365 (column path-only_first_attempts, primary rule)"),
            ("reports/r3_fb3/protocol_c17_alternatives.csv", PRINTED, "at most 0.10 points; order of the 26 models unchanged"),
            ("reports/r3_fb3/regrade_idle_results.csv", PRINTED, "5 of 18,982 programs"),
            ("reports/r3_fb3/regrade_idle.md", PRINTED, "at most 0.05 points (0.052 in the report)"),
            ("reports/r3_fb5/audit_sources_r4.csv", PRINTED, "62 new and 2 published test files"),
            ("reports/r3_fb5/instrument_values.csv", PRINTED, "+0.4 points and the interval -0.8 to +1.6 (row c17_rerun_fin_diff)"),
            ("reports/r3_fb3/protocol_c14_reissue_classes.csv", PRINTED, "85 events, 70 with an empty body; 318 restarts not logged, 98 events with nothing discarded, 7,978 starts discarded"),
            ("reports/r3/r3_cells.csv", PRINTED, "the 58 cells without a program all belong to one model"),
            ("reports/r3_fb3/protocol_c16_publiccheck.csv", PRINTED, "740 of 34,533 failed checks; 18 of them"),
            ("reports/r3_hplus/container.md", PRINTED, "at most 0.31 points"),
            ("reports/r3_fb3/protocol_c13_tasks.csv", PRINTED, "45 tasks"),
            ("reports/r3_fb3/protocol_c13_programs_without_call.csv", PRINTED, "the 19 programs that leave 4,256 of 4,275"),
            ("reports/r3_fb3/protocol.md", PRINTED, "4,256 of 4,275 final programs (section 3 of the report)"),
            ("configs/r3_panel.json", PRINTED, "three models with a cap on parallel calls (max_jobs)"),
        ],
        "function": "none for the table as a whole; the values come from fb3_protocol.py, fb5_audit_sources.py: part_out and part_r4, fb6_audit_tables.py, r3_stats.py, r3_sens_extract.py, fb3_regrade_idle.py with fb3_regrade_idle_report.py, fb5_instrument.py, and hp_stats.py: container",
        "body": NOBODY,
        "checked": "for this record each count and each change of a pass rate in the table was compared with the file named for it, and all agree, with the two exceptions of the remark",
        "remark": "The table has no single output file. It collects values from the files above. Two values were not found in an output file. The bound of 1.1 points for Gemma 3 12B follows from 22 cells of 1,930. The time of the rule for a first reply at the output limit (seven hours into the runs) was not found in an output file.",
    },
    "tab:runrecord": {
        "name": "Record of the primary runs",
        "files": [
            ("reports/r3_fb6/audit_sources_tables.csv", AUDIT),
            ("reports/r3/r3_runs.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_out.csv", AUDIT),
            ("reports/r3_stats.md", OUTSIDE),
        ],
        "function": "fb6_audit_tables.py: main; r3_stats.py: main",
        "body": TYPED,
        "checked": "numerical audit",
        "remark": "The cost is the sum over the calls. The sum of the per-run column of r3_runs.csv, which holds four decimals per run, is 0.0003 higher.",
    },
    "tab:chronology": {
        "name": "Chronology of the main claims",
        "script": "several, see the entry",
        "files": [(f"reports/{f}", OUTSIDE) for f in (
            "r3_stats.md", "r3_fb5/NUMBERS_correctness.md", "r3_fb3/stats_c19_summary.csv", "r3_fb5/audit_sources_q2.csv", "r3_sens_extract.md",
            "r3_fb5/prompts_c8_limits.csv", "r3_fb7/SPEC_extraction_rule.md", "r3_fb5/NUMBERS_prompts_stability.md", "r3_fb3/stats_c21_run_term.csv",
            "r3_fb5/NUMBERS_budget.md", "r3/r3_bridge.csv", "r3_itemvar/item_variance.csv", "xb_stats.md", "r3_fb3/stats_c22_counts.csv",
            "r3_fb5/SPEC_instrument.md", "r3_fb3/reqmap.md", "r3_fb3/protocol.md", "r3_hplus/SPEC.md", "r3_hplus/hplus.md", "r3_hplus/container.md",
            "r3_fb6/TABLES_AND_FIGURES.md")],
        "function": "none for the table as a whole; each value restates a value of the article and has the source that the claims file names for that value",
        "body": NOBODY,
        "checked": "numerical audit",
        "remark": "The table restates values of the article. The files listed first are the files that its last column names. Each of them exists. A file among them "
                  "has the role `source of the audit` only where the audit reads it for a value of this table. The stages and the times of the decisions are "
                  "statements of the authors and are not compared by a script.",
    },
    "tab:toolacc": {
        "name": "Programs that each analysis tool analyzed",
        "files": [
            ("reports/r3_fb5/tool_table.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "fb5_tools.py: report (the measurements are not run again)",
        "body": TYPED,
        "checked": "numerical audit",
    },
    "tab:extract": {
        "name": "Two models with path-only replies",
        "files": [
            ("reports/r3_fb5/audit_q2_treatments.csv", AUDIT),
            ("reports/r3_fb5/prompts_c8_limits.csv", AUDIT),
            ("reports/r3/r3_sens_extract.csv", AUDIT),
            ("reports/r3/r3_prompt_effect.csv", AUDIT),
            ("reports/r3_fb5/audit_prompt.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "fb5_audit_sources.py: part_q2; r3_sens_extract.py; fb5_prompts.py",
        "body": TYPED,
        "checked": "numerical audit",
    },
    "tab:versions": {
        "name": "Software versions",
        "files": [
            ("reports/r3_fb5/tool_versions.csv", OUTSIDE),
            ("requirements-r3.txt", OUTSIDE),
            ("requirements-xb.txt", OUTSIDE),
        ],
        "function": "fb5_tools.py: versions (four tools); pip freeze for the other rows",
        "body": TYPED,
        "checked": "not audited value by value; for this record the eleven rows were compared with the three files, and all agree",
        "remark": "The Python version of the public benchmark runs stands in the first lines of requirements-xb.txt.",
    },
    "tab:format": {
        "name": "Format of the replies by model",
        "files": [
            ("reports/r3_fb5/audit_out_format.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "fb5_audit_sources.py: part_out",
        "body": "generated once by a script that is not kept, and pasted",
        "checked": "numerical audit",
    },
    "tab:limit": {
        "name": "Replies at the output limit by model",
        "files": [
            ("reports/r3_fb5/audit_out_limit.csv", AUDIT),
            ("reports/r3/r3_runs.csv", AUDIT),
        ],
        "function": "fb5_audit_sources.py: part_out",
        "body": "generated once by a script that is not kept, and pasted",
        "checked": "numerical audit",
    },
    "tab:modelids": {
        "name": "Model identifiers",
        "files": [
            ("configs/r3_panel.json", OUTSIDE),
        ],
        "function": "none, design values",
        "body": "typed from the configuration",
        "checked": "not audited value by value",
    },
    "tab:permodel": {
        "name": "Code measures by model",
        "files": [
            ("reports/r3_fb5/quality_models_common.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "fb5_quality.py: main",
        "body": TYPED,
        "checked": "numerical audit",
    },
    "tab:container-reasons": {
        "name": "Reasons for the container differences",
        "files": [
            ("reports/r3_hplus/container_reasons.csv", PRINTED),
            ("reports/r3_hplus/container_reasons.md", PRINTED),
            ("reports/r3_hplus/container_differences.csv", PRINTED),
        ],
        "function": "none, the reasons were assigned by reading and repeated runs; hp_stats.py: container writes the list of the 52 programs",
        "body": "typed from the record",
        "checked": "for this record the 14 printed counts were compared with a count of the rows of container_reasons.csv by reason group, and all agree (52 programs, 10 tasks)",
        "remark": "container_reasons.csv holds one row per program with its reason group and the evidence. container_reasons.md holds the same table by reason group.",
    },
    "tab:hplus-models": {
        "name": "Pass rates in the container and under the strengthened hidden suite",
        "files": [
            ("reports/r3_hplus/hplus_rates.csv", PRINTED),
        ],
        "function": "hp_stats.py: hplus",
        "body": "typed from the output file; no script of the repository writes the body",
        "checked": "for this record the 208 printed values were compared with the file, and all agree",
        "remark": "The file holds two decimals and the table one. Each stored value is a share of 1,930, 925 or 1,005 cells, so the count behind it can be recovered. All 208 printed values equal that share rounded once. For 15 of them a second rounding of the stored two-decimal value would give another digit. The script needs the results of the container runs (hp_container_grade.py, with Docker).",
    },
    "fig:categories": {
        "name": "Pass rate by model and category",
        "picture": "fig_categories",
        "data": "reports/r3/r3_cells.csv",
        "files": [
            ("reports/r3_fb6/figdata_categories.csv", PLOTTED),
            ("reports/r3_fb5/audit_sources_rq11.csv", AUDIT),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "make_figures.py: categories",
        "body": "drawn from reports/r3/r3_cells.csv",
        "checked": "caption, numerical audit",
    },
    "fig:bridge": {
        "name": "Conference run and rerun",
        "picture": "fig_bridge",
        "data": "reports/r3/r3_bridge.csv",
        "files": [
            ("reports/r3_fb6/figdata_bridge.csv", PLOTTED),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "make_figures.py: bridge",
        "body": "drawn from reports/r3/r3_bridge.csv",
        "checked": "caption, numerical audit",
    },
    "fig:v1v2": {
        "name": "Pass rate on the v1 and the v2 tasks",
        "picture": "fig_v1_v2_col",
        "data": "reports/r3/r3_config_summary.csv",
        "files": [
            ("reports/r3_fb6/figdata_v1v2.csv", PLOTTED),
            ("reports/r3_fb5/audit_sources_core.csv", AUDIT),
        ],
        "function": "make_figures.py: v1_v2",
        "body": "drawn from reports/r3/r3_config_summary.csv",
        "checked": "caption, numerical audit",
    },
}
# output files that no step of the chain writes: stored results of steps that are not run again, and records kept by hand
STORED = {
    "tasks/categories.json": "task list",
    "tasks/categories_v2.json": "task list",
    "reports/r3_fb3/mutation_scores.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/mutation_sample_check40.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/reading_c8_check40.csv": "fb3_reading_c8.py (not a step of the chain)",
    "reports/r3_fb3/reqmap_check.csv": "fb3_reqmap.py (not a step of the chain)",
    "reports/v2/agreement.md": "v2_kappa.py (not a step of the chain; one section kept by hand)",
    "reports/r3_hplus/rules.csv": "hp_rules_exec.py (not a step of the chain)",
    "reports/r3_hplus/test_lists.csv": "hp_lists.py (not a step of the chain)",
    "reports/r3_hplus/fixes/F1.csv": "log of the narrowed and removed tests, written by no script",
    "reports/r3_hplus/fixes/F2.csv": "log of the narrowed and removed tests, written by no script",
    "reports/r3_hplus/fixes/F3.csv": "log of the narrowed and removed tests, written by no script",
    "reports/r3_hplus/fixes/G1.csv": "log of the narrowed and removed tests, written by no script",
    "reports/r3_hplus/removed_tests.csv": "hp_lists.py removed (not a step of the chain)",
    "reports/r3_hplus/author_check/sheet.csv": "sheet drawn by hp_lists.py sheet (not a step of the chain), verdicts filled in by an author",
    "configs/r3_panel.json": "configuration of the runs",
    "reports/r3_fb3/regrade_idle_results.csv": "fb3_regrade_idle.py (not a step of the chain, grades stored programs again)",
    "audit/v2/defect_log.csv": "construction record, kept by hand",
    "audit/v2/spec_register.csv": "construction record, kept by hand",
    "reports/r3_fb3/mutant_sample/final_classes.json": "classification of the 100 sampled mutants, a record kept by hand",
    "reports/r3_fb3/mutation_sample_strata.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/DEPARTURES.md": "record of decisions, kept by hand",
    "reports/r3_fb5/tool_versions.csv": "fb5_tools.py (measurement, not a step of the chain)",
    "requirements-r3.txt": "pip freeze of the environment of the runs",
    "requirements-xb.txt": "pip freeze of the environment of the public benchmarks",
    "reports/r3_hplus/container_reasons.csv": "record of the reading and the repeated runs of the 52 programs, written by no script",
    "reports/r3_hplus/container_reasons.md": "record of the reading and the repeated runs of the 52 programs, written by no script",
    # sources that the claims file of the audit names and that no step of the chain writes
    "reports/r3_fb3/mutation_sample_check40_key.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/mutation_string_position.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/mutation_version_facts.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/mutation_import_check.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/pubfail_classes.csv": "classification of the 80 sampled tests, a record kept by hand",
    "reports/r3_fb3/reading_c8_strings.csv": "fb3_reading_c8.py (not a step of the chain)",
    "reports/r3_fb3/reqmap_rules.csv": "fb3_reqmap_exec.py (not a step of the chain)",
    "reports/r3_fb3/pilot_repeat.csv": "fb3_pilot_repeat.py (not a step of the chain)",
    "reports/r3_fb5/excerpt_rerun_counts.csv": "fb5_excerpt_rerun.py (not a step of the chain, runs stored programs again)",
    "reports/leakage_similarity.csv": "scripts/leakage_check.py (not a step of the chain)",
    "reports/v2/leakage_similarity_v2.csv": "v2_leakage.py (not a step of the chain)",
    "reports/v2/second_rater_ratings.csv": "fb6_second_rater_table.py --export (not a step of the chain), from the workbook that the second rater returned",
    # files that the two tables added last name
    "tasks/python/task069/task.yaml": "task file",
    "tasks/python/task069/tests_public/test_solution.py": "task file",
    "suites/hplus/task069/test_hplus.py": "added tests of the strengthened hidden suite",
    "reports/r3_fb7/SPEC_extraction_rule.md": "specification of a step, written by hand",
    "reports/r3_hplus/SPEC.md": "specification of the two sensitivity analyses, written by hand",
    "reports/r3_hplus/second_rater/result_groups.csv": "hp_second_rater_analysis.py (not a step of the chain), from the sheet that the second rater returned, "
                                                       "which is not part of the repository",
}
# The two files that this script writes. An entry may name one of them, as the table of the main claims does. In a
# record run of the chain the record does not hold them yet when this step runs, and a check run has deleted them
# before. So their writer is this step by rule, and they are not tested for existence before they are written.
OWN = ("reports/r3_fb6/tables_and_figures.csv", "reports/r3_fb6/TABLES_AND_FIGURES.md")
OWN_STEP = "link_record"
GENERATED = {"tab:correctness": "tab_correctness.tex", "tab:ranks": "tab_ranks.tex", "tab:catresults": "tab_categories.tex", "tab:reliability": "tab_reliability.tex",
             "tab:bridge": "tab_bridge.tex", "tab:crossbench": "tab_crossbench.tex"}
FIGDATA = {"fig:categories": "categories", "fig:prompt": "prompt", "fig:stability": "stability", "fig:bridge": "bridge", "fig:difficulty": "difficulty",
           "fig:v1v2": "v1v2", "fig:crossbench": "crossbench"}
FLOAT = re.compile(r"\\begin\{(table\*?|figure\*?|apptable)\}")


def read(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def source(path: Path) -> str:
    return unwrap(strip_comments(path.read_text(encoding="utf-8")), "rev")


def labels_in_order(tex: str, name: str) -> list[tuple[str, str, str]]:
    """(label, kind, number) of every table and figure of one source, numbered as LaTeX numbers them.

    The floats are counted in their order. A prefix that the source sets for the numbers
    (`\\renewcommand{\\thetable}{S\\arabic{table}}`) is put before the number."""
    for word in ("\\begin{appendices}", "\\appendix", "\\setcounter{table}", "\\setcounter{figure}"):
        if word in tex:
            raise SystemExit(f"fb6_link_record.py: the {name} holds {word}. The numbers of its tables and figures are not read by this script. Nothing was written.")
    prefix = {}
    for kind in ("table", "figure"):
        m = re.search(r"\\renewcommand\{\\the" + kind + r"\}\{([A-Za-z]*)\\arabic\{" + kind + r"\}\}", tex)
        prefix[kind] = m.group(1) if m else ""
    out, count = [], {"table": 0, "figure": 0}
    for m in FLOAT.finditer(tex):
        env = m.group(1)
        body = tex[m.start():tex.find("\\end{" + env + "}", m.start())]
        if "\\caption" not in body:
            continue
        kind = "figure" if env.startswith("figure") else "table"
        count[kind] += 1
        lab = re.search(r"\\label\{([^}]*)\}", body)
        if not lab:
            raise SystemExit(f"fb6_link_record.py: {kind} {count[kind]} of the {name} has a caption and no label. Nothing was written.")
        out.append((lab.group(1), kind, f"{kind.capitalize()} {prefix[kind]}{count[kind]}"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manuscript", required=True, type=Path, help="LaTeX source of the article")
    ap.add_argument("--supplement", required=True, type=Path, help="LaTeX source of the online supplement")
    ap.add_argument("--tables", required=True, type=Path, help="folder with the table bodies written by make_tables.py")
    a = ap.parse_args()
    need = [FB5 / "audit_claims.csv", FB6 / "chain_outputs.csv", FB6 / "figure_check_summary.csv", a.manuscript, a.supplement] \
        + [a.tables / f for f in GENERATED.values()] + [FB6 / f"figdata_{s}.csv" for s in FIGDATA.values()]
    missing = [str(p) for p in need if not p.is_file()]
    if missing:
        raise SystemExit("fb6_link_record.py: input files are missing, nothing was written: " + ", ".join(missing))

    texts = {"article": source(a.manuscript), "supplement": source(a.supplement)}
    order = [(lab, kind, number, doc) for doc, tex in texts.items() for lab, kind, number in labels_in_order(tex, doc)]
    in_tex = [lab for lab, _k, _n, _d in order]
    problems = [f"label {x} of the text has no entry" for x in in_tex if x not in ENTRIES] + [f"entry {x} is not a label of the text" for x in ENTRIES if x not in in_tex] \
        + [f"label {x} stands in both sources" for x in sorted(set(in_tex)) if in_tex.count(x) > 1]

    writer_step = defaultdict(list)
    for r in read(FB6 / "chain_outputs.csv"):
        if r["step"] not in writer_step[r["file"]]:
            writer_step[r["file"]].append(r["step"])
    step_cmd = {name: (cmd, needs) for name, cmd, needs, _what in STEPS}
    figsum = defaultdict(list)
    for r in read(FB6 / "figure_check_summary.csv"):
        figsum[r["figure"]].append(r)

    def written_by(f: str) -> tuple[str, str, str]:
        """(script or origin, step of the chain, data the step needs)"""
        if f in OWN:
            return step_cmd[OWN_STEP][0].split(" ")[0], OWN_STEP, step_cmd[OWN_STEP][1]
        steps = [s for s in writer_step.get(f, []) if s in step_cmd]
        if steps:
            if f in STORED:
                problems.append(f"{f} is written by the step {steps[0]} and also has a row in STORED")
            return "; ".join(dict.fromkeys(step_cmd[s][0].split(" ")[0] for s in steps)), "; ".join(steps), "; ".join(sorted({step_cmd[s][1] for s in steps}))
        if f in STORED:
            return STORED[f], "", ""
        problems.append(f"no writer is known for {f}")
        return "", "", ""

    squeezed = {doc: re.sub(r"\s+", " ", tex) for doc, tex in texts.items()}
    # from the claims file: the files that the compared claims of a label name, and where the compared values stand
    named, places = defaultdict(set), defaultdict(set)
    for c in read(FB5 / "audit_claims.csv"):
        if c["rule"] != "none":
            named[c["scope"]].update(x for x in (c["source_file"], c["check_file"]) if x)
            places[c["scope"]].add(c["locator_type"])
    from_claims = added = 0
    rows, entries = [], []
    for label, kind, number, doc in order:
        if label not in ENTRIES:
            continue
        e = ENTRIES[label]
        files = [(f[0], f[1], f[2] if len(f) > 2 else "") for f in e.get("files", [])]
        for f, role, _p in files:
            if role == AUDIT and f not in named[label]:
                problems.append(f"{label}: the entry gives {f} the role {AUDIT}, and the claims file does not name it for this label")
        from_claims += sum(1 for f, role, _p in files if role != AUDIT and f in named[label])
        extra = sorted(named[label] - {f for f, _r, _p in files})
        added += len(extra)
        files = [(f, AUDIT if f in named[label] else role, printed) for f, role, printed in files] + [(f, AUDIT, "") for f in extra]
        # the line Checked: the first words say whether the audit compares values of the table or figure
        audit_words = "" if not places[label] else "numerical audit" if "table" in places[label] else "caption, numerical audit"
        by_hand = e["checked"]
        for words in ("caption, numerical audit", "numerical audit", "not audited value by value"):
            if by_hand == words or by_hand.startswith(words + "; "):
                if words != "not audited value by value" and not audit_words:
                    problems.append(f"{label}: the entry says `{words}`, and the claims file holds no compared value for this label")
                by_hand = by_hand[len(words):].lstrip("; ")
                break
        check = "; ".join(x for x in (audit_words, by_hand) if x) if audit_words else e["checked"]
        if label in GENERATED:
            gen = [ln.strip() for ln in (a.tables / GENERATED[label]).read_text(encoding="utf-8").splitlines() if ln.strip().endswith("\\\\")]
            same = sum(re.sub(r"\s+", " ", ln) in squeezed[doc] for ln in gen)
            check += f"; generated body, {same} of {len(gen)} rows stand in the final source as generated"
        if label in FIGDATA:
            fs, data = figsum[label], f"reports/r3_fb6/figdata_{FIGDATA[label]}.csv"
            if not fs:
                problems.append(f"{label}: figure_check_summary.csv holds no row")
                continue
            if (data, PLOTTED) not in [(f, role) for f, role, _p in files]:
                problems.append(f"{label}: the entry does not list {data} with the role {PLOTTED}")
            check += f"; plotted values, {fs[0]['plotted_values']} in figdata_{FIGDATA[label]}.csv, " + \
                "; ".join(f"{r['comparisons']} comparisons with {'an' if r['kind_of_comparison'][0] in 'aeiou' else 'a'} {r['kind_of_comparison']}, {r['equal']} equal" for r in fs) + \
                " (stored result of fb6_figure_check.py)"
        for f, _role, _p in files:
            if f not in OWN and not (ROOT / f).exists():
                problems.append(f"{label}: {f} does not exist")
        listed = [(f, role, printed) + written_by(f) for f, role, printed in files]
        if not listed:
            rows.append([label, number, doc, kind, e["name"], "", "", "", "", "", "", e["function"], e["body"], check, e.get("remark", "")])
        for f, role, printed, script, step, needs in listed:
            rows.append([label, number, doc, kind, e["name"], f, role, printed, script, step, needs, e["function"], e["body"], check, e.get("remark", "")])
        entries.append((label, kind, number, doc, e, check, listed))

    if problems:
        raise SystemExit("fb6_link_record.py: nothing was written:\n  " + "\n  ".join(sorted(set(problems))))

    head = ["label", "number", "document", "kind", "short_name", "output_file", "role_of_the_file", "printed_values_from_it",
            "written_by", "step_of_the_chain", "data_the_step_needs", "function_that_computes_the_values", "body", "how_checked", "remark"]
    with open(FB6 / "tables_and_figures.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)

    n = {(doc, kind): sum(1 for _l, k, _n, d in order if (d, k) == (doc, kind)) for doc in texts for kind in ("table", "figure")}
    first = {kind: next((num.split(" ")[1] for _l, k, num, d in order if (d, k) == ("supplement", kind)), "") for kind in ("table", "figure")}
    s_numbers = ", numbered " + re.sub(r"\d+$", "", first["table"]) + "1, " + re.sub(r"\d+$", "", first["table"]) + "2, and so on" if re.sub(r"\d+$", "", first["table"]) else ""
    L = ["# Tables and figures of the article and the files behind them", "",
         "This record covers the final text of the article and its online supplement. It is written by `scripts/ext/fb6_link_record.py` from entries that are kept "
         "by hand in the script. The same content, one row per label and output file, is in `tables_and_figures.csv`.", "",
         "## Scope", "",
         f"Every table and figure of the article and of its online supplement, {len(order)} in all. The article has {n[('article', 'table')]} tables and "
         f"{n[('article', 'figure')]} figures. The supplement has {n[('supplement', 'table')]} tables and {n[('supplement', 'figure')]} figures{s_numbers}. "
         "A table or figure is named by its LaTeX label, which stays the same when numbers shift. The number is the one in the compiled text.", "",
         "## How to read the entries", "",
         "| Item | Content |", "|---|---|",
         "| Output files | Machine-readable files with the stored values, or the record that holds them. |",
         "| Role | `source of the audit` means that the numerical audit compares printed values of the table or figure with this file. The role is read from the claims file "
         "(`reports/r3_fb5/audit_claims.csv`). `plotted values` is the file with the values handed to the drawing calls. `source outside the audit` is a file that the audit "
         "does not read for this table or figure. `source of the printed values` marks a file of a table that is new in the final text and that the audit does not read for "
         "this table. Its values were compared with the file when the entry was written. |",
         "| Printed values from it | Only for a table that collects values from several files. The values of the table that come from the file. |",
         "| Written by | Script that writes the file, with the step of the analysis chain (`CHAIN.md`) and the data the step needs. The data are tracked files only, "
         "the run records, or the stored programs as well. A script that is not a step of the chain has no step. |",
         "| Function | Script and function that compute the values. |",
         "| Body | How the body of the table came into the source. It was generated by the table code and pasted, generated and then edited by hand, or typed from the output file. |",
         "| Checked | What compares the printed values with the output files. `numerical audit` means that the claims file holds values of the table or figure that are "
         "compared with a source. `caption, numerical audit` means that all of these values stand in the caption. The counts of the numerical audit belong to a run of the "
         "audit on a given text. They are in `reports/r3_fb5/AUDIT.md` and `reports/r3_fb5/audit_result.csv` and are not repeated here. |", ""]

    def overview(e: dict, kind: str, label: str, listed: list) -> str:
        if kind == "figure":
            return f"picture `{e['picture']}`; " + (f"data `{e['data']}`; plotted values `reports/r3_fb6/figdata_{FIGDATA[label]}.csv`" if label in FIGDATA else "no data file")
        fs = [x[0] for x in listed]
        if not fs:
            return "none"
        return ", ".join(f"`{f}`" for f in (fs if len(fs) <= 5 else fs[:4])) + (f", and {len(fs) - 4} more in the entry" if len(fs) > 5 else "")

    for doc in texts:
        L += [f"## Overview of the {doc}", "", "| Number | Label | Content | Script | Output files |", "|---|---|---|---|---|"]
        for kind in ("table", "figure"):
            L += [f"| {number} | `{label}` | {e['name']} | {e.get('script', e['function'])} | {overview(e, kind, label, listed)} |"
                  for label, k, number, d, e, _check, listed in entries if (d, k) == (doc, kind)]
        L.append("")
    for doc in texts:
        for kind in ("table", "figure"):
            L += [f"## {kind.capitalize()}s of the {doc}", ""]
            for label, k, number, d, e, check, listed in entries:
                if (d, k) != (doc, kind):
                    continue
                L += [f"### `{label}`, {number}: {e['name']}", ""]
                if listed and any(x[2] for x in listed):
                    L += ["| Output file | Role | Printed values from it | Written by | Step | Needs |", "|---|---|---|---|---|---|"]
                    L += [f"| `{f}` | {role} | {printed} | {script} | {step} | {needs} |" for f, role, printed, script, step, needs in listed]
                    L.append("")
                elif listed:
                    L += ["| Output file | Role | Written by | Step | Needs |", "|---|---|---|---|---|"]
                    L += [f"| `{f}` | {role} | {script} | {step} | {needs} |" for f, role, _printed, script, step, needs in listed]
                    L.append("")
                else:
                    L += ["No output file.", ""]
                if kind == "figure":
                    L.append(f"- Figure file: `{e['picture']}` (PDF and PNG), written by `make_figures.py --out <folder>`")
                L += [f"- Function: {e['function']}", f"- Body: {e['body']}", f"- Checked: {check}"]
                if e.get("remark"):
                    L.append(f"- Remark: {e['remark']}")
                L.append("")
    none = [label for doc in texts for kind in ("table", "figure") for label, k, _n, d, _e, _c, listed in entries if (d, k) == (doc, kind) and not listed]
    L += ["## Values printed in the text alone", "",
          "Values that stand in a sentence and in no table are listed in the claims file of the numerical audit (`reports/r3_fb5/audit_claims.csv`), with the section "
          "or the part of the supplement they stand in. Their counts depend on the text that is audited. They are in `reports/r3_fb5/AUDIT.md` and are not repeated here.", "",
          "## Tables and figures without a machine-readable source", "",
          ", ".join(f"`{x}`" for x in none) + ". They hold no computed value (drawings, a list of the analyses)." if none else "None.", "",
          "The counts in the boxes of `fig:construction` are typed in the figure code and are not compared by a script. `tab:departures`, `tab:models` and `tab:modelids` "
          "hold design values and decisions, with the record or configuration file named above. The reasons of `tab:container-reasons` were assigned by reading and "
          "repeated runs, and `container_reasons.csv` is their record.", "",
          "`tab:deviations`, `tab:deviationsfull` and `tab:sources` have no output file of their own. Each collects values from the files named in its entry. Two of their "
          "values were not found in an output file. The bound of 1.1 points for Gemma 3 12B follows from 22 cells of 1,930. The time of the rule for a first reply at the "
          "output limit (seven hours into the runs) stands in the text and in the caption of `tab:rules` only.", "",
          "## How this record was produced and checked", "",
          f"The labels are read from the two LaTeX sources in the order of the floats, each time the script runs, and numbered as LaTeX numbers them. All {len(order)} "
          "numbers were compared with the captions of the two compiled files. The script stops if a label of the text has no entry, if an entry has no label in the text, "
          "or if a named file does not exist.", "",
          "The entries of the 36 tables and figures that the earlier text already had come from the earlier form of this record. That form was written from the claims "
          "file of the numerical audit, from the record of the analysis chain (`chain_outputs.csv`) and from the step list of `scripts/ext/fb6_run_chain.py`. When the "
          "entries were written for the final text, their rows were compared again with these three sources, and all agreed. The bodies of 25 of the 26 tables are the "
          "same in the final text as in the earlier text. `tab:assess` has one new row and one reworded cell. Nine figures include the same file as before, and Figure 1 "
          "includes a new file.", "",
          "The six entries that are new in the final text (`tab:deviations`, `tab:itemvar`, `tab:sources`, `tab:deviationsfull`, `tab:container-reasons`, "
          "`tab:hplus-models`) were written by reading the scripts and the output files. The printed values were compared with the named files once, when the entries "
          "were written.", "",
          "Two tables of the supplement were added after that (`tab:rule-example`, `tab:chronology`), and `tab:ranks` got four more columns from "
          "`reports/r3_fb5/audit_sources_r5.csv`. A dagger was added to two model names in `tab:correctness` and to one in `tab:ranks`. The values of the two new "
          "tables and of the four columns are compared by the numerical audit. The rule texts and the test names of `tab:rule-example` were compared with the "
          "rule list and the test files when its entry was written. One cell of `tab:assess` got the result of the check of a sample by the second rater.", "",
          "Every file named in this record exists in the repository. The step that writes a file is read from the record of the analysis chain, each time the script "
          "runs. A file that no step writes has the script or the origin named in its row.", "",
          "The six table bodies that `make_tables.py` writes are compared row by row with the final source of the article, each time the script runs. The counts of the "
          "plotted values and of their comparisons are read from the stored result of `fb6_figure_check.py`.", "",
          "The ten figure files were written again by `make_figures.py` and compared with the files that the article and the supplement include. `fig_overview4` and "
          "`fig_protocol` have the same bytes as PDF files. The other eight PDF files differ from the included files only in a creation time that the included files "
          "hold, and for `fig_construction` also in the time stamp of two embedded font subsets. Rendered at 150 dots per inch, none of the ten figures shows a "
          "differing pixel. The seven files of plotted values that the script writes with `--data` equal the stored `figdata_*.csv` files.", "",
          "The role `source of the audit` and the words `numerical audit` in the line Checked are read from the claims file of the audit, each time the script runs. "
          "A file that the claims file names for a label and that the entry does not list is added to the entry. The claims file was written again for the final text, "
          "and it now names sources for tables that the earlier form of this record listed as not audited.", "",
          "The short names, the other roles, the functions, the remarks and the description of the table bodies are not read from a file. They are kept by hand in the "
          "script. They were carried over from the earlier form of this record or written for this one. Who typed a table body from its output file is not recorded.", ""]
    (FB6 / "TABLES_AND_FIGURES.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote tables_and_figures.csv ({len(rows)} rows) and TABLES_AND_FIGURES.md: {len(order)} tables and figures, "
          f"{n[('article', 'table')]} tables and {n[('article', 'figure')]} figures in the article, "
          f"{n[('supplement', 'table')]} tables and {n[('supplement', 'figure')]} figures in the supplement")

    print(f"read from the claims file: the role `{AUDIT}` of {from_claims} files that the entries list with another role, and {added} files that the entries do not list")
    return 0


if __name__ == "__main__":
    sys.exit(main())
