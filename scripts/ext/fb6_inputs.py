"""Input checks for the analysis scripts, and the stored list of task files changed after the pilot.

Most analysis scripts read run data that are not part of the code repository: the run records
(`grades.csv`, `events.jsonl`, `runinfo.json`, `checkpoint.json`) and the stored programs (`cache/`)
below `.agent_runs/`. A script that starts without them must stop before it writes anything, with a
message that names what is missing, and with a nonzero exit code. `need` does that. Each script
calls it as the first step of its `main`.

The module also reads `reports/r3_fb6/changed_task_files.csv`, the list of task files that differ
between the task version of the pilot and the final task version. Two analyses use that list. It was
read from the git history before, which a copy of the files without history does not have. The list is
written once by `scripts/ext/fb6_changed_tasks.py`.

This module was added after the results of the study were known.
It changes no computed value.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
PROMPTS = ("std", "sec")
REPS = (1, 2, 3, 4, 5)
XB_DATASETS = ("humaneval", "mbpp")
LENIENT_MODELS = ("qwen36-35b", "ministral-14b")       # the two models of the later runs in .agent_runs/sens_extract
EXCERPT_ARMS = ("sens_excerpt80", "sens_excerptfull")
CHANGED_TASK_FILES = ROOT / "reports" / "r3_fb6" / "changed_task_files.csv"


def models(arm: str | None = None) -> list[str]:
    """Slugs of configs/r3_panel.json, all of them or those of one arm ('panel' or 'bridge')."""
    ms = json.loads((ROOT / "configs" / "r3_panel.json").read_text(encoding="utf-8"))["models"]
    return [m["slug"] for m in ms if arm is None or m["arm"] == arm]


def primary_runs(arm: str | None = None, slugs=None, prompts=PROMPTS) -> list[Path]:
    """Folders of the primary runs: 260 for all models, 190 for the panel."""
    return [RUNS / f"r3-{s}-{p}-rep{k}" for s in (slugs or models(arm)) for p in prompts for k in REPS]


def lenient_runs() -> list[Path]:
    """Folders of the 20 later runs of two models with the lenient extraction rule."""
    return [RUNS / "sens_extract" / f"r3-{s}-{p}-rep{k}" for s in LENIENT_MODELS for p in PROMPTS for k in REPS]


def excerpt_runs() -> list[Path]:
    """Folders of the reruns with the excerpt of 80 lines and with the whole public test file (panel, standard prompt)."""
    return [RUNS / arm / f"r3-{s}-std-rep{k}" for arm in EXCERPT_ARMS for s in models("panel") for k in REPS]


def xb_runs() -> list[Path]:
    """Folders of the runs of the panel on the two public benchmarks."""
    return [RUNS / "xb" / ds / s for ds in XB_DATASETS for s in models("panel")]


def files(folders, *names: str) -> list[Path]:
    return [f / n for f in folders for n in names]


def need(script: str, records=(), programs=(), tracked=()) -> None:
    """Stop with a message and exit code 1 unless every input is present. Writes nothing.

    records   files of the run records that must exist
    programs  folders that must exist and hold at least one stored program (`*.py`)
    tracked   files of the repository that must exist (stored inputs and outputs of earlier steps of the chain)
    """
    lines = []
    for label, paths, ok, hint in (
            ("files of the run records", records, lambda p: p.is_file(),
             "The run records are below .agent_runs/ and are not part of the code repository."),
            ("folders of stored programs", programs, lambda p: p.is_dir() and any(p.glob("*.py")),
             "The stored programs are below .agent_runs/<run>/cache/ and are not part of the code repository."),
            ("input files", tracked, lambda p: p.is_file(),
             "These files are part of the repository or are written by earlier steps of the chain (see reports/r3_fb6/CHAIN.md).")):
        paths = list(paths)
        missing = [p for p in paths if not ok(p)]
        if missing:
            first = missing[0].relative_to(ROOT) if missing[0].is_relative_to(ROOT) else missing[0]
            lines.append(f"{len(missing)} of {len(paths)} {label} are missing or empty, the first is {first}. {hint}")
    if lines:
        raise SystemExit(f"{script}: the input data are not complete. Nothing was written.\n  " + "\n  ".join(lines))


def changed_task_files() -> list[str]:
    """Paths under tasks/python that differ between the pilot version and the final version of the tasks.

    Read from the stored list, in the order in which git printed them. Stops if the list is missing.
    """
    if not CHANGED_TASK_FILES.is_file():
        raise SystemExit(f"{CHANGED_TASK_FILES.relative_to(ROOT)} is missing. It holds the list of task files changed after "
                         "the pilot and is written by scripts/ext/fb6_changed_tasks.py from the git history. Nothing was written.")
    with open(CHANGED_TASK_FILES, encoding="utf-8", newline="") as f:
        paths = [r["path"] for r in csv.DictReader(f)]
    if not paths:
        raise SystemExit(f"{CHANGED_TASK_FILES.relative_to(ROOT)} holds no path. Nothing was written.")
    return paths
