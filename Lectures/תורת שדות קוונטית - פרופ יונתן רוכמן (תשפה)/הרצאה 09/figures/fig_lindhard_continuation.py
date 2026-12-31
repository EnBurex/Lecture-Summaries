#!/usr/bin/env python3
"""
Figure 3: Fermionic polarization bubble (3D Lindhard function) —
Panel (a): Matsubara axis chi_M(i*omega_m, q) / N(0) (smooth, real, pole-free),
Panel (b): Real-frequency analytic continuation chi^R(omega, q) / N(0) showing
Re chi^R (logarithmic kink at omega = v_F q) and Im chi^R (Landau damping in |omega| < v_F q).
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

# Panel (a): Matsubara axis y = omega_m / (v_F q)
y = np.linspace(0.0, 3.2, 600)
chi_M = np.where(y == 0.0, 1.0, 1.0 - y * np.arctan(1.0 / np.where(y == 0.0, 1.0, y)))
# Discrete Matsubara sample points at a representative temperature 2*pi*T/(v_F q) = 0.25
y_disc = np.arange(0, 13) * 0.25
chi_M_disc = np.where(y_disc == 0.0, 1.0, 1.0 - y_disc * np.arctan(1.0 / np.where(y_disc == 0.0, 1.0, y_disc)))

# Panel (b): Real-frequency axis x = omega / (v_F q)
x = np.linspace(-2.4, 2.4, 1600)
# Avoid exact singularity at |x| = 1
eps_x = 1e-3
chi_R_re = 1.0 - 0.5 * x * np.log(np.abs((x + 1.0) / np.where(np.abs(x - 1.0) < eps_x, eps_x, x - 1.0)))
# Mask tiny spike near |x|=1 cleanly for visual clarity while showing true dip
chi_R_re = np.where(np.abs(np.abs(x) - 1.0) < 0.012, np.nan, chi_R_re)
chi_R_im = np.where(np.abs(x) < 1.0, 0.5 * np.pi * x, 0.0)

# Verify static and dynamic limits
assert np.isclose(chi_M[0], 1.0, atol=1e-6)
assert np.isclose(chi_M[-1], 1.0 / (3.0 * y[-1]**2), rtol=0.08)
print("[fig_lindhard_continuation] Limits verified successfully.")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.10), constrained_layout=True)

# Panel (a): Matsubara axis
ax1.axhline(0, color=SLATE, lw=0.7, ls="--", alpha=0.6)
ax1.plot(y, chi_M, color=NAVY, lw=2.0, label=r"$\chi_M^n(i\omega_m,\vec{q})/N(0)$ (smooth curve)")
ax1.scatter(y_disc, chi_M_disc, s=26, color=OCHRE, edgecolor=NAVY, lw=0.7, zorder=5,
            label=r"Discrete $\omega_m = 2\pi m/\beta$")
ax1.set_title(r"(a) Matsubara Axis: Smooth & Pole-Free", fontsize=10.4, color=NAVY, pad=6)
ax1.set_xlabel(r"$\omega_m / (v_F q)$", fontsize=10.5)
ax1.set_ylabel(r"$\chi_M^n(i\omega_m, \vec{q}) / N(0)$", fontsize=10.5)
ax1.set_xlim(-0.08, 3.2)
ax1.set_ylim(-0.05, 1.15)
ax1.grid(True, color=SLATE, alpha=0.16, lw=0.6)
ax1.legend(loc="upper right", fontsize=8.0, frameon=True, facecolor="white", framealpha=0.92, edgecolor=SLATE)
ax1.annotate(r"Static limit: $N(0)$", xy=(0.0, 1.0), xytext=(0.45, 0.96),
             fontsize=8.3, color=NAVY,
             arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9))
ax1.annotate(r"Dynamic tail: $\sim \frac{v_F^2 q^2}{3\omega_m^2}$",
             xy=(2.1, 1.0 - 2.1 * np.arctan(1.0 / 2.1)), xytext=(1.45, 0.34),
             fontsize=8.3, color=SLATE,
             arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.9))

# Panel (b): Real-frequency analytic continuation
ax2.axhline(0, color=SLATE, lw=0.7, ls="--", alpha=0.6)
ax2.axvline(0, color=SLATE, lw=0.7, ls=":", alpha=0.6)
ax2.axvspan(-1.0, 1.0, color=OCHRE, alpha=0.11, label=r"Particle–hole continuum ($|\omega| < v_F q$)")
ax2.plot(x, chi_R_re, color=NAVY, lw=1.9, label=r"$\operatorname{Re}\chi^R(\omega,\vec{q})/N(0)$")
ax2.plot(x, chi_R_im, color=BURGUNDY, lw=2.0, label=r"$\operatorname{Im}\chi^R(\omega,\vec{q})/N(0)$ (Landau damping)")
ax2.set_title(r"(b) Real Frequency ($i\omega_m \to \omega + i0^+$)", fontsize=10.4, color=BURGUNDY, pad=6)
ax2.set_xlabel(r"$\omega / (v_F q)$", fontsize=10.5)
ax2.set_ylabel(r"$\chi^R(\omega, \vec{q}) / N(0)$", fontsize=10.5)
ax2.set_xlim(-2.4, 2.4)
ax2.set_ylim(-2.15, 2.15)
ax2.grid(True, color=SLATE, alpha=0.16, lw=0.6)
ax2.legend(loc="lower right", fontsize=7.6, frameon=True, facecolor="white", framealpha=0.93, edgecolor=SLATE)
ax2.annotate(r"$\omega = v_F q$", xy=(1.0, 1.57), xytext=(1.25, 1.62),
             fontsize=8.2, color=BURGUNDY,
             arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9))

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
