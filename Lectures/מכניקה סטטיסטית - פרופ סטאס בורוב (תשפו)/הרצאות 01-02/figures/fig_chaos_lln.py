#!/usr/bin/env python3
"""Figure 1: Chaotic trajectory divergence vs. Law of Large Numbers sharpening."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 3.0))

# --- Panel (a): Exponential chaotic divergence vs. integrable linear drift ---
t = np.linspace(0, 4.0, 400)
lam = 0.85
delta0 = 0.05
delta_chaos = delta0 * np.exp(lam * t)
delta_reg = delta0 * (1.0 + 0.35 * t)

ax1.plot(t, delta_chaos, color=BURGUNDY, lw=2.0,
         label=heb(r"מערכת כאוטית $(\|\boldsymbol{\delta}(t)\| = \|\boldsymbol{\delta}(0)\|e^{\lambda t})$"))
ax1.plot(t, delta_reg, color=NAVY, lw=1.8, ls="--",
         label=heb(r"מערכת אינטגרבילית $(N \leq 2)$"))

ax1.set_xlabel(heb(r"זמן $t$"))
ax1.set_ylabel(heb(r"מרחק מסלולים $\|\boldsymbol{\delta}(t)\|$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ רגישות לתנאי התחלה בכאוס"), fontsize=10.5, pad=6)
ax1.set_xlim(0, 4.0)
ax1.set_ylim(0, 1.65)
ax1.grid(True, color=SLATE, alpha=0.22, lw=0.6)
ax1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor=SLATE, fontsize=8.3)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# --- Panel (b): Relative energy fluctuations ~ 1/sqrt(N) (CLT/LLN) ---
logN = np.linspace(0, 24, 400)
N = 10.0 ** logN
rel_fluct = 1.0 / np.sqrt(N)

ax2.loglog(N, rel_fluct, color=NAVY, lw=2.1,
           label=heb(r"$\sigma_E / \langle E \rangle \sim N^{-1/2}$"))

# Highlight mesoscopic vs. thermodynamic limit
ax2.axvspan(1, 1e3, color=BURGUNDY, alpha=0.10)
ax2.axvspan(1e20, 1e24, color=OCHRE, alpha=0.14)

# Mark N ~ 6e23 (Avogadro)
N_av = 6.02e23
ax2.scatter([N_av], [1.0 / np.sqrt(N_av)], color=OCHRE, s=36, zorder=5, edgecolor="white", lw=0.7)
ax2.text(1.4e22, 2.5e-9, heb(r"$N \sim N_A$"), color=OCHRE, fontsize=8.0, ha="center", va="bottom")
ax2.text(3e1, 3e-11, heb("מערכות\nקטנות"), color=BURGUNDY, fontsize=8.5, ha="center", va="bottom")
slope_txt = ax2.text(1.2e12, 3.0e-6, heb(r"תנודות דועכות כ-$N^{-1/2}$"), color=NAVY, fontsize=8.6,
                     ha="center", va="bottom", rotation_mode="anchor")

ax2.set_xlabel(heb(r"מספר חלקיקים $N$"))
ax2.set_ylabel(heb(r"תנודה יחסית $\sigma_E / \langle E \rangle$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ התחדדות הממוצע בגבול $N \to \infty$"), fontsize=10.5, pad=6)
ax2.set_xlim(1, 1e24)
ax2.set_ylim(1e-13, 3.0)
ax2.set_xticks([1e0, 1e6, 1e12, 1e18, 1e24])
ax2.set_yticks([1e0, 1e-4, 1e-8, 1e-12])
ax2.minorticks_off()
ax2.grid(True, color=SLATE, alpha=0.22, lw=0.6)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()

# Compute exact screen-space slope of y = N^{-1/2} on the log-log axes
fig.canvas.draw()
p1 = ax2.transData.transform((1e6, 1e-3))
p2 = ax2.transData.transform((1e18, 1e-9))
slope_angle = np.degrees(np.arctan2(p2[1] - p1[1], p2[0] - p1[0]))
slope_txt.set_rotation(slope_angle)

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
