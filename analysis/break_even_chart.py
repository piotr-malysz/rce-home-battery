"""Break-even battery price per household against the 2026 installed price; README chart.

python3 analysis/break_even_chart.py   reads results/c1d/break_even.csv, writes results/c1d/break_even.png
Headline ageing (Naumann LFP, lab), fade valued, 10 years, no subsidy.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
PV_COLOURS = {1.0: "#2a78d6", 1.5: "#eb6834"}
ROWS = [("C1", "C1: self-consumption"), ("C1d", "C1d: delayed charging"), ("C3b", "C3b: forecast MPC")]
MARKET = (1500, 3000)

d = pd.read_csv("results/c1d/break_even.csv")
d = d[(d.model == "naumann_lfp") & (d.scenario == "lab") & (d.valuation == "valued") & (d.years == 10) & ~d.pme2]

fig, ax = plt.subplots(figsize=(11, 3.8))
fig.patch.set_facecolor(SURFACE)
ax.set_facecolor(SURFACE)
ax.axvspan(*MARKET, color="#e4e3df", alpha=0.7, lw=0)
ax.text(
    sum(MARKET) / 2,
    len(ROWS) - 0.45,
    "installed price of a home LFP battery, 2026",
    ha="center",
    va="bottom",
    fontsize=9,
    color=INK2,
)
rng = np.random.default_rng(0)
ticks, labels = [], []
for i, (ctrl, name) in enumerate(ROWS):
    y0 = len(ROWS) - 1 - i
    for j, (pv, colour) in enumerate(PV_COLOURS.items()):
        v = d[(d.controller == ctrl) & (d.pv_sizing == pv)].break_even.to_numpy()
        y = y0 + (0.14 if j == 0 else -0.14)
        ax.scatter(
            v,
            y + rng.uniform(-0.07, 0.07, v.size),
            s=14,
            color=colour,
            alpha=0.55,
            lw=0,
            label=f"PV {pv:g} kWp per MWh of load" if i == 0 else None,
        )
        med = float(np.median(v))
        ax.plot([med, med], [y - 0.12, y + 0.12], color=INK, lw=2)
        ax.text(
            med,
            y + (0.13 if j == 0 else -0.13),
            f"{med:,.0f}",
            fontsize=8.5,
            color=INK,
            va="bottom" if j == 0 else "top",
            ha="center",
            bbox=dict(boxstyle="round,pad=0.15", fc=SURFACE, ec="none", alpha=0.85),
        )
    ticks.append(y0)
    labels.append(f"{name}\n({d[d.controller == ctrl].household.nunique()} households)")
ax.set_yticks(ticks, labels, fontsize=9, color=INK2)
ax.set_xlim(0, 3100)
ax.set_ylim(-0.6, len(ROWS) - 0.1)
ax.set_xlabel(
    "battery price at which the 10-year NPV turns positive, PLN per kWh installed (black: median)",
    fontsize=9,
    color=INK2,
)
ax.grid(axis="x", color=GRID, lw=0.8)
ax.tick_params(axis="x", colors=INK2, labelsize=8.5)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.tick_params(axis="y", length=0)
ax.legend(frameon=False, fontsize=8.5, labelcolor=INK2, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncols=2)
ax.set_title(
    "Break-even battery price per household, headline ageing, no subsidy", loc="left", color=INK, fontsize=12, pad=26
)
fig.tight_layout()
out = Path("results/c1d/break_even.png")
fig.savefig(out, dpi=120, facecolor=SURFACE)
print(f"wrote {out}")
