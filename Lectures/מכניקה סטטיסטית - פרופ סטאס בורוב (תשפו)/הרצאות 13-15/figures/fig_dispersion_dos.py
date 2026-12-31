#!/usr/bin/env python3
"""Figure: Real crystal acoustic dispersion vs. Debye linear model and Debye DOS."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, OCHRE_BG

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.25)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.25))
fig.subplots_adjust(wspace=0.42)

# ------------------------------------------------------------------------------
# Panel (a): Dispersion relation omega(k)
# ------------------------------------------------------------------------------
k_bz = np.pi  # Brillouin zone boundary pi/a (a = 1)
# Choose k_D slightly inside or near pi/a (in 3D simple cubic, k_D = (6*pi^2)^(1/3)/a ~ 3.898/a > pi/a,
# while on the board k_D is drawn inside the physical atomic cutoff k_max = pi/a for clarity).
# We show k_max = 1.18 * k_D so the hatched forbidden region is clearly visible outside the Debye sphere.
k_D = 1.0
k_cut = 1.25
c = 1.0

k_full = np.linspace(-k_cut, k_cut, 500)
# Realistic 1D-like acoustic dispersion peaking smoothly at |k| = k_cut
omega_real = (2.0 * c * k_cut / np.pi) * np.abs(np.sin(np.pi * k_full / (2.0 * k_cut)))

k_debye = np.linspace(-k_D, k_D, 300)
omega_debye = c * np.abs(k_debye)

# Forbidden regions |k| > k_cut
ax1.axvspan(k_cut, 1.55, facecolor="#ECEFF2", edgecolor=SLATE, hatch="///", linewidth=0.5, alpha=0.85)
ax1.axvspan(-1.55, -k_cut, facecolor="#ECEFF2", edgecolor=SLATE, hatch="///", linewidth=0.5, alpha=0.85)
ax1.axvline(k_cut, color=SLATE, linewidth=0.9)
ax1.axvline(-k_cut, color=SLATE, linewidth=0.9)

ax1.plot(k_full, omega_real, color=NAVY, linewidth=2.0, label=heb(r"פיזור גבישי אמיתי $\omega(k)$"))
ax1.plot(k_debye, omega_debye, color=BURGUNDY, linewidth=1.9, linestyle="--", label=heb(r"קירוב דיביי $\omega = c|k|$"))

# Cutoff dashed guides
ax1.plot([k_D, k_D], [0, c * k_D], color=BURGUNDY, linestyle=":", linewidth=1.1)
ax1.plot([-k_D, -k_D], [0, c * k_D], color=BURGUNDY, linestyle=":", linewidth=1.1)
ax1.plot([-k_D, k_D], [c * k_D, c * k_D], color=BURGUNDY, linestyle=":", linewidth=1.0)
ax1.scatter([k_D, -k_D], [c * k_D, c * k_D], color=BURGUNDY, s=22, zorder=5)

ax1.axhline(0, color="black", linewidth=0.7)
ax1.axvline(0, color="black", linewidth=0.7)

ax1.set_xlim(-1.55, 1.55)
ax1.set_ylim(0, 1.32)
ax1.set_xticks([-k_D, 0, k_D])
ax1.set_xticklabels([r"$-k_D$", r"$0$", r"$k_D$"])
ax1.set_yticks([0, c * k_D])
ax1.set_yticklabels([r"$0$", r"$\omega_D$"])
ax1.set_xlabel(heb(r"וקטור גל $k$"))
ax1.set_ylabel(heb(r"תדירות $\omega$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ יחס הנפיצה וקיטעון דיביי"), pad=8)
ax1.legend(loc="upper center", frameon=True, facecolor="white", framealpha=0.95, edgecolor="#D0D7DE", fontsize=8.2)
ax1.grid(True, linestyle=":", alpha=0.55)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# Annotate forbidden zone cleanly
ax1.text(
    1.40, 0.35, heb("תחום\nאסור"),
    ha="center", va="center", fontsize=8.0, color=SLATE,
    bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.88),
)

# ------------------------------------------------------------------------------
# Panel (b): Debye Density of States D(omega)
# ------------------------------------------------------------------------------
w_in = np.linspace(0, 1.0, 300)
dos_in = w_in**2
w_out = np.linspace(1.0, 1.42, 80)

ax2.fill_between(w_in, 0, dos_in, color=OCHRE_BG, edgecolor="none", alpha=0.95)
ax2.plot(w_in, dos_in, color=NAVY, linewidth=2.2, label=heb(r"$D(\omega) = \frac{3V}{2\pi^2 c^3}\omega^2$"))
ax2.plot([1.0, 1.0], [0, 1.0], color=BURGUNDY, linestyle="--", linewidth=1.4)
ax2.plot(w_out, np.zeros_like(w_out), color=NAVY, linewidth=2.0)
ax2.scatter([1.0], [1.0], color=BURGUNDY, s=24, zorder=5)

ax2.annotate(
    heb(r"שטח כולל") + "\n" + r"$\int_0^{\omega_D} D(\omega)\,d\omega = 3N$",
    xy=(0.74, 0.26), xytext=(0.36, 0.72),
    ha="center", va="center", fontsize=8.2, color=OCHRE,
    bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="none", alpha=0.88),
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.0, shrinkB=4),
)
ax2.annotate(
    heb(r"קיטעון $\omega_D$"),
    xy=(1.0, 0.85), xytext=(1.22, 0.68),
    ha="center", va="center", fontsize=8.3, color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=5),
)

ax2.set_xlim(0, 1.42)
ax2.set_ylim(0, 1.25)
ax2.set_xticks([0, 1.0])
ax2.set_xticklabels([r"$0$", r"$\omega_D$"])
ax2.set_yticks([0, 1.0])
ax2.set_yticklabels([r"$0$", r"$D(\omega_D)$"])
ax2.set_xlabel(heb(r"תדירות $\omega$"))
ax2.set_ylabel(heb(r"צפיפות מצבים $D(\omega)$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ צפיפות המצבים במודל דיביי"), pad=8)
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.95, edgecolor="#D0D7DE", fontsize=8.4)
ax2.grid(True, linestyle=":", alpha=0.55)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out}")
