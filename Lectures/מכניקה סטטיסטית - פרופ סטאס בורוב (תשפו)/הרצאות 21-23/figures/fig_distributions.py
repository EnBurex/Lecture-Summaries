#!/usr/bin/env python3
"""Compare Bose-Einstein, Fermi-Dirac, and Maxwell-Boltzmann occupation numbers."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=3.6)

fig, ax = plt.subplots()

x_pos = np.linspace(0.16, 4.5, 600)
x_all = np.linspace(-2.5, 4.5, 800)

n_be = 1.0 / (np.exp(x_pos) - 1.0)
n_fd = 1.0 / (np.exp(x_all) + 1.0)
n_mb = np.exp(-x_pos)

# Shade forbidden region for bosons (epsilon < mu)
ax.axvspan(-2.5, 0.0, color="#F3E6E7", alpha=0.55, zorder=0)
ax.axvline(0.0, color=BURGUNDY, linestyle="--", linewidth=1.0, alpha=0.8, zorder=1)

ax.plot(x_pos, n_be, color=BURGUNDY, linewidth=2.1,
        label=heb(r"בוז–איינשטיין $\frac{1}{e^{\beta(\epsilon-\mu)} - 1}$"))
ax.plot(x_all, n_fd, color=NAVY, linewidth=2.1,
        label=heb(r"פרמי–דיראק $\frac{1}{e^{\beta(\epsilon-\mu)} + 1}$"))
ax.plot(x_pos, n_mb, color=SLATE, linestyle="-.", linewidth=1.5,
        label=heb(r"מקסוול–בולצמן $e^{-\beta(\epsilon-\mu)}$"))

# Mark Fermi half-occupation point
ax.scatter([0.0], [0.5], color=NAVY, s=28, zorder=5)
ax.annotate(
    r"$\left(0,\frac{1}{2}\right)$",
    xy=(0.0, 0.5),
    xytext=(-0.78, 0.22),
    fontsize=9.5,
    color=NAVY,
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=0.9, shrinkB=6),
)

# Direct labels for forbidden region and bosonic divergence
ax.text(-1.25, 3.35, heb(r"תחום אסור לבוזונים" + "\n" + r"$\epsilon < \mu$"),
        ha="center", va="center", fontsize=9.5, color=BURGUNDY)
ax.annotate(
    heb(r"התבדרות $\langle n_\epsilon \rangle \to \infty$"),
    xy=(0.30, 2.85),
    xytext=(1.25, 2.40),
    fontsize=9.3,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=0.95, shrinkB=7),
)
ax.axhline(1.0, color=NAVY, linestyle=":", linewidth=0.9, alpha=0.7)
ax.text(-2.35, 1.12, heb(r"חסם פאולי $\langle n_\epsilon \rangle \leq 1$"),
        ha="left", va="bottom", fontsize=8.8, color=NAVY)

ax.set_xlim(-2.5, 4.5)
ax.set_ylim(0.0, 4.6)
ax.set_xlabel(heb(r"אנרגיה יחסית חסרת ממד $\beta(\epsilon - \mu)$"))
ax.set_ylabel(heb(r"מספר האכלוס הממוצע $\langle n_\epsilon \rangle$"))
ax.set_title(heb(r"השוואת התפלגויות האכלוס: בוז–איינשטיין, פרמי–דיראק ובולצמן"))
ax.grid(True)
ax.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.92)

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
plt.close(fig)
print(f"Saved {out_path}")
