#!/usr/bin/env python3
"""Two records for the check of the Results: the rules for missing and undefined values, and the denominators.

missing_values.csv, MISSING_VALUES.md
    One row per case without a regular value and per statistic that the case touches: the rule, the number of
    cases, the file and filter from which the number is counted, the script and line that applies the rule, and
    the places of the article and of its online supplement that print the count. That last column is kept by hand.
    scripts/ext/fb6_checklist.py checks that every label in it is a label of the text.
    Every number is counted here from the task-level and program-level tables. No number is typed. The line of
    a script is found by a search for a piece of the code, so that a moved line is followed and a removed line
    stops the script.

denominators.csv
    One row per denominator that the Results use: its definition, the count made here from the task-level
    tables, the file and filter that give the count, the value of the source that the numerical audit uses for
    the same denominator, whether the two agree, and the number of places of the manuscript at which the audit
    compares a printed value with that source.

The script stops with exit code 1 if an identity between the counts fails, if a count made here differs from
the audit source of the same denominator, or if a piece of code is not found.

Reads   reports/r3/r3_cells.csv, r3_items.csv, r3_reliability.csv, xb_models.csv
        reports/r3_fb5/tool_status.csv, validation_programs.csv, instrument_values.csv,
        correctness_c1_first_place_ties_summary.csv, audit_claims.csv and the audit sources named there
        reports/r3_fb3/regrade_idle_results.csv, mutation_scores.csv, protocol_c16_publiccheck.csv,
        pubfail_tests.csv, pubfail_classes.csv, excerpt_rerun files of reports/r3_fb5
        reports/r3_fb6/audit_sources_tables.csv (counts from the run records, written by fb6_audit_tables.py)
        reports/r3_fb7/transitions_pooled.csv, matched_count_summary.csv, extraction_rule_initial_pass.csv,
        extraction_rule_replies.csv (descriptions added later)
        the scripts whose lines are cited
Writes  reports/r3_fb6/missing_values.csv, MISSING_VALUES.md, denominators.csv

It was specified after the results of the study were known.
It computes no result of the article.

    .venv/bin/python scripts/ext/fb6_records.py        (about 5 seconds)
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
from fb5_audit import source_value  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
R3, FB3, FB5, FB6, FB7 = (ROOT / "reports" / n for n in ("r3", "r3_fb3", "r3_fb5", "r3_fb6", "r3_fb7"))


def read(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def line(script: str, piece: str) -> str:
    """`script:line` of the first line of the script that holds the piece of code."""
    path = ROOT / script
    for i, text in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if piece in text:
            return f"{script}:{i}"
    raise SystemExit(f"fb6_records.py: the code `{piece}` was not found in {script}. Nothing was written.")


def n(x: int) -> str:
    return f"{x:,}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.parse_args()
    need = [R3 / "r3_cells.csv", R3 / "r3_items.csv", R3 / "r3_reliability.csv", R3 / "xb_models.csv", FB5 / "tool_status.csv", FB5 / "validation_programs.csv",
            FB5 / "instrument_values.csv", FB5 / "correctness_c1_first_place_ties_summary.csv", FB5 / "audit_claims.csv", FB5 / "audit_sources_core.csv",
            FB5 / "excerpt_rerun_programs.csv", FB3 / "regrade_idle_results.csv", FB3 / "mutation_scores.csv", FB3 / "protocol_c16_publiccheck.csv",
            FB3 / "pubfail_tests.csv", FB3 / "pubfail_classes.csv", FB6 / "audit_sources_tables.csv",
            FB7 / "transitions_pooled.csv", FB7 / "matched_count_summary.csv", FB7 / "extraction_rule_initial_pass.csv", FB7 / "extraction_rule_replies.csv"]
    missing = [str(p.relative_to(ROOT)) for p in need if not p.is_file()]
    if missing:
        raise SystemExit("fb6_records.py: input files are missing, nothing was written: " + ", ".join(missing))

    cells = read(R3 / "r3_cells.csv")
    status = read(FB5 / "tool_status.csv")
    tab = {r["key"]: r["value"] for r in read(FB6 / "audit_sources_tables.csv")}
    T = {k: int(v) for k, v in tab.items() if re.fullmatch(r"\d+", v)}
    CELLS, STATUS, TABLES = "reports/r3/r3_cells.csv", "reports/r3_fb5/tool_status.csv", "reports/r3_fb6/audit_sources_tables.csv"
    fails: list[str] = []

    def must(name: str, ok: bool) -> None:
        if not ok:
            fails.append(name)

    # ---------------------------------------------------------------- counts from the cell table
    C = Counter()
    panel_pass = defaultdict(int)             # (model, task) -> passes of five, standard prompt
    pair_pass = defaultdict(int)              # (model, prompt, task) -> passes of five with the final program
    per_config = Counter()
    sets, cats, models, tiers = {}, defaultdict(set), {}, {}
    for r in cells:
        C["cells"] += 1
        present, fin, ini = r["program_present"] == "1", r["final_hidden_pass"] == "1", r["initial_hidden_pass"] == "1"
        C["program"] += present
        C["no_program"] += not present
        C["no_program_pass"] += (not present) and (fin or ini)
        C["pass"] += fin
        C["second_call"] += r["repair_attempted"] == "1"
        C["gradings_differ"] += r["final_hidden_pass"] != r["final_hidden_pass_regrade"]
        C["cells_" + r["arm"]] += 1
        C["pass_" + r["arm"]] += fin
        per_config[(r["model"], r["prompt"])] += 1
        pair_pass[(r["model"], r["prompt"], r["task"])] += fin
        sets[r["task"]] = r["task_set"]
        cats[(r["task_set"], r["category"])].add(r["task"])
        models[r["model"]] = r["arm"]
        tiers[r["model"]] = r["group"]
        if r["arm"] == "panel" and r["prompt"] == "std":
            panel_pass[(r["model"], r["task"])] += fin
    tasks = sorted(sets)
    panel = sorted(m for m, a in models.items() if a == "panel")
    conference = sorted(m for m, a in models.items() if a == "bridge")
    n_v1, n_v2 = sum(v == "v1" for v in sets.values()), sum(v == "v2" for v in sets.values())
    common52 = [t for t in tasks if all(panel_pass[(m, t)] == 5 for m in panel)]
    common77 = [t for t in tasks if all(panel_pass[(m, t)] >= 1 for m in panel)]
    counts19 = {s: Counter(sum(panel_pass[(m, t)] for t in tasks if s == "all" or sets[t] == s) for m in panel) for s in ("all", "v1", "v2")}
    ties19 = {s: sum(v - 1 for v in c.values() if v > 1) for s, c in counts19.items()}
    reps = sorted({r["rep"] for r in cells})
    prompts = sorted({r["prompt"] for r in cells})

    # ---------------------------------------------------------------- counts from the tool table
    S = Counter()
    noprog_where = Counter()
    for r in status:
        if r["program_present"] != "1":
            S["no_program"] += 1
            noprog_where[(r["model"], r["prompt"])] += 1
            must("a cell without a program has the state `no program` for every tool",
                 all(r[c] == "no program" for c in ("flake8_status", "radon_raw_status", "radon_cc_status", "bandit_status", "semgrep_status")))
            continue
        ok, passed = r["final_hidden_pass"] == "1", r["parses"] == "1"
        S["programs"] += 1
        S["pass"] += ok
        S["parses"] += passed
        S["not_parsed"] += not passed
        S["not_parsed_pass"] += (not passed) and ok
        S["content_" + r["content"]] += 1
        S["content_" + r["content"] + "_pass"] += ok
        S["parse_and_code"] += passed and r["content"] == "code"
        S["parse_no_code"] += passed and r["content"] != "code"
        S["panel_parse_and_code"] += passed and r["content"] == "code" and models[r["model"]] == "panel"
        S["panel_pass"] += ok and models[r["model"]] == "panel"
        for tool in ("flake8", "radon_raw", "radon_cc", "bandit", "semgrep"):
            st = r[tool + "_status"]
            S[f"{tool}.{st}"] += 1
            S[f"{tool}.not_analyzed_pass"] += ok and st != "analyzed"
        S["cc_missing_no_function"] += r["radon_cc_status"] == "missing" and r["radon_cc_detail"] == "no function or class"

    regrade = read(FB3 / "regrade_idle_results.csv")
    at_limit = [r for r in regrade if float(r["seconds"]) >= 179]
    at_limit_fail_first = sum(r["stored_first"] == "False" for r in at_limit)
    items = read(R3 / "r3_items.csv")
    undefined = Counter(r["task_set"] for r in items if r["discrimination"].strip() == "")
    kappa_undefined = sum(r["fleiss_kappa"].strip().lower() in ("", "nan") for r in read(R3 / "r3_reliability.csv"))
    mut = {r["suite"]: r for r in read(FB3 / "mutation_scores.csv") if r["task_set"] == "v2"}
    pc = {r["quantity"]: int(r["count"]) for r in read(FB3 / "protocol_c16_publiccheck.csv")}
    tie_text = next(r["value"] for r in read(FB5 / "correctness_c1_first_place_ties_summary.csv") if r["quantity"].startswith("draws with a tie at the top, 2,000 draws"))
    ties_top = int(tie_text.split(" ")[0])
    iv = {r["key"]: r["value"] for r in read(FB5 / "instrument_values.csv")}
    xb = read(R3 / "xb_models.csv")
    xb_ties = {c: sum(v - 1 for v in Counter(r[c] for r in xb).values() if v > 1) for c in ("CodeAssay_rank", "HumanEval+_rank", "MBPP+_rank")}
    pub_tests, pub_classes = read(FB3 / "pubfail_tests.csv"), read(FB3 / "pubfail_classes.csv")
    pub_strata = Counter(r["stratum"] for r in pub_classes)
    validation_rows = sum(1 for _ in read(FB5 / "validation_programs.csv"))
    excerpt_rows = sum(1 for _ in read(FB5 / "excerpt_rerun_programs.csv"))
    blocks = Counter(r["block"] for r in regrade)
    mixed_final = sum(0 < k < len(reps) for k in pair_pass.values())
    tr = {(r["group"], r["task_set"]): r for r in read(FB7 / "transitions_pooled.csv")}
    tr_all, tr_restart = tr[("all 52 configurations", "all")], tr[("all 52, only the pairs that hold a restarted cell", "all")]
    rule_pass = read(FB7 / "extraction_rule_initial_pass.csv")
    rule_replies = [r for r in read(FB7 / "extraction_rule_replies.csv") if r["reply"] == "first"]
    not_graded = ", ".join(f"{r['model']} {r['prompt']} {r['replies_not_graded_under_primary_rule']}" for r in rule_pass)
    mc = next(r for r in read(FB7 / "matched_count_summary.csv") if r["draw"] == "combined, simple random" and r["measure"] == "mcnemar_171")

    # ---------------------------------------------------------------- identities
    must("cells = programs + cells without a program", C["cells"] == C["program"] + C["no_program"])
    must("cell table and tool table hold the same cells", C["cells"] == len(status) and C["program"] == S["programs"] and C["no_program"] == S["no_program"])
    must("no cell without a program passes", C["no_program_pass"] == 0)
    must("programs = parse + do not parse", S["programs"] == S["parses"] + S["not_parsed"])
    must("programs that parse = hold code + hold no code", S["parses"] == S["parse_and_code"] + S["parse_no_code"])
    must("programs = code + path + text", S["programs"] == S["content_code"] + S["content_path"] + S["content_text"])
    for tool in ("flake8", "radon_raw", "radon_cc", "bandit", "semgrep"):
        must(f"{tool}: programs = analyzed + parse failure + tool failure + missing",
             S["programs"] == S[f"{tool}.analyzed"] + S[f"{tool}.parse_failure"] + S[f"{tool}.tool_failure"] + S[f"{tool}.missing"])
    must("cells and counts of the run records agree with the cell table",
         T["run.cells"] == C["cells"] and T["run.cells_with_program"] == C["program"] and T["run.cells_without_program"] == C["no_program"]
         and T["run.cells_second_call"] == C["second_call"] and T["run.gradings_differ"] == C["gradings_differ"])
    must("every configuration has the same number of cells", len(set(per_config.values())) == 1)
    must("ties among the 19 pass counts equal the stored values",
         [ties19["v1"], ties19["v2"], ties19["all"]] == [int(iv["c19_ties_v1"]), int(iv["c19_ties_v2"]), int(iv["c19_ties_all"])])
    must("the sample of failing public tests has 80 classified tests", len(pub_classes) == 80)
    must("pairs with a mixed final outcome in the cell table and in the table of the transitions agree",
         mixed_final == int(tr_all["mixed_final"]) and len(pair_pass) == int(tr_all["pairs"]))
    must("replies without a grade under the rule of the primary runs are the replies with another text",
         [r["replies_not_graded_under_primary_rule"] for r in rule_pass] == [r["primary_another_text"] for r in rule_replies])

    # ---------------------------------------------------------------- missing values
    where_np = ", ".join(f"{m} {p} {k}" for (m, p), k in sorted(noprog_where.items()))
    left_out = S["programs"] - S["parse_and_code"]
    M = []       # group, case, statistic, rule, count, counted_from, code, printed_in (kept by hand, see the head of the file)

    def row(group, case, statistic, rule, count, source, code, stated):
        M.append([group, case, statistic, rule, count, source, code, stated])

    G = "Cells without a program"
    row(G, "First reply at the output limit without a program, so that the cell has no final program", "Pass rate (initial and final), outcomes over the five repetitions, ranks",
        "The cell counts as a failure", f"{n(C['no_program'])} of {n(C['cells'])} cells ({where_np}); none passes",
        f"{CELLS}, program_present = 0", line("scripts/ext/r3_run.py", "absent = bool(st.get(\"model_no_program\"))"), "sec:protocol; supplement, part S4.3; supplement, part S4.4; supplement, tab:rules; supplement, tab:deviationsfull; supplement, tab:runrecord; supplement, tab:format (by prompt)")
    row(G, "The same cells", "Code measures and the table of the analysis tools", "No value. The cell is not among the programs that are measured",
        f"{n(S['no_program'])} cells; measured programs {n(S['programs'])}", f"{STATUS}, program_present = 0",
        line("scripts/ext/fb5_tools.py", "if task not in grades or grades[task][\"program_present\"] != \"True\":"), "sec:rq12; supplement, part S5.1; supplement, tab:toolacc")

    G = "Calls that failed at the provider"
    row(G, "First call fails at the provider or the network", "All outcomes", "The driver starts the task again. No reply exists, and no outcome is lost",
        f"{n(T['rule.first_failed_calls'])} failed first calls, {n(T['rule.first_failed_restart_events'])} of them followed by a logged restart event; "
        f"{n(T['run.failed_calls'])} failed calls in all ({n(T['run.failed_rate_limit'])} rate limit, {n(T['run.failed_connection'])} connection, "
        f"{n(T['run.failed_server_error'])} server error, {n(T['run.failed_timeout'])} timeout)",
        f"{TABLES}, keys rule.first_failed_calls, rule.first_failed_restart_events, run.failed_*",
        line("scripts/ext/r3_run.py", "reissue_task(t, \"repair_api_error\" if"), "sec:protocol; supplement, part S4.3; supplement, tab:rules; supplement, tab:deviationsfull; supplement, tab:runrecord (the count of the failed first calls is not printed)")
    row(G, "Second call fails at the provider", "Pass rate (initial and final)",
        "The whole task starts again and the first program is discarded. The cell takes the programs of the later start",
        f"{n(T['rule.second_failed_programs'])} discarded programs in {n(T['rule.second_failed_cells'])} cells",
        f"{TABLES}, keys rule.second_failed_programs, rule.second_failed_cells", line("scripts/ext/r3_run.py", "s[\"repair_api_error\"] = True"), "sec:protocol; tab:deviations; sec:threats; supplement, part S4.3; supplement, tab:rules; supplement, tab:deviationsfull")
    row(G, "Response with an empty body (no text and no finish reason)", "All outcomes",
        "After a first call the task starts again. After a second call the initial program stays the final program",
        f"{n(T['run.responses_empty_body'])} responses, {n(T['rule.first_empty_body_starts'])} after a first call and "
        f"{n(T['run.responses_empty_body'] - T['rule.first_empty_body_starts'])} after a second call; cells whose second response holds no text: {n(T['rule.second_no_text_cells'])}",
        f"{TABLES}, keys run.responses_empty_body, rule.first_empty_body_starts, rule.second_no_text_cells",
        line("scripts/agents/openrouter_agent.py", "\"empty_code\": not code,"), "tab:deviations; supplement, part S4.2; supplement, part S4.3; supplement, part SC; supplement, tab:rules; supplement, tab:deviationsfull; supplement, tab:runrecord; supplement, tab:format (by prompt)")

    G = "Time limits"
    row(G, "Grading run that exceeds 180 seconds", "Pass rate (initial and final)", "The program fails",
        f"Not stored per cell in the first grading, which keeps pass or fail only. In the serial second grading of {n(len(regrade))} programs, "
        f"{n(len(at_limit))} ran for 179 seconds or more, and {n(at_limit_fail_first)} of them are failures in the first grading",
        "reports/r3_fb3/regrade_idle_results.csv, seconds >= 179 (the rule of fb3_regrade_idle_report.py)", line("scripts/ext/r3_run.py", "except subprocess.TimeoutExpired:"), "not printed (rule: sec:grading; supplement, part S4.4)")
    row(G, "Public check during generation that exceeds 60 seconds", "Second call",
        "The check counts as failed, and the second call follows",
        f"Not stored as a count of its own. Cells whose check failed during generation while the initial program passes the public tests at grading: "
        f"{n(pc['public check failed during generation, initial program passes the public tests at grading'])}",
        "reports/r3_fb3/protocol_c16_publiccheck.csv, row 2", line("scripts/agents/openrouter_agent.py", "return False, \"[TIMEOUT: test execution exceeded limit]\""), "not printed (rule: sec:grading; supplement, part S4.4; supplement, tab:deviationsfull)")
    row(G, "Mutant whose test run reaches the time limit", "Mutation score of the v2 tasks",
        "Counted as detected in the reported score, and as undetected in one alternative score",
        f"{n(int(mut['hidden']['time_limit']))} of {n(int(mut['hidden']['total']))} mutants against the hidden suites, {n(int(mut['full']['time_limit']))} against the full suites",
        "reports/r3_fb3/mutation_scores.csv, task_set = v2, column time_limit", line("scripts/ext/fb3_mutation.py", "\"score_reported\", \"score_time_limit_undetected\""), "tab:mutants")

    G = "Programs that do not parse"
    row(G, "Final program that the Python parser rejects", "Pass rate", "Graded like every program",
        f"{n(S['not_parsed'])} of {n(S['programs'])} programs; {n(S['not_parsed_pass'])} of them pass", f"{STATUS}, parses = 0",
        line("scripts/ext/r3_run.py", "passed = p.returncode == 0"), "sec:rq12; supplement, part S5.1; supplement, tab:toolacc; supplement, tab:format (by prompt)")
    row(G, "The same programs", "Style, complexity and length", "These measures use passing programs only, so no such program enters",
        f"{n(S['not_parsed_pass'])} of the {n(S['pass'])} passing programs do not parse", f"{STATUS}, parses = 0 and final_hidden_pass = 1",
        line("scripts/ext/fb5_quality.py", "if r[\"final_hidden_pass\"] != \"1\":"), "not printed (rule: sec:analysis; supplement, part S4.6; supplement, part S5.1)")
    row(G, "The same programs", "Rates of scanner findings", "Left out of the denominator. A program without a result is not counted as a program without findings",
        f"denominator {n(S['parse_and_code'])} programs that parse and hold code; left out {n(left_out)} ({n(S['not_parsed'])} do not parse, {n(S['parse_no_code'])} parse and hold no code)",
        f"{STATUS}, parses = 1 and content = code", line("scripts/ext/fb5_tools.py", "k[\"parse_and_code\"] += 1"), "sec:rq12; supplement, part S5.1; supplement, tab:toolacc")

    G = "Replies that hold only a path or a line of text"
    row(G, "Stored final program that is only a file path", "Pass rate", "Graded as stored, so the cell fails in the primary analysis",
        f"{n(S['content_path'])} programs; {n(S['content_path_pass'])} pass", f"{STATUS}, content = path", line("scripts/ext/r3_stats.py", "def short_file(path: Path) -> str:"),
        "supplement, tab:format (by prompt, 197 and 200)")
    row(G, "Stored final program that is one short line of text and no code", "Pass rate", "Graded as stored",
        f"{n(S['content_text'])} programs; {n(S['content_text_pass'])} pass", f"{STATUS}, content = text", line("scripts/ext/r3_stats.py", "def short_file(path: Path) -> str:"), "supplement, tab:format (by prompt, 37 and 27)")
    row(G, "Both kinds", "Rates of scanner findings", "Hold no code and are left out of the denominator, also where the text parses as a Python expression",
        f"{n(S['content_path'] + S['content_text'])} programs, {n(S['parse_no_code'])} of them parse", f"{STATUS}, content in (path, text)",
        line("scripts/ext/fb5_tools.py", "\"holds_code\": int(content == \"code\")"), "sec:rq12; supplement, part S5.1; supplement, tab:toolacc")
    row(G, "Path-only replies of two models", "Difference between the prompts",
        "The primary analysis keeps the stored outcome. Limits of the difference and three other treatments are reported beside it",
        "see reports/r3_fb5/prompts_c8_limits.csv and audit_q2_treatments.csv (one row per model and treatment)", "reports/r3_fb5/prompts_c8_limits.csv",
        line("scripts/ext/fb5_prompts.py", "sets = [(\"path_only\", nc[\"std\"][\"path\"], nc[\"sec\"][\"path\"])]"), "sec:rq2; supplement, part S5.2; supplement, tab:extract")
    row(G, "First reply of a later run for which the rule of the primary runs gives another text than the stored program",
        "Initial pass rate of the later runs under the rule of the primary runs",
        "The text was not graded. The pass rate is given as a range, from all such replies counted as failures to all counted as passes",
        f"of {n(int(rule_pass[0]['cells']))} first replies per model and prompt: {not_graded}", "reports/r3_fb7/extraction_rule_initial_pass.csv, replies_not_graded_under_primary_rule",
        line("scripts/ext/fb7_extraction_rule.py", "run[\"primary_high\"] += (ok and kind in (SAME_PROGRAM, SAME_PATH)) or kind == OTHER"), "supplement, part S5.2 (the four replies of one model under the standard prompt)")

    G = "Failures of an analysis tool"
    names = {"flake8": "Flake8", "radon_raw": "Radon, line counts", "radon_cc": "Radon, complexity", "bandit": "Bandit", "semgrep": "Semgrep"}
    for tool, label in names.items():
        rule = {"flake8": "A program that Flake8 could not process has no style value",
                "radon_raw": "A program that Radon could not tokenize has no line counts",
                "radon_cc": "A program without a function or a class has no complexity value (state missing). A parse failure gives no value",
                "bandit": "A program that Bandit did not analyze has no Bandit value. It is not counted as a program without findings",
                "semgrep": "A file that Semgrep parsed in part keeps the state parse failure. Findings on a file that Python cannot parse do not enter a rate"}[tool]
        row(G, f"{label}: no result for a program", "Code measure of the tool", rule,
            f"analyzed {n(S[tool + '.analyzed'])}, parse failure {n(S[tool + '.parse_failure'])}, tool failure {n(S[tool + '.tool_failure'])}, "
            f"missing {n(S[tool + '.missing'])}; among the {n(S['pass'])} passing programs not analyzed: {n(S[tool + '.not_analyzed_pass'])}",
            f"{STATUS}, column {tool}_status", line("scripts/ext/fb5_tools.py", "STATES = (\"analyzed\", \"parse_failure\", \"tool_failure\", \"missing\")"), "supplement, tab:toolacc")

    G = "Two gradings that differ"
    row(G, "Final program whose two gradings on the hidden tests differ", "Pass rate", "The first grading is used",
        f"{n(C['gradings_differ'])} of {n(C['program'])} programs", f"{CELLS}, final_hidden_pass != final_hidden_pass_regrade",
        line("scripts/ext/r3_stats.py", "F[k - 1, i] = tf(g[\"final_hidden_pass\"])"), "sec:grading; tab:deviations; supplement, part S4.4; supplement, tab:deviationsfull; supplement, tab:runrecord")

    G = "Tied ranks"
    row(G, "Models with the same number of passed cells", "Rank columns of the ranking table and of the table of the other benchmarks",
        "Ranks are computed on whole pass counts. Tied models share the lower rank number (method min)",
        f"tied models beyond the first among the 19 panel models: all tasks {ties19['all']}, v1 {ties19['v1']}, v2 {ties19['v2']}; "
        f"in the rank columns of the other benchmarks: CodeAssay {xb_ties['CodeAssay_rank']}, HumanEval+ {xb_ties['HumanEval+_rank']}, MBPP+ {xb_ties['MBPP+_rank']}",
        f"{CELLS} (panel, standard prompt); reports/r3/xb_models.csv", line("scripts/ext/xb_stats.py", "rank_ca = stats.rankdata(-kfin.sum(axis=1), method=\"min\")"),
        "not printed (rule: sec:rq42)")
    row(G, "Bootstrap draw in which two models share the first place", "Share of draws in which a model is first",
        "The draw is counted as a tie and credited to no model", f"{n(ties_top)} of 2,000 draws",
        "reports/r3_fb5/correctness_c1_first_place_ties_summary.csv, row 1", line("scripts/ext/fb5_correctness.py", "tied = top.sum(axis=1) > 1"), "supplement, part S5.1 (as 0.9% of the 2,000 resamples)")
    row(G, "Bootstrap draw with tied models", "Rank intervals", "Ranks of a draw are computed with the method min on whole pass counts",
        "see the row above", "reports/r3_fb5/correctness_c1_first_place_ties.csv", line("scripts/ext/fb3_stats_c21.py", "base_rank = stats.rankdata(-D.stack(\"F\", \"std\").sum(axis=(1, 2)), method=\"min\").astype(int)"), "not printed")
    row(G, "Tied models in a rank correlation", "Kendall tau", "The variant tau-b is used, which corrects for ties, on whole pass counts",
        f"ties as in the first row of this group ({ties19['all']}, {ties19['v1']}, {ties19['v2']})", "reports/r3_fb5/instrument_values.csv, keys c19_ties_*",
        line("scripts/ext/fb3_stats_common.py", "return float(stats.kendalltau(codes(a), codes(b)).statistic)"), "not printed (rule: sec:analysis; supplement, part S4.6)")
    row(G, "Pairs of values with a difference of zero", "Wilcoxon signed-rank tests of the code measures",
        "Post hoc tests leave zero differences out. The tests between the prompts keep them in the ranking (Pratt)",
        "see reports/r3_fb5/quality_posthoc_summary.csv and quality_prompt_models.csv", "reports/r3_fb5/quality_posthoc_summary.csv",
        line("scripts/ext/fb5_quality.py", "zero_method=\"wilcox\""), "not printed (rule: supplement, part S4.6)")

    G = "Undefined indices"
    row(G, "Task with the same outcome in every cell of the panel", "Discrimination index of a task",
        "Undefined. The task is left out of the median and the mean of the index and is reported apart",
        f"{undefined['v1']} v1 tasks and {undefined['v2']} v2 tasks", "reports/r3/r3_items.csv, discrimination empty", line("scripts/ext/r3_stats.py", "disc = np.full(T, np.nan)"), "sec:rq41; supplement, part S5.4")
    row(G, "Configuration whose expected agreement is 1", "Fleiss kappa over the five repetitions", "Undefined, written as nan",
        f"{kappa_undefined} of {len(per_config)} configurations", "reports/r3/r3_reliability.csv, fleiss_kappa empty or nan", line("scripts/ext/r3_stats.py", "if p_e >= 1.0:"), "not printed")
    row(G, "Program without a function or a class", "Mean cyclomatic complexity", "No value",
        f"{n(S['cc_missing_no_function'])} programs", f"{STATUS}, radon_cc_status = missing", line("scripts/ext/fb5_tools.py", "\"missing\", \"no function or class\""), "supplement, tab:toolacc")
    row(G, "Model and task without a passing program", "Style, complexity and length per model",
        "No value for this model and task. The comparison of the models uses the tasks that every panel model passes",
        f"{len(common52)} tasks passed by every panel model in all five repetitions, {len(common77)} passed by every panel model at least once",
        f"{CELLS} (panel, standard prompt)", line("scripts/ext/fb5_quality.py", "self.sets = {\"S52\": np.all(kp == 5, axis=0), \"S77\": np.all(kp >= 1, axis=0),"), "sec:rq12; supplement, part S4.7; supplement, part S5.1; supplement, tab:permodel")

    G = "Statistics computed on a subset"
    row(G, "Programs that fail the hidden tests", "Style, complexity and length", "Left out. One value per model, prompt and task, as the mean over the passing repetitions",
        f"{n(S['pass'])} passing programs of {n(S['programs'])} ({n(S['panel_pass'])} of the panel)", f"{STATUS}, final_hidden_pass = 1",
        line("scripts/ext/fb5_quality.py", "if r[\"final_hidden_pass\"] != \"1\":"), "sec:rq11 (the count of the panel); supplement, part S5.1 (the count of the panel)")
    row(G, "Tasks that not every panel model passes", "Comparison of the models on the code measures", "Left out",
        f"{len(common52)} of {len(tasks)} tasks are used, all of them v1 tasks: {sum(sets[t] == 'v1' for t in common52)}", f"{CELLS} (panel, standard prompt)",
        line("scripts/ext/fb5_quality.py", "self.sets = {\"S52\": np.all(kp == 5, axis=0), \"S77\": np.all(kp >= 1, axis=0),"), "sec:rq12; supplement, part S5.1; supplement, tab:permodel")
    row(G, "v2 tasks", "Rerun of the conference models", "Left out. The comparison uses the published tasks, which the conference run covers",
        f"{n_v1} of {len(tasks)} tasks, {len(conference)} models", f"{CELLS}, arm = bridge, task_set = v1", line("scripts/ext/r3_stats.py", "def load_r2()"), "sec:rq32; tab:bridge; supplement, fig:bridge")
    row(G, "Failing public tests outside the sample", "Shares of the classes of failing public tests",
        "Estimated from a sample. The tests with the most cells are all taken, the others are drawn with at most two per task, and each test is weighted by the inverse of its chance of selection",
        f"{len(pub_classes)} of {len(pub_tests)} tests ({', '.join(f'{k} {v}' for k, v in sorted(pub_strata.items()))})",
        "reports/r3_fb3/pubfail_tests.csv, pubfail_classes.csv; weights in reports/r3_fb6/pubfail_inclusion_tests.csv", line("scripts/ext/fb3_pubfail.py", "rng = random.Random(SEED)"), "tab:assess; sec:analysis; sec:rq11; supplement, part S4.6; supplement, part S5.1")
    row(G, "Programs outside the serial second grading", "Agreement of two gradings under serial conditions",
        "All programs of a combination with mixed outcomes, and a random sample of the others",
        f"{n(len(regrade))} programs: block 1 {n(blocks['1'])}, block 2 {n(blocks['2'])}", "reports/r3_fb3/regrade_idle_results.csv", line("scripts/ext/fb3_regrade_idle.py", "rng = random.Random(SEED)"), "sec:grading; tab:deviations; sec:threats; supplement, part S4.4 (with the two blocks); supplement, part S4.7; supplement, tab:deviationsfull")
    row(G, "Programs that fail or hold no code", "Counts of input checks under the two prompts", "Left out",
        f"{n(validation_rows)} programs of the panel are used", "reports/r3_fb5/validation_programs.csv, rows", line("scripts/ext/fb5_validation.py", "SEED = 5318407"), "not printed (rule: supplement, part S4.6)")
    row(G, "Pairs of configuration and task that hold a cell whose initial program is a replacement after a restart",
        "States of the initial and the final programs over the five repetitions", "Kept. The counts without these pairs are reported beside the counts of all pairs",
        f"{n(int(tr_restart['pairs']))} of {n(int(tr_all['pairs']))} pairs", "reports/r3_fb7/transitions_pooled.csv, row of the pairs that hold a restarted cell, task set all",
        line("scripts/ext/fb7_transitions.py", "(\"all 52, only the pairs that hold a restarted cell\", np.ones(C, dtype=bool), restarted),"), "sec:rq31 (the 20,072 pairs); supplement, part S5.3")
    row(G, "Tasks outside a random subset of the combined set", "Pairs of models separated at an equal number of tasks",
        "Left out of the subset. The mean and the middle 95% of the counts over the subsets are reported",
        f"{n(int(mc['subsets']))} subsets of {mc['tasks_used']} of the {mc['tasks_drawn_from']} tasks, drawn without replacement",
        "reports/r3_fb7/matched_count_summary.csv, row combined, simple random", line("scripts/ext/fb7_matched_count.py", "simple_sets = [rng.choice(ia, size=N_TASKS, replace=False) for _ in range(NSUB)]"), "sec:rq41; supplement, part S4.6; supplement, part S5.4")
    row(G, "The one graded run of the model that was removed from the panel", "All statistics", "In no statistic. Its count is stated once",
        f"{T['removed.tasks_passed']} of {T['removed.tasks']} tasks passed", f"{TABLES}, keys removed.*", line("scripts/ext/fb6_audit_tables.py", "REMOVED = ROOT"), "supplement, part S4.2")

    # ---------------------------------------------------------------- denominators
    claims = read(FB5 / "audit_claims.csv")
    places = Counter()
    for c in claims:
        places[(c["source_file"], c["source_select"], c["source_column"])] += 1
        if c["check_file"]:
            places[(c["check_file"], c["check_select"], c["check_column"])] += 1
    CORE, R4s = "reports/r3_fb5/audit_sources_core.csv", "reports/r3_fb5/audit_sources_r4.csv"
    D = []

    def den(name, definition, used_by, count, source, audit=None):
        a_val, agree, k = "", "", 0
        if audit:
            v, _t, _r = source_value(*audit)
            a_val = format(v, "f")
            agree = "yes" if v == count else "NO"
            must(f"denominator {name}: count {count}, audit source {a_val}", agree == "yes")
            k = places[audit]
        D.append([name, definition, used_by, count, source, "; ".join(audit) if audit else "", a_val, agree, k])

    core = lambda key: (CORE, f"key={key}", "value")      # noqa: E731
    den("tasks", "tasks of the benchmark", "all pass rates on all tasks", len(tasks), f"{CELLS}, distinct task", core("den.tasks"))
    den("v1 tasks", "published tasks", "pass rates on v1, rerun of the conference models", n_v1, f"{CELLS}, task_set = v1", core("den.v1"))
    den("v2 tasks", "new tasks", "pass rates on v2", n_v2, f"{CELLS}, task_set = v2", core("den.v2"))
    den("models", "models with primary runs", "pooled counts over all runs", len(models), f"{CELLS}, distinct model", core("den.models"))
    den("panel models", "open-weight models of the panel", "ranks, rank correlations, tiers, pooled panel values", len(panel), f"{CELLS}, arm = panel", core("den.panel"))
    den("conference models", "models of the conference study", "rerun", len(conference), f"{CELLS}, arm = bridge", core("den.conference"))
    for t in ("large", "medium", "small"):
        den(f"panel models, {t} tier", f"panel models of the {t} tier", "tier means, category by tier", sum(tiers[m] == t for m in panel), f"{CELLS}, arm = panel, group = {t}", core(f"den.tier.{t}"))
    den("prompts", "prompts", "difference between the prompts", len(prompts), f"{CELLS}, distinct prompt")
    den("repetitions", "repetitions of a configuration", "every pass rate is a mean over them", len(reps), f"{CELLS}, distinct rep", core("den.reps"))
    den("runs", "model times prompt times repetition", "record of the runs", len(models) * len(prompts) * len(reps), f"{CELLS}, distinct model, prompt, rep",
        ("reports/r3_fb5/audit_sources_out.csv", "key=restated.runs", "value"))
    den("configurations", "model times prompt", "stability over repetitions", len(per_config), f"{CELLS}, distinct model, prompt", core("den.configs"))
    den("configurations of the panel", "panel model times prompt", "stability", sum(models[m] == "panel" for m, _p in per_config), f"{CELLS}, arm = panel", core("den.panel_configs"))
    den("configurations of the conference models", "conference model times prompt", "rerun", sum(models[m] == "bridge" for m, _p in per_config), f"{CELLS}, arm = bridge", core("den.conference_configs"))
    den("cells", "one task in one run", "pooled pass rate, record of the runs", C["cells"], f"{CELLS}, rows", core("den.cells"))
    den("cells of one configuration", "five repetitions times 386 tasks", "pass rate of a model under a prompt", next(iter(per_config.values())), f"{CELLS}, rows of one model and prompt", core("den.cells_config"))
    den("cells of the panel", "panel, both prompts", "pooled panel values", C["cells_panel"], f"{CELLS}, arm = panel", core("den.cells_panel"))
    den("cells of the panel under one prompt", "panel, one prompt", "pooled panel pass rate", C["cells_panel"] // len(prompts), f"{CELLS}, arm = panel, one prompt", core("den.cells_panel_prompt"))
    den("pairs of panel models", "19 times 18 over 2", "pairwise tests, Holm families", len(panel) * (len(panel) - 1) // 2, f"{CELLS}, arm = panel", core("den.pairs"))
    den("pairs of configuration and task", "configurations times tasks", "majority outcomes, mixed outcomes", len(per_config) * len(tasks), f"{CELLS}", core("den.pairs_config_task"))
    den("pairs of panel model and task under one prompt", "19 times 386", "task-level comparisons", len(panel) * len(tasks), f"{CELLS}", core("den.pairs_model_task_panel"))
    den("final programs", "cells with a final program", "code measures, table of the tools", C["program"], f"{CELLS}, program_present = 1", core("den.programs"))
    den("cells without a program", "cells with no final program", "counted as failures", C["no_program"], f"{CELLS}, program_present = 0", core("den.cells_without_program"))
    den("cells with a second call", "cells in which a second call took place", "second-call statistics", C["second_call"], f"{CELLS}, repair_attempted = 1", (TABLES, "key=run.cells_second_call", "value"))
    den("passing programs", "final programs that pass the hidden tests", "style, complexity, length", S["pass"], f"{STATUS}, final_hidden_pass = 1",
        ("reports/r3_fb5/tool_table.csv", "models=all 26 models;programs=programs that pass the hidden tests;tool=Python parser (ast.parse)", "programs_measured"))
    den("passing programs of the panel", "the same for the panel", "code measures of the panel", S["panel_pass"], f"{STATUS}, panel, final_hidden_pass = 1",
        ("reports/r3_fb5/tool_table.csv", "models=panel (19 models);programs=programs that pass the hidden tests;tool=Python parser (ast.parse)", "programs_measured"))
    den("programs that parse", "final programs that the Python parser accepts", "table of the tools", S["parses"], f"{STATUS}, parses = 1",
        ("reports/r3_fb5/tool_table.csv", "models=all 26 models;programs=all final programs;tool=Python parser (ast.parse)", "analyzed"))
    den("programs that parse and hold code", "denominator of every scanner rate", "rates of Bandit and Semgrep findings", S["parse_and_code"], f"{STATUS}, parses = 1, content = code",
        ("reports/r3_fb5/tool_table.csv", "models=all 26 models;programs=all final programs;tool=Python parser (ast.parse)", "analyzed_and_holds_code"))
    den("programs of the panel that parse and hold code", "the same for the panel", "scanner rates of the panel", S["panel_parse_and_code"], f"{STATUS}, panel, parses = 1, content = code",
        ("reports/r3_fb5/tool_table.csv", "models=panel (19 models);programs=all final programs;tool=Python parser (ast.parse)", "analyzed_and_holds_code"))
    den("common tasks", "tasks that every panel model passes in all five repetitions, standard prompt", "comparison of the models on code measures", len(common52), f"{CELLS}, panel, standard prompt", core("den.common52"))
    den("categories per task set", "categories", "category tables and figure", len({c for _s, c in cats}), f"{CELLS}, distinct category", core("den.categories_per_set"))
    den("tasks per category, v1, smallest", "smallest category of the v1 tasks", "cells of the category figure", min(len(v) for (s, _c), v in cats.items() if s == "v1"), f"{CELLS}",
        ("reports/r3_fb5/audit_sources_rq11.csv", "key=cat.v1_tasks_min", "value"))
    den("tasks per category, v1, largest", "largest category of the v1 tasks", "cells of the category figure", max(len(v) for (s, _c), v in cats.items() if s == "v1"), f"{CELLS}",
        ("reports/r3_fb5/audit_sources_rq11.csv", "key=cat.v1_tasks_max", "value"))
    den("tasks per category, v2, smallest", "smallest category of the v2 tasks", "cells of the category figure", min(len(v) for (s, _c), v in cats.items() if s == "v2"), f"{CELLS}",
        ("reports/r3_fb5/audit_sources_rq11.csv", "key=cat.v2_tasks_min", "value"))
    den("tasks per category, v2, largest", "largest category of the v2 tasks", "cells of the category figure", max(len(v) for (s, _c), v in cats.items() if s == "v2"), f"{CELLS}",
        ("reports/r3_fb5/audit_sources_rq11.csv", "key=cat.v2_tasks_max", "value"))
    den("responses", "calls that returned a response", "record of the runs", T["run.responses"], f"{TABLES}, key run.responses (counted from the event records)",
        ("reports/r3/r3_runs.csv", "", "sum(api_calls)"))
    den("calls", "responses and failed calls", "share of failed calls", T["run.responses"] + T["run.failed_calls"], f"{TABLES}, run.responses + run.failed_calls",
        ("reports/r3_fb5/audit_sources_out.csv", "key=calls.all", "value"))
    den("failing public tests", "public tests that fail for a program which passes the hidden tests", "frame of the sample of 80 tests", len(pub_tests), "reports/r3_fb3/pubfail_tests.csv, rows")
    den("classified failing public tests", "tests of the sample", "shares of the classes", len(pub_classes), "reports/r3_fb3/pubfail_classes.csv, rows")
    den("mutants of the v2 tasks", "mutants run against the suites", "mutation score", int(mut["hidden"]["total"]), "reports/r3_fb3/mutation_scores.csv, task_set = v2, total")
    den("programs of the serial second grading", "programs graded again one at a time", "agreement of gradings", len(regrade), "reports/r3_fb3/regrade_idle_results.csv, rows")
    den("programs of the excerpt rerun", "initial programs run again on the whole public test file", "excerpt check", excerpt_rows, "reports/r3_fb5/excerpt_rerun_programs.csv, rows")
    den("pairs with a mixed final outcome", "pairs of configuration and task that pass in some repetitions and fail in others, final program",
        "share of these pairs without a second call", mixed_final, f"{CELLS}, passes of the final program per model, prompt and task between 1 and 4",
        ("reports/r3_fb7/transitions_pooled.csv", "group=all 52 configurations;task_set=all", "mixed_final"))
    den("first replies of one model in the later runs", "two prompts times five later runs times 386 tasks", "replies with the same text under both extraction rules",
        len(prompts) * next(iter(per_config.values())), f"{CELLS}, rows of one model and prompt, times the prompts",
        ("reports/r3_fb7/extraction_rule_replies.csv", "model=qwen36-35b;reply=first", "sum(replies_of_the_kept_start)"))
    den("problems of HumanEval+", "problems with a graded sample for every model", "agreement with the other benchmarks", int(source_value(R4s, "key=r4.humaneval_plus_problems", "value")[0]),
        "reports/r3_fb5/audit_sources_r4.csv (counted from the run records of the public benchmarks by fb5_audit_sources.py)", (R4s, "key=r4.humaneval_plus_problems", "value"))
    den("problems of MBPP+", "problems with a graded sample for every model", "agreement with the other benchmarks", int(source_value(R4s, "key=r4.mbpp_plus_problems", "value")[0]),
        "reports/r3_fb5/audit_sources_r4.csv (counted from the run records of the public benchmarks by fb5_audit_sources.py)", (R4s, "key=r4.mbpp_plus_problems", "value"))

    if fails:
        raise SystemExit("fb6_records.py: a check failed, nothing was written:\n  " + "\n  ".join(sorted(set(fails))))

    FB6.mkdir(parents=True, exist_ok=True)
    mhead = ["group", "case", "statistic", "rule", "count", "counted_from", "script_and_line", "printed_in_the_final_text"]
    with open(FB6 / "missing_values.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(mhead)
        w.writerows(M)
    with open(FB6 / "denominators.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["denominator", "definition", "used_by", "count", "counted_from", "audit_source", "value_of_the_audit_source", "agree", "places_compared_by_the_audit"])
        w.writerows(D)

    L = ["# Rules for missing and undefined values", "",
         "This file is written by `scripts/ext/fb6_records.py`. The same rows are in `missing_values.csv`.", "",
         "## Scope", "",
         "How each case without a regular value enters each statistic of the article. One row per case and statistic, with the number of cases and the "
         "line of the script that applies the rule. The numbers are counted by the script from the task-level and program-level tables each time it runs. "
         "The record was written after the results of the study were known. It describes the rules "
         "of the analysis as it was run and changes none of them.", "",
         "## Columns", "",
         "| Column | Content |", "|---|---|",
         "| Case | Kind of missing or undefined value |", "| Statistic | Statistic that the rule concerns |",
         "| Rule | What the value is set to, or that the unit is left out |", "| Count | Number of cases |",
         "| Counted from | File and filter that give the count |", "| Script and line | Where the rule is applied |",
         "| Printed in the final text | Where the final text prints the count. A label of a section, table or figure of the article stands alone. A part, table or figure of "
         "the online supplement is marked `supplement`. `not printed` means that the final text does not print the count. Where the text states the rule without the count, "
         "the places of the rule follow in brackets. The column is kept by hand and was read against the final text of the article and of its supplement |", ""]
    group = None
    for g, case, stat, rule, count, source, code, stated in M:
        if g != group:
            L += ["", f"## {g}", "", "| Case | Statistic | Rule | Count | Counted from | Script and line | Printed in the final text |", "|---|---|---|---|---|---|---|"]
            group = g
        L.append("| " + " | ".join(str(x).replace("|", "/") for x in (case, stat, rule, count, f"`{source}`" if " " not in source else source, f"`{code}`", stated)) + " |")
    L += ["", "## Identities that the script checks", "",
          f"- Cells: {n(C['cells'])} = {n(C['program'])} with a final program + {n(C['no_program'])} without.",
          f"- Programs: {n(S['programs'])} = {n(S['parses'])} that parse + {n(S['not_parsed'])} that do not parse.",
          f"- Programs that parse: {n(S['parses'])} = {n(S['parse_and_code'])} that hold code + {n(S['parse_no_code'])} that hold no code.",
          f"- Programs by content: {n(S['programs'])} = {n(S['content_code'])} code + {n(S['content_path'])} path + {n(S['content_text'])} text.",
          "- For each of the five tool columns: programs = analyzed + parse failure + tool failure + missing.",
          "- The cell table, the tool table and the counts from the run records give the same numbers of cells, programs, cells without a program, "
          "cells with a second call, and programs with two differing gradings.",
          "- The ties among the 19 pass counts equal the stored values of `instrument_values.csv`.", "",
          "The script stops without writing if one of them fails.", ""]
    (FB6 / "MISSING_VALUES.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote missing_values.csv and MISSING_VALUES.md ({len(M)} rows) and denominators.csv ({len(D)} rows, "
          f"{sum(1 for d in D if d[7] == 'yes')} equal to their audit source, {sum(1 for d in D if d[7] == '')} without an audit source)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
