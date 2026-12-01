#!/usr/bin/env python3
"""Failing public tests: the sampling design in exact terms, the estimate with weights 1/pi, and intervals
that repeat the draw rule. Added later.

Run from the worktree root:  .venv/bin/python scripts/ext/fb6_pubfail_design.py [--no-write]

Sample (fb3_pubfail.py, unchanged). Of the 439 failing public tests, the 30 with the most cells were all
classified (certainty stratum, a census). The other 409 tests were sorted, shuffled once, and read in that
order. A test was skipped when two tests of its task were already taken, and the reading stopped at 50.

What this script computes
    1  the frame, the strata and a replay of the draw
    2  the exact first-order inclusion probability pi of every test of the random stratum
    3  the exact second-order inclusion probabilities pi_ij
    4  a simulation of the draw rule (vectorized) as a check of 2 and 3
    5  a literal replay of the loop of draw_sample with random.Random shuffles as a second check
    6  the shares of the classes with weights 1/pi (Hajek ratio scaled to the known cell total of the
       random stratum, census with weight one), beside the estimate with one common weight, the
       Horvitz-Thompson total, the bounds for classification doubt and for the error type, the share of
       the cell weight with the error type of the classified program, and the split of the difference
       between the two grades
    7  the task bootstrap of the earlier estimate with weights 1/pi (comparison), and its Monte Carlo error
    8  the main intervals: the draw rule repeated on pseudo-populations that keep the tasks, the known
       cell weights of all 409 tests and the classes of the 50 sampled tests
    9  stress cases for the classes of the 359 tests outside the sample, each also under simple random
       sampling of 50 tests, which gives the design effect of the limit of two tests per task
   10  the Sen-Yates-Grundy variance of the linearized ratio with the exact pi_ij (cross-check)
   11  the main interval under the two extreme resolutions of the recorded classification doubts
   12  the coverage of each kind of interval when the real draw rule is repeated on pseudo-populations

The script reads reports/r3_fb3/pubfail_runs.csv, pubfail_classes.csv, fb3_pubfail_sample.csv,
fb3_pubfail_messages.csv, protocol_c7_groups.csv, the stored grades, and the stored estimate of the
earlier round in reports/r3_fb5/ (for comparison only). It runs no program and calls no model. It writes
only below reports/r3_fb6/. Specification: reports/r3_fb6/SPEC_pubfail_design.md. These analyses were
specified after the results of the study were known.
Seeds are fixed, so a second run on the same platform gives the same files.
"""
from __future__ import annotations

import argparse
import csv
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from ext.fb3_pubfail import MAX_PER_TASK, N_HEAVY, N_RANDOM, SAMPLE_CSV, draw_sample, load_classes, need_inputs, step1  # noqa: E402
from ext.fb3_pubfail_common import CLASSES_CSV, ROOT, SEED, task_key  # noqa: E402
from ext.fb6_inputs import need  # noqa: E402
from fb5_correctness import rnd  # noqa: E402
from fb5_pubfail_estimate import etype  # noqa: E402

FB3 = ROOT / "reports" / "r3_fb3"
FB5 = ROOT / "reports" / "r3_fb5"
OUT = ROOT / "reports" / "r3_fb6"

FB6_SEED = 6170931            # base seed of this script; every use adds a stated offset
SEED_S1 = 5170972             # seed of the task bootstrap of the earlier round (5170931 + 41), kept on purpose
GL_NODES = 260                # Gauss-Legendre nodes; the integrands are polynomials of degree at most 408
N_SIM = 2_000_000             # simulated repetitions of the draw rule
N_LIT = 200_000               # literal replays of the loop of draw_sample
NB = 20_000                   # draws of the task bootstrap
N_S1_RUNS = 100               # further runs of the task bootstrap for its Monte Carlo error
M_MAIN, R_MAIN = 2000, 20_000  # pseudo-populations and repetitions of the main interval
M_STRESS, R_STRESS = 200, 100_000
M_DOUBT, R_DOUBT = 500, 20_000
N_BATCH = 20                  # batches of pseudo-populations for the Monte Carlo error of a limit
COV_POPS, COV_SAMPLES = 20, 100           # 2,000 simulated samples per case
COV_INNER_POPS, COV_INNER_REPS, COV_BOOT = 10, 4000, 2000
CHUNK = 20_000                # inclusion patterns held as float64 at one time
LEVEL = 0.95
OFF_SIM, OFF_LIT, OFF_S1_MC, OFF_MAIN_RULE, OFF_MAIN_CLASS, OFF_STRESS_RULE = 1, 2, 3, 4, 5, 6
OFF_STRESS = {"P2": 7, "P3": 8, "P4": 9, "P5": 10}
OFF_DOUBT = {"smallest": 11, "largest": 12}
OFF_COVER = {"P1": 13, "P2": 14, "P3": 15, "P4": 16}

CL = ["A", "B", "C", "D"]
Q = ["A", "B", "C", "A or B"]
KIND = {
    "P1": "known cell weights; each test outside the sample gets a class at random with the estimated shares of the random stratum",
    "P2": "each test outside the sample gets the cell weight and the class of a sampled test",
    "P3": "known cell weights; each test outside the sample gets the class of a sampled test (hot deck)",
    "P4": "known cell weights; each test outside the sample gets the class of one of the five sampled tests nearest in cell weight",
    "P5": "known cell weights; one class per task",
}
# values of the manuscript that must keep their printed digits; a change here ends the run with code 1
MUST_NOT_CHANGE = ("share_A", "share_B", "share_C", "share_AB", "split_rule_points", "split_beyond_points", "doubt_smallest",
                   "doubt_largest", "error_type_all_C", "same_error_type", "pi_low", "pi_high")


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def f3(v: float) -> str:
    return f"{100 * v:.3f}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-write", action="store_true", help="compute and print, write nothing")
    args = ap.parse_args()
    t_start = time.time()
    checks: list[list] = []

    def check(what, expected, computed, ok):
        checks.append([what, expected, computed, "yes" if ok else "NO"])

    def lap(msg):
        print(f"[{time.time() - t_start:6.1f}s] {msg}", flush=True)

    # ================================================================ 1. frame, strata, replay of the draw
    need_inputs("fb6_pubfail_design.py")
    need("fb6_pubfail_design.py", tracked=[CLASSES_CSV, SAMPLE_CSV, FB3 / "fb3_pubfail_messages.csv", FB3 / "protocol_c7_groups.csv", FB5 / "correctness_c4_estimates.csv",
                                           FB5 / "correctness_c4_bounds.csv", FB5 / "correctness_c4_summary.csv", FB5 / "correctness_c4_inclusion.csv",
                                           FB5 / "correctness_c3_split.csv"])
    S = step1()
    per_test, frame, tset, progs, rep_tests = S["per_test"], S["frame"], S["tset"], S["progs"], S["rep_tests"]
    rows = load_classes(S)                                   # checks the class file against the redrawn sample
    cls = {(r["task"], r["test"]): r for r in rows}
    smp = draw_sample(S)
    stored = read_csv(SAMPLE_CSV)
    check("the redrawn sample equals fb3_pubfail_sample.csv (task, test, stratum, in order)", len(stored), len(smp),
          [(r["task"], r["test"], r["stratum"]) for r in smp] == [(r["task"], r["test"], r["stratum"]) for r in stored])
    heavy = [(r["task"], r["test"]) for r in smp if r["stratum"] == "heavy"]
    rnd_k = [(r["task"], r["test"]) for r in smp if r["stratum"] == "random"]
    assert heavy == frame[:N_HEAVY] and len(rnd_k) == N_RANDOM
    rest = sorted(frame[N_HEAVY:], key=lambda k: (task_key(k[0]), k[1]))
    N, n = len(rest), len(rnd_k)
    xd = {k: per_test[k]["share"] for k in frame}
    xpd = {k: float(per_test[k]["c_all"]) for k in frame}
    tasks = sorted({k[0] for k in rest}, key=task_key)
    tix = {t: i for i, t in enumerate(tasks)}
    T = len(tasks)
    task_of = np.array([tix[k[0]] for k in rest])
    m_task = np.bincount(task_of, minlength=T)
    m_of = m_task[task_of]
    sizes = dict(sorted(Counter(m_task.tolist()).items()))
    x = np.array([xd[k] for k in rest])
    ridx = {k: i for i, k in enumerate(rest)}
    si = np.array(sorted(ridx[k] for k in rnd_k))            # sampled tests, in the order of `rest`
    s_keys = [rest[i] for i in si]
    uns = np.setdiff1d(np.arange(N), si)
    Wh, Wr = float(sum(xd[k] for k in heavy)), float(x.sum())
    W = Wh + Wr
    # replay of the loop, with the positions read and the tests skipped
    sh = list(rest)
    random.Random(SEED).shuffle(sh)
    taken: Counter = Counter()
    got, skipped_real, read_real = [], 0, 0
    for k in sh:
        if len(got) == N_RANDOM:
            break
        read_real += 1
        if taken[k[0]] >= MAX_PER_TASK:
            skipped_real += 1
            continue
        taken[k[0]] += 1
        got.append(k)
    s_tasks = sorted({k[0] for k in rnd_k}, key=task_key)
    G = len(s_tasks)
    per_task_n = Counter(k[0] for k in rnd_k)
    check("replay of the loop gives the stored random sample", "50 tests", f"{len(got)} tests", got == rnd_k)
    check("positions of the shuffled list read; tests skipped by the limit", "51; 1", f"{read_real}; {skipped_real}", (read_real, skipped_real) == (51, 1))
    check("tasks of the random sample; with one and with two sampled tests", "46; 42; 4",
          f"{G}; {sum(1 for v in per_task_n.values() if v == 1)}; {sum(1 for v in per_task_n.values() if v == 2)}",
          (G, sum(1 for v in per_task_n.values() if v == 1), sum(1 for v in per_task_n.values() if v == 2)) == (46, 42, 4))
    check("tests in the frame; tasks; tests and tasks of the random stratum; tasks of the census", "439; 216; 409; 207; 23",
          f"{len(frame)}; {len({k[0] for k in frame})}; {N}; {T}; {len({k[0] for k in heavy})}",
          (len(frame), len({k[0] for k in frame}), N, T, len({k[0] for k in heavy})) == (439, 216, 409, 207, 23))
    check("covered cells W; weight of the census; weight of the random stratum", "2698.0; 937.633; 1760.367", f"{W:.1f}; {Wh:.3f}; {Wr:.3f}",
          (f"{W:.1f}", f"{Wh:.3f}", f"{Wr:.3f}") == ("2698.0", "937.633", "1760.367"))
    check("tasks of the random stratum by their number of tests", "1: 89, 2: 60, 3: 40, 4: 13, 5: 3, 6: 1, 7: 1", ", ".join(f"{a}: {c}" for a, c in sizes.items()),
          sizes == {1: 89, 2: 60, 3: 40, 4: 13, 5: 3, 6: 1, 7: 1})
    n_elig = int(np.minimum(m_task, MAX_PER_TASK).sum())
    check("tests that can be taken in any order of the list (first two of each task)", "325", n_elig, n_elig == 325)
    lap("frame and replay done")

    # ================================================================ 2. exact first-order inclusion probabilities
    gx, gw = np.polynomial.legendre.leggauss(GL_NODES)
    U, GW = (gx + 1) / 2, gw / 2

    def three(m: int, u: float) -> np.ndarray:
        """Distribution of min(Bin(m, u), 2): tests of a task with m tests taken before time u."""
        p0 = (1 - u) ** m
        p1 = m * u * (1 - u) ** (m - 1)
        return np.array([p0, p1, 1 - p0 - p1]) if m >= 2 else np.array([p0, 1 - p0, 0.0])

    def dist_s(u: float, remove: tuple = ()) -> np.ndarray:
        """Distribution, cut at 51, of the number of tests taken before time u over all tasks but those in `remove` (sizes)."""
        cnt = dict(sizes)
        for a in remove:
            cnt[a] -= 1
        d = np.zeros(52)
        d[0] = 1.0
        for m, c in cnt.items():
            t3 = three(m, u)
            for _ in range(c):
                d = np.convolve(d, t3)[:52]
        return d

    cdf1 = {a: np.array([np.cumsum(dist_s(u, (a,))) for u in U]) for a in sizes}     # [node, s] = P(S <= s) without one task of size a
    pi_m = {}
    for a in sizes:
        f = (1 - U) ** (a - 1) * cdf1[a][:, n - 1]
        if a >= 2:
            f = f + (a - 1) * U * (1 - U) ** (a - 2) * cdf1[a][:, n - 2]
        pi_m[a] = float(np.sum(GW * f))
    pi = np.array([pi_m[a] for a in m_of])
    check("the 409 exact inclusion probabilities sum to the sample size 50 (within 1e-9)", "50", f"{pi.sum():.12f}", abs(pi.sum() - n) < 1e-9)
    srs1 = n / N
    lap("exact pi done")

    # ================================================================ 3. exact second-order inclusion probabilities
    pij_same = {a: float(2 * np.sum(GW * U * (1 - U) ** (a - 2) * cdf1[a][:, n - 2])) for a in sizes if a >= 2}
    hx, hw = np.polynomial.legendre.leggauss(8)

    def k_le1_int(a: int, v: float) -> float:
        """Integral over u in (0, v) of P(at most one other test of a task with a tests lies before u). Exact with 8 nodes."""
        u = (hx + 1) / 2 * v
        w = hw / 2 * v
        f = (1 - u) ** (a - 1)
        if a >= 2:
            f = f + (a - 1) * u * (1 - u) ** (a - 2)
        return float(np.sum(w * f))

    pij_diff: dict[tuple[int, int], float] = {}
    for a in sizes:
        for b in sizes:
            if b < a or (a == b and sizes[a] < 2):
                continue
            cdf2 = np.array([np.cumsum(dist_s(u, (a, b))) for u in U])

            def half(a_: int, b_: int) -> float:
                """Test i of a task with a_ tests at time u, before test j of a task with b_ tests at time v."""
                tot = 0.0
                for q, v in enumerate(U):
                    pc0 = (1 - v) ** (b_ - 1)                                  # no other test of the task of j before v
                    pc1 = (b_ - 1) * v * (1 - v) ** (b_ - 2) if b_ >= 2 else 0.0   # one other test of the task of j before v
                    k0 = (1 - v) ** (a_ - 1) * v                               # integral over u of P(no other test of the task of i before v)
                    k1 = k_le1_int(a_, v) - k0                                 # at least one before v, at most one before u
                    tot += GW[q] * (pc0 * (k0 * cdf2[q, n - 2] + k1 * cdf2[q, n - 3]) + pc1 * (k0 * cdf2[q, n - 3] + k1 * cdf2[q, n - 4]))
                return tot
            pij_diff[(a, b)] = pij_diff[(b, a)] = half(a, b) + half(b, a)
    same_task = task_of[:, None] == task_of[None, :]
    PIJ = np.empty((N, N))
    for a in sizes:
        for b in sizes:
            if (a, b) in pij_diff:
                PIJ[np.ix_(m_of == a, m_of == b)] = pij_diff[(a, b)]
    for a, v in pij_same.items():
        blk = (m_of[:, None] == a) & same_task
        PIJ[blk] = v
    PIJ[np.arange(N), np.arange(N)] = pi
    off = ~np.eye(N, dtype=bool)
    row_sum = (PIJ * off).sum(axis=1)
    max_row_err = float(np.abs(row_sum - (n - 1) * pi).max())
    check("row sums of pi_ij equal 49 pi_i for all 409 tests (within 1e-8)", "0", f"{max_row_err:.2e}", max_row_err < 1e-8)
    gap = np.outer(pi, pi) - PIJ
    min_gap = float(gap[off].min())
    check("pi_i pi_j - pi_ij is positive for all pairs of tests", "> 0", f"{min_gap:.6e}", min_gap > 0)
    check("the pi_ij of all ordered pairs sum to 50 * 49", "2450", f"{(PIJ * off).sum():.9f}", abs((PIJ * off).sum() - n * (n - 1)) < 1e-7)
    srs2 = n * (n - 1) / (N * (N - 1))
    lap("exact pi_ij done")

    # ================================================================ 4. simulation of the draw rule (vectorized)
    pad = np.full((T, int(m_task.max())), N, dtype=np.int64)
    fill = np.zeros(T, dtype=int)
    for j, t in enumerate(task_of):
        pad[t, fill[t]] = j
        fill[t] += 1

    def draw_rule(rng: np.random.Generator, reps: int, with_skips: bool = False):
        """Each test gets a uniform key. A test can be taken if it is among the two smallest keys of its task. The sample
        is the 50 tests with the smallest keys among those. This is the loop of draw_sample in another form."""
        k = rng.random((reps, N))
        kp = np.concatenate([k, np.full((reps, 1), np.inf)], axis=1)
        tk = np.sort(kp[:, pad], axis=2)
        thr = np.where(m_task[None, :] >= 2, tk[:, :, 1], tk[:, :, 0])
        elig = k <= thr[:, task_of]
        ke = np.where(elig, k, np.inf)
        cut = np.partition(ke, n - 1, axis=1)[:, n - 1]
        inc = ke <= cut[:, None]
        if with_skips:
            return inc, ((~elig) & (k < cut[:, None])).sum(axis=1)
        return inc

    def draw_srs(rng: np.random.Generator, reps: int) -> np.ndarray:
        k = rng.random((reps, N))
        cut = np.partition(k, n - 1, axis=1)[:, n - 1]
        return k <= cut[:, None]

    rng = np.random.default_rng(FB6_SEED + OFF_SIM)
    cnt = np.zeros(N)
    cnt2 = np.zeros((N, N))
    skip_sim: Counter = Counter()
    ntask_sim: Counter = Counter()
    for _ in range(N_SIM // CHUNK):
        inc, sk = draw_rule(rng, CHUNK, with_skips=True)
        assert (inc.sum(axis=1) == n).all()
        cnt += inc.sum(axis=0)
        a32 = inc.astype(np.float32)
        cnt2 += a32.T @ a32
        for v, c in zip(*np.unique(sk, return_counts=True)):
            skip_sim[int(v)] += int(c)
        ie = np.concatenate([inc, np.zeros((CHUNK, 1), dtype=bool)], axis=1)
        nt = ie[:, pad].any(axis=2).sum(axis=1)
        for v, c in zip(*np.unique(nt, return_counts=True)):
            ntask_sim[int(v)] += int(c)
    ps = cnt / N_SIM
    z1 = (ps - pi) / np.sqrt(pi * (1 - pi) / N_SIM)
    chi1 = float((z1 ** 2).sum())
    check("simulated against exact pi, single tests: largest |z| below 4.5", "< 4.5", f"{np.abs(z1).max():.2f}", float(np.abs(z1).max()) < 4.5)
    check("simulated against exact pi, single tests: chi-square on 409 within 409 +- 4 sd (sd 28.6)", "295 to 523", f"{chi1:.1f}", 295 < chi1 < 523)
    p2 = cnt2 / N_SIM
    iu = np.triu_indices(N, 1)
    z2 = (p2[iu] - PIJ[iu]) / np.sqrt(PIJ[iu] * (1 - PIJ[iu]) / N_SIM)
    check("simulated against exact pi_ij, all 83,436 pairs: largest |z| below 5.5", "< 5.5", f"{np.abs(z2).max():.2f}", float(np.abs(z2).max()) < 5.5)
    check("simulated against exact pi_ij, all pairs: mean z within +-0.05", "0", f"{z2.mean():+.4f}", abs(float(z2.mean())) < 0.05)
    ss = np.ix_(si, si)
    iu50 = np.triu_indices(n, 1)
    z2s = ((p2[ss])[iu50] - (PIJ[ss])[iu50]) / np.sqrt((PIJ[ss])[iu50] * (1 - (PIJ[ss])[iu50]) / N_SIM)
    cap_acts = 1 - skip_sim[0] / N_SIM
    lap("simulation of the draw rule done")

    # ================================================================ 5. literal replay of the loop of draw_sample
    prng = random.Random(FB6_SEED + OFF_LIT)
    task_l = task_of.tolist()
    base = list(range(N))
    cnt_lit = [0] * N
    skip_lit: Counter = Counter()
    ntask_lit: Counter = Counter()
    for _ in range(N_LIT):
        order = base[:]
        prng.shuffle(order)
        tk_: dict[int, int] = {}
        g_, s_ = 0, 0
        for j in order:
            if g_ == N_RANDOM:
                break
            t = task_l[j]
            c_ = tk_.get(t, 0)
            if c_ >= MAX_PER_TASK:
                s_ += 1
                continue
            tk_[t] = c_ + 1
            cnt_lit[j] += 1
            g_ += 1
        skip_lit[s_] += 1
        ntask_lit[len(tk_)] += 1
    pl = np.array(cnt_lit) / N_LIT
    incl_rows = []
    zmax_lit = 0.0
    for a in sizes:
        sel = m_of == a
        k_ = int(sel.sum())
        se_s = np.sqrt(pi_m[a] * (1 - pi_m[a]) / (N_SIM * k_))
        se_l = np.sqrt(pi_m[a] * (1 - pi_m[a]) / (N_LIT * k_))
        zl = (pl[sel].mean() - pi_m[a]) / se_l
        zmax_lit = max(zmax_lit, abs(zl))
        incl_rows.append([a, k_, sizes[a], f"{pi_m[a]:.6f}", f"{1 / pi_m[a]:.6f}", f"{ps[sel].mean():.6f}", f"{se_s:.6f}", f"{(ps[sel].mean() - pi_m[a]) / se_s:+.2f}",
                          f"{pl[sel].mean():.6f}", f"{se_l:.6f}", f"{zl:+.2f}", int(sum(1 for i in si if m_of[i] == a))])
    check("literal replay against exact pi, groups of tests by the size of their task: largest |z| below 3.5", "< 3.5", f"{zmax_lit:.2f}", zmax_lit < 3.5)
    lap("literal replay done")

    # ================================================================ 6. point estimates
    H_keys = heavy
    base_map = {k: cls[k]["class"] for k in cls}
    alt = {k: (cls[k]["class_if_doubt_resolved_other_way"] or cls[k]["class"]) for k in cls}
    doubt = [k for k in cls if cls[k]["class_if_doubt_resolved_other_way"]]
    max_c = {k: ("C" if alt[k] == "C" else cls[k]["class"]) for k in cls}
    min_c = {k: (alt[k] if cls[k]["class"] == "C" and alt[k] in ("A", "B") else cls[k]["class"]) for k in cls}
    only_d = {k: (alt[k] if alt[k] == "D" else cls[k]["class"]) for k in cls}
    xs = x[si]
    pis = pi[si]
    w_one, w_pi, w_sim = np.ones(n), 1 / pis, 1 / ps[si]

    def parts(cm: dict):
        Hc = np.array([sum(xd[k] for k in H_keys if cm[k] == c) for c in CL])
        Y = np.array([[xd[k] * (cm[k] == c) for c in CL] for k in s_keys])
        return Hc, Y

    def hajek(Hc, Y, w):
        return (Hc + Wr * (Y * w[:, None]).sum(axis=0) / (xs * w).sum()) / W

    H4, Y4 = parts(base_map)
    est_one, est_pi, est_sim = hajek(H4, Y4, w_one), hajek(H4, Y4, w_pi), hajek(H4, Y4, w_sim)
    ht_total = float((xs / pis).sum())
    est_ht = (H4 + (Y4 / pis[:, None]).sum(axis=0)) / W
    r_one = Y4.sum(axis=0) / xs.sum()
    r_pi = (Y4 * w_pi[:, None]).sum(axis=0) / (xs * w_pi).sum()
    ch, cr = Counter(cls[k]["class"] for k in heavy), Counter(cls[k]["class"] for k in rnd_k)
    check("classes in the census (A, B, C) and in the random sample (A, B, C)", "25, 2, 3; 37, 10, 3",
          f"{ch['A']}, {ch['B']}, {ch['C']}; {cr['A']}, {cr['B']}, {cr['C']}", (ch["A"], ch["B"], ch["C"], cr["A"], cr["B"], cr["C"]) == (25, 2, 3, 37, 10, 3))
    old_est = {r["class"]: r for r in read_csv(FB5 / "correctness_c4_estimates.csv")}
    comp = [f3(est_one[0]), f3(est_one[1]), f3(est_one[2]), f3(est_one[0] + est_one[1])]
    check("estimate with one common weight equals reports/r3_fb5/correctness_c4_estimates.csv (A, B, C, A or B)",
          ", ".join(old_est[c]["share_pct"] for c in Q), ", ".join(comp), comp == [old_est[c]["share_pct"] for c in Q])
    d_max = float(np.abs(est_pi[:3] - est_one[:3]).max())

    def est_map(cm, w):
        Hc, Y = parts(cm)
        return hajek(Hc, Y, w)

    # other programs of the same test: weight with the error type of the classified program
    msg: dict[tuple[str, str], dict[str, tuple[int, str]]] = defaultdict(dict)
    for r in read_csv(FB3 / "fb3_pubfail_messages.csv"):
        k, h, run = (r["task"], r["test"]), r["hash"], int(r["run"])
        if h not in msg[k] or run < msg[k][h][0]:
            msg[k][h] = (run, r["first_line_of_message"])
    stored_ex = {(r["task"], r["test"]): r["example_program"] for r in stored}
    same_split: dict[tuple[str, str], float] = {}
    for k in heavy + rnd_k:
        task, test = k
        fail = sorted(h for (t, h) in progs if t == task and test in rep_tests[(t, h)])
        ex = sorted(fail, key=lambda h: (len(rep_tests[(task, h)]), h))[0]
        assert ex == stored_ex[k], k
        typ = {h: etype(msg[k][h][1]) for h in fail}
        w_split = {h: len(progs[(task, h)]) / len(rep_tests[(task, h)]) for h in fail}
        assert abs(sum(w_split.values()) - xd[k]) < 1e-6 and sum(len(progs[(task, h)]) for h in fail) == xpd[k]
        same_split[k] = sum(w_split[h] for h in fail if typ[h] == typ[ex])
    same_s = np.array([same_split[k] for k in s_keys])
    same_h = sum(same_split[k] for k in heavy)

    def same_share(w):
        return (same_h + Wr * (same_s * w).sum() / (xs * w).sum()) / W

    def moved(to: str, frm, w):
        """The weight of the programs with another error type than the classified program is moved to class `to`."""
        def split(k):
            v = np.zeros(len(CL))
            c = cls[k]["class"]
            mv = (xd[k] - same_split[k]) if (frm is None or c in frm) else 0.0
            v[CL.index(c)] += xd[k] - mv
            v[CL.index(to)] += mv
            return v
        Hc = sum(split(k) for k in heavy)
        Y = np.array([split(k) for k in s_keys])
        return hajek(Hc, Y, w)

    bound_cases = [
        ("as classified", lambda w: est_map(base_map, w)),
        ("every recorded doubt resolved the other way", lambda w: est_map(alt, w)),
        ("recorded doubts resolved so that class C is smallest", lambda w: est_map(min_c, w)),
        ("recorded doubts resolved so that class C is largest", lambda w: est_map(max_c, w)),
        ("recorded doubts with class D resolved as D", lambda w: est_map(only_d, w)),
        ("weight of programs with another error type than the classified program: all counted in C", lambda w: moved("C", None, w)),
        ("the same weight all counted in A", lambda w: moved("A", None, w)),
        ("the same weight in class C tests counted in A (class C smallest)", lambda w: moved("A", {"C"}, w)),
    ]
    bounds = {name: (fn(w_one), fn(w_pi)) for name, fn in bound_cases}
    old_b = {r["case"]: r for r in read_csv(FB5 / "correctness_c4_bounds.csv")}
    ok_b = all([f"{100 * bounds[nm][0][i]:.2f}" for i in range(4)] == [old_b[nm][f"{c}_pct"] for c in CL] for nm in bounds)
    check("bounds with one common weight equal reports/r3_fb5/correctness_c4_bounds.csv (rows 1 to 8)", "8 rows", f"{len(bounds)} rows", ok_b)
    e_min, e_max, b_c, b_minc = (bounds[bound_cases[i][0]][1] for i in (2, 3, 5, 7))
    e_min0, e_max0, b_c0 = (bounds[bound_cases[i][0]][0] for i in (2, 3, 5))
    hs_one, hs_pi = same_share(w_one), same_share(w_pi)
    old_sum = {r["quantity"]: r["value"] for r in read_csv(FB5 / "correctness_c4_summary.csv")}
    old_hs = [v for q, v in old_sum.items() if q.startswith("weight with the error type of the classified program, design-weighted (exact")][0].split("; ")[2]
    check("share of the weight with the error type of the classified program, one common weight, equals the stored value", old_hs, f"{100 * hs_one:.2f}",
          f"{100 * hs_one:.2f}" == old_hs)
    g7 = {r["scope"]: r for r in read_csv(FB3 / "protocol_c7_groups.csv")}
    dall = 100 * int(g7["Panel, both prompts"]["pass_hidden_fail_public"]) / int(g7["Panel, both prompts"]["cells"])
    check("difference between the two grades, panel, both prompts (points)", g7["Panel, both prompts"]["drop_pp"], f"{dall:.2f}", f"{dall:.2f}" == g7["Panel, both prompts"]["drop_pp"])
    lap("point estimates done")

    # codes of the classes for the resampling steps (0, 1, 2 = A, B, C; -1 = outside the sample)
    def codes(cm: dict) -> np.ndarray:
        c = np.full(N, -1, dtype=np.int8)
        for k in s_keys:
            assert cm[k] in ("A", "B", "C")
            c[ridx[k]] = CL.index(cm[k])
        return c

    def census3(cm: dict) -> np.ndarray:
        assert all(cm[k] in ("A", "B", "C") for k in heavy)
        return np.array([sum(xd[k] for k in heavy if cm[k] == c) for c in CL[:3]])

    c_obs = codes(base_map)
    H3 = census3(base_map)
    point3 = est_pi[:3]
    point = {"A": point3[0], "B": point3[1], "C": point3[2], "A or B": point3[0] + point3[1]}
    Rh = r_pi[:3] / r_pi[:3].sum()

    def logical(c_codes: np.ndarray, Hc: np.ndarray, xv: np.ndarray = x) -> tuple[dict, dict]:
        """Lowest and highest share that the classes of the sampled tests allow, the classification taken as given."""
        fl3 = (Hc + Wr * np.array([xv[c_codes == c].sum() for c in range(3)]) / xv.sum()) / W
        fl = {"A": fl3[0], "B": fl3[1], "C": fl3[2], "A or B": fl3[0] + fl3[1]}
        ce = {"A": 1 - fl3[1] - fl3[2], "B": 1 - fl3[0] - fl3[2], "C": 1 - fl3[0] - fl3[1], "A or B": 1 - fl3[2]}
        return fl, ce

    floor, ceil = logical(c_obs, H3)
    tq = float(stats.t.ppf(0.5 + LEVEL / 2, n - 1))
    PCT = [100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2]
    ivals: list[list] = []          # rows of pubfail_intervals.csv

    def irow(proc, kind, q, pt, se, lo_raw, hi_raw, fl, ce, mlo, mhi, pops, reps, seed, note="", mx=(None, None)):
        lo = min(max(lo_raw, fl), ce) if fl is not None else lo_raw
        hi = max(min(hi_raw, ce), fl) if ce is not None else hi_raw
        ivals.append([proc, kind, q, f3(pt), f3(se) if se is not None else "", f3(lo_raw), f3(hi_raw), f3(fl) if fl is not None else "", f3(ce) if ce is not None else "",
                      f3(lo), f3(hi), f3(mlo) if mlo is not None else "", f3(mhi) if mhi is not None else "", f3(mx[0]) if mx[0] is not None else "",
                      f3(mx[1]) if mx[1] is not None else "", pops, reps, seed, f"{100 * LEVEL:.0f}", note])
        return lo, hi

    # ================================================================ 7. task bootstrap of the earlier round (S1)
    gidx = np.array([s_tasks.index(k[0]) for k in s_keys])

    def task_sums(w):
        Yt = np.zeros((G, 3))
        Xt = np.zeros(G)
        for j in range(n):
            Yt[gidx[j]] += Y4[j, :3] * w[j]
            Xt[gidx[j]] += xs[j] * w[j]
        return Yt, Xt

    def boot_tasks(Yt, Xt, r_: np.random.Generator, draws: int = NB) -> np.ndarray:
        idx = r_.integers(0, G, size=(draws, G))
        b = (H3[None, :] + Wr * Yt[idx].sum(axis=1) / Xt[idx].sum(axis=1)[:, None]) / W
        return np.column_stack([b, b[:, 0] + b[:, 1]])

    def limits(b: np.ndarray) -> np.ndarray:
        return np.percentile(b, PCT, axis=0)                 # [2 x 4]

    bt_one = boot_tasks(*task_sums(w_one), np.random.default_rng(SEED_S1))
    l_one = limits(bt_one)
    comp = [f3(l_one[j, i]) for i in range(4) for j in (0, 1)]
    want = [old_est[c][col] for c in Q for col in ("ci95_low", "ci95_high")]
    check("task bootstrap with one common weight and the seed of the earlier round reproduces its eight limits", ", ".join(want), ", ".join(comp), comp == want)
    Yt_pi, Xt_pi = task_sums(w_pi)
    bt_pi = boot_tasks(Yt_pi, Xt_pi, np.random.default_rng(SEED_S1))
    l_pi = limits(bt_pi)
    no_c = float(np.mean(bt_pi[:, 2] <= H3[2] / W + 1e-12))
    rng = np.random.default_rng(FB6_SEED + OFF_S1_MC)
    runs_l, runs_all = [], []
    for _ in range(N_S1_RUNS):
        b = boot_tasks(Yt_pi, Xt_pi, rng)
        runs_l.append(limits(b))
        runs_all.append(b)
    runs_l = np.array(runs_l)                                # [runs, 2, 4]
    s1_mc = runs_l.std(axis=0, ddof=1)
    l_long = limits(np.concatenate(runs_all))
    del runs_all
    for i, q in enumerate(Q):
        irow("last round as printed: task bootstrap, one common weight", "percentile", q, (est_one[0] + est_one[1]) if i == 3 else est_one[i], bt_one[:, i].std(ddof=1),
             l_one[0, i], l_one[1, i], None, None, None, None, "", NB, SEED_S1, "reproduces reports/r3_fb5/correctness_c4_estimates.csv")
    s1 = {}
    for i, q in enumerate(Q):
        s1[q] = irow("S1: task bootstrap of the last round with weights 1/pi", "percentile", q, point[q], bt_pi[:, i].std(ddof=1), l_pi[0, i], l_pi[1, i], None, None,
                     s1_mc[0, i], s1_mc[1, i], "", NB, SEED_S1,
                     f"Monte Carlo error: sd of the limit over {N_S1_RUNS} further runs, seed {FB6_SEED} + {OFF_S1_MC}; logical floor {f3(floor[q])} not applied")
    for i, q in enumerate(Q):
        irow(f"S1 at {N_S1_RUNS * NB:,} draws", "percentile", q, point[q], None, l_long[0, i], l_long[1, i], None, None, None, None, "", N_S1_RUNS * NB, FB6_SEED + OFF_S1_MC,
             "the further runs pooled")
    lap("task bootstrap done")

    # ================================================================ 8. main interval: the draw rule repeated, known weights
    xw = x / pi

    def impute(kind: str, M: int, r_: np.random.Generator, c_s: np.ndarray = c_obs, p_cls: np.ndarray = Rh):
        """M pseudo-populations of the random stratum: cell weights X [M, N] and class codes C [M, N]."""
        X = np.tile(x, (M, 1))
        C = np.tile(c_s, (M, 1))
        pd_ = w_pi / w_pi.sum()
        if kind == "P1":
            C[:, uns] = r_.choice(3, size=(M, len(uns)), p=p_cls)
        elif kind == "P2":
            d = r_.choice(n, size=(M, len(uns)), p=pd_)
            X[:, uns] = xs[d]
            C[:, uns] = c_s[si][d]
        elif kind == "P3":
            d = r_.choice(n, size=(M, len(uns)), p=pd_)
            C[:, uns] = c_s[si][d]
        elif kind == "P4":
            order = np.argsort(np.abs(x[uns][:, None] - xs[None, :]), axis=1, kind="stable")[:, :5]
            d = order[np.arange(len(uns))[None, :], r_.integers(0, 5, size=(M, len(uns)))]
            C[:, uns] = c_s[si][d]
        elif kind == "P5":
            tc = r_.choice(3, size=(M, T), p=p_cls)
            for i in si:
                if i == si[task_of[si] == task_of[i]][0]:
                    tc[:, task_of[i]] = c_s[i]
            C[:, uns] = tc[:, task_of[uns]]
        else:
            raise ValueError(kind)
        return X, C

    def repeated_known(C: np.ndarray, INCf: np.ndarray, Hc: np.ndarray, pt3: np.ndarray, n_batch: int) -> dict:
        """Deviations of the estimate from the truth when the draw rule is repeated on pseudo-populations with the known
        cell weights. C [M, N] class codes, INCf [R, N] inclusion patterns. One class at a time, to hold one [R, M] array."""
        M = C.shape[0]
        den = INCf @ xw
        out = {}
        for qi, q in enumerate(Q):
            ind = ((C == 0) | (C == 1)) if qi == 3 else (C == qi)
            D = INCf @ (ind.T * xw[:, None])                 # [R, M] weighted sample totals of the class
            D /= den[:, None]
            D -= (ind * x[None, :]).sum(axis=1)[None, :] / Wr
            D *= Wr / W                                      # estimate minus truth, as a share of all covered cells
            lo, hi = np.percentile(D, PCT)
            mb, rb = M // n_batch, D.shape[0] // n_batch
            bl = np.array([np.percentile(D[:, b * mb:(b + 1) * mb], PCT) for b in range(n_batch)])
            # batches that share neither populations nor inclusion patterns: this error also holds the part that comes from the patterns
            bx = np.array([np.percentile(D[b * rb:(b + 1) * rb, b * mb:(b + 1) * mb], PCT) for b in range(n_batch)])
            pt = pt3[0] + pt3[1] if qi == 3 else pt3[qi]
            hc = Hc[0] + Hc[1] if qi == 3 else Hc[qi]
            out[q] = {"point": pt, "se": float(np.sqrt(D.var(axis=0, ddof=1).mean())), "bias": float(D.mean()), "lo_raw": pt + lo, "hi_raw": pt + hi,
                      "mc_lo": float(bl[:, 0].std(ddof=1) / np.sqrt(n_batch)), "mc_hi": float(bl[:, 1].std(ddof=1) / np.sqrt(n_batch)),
                      "mcx_lo": float(bx[:, 0].std(ddof=1) / np.sqrt(n_batch)), "mcx_hi": float(bx[:, 1].std(ddof=1) / np.sqrt(n_batch)),
                      "truth_mean": float((hc + (ind * x[None, :]).sum(axis=1)).mean() / W)}
            del D
        return out

    rng_rule = np.random.default_rng(FB6_SEED + OFF_MAIN_RULE)
    INC_main = draw_rule(rng_rule, R_MAIN).astype(np.float64)
    rng_cls = np.random.default_rng(FB6_SEED + OFF_MAIN_CLASS)
    _, C_main = impute("P1", M_MAIN, rng_cls)
    res_main = repeated_known(C_main, INC_main, H3, point3, N_BATCH)
    main = {}
    for q in Q:
        r = res_main[q]
        main[q] = irow("main: draw rule repeated, known cell weights of all 409 tests (P1)", "estimate plus the 2.5% and 97.5% points of the pooled deviations", q, r["point"],
                       r["se"], r["lo_raw"], r["hi_raw"], floor[q], ceil[q], r["mc_lo"], r["mc_hi"], M_MAIN, R_MAIN,
                       f"{FB6_SEED} + {OFF_MAIN_RULE} (rule), + {OFF_MAIN_CLASS} (classes)",
                       f"mean truth of the pseudo-populations {f3(r['truth_mean'])}; mean deviation {100 * r['bias']:+.3f}; Monte Carlo error from {N_BATCH} batches of "
                       f"{M_MAIN // N_BATCH} populations; the columns with_patterns use {N_BATCH} batches of {M_MAIN // N_BATCH} populations and {R_MAIN // N_BATCH} patterns each",
                       mx=(r["mcx_lo"], r["mcx_hi"]))
    mc_max = max(max(res_main[q]["mc_lo"], res_main[q]["mc_hi"]) for q in Q)
    mcx_max = max(max(res_main[q]["mcx_lo"], res_main[q]["mcx_hi"]) for q in Q)
    check("Monte Carlo standard error of every limit of the main interval at most 0.05 points (batches of populations, all patterns)", "<= 0.050", f"{100 * mc_max:.3f}",
          100 * mc_max <= 0.05)
    check("the same with batches that share neither populations nor patterns: at most 0.10 points", "<= 0.100", f"{100 * mcx_max:.3f}", 100 * mcx_max <= 0.10)
    lap("main interval done")

    # ================================================================ 9. stress cases S2 to S5, and simple random sampling (S6)
    rng = np.random.default_rng(FB6_SEED + OFF_STRESS_RULE)
    INC_s = np.concatenate([draw_rule(rng, CHUNK) for _ in range(R_STRESS // CHUNK)])        # bool [R, N]
    SRS_s = np.concatenate([draw_srs(rng, CHUNK) for _ in range(R_STRESS // CHUNK)])
    deff_rows, stress, stress_lim = [], {}, {}

    def stress_case(code: str, X: np.ndarray, C: np.ndarray) -> dict:
        M = X.shape[0]
        A = np.concatenate([(X * (C == c) / pi[None, :]).T for c in range(3)] + [(X / pi[None, :]).T], axis=1)     # [N, 4M]
        tr = np.stack([(X * (C == c)).sum(axis=1) for c in range(3)], axis=1) / X.sum(axis=1)[:, None]            # [M, 3]
        truth = (H3[None, :] + Wr * tr) / W
        D = np.empty((3, R_STRESS, M))
        s1_, s2_ = np.zeros((M, 3)), np.zeros((M, 3))
        for b in range(R_STRESS // CHUNK):
            sl = slice(b * CHUNK, (b + 1) * CHUNK)
            E = INC_s[sl].astype(np.float64) @ A
            Es = SRS_s[sl].astype(np.float64) @ A
            for c in range(3):
                D[c, sl] = Wr / W * (E[:, c * M:(c + 1) * M] / E[:, 3 * M:] - tr[None, :, c])
                ds = Wr / W * (Es[:, c * M:(c + 1) * M] / Es[:, 3 * M:] - tr[None, :, c])
                s1_[:, c] += ds.sum(axis=0)
                s2_[:, c] += (ds ** 2).sum(axis=0)
        var_rule = D.var(axis=1, ddof=1).mean(axis=1)                                      # [3]
        var_srs = ((s2_ - s1_ ** 2 / R_STRESS) / (R_STRESS - 1)).mean(axis=0)
        res = {"truth_mean": truth.mean(axis=0), "truth_sd": truth.std(axis=0, ddof=1), "bias": D.mean(axis=(1, 2)), "var_rule": var_rule, "var_srs": var_srs,
               "c_below_b": float(np.mean(D[2] + truth[None, :, 2] < D[1] + truth[None, :, 1])), "a_above_half": float(np.mean(D[0] + truth[None, :, 0] > 0.5)), "lim": {}}
        for qi, q in enumerate(Q):
            d = (D[0] + D[1]) if qi == 3 else D[qi]
            lo, hi = np.percentile(d, PCT)
            res["lim"][q] = (point[q] + lo, point[q] + hi, float(np.sqrt(d.var(axis=0, ddof=1).mean())))
        del D
        return res

    stress_in = {"P1": (np.tile(x, (M_STRESS, 1)), C_main[:M_STRESS])}
    for code in ("P2", "P3", "P4", "P5"):
        stress_in[code] = impute(code, M_STRESS, np.random.default_rng(FB6_SEED + OFF_STRESS[code]))
    s_name = {"P1": "P1 with the stress patterns (design effect only)", "P2": "S2", "P3": "S3", "P4": "S4", "P5": "S5"}
    for code in ("P1", "P2", "P3", "P4", "P5"):
        r = stress[code] = stress_case(code, *stress_in[code])
        seed_txt = (f"{FB6_SEED} + {OFF_STRESS_RULE} (rule), first {M_STRESS} populations of the main interval" if code == "P1"
                    else f"{FB6_SEED} + {OFF_STRESS_RULE} (rule), + {OFF_STRESS[code]} (populations)")
        for qi, q in enumerate(Q):
            lo_raw, hi_raw, se = r["lim"][q]
            stress_lim[(code, q)] = irow(f"{s_name[code]}: draw rule repeated, {KIND[code]}", "estimate plus the 2.5% and 97.5% points of the pooled deviations", q, point[q],
                                         se, lo_raw, hi_raw, floor[q], ceil[q], None, None, M_STRESS, R_STRESS, seed_txt,
                                         (f"mean truth {f3(r['truth_mean'][qi])}; mean deviation {100 * r['bias'][qi]:+.3f}" if qi < 3 else ""))
        for c in range(3):
            deff_rows.append([f"{code}: {KIND[code]}", "draw rule repeated against simple random sampling of 50 tests, same pseudo-populations, same estimator", CL[c],
                              f3(np.sqrt(r["var_rule"][c])), f3(np.sqrt(r["var_srs"][c])), f"{r['var_rule'][c] / r['var_srs'][c]:.4f}", M_STRESS, R_STRESS, seed_txt])
    del INC_s, SRS_s
    lap("stress cases done")

    # ================================================================ 10. Sen-Yates-Grundy and the linearization with the fpc
    def syg_se(Yv: np.ndarray, xv: np.ndarray, pv: np.ndarray, pij: np.ndarray):
        """Standard errors (as shares of W) of the Hajek ratio for the columns of Yv: Sen-Yates-Grundy with the exact pi_ij,
        and the linearization for simple random sampling with the finite population correction."""
        xh = (xv / pv).sum()
        R = (Yv / pv[:, None]).sum(axis=0) / xh
        zz = (Yv - R[None, :] * xv[:, None]) / pv[:, None]
        Dm = np.outer(pv, pv) / pij - 1.0
        np.fill_diagonal(Dm, 0.0)
        v = np.array([0.5 * np.sum(Dm * (zz[:, None, c] - zz[None, :, c]) ** 2) for c in range(Yv.shape[1])])
        R0 = Yv.sum(axis=0) / xv.sum()
        e0 = Yv - R0[None, :] * xv[:, None]
        se0 = (Wr / W) * np.sqrt(n / (n - 1) * (e0 ** 2).sum(axis=0)) / xv.sum()
        return (Wr / W) * np.sqrt(v) / xh, se0 * np.sqrt(1 - n / N), se0

    Yq = np.column_stack([Y4[:, 0], Y4[:, 1], Y4[:, 2], Y4[:, 0] + Y4[:, 1]])
    se_syg, se_fpc, se_nofpc = syg_se(Yq, xs, pis, PIJ[ss])
    for i, q in enumerate(Q):
        irow("S7: Sen-Yates-Grundy variance of the linearized ratio, exact pi_ij", "estimate plus or minus t(49) times the standard error", q, point[q], se_syg[i],
             point[q] - tq * se_syg[i], point[q] + tq * se_syg[i], floor[q], ceil[q], None, None, "", "", "none", "cross-check of the limit of two per task, not for print")
        irow("linearization for simple random sampling of 50 from 409 with the finite population correction", "estimate plus or minus t(49) times the standard error", q,
             point[q], se_fpc[i], point[q] - tq * se_fpc[i], point[q] + tq * se_fpc[i], floor[q], ceil[q], None, None, "", "", "none",
             f"weights 1/pi in the estimate, one common weight in the residuals; without the correction the standard error is {f3(se_nofpc[i])}")
    for c in range(3):
        deff_rows.append(["the sample itself", "Sen-Yates-Grundy with the exact pi_ij against the linearization for simple random sampling with the finite population correction", CL[c],
                          f3(se_syg[c]), f3(se_fpc[c]), f"{(se_syg[c] / se_fpc[c]) ** 2:.4f}", "", "", "none"])
    lap("design-based cross-check done")

    # ================================================================ 11. main interval under the two resolutions of the doubts (S8)
    doubt_res = {}
    for name, cm in (("smallest", min_c), ("largest", max_c)):
        c_d, H_d = codes(cm), census3(cm)
        pt_d = est_map(cm, w_pi)[:3]
        rr_ = np.array([(xs * (c_d[si] == c) * w_pi).sum() for c in range(3)]) / (xs * w_pi).sum()
        r_ = np.random.default_rng(FB6_SEED + OFF_DOUBT[name])
        inc_d = draw_rule(r_, R_DOUBT).astype(np.float64)
        _, C_d = impute("P1", M_DOUBT, r_, c_d, rr_ / rr_.sum())
        res = repeated_known(C_d, inc_d, H_d, pt_d, N_BATCH)
        fl_d, ce_d = logical(c_d, H_d)
        doubt_res[name] = {}
        for q in Q:
            r = res[q]
            lo, hi = irow(f"S8: main procedure, recorded doubts resolved so that the third class is {name}", "estimate plus the 2.5% and 97.5% points of the pooled deviations", q,
                          r["point"], r["se"], r["lo_raw"], r["hi_raw"], fl_d[q], ce_d[q], r["mc_lo"], r["mc_hi"], M_DOUBT, R_DOUBT,
                          f"{FB6_SEED} + {OFF_DOUBT[name]} (rule, then classes)", f"Monte Carlo error from {N_BATCH} batches of {M_DOUBT // N_BATCH} populations",
                          mx=(r["mcx_lo"], r["mcx_hi"]))
            doubt_res[name][q] = (r["point"], lo, hi, fl_d[q], r["lo_raw"], r["hi_raw"])
        del inc_d, C_d
    joint_lo, joint_hi = doubt_res["smallest"]["C"][1], doubt_res["largest"]["C"][2]
    lap("intervals under the recorded doubts done")

    # ================================================================ 12. coverage under the real draw rule (S9)
    cov_rows, cov = [], {}
    kinds_iv = ["main procedure (draw rule repeated, known cell weights), clipped to the logical range",
                "task bootstrap with weights 1/pi (kind of interval of the last round)",
                "Sen-Yates-Grundy with t(49), clipped to the logical range",
                "linearization with the finite population correction and t(49), clipped to the logical range"]
    ar = np.arange(N)
    for code in ("P1", "P2", "P3", "P4"):
        r_ = np.random.default_rng(FB6_SEED + OFF_COVER[code])
        Xp, Cp = impute(code, COV_POPS, r_)
        OUTER = draw_rule(r_, COV_POPS * COV_SAMPLES)
        INNER = draw_rule(r_, COV_INNER_REPS).astype(np.float64)
        below, above, width = np.zeros((4, 3)), np.zeros((4, 3)), np.zeros((4, 3))
        tot = no_c_s = 0
        for b in range(COV_POPS):
            xb, cb = Xp[b], Cp[b]
            xbs = xb.sum()
            truth = (H3 + Wr * np.array([(xb * (cb == c)).sum() for c in range(3)]) / xbs) / W
            xbw = xb / pi
            for r in range(COV_SAMPLES):
                s = np.flatnonzero(OUTER[b * COV_SAMPLES + r])
                pv, xv = pi[s], xb[s]
                Yv = np.stack([xv * (cb[s] == c) for c in range(3)], axis=1)
                R = (Yv / pv[:, None]).sum(axis=0) / (xv / pv).sum()
                est = (H3 + Wr * R) / W
                no_c_s += R[2] == 0
                fl = (H3 + Wr * Yv.sum(axis=0) / xbs) / W
                ce = 1 - (fl.sum() - fl)
                # (1) the main procedure on this sample: the analyst knows the weights and tasks of all tests and the classes of s
                un2 = np.setdiff1d(ar, s)
                Cq = np.tile(np.where(np.isin(ar, s), cb, -1), (COV_INNER_POPS, 1))
                Cq[:, un2] = r_.choice(3, size=(COV_INNER_POPS, len(un2)), p=R / R.sum())
                A = np.concatenate([np.stack([xbw * (Cq[q_] == c) for c in range(3)], axis=1) for q_ in range(COV_INNER_POPS)] + [xbw[:, None]], axis=1)
                E = INNER @ A
                dv = np.concatenate([Wr / W * (E[:, 3 * q_:3 * q_ + 3] / E[:, -1:] - np.array([(xb * (Cq[q_] == c)).sum() for c in range(3)])[None, :] / xbs)
                                     for q_ in range(COV_INNER_POPS)])
                p_ = np.percentile(dv, PCT, axis=0)
                l1, h1 = np.clip(est + p_[0], fl, ce), np.clip(est + p_[1], fl, ce)
                # (2) task bootstrap
                tl, g = np.unique(task_of[s], return_inverse=True)
                Yt = np.zeros((len(tl), 3))
                Xt = np.zeros(len(tl))
                np.add.at(Yt, g, Yv / pv[:, None])
                np.add.at(Xt, g, xv / pv)
                idx = r_.integers(0, len(tl), size=(COV_BOOT, len(tl)))
                bt = (H3[None, :] + Wr * Yt[idx].sum(axis=1) / Xt[idx].sum(axis=1)[:, None]) / W
                l2, h2 = np.percentile(bt, PCT, axis=0)
                # (3) and (4) design-based
                se_a, se_b, _ = syg_se(Yv, xv, pv, PIJ[np.ix_(s, s)])
                l3, h3 = np.clip(est - tq * se_a, fl, ce), np.clip(est + tq * se_a, fl, ce)
                l4, h4 = np.clip(est - tq * se_b, fl, ce), np.clip(est + tq * se_b, fl, ce)
                for i, (l, h) in enumerate(((l1, h1), (l2, h2), (l3, h3), (l4, h4))):
                    below[i] += truth < l - 1e-12
                    above[i] += truth > h + 1e-12
                    width[i] += h - l
                tot += 1
        cov[code] = 100 * (1 - (below + above) / tot)
        for i, kv in enumerate(kinds_iv):
            for c in range(3):
                p_c = 1 - (below[i, c] + above[i, c]) / tot
                cov_rows.append([f"{code}: {KIND[code]}", kv, CL[c], f"{100 * p_c:.1f}", f"{100 * below[i, c] / tot:.1f}", f"{100 * above[i, c] / tot:.1f}",
                                 f"{100 * width[i, c] / tot:.2f}", f"{100 * np.sqrt(p_c * (1 - p_c) / tot):.2f}", tot, f"{100 * no_c_s / tot:.1f}", COV_POPS,
                                 f"{COV_INNER_POPS} populations x {COV_INNER_REPS} repetitions" if i == 0 else (f"{COV_BOOT} draws" if i == 1 else ""), FB6_SEED + OFF_COVER[code]])
        lap(f"coverage under {code} done")

    # ================================================================ tables
    incl_head = ["tests_of_the_task_in_the_random_stratum", "tests", "tasks", "pi_exact", "weight_1_over_pi", "pi_simulated_mean", "monte_carlo_se", "z_simulated",
                 "pi_literal_replay_mean", "monte_carlo_se_literal_replay", "z_literal_replay", "sampled_tests"]
    incl_rows.append(["simple random sampling of 50 from 409", N, T, f"{srs1:.6f}", f"{1 / srs1:.6f}", "", "", "", "", "", "", n])
    c_alt = {k: cls[k]["class_if_doubt_resolved_other_way"] for k in cls}
    hm = Counter(k[0] for k in heavy)
    test_rows = []
    for k in frame:
        if k in ridx:
            i = ridx[k]
            test_rows.append([k[0], tset[k[0]], k[1], "random", int(m_of[i]), f"{xd[k]:.6f}", f"{pi[i]:.6f}", f"{1 / pi[i]:.6f}", f"{ps[i]:.6f}", int(k in cls),
                              cls[k]["class"] if k in cls else "", c_alt.get(k, ""), f"{same_split[k]:.6f}" if k in cls else ""])
        else:
            test_rows.append([k[0], tset[k[0]], k[1], "certainty", hm[k[0]], f"{xd[k]:.6f}", "1.000000", "1.000000", "", 1, cls[k]["class"], c_alt[k], f"{same_split[k]:.6f}"])
    test_rows.sort(key=lambda r: (0 if r[3] == "certainty" else 1, task_key(r[0]), r[2]))
    test_head = ["task", "task_set", "test", "stratum", "tests_of_the_task_in_the_stratum", "cell_weight", "pi_exact", "weight_1_over_pi", "pi_simulated", "in_the_sample",
                 "class", "class_if_doubt_resolved_other_way", "cell_weight_with_the_error_type_of_the_classified_program"]
    # the shares recomputed from the rows of the per-test file, as a reader would do
    chk = np.zeros(3)
    num_r, den_r = np.zeros(3), 0.0
    for r in test_rows:
        if r[9] != 1:
            continue
        if r[3] == "certainty":
            chk[CL.index(r[10])] += float(r[5])
        else:
            num_r[CL.index(r[10])] += float(r[5]) * float(r[7])
            den_r += float(r[5]) * float(r[7])
    w_r_file = sum(float(r[5]) for r in test_rows if r[3] == "random")
    w_file = sum(float(r[5]) for r in test_rows)
    chk = (chk + w_r_file * num_r / den_r) / w_file
    check("the three shares recomputed from the rows of pubfail_inclusion_tests.csv equal the estimate at three decimals", ", ".join(f3(v) for v in point3),
          ", ".join(f3(v) for v in chk), [f3(v) for v in chk] == [f3(v) for v in point3])

    pair_rows = []
    for a in sizes:
        if a >= 2:
            blk = (m_of[:, None] == a) & same_task & off
            npair = int(blk.sum()) // 2
            sim = float(p2[blk].mean())
            se_ = np.sqrt(pij_same[a] * (1 - pij_same[a]) / (N_SIM * npair))
            pair_rows.append(["two tests of one task", a, a, npair, f"{pij_same[a]:.6f}", f"{pi_m[a] ** 2 - pij_same[a]:.6f}", f"{sim:.6f}", f"{se_:.6f}",
                              f"{(sim - pij_same[a]) / se_:+.2f}"])
    for (a, b), v in sorted(pij_diff.items()):
        if a > b:
            continue
        blk = (m_of[:, None] == a) & (m_of[None, :] == b) & ~same_task
        npair = int(blk.sum()) // (2 if a == b else 1)
        sim = float(p2[blk].mean())
        se_ = np.sqrt(v * (1 - v) / (N_SIM * npair))
        pair_rows.append(["tests of two tasks", a, b, npair, f"{v:.6f}", f"{pi_m[a] * pi_m[b] - v:.6f}", f"{sim:.6f}", f"{se_:.6f}", f"{(sim - v) / se_:+.2f}"])
    pair_rows.append(["simple random sampling of 50 from 409", "", "", N * (N - 1) // 2, f"{srs2:.6f}", f"{srs1 ** 2 - srs2:.6f}", "", "", ""])
    check("pairs of tests in the table of pi_ij", N * (N - 1) // 2, sum(r[3] for r in pair_rows[:-1]), sum(r[3] for r in pair_rows[:-1]) == N * (N - 1) // 2)
    pair_head = ["kind_of_pair", "tests_of_the_first_task", "tests_of_the_second_task", "pairs", "pi_ij_exact", "pi_i_pi_j_minus_pi_ij", "pi_ij_simulated_mean",
                 "monte_carlo_se_pairs_as_independent", "z_simulated"]
    rowsum_rows = []
    for a in sizes:
        i = int(np.flatnonzero(m_of == a)[0])
        rowsum_rows.append([a, f"{row_sum[i]:.9f}", f"{(n - 1) * pi[i]:.9f}", f"{row_sum[i] - (n - 1) * pi[i]:.2e}"])
    rule_rows = []
    for v in sorted(set(skip_sim) | set(skip_lit)):
        rule_rows.append(["tests skipped by the limit of two per task", v, f"{100 * skip_sim[v] / N_SIM:.3f}", f"{100 * skip_lit[v] / N_LIT:.3f}", int(v == skipped_real)])
    for v in sorted(set(ntask_sim) | set(ntask_lit)):
        rule_rows.append(["tasks with a sampled test", v, f"{100 * ntask_sim[v] / N_SIM:.3f}", f"{100 * ntask_lit[v] / N_LIT:.3f}", int(v == G)])
    rule_rows.append(["repetitions with at least one skipped test", "", f"{100 * cap_acts:.3f}", f"{100 * (1 - skip_lit[0] / N_LIT):.3f}", 1])
    rule_head = ["quantity", "value", "share_of_simulated_draws_pct", "share_of_literal_replays_pct", "value_of_the_real_draw"]

    def erow(name, v, note=""):
        return [name] + [f3(v[i]) for i in range(3)] + [f3(v[0] + v[1]), f3(float(np.sum(v[:4])))] + [f"{100 * (v[i] - est_one[i]):+.3f}" for i in range(3)] + [note]
    est_rows = [
        erow("one common weight for the 50 tests, ratio scaled to the known total (printed in the last round)", est_one, "equals reports/r3_fb5/correctness_c4_estimates.csv"),
        erow("weights 1/pi with the exact pi, Hajek ratio scaled to the known total (reported)", est_pi, "the estimate of the manuscript"),
        erow("weights 1/pi with the simulated pi of each single test, Hajek ratio scaled to the known total", est_sim, f"{N_SIM:,} simulated draws"),
        erow("weights 1/pi, Horvitz-Thompson total of the random stratum over the known total (not a share)", est_ht,
             f"does not add to 100; estimated total of the random stratum {ht_total:.1f} against the known {Wr:.1f}"),
        erow("the same, divided by its own sum", est_ht / est_ht[:3].sum()),
        erow("random stratum alone, one common weight", r_one),
        erow("random stratum alone, weights 1/pi", r_pi, "class probabilities of the pseudo-populations P1"),
        erow("certainty stratum alone (census of 30 tests)", H4 / Wh),
        erow("part of the certainty stratum in the share (constant)", H4 / W, "not a share; adds to the weight of the stratum"),
    ]
    est_head = ["estimator", "A_pct", "B_pct", "C_pct", "A_or_B_pct", "sum_pct", "A_minus_common_weight", "B_minus_common_weight", "C_minus_common_weight", "note"]
    bound_rows = []
    for name, (v0, v1) in bounds.items():
        bound_rows.append([name] + [f3(v1[i]) for i in range(4)] + [f3(v1[0] + v1[1])] + [f3(v0[i]) for i in range(4)] + [f3(v0[0] + v0[1])])
    bound_rows.append(["share of the cell weight with the error type of the classified program", "", "", "", "", f3(hs_pi), "", "", "", "", f3(hs_one)])
    bound_head = ["case", "A_pct", "B_pct", "C_pct", "D_pct", "A_or_B_pct_or_value", "A_pct_common_weight", "B_pct_common_weight", "C_pct_common_weight", "D_pct_common_weight",
                  "A_or_B_pct_or_value_common_weight"]
    ab_pt, c_pt = point["A or B"], point["C"]
    old_split = read_csv(FB5 / "correctness_c3_split.csv")[0]

    def srow(case, ab, c, kind):
        return [case, f"{dall:.4f}", f3(ab), f3(c), f"{dall * ab:.4f}", f"{dall * c:.4f}", kind]
    split_rows = [
        srow("as classified", ab_pt, c_pt, "point estimate, weights 1/pi"),
        srow("as classified, one common weight (last round)", est_one[0] + est_one[1], est_one[2], "point estimate of the last round"),
        srow("main interval, low end of the third class", main["A or B"][1], main["C"][0], "95% interval, draw rule repeated, clipped to the logical range"),
        srow("main interval, high end of the third class", main["A or B"][0], main["C"][1], "95% interval, draw rule repeated, clipped to the logical range"),
        srow("task bootstrap with weights 1/pi, low end of the third class", s1["A or B"][1], s1["C"][0], "95% percentile interval over the sampled tasks (S1)"),
        srow("task bootstrap with weights 1/pi, high end of the third class", s1["A or B"][0], s1["C"][1], "95% percentile interval over the sampled tasks (S1)"),
        srow("recorded doubts resolved so that the third class is smallest", e_min[0] + e_min[1], e_min[2], "bound for the classification, no sampling part"),
        srow("recorded doubts resolved so that the third class is largest", e_max[0] + e_max[1], e_max[2], "bound for the classification, no sampling part"),
        srow("weight with another error type all counted in the third class", b_c[0] + b_c[1], b_c[2], "bound for the step from one program to all cells"),
        srow("weight with another error type in third-class tests counted as a stated rule", b_minc[0] + b_minc[1], b_minc[2], "bound for the step from one program to all cells"),
        srow("recorded doubts and sampling together, low end of the third class", 1 - joint_lo, joint_lo, "lower limit of the main procedure under the smallest resolution"),
        srow("recorded doubts and sampling together, high end of the third class", 1 - joint_hi, joint_hi, "upper limit of the main procedure under the largest resolution"),
    ]
    split_head = ["case", "difference_points", "stated_rule_share_pct", "beyond_description_share_pct", "stated_rule_points", "beyond_description_points", "kind"]
    check("split with one common weight equals reports/r3_fb5/correctness_c3_split.csv row 1 (points)", f"{old_split['stated_rule_points']}, {old_split['beyond_description_points']}",
          f"{split_rows[1][4]}, {split_rows[1][5]}", (split_rows[1][4], split_rows[1][5]) == (old_split["stated_rule_points"], old_split["beyond_description_points"]))
    ival_head = ["procedure", "interval_type", "class", "share_pct", "standard_error", "low_before_clipping", "high_before_clipping", "logical_floor", "logical_ceiling",
                 "low", "high", "monte_carlo_se_low", "monte_carlo_se_high", "monte_carlo_se_low_with_patterns", "monte_carlo_se_high_with_patterns", "pseudo_populations", "repetitions_or_draws", "seed", "level_pct", "note"]
    deff_head = ["pseudo_population_or_sample", "comparison", "class", "standard_error_with_the_limit_of_two", "standard_error_simple_random_sampling",
                 "variance_ratio", "pseudo_populations", "repetitions", "seed"]
    cov_head = ["truth", "interval", "class", "coverage_pct", "truth_below_the_interval_pct", "truth_above_the_interval_pct", "mean_width_points",
                "binomial_se_of_the_coverage", "simulated_samples", "samples_without_a_class_C_test_pct", "truth_populations", "inner_size", "seed"]
    other_rows = [
        ["share of repetitions with the third class below the second, by pseudo-population kind (P1 to P5)", "; ".join(f"{100 * stress[c]['c_below_b']:.1f}" for c in stress)],
        ["share of repetitions with the first class above 50%, by pseudo-population kind (P1 to P5)", "; ".join(f"{100 * stress[c]['a_above_half']:.2f}" for c in stress)],
        ["mean truth of the pseudo-populations A, B, C, by kind (P1 to P5)", "; ".join(", ".join(f3(v) for v in stress[c]["truth_mean"]) for c in stress)],
        ["mean deviation of the estimate from the truth A, B, C (points), by kind (P1 to P5)", "; ".join(", ".join(f"{100 * v:+.3f}" for v in stress[c]["bias"]) for c in stress)],
        ["coefficient of variation of the cell weight: all 409 tests; the 50 sampled tests", f"{x.std() / x.mean():.3f}; {xs.std() / xs.mean():.3f}"],
        ["largest cell weight: all 409 tests; the 50 sampled tests", f"{x.max():.3f}; {xs.max():.3f}"],
        ["mean cell weight: all 409 tests; the 50 sampled tests", f"{x.mean():.3f}; {xs.mean():.3f}"],
        ["mean cell weight of the sampled tests by class A, B, C", ", ".join(f"{xs[c_obs[si] == c].mean():.3f}" for c in range(3))],
        ["sampled tests by the number of tests of their task", ", ".join(f"{a}: {int((m_of[si] == a).sum())}" for a in sizes)],
        ["sampled pairs of one task: classes", "; ".join(f"{t}: " + " and ".join(cls[k]["class"] for k in s_keys if k[0] == t) for t in s_tasks if per_task_n[t] == 2)],
        ["task bootstrap draws without a class C test of the random part (S1)", f"{100 * no_c:.2f}%"],
        ["simulated against exact pi, single tests: largest |z|; chi-square on 409", f"{np.abs(z1).max():.2f}; {chi1:.1f}"],
        ["simulated against exact pi_ij, all pairs: largest |z|; mean z", f"{np.abs(z2).max():.2f}; {z2.mean():+.4f}"],
        ["simulated against exact pi_ij, the 1,225 pairs of sampled tests: largest |z|; mean z; chi-square", f"{np.abs(z2s).max():.2f}; {z2s.mean():+.3f}; {(z2s ** 2).sum():.1f}"],
        ["smallest pi_i pi_j - pi_ij over all pairs", f"{min_gap:.6e}"],
        ["tests with a recorded second class", f"{len(doubt)} of {len(cls)}"],
    ]

    # ================================================================ values for the paper
    numbers: list[list] = []
    status: dict[str, bool] = {}

    def num(key, quantity, old, new, unrounded, src, col, note=""):
        changed = old not in ("", "new") and old != new
        status[key] = changed
        numbers.append([key, quantity, old, new, "new value" if old == "new" else ("CHANGED" if changed else "same"), unrounded, src, col, note])

    oe = old_est
    e, iv, bw, sp = "pubfail_estimators_weighted.csv", "pubfail_intervals.csv", "pubfail_bounds_weighted.csv", "pubfail_split_weighted.csv"
    old_inc = [float(r["inclusion_probability_mean"]) for r in read_csv(FB5 / "correctness_c4_inclusion.csv")]
    num("pi_low", "chance of selection of a test, lowest (task with seven tests in the random stratum)", rnd(min(old_inc), 3), rnd(min(pi_m.values()), 3), f"{min(pi_m.values()):.6f}",
        "pubfail_inclusion_exact.csv", "pi_exact, row 7", "old value from a simulation, new value exact")
    num("pi_high", "chance of selection of a test, highest (tasks with one or two tests)", rnd(max(old_inc), 3), rnd(max(pi_m.values()), 3), f"{max(pi_m.values()):.6f}",
        "pubfail_inclusion_exact.csv", "pi_exact, rows 1 and 2", f"simple random sampling {srs1:.6f}")
    for key, i, q, name in (("share_A", 0, "A", "first class (stated rule that no hidden test checks)"), ("share_B", 1, "B", "second class (stated rule that a hidden test checks in a weaker form)"),
                            ("share_C", 2, "C", "third class (public test beyond the description)")):
        num(key, f"share of the covered cells, {name}", rnd(float(oe[q]["share_pct"]), 1), rnd(100 * point3[i], 1), f3(point3[i]), e, f"row 2, {q}_pct",
            f"one common weight {oe[q]['share_pct']}")
        num(f"ci_{q}_low", f"95% interval of the {('first', 'second', 'third')[i]} class, lower limit", rnd(float(oe[q]["ci95_low"]), 1), rnd(100 * main[q][0], 1), f3(main[q][0]), iv,
            f"main procedure, class {q}, low", f"before clipping {f3(res_main[q]['lo_raw'])}; logical floor {f3(floor[q])}; Monte Carlo error {f3(res_main[q]['mcx_lo'])}; "
            f"task bootstrap with weights 1/pi {f3(s1[q][0])}")
        num(f"ci_{q}_high", f"95% interval of the {('first', 'second', 'third')[i]} class, upper limit", rnd(float(oe[q]["ci95_high"]), 1), rnd(100 * main[q][1], 1), f3(main[q][1]), iv,
            f"main procedure, class {q}, high", f"before clipping {f3(res_main[q]['hi_raw'])}; logical ceiling {f3(ceil[q])}; Monte Carlo error {f3(res_main[q]['mcx_hi'])}; "
            f"task bootstrap with weights 1/pi {f3(s1[q][1])}")
    num("share_AB", "share attributed to a broken stated rule (first or second class), printed as a whole percent", rnd(float(oe["A or B"]["share_pct"]), 0), rnd(100 * ab_pt, 0), f3(ab_pt),
        e, "row 2, A_or_B_pct")
    num("ci_AB_low", "its 95% interval, lower limit, whole percent", rnd(float(oe["A or B"]["ci95_low"]), 0), rnd(100 * main["A or B"][0], 0), f3(main["A or B"][0]), iv,
        "main procedure, class A or B, low", f"before clipping {f3(res_main['A or B']['lo_raw'])}")
    num("ci_AB_high", "its 95% interval, upper limit, whole percent", rnd(float(oe["A or B"]["ci95_high"]), 0), rnd(100 * main["A or B"][1], 0), f3(main["A or B"][1]), iv,
        "main procedure, class A or B, high", f"before clipping {f3(res_main['A or B']['hi_raw'])}; the ceiling is 100 minus the floor of the third class")
    num("share_C_whole", "share attributed to public tests beyond the description, whole percent", rnd(float(oe["C"]["share_pct"]), 0), rnd(100 * c_pt, 0), f3(c_pt), e, "row 2, C_pct")
    num("ci_C_low_whole", "its 95% interval, lower limit, whole percent", rnd(float(oe["C"]["ci95_low"]), 0), rnd(100 * main["C"][0], 0), f3(main["C"][0]), iv, "main procedure, class C, low")
    num("ci_C_high_whole", "its 95% interval, upper limit, whole percent", rnd(float(oe["C"]["ci95_high"]), 0), rnd(100 * main["C"][1], 0), f3(main["C"][1]), iv, "main procedure, class C, high")
    num("split_rule_points", "part of the 3.68 points attributed to a broken stated rule (points, two decimals)", rnd(float(old_split["stated_rule_points"]), 2), rnd(dall * ab_pt, 2),
        f"{dall * ab_pt:.4f}", sp, "row 1, stated_rule_points", f"printed also as about {rnd(dall * ab_pt, 1)}; interval of the main procedure {dall * main['A or B'][0]:.2f} to {dall * main['A or B'][1]:.2f}")
    num("split_beyond_points", "part attributed to public tests beyond the description (points, two decimals)", rnd(float(old_split["beyond_description_points"]), 2), rnd(dall * c_pt, 2),
        f"{dall * c_pt:.4f}", sp, "row 1, beyond_description_points", f"printed also as about {rnd(dall * c_pt, 1)}; interval of the main procedure {dall * main['C'][0]:.2f} to {dall * main['C'][1]:.2f}")
    num("doubt_smallest", "third class when the 12 recorded doubts are resolved so that it is smallest", rnd(100 * e_min0[2], 1), rnd(100 * e_min[2], 1), f3(e_min[2]), bw, "row 3, C_pct",
        f"one common weight {f3(e_min0[2])}")
    num("doubt_largest", "third class when the recorded doubts are resolved so that it is largest", rnd(100 * e_max0[2], 1), rnd(100 * e_max[2], 1), f3(e_max[2]), bw, "row 4, C_pct",
        f"one common weight {f3(e_max0[2])}")
    num("same_error_type", "share of the cell weight with the error type of the classified program, whole percent", rnd(100 * hs_one, 0), rnd(100 * hs_pi, 0), f3(hs_pi), bw,
        "last row, A_or_B_pct_or_value", f"one common weight {f3(hs_one)}")
    num("error_type_all_C", "third class if all weight with another error type belonged to it", rnd(100 * b_c0[2], 1), rnd(100 * b_c[2], 1), f3(b_c[2]), bw, "row 6, C_pct",
        f"one common weight {f3(b_c0[2])}")
    num("weights_max_diff", "largest difference between the shares with weights 1/pi and with one common weight (points)", "new", rnd(100 * d_max, 2), f"{100 * d_max:.4f}", e,
        "row 2, columns *_minus_common_weight", "the three shares are the same to the first decimal")
    num("cap_acts", "repetitions of the draw in which the limit of two per task skips at least one test", "new", f"{rnd(100 * cap_acts, 1)}%", f"{100 * cap_acts:.3f}",
        "pubfail_draw_rule.csv", "last row", "about one of four")
    de = [float(r[5]) for r in deff_rows]
    de_rule = [float(r[5]) for r in deff_rows if r[0] != "the sample itself"]
    num("design_effect", "variance of the shares with the limit of two per task divided by the variance without it: lowest and highest ratio", "new",
        f"{rnd(min(de), 2)} to {rnd(max(de), 2)}", f"{min(de):.4f} to {max(de):.4f}", "pubfail_design_effect.csv", "variance_ratio",
        f"draw rule against simple random sampling on five kinds of pseudo-population {min(de_rule):.4f} to {max(de_rule):.4f}; Sen-Yates-Grundy against the linearization "
        f"{min(de[-3:]):.4f} to {max(de[-3:]):.4f}")
    cm_, cs_ = [cov[c][0, 2] for c in cov], [cov[c][1, 2] for c in cov]
    num("coverage_C_main", "third class: share of repeated draws in which the main interval holds the true share, lowest and highest of four kinds of pseudo-population", "new",
        f"{rnd(min(cm_), 0)}% to {rnd(max(cm_), 0)}%", f"{min(cm_):.1f} to {max(cm_):.1f}", "pubfail_coverage.csv", "coverage_pct, main procedure, class C",
        "first class " + f"{min(cov[c][0, 0] for c in cov):.1f} to {max(cov[c][0, 0] for c in cov):.1f}" + "; second class "
        + f"{min(cov[c][0, 1] for c in cov):.1f} to {max(cov[c][0, 1] for c in cov):.1f}")
    num("coverage_C_task_bootstrap", "the same for the kind of interval of the last round (task bootstrap)", "new", f"{rnd(min(cs_), 0)}% to {rnd(max(cs_), 0)}%",
        f"{min(cs_):.1f} to {max(cs_):.1f}", "pubfail_coverage.csv", "coverage_pct, task bootstrap, class C",
        "first class " + f"{min(cov[c][1, 0] for c in cov):.1f} to {max(cov[c][1, 0] for c in cov):.1f}" + "; second class "
        + f"{min(cov[c][1, 1] for c in cov):.1f} to {max(cov[c][1, 1] for c in cov):.1f}")
    d_s1 = max(abs(main[q][j] - s1[q][j]) for q in ("A", "B", "C") for j in (0, 1))
    d_old = max(abs(100 * main[q][j] - float(oe[q][("ci95_low", "ci95_high")[j]])) for q in ("A", "B", "C") for j in (0, 1))
    num("distance_task_bootstrap", "largest distance between a limit of the main interval and of the task bootstrap with weights 1/pi (points)", "new", rnd(100 * d_s1, 1),
        f"{100 * d_s1:.3f}", iv, "rows main and S1, low and high", f"against the limits printed in the last round {d_old:.3f}")
    d_st = {code: max(abs(main[q][j] - stress_lim[(code, q)][j]) for q in ("A", "B", "C") for j in (0, 1)) for code in ("P2", "P3", "P4", "P5")}
    num("distance_stress", "largest distance between a limit of the main interval and the same limit under the stress cases S2 to S5 (points)", "new", rnd(100 * max(d_st.values()), 1),
        f"{100 * max(d_st.values()):.3f}", iv, "rows main and S2 to S5, low and high",
        "by case S2 to S5: " + ", ".join(f"{100 * v:.3f}" for v in d_st.values()) + "; S2 does not use the known cell weights")
    num("floor_C", "logical floor of the third class (census part plus the sampled class C weight of the random stratum)", "new", rnd(100 * floor["C"], 1), f3(floor["C"]), iv,
        "main procedure, class C, logical_floor", f"census part alone {f3(H3[2] / W)}, which was the lower limit printed in the last round")
    num("joint_range", "third class under the recorded doubts and the sampling error together, lowest and highest (percent)", "new",
        f"{rnd(100 * joint_lo, 0)}% to {rnd(100 * joint_hi, 0)}%", f"{f3(joint_lo)} to {f3(joint_hi)}", iv, "S8 rows, class C, low (smallest) and high (largest)",
        f"in points {dall * joint_lo:.2f} to {dall * joint_hi:.2f}; smallest resolution {f3(doubt_res['smallest']['C'][0])} ({f3(doubt_res['smallest']['C'][1])} to "
        f"{f3(doubt_res['smallest']['C'][2])}, lower limit before clipping {f3(doubt_res['smallest']['C'][4])}); largest resolution {f3(doubt_res['largest']['C'][0])} "
        f"({f3(doubt_res['largest']['C'][1])} to {f3(doubt_res['largest']['C'][2])}, lower limit before clipping {f3(doubt_res['largest']['C'][4])})")
    num("main_size", "pseudo-populations and repetitions of the draw rule behind the main intervals", "new", f"{M_MAIN:,} and {R_MAIN:,}", "", iv, "pseudo_populations, repetitions_or_draws",
        f"seeds {FB6_SEED} + {OFF_MAIN_RULE} and + {OFF_MAIN_CLASS}; replaces the 20,000 draws of the 46 tasks")
    num("mc_error", "largest Monte Carlo standard error of a limit of the main interval before clipping (points)", "new", rnd(100 * mcx_max, 2), f"{100 * mcx_max:.4f}", iv,
        "monte_carlo_se_low_with_patterns, monte_carlo_se_high_with_patterns",
        f"from batches that share neither populations nor patterns; from batches of populations with all patterns {100 * mc_max:.4f}; "
        f"task bootstrap of the last round: {100 * s1_mc[:, :3].min():.3f} to {100 * s1_mc[:, :3].max():.3f} per limit")
    bad = [k for k in MUST_NOT_CHANGE if status.get(k)]
    check("values of the manuscript that must keep their printed digits (shares, split, bounds, chance of selection)", "no change", "changed: " + ", ".join(bad) if bad else "no change", not bad)
    changed = [r[0] for r in numbers if r[4] == "CHANGED"]
    checks.append(["NumPy version; SciPy version (the files are byte-identical on a rerun on the same platform)", "", f"{np.__version__}; {__import__('scipy').__version__}", "yes"])

    for c in checks:
        print(" | ".join(str(v) for v in c))
    print()
    for r in numbers:
        print(f"{r[0]:28s} old {r[2]:>8s}  new {r[3]:>16s}  {r[4]:9s} ({r[5]})")
    failed = [c[0] for c in checks if c[3] != "yes"]
    if failed:
        print("\nCHECKS NOT MET:\n  " + "\n  ".join(failed))
    if args.no_write:
        for r in ivals:
            print(r[:15])
        for r in deff_rows + cov_rows:
            print(r)
        lap("finished without writing")
        sys.exit(1 if failed else 0)

    write_csv("pubfail_inclusion_exact.csv", incl_head, incl_rows)
    write_csv("pubfail_inclusion_tests.csv", test_head, test_rows)
    write_csv("pubfail_inclusion_pairs.csv", pair_head, pair_rows)
    write_csv("pubfail_inclusion_rowsums.csv", ["tests_of_the_task_in_the_random_stratum", "sum_of_pi_ij_over_the_other_408_tests", "49_times_pi_i", "difference"], rowsum_rows)
    write_csv("pubfail_draw_rule.csv", rule_head, rule_rows)
    write_csv("pubfail_estimators_weighted.csv", est_head, est_rows)
    write_csv("pubfail_bounds_weighted.csv", bound_head, bound_rows)
    write_csv("pubfail_split_weighted.csv", split_head, split_rows)
    write_csv("pubfail_intervals.csv", ival_head, ivals)
    write_csv("pubfail_design_effect.csv", deff_head, deff_rows)
    write_csv("pubfail_coverage.csv", cov_head, cov_rows)
    write_csv("pubfail_design_summary.csv", ["quantity", "value"], other_rows)
    write_csv("pubfail_checks.csv", ["what", "expected_or_stored", "computed", "met"], checks)
    num_head = ["key", "quantity", "printed_before", "printed_now", "status", "value_unrounded", "source_file", "source_column_or_row", "note"]
    write_csv("pubfail_numbers.csv", num_head, numbers)
    L = ["# Values for the manuscript: failing public tests, sampling design and intervals", "",
         "Generated by `scripts/ext/fb6_pubfail_design.py`. Do not edit by hand. All analyses listed here were specified after the results of the study were known "
         "(`SPEC_pubfail_design.md`). Files are in `reports/r3_fb6/`. The same rows are in `pubfail_numbers.csv`.", "",
         "Column \"printed before\" is the value of the last round (`reports/r3_fb5/`, one common weight, task bootstrap). Column \"printed now\" is rounded once, half away from zero, "
         "from the unrounded value. \"new value\" marks a value that was not printed before.", "",
         f"Values that change at the printed precision: {len(changed)} ({', '.join(changed) if changed else 'none'}). "
         "All of them are interval limits. No share, bound or split value changes.", "",
         "| Key | Quantity | Printed before | Printed now | Status | Unrounded | Source file | Column or row | Note |", "|---|---|---|---|---|---|---|---|---|"]
    L += ["| " + " | ".join(str(v).replace("|", "/") for v in r) + " |" for r in numbers]
    L += ["", "## Checks", "", "| Check | Expected or stored | Computed | Met |", "|---|---|---|---|"]
    L += ["| " + " | ".join(str(v).replace("|", "/") for v in c) + " |" for c in checks]
    (OUT / "NUMBERS_pubfail_design.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    lap(f"wrote reports/r3_fb6/pubfail_*.csv and NUMBERS_pubfail_design.md; checks not met: {len(failed)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
