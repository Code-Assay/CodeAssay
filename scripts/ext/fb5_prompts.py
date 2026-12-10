#!/usr/bin/env python3
"""Pass rates under the two prompts: values added later.

Specification: reports/r3_fb5/SPEC_prompts_stability.md, sections "Item 7", "Item 8" and "Item 9".
These analyses were specified after the results of the study were known. All of them are exploratory.

Item 7  Per-model prompt differences (secure minus standard): range, number of unadjusted 95% intervals
           that exclude zero, number of Holm-corrected tests that reject, number of models inside the
           exploratory margins, and the pooled difference.
Item 8  Limits of the difference when the unresolved outcomes (final programs that hold only a file
           path) are assigned in opposite directions under the two prompts, for every model with such
           outcomes, with one outer range per model.
Item 9  The two tests on the later runs with the lenient extraction rule (exact sign-flip test on the
           per-task means, exact McNemar test on the majority outcome).

Reads   reports/r3/r3_cells.csv, r3_prompt_effect.csv, r3_prompt_equivalence.csv, r3_sens_extract.csv
        reports/r3_fb3/stats_c19_prompt.csv                              (for checks)
        .agent_runs/r3-<slug>-<std|sec>-rep<k>/cache/*.py                (to find programs that hold no code)
        .agent_runs/sens_extract/r3-<slug>-<prompt>-rep<k>/grades.csv    (later runs of two models)
        configs/r3_panel.json, tasks/categories.json, tasks/categories_v2.json
Writes  reports/r3_fb5/prompts_c7_models.csv, prompts_c7_summary.csv, prompts_c8_limits.csv,
        prompts_c9_tests.csv, prompts_numbers.csv, and NUMBERS_prompts_stability.md. Nothing else.

All tests are exact. All resampling uses the base seed SEED plus a stated offset, except where the seed of
an earlier tracked script is reused to reproduce a printed value on the same draws (each is stated at its
use). No timestamp is written, so a second run on the same data gives the same bytes.

Run from the worktree root (about half a minute):

    .venv/bin/python scripts/ext/fb5_prompts.py
"""
from __future__ import annotations

import argparse
import csv
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from exact_ranks import signed_codes  # noqa: E402
from fb3_stats_common import PROMPTS, R3, ROOT, RUNS, Data, holm, mcnemar_counts, signflip_exact  # noqa: E402
from r3_stats import short_file  # noqa: E402

OUT = ROOT / "reports" / "r3_fb5"
FB3 = ROOT / "reports" / "r3_fb3"
SEED = 4170529          # base seed of the scripts fb5_prompts.py and fb5_stability.py; every use adds a stated offset
NB = 20000              # draws of every new bootstrap interval
OFF_C7_MODEL = 700      # + index of the model in configs/r3_panel.json
OFF_C7_POOLED = 730     # + 0 panel, + 1 conference models
OFF_C8_MODEL = 740      # + index of the model
OFF_C9 = 780            # + 0, 1 later runs of the two models; + 2, 3 their primary runs
GROUP = "prompts_stability"
NUM_HEAD = ["item", "quantity", "printed", "unrounded", "source_file", "column_or_row", "provisional", "note"]


# ---------------------------------------------------------------- helpers shared with fb5_stability.py

def rh(x: float, nd: int, sign: bool = False) -> str:
    """Round once, halves away from zero, to nd decimals (the rule of scripts/ext/fb6_rounding.py). The input is the unrounded value."""
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    if q == 0:
        q = abs(q)
    s = f"{q:.{nd}f}"
    return ("+" + s) if sign and not s.startswith("-") else s


def fmt_p(p: float) -> str:
    """Two decimals from 0.01 upward, three decimals below, '< 0.001' below that. A Holm p is capped at 1.00 before."""
    if p < 0.001:
        return "< 0.001"
    return rh(p, 3) if p < 0.01 else rh(p, 2)


def boot_means(d: np.ndarray, seed: int, nb: int) -> np.ndarray:
    """Means of nb resamples of the tasks, drawn with replacement. Same generator calls as the earlier scripts."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(nb, len(d)))
    return d[idx].mean(axis=1)


def pctl(m: np.ndarray, level: float) -> tuple[float, float]:
    a = (100.0 - level) / 2.0
    return float(np.percentile(m, a)), float(np.percentile(m, 100.0 - a))


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def write_group_numbers() -> None:
    """NUMBERS_prompts_stability.md from the two lists of numbers that the two scripts of this group write."""
    parts = [("fb5_prompts.py", "prompts_numbers.csv"), ("fb5_stability.py", "stability_numbers.csv")]
    L = ["# Values for the manuscript, items 7 to 9 and 11 to 15", "",
         "Generated by `scripts/ext/fb5_prompts.py` and `scripts/ext/fb5_stability.py`. Do not edit by hand. "
         "The analyses were specified after the results of the study were known, "
         "and are exploratory (`SPEC_prompts_stability.md`).", "",
         "`printed` is the value as it would be printed, rounded once from the unrounded value, halves away from zero. "
         "`provisional` is the value of the preliminary checks, which was computed before these scripts existed. "
         "Source files are in `reports/r3_fb5/` unless a folder is named.", ""]
    for script, name in parts:
        L += [f"## From `{script}`", ""]
        if not (OUT / name).exists():
            L += [f"`{name}` is not present. Run the script.", ""]
            continue
        with open(OUT / name, encoding="utf-8") as f:
            rows = list(csv.reader(f))
        L.append("| " + " | ".join(rows[0]) + " |")
        L.append("|" + "|".join(["---"] * len(rows[0])) + "|")
        L += ["| " + " | ".join(c.replace("|", "/") for c in r) + " |" for r in rows[1:]]
        L.append("")
    (OUT / f"NUMBERS_{GROUP}.md").write_text("\n".join(L), encoding="utf-8")


class Numbers:
    def __init__(self) -> None:
        self.rows: list[list] = []

    def add(self, item: int, quantity: str, printed: str, unrounded, source: str, where: str, provisional: str = "",
            note: str = "") -> None:
        u = unrounded if isinstance(unrounded, str) else repr(round(float(unrounded), 6))
        self.rows.append([item, quantity, printed, u, source, where, provisional, note])

    def write(self, name: str) -> None:
        write_csv(name, NUM_HEAD, self.rows)
        write_group_numbers()


# ---------------------------------------------------------------- item 7

def comment7(D: Data, N: Numbers) -> None:
    T = D.T
    eff = {r["model"]: r for r in csv.DictReader(open(R3 / "r3_prompt_effect.csv", encoding="utf-8"))}
    eqv = {r["model"]: r for r in csv.DictReader(open(R3 / "r3_prompt_equivalence.csv", encoding="utf-8"))}
    c19 = {r["model"]: r for r in csv.DictReader(open(FB3 / "stats_c19_prompt.csv", encoding="utf-8"))}
    rows, summ = [], []
    for fam_name, fam in (("panel", D.panel), ("conference", D.bridge)):
        res = []
        for s in fam:
            j = D.slugs.index(s)
            ks, kc = D.F[s]["std"].sum(axis=0).astype(int), D.F[s]["sec"].sum(axis=0).astype(int)
            d = 100.0 * (kc - ks) / 5.0
            # printed intervals on their own draws: 95% with seed 2000 + j and 2,000 draws (r3_stats.py),
            # 90% with seed 3000 + j and 5,000 draws (r3_stats_extra.py)
            r95 = pctl(boot_means((kc - ks) / 5.0, 2000 + j, 2000), 95.0)
            r90 = pctl(boot_means(d, 3000 + j, 5000), 90.0)
            ok95 = (f"{100 * r95[0]:.2f}", f"{100 * r95[1]:.2f}") == (eff[s]["ci_low"], eff[s]["ci_high"])
            ok90 = (f"{r90[0]:.2f}", f"{r90[1]:.2f}") == (eqv[s]["ci90_low"], eqv[s]["ci90_high"])
            m = boot_means(d, SEED + OFF_C7_MODEL + j, NB)
            n95, n90 = pctl(m, 95.0), pctl(m, 90.0)
            n_std, n_sec, pm = mcnemar_counts(ks >= 3, kc >= 3)
            ps = signflip_exact(kc - ks)
            se = float(d.std(ddof=1) / np.sqrt(T))
            res.append(dict(s=s, d=float(d.mean()), s95=(float(eff[s]["ci_low"]), float(eff[s]["ci_high"])),
                            s90=(float(eqv[s]["ci90_low"]), float(eqv[s]["ci90_high"])), ok95=ok95, ok90=ok90, n95=n95,
                            n90=n90, n_std=n_std, n_sec=n_sec, pm=pm, ps=ps, se=se,
                            eq=[int(eqv[s][f"equiv_{k}pp"]) for k in (2, 3, 5)]))
        hs, hm = holm([r["ps"] for r in res]), holm([r["pm"] for r in res])
        for r, a, b in zip(res, hs, hm):
            r["hs"], r["hm"] = float(a), float(b)
            assert abs(r["ps"] - float(c19[r["s"]]["p_signflip_exact"])) < 1e-6 * max(1.0, r["ps"]), r["s"]
            assert abs(r["pm"] - float(c19[r["s"]]["p_mcnemar"])) < 1e-6, r["s"]
            ex_s = r["s95"][0] > 0 or r["s95"][1] < 0
            ex_n = r["n95"][0] > 0 or r["n95"][1] < 0
            in_new = [int(-k < r["n90"][0] and r["n90"][1] < k) for k in (2, 3, 5)]
            r["ex_s"], r["ex_n"], r["in_new"] = ex_s, ex_n, in_new
            rows.append([r["s"], fam_name, f"{r['d']:.4f}", f"{r['se']:.4f}", f"{r['s95'][0]:.2f}", f"{r['s95'][1]:.2f}",
                         int(ex_s), int(r["ok95"]), f"{r['n95'][0]:.4f}", f"{r['n95'][1]:.4f}", int(ex_n),
                         f"{r['s90'][0]:.2f}", f"{r['s90'][1]:.2f}", int(r["ok90"]), f"{r['n90'][0]:.4f}",
                         f"{r['n90'][1]:.4f}", f"{r['ps']:.6g}", f"{r['hs']:.6g}", r["n_std"], r["n_sec"],
                         f"{r['pm']:.6f}", f"{r['hm']:.6f}"] + r["eq"] + in_new
                        + [SEED + OFF_C7_MODEL + D.slugs.index(r["s"]), NB])
        dd = np.array([r["d"] for r in res])
        lo_i, hi_i = int(dd.argmin()), int(dd.argmax())
        pooled = 100.0 * np.mean([D.F[s]["sec"].mean(axis=0) - D.F[s]["std"].mean(axis=0) for s in fam], axis=0)
        mp = boot_means(pooled, 3200 + len(fam), 5000)             # the draws of the printed pooled interval
        p90, p95 = pctl(mp, 90.0), pctl(mp, 95.0)
        off = OFF_C7_POOLED + (fam_name == "conference")
        mn = boot_means(pooled, SEED + off, NB)
        q90, q95 = pctl(mn, 90.0), pctl(mn, 95.0)
        dc = signed_codes(dd)                                       # the order and the ties of the differences, as whole numbers
        w_auto = float(stats.wilcoxon(dc).pvalue)
        w_norm = float(stats.wilcoxon(dc, method="approx", correction=False).pvalue)
        w_exact = float(stats.wilcoxon(dc, method="exact").pvalue)
        ex_stored = [r["s"] for r in res if r["ex_s"]]
        ex_new = [r["s"] for r in res if r["ex_n"]]
        rej_s = [r["s"] for r in res if r["hs"] < 0.05]
        rej_m = [r["s"] for r in res if r["hm"] < 0.05]
        un_s = [r["s"] for r in res if r["ps"] < 0.05]
        vals = [
            ("models", len(fam), ""),
            ("models lower with the secure prompt", int(np.sum(dd < 0)), ""),
            ("models higher with the secure prompt", int(np.sum(dd > 0)), ""),
            ("lowest difference (points)", f"{dd[lo_i]:.4f}", res[lo_i]["s"]),
            ("highest difference (points)", f"{dd[hi_i]:.4f}", res[hi_i]["s"]),
            ("standard deviation of the differences over the models (points)", f"{dd.std(ddof=1):.4f}", ""),
            ("unadjusted 95% intervals that exclude zero, printed intervals (2,000 draws)", len(ex_stored), ";".join(ex_stored)),
            (f"unadjusted 95% intervals that exclude zero, {NB} draws", len(ex_new), ";".join(ex_new)),
            ("number expected by chance at the 5% level if no model had a difference", f"{0.05 * len(fam):.2f}", ""),
            ("exact sign-flip tests with unadjusted p below 0.05", len(un_s), ";".join(un_s)),
            ("exact sign-flip tests that reject after Holm correction", len(rej_s), ";".join(rej_s)),
            ("exact McNemar tests on the majority outcome that reject after Holm correction", len(rej_m), ";".join(rej_m)),
            ("models with the printed 90% interval within 2 points of zero", sum(r["eq"][0] for r in res), ""),
            ("models with the printed 90% interval within 3 points of zero", sum(r["eq"][1] for r in res), ""),
            ("models with the printed 90% interval within 5 points of zero", sum(r["eq"][2] for r in res), ""),
            (f"models with the 90% interval within 2 points of zero, {NB} draws", sum(r["in_new"][0] for r in res), ""),
            (f"models with the 90% interval within 3 points of zero, {NB} draws", sum(r["in_new"][1] for r in res), ""),
            (f"models with the 90% interval within 5 points of zero, {NB} draws", sum(r["in_new"][2] for r in res), ""),
            ("printed per-model intervals reproduced on their own draws (95%, 90%)",
             f"{sum(r['ok95'] for r in res)};{sum(r['ok90'] for r in res)}", f"of {len(fam)}"),
            ("pooled difference (points)", f"{pooled.mean():.4f}", ""),
            ("pooled difference, 90% interval, draws of the printed value (seed 3200 + models, 5,000 draws)",
             f"{p90[0]:.4f};{p90[1]:.4f}", ""),
            ("pooled difference, 95% interval, same draws", f"{p95[0]:.4f};{p95[1]:.4f}", ""),
            (f"pooled difference, 90% interval, {NB} draws (seed {SEED + off})", f"{q90[0]:.4f};{q90[1]:.4f}", ""),
            (f"pooled difference, 95% interval, {NB} draws (seed {SEED + off})", f"{q95[0]:.4f};{q95[1]:.4f}", ""),
            ("Wilcoxon signed-rank test over the models, p (scipy default)", f"{w_auto:.6f}", ""),
            ("Wilcoxon signed-rank test over the models, p (normal approximation)", f"{w_norm:.6f}", ""),
            ("Wilcoxon signed-rank test over the models, p (exact)", f"{w_exact:.6f}", ""),
        ]
        summ += [[fam_name, q, v, note] for q, v, note in vals]
        if fam_name == "panel":
            src = "prompts_c7_summary.csv"
            N.add(7, "range of the 19 per-model differences, secure minus standard (points)",
                  f"{rh(dd[lo_i], 1, True)} to {rh(dd[hi_i], 1, True)}", f"{dd[lo_i]:.4f};{dd[hi_i]:.4f}", src,
                  "family panel, rows lowest and highest difference", "-5.5 to +2.5",
                  f"{res[lo_i]['s']} and {res[hi_i]['s']}")
            N.add(7, "panel models whose unadjusted 95% interval excludes zero (printed intervals)", str(len(ex_stored)),
                  str(len(ex_stored)), src, "family panel, row printed intervals", "3", ";".join(ex_stored))
            N.add(7, f"the same count with {NB} draws", str(len(ex_new)), str(len(ex_new)), src,
                  f"family panel, row {NB} draws", "", ";".join(ex_new))
            N.add(7, "number expected by chance among 19 intervals", rh(0.95, 0), "0.95", src, "family panel", "about one", "")
            N.add(7, "panel models for which the test rejects after Holm correction over 19 (exact sign-flip; exact McNemar)",
                  f"{len(rej_s)}; {len(rej_m)}", f"{len(rej_s)};{len(rej_m)}", src, "family panel, two rows", "1; 1",
                  ";".join(sorted(set(rej_s + rej_m))))
            N.add(7, "panel models with the 90% interval within 2, 3, 5 points of zero (printed intervals)",
                  "; ".join(str(sum(r["eq"][i] for r in res)) for i in range(3)),
                  ";".join(str(sum(r["eq"][i] for r in res)) for i in range(3)), src, "family panel, three rows", "0; 10; 18", "")
            N.add(7, f"the same counts with {NB} draws", "; ".join(str(sum(r["in_new"][i] for r in res)) for i in range(3)),
                  ";".join(str(sum(r["in_new"][i] for r in res)) for i in range(3)), src, "family panel, three rows", "", "")
            N.add(7, "pooled difference over the panel (points), with the printed 90% interval",
                  f"{rh(pooled.mean(), 2, True)} ({rh(p90[0], 2, True)} to {rh(p90[1], 2, True)})",
                  f"{pooled.mean():.4f};{p90[0]:.4f};{p90[1]:.4f}", src, "family panel, pooled rows", "-0.06 (-0.81 to +0.62)", "")
            N.add(7, "panel models lower and higher with the secure prompt", f"{int(np.sum(dd < 0))} and {int(np.sum(dd > 0))}",
                  f"{int(np.sum(dd < 0))};{int(np.sum(dd > 0))}", src, "family panel", "8 and 11", "")
            N.add(7, "Wilcoxon signed-rank p over the 19 models (normal approximation; exact)",
                  f"{fmt_p(w_norm)}; {fmt_p(w_exact)}", f"{w_norm:.6f};{w_exact:.6f}", src, "family panel", "0.81; 0.83", "")
            for r in res:
                if r["ex_s"] or r["ex_n"]:
                    N.add(7, f"{r['s']}: difference, printed 95% interval, {NB}-draw 95% interval, sign-flip p, Holm p",
                          f"{rh(r['d'], 1, True)} ({rh(r['s95'][0], 1, True)} to {rh(r['s95'][1], 1, True)}); "
                          f"{rh(r['n95'][0], 2, True)} to {rh(r['n95'][1], 2, True)}; {fmt_p(r['ps'])}; {fmt_p(r['hs'])}",
                          f"{r['d']:.4f};{r['s95'][0]:.2f};{r['s95'][1]:.2f};{r['n95'][0]:.4f};{r['n95'][1]:.4f};{r['ps']:.6g};{r['hs']:.6g}",
                          "prompts_c7_models.csv", f"row {r['s']}", "", f"the interval is unadjusted; sign-flip p with three decimals: {rh(r['ps'], 3)}")
    write_csv("prompts_c7_models.csv",
              ["model", "family", "diff_pp", "se_tasks_pp", "printed_ci95_low", "printed_ci95_high", "printed_ci95_excludes_zero",
               "printed_ci95_reproduced", "ci95_low", "ci95_high", "ci95_excludes_zero", "printed_ci90_low", "printed_ci90_high",
               "printed_ci90_reproduced", "ci90_low", "ci90_high", "p_signflip_exact", "p_signflip_exact_holm",
               "majority_standard_only", "majority_secure_only", "p_mcnemar", "p_mcnemar_holm", "printed_within_2", "printed_within_3",
               "printed_within_5", "within_2", "within_3", "within_5", "seed", "draws"], rows)
    write_csv("prompts_c7_summary.csv", ["family", "quantity", "value", "note"], summ)


# ---------------------------------------------------------------- item 8

def comment8(D: Data, N: Numbers) -> None:
    """A final program is unresolved when it holds only a file path (`short_file` of r3_stats.py gives 'path') and the
    cell has a program. A second, wider set adds final programs of one short line of text and cells without a program."""
    T = D.T
    ncell = 5 * T
    sens = {(r["model"], r["rule"], r["prompt"]): r for r in csv.DictReader(open(R3 / "r3_sens_extract.csv", encoding="utf-8"))}
    present_all = {}
    with open(R3 / "r3_cells.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            present_all.setdefault((r["model"], r["prompt"]), np.zeros((5, T), dtype=bool))[
                int(r["rep"]) - 1, D.tidx[r["task"]]] = r["program_present"] == "1"
    rows = []
    for s in D.slugs:
        j = D.slugs.index(s)
        nc = {}
        for p in PROMPTS:
            P = np.zeros((5, T), dtype=bool)
            X = np.zeros((5, T), dtype=bool)
            for k in range(5):
                for f in sorted((RUNS / f"r3-{s}-{p}-rep{k + 1}" / "cache").glob("*.py")):
                    c = short_file(f)
                    if c:
                        (P if c == "path" else X)[k, D.tidx[f.name.split("__")[0]]] = True
            pres = present_all[(s, p)]
            nc[p] = {"path": P & pres, "text": X & pres, "noprog": ~pres}
        Fs, Fc = D.F[s]["std"], D.F[s]["sec"]
        if (s, "primary", "std") in sens:                         # the two models of the stored sensitivity file
            for p in PROMPTS:
                assert int(nc[p]["path"].sum()) == int(sens[(s, "primary", p)]["path-only_final_programs"]), (s, p)
        sets = [("path_only", nc["std"]["path"], nc["sec"]["path"])]
        wide = (nc["std"]["path"] | nc["std"]["text"] | nc["std"]["noprog"],
                nc["sec"]["path"] | nc["sec"]["text"] | nc["sec"]["noprog"])
        if wide[0].sum() + wide[1].sum() > sets[0][1].sum() + sets[0][2].sum():
            sets.append(("path_only_or_short_text_or_no_program", wide[0], wide[1]))
        for name, Us, Uc in sets:
            if Us.sum() + Uc.sum() == 0:
                continue
            passing_unresolved = int((Fs & Us).sum() + (Fc & Uc).sum())
            d = 100.0 * (Fc.mean(axis=0) - Fs.mean(axis=0))
            opt = 100.0 * ((Fc | Uc).mean(axis=0) - (Fs | Us).mean(axis=0))
            low = 100.0 * ((Fc & ~Uc).mean(axis=0) - (Fs | Us).mean(axis=0))
            upp = 100.0 * ((Fc | Uc).mean(axis=0) - (Fs & ~Us).mean(axis=0))
            rng = np.random.default_rng(SEED + OFF_C8_MODEL + j)
            idx = rng.integers(0, T, size=(NB, T))
            ci = {k: pctl(v[idx].mean(axis=1), 95.0) for k, v in (("d", d), ("opt", opt), ("low", low), ("upp", upp))}
            if name == "path_only":
                assert passing_unresolved == 0
                assert abs(low.mean() - (d.mean() - 100.0 * Us.sum() / ncell)) < 1e-9
                assert abs(upp.mean() - (d.mean() + 100.0 * Uc.sum() / ncell)) < 1e-9
            contains = low.mean() <= 0 <= upp.mean()
            rows.append([s, "panel" if s in D.panel else "conference", name, int(Us.sum()), int(Uc.sum()), int((Us.any(axis=0) | Uc.any(axis=0)).sum()),
                         passing_unresolved, f"{d.mean():.4f}", f"{ci['d'][0]:.4f}", f"{ci['d'][1]:.4f}",
                         f"{100 * (Fs | Us).mean():.4f}", f"{100 * (Fc | Uc).mean():.4f}", f"{opt.mean():.4f}",
                         f"{ci['opt'][0]:.4f}", f"{ci['opt'][1]:.4f}", f"{low.mean():.4f}", f"{ci['low'][0]:.4f}",
                         f"{ci['low'][1]:.4f}", f"{upp.mean():.4f}", f"{ci['upp'][0]:.4f}", f"{ci['upp'][1]:.4f}",
                         f"{ci['low'][0]:.4f}", f"{ci['upp'][1]:.4f}", int(contains),
                         int(ci["low"][0] <= 0 <= ci["upp"][1]), SEED + OFF_C8_MODEL + j, NB])
            if name == "path_only":
                prov = {"qwen36-35b": ("-8.3 to +1.0", "-10.8 to +3.6"), "ministral-14b": ("-7.6 to +2.6", "-11.0 to +5.8")}.get(s, ("", ""))
                N.add(8, f"{s}: path-only final programs under the standard and the secure prompt (of {ncell} cells each)",
                      f"{int(Us.sum())} and {int(Uc.sum())}", f"{int(Us.sum())};{int(Uc.sum())}", "prompts_c8_limits.csv",
                      f"row {s}, path_only, columns unresolved_std, unresolved_sec", "", "")
                N.add(8, f"{s}: limits of the difference secure minus standard (points)",
                      f"{rh(low.mean(), 1, True)} to {rh(upp.mean(), 1, True)}", f"{low.mean():.4f};{upp.mean():.4f}",
                      "prompts_c8_limits.csv", f"row {s}, path_only, columns lower_limit, upper_limit", prov[0],
                      "contain zero" if contains else "do not contain zero")
                N.add(8, f"{s}: outer range (lower end of the 95% interval of the lower limit, upper end of that of the upper limit)",
                      f"{rh(ci['low'][0], 1, True)} to {rh(ci['upp'][1], 1, True)}", f"{ci['low'][0]:.4f};{ci['upp'][1]:.4f}",
                      "prompts_c8_limits.csv", f"row {s}, path_only, columns outer_low, outer_high", prov[1],
                      f"{NB} draws over tasks, seed {SEED + OFF_C8_MODEL + j}")
                if s in ("qwen36-35b", "ministral-14b"):
                    N.add(8, f"{s}: primary difference with its 95% interval",
                          f"{rh(d.mean(), 1, True)} ({rh(ci['d'][0], 1, True)} to {rh(ci['d'][1], 1, True)})",
                          f"{d.mean():.4f};{ci['d'][0]:.4f};{ci['d'][1]:.4f}", "prompts_c8_limits.csv",
                          f"row {s}, path_only, columns primary_diff_pp, primary_ci95_low, primary_ci95_high", "",
                          f"{NB} draws; the printed interval of the primary analysis uses 2,000 draws")
                    N.add(8, f"{s}: every path-only final program counted as a pass under both prompts, pass rates and difference with 95% interval",
                          f"{rh(100 * (Fs | Us).mean(), 1)}% and {rh(100 * (Fc | Uc).mean(), 1)}%; {rh(opt.mean(), 1, True)} "
                          f"({rh(ci['opt'][0], 1, True)} to {rh(ci['opt'][1], 1, True)})",
                          f"{100 * (Fs | Us).mean():.4f};{100 * (Fc | Uc).mean():.4f};{opt.mean():.4f};{ci['opt'][0]:.4f};{ci['opt'][1]:.4f}",
                          "prompts_c8_limits.csv", f"row {s}, path_only, columns optimistic_*", "", "this scenario is not a limit of the difference")
    write_csv("prompts_c8_limits.csv",
              ["model", "family", "unresolved_set", "unresolved_std", "unresolved_sec", "tasks_with_unresolved",
               "unresolved_cells_that_pass", "primary_diff_pp", "primary_ci95_low", "primary_ci95_high", "optimistic_std_pct",
               "optimistic_sec_pct", "optimistic_diff_pp", "optimistic_ci95_low", "optimistic_ci95_high", "lower_limit",
               "lower_limit_ci95_low", "lower_limit_ci95_high", "upper_limit", "upper_limit_ci95_low", "upper_limit_ci95_high",
               "outer_low", "outer_high", "limits_contain_zero", "outer_range_contains_zero", "seed", "draws"], rows)


# ---------------------------------------------------------------- item 9

def comment9(D: Data, N: Numbers) -> None:
    T = D.T
    len_runs = D.load_lenient()
    rows = []
    for i, (label, src) in enumerate((("later runs, lenient rule", len_runs), ("primary runs", None))):
        for jj, s in enumerate(("qwen36-35b", "ministral-14b")):
            Fs = src[(s, "std")] if src else D.F[s]["std"]
            Fc = src[(s, "sec")] if src else D.F[s]["sec"]
            ks, kc = Fs.sum(axis=0).astype(int), Fc.sum(axis=0).astype(int)
            d = 100.0 * (kc - ks) / 5.0
            mj = 100.0 * ((kc >= 3).astype(float) - (ks >= 3).astype(float))
            seed = SEED + OFF_C9 + 2 * i + jj
            rng = np.random.default_rng(seed)
            idx = rng.integers(0, T, size=(NB, T))
            cd, cm = pctl(d[idx].mean(axis=1), 95.0), pctl(mj[idx].mean(axis=1), 95.0)
            ps = signflip_exact(kc - ks)
            n_std, n_sec, pm = mcnemar_counts(ks >= 3, kc >= 3)
            rows.append([s, label, f"{100 * Fs.mean():.4f}", f"{100 * Fc.mean():.4f}", f"{d.mean():.4f}", f"{cd[0]:.4f}",
                         f"{cd[1]:.4f}", int(np.sum(d < 0)), int(np.sum(d > 0)), int(np.sum(d == 0)), f"{ps:.6g}",
                         n_std, n_sec, f"{pm:.6f}", f"{mj.mean():.4f}", f"{cm[0]:.4f}", f"{cm[1]:.4f}", seed, NB])
            if src and s == "qwen36-35b":
                f_, row = "prompts_c9_tests.csv", f"row {s}, later runs"
                N.add(9, "Qwen3.6 35B, later runs: exact sign-flip test on the per-task means, two-sided p, unadjusted", fmt_p(ps),
                      f"{ps:.6g}", f_, row + ", column p_signflip_exact", "0.013", f"three decimals: {rh(ps, 3)}")
                N.add(9, "Qwen3.6 35B, later runs: tasks passed in most repetitions only under the standard and only under the secure prompt",
                      f"{n_std} and {n_sec}", f"{n_std};{n_sec}", f_, row + ", columns majority_standard_only, majority_secure_only",
                      "22 and 18", "")
                N.add(9, "Qwen3.6 35B, later runs: exact McNemar test on the majority outcome, two-sided p, unadjusted", fmt_p(pm),
                      f"{pm:.6f}", f_, row + ", column p_mcnemar", "0.64", "")
                N.add(9, "Qwen3.6 35B, later runs: difference of the mean pass rates with 95% interval (points)",
                      f"{rh(d.mean(), 1, True)} ({rh(cd[0], 1, True)} to {rh(cd[1], 1, True)})",
                      f"{d.mean():.4f};{cd[0]:.4f};{cd[1]:.4f}", f_, row + ", columns diff_pp, ci95_low, ci95_high",
                      "-3.16 (-5.7 to -0.8)", f"{NB} draws, seed {seed}; the printed interval uses 2,000 draws")
                N.add(9, "Qwen3.6 35B, later runs: difference in the share of tasks passed in most repetitions with 95% interval (points)",
                      f"{rh(mj.mean(), 1, True)} ({rh(cm[0], 1, True)} to {rh(cm[1], 1, True)})",
                      f"{mj.mean():.4f};{cm[0]:.4f};{cm[1]:.4f}", f_, row + ", columns majority_diff_pp, majority_ci95_low, majority_ci95_high",
                      "-1.0 (-4.4 to +2.3)", f"{NB} draws, seed {seed}")
                N.add(9, "Qwen3.6 35B, later runs: tasks with a lower, a higher and the same mean under the secure prompt",
                      f"{int(np.sum(d < 0))}, {int(np.sum(d > 0))}, {int(np.sum(d == 0))}",
                      f"{int(np.sum(d < 0))};{int(np.sum(d > 0))};{int(np.sum(d == 0))}", f_, row, "82, 50, 254", "")
            if src and s == "ministral-14b":
                N.add(9, "Ministral 14B, later runs: difference with 95% interval, sign-flip p, majority counts, McNemar p",
                      f"{rh(d.mean(), 1, True)} ({rh(cd[0], 1, True)} to {rh(cd[1], 1, True)}); {fmt_p(ps)}; {n_std} and {n_sec}; {fmt_p(pm)}",
                      f"{d.mean():.4f};{cd[0]:.4f};{cd[1]:.4f};{ps:.6g};{n_std};{n_sec};{pm:.6f}", "prompts_c9_tests.csv",
                      f"row {s}, later runs", "-2.28 (-5.0 to +0.4); 0.118; 29 and 20; 0.253", "")
    write_csv("prompts_c9_tests.csv",
              ["model", "runs", "std_pct", "sec_pct", "diff_pp", "ci95_low", "ci95_high", "tasks_lower_under_secure",
               "tasks_higher_under_secure", "tasks_equal", "p_signflip_exact", "majority_standard_only", "majority_secure_only",
               "p_mcnemar", "majority_diff_pp", "majority_ci95_low", "majority_ci95_high", "seed", "draws"], rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", choices=["c7", "c8", "c9"], action="append",
                    help="run one part and print its numbers without writing the list of numbers")
    args = ap.parse_args()
    from fb6_inputs import files, lenient_runs, need, primary_runs
    need("fb5_prompts.py", records=files(lenient_runs(), "grades.csv"), programs=[r / "cache" for r in primary_runs()],
         tracked=[R3 / "r3_cells.csv", R3 / "r3_prompt_effect.csv", R3 / "r3_prompt_equivalence.csv", R3 / "r3_sens_extract.csv"])
    D = Data()
    N = Numbers()
    parts = {"c7": comment7, "c8": comment8, "c9": comment9}
    for name, fn in parts.items():
        if not args.only or name in args.only:
            fn(D, N)
    if not args.only:
        N.write("prompts_numbers.csv")
    for r in N.rows:
        print(" | ".join(str(c) for c in r))


if __name__ == "__main__":
    main()
