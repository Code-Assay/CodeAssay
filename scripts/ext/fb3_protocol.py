#!/usr/bin/env python3
"""Protocol and grading analyses added after the primary analysis (items 3, 7, 13, 14, 15, 16, 17).

Specification: reports/r3_fb3/SPEC_added_analyses.md, sections 6, 7, 8, 9 and 12.

Reads   configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json
        .agent_runs/r3-<slug>-<std|sec>-rep<k>/{grades.csv,events.jsonl,cache/}   (260 primary runs)
        tasks/python/<task>/{src,tests_public,tests_hidden}/*.py                  (pattern search only)
        reports/r3/{r3_config_summary,r3_reliability,r3_prompt_effect}.csv        (reproduction checks only)
Writes  reports/r3_fb3/protocol.md
        reports/r3_fb3/protocol_*.csv
        reports/r3_fb3/NUMBERS_P.md

No program is executed and no test suite is run. All grades are the stored ones.
The only random numbers are the task draws of the matched estimate for item 14
(SEED_C14, NBOOT draws). All tests are exact. No timestamp is written, so a rerun on
the same corpus gives the same bytes.

Run from the worktree root:  .venv/bin/python scripts/ext/fb3_protocol.py
"""
from __future__ import annotations

import csv
import io
import re
import sys
import tokenize
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fb3_protocol_load as L  # noqa: E402

ROOT = L.ROOT
OUT = ROOT / "reports" / "r3_fb3"
REPORT = OUT / "protocol.md"
NUMBERS = OUT / "NUMBERS_P.md"
SEED_C14 = 20261123      # task draws of the matched estimate (item 14)
NBOOT = 2000             # draws for 95% intervals, as in the specification
CELLS_PER_CONFIG = 1930  # 386 tasks times 5 repetitions
# Panel models closest to the three pilot models (deepseek-chat-v3-0324, mistral-small-2603,
# qwen3-coder-30b). The choice was made after the results were known. It is an illustration.
RELATED = ["deepseek-v4-flash", "mistral-small-32", "qwen3-coder-next"]
# Seconds. The public check during generation has a limit of 60 s (PYTEST_TIMEOUT_S default of the agent).
LIMIT_LO, LIMIT_HI = 60.0, 62.0

MD: list[str] = []
A = MD.append
NUM: list[list] = []
CHECKS: list[list] = []
PAIR_DIFFS: dict[str, list[str]] = {}


def pct(x: float, d: int = 1) -> str:
    return f"{100 * x:.{d}f}"


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def num(item: str, quantity: str, value, unit: str, sample: str, source: str, prelim: str = "",
        note: str = "") -> None:
    NUM.append([item, quantity, value, unit, sample, source, prelim, note])


def check(name: str, expected, got, source: str) -> bool:
    ok = expected == got
    CHECKS.append([name, expected, got, "yes" if ok else "NO", source])
    return ok


# ---------------------------------------------------------------- pattern rules (item 13)

# Rule N (narrow). The list of the preliminary check.
PAT_STREAM = re.compile(r"\bprint\s*\(|\binput\s*\(|sys\.stdout|sys\.stderr|sys\.stdin")
PAT_FILE = re.compile(r"\bopen\s*\(|\.write_text\s*\(|\.read_text\s*\(|\.write_bytes\s*\(|\.read_bytes\s*\(|os\.remove|"
                      r"os\.replace|os\.rename|shutil\.|tempfile\.|\.mkdir\s*\(|os\.makedirs|\.unlink\s*\(|os\.fsync")
PAT_DB = re.compile(r"sqlite3\.connect")
PAT_LOG = re.compile(r"\blogging\.")
PAT_NET = re.compile(r"\bsocket\.")
# Rule W (wide). Rule N plus calls that list directories or read file metadata.
PAT_FILE_WIDE = re.compile(r"os\.walk|os\.listdir|os\.scandir|\.iterdir\s*\(|\.rglob\s*\(|\bglob\.i?glob\s*\(|"
                           r"os\.path\.(exists|isfile|isdir|getsize|getmtime)|\.is_file\s*\(|\.is_dir\s*\(|"
                           r"os\.stat\s*\(|os\.open\s*\(|os\.unlink|os\.rmdir|os\.chmod|os\.utime")
PAT_TEST_CAPTURE = re.compile(r"capsys|capfd|redirect_stdout|sys\.stdout|sys\.stdin")
PAT_TEST_FILE = re.compile(r"tmp_path|tmpdir|tempfile|\bopen\s*\(|\.write_text\s*\(|\.read_text\s*\(")
PATTERN_TEXT = [
    ("stream (print, standard input or output)", PAT_STREAM.pattern),
    ("file system, rule N", PAT_FILE.pattern),
    ("database", PAT_DB.pattern),
    ("logging", PAT_LOG.pattern),
    ("network", PAT_NET.pattern),
    ("file system, added by rule W", PAT_FILE_WIDE.pattern),
    ("tests capture output", PAT_TEST_CAPTURE.pattern),
    ("tests use files", PAT_TEST_FILE.pattern),
]


def code_only(src: str) -> tuple[str, bool]:
    """Source without comments and without string literals. Returns (text, parsed).

    If the text cannot be tokenized as Python, the raw text is returned with parsed False.
    """
    out = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type in (tokenize.COMMENT, tokenize.STRING, tokenize.FSTRING_MIDDLE):
                continue
            if tok.type in (tokenize.NEWLINE, tokenize.NL):
                out.append("\n")
            elif tok.type in (tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
                continue
            else:
                out.append(tok.string)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return src, False
    # join without spaces, so that "os . path" is still found; names are separated by line breaks only
    # where the source had them, which is enough for the patterns above
    text = ""
    for s in out:
        if text and (text[-1].isalnum() or text[-1] == "_") and s and (s[0].isalnum() or s[0] == "_"):
            text += " "
        text += s
    return text, True


def io_flags(text: str) -> dict[str, bool]:
    f = {"stream": bool(PAT_STREAM.search(text)), "file": bool(PAT_FILE.search(text)),
         "db": bool(PAT_DB.search(text)), "log": bool(PAT_LOG.search(text)), "net": bool(PAT_NET.search(text)),
         "file_wide": bool(PAT_FILE_WIDE.search(text))}
    f["N"] = f["file"] or f["db"] or f["log"] or f["net"]
    f["W"] = f["N"] or f["file_wide"]
    return f


def read_dir(d: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in sorted(d.glob("*.py")))


PATH_ONLY = re.compile(r"^[\w./\\-]+\.py$")


def short_file(path: Path) -> str:
    """Class of a stored program that holds no code. Same rule as r3_stats.py: 'path', 'text' or ''."""
    try:
        if path.stat().st_size > 200:
            return ""
        s = path.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return ""
    if PATH_ONLY.match(s):
        return "path"
    if "\n" not in s and len(s) < 80 and "def " not in s and "import" not in s:
        return "text"
    return ""


# ---------------------------------------------------------------- main

def main() -> None:  # noqa: C901
    from fb6_inputs import files, need, primary_runs
    need("fb3_protocol.py", records=files(primary_runs(), "grades.csv", "events.jsonl"), programs=[r / "cache" for r in primary_runs()])
    C = L.load_corpus()
    models, tasks, cat, tset, tidx, G, S = C["models"], C["tasks"], C["cat"], C["tset"], C["tidx"], C["G"], C["S"]
    T = len(tasks)
    meta = {m["slug"]: m for m in models}
    slugs = [m["slug"] for m in models]
    panel = [s for s in slugs if meta[s]["arm"] == "panel"]
    bridge = [s for s in slugs if meta[s]["arm"] == "bridge"]
    v1 = np.array([tset[t] == "v1" for t in tasks])
    v2 = ~v1
    sets = {"all": np.ones(T, dtype=bool), "v1": v1, "v2": v2}
    configs = [(s, p) for s in slugs for p in L.PROMPTS]
    pconfigs = [(s, p) for s in panel for p in L.PROMPTS]

    fh = {c: G[c]["final_hidden_pass"] for c in configs}
    fh2 = {c: G[c]["final_hidden_pass_regrade"] for c in configs}
    fp = {c: G[c]["final_public_pass"] for c in configs}
    ih = {c: G[c]["attempt1_hidden_pass"] for c in configs}
    ip = {c: G[c]["attempt1_public_pass"] for c in configs}
    rp = {c: G[c]["repair_attempted"] for c in configs}
    pres = {c: G[c]["program_present"] for c in configs}
    both = {c: fh[c] & fp[c] for c in configs}

    def stack(d: dict, cs: list) -> np.ndarray:
        return np.stack([d[c] for c in cs])

    def order_of(rates: dict[str, float], ms: list[str]) -> list[str]:
        return sorted(ms, key=lambda s: (-rates[s], slugs.index(s)))

    def pair_counts(passes: dict[str, np.ndarray], mask: np.ndarray) -> tuple[int, int, set, set]:
        """passes: slug -> (5, T) boolean. Returns counts of the 171 panel pairs with Holm p < 0.05 under the
        exact sign-flip test on per-task pass counts and under the exact McNemar test on the majority outcome."""
        pairs = list(combinations(panel, 2))
        k = {s: passes[s][:, mask].sum(axis=0) for s in panel}
        ps = [L.signflip_exact(k[a] - k[b]) for a, b in pairs]
        pm = [L.mcnemar_exact(k[a] >= 3, k[b] >= 3)[2] for a, b in pairs]
        hs, hm = L.holm(ps), L.holm(pm)
        sep_s = {pairs[i] for i in range(len(pairs)) if hs[i] < 0.05}
        sep_m = {pairs[i] for i in range(len(pairs)) if hm[i] < 0.05}
        return len(sep_s), len(sep_m), sep_s, sep_m

    A("# Protocol and grading analyses added after the primary analysis")
    A("")
    A("Generated by `scripts/ext/fb3_protocol.py` from the stored grades and event logs of the 260 primary r3 runs. "
      "Do not edit by hand. Specification: `reports/r3_fb3/SPEC_added_analyses.md`, sections 6, 7, 8, 9 and 12.")
    A("")
    A("No program was executed and no test suite was run for this report. Every grade is the stored one. "
      "All analyses here are sensitivity checks or descriptive counts that were added later, when the "
      "results of the first analysis were known.")
    A("")
    A(f"Corpus: {len(slugs)} models ({len(panel)} panel models, {len(bridge)} conference models), 2 prompts, "
      f"5 repetitions, {T} tasks ({int(v1.sum())} published v1 tasks, {int(v2.sum())} new v2 tasks).")
    A("")

    # ================================================================ 0. reproduction
    n_cells = len(configs) * 5 * T
    n_prog = int(sum(pres[c].sum() for c in configs))
    n_dis = int(sum((fh[c] != fh2[c]).sum() for c in configs))
    ev = C["n_events"]
    check("primary runs", 260, len(configs) * 5, "manuscript")
    check("cells", 100360, n_cells, "the article text")
    check("cells with a final program", 100302, n_prog, "the article text")
    check("cells without a program", 58, n_cells - n_prog, "the article text")
    check("responses (api_call events)", 134982, ev.get("api_call", 0), "reports/r3_stats.md")
    check("failed calls (api_error events)", 7889, ev.get("api_error", 0), "the article text")
    check("driver_reissue events", 7758, ev.get("driver_reissue", 0), "the article text")
    check("programs with differing double gradings", 8, n_dis, "the article text")

    def read_rows(name: str) -> list[dict]:
        with open(ROOT / "reports" / "r3" / name, encoding="utf-8") as f:
            return list(csv.DictReader(f))

    bad = 0
    for r in read_rows("r3_config_summary.csv"):
        c = (r["model"], r["prompt"])
        for name, mask in sets.items():
            if f"{100 * fh[c][:, mask].mean():.2f}" != r[f"final_{name}_pct"]:
                bad += 1
            if f"{100 * ih[c][:, mask].mean():.2f}" != r[f"initial_{name}_pct"]:
                bad += 1
    check("pass rates of 52 configurations, final and initial, all, v1, v2 (values that differ)", 0, bad,
          "reports/r3/r3_config_summary.csv")
    bad = 0
    mixed_final = {}
    mixed_initial = {}
    mixed_both = {}
    for c in configs:
        k = fh[c].sum(axis=0)
        mixed_final[c] = int(np.sum((k > 0) & (k < 5)))
        k = ih[c].sum(axis=0)
        mixed_initial[c] = int(np.sum((k > 0) & (k < 5)))
        k = both[c].sum(axis=0)
        mixed_both[c] = int(np.sum((k > 0) & (k < 5)))
    for r in read_rows("r3_reliability.csv"):
        c = (r["model"], r["prompt"])
        bad += int(mixed_final[c] != int(r["mixed"])) + int(mixed_initial[c] != int(r["mixed_initial"]))
    check("mixed counts of 52 configurations, final and initial (values that differ)", 0, bad,
          "reports/r3/r3_reliability.csv")
    med52 = float(np.median([mixed_final[c] for c in configs])) / T
    check("median share of tasks with mixed outcomes, 52 configurations, percent", "13.5", pct(med52),
          "the article text")
    P_rp, P_ih, P_fh = stack(rp, pconfigs), stack(ih, pconfigs), stack(fh, pconfigs)
    check("panel, both prompts: cells with a second call", 28426, int(P_rp.sum()), "the article text")
    check("of these, initial program passes hidden", 3800, int((P_rp & P_ih).sum()), "the article text")
    check("of these, final still passes", 2753, int((P_rp & P_ih & P_fh).sum()), "the article text")
    check("of these, final no longer passes", 1047, int((P_rp & P_ih & ~P_fh).sum()), "the article text")
    check("failing initial turned into passing final", 3681, int((P_rp & ~P_ih & P_fh).sum()), "the article text")
    std_fh = {s: fh[(s, "std")] for s in slugs}
    sec_fh = {s: fh[(s, "sec")] for s in slugs}
    base_pairs = {}
    for p, d in (("std", std_fh), ("sec", sec_fh)):
        for name, mask in sets.items():
            base_pairs[(p, name)] = pair_counts(d, mask)
    check("pairs separated, McNemar on majority, standard prompt, all tasks", 138, base_pairs[("std", "all")][1],
          "manuscript, reports/r3/r3_pairwise.csv")
    check("pairs separated, McNemar on majority, standard prompt, v1", 100, base_pairs[("std", "v1")][1], "manuscript")
    check("pairs separated, McNemar on majority, standard prompt, v2", 132, base_pairs[("std", "v2")][1], "manuscript")
    check("pairs separated, exact sign-flip, standard prompt, all tasks", 144, base_pairs[("std", "all")][0],
          "specification section 3 (preliminary)")
    check("pairs separated, exact sign-flip, standard prompt, v1", 108, base_pairs[("std", "v1")][0],
          "specification section 3 (preliminary)")
    check("pairs separated, exact sign-flip, standard prompt, v2", 143, base_pairs[("std", "v2")][0],
          "specification section 3 (preliminary)")
    check("pairs separated, exact sign-flip, secure prompt, all tasks", 146, base_pairs[("sec", "all")][0],
          "specification section 3 (preliminary)")
    check("pairs separated, McNemar on majority, secure prompt, all tasks", 140, base_pairs[("sec", "all")][1],
          "specification section 3 (preliminary)")
    groups = {"large": [s for s in panel if meta[s]["tier"] == "large"],
              "medium": [s for s in panel if meta[s]["tier"] == "medium"],
              "small": [s for s in panel if meta[s]["tier"] == "small"],
              "panel": panel, "conference": bridge}

    def ceiling(ms: list[str], reps: list[int], mask: np.ndarray) -> int:
        ok = np.ones(T, dtype=bool)
        for s in ms:
            for k in reps:
                ok &= fh[(s, "std")][k - 1]
        return int((ok & mask).sum())

    for g, e1, e2 in (("large", 129, 16), ("medium", 98, 7), ("small", 59, 1), ("panel", 52, 0),
                      ("conference", 114, 17)):
        check(f"ceiling tasks, {g}, five repetitions, v1", e1, ceiling(groups[g], L.REPS, v1), "manuscript table at 2360")
        check(f"ceiling tasks, {g}, five repetitions, v2", e2, ceiling(groups[g], L.REPS, v2), "manuscript table at 2360")
    pm_v1 = float(np.mean([fh[(s, "std")][:, v1].mean() for s in panel]))
    pm_v2 = float(np.mean([fh[(s, "std")][:, v2].mean() for s in panel]))
    check("mean pass rate of the panel, standard prompt, v1, percent", "84.1", pct(pm_v1), "the article text")
    check("mean pass rate of the panel, standard prompt, v2, percent", "37.7", pct(pm_v2), "the article text")

    # ================================================================ 1. item 7
    A("## 1. Item 7. Grade on both parts of the suite")
    A("")
    A("A cell passes under the stricter grade if its final program passes the hidden tests and the public tests "
      "at grading (`final_hidden_pass` and `final_public_pass` of `grades.csv`). The public tests were shown to "
      "the model in part and decided whether a second call was made, so this grade is not a measure on unseen "
      "tests. A cell without a program fails under both grades.")
    A("")
    rows7 = []
    rate_h = {}
    rate_b = {}
    for c in configs:
        s, p = c
        for name, mask in sets.items():
            n = int(mask.sum()) * 5
            h = int(fh[c][:, mask].sum())
            b = int(both[c][:, mask].sum())
            sc = int(rp[c][:, mask].sum())
            hpf_sc = int((fh[c] & ~fp[c] & rp[c])[:, mask].sum())
            rows7.append([s, meta[s]["arm"], meta[s]["group"], p, name, n, h, b, f"{100 * h / n:.2f}",
                          f"{100 * b / n:.2f}", f"{100 * (h - b) / n:.2f}", sc, f"{100 * sc / n:.2f}", h - b, hpf_sc])
            rate_h[(s, p, name)] = h / n
            rate_b[(s, p, name)] = b / n
    write_csv("protocol_c7_rates.csv",
              ["model", "arm", "group", "prompt", "task_set", "cells", "pass_hidden", "pass_hidden_and_public",
               "hidden_pct", "both_pct", "drop_pp", "second_call_cells", "second_call_pct",
               "pass_hidden_fail_public", "of_these_with_second_call"], rows7)

    scopes = [("Panel, both prompts", pconfigs, "all"), ("Panel, standard prompt", [(s, "std") for s in panel], "all"),
              ("Panel, secure prompt", [(s, "sec") for s in panel], "all"),
              ("Panel, both prompts, v1 tasks", pconfigs, "v1"), ("Panel, both prompts, v2 tasks", pconfigs, "v2"),
              ("Panel, standard prompt, v1 tasks", [(s, "std") for s in panel], "v1"),
              ("Panel, standard prompt, v2 tasks", [(s, "std") for s in panel], "v2"),
              ("Conference models, both prompts", [(s, p) for s in bridge for p in L.PROMPTS], "all"),
              ("All 26 models, both prompts", configs, "all")]
    grp_rows = []
    tw_rows = []
    md1 = []
    md2 = []
    md3 = []
    for label, cs, name in scopes:
        mask = sets[name]
        Fh, Fp, Ih, Ip, Rp, Pr = (stack(d, cs)[:, :, mask] for d in (fh, fp, ih, ip, rp, pres))
        n = Fh.size
        h = int(Fh.sum())
        hpf = int((Fh & ~Fp).sum())
        hpf_sc = int((Fh & ~Fp & Rp).sum())
        sc = int(Rp.sum())
        h_sc = int((Fh & Rp).sum())
        grp_rows.append([label, n, h, hpf, f"{100 * hpf / h:.2f}", f"{100 * h / n:.2f}", f"{100 * (h - hpf) / n:.2f}",
                         f"{100 * hpf / n:.2f}", sc, f"{100 * sc / n:.2f}", h_sc, hpf_sc, f"{100 * hpf_sc / h_sc:.2f}",
                         hpf - hpf_sc])
        md1.append([label, f"{n:,}", f"{h:,}", f"{hpf:,} ({100 * hpf / h:.1f}%)", f"{100 * h / n:.2f}",
                    f"{100 * (h - hpf) / n:.2f}", f"{100 * hpf / n:.2f}"])
        md2.append([label, f"{sc:,} ({100 * sc / n:.1f}%)", f"{h_sc:,}", f"{hpf_sc:,} ({100 * hpf_sc / h_sc:.1f}%)",
                    hpf - hpf_sc])
        for prog, pp, hh in (("initial", Ip, Ih), ("final", Fp, Fh)):
            a, b_, c_, d_ = int((pp & hh).sum()), int((pp & ~hh).sum()), int((~pp & hh).sum()), int((~pp & ~hh).sum())
            tw_rows.append([label, prog, n, a, b_, c_, d_, int((~Pr).sum())])
            md3.append([label, prog, f"{a:,}", f"{b_:,}", f"{c_:,}", f"{d_:,}"])
        if label == "Panel, both prompts":
            num("7", "final programs that pass the hidden tests", h, "cells", "panel, both prompts, all tasks, 5 repetitions",
                "protocol_c7_groups.csv, row 1, pass_hidden", "43,955")
            num("7", "of these, fail at least one public test at grading", hpf, "cells", "same",
                "protocol_c7_groups.csv, row 1, pass_hidden_fail_public", "2,699")
            num("7", "share of passing programs that fail a public test", f"{100 * hpf / h:.1f}", "percent", "same",
                "protocol_c7_groups.csv, row 1, share_of_passes_pct", "6.1")
            num("7", "pass rate on the hidden tests", f"{100 * h / n:.2f}", "percent", "same",
                "protocol_c7_groups.csv, row 1, hidden_pct", "59.93")
            num("7", "pass rate on hidden and public tests", f"{100 * (h - hpf) / n:.2f}", "percent", "same",
                "protocol_c7_groups.csv, row 1, both_pct", "56.25")
            num("7", "drop from the hidden grade to the grade on both parts", f"{100 * hpf / n:.2f}", "points", "same",
                "protocol_c7_groups.csv, row 1, drop_pp", "3.68")
            num("7", "cells with a second call", sc, "cells", "same", "protocol_c7_groups.csv, row 1, second_call_cells",
                "28,426 (manuscript)")
            num("7", "passing final programs in cells with a second call", h_sc, "cells", "same",
                "protocol_c7_groups.csv, row 1, pass_hidden_in_second_call_cells", "6,434")
            num("7", "of these, fail a public test", hpf_sc, "cells", "same",
                "protocol_c7_groups.csv, row 1, fail_public_in_second_call_cells", "2,695")
            num("7", "share of passing programs in second-call cells that fail a public test",
                f"{100 * hpf_sc / h_sc:.1f}", "percent", "same", "protocol_c7_groups.csv, row 1", "41.9")
            num("7", "passing programs that fail a public test in cells without a second call", hpf - hpf_sc, "cells",
                "same", "protocol_c7_groups.csv, row 1, fail_public_without_second_call", "4")
            a, b_, c_, d_ = tw_rows[-2][3:7]
            num("7", "initial programs: pass public and hidden / pass public, fail hidden / fail public, pass hidden / "
                "fail both", f"{a} / {b_} / {c_} / {d_}", "cells", "panel, both prompts, all tasks; public and hidden "
                "result at grading; cells without a program count as fail both",
                "protocol_c7_twobytwo.csv, row 1", "37,530 / 7,397 / 3,791 / 24,622")
            a, b_, c_, d_ = tw_rows[-1][3:7]
            num("7", "final programs: same four classes", f"{a} / {b_} / {c_} / {d_}", "cells", "same",
                "protocol_c7_twobytwo.csv, row 2")
        if label == "Panel, standard prompt":
            num("7", "pass rate on the hidden tests", f"{100 * h / n:.2f}", "percent", "panel, standard prompt, all tasks",
                "protocol_c7_groups.csv, row 2", "59.96")
            num("7", "pass rate on hidden and public tests", f"{100 * (h - hpf) / n:.2f}", "percent", "same",
                "protocol_c7_groups.csv, row 2", "56.28")
            num("7", "passing programs that fail a public test", f"{hpf} ({100 * hpf / h:.1f}%)", "cells", "same",
                "protocol_c7_groups.csv, row 2", "1,350 (6.1%)")
        if label in ("Panel, both prompts, v1 tasks", "Panel, both prompts, v2 tasks"):
            nm = label[-8:-6]
            pre = {"v1": ("892 (3.0%)", "83.47", "80.94"), "v2": ("1,807 (12.4%)", "38.27", "33.53")}[nm]
            num("7", f"passing programs that fail a public test, {nm} tasks", f"{hpf} ({100 * hpf / h:.1f}%)", "cells",
                f"panel, both prompts, {nm} tasks", "protocol_c7_groups.csv", pre[0])
            num("7", f"pass rate on the hidden tests, {nm} tasks", f"{100 * h / n:.2f}", "percent",
                f"panel, both prompts, {nm} tasks", "protocol_c7_groups.csv", pre[1])
            num("7", f"pass rate on hidden and public tests, {nm} tasks", f"{100 * (h - hpf) / n:.2f}", "percent",
                f"panel, both prompts, {nm} tasks", "protocol_c7_groups.csv", pre[2])
    write_csv("protocol_c7_groups.csv",
              ["scope", "cells", "pass_hidden", "pass_hidden_fail_public", "share_of_passes_pct", "hidden_pct",
               "both_pct", "drop_pp", "second_call_cells", "second_call_pct", "pass_hidden_in_second_call_cells",
               "fail_public_in_second_call_cells", "share_in_second_call_cells_pct",
               "fail_public_without_second_call"], grp_rows)
    write_csv("protocol_c7_twobytwo.csv",
              ["scope", "program", "cells", "public_pass_hidden_pass", "public_pass_hidden_fail",
               "public_fail_hidden_pass", "public_fail_hidden_fail", "cells_without_program"], tw_rows)
    A(L.md_table(["Scope", "Cells", "Pass hidden", "Of these, fail public", "Hidden pass rate %",
                  "Pass rate on both parts %", "Drop, points"], md1))
    A("")
    A("The pattern \"passes hidden, fails public\" by whether the cell had a second call. A cell without a second "
      "call kept a program that had passed the public check during generation, so the pattern can occur there "
      "only if the public result at grading differs from the one during generation.")
    A("")
    A(L.md_table(["Scope", "Cells with a second call", "Of these, pass hidden", "Of these, fail public",
                  "Pass hidden and fail public without a second call"], md2))
    A("")
    A("Two-by-two tables of the public result against the hidden result, both at grading. Initial programs are "
      "the programs of the first call, before any feedback. Cells without a program are in the last column.")
    A("")
    A(L.md_table(["Scope", "Program", "Public pass, hidden pass", "Public pass, hidden fail",
                  "Public fail, hidden pass", "Public fail, hidden fail"], md3))
    A("")

    # per model, panel
    for p in L.PROMPTS:
        rh = {s: rate_h[(s, p, "all")] for s in panel}
        rb = {s: rate_b[(s, p, "all")] for s in panel}
        oh, ob = order_of(rh, panel), order_of(rb, panel)
        rows = []
        for s in oh:
            c = (s, p)
            rows.append([s, meta[s]["tier"], pct(rh[s]), pct(rb[s]), f"{100 * (rh[s] - rb[s]):.1f}",
                         pct(rp[c].mean()), pct(rate_h[(s, p, "v1")]), pct(rate_b[(s, p, "v1")]),
                         pct(rate_h[(s, p, "v2")]), pct(rate_b[(s, p, "v2")]), oh.index(s) + 1, ob.index(s) + 1])
        A(f"Panel models, {L.VARIANT[p]} prompt, in the order of the hidden grade. \"Second call\" is the share of "
          "the model's cells with a second call.")
        A("")
        A(L.md_table(["Model", "Tier", "Hidden, all", "Both, all", "Drop", "Second call %", "Hidden, v1", "Both, v1",
                      "Hidden, v2", "Both, v2", "Rank hidden", "Rank both"], rows))
        A("")
        drops = {s: 100 * (rh[s] - rb[s]) for s in panel}
        lo_s, hi_s = min(drops, key=drops.get), max(drops, key=drops.get)
        scs = {s: 100 * rp[(s, p)].mean() for s in panel}
        lo_c, hi_c = min(scs, key=scs.get), max(scs, key=scs.get)
        if p == "std":
            num("7", "smallest and largest drop for one panel model",
                f"{drops[lo_s]:.1f} ({lo_s}) to {drops[hi_s]:.1f} ({hi_s})", "points", "panel, standard prompt, all tasks",
                "protocol_c7_rates.csv, drop_pp", "1.4 (Gemma 4 31B) to 7.1 (Llama 4 Maverick)")
            num("7", "smallest and largest share of second-call cells for one panel model",
                f"{scs[lo_c]:.1f} ({lo_c}) to {scs[hi_c]:.1f} ({hi_c})", "percent", "panel, standard prompt, all tasks",
                "protocol_c7_rates.csv, second_call_pct", "9.6 (Gemma 4 31B) to 71.7 (Gemma 3 4B)")
            num("7", "panel models whose rank differs between the two grades",
                sum(1 for s in panel if oh.index(s) != ob.index(s)), "models", "panel, standard prompt, all tasks",
                "protocol.md, section 1, table of panel models", "ranks 7 to 9 and 16 to 17 change")
            tau_drop_sc = L.kendall_b([drops[s] for s in panel], [scs[s] for s in panel])
            num("7", "Kendall's tau-b between the drop and the share of second-call cells over models",
                f"{tau_drop_sc:.3f}", "", "panel, standard prompt, all tasks", "protocol.md, section 1")
            A(f"Over the 19 models, Kendall's tau-b between the drop and the share of second-call cells is "
              f"{tau_drop_sc:.3f} (standard prompt).")
            A("")

    both_std = {s: both[(s, "std")] for s in slugs}
    both_sec = {s: both[(s, "sec")] for s in slugs}
    ord_rows = []
    md = []
    for p, dh, db in (("std", std_fh, both_std), ("sec", sec_fh, both_sec)):
        for name, mask in sets.items():
            tau = L.kendall_b([rate_h[(s, p, name)] for s in panel], [rate_b[(s, p, name)] for s in panel])
            ns_h, nm_h, ss_h, sm_h = base_pairs[(p, name)]
            ns_b, nm_b, ss_b, sm_b = pair_counts(db, mask)
            ord_rows.append([p, name, f"{tau:.4f}", ns_h, ns_b, len(ss_h - ss_b), len(ss_b - ss_h), nm_h, nm_b,
                             len(sm_h - sm_b), len(sm_b - sm_h)])
            md.append([L.VARIANT[p], name, f"{tau:.3f}", ns_h, ns_b, nm_h, nm_b])
            if p == "std" and name == "all":
                num("7", "Kendall's tau-b between the order under the hidden grade and under both parts", f"{tau:.3f}",
                    "", "19 panel models, standard prompt, all tasks", "protocol_c7_order.csv, row 1, tau_b", "0.965")
                num("7", "pairs separated under the grade on both parts, exact sign-flip test, Holm over 171",
                    ns_b, "pairs of 171", "panel, standard prompt, all tasks", "protocol_c7_order.csv, row 1",
                    "", f"hidden grade: {ns_h}")
                num("7", "pairs separated under the grade on both parts, McNemar on majority, Holm over 171",
                    nm_b, "pairs of 171", "panel, standard prompt, all tasks", "protocol_c7_order.csv, row 1",
                    "", f"hidden grade: {nm_h}")
    write_csv("protocol_c7_order.csv",
              ["prompt", "task_set", "tau_b", "pairs_signflip_hidden", "pairs_signflip_both",
               "signflip_only_hidden", "signflip_only_both", "pairs_mcnemar_hidden", "pairs_mcnemar_both",
               "mcnemar_only_hidden", "mcnemar_only_both"], ord_rows)
    A("Order of the 19 panel models under the two grades, and the number of the 171 pairs of panel models with a "
      "Holm-corrected p below 0.05. The sign-flip test is the exact test on the per-task difference of the number "
      "of passing repetitions. The McNemar test is the exact test on the majority outcome. Holm correction is "
      "over the 171 pairs within one task set and one prompt.")
    A("")
    A(L.md_table(["Prompt", "Task set", "Tau-b of the two orders", "Sign-flip, hidden", "Sign-flip, both parts",
                  "McNemar, hidden", "McNemar, both parts"], md))
    A("")

    # mixed outcomes
    mix_rows = []
    for c in configs:
        s, p = c
        mix_rows.append([s, meta[s]["arm"], meta[s]["group"], p, mixed_final[c], mixed_initial[c], mixed_both[c],
                         f"{100 * mixed_final[c] / T:.2f}", f"{100 * mixed_initial[c] / T:.2f}",
                         f"{100 * mixed_both[c] / T:.2f}"])
    write_csv("protocol_c7_mixed.csv",
              ["model", "arm", "group", "prompt", "mixed_final_hidden", "mixed_initial_hidden", "mixed_final_both",
               "share_final_hidden_pct", "share_initial_hidden_pct", "share_final_both_pct"], mix_rows)
    A("Tasks with mixed outcomes. A task is mixed for a model and prompt if it passes in at least one and fails "
      "in at least one of the five repetitions. This is the definition behind the 13.5% of the manuscript, which "
      "is the median over the 52 configurations of model and prompt under the hidden grade on final programs.")
    A("")
    md = []
    for label, cs in (("All 52 configurations (26 models, 2 prompts)", configs),
                      ("38 panel configurations (19 models, 2 prompts)", pconfigs),
                      ("19 panel models, standard prompt", [(s, "std") for s in panel]),
                      ("19 panel models, secure prompt", [(s, "sec") for s in panel]),
                      ("14 conference configurations (7 models, 2 prompts)", [(s, p) for s in bridge for p in L.PROMPTS])):
        vals = [100 * float(np.median([d[c] for c in cs])) / T for d in (mixed_final, mixed_initial, mixed_both)]
        rng_ = [f"{100 * min(d[c] for c in cs) / T:.1f} to {100 * max(d[c] for c in cs) / T:.1f}"
                for d in (mixed_final, mixed_initial, mixed_both)]
        md.append([label, f"{vals[0]:.1f} ({rng_[0]})", f"{vals[1]:.1f} ({rng_[1]})", f"{vals[2]:.1f} ({rng_[2]})"])
        src = "protocol_c7_mixed.csv (median over rows of the sample)"
        num("7", "median share of tasks with mixed outcomes, hidden grade, final programs", f"{vals[0]:.1f}", "percent",
            label, src, "13.5 (manuscript)" if cs is configs else "")
        num("7", "median share of tasks with mixed outcomes, hidden grade, initial programs", f"{vals[1]:.1f}",
            "percent", label, src)
        num("7", "median share of tasks with mixed outcomes, grade on both parts, final programs", f"{vals[2]:.1f}",
            "percent", label, src)
    A(L.md_table(["Sample", "Hidden grade, final programs: median % (lowest to highest)",
                  "Hidden grade, initial programs", "Both parts, final programs"], md))
    A("")
    rows = [[s, p, mixed_final[(s, p)], mixed_initial[(s, p)], mixed_both[(s, p)],
             pct(mixed_final[(s, p)] / T), pct(mixed_initial[(s, p)] / T), pct(mixed_both[(s, p)] / T)]
            for s in panel for p in L.PROMPTS]
    A("Per panel model and prompt (tasks of 386, then percent):")
    A("")
    A(L.md_table(["Model", "Prompt", "Mixed, final hidden", "Mixed, initial hidden", "Mixed, final both parts",
                  "% final hidden", "% initial hidden", "% final both"], rows))
    A("")
    A("Limits. The public tests were seen by the model (first 80 lines) and the output of the first failing "
      "public test was sent with the second call, so the grade on both parts is not a grade on unseen tests. "
      "The public failures behind the drop were not read and the public suites were not run again, so this "
      "report cannot say how many of them are broken rules of the description, unstable tests or time limits.")
    A("")

    # ================================================================ 2. item 3
    A("## 2. Item 3. Ceiling counts of the 201 frozen new tasks")
    A("")
    A("From the main runs, standard prompt, final programs, hidden grade. A ceiling task is a task that every "
      "model of the group passes in every run that is counted. None of the three pilot models is in these "
      "runs, so the counts say nothing about the pilot models on the frozen tasks.")
    A("")
    c3_rows = []
    md = []
    for g, label in (("panel", "All 19 panel models"), ("large", "Large tier (7)"), ("medium", "Medium tier (7)"),
                     ("small", "Small tier (5)"), ("conference", "Conference models (7)")):
        five = ceiling(groups[g], L.REPS, v2)
        one = [ceiling(groups[g], [k], v2) for k in L.REPS]
        c3_rows.append([label, len(groups[g]), "v2", five] + one + [min(one), max(one)])
        md.append([label, f"{five} ({100 * five / 201:.1f}%)", ", ".join(str(x) for x in one)])
        num("3", f"ceiling tasks of 201, all five repetitions, {label}", five, "tasks",
            f"{label}, standard prompt, v2 tasks, final programs", "protocol_c3_ceiling.csv, all_five_reps",
            {"panel": "0", "large": "16", "medium": "7", "small": "1", "conference": "17"}[g] + " (manuscript)")
    five = ceiling(RELATED, L.REPS, v2)
    one = [ceiling(RELATED, [k], v2) for k in L.REPS]
    c3_rows.append(["Three related models: " + ", ".join(RELATED), 3, "v2", five] + one + [min(one), max(one)])
    md.append(["Three related models (" + ", ".join(RELATED) + ")", f"{five} ({100 * five / 201:.1f}%)",
               ", ".join(str(x) for x in one)])
    num("3", "ceiling tasks of 201 under the pilot's definition (three models, one run), repetitions 1 to 5",
        ", ".join(str(x) for x in one), "tasks", "deepseek-v4-flash, mistral-small-32, qwen3-coder-next; standard "
        "prompt; v2 tasks; final programs; one repetition at a time", "protocol_c3_ceiling.csv, last row, rep1 to rep5",
        "29, 28, 27, 31, 26")
    num("3", "range of that count over the five repetitions", f"{min(one)} to {max(one)} "
        f"({100 * min(one) / 201:.1f}% to {100 * max(one) / 201:.1f}%)", "tasks", "same",
        "protocol_c3_ceiling.csv, last row, min and max", "26 to 31 (12.9% to 15.4%)")
    num("3", "ceiling tasks of 201 for the same three models over all five repetitions", five, "tasks", "same, "
        "all five repetitions", "protocol_c3_ceiling.csv, last row, all_five_reps", "20")
    write_csv("protocol_c3_ceiling.csv", ["group", "models", "task_set", "all_five_reps", "rep1", "rep2", "rep3",
                                          "rep4", "rep5", "min_one_rep", "max_one_rep"], c3_rows)
    A(L.md_table(["Group", "Ceiling tasks of 201, all five repetitions", "One repetition at a time (1 to 5)"], md))
    A("")
    A("The first five values of the middle column reproduce the manuscript (0, 16, 7, 1, 17). The last row uses "
      "the pilot's own definition, three models and one run, for the three panel models that are closest to the "
      "pilot models. These three were chosen after the results were known, and the row is an illustration with "
      "other models.")
    A("")

    # ================================================================ 3. item 13
    A("## 3. Item 13. The instruction \"Avoid I/O and prints\"")
    A("")
    A("Pattern search, no reading and no execution. The patterns are applied to the Python source after comments "
      "and string literals are removed. A file that cannot be tokenized as Python is searched as raw text.")
    A("")
    A(L.md_table(["Class", "Regular expression"], [[a, "`" + b.replace("|", "\\|") + "`"] for a, b in PATTERN_TEXT]))
    A("")
    A("Rule N flags a task or program if the file-system (rule N), database, logging or network pattern matches. "
      "Rule W adds the calls that list directories or read file metadata. The stream pattern is kept apart.")
    A("")
    tinfo = {}
    t_rows = []
    for t in tasks:
        d = L.TASKS_DIR / t
        ref_raw = read_dir(d / "src")
        ref, _ = code_only(ref_raw)
        tests_raw = read_dir(d / "tests_public") + "\n" + read_dir(d / "tests_hidden")
        f = io_flags(ref)
        f["N_raw"] = io_flags(ref_raw)["N"]
        f["stream_raw"] = bool(PAT_STREAM.search(ref_raw))
        f["t_capture"] = bool(PAT_TEST_CAPTURE.search(tests_raw))
        f["t_file"] = bool(PAT_TEST_FILE.search(tests_raw))
        tinfo[t] = f
        t_rows.append([t, tset[t], cat[t]] + [int(f[k]) for k in ("stream", "file", "db", "log", "net", "file_wide",
                                                                  "N", "W", "N_raw", "stream_raw", "t_capture", "t_file")])
    write_csv("protocol_c13_tasks.csv", ["task", "task_set", "category", "ref_stream", "ref_file", "ref_db", "ref_log",
                                         "ref_net", "ref_file_wide", "ref_rule_N", "ref_rule_W", "ref_rule_N_raw_text",
                                         "ref_stream_raw_text", "tests_capture_output", "tests_use_files"], t_rows)

    def tcount(key: str) -> tuple[int, int, int]:
        return (sum(tinfo[t][key] for t in tasks), sum(tinfo[t][key] for t in tasks if tset[t] == "v1"),
                sum(tinfo[t][key] for t in tasks if tset[t] == "v2"))

    md = []
    for key, label in (("stream", "Reference prints or uses standard input or output"),
                       ("file", "Reference: file-system call, rule N"), ("db", "Reference: database call"),
                       ("log", "Reference: logging call"), ("net", "Reference: network call"),
                       ("N", "Reference: any of the four (rule N)"),
                       ("W", "Reference: rule W"), ("N_raw", "Reference: rule N on raw text"),
                       ("stream_raw", "Reference: stream pattern on raw text"),
                       ("t_capture", "Tests capture output or use standard streams"),
                       ("t_file", "Tests use temporary paths or file calls")):
        a, b, c_ = tcount(key)
        md.append([label, a, b, c_])
    A(L.md_table(["Tasks", "All 386", "v1", "v2"], md))
    A("")
    n_stream = tcount("stream")[0]
    nN, nW, nNraw, ntf = tcount("N")[0], tcount("W")[0], tcount("N_raw")[0], tcount("t_file")[0]
    num("13", "tasks whose reference solution prints or uses standard input or output", n_stream, "tasks",
        "386 tasks, reference solutions, comments and strings removed", "protocol_c13_tasks.csv, ref_stream", "0")
    num("13", "tasks whose reference solution does file, database, logging or network work (rule N)", nN, "tasks",
        "386 tasks, reference solutions, comments and strings removed", "protocol_c13_tasks.csv, ref_rule_N", "45",
        f"rule N on raw text gives {nNraw}; the wider rule W gives {nW}")
    num("13", "tasks whose tests use temporary paths or file calls", ntf, "tasks", "386 tasks, public and hidden tests, "
        "raw text", "protocol_c13_tasks.csv, tests_use_files", "75")
    catN = Counter(cat[t] for t in tasks if tinfo[t]["N"])
    A("Tasks of rule N by category: " + ", ".join(f"{k} {v}" for k, v in sorted(catN.items(), key=lambda x: -x[1])) + ".")
    A("")

    def grp_rate(flag: str, cs: list, d: dict, name: str) -> tuple[float, float, int, int]:
        mask = sets[name]
        g_ = np.array([tinfo[t][flag] for t in tasks]) & mask
        r_ = ~np.array([tinfo[t][flag] for t in tasks]) & mask
        X = stack(d, cs)
        return float(X[:, :, g_].mean()), float(X[:, :, r_].mean()), int(g_.sum()), int(r_.sum())

    r_rows = []
    md = []
    for flag, flabel in (("N", "rule N (reference)"), ("W", "rule W (reference)"), ("t_file", "tests use files")):
        for plabel, cs in (("standard", [(s, "std") for s in panel]), ("secure", [(s, "sec") for s in panel])):
            for name in ("all", "v1", "v2"):
                for prog, d in (("final", fh), ("initial", ih)):
                    a, b, na, nb = grp_rate(flag, cs, d, name)
                    r_rows.append([flag, plabel, name, prog, na, nb, f"{100 * a:.2f}", f"{100 * b:.2f}",
                                   f"{100 * (a - b):.2f}"])
                    if plabel == "standard" and prog == "final":
                        md.append([flabel, name, na, nb, pct(a), pct(b), f"{100 * (a - b):+.1f}"])
                    if flag == "N" and plabel == "standard" and name != "all":
                        num("13", f"pass rate of the panel on the tasks of rule N against the other tasks, {name}, "
                            f"{prog} programs", f"{100 * a:.1f} against {100 * b:.1f}", "percent",
                            f"panel, standard prompt, {name} tasks ({na} flagged, {nb} others), hidden grade",
                            "protocol_c13_rates.csv", "", "the preliminary comparison used the 75 tasks whose tests "
                            "use files, see the rows with flag t_file")
                    if flag == "t_file" and plabel == "standard" and name != "all":
                        pre = {("v1", "final"): "81.2 against 84.7", ("v2", "final"): "33.6 against 38.9",
                               ("v1", "initial"): "79.0 against 80.0", ("v2", "initial"): "31.4 against 36.1"}
                        num("13", f"pass rate of the panel on the tasks whose tests use files against the other tasks, "
                            f"{name}, {prog} programs", f"{100 * a:.1f} against {100 * b:.1f}", "percent",
                            f"panel, standard prompt, {name} tasks ({na} flagged, {nb} others), hidden grade",
                            "protocol_c13_rates.csv", pre[(name, prog)],
                            "the preliminary flag also counted tasks whose reference matched a pattern")
    write_csv("protocol_c13_rates.csv", ["flag", "prompt", "task_set", "program", "tasks_flagged", "tasks_other",
                                         "pass_flagged_pct", "pass_other_pct", "difference_pp"], r_rows)
    A("Pass rates of the panel on the flagged tasks against the other tasks, standard prompt, final programs, "
      "hidden grade. The file `protocol_c13_rates.csv` also holds the secure prompt and the initial programs.")
    A("")
    A(L.md_table(["Flag", "Task set", "Flagged tasks", "Other tasks", "Pass %, flagged", "Pass %, others",
                  "Difference, points"], md))
    A("")
    # final programs of the panel under the standard prompt on the tasks of rule N
    prog_rows = []
    counts13 = Counter()
    for s in panel:
        for k in L.REPS:
            root = L.RUNS / f"r3-{s}-std-rep{k}"
            for t in tasks:
                if not tinfo[t]["N"]:
                    continue
                i = tidx[t]
                if not pres[(s, "std")][k - 1, i]:
                    counts13["no program"] += 1
                    continue
                path = root / "cache" / L.cache_key(t, meta[s]["id"], "std")
                raw = path.read_text(encoding="utf-8", errors="replace")
                txt, parsed = code_only(raw)
                fl = io_flags(txt)
                ok = bool(fh[(s, "std")][k - 1, i])
                counts13["programs"] += 1
                counts13[("N", fl["N"], ok)] += 1
                counts13[("W", fl["W"], ok)] += 1
                if not fl["N"]:
                    prog_rows.append([f"r3-{s}-std-rep{k}", s, k, t, tset[t], cat[t], int(ok), int(fl["W"]),
                                      int(fl["stream"]), int(parsed), short_file(path) or "program", len(raw),
                                      int(rp[(s, "std")][k - 1, i]), str(path.relative_to(ROOT))])
    write_csv("protocol_c13_programs_without_call.csv",
              ["run", "model", "rep", "task", "task_set", "category", "final_hidden_pass", "matches_rule_W",
               "matches_stream", "tokenized", "stored_text_class", "chars", "second_call", "file"], prog_rows)
    n13 = counts13["programs"]
    with_call = counts13[("N", True, True)] + counts13[("N", True, False)]
    without = n13 - with_call
    without_pass = counts13[("N", False, True)]
    cls = Counter(r[10] for r in prog_rows)
    mods = Counter(r[1] for r in prog_rows)
    A(f"Final programs of the panel under the standard prompt on the {nN} tasks of rule N: {n13:,} programs. "
      f"{with_call:,} of them match rule N, and {without} do not. Of these {without}, {without_pass} pass the hidden "
      f"tests and {without - without_pass} fail. {sum(1 for r in prog_rows if r[7])} of the {without} match the wider "
      f"rule W. By the class of the stored text: "
      + ", ".join(f"{v} {k}" for k, v in sorted(cls.items(), key=lambda x: -x[1]))
      + ". By model: " + ", ".join(f"{k} {v}" for k, v in sorted(mods.items(), key=lambda x: -x[1]))
      + ". The class \"path\" is a stored text that holds only a file path, and \"text\" is one short line that is "
      "not code. The programs are listed in `protocol_c13_programs_without_call.csv`. A program outside rule N can "
      "still do file work through a call that the rule does not list, for example `configparser.ConfigParser.read`. "
      "This script does not read the programs.")
    A("")
    num("13", "final programs on the tasks of rule N", n13, "programs", f"panel, standard prompt, {nN} tasks, "
        "5 repetitions", "protocol.md, section 3", "4,275")
    num("13", "of these, programs with a call of rule N", with_call, "programs", "same", "protocol.md, section 3",
        "4,256")
    num("13", "programs without such a call, and how many of them fail", f"{without}, {without - without_pass} fail",
        "programs", "same", "protocol_c13_programs_without_call.csv", "19, all fail")
    A("Limits of this check. It is a pattern search. It shows that a task needs file or database work and that "
      "almost all programs do such work. It cannot show that the instruction caused no failure, because a program "
      "can make the call and still leave out a step. The difference in pass rates between flagged and other tasks "
      "is not an effect of the instruction: the flagged tasks lie mostly in two categories, so the difference "
      "mixes the instruction with the category, and no run without the instruction exists. The specification asks "
      "to leave this comparison out of the paper. The raw replies of the primary runs are not stored, so text "
      "outside the program cannot be searched.")
    A("")

    # ================================================================ 4. item 14
    A("## 4. Item 14. Restarts")
    A("")
    A("A start is one pass through the sequence first call, public check, second call. It is opened by an event "
      "of the first call in `events.jsonl`. A start ends with a `driver_reissue` event (the driver deleted the "
      "stored programs and started the task again), or with a further first call without such an event (the "
      "task was run again when the driver process was started again, which happens only when the first call had "
      "given no program), or it is the last start of the cell.")
    A("")
    n_starts = Counter()
    disc = Counter()          # (class, end, reason) of starts that are not final
    final_cls = Counter()
    aff: dict[tuple, list[dict]] = {}      # cells with a first program discarded after a failed second call
    empty_first_cells: set = set()         # cells with a discarded start whose first response had no text (not at the limit)
    limit_first_cells: set = set()
    cells_with_reissue = 0
    cells_with_restart = 0
    empty_reissue_total = 0
    empty_reissue_by_model = Counter()
    unlogged_by_model = Counter()
    for key, st in S.items():
        s, p, k, t = key
        er = C["empty_reissue"][key]
        empty_reissue_total += er
        empty_reissue_by_model[s] += er
        n_re = sum(1 for x in st if x["end"] == "reissue") + er
        cells_with_reissue += int(n_re > 0)
        cells_with_restart += int(len(st) > 1 or er > 0)
        for x in st:
            fc = L.first_class(x)
            sc = L.second_class(x) if fc == "first reply holds text" else ""
            n_starts[fc] += 1
            if x["end"] == "final":
                final_cls[(fc, sc)] += 1
                continue
            disc[(fc, sc, x["end"], x["reason"])] += 1
            if x["end"] == "unlogged":
                unlogged_by_model[s] += 1
            if sc == "second call failed at the provider":
                aff.setdefault(key, []).append(x)
            elif sc:
                raise SystemExit(f"unexpected discarded start with a program: {key} {sc}")
            if fc.startswith("first response with"):
                empty_first_cells.add(key)
            if fc == "first reply at the output limit without text":
                limit_first_cells.add(key)
    if any(k_[1] == "second call failed at the provider" for k_ in final_cls):
        raise SystemExit("a final start ends with a failed second call")
    n_reissue_events = sum(v for k_, v in disc.items() if k_[2] == "reissue") + empty_reissue_total
    n_unlogged = sum(v for k_, v in disc.items() if k_[2] == "unlogged")
    check("driver_reissue events from the parsed starts", 7758, n_reissue_events, "the article text")
    cls_rows = []
    md = []
    agg = defaultdict(Counter)
    for (fc, sc, end, reason), v in disc.items():
        label = fc if not sc else "first reply held a program, " + sc
        agg[label][(end, reason)] += v
    for label, cnt in sorted(agg.items(), key=lambda x: -sum(x[1].values())):
        re_ = sum(v for (e_, _), v in cnt.items() if e_ == "reissue")
        un = sum(v for (e_, _), v in cnt.items() if e_ == "unlogged")
        reasons = ", ".join(f"{r_} {v}" for (e_, r_), v in sorted(cnt.items(), key=lambda x: -x[1]) if e_ == "reissue")
        cls_rows.append([label, re_ + un, re_, un, reasons])
        md.append([label, f"{re_ + un:,}", f"{re_:,}", un, reasons])
    cls_rows.append(["no call since the previous driver_reissue event", 0, empty_reissue_total, 0,
                     ", ".join(f"{k_} {v}" for k_, v in sorted(empty_reissue_by_model.items()) if v)])
    md.append(["no call since the previous `driver_reissue` event (no start discarded)", 0, empty_reissue_total, 0,
               "by model: " + ", ".join(f"{k_} {v}" for k_, v in sorted(empty_reissue_by_model.items()) if v)])
    cls_rows.append(["total", n_reissue_events - empty_reissue_total + n_unlogged, n_reissue_events, n_unlogged, ""])
    md.append(["Total", f"{n_reissue_events - empty_reissue_total + n_unlogged:,}", f"{n_reissue_events:,}",
               n_unlogged, ""])
    write_csv("protocol_c14_reissue_classes.csv",
              ["what_the_discarded_start_held", "discarded_starts", "driver_reissue_events",
               "restarts_without_event", "reason_field_of_the_events"], cls_rows)
    A(L.md_table(["What the discarded start held", "Discarded starts", "`driver_reissue` events",
                  "Restarts without an event", "Reason field of the events"], md))
    A("")
    n_disc = n_reissue_events - empty_reissue_total + n_unlogged
    n_aff = len(aff)
    n_aff_prog = sum(len(v) for v in aff.values())
    A(f"What 7,758 counts. It is the number of `driver_reissue` events in the 260 event logs. It is not the "
      f"number of tasks and not the number of restarts. {empty_reissue_total} of the events follow no call since "
      f"the previous event of the same task, so they discarded nothing. {n_unlogged} further restarts have no "
      f"event (by model: " + ", ".join(f"{k_} {v}" for k_, v in sorted(unlogged_by_model.items(), key=lambda x: -x[1]))
      + f"). So {n_disc:,} starts were discarded in total, {n_reissue_events - empty_reissue_total:,} with an event "
      f"and {n_unlogged} without. The events fall on {cells_with_reissue:,} cells, and {cells_with_restart:,} cells "
      f"have at least one restart or event of any kind.")
    A("")
    num("14", "driver_reissue events (the 7,758 of the manuscript)", n_reissue_events, "events", "260 primary runs",
        "protocol_c14_reissue_classes.csv, total row", "7,758")
    num("14", "driver_reissue events that follow no call since the previous event", empty_reissue_total, "events",
        "260 primary runs", "protocol_c14_reissue_classes.csv", "98")
    num("14", "restarts without a driver_reissue event", n_unlogged, "restarts", "260 primary runs",
        "protocol_c14_reissue_classes.csv, total row", "318")
    num("14", "discarded starts in total (with and without an event)", n_disc, "starts", "260 primary runs",
        "protocol_c14_reissue_classes.csv, total row")
    num("14", "cells with at least one driver_reissue event", cells_with_reissue, "cells", "260 primary runs",
        "protocol.md, section 4")
    num("14", "restarts that discarded a first program after a failed second call", n_aff_prog, "programs",
        "260 primary runs", "protocol_c14_cells.csv, sum of discarded_programs", "518")
    num("14", "cells with at least one such restart", n_aff, "cells of 100,360", "260 primary runs",
        "protocol_c14_cells.csv, rows", "465")
    fa_first = sum(v for k_, v in disc.items() if k_[0] == "first call failed at the provider" and k_[2] == "reissue")
    num("14", "driver_reissue events after a first call that failed at the provider", fa_first, "events",
        "260 primary runs", "protocol_c14_reissue_classes.csv", "7,057")
    eb = sum(v for k_, v in disc.items() if k_[0] == "first response with an empty body")
    num("14", "starts discarded after a first response with an empty body", eb, "starts", "260 primary runs",
        "protocol_c14_reissue_classes.csv", "70")

    # cells
    cell_rows = []
    per_cfg = defaultdict(Counter)
    for key in sorted(aff, key=lambda x: (slugs.index(x[0]), x[1], x[2], x[3])):
        s, p, k, t = key
        i = tidx[t]
        c = (s, p)
        st = S[key]
        fin_ = st[-1]
        kept_pub_run = bool(fin_["dec"]["attempt1_public_pass"]) if fin_["dec"] else False
        same_len = any(fin_["a1"]["event"] == "api_call" and x["a1"]["code_chars"] == fin_["a1"]["code_chars"]
                       and x["a1"]["completion_tokens"] == fin_["a1"]["completion_tokens"] for x in aff[key])
        f_, i_ = bool(fh[c][k - 1, i]), bool(ih[c][k - 1, i])
        cell_rows.append([f"r3-{s}-{p}-rep{k}", s, meta[s]["arm"], p, k, t, tset[t], len(aff[key]), len(st),
                          int(pres[c][k - 1, i]), int(kept_pub_run), int(rp[c][k - 1, i]), int(i_), int(f_),
                          int(same_len)])
        x = per_cfg[c]
        x["cells"] += 1
        x["programs"] += len(aff[key])
        x["final_pass"] += f_
        x["initial_pass"] += i_
        x["kept_public_pass_run"] += kept_pub_run
        x["same_len"] += same_len
    write_csv("protocol_c14_cells.csv",
              ["run", "model", "arm", "prompt", "rep", "task", "task_set", "discarded_programs", "starts_of_the_cell",
               "program_present", "kept_initial_passes_public_during_run", "second_call_in_kept_start",
               "kept_initial_hidden_pass", "final_hidden_pass", "kept_initial_same_length_and_tokens_as_a_discarded_one"],
              cell_rows)
    # per model
    md = []
    tot = Counter()
    for s in slugs:
        x = per_cfg[(s, "std")] + per_cfg[(s, "sec")]
        if not x["cells"]:
            continue
        tot.update(x)
        md.append([s, meta[s]["group"], x["cells"], per_cfg[(s, "std")]["cells"], per_cfg[(s, "sec")]["cells"],
                   x["programs"], x["kept_public_pass_run"], x["initial_pass"], x["final_pass"]])
    md.sort(key=lambda r: -r[2])
    md.append(["All", "", tot["cells"], sum(per_cfg[(s, "std")]["cells"] for s in slugs),
               sum(per_cfg[(s, "sec")]["cells"] for s in slugs), tot["programs"], tot["kept_public_pass_run"],
               tot["initial_pass"], tot["final_pass"]])
    A(f"Restarts that discarded a first program after a failed second call: {n_aff_prog} discarded programs in "
      f"{n_aff} cells ({100 * n_aff / n_cells:.2f}% of the 100,360 cells), in {len(md) - 1} models. Each discarded "
      "program had failed the public check during generation, since a second call was made. The text of the "
      "discarded programs and their grades are not stored.")
    A("")
    A(L.md_table(["Model", "Group", "Cells", "Standard", "Secure", "Discarded programs",
                  "Kept initial passes public (run)", "Kept initial passes hidden", "Final passes hidden"], md))
    A("")
    by_rep = Counter(k_[2] for k_ in aff)
    panel_aff = sum(1 for k_ in aff if meta[k_[0]]["arm"] == "panel")
    A(f"By repetition: " + ", ".join(str(by_rep[k]) for k in L.REPS) + f". {panel_aff} of the {n_aff} cells belong to "
      f"panel models. In {tot['same_len']} of the {n_aff} cells the kept initial reply has the same program length "
      "and the same number of completion tokens as a discarded one, which suggests the same text.")
    A("")
    num("14", "models with at least one such cell", len(md) - 1, "models of 26", "260 primary runs",
        "protocol_c14_models.csv", "16")
    num("14", "of the cells: standard prompt, secure prompt", f"{md[-1][3]}, {md[-1][4]}", "cells", "260 primary runs",
        "protocol_c14_models.csv", "309, 156")
    num("14", "of the cells: kept initial program passes the public check during the run / passes hidden / final "
        "passes hidden", f"{tot['kept_public_pass_run']} / {tot['initial_pass']} / {tot['final_pass']}", "cells",
        "the cells with a discarded first program", "protocol_c14_cells.csv", "59 / 96 / 121")
    num("14", "cells where the kept initial reply has the length and token count of a discarded one", tot["same_len"],
        "cells", "same", "protocol_c14_cells.csv, last column", "84")
    big = max(per_cfg.items(), key=lambda x: x[1]["cells"])
    num("14", "largest group of such cells for one model and prompt",
        f"{big[1]['cells']} of 1,930 ({100 * big[1]['cells'] / CELLS_PER_CONFIG:.1f}%), {big[0][0]}, {L.VARIANT[big[0][1]]}",
        "cells", "one model and prompt", "protocol_c14_models.csv", "102 of 1,930 (5.3%), Mistral Small 3.2, standard")

    # limits and matched estimate
    rng = np.random.default_rng(SEED_C14)
    W = rng.multinomial(T, np.full(T, 1.0 / T), size=NBOOT).astype(float)   # task draws, the same for all rows
    aff_mask = {c: np.zeros((5, T), dtype=bool) for c in configs}
    for (s, p, k, t) in aff:
        aff_mask[(s, p)][k - 1, tidx[t]] = True
    any_restart = {c: np.zeros((5, T), dtype=bool) for c in configs}
    for key, st in S.items():
        if len(st) > 1 or C["empty_reissue"][key] > 0:
            any_restart[(key[0], key[1])][key[2] - 1, tidx[key[3]]] = True
    mod_rows = []
    md = []
    limits = {}
    contrib = {}
    for c in configs:
        s, p = c
        am = aff_mask[c]
        n = int(am.sum())
        passes = int(fh[c].sum())
        ipasses = int(ih[c].sum())
        a_pass = int((fh[c] & am).sum())
        a_ipass = int((ih[c] & am).sum())
        r0 = 100 * passes / CELLS_PER_CONFIG
        lo = 100 * (passes - a_pass) / CELLS_PER_CONFIG
        hi = 100 * (passes + n - a_pass) / CELLS_PER_CONFIG
        out_ = 100 * (passes - a_pass) / (CELLS_PER_CONFIG - n)
        i0 = 100 * ipasses / CELLS_PER_CONFIG
        ilo = 100 * (ipasses - a_ipass) / CELLS_PER_CONFIG
        ihi = 100 * (ipasses + n - a_ipass) / CELLS_PER_CONFIG
        limits[c] = (r0, lo, hi)
        # matched cells: other repetitions of the same model, prompt and task, with a second call, not affected
        cf = np.zeros(T)
        ci = np.zeros(T)
        cf2 = np.zeros(T)
        nm = nm2 = 0
        obs_f = exp_f = obs_i = exp_i = 0.0
        for k0, i in zip(*np.nonzero(am)):
            others = [j for j in range(5) if j != k0 and not am[j, i] and rp[c][j, i]]
            if others:
                nm += 1
                ef = float(np.mean([fh[c][j, i] for j in others]))
                ei = float(np.mean([ih[c][j, i] for j in others]))
                obs_f += float(fh[c][k0, i])
                exp_f += ef
                obs_i += float(ih[c][k0, i])
                exp_i += ei
                cf[i] += float(fh[c][k0, i]) - ef
                ci[i] += float(ih[c][k0, i]) - ei
            strict = [j for j in others if not any_restart[c][j, i]]
            if strict:
                nm2 += 1
                cf2[i] += float(fh[c][k0, i]) - float(np.mean([fh[c][j, i] for j in strict]))
        contrib[c] = (cf, ci, cf2, nm, nm2, n, obs_f, exp_f, obs_i, exp_i)
        if n == 0:
            continue
        bf = 100 * (W @ cf) / CELLS_PER_CONFIG
        bi = 100 * (W @ ci) / CELLS_PER_CONFIG
        est_f, est_i = 100 * cf.sum() / CELLS_PER_CONFIG, 100 * ci.sum() / CELLS_PER_CONFIG
        mod_rows.append([s, meta[s]["arm"], meta[s]["group"], p, n, per_cfg[c]["programs"], a_pass, a_ipass,
                         f"{r0:.2f}", f"{lo:.2f}", f"{hi:.2f}", f"{lo - r0:.2f}", f"{hi - r0:.2f}", f"{out_:.2f}",
                         f"{i0:.2f}", f"{ilo:.2f}", f"{ihi:.2f}", nm, f"{obs_f:.0f}", f"{exp_f:.2f}", f"{est_f:.3f}",
                         f"{np.percentile(bf, 2.5):.3f}", f"{np.percentile(bf, 97.5):.3f}", f"{obs_i:.0f}",
                         f"{exp_i:.2f}", f"{est_i:.3f}", f"{np.percentile(bi, 2.5):.3f}",
                         f"{np.percentile(bi, 97.5):.3f}", nm2, f"{100 * cf2.sum() / CELLS_PER_CONFIG:.3f}"])
        md.append([s, L.VARIANT[p], n, a_pass, f"{r0:.2f}", f"{lo - r0:+.2f}", f"{hi - r0:+.2f}", f"{out_:.2f}", nm,
                   f"{obs_f:.0f}", f"{exp_f:.1f}", f"{est_f:+.2f} ({np.percentile(bf, 2.5):+.2f} to "
                   f"{np.percentile(bf, 97.5):+.2f})"])
    write_csv("protocol_c14_models.csv",
              ["model", "arm", "group", "prompt", "cells", "discarded_programs", "final_passes_in_cells",
               "initial_passes_in_cells", "final_pct", "final_lower_limit_pct", "final_upper_limit_pct",
               "lower_minus_reported_pp", "upper_minus_reported_pp", "final_pct_cells_left_out", "initial_pct",
               "initial_lower_limit_pct", "initial_upper_limit_pct", "matched_cells", "matched_final_observed",
               "matched_final_expected", "matched_final_difference_pp", "matched_final_ci_low_pp",
               "matched_final_ci_high_pp", "matched_initial_observed", "matched_initial_expected",
               "matched_initial_difference_pp", "matched_initial_ci_low_pp", "matched_initial_ci_high_pp",
               "matched_cells_strict", "matched_final_difference_strict_pp"], mod_rows)
    md.sort(key=lambda r: -r[2])
    A("Limits and matched estimate, per model and prompt, final programs, hidden grade. Lower limit: the cells "
      "counted as failures. Upper limit: the cells counted as passes. Both are given as the change of the pass "
      "rate in points. \"Cells left out\" is the pass rate without the cells. It is not a limit, because it changes "
      "the set of tasks. Matched estimate: for each cell, the expected final outcome is the mean final outcome "
      "of the other repetitions of the same model, prompt and task that had a second call and no discarded first "
      "program. The difference observed minus expected is summed over the cells and divided by 1,930. The "
      f"interval is the 95% percentile interval over {NBOOT:,} draws of the 386 tasks (seed {SEED_C14}, the same "
      "draws for every row). Cells without a matched repetition are left out of the estimate.")
    A("")
    A(L.md_table(["Model", "Prompt", "Cells", "Final passes in them", "Reported pass rate %", "Lower limit, change",
                  "Upper limit, change", "Cells left out %", "Matched cells", "Observed passes", "Expected passes",
                  "Matched difference, points (95% interval)"], md))
    A("")
    # totals
    md = []
    for label, cs in (("All 26 models, both prompts", configs), ("Panel, both prompts", pconfigs),
                      ("Panel, standard prompt", [(s, "std") for s in panel]),
                      ("Panel, secure prompt", [(s, "sec") for s in panel])):
        ncell = len(cs) * CELLS_PER_CONFIG
        n = sum(contrib[c][5] for c in cs)
        nm = sum(contrib[c][3] for c in cs)
        nm2 = sum(contrib[c][4] for c in cs)
        of, ef = sum(contrib[c][6] for c in cs), sum(contrib[c][7] for c in cs)
        oi, ei = sum(contrib[c][8] for c in cs), sum(contrib[c][9] for c in cs)
        cf = np.sum([contrib[c][0] for c in cs], axis=0)
        ci = np.sum([contrib[c][1] for c in cs], axis=0)
        cf2 = np.sum([contrib[c][2] for c in cs], axis=0)
        bf, bi = 100 * (W @ cf) / ncell, 100 * (W @ ci) / ncell
        a_pass = sum(int((fh[c] & aff_mask[c]).sum()) for c in cs)
        md.append([label, n, a_pass, f"{-100 * a_pass / ncell:+.3f}", f"{100 * (n - a_pass) / ncell:+.3f}", nm,
                   f"{of:.0f}", f"{ef:.1f}", f"{oi:.0f}", f"{ei:.1f}",
                   f"{100 * cf.sum() / ncell:+.3f} ({np.percentile(bf, 2.5):+.3f} to {np.percentile(bf, 97.5):+.3f})",
                   f"{100 * ci.sum() / ncell:+.3f} ({np.percentile(bi, 2.5):+.3f} to {np.percentile(bi, 97.5):+.3f})",
                   nm2, f"{100 * cf2.sum() / ncell:+.3f}"])
        if label == "All 26 models, both prompts":
            num("14", "cells with a matched repetition, and cells without", f"{nm}, {n - nm}", "cells",
                "the cells with a discarded first program, all models", "protocol_c14_models.csv, matched_cells", "449, 16")
            num("14", "matched cells: final passes observed against expected", f"{of:.0f} against {ef:.1f}", "cells",
                "same", "protocol_c14_models.csv", "109 against 102.6")
            num("14", "matched cells: initial passes observed against expected", f"{oi:.0f} against {ei:.1f}", "cells",
                "same", "protocol_c14_models.csv", "84 against 68.6")
        if label == "Panel, both prompts":
            num("14", "matched estimate for the pass rate of the panel, with 95% interval",
                md[-1][10], "points", "panel, both prompts, final programs; 2,000 task draws",
                "protocol.md, section 4, table of totals")
            num("14", "lower and upper limit for the pass rate of the panel", f"{md[-1][3]}, {md[-1][4]}", "points",
                "panel, both prompts, final programs", "protocol.md, section 4, table of totals")
    A(L.md_table(["Scope", "Cells", "Final passes in them", "Lower limit, change", "Upper limit, change",
                  "Matched cells", "Final observed", "Final expected", "Initial observed", "Initial expected",
                  "Matched difference, final, points (95% interval)", "Matched difference, initial",
                  "Matched cells, strict", "Matched difference, final, strict"], md))
    A("")
    A("\"Strict\" uses only matched repetitions that had no restart of any kind. The matched estimate rests on few "
      "cells per model and on the assumption that the other repetitions are comparable. It is an estimate of the "
      "change in the pass rate that goes with the restart, not a limit.")
    A("")
    lo_ext = min(mod_rows, key=lambda r: float(r[11]))
    hi_ext = max(mod_rows, key=lambda r: float(r[12]))
    m_ext = [r for r in mod_rows]
    m_lo = min(m_ext, key=lambda r: float(r[20]))
    m_hi = max(m_ext, key=lambda r: float(r[20]))
    num("14", "largest lower-limit change for one model and prompt (cells as failures)",
        f"{lo_ext[11]} ({lo_ext[0]}, {L.VARIANT[lo_ext[3]]})", "points", "final programs, hidden grade",
        "protocol_c14_models.csv, lower_minus_reported_pp", "0.83 (Mistral Large 2512, secure)")
    num("14", "largest upper-limit change for one model and prompt (cells as passes)",
        f"+{hi_ext[12]} ({hi_ext[0]}, {L.VARIANT[hi_ext[3]]})", "points", "final programs, hidden grade",
        "protocol_c14_models.csv, upper_minus_reported_pp", "", "not in the preliminary reports")
    num("14", "range of the matched estimate over models and prompts", f"{m_lo[20]} ({m_lo[0]}, {L.VARIANT[m_lo[3]]}) to "
        f"+{float(m_hi[20]):.3f} ({m_hi[0]}, {L.VARIANT[m_hi[3]]})", "points", "final programs, hidden grade",
        "protocol_c14_models.csv, matched_final_difference_pp", "-0.15 to +0.19")
    i_hi = max(mod_rows, key=lambda r: float(r[14]) - float(r[15]))
    num("14", "largest lower-limit change of the initial pass rate for one model and prompt",
        f"{float(i_hi[15]) - float(i_hi[14]):.2f} ({i_hi[0]}, {L.VARIANT[i_hi[3]]})", "points",
        "initial programs, hidden grade", "protocol_c14_models.csv, initial columns", "0.67 (gpt-oss-20b, secure)")
    # order
    md = []
    for p in L.PROMPTS:
        r0 = {s: limits[(s, p)][0] for s in panel}
        lo = {s: limits[(s, p)][1] for s in panel}
        hi = {s: limits[(s, p)][2] for s in panel}
        o0 = order_of(r0, panel)
        tau_lo = L.kendall_b([r0[s] for s in panel], [lo[s] for s in panel])
        tau_hi = L.kendall_b([r0[s] for s in panel], [hi[s] for s in panel])
        rev = [(a, b) for a, b in combinations(o0, 2) if r0[a] > r0[b] and lo[a] <= hi[b]]
        md.append([L.VARIANT[p], "yes" if order_of(lo, panel) == o0 else "no", f"{tau_lo:.3f}",
                   "yes" if order_of(hi, panel) == o0 else "no", f"{tau_hi:.3f}", len(rev),
                   "; ".join(f"{a} ({r0[a]:.2f}, lowest {lo[a]:.2f}) and {b} ({r0[b]:.2f}, highest {hi[b]:.2f})"
                             for a, b in rev)])
        num("14", f"pairs of panel models whose order could reverse if one model is at its lower and the other at "
            f"its upper limit, {L.VARIANT[p]} prompt", len(rev), "pairs of 171", f"panel, {L.VARIANT[p]} prompt, "
            "final programs", "protocol.md, section 4, order table", "", "; ".join(f"{a} and {b}" for a, b in rev))
    A("Effect on the order of the 19 panel models. \"Same order\" compares the reported order with the order when "
      "every model is at its lower limit, or every model at its upper limit. The last columns count the pairs "
      "whose order could reverse if the higher model were at its lower limit and the lower model at its upper "
      "limit. This is the widest case that the limits allow.")
    A("")
    A(L.md_table(["Prompt", "Same order, all at lower limit", "Tau-b", "Same order, all at upper limit", "Tau-b",
                  "Pairs that could reverse", "Which"], md))
    A("")
    A(f"Other restarts that replaced a reply. {len(empty_first_cells)} cells have a discarded start whose first "
      f"response had an empty body or a body without text (not at the output limit), and "
      f"{len(limit_first_cells)} cells have a discarded start whose first reply ended at the output limit without "
      "text. A response with an empty body mostly ended near the client time limit, so a restart after it selects "
      "on duration. Section 5 gives the pass rates when these cells are counted as failures.")
    A("")

    # ================================================================ 5. item 15
    A("## 5. Item 15. Rules that decide the final program")
    A("")
    A("Stored grades. `grades.csv` holds for every cell with a program the public and the hidden result of the "
      "initial program (`attempt1_public_pass`, `attempt1_hidden_pass`), each from one grading, and for the final "
      "program the public result (one grading) and the hidden result (two gradings). Where the initial and the "
      "final program are the same bytes, the grader copied the results of the final program. No grade is stored "
      "for a first program that a restart discarded, and its text is not stored either.")
    A("")
    # classify the final start of each cell, and all responses
    resp = Counter()
    for key, st in S.items():
        for x in st:
            for a in (x["a1"], x["a2"]):
                if a is not None and a["event"] == "api_call":
                    resp[(a["attempt"], "text" if not a["empty_code"] else "no text", str(a["finish_reason"]))] += 1
                elif a is not None:
                    resp[(a["attempt"], "failed", "")] += 1
    n_resp1 = sum(v for k_, v in resp.items() if k_[0] == 1 and k_[1] != "failed")
    n_resp2 = sum(v for k_, v in resp.items() if k_[0] == 2 and k_[1] != "failed")
    check("first-call responses", 100967, n_resp1, "preliminary check C")
    check("second-call responses", 34015, n_resp2, "preliminary check C")
    check("replies at the output limit, first call", 1063, resp[(1, "text", "length")] + resp[(1, "no text", "length")],
          "the article text")
    check("replies at the output limit, second call", 920, resp[(2, "text", "length")] + resp[(2, "no text", "length")],
          "the article text")
    check("responses with an empty body", 97, resp[(1, "no text", "None")] + resp[(2, "no text", "None")],
          "the article text")

    fin_kind = {}       # cell -> kind of the final start
    a2_finish = {}      # cell -> finish reason of the second reply that replaced the first
    run_pub1 = {}       # cell -> public result of the initial program during the run
    run_pub2 = {}       # cell -> public result of the second program during the run
    for key, st in S.items():
        x = st[-1]
        fc = L.first_class(x)
        if fc != "first reply holds text":
            fin_kind[key] = fc
            continue
        sc = L.second_class(x)
        fin_kind[key] = sc
        run_pub1[key] = bool(x["dec"]["attempt1_public_pass"])
        if sc == "second reply holds text":
            a2_finish[key] = str(x["a2"]["finish_reason"])
            run_pub2[key] = x["res"]["repair_public_pass"] if x["res"] else None

    def cells_of(pred) -> list[tuple]:
        return [key for key in S if pred(key)]

    def g(d: dict, key: tuple) -> bool:
        return bool(d[(key[0], key[1])][key[2] - 1, tidx[key[3]]])

    present_keys = [key for key in S if g(pres, key)]
    absent_keys = [key for key in S if not g(pres, key)]
    kept1 = [key for key in present_keys if fin_kind[key] == "public check passed, no second call"]
    repl = [key for key in present_keys if fin_kind[key] == "second reply holds text"]
    empty2 = [key for key in present_keys if fin_kind[key].startswith("second response with an empty body")
              or fin_kind[key].startswith("second reply without text")]
    classed = set(kept1) | set(repl) | set(empty2)
    other_present = [key for key in present_keys if key not in classed]
    if other_present:
        raise SystemExit(f"cells with a program and an unexpected final start: {len(other_present)}")
    absent_kinds = Counter(fin_kind[key] for key in absent_keys)
    # consistency of the event record with grades.csv
    bad = sum(1 for key in present_keys if g(rp, key) != (fin_kind[key] != "public check passed, no second call"))
    check("cells where repair_attempted of grades.csv differs from the event record", 0, bad, "internal")

    # short stored texts (path only, other short text), as r3_stats.py classifies them
    short_final = Counter()
    short_keys: dict[str, list[tuple]] = {"path": [], "text": []}
    for s in slugs:
        for p in L.PROMPTS:
            for k in L.REPS:
                root = L.RUNS / f"r3-{s}-{p}-rep{k}" / "cache"
                for t in tasks:
                    key = (s, p, k, t)
                    if not g(pres, key):
                        continue
                    kind = short_file(root / L.cache_key(t, meta[s]["id"], p))
                    if kind:
                        short_final[kind] += 1
                        short_keys[kind].append(key)
    check("final programs that hold only a file path", 397, short_final["path"], "manuscript table tab:format")
    check("final programs of one short line of text", 64, short_final["text"], "manuscript table tab:format")

    def nh(keys: list, d: dict) -> int:
        return sum(g(d, key) for key in keys)

    repl_len = [key for key in repl if a2_finish[key] == "length"]
    repl_err = [key for key in repl if a2_finish[key] == "error"]
    repl_stop = [key for key in repl if a2_finish[key] == "stop"]
    repl_same = [key for key in repl if G[(key[0], key[1])]["sha256_attempt1"][key[2] - 1, tidx[key[3]]]
                 == G[(key[0], key[1])]["sha256_final"][key[2] - 1, tidx[key[3]]]]
    empty2_len = [key for key in empty2 if fin_kind[key].startswith("second reply without text")]
    n_first_fail = sum(v for k_, v in resp.items() if k_[0] == 1 and k_[1] == "failed")
    n_second_fail = sum(v for k_, v in resp.items() if k_[0] == 2 and k_[1] == "failed")

    def tr(keys: list) -> str:
        """initial pass to final pass transitions of a list of cells."""
        pp = sum(g(ih, k_) and g(fh, k_) for k_ in keys)
        pf = sum(g(ih, k_) and not g(fh, k_) for k_ in keys)
        fp_ = sum(not g(ih, k_) and g(fh, k_) for k_ in keys)
        ff = len(keys) - pp - pf - fp_
        return f"initial to final: pass, pass {pp:,}; pass, fail {pf:,}; fail, pass {fp_:,}; fail, fail {ff:,}"

    rules = [
        ["First call fails at the provider", "task started again (no reply exists)",
         f"{n_first_fail:,} failed first calls", "", ""],
        ["First response has an empty body (no text, no provider name)", "task started again",
         f"{resp[(1, 'no text', 'None')]} responses", "", ""],
        ["First response has a body but no text, finish reason \"stop\" or \"error\"", "task started again",
         f"{resp[(1, 'no text', 'stop')]} and {resp[(1, 'no text', 'error')]} responses", "", ""],
        ["First reply ends at the output limit without text", "cell has no program and counts as a failure",
         f"{resp[(1, 'no text', 'length')]} replies", f"{len(absent_keys)} cells without a program", "all fail"],
        ["First reply holds text", "first closed fenced block, or the whole reply, is the initial program",
         f"{sum(v for k_, v in resp.items() if k_[0] == 1 and k_[1] == 'text'):,} replies", "", ""],
        ["... of these, reply ended at the output limit", "text kept as it is",
         f"{resp[(1, 'text', 'length')]} replies", "", ""],
        ["... of these, finish reason \"error\"", "text kept as it is", f"{resp[(1, 'text', 'error')]} replies", "", ""],
        ["Initial program passes the public check during generation", "it is the final program",
         "", f"{len(kept1):,} cells", f"{nh(kept1, fh):,} pass hidden"],
        ["Public check reaches its limit of 60 seconds", "counts as a public failure, second call follows",
         "see section 6", "", ""],
        ["Second call fails at the provider", "whole task started again, first program deleted",
         f"{n_second_fail} failed second calls", f"{n_aff} cells", "discarded programs not graded"],
        ["Second response has an empty body", "initial program is the final program",
         f"{resp[(2, 'no text', 'None')]} responses", f"{len(empty2) - len(empty2_len)} cells",
         f"{nh([k_ for k_ in empty2 if k_ not in set(empty2_len)], fh)} pass hidden"],
        ["Second reply ends at the output limit without text", "initial program is the final program",
         f"{resp[(2, 'no text', 'length')]} replies", f"{len(empty2_len)} cells with a program",
         f"{nh(empty2_len, fh)} pass hidden"],
        ["Second reply holds text, any finish reason", "second program replaces the first, without a check",
         f"{sum(v for k_, v in resp.items() if k_[0] == 2 and k_[1] == 'text'):,} replies",
         f"{len(repl):,} cells", tr(repl)],
        ["... of these, finish reason \"stop\"", "replaces", f"{resp[(2, 'text', 'stop')]:,} replies",
         f"{len(repl_stop):,} cells", tr(repl_stop)],
        ["... of these, reply ended at the output limit", "replaces", f"{resp[(2, 'text', 'length')]} replies",
         f"{len(repl_len)} cells", tr(repl_len)],
        ["... of these, finish reason \"error\"", "replaces", f"{resp[(2, 'text', 'error')]} replies",
         f"{len(repl_err)} cells", tr(repl_err)],
        ["... of these, second program has the same bytes as the first", "no change", "",
         f"{len(repl_same)} cells", f"{nh(repl_same, fh)} pass hidden"],
        ["Stored final text is only a file path", "kept as the program", "", f"{short_final['path']} cells",
         f"{nh(short_keys['path'], fh)} pass hidden"],
        ["Stored final text is one short line that is not code (for example a refusal)", "kept as the program", "",
         f"{short_final['text']} cells", f"{nh(short_keys['text'], fh)} pass hidden"],
    ]
    write_csv("protocol_c15_rules.csv", ["case", "rule", "responses_or_calls", "cells", "hidden_outcome"], rules)
    A("All rules that decide the final program, with counts over the 260 primary runs (all 26 models). Counts of "
      "responses include the starts that were discarded later. Counts of cells refer to the last start of the "
      "cell, which gave the stored programs.")
    A("")
    A(L.md_table(["Case", "Rule in the code", "Responses or calls", "Cells", "Hidden outcome"], rules))
    A("")
    A(f"The {len(absent_keys)} cells without a program by the class of their last start: "
      + ", ".join(f"{v} {k_}" for k_, v in sorted(absent_kinds.items(), key=lambda x: -x[1]))
      + ". A cell whose first reply once ended at the output limit without text stays without a program also when "
      "a later start returned one.")
    A("")
    num("15", "cells where the initial program passed the public check and is final", len(kept1), "cells",
        "260 primary runs", "protocol_c15_rules.csv", "66,289", f"{nh(kept1, fh)} pass hidden (preliminary 56,107)")
    num("15", "cells where the second reply replaced the first", len(repl), "cells", "260 primary runs",
        "protocol_c15_rules.csv", "33,980")
    num("15", "of these, second reply ended at the output limit", len(repl_len), "cells", "260 primary runs",
        "protocol_c15_rules.csv", "913")
    num("15", "of these, finish reason \"error\"", len(repl_err), "cells", "260 primary runs",
        "protocol_c15_rules.csv", "10")
    num("15", "of these, second program has the same bytes as the first", len(repl_same), "cells", "260 primary runs",
        "protocol_c15_rules.csv", "445")
    lost = sum(g(ih, k_) and not g(fh, k_) for k_ in repl)
    gained = sum(not g(ih, k_) and g(fh, k_) for k_ in repl)
    num("15", "replacements that turned a passing initial program into a failing final one", lost, "cells",
        "260 primary runs, all 26 models", "protocol_c15_rules.csv", "1,274", "panel alone: 1,047 (manuscript)")
    num("15", "replacements that turned a failing initial program into a passing final one", gained, "cells",
        "260 primary runs, all 26 models", "protocol_c15_rules.csv", "4,355")
    num("15", "cells where an empty second response left the initial program as final", len(empty2), "cells",
        "260 primary runs", "protocol_c15_rules.csv", "34 (27 empty body, 7 at the limit)",
        f"{len(empty2) - len(empty2_len)} empty body, {len(empty2_len)} at the limit with a program in the cell")
    num("15", "first replies with text and finish reason \"error\"", resp[(1, "text", "error")], "replies",
        "260 primary runs", "protocol_c15_rules.csv", "27")
    num("15", "first responses with a body but no text (finish reason stop, error)",
        f"{resp[(1, 'no text', 'stop')]}, {resp[(1, 'no text', 'error')]}", "responses", "260 primary runs",
        "protocol_c15_rules.csv", "3, 6")

    # alternative rules, from the stored grades of the two programs
    repl_set, empty2_set = set(repl), set(empty2)
    m_r2 = {c: np.zeros((5, T), dtype=bool) for c in configs}     # second reply not complete
    m_r3b = {c: np.zeros((5, T), dtype=bool) for c in configs}    # second program failed the public check in the run
    m_e2 = {c: np.zeros((5, T), dtype=bool) for c in configs}     # empty second response
    m_e1 = {c: np.zeros((5, T), dtype=bool) for c in configs}     # restarted after a first response without text
    n_r3b_none = 0
    for key in repl:
        c = (key[0], key[1])
        if a2_finish[key] != "stop":
            m_r2[c][key[2] - 1, tidx[key[3]]] = True
        if run_pub2[key] is None:
            n_r3b_none += 1
        elif not run_pub2[key]:
            m_r3b[c][key[2] - 1, tidx[key[3]]] = True
    for key in empty2:
        m_e2[(key[0], key[1])][key[2] - 1, tidx[key[3]]] = True
    for key in empty_first_cells:
        m_e1[(key[0], key[1])][key[2] - 1, tidx[key[3]]] = True
    if n_r3b_none:
        raise SystemExit("replacement without a logged public result of the second program")
    RULES = [
        ("R0", "Reported: the second program always replaces the first"),
        ("R1", "Initial program only"),
        ("R2", "Second program only if its reply was complete (finish reason \"stop\"), else the first"),
        ("R3", "Second program only if it passes the public tests at grading, else the first"),
        ("R3run", "As R3, with the public result that the harness logged during the run"),
        ("R4", "Either program passes (upper limit, not a rule)"),
        ("R5", "Both programs pass (lower limit, not a rule)"),
        ("E2", "R0, with cells of an empty second response counted as failures"),
        ("E1", "R0, with cells restarted after a first response without text counted as failures"),
        ("E14", "R0, with cells of a first program discarded after a failed second call counted as failures"),
    ]
    rule_pass = {}
    for c in configs:
        rule_pass[("R0", c)] = fh[c]
        rule_pass[("R1", c)] = ih[c]
        rule_pass[("R2", c)] = np.where(m_r2[c], ih[c], fh[c])
        rule_pass[("R3", c)] = np.where(rp[c] & ~fp[c], ih[c], fh[c])
        rule_pass[("R3run", c)] = np.where(m_r3b[c], ih[c], fh[c])
        rule_pass[("R4", c)] = fh[c] | ih[c]
        rule_pass[("R5", c)] = fh[c] & ih[c]
        rule_pass[("E2", c)] = fh[c] & ~m_e2[c]
        rule_pass[("E1", c)] = fh[c] & ~m_e1[c]
        rule_pass[("E14", c)] = fh[c] & ~aff_mask[c]
    rb_rows = []
    for c in configs:
        s, p = c
        rb_rows.append([s, meta[s]["arm"], meta[s]["group"], p] + [f"{100 * rule_pass[(r, c)].mean():.2f}" for r, _ in RULES]
                       + [int(m_r2[c].sum()), int((rp[c] & ~fp[c]).sum()), int(m_r3b[c].sum()), int(m_e2[c].sum()),
                          int(m_e1[c].sum()), int(aff_mask[c].sum())])
    write_csv("protocol_c15_rates_by_model.csv",
              ["model", "arm", "group", "prompt"] + [r + "_pct" for r, _ in RULES]
              + ["cells_changed_by_R2", "cells_changed_by_R3", "cells_changed_by_R3run", "cells_E2", "cells_E1",
                 "cells_E14"], rb_rows)
    sum_rows = []
    md = []
    for plabel, pp in (("standard", ["std"]), ("secure", ["sec"]), ("both", L.PROMPTS)):
        cs = [(s, p) for s in panel for p in pp]
        r0m = {s: float(np.mean([rule_pass[("R0", (s, p))].mean() for p in pp])) for s in panel}
        r0 = float(np.mean([rule_pass[("R0", c)].mean() for c in cs]))
        for r, rlabel in RULES:
            rm = {s: float(np.mean([rule_pass[(r, (s, p))].mean() for p in pp])) for s in panel}
            rate = float(np.mean([rule_pass[(r, c)].mean() for c in cs]))
            diffs = {s: 100 * (rm[s] - r0m[s]) for s in panel}
            big_s = max(diffs, key=lambda s: abs(diffs[s]))
            tau = L.kendall_b([r0m[s] for s in panel], [rm[s] for s in panel])
            same = order_of(rm, panel) == order_of(r0m, panel)
            pc = ""
            pc_m = ""
            if r in ("R0", "R3", "R3run") and len(pp) == 1:
                ns, nmc, _, _ = pair_counts({s: rule_pass[(r, (s, pp[0]))] for s in panel}, sets["all"])
                pc, pc_m = ns, nmc
            sum_rows.append([plabel, r, rlabel, f"{100 * rate:.2f}", f"{100 * (rate - r0):.2f}", f"{diffs[big_s]:.2f}",
                             big_s, f"{tau:.4f}", int(same), pc, pc_m])
            if plabel == "standard":
                md.append([r, rlabel, f"{100 * rate:.2f}", f"{100 * (rate - r0):+.2f}",
                           f"{diffs[big_s]:+.1f} ({big_s})", f"{tau:.3f}", pc, pc_m])
                pre = {"R0": ("59.96", "", ""), "R1": ("56.51", "15.9 (Ministral 14B)", "0.977"),
                       "R2": ("", "", ""), "R3": ("59.96", "0.8", "0.985"), "R4": ("61.41", "2.2", "0.977"),
                       "R5": ("55.07", "18.0", "0.977")}.get(r, ("", "", ""))
                num("15", f"pass rate of the panel under rule {r} ({rlabel})", f"{100 * rate:.2f}", "percent",
                    "panel, standard prompt, all tasks", "protocol_c15_summary.csv, pass_pct", pre[0])
                if r != "R0":
                    num("15", f"largest change for one model under rule {r}", f"{diffs[big_s]:+.1f} ({big_s})",
                        "points", "panel, standard prompt, all tasks", "protocol_c15_summary.csv, largest_change_pp",
                        pre[1])
                    num("15", f"Kendall's tau-b of the order under rule {r} with the reported order", f"{tau:.3f}", "",
                        "19 panel models, standard prompt, all tasks", "protocol_c15_summary.csv, tau_b", pre[2])
                if r == "R3":
                    num("15", "pairs separated under rule R3, exact sign-flip test and McNemar on majority, Holm over "
                        "171", f"{pc} and {pc_m}", "pairs of 171", "panel, standard prompt, all tasks",
                        "protocol_c15_summary.csv", "", f"reported rule: {base_pairs[('std', 'all')][0]} and "
                        f"{base_pairs[('std', 'all')][1]}")
    write_csv("protocol_c15_summary.csv",
              ["prompt", "rule", "description", "pass_pct", "change_pp", "largest_change_pp", "model_of_largest_change",
               "tau_b", "same_order", "pairs_signflip_holm", "pairs_mcnemar_holm"], sum_rows)
    A("Pass rates of the panel under alternative rules, standard prompt, all tasks, hidden grade. Each rule uses "
      "only the stored grades of the initial and the final program of a cell. R4 and R5 are the limits for any "
      "rule that picks one of the two stored programs. The pair counts are for the exact sign-flip test and for "
      "the McNemar test on the majority outcome, Holm over 171 pairs. The secure prompt and both prompts together "
      "are in `protocol_c15_summary.csv`, and the rates per model in `protocol_c15_rates_by_model.csv`.")
    A("")
    A(L.md_table(["Rule", "Description", "Pass rate %", "Change, points", "Largest change for one model", "Tau-b",
                  "Pairs, sign-flip", "Pairs, McNemar"], md))
    A("")
    ncell_all = {r: sum(int(m[c].sum()) for c in configs) for r, m in (("R2", m_r2), ("R3run", m_r3b), ("E2", m_e2),
                                                                      ("E1", m_e1))}
    ncell_pan = {r: sum(int(m[c].sum()) for c in pconfigs) for r, m in (("R2", m_r2), ("R3run", m_r3b), ("E2", m_e2),
                                                                       ("E1", m_e1))}
    r2_net = sum(int((rule_pass[("R2", c)].astype(int) - fh[c].astype(int)).sum()) for c in configs)
    r2_gain = sum(int((rule_pass[("R2", c)] & ~fh[c]).sum()) for c in configs)
    r2_loss = sum(int((~rule_pass[("R2", c)] & fh[c]).sum()) for c in configs)
    r3_cells = sum(int((rp[c] & ~fp[c]).sum()) for c in pconfigs)
    A(f"Cells that each rule touches. R2 concerns {ncell_all['R2']} cells over all models ({ncell_pan['R2']} in the "
      f"panel), where the second reply held text and did not end with finish reason \"stop\". Over all models it "
      f"regains {r2_gain} passes and loses {r2_loss}, a net change of {r2_net:+d} passes. R3 concerns "
      f"{r3_cells:,} panel cells (both prompts) whose second program fails the public tests at grading, and R3run "
      f"{ncell_pan['R3run']:,} panel cells whose second program failed the public check during the run. E2 concerns "
      f"{ncell_all['E2']} cells ({ncell_pan['E2']} in the panel), E1 {ncell_all['E1']} cells ({ncell_pan['E1']} in "
      f"the panel). The 58 cells without a program (first reply at the output limit without text) all belong to one "
      "conference model, so leaving them out does not change any panel value.")
    A("")
    num("15", "net change in passes under rule R2 over all models (regained, lost)", f"{r2_net:+d} ({r2_gain}, {r2_loss})",
        "cells", "all 26 models, both prompts", "protocol.md, section 5", "+19 for the 913 cells (25 regained, 6 lost)")
    num("15", "cells that rule R2 concerns", f"{ncell_all['R2']} ({ncell_pan['R2']} panel)", "cells",
        "all 26 models, both prompts", "protocol_c15_rates_by_model.csv, cells_changed_by_R2", "923 (913 + 10)")
    num("15", "cells restarted after a first response without text", f"{ncell_all['E1']} ({ncell_pan['E1']} panel)",
        "cells", "all 26 models, both prompts", "protocol_c15_rates_by_model.csv, cells_E1", "at most 79")
    md = []
    for s in sorted(panel, key=lambda s: -rule_pass[("R0", (s, "std"))].mean()):
        md.append([s] + [pct(rule_pass[(r, (s, "std"))].mean()) for r, _ in RULES])
    A("Per panel model, standard prompt, percent:")
    A("")
    A(L.md_table(["Model"] + [r for r, _ in RULES], md))
    A("")

    # ================================================================ 6. items 16 and 17
    A("## 6. Items 16 and 17. Evaluator and double grading")
    A("")
    A("### 6a. The cells with differing double gradings")
    A("")
    eight = []
    for c in configs:
        s, p = c
        for k0, i in zip(*np.nonzero(fh[c] != fh2[c])):
            eight.append([f"r3-{s}-{p}-rep{k0 + 1}", s, p, int(k0 + 1), tasks[i], tset[tasks[i]],
                          "pass" if fh[c][k0, i] else "fail", "pass" if fh2[c][k0, i] else "fail",
                          "".join("P" if v else "F" for v in fh[c][:, i]),
                          "".join("P" if v else "F" for v in fh2[c][:, i]),
                          int(fp[c][k0, i]), int(rp[c][k0, i])])
    write_csv("protocol_c17_eight.csv", ["run", "model", "prompt", "rep", "task", "task_set", "first_grading",
                                         "second_grading", "five_reps_first_grading", "five_reps_second_grading",
                                         "final_public_pass", "second_call"], eight)
    A(L.md_table(["Run", "Task", "First grading", "Second grading", "Five repetitions, first grading",
                  "Five repetitions, second grading"], [[r[0], r[4], r[6], r[7], r[8], r[9]] for r in eight]))
    A("")
    n_pf = sum(1 for r in eight if r[6] == "pass")
    A(f"{n_pf} of the {len(eight)} programs pass in the first grading and fail in the second, and {len(eight) - n_pf} "
      f"fail in the first and pass in the second. {sum(1 for r in eight if r[2] == 'std')} of the {len(eight)} are "
      f"under the standard prompt, and {sum(1 for r in eight if meta[r[1]]['arm'] == 'panel')} belong to panel models.")
    A("")
    num("17", "programs with differing double gradings", len(eight), "of 100,302 programs", "260 primary runs",
        "protocol_c17_eight.csv", "8")
    num("17", "direction of the eight: first pass then fail, first fail then pass", f"{n_pf}, {len(eight) - n_pf}",
        "programs", "260 primary runs", "protocol_c17_eight.csv", "5, 3")
    ALTS = [("second", lambda c: fh2[c]), ("either", lambda c: fh[c] | fh2[c]), ("both", lambda c: fh[c] & fh2[c])]
    alt_rows = []
    md = []
    prompt_rows = []
    pe = {r["model"]: r for r in read_rows("r3_prompt_effect.csv")}
    rel = {(r["model"], r["prompt"]): r for r in read_rows("r3_reliability.csv")}
    aff_models = sorted({r[1] for r in eight}, key=slugs.index)
    for s in aff_models:
        a_, b_, pv = L.mcnemar_exact(fh[(s, "std")].sum(axis=0) >= 3, fh[(s, "sec")].sum(axis=0) >= 3)
        if (a_, b_) != (int(pe[s]["std_only_tasks"]), int(pe[s]["sec_only_tasks"])) or f"{pv:.6f}" != pe[s]["p_exact"]:
            check(f"prompt test of {s} reproduces r3_prompt_effect.csv", "yes", "NO", "reports/r3/r3_prompt_effect.csv")
    check("prompt tests of the models concerned reproduce r3_prompt_effect.csv", len(aff_models), len(aff_models),
          "reports/r3/r3_prompt_effect.csv")
    for aname, fn in [("first", lambda c: fh[c])] + ALTS:
        X = {c: fn(c) for c in configs}
        changed = [(c, int(fh[c].sum()), int(X[c].sum())) for c in configs if int(X[c].sum()) != int(fh[c].sum())]
        one_dec = [c for c in configs if f"{100 * X[c].mean():.1f}" != f"{100 * fh[c].mean():.1f}"]
        max_ch = max([abs(100 * (X[c].mean() - fh[c].mean())) for c in configs])
        maj_ch = [(c, tasks[i]) for c in configs for i in np.nonzero((X[c].sum(axis=0) >= 3) != (fh[c].sum(axis=0) >= 3))[0]]
        mix_ch = []
        kap_ch = []
        for c in configs:
            k = X[c].sum(axis=0)
            mx = int(np.sum((k > 0) & (k < 5)))
            if mx != mixed_final[c]:
                mix_ch.append((c, mixed_final[c], mx))
            kap = L.fleiss_kappa(np.stack([5 - k, k], axis=1).astype(float), 5)
            if aname == "first":
                if f"{kap:.4f}" != rel[c]["fleiss_kappa"]:
                    check(f"Fleiss kappa of {c} reproduces r3_reliability.csv", rel[c]["fleiss_kappa"], f"{kap:.4f}",
                          "reports/r3/r3_reliability.csv")
            elif f"{kap:.4f}" != rel[c]["fleiss_kappa"]:
                kap_ch.append((c, rel[c]["fleiss_kappa"], f"{kap:.4f}"))
        med_mixed = float(np.median([int(np.sum((X[c].sum(axis=0) > 0) & (X[c].sum(axis=0) < 5))) for c in configs])) / T
        orders_same = []
        for p in L.PROMPTS:
            r0 = {s: float(fh[(s, p)].mean()) for s in slugs}
            r1 = {s: float(X[(s, p)].mean()) for s in slugs}
            orders_same.append(order_of(r0, slugs) == order_of(r1, slugs))
        pcs = {}
        for p in L.PROMPTS:
            for name, mask in sets.items():
                pcs[(p, name)] = pair_counts({s: X[(s, p)] for s in panel}, mask)[:2]
        pair_same = all(pcs[k_] == base_pairs[k_][:2] for k_ in pcs)
        pair_diffs = []
        for p in L.PROMPTS:
            for name in sets:
                alt = pair_counts({s: X[(s, p)] for s in panel}, sets[name])
                for test, j in (("sign-flip", 2), ("McNemar", 3)):
                    for a_, b_ in sorted(base_pairs[(p, name)][j] ^ alt[j]):
                        pair_diffs.append(f"{test}, {L.VARIANT[p]} prompt, {name} tasks: {a_} and {b_} "
                                          f"({'no longer' if (a_, b_) in base_pairs[(p, name)][j] else 'newly'} separated)")
        pair_sets_same = not pair_diffs
        PAIR_DIFFS[aname] = pair_diffs
        alt_rows.append([aname, len(changed), "; ".join(f"{c[0]} {c[1]} {a_}->{b_}" for c, a_, b_ in changed),
                         len(one_dec), "; ".join(f"{c[0]} {c[1]} {100 * fh[c].mean():.1f}->{100 * X[c].mean():.1f}"
                                                 for c in one_dec), f"{max_ch:.3f}", len(maj_ch),
                         "; ".join(f"{c[0]} {c[1]} {t}" for c, t in maj_ch), len(mix_ch),
                         "; ".join(f"{c[0]} {c[1]} {a_}->{b_}" for c, a_, b_ in mix_ch), f"{100 * med_mixed:.1f}",
                         int(orders_same[0]), int(orders_same[1]),
                         pcs[("std", "all")][0], pcs[("std", "v1")][0], pcs[("std", "v2")][0],
                         pcs[("std", "all")][1], pcs[("std", "v1")][1], pcs[("std", "v2")][1],
                         pcs[("sec", "all")][0], pcs[("sec", "v1")][0], pcs[("sec", "v2")][0],
                         pcs[("sec", "all")][1], pcs[("sec", "v1")][1], pcs[("sec", "v2")][1],
                         int(pair_sets_same), len(kap_ch),
                         "; ".join(f"{c[0]} {c[1]} {a_}->{b_}" for c, a_, b_ in kap_ch)])
        md.append([aname, len(changed), len(one_dec), f"{max_ch:.2f}", len(maj_ch), len(mix_ch), f"{100 * med_mixed:.1f}",
                   "yes" if all(orders_same) else "no",
                   f"{pcs[('std', 'all')][0]}, {pcs[('std', 'v1')][0]}, {pcs[('std', 'v2')][0]}",
                   f"{pcs[('std', 'all')][1]}, {pcs[('std', 'v1')][1]}, {pcs[('std', 'v2')][1]}",
                   f"{pcs[('sec', 'all')][0]}, {pcs[('sec', 'v1')][0]}, {pcs[('sec', 'v2')][0]}",
                   f"{pcs[('sec', 'all')][1]}, {pcs[('sec', 'v1')][1]}, {pcs[('sec', 'v2')][1]}",
                   "yes" if pair_sets_same else "no"])
        for s in aff_models:
            ks, kc = X[(s, "std")].sum(axis=0), X[(s, "sec")].sum(axis=0)
            a_, b_, pv = L.mcnemar_exact(ks >= 3, kc >= 3)
            psf = L.signflip_exact(kc.astype(int) - ks.astype(int))
            prompt_rows.append([aname, s, f"{100 * X[(s, 'std')].mean():.2f}", f"{100 * X[(s, 'sec')].mean():.2f}",
                                f"{100 * (X[(s, 'sec')].mean() - X[(s, 'std')].mean()):.2f}", a_, b_, f"{pv:.6f}",
                                f"{psf:.6f}"])
        if aname != "first":
            pre = {"second": ("6 configurations, at most 0.1", "1 (Mistral Small 3.2, secure, task322)"),
                   "either": ("", "0"), "both": ("", "")}[aname]
            num("17", f"configurations whose pass rate changes at one decimal, {aname} grading", len(one_dec),
                "of 52 configurations", "26 models, 2 prompts", "protocol_c17_alternatives.csv", pre[0],
                "; ".join(f"{c[0]} {c[1]} {100 * fh[c].mean():.1f} to {100 * X[c].mean():.1f}" for c in one_dec))
            num("17", f"largest change of a pass rate, {aname} grading", f"{max_ch:.2f}", "points",
                "52 configurations", "protocol_c17_alternatives.csv, largest_change_pp")
            num("17", f"majority outcomes that change, {aname} grading", len(maj_ch), "of 20,072", "26 models, 2 prompts, "
                "386 tasks", "protocol_c17_alternatives.csv", pre[1], "; ".join(f"{c[0]} {c[1]} {t}" for c, t in maj_ch))
            num("17", f"configurations whose count of mixed tasks changes, {aname} grading", len(mix_ch),
                "of 52 configurations", "26 models, 2 prompts", "protocol_c17_alternatives.csv", "",
                "; ".join(f"{c[0]} {c[1]} {a_} to {b_}" for c, a_, b_ in mix_ch))
            num("17", f"order of the 26 models the same under both prompts, {aname} grading",
                "yes" if all(orders_same) else "no", "", "26 models, each prompt", "protocol_c17_alternatives.csv", "yes")
            num("17", f"pair counts and the sets of separated pairs unchanged in all six families, both tests, {aname} "
                "grading", "yes" if (pair_same and pair_sets_same) else "no", "", "panel, 2 prompts, 3 task sets",
                "protocol_c17_alternatives.csv", "unchanged (argued, not computed)", "; ".join(pair_diffs))
    write_csv("protocol_c17_alternatives.csv",
              ["grading", "configurations_with_changed_pass_count", "which", "configurations_changed_at_one_decimal",
               "which_one_decimal", "largest_change_pp", "majority_outcomes_changed", "which_majority",
               "configurations_with_changed_mixed_count", "which_mixed", "median_mixed_share_52_pct",
               "order_26_same_std", "order_26_same_sec", "signflip_std_all", "signflip_std_v1", "signflip_std_v2",
               "mcnemar_std_all", "mcnemar_std_v1", "mcnemar_std_v2", "signflip_sec_all", "signflip_sec_v1",
               "signflip_sec_v2", "mcnemar_sec_all", "mcnemar_sec_v1", "mcnemar_sec_v2", "separated_pair_sets_same",
               "configurations_with_changed_fleiss_kappa", "which_kappa"], alt_rows)
    write_csv("protocol_c17_prompt_tests.csv",
              ["grading", "model", "std_pct", "sec_pct", "difference_pp", "std_only_tasks", "sec_only_tasks",
               "p_mcnemar_majority", "p_signflip_exact"], prompt_rows)
    A("Statistics under the other gradings. \"second\" uses the second grading in place of the first, \"either\" "
      "counts a pass if one of the two gradings passes, \"both\" if both pass. Pair counts are given as all tasks, "
      "v1, v2 for the 171 pairs of panel models, Holm within each family.")
    A("")
    A(L.md_table(["Grading", "Configurations with a changed pass count", "Changed at one decimal",
                  "Largest change, points", "Majority outcomes changed (of 20,072)",
                  "Configurations with a changed mixed count", "Median mixed share, 52 configurations, %",
                  "Order of 26 models same, both prompts", "Sign-flip pairs, standard", "McNemar pairs, standard",
                  "Sign-flip pairs, secure", "McNemar pairs, secure", "Same pairs separated"], md))
    A("")
    A("Details of the changes, from `protocol_c17_alternatives.csv`:")
    A("")
    for r in alt_rows[1:]:
        A(f"- {r[0]}: pass counts {r[2] or 'none'}. Majority outcomes: {r[7] or 'none'}. Mixed counts: {r[9] or 'none'}. "
          f"Fleiss kappa at four decimals: {r[27] or 'none'}. Pairs of panel models whose test result changes: "
          f"{'; '.join(PAIR_DIFFS[r[0]]) or 'none'}.")
    A("")
    A("Prompt test of each model with a differing cell (secure minus standard, McNemar on the majority outcome "
      "and exact sign-flip test on the per-task difference, not corrected):")
    A("")
    A(L.md_table(["Grading", "Model", "Standard %", "Secure %", "Difference, points", "Standard only", "Secure only",
                  "p, McNemar", "p, sign-flip"], prompt_rows))
    A("")
    A("Not computed here: the bootstrap intervals, the variance decomposition and the other outputs of "
      "`scripts/ext/r3_stats.py` under the other gradings. The specification asks for a rerun of that script with "
      "a switch for the grade column. The script was not changed or run for this report, see `DEPARTURES.md`. "
      "The second grading ran directly after the first in the same worker, so it is not an independent repeat.")
    A("")

    # 6b identical programs
    A("### 6b. Programs with identical text that were graded more than once")
    A("")
    A("A program is identified by its task and the stored hash of its file (`sha256_final`, `sha256_attempt1`, "
      "the first 16 hexadecimal digits of SHA-256). The first table uses the final program of every cell. Each "
      "cell is one grading on the public tests and one first grading on the hidden tests.")
    A("")
    grp = defaultdict(list)   # (task, hash) -> list of (run, hidden, public)
    for c in configs:
        s, p = c
        sh = G[c]["sha256_final"]
        for k0 in range(5):
            for i in range(T):
                if pres[c][k0, i]:
                    grp[(tasks[i], sh[k0, i])].append(((s, p, k0 + 1), bool(fh[c][k0, i]), bool(fp[c][k0, i])))
    multi = {k_: v for k_, v in grp.items() if len(v) > 1}
    multi_runs = {k_: v for k_, v in multi.items() if len({x[0] for x in v}) > 1}
    multi_models = {k_: v for k_, v in multi.items() if len({x[0][0] for x in v}) > 1}
    disc_h = {k_: v for k_, v in multi.items() if len({x[1] for x in v}) > 1}
    disc_p = {k_: v for k_, v in multi.items() if len({x[2] for x in v}) > 1}
    n_multi_cells = sum(len(v) for v in multi.values())
    id_rows = [["final programs", len(grp), len(multi), n_multi_cells, n_multi_cells - len(multi), len(multi_runs),
                len(multi_models), len(disc_h), "; ".join(sorted(f"{k_[0]} ({sum(x[1] for x in v)} pass of {len(v)})"
                                                               for k_, v in disc_h.items())),
                len(disc_p), "; ".join(sorted(f"{k_[0]} ({sum(x[2] for x in v)} pass of {len(v)})"
                                              for k_, v in disc_p.items()))]]
    # pooled: every grading that was made, final programs and initial programs that differ from the final one
    grp2 = defaultdict(list)
    for c in configs:
        s, p = c
        shf, sh1 = G[c]["sha256_final"], G[c]["sha256_attempt1"]
        for k0 in range(5):
            for i in range(T):
                if not pres[c][k0, i]:
                    continue
                grp2[(tasks[i], shf[k0, i])].append(((s, p, k0 + 1, "final"), bool(fh[c][k0, i]), bool(fp[c][k0, i])))
                if sh1[k0, i] and sh1[k0, i] != shf[k0, i]:
                    grp2[(tasks[i], sh1[k0, i])].append(((s, p, k0 + 1, "initial"), bool(ih[c][k0, i]), bool(ip[c][k0, i])))
    multi2 = {k_: v for k_, v in grp2.items() if len(v) > 1}
    disc_h2 = {k_: v for k_, v in multi2.items() if len({x[1] for x in v}) > 1}
    disc_p2 = {k_: v for k_, v in multi2.items() if len({x[2] for x in v}) > 1}
    n2 = sum(len(v) for v in multi2.values())
    id_rows.append(["final programs and initial programs that differ from the final one", len(grp2), len(multi2), n2,
                    n2 - len(multi2), len({k_ for k_, v in multi2.items() if len({x[0][:3] for x in v}) > 1}),
                    len({k_ for k_, v in multi2.items() if len({x[0][0] for x in v}) > 1}), len(disc_h2),
                    "; ".join(sorted(f"{k_[0]} ({sum(x[1] for x in v)} pass of {len(v)})" for k_, v in disc_h2.items())),
                    len(disc_p2),
                    "; ".join(sorted(f"{k_[0]} ({sum(x[2] for x in v)} pass of {len(v)})" for k_, v in disc_p2.items()))])
    write_csv("protocol_c17_identical.csv",
              ["programs_counted", "distinct_programs", "graded_more_than_once", "gradings_of_these",
               "further_gradings", "of_these_in_more_than_one_run", "of_these_from_more_than_one_model",
               "with_differing_hidden_grade", "tasks_hidden", "with_differing_public_grade", "tasks_public"], id_rows)
    A(L.md_table(["Programs counted", "Distinct programs (task and hash)", "Graded more than once", "Gradings of these",
                  "Further gradings", "In more than one run", "From more than one model",
                  "With differing hidden grade", "Tasks", "With differing public grade", "Tasks"], id_rows))
    A("")
    det = []
    for k_, v in sorted(disc_h2.items()):
        det.append([k_[0], k_[1], "hidden", "; ".join(f"r3-{x[0][0]}-{x[0][1]}-rep{x[0][2]} {x[0][3]} "
                                                      f"{'pass' if x[1] else 'fail'}" for x in v)])
    for k_, v in sorted(disc_p2.items()):
        det.append([k_[0], k_[1], "public", "; ".join(f"r3-{x[0][0]}-{x[0][1]}-rep{x[0][2]} {x[0][3]} "
                                                      f"{'pass' if x[2] else 'fail'}" for x in v)])
    write_csv("protocol_c17_identical_differing.csv", ["task", "hash", "suite", "gradings"], det)
    # mixed triples and identical programs
    trip_mixed = trip_mixed5 = trip_ident5 = trip_both = 0
    for c in configs:
        k = fh[c].sum(axis=0)
        sh = G[c]["sha256_final"]
        for i in np.nonzero((k > 0) & (k < 5))[0]:
            trip_mixed += 1
            if pres[c][:, i].all():
                trip_mixed5 += 1
                if len(set(sh[:, i])) == 1:
                    trip_ident5 += 1
            by = defaultdict(set)
            for k0 in range(5):
                if pres[c][k0, i]:
                    by[sh[k0, i]].add(bool(fh[c][k0, i]))
            trip_both += int(any(len(v) > 1 for v in by.values()))
    A(f"Tasks with mixed outcomes and identical programs. {trip_mixed:,} of the 20,072 triples of model, prompt and "
      f"task have mixed outcomes under the first hidden grading. {trip_mixed5:,} of them hold five stored programs. "
      f"In {trip_ident5} of these the five programs are identical. In {trip_both} mixed triples one identical "
      "program received both grades in different repetitions. The gradings with differing results are listed in "
      "`protocol_c17_identical_differing.csv`.")
    A("")
    runs_h = {f"r3-{x[0][0]}-{x[0][1]}-rep{x[0][2]}" for v in disc_p.values() for x in v if not x[2]}
    runs_8 = {r[0] for r in eight}
    A(f"The public failures among identical final programs lie in {len(runs_h)} runs ("
      + ", ".join(sorted(runs_h)) + f"). {len(runs_h & runs_8)} of these runs also hold one of the cells with "
      "differing double gradings. This may point to a condition of the machine during the grading of these runs. "
      "The record does not show a cause.")
    A("")
    A("Limit. Programs that occur more than once are probably shorter and simpler than the others, so this is "
      "evidence for the recurring programs. The hash is the first 64 bits of SHA-256, and equal hashes within one "
      "task are taken as equal text.")
    A("")
    num("16, 17", "distinct final programs by task and hash", len(grp), "programs", "100,302 cells with a program",
        "protocol_c17_identical.csv, row 1", "76,130")
    num("16, 17", "of these, graded in more than one cell", len(multi), "programs", "same",
        "protocol_c17_identical.csv, row 1", "11,624", f"{len(multi_runs)} of them in more than one run")
    num("16, 17", "cells that hold these programs, and further gradings", f"{n_multi_cells}, {n_multi_cells - len(multi)}",
        "cells", "same", "protocol_c17_identical.csv, row 1", "35,796, 24,172")
    num("16, 17", "identical programs with differing first hidden grade", len(disc_h), "programs of "
        f"{len(multi):,}", "same", "protocol_c17_identical.csv, row 1", "3 (two on task322, one on task151)",
        id_rows[0][8])
    num("16, 17", "identical programs with differing public grade at grading", len(disc_p), "programs of "
        f"{len(multi):,}", "same", "protocol_c17_identical.csv, row 1", "3 (task055, task06, task10)", id_rows[0][10])
    num("16, 17", "same check with initial programs included: programs graded more than once, differing hidden, "
        "differing public", f"{len(multi2)}, {len(disc_h2)}, {len(disc_p2)}", "programs",
        "all gradings of final programs and of initial programs that differ from the final one",
        "protocol_c17_identical.csv, row 2")
    num("16, 17", "triples with mixed outcomes", trip_mixed, "of 20,072", "26 models, 2 prompts, 386 tasks, first "
        "hidden grading", "protocol.md, section 6b", "3,047")
    num("16, 17", "mixed triples with five stored programs, and with five identical programs",
        f"{trip_mixed5}, {trip_ident5}", "triples", "same", "protocol.md, section 6b", "3,034, 0")
    num("16, 17", "mixed triples in which one identical program received both grades", trip_both, "triples", "same",
        "protocol.md, section 6b", "2")

    # 6c public check during generation
    A("### 6c. The public check during generation as a second evaluator")
    A("")
    A("The agent runs the public tests on the initial program with a limit of 60 seconds and stops at the first "
      "failing test. Its result is in the `repair_decision` event. The grader runs the public tests again on the "
      "stored initial program, with a limit of 180 seconds. The comparison below uses the last start of each "
      "cell, whose initial program is the stored one.")
    A("")
    d_fp = []   # failed in the run, pass at grading
    d_pf = []   # passed in the run, fail at grading
    n_cmp = 0
    for key in present_keys:
        if key not in run_pub1:
            continue
        n_cmp += 1
        a_, b_ = run_pub1[key], g(ip, key)
        if a_ and not b_:
            d_pf.append(key)
        elif b_ and not a_:
            d_fp.append(key)
    t_fp, t_pf = Counter(k_[3] for k_ in d_fp), Counter(k_[3] for k_ in d_pf)
    # second program
    d2_fp = [key for key in repl if run_pub2[key] is False and g(fp, key)]
    d2_pf = [key for key in repl if run_pub2[key] is True and not g(fp, key)]
    # duration of the public check, all starts with a decision
    dur_hist = Counter()
    limit_hits = []        # (key, start, is_final)
    long_fail = 0
    n_fail_checks = n_pass_checks = 0
    for key, st in S.items():
        for x in st:
            if x["dec"] is None:
                continue
            d_ = L.epoch_s(x["dec"]["ts"]) - L.epoch_s(x["a1"]["ts"]) - float(x["a1"]["wall_s"])
            passed = bool(x["dec"]["attempt1_public_pass"])
            n_pass_checks += passed
            n_fail_checks += not passed
            b = ("under 5" if d_ < 5 else "5 to 30" if d_ < 30 else "30 to 60" if d_ < LIMIT_LO else
                 "60 to 62" if d_ < LIMIT_HI else "62 and more")
            dur_hist[(b, passed)] += 1
            if not passed and LIMIT_LO <= d_ < LIMIT_HI:
                limit_hits.append((key, x, x is st[-1]))
            if not passed and d_ >= LIMIT_HI:
                long_fail += 1
    dur2 = Counter()
    limit2 = 0
    for key, st in S.items():
        for x in st:
            if x["res"] is None or not x["res"]["repair_produced_code"]:
                continue
            d_ = L.epoch_s(x["res"]["ts"]) - L.epoch_s(x["a2"]["ts"]) - float(x["a2"]["wall_s"])
            ok = bool(x["res"]["repair_public_pass"])
            if not ok and LIMIT_LO <= d_ < LIMIT_HI:
                limit2 += 1
            dur2[("60 to 62" if LIMIT_LO <= d_ < LIMIT_HI else "other", ok)] += 1
    hits_second = [h for h in limit_hits if h[1]["a2"] is not None]
    hits_final = [h for h in limit_hits if h[2]]
    hits_final_pub = [h for h in hits_final if g(ip, h[0])]
    hits_final_hid = [h for h in hits_final if g(ih, h[0])]
    hits_final_hid_lost = [h for h in hits_final if g(ih, h[0]) and not g(fh, h[0])]
    hit_tasks = Counter(h[0][3] for h in limit_hits)
    hit_models = Counter(h[0][0] for h in limit_hits)
    pc_rows = [
        ["cells compared (last start, program stored)", n_cmp, ""],
        ["public check failed during generation, initial program passes the public tests at grading", len(d_fp),
         "; ".join(f"{t} {v}" for t, v in t_fp.most_common())],
        ["public check passed during generation, initial program fails the public tests at grading", len(d_pf),
         "; ".join(f"{t} {v}" for t, v in t_pf.most_common())],
        ["second program: check failed during generation, passes at grading", len(d2_fp),
         "; ".join(f"{t} {v}" for t, v in Counter(k_[3] for k_ in d2_fp).most_common(8))],
        ["second program: check passed during generation, fails at grading", len(d2_pf),
         "; ".join(f"{t} {v}" for t, v in Counter(k_[3] for k_ in d2_pf).most_common(8))],
        ["public checks of initial programs, all starts: failed", n_fail_checks, ""],
        ["public checks of initial programs, all starts: passed", n_pass_checks, ""],
    ]
    for b in ("under 5", "5 to 30", "30 to 60", "60 to 62", "62 and more"):
        pc_rows.append([f"estimated duration {b} s: failed checks", dur_hist[(b, False)], ""])
        pc_rows.append([f"estimated duration {b} s: passed checks", dur_hist[(b, True)], ""])
    pc_rows += [
        ["failed checks with an estimated duration of 60 to 62 s (taken as the time limit)", len(limit_hits),
         "tasks: " + "; ".join(f"{t} {v}" for t, v in hit_tasks.most_common(10))],
        ["of these, followed by a second call (reply or provider failure)", len(hits_second),
         "models: " + "; ".join(f"{m_} {v}" for m_, v in hit_models.most_common(8))],
        ["of these, in the last start of a cell", len(hits_final), ""],
        ["of those, stored initial program passes the public tests at grading (180 s)", len(hits_final_pub), ""],
        ["of those, stored initial program passes the hidden tests", len(hits_final_hid), ""],
        ["of those, initial passes hidden and the final program fails", len(hits_final_hid_lost), ""],
        ["checks of second programs with an estimated duration of 60 to 62 s, all failed", limit2, ""],
    ]
    write_csv("protocol_c16_publiccheck.csv", ["quantity", "count", "detail"], pc_rows)
    A(L.md_table(["Quantity", "Count", "Detail"], pc_rows))
    A("")
    A("Method of the estimate. The check does not record its duration or a time-out. The duration is estimated "
      "as the time of the `repair_decision` event minus the time of the event of the first call minus the "
      "recorded duration of that call (`wall_s`). The time of a call event is taken when the call starts, so the "
      "call duration must be subtracted. The estimate includes the time to store the reply. Failed checks "
      f"cluster between {LIMIT_LO:.0f} and {LIMIT_HI:.0f} seconds ({dur_hist[('60 to 62', False)]} failed and "
      f"{dur_hist[('60 to 62', True)]} passed checks there), which is the signature of the limit. The "
      f"{long_fail} failed checks with a longer estimate are not counted. They may be time limits on a machine "
      "that paused. A program that reached the limit of 60 seconds can still fail the public tests for another "
      "reason, so the count is an upper estimate of the second calls that the limit alone caused. The row on the "
      "public result at grading gives the cases where the stored program passes within 180 seconds.")
    A("")
    num("16", "cells where the public result during generation differs from the public result at grading (initial "
        "program)", len(d_fp) + len(d_pf), f"cells of {n_cmp:,}", "last start of every cell with a program",
        "protocol_c16_publiccheck.csv, rows 2 and 3", "28")
    num("16", "of these: failed during generation and pass at grading, and the reverse", f"{len(d_fp)}, {len(d_pf)}",
        "cells", "same", "protocol_c16_publiccheck.csv, rows 2 and 3", "22, 6",
        f"task297: {t_fp.get('task297', 0) + t_pf.get('task297', 0)} (preliminary 18)")
    num("16", "failed public checks at the time limit of 60 s (estimate from event times)", len(limit_hits), "checks",
        "all starts of the 260 runs", "protocol_c16_publiccheck.csv", "about 950",
        "the preliminary value did not subtract the duration of the first call")
    num("16", "second calls that followed a public check at the time limit", len(hits_second), "calls",
        "all starts of the 260 runs", "protocol_c16_publiccheck.csv", "",
        f"{len(hits_final)} of them in the last start of a cell")
    num("16", "of the cells whose last start reached the limit: stored initial program passes the public tests at "
        "grading", len(hits_final_pub), "cells", "last start of every cell", "protocol_c16_publiccheck.csv", "16")
    num("16", "second programs: public result during generation differs from the result at grading",
        f"{len(d2_fp) + len(d2_pf)} ({len(d2_fp)} failed then pass, {len(d2_pf)} passed then fail)", "cells of "
        f"{len(repl):,}", "cells where the second reply replaced the first", "protocol_c16_publiccheck.csv, rows 4 and 5")

    # ================================================================ reproduction table and files
    head = []
    H = head.append
    H("## 0. Reproduction of reported numbers")
    H("")
    H("Each row compares a number that the manuscript, an existing report or the specification gives with the "
      "value that this script computes from the stored data.")
    H("")
    H(L.md_table(["Quantity", "Expected", "Computed", "Agrees", "Source of the expected value"], CHECKS))
    H("")
    bad_checks = [c for c in CHECKS if c[3] != "yes"]
    H(f"{len(CHECKS) - len(bad_checks)} of {len(CHECKS)} checks agree."
      + ("" if not bad_checks else " Rows that do not agree: " + "; ".join(str(c[0]) for c in bad_checks) + "."))
    H("")
    write_csv("protocol_checks.csv", ["quantity", "expected", "computed", "agrees", "source"], CHECKS)
    idx = MD.index("## 1. Item 7. Grade on both parts of the suite")
    text = MD[:idx] + head + MD[idx:]
    REPORT.write_text("\n".join(text) + "\n", encoding="utf-8")

    N = ["# Numbers from `scripts/ext/fb3_protocol.py` (letter P)", "",
         "Generated by the script. One row per number that the manuscript may quote. \"Preliminary\" is the value of "
         "the preliminary checks or of the specification, where one exists. Output files are in `reports/r3_fb3/`.", "",
         L.md_table(["Item", "Quantity", "Value", "Unit", "Sample", "Output file and place", "Preliminary", "Note"],
                    [[str(x).replace("|", "/") for x in r] for r in NUM]), ""]
    NUMBERS.write_text("\n".join(N), encoding="utf-8")
    print(f"wrote {REPORT.relative_to(ROOT)}, {NUMBERS.relative_to(ROOT)} and "
          f"{len(list(OUT.glob('protocol_*.csv')))} csv files; checks that do not agree: {len(bad_checks)}")
    for c in bad_checks:
        print("  MISMATCH", c)


if __name__ == "__main__":
    main()
