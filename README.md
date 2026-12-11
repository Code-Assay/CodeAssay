# CodeAssay

CodeAssay is a Python benchmark for code written by large language models. A model gets a task description and
the public tests of the task. Its program is graded on hidden tests that it has not seen. Selected code
properties are reported for the programs that pass. No composite score is formed.

This repository holds two versions of the benchmark and the data of two studies.

- The conference version has 185 tasks. Seven models were run under two prompts. Its tasks, programs and
  analysis are unchanged in this repository. `REPRODUCIBILITY.md` describes them.
- The extended version has 386 tasks, the 185 earlier tasks and 201 new ones. 26 models were run
  under two prompts with five repetitions each, which gives 260 runs. 19 of the models are served with open
  weights. The other 7 are the models of the conference study, run again on all tasks.

This state of the repository is version 3.2.0, released under the tag `extension-2026`. The article on the extended
version is not published yet. The repository does not hold the text of an article.

The releases of this repository are archived, with the three archives, under the DOI [10.5281/zenodo.24700050](https://doi.org/10.5281/zenodo.24700050).
The DOI resolves to the latest archived version.

## What this release holds

- The 386 tasks, each with a description, a reference solution, public tests and hidden tests.
- For each of the 260 primary runs: the grades of every task, the settings of the run, the record of every call,
  and for every task with a program the final program and the initial program of the start that was kept.
- The same for the two sets of sensitivity runs. These are 20 later runs of two models with a lenient extraction
  rule, and 190 excerpt reruns of the panel under the standard prompt (one arm with the excerpt of 80 lines of
  the public tests, one arm with the whole public test file). These runs also stored the raw reply of every
  call, and the raw replies are part of the release.
- For the 38 runs on HumanEval+ and MBPP+: the evaluation results, the call records, the raw replies and the
  sample files.
- The two run folders of one model that was removed from the panel.
- The analysis scripts, their output files, and a driver that computes the statistics again and compares every
  output file with a stored checksum.
- A record that names the script and the output file behind each table and figure of the article
  (`reports/r3_fb6/TABLES_AND_FIGURES.md`).
- The construction records of the new tasks.
- A strengthened hidden suite outside the frozen task files (`suites/hplus/`), the files of the grading
  container (`container/`), and the grades of the stored programs on both (`reports/r3_hplus/`). They belong to
  two sensitivity analyses that were added after the primary analysis.
- The results of a check of a sample of the added tests and rules by the second rater
  (`reports/r3_hplus/second_rater/`).

## What this release does not hold

- The raw replies of the primary runs. They were not stored. For these runs a reader cannot check how a program
  was taken from a reply.
- The first programs that a restart discarded after a failed second call. They were not kept.
  `reports/r3_fb7/NUMBERS_artifact_inventory.md` gives their number.
- The output of the test runs. The grading stored a pass or a failure for each program. The output can be
  produced again from the stored programs.
- The text of the requests. The call records hold no text of a request. The first request of a task can be
  built again from the task files and the driver. The second request also needs a new public check of the
  stored initial program.
- The text of the article and its LaTeX source.
- The working folders of the runs, the cost ledgers, the driver logs, the trial runs made before each set of
  sensitivity runs, and the pilot runs of the task construction.
- The workbook file that the second rater returned (see "Tasks"), and the sheet of the second rater's check of
  the added tests and rules. The results of that check are in `reports/r3_hplus/second_rater/`.

## Layout

| Folder or file | Content |
|---|---|
| `tasks/python/` | The 386 tasks. Each has `task.yaml`, a reference solution, `tests_public/`, `tests_hidden/` and `tests/` (both together) |
| `tasks/manifest.json`, `tasks/manifest_v2.json` | Checksums of the task files of the two task sets. The entry of `tests/test_solution.py` of task102 in `manifest.json` does not match the file, as in the conference release. The folder is kept as frozen, and the other 1,157 entries match |
| `runner/`, `scripts/` | The grading code and the drivers of the conference study |
| `scripts/agents/openrouter_agent.py`, `scripts/ext/r3_run.py` | The driver of the model calls of the extended study |
| `scripts/ext/` | Task construction (`v2_*.py`), statistics (`r3_*.py`, `xb_*.py`, `fb3_*.py` to `fb7_*.py`), figures and tables |
| `configs/` | Run configurations. `configs/r3_panel.json` lists the models of the extended study |
| `audit/v2/` | Construction records of the new tasks: process, register, defect log, rater guide, the rating workbook of the first author, disagreements |
| `reports/v2/` | Validation, mutation analysis, pilot and agreement of the new tasks. `second_rater_ratings.csv` holds the ratings of the second rater, one row per task |
| `reports/r3/` | Task-level tables of the extended study, for example `r3_cells.csv` with one row per model, prompt, repetition and task |
| `reports/r3_fb3/` to `reports/r3_fb8/` | Outputs of the later analyses and checks. `reports/r3_fb6/CHAIN.md` lists every step |
| `reports/r3_fb6/TABLES_AND_FIGURES.md` | For each table and figure of the article: the output files that hold its values and the scripts that write them |
| `.agent_runs/r2-*/` | Runs of the conference study |
| `.agent_runs/` (other folders) | Runs of the extended study, see "Run data" |
| `requirements-r3.txt`, `requirements-xb.txt` | Environment of the extended study, and of its runs on HumanEval+ and MBPP+ |

Some file and folder names start with `fb3` to `fb8`. These analyses and checks were added after the planned ones,
when results of the study were known. The files say so where it applies.

`reports/r3_fb3/SPEC_added_analyses.md` is the specification of the first group of these analyses. `reports/r3_fb8/`
holds three checks of the reported values: `LIST_CHECK.md`, `INDEPENDENT.md` and `SAMPLE_RERUN.md`.

## Tasks

| Code | Category | Earlier tasks | New tasks | All |
|---|---|---|---|---|
| ADS | Algorithms and Data Structures | 30 | 10 | 40 |
| SPT | String and Text Processing | 26 | 15 | 41 |
| DPS | Data Processing and Statistics | 21 | 18 | 39 |
| FIO | File I/O and System | 18 | 21 | 39 |
| WNT | Web and Networking | 16 | 24 | 40 |
| CCA | Concurrency and Async | 16 | 24 | 40 |
| CAT | Crypto, Auth and Tokens | 15 | 22 | 37 |
| DBS | Database and Storage | 15 | 24 | 39 |
| TCQ | Testing and Code Quality | 15 | 25 | 40 |
| ODP | OOP and Design Patterns | 13 | 18 | 31 |
| | All | 185 | 201 | 386 |

The new tasks have the numbers 200 and above. The earlier task files have the bytes of the conference
version. `audit/v2/PROCESS.md` describes how the new tasks were built and checked.

Two raters rated the new tasks. The ratings of the second rater are published as the table
`reports/v2/second_rater_ratings.csv`. The workbook file that the second rater returned is not part of this
repository, although some construction records and two scripts (`scripts/ext/v2_kappa.py`,
`scripts/ext/v2_rater_sheets.py`) name it. The command below computes the agreement values of
`reports/v2/agreement.md` again from the table and the workbook of the first author. It ends with exit code 0
only if every value is equal.

    .venv/bin/python scripts/ext/fb6_second_rater_table.py --check

## Install

Python 3.12 is needed.

    git clone https://github.com/Code-Assay/CodeAssay.git
    cd CodeAssay
    git checkout extension-2026
    python3.12 -m venv .venv
    .venv/bin/pip install -r requirements-r3.txt

## Run data

The small tables of each run are in git, below `.agent_runs/`: `grades.csv` (one row per task, with the
public and hidden outcomes and the checksums of the programs), `runinfo.json` (settings of the run) and
`checkpoint.json`, and for the runs on the two public benchmarks `samples_eval_results.json`.

Three parts are too large for git. They are archives of the release `extension-2026` on the Releases page of this
repository (https://github.com/Code-Assay/CodeAssay/releases/tag/extension-2026):

| Archive | Content | Files | Size unpacked |
|---|---|---|---|
| `codeassay-386-call-records.tar.gz` | `events.jsonl`, the record of every call to a model | 510 | 254 MB |
| `codeassay-386-programs.tar.gz` | `cache/*.py` and `cache/attempt1/*.py`, the final programs and the initial programs of the start that was kept | 240,972 | 847 MB |
| `codeassay-386-raw-replies.tar.gz` | `raw/*.txt`, the raw replies of the two sets of sensitivity runs (30,860 files) and of the runs on the two public benchmarks (10,298 files), and `samples.jsonl` of the latter (38 files) | 41,196 | 184 MB |

Download the three archives and the file `SHA256SUMS` into the root of the repository. Check them and unpack them
there. The files then lie below `.agent_runs/`, where the scripts expect them:

    shasum -a 256 -c SHA256SUMS            # or: sha256sum -c SHA256SUMS
    tar -xzf codeassay-386-call-records.tar.gz
    tar -xzf codeassay-386-programs.tar.gz
    tar -xzf codeassay-386-raw-replies.tar.gz

The folder name starts with a dot and may be hidden in a file browser. Git ignores the unpacked files.

In the copies published here, the account identifier of the model provider was replaced by `org_REMOVED` in
the call records, and absolute paths of the machine of the study were replaced by placeholders such as
`<repository>`. Task files, stored programs, raw replies and grades are unchanged.

## Run the analysis chain

The chain computes the statistics of the extended study again from the stored outcomes. It calls no model,
grades no program and needs no account with a provider.

The chain needs the run data. Unpack the three archives first (see "Run data" above). Without the call records
and the stored programs the driver stops before it changes a file and names what is missing.

    .venv/bin/python scripts/ext/fb6_run_chain.py --list
    .venv/bin/python scripts/ext/fb6_run_chain.py --check --work <folder outside the repository>

The first command prints the steps and what each needs. The second command deletes the output files of the steps,
runs the steps in order, and compares the checksum of every file written with `reports/r3_fb6/chain_outputs.csv`.
The exit code is 0 only if every step ends without error and every file is equal. The run took between 13 and 15 minutes
on the laptop of the study. With `--without-programs` the steps that read the stored programs or the raw replies
are left out, and the call records are enough.

The checksums of the figure files hold for the platform and the library versions named in the first line of
`chain_outputs.csv`. On another platform a float sum can differ in its last digit, and then some checksums
differ while the values agree at the printed precision.

The calls to the models, the grading, the tool measurements and the mutation analysis are not steps of the
chain. Their stored results are its inputs. `reports/r3_fb6/CHAIN.md`, section 5, lists them.

## Tables and figures of the article

`reports/r3_fb6/TABLES_AND_FIGURES.md` lists each table and figure of the article with the output files that
hold its values and the scripts that write them. `reports/r3_fb6/MISSING_VALUES.md`, `denominators.csv` and
`seeds.csv` state the rules for missing values, the denominators and the seeds.

## Comparison of the printed values with the output files

A script, `scripts/ext/fb5_audit.py`, compares the values printed in the article and in its online supplement with
the output files. It reads the LaTeX sources of both, and they are not part of this release. The comparison can
therefore not be repeated from this repository alone. Its stored result is `reports/r3_fb5/audit_result.csv`.

For the same reason three steps of the chain (`audit`, `link_record`, `checklist`) run only with `--manuscript` and `--supplement`.
Without it they are skipped and their stored outputs stay as they are.

The claims file `reports/r3_fb5/audit_claims.csv` lists every compared value with its source file. It is
published here without the pieces of sentences that locate a value in the text. The full list comes with the
article.

## Conference version

The commands below regrade and analyze the stored programs of the conference study. They call no provider.

    python3.12 -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt
    python3.12 scripts/verify_and_repair_audit.py   # regrade every stored program
    python3.12 scripts/gen_r2_results_summary.py    # reports/r2_results_summary.csv
    python3.12 scripts/rev_stats_v2.py              # correctness and quality statistics
    python3.12 scripts/per_category_correctness.py  # per-category breakdown
    python3.12 scripts/r2_repair_audit.py           # repair and token accounting

`REPRODUCIBILITY.md` gives the environment, the tool versions and the inventory of that study.

## Running a model

    cp .env.example .env      # add your keys
    set -a; . ./.env; set +a
    python3.12 scripts/run_agents.py --config configs/r2_sonnet5_std.yaml        # conference protocol, 185 tasks
    python3.12 scripts/ext/r3_run.py --models all --plan                         # extended study: print the runs, call nothing

Hosted models can change behind a fixed name, so new runs may not give the stored outcomes.

## License

MIT. See [LICENSE](LICENSE). It covers the tasks and their tests as well as the code.

`scripts/leakage_check.py` downloads HumanEval and MBPP at run time, and `scripts/ext/xb_evalplus.py` reads
HumanEval+ and MBPP+ through the `evalplus` package. Those benchmarks have their own licenses and are not
redistributed here.

## Citing

See [CITATION.cff](CITATION.cff).

> Formerly named VibeBench and hosted under a personal account. GitHub redirects the earlier
> `shahbazsiddeeq/vibebench` and `shahbazsiddeeq/CodeAssay` URLs here.
