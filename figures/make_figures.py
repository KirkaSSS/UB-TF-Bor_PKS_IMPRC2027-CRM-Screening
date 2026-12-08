"""Draw the three figures of the IMPRC 2027 paper.

Usage:  python figures/make_figures.py path/to/crm_screening_oxides.csv
        (the CSV is written by crm_screening.py)
Writes fig_concept.png, fig_algorithm.png and fig_crm_screening.png next to this script.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent
plt.rcParams.update({
    "font.size": 7, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out",
    "legend.frameon": False, "savefig.dpi": 400, "savefig.bbox": "tight",
})

GOAL = {"O": "#2f6db3", "A": "#7b4fa6", "S": "#1b7f5a"}   # optimization, automation, sustainability
HL = "#c2571a"                                              # this work
CLS = {"minor-metal CRM": "#c2571a", "bulk CRM only": "#9aa7b8", "no CRM": "#1b7f5a"}


# ---------------------------------------------------------------- schematic helpers
def box(ax, x, y, w, h, hl=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06",
                                fc="#fbeee6" if hl else "white", ec=HL if hl else "0.3",
                                lw=1.3 if hl else 0.8, zorder=2))


def arrow(ax, p0, p1, color="0.35", ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=8, color=color,
                                 lw=1.0, ls=ls, zorder=1, shrinkA=0, shrinkB=0))


def chip(ax, x, y, g):
    ax.text(x, y, g, ha="center", va="center", fontsize=7, color="white", fontweight="bold", zorder=4,
            bbox=dict(boxstyle="round,pad=0.18", fc=GOAL[g], ec="none"))


def card(ax, x, y, w, h, title, lines, chips=(), hl=False, mono=False, count=None):
    box(ax, x, y, w, h, hl)
    ax.text(x + 0.1, y + h - 0.14, title, fontsize=7, fontweight="bold", va="top", color=HL if hl else "black")
    ax.text(x + 0.1, y + h - 0.62, lines, fontsize=7, va="top", color="0.25", linespacing=1.2,
            family="DejaVu Sans Mono" if mono else None)
    for k, g in enumerate(chips):
        chip(ax, x + 0.25 + 0.45 * k, y + 0.24, g)
    if count:
        ax.text(x + w - 0.1, y + 0.1, count, fontsize=7, ha="right", va="bottom", color=HL, fontweight="bold")


def serpentine_arrows(ax, xs, yt, yb, w, h):
    arrow(ax, (xs[0] + w, yt + h / 2), (xs[1], yt + h / 2))
    arrow(ax, (xs[1] + w, yt + h / 2), (xs[2], yt + h / 2))
    arrow(ax, (xs[2] + w / 2, yt), (xs[2] + w / 2, yb + h))
    arrow(ax, (xs[2], yb + h / 2), (xs[1] + w, yb + h / 2))
    arrow(ax, (xs[1], yb + h / 2), (xs[0] + w, yb + h / 2))


# ---------------------------------------------------------------- Figure 1: concept
def fig_concept():
    fig, ax = plt.subplots(figsize=(4.95, 2.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.3); ax.axis("off")
    w, h, xs, yt, yb = 3.1, 1.75, [0.0, 3.45, 6.9], 3.05, 0.45
    top = [("Ore characterisation", "geometallurgical\nML models", ["O"]),
           ("Pre-concentration", "sensor-based\nsorting", ["A", "S"]),
           ("Grinding & flotation", "soft sensors, froth\nvision, PIML", ["O", "A"])]
    bot = [("Plant operation", "LLM-based agents,\ndecision support", ["A"]),
           ("Recycling", "waste-stream models,\nCRM recovery", ["S"]),
           ("Materials design", "ML screening\n+ CRM filter", ["S"])]
    for (t, s, g), x in zip(top, xs):
        card(ax, x, yt, w, h, t, s, g)
    for i, ((t, s, g), x) in enumerate(zip(bot, xs[::-1])):
        card(ax, x, yb, w, h, t, s, g, hl=(i == 2))
    serpentine_arrows(ax, xs, yt, yb, w, h)
    arrow(ax, (xs[0] + 0.5, yb + h), (xs[0] + 0.5, yt), color=HL, ls="--")
    ax.text(xs[0] + 0.62, (yb + h + yt) / 2, "fewer CRMs needed", fontsize=7, color=HL, va="center")
    ax.text(6.0, (yb + h + yt) / 2, "AI layer: data → model → decision", fontsize=7, color="0.35",
            ha="center", va="center", style="italic")
    ax.text(xs[0] + w, yb - 0.22, "this work (Sec. 3.2)", fontsize=7, color=HL, ha="right", va="center")
    for k, (g, lab) in enumerate([("O", "optimization"), ("A", "automation"), ("S", "sustainability")]):
        x0 = 3.3 + k * 2.25
        chip(ax, x0, 5.15, g); ax.text(x0 + 0.25, 5.15, lab, fontsize=7, va="center")
    fig.savefig(OUT / "fig_concept.png"); plt.close(fig)


# ---------------------------------------------------------------- Figure 2: algorithm
def fig_algorithm(counts):
    fig, ax = plt.subplots(figsize=(4.95, 2.45))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.0); ax.axis("off")
    steps = [("1  Load predictions", "pd.read_excel(xlsx)", f"{counts['all']} entries"),
             ("2  Parse formulas", 'parse("LiScP2O7")\n→ {Li,Sc,P,O}', "element sets"),
             ("3  Keep oxides", '"O" in els, no\nF,Cl,Br,I,N,S,H', f"{counts['oxides']} entries"),
             ("4  Weak-field filter", "Dq/B + σ < 2.3\n(Eq. 1)", f"{counts['weak']} entries"),
             ("5  Tag CRMs", "els ∩ CRM_EU\n(2024/1252)", "CRM set"),
             ("6  Classify & count", "minor/bulk/none\nvalue_counts()", counts["classes"])]
    w, h, xs, ys = 3.0, 1.75, [0.05, 3.5, 6.95], [2.75, 0.3]
    pos = [(xs[0], ys[0]), (xs[1], ys[0]), (xs[2], ys[0]), (xs[2], ys[1]), (xs[1], ys[1]), (xs[0], ys[1])]
    for i, ((t, c, n), (x, y)) in enumerate(zip(steps, pos)):
        card(ax, x, y, w, h, t, c, hl=(i == 5), mono=True, count=n)
    serpentine_arrows(ax, xs, ys[0], ys[1], w, h)
    ax.text(xs[0], 4.95, "Input: DqBpredictor output of Kumar et al. [7]", fontsize=7, color="0.35", va="top")
    fig.savefig(OUT / "fig_algorithm.png"); plt.close(fig)


# ---------------------------------------------------------------- Figure 3: results
def fig_results(ox):
    REE = {"Y", "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}
    w = ox[ox.weak_conf]
    names = {"P": "P (phosphate)", "Mg": "Mg", "Nb": "Nb", "REE": "REE (incl. Y)", "Ti": "Ti", "Sb": "Sb",
             "Sc": "Sc", "Sr": "Sr", "Ba": "Ba (baryte)", "Li": "Li", "Ta": "Ta", "Hf": "Hf",
             "Al": "Al (bauxite)", "W": "W"}
    minor = {"Nb", "REE", "Sb", "Sc", "Ta", "Hf", "W"}
    els = w["elements"].str.split(" ")
    has = lambda e, k: bool(set(e) & REE) if k == "REE" else k in e
    freq = pd.Series({k: 100 * els.apply(lambda e: has(e, k)).mean() for k in names}).sort_values()

    fig, (a, b) = plt.subplots(1, 2, figsize=(4.95, 2.45), gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.55})
    order = ["minor-metal CRM", "bulk CRM only", "no CRM"]
    a.hist([ox[ox.cls == k]["Predicted Dq/B"] for k in order], bins=np.arange(1.5, 3.35, 0.05), stacked=True,
           color=[CLS[k] for k in order], label=order, edgecolor="white", linewidth=0.2)
    a.set_ylim(0, 640)
    a.axvline(2.3, ls="--", color="0.25", lw=0.8)
    a.text(2.26, 625, "weak field", ha="right", va="top", fontsize=7, color="0.25")
    a.text(2.34, 625, "strong", ha="left", va="top", fontsize=7, color="0.25")
    a.set_xlabel("Predicted $Dq/B$"); a.set_ylabel("Oxide entries"); a.margins(x=0.02)
    hd, lb = a.get_legend_handles_labels()
    fig.legend(hd, lb, fontsize=7, loc="lower left", bbox_to_anchor=(0.08, 0.97), ncol=3,
               handlelength=1, columnspacing=1.2)
    b.barh(range(len(freq)), freq.values, height=0.7,
           color=[CLS["minor-metal CRM"] if k in minor else CLS["bulk CRM only"] for k in freq.index])
    b.set_yticks(range(len(freq))); b.set_yticklabels([names[k] for k in freq.index])
    b.set_xlabel("Weak-field candidates\ncontaining it (%)"); b.margins(y=0.02)
    for ax_, letter, dx in ((a, "a", -0.18), (b, "b", -0.55)):
        ax_.text(dx, 1.02, letter, transform=ax_.transAxes, fontsize=9, fontweight="bold", va="bottom")
    fig.savefig(OUT / "fig_crm_screening.png"); plt.close(fig)


if __name__ == "__main__":
    csv = sys.argv[1] if len(sys.argv) > 1 else "crm_screening_oxides.csv"
    ox = pd.read_csv(csv)
    w = ox[ox.weak_conf]
    vc = w.cls.value_counts()
    counts = {"all": 6059, "oxides": len(ox), "weak": len(w),
              "classes": f"{vc.get('minor-metal CRM', 0)}/{vc.get('bulk CRM only', 0)}/{vc.get('no CRM', 0)}"}
    fig_concept()
    fig_algorithm(counts)
    fig_results(ox)
    print("figures written to", OUT)
