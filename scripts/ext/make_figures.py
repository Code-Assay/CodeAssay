#!/usr/bin/env python3
"""Write the figures of the article from the report files, each as a PDF file and a PNG file.

Figure (file)                                function        reads
Article
  1  overview (fig_overview4)                overview        nothing, a drawing
  2  construction (fig_construction)         construction    nothing, a drawing; the counts in the boxes are typed here
  3  protocol (fig_protocol)                 protocol        nothing, a drawing
  4  prompt difference (fig_prompt_col)      prompt_effect   reports/r3/r3_prompt_effect.csv
  5  stability (fig_stability_col)           stability       reports/r3/r3_reliability.csv
  6  difficulty (fig_difficulty)             difficulty      reports/r3_fb5/fig8_difficulty_bins.csv
  7  other benchmarks (fig_crossbench)       crossbench      reports/r3/xb_models.csv
Online supplement
  S1 categories (fig_categories)             categories      reports/r3/r3_cells.csv
  S2 conference run and rerun (fig_bridge)   bridge          reports/r3/r3_bridge.csv
  S3 v1 and v2 tasks (fig_v1_v2_col)         v1_v2           reports/r3/r3_config_summary.csv
Not used in the article or the supplement: fig_passrates (passrates, r3_config_summary.csv) and the wide variants
fig_prompt, fig_stability and fig_v1_v2 of Figures 4, 5 and S3.

A figure draws stored values and rounds none. A second run writes the same bytes for every file. For this
the PDF files hold no creation time, and the font subsets in them get a fixed time stamp.

Font. Figures 1 to 3 are drawn in Helvetica, taken from the font file of macOS. Where that file or the
fontTools package is absent, the default font of matplotlib is used and a note is printed. The drawing is
the same, the bytes of these three figures are not.

Plotted values. With `--data <folder>` the script also writes, for each of the seven figures that are drawn from
data (Figures 4 to 7 and S1 to S3), the file `figdata_<name>.csv` with one row per plotted value (figure label,
figure file, series, item, quantity, value).
The value is the number that is handed to the drawing call, written in full. `scripts/ext/fb6_figure_check.py`
compares these files with the sources of the tables that print the same values.

Run from the repository root (needs matplotlib):
    .venv/bin/python scripts/ext/make_figures.py --out <folder> [--data reports/r3_fb6]
"""
from __future__ import annotations

import argparse
import atexit
import csv
import logging
import os
import shutil
import sys
from pathlib import Path

# A fixed time for the time stamp inside an embedded font subset, so that a second run writes the same PDF bytes.
os.environ.setdefault("SOURCE_DATE_EPOCH", "946684800")
logging.getLogger("fontTools").setLevel(logging.ERROR)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_tables import NAMES, R3, ROOT  # noqa: E402

OUT: Path | None = None      # set from --out
HELVETICA_FILE = Path("/System/Library/Fonts/Helvetica.ttc")
PDF_META = {"CreationDate": None}    # no creation time, so that a second run writes the same bytes
TIER = {"large": ("#2a78d6", "o", "Large tier"), "medium": ("#eb6834", "s", "Medium tier"),
        "small": ("#1baf7a", "^", "Small tier")}
INK, MUTED, GRID = "#1a1a19", "#6b6a63", "#e4e3dd"
# COL is set while the column-width variants are drawn (84 mm wide, same font size).
COL = False

plt.rcParams.update({"font.size": 8, "font.family": "sans-serif", "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})


# Plotted values of the seven figures drawn from data: figure file -> (label in the article, short name of the data file)
ARTICLE = {"fig_categories": ("fig:categories", "categories"), "fig_prompt_col": ("fig:prompt", "prompt"),
           "fig_stability_col": ("fig:stability", "stability"), "fig_bridge": ("fig:bridge", "bridge"),
           "fig_difficulty": ("fig:difficulty", "difficulty"), "fig_v1_v2_col": ("fig:v1v2", "v1v2"),
           "fig_crossbench": ("fig:crossbench", "crossbench")}
PLOTTED: dict[str, list[tuple[str, str, str, str]]] = {}


def plotted(name, series, item, quantity, value):
    """Record one plotted value of the figure file `name`. Whole numbers are written as such, other values in full."""
    PLOTTED.setdefault(name, []).append((series, item, quantity, str(value) if isinstance(value, int) else repr(float(value))))


def write_plotted(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, (label, short) in ARTICLE.items():
        with open(folder / f"figdata_{short}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["figure", "file", "series", "item", "quantity", "value"])
            w.writerows((label, name) + r for r in PLOTTED[name])


def rows(name):
    return list(csv.DictReader(open(R3 / name, encoding="utf-8")))


def v1_v2():
    """Pass rate of each panel model on the v1 and the v2 tasks (standard prompt)."""
    rs = [r for r in rows("r3_config_summary.csv") if r["prompt"] == "std" and r["group"] in TIER]
    rs.sort(key=lambda r: float(r["final_all_pct"]))
    assert len(rs) == 19
    fig, ax = plt.subplots(figsize=(3.35, 4.9) if COL else (4.6, 4.7))
    for y, r in enumerate(rs):
        c, _m, _l = TIER[r["group"]]
        a, b = float(r["final_v2_pct"]), float(r["final_v1_pct"])
        ax.plot([a, b], [y, y], color=GRID, lw=2, zorder=1)
        ax.scatter([a], [y], s=34, marker="o", facecolor="white", edgecolor=c, lw=1.4, zorder=3)
        ax.scatter([b], [y], s=34, marker="o", color=c, zorder=3)
        plotted("fig_v1_v2_col" if COL else "fig_v1_v2", "v2 tasks", r["model"], "pass rate in percent", a)
        plotted("fig_v1_v2_col" if COL else "fig_v1_v2", "v1 tasks", r["model"], "pass rate in percent", b)
    ax.set_yticks(range(len(rs)))
    ax.set_yticklabels([NAMES[r["model"]] for r in rs], color=INK)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Tasks passed (%)")
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    h = [plt.Line2D([], [], marker="o", ls="", color=c, label=l) for c, _m, l in TIER.values()]
    h += [plt.Line2D([], [], marker="o", ls="", color=MUTED, label="v1 tasks (185)"),
          plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=MUTED, label="v2 tasks (201)")]
    ax.legend(handles=h, loc="lower center", bbox_to_anchor=(0.3 if COL else 0.5, 1.0), ncol=2 if COL else 3, frameon=False, fontsize=7,
              columnspacing=1.2, handletextpad=0.3)
    fig.tight_layout()
    name = "fig_v1_v2_col" if COL else "fig_v1_v2"
    fig.savefig(OUT / f"{name}.pdf", metadata=PDF_META)
    fig.savefig(OUT / f"{name}.png", dpi=200)


def crossbench():
    """CodeAssay pass rate against HumanEval+ and MBPP+ (one panel per benchmark)."""
    rs = rows("xb_models.csv")
    assert len(rs) == 19
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.2), sharey=True)
    label = {"gemma4-31b": (-38, 8), "gpt-oss-120b": (-52, -4), "gemma3-4b": (-50, -12)}
    for ax, col, name in zip(axes, ["HumanEval+_%", "MBPP+_%"], ["HumanEval+", "MBPP+"]):
        ax.plot([0, 100], [0, 100], color=GRID, lw=1, zorder=1)
        for r in rs:
            c, m, _l = TIER[r["tier"]]
            x, y = float(r[col]), float(r["CodeAssay_final_%"])
            ax.scatter([x], [y], s=42 if m == "^" else 30, marker=m, color=c, edgecolor="white", lw=0.8, zorder=3)
            plotted("fig_crossbench", name, r["model"], "pass rate in percent, horizontal axis", x)
            plotted("fig_crossbench", name, r["model"], "CodeAssay pass rate in percent, vertical axis", y)
            if r["model"] in label:
                ax.annotate(NAMES[r["model"]], (x, y), xytext=label[r["model"]], textcoords="offset points",
                            ha="right", va="center", fontsize=6.5, color=INK,
                            arrowprops={"arrowstyle": "-", "color": MUTED, "lw": 0.5, "shrinkB": 3})
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.set_aspect("equal")
        ax.set_xlabel(f"{name}, problems passed (%)")
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
    axes[0].set_ylabel("CodeAssay, tasks passed (%)")
    h = [plt.Line2D([], [], marker=m, ls="", color=c, label=l) for c, m, l in TIER.values()]
    axes[0].legend(handles=h, loc="upper left", frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "fig_crossbench.pdf", metadata=PDF_META)
    fig.savefig(OUT / "fig_crossbench.png", dpi=200)


# ---------------------------------------------------------------------------------------------
# Three diagrams and six data figures.

GROUP = dict(TIER, bridge=("#52514e", "D", "Conference models"))
NEW, OLD, SOFT = "#2a78d6", "#a5a39b", "#f3f2ee"
CATS = ["ADS", "SPT", "DPS", "FIO", "WNT", "CCA", "CAT", "DBS", "TCQ", "ODP"]


def save(fig, name, dpi=200):
    fig.savefig(OUT / f"{name}.pdf", metadata=PDF_META)
    fig.savefig(OUT / f"{name}.png", dpi=dpi)
    plt.close(fig)


def config(prompt="std"):
    rs = [r for r in rows("r3_config_summary.csv") if r["prompt"] == prompt]
    assert len(rs) == 26
    return rs


def order_by_pass():
    """Model slugs, lowest pass rate first (standard prompt, all tasks), with their group."""
    rs = sorted(config(), key=lambda r: float(r["final_all_pct"]))
    return [r["model"] for r in rs], {r["model"]: r["group"] for r in rs}


def group_legend(ax, **kw):
    h = [plt.Line2D([], [], marker=m, ls="", color=c, label=l) for c, m, l in GROUP.values()]
    return ax.legend(handles=h, frameon=False, fontsize=7, handletextpad=0.3, **kw)


def flow_axes(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * h / w)
    ax.axis("off")
    fig.subplots_adjust(0.005, 0.01, 0.995, 0.99)
    return fig, ax


def box(ax, x, y, w, h, text, fc="white", ec=MUTED, fs=7, bold=None):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.9", fc=fc, ec=ec, lw=0.8, zorder=2))
    if bold:
        ax.text(x + w / 2, y + h - 1.3, bold, ha="center", va="top", fontsize=fs, color=INK, fontweight="bold", zorder=3)
        nb = bold.count("\n") + 1
        ax.text(x + w / 2, y + (h - 1.3 - 2.3 * nb) / 2, text, ha="center", va="center", fontsize=fs - 0.3, color=INK,
                zorder=3, linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK, zorder=3, linespacing=1.25)


def arrow(ax, a, b, text=None, off=(0, 1.2), ha="center"):
    ax.annotate("", xy=b, xytext=a, arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 0.9, "shrinkA": 0,
                                                 "shrinkB": 0, "mutation_scale": 8}, zorder=4)
    if text:
        ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, ha=ha, va="center", fontsize=6.5,
                color=INK, style="italic")


def overview():
    """Concept figure of the Introduction, drawn in Helvetica."""
    with helvetica():
        _overview()


def _overview():
    """Concept figure for the Introduction: the parts of a benchmark evaluation and four questions about it.

    Three questions stand inside the cycle. The fourth, on the evaluation protocol, belongs to a dashed frame
    around the whole cycle. Line drawing without numbers, at the width of one column of the journal layout
    (221 pt), so that it is included at its natural size with lettering of 7 and 8 pt.
    """
    from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, FancyArrowPatch
    K = "#111111"
    w_pt = 221.0                      # width of one column of the journal layout
    y0, y1 = -9.6, 84.2               # x runs from 0 to 100, same scale in y
    fs, fb = 7.0, 8.0                 # lettering of the questions and arrow labels, and of the four names
    fig, ax = plt.subplots(figsize=(w_pt / 72, w_pt / 72 * (y1 - y0) / 100))
    ax.set_xlim(0, 100)
    ax.set_ylim(y0, y1)
    ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    lw = 0.9

    def line(xs, ys, w=lw, **kw):
        ax.plot(xs, ys, color=K, lw=w, solid_capstyle="round", solid_joinstyle="round", zorder=3, **kw)

    def rect(x, y, w, h, r=0.8, fc="white", z=2, ls="-", width=lw):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=K, lw=width,
                                    zorder=z, ls=ls))

    def tasks_icon(cx, cy):
        for dx, dy in ((2.4, 2.4), (1.2, 1.2), (0, 0)):
            rect(cx - 5.5 + dx, cy - 7 + dy, 10, 13)
        for k in range(4):
            line([cx - 3.6, cx + (2.6 if k % 2 else 1.0)], [cy + 3.6 - 2.6 * k] * 2, 0.8)

    def model_icon(cx, cy):
        rect(cx - 6, cy - 6, 12, 12, r=1.4)
        rect(cx - 3.6, cy - 3.6, 7.2, 7.2, r=0.6)
        for t in (-3.2, 0, 3.2):
            line([cx + t, cx + t], [cy + 6, cy + 8.2]); line([cx + t, cx + t], [cy - 6, cy - 8.2])
            line([cx + 6, cx + 8.2], [cy + t, cy + t]); line([cx - 6, cx - 8.2], [cy + t, cy + t])
        ax.text(cx, cy - 0.2, "</>", ha="center", va="center", fontsize=5.6, color=K, fontweight="bold", zorder=4)

    def tests_icon(cx, cy):
        rect(cx - 6, cy - 7, 11, 14)
        for k in range(3):
            y = cy + 3.6 - 3.6 * k
            line([cx - 4.4, cx - 3.5, cx - 2.0], [y, y - 1.0, y + 1.2], 0.9)
            line([cx - 0.6, cx + 3.2], [y, y], 0.8)
        ax.add_patch(Circle((cx + 4.6, cy - 4.4), 3.0, fc="white", ec=K, lw=lw, zorder=4))
        line([cx + 6.8, cx + 9.4], [cy - 6.6, cy - 9.2], 1.5)

    def result_icon(cx, cy):
        line([cx - 6, cx - 6, cx + 7], [cy + 7, cy - 6, cy - 6])
        for k, w in enumerate((11, 8, 5.5, 3)):
            ax.add_patch(Rectangle((cx - 6, cy + 3.6 - 3.0 * k), w, 1.9, fc="white" if k else K, ec=K, lw=0.8, zorder=3))

    def arr(a, b, ms=7):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=K, lw=lw, zorder=3, shrinkA=0, shrinkB=0))

    def note(x, y, w, h, text, z=2):
        rect(x, y, w, h, r=0.6, ls=(0, (3, 2)), z=z)
        ax.text(x + w / 2, y + h / 2 - 0.1, text, ha="center", va="center", fontsize=fs, color=K, zorder=z + 2, linespacing=1.2)

    L, R, T, B = 17, 83, 66, 16
    # the evaluation protocol: a dashed frame around the whole cycle, with its question on the lower edge
    fx0, fx1, fy0, fy1 = 1.5, 98.5, -5.2, 83.2
    rect(fx0, fy0, fx1 - fx0, fy1 - fy0, r=2.0, fc="none", z=1, ls=(0, (2, 2)), width=0.8)
    note(20, fy0 - 3.5, 60, 7.0, "Do protocol choices change the result?", z=5)

    tasks_icon(L, T); model_icon(R, T); tests_icon(R, B); result_icon(L, B)
    bold = {"fontsize": fb, "fontweight": "bold", "color": K, "ha": "center", "va": "center"}
    ax.text(L, T + 12.8, "Tasks", **bold)
    ax.text(R, T + 12.8, "Model", **bold)
    ax.text(R - 1.5, B - 13.0, "Hidden tests", **bold)
    ax.text(L, B - 13.0, "Result", **bold)
    it = {"fontsize": fs, "style": "italic", "color": K, "ha": "center", "va": "center"}
    arr((L + 11, T), (R - 11, T)); ax.text(50, T + 3.4, "description and test excerpt", **it)
    arr((R, T - 11), (R, B + 10)); ax.text(R + 4.0, (T + B) / 2 + 1, "generated program", rotation=-90, **it)
    arr((R - 10, B), (L + 11, B)); ax.text(50, B - 3.6, "pass or fail", **it)
    arr((L, B + 10), (L, T - 10)); ax.text(L - 4.0, (T + B) / 2 + 1, "new tasks", rotation=90, **it)

    note(23.5, 48.4, 36, 10.4, "Do the tasks still\nseparate the models?")
    line([25.5, L + 3.5], [58.8, T - 6.5], 0.8, ls=(0, (2, 2)))
    note(43.5, 23.2, 34, 10.4, "Do the tests detect\nwrong programs?")
    line([75.5, R - 5], [23.2, B + 7.2], 0.8, ls=(0, (2, 2)))
    # loop in the middle
    cx, cy, r = 28.6, 41.0, 4.9
    for sgn in (1, -1):
        ax.add_patch(FancyArrowPatch((cx - sgn * r, cy + sgn * 1.2), (cx + sgn * r, cy + sgn * 1.2), arrowstyle="-|>",
                                     mutation_scale=7, color=K, lw=lw, zorder=3, shrinkA=0, shrinkB=0,
                                     connectionstyle="arc3,rad=-0.75"))
    note(36.6, 35.8, 42.6, 10.4, "Is the result obtained again\nwhen the run is repeated?")
    save(fig, "fig_overview4", dpi=300)       # 300 dots per inch, since the drawing is only one column wide


# --- Line-drawing kit for the two process figures (black and gray, in the style of the concept figure) ---

K, G1, G2 = "#111111", "#e6e6e6", "#595959"


def d_line(ax, xs, ys, w=0.9, ls="-", z=3):
    ax.plot(xs, ys, color=K, lw=w, ls=ls, solid_capstyle="round", solid_joinstyle="round", zorder=z)


def d_rect(ax, x, y, w, h, r=0.5, fc="white", ec=K, lw=0.9, ls="-", z=2):
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls,
                                zorder=z))


def d_arrow(ax, pts, w=2.2, ls="-", ms=11):
    """Arrow along a path of points with right angles; the head sits at the last point."""
    from matplotlib.patches import FancyArrowPatch
    if len(pts) > 2:
        ax.plot([q[0] for q in pts[:-1]], [q[1] for q in pts[:-1]], color=K, lw=w, ls=ls, solid_capstyle="butt",
                solid_joinstyle="miter", zorder=3)
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=ms, color=K, lw=w, ls=ls,
                                 shrinkA=0, shrinkB=0, zorder=3, joinstyle="miter", capstyle="butt"))


def d_tag(ax, x, y, text, w=None, h=3.0, fs=6.5):
    w = w or 1.05 * len(text) + 2.5
    d_rect(ax, x, y, w, h, r=0.01, fc=G2, ec=G2, z=5)
    ax.text(x + w / 2, y + h / 2 - 0.05, text, ha="center", va="center", fontsize=fs, color="white", zorder=6)


def d_note(ax, x, y, w, h, text, fs=6.0, style="normal"):
    d_rect(ax, x, y, w, h, r=0.01, ls=(0, (2.5, 1.8)), lw=0.8)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=K, zorder=4, linespacing=1.2,
            style=style)


def d_label(ax, x, y, title, detail=None, fs=7.6, dfs=6.0, gap=None):
    n = title.count("\n") + 1
    ax.text(x, y, title, ha="center", va="top", fontsize=fs, fontweight="bold", color=K, linespacing=1.05, zorder=4)
    if detail:
        ax.text(x, y - (gap if gap is not None else 1.75 * n + 0.6), detail, ha="center", va="top", fontsize=dfs,
                color=K, linespacing=1.2, zorder=4)


def i_doc(ax, cx, cy, s=1.0, stack=0, rows=4, code=False, pen=False):
    w, h = 7.6 * s, 10 * s
    for k in range(stack, -1, -1):
        d_rect(ax, cx - w / 2 + 1.0 * s * k, cy - h / 2 + 1.0 * s * k, w, h, r=0.5 * s)
    if code:
        ax.text(cx, cy - 0.2 * s, "</>", ha="center", va="center", fontsize=7.5 * s, fontweight="bold", color=K, zorder=4)
    else:
        for k in range(rows):
            y = cy + h / 2 - (1.9 + 2.0 * k) * s
            d_line(ax, [cx - 2.6 * s, cx + (2.6 if k % 2 == 0 else 1.2) * s], [y, y], 0.8)
    if pen:
        from matplotlib.patches import Polygon
        x0, y0, x1, y1 = cx + 1.2 * s, cy - 4.6 * s, cx + 6.2 * s, cy + 1.4 * s
        import numpy as np
        d = np.array([x1 - x0, y1 - y0]); d = d / np.hypot(*d); n = np.array([-d[1], d[0]]) * 0.9 * s
        a, b = np.array([x0, y0]) + 1.7 * s * d, np.array([x1, y1])
        ax.add_patch(Polygon([a + n, b + n, b - n, a - n], fc="white", ec=K, lw=0.9, zorder=5))
        ax.add_patch(Polygon([a + n, a - n, [x0, y0]], fc=K, ec=K, lw=0.9, zorder=5))


def i_checklist(ax, cx, cy, s=1.0, lens=False, lock=False):
    from matplotlib.patches import Circle, Arc
    w, h = 8.4 * s, 10.4 * s
    d_rect(ax, cx - w / 2, cy - h / 2, w, h, r=0.5 * s)
    for k in range(3):
        y = cy + 2.9 * s - 2.9 * s * k
        d_line(ax, [cx - 3.0 * s, cx - 2.2 * s, cx - 1.0 * s], [y, y - 0.8 * s, y + 1.0 * s], 1.0)
        d_line(ax, [cx + 0.2 * s, cx + 3.0 * s], [y, y], 0.8)
    if lens:
        ax.add_patch(Circle((cx + 3.6 * s, cy - 3.4 * s), 2.4 * s, fc="white", ec=K, lw=1.0, zorder=4))
        d_line(ax, [cx + 5.4 * s, cx + 7.6 * s], [cy - 5.2 * s, cy - 7.4 * s], 1.8, z=5)
    if lock:
        d_rect(ax, cx + 1.6 * s, cy - 6.6 * s, 5.2 * s, 4.2 * s, r=0.4 * s, fc=K, z=5)
        ax.add_patch(Arc((cx + 4.2 * s, cy - 2.4 * s), 3.0 * s, 3.6 * s, theta1=0, theta2=180, ec=K, lw=1.3, zorder=5))
        ax.add_patch(Circle((cx + 4.2 * s, cy - 4.5 * s), 0.55 * s, fc="white", ec="white", zorder=6))


def i_chip(ax, cx, cy, s=1.0):
    d_rect(ax, cx - 4.4 * s, cy - 4.4 * s, 8.8 * s, 8.8 * s, r=1.0 * s)
    d_rect(ax, cx - 2.7 * s, cy - 2.7 * s, 5.4 * s, 5.4 * s, r=0.4 * s)
    for t in (-2.4 * s, 0, 2.4 * s):
        d_line(ax, [cx + t, cx + t], [cy + 4.4 * s, cy + 6.0 * s]); d_line(ax, [cx + t, cx + t], [cy - 4.4 * s, cy - 6.0 * s])
        d_line(ax, [cx + 4.4 * s, cx + 6.0 * s], [cy + t, cy + t]); d_line(ax, [cx - 4.4 * s, cx - 6.0 * s], [cy + t, cy + t])
    ax.text(cx, cy - 0.15 * s, "</>", ha="center", va="center", fontsize=5.4 * s, fontweight="bold", color=K, zorder=4)


def i_gear(ax, cx, cy, r=4.0, teeth=8, z=3):
    import numpy as np
    from matplotlib.patches import Polygon, Circle
    pts = []
    for k in range(teeth):
        a0 = 2 * np.pi * k / teeth
        for da, rr in ((-0.20, 0.74), (-0.13, 1.0), (0.13, 1.0), (0.20, 0.74)):
            pts.append([cx + r * rr * np.cos(a0 + da), cy + r * rr * np.sin(a0 + da)])
    ax.add_patch(Polygon(pts, fc=K, ec=K, lw=0.6, zorder=z, joinstyle="round"))
    ax.add_patch(Circle((cx, cy), 0.36 * r, fc="white", ec="white", zorder=z + 1))


def i_mutation(ax, cx, cy, s=1.0):
    i_doc(ax, cx - 1.0 * s, cy + 0.4 * s, s, code=True)
    i_gear(ax, cx + 3.6 * s, cy - 3.4 * s, r=2.7 * s, z=5)


def i_scale(ax, cx, cy, s=1.0):
    from matplotlib.patches import Arc
    d_line(ax, [cx, cx], [cy - 4.6 * s, cy + 4.6 * s], 1.4)
    d_line(ax, [cx - 3.0 * s, cx + 3.0 * s], [cy - 4.8 * s, cy - 4.8 * s], 1.8)
    d_line(ax, [cx - 5.2 * s, cx + 5.2 * s], [cy + 3.8 * s, cy + 3.8 * s], 1.4)
    for sg in (-1, 1):
        x = cx + sg * 5.2 * s
        d_line(ax, [x - 2.2 * s, x, x + 2.2 * s], [cy - 0.8 * s, cy + 3.8 * s, cy - 0.8 * s], 0.8)
        ax.add_patch(Arc((x, cy - 0.8 * s), 4.4 * s, 3.4 * s, theta1=180, theta2=360, ec=K, lw=1.2, zorder=3))
        d_line(ax, [x - 2.2 * s, x + 2.2 * s], [cy - 0.8 * s, cy - 0.8 * s], 1.0)


def i_layers(ax, cx, cy, s=1.0):
    from matplotlib.patches import Polygon
    for k in range(3):
        y = cy - 2.8 * s + 2.8 * s * k
        ax.add_patch(Polygon([[cx - 5.4 * s, y], [cx, y + 2.5 * s], [cx + 5.4 * s, y], [cx, y - 2.5 * s]], fc=K,
                             ec="white", lw=1.1, zorder=3 + k))


def i_database(ax, cx, cy, s=1.0):
    from matplotlib.patches import Ellipse, Rectangle
    w, eh = 9.0 * s, 3.0 * s
    for k in range(3):
        y = cy - 3.4 * s + 3.0 * s * k
        ax.add_patch(Rectangle((cx - w / 2, y), w, 2.4 * s, fc=K, ec=K, lw=0.5, zorder=3 + 2 * k))
        ax.add_patch(Ellipse((cx, y), w, eh, fc=K, ec=K, lw=0.5, zorder=3 + 2 * k))
        ax.add_patch(Ellipse((cx, y + 2.4 * s), w, eh, fc=K, ec="white", lw=1.0, zorder=4 + 2 * k))


def i_outcome(ax, cx, cy, s=1.0):
    from matplotlib.patches import Circle
    ax.add_patch(Circle((cx - 2.9 * s, cy), 2.6 * s, fc="white", ec=K, lw=1.0, zorder=3))
    d_line(ax, [cx - 4.2 * s, cx - 3.2 * s, cx - 1.5 * s], [cy, cy - 1.1 * s, cy + 1.2 * s], 1.3, z=4)
    ax.add_patch(Circle((cx + 2.9 * s, cy), 2.6 * s, fc=K, ec=K, lw=1.0, zorder=3))
    for sg in (-1, 1):
        ax.plot([cx + 1.8 * s, cx + 4.0 * s], [cy - sg * 1.1 * s, cy + sg * 1.1 * s], color="white", lw=1.3, zorder=4,
                solid_capstyle="round")


def d_canvas(w_in, h_in):
    fig, ax = plt.subplots(figsize=(w_in, h_in))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * h_in / w_in)
    ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    return fig, ax


def helvetica():
    """rc context with Helvetica for the three line drawings (Figures 1 to 3).

    matplotlib reads only the first face of a .ttc file, so the faces of the system file are written to
    single files in a temporary directory and registered from there. Without the system file or without
    fontTools the default font is kept.
    """
    import tempfile
    from matplotlib import font_manager as fm
    if not getattr(helvetica, "done", False):
        helvetica.done, helvetica.found = True, False
        try:
            from fontTools.ttLib import TTCollection
            faces = TTCollection(str(HELVETICA_FILE)).fonts
        except (ImportError, OSError) as exc:
            print(f"note: Helvetica is not available ({type(exc).__name__}), Figures 1 to 3 are drawn in the default font")
        else:
            d = Path(tempfile.mkdtemp(prefix="helv_"))
            atexit.register(shutil.rmtree, d, ignore_errors=True)
            for k, f in enumerate(faces):
                sub = f["name"].getDebugName(2)
                if sub in ("Regular", "Bold", "Oblique", "Bold Oblique"):
                    f.save(d / f"Helvetica-{k}.ttf")
                    fm.fontManager.addfont(str(d / f"Helvetica-{k}.ttf"))
            helvetica.found = True
    return plt.rc_context({"font.family": "Helvetica"} if helvetica.found else {})


def i_bars(ax, cx, cy, s=1.0):
    from matplotlib.patches import Rectangle
    d_line(ax, [cx - 5.0 * s, cx - 5.0 * s, cx + 5.4 * s], [cy + 5.0 * s, cy - 4.6 * s, cy - 4.6 * s], 1.0)
    for k, hh in enumerate((3.4, 6.2, 8.6)):
        ax.add_patch(Rectangle((cx - 3.6 * s + 3.0 * s * k, cy - 4.6 * s), 1.9 * s, hh * s, fc=K if k == 2 else "white",
                               ec=K, lw=0.8, zorder=3))


def i_loop(ax, cx, cy, s=1.0):
    """Model chip with a small repeat arrow, for a step that is run again."""
    from matplotlib.patches import FancyArrowPatch
    i_chip(ax, cx - 1.6 * s, cy, s)
    for sg in (1, -1):
        ax.add_patch(FancyArrowPatch((cx + 6.4 * s, cy - sg * 2.6 * s), (cx + 6.4 * s, cy + sg * 2.6 * s), arrowstyle="-|>",
                                     mutation_scale=5, color=K, lw=0.9, zorder=4, shrinkA=0, shrinkB=0,
                                     connectionstyle=f"arc3,rad={0.9}"))


LANE = "#f1f1f1"


def d_step(ax, x, y, w, h, title, note, n=None, fc="white", tfs=8.0, nfs=7.0, icon=None, side="top", isz=0.5, ih=6.2):
    """Step box with a bold name, a note below it, a numbered badge on the upper left corner, and an icon.

    The icon stands above the name (side "top") or to the left of the text (side "left").
    """
    from matplotlib.patches import Circle
    d_rect(ax, x, y, w, h, r=0.6, fc=fc)
    tx, ty, th = x + w / 2, y + h - 1.0, h
    if icon and side == "top":
        icon(ax, x + w / 2, y + h - 0.9 - ih / 2, isz)
        ty, th = y + h - ih - 1.2, h - ih - 0.2
    elif icon:
        icon(ax, x + 4.6, y + h / 2, isz)
        tx = x + 8.6 + (w - 9.2) / 2
    ax.text(tx, ty, title, ha="center", va="top", fontsize=tfs, fontweight="bold", color=K, zorder=4)
    if note:
        ax.text(tx, y + (th - 3.0) / 2, note, ha="center", va="center", fontsize=nfs, color=K, zorder=4,
                linespacing=1.2)
    if n is not None:
        ax.add_patch(Circle((x, y + h), 1.35, fc=K, ec=K, zorder=6))
        ax.text(x, y + h - 0.05, str(n), ha="center", va="center", fontsize=6.5, fontweight="bold", color="white",
                zorder=7)


def construction():
    """Steps in the construction of the v2 tasks, by task version (Benchmark).

    An arrow leads from a step to a step that uses its result. The mutation step and the pilot are two branches
    after the split, and three branches leave the freeze. Drawn at the text width of the journal class (6.30 in).
    """
    bh = 16.4                      # height of a step box with the icon above the name
    d = bh - 11.0
    e1, e3 = 3.0, 5.4              # extra height of band 1 (two stacked steps) and band 3 (branch line and note)
    with helvetica():
        fig, ax = d_canvas(6.30, 6.30 * (63.5 + 3 * d + e1 + e3) / 100)
        it = {"fontsize": 7.0, "style": "italic", "color": K, "zorder": 4}
        dash = (0, (3, 2))
        bands = [(43.5 + 2 * d + e3, 62.5 + 3 * d + e3 + e1, "Drafted tasks (215)"),
                 (20.5 + d + e3, 39.5 + 2 * d + e3, "Rated versions (201)"), (1.0, 16.5 + d + e3, "Frozen tasks (201)")]
        for y0, y1, tag in bands:
            d_rect(ax, 0.6, y0, 98.8, y1 - y0, r=0.01, z=1)
            d_tag(ax, 7.5, y1 - 3.0, tag, w=27, fs=7.5)
        # band 1, the drafted tasks: three steps in a row, then two branches
        w1, g1, yb = 16.0, 2.9, 47.5 + 2 * d + e3
        sh, sg = 8.0, 3.4                                   # height of a stacked step and the gap between the two
        y13 = yb + (2 * sh + sg - bh) / 2                   # the three boxes are centered on the stack
        ymid = yb + sh + sg / 2
        x1 = [5.0 + k * (w1 + g1) for k in range(3)]
        for k, (t, note, ic) in enumerate([
                ("Register entry", "category, title,\none-line\nspecification", lambda a, x, y, s: i_doc(a, x, y, s, rows=4)),
                ("Drafting", "description,\nsolution, and tests\nin one step", lambda a, x, y, s: i_doc(a, x, y, s, pen=True)),
                ("Gates and split", "six checks, public\nand hidden suite\nby position", i_checklist)]):
            d_step(ax, x1[k], y13, w1, bh, t, note, n=k + 1, tfs=7.6, icon=ic)
            if k:
                d_arrow(ax, [(x1[k - 1] + w1, ymid), (x1[k], ymid)], w=1.4, ms=8)
        d_arrow(ax, [(x1[2] + 4.5, y13), (x1[2] + 4.5, y13 - 2.2), (x1[1] + 11.5, y13 - 2.2), (x1[1] + 11.5, y13)], w=1.0,
                ls=dash, ms=7)
        ax.text(x1[2] + 6.0, y13 - 2.2, "gate failed", ha="left", va="center", **it)
        sx, sw = 67.0, 27.0
        y4, y5 = yb + sh + sg, yb
        d_step(ax, sx, y4, sw, sh, "Mutation step", "full-suite survivors\nread, tests added", n=4, tfs=7.6, icon=i_mutation,
               side="left", isz=0.5)
        d_step(ax, sx, y5, sw, sh, "Pilot", "three models, one run\neach, 14 tasks dropped", n=5, tfs=7.6,
               icon=lambda a, x, y, s: i_chip(a, x, y, s * 0.9), side="left", isz=0.5)
        ax.text(sx + sw / 2, yb + sh + sg / 2, "overlapped in time", ha="center", va="center", **it)
        fx, jx = 62.8, 96.2                                  # fork after the split, join before the second rating
        d_line(ax, [x1[2] + w1, fx], [ymid, ymid], 1.4)
        d_line(ax, [fx, fx], [y5 + sh / 2, y4 + sh / 2], 1.4)
        d_arrow(ax, [(fx, y4 + sh / 2), (sx, y4 + sh / 2)], w=1.4, ms=8)
        d_arrow(ax, [(fx, y5 + sh / 2), (sx, y5 + sh / 2)], w=1.4, ms=8)
        d_line(ax, [sx + sw, jx], [y4 + sh / 2, y4 + sh / 2], 1.4)
        d_line(ax, [sx + sw, jx], [y5 + sh / 2, y5 + sh / 2], 1.4)
        d_line(ax, [jx, jx], [y5 + sh / 2, y4 + sh / 2], 1.4)
        # from the two branches to the second rating
        w2, g2, yr = 20.0, 4.0, 24.5 + d + e3
        x2 = [5.0 + k * (w2 + g2) for k in range(3)]
        ym = 41.0 + 2 * d + e3
        d_arrow(ax, [(jx, ymid), (98.3, ymid), (98.3, ym), (2.6, ym), (2.6, yr + bh / 2), (x2[0], yr + bh / 2)], w=1.4, ms=8)
        ax.text(50, ym + 1.3, "201 tasks kept", ha="center", va="center", **it)
        # band 2, the rated versions
        for k, (t, note, ic) in enumerate([
                ("Second rating", "category and five\nquestions per task,\nrevision asked for 135",
                 lambda a, x, y, s: i_checklist(a, x - 1.0, y + 0.4, s * 0.9, lens=True)),
                ("Adjudication", "claims checked against\nthe code, repairs\nwith new tests", i_scale),
                ("Further reviews", "three passes with\ndifferent aims", i_layers)]):
            d_step(ax, x2[k], yr, w2, bh, t, note, n=k + 6, icon=ic)
            if k:
                d_arrow(ax, [(x2[k - 1] + w2, yr + bh / 2), (x2[k], yr + bh / 2)], w=1.4, ms=8)
        d_arrow(ax, [(x2[1] + 5.0, yr), (x2[1] + 5.0, yr - 2.2), (x2[1] + 10.0, yr - 2.2), (x2[1] + 10.0, yr)], w=1.0,
                ls=dash, ms=7)
        ax.text(x2[1] + 3.8, yr - 2.1, "gates and split again, mutation\nstep again for 103 solutions", ha="right",
                va="center", linespacing=1.1, **it)
        d_arrow(ax, [(x2[2] + 6.0, yr), (x2[2] + 6.0, yr - 2.2), (x2[1] + 16.0, yr - 2.2), (x2[1] + 16.0, yr)], w=1.0,
                ls=dash, ms=7)
        ax.text(x2[2] + 7.5, yr - 2.2, "further repairs", ha="left", va="center", **it)
        # legend
        lx, ly = 77.5, yr + bh - 2.5
        d_arrow(ax, [(lx, ly), (lx + 5.0, ly)], w=1.4, ms=8)
        ax.text(lx + 6.2, ly, "passes its\nresult on", ha="left", va="center", fontsize=7.0, color=K, linespacing=1.1)
        d_arrow(ax, [(lx, ly - 4.9), (lx + 5.0, ly - 4.9)], w=1.0, ls=dash, ms=7)
        ax.text(lx + 6.2, ly - 4.9, "repeated after\na change", ha="left", va="center", fontsize=7.0, color=K,
                linespacing=1.1)
        d_rect(ax, lx, ly - 11.5, 5.0, 3.0, r=0.4, fc=G1)
        ax.text(lx + 6.2, ly - 10.0, "measures the tasks,\nchanges no task", ha="left", va="center", fontsize=7.0, color=K,
                linespacing=1.1)
        # from the further reviews to the freeze
        yf, yn = 2.0 + e3, 18.0 + d + e3
        d_arrow(ax, [(x2[2] + w2, yr + bh / 2), (74.2, yr + bh / 2), (74.2, yn), (2.6, yn), (2.6, yf + bh / 2),
                     (5.0, yf + bh / 2)], w=1.4, ms=8)
        ax.text(38.5, yn + 1.3, "134 of the 201 tasks changed between the rating and the freeze", ha="center",
                va="center", **it)
        # band 3, the frozen tasks: three branches leave the freeze, without numbers
        d_step(ax, 5.0, yf, 18.0, bh, "Freeze", "no task file\nchanged since", n=9, icon=i_database)
        gx = [30.0 + k * 22.5 for k in range(3)]
        yl = yf - 2.6
        d_line(ax, [14.0, 14.0, gx[2] + 10.5], [yf, yl, yl], 1.4)
        for k, (t, note, ic) in enumerate([
                ("Assessment", "coverage, mutation\nscores, rules and tests", i_bars),
                ("Main runs", "26 models, two prompts,\nfive repetitions", lambda a, x, y, s: i_chip(a, x, y, s * 0.9)),
                ("Pilot repeated", "three pilot models,\none run each", lambda a, x, y, s: i_loop(a, x, y, s * 0.9))]):
            d_step(ax, gx[k], yf, 21.0, bh, t, note, fc=G1, icon=ic)
            d_arrow(ax, [(gx[k] + 10.5, yl), (gx[k] + 10.5, yf)], w=1.4, ms=8)
        ax.text(gx[1] + 10.5, yl - 1.7, "each starts from the frozen tasks, order in time not shown", ha="center",
                va="center", **it)
        save(fig, "fig_construction")


def protocol():
    """Generation and grading of one task in one run (Study Design), as three stages in two bands.

    The upper band holds what is exchanged with the model, the lower band the operations on the local
    machine. Drawn at the text width of the journal class (6.30 in), so the font sizes are the printed sizes.
    """
    with helvetica():
        fig, ax = d_canvas(6.30, 2.72)
        fs, lw = 7.0, 0.7
        lab = {"fontsize": 6.3, "style": "italic", "color": K, "zorder": 4, "linespacing": 1.15}
        a = dict(w=lw, ms=6)
        x0, x1 = 9.0, 99.5
        s12, s23 = 36.25, 77.0                       # borders of the three stages
        # bands
        d_rect(ax, x0, 27.5, x1 - x0, 9.5, r=0.01, fc=LANE, ec=LANE, z=1)
        d_rect(ax, x0, 1.0, x1 - x0, 36.0, r=0.01, fc="none", ec=K, lw=lw, z=1)
        d_line(ax, [x0, x1], [27.5, 27.5], w=lw, z=2)
        for x in (s12, s23):
            d_line(ax, [x, x], [1.0, 42.0], w=0.5, ls=(0, (2, 2)), z=2)
        ax.text(x0 - 1.0, 32.25, "Model", ha="right", va="center", fontsize=fs, fontweight="bold", color=K)
        ax.text(x0 - 1.0, 14.25, "Local\nmachine", ha="right", va="center", fontsize=fs, fontweight="bold", color=K,
                linespacing=1.15)
        for xa, xb, head in [(x0, s12, "1  Initial generation"), (s12, s23, "2  Public validation and conditional second request"),
                             (s23, x1, "3  Hidden test evaluation")]:
            ax.text((xa + xb) / 2, 39.8, head, ha="center", va="center", fontsize=fs, fontweight="bold", color=K)

        def node(x, y, w, text, h=5.6, fc="white", r=0.6):
            d_rect(ax, x, y, w, h, r=r, fc=fc, lw=lw, z=3)
            ax.text(x + w / 2, y + h / 2 - 0.05, text, ha="center", va="center", fontsize=fs, color=K, zorder=4,
                    linespacing=1.1)
            return x + w / 2

        r1, r2, h, m, ly = 15.5, 4.5, 5.6, 29.5, 24.3
        # stage 1
        c_req1 = node(10.5, r1, 11.0, "First\nrequest")
        c_ext1 = node(24.0, r1, 11.0, "Extraction")
        node(12.5, m, 20.5, "First call")
        d_arrow(ax, [(c_req1, r1 + h), (c_req1, m)], **a)
        ax.text(c_req1 + 0.9, ly, "description,\ntest excerpt", ha="left", va="center", **lab)
        d_arrow(ax, [(c_ext1, m), (c_ext1, r1 + h)], **a)
        ax.text(c_ext1 + 0.9, ly, "first\nreply", ha="left", va="center", **lab)
        # stage 2
        c_pub = node(39.0, r1, 11.0, "Public\ncheck")
        d_arrow(ax, [(35.0, r1 + h / 2), (39.0, r1 + h / 2)], **a)
        ax.text(35.6, r1 - 0.9, "initial program", ha="right", va="top", **lab)
        c_dec = node(39.0, r2, 11.0, "Passes?", fc="#d4d4d4", r=2.6)
        d_arrow(ax, [(c_pub, r1), (c_pub, r2 + h)], **a)
        c_req2 = node(53.0, r1, 11.0, "Second\nrequest")
        c_ext2 = node(65.0, r1, 11.0, "Extraction")
        node(54.5, m, 20.0, "Second call")
        d_arrow(ax, [(50.0, r2 + h / 2), (c_req2, r2 + h / 2), (c_req2, r1)], **a)
        ax.text(51.2, r2 + h / 2 + 1.0, "no", ha="left", va="bottom", **lab)
        d_arrow(ax, [(c_req2, r1 + h), (c_req2, m)], **a)
        ax.text(c_req2 - 0.9, ly, "first request, instruction,\nend of test output,\nwithout the first program", ha="right", va="center", **lab)
        d_arrow(ax, [(c_ext2, m), (c_ext2, r1 + h)], **a)
        ax.text(c_ext2 + 0.9, ly, "second\nreply", ha="left", va="center", **lab)
        # stage 3
        c_hid = node(79.5, r1, 11.0, "Hidden\ntests")
        d_arrow(ax, [(76.0, r1 + h / 2), (79.5, r1 + h / 2)], **a)
        ax.text(76.4, r1 - 0.9, "final program", ha="right", va="top", **lab)
        d_arrow(ax, [(c_dec, r2), (c_dec, 2.6), (c_hid, 2.6), (c_hid, r1)], **a)
        ax.text(c_dec + 1.0, 3.2, "yes, the initial program is the final program", ha="left", va="bottom", **lab)
        node(92.0, r1, 6.5, "Pass\nor fail", fc="#d4d4d4")
        d_arrow(ax, [(90.5, r1 + h / 2), (92.0, r1 + h / 2)], **a)
        ax.text((s23 + x1) / 2, 32.25, "nothing is sent\nto the model", ha="center", va="center", **lab)
        ax.text((x0 + s12) / 2 - 1.0, 7.3, "no third call,\nno tools", ha="center", va="center", **lab)
        save(fig, "fig_protocol")


def passrates():
    """Final and initial pass rate of the 26 models, standard prompt, with the range of the five runs."""
    rs = sorted(config(), key=lambda r: float(r["final_all_pct"]))
    fig, ax = plt.subplots(figsize=(4.8, 5.4))
    for y, r in enumerate(rs):
        c, m, _l = GROUP[r["group"]]
        ax.plot([float(r["final_all_min"]), float(r["final_all_max"])], [y, y], color=c, lw=2.2, alpha=0.45,
                solid_capstyle="round", zorder=2)
        ax.scatter([float(r["initial_all_pct"])], [y], s=22, marker="o", facecolor="white", edgecolor=MUTED, lw=1, zorder=3)
        ax.scatter([float(r["final_all_pct"])], [y], s=30, marker=m, color=c, edgecolor="white", lw=0.6, zorder=4)
    ax.set_yticks(range(len(rs)))
    ax.set_yticklabels([NAMES[r["model"]] for r in rs], color=INK)
    ax.set_ylim(-0.7, len(rs) - 0.3)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Tasks passed (%), all 386 tasks")
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    h = [plt.Line2D([], [], marker=m, ls="", color=c, label=l) for c, m, l in GROUP.values()]
    h += [plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=MUTED, label="Initial attempt"),
          plt.Line2D([], [], color=MUTED, lw=2.2, alpha=0.6, label="Lowest to highest run")]
    ax.legend(handles=h, loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=3, frameon=False, fontsize=7,
              columnspacing=1.0, handletextpad=0.4)
    fig.tight_layout()
    save(fig, "fig_passrates")


def categories():
    """Pass rate of each panel model in each category, v1 and v2 tasks (standard prompt)."""
    import numpy as np
    from collections import defaultdict
    acc = defaultdict(list)
    for r in csv.DictReader(open(R3 / "r3_cells.csv", encoding="utf-8")):
        if r["arm"] == "panel" and r["prompt"] == "std":
            acc[(r["model"], r["task_set"], r["category"])].append(int(r["final_hidden_pass"]))
    order, grp = order_by_pass()
    models = [m for m in reversed(order) if grp[m] != "bridge"]
    assert len(models) == 19 and len(acc) == 19 * 2 * 10
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 4.3), sharey=True)
    for ax, ts, title in zip(axes, ["v1", "v2"], ["v1 tasks (185)", "v2 tasks (201)"]):
        mat = np.array([[100 * np.mean(acc[(m, ts, c)]) for c in CATS] for m in models])
        im = ax.imshow(mat, cmap="Blues", vmin=0, vmax=100, aspect="auto")
        for i, m in enumerate(models):
            for j, c in enumerate(CATS):
                plotted("fig_categories", ts, m, f"pass rate in percent, category {c}", mat[i, j])
        ax.set_xticks(range(10))
        ax.set_xticklabels(CATS, fontsize=6.5, color=INK)
        ax.set_xticks([x - 0.5 for x in range(1, 10)], minor=True)
        ax.set_yticks([y - 0.5 for y in range(1, 19)], minor=True)
        ax.grid(which="minor", color="white", lw=1.2)
        ax.tick_params(which="both", length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(title, fontsize=8, color=INK)
    axes[0].set_yticks(range(19))
    axes[0].set_yticklabels([NAMES[m] for m in models], color=INK)
    fig.tight_layout(rect=(0, 0, 0.9, 1), w_pad=1.0)
    cax = fig.add_axes([0.915, 0.2, 0.015, 0.6])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("Tasks passed (%)", fontsize=7)
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0, labelsize=7)
    save(fig, "fig_categories")


def prompt_effect():
    """Secure minus standard pass rate with the 95% interval, 26 models."""
    eff = {r["model"]: r for r in rows("r3_prompt_effect.csv")}
    assert len(eff) == 26
    order, grp = order_by_pass()
    fig, ax = plt.subplots(figsize=(3.35, 5.4) if COL else (4.8, 5.2))
    ax.axvline(0, color=INK, lw=0.8, zorder=1)
    for y, m in enumerate(order):
        c, mk, _l = GROUP[grp[m]]
        r = eff[m]
        ax.plot([float(r["ci_low"]), float(r["ci_high"])], [y, y], color=c, lw=1.6, zorder=2, solid_capstyle="round")
        ax.scatter([float(r["diff_pp"])], [y], s=30, marker=mk, color=c, edgecolor="white", lw=0.6, zorder=3)
        for q, col in (("difference in points", "diff_pp"), ("lower limit of the interval", "ci_low"), ("upper limit of the interval", "ci_high")):
            plotted("fig_prompt_col" if COL else "fig_prompt", "secure minus standard", m, q, float(r[col]))
    ax.set_yticks(range(26))
    ax.set_yticklabels([NAMES[m] for m in order], color=INK)
    ax.set_ylim(-0.7, 25.7)
    ax.set_xlim(-9, 9)
    ax.set_xlabel("Secure minus standard prompt\n(percentage points)" if COL else "Secure minus standard prompt (percentage points)")
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    group_legend(ax, loc="lower center", bbox_to_anchor=(0.25 if COL else 0.42, 1.0), ncol=2 if COL else 4, columnspacing=1.0)
    fig.tight_layout()
    save(fig, "fig_prompt_col" if COL else "fig_prompt")


def stability():
    """Tasks that pass in all five runs, in some, and in none (standard prompt)."""
    rel = {r["model"]: r for r in rows("r3_reliability.csv") if r["prompt"] == "std"}
    assert len(rel) == 26
    order, grp = order_by_pass()
    parts = [("pass_all5", "#256abf", "Pass in all five runs"), ("mixed", "#eb6834", "Mixed outcome"),
             ("fail_all5", "#d9d8d2", "Fail in all five runs")]
    fig, ax = plt.subplots(figsize=(3.35, 5.5) if COL else (4.8, 5.2))
    for y, m in enumerate(order):
        x0 = 0
        for key, c, _l in parts:
            v = int(rel[m][key])
            ax.barh(y, v, left=x0, height=0.68, color=c, edgecolor="white", lw=0.8)
            plotted("fig_stability_col" if COL else "fig_stability", _l, m, "tasks", v)
            if key == "mixed" and v >= 20:
                ax.text(x0 + v / 2, y, str(v), ha="center", va="center", fontsize=6, color="white")
            x0 += v
        assert x0 == 386
    ax.set_yticks(range(26))
    ax.set_yticklabels([NAMES[m] for m in order], color=INK)
    ax.set_ylim(-0.7, 25.7)
    ax.set_xlim(0, 386)
    ax.set_xticks([0, 100, 200, 300, 386])
    ax.set_xlabel("Tasks (of 386)")
    ax.tick_params(length=0)
    ax.spines["left"].set_visible(False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=l) for _k, c, l in parts], loc="lower center", bbox_to_anchor=(0.25 if COL else 0.42, 1.0),
              ncol=1 if COL else 3, frameon=False, fontsize=7, columnspacing=1.0, handlelength=1.2)
    fig.tight_layout()
    save(fig, "fig_stability_col" if COL else "fig_stability")


def bridge():
    """Conference run against the five runs of the rerun, 185 published tasks."""
    rs = rows("r3_bridge.csv")
    assert len(rs) == 14
    models = sorted({r["model"] for r in rs},
                    key=lambda m: float(next(r for r in rs if r["model"] == m and r["prompt"] == "std")["bridge_final_mean"]))
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.6), sharey=True)
    for ax, p, title in zip(axes, ["std", "sec"], ["Standard prompt", "Secure prompt"]):
        for y, m in enumerate(models):
            r = next(r for r in rs if r["model"] == m and r["prompt"] == p)
            ax.plot([float(r["bridge_final_min"]), float(r["bridge_final_max"])], [y, y], color=NEW, lw=3, alpha=0.4,
                    solid_capstyle="round", zorder=2)
            ax.scatter([float(r["bridge_final_mean"])], [y], s=28, color=NEW, edgecolor="white", lw=0.6, zorder=3)
            ax.scatter([float(r["r2_final_pass"])], [y], s=34, marker="D", facecolor="none", edgecolor=INK, lw=1.1, zorder=4)
            for q, col in (("conference run, tasks passed", "r2_final_pass"), ("rerun, mean of five runs", "bridge_final_mean"),
                           ("rerun, lowest run", "bridge_final_min"), ("rerun, highest run", "bridge_final_max")):
                plotted("fig_bridge", title, m, q, float(r[col]))
        ax.set_title(title, fontsize=8, color=INK)
        ax.set_xlim(135, 186)
        ax.set_xticks([140, 150, 160, 170, 180, 185])
        ax.set_xlabel("Tasks passed (of 185)")
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        ax.set_ylim(-0.6, 6.6)
    axes[0].set_yticks(range(7))
    axes[0].set_yticklabels([NAMES[m] for m in models], color=INK)
    h = [plt.Line2D([], [], marker="D", ls="", markerfacecolor="none", markeredgecolor=INK, label="Conference run"),
         plt.Line2D([], [], marker="o", ls="", color=NEW, label="Rerun, mean of five runs"),
         plt.Line2D([], [], color=NEW, lw=3, alpha=0.4, label="Rerun, lowest to highest run")]
    fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(0.55, -0.01))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, "fig_bridge")


def difficulty():
    """Distribution of the mean pass rate of a task over the panel, v1 and v2 tasks.

    Reads the bins from reports/r3_fb5/fig8_difficulty_bins.csv (written by scripts/ext/fb5_instrument.py).
    A bar covers ten points, includes its lower limit and not its upper limit, and the last bar includes 100%.
    The height is the share of the task set, and the number above a bar is the count of tasks."""
    bins = list(csv.DictReader(open(R3.parent / "r3_fb5" / "fig8_difficulty_bins.csv", encoding="utf-8")))
    assert len(bins) == 20
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.3), sharey=True)
    for ax, ts, title in zip(axes, ["v1", "v2"], ["v1 tasks (185)", "v2 tasks (201)"]):
        rs = [r for r in bins if r["task_set"] == ts]
        assert [int(r["lower_limit_pct"]) for r in rs] == list(range(0, 100, 10)) and all(int(r["upper_limit_pct"]) - int(r["lower_limit_pct"]) == 10 for r in rs)
        assert sum(int(r["count"]) for r in rs) == int(rs[0]["tasks_in_set"]) == int(title.split("(")[1].rstrip(")"))
        for r in rs:
            x, share = int(r["lower_limit_pct"]) + 5, float(r["percent_of_set"])
            ax.bar(x, share, width=9.2, color=NEW)
            ax.text(x, share + 0.8, r["count"], ha="center", va="bottom", fontsize=6.5, color=INK)
            plotted("fig_difficulty", ts, f"{r['lower_limit_pct']} to {r['upper_limit_pct']}", "share of the set in percent, bar height", share)
            plotted("fig_difficulty", ts, f"{r['lower_limit_pct']} to {r['upper_limit_pct']}", "tasks, number above the bar", int(r["count"]))
        ax.set_title(title, fontsize=8, color=INK)
        ax.set_xticks(range(0, 101, 10))
        ax.set_xlim(-2, 102)
        ax.set_xlabel("Mean pass rate of the task over the panel (%)")
        ax.grid(axis="y", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
    axes[0].set_ylim(0, 56)
    axes[0].set_ylabel("Tasks (% of the set)")
    fig.tight_layout()
    save(fig, "fig_difficulty")



def main() -> None:
    global OUT, COL
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True, help="folder for the figure files (created if it does not exist)")
    ap.add_argument("--data", help="folder for the files figdata_<name>.csv with the plotted values of the seven figures drawn from data")
    a = ap.parse_args()
    need = [R3 / n for n in ("r3_cells.csv", "r3_config_summary.csv", "r3_prompt_effect.csv", "r3_reliability.csv", "r3_bridge.csv",
                             "xb_models.csv")] + [R3.parent / "r3_fb5" / "fig8_difficulty_bins.csv"]
    missing = [str(p.relative_to(ROOT)) for p in need if not p.is_file()]
    if missing:
        raise SystemExit("make_figures.py: input files are missing, nothing was written: " + ", ".join(missing))
    OUT = Path(a.out)
    OUT.mkdir(parents=True, exist_ok=True)
    v1_v2()
    crossbench()
    for f in (overview, construction, protocol, passrates, categories, prompt_effect, stability, bridge, difficulty):
        f()
    COL = True   # column-width variants of three single-panel figures
    for f in (v1_v2, prompt_effect, stability):
        f()
    COL = False
    if a.data:
        write_plotted(Path(a.data))
    print(sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
