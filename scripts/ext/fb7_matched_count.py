#!/usr/bin/env python3
"""Pairs of panel models that the combined task set separates when it is reduced to 185 tasks.

The article counts the pairs of the 19 panel models (171 pairs, standard prompt) that a task set
separates: the published set v1 (185 tasks), the new set v2 (201 tasks), and v2 reduced to 185 tasks at
random. This script adds the combined set (386 tasks) in full and reduced to 185 tasks, under the same
rule: majority outcome over the five repetitions, exact McNemar test, Holm correction over the 171 pairs,
1,000 random subsets drawn without replacement. The subsets are simple random draws from the 386 tasks.
A second set of 1,000 subsets with the two parts in proportion (89 published and 96 new tasks) is stored
as a check. The counts with the exact sign-flip test on the passes of five, and the counts within a size
tier (52 pairs, Holm over these 52), are computed on the same subsets and stored.

The summary of the subsets is their mean and the range of their middle 95%. That range is no confidence
interval. The three sets are not comparable in it: v1 at 185 tasks is the whole set, v2 is 185 of 201,
the combined set is 185 of 386. The counts hold for these 19 models, this test and the 5% level. No new
test of a hypothesis is made.

Reads   reports/r3/r3_cells.csv, configs/r3_panel.json, tasks/categories*.json
        reports/r3_fb3/stats_c19_equal_size.csv   stored counts of v1 and v2, for the check and for the comparison
Writes  reports/r3_fb7/matched_count_*.csv, NUMBERS_matched_count.md

It was specified after the results of the study were known
(reports/r3_fb7/SPEC_matched_count.md).

    .venv/bin/python scripts/ext/fb7_matched_count.py [--no-write]        (about 20 seconds)
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from fb3_stats_common import R3, ROOT, Data, holm, mcnemar_pairs, signflip_pairs  # noqa: E402
from fb6_inputs import need  # noqa: E402
from fb6_rounding import fmt  # noqa: E402
from fb7_common import Out  # noqa: E402

GROUP = "matched_count"
SEED = 4170529          # base seed shared with fb5_prompts.py and fb5_stability.py; every use adds a stated offset
OFF_SIMPLE = 1700       # simple random subsets of the 386 tasks
OFF_SPLIT = 1701        # subsets with the two parts in proportion
NSUB = 1000             # random subsets
N_TASKS = 185           # the number of tasks of the published set
SEED_V2 = 4100          # generator of the stored subsets of v1 and v2 (r3_stats_extra.py section 9, fb3_stats_c19.py), drawn again here for the check
CELLS = R3 / "r3_cells.csv"
STORED = ROOT / "reports" / "r3_fb3" / "stats_c19_equal_size.csv"
SUB_HEAD = ["draw", "subset", "published_tasks_in_subset", "mcnemar_171", "signflip_171", "mcnemar_within_tier_52", "signflip_within_tier_52"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--no-write", action="store_true", help="compute and print, write nothing")
    a = ap.parse_args()
    need("fb7_matched_count.py", tracked=[CELLS, STORED])
    O = Out(GROUP, "fb7_matched_count.py", "pairs of models separated at a matched number of tasks")

    D = Data()
    pairs = D.pairs
    K = D.stack("F", "std").sum(axis=1)                 # 19 x tasks, passes of five, final program, standard prompt
    maj = K >= 3
    within = D.tier[pairs[:, 0]] == D.tier[pairs[:, 1]]
    wp = pairs[within]
    O.check("panel models", 19, len(D.panel))
    O.check("pairs of panel models", 171, len(pairs))
    O.check("pairs within a size tier", 52, int(within.sum()))
    O.check("published tasks", N_TASKS, int(D.v1.sum()))

    def counts(cols) -> tuple[int, int, int, int]:
        """(McNemar over 171, sign-flip over 171, McNemar within tier over 52, sign-flip within tier over 52)."""
        p_mc, p_sf = mcnemar_pairs(maj[:, cols], pairs), signflip_pairs(K[:, cols], pairs)
        return (int(np.sum(holm(p_mc) < 0.05)), int(np.sum(holm(p_sf) < 0.05)),
                int(np.sum(holm(p_mc[within]) < 0.05)), int(np.sum(holm(p_sf[within]) < 0.05)))

    i1, i2, ia = np.where(D.v1)[0], np.where(D.v2)[0], np.arange(D.T)
    full = {"v1": counts(i1), "v2": counts(i2), "combined": counts(ia)}
    O.csv("matched_count_full_sets.csv", ["task_set", "tasks", "mcnemar_171", "signflip_171", "mcnemar_within_tier_52", "signflip_within_tier_52"],
          [[name, len(ix), *full[name]] for name, ix in (("v1", i1), ("v2", i2), ("combined", ia))])

    # the stored subsets of v2 at 185 tasks, drawn again: the generator of the stored analysis draws v1 at 50, v2 at 50,
    # v1 at 100, v2 at 100 and then v2 at 185 tasks
    rng = np.random.default_rng(SEED_V2)
    for n_tasks in (50, 100):
        for pool in (i1, i2):
            for _ in range(NSUB):
                rng.choice(pool, size=n_tasks, replace=False)
    v2_draws = np.array([counts(rng.choice(i2, size=N_TASKS, replace=False)) for _ in range(NSUB)])

    rng = np.random.default_rng(SEED + OFF_SIMPLE)
    simple_sets = [rng.choice(ia, size=N_TASKS, replace=False) for _ in range(NSUB)]
    simple = np.array([counts(c) for c in simple_sets])
    k1 = round(N_TASKS * len(i1) / D.T)
    rng = np.random.default_rng(SEED + OFF_SPLIT)
    split_sets = [np.concatenate([rng.choice(i1, size=k1, replace=False), rng.choice(i2, size=N_TASKS - k1, replace=False)]) for _ in range(NSUB)]
    split = np.array([counts(c) for c in split_sets])
    O.check("published tasks in a subset with the parts in proportion", 89, k1)

    rows = []
    for dname, sets, res in (("combined, simple random", simple_sets, simple), ("combined, parts in proportion", split_sets, split)):
        for j in range(NSUB):
            rows.append([dname, j + 1, int(D.v1[sets[j]].sum()), *[int(x) for x in res[j]]])
    O.csv("matched_count_subsets.csv", SUB_HEAD, rows)

    def stats(v) -> list:
        lo, hi = np.percentile(v, [2.5, 97.5])
        return [f"{v.mean():.4f}", f"{lo:.2f}", f"{hi:.2f}", int(v.min()), int(v.max())]

    measures = ("mcnemar_171", "signflip_171", "mcnemar_within_tier_52", "signflip_within_tier_52")
    rows, summ = [], {}
    for dname, n_from, res, seed in (("v2 reduced, stored subsets drawn again", len(i2), v2_draws, SEED_V2),
                                     ("combined, simple random", D.T, simple, SEED + OFF_SIMPLE),
                                     ("combined, parts in proportion", D.T, split, SEED + OFF_SPLIT)):
        for m, name in enumerate(measures):
            v = res[:, m]
            summ[(dname, name)] = v
            rows.append([dname, N_TASKS, n_from, NSUB, seed, name, *stats(v)])
    for name, key in (("at least as many pairs as the full new set", "v2"), ("more pairs than the full published set", "v1")):
        v = simple[:, 0]
        n = int((v >= full["v2"][0]).sum()) if key == "v2" else int((v > full["v1"][0]).sum())
        rows.append(["combined, simple random", N_TASKS, D.T, NSUB, SEED + OFF_SIMPLE, f"subsets with {name} (mcnemar_171)", n, "", "", "", ""])
    O.csv("matched_count_summary.csv", ["draw", "tasks_used", "tasks_drawn_from", "subsets", "seed", "measure", "mean_or_count", "pct_2_5", "pct_97_5", "min", "max"], rows)

    # check against the stored counts of v1 and v2
    with open(STORED, encoding="utf-8", newline="") as f:
        st = {(r["task_set"], r["tasks_used"]): r for r in csv.DictReader(f)}
    O.check("v1, full set, McNemar and sign-flip (stored)", (int(float(st[("v1", "185")]["mcnemar_mean"])), int(float(st[("v1", "185")]["signflip_mean"]))), full["v1"][:2], "reports/r3_fb3/stats_c19_equal_size.csv")
    O.check("v2 at 185 tasks, mean of the McNemar counts (stored, two decimals)", st[("v2", "185")]["mcnemar_mean"], f"{v2_draws[:, 0].mean():.2f}", "reports/r3_fb3/stats_c19_equal_size.csv")
    O.check("v2 at 185 tasks, mean of the sign-flip counts (stored, two decimals)", st[("v2", "185")]["signflip_mean"], f"{v2_draws[:, 1].mean():.2f}", "reports/r3_fb3/stats_c19_equal_size.csv")

    def lims(v) -> tuple[float, float]:
        lo, hi = np.percentile(v, [2.5, 97.5])
        return float(lo), float(hi)

    fs, sm = "matched_count_full_sets.csv", "matched_count_summary.csv"
    O.num("v1_full", "pairs of 171 separated by the published set (185 tasks), McNemar", str(full["v1"][0]), full["v1"][0], fs, "row v1, mcnemar_171", "100", "printed before")
    O.num("v2_full", "pairs separated by the new set (201 tasks), McNemar", str(full["v2"][0]), full["v2"][0], fs, "row v2, mcnemar_171", "132", "printed before")
    O.num("combined_full", "pairs separated by the combined set (386 tasks), McNemar", str(full["combined"][0]), full["combined"][0], fs, "row combined, mcnemar_171", "138")
    v = v2_draws[:, 0]
    O.num("v2_at_185", "new set reduced to 185 tasks, McNemar, mean over 1,000 subsets", fmt(float(v.mean()), 0), float(v.mean()), sm, "row 'v2 reduced', mcnemar_171, mean_or_count", "131",
          f"printed before with the middle 95% of the subsets {lims(v)[0]:.0f} to {lims(v)[1]:.0f}; drawn again here with the generator of the stored analysis")
    v = simple[:, 0]
    lo, hi = lims(v)
    O.num("combined_at_185", "combined set reduced to 185 tasks at random, McNemar, mean over 1,000 subsets", fmt(float(v.mean()), 0), float(v.mean()), sm,
          "row 'combined, simple random', mcnemar_171, mean_or_count", "about 122 (121.8)", "one decimal: " + fmt(float(v.mean()), 1))
    O.num("combined_at_185_mid95", "middle 95% of these subsets (no confidence interval)", f"{fmt(lo, 0)} to {fmt(hi, 0)}", f"{lo:.6f} to {hi:.6f}", sm,
          "the same row, pct_2_5 and pct_97_5", "116 to 128", f"single subsets range from {int(v.min())} to {int(v.max())}")
    n_top = int((v >= full["v2"][0]).sum())
    O.num("combined_at_185_reach_v2", "of the 1,000 subsets, those that separate at least as many pairs as the full new set", str(n_top), n_top, sm,
          "row 'subsets with at least as many pairs as the full new set'", "", "output file only")
    n_above = int((v > full["v1"][0]).sum())
    O.num("combined_at_185_above_v1", "of the 1,000 subsets, those that separate more pairs than the published set", str(n_above), n_above, sm,
          "row 'subsets with more pairs than the full published set'", "", "output file only")
    v = split[:, 0]
    lo, hi = lims(v)
    O.num("combined_at_185_split", "check: 89 published and 96 new tasks, McNemar, mean and middle 95%", f"{fmt(float(v.mean()), 0)} ({fmt(lo, 0)} to {fmt(hi, 0)})",
          f"{v.mean():.6f} ({lo:.6f} to {hi:.6f})", sm, "row 'combined, parts in proportion', mcnemar_171", "121.7 (115 to 129)", "output file only")
    O.num("sf_v1_full", "sign-flip test: pairs separated by the published set", str(full["v1"][1]), full["v1"][1], fs, "row v1, signflip_171", "108", "printed before")
    O.num("sf_v2_full", "sign-flip test: pairs separated by the new set", str(full["v2"][1]), full["v2"][1], fs, "row v2, signflip_171", "143", "printed before")
    O.num("sf_combined_full", "sign-flip test: pairs separated by the combined set", str(full["combined"][1]), full["combined"][1], fs, "row combined, signflip_171", "")
    v = v2_draws[:, 1]
    O.num("sf_v2_at_185", "sign-flip test: new set reduced to 185 tasks, mean", fmt(float(v.mean()), 0), float(v.mean()), sm, "row 'v2 reduced', signflip_171, mean_or_count", "142", "printed before")
    v = simple[:, 1]
    lo, hi = lims(v)
    O.num("sf_combined_at_185", "sign-flip test: combined set reduced to 185 tasks, mean over 1,000 subsets", fmt(float(v.mean()), 0), float(v.mean()), sm,
          "row 'combined, simple random', signflip_171, mean_or_count", "", "one decimal: " + fmt(float(v.mean()), 1))
    O.num("sf_combined_at_185_mid95", "sign-flip test: middle 95% of these subsets", f"{fmt(lo, 0)} to {fmt(hi, 0)}", f"{lo:.6f} to {hi:.6f}", sm, "the same row, pct_2_5 and pct_97_5", "")
    O.num("tier_v1", "within a tier (52 pairs, Holm over 52), McNemar: published set", str(full["v1"][2]), full["v1"][2], fs, "row v1, mcnemar_within_tier_52", "17", "printed before")
    O.num("tier_v2", "within a tier, McNemar: new set", str(full["v2"][2]), full["v2"][2], fs, "row v2, mcnemar_within_tier_52", "35", "printed before")
    O.num("tier_combined", "within a tier, McNemar: combined set", str(full["combined"][2]), full["combined"][2], fs, "row combined, mcnemar_within_tier_52", "36", "output file only unless a count within a tier is wanted")
    v = simple[:, 2]
    lo, hi = lims(v)
    O.num("tier_combined_at_185", "within a tier, McNemar: combined set at 185 tasks, mean and middle 95%", f"{fmt(float(v.mean()), 0)} ({fmt(lo, 0)} to {fmt(hi, 0)})",
          f"{v.mean():.6f} ({lo:.6f} to {hi:.6f})", sm, "row 'combined, simple random', mcnemar_within_tier_52", "31.3 (27 to 35)", "output file only unless a count within a tier is wanted")

    intro = ["Reading. The bracket of a reduced set is the range of the middle 95% of 1,000 random subsets. It is no confidence interval. "
             "The published set at 185 tasks is the whole set, the new set is 185 of 201 tasks, and the combined set is 185 of 386, so the three "
             "ranges are not comparable. The counts hold for the 19 panel models, the standard prompt, the stated test and the 5% level. "
             "No count by class of pair is given: such counts change with the family of the correction."]
    return O.finish(not a.no_write, intro)


if __name__ == "__main__":
    sys.exit(main())
