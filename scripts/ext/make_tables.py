#!/usr/bin/env python3
"""Write the bodies of six result tables of the article as LaTeX files, from the report files.

Reads   reports/r3/r3_cells.csv, r3_config_summary.csv, r3_prompt_effect.csv, r3_reliability.csv,
        r3_bridge.csv, r3_bridge_equivalence.csv, xb_models.csv   (written by r3_stats.py and xb_stats.py)
        reports/r3_stats.md                                         (intervals and ranks as printed there)
        reports/r3_fb5/audit_sources_r5.csv                         (unrounded values of four columns of the ranking
                                                                     table, written by audit_sources_r5.py)
        reports/r3_fb5/correctness_c1_first_place_ties.csv          (share of resamples in which a model is alone in
                                                                     first place, written by fb5_correctness.py)
Writes  <out>/tab_correctness.tex   final hidden-test correctness of the 26 models
        <out>/tab_bridge.tex        the conference run and the rerun on the published tasks
        <out>/tab_reliability.tex   outcomes over five repetitions
        <out>/tab_ranks.tex         ranking of the panel models
        <out>/tab_crossbench.tex    CodeAssay beside HumanEval+ and MBPP+
        <out>/tab_categories.tex    pass rate by category and size tier

Every number comes from one of the files above. A share is computed as an exact ratio of counts and
rounded once, halves away from zero (scripts/ext/fb6_rounding.py). Values that a report file already
holds at the printed precision are copied as text. The four columns of the ranking table that come from
audit_sources_r5.csv are rounded once from the unrounded values of that file.

The tables of the article were made from these files and then edited: two header rows were reworded, a dagger
was added to some model names, and two rows of the rerun table were changed. The first-place column of the
ranking table holds the values under the tie rule of the article, the share of resamples in which a model is
alone in first place (reports/r3_fb5/correctness_c1_first_place_ties.csv, column alone_first_pct_2000). That
file stores the share with two decimals, which is exact for a count out of 2,000 resamples.
reports/r3_fb6/TABLES_AND_FIGURES.md, where present, lists the source of each printed table.

Run from the repository root:
    .venv/bin/python scripts/ext/make_tables.py --out <folder>
"""
from __future__ import annotations

import argparse
import csv
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb6_rounding import as_decimal, fmt, ratio  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
R3 = ROOT / "reports" / "r3"
SOURCES_R5 = ROOT / "reports" / "r3_fb5" / "audit_sources_r5.csv"      # written by scripts/ext/audit_sources_r5.py
TIES = ROOT / "reports" / "r3_fb5" / "correctness_c1_first_place_ties.csv"      # written by scripts/ext/fb5_correctness.py
OUT: Path | None = None      # set from --out

NAMES = {
    "deepseek-v4-pro": "DeepSeek V4 Pro", "deepseek-v4-flash": "DeepSeek V4 Flash",
    "qwen35-397b": "Qwen3.5 397B", "mistral-large-2512": "Mistral Large 2512",
    "llama4-maverick": "Llama 4 Maverick", "gpt-oss-120b": "gpt-oss-120b",
    "qwen3-coder-480b": "Qwen3 Coder 480B", "llama33-70b": "Llama 3.3 70B",
    "qwen36-35b": "Qwen3.6 35B", "gemma4-31b": "Gemma 4 31B",
    "nemotron35-lightning": "Nemotron 3.5 Lightning", "mistral-small-32": "Mistral Small 3.2",
    "gpt-oss-20b": "gpt-oss-20b", "qwen3-coder-next": "Qwen3 Coder Next",
    "ministral-14b": "Ministral 14B", "gemma3-4b": "Gemma 3 4B", "gemma3-12b": "Gemma 3 12B",
    "llama31-8b": "Llama 3.1 8B", "ling30-tiny": "Ling 3.0 Tiny",
    "bridge-gpt4o": "GPT-4o", "bridge-gpt4omini": "GPT-4o mini", "bridge-gpt56sol": "GPT-5.6-sol",
    "bridge-haiku45": "Claude Haiku 4.5", "bridge-sonnet45": "Claude Sonnet 4.5",
    "bridge-sonnet5": "Claude Sonnet 5", "bridge-gemini25": "Gemini 2.5 Flash",
}
GROUPS = [("large", "Large tier"), ("medium", "Medium tier"), ("small", "Small tier"),
          ("bridge", "Conference models")]


def rows(name: str) -> list[dict]:
    return list(csv.DictReader(open(R3 / name, encoding="utf-8")))


def report_rows(heading: str) -> list[list[str]]:
    """Cells of the table rows in one section of the statistics report (values as printed there)."""
    text = (R3.parent / "r3_stats.md").read_text(encoding="utf-8")
    sec = text.split(heading)[1]
    sec = sec.split("\n## ")[0].split("\n### ")[0]
    return [[x.strip() for x in ln.strip().strip("|").split("|")] for ln in sec.splitlines() if ln.startswith("|")]


def tex_num(x: str) -> str:
    """'+1.2' or '-0.9' as printed in the report, with a math sign."""
    return ("$+$" + x[1:]) if x.startswith("+") else ("$-$" + x[1:]) if x.startswith("-") else x


def tex_interval(x: str) -> str:
    a, b = x.split(" to ")
    return f"{tex_num(a)} to {tex_num(b)}"


def f1(x) -> str:
    """One decimal, rounded once, halves away from zero."""
    return fmt(x, 1)


def sgn(x) -> str:
    """One decimal with a math sign. The sign is that of the unrounded value, and zero has a plus sign."""
    return ("$+$" if x >= 0 else "$-$") + fmt(abs(x), 1)


def cell_rates() -> dict:
    """Pass rates from the cell-level file as exact ratios of counts, so that no value is rounded twice."""
    acc: dict = {}
    for r in rows("r3_cells.csv"):
        for ts in ("all", r["task_set"]):
            a = acc.setdefault((r["model"], r["prompt"], ts), [0, 0, 0])
            a[0] += 1
            a[1] += int(r["initial_hidden_pass"])
            a[2] += int(r["final_hidden_pass"])
    out = {}
    for (m, p), _ in {(k[0], k[1]): 0 for k in acc}.items():
        out[(m, p)] = {
            "initial_all_pct": ratio(acc[(m, p, "all")][1], acc[(m, p, "all")][0]),
            "final_all_pct": ratio(acc[(m, p, "all")][2], acc[(m, p, "all")][0]),
            "final_v1_pct": ratio(acc[(m, p, "v1")][2], acc[(m, p, "v1")][0]),
            "final_v2_pct": ratio(acc[(m, p, "v2")][2], acc[(m, p, "v2")][0]),
        }
    return out


def correctness() -> None:
    cfg = cell_rates()
    chk = {(r["model"], r["prompt"]): r for r in rows("r3_config_summary.csv")}
    for k, v in cfg.items():  # the cell-level rates must agree with the report file
        for c, x in v.items():
            assert abs(float(x) - float(chk[k][c])) < 0.006, (k, c, x, chk[k][c])
    for m in {k[0] for k in cfg}:
        cfg[(m, "diff")] = cfg[(m, "sec")]["final_all_pct"] - cfg[(m, "std")]["final_all_pct"]
    eff = {r["model"]: r for r in rows("r3_prompt_effect.csv")}
    ci = {c[0]: c[5] for c in report_rows("## 6. Standard versus secure prompt") if c[0] in NAMES and len(c) == 11}
    assert len(ci) == 26, len(ci)
    rel = {(r["model"], r["prompt"]): r for r in rows("r3_reliability.csv")}
    lines = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
             r" & \multicolumn{5}{c}{Standard prompt} & \multicolumn{3}{c}{Secure prompt} \\",
             r"\cmidrule(lr){2-6}\cmidrule(lr){7-9}",
             r"Model & Initial & Final & v1 & v2 & Mixed & Final & Diff. & 95\% interval \\", r"\midrule"]
    for g, title in GROUPS:
        lines.append(rf"\multicolumn{{9}}{{l}}{{\textit{{{title}}}}} \\")
        ms = [m for m in NAMES if eff[m]["group"] == g]
        ms.sort(key=lambda m: -float(cfg[(m, "std")]["final_all_pct"]))
        for m in ms:
            s, c, e = cfg[(m, "std")], cfg[(m, "sec")], eff[m]
            lines.append(" & ".join([
                NAMES[m], f1(s["initial_all_pct"]), f1(s["final_all_pct"]), f1(s["final_v1_pct"]),
                f1(s["final_v2_pct"]), rel[(m, "std")]["mixed"], f1(c["final_all_pct"]), sgn(cfg[(m, "diff")]),
                tex_interval(ci[m])]) + r" \\")
        lines.append(r"\addlinespace")
    lines[-1] = r"\bottomrule"
    lines.append(r"\end{tabular}")
    (OUT / "tab_correctness.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def bridge() -> None:
    b = {(r["model"], r["prompt"]): r for r in rows("r3_bridge.csv")}
    q = {(r["model"], r["prompt"]): r for r in rows("r3_bridge_equivalence.csv")}
    rp = {(c[0], c[1]): c for c in report_rows("### 8.2 Bridge arm minus r2") if c[0] in NAMES}
    assert len(rp) == 14, len(rp)
    lines = [r"\begin{tabular}{llrrrrrr}", r"\toprule",
             r"Model & Prompt & \multicolumn{1}{c}{Conf.} & \multicolumn{1}{c}{Rerun} & Rerun & Diff. & 90\% interval & Tasks differing \\",
             r" & & \multicolumn{1}{c}{run} & \multicolumn{1}{c}{mean} & range & & & conf. / rerun \\", r"\midrule"]
    for (m, p), r in b.items():
        e = q[(m, p)]
        lines.append(" & ".join([
            NAMES[m] if p == "std" else "", "standard" if p == "std" else "secure", r["r2_final_pass"],
            f1(r["bridge_final_mean"]), f"{r['bridge_final_min']} to {r['bridge_final_max']}", tex_num(rp[(m, p)][2]),
            tex_interval(rp[(m, p)][3]),
            f"{f1(e['tasks_differ_r2_vs_one_rep'])} / {f1(e['tasks_differ_between_reps'])}"]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (OUT / "tab_bridge.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def reliability() -> None:
    rel = {(r["model"], r["prompt"]): r for r in rows("r3_reliability.csv")}
    grp = {r["model"]: r["group"] for r in rows("r3_prompt_effect.csv")}
    lines = [r"\begin{tabular}{lrrrrrr}", r"\toprule",
             r"Model & Pass in all 5 & Fail in all 5 & Mixed & Stable (\%) & $\kappa$ & Passed per run \\", r"\midrule"]
    for g, title in GROUPS:
        lines.append(rf"\multicolumn{{7}}{{l}}{{\textit{{{title}}}}} \\")
        ms = [m for m in NAMES if grp[m] == g]
        ms.sort(key=lambda m: -float(rel[(m, "std")]["stable_share"]))
        for m in ms:
            r = rel[(m, "std")]
            n_tasks = int(r["pass_all5"]) + int(r["fail_all5"]) + int(r["mixed"])
            stable = Fraction(int(r["pass_all5"]) + int(r["fail_all5"]), n_tasks)      # exact, the file holds four decimals
            assert n_tasks == 386 and fmt(stable, 4) == r["stable_share"], (m, r["stable_share"])
            lines.append(" & ".join([NAMES[m], r["pass_all5"], r["fail_all5"], r["mixed"],
                                     fmt(100 * stable, 1), fmt(as_decimal(r["fleiss_kappa"]), 2),
                                     f"{r['final_pass_min']} to {r['final_pass_max']}"]) + r" \\")
        lines.append(r"\addlinespace")
    lines[-1] = r"\bottomrule"
    lines.append(r"\end{tabular}")
    (OUT / "tab_reliability.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def ranks() -> None:
    """Rank intervals under task resampling, parsed from section 12 of the statistics report, the share of
    resamples in which a model is alone in first place (reports/r3_fb5/correctness_c1_first_place_ties.csv), and
    four columns from reports/r3_fb5/audit_sources_r5.csv: the difference to the model of the next lower rank with its 95%
    interval over tasks, the pass rate under the strengthened suite H+, the drop from the hidden tests to H+ in
    the container with its 95% interval over tasks, and the rank under H+. Each value of these columns is
    rounded once from the unrounded source value."""
    text = (R3.parent / "r3_stats.md").read_text(encoding="utf-8")
    sec = text.split("## 12. Ranking uncertainty")[1].split("\n## ")[0]
    with open(SOURCES_R5, newline="", encoding="utf-8") as f:
        src = {r["key"]: r for r in csv.DictReader(f)}
    with open(TIES, newline="", encoding="utf-8") as f:
        alone = {r["model"]: r["alone_first_pct_2000"] for r in csv.DictReader(f)}
    lines = [r"\begin{tabular}{llrrrrrrrr}", r"\toprule",
             r"Model & Tier & Pass (\%) & Rank & 95\% rank interval & First place (\%) & Diff. to next & H+ (\%) & Drop & Rank H+ \\", r"\midrule"]
    cells = [c for c in ([x.strip() for x in ln.strip().strip("|").split("|")] for ln in sec.splitlines()) if len(c) == 6 and c[0] in NAMES]
    assert len(cells) == 19, len(cells)
    for i, c in enumerate(cells):
        slug = c[0]
        if i + 1 < len(cells):
            k = f"adjacent.r{i + 1:02d}"
            # the row of the source must be the pair of this model and the next one
            if f"rank {i + 1} ({slug}) and rank {i + 2} ({cells[i + 1][0]})" not in src[k + ".diff_pp"]["how"]:
                raise SystemExit(f"make_tables.py: {k} of audit_sources_r5.csv is not the pair of {slug} and {cells[i + 1][0]}")
            diff = (f"{fmt(src[k + '.diff_pp']['value'], 1)} ({tex_num(fmt(src[k + '.ci95_low']['value'], 1, True))} to "
                    f"{tex_num(fmt(src[k + '.ci95_high']['value'], 1, True))})")
        else:
            diff = ""
        h = f"hplus.{slug}."
        drop = (f"{fmt(src[h + 'drop_pp']['value'], 1)} ({fmt(src[h + 'drop_ci95_low']['value'], 1)} to "
                f"{fmt(src[h + 'drop_ci95_high']['value'], 1)})")
        lines.append(" & ".join([NAMES[slug], c[1], c[2], c[3], c[4], fmt(alone[slug], 1), diff, fmt(src[h + "hplus_pct"]["value"], 1), drop,
                                 src[h + "rank_hplus"]["value"]]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (OUT / "tab_ranks.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def crossbench() -> None:
    """CodeAssay against HumanEval+ and MBPP+ (xb_models.csv, written by scripts/ext/xb_stats.py)."""
    rs = rows("xb_models.csv")
    assert len(rs) == 19, len(rs)
    lines = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
             r" & \multicolumn{2}{c}{CodeAssay} & \multicolumn{3}{c}{HumanEval} & \multicolumn{3}{c}{MBPP} \\",
             r"\cmidrule(lr){2-3}\cmidrule(lr){4-6}\cmidrule(lr){7-9}",
             r"Model & \% & Rank & Base \% & Plus \% & Rank & Base \% & Plus \% & Rank \\", r"\midrule"]
    for r in rs:
        lines.append(" & ".join([NAMES[r["model"]], r["CodeAssay_final_%"], r["CodeAssay_rank"],
                                 r["HumanEval_base_%"], r["HumanEval+_%"], r["HumanEval+_rank"],
                                 r["MBPP_base_%"], r["MBPP+_%"], r["MBPP+_rank"]]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (OUT / "tab_crossbench.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


CATS = [("ADS", "Algorithms and Data Structures"), ("SPT", "String and Text Processing"),
        ("DPS", "Data Processing and Statistics"), ("FIO", "File I/O and System"),
        ("WNT", "Web and Networking"), ("CCA", "Concurrency and Async"), ("CAT", "Crypto, Auth and Tokens"),
        ("DBS", "Database and Storage"), ("TCQ", "Testing and Code Quality"), ("ODP", "OOP and Design Patterns")]


def categories() -> None:
    """Pass rate by category, task set and size tier (panel, standard prompt), from r3_cells.csv."""
    from collections import defaultdict
    n, k = defaultdict(int), defaultdict(int)
    for r in rows("r3_cells.csv"):
        if r["arm"] != "panel" or r["prompt"] != "std":
            continue
        for g in (r["group"], "all"):
            for c in (r["category"], "ALL"):
                n[(c, r["task_set"], g)] += 1
                k[(c, r["task_set"], g)] += int(r["final_hidden_pass"])
    assert n[("ALL", "v1", "all")] == 185 * 19 * 5 and n[("ALL", "v2", "all")] == 201 * 19 * 5
    cols = [(s, g) for s in ("v1", "v2") for g in ("large", "medium", "small", "all")]
    lines = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
             r" & \multicolumn{4}{c}{v1 tasks} & \multicolumn{4}{c}{v2 tasks} \\",
             r"\cmidrule(lr){2-5}\cmidrule(lr){6-9}",
             r"Category & Large & Medium & Small & All & Large & Medium & Small & All \\", r"\midrule"]
    for code, name in CATS + [("ALL", "All categories")]:
        if code == "ALL":
            lines.append(r"\midrule")
        lines.append(" & ".join([name] + [fmt(ratio(k[(code, s, g)], n[(code, s, g)]), 1) for s, g in cols]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (OUT / "tab_categories.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


TABLES = {"correctness": correctness, "bridge": bridge, "reliability": reliability, "ranks": ranks,
          "crossbench": crossbench, "categories": categories}


def main() -> None:
    global OUT
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True, help="folder for the table files (created if it does not exist)")
    a = ap.parse_args()
    need = [R3 / n for n in ("r3_cells.csv", "r3_config_summary.csv", "r3_prompt_effect.csv", "r3_reliability.csv", "r3_bridge.csv",
                             "r3_bridge_equivalence.csv", "xb_models.csv")] + [R3.parent / "r3_stats.md", SOURCES_R5, TIES]
    missing = [str(p.relative_to(ROOT)) for p in need if not p.is_file()]
    if missing:
        raise SystemExit("make_tables.py: input files are missing, nothing was written: " + ", ".join(missing))
    OUT = Path(a.out)
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in TABLES.values():
        fn()
    for name in TABLES:
        f = OUT / f"tab_{name}.tex"
        print(f, sum(1 for _ in open(f, encoding="utf-8")))


if __name__ == "__main__":
    main()
