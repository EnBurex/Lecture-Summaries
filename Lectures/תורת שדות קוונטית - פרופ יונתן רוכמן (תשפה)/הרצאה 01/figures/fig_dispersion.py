#!/usr/bin/env python3
"""Computed Klein-Gordon / optical-phonon dispersion relation and group velocity."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "axes.edgecolor": "#5A6772",
    "axes.linewidth": 0.8,
    "xtick.color": "#2C353D",
    "ytick.color": "#2C353D",
    "font.size": 9.5,
})

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

x = np.linspace(-3.5, 3.5, 800)  # dimensionless momentum c*p / omega_0
omega = np.sqrt(1.0 + x**2)
omega_massless = np.abs(x)
omega_nr = 1.0 + 0.5 * x**2

x_pos = np.linspace(0.0, 4.0, 500)
vg_rel = x_pos / np.sqrt(1.0 + x_pos**2)
vg_nr = x_pos

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.9), gridspec_kw={"wspace": 0.28})

# --- Panel (a): Dispersion relation ---
ax1.axvspan(-0.85, 0.85, color=OCHRE, alpha=0.08, label=r"Non-relativistic ($cp \ll \omega_0$)")
ax1.plot(x, omega, color=NAVY, lw=2.2, label=r"$\omega(p)/\omega_0 = \sqrt{1 + (cp/\omega_0)^2}$")
ax1.plot(x, omega_massless, color=SLATE, lw=1.3, ls="--", label=r"Massless asymptote $c|p|/\omega_0$")
mask_nr = np.abs(x) <= 2.2
ax1.plot(x[mask_nr], omega_nr[mask_nr], color=BURGUNDY, lw=1.5, ls=":", label=r"Parabolic $1 + \frac{1}{2}(cp/\omega_0)^2$")

ax1.scatter([0.0], [1.0], color=NAVY, s=28, zorder=5)
ax1.annotate(
    r"Mass gap $\omega_0$",
    xy=(0.0, 1.0),
    xytext=(0.75, 0.42),
    fontsize=8.8,
    color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9),
)

ax1.set_xlim(-3.5, 3.5)
ax1.set_ylim(0.0, 4.0)
ax1.set_xlabel(r"$c p / \omega_0$", fontsize=10.5)
ax1.set_ylabel(r"$\omega(p) / \omega_0$", fontsize=10.5)
ax1.set_title(r"(a) Klein–Gordon / Optical-Phonon Dispersion", fontsize=10, color=NAVY, pad=8)
ax1.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax1.legend(loc="upper center", frameon=True, facecolor="white", edgecolor="#D0D7DE", fontsize=8.0)

# --- Panel (b): Group velocity ---
ax2.axhline(1.0, color=OCHRE, lw=1.4, ls="--", label=r"Causal ceiling $v_g = c$")
ax2.plot(x_pos, vg_rel, color=NAVY, lw=2.2, label=r"Relativistic $v_g/c = (cp/\omega_0)/\sqrt{1+(cp/\omega_0)^2}$")
mask_v = x_pos <= 1.35
ax2.plot(x_pos[mask_v], vg_nr[mask_v], color=BURGUNDY, lw=1.6, ls=":", label=r"Non-relativistic $v_{\mathrm{NR}}/c = cp/\omega_0$")

ax2.set_xlim(0.0, 4.0)
ax2.set_ylim(0.0, 1.32)
ax2.set_xlabel(r"$c p / \omega_0$", fontsize=10.5)
ax2.set_ylabel(r"$v_g(p) / c$", fontsize=10.5)
ax2.set_title(r"(b) Group Velocity $v_g = d\omega/dp$", fontsize=10, color=NAVY, pad=8)
ax2.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#D0D7DE", fontsize=8.0)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path}")
