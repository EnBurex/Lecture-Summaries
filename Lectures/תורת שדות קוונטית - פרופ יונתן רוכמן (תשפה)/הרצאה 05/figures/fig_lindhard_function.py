#!/usr/bin/env python3
"""Computed two-panel plot of the 3D Lindhard polarization bubble:
(a) Euclidean Matsubara frequency Pi(i*Omega_m, q) / N(0) vs Omega_m / (v_F q)
(b) Retarded real-frequency Re Pi^R and Im Pi^R / N(0) vs x = omega / (v_F q)
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10.5,
    "axes.linewidth": 0.9,
})

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 3.9), constrained_layout=True)

# --- Panel (a): Matsubara polarization Pi(i*Omega_m, q) / N(0) ---
y = np.linspace(1e-4, 3.5, 800)
pi_mats = 1.0 - y * np.arctan(1.0 / y)
y_small = np.linspace(0.0, 0.55, 200)
pi_small = 1.0 - (np.pi / 2.0) * y_small
y_large = np.linspace(1.1, 3.5, 200)
pi_large = 1.0 / (3.0 * y_large**2)

ax1.plot(y, pi_mats, color=NAVY, lw=2.2, label=r"$\Pi(i\Omega_m, q)/N(0)$")
ax1.plot(y_small, pi_small, color=OCHRE, lw=1.5, ls="--",
         label=r"Small $|\Omega_m|$: $1 - \frac{\pi}{2}\frac{|\Omega_m|}{v_F q}$")
ax1.plot(y_large, pi_large, color=BURGUNDY, lw=1.5, ls=":",
         label=r"Large $|\Omega_m|$: $\frac{1}{3}(v_F q/\Omega_m)^2$")
ax1.scatter([0.0], [1.0], color=NAVY, s=32, zorder=5)
ax1.annotate(r"Static limit $\Pi(0, q) = N(0)$",
             xy=(0.03, 1.0), xytext=(0.65, 0.96),
             fontsize=9.2, color=NAVY,
             arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9))

ax1.set_xlim(-0.08, 3.5)
ax1.set_ylim(-0.04, 1.12)
ax1.axhline(0, color=SLATE, lw=0.7, alpha=0.6)
ax1.grid(True, ls=":", lw=0.6, color=SLATE, alpha=0.45)
ax1.set_xlabel(r"$y = |\Omega_m| / (v_F q)$")
ax1.set_ylabel(r"$\Pi(i\Omega_m, q) / N(0)$")
ax1.set_title(r"(a) Matsubara frequency $\Pi(i\Omega_m, q)$")
ax1.legend(loc="center right", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D0D6DC", fontsize=8.8)

# --- Panel (b): Retarded polarization Pi^R(omega, q) / N(0) ---
x_left = np.linspace(0.0, 0.996, 600)
x_right = np.linspace(1.004, 2.5, 600)
re_left = 1.0 - 0.5 * x_left * np.log((1.0 + x_left) / (1.0 - x_left))
re_right = 1.0 - 0.5 * x_right * np.log((x_right + 1.0) / (x_right - 1.0))

x_all = np.concatenate([x_left, [1.0], x_right])
im_all = np.where(x_all < 1.0, 0.5 * np.pi * x_all, 0.0)

ax2.axvspan(0.0, 1.0, color=OCHRE, alpha=0.13, label=r"Particle–hole continuum ($x < 1$)")
ax2.plot(x_left, re_left, color=NAVY, lw=2.2, label=r"$\mathrm{Re}\,\Pi^R(\omega, q)/N(0)$")
ax2.plot(x_right, re_right, color=NAVY, lw=2.2)
ax2.plot(x_left, 0.5 * np.pi * x_left, color=BURGUNDY, lw=2.2, ls="-",
         label=r"$\mathrm{Im}\,\Pi^R(\omega, q)/N(0)$")
ax2.plot(x_right, np.zeros_like(x_right), color=BURGUNDY, lw=2.2)
ax2.plot([1.0, 1.0], [0.0, 0.5 * np.pi], color=BURGUNDY, lw=1.2, ls="--", alpha=0.7)
ax2.axvline(1.0, color=SLATE, lw=0.9, ls="--", alpha=0.7)
ax2.axhline(0.0, color=SLATE, lw=0.7, alpha=0.6)

ax2.annotate(r"$\frac{\pi}{2}x$", xy=(0.58, 0.5 * np.pi * 0.58), xytext=(0.24, 1.28),
             fontsize=10, color=BURGUNDY,
             arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9))
ax2.text(1.04, -1.68, r"$x = 1$ ($\omega = v_F q$)", fontsize=8.8, color=SLATE)

ax2.set_xlim(0.0, 2.5)
ax2.set_ylim(-1.85, 1.85)
ax2.grid(True, ls=":", lw=0.6, color=SLATE, alpha=0.45)
ax2.set_xlabel(r"$x = \omega / (v_F q)$")
ax2.set_ylabel(r"$\Pi^R(\omega, q) / N(0)$")
ax2.set_title(r"(b) Real frequency $\Pi^R(\omega, q)$ ($i\Omega_m \to \omega + i0^+$)")
ax2.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D0D6DC", fontsize=8.5)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out_path}")
