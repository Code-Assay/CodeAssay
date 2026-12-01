# Three checks of the reported values

These checks were added last, when all results of the study were known. They compute no result of the article. This
file was written together with the scripts.

The checks answer three separate questions. Agreement in one of them does not answer the others.

## 1. Are the statistics obtained again from the task-level data?

`scripts/ext/fb6_run_chain.py --check` runs the analysis scripts again and compares their output files with the
stored checksums (`reports/r3_fb6/chain_outputs.csv`). This shows that the outputs are obtained again with the same
scripts. It does not show that the scripts compute the right values.

`scripts/ext/fb8_independent.py` is a partial answer to the second point. It reads the grade files of the 260
primary runs and computes main values again without the analysis scripts and without the cell table. It uses the
standard library alone. The values are the cells, the pass rates of the 52 configurations, the prompt differences
with their exact test, the counts of stable and mixed pairs, and the tests between the pairs of panel models with
the Holm adjustment. Output: `independent_checks.csv`, `INDEPENDENT.md`.

Not covered by the second computation: intervals from resampling, permutation tests, the variance components, the
code measures, the runs on the other benchmarks, and the analyses of the sensitivity runs. For these values the only
check is that the same scripts give the same outputs again.

## 2. Do the printed values follow from the output files?

`scripts/ext/fb5_audit.py` reads the source of the article, finds each listed value at its place and compares it
with its output file. Its stored result is `reports/r3_fb5/audit_result.csv`. The source of the article is not part
of the repository.

`scripts/ext/fb8_list_check.py` repeats the comparison without the source. It takes the printed form of each value
from the list `reports/r3_fb5/audit_claims.csv` and compares it with the output file under the stated rule. It also
compares its outcome with the stored result, claim by claim. Output: `list_check.csv`, `LIST_CHECK.md`.

What stays open without the source: that the list is equal to the text of the article.

## 3. Are the grades and the tool values obtained again?

The grading ran twice for every final program in the primary runs, and stored programs were graded again later
(`reports/r3_fb3/regrade_idle.md`). The tools measured all final programs again when the tool states were added
(`reports/r3_fb5/tool_compare_stored.csv`).

`scripts/ext/fb8_sample_rerun.py` repeats both for a random sample. It grades the final programs of 1,000 randomly
drawn cells again on the hidden tests, and it measures the programs of 10 randomly drawn runs again with Flake8,
Bandit and Radon. Semgrep is not run again, since its rule sets come from a registry that gives them no version.
Output: `sample_rerun_grading.csv`, `sample_rerun_tools.csv`, `SAMPLE_RERUN.md`.

The script is not a step of the chain, because of its duration. All three checks ran on the machine of the study.
None of them shows that the hidden tests or the tools are correct.
