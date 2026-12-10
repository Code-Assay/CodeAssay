#!/usr/bin/env python3
"""Agreement of the CodeAssay ranking with HumanEval+ and MBPP+ (journal extension, RQ4.2).

Reads the graded EvalPlus runs in .agent_runs/xb/<dataset>/<slug>/samples_eval_results.json and
reports/r3/r3_cells.csv (panel models, standard prompt). A dataset is used only if all 19 panel
models are graded, and the script stops before it writes anything if a graded run is missing. Writes reports/r3/xb_models.csv, reports/r3/xb_agreement.csv and
reports/xb_stats.md.

Ranks, Kendall tau-b and Spearman rho are computed on whole pass counts (CodeAssay: passes of a model
over the tasks and the five repetitions, EvalPlus: problems passed), so that models with the same count
tie. A mean of per-task shares is not exact, and equal counts can then come out as slightly different
numbers. The pass rates in percent and the Pearson correlation use the means.

    .venv/bin/python scripts/ext/xb_stats.py
"""
from __future__ import annotations

import csv
import itertools
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r3_stats as S  # noqa: E402

XB = S.RUNS / "xb"
NBOOT = 2000
DATASETS = [("humaneval", "HumanEval"), ("mbpp", "MBPP")]


def tau(a, b) -> float:
    return float(stats.kendalltau(a, b).statistic)  # tau-b


def rho(a, b) -> float:
    return float(stats.spearmanr(a, b).statistic)


def separated(mat: np.ndarray) -> tuple[int, int]:
    """mat: models x tasks boolean. Pairs with exact McNemar p < 0.05, uncorrected and after Holm."""
    ps = [S.mcnemar_exact(mat[i], mat[j])[2] for i, j in itertools.combinations(range(len(mat)), 2)]
    adj = S.holm(ps)
    return sum(p < 0.05 for p in ps), sum(q < 0.05 for q in adj)


def load_codeassay(slugs: list[str]):
    cells = defaultdict(lambda: defaultdict(list))
    cells_i = defaultdict(lambda: defaultdict(list))
    tset = {}
    for r in csv.DictReader(open(S.OUT / "r3_cells.csv", encoding="utf-8")):
        if r["arm"] != "panel" or r["prompt"] != "std":
            continue
        cells[r["model"]][r["task"]].append(int(r["final_hidden_pass"]))
        cells_i[r["model"]][r["task"]].append(int(r["initial_hidden_pass"]))
        tset[r["task"]] = r["task_set"]
    tasks = sorted(tset)
    fin = np.array([[np.mean(cells[s][t]) for t in tasks] for s in slugs])
    ini = np.array([[np.mean(cells_i[s][t]) for t in tasks] for s in slugs])
    v2 = np.array([tset[t] == "v2" for t in tasks])
    # whole pass counts of a model on a task (0 to 5), for the ranks and the rank correlations
    kfin = np.array([[sum(cells[s][t]) for t in tasks] for s in slugs], dtype=np.int64)
    kini = np.array([[sum(cells_i[s][t]) for t in tasks] for s in slugs], dtype=np.int64)
    return fin, ini, v2, kfin, kini


def load_evalplus(ds: str, slugs: list[str]):
    per = {}
    for s in slugs:
        f = XB / ds / s / "samples_eval_results.json"
        if not f.exists():
            return None
        ev = json.load(open(f, encoding="utf-8"))["eval"]
        per[s] = {k: v[0] for k, v in ev.items()}
    ids = sorted(set.intersection(*[set(p) for p in per.values()]))
    base = np.array([[per[s][t]["base_status"] == "pass" for t in ids] for s in slugs])
    plus = np.array([[per[s][t]["base_status"] == "pass" and per[s][t]["plus_status"] == "pass" for t in ids]
                     for s in slugs])
    empty = [sum(1 for t in ids if not per[s][t]["solution"].strip()) for s in slugs]
    n_all = {s: len(per[s]) for s in slugs}
    return ids, base, plus, empty, n_all


def boot_tau(x: np.ndarray, y: np.ndarray, seed: int) -> tuple[float, float]:
    """x, y: models x items, whole pass counts. Items of both sides are resampled independently. tau-b is
    computed on the sums of the counts over the drawn items, which are whole numbers."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(NBOOT):
        a = x[:, rng.integers(0, x.shape[1], x.shape[1])].sum(axis=1)
        b = y[:, rng.integers(0, y.shape[1], y.shape[1])].sum(axis=1)
        out.append(tau(a, b))
    return float(np.nanpercentile(out, 2.5)), float(np.nanpercentile(out, 97.5))


def main() -> None:
    from fb6_inputs import files, need, xb_runs
    need("xb_stats.py", records=files(xb_runs(), "samples_eval_results.json"), tracked=[S.OUT / "r3_cells.csv"])
    panel = [m for m in S.load_panel() if m["arm"] == "panel"]
    slugs = [m["slug"] for m in panel]
    tier = {m["slug"]: m["group"] for m in panel}
    fin, ini, v2, kfin, kini = load_codeassay(slugs)
    ca = {"CodeAssay, all 386 (final)": fin, "CodeAssay, all 386 (initial attempt)": ini,
          "CodeAssay, v1 (final)": fin[:, ~v2], "CodeAssay, v2 (final)": fin[:, v2]}
    # the same sets as whole pass counts
    cnt = {"CodeAssay, all 386 (final)": kfin, "CodeAssay, all 386 (initial attempt)": kini,
           "CodeAssay, v1 (final)": kfin[:, ~v2], "CodeAssay, v2 (final)": kfin[:, v2]}
    xb = {}
    md = ["# CodeAssay against HumanEval+ and MBPP+ (RQ4.2)", "",
          "Panel models, standard prompt. CodeAssay pass rates are means over five repetitions. On the EvalPlus "
          "benchmarks each model answered every problem once, with the EvalPlus instruction and post-processing "
          "and no repair step. `base` uses the original tests, `plus` the original and the added tests.", ""]
    cols = {}
    notes = []
    for ds, name in DATASETS:
        got = load_evalplus(ds, slugs)
        if got is None:
            notes.append(f"{name}+: not all 19 models are graded yet, left out.")
            continue
        ids, base, plus, empty, n_all = got
        xb[f"{name} (base tests)"] = base.astype(float)
        xb[f"{name}+"] = plus.astype(float)
        cnt[f"{name} (base tests)"] = base.astype(np.int64)
        cnt[f"{name}+"] = plus.astype(np.int64)
        cols[name] = (base, plus, empty, ids, n_all)
    order = np.argsort(-fin.mean(axis=1))
    head = ["model", "tier", "CodeAssay final %", "CodeAssay rank", "CodeAssay initial %", "v1 %", "v2 %"]
    for name in cols:
        head += [f"{name} base %", f"{name}+ %", f"{name}+ rank", f"{name} empty programs"]
    rows = []
    rank_ca = stats.rankdata(-kfin.sum(axis=1), method="min")
    for i in order:
        r = [slugs[i], tier[slugs[i]], f"{100 * fin[i].mean():.1f}", int(rank_ca[i]), f"{100 * ini[i].mean():.1f}",
             f"{100 * fin[i, ~v2].mean():.1f}", f"{100 * fin[i, v2].mean():.1f}"]
        for name, (base, plus, empty, ids, n_all) in cols.items():
            rk = stats.rankdata(-plus.sum(axis=1), method="min")
            r += [f"{100 * base[i].mean():.1f}", f"{100 * plus[i].mean():.1f}", int(rk[i]), empty[i]]
        rows.append(r)
    md += [S.table(head, rows), ""]
    S.write_csv("xb_models.csv", [h.replace(" ", "_") for h in head], rows)

    # spread and ceiling
    rows = []
    allsets = {**{k: v for k, v in ca.items() if "initial" not in k}, **xb}
    for k, m in allsets.items():
        rate = m.mean(axis=1)
        maj = m > 0.5
        unc, hol = separated(maj)
        rows.append([k, m.shape[1], f"{100 * rate.min():.1f}", f"{100 * rate.max():.1f}",
                     f"{100 * np.median(rate):.1f}", int((m.min(axis=0) == 1).sum()),
                     f"{100 * (m.min(axis=0) == 1).mean():.1f}", int((m.max(axis=0) == 0).sum()), unc, hol])
    md += ["Spread of the 19 models on each set. `solved by all` counts items that every model passed (for CodeAssay "
           "in every repetition), `solved by none` items that no model passed. Pairs of models are compared with the "
           "exact McNemar test (171 pairs; CodeAssay by majority outcome).", "",
           S.table(["set", "items", "lowest %", "highest %", "median %", "solved by all", "solved by all %",
                    "solved by none", "pairs p < 0.05", "pairs p < 0.05 after Holm"], rows), ""]

    # agreement
    rows = []
    seed = 5200
    for (ka, a), (kb, b) in itertools.product(ca.items(), xb.items()):
        lo, hi = boot_tau(cnt[ka], cnt[kb], seed)
        seed += 1
        ra, rb = a.mean(axis=1), b.mean(axis=1)
        ta, tb = cnt[ka].sum(axis=1), cnt[kb].sum(axis=1)
        rows.append([ka, kb, f"{tau(ta, tb):.3f}", f"{lo:.2f} to {hi:.2f}", f"{rho(ta, tb):.3f}",
                     f"{float(stats.pearsonr(ra, rb).statistic):.3f}"])
    keys = list(xb.items())
    for (ka, a), (kb, b) in itertools.combinations(keys, 2):
        if ka.split()[0].rstrip("+") == kb.split()[0].rstrip("+"):
            continue
        lo, hi = boot_tau(cnt[ka], cnt[kb], seed)
        seed += 1
        ra, rb = a.mean(axis=1), b.mean(axis=1)
        ta, tb = cnt[ka].sum(axis=1), cnt[kb].sum(axis=1)
        rows.append([ka, kb, f"{tau(ta, tb):.3f}", f"{lo:.2f} to {hi:.2f}", f"{rho(ta, tb):.3f}",
                     f"{float(stats.pearsonr(ra, rb).statistic):.3f}"])
    lo, hi = boot_tau(kfin[:, ~v2], kfin[:, v2], seed)
    t1, t2 = kfin[:, ~v2].sum(axis=1), kfin[:, v2].sum(axis=1)
    rows.append(["CodeAssay, v1 (final)", "CodeAssay, v2 (final)",
                 f"{tau(t1, t2):.3f}", f"{lo:.2f} to {hi:.2f}",
                 f"{rho(t1, t2):.3f}",
                 f"{float(stats.pearsonr(fin[:, ~v2].mean(axis=1), fin[:, v2].mean(axis=1)).statistic):.3f}"])
    md += ["Agreement of the model order (19 models). Kendall tau-b and Spearman rho are computed on whole pass counts. "
           "The interval for Kendall tau-b comes from resampling the items "
           f"of both sets independently ({NBOOT} resamples); it reflects the sampling of items and not of models.", "",
           S.table(["set A", "set B", "Kendall tau-b", "95% interval", "Spearman", "Pearson"], rows), ""]
    S.write_csv("xb_agreement.csv", ["set_a", "set_b", "kendall_tau_b", "interval", "spearman", "pearson"], rows)

    # largest rank shifts
    for name, (base, plus, empty, ids, n_all) in cols.items():
        rc = stats.rankdata(-kfin.sum(axis=1), method="min")
        rx = stats.rankdata(-plus.sum(axis=1), method="min")
        sh = sorted(range(len(slugs)), key=lambda i: -abs(rc[i] - rx[i]))[:6]
        md += [f"Largest rank differences, CodeAssay (final, all tasks) against {name}+ (ties get the lower rank number).", "",
               S.table(["model", "tier", "CodeAssay rank", f"{name}+ rank"],
                       [[slugs[i], tier[slugs[i]], int(rc[i]), int(rx[i])] for i in sh]), ""]
        md += [f"{name}+: {len(ids)} problems graded for every model; problems per model in the result files: "
               f"{min(n_all.values())} to {max(n_all.values())}.", ""]
    md += notes
    (S.ROOT / "reports" / "xb_stats.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
