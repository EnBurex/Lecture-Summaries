from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from math import factorial
from numpy.polynomial.hermite import hermval
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

def ho_psi(n, x):
    """Normalized 1D harmonic oscillator eigenfunction in units x0 = sqrt(hbar/(m*omega))."""
    c = np.zeros(n + 1)
    c[n] = 1.0
    norm = 1.0 / np.sqrt((2.0**n) * factorial(n) * np.sqrt(np.pi))
    return norm * np.exp(-0.5 * x**2) * hermval(x, c)

# Dimensionless perturbation parameter: V / (hbar*omega) = alpha_t * x_tilde^3
# With x_tilde = (a + a^dag) / sqrt(2), V / (hbar*omega) = (alpha_t / 2^(3/2)) * (a + a^dag)^3
# For |0>: <1|(a+a^dag)^3|0> = 3,  <3|(a+a^dag)^3|0> = sqrt(6)
# c_1 = V_10 / (E0 - E1) = -(alpha_t / 2^(3/2)) * 3
# c_3 = V_30 / (E0 - E3) = -(alpha_t / 2^(3/2)) * sqrt(6) / 3
alpha_t = -0.10
pref = alpha_t / (2.0**1.5)
c1 = -3.0 * pref
c3 = -(np.sqrt(6.0) / 3.0) * pref

x = np.linspace(-3.6, 3.6, 500)
psi0 = ho_psi(0, x)
psi1 = ho_psi(1, x)
psi3 = ho_psi(3, x)

psi_pert_unnorm = psi0 + c1 * psi1 + c3 * psi3
psi_pert = psi_pert_unnorm / np.sqrt(1.0 + c1**2 + c3**2)

fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.85))
fig.subplots_adjust(wspace=0.28)

# Panel (a): Ground-state density shift
ax0 = axes[0]
ax0.plot(x, psi0**2, linestyle="--", color=NAVY, linewidth=1.7, label=r"$|\psi_0^{(0)}(x)|^2$")
ax0.plot(x, psi_pert**2, linestyle="-", color=BURGUNDY, linewidth=2.0, label=r"$|\psi_0^{(0)} + \psi_0^{(1)}|^2$")
ax0.fill_between(x, psi0**2, psi_pert**2, where=(psi_pert**2 > psi0**2), color=OCHRE, alpha=0.22)
ax0.axvline(0.0, color=SLATE, linestyle=":", linewidth=0.9)

ax0.annotate(
    heb("הסטה לצד הרך"),
    xy=(1.25, 0.34),
    xytext=(2.10, 0.48),
    ha="center", fontsize=8.5, color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=5),
)
ax0.set_xlim(-3.3, 3.6)
ax0.set_ylim(0.0, 0.68)
ax0.set_xlabel(r"$x / \sqrt{\hbar/(m\omega)}$")
ax0.set_ylabel(heb("צפיפות הסתברות"))
ax0.set_title(r"(a) " + heb("עיוות מצב היסוד ($E_0^{(1)} = 0$)"), fontsize=9.8, pad=7)
ax0.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9, edgecolor="#D0D7DE", fontsize=8.3)
ax0.grid(True, linestyle=":", alpha=0.35, color=SLATE)

# Panel (b): 2nd-order energy shifts E_n^(2) = -(alpha_t^2 / 8) * (30 n^2 + 30 n + 11)
# Check scaling: (hbar/(2m*omega))^3 / (hbar*omega) = (1/8) * (x0^6 / (hbar*omega))
# so E_n^(2) / (hbar*omega) = -(alpha_t^2 / 8) * (30 n^2 + 30 n + 11)
ax1 = axes[1]
alpha_energy = -0.085  # clear visual shift without crossing levels
ns = np.arange(4)
E0_levels = ns + 0.5
E2_shifts = -(alpha_energy**2 / 8.0) * (30.0 * ns**2 + 30.0 * ns + 11.0)
E_corr = E0_levels + E2_shifts

for idx, n in enumerate(ns):
    lbl0 = r"$E_n^{(0)}$" if idx == 0 else None
    lbl2 = r"$E_n^{(0)} + E_n^{(2)}$" if idx == 0 else None
    ax1.hlines(E0_levels[idx], 0.08, 0.44, colors=NAVY, linestyles="--", linewidth=1.8, label=lbl0)
    ax1.hlines(E_corr[idx], 0.56, 0.92, colors=BURGUNDY, linestyles="-", linewidth=2.1, label=lbl2)
    ax1.plot([0.44, 0.56], [E0_levels[idx], E_corr[idx]], color=SLATE, linewidth=0.9, linestyle=":")
    ax1.text(0.04, E0_levels[idx], rf"$n={n}$", ha="right", va="center", fontsize=8.6, color=NAVY)

# Annotate downward shift on n=3
ax1.annotate(
    "",
    xy=(0.95, E_corr[3]),
    xytext=(0.95, E0_levels[3]),
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.3),
)
ax1.text(0.99, 0.5 * (E0_levels[3] + E_corr[3]), r"$E_3^{(2)} < 0$", ha="left", va="center", fontsize=8.6, color=OCHRE)

ax1.set_xlim(-0.20, 1.35)
ax1.set_ylim(0.0, 4.75)
ax1.set_xticks([0.26, 0.74])
ax1.set_xticklabels([heb("סדר אפס"), heb("כולל סדר שני")], fontsize=9.0)
ax1.set_ylabel(heb(r"אנרגיה $E_n / (\hbar\omega)$"))
ax1.set_title(r"(b) " + heb("הסטת הרמות מסדר שני ($E_n^{(2)} < 0$)"), fontsize=9.8, pad=7)
ax1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9, edgecolor="#D0D7DE", fontsize=8.3)
ax1.grid(True, axis="y", linestyle=":", alpha=0.35, color=SLATE)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
