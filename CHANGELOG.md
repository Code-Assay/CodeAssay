# Changelog

## [3.2.0] - 2026-12-17
### Added
- The results of a check of a sample of the added tests and rules of the strengthened suite by the second rater
  (`reports/r3_hplus/second_rater/`, `scripts/ext/hp_second_rater_*.py`, clarification 11 of
  `reports/r3_hplus/SPEC.md`). The returned sheet is not part of the repository.
- Source values for the revised article: the differences between neighbors in the ranking and the strengthened
  suite per model, each with intervals, the levels of outcome, the limits from the discarded first programs, and
  one task as an example (`scripts/ext/audit_sources_r5.py`, `reports/r3_fb5/audit_sources_r5.csv`).

### Changed
- `scripts/ext/make_tables.py` writes the ranking table with four more columns and with the shares of being
  alone in first place.
- `scripts/ext/fb6_run_chain.py` has 45 steps.
- `reports/r3_fb5/audit_claims.csv` lists the values of the revised article and supplement.
- `reports/r3_fb3/SPEC_added_analyses.md` was edited in its wording. Its specifications, numbers and decisions
  are unchanged.
- `reports/r3_fb6/TABLES_AND_FIGURES.md` follows the tables of the revised supplement.

### Unchanged
- The tasks, the strengthened suite, the run data and the three archives of the release.

## [3.1.0] - 2026-12-10
### Added
- A strengthened hidden suite outside the frozen task files (`suites/hplus/`), with its rule lists, the records
  of its construction and the grades of the stored programs on it (`reports/r3_hplus/`, `scripts/ext/hp_*.py`).
- The files of the grading container (`container/`) and the regrade of the stored programs in it
  (`reports/r3_hplus/`).
- The item variance of the tasks by size tier (`scripts/ext/item_variance.py`, `reports/r3_itemvar/`).
- Sources of the comparison of printed values for these analyses and for the text outside the results
  (`scripts/ext/audit_sources_hplus.py`, `scripts/ext/audit_sources_text.py`).
- A table of the calls without a reply in the pilot runs and in the rerun of the conference models
  (`scripts/ext/fb8_call_failures.py`, `reports/r3_fb8/`), and the parameter counts of the panel models as a
  data file (`configs/r3_model_sizes.csv`).

### Changed
- `scripts/ext/fb5_audit.py` reads the article and its online supplement. `reports/r3_fb5/audit_claims.csv`
  lists the values of the final text.
- `scripts/ext/fb6_run_chain.py` has more steps and takes the supplement as a second file.
- `reports/r3_fb6/TABLES_AND_FIGURES.md` follows the numbers of the tables and figures of the final article and
  of its supplement.
- `scripts/ext/make_figures.py` draws the first figure with the evaluation protocol as a fourth property.
- `CITATION.cff` and `.zenodo.json` list seven authors.

### Fixed
- The rank tests and the rank correlations treat equal values as ties (`scripts/ext/exact_ranks.py` and the
  scripts that use it). Sums in floating point had split some ties. Two counts of pairs of models in
  `reports/r3_fb5/quality_posthoc_summary.csv` changed by one. Some stored p values, rank correlations and
  shares of first places changed, for example in `reports/r3/xb_agreement.csv`,
  `reports/r3/r3_quality_prompt.csv` and `reports/r3_stats.md`. The differences to the release 3.0.0 show
  every changed value.
- Step 6 of `audit/v2/PROCESS.md` describes the sheet of the author as its script writes it.

### Unchanged
- The tasks, the run data and the three archives of the release. `README.md` now notes that one entry of
  `tasks/manifest.json` does not match its file.

## [3.0.0] - 2026-12-01
### Added
- The extended version of the benchmark with 386 tasks: the 185 earlier tasks and 201 new tasks
  (`tasks/python/task200` and above), with their construction records in `audit/v2/` and `reports/v2/`.
- The runs of 26 models under two prompts with five repetitions each (260 runs), two sets of
  sensitivity runs, and runs on HumanEval+ and MBPP+. The grades and settings of each run are in the
  repository. The call records, the stored programs and the raw replies are three archives of the release
  `extension-2026`.
- The analysis scripts in `scripts/ext/` with their output files in `reports/r3/` and `reports/r3_fb3/` to
  `reports/r3_fb8/`, and the driver `scripts/ext/fb6_run_chain.py`, which computes the statistics again and
  compares every output file with a stored checksum.
- `requirements-r3.txt` and `requirements-xb.txt`, the environments of the extended study.

### Changed
- `README.md` describes both versions. `REPRODUCIBILITY.md` has a new last section on the extended study.
- `CITATION.cff` and `.zenodo.json` list the authors of the extended study.
- `scripts/agents/openrouter_agent.py` is the driver of the model calls of the extended study.
- `.gitignore` has rules for the run folders of the extended study.

### Removed
- `.github/workflows/release.yml`. It started on every pushed tag whose name begins with `v`.

### Unchanged
- The tasks, the programs and the analysis of the conference version (2.0.0).

## [2.0.0] - 2026-08-03
### Changed
- The project is renamed from VibeBench (VibeBench-Mini) to CodeAssay. Names in
  the Makefile, Dockerfile, CI workflows, scripts, runner and packaging metadata
  now use CodeAssay/codeassay.
- Runner files moved: `runner/vibebench_runner.py` -> `runner/codeassay_runner.py`
  and `runner/vibebench_runner_js.mjs` -> `runner/codeassay_runner_js.mjs`. All
  call sites were updated.
- Docker entrypoint renamed from `vibebench` to `codeassay`. A symlink
  `/usr/local/bin/vibebench` -> `/usr/local/bin/codeassay` is installed so
  existing invocations keep working.
- Environment variable `VIBEBENCH_RUNNER_LIMIT` renamed to
  `CODEASSAY_RUNNER_LIMIT`. The old name is still read as a fallback; the new
  name takes precedence when both are set.
- The GitHub repository is renamed from `vibebench` to `CodeAssay` and moved from
  a personal account to the `Code-Assay` organization, so the canonical URL is
  now `https://github.com/Code-Assay/CodeAssay`. `CITATION.cff` and
  `.zenodo.json` record it. GitHub redirects the earlier URLs, including `git`
  remotes, but a redirect lapses if its old name is later reused, so prefer the
  current URL in new citations. The previous `CITATION.cff` value
  (`.../vibebench-mini`) never matched any remote and was wrong independently of
  these moves.

### Unchanged
- The metrics configuration ids `VibeBench-v1.0`, `VibeBench-v1-dev` and
  `VibeBench-v1-secure` keep their old values. The runner stamps them verbatim
  into `aggregate.metrics_id` in already-published `results.json` files, so
  renaming them would break the correspondence between a published result and
  the configuration that produced it. They are data values, not product names.

## [1.0.0] - 2025-09-25
### Added
- Python track (17 tasks) with multi-metric runner (correctness, complexity, lint, security, deps, mutation).
- JS track (5 tasks) with Vitest/ESLint runner.
- Agents baseline (naive, copyref, OpenAI) + compare/summary reports.
- Cost & usage summary (CSV/MD) and GitHub Pages publishing.

### Fixed
- CI stability, pre-commit config, metrics export (JSON/CSV/MD/plots).
