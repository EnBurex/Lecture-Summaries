"""Computed massive Dirac dispersion (with 2m gap) and upper/lower spinor weight crossover."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10,
    "axes.labelsize": 10.5,
    "axes.titlesize": 11,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.8))

# --- Panel 1: Massive Dirac dispersion vs massless Weyl & non-relativistic parabola ---
x = np.linspace(-3.2, 3.2, 500)
E = np.sqrt(x**2 + 1.0)
x_nr = np.linspace(-1.45, 1.45, 250)
E_nr = 1.0 + 0.5 * x_nr**2

ax1.plot(x, E, color=NAVY, lw=2.2, label=r"$E_p = +\sqrt{p^2 + m^2}$")
ax1.plot(x, -E, color=BURGUNDY, lw=2.2, label=r"$-E_p = -\sqrt{p^2 + m^2}$")
ax1.plot(x, np.abs(x), color=SLATE, lw=1.1, ls="--", label=r"Weyl limit $\pm |p|$")
ax1.plot(x, -np.abs(x), color=SLATE, lw=1.1, ls="--")
ax1.plot(x_nr, E_nr, color=OCHRE, lw=1.4, ls=":", label=r"Non-rel. $\pm(m + p^2/2m)$")
ax1.plot(x_nr, -E_nr, color=OCHRE, lw=1.4, ls=":")

# Shaded mass gap band [-m, +m]
ax1.axhspan(-1.0, 1.0, color=OCHRE, alpha=0.09)
ax1.axhline(0, color=SLATE, lw=0.7, alpha=0.6)
ax1.axvline(0, color=SLATE, lw=0.7, alpha=0.6)

# Double-headed gap arrow at p/m = 0
ax1.annotate(
    "", xy=(0.0, 0.96), xytext=(0.0, -0.96),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.6),
)
ax1.text(0.18, 0.0, r"Gap $2m$", color=OCHRE, fontsize=10, fontweight="bold",
         va="center", bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.85))

ax1.set_xlim(-3.2, 3.2)
ax1.set_ylim(-3.6, 4.75)
ax1.set_xlabel(r"Momentum $p / m$")
ax1.set_ylabel(r"Energy $E / m$")
ax1.set_title(r"Massive Dirac Dispersion ($m > 0$)", fontweight="bold")
ax1.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax1.legend(loc="upper center", ncol=2, fontsize=7.8, frameon=True, framealpha=0.95, edgecolor="#CCCCCC", columnspacing=0.9, handlelength=1.6)

# --- Panel 2: Spinor component weights for positive-energy state chi_+(p), eta_+(p) ---
p_pos = np.linspace(0, 6.0, 400)
E_pos = np.sqrt(p_pos**2 + 1.0)
w_upper = 0.5 * (1.0 + 1.0 / E_pos)   # c_+^2 / 2
w_lower = 0.5 * (1.0 - 1.0 / E_pos)   # c_-^2 / 2
bar_scalar = 1.0 / E_pos              # \bar{\chi}_+ \chi_+ = m / E_p

ax2.plot(p_pos, w_upper, color=NAVY, lw=2.2, label=r"Upper $c_+^2/2 = \frac{1}{2}(1 + m/E_p)$")
ax2.plot(p_pos, w_lower, color=BURGUNDY, lw=2.2, label=r"Lower $c_-^2/2 = \frac{1}{2}(1 - m/E_p)$")
ax2.plot(p_pos, bar_scalar, color=OCHRE, lw=1.6, ls="--", label=r"Scalar $\bar{\chi}_+\chi_+ = m/E_p$")
ax2.axhline(0.5, color=SLATE, lw=1.0, ls=":", alpha=0.8)
ax2.text(5.88, 0.485, r"Weyl limit $1/2$", color=SLATE, fontsize=8.6, ha="right", va="top")

ax2.annotate(
    r"Rest ($p=0$): pure $u$", xy=(0.06, 1.00), xytext=(0.75, 1.035),
    fontsize=8.3, color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
)

ax2.set_xlim(0.0, 6.0)
ax2.set_ylim(-0.04, 1.12)
ax2.set_xlabel(r"Momentum $|\vec{p}| / m$")
ax2.set_ylabel(r"Component Weight / Bilinear")
ax2.set_title(r"Spinor Mixing: Rest $\to$ Ultra-Relativistic", fontweight="bold")
ax2.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax2.legend(loc="upper right", fontsize=8.0, frameon=True, framealpha=0.95, edgecolor="#CCCCCC")

fig.align_xlabels()
fig.tight_layout(w_pad=2.2)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
print(f"Saved {out}")
