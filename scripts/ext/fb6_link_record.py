#!/usr/bin/env python3
"""Record that links every table and figure of the article to its output files and scripts.

One entry per table and per figure, named by its LaTeX label and a short name. Numbers of tables and figures
can shift, so the label is the key. The number in the checked source is given beside it.

What is read from files, and what is kept by hand
  from reports/r3_fb5/audit_claims.csv   for each label: the output files that the numerical audit compares its
                                         printed values with, as first or second source, and the number of
                                         printed values compared with each
  from reports/r3_fb5/audit_result.csv   for each label: the number of compared values that agree
  from reports/r3_fb6/chain_outputs.csv  for each output file: the step of the analysis chain that writes it
  from scripts/ext/fb6_run_chain.py      for each step: its command and the data it needs
  from reports/r3_fb6/figure_check_summary.csv   for Figures 4 to 10: plotted values and comparisons
  from the LaTeX source                  the labels of all tables and figures, in order, with their numbers
  from the generated table bodies        for the six bodies that `make_tables.py` writes: the number of rows
                                         that stand in the LaTeX source as generated
  kept by hand (ENTRIES below)           the short name, the function that computes the values, how the body
                                         of the table came into the source, the sources of a table that the
                                         audit does not cover, and remarks
  kept by hand (STORED below)            the script behind an output file that no step of the chain writes
                                         (results of steps that are not run again, classified samples)

The script stops with exit code 1 if the labels of the LaTeX source and of ENTRIES differ, if an output file of
a claim has no known writer, or if a file named here does not exist.

Reads   see above
Writes  reports/r3_fb6/tables_and_figures.csv   one row per label and output file
        reports/r3_fb6/TABLES_AND_FIGURES.md    the same content for reading

It was written after the results of the study were known.

    .venv/bin/python scripts/ext/fb6_link_record.py --manuscript <LaTeX source> --tables <folder with tab_*.tex>
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb5_audit import strip_comments, unwrap  # noqa: E402
from fb6_run_chain import STEPS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FB5, FB6 = ROOT / "reports" / "r3_fb5", ROOT / "reports" / "r3_fb6"

# label: (short name, part, function that computes the values, body of the table or drawing, sources outside the audit, remark)
TYPED = "typed from the output file"
ENTRIES = {
    "fig:overview": ("Overview of the study", "figure", "make_figures.py: overview", "drawing without data", [], ""),
    "fig:construction": ("Construction of the v2 tasks", "figure", "make_figures.py: construction", "drawing; the counts in the boxes are typed in the figure code",
                         ["audit/v2/defect_log.csv", "audit/v2/spec_register.csv", "reports/v2/agreement.md"], "The counts in the boxes are not compared by a script."),
    "tab:rating": ("Ratings of the two raters", "methods", "v2_kappa.py", TYPED, ["reports/v2/agreement.md"],
                   "One section of agreement.md was written by hand and is kept by the script, so the file is not generated in full."),
    "tab:categories": ("Categories of the tasks", "methods", "none, counts of the task lists", TYPED, ["tasks/categories.json", "tasks/categories_v2.json"], ""),
    "tab:tasksize": ("Size of the tasks", "methods", "fb6_table3.py: main", TYPED, [],
                     "A block marker of the task file format at the start of a description is not counted as a word (reports/r3_fb6/SPEC_chain.md)."),
    "tab:mutants": ("Mutation analysis of the v2 tasks", "methods", "fb3_mutation.py (not a step of the chain); v2_mutation_final.py", TYPED,
                    ["reports/r3_fb3/mutation_scores.csv"], ""),
    "tab:mutsample": ("Sample of 100 surviving mutants", "methods", "fb3_mutation.py (not a step of the chain)", TYPED,
                      ["reports/r3_fb3/mutation_sample_strata.csv", "reports/r3_fb3/mutant_sample/final_classes.json"], ""),
    "tab:assess": ("Ratings and classifications with their checks", "methods", "fb3_pubfail.py: report; fb3_reqmap_report.py; fb3_mutation.py; fb3_reading_c8.py", TYPED,
                   ["reports/r3_fb3/pubfail_check40.csv", "reports/r3_fb3/reqmap_check.csv", "reports/r3_fb3/mutation_sample_check40.csv",
                    "reports/r3_fb3/reading_c8_check40.csv", "reports/v2/agreement.md"], ""),
    "tab:departures": ("Departures from the selection rule of the panel", "methods", "none, a record of decisions", "typed from the record", ["reports/r3_fb3/DEPARTURES.md"], ""),
    "tab:models": ("Models of the panel and of the conference study", "methods", "none, design values", "typed from the configuration", ["configs/r3_panel.json"], ""),
    "fig:protocol": ("Generation and grading of one task", "figure", "make_figures.py: protocol", "drawing without data", [], ""),
    "tab:rules": ("Rules for the final program of a cell", "methods", "fb6_audit_tables.py: main; fb3_protocol.py", TYPED, ["reports/r3_fb3/protocol_c15_rules.csv"],
                  "fb6_audit_tables.py counts the cases again from the run records and compares them with the counts that fb3_protocol.py stored as text."),
    "tab:runrecord": ("Record of the primary runs", "methods", "fb6_audit_tables.py: main; r3_stats.py: main", TYPED, ["reports/r3_stats.md"],
                      "The cost is the sum over the calls. The sum of the per-run column of r3_runs.csv, which holds four decimals per run, is 0.0003 higher."),
    "tab:analyses": ("List of the analyses", "methods", "none, a list", "typed", [], "The family sizes are compared through reports/r3_fb5/audit_families.csv."),
    "tab:correctness": ("Correctness of the 26 models", "results", "r3_stats.py: main; fb5_audit_sources.py: part_core", "generated by make_tables.py: correctness and pasted", [], ""),
    "tab:ranks": ("Ranking of the panel models", "results", "r3_stats.py with r3_stats_extra.py; fb5_correctness.py (tie rule)",
                  "generated by make_tables.py: ranks; the header and the first-place column were then edited by hand to the tie rule", [], ""),
    "tab:catresults": ("Pass rate by category and size tier", "results", "fb5_audit_sources.py: part_rq11", "generated by make_tables.py: categories and pasted", [],
                       "The file audit_table13.csv keeps the table number of an earlier draft in its name."),
    "fig:categories": ("Pass rate by model and category", "figure", "make_figures.py: categories", "drawn from reports/r3/r3_cells.csv", [], ""),
    "tab:toolacc": ("Programs that each analysis tool analyzed", "results", "fb5_tools.py: report (the measurements are not run again)", TYPED, [], ""),
    "fig:prompt": ("Difference between the two prompts", "figure", "make_figures.py: prompt_effect", "drawn from reports/r3/r3_prompt_effect.csv", [], ""),
    "tab:extract": ("Two models with path-only replies", "results", "fb5_audit_sources.py: part_q2; r3_sens_extract.py; fb5_prompts.py", TYPED, [], ""),
    "tab:reliability": ("Outcomes over five repetitions", "results", "r3_stats.py: main; fb5_audit_sources.py: part_core, part_r3",
                        "generated by make_tables.py: reliability; the header was then edited by hand", [], ""),
    "fig:stability": ("Outcomes of the tasks over five repetitions", "figure", "make_figures.py: stability", "drawn from reports/r3/r3_reliability.csv", [], ""),
    "tab:budget": ("Results from k of the five repetitions", "results", "fb3_stats.py with fb3_stats_c19.py and fb3_stats_c21.py; fb5_stability.py", TYPED, [], ""),
    "fig:bridge": ("Conference run and rerun", "figure", "make_figures.py: bridge", "drawn from reports/r3/r3_bridge.csv", [], ""),
    "tab:bridge": ("Conference run and rerun on the published tasks", "results", "r3_stats.py with r3_stats_extra.py; fb5_stability.py",
                   "generated by make_tables.py: bridge; two rows were then edited by hand", [], ""),
    "fig:difficulty": ("Tasks by their mean pass rate", "figure", "make_figures.py: difficulty; fb5_instrument.py: fig8", "drawn from reports/r3_fb5/fig8_difficulty_bins.csv", [], ""),
    "fig:v1v2": ("Pass rate on the v1 and the v2 tasks", "figure", "make_figures.py: v1_v2", "drawn from reports/r3/r3_config_summary.csv", [], ""),
    "tab:ceilingfloor": ("Tasks at the ceiling and at the floor", "results", "fb5_audit_sources.py: part_r4", TYPED, [], ""),
    "tab:crossbench": ("CodeAssay beside HumanEval+ and MBPP+", "results", "xb_stats.py: main", "generated by make_tables.py: crossbench and pasted", [], ""),
    "fig:crossbench": ("CodeAssay against the two public benchmarks", "figure", "make_figures.py: crossbench", "drawn from reports/r3/xb_models.csv", [], ""),
    "tab:versions": ("Software versions", "appendix", "fb5_tools.py: versions (four tools); pip freeze for the other rows", TYPED,
                     ["reports/r3_fb5/tool_versions.csv", "requirements-r3.txt", "requirements-xb.txt"], "Compared once by hand with the requirement files (reports/r3_fb6/NUMBERS_chain.md)."),
    "tab:format": ("Format of the replies by model", "appendix", "fb5_audit_sources.py: part_out", "generated once by a script that is not kept, and pasted", [], ""),
    "tab:limit": ("Replies at the output limit by model", "appendix", "fb5_audit_sources.py: part_out", "generated once by a script that is not kept, and pasted", [], ""),
    "tab:modelids": ("Model identifiers", "appendix", "none, design values", "typed from the configuration", ["configs/r3_panel.json"], ""),
    "tab:permodel": ("Code measures by model", "appendix", "fb5_quality.py: main", TYPED, [], ""),
}
# output files that no step of the chain writes: stored results of steps that are not run again, and records kept by hand
STORED = {
    "reports/r3_fb5/excerpt_rerun_counts.csv": "fb5_excerpt_rerun.py (not a step of the chain, runs stored programs again)",
    "reports/r3_fb5/excerpt_rerun_programs.csv": "fb5_excerpt_rerun.py (not a step of the chain, runs stored programs again)",
    "reports/r3_fb3/pubfail_classes.csv": "classification of the 80 sampled tests, a record kept by hand",
    "reports/r3_fb3/mutation_scores.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/mutation_sample_strata.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/mutation_sample_check40.csv": "fb3_mutation.py (not a step of the chain)",
    "reports/r3_fb3/mutant_sample/final_classes.json": "classification of the 100 sampled mutants, a record kept by hand",
    "reports/r3_fb3/reqmap_check.csv": "fb3_reqmap.py (not a step of the chain)",
    "reports/r3_fb3/reading_c8_check40.csv": "fb3_reading_c8.py (not a step of the chain)",
    "reports/r3_fb3/DEPARTURES.md": "record of decisions, kept by hand",
    "reports/r3_fb5/tool_versions.csv": "fb5_tools.py (measurement, not a step of the chain)",
    "reports/r3_fb5/quality_corrected.csv": "fb5_tools.py (measurement, not a step of the chain)",
    "reports/r3_fb5/tool_status.csv": "fb5_tools.py (measurement, not a step of the chain)",
    "reports/v2/agreement.md": "v2_kappa.py (not a step of the chain; one section kept by hand)",
    "audit/v2/defect_log.csv": "construction record, kept by hand",
    "audit/v2/spec_register.csv": "construction record, kept by hand",
    "configs/r3_panel.json": "configuration of the runs",
    "tasks/categories.json": "task list", "tasks/categories_v2.json": "task list",
    "requirements-r3.txt": "pip freeze of the environment of the runs", "requirements-xb.txt": "pip freeze of the environment of the public benchmarks",
}
GENERATED = {"tab:correctness": "tab_correctness.tex", "tab:ranks": "tab_ranks.tex", "tab:catresults": "tab_categories.tex", "tab:reliability": "tab_reliability.tex",
             "tab:bridge": "tab_bridge.tex", "tab:crossbench": "tab_crossbench.tex"}
FIGDATA = {"fig:categories": "categories", "fig:prompt": "prompt", "fig:stability": "stability", "fig:bridge": "bridge", "fig:difficulty": "difficulty",
           "fig:v1v2": "v1v2", "fig:crossbench": "crossbench"}
PARTS = [("results", "Tables of the Results"), ("appendix", "Tables of the appendices"), ("methods", "Tables of Sections 3 and 4"), ("figure", "Figures")]


def read(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def labels_in_order(tex: str) -> list[tuple[str, str]]:
    """(label, number) of every table and figure of the source, numbered as LaTeX numbers them."""
    out, n_tab, n_fig, appendix, letter = [], 0, 0, False, 0
    rx = re.compile(r"\\begin\{appendices\}|\\section\*?\{|\\setcounter\{table\}\{0\}|\\begin\{(table\*?|figure\*?|apptable)\}")
    for m in rx.finditer(tex):
        tok = m.group(0)
        if tok == "\\begin{appendices}":
            appendix = True
        elif tok.startswith("\\section"):
            if appendix and not tok.startswith("\\section*"):
                letter += 1
                n_tab = 0
        elif tok.startswith("\\setcounter"):
            n_tab = 0
        else:
            env = m.group(1)
            end = tex.find("\\end{" + env + "}", m.start())
            lab = re.search(r"\\label\{([^}]*)\}", tex[m.start():end])
            if not lab:
                continue
            if env.startswith("figure"):
                n_fig += 1
                out.append((lab.group(1), f"Figure {n_fig}"))
            else:
                n_tab += 1
                out.append((lab.group(1), f"Table {chr(64 + letter)}{n_tab}" if appendix else f"Table {n_tab}"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manuscript", required=True, type=Path, help="LaTeX source of the manuscript")
    ap.add_argument("--tables", required=True, type=Path, help="folder with the table bodies written by make_tables.py")
    a = ap.parse_args()
    need = [FB5 / "audit_claims.csv", FB5 / "audit_result.csv", FB6 / "chain_outputs.csv", FB6 / "figure_check_summary.csv", a.manuscript] \
        + [a.tables / f for f in GENERATED.values()] + [FB6 / f"figdata_{s}.csv" for s in FIGDATA.values()]
    missing = [str(p) for p in need if not p.is_file()]
    if missing:
        raise SystemExit("fb6_link_record.py: input files are missing, nothing was written: " + ", ".join(missing))

    tex = unwrap(strip_comments(a.manuscript.read_text(encoding="utf-8")), "rev")
    order = labels_in_order(tex)
    in_tex = [lab for lab, _n in order]
    problems = [f"label {x} of the source has no entry" for x in in_tex if x not in ENTRIES] + [f"entry {x} is not a label of the source" for x in ENTRIES if x not in in_tex]

    claims = read(FB5 / "audit_claims.csv")
    result = {r["claim_id"]: r["match"] for r in read(FB5 / "audit_result.csv")}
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
        if f in writer_step:
            steps = writer_step[f]
            return "; ".join(step_cmd[s][0].split(" ")[0] for s in steps), "; ".join(steps), "; ".join(sorted({step_cmd[s][1] for s in steps}))
        if f in STORED:
            return STORED[f], "", ""
        problems.append(f"no writer is known for {f}")
        return "", "", ""

    squeezed = re.sub(r"\s+", " ", tex)
    rows, sections = [], defaultdict(list)
    for label, number in order:
        if label not in ENTRIES:
            continue
        name, part, function, body, extra, remark = ENTRIES[label]
        mine = [c for c in claims if c["scope"] == label]
        files = Counter()
        for c in mine:
            if c["source_file"]:
                files[(c["source_file"], "first source of the audit")] += 1
            if c["check_file"]:
                files[(c["check_file"], "second source of the audit")] += 1
        compared = [c for c in mine if c["rule"] != "none"]
        agree = sum(result.get(c["claim_id"]) == "yes" for c in compared)
        if compared:
            check = f"numerical audit: {len(compared)} printed values compared, {agree} agree"
            if len(mine) > len(compared):
                check += f"; numbers listed as no result: {len(mine) - len(compared)}"
        elif part == "figure" and label not in FIGDATA:
            check = "no data"
        else:
            check = "not audited value by value"
        if label in GENERATED:
            gen = [ln.strip() for ln in (a.tables / GENERATED[label]).read_text(encoding="utf-8").splitlines() if ln.strip().endswith("\\\\")]
            same = sum(re.sub(r"\s+", " ", ln) in squeezed for ln in gen)
            check += f"; generated body: {same} of {len(gen)} rows stand in the source as generated"
        if label in FIGDATA:
            fs = figsum[label]
            check = (check + "; " if compared else "") + f"plotted values: {fs[0]['plotted_values']} in figdata_{FIGDATA[label]}.csv, " + \
                "; ".join(f"{r['comparisons']} comparisons with a {r['kind_of_comparison']}, {r['equal']} equal" for r in fs)
            files[(f"reports/r3_fb6/figdata_{FIGDATA[label]}.csv", "plotted values")] += int(fs[0]["plotted_values"])
            check = check.replace("numerical audit:", "caption, numerical audit:")
        for f in extra:
            files.setdefault((f, "source outside the audit"), 0)
        for f, _role in files:
            if not (ROOT / f).exists():
                problems.append(f"{label}: {f} does not exist")
        listed = sorted(files.items(), key=lambda x: (-x[1], x[0]))
        if not listed:
            rows.append([label, number, name, part, "", "", "", "", "", "", function, body, check, remark])
        for (f, role), k in listed:
            script, step, needs = written_by(f)
            rows.append([label, number, name, part, f, role, k if k else "", script, step, needs, function, body, check, remark])
        sections[part].append((label, number, name, function, body, check, remark, listed))

    if problems:
        raise SystemExit("fb6_link_record.py: nothing was written:\n  " + "\n  ".join(sorted(set(problems))))

    head = ["label", "number_in_the_checked_source", "short_name", "part", "output_file", "role_of_the_file", "printed_or_plotted_values_compared_with_it",
            "written_by", "step_of_the_chain", "data_the_step_needs", "function_that_computes_the_values", "body", "how_checked", "remark"]
    with open(FB6 / "tables_and_figures.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)

    text_claims = defaultdict(lambda: [0, 0, set()])
    for c in claims:
        if c["scope"] not in ENTRIES:
            t = text_claims[c["scope"]]
            t[0] += 1
            t[1] += c["rule"] != "none"
            if c["source_file"]:
                t[2].add(c["source_file"])
    L = ["# Tables and figures of the article and the files behind them", "",
         "This file is written by `scripts/ext/fb6_link_record.py`. The same content, one row per label and output file, is in `tables_and_figures.csv`.", "",
         "## Scope", "",
         f"Every table and figure of the article, {len(order)} in all, in the order of the source within each group. A table or figure is named by its LaTeX "
         "label, which stays the same when numbers shift. The number is the one in the source that was checked.", "",
         "## How to read the entries", "",
         "| Item | Content |", "|---|---|",
         "| Output files | Machine-readable files with the unrounded values. The column Values compared gives the count of printed values (or plotted values) that are compared with the file. |",
         "| Written by | Script that writes the file, with the step of the analysis chain (`CHAIN.md`) and the data the step needs: tracked files only, the run records, or the stored programs as well. |",
         "| Function | Script and function that compute the values. |",
         "| Body | How the body of the table came into the source: generated by the table code and pasted, generated and then edited by hand, or typed from the output file. |",
         "| Checked | What compares the printed values with the output files. |", ""]
    for part, title in PARTS:
        L += [f"## {title}", ""]
        for label, number, name, function, body, check, remark, listed in sections[part]:
            L += [f"### `{label}`, {number}: {name}", ""]
            if listed:
                L += ["| Output file | Role | Values compared | Written by | Step | Needs |", "|---|---|---|---|---|---|"]
                for (f, role), k in listed:
                    script, step, needs = written_by(f)
                    L.append(f"| `{f}` | {role} | {k if k else ''} | {script} | {step} | {needs} |")
                L.append("")
            else:
                L += ["No output file.", ""]
            L += [f"- Function: {function}", f"- Body: {body}", f"- Checked: {check}"]
            if remark:
                L.append(f"- Remark: {remark}")
            L.append("")
    L += ["## Values printed in the text alone", "",
          "Values that stand in a sentence and in no table, by section label, as the claims file of the numerical audit lists them.", "",
          "| Section | Numbers listed | Compared with a source | Output files |", "|---|---|---|---|"]
    for scope, (k, cmp_, fs) in text_claims.items():
        L.append(f"| `{scope}` | {k} | {cmp_} | {len(fs)} |")
    none = [lab for lab, _n in order if lab in ENTRIES and not any(r[0] == lab and r[4] for r in rows)]
    L += ["", "## Tables and figures without a machine-readable source", "",
          ", ".join(f"`{x}`" for x in none) + ". They hold no computed value (drawings, a list of the analyses)." if none else "None.", "",
          "The counts in the boxes of `fig:construction` are typed in the figure code and are not compared by a script. "
          "`tab:departures`, `tab:models` and `tab:modelids` hold design values and decisions, with the record or configuration file named above.", "",
          "## How this record was produced and checked", "",
          "The output files of a table are read from the claims file of the numerical audit. The step that writes a file is read from the record of the "
          "analysis chain, which lists every file a step wrote in a full run. The script stops if a label of the source has no entry, if an output file has "
          "no known writer, or if a named file does not exist. The short names, the functions, the remarks and the description of the table bodies are kept "
          "by hand in the script. Who typed a table body from its output file is not recorded.", ""]
    (FB6 / "TABLES_AND_FIGURES.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote tables_and_figures.csv ({len(rows)} rows) and TABLES_AND_FIGURES.md: {len(order)} tables and figures, "
          f"{sum(1 for lab in in_tex if any(c['scope'] == lab and c['rule'] != 'none' for c in claims))} with audited values")
    return 0


if __name__ == "__main__":
    sys.exit(main())
