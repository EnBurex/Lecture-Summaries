#!/usr/bin/env python3
"""Dual variational principles: Maximum Entropy (fixed E) <-> Minimum Energy (fixed S)."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, NAVY_BG, BURGUNDY_BG

setup_hebrew_mpl(font_size=10.0)

# Exact dimensionless model: ideal gas split by movable partition at x in (0, 1)
# S(E, x) = (3/2) ln(E) + ln(4 x (1 - x))
# E(S, x) = exp((2/3) S) * (4 x (1 - x))^(-2/3)
x = np.linspace(0.12, 0.88, 400)
E0 = 2.0
x0 = 0.5
S0 = 1.5 * np.log(E0)  # S(E0, x0)


def S_of(E, xv):
    return 1.5 * np.log(E) + np.log(4.0 * xv * (1.0 - xv))


def E_of(S, xv):
    return np.exp((2.0 / 3.0) * S) * (4.0 * xv * (1.0 - xv)) ** (-2.0 / 3.0)


fig = plt.figure(figsize=(6.5, 3.65))
gs = GridSpec(2, 2, width_ratios=[1.18, 1.0], height_ratios=[1.0, 1.0], wspace=0.34, hspace=0.36)

# --- Panel (a): (x, E) plane with iso-entropy contours & constant-E slice ---
ax_a = fig.add_subplot(gs[:, 0])

# Family of iso-entropy contours
S_levels = [S0 - 0.52, S0 - 0.25, S0, S0 + 0.26, S0 + 0.52]
for s_val in S_levels:
    e_curve = E_of(s_val, x)
    if np.isclose(s_val, S0):
        ax_a.plot(x, e_curve, color=BURGUNDY, lw=2.2, zorder=4, label=heb(r"עקומת $S = S_0$"))
    else:
        ax_a.plot(x, e_curve, color=SLATE, lw=0.95, alpha=0.55, zorder=2)

# Clean arrow in open upper-center cavity indicating direction of increasing entropy S
ax_a.annotate(
    "",
    xy=(0.50, 3.55),
    xytext=(0.50, 2.78),
    arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=1.3, shrinkA=0, shrinkB=0),
    zorder=5,
)
ax_a.text(
    0.535,
    3.17,
    heb(r"עליית $S$"),
    color=SLATE,
    fontsize=8.8,
    ha="left",
    va="center",
    bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.2),
    zorder=6,
)

# Horizontal constant-energy line E = E0
ax_a.axhline(E0, color=NAVY, lw=1.8, ls="--", zorder=3, label=heb(r"חתך $E = E_0$"))

# Tangency / equilibrium point
ax_a.scatter([x0], [E0], color=OCHRE, edgecolor="white", s=58, lw=1.1, zorder=6)
ax_a.plot([x0, x0], [0.95, E0], color=OCHRE, lw=1.0, ls=":", zorder=3)
ax_a.annotate(
    heb(r"שיווי משקל $(x_0, E_0)$"),
    xy=(x0, E0),
    xytext=(0.50, 1.24),
    color=OCHRE,
    fontsize=9.0,
    fontweight="bold",
    ha="center",
    va="top",
    bbox=dict(facecolor="white", alpha=0.90, edgecolor="none", pad=1.5),
    arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=1.1, shrinkA=2, shrinkB=7),
    zorder=7,
)

ax_a.set_xlim(0.10, 0.94)
ax_a.set_ylim(0.95, 3.75)
ax_a.set_xticks([0.2, 0.5, 0.8])
ax_a.set_xticklabels(["0.2", "$x_0$", "0.8"])
ax_a.set_yticks([1.0, 2.0, 3.0])
ax_a.set_yticklabels(["1", "$E_0$", "3"])
ax_a.set_xlabel(heb(r"אילוץ פנימי $x$"))
ax_a.set_ylabel(heb(r"אנרגיה פנימית $E$"))
ax_a.set_title(heb(r"$\mathrm{(a)}$ קווי שווה-אנטרופיה והשקה ב-$x_0$"), pad=7)
ax_a.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=8.5)
ax_a.grid(True, alpha=0.22, lw=0.6)

# --- Panel (b): S(E0, x) at fixed E = E0 (Maximum Entropy) ---
ax_b = fig.add_subplot(gs[0, 1])
S_slice = S_of(E0, x)
ax_b.plot(x, S_slice, color=NAVY, lw=2.1, zorder=4)
ax_b.fill_between(x, S_slice.min() - 0.12, S_slice, color=NAVY_BG, alpha=0.75, zorder=1)
ax_b.axvline(x0, color=OCHRE, lw=1.0, ls=":", zorder=2)
ax_b.scatter([x0], [S0], color=OCHRE, edgecolor="white", s=46, lw=1.0, zorder=5)

# Evolution arrows climbing toward maximum
ax_b.annotate(
    "",
    xy=(0.41, S_of(E0, 0.41) + 0.05),
    xytext=(0.24, S_of(E0, 0.24) + 0.05),
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.1, connectionstyle="arc3,rad=-0.12"),
)
ax_b.annotate(
    "",
    xy=(0.59, S_of(E0, 0.59) + 0.05),
    xytext=(0.76, S_of(E0, 0.76) + 0.05),
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.1, connectionstyle="arc3,rad=0.12"),
)
ax_b.text(
    x0,
    S0 - 0.34,
    r"$\left(\frac{\partial^2 S}{\partial x^2}\right)_{E} < 0$",
    color=NAVY,
    fontsize=9.0,
    ha="center",
    va="top",
    bbox=dict(facecolor="white", alpha=0.88, edgecolor="none", pad=1.5),
    zorder=6,
)

ax_b.set_xlim(0.10, 0.90)
ax_b.set_ylim(S_slice.min() - 0.10, S0 + 0.24)
ax_b.set_xticks([0.2, 0.5, 0.8])
ax_b.set_xticklabels(["", "", ""])
ax_b.set_ylabel(r"$S(E_0, x)$")
ax_b.set_title(heb(r"$\mathrm{(b)}$ מקסימום $S$ ב-$E$ קבועה"), pad=6)
ax_b.grid(True, alpha=0.22, lw=0.6)

# --- Panel (c): E(S0, x) at fixed S = S0 (Minimum Energy) ---
ax_c = fig.add_subplot(gs[1, 1])
E_slice = E_of(S0, x)
ax_c.plot(x, E_slice, color=BURGUNDY, lw=2.1, zorder=4)
ax_c.fill_between(x, E_slice, 3.65, color=BURGUNDY_BG, alpha=0.75, zorder=1)
ax_c.axvline(x0, color=OCHRE, lw=1.0, ls=":", zorder=2)
ax_c.scatter([x0], [E0], color=OCHRE, edgecolor="white", s=46, lw=1.0, zorder=5)

ax_c.text(
    x0,
    E0 + 0.62,
    r"$\left(\frac{\partial^2 E}{\partial x^2}\right)_{S} > 0$",
    color=BURGUNDY,
    fontsize=9.0,
    ha="center",
    va="bottom",
    bbox=dict(facecolor="white", alpha=0.88, edgecolor="none", pad=1.5),
    zorder=6,
)

ax_c.set_xlim(0.10, 0.90)
ax_c.set_ylim(1.70, 3.60)
ax_c.set_xticks([0.2, 0.5, 0.8])
ax_c.set_xticklabels(["0.2", "$x_0$", "0.8"])
ax_c.set_xlabel(heb(r"אילוץ פנימי $x$"))
ax_c.set_ylabel(r"$E(S_0, x)$")
ax_c.set_title(heb(r"$\mathrm{(c)}$ מינימום $E$ ב-$S$ קבועה"), pad=6)
ax_c.grid(True, alpha=0.22, lw=0.6)

fig.align_ylabels([ax_b, ax_c])

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
