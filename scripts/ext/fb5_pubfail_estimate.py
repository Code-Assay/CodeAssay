#!/usr/bin/env python3
"""Failing public tests: an estimator that fits the sampling design, bounds for the classification, and
the split of the difference between the two grades. Added later, after all results were known.

Run from the worktree root:  .venv/bin/python scripts/ext/fb5_pubfail_estimate.py

Sample (fb3_pubfail.py, unchanged): of the 439 failing public tests, the 30 with the most cells were all
classified (census). 50 of the other 409 were drawn at random with at most two per task.

Target: the share of the 2,698 covered cells in each class, a cell being split evenly over its repeated
failing tests. With x the split-cell weight of a test, H_c the weight of class c in the census, W_R the
known weight of the 409 tests, W = H + W_R, and s the random sample:

    share_c = [ H_c + W_R * sum_s x 1(class = c) / sum_s x ] / W

This is a stratified estimator with a ratio estimate in the random stratum, scaled to the known cell
total of that stratum. The interval is a percentile interval over 20,000 draws of the 46 sampled tasks
with replacement (tests of a task stay together, census held fixed). A linearization of the ratio with
task clusters and t(45) is stored as a check. The estimate of fb3_pubfail.py (expansion per task) is
reproduced and kept beside the new one, with every other form that was computed.

The script reads reports/r3_fb3/pubfail_*.csv, fb3_pubfail_messages.csv, fb3_pubfail_sample.csv,
protocol_c7_groups.csv and the stored grades. It runs no program and calls no model. It writes only
below reports/r3_fb5/. Specification: reports/r3_fb5/SPEC_correctness.md. These analyses were specified
after the results of the study were known.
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
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from ext.fb3_pubfail import MAX_PER_TASK, N_HEAVY, N_RANDOM, draw_sample, estimate, load_classes, need_inputs, step1  # noqa: E402
from ext.fb3_pubfail_common import ROOT, task_key  # noqa: E402
from fb5_correctness import FB5_SEED, NUM_HEAD, NUM_PARTS, rnd, write_csv, write_numbers  # noqa: E402

FB3 = ROOT / "reports" / "r3_fb3"
CL = ["A", "B", "C", "D"]
NB = 20000                    # bootstrap draws
N_SIM = 100000                # simulated repetitions of the draw rule for the inclusion probabilities
OFF_BOOT = 41                 # all tasks
OFF_BOOT_SET = {"v1": 42, "v2": 43}
OFF_SIM = 44
OFF_BOOT_TESTS = 45           # draws of single tests, without clustering (check)
OFF_BOOT_PAIRS = 46           # pairs of cell and test as the weight (alternative)


def etype(m: str) -> str:
    """Type of error from the first line of a failure message."""
    m = m.strip()
    if not m:
        return "no message (time limit)"
    if m.startswith("assert") or m.startswith("AssertionError"):
        return "assertion"
    if m.startswith("Failed: DID NOT RAISE"):
        return "expected error not raised"
    mm = re.match(r"([A-Za-z_][\w.]*)(:|$)", m)
    return mm.group(1) if mm else "other"


def line_has(path: Path, line: int, text: str) -> bool:
    return text in path.read_text(encoding="utf-8").split("\n")[line - 1]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-write", action="store_true", help="compute and print, write nothing")
    args = ap.parse_args()

    need_inputs("fb5_pubfail_estimate.py")
    S = step1()
    per_test, frame, tset, progs, rep_tests = S["per_test"], S["frame"], S["tset"], S["progs"], S["rep_tests"]
    rows = load_classes(S)                                            # checks the class file against the redrawn sample
    cls = {(r["task"], r["test"]): r for r in rows}
    smp = draw_sample(S)
    heavy = [(r["task"], r["test"]) for r in smp if r["stratum"] == "heavy"]
    rnd_k = [(r["task"], r["test"]) for r in smp if r["stratum"] == "random"]
    assert heavy == frame[:N_HEAVY] and len(rnd_k) == N_RANDOM
    rest = sorted(frame[N_HEAVY:], key=lambda k: (task_key(k[0]), k[1]))
    N, n = len(rest), len(rnd_k)
    x = {k: per_test[k]["share"] for k in frame}
    xp = {k: float(per_test[k]["c_all"]) for k in frame}
    Wh, Wr = sum(x[k] for k in heavy), sum(x[k] for k in rest)
    W = Wh + Wr
    tasks = sorted({k[0] for k in rnd_k}, key=task_key)
    ti = {t: i for i, t in enumerate(tasks)}
    G = len(tasks)
    gidx = np.array([ti[k[0]] for k in rnd_k])
    xs = np.array([x[k] for k in rnd_k])
    numbers: list[list] = []
    checks: list[list] = []

    def num(item, quantity, printed, unrounded, src, col, note=""):
        numbers.append([item, quantity, printed, unrounded, src, col, note])

    def check(what, stored, computed, ok):
        checks.append([what, stored, computed, "yes" if ok else "NO"])

    def parts(classmap: dict, weight: dict = x, keys_h=heavy, keys_r=rnd_k):
        H = np.array([sum(weight[k] for k in keys_h if classmap[k] == c) for c in CL])
        Y = np.array([[weight[k] * (classmap[k] == c) for c in CL] for k in keys_r]).reshape(len(keys_r), len(CL))
        return H, Y

    def ratio_est(H, Y, xr, wr, w):
        return (H + wr * Y.sum(axis=0) / xr.sum()) / w

    base_map = {k: cls[k]["class"] for k in cls}
    H, Y = parts(base_map)
    point = ratio_est(H, Y, xs, Wr, W)
    r_point = Y.sum(axis=0) / xs.sum()
    ab = point[0] + point[1]

    # ---------------------------------------------------------------- bootstrap over the sampled tasks
    def boot(Yr, xr, g_, G_, Hh, wr, w, seed):
        Yt = np.zeros((G_, len(CL)))
        Xt = np.zeros(G_)
        for j in range(len(xr)):
            Yt[g_[j]] += Yr[j]
            Xt[g_[j]] += xr[j]
        rng = np.random.default_rng(seed)
        idx = rng.integers(0, G_, size=(NB, G_))
        r = Yt[idx].sum(axis=1) / Xt[idx].sum(axis=1)[:, None]
        return (Hh[None, :] + wr * r) / w, r

    bt, br = boot(Y, xs, gidx, G, H, Wr, W, FB5_SEED + OFF_BOOT)
    bab = bt[:, 0] + bt[:, 1]
    q = lambda a: np.percentile(a, [2.5, 97.5])      # noqa: E731
    ci = {c: q(bt[:, i]) for i, c in enumerate(CL)}
    ci["AB"] = q(bab)
    cir = {c: q(br[:, i]) for i, c in enumerate(CL)}
    cir["AB"] = q(br[:, 0] + br[:, 1])
    no_c = float(np.mean(br[:, 2] == 0))
    # linearization of the ratio, task clusters, t(G - 1), without and with the finite population correction
    tq = float(stats.t.ppf(0.975, G - 1))
    lin = {}
    f_s = n / N
    for name, yv, est in (("A", Y[:, 0], point[0]), ("B", Y[:, 1], point[1]), ("C", Y[:, 2], point[2]), ("AB", Y[:, 0] + Y[:, 1], ab)):
        e = yv - yv.sum() / xs.sum() * xs
        ec = np.bincount(gidx, weights=e, minlength=G)
        se_cl = (Wr / W) * np.sqrt(G / (G - 1) * np.sum(ec ** 2)) / xs.sum()
        se_el = (Wr / W) * np.sqrt(n / (n - 1) * np.sum(e ** 2)) / xs.sum()
        lin[name] = {"est": est, "se": se_cl, "se_el": se_el, "lo": est - tq * se_cl, "hi": est + tq * se_cl,
                     "lo_fpc": est - tq * se_cl * np.sqrt(1 - f_s), "hi_fpc": est + tq * se_cl * np.sqrt(1 - f_s)}
    # single tests as the unit (check of the clustering)
    rng = np.random.default_rng(FB5_SEED + OFF_BOOT_TESTS)
    ix = rng.integers(0, n, size=(NB, n))
    bt_el = (H[None, :] + Wr * Y[ix].sum(axis=1) / xs[ix].sum(axis=1)[:, None]) / W
    loo = np.array([(H + Wr * (Y.sum(axis=0) - Y[j]) / (xs.sum() - xs[j])) / W for j in range(n)])
    n_eff = xs.sum() ** 2 / np.sum(xs ** 2)

    # ---------------------------------------------------------------- the earlier estimate and other forms
    old = estimate(S, rows, None, "cell_share")
    check("estimate of fb3_pubfail.py (A, B, C; printed in the manuscript)", "77.3, 13.2, 9.5",
          ", ".join(f"{100 * old['point'][i]:.1f}" for i in range(3)),
          [f"{100 * old['point'][i]:.1f}" for i in range(3)] == ["77.3", "13.2", "9.5"])
    check("its 95% intervals for A and C", "68.1 to 84.5; 4.9 to 15.6",
          f"{100 * old['lo'][0]:.1f} to {100 * old['hi'][0]:.1f}; {100 * old['lo'][2]:.1f} to {100 * old['hi'][2]:.1f}",
          (f"{100 * old['lo'][0]:.1f}", f"{100 * old['hi'][0]:.1f}", f"{100 * old['lo'][2]:.1f}", f"{100 * old['hi'][2]:.1f}") == ("68.1", "84.5", "4.9", "15.6"))
    check("covered cells; weight of the census; weight of the other 409 tests", "2,698; 937.6; 1,760.4", f"{W:.1f}; {Wh:.1f}; {Wr:.1f}",
          (f"{W:.1f}", f"{Wh:.1f}", f"{Wr:.1f}") == ("2698.0", "937.6", "1760.4"))
    check("the plain weighted share stored in fb3_pubfail.py equals the new estimate", ", ".join(f"{100 * v:.4f}" for v in old["plain"][:3]),
          ", ".join(f"{100 * v:.4f}" for v in point[:3]), bool(np.allclose(old["plain"][:4], point)))

    # inclusion probabilities of the draw rule, by simulation
    task_of = np.array([sorted({k[0] for k in rest}, key=task_key).index(k[0]) for k in rest])
    m_task = Counter(k[0] for k in rest)
    m_of = np.array([m_task[k[0]] for k in rest])
    rng = np.random.default_rng(FB5_SEED + OFF_SIM)
    cnt = np.zeros(N, dtype=np.int64)
    cnt_task = np.zeros(task_of.max() + 1, dtype=np.int64)
    for _ in range(N_SIM):
        perm = rng.permutation(N)
        taken: dict[int, int] = {}
        got = 0
        for j in perm:
            t = int(task_of[j])
            c_ = taken.get(t, 0)
            if c_ >= MAX_PER_TASK:
                continue
            taken[t] = c_ + 1
            cnt[j] += 1
            got += 1
            if got == N_RANDOM:
                break
        for t in taken:
            cnt_task[t] += 1
    pi = cnt / N_SIM
    pi_task = cnt_task / N_SIM
    incl_rows = []
    pi_m = {}
    for m in sorted(set(m_of)):
        sel = m_of == m
        pi_m[m] = float(pi[sel].mean())
        tsel = sorted({int(t) for t in task_of[sel]})
        incl_rows.append([m, int(sel.sum()), len(tsel), f"{pi_m[m]:.5f}", f"{np.sqrt(pi_m[m] * (1 - pi_m[m]) / (N_SIM * sel.sum())):.5f}",
                          f"{pi[sel].min():.5f}", f"{pi[sel].max():.5f}", f"{pi_task[tsel].mean():.5f}"])
    pi_group = np.array([pi_m[m] for m in m_of])                      # tests of tasks with the same count have the same probability
    idx_r = [rest.index(k) for k in rnd_k]
    wpi = 1 / pi_group[idx_r]
    est_pi = (H + Wr * (Y * wpi[:, None]).sum(axis=0) / np.sum(xs * wpi)) / W

    # task expansion of fb3_pubfail.py with the tasks weighted by the inverse of their simulated probability
    Wt = defaultdict(float)
    for k in rest:
        Wt[k[0]] += x[k]
    sx = defaultdict(float)
    for k in rnd_k:
        sx[k[0]] += x[k]
    num_t = np.zeros((G, len(CL)))
    den_t = np.array([Wt[t] for t in tasks])
    for j, k in enumerate(rnd_k):
        num_t[ti[k[0]]] += Wt[k[0]] * Y[j] / sx[k[0]]
    all_tasks = sorted({k[0] for k in rest}, key=task_key)
    wt_t = np.array([1 / pi_task[all_tasks.index(t)] for t in tasks])
    est_exp_pi = (H + Wr * (num_t * wt_t[:, None]).sum(axis=0) / np.sum(den_t * wt_t)) / W
    est_ht = (H + N / n * Y.sum(axis=0)) / W
    est_haj = (H + N / n * Y.sum(axis=0)) / (Wh + N / n * xs.sum())
    # pairs of cell and test as the weight
    Hp, Yp = parts(base_map, xp)
    xps = np.array([xp[k] for k in rnd_k])
    Wph, Wpr = sum(xp[k] for k in heavy), sum(xp[k] for k in rest)
    est_pairs = ratio_est(Hp, Yp, xps, Wpr, Wph + Wpr)
    btp, _ = boot(Yp, xps, gidx, G, Hp, Wpr, Wph + Wpr, FB5_SEED + OFF_BOOT_PAIRS)
    # unweighted share of the 439 tests
    ch, cr = Counter(cls[k]["class"] for k in heavy), Counter(cls[k]["class"] for k in rnd_k)
    est_tests = np.array([(ch[c] + N / n * cr[c]) / (N_HEAVY + N) for c in CL])
    # post-stratified by task set
    per_set = {}
    comb = np.zeros(len(CL))
    for sel in ("v1", "v2"):
        hv = [k for k in heavy if tset[k[0]] == sel]
        rr = [k for k in rnd_k if tset[k[0]] == sel]
        rs = [k for k in rest if tset[k[0]] == sel]
        wr_, wh_ = sum(x[k] for k in rs), sum(x[k] for k in hv)
        H_, Y_ = parts(base_map, x, hv, rr)
        xr_ = np.array([x[k] for k in rr])
        tl = sorted({k[0] for k in rr}, key=task_key)
        g_ = np.array([tl.index(k[0]) for k in rr])
        p_ = ratio_est(H_, Y_, xr_, wr_, wh_ + wr_)
        b_, _ = boot(Y_, xr_, g_, len(tl), H_, wr_, wh_ + wr_, FB5_SEED + OFF_BOOT_SET[sel])
        comb += H_ + wr_ * Y_.sum(axis=0) / xr_.sum()
        per_set[sel] = {"point": p_, "ci": {c: q(b_[:, i]) for i, c in enumerate(CL)}, "ci_ab": q(b_[:, 0] + b_[:, 1]), "W": wh_ + wr_, "Wh": wh_,
                        "n_heavy": len(hv), "n_rnd": len(rr), "N_rest": len(rs), "tasks": len(tl),
                        "classes_h": Counter(cls[k]["class"] for k in hv), "classes_r": Counter(cls[k]["class"] for k in rr)}
    est_post = comb / W

    def row(name, v, note=""):
        return [name] + [f"{100 * v[i]:.2f}" for i in range(3)] + [f"{100 * (v[0] + v[1]):.2f}", f"{100 * float(np.sum(v[:4])):.2f}", note]
    alt_rows = [
        row("stratified, ratio in the random stratum scaled to its known total (reported)", point, "deterministic, equal weights in the random stratum"),
        row("estimate of fb3_pubfail.py: sampled tests expanded to their task, ratio over tasks (superseded)", old["point"], "printed in the earlier draft"),
        row("the same expansion, tasks weighted by the inverse of their simulated inclusion probability", est_exp_pi),
        row("ratio in the random stratum with inverse simulated inclusion probabilities of the tests", est_pi, f"{N_SIM} simulated draws"),
        row("weight 409/50 per sampled test, estimated total", est_haj),
        row("weight 409/50 per sampled test over the known total", est_ht, "does not add to 100"),
        row("ratio, post-stratified by task set", est_post),
        row("census alone (30 tests)", H / Wh),
        row("random stratum alone (50 tests)", r_point),
        row("pairs of cell and test as the weight, ratio in the random stratum", est_pairs),
        row("share of the 439 tests, unweighted", est_tests),
    ]

    # ---------------------------------------------------------------- bounds for doubt in the classification
    alt = {k: (cls[k]["class_if_doubt_resolved_other_way"] or cls[k]["class"]) for k in cls}
    doubt = [k for k in cls if cls[k]["class_if_doubt_resolved_other_way"]]
    max_c = {k: ("C" if alt[k] == "C" else cls[k]["class"]) for k in cls}
    min_c = {k: (alt[k] if cls[k]["class"] == "C" and alt[k] in ("A", "B") else cls[k]["class"]) for k in cls}
    only_d = {k: (alt[k] if alt[k] == "D" else cls[k]["class"]) for k in cls}

    def est_map(cm):
        H_, Y_ = parts(cm)
        return ratio_est(H_, Y_, xs, Wr, W)
    e_alt, e_max, e_min, e_d = est_map(alt), est_map(max_c), est_map(min_c), est_map(only_d)

    # ---------------------------------------------------------------- other programs of the same test
    msg: dict[tuple[str, str], dict[str, tuple[int, str]]] = defaultdict(dict)
    with open(FB3 / "fb3_pubfail_messages.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k, h, run = (r["task"], r["test"]), r["hash"], int(r["run"])
            if h not in msg[k] or run < msg[k][h][0]:
                msg[k][h] = (run, r["first_line_of_message"])
    stored_ex = {(r["task"], r["test"]): r["example_program"] for r in csv.DictReader(open(FB3 / "fb3_pubfail_sample.csv", encoding="utf-8"))}
    hom = {}
    hom_rows = []
    for k in heavy + rnd_k:
        task, test = k
        fail = sorted(h for (t, h) in progs if t == task and test in rep_tests[(t, h)])
        ex = sorted(fail, key=lambda h: (len(rep_tests[(task, h)]), h))[0]        # the rule of fb3_pubfail.py write_sample
        assert ex == stored_ex[k], k
        typ = {h: etype(msg[k][h][1]) for h in fail}
        w_split = {h: len(progs[(task, h)]) / len(rep_tests[(task, h)]) for h in fail}
        w_pairs = {h: float(len(progs[(task, h)])) for h in fail}
        assert abs(sum(w_split.values()) - x[k]) < 1e-6 and sum(w_pairs.values()) == xp[k]
        by_type = Counter()
        for h in fail:
            by_type[typ[h]] += w_pairs[h]
        modal = sorted(by_type.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        same_s = sum(w_split[h] for h in fail if typ[h] == typ[ex])
        same_p = sum(w_pairs[h] for h in fail if typ[h] == typ[ex])
        hom[k] = {"same_split": same_s, "same_pairs": same_p, "programs": len(fail), "types": len(by_type), "ex_modal": typ[ex] == modal,
                  "modal_pairs": by_type[modal]}
        hom_rows.append([task, tset[task], test, cls[k]["stratum"], cls[k]["class"], len(fail), int(xp[k]), f"{x[k]:.4f}", ex, typ[ex],
                         len(by_type), modal, int(typ[ex] == modal), f"{same_p / xp[k]:.4f}", f"{same_s / x[k]:.4f}",
                         "; ".join(f"{t_}: {int(c_)}" for t_, c_ in sorted(by_type.items(), key=lambda kv: (-kv[1], kv[0])))])
    hom_head = ["task", "task_set", "test", "stratum", "class", "failing_programs", "cells", "split_cell_weight", "classified_program",
                "error_type_of_classified_program", "error_types", "most_frequent_error_type", "classified_program_in_most_frequent_type",
                "share_of_cells_same_type_pairs", "share_of_weight_same_type_split", "cells_by_error_type"]

    def design(same_key, weight):
        hs = sum(hom[k][same_key] for k in heavy)
        rs = sum(hom[k][same_key] for k in rnd_k)
        wh_, wr_ = sum(weight[k] for k in heavy), sum(weight[k] for k in rest)
        sr = sum(weight[k] for k in rnd_k)
        return hs / wh_, rs / sr, (hs + wr_ * rs / sr) / (wh_ + wr_)
    hs_h, hs_r, hs_all = design("same_split", x)
    hp_h, hp_r, hp_all = design("same_pairs", xp)
    # an approximate form: share by pairs of cell and test applied to the split-cell weight
    ap_h = sum(x[k] * hom[k]["same_pairs"] / xp[k] for k in heavy) / Wh
    ap_r = sum(x[k] * hom[k]["same_pairs"] / xp[k] for k in rnd_k) / xs.sum()
    ap_all = (Wh * ap_h + Wr * ap_r) / W
    pooled80_pairs = sum(hom[k]["same_pairs"] for k in cls) / sum(xp[k] for k in cls)
    modal80_pairs = sum(hom[k]["modal_pairs"] for k in cls) / sum(xp[k] for k in cls)

    def moved(to: str, frm: set | None, approx: bool = False):
        """Weight of the programs with another error type than the classified program is moved to class `to`."""
        def split(k):
            v = np.zeros(len(CL))
            c = cls[k]["class"]
            other = (x[k] * (1 - hom[k]["same_pairs"] / xp[k])) if approx else (x[k] - hom[k]["same_split"])
            mv = other if (frm is None or c in frm) else 0.0
            v[CL.index(c)] += x[k] - mv
            v[CL.index(to)] += mv
            return v
        H_ = sum(split(k) for k in heavy)
        Y_ = np.array([split(k) for k in rnd_k])
        return ratio_est(H_, Y_, xs, Wr, W)
    b_c, b_a, b_minc = moved("C", None), moved("A", None), moved("A", {"C"})
    b_c_ap, b_minc_ap = moved("C", None, True), moved("A", {"C"}, True)

    # ---------------------------------------------------------------- item 3: split of the drop
    g7 = {r["scope"]: r for r in csv.DictReader(open(FB3 / "protocol_c7_groups.csv", encoding="utf-8"))}
    drops = {}
    for name, scope in (("all", "Panel, both prompts"), ("v1", "Panel, both prompts, v1 tasks"), ("v2", "Panel, both prompts, v2 tasks")):
        r = g7[scope]
        drops[name] = 100 * int(r["pass_hidden_fail_public"]) / int(r["cells"])
        assert f"{drops[name]:.2f}" == r["drop_pp"], (name, drops[name], r["drop_pp"])
    multi = sum(len(cs) for key, cs in progs.items() if len(rep_tests[key]) > 1)
    covered = sum(len(cs) for key, cs in progs.items() if len(rep_tests[key]) >= 1)
    dall = drops["all"]
    split_rows = [
        ["all tasks", f"{dall:.4f}", "as classified", f"{100 * ab:.2f}", f"{100 * point[2]:.2f}", f"{dall * ab:.4f}", f"{dall * point[2]:.4f}", "point estimate"],
        ["all tasks", f"{dall:.4f}", "sampling interval, low end of the third class", f"{100 * ci['AB'][1]:.2f}", f"{100 * ci['C'][0]:.2f}",
         f"{dall * ci['AB'][1]:.4f}", f"{dall * ci['C'][0]:.4f}", "95% percentile interval over the sampled tasks"],
        ["all tasks", f"{dall:.4f}", "sampling interval, high end of the third class", f"{100 * ci['AB'][0]:.2f}", f"{100 * ci['C'][1]:.2f}",
         f"{dall * ci['AB'][0]:.4f}", f"{dall * ci['C'][1]:.4f}", "95% percentile interval over the sampled tasks"],
        ["all tasks", f"{dall:.4f}", "recorded doubts resolved so that the third class is smallest", f"{100 * (e_min[0] + e_min[1]):.2f}", f"{100 * e_min[2]:.2f}",
         f"{dall * (e_min[0] + e_min[1]):.4f}", f"{dall * e_min[2]:.4f}", "bound for the classification, no sampling part"],
        ["all tasks", f"{dall:.4f}", "recorded doubts resolved so that the third class is largest", f"{100 * (e_max[0] + e_max[1]):.2f}", f"{100 * e_max[2]:.2f}",
         f"{dall * (e_max[0] + e_max[1]):.4f}", f"{dall * e_max[2]:.4f}", "bound for the classification, no sampling part"],
        ["all tasks", f"{dall:.4f}", "weight with another error type all counted in the third class", f"{100 * (b_c[0] + b_c[1]):.2f}", f"{100 * b_c[2]:.2f}",
         f"{dall * (b_c[0] + b_c[1]):.4f}", f"{dall * b_c[2]:.4f}", "bound for the step from one program to all cells"],
        ["all tasks", f"{dall:.4f}", "weight with another error type in third-class tests counted as a stated rule", f"{100 * (b_minc[0] + b_minc[1]):.2f}",
         f"{100 * b_minc[2]:.2f}", f"{dall * (b_minc[0] + b_minc[1]):.4f}", f"{dall * b_minc[2]:.4f}", "bound for the step from one program to all cells"],
    ]
    for sel in ("v1", "v2"):
        ps_ = per_set[sel]
        dv = drops[sel]
        pab = ps_["point"][0] + ps_["point"][1]
        split_rows.append([f"{sel} tasks", f"{dv:.4f}", "as classified, estimate within the task set", f"{100 * pab:.2f}", f"{100 * ps_['point'][2]:.2f}",
                           f"{dv * pab:.4f}", f"{dv * ps_['point'][2]:.4f}", "point estimate"])
        split_rows.append([f"{sel} tasks", f"{dv:.4f}", "sampling interval, low end of the third class", f"{100 * ps_['ci_ab'][1]:.2f}",
                           f"{100 * ps_['ci']['C'][0]:.2f}", f"{dv * ps_['ci_ab'][1]:.4f}", f"{dv * ps_['ci']['C'][0]:.4f}", "95% percentile interval"])
        split_rows.append([f"{sel} tasks", f"{dv:.4f}", "sampling interval, high end of the third class", f"{100 * ps_['ci_ab'][0]:.2f}",
                           f"{100 * ps_['ci']['C'][1]:.2f}", f"{dv * ps_['ci_ab'][0]:.4f}", f"{dv * ps_['ci']['C'][1]:.4f}", "95% percentile interval"])
    split_head = ["scope", "drop_points", "case", "stated_rule_share_pct", "beyond_description_share_pct", "stated_rule_points",
                  "beyond_description_points", "kind"]

    # ---------------------------------------------------------------- outputs
    est_rows = []
    for name, i in (("A", 0), ("B", 1), ("C", 2), ("D", 3), ("A or B", None)):
        key = "AB" if i is None else name
        v = ab if i is None else point[i]
        lv = lin.get(key)
        bcol = bab if i is None else bt[:, i]
        est_rows.append([name, f"{100 * v:.3f}", f"{100 * ci[key][0]:.3f}", f"{100 * ci[key][1]:.3f}", f"{100 * bcol.std(ddof=1):.3f}",
                         f"{100 * lv['se']:.3f}" if lv else "", f"{100 * lv['lo']:.3f}" if lv else "", f"{100 * lv['hi']:.3f}" if lv else "",
                         f"{100 * lv['lo_fpc']:.3f}" if lv else "", f"{100 * lv['hi_fpc']:.3f}" if lv else "", f"{100 * lv['se_el']:.3f}" if lv else "",
                         NB, FB5_SEED + OFF_BOOT, G])
    est_head = ["class", "share_pct", "ci95_low", "ci95_high", "bootstrap_se", "linearization_se_task_clusters", "linearization_t45_low",
                "linearization_t45_high", "linearization_t45_low_with_fpc", "linearization_t45_high_with_fpc", "linearization_se_single_tests",
                "draws", "seed", "sampled_tasks"]
    strata_rows = [
        ["census of the 30 most frequent tests", 30, len({k[0] for k in heavy}), f"{Wh:.4f}", f"{100 * Wh / W:.2f}"] + [f"{100 * v:.3f}" for v in (H / Wh)[:3]]
        + ["", "", "", "", "", "", ch["A"], ch["B"], ch["C"], ch["D"]],
        ["random stratum, 50 of 409 tests", 50, G, f"{Wr:.4f}", f"{100 * Wr / W:.2f}"] + [f"{100 * v:.3f}" for v in r_point[:3]]
        + [f"{100 * cir['A'][0]:.3f}", f"{100 * cir['A'][1]:.3f}", f"{100 * cir['B'][0]:.3f}", f"{100 * cir['B'][1]:.3f}", f"{100 * cir['C'][0]:.3f}",
           f"{100 * cir['C'][1]:.3f}", cr["A"], cr["B"], cr["C"], cr["D"]],
    ]
    for sel in ("v1", "v2"):
        ps_ = per_set[sel]
        strata_rows.append([f"{sel} tasks, both strata (estimate within the task set)", ps_["n_heavy"] + ps_["n_rnd"], ps_["tasks"], f"{ps_['W']:.4f}",
                            f"{100 * ps_['W'] / W:.2f}"] + [f"{100 * v:.3f}" for v in ps_["point"][:3]]
                           + [f"{100 * ps_['ci'][c][j]:.3f}" for c in "ABC" for j in (0, 1)]
                           + [ps_["classes_h"][c] + ps_["classes_r"][c] for c in CL])
    strata_head = ["part", "tests_classified", "tasks", "split_cell_weight", "share_of_weight_pct", "A_pct", "B_pct", "C_pct", "A_ci95_low", "A_ci95_high",
                   "B_ci95_low", "B_ci95_high", "C_ci95_low", "C_ci95_high", "tests_A", "tests_B", "tests_C", "tests_D"]

    def brow(name, v, note):
        return [name] + [f"{100 * v[i]:.2f}" for i in range(4)] + [f"{100 * (v[0] + v[1]):.2f}", note]
    bound_rows = [
        brow("as classified", point, "reported estimate"),
        brow("every recorded doubt resolved the other way", e_alt, f"{len(doubt)} of 80 tests carry a second class"),
        brow("recorded doubts resolved so that class C is smallest", e_min, "class C tests with a second class A or B counted there"),
        brow("recorded doubts resolved so that class C is largest", e_max, "tests with a second class C counted as C"),
        brow("recorded doubts with class D resolved as D", e_d, ""),
        brow("weight of programs with another error type than the classified program: all counted in C", b_c, "exact split-cell weight of these programs"),
        brow("the same weight all counted in A", b_a, ""),
        brow("the same weight in class C tests counted in A (class C smallest)", b_minc, ""),
        brow("as the sixth row, share by pairs of cell and test applied to the split-cell weight", b_c_ap, "approximate form"),
        brow("as the eighth row, share by pairs applied to the split-cell weight", b_minc_ap, "approximate form"),
    ]
    bound_head = ["case", "A_pct", "B_pct", "C_pct", "D_pct", "A_or_B_pct", "note"]
    multi_type = [k for k in cls if hom[k]["types"] > 1]
    c_tests = [k for k in cls if cls[k]["class"] == "C"]
    v1_rnd = per_set["v1"]["n_rnd"]
    cp_lo, cp_hi = stats.beta.ppf(0.025, cr["C"], n - cr["C"] + 1), stats.beta.ppf(0.975, cr["C"] + 1, n - cr["C"])
    fb3py = ROOT / "scripts" / "ext" / "fb3_pubfail.py"
    codebook = FB3 / "pubfail_codebook.md"
    prov = [
        ["rule for the classified program of a test", "scripts/ext/fb3_pubfail.py", "291 to 293",
         "among the stored programs that fail the test in all three runs: fewest repeated failing tests, then the smallest hash",
         int(line_has(fb3py, 291, "ex = sorted(") and line_has(fb3py, 293, "ex.sort(key=lambda h: (len(S[\"rep_tests\"]"))],
        ["the same rule in the codebook", "reports/r3_fb3/pubfail_codebook.md", "14", "material 4: the example program of the unit and its failure",
         int(line_has(codebook, 14, "fewest repeated failing tests"))],
        ["message lines of the other programs", "reports/r3_fb3/pubfail_codebook.md", "15",
         "material 5: the first line of the failure message of every other program that fails the unit (fb3_pubfail_messages.csv)",
         int(line_has(codebook, 15, "first line of the failure message of every other program"))],
        ["rule when the messages differ", "reports/r3_fb3/pubfail_codebook.md", "36", "the class follows the assertion with the most cells, and the evidence names both",
         int(line_has(codebook, 36, "the class follows the assertion with"))],
        ["description, public test source, hidden test file", "reports/r3_fb3/pubfail_codebook.md", "11 to 13", "materials 1 to 3",
         int(line_has(codebook, 11, "description") and line_has(codebook, 13, "tests_hidden"))],
        ["the other programs were not read one by one", "reports/r3_fb3/pubfail.md", "183", "limit 7 of the report",
         int(line_has(FB3 / "pubfail.md", 183, "not read one by one"))],
        ["draw of the sample", "scripts/ext/fb3_pubfail.py", "262 to 282", "census of the 30 tests with the most cells; shuffle of the other 409 with random.Random(20261123); at most two per task; stop at 50",
         int(line_has(fb3py, 262, "def draw_sample"))],
        ["estimate of the earlier draft", "scripts/ext/fb3_pubfail.py", "323 to 377", "expansion of the sampled tests to their task, ratio over tasks, 5,000 draws",
         int(line_has(fb3py, 323, "def estimate"))],
    ]
    summ = [
        ["tests in the frame; census; random sample; other tests", f"{len(frame)}; {N_HEAVY}; {n}; {N}"],
        ["tasks in the frame; tasks of the census; tasks of the random sample", f"{len({k[0] for k in frame})}; {len({k[0] for k in heavy})}; {G}"],
        ["sampled tasks with one and with two sampled tests", f"{sum(1 for t in tasks if sum(1 for k in rnd_k if k[0] == t) == 1)}; "
         f"{sum(1 for t in tasks if sum(1 for k in rnd_k if k[0] == t) == 2)}"],
        ["covered cells (total weight); census weight; weight of the 409 tests", f"{W:.1f}; {Wh:.1f}; {Wr:.1f}"],
        ["covered cells that fail more than one repeated test", f"{multi} of {covered}"],
        ["mean weight of a sampled test; of a test in the 409", f"{xs.mean():.3f}; {Wr / N:.3f}"],
        ["effective number of sampled tests, (sum x)^2 / sum x^2", f"{n_eff:.1f}"],
        ["sampling fraction of the random stratum; factor sqrt(1 - f) that is not applied", f"{f_s:.4f}; {np.sqrt(1 - f_s):.4f}"],
        ["estimate A, B, C; A or B (%)", f"{100 * point[0]:.2f}, {100 * point[1]:.2f}, {100 * point[2]:.2f}; {100 * ab:.2f}"],
        ["95% intervals A; B; C; A or B (bootstrap over 46 tasks, 20,000 draws)", "; ".join(f"{100 * ci[c][0]:.2f} to {100 * ci[c][1]:.2f}" for c in ("A", "B", "C", "AB"))],
        ["linearization with t(45): A; B; C; A or B", "; ".join(f"{100 * lin[c]['lo']:.2f} to {100 * lin[c]['hi']:.2f}" for c in ("A", "B", "C", "AB"))],
        ["standard error of A: bootstrap; linearization with task clusters; with single tests", f"{100 * bt[:, 0].std(ddof=1):.2f}; {100 * lin['A']['se']:.2f}; {100 * lin['A']['se_el']:.2f}"],
        ["95% intervals when single tests are drawn (no clustering): A; C", f"{100 * q(bt_el[:, 0])[0]:.2f} to {100 * q(bt_el[:, 0])[1]:.2f}; "
         f"{100 * q(bt_el[:, 2])[0]:.2f} to {100 * q(bt_el[:, 2])[1]:.2f}"],
        ["one sampled test left out: range of A; of C", f"{100 * loo[:, 0].min():.2f} to {100 * loo[:, 0].max():.2f}; {100 * loo[:, 2].min():.2f} to {100 * loo[:, 2].max():.2f}"],
        ["census alone A, B, C", ", ".join(f"{100 * v:.2f}" for v in (H / Wh)[:3])],
        ["random stratum alone A, B, C with 95% intervals", "; ".join(f"{100 * r_point[i]:.2f} ({100 * cir[c][0]:.2f} to {100 * cir[c][1]:.2f})" for i, c in enumerate("ABC"))],
        ["class C tests in the sample: census; random stratum; tasks; task sets", f"{ch['C']}; {cr['C']}; {len({k[0] for k in c_tests})}; "
         + ", ".join(sorted({tset[k[0]] for k in c_tests}))],
        ["share of the class C weight that lies in the census", f"{100 * H[2] / (W * point[2]):.1f}%"],
        ["class C part of the census alone, as a share of all covered cells (floor of the interval)", f"{100 * H[2] / W:.2f}"],
        ["bootstrap draws without a class C test in the random part", f"{100 * no_c:.2f}%"],
        ["class C among the 50 random tests, counted in tests, exact 95% interval", f"{cr['C']} of {n}: {100 * cp_lo:.1f}% to {100 * cp_hi:.1f}%"],
        ["random v1 tests in the sample; one-sided 95% upper limit for the share of class C tests when none is seen", f"{v1_rnd}; {100 * (1 - 0.05 ** (1 / v1_rnd)):.1f}%"],
        ["simulated inclusion probability of a test, lowest and highest group (tests of tasks with the same number of tests); simple random sampling",
         f"{min(pi_m.values()):.4f} to {max(pi_m.values()):.4f}; {n / N:.4f}"],
        ["simulated inclusion probability, lowest and highest single test (with Monte Carlo error)", f"{pi.min():.4f} to {pi.max():.4f}"],
        ["tests with a recorded second class", f"{len(doubt)} of 80"],
        ["class C when the recorded doubts are resolved to make it smallest; largest (%)", f"{100 * e_min[2]:.2f}; {100 * e_max[2]:.2f}"],
        ["weight with the error type of the classified program, design-weighted (exact split-cell weight): census; random; all (%)",
         f"{100 * hs_h:.2f}; {100 * hs_r:.2f}; {100 * hs_all:.2f}"],
        ["the same with the share by pairs applied to the split-cell weight (approximate form)", f"{100 * ap_h:.2f}; {100 * ap_r:.2f}; {100 * ap_all:.2f}"],
        ["the same with pairs of cell and test as the weight, design-weighted", f"{100 * hp_h:.2f}; {100 * hp_r:.2f}; {100 * hp_all:.2f}"],
        ["cells of the 80 tests with the error type of the classified program, pooled without design weights (pairs)", f"{100 * pooled80_pairs:.2f}%"],
        ["cells of the 80 tests with the most frequent error type of their test (pairs)", f"{100 * modal80_pairs:.2f}%"],
        ["tests of 80 with more than one failing program; of these, all programs with one error type", f"{sum(1 for k in cls if hom[k]['programs'] > 1)}; "
         f"{sum(1 for k in cls if hom[k]['programs'] > 1 and hom[k]['types'] == 1)}"],
        ["tests of 80 in which all programs show the error type of the classified program", f"{sum(1 for k in cls if hom[k]['types'] == 1)}"],
        ["tests of 80 with more than one error type, by class", f"{len(multi_type)}: " + ", ".join(f"{c} {n_}" for c, n_ in sorted(Counter(cls[k]['class'] for k in multi_type).items()))],
        ["tests of 80 whose classified program is not in the most frequent error type", "; ".join(f"{k[0]} {k[1]}" for k in cls if not hom[k]["ex_modal"]) or "none"],
        ["class C if the weight with another error type all belonged to C; A, B, C (%)", ", ".join(f"{100 * v:.2f}" for v in b_c[:3])],
        ["class C if that weight in class C tests were a stated rule (%)", f"{100 * b_minc[2]:.2f}"],
        ["difference of the two grades, all tasks; v1; v2 (points)", f"{drops['all']:.4f}; {drops['v1']:.4f}; {drops['v2']:.4f}"],
        ["split, all tasks: stated rule; beyond the description (points)", f"{dall * ab:.3f}; {dall * point[2]:.3f}"],
        ["split, sampling interval: stated rule; beyond the description (points)", f"{dall * ci['AB'][0]:.3f} to {dall * ci['AB'][1]:.3f}; {dall * ci['C'][0]:.3f} to {dall * ci['C'][1]:.3f}"],
        ["split, beyond the description under the classification bounds (points): doubts; error type", f"{dall * e_min[2]:.3f} to {dall * e_max[2]:.3f}; "
         f"{dall * b_minc[2]:.3f} to {dall * b_c[2]:.3f}"],
        ["split, v2 tasks: shares A or B and C with 95% interval; points", f"{100 * (per_set['v2']['point'][0] + per_set['v2']['point'][1]):.2f} "
         f"({100 * per_set['v2']['ci_ab'][0]:.2f} to {100 * per_set['v2']['ci_ab'][1]:.2f}) and {100 * per_set['v2']['point'][2]:.2f} "
         f"({100 * per_set['v2']['ci']['C'][0]:.2f} to {100 * per_set['v2']['ci']['C'][1]:.2f}); "
         f"{drops['v2'] * (per_set['v2']['point'][0] + per_set['v2']['point'][1]):.3f} and {drops['v2'] * per_set['v2']['point'][2]:.3f}"],
    ]

    e, c4 = "correctness_c4_estimates.csv", 4
    for name, i, key in (("first class, stated rule that no hidden test checks (A)", 0, "A"), ("second class, stated rule that a hidden test checks in a weaker form (B)", 1, "B"),
                         ("third class, public test beyond the description (C)", 2, "C")):
        num(c4, f"share of the covered cells, {name}, with 95% interval", f"{rnd(100 * point[i], 1)} ({rnd(100 * ci[key][0], 1)} to {rnd(100 * ci[key][1], 1)})",
            f"{100 * point[i]:.3f} ({100 * ci[key][0]:.3f} to {100 * ci[key][1]:.3f})", e, f"row {key}: share_pct, ci95_low, ci95_high",
            f"replaces {('77.3 (68.1 to 84.5)', '13.2', '9.5 (4.9 to 15.6)')[i]}")
    num(c4, "first or second class (a stated rule is broken), with 95% interval", f"{rnd(100 * ab, 1)} ({rnd(100 * ci['AB'][0], 1)} to {rnd(100 * ci['AB'][1], 1)})",
        f"{100 * ab:.3f} ({100 * ci['AB'][0]:.3f} to {100 * ci['AB'][1]:.3f})", e, "row A or B")
    num(c4, "draws, unit and seed of the interval", f"{NB:,} draws of the {G} sampled tasks", f"seed {FB5_SEED} + {OFF_BOOT}", e, "draws, sampled_tasks, seed")
    num(c4, "check by linearization with t(45): A; B; C", "; ".join(f"{rnd(100 * lin[c]['lo'], 1)} to {rnd(100 * lin[c]['hi'], 1)}" for c in "ABC"),
        "; ".join(f"{100 * lin[c]['lo']:.3f} to {100 * lin[c]['hi']:.3f}" for c in "ABC"), e, "linearization_t45_low and _high", "stored as a check, not for print")
    num(c4, "census of the 30 tests alone: A, B, C", ", ".join(rnd(100 * v, 1) for v in (H / Wh)[:3]), ", ".join(f"{100 * v:.3f}" for v in (H / Wh)[:3]),
        "correctness_c4_strata.csv", "row 1: A_pct, B_pct, C_pct", f"{rnd(100 * Wh / W, 1)}% of the weight")
    num(c4, "random stratum alone: A, B, C", ", ".join(rnd(100 * v, 1) for v in r_point[:3]), ", ".join(f"{100 * v:.3f}" for v in r_point[:3]),
        "correctness_c4_strata.csv", "row 2: A_pct, B_pct, C_pct",
        "intervals: " + "; ".join(f"{rnd(100 * cir[c][0], 1)} to {rnd(100 * cir[c][1], 1)}" for c in "ABC"))
    num(c4, "simulated chance of selection of a test (groups of tests by the number of tests of their task); simple random sampling",
        f"{rnd(min(pi_m.values()), 3)} to {rnd(max(pi_m.values()), 3)}; {rnd(n / N, 3)}", f"{min(pi_m.values()):.5f} to {max(pi_m.values()):.5f}; {n / N:.5f}",
        "correctness_c4_inclusion.csv", "inclusion_probability_mean", f"{N_SIM:,} simulated draws, seed {FB5_SEED} + {OFF_SIM}")
    num(c4, "weight that shows the error type of the classified program, design-weighted", f"{rnd(100 * hs_all, 1)}%",
        f"{100 * hs_all:.3f} (census {100 * hs_h:.3f}, random stratum {100 * hs_r:.3f})", "correctness_c4_summary.csv",
        "row 'weight with the error type of the classified program, design-weighted (exact split-cell weight)'",
        f"approximate form {100 * ap_all:.2f}; pooled over the 80 tests by pairs {100 * pooled80_pairs:.2f}")
    num(c4, "tests of 80 in which all programs show the error type of the classified program", str(sum(1 for k in cls if hom[k]["types"] == 1)), "",
        "correctness_c4_homogeneity_tests.csv", "error_types = 1")
    num(c4, "tests with a recorded doubt; third class when the doubts are resolved to make it smallest and largest",
        f"{len(doubt)}; {rnd(100 * e_min[2], 1)} and {rnd(100 * e_max[2], 1)}", f"{100 * e_min[2]:.3f} and {100 * e_max[2]:.3f}",
        "correctness_c4_bounds.csv", "rows 3 and 4, C_pct")
    num(c4, "third class if all weight with another error type belonged to it", rnd(100 * b_c[2], 1), f"{100 * b_c[2]:.3f}",
        "correctness_c4_bounds.csv", "row 6, C_pct", f"lower counterpart {100 * b_minc[2]:.2f} (row 8)")
    num(c4, "class C tests in the sample (census, random stratum); tasks", f"{ch['C']} and {cr['C']}; {len({k[0] for k in c_tests})}", "", "correctness_c4_strata.csv", "tests_C",
        "all on v2 tasks in the sample")
    s3 = "correctness_c3_split.csv"
    num(3, "difference between the two grades, panel, both prompts (points)", rnd(dall, 2), f"{dall:.4f}", "reports/r3_fb3/protocol_c7_groups.csv",
        "row 'Panel, both prompts': 100 * pass_hidden_fail_public / cells")
    num(3, "part attributed to a broken stated rule (points)", f"about {rnd(dall * ab, 1)}", f"{dall * ab:.4f}", s3, "row 1, stated_rule_points",
        f"sampling interval {dall * ci['AB'][0]:.2f} to {dall * ci['AB'][1]:.2f}")
    num(3, "part attributed to public tests beyond the description (points)", f"about {rnd(dall * point[2], 1)}", f"{dall * point[2]:.4f}", s3,
        "row 1, beyond_description_points", f"sampling interval {dall * ci['C'][0]:.2f} to {dall * ci['C'][1]:.2f}")
    num(3, "the second part under the classification bounds (points): recorded doubts; error type",
        f"{rnd(dall * e_min[2], 2)} to {rnd(dall * e_max[2], 2)}; up to {rnd(dall * b_c[2], 2)}", f"{dall * e_min[2]:.4f} to {dall * e_max[2]:.4f}; {dall * b_c[2]:.4f}",
        s3, "rows 4 to 7, beyond_description_points")
    v2p = per_set["v2"]
    num(3, "v2 tasks: difference; the two parts (points)", f"{rnd(drops['v2'], 2)}; about {rnd(drops['v2'] * (v2p['point'][0] + v2p['point'][1]), 1)} and "
        f"{rnd(drops['v2'] * v2p['point'][2], 1)}", f"{drops['v2']:.4f}; {drops['v2'] * (v2p['point'][0] + v2p['point'][1]):.4f} and {drops['v2'] * v2p['point'][2]:.4f}",
        s3, "rows of the v2 tasks", f"shares within v2: {100 * (v2p['point'][0] + v2p['point'][1]):.1f} and {100 * v2p['point'][2]:.1f} "
        f"({100 * v2p['ci']['C'][0]:.1f} to {100 * v2p['ci']['C'][1]:.1f})")
    num(3, "covered cells that fail more than one repeated test (split over them)", f"{multi:,} of {covered:,}", "", "correctness_c4_summary.csv", "row 5")

    for c in checks:
        print(" | ".join(str(v) for v in c))
    for r in prov:
        assert r[4] == 1, f"line pointer is stale: {r[0]}"
    if args.no_write:
        for r in summ:
            print(r[0], "::", r[1])
        for r in alt_rows + bound_rows:
            print(r)
        return
    write_csv("correctness_c4_estimates.csv", est_head, est_rows)
    write_csv("correctness_c4_strata.csv", strata_head, strata_rows)
    write_csv("correctness_c4_estimators_compared.csv", ["estimator", "A_pct", "B_pct", "C_pct", "A_or_B_pct", "sum_pct", "note"], alt_rows)
    write_csv("correctness_c4_bounds.csv", bound_head, bound_rows)
    write_csv("correctness_c4_homogeneity_tests.csv", hom_head, hom_rows)
    write_csv("correctness_c4_inclusion.csv", ["tests_of_the_task_outside_the_census", "tests", "tasks", "inclusion_probability_mean",
                                               "monte_carlo_se", "lowest_single_test", "highest_single_test", "inclusion_probability_of_the_task"], incl_rows)
    write_csv("correctness_c4_provenance.csv", ["what", "file", "lines", "content", "line_checked_by_the_script"], prov)
    write_csv("correctness_c4_summary.csv", ["quantity", "value"], summ)
    write_csv("correctness_c3_split.csv", split_head, split_rows)
    write_csv("correctness_checks_c3_c4.csv", ["what", "stored_or_printed", "computed", "equal"], checks)
    write_csv(NUM_PARTS[1], NUM_HEAD, numbers)
    write_numbers()
    print(f"wrote reports/r3_fb5/correctness_c4_*.csv, correctness_c3_split.csv, NUMBERS_correctness.md; "
          f"checks not equal: {sum(1 for c in checks if c[3] != 'yes')}")


if __name__ == "__main__":
    main()
