#!/usr/bin/env python3
"""Computed two-panel plot of RPA boson dispersion & Landau damping:
(a) (omega, q) dispersion plane: bare mode, mass-renormalized mode, particle-hole continuum (omega < v_F q)
(b) Boson spectral function -Im D_RPA^R(omega, q) for undamped (q < q_c) vs Landau-damped (q > q_c) momenta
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

# Dimensionless model parameters (units where v_F = 1, m = 1)
vF = 1.0
c = 0.42          # boson velocity c < v_F
m_bare = 1.0
lam2_N0 = 0.24    # lambda^2 * N(0) < m^2 -> m_tilde ~ 0.872
m_tilde = np.sqrt(m_bare**2 - lam2_N0)

q_c = m_tilde / np.sqrt(vF**2 - c**2)
w_c = vF * q_c

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 3.9), constrained_layout=True)

# --- Panel (a): (omega, q) plane ---
q_grid = np.linspace(0.0, 2.2, 600)
w_bare = np.sqrt((c * q_grid)**2 + m_bare**2)
w_ren = np.sqrt((c * q_grid)**2 + m_tilde**2)
w_ph = vF * q_grid

# Fill particle-hole continuum omega < v_F q
ax1.fill_between(q_grid, 0.0, w_ph, color=OCHRE, alpha=0.16,
                 label=r"Particle–hole continuum ($\omega < v_F q$)")
ax1.plot(q_grid, w_ph, color=OCHRE, lw=1.6, ls="-")

# Bare dispersion
ax1.plot(q_grid, w_bare, color=SLATE, lw=1.5, ls="--",
         label=r"Bare: $\sqrt{c^2 q^2 + m^2}$")

# Renormalized dispersion: solid outside continuum, dashed burgundy inside
mask_out = q_grid <= q_c
mask_in = q_grid >= q_c
ax1.plot(q_grid[mask_out], w_ren[mask_out], color=NAVY, lw=2.4,
         label=r"Undamped mode ($\omega > v_F q$)")
ax1.plot(q_grid[mask_in], w_ren[mask_in], color=BURGUNDY, lw=2.3, ls="-.",
         label=r"Landau-damped mode ($\omega < v_F q$)")

# Mark entry point q_c
ax1.scatter([q_c], [w_c], color=BURGUNDY, s=42, zorder=6)
ax1.annotate(r"Entry $(q_c, v_F q_c)$", xy=(q_c, w_c), xytext=(q_c - 0.42, w_c + 0.44),
             fontsize=9.0, color=BURGUNDY,
             bbox=dict(facecolor="white", edgecolor="none", pad=1.2, alpha=0.85),
             arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9))

# Mass softening arrow at q=0
ax1.annotate("", xy=(0.04, m_tilde + 0.01), xytext=(0.04, m_bare - 0.01),
             arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1))
ax1.text(0.09, 0.915, r"$m \to \tilde{m}$", fontsize=8.8, color=NAVY)
ax1.text(1.42, 1.62, r"$\omega = v_F q$", fontsize=9.5, color=OCHRE, rotation=37)
ax1.text(1.30, 0.35, "Dissipative\n(Landau damping)", fontsize=9.0, color="#8C4B16",
         ha="center")

# Mark the two slice momenta shown in Panel (b)
q1, q2 = 0.50, 1.75
ax1.axvline(q1, color=NAVY, lw=0.85, ls=":", alpha=0.65)
ax1.axvline(q2, color=BURGUNDY, lw=0.85, ls=":", alpha=0.65)
ax1.text(q1, 0.08, r"$q_1$", color=NAVY, fontsize=9.0, ha="center",
         bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.8))
ax1.text(q2, 0.08, r"$q_2$", color=BURGUNDY, fontsize=9.0, ha="center",
         bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.8))

ax1.set_xlim(0.0, 2.15)
ax1.set_ylim(0.0, 2.05)
ax1.grid(True, ls=":", lw=0.6, color=SLATE, alpha=0.4)
ax1.set_xlabel(r"Momentum $q$ (units of $m/v_F$)")
ax1.set_ylabel(r"Frequency $\omega$ (units of $m$)")
ax1.set_title(r"(a) Collective mode dispersion ($c / v_F = 0.42$)")
ax1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D0D6DC", fontsize=8.1)

# --- Panel (b): Spectral function A_B(omega, q) = Im D_RPA^R(omega, q) ---
w_grid = np.linspace(0.01, 1.95, 1600)
eta = 0.015  # tiny regulator to visualize the sharp undamped delta-peak cleanly

def spectral(w, q):
    z = (w + 1j * eta) / (vF * q)
    pi_r = 1.0 - 0.5 * z * np.log((z + 1.0) / (z - 1.0))
    d_inv = -(w + 1j * eta)**2 + (c * q)**2 + m_bare**2 - lam2_N0 * pi_r
    return np.imag(1.0 / d_inv)

A1 = spectral(w_grid, q1)
A2 = spectral(w_grid, q2)

ax2.axvspan(0.0, vF * q2, color=OCHRE, alpha=0.11)

ax2.plot(w_grid, A1 / np.max(A1), color=NAVY, lw=2.0,
         label=r"$q_1 = 0.50 < q_c$ (sharp undamped peak)")
ax2.plot(w_grid, A2 / np.max(A2), color=BURGUNDY, lw=2.2,
         label=r"$q_2 = 1.75 > q_c$ (Landau-broadened peak)")

ax2.axvline(vF * q1, color=NAVY, lw=0.9, ls="--", alpha=0.7)
ax2.axvline(vF * q2, color=BURGUNDY, lw=0.9, ls="--", alpha=0.7)

ax2.text(vF * q1 + 0.03, 0.72, r"$v_F q_1$", color=NAVY, fontsize=8.8)
ax2.text(vF * q2 - 0.21, 0.72, r"$v_F q_2$", color=BURGUNDY, fontsize=8.8)

ax2.set_xlim(0.0, 1.92)
ax2.set_ylim(-0.02, 1.18)
ax2.grid(True, ls=":", lw=0.6, color=SLATE, alpha=0.45)
ax2.set_xlabel(r"Frequency $\omega$ (units of $m$)")
ax2.set_ylabel(r"Normalized $\mathrm{Im}\,D_{\mathrm{RPA}}^R(\omega, q)$")
ax2.set_title(r"(b) Boson spectral function: undamped vs. damped")
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D0D6DC", fontsize=8.1)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out_path}")
