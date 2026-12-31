#!/usr/bin/env python3
"""
Computed Matplotlib figure for QFT Lecture 3:
Left panel:  Bose-Einstein (zeta = +1) vs Fermi-Dirac (zeta = -1) occupation numbers
             n_zeta(eps) = 1 / (exp(beta*eps) - zeta) obtained from Matsubara sums,
             compared with the classical Boltzmann limit exp(-beta*eps).
Right panel: Single-mode grand potential contribution
             omega_zeta(eps) / T = zeta * ln(1 - zeta * exp(-beta*eps))
             obtained via branch-cut Matsubara contour integration.
"""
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
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
    "xtick.color": "#222222",
    "ytick.color": "#222222",
    "text.color": "#1A1A1A",
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 3.85), gridspec_kw={"wspace": 0.30})

# --- Left Panel: Occupation numbers n_zeta(beta * eps) ---
x_f = np.linspace(-4.0, 4.5, 500)
x_b = np.linspace(0.30, 4.5, 400)
x_c = np.linspace(-0.85, 4.5, 400)

n_f = 1.0 / (np.exp(x_f) + 1.0)
n_b = 1.0 / (np.exp(x_b) - 1.0)
n_c = np.exp(-x_c)

ax1.axvline(0.0, color=SLATE, ls=":", lw=0.9, alpha=0.8)
ax1.axhline(1.0, color=SLATE, ls=":", lw=0.8, alpha=0.6)
ax1.plot(x_b, n_b, color=NAVY, lw=2.0, label=r"Bosons ($\zeta = +1$): $(e^{\beta\varepsilon} - 1)^{-1}$")
ax1.plot(x_f, n_f, color=BURGUNDY, lw=2.0, label=r"Fermions ($\zeta = -1$): $(e^{\beta\varepsilon} + 1)^{-1}$")
ax1.plot(x_c, n_c, color=OCHRE, lw=1.4, ls="--", label=r"Boltzmann limit: $e^{-\beta\varepsilon}$")

ax1.set_title(r"Matsubara Occupation $n_\zeta(\varepsilon) = (e^{\beta\varepsilon} - \zeta)^{-1}$", fontsize=10.5, pad=8, color=NAVY)
ax1.set_xlabel(r"Dimensionless energy $\beta\varepsilon = (\epsilon_{\vec{k}} - \mu)/T$", fontsize=10)
ax1.set_ylabel(r"Mean occupation $n_\zeta(\varepsilon)$", fontsize=10)
ax1.set_xlim(-4.0, 4.5)
ax1.set_ylim(-0.05, 3.2)
ax1.grid(True, ls="--", lw=0.5, alpha=0.35, color=SLATE)
ax1.legend(frameon=True, facecolor="white", edgecolor="#D0D6DC", fontsize=8.3, loc="upper right")
ax1.annotate(
    r"BEC divergence ($\varepsilon \to 0^+$)",
    xy=(0.50, 1.54),
    xytext=(1.35, 1.72),
    fontsize=8.3,
    color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9),
)
ax1.annotate(
    r"Pauli bound $n_F \leq 1$",
    xy=(-2.4, 0.94),
    xytext=(-3.75, 1.52),
    fontsize=8.3,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9),
)

# --- Right Panel: Single-mode grand potential beta * omega_zeta ---
x_fb = np.linspace(0.06, 4.5, 450)
x_ff = np.linspace(-2.5, 4.5, 500)

om_b = np.log(1.0 - np.exp(-x_fb))        # +ln(1 - e^{-x}) < 0
om_f = -np.log(1.0 + np.exp(-x_ff))       # -ln(1 + e^{-x}) < 0
om_c = -np.exp(-x_fb)

ax2.axvline(0.0, color=SLATE, ls=":", lw=0.9, alpha=0.8)
ax2.axhline(0.0, color=SLATE, ls="-", lw=0.7, alpha=0.5)
ax2.plot(x_fb, om_b, color=NAVY, lw=2.0, label=r"Bosons: $+\ln(1 - e^{-\beta\varepsilon})$")
ax2.plot(x_ff, om_f, color=BURGUNDY, lw=2.0, label=r"Fermions: $-\ln(1 + e^{-\beta\varepsilon})$")
ax2.plot(x_fb, om_c, color=OCHRE, lw=1.4, ls="--", label=r"Classical limit: $-e^{-\beta\varepsilon}$")
ax2.plot(np.linspace(-2.5, 0.0, 100), np.linspace(-2.5, 0.0, 100), color=BURGUNDY, lw=1.0, ls=":", alpha=0.7)

ax2.set_title(r"Mode Grand Potential $\beta\Omega_\zeta(\varepsilon) = \zeta\ln(1 - \zeta e^{-\beta\varepsilon})$", fontsize=10.5, pad=8, color=NAVY)
ax2.set_xlabel(r"Dimensionless energy $\beta\varepsilon = (\epsilon_{\vec{k}} - \mu)/T$", fontsize=10)
ax2.set_ylabel(r"$\beta\Omega_\zeta(\varepsilon)$", fontsize=10)
ax2.set_xlim(-2.5, 4.5)
ax2.set_ylim(-3.1, 0.25)
ax2.grid(True, ls="--", lw=0.5, alpha=0.35, color=SLATE)
ax2.legend(frameon=True, facecolor="white", edgecolor="#D0D6DC", fontsize=8.3, loc="lower right")
ax2.annotate(
    "Fermi sea ($\\varepsilon < 0$):\n$\\beta\\Omega_F \\approx \\beta\\varepsilon$",
    xy=(-1.55, -1.73),
    xytext=(-2.35, -0.78),
    fontsize=8.1,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9),
    bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#D0D6DC", alpha=0.95),
)

for ax in (ax1, ax2):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.align_xlabels()
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out_pdf}")
