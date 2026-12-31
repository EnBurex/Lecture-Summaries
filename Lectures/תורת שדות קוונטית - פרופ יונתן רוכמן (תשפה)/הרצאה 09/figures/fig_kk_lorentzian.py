#!/usr/bin/env python3
"""
Figure 1: Exact Kramers-Kronig verification for a damped harmonic oscillator response.
chi(omega) = omega_0^2 / (omega_0^2 - omega^2 - i * gamma * omega)
Computes chi'(omega) and chi''(omega) analytically and verifies chi'(omega) via direct
numerical principal-value integration of chi''(omega') / (omega' - omega).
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
    "font.size": 10,
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
})

omega0 = 1.0
gamma = 0.28

w = np.linspace(-3.0, 3.0, 1200)
chi = omega0**2 / (omega0**2 - w**2 - 1j * gamma * w)
chi_p = np.real(chi)
chi_pp = np.imag(chi)

# Numerical Kramers-Kronig check via symmetric principal-value integration
# P int_{-inf}^{inf} chi''(w')/(w'-w) dw' = int_0^W [chi''(w+u) - chi''(w-u)] / u du
def chi_pp_func(x):
    return np.imag(omega0**2 / (omega0**2 - x**2 - 1j * gamma * x))

w_check = np.linspace(-2.8, 2.8, 45)
u_grid = np.geomspace(1e-6, 400.0, 20000)
chi_p_kk = np.empty_like(w_check)
for idx, wi in enumerate(w_check):
    integrand = (chi_pp_func(wi + u_grid) - chi_pp_func(wi - u_grid)) / u_grid
    chi_p_kk[idx] = (1.0 / np.pi) * np.trapezoid(integrand, u_grid)

chi_p_exact_check = np.real(omega0**2 / (omega0**2 - w_check**2 - 1j * gamma * w_check))
max_err = np.max(np.abs(chi_p_kk - chi_p_exact_check))
print(f"[fig_kk_lorentzian] Max KK reconstruction error: {max_err:.3e}")
assert max_err < 1e-3, f"KK numerical check failed: {max_err}"

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.00), constrained_layout=True)

# Panel (a): Real part chi'(omega) — even, reactive/dispersive
ax1.axhline(0, color=SLATE, lw=0.7, ls="--", alpha=0.7)
ax1.axvline(0, color=SLATE, lw=0.7, ls=":", alpha=0.6)
ax1.axvline(omega0, color=OCHRE, lw=0.9, ls="--", alpha=0.8)
ax1.axvline(-omega0, color=OCHRE, lw=0.9, ls="--", alpha=0.8)
ax1.plot(w, chi_p, color=NAVY, lw=2.0, label=r"Exact $\chi'(\omega) = \operatorname{Re}\chi(\omega)$")
ax1.scatter(w_check, chi_p_kk, s=16, facecolors="none", edgecolors=BURGUNDY, lw=1.0, zorder=5,
            label=r"KK integral $\frac{1}{\pi}\mathcal{P}\!\int \frac{\chi''(\omega')}{\omega'-\omega}\,d\omega'$")
ax1.set_title(r"(a) Reactive Part $\chi'(\omega)$ (Even)", fontsize=10.5, color=NAVY, pad=6)
ax1.set_xlabel(r"$\omega / \omega_0$", fontsize=10.5)
ax1.set_ylabel(r"$\chi'(\omega)$", fontsize=10.5)
ax1.set_xlim(-3.0, 3.0)
ax1.set_ylim(-2.35, 2.65)
ax1.grid(True, color=SLATE, alpha=0.16, lw=0.6)
ax1.legend(loc="upper right", fontsize=8.0, frameon=True, facecolor="white", framealpha=0.92, edgecolor=SLATE)
ax1.annotate(r"$\chi'(0) = 1 > 0$", xy=(0.0, 0.96), xytext=(0.0, 0.14),
             ha="center", va="bottom", fontsize=8.5, color=NAVY,
             arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.95, shrinkA=2, shrinkB=2))

# Panel (b): Imaginary part chi''(omega) — odd, dissipative/absorptive
ax2.axhline(0, color=SLATE, lw=0.7, ls="--", alpha=0.7)
ax2.axvline(0, color=SLATE, lw=0.7, ls=":", alpha=0.6)
ax2.axvline(omega0, color=OCHRE, lw=0.9, ls="--", alpha=0.8)
ax2.axvline(-omega0, color=OCHRE, lw=0.9, ls="--", alpha=0.8)
ax2.fill_between(w[w >= 0], 0, chi_pp[w >= 0], color=OCHRE, alpha=0.18,
                 label=r"Absorption ($\omega>0,\ \chi''>0$)")
ax2.fill_between(w[w <= 0], 0, chi_pp[w <= 0], color=NAVY, alpha=0.12,
                 label=r"Emission ($\omega<0,\ \chi''<0$)")
ax2.plot(w, chi_pp, color=BURGUNDY, lw=2.0, label=r"Dissipative $\chi''(\omega) = \operatorname{Im}\chi(\omega)$")
ax2.set_title(r"(b) Dissipative Part $\chi''(\omega)$ (Odd)", fontsize=10.5, color=BURGUNDY, pad=6)
ax2.set_xlabel(r"$\omega / \omega_0$", fontsize=10.5)
ax2.set_ylabel(r"$\chi''(\omega)$", fontsize=10.5)
ax2.set_xlim(-3.0, 3.0)
ax2.set_ylim(-4.2, 4.2)
ax2.grid(True, color=SLATE, alpha=0.16, lw=0.6)
ax2.legend(loc="upper left", fontsize=8.0, frameon=True, facecolor="white", framealpha=0.92, edgecolor=SLATE)
ax2.annotate(r"$\omega = \pm\omega_0$ ($\gamma/\omega_0 = 0.28$)",
             xy=(omega0, 1.0 / gamma), xytext=(1.25, 2.95),
             fontsize=8.2, color=BURGUNDY,
             arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9))

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
