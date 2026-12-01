#!/usr/bin/env python3
"""Write reports/r3_fb3/reqmap.md from reqmap_rules.csv and fb3_reqmap_exec.csv.

Every number in the report is computed here with the functions of
scripts/ext/fb3_reqmap.py, so that the text and the summary agree.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.fb3_reqmap import (N_BOOT, OUT, SEED, cls, draw_sample, read_rules,  # noqa: E402
                            summarize)

REPORT = OUT / "reqmap.md"
EXEC_CSV = OUT / "fb3_reqmap_exec.csv"


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def cell(d: dict, k: str) -> str:
    lo, hi = d["ci"][k]
    return f"{d['counts'][k]} ({pct(d['share'][k])}, {100 * lo:.1f} to {100 * hi:.1f})"


def short(q: str, n: int = 150) -> str:
    q = q.replace("|", "\\|").replace("\n", " ")
    return q if len(q) <= n else q[:n].rstrip() + " [...]"


def main() -> None:
    rows = read_rules()
    sample = draw_sample()
    allr = summarize(rows)
    beh = summarize(rows, "behavior")
    with open(EXEC_CSV, newline="", encoding="utf-8") as f:
        ex = list(csv.DictReader(f))
    exv = [r for r in ex if r["variant"] == "yes"]
    same = sum((r["read_hidden"] == ("yes" if r["hidden_failed"] else "no"))
               and (r["read_public"] == ("yes" if r["public_failed"] else "no")) for r in exv)
    same_h = sum(r["read_hidden"] == ("yes" if r["hidden_failed"] else "no") for r in exv)
    read_h_run_no = sum(r["read_hidden"] == "yes" and not r["hidden_failed"] for r in exv)
    read_no_run_h = sum(r["read_hidden"] == "no" and bool(r["hidden_failed"]) for r in exv)
    rep = [r for r in ex if r["runs"] not in ("", "1")]
    n_exec = sum(r["basis"] == "executed" for r in rows)
    findings = [r for r in rows if cls(r) != "hidden"]
    findings_exec = sum(r["basis"] == "executed" for r in findings)
    examples = [r for r in rows if r["kind"] == "example"]
    partial = sum("partial:" in r["note"] for r in rows)

    L = []
    A = L.append
    A("# Requirement mapping for a random sample of tasks")
    A("")
    A("Analysis added after the primary analysis (item 7). Written on 2026-11-23. Specification: "
      "`SPEC_added_analyses.md`, section 6, part \"How to sample the requirement mapping\", and section 11. "
      "Codebook: `reqmap_codebook.md`. This file is written by `scripts/ext/fb3_reqmap_report.py` from "
      "`reqmap_rules.csv`, and `python3 scripts/ext/fb3_reqmap.py summary` prints the same numbers.")
    A("")
    A("## Question")
    A("")
    A("The test functions of each task were assigned to the public and the hidden suite in turn, by their "
      "position in the source file. This does not guarantee that the hidden suite checks every rule that the "
      "description states. For a random sample of tasks, this analysis lists the rules of each description and "
      "marks for each rule whether a hidden test checks it, only a public test checks it, or no test checks it.")
    A("")
    A("## Sample")
    A("")
    A(f"The sample holds {len(sample)} tasks, 30 of the 201 new tasks (v2) and 15 of the 185 published tasks (v1). "
      f"The seed is {SEED}. The strata are the task set crossed with the ten categories.")
    A("")
    A("- v2. Three tasks per category, drawn without replacement.")
    A("- v1. One task per category, and a second task in five categories. The five categories were drawn at "
      "random from the ten with the same base seed and are DBS, DPS, FIO, SPT and WNT. The exact streams are in the "
      "header of `scripts/ext/fb3_reqmap.py`.")
    A("")
    A("The sample was drawn from `tasks/categories.json` and `tasks/categories_v2.json` alone, before any "
      "description, solution or test was opened. No task was replaced after the draw. "
      "`python3 scripts/ext/fb3_reqmap.py sample` repeats the draw.")
    A("")
    A("| Category | v1 tasks | v2 tasks |")
    A("|---|---|---|")
    for c in sorted({r["category"] for r in sample}):
        v1 = ", ".join(r["task"] for r in sample if r["set"] == "v1" and r["category"] == c)
        v2 = ", ".join(r["task"] for r in sample if r["set"] == "v2" and r["category"] == c)
        A(f"| {c} | {v1} | {v2} |")
    A("")
    A("## Method in short")
    A("")
    A("A rule is a single statement of behavior in the description that an implementation could ignore on its "
      "own. Qualifiers of a statement and named input classes are rules of their own. The worked example of a "
      "description is one rule. A suite checks a rule if at least one of its tests fails for an implementation "
      "that breaks this rule and nothing else. This implementation is one variant of the reference solution per "
      "rule, stored with the rule in `fb3_reqmap_tasks/taskNNN.txt`. `scripts/ext/fb3_reqmap_exec.py` applies each "
      "variant in a temporary directory and runs both suites on it. A mark has the basis `executed` when it is the "
      "result of such a run, and `read` when no variant was run.")
    A("")
    A("The codebook was tried on task291, task026 and task269 and then fixed. These three tasks are in the sample.")
    A("")
    A("## Results")
    A("")
    for title, res in (("All rules", allr), ("Without the worked examples", beh)):
        A(f"{title}. Count, share, and 95% interval of the share.")
        A("")
        A("| Set | Tasks | Rules | Rules per task | Checked by a hidden test | Checked by a public test only | "
          "Checked by no test |")
        A("|---|---|---|---|---|---|---|")
        for s in ("v1", "v2"):
            d = res[s]
            A(f"| {s} | {d['tasks']} | {d['rules']} | {d['rules_per_task_min']} to {d['rules_per_task_max']}, "
              f"median {d['rules_per_task_median']} | {cell(d, 'hidden')} | {cell(d, 'public_only')} | "
              f"{cell(d, 'none')} |")
        A("")
    A(f"The intervals are percentile intervals of a task bootstrap. The tasks of a set are drawn with "
      f"replacement and their rules are pooled, {N_BOOT:,} draws, `random.Random({SEED + 100})` for v1 and "
      f"`random.Random({SEED + 101})` for v2. The bootstrap treats the tasks of a set as one simple random sample "
      "and does not use the strata. The shares are not weighted by the size of the categories.")
    A("")
    A("Number of tasks, all rules.")
    A("")
    A("| Set | Tasks | With at least one rule that only a public test checks | With at least one rule that no test "
      "checks | With at least one rule of either kind | With every rule checked by a hidden test |")
    A("|---|---|---|---|---|---|")
    for s in ("v1", "v2"):
        d = allr[s]
        A(f"| {s} | {d['tasks']} | {d['tasks_public_only']} | {d['tasks_none']} | {d['tasks_either']} | "
          f"{d['tasks_all_hidden']} |")
    A("")
    A(f"The lowest share of hidden-checked rules in one task is {pct(allr['v1']['task_share_hidden_min'])} in v1 "
      f"and {pct(allr['v2']['task_share_hidden_min'])} in v2.")
    A("")
    A("Per task (all rules).")
    A("")
    A("| Task | Set | Category | Rules | Hidden | Public only | None |")
    A("|---|---|---|---|---|---|---|")
    for m in sample:
        rs = [r for r in rows if r["task"] == m["task"]]
        c = [sum(cls(r) == k for r in rs) for k in ("hidden", "public_only", "none")]
        A(f"| {m['task']} | {m['set']} | {m['category']} | {len(rs)} | {c[0]} | {c[1]} | {c[2]} |")
    A("")
    A("## Basis of the marks")
    A("")
    A(f"{n_exec} of the {len(rows)} marks rest on execution ({allr['v1']['executed']} of {allr['v1']['rules']} in "
      f"v1, {allr['v2']['executed']} of {allr['v2']['rules']} in v2). Of the {len(findings)} rules that are not "
      f"checked by a hidden test, {findings_exec} rest on execution. The other "
      f"{len(findings) - findings_exec} are worked examples of v1 tasks that were marked by reading.")
    A("")
    n_read = len(rows) - n_exec
    n_read_ex = sum(r["basis"] == "read" and r["kind"] == "example" for r in rows)
    A(f"The {n_read} marks by reading are {n_read_ex} worked examples and {n_read - n_read_ex} other rules "
      "(a time limit in task291 rule 11, and rules 1 and 14 of task264, whose variants loop or block until the "
      "180 s limit).")
    A("")
    A(f"The reader wrote a mark for every rule before the run. For the {len(exv)} executed rules, both marks of "
      f"the reader equal the run in {same} cases, and the hidden mark equals the run in {same_h} cases. In "
      f"{read_h_run_no} of the {len(exv) - same_h} other cases the reader had marked the rule as checked by a "
      f"hidden test and the run showed that it is not, in {read_no_run_h} the reverse. In the final file the run "
      "decides.")
    A("")
    A(f"{len(rep)} rules have tests that depend on threads or on a time limit. Their variants were run five "
      "times. In each case every run gave the same mark.")
    A("")
    A("| Task | Rule | Runs | Runs with a failing hidden test | Runs with a failing public test |")
    A("|---|---|---|---|---|")
    for r in rep:
        A(f"| {r['task']} | {r['rule']} | {r['runs']} | {r['hidden_fail_runs']} | {r['public_fail_runs']} |")
    A("")
    A("The mark of task301 rule 17 (public only) rests on a public test with a time limit of one second and may "
      "depend on the speed of the machine.")
    A("")
    A("## Worked examples")
    A("")
    for s in ("v1", "v2"):
        e = [r for r in examples if r["set"] == s]
        c = [sum(cls(r) == k for r in e) for k in ("hidden", "public_only", "none")]
        A(f"- {s}. {len(e)} of the {allr[s]['tasks']} sampled tasks have a worked example. A hidden test repeats "
          f"it in {c[0]} tasks, only a public test in {c[1]}, no test in {c[2]}.")
    A("")
    A("For an example the mark asks for a test with the same arguments. An example that no test repeats can "
      "still be covered by tests of the general rules with other arguments.")
    A("")
    A("## What these numbers can and cannot support")
    A("")
    A("- The sample is random within set and category, so the shares describe the two task sets and not a "
      "selection of weak tasks. The intervals are wide for v1, with 15 tasks.")
    A("- One reader listed the rules. The number of rules depends on how finely a sentence is split, and the "
      "codebook splits finely. A coarser split would give fewer rules and may give a higher share of rules "
      "that the hidden suite checks, because a rule with several parts counts as checked when one part is.")
    A("- One variant per rule. A rule marked as checked by a hidden test is checked in at least one way. "
      f"{partial} notes (the word `partial:` in the note column) name a stated part of such a rule that no "
      "hidden test exercises. These notes come from reading and are not complete.")
    A("- A rule marked `none` is a rule for which no test of either suite failed on the variant. For each of "
      "these rules the note names an input on which the variant and the reference differ. Two exceptions are "
      "stated in their notes: task269 rule 8 (two file names that differ only in case, which the file system "
      "of this machine cannot hold) and task264 rule 13 (a lock whose absence was not observable in the runs "
      "made).")
    A("- A rule that only a public test checks is not graded, since the hidden suite alone decides the grade. "
      "The model saw the first 80 lines of the public tests and received the output of the first failing "
      "public test with the second call, so some of these rules were shown to it as tests.")
    A("- The analysis does not say how often programs of the models break these rules. That is the subject of "
      "the reading of failing public tests in section 6 of the specification.")
    A("- No second reader has marked the rules yet. `reqmap_check.csv` holds 40 rules for a check by an author "
      f"(15 of the {sum(cls(r) == 'none' for r in rows)} rules marked `none`, drawn at random, and 25 drawn at "
      f"random from all other rules, seed {SEED}). The key is in `reqmap_check_key.csv`.")
    A("")
    A("## Observations outside the question")
    A("")
    A("- task311. The description as stored states one leading space in the third call of the worked example. "
      "The reference solution and the hidden test give three (note of rule 29).")
    A("- task323. The description does not name the exception for a ratio that is not an int. The public test "
      "expects TypeError (note of rule 25).")
    A("- task252. A hidden test rejects a bool opcode, which the description does not state (reported by the "
      "reading, not a rule of the list).")
    A("- task069. `task.yaml` is not strict YAML (an unquoted colon in the description). The quote check reads "
      "the text after the key in that case.")
    A("")
    A("## Departures from the task as specified")
    A("")
    A("- `reqmap_rules.csv` has two columns more than asked for, `kind` (behavior or example) and `note`.")
    A("- The option to run a variant five times was added to `fb3_reqmap_exec.py` after the main pass, for the "
      "six rules in the table above. The codebook text was not changed.")
    A("- In task372 rule 13 (\"several v1 values may appear\") the variant keeps the last value. A variant that "
      "keeps the first value would fail hidden tests. The rule is marked `none` under the variant that was "
      "chosen before the run, and the note says so.")
    A("- The same reader made the three trial tasks and the main pass. The main pass was done in five parts "
      "by task, each under the fixed codebook.")
    A("")
    A("## How to reproduce")
    A("")
    A("```")
    A("python3 scripts/ext/fb3_reqmap.py sample          # the draw")
    A("python3 scripts/ext/fb3_reqmap_exec.py all <dir>  # runs every variant, writes fb3_reqmap_exec.csv and reqmap_rules.csv")
    A("python3 scripts/ext/fb3_reqmap.py summary         # counts, shares, intervals, lists")
    A("python3 scripts/ext/fb3_reqmap_report.py          # this file")
    A("python3 scripts/ext/fb3_reqmap.py check           # the check sheet and its key")
    A("```")
    A("")
    A("`<dir>` is a work directory outside the repository. The run takes about 20 minutes. Every quote in the "
      "record files is compared with the description during the run.")
    A("")
    for k, title in (("public_only", "Rules that only a public test checks"),
                     ("none", "Rules that no test checks")):
        rs = [r for r in rows if cls(r) == k]
        A(f"## {title} ({len(rs)})")
        A("")
        A("Quotes longer than 150 characters are cut here. The full quote, the failing tests and the note are in "
          "`reqmap_rules.csv`.")
        A("")
        A("| Task | Set | Category | Rule | Kind | Basis | Quote |")
        A("|---|---|---|---|---|---|---|")
        for r in rs:
            A(f"| {r['task']} | {r['set']} | {r['category']} | {r['rule']} | {r['kind']} | {r['basis']} | "
              f"{short(r['quote'])} |")
        A("")
    REPORT.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {REPORT.name}: {len(L)} lines")


if __name__ == "__main__":
    main()
