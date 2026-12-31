#!/usr/bin/env python3
"""Quantitative Zeeman (strong-field / uncoupled basis) energy-level splitting
for hydrogen l=0 and l=1 subshells under V_Z = (e / 2m_e) B (L_z + 2 S_z).
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.55)

fig, (ax0, ax1) = plt.subplots(
    1,
    2,
    figsize=(6.4, 3.55),
    gridspec_kw={"width_ratios": [1.0, 1.52], "wspace": 0.30},
)

b_norm = np.linspace(0.0, 1.0, 200)

# --- Panel (a): l = 0 (2 states -> 2 levels) ---
for y_grid in [-2, -1, 0, 1, 2]:
    ax0.plot(
        [0.0, 1.0],
        [y_grid, y_grid],
        color="#D5DCE2" if y_grid != 0 else SLATE,
        linestyle="--" if y_grid != 0 else ":",
        linewidth=0.65 if y_grid != 0 else 0.9,
        alpha=0.75,
        zorder=1,
    )

levels_l0 = [
    (+1, r"$m=0,\; m_s=+\frac{1}{2}$", NAVY),
    (-1, r"$m=0,\; m_s=-\frac{1}{2}$", NAVY),
]

for coeff, lbl, col in levels_l0:
    ax0.plot(b_norm, coeff * b_norm, color=col, linewidth=2.0, zorder=3)
    ax0.scatter([1.0], [coeff], color=col, s=24, zorder=4)
    ax0.text(1.06, coeff, lbl, color=col, fontsize=8.8, va="center", ha="left")

ax0.set_xlim(0.0, 1.88)
ax0.set_ylim(-2.45, 2.45)
ax0.set_xticks([0.0, 0.5, 1.0])
ax0.set_xticklabels(["0", "0.5", "1"])
ax0.set_yticks([-2, -1, 0, 1, 2])
ax0.spines["bottom"].set_bounds(0.0, 1.0)
ax0.set_xlabel(heb(r"שדה מנורמל $B / B_0$"), x=0.28)
ax0.set_ylabel(heb(r"הסטת האנרגיה $\Delta E_Z / (\mu_B B_0)$"))
ax0.set_title(heb(r"תת-קליפה $l=0$"), pad=9)
ax0.text(0.0, 1.04, "(a)", transform=ax0.transAxes, fontsize=10.5, fontweight="bold")
ax0.spines["top"].set_visible(False)
ax0.spines["right"].set_visible(False)

# --- Panel (b): l = 1 (6 states -> 5 distinct levels, 0 is doubly degenerate) ---
for y_grid in [-2, -1, 0, 1, 2]:
    ax1.plot(
        [0.0, 1.0],
        [y_grid, y_grid],
        color="#D5DCE2",
        linestyle="--",
        linewidth=0.65,
        alpha=0.75,
        zorder=1,
    )

levels_l1 = [
    (+2, r"$(+1,+\frac{1}{2})$", NAVY, 2.0, False),
    (+1, r"$(0,+\frac{1}{2})$", NAVY, 2.0, False),
    (0, r"$(+1,-\frac{1}{2}),\;(-1,+\frac{1}{2})$", BURGUNDY, 2.6, True),
    (-1, r"$(0,-\frac{1}{2})$", NAVY, 2.0, False),
    (-2, r"$(-1,-\frac{1}{2})$", NAVY, 2.0, False),
]

for coeff, lbl, col, lw, is_deg in levels_l1:
    ax1.plot(b_norm, coeff * b_norm, color=col, linewidth=lw, zorder=3)
    ax1.scatter([1.0], [coeff], color=col, s=28 if is_deg else 24, zorder=4)
    if is_deg:
        ax1.text(
            1.06,
            coeff + 0.14,
            lbl,
            color=col,
            fontsize=8.6,
            va="bottom",
            ha="left",
            fontweight="bold",
        )
        ax1.text(
            1.06,
            coeff - 0.16,
            heb("ניוון כפול"),
            color=col,
            fontsize=8.6,
            va="top",
            ha="left",
        )
    else:
        ax1.text(1.06, coeff, lbl, color=col, fontsize=8.8, va="center", ha="left")

ax1.text(
    1.06,
    2.32,
    heb(r"מצבים $(m, m_s)$"),
    color=SLATE,
    fontsize=8.6,
    va="center",
    ha="left",
)

ax1.set_xlim(0.0, 2.18)
ax1.set_ylim(-2.45, 2.45)
ax1.set_xticks([0.0, 0.5, 1.0])
ax1.set_xticklabels(["0", "0.5", "1"])
ax1.set_yticks([-2, -1, 0, 1, 2])
ax1.spines["bottom"].set_bounds(0.0, 1.0)
ax1.set_xlabel(heb(r"שדה מנורמל $B / B_0$"), x=0.24)
ax1.set_title(heb(r"תת-קליפה $l=1$"), pad=9)
ax1.text(0.0, 1.04, "(b)", transform=ax1.transAxes, fontsize=10.5, fontweight="bold")
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
