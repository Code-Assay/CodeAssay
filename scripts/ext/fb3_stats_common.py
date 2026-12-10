"""Shared loading, tests and output helpers for scripts/ext/fb3_stats.py.

Nothing here writes into the repository except through `Ctx.finish`, which writes only below
reports/r3_fb3/.
"""
from __future__ import annotations

import csv
import json
import sys
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402
from scipy.special import gammaln  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exact_ranks import codes  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / ".agent_runs"
R3 = ROOT / "reports" / "r3"
OUT = ROOT / "reports" / "r3_fb3"
SEED = 20261123          # base seed of this script; every use adds a stated offset
PROMPTS = ("std", "sec")
R2_SLUG = {"bridge-gpt4o": "r2-gpt4o", "bridge-gpt4omini": "r2-gpt4omini", "bridge-gpt56sol": "r2-gpt56sol",
           "bridge-haiku45": "r2-haiku45", "bridge-sonnet45": "r2-sonnet45", "bridge-sonnet5": "r2-sonnet5",
           "bridge-gemini25": "r2-gemini25"}


# ---------------------------------------------------------------- tests

def holm(p) -> np.ndarray:
    """Holm-adjusted p values (step-down, monotone, capped at 1)."""
    p = np.asarray(p, dtype=float)
    m = len(p)
    order = np.argsort(p, kind="stable")
    adj = np.minimum(1.0, p[order] * (m - np.arange(m)))
    adj = np.maximum.accumulate(adj)
    out = np.empty(m)
    out[order] = adj
    return out


_PMF: dict[int, np.ndarray] = {}


def _binom_pmf(n: int) -> np.ndarray:
    """Probabilities of 0..n successes for a fair coin."""
    if n not in _PMF:
        j = np.arange(n + 1)
        _PMF[n] = np.exp(gammaln(n + 1) - gammaln(j + 1) - gammaln(n - j + 1) - n * np.log(2.0))
    return _PMF[n]


def signflip_exact(d) -> float:
    """Exact two-sided sign-flip test of sum(d) = 0 for integer differences d.

    Under the null each nonzero d_t keeps or changes its sign with probability 1/2. The null
    distribution of the sum is the convolution of the two-point distributions. Tasks with the
    same |d| are grouped: the sum of n values of size v is v(2J - n) with J binomial(n, 1/2).
    The p value is P(|S| >= |observed sum|). Zero differences do not enter. No random numbers.
    """
    d = np.asarray(d, dtype=np.int64)
    obs = abs(int(d.sum()))
    cnt = np.bincount(np.abs(d))
    dist = np.ones(1)
    for v in range(1, len(cnt)):
        n = int(cnt[v])
        if n == 0:
            continue
        comp = np.zeros(2 * v * n + 1)
        comp[::2 * v] = _binom_pmf(n)
        dist = np.convolve(dist, comp)
    if len(dist) == 1:
        return 1.0
    tot = (len(dist) - 1) // 2
    s = np.abs(np.arange(-tot, tot + 1))
    return float(min(1.0, dist[s >= obs].sum()))


def signflip_exact_slow(d) -> float:
    """The same test by convolving one task at a time. Used only to check `signflip_exact`."""
    d = np.asarray(d, dtype=np.int64)
    obs = abs(int(d.sum()))
    k = np.abs(d[d != 0])
    if len(k) == 0:
        return 1.0
    dist = np.ones(1)
    for v in k:
        new = np.zeros(len(dist) + 2 * v)
        new[:len(dist)] += 0.5 * dist
        new[2 * v:] += 0.5 * dist
        dist = new
    tot = (len(dist) - 1) // 2
    s = np.abs(np.arange(-tot, tot + 1))
    return float(min(1.0, dist[s >= obs].sum()))


def mcnemar_counts(a: np.ndarray, b: np.ndarray) -> tuple[int, int, float]:
    """a, b boolean per task. (a only, b only, exact two-sided p)."""
    n10 = int(np.sum(a & ~b))
    n01 = int(np.sum(~a & b))
    return n10, n01, float(mcnemar_p(np.array([n10]), np.array([n01]))[0])


def mcnemar_p(n10: np.ndarray, n01: np.ndarray) -> np.ndarray:
    """Exact two-sided McNemar p for arrays of discordant counts."""
    n = n10 + n01
    lo = np.minimum(n10, n01)
    p = np.minimum(1.0, 2.0 * stats.binom.cdf(lo, n, 0.5))
    return np.where(n == 0, 1.0, p)


def mcnemar_pairs(X: np.ndarray, pairs: np.ndarray) -> np.ndarray:
    """X models x tasks boolean. Exact McNemar p for each pair of rows."""
    a, b = X[pairs[:, 0]], X[pairs[:, 1]]
    return mcnemar_p(np.sum(a & ~b, axis=1), np.sum(~a & b, axis=1))


def signflip_pairs(K: np.ndarray, pairs: np.ndarray) -> np.ndarray:
    """K models x tasks integer (number of passes). Exact sign-flip p for each pair of rows."""
    return np.array([signflip_exact(K[i] - K[j]) for i, j in pairs])


def n_sep(p: np.ndarray) -> int:
    return int(np.sum(holm(p) < 0.05))


def tau_b(a, b) -> float:
    """Kendall tau-b. The values are coded first, so that equal values tie (scripts/ext/exact_ranks.py)."""
    return float(stats.kendalltau(codes(a), codes(b)).statistic)


def all_pairs(n: int) -> np.ndarray:
    return np.array(list(combinations(range(n), 2)))


# ---------------------------------------------------------------- data

def tf(x) -> bool:
    return str(x) == "True"


class Data:
    """The 260 primary r3 runs as arrays. F[slug][prompt] and I[slug][prompt] are (5, tasks) boolean."""

    def __init__(self) -> None:
        models = json.loads((ROOT / "configs" / "r3_panel.json").read_text())["models"]
        self.meta = {m["slug"]: m for m in models}
        self.slugs = [m["slug"] for m in models]
        self.panel = [s for s in self.slugs if self.meta[s]["arm"] == "panel"]
        self.bridge = [s for s in self.slugs if self.meta[s]["arm"] == "bridge"]
        self.tier = np.array([self.meta[s]["tier"] for s in self.panel])
        c1 = json.loads((ROOT / "tasks" / "categories.json").read_text())
        c2 = json.loads((ROOT / "tasks" / "categories_v2.json").read_text())
        self.cat = {**c1, **c2}
        self.tasks = sorted(self.cat)
        self.T = len(self.tasks)
        self.tidx = {t: i for i, t in enumerate(self.tasks)}
        self.v1 = np.array([t in c1 for t in self.tasks])
        self.v2 = ~self.v1
        self.catv = np.array([self.cat[t] for t in self.tasks])
        self.cats = sorted(set(self.catv))
        self.sets = {"all": np.ones(self.T, dtype=bool), "v1": self.v1, "v2": self.v2}
        self.F = {s: {p: np.zeros((5, self.T), dtype=bool) for p in PROMPTS} for s in self.slugs}
        self.I = {s: {p: np.zeros((5, self.T), dtype=bool) for p in PROMPTS} for s in self.slugs}
        n = 0
        with open(R3 / "r3_cells.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                k, i = int(r["rep"]) - 1, self.tidx[r["task"]]
                self.F[r["model"]][r["prompt"]][k, i] = r["final_hidden_pass"] == "1"
                self.I[r["model"]][r["prompt"]][k, i] = r["initial_hidden_pass"] == "1"
                n += 1
        self.n_cells = n
        self.pairs = all_pairs(len(self.panel))

    def verify_against_runs(self) -> tuple[int, int]:
        """Compare r3_cells.csv with grades.csv of the 260 runs that r3_stats.py reads. (runs, cells that differ)."""
        runs = bad = 0
        for s in self.slugs:
            for p in PROMPTS:
                for k in range(5):
                    root = RUNS / f"r3-{s}-{p}-rep{k + 1}"
                    with open(root / "grades.csv", encoding="utf-8") as f:
                        g = {r["task"]: r for r in csv.DictReader(f)}
                    if set(g) != set(self.tasks):
                        raise SystemExit(f"task set mismatch in {root.name}")
                    runs += 1
                    for t, i in self.tidx.items():
                        bad += tf(g[t]["final_hidden_pass"]) != self.F[s][p][k, i]
                        bad += tf(g[t]["attempt1_hidden_pass"]) != self.I[s][p][k, i]
        return runs, int(bad)

    def stack(self, which: str, prompt: str, slugs=None) -> np.ndarray:
        """models x 5 x tasks boolean for the given outcome ('F' final or 'I' initial)."""
        src = self.F if which == "F" else self.I
        return np.array([src[s][prompt] for s in (slugs or self.panel)])

    def load_r2(self) -> dict[tuple[str, str], np.ndarray]:
        """The frozen r2 corpus on the 185 published tasks: (bridge slug, prompt) -> final outcome per v1 task."""
        raw: dict[tuple[str, str], dict[str, bool]] = {}
        with open(ROOT / "reports" / "r2_repair_audit.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                raw.setdefault((r["run"].rsplit("-", 1)[0], r["prompt"]), {})[r["task"]] = tf(r["final_hidden_pass"])
        v1_tasks = [t for t in self.tasks if self.v1[self.tidx[t]]]
        out = {}
        for s in self.bridge:
            for p in PROMPTS:
                rr = raw[(R2_SLUG[s], p)]
                if set(rr) != set(v1_tasks):
                    raise SystemExit(f"r2 task set mismatch for {s} {p}")
                out[(s, p)] = np.array([rr[t] for t in v1_tasks])
        return out

    def load_lenient(self) -> dict[tuple[str, str], np.ndarray]:
        """Later runs of two models with the lenient extraction rule: (slug, prompt) -> (5, tasks) final outcome."""
        out = {}
        for s in ("qwen36-35b", "ministral-14b"):
            for p in PROMPTS:
                A = np.zeros((5, self.T), dtype=bool)
                for k in range(5):
                    with open(RUNS / "sens_extract" / f"r3-{s}-{p}-rep{k + 1}" / "grades.csv", encoding="utf-8") as f:
                        g = {r["task"]: r for r in csv.DictReader(f)}
                    if set(g) != set(self.tasks):
                        raise SystemExit(f"lenient run incomplete: {s} {p} rep{k + 1}")
                    for t, i in self.tidx.items():
                        A[k, i] = tf(g[t]["final_hidden_pass"])
                out[(s, p)] = A
        return out


# ---------------------------------------------------------------- output

def fmt_p(p: float) -> str:
    if p != p:
        return "n/a"
    if p < 1e-4:
        return f"{p:.1e}"
    return f"{p:.4f}"


def table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


class Ctx:
    """Collects the report, the CSV files, the reproduction checks and the list of numbers."""

    def __init__(self) -> None:
        self.md: list[str] = []
        self.csvs: dict[str, tuple[list[str], list[list]]] = {}
        self.checks: list[list] = []
        self.numbers: list[list] = []

    def A(self, line: str = "") -> None:
        self.md.append(line)

    def tab(self, header: list[str], rows: list[list]) -> None:
        self.md.append(table(header, rows))
        self.md.append("")

    def csv(self, name: str, header: list[str], rows: list[list]) -> None:
        assert name.startswith("stats_") and name not in self.csvs
        self.csvs[name] = (header, rows)

    def check(self, what: str, manuscript, computed, ok, source: str) -> None:
        """`ok` is True, False, or a text for values that rest on other random numbers and cannot be equal digit for digit."""
        self.checks.append([what, manuscript, computed, ok if isinstance(ok, str) else ("yes" if ok else "NO"), source])

    def num(self, item: int, quantity: str, value, unit: str, sample: str, where: str, prelim: str = "",
            note: str = "") -> None:
        self.numbers.append([item, quantity, value, unit, sample, where, prelim, note])

    def finish(self, write: bool) -> None:
        if not write:
            print("\n".join(self.md))
            return
        OUT.mkdir(parents=True, exist_ok=True)
        for name, (header, rows) in self.csvs.items():
            with open(OUT / name, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(header)
                w.writerows(rows)
        (OUT / "stats.md").write_text("\n".join(self.md) + "\n", encoding="utf-8")
        head = ["item", "quantity", "value", "unit", "sample", "output file and column", "preliminary value",
                "note"]
        lines = ["# Numbers from `scripts/ext/fb3_stats.py` that the manuscript may quote", "",
                 "Generated by the script. Do not edit by hand. The preliminary values are those of the preliminary "
                 "checks and of the specification. They were computed before this script existed.", "",
                 table(head, self.numbers), ""]
        (OUT / "NUMBERS_S.md").write_text("\n".join(lines), encoding="utf-8")
