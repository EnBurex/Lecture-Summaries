#!/usr/bin/env python3
"""Bogoliubov excitation dispersion (weak vs strong interaction) and condensate phase behavior."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.1), gridspec_kw={"width_ratios": [1.22, 1.0]})

# ------------------------------------------------------------------
# Panel (a): Bogoliubov dispersion E_k / (rho_0 V_0) vs k / k_*
# where k_* = sqrt(2 m rho_0 V_0) so k^2 / (2m) = (rho_0 V_0) * x^2
# and E_k / (rho_0 V_0) = x * sqrt(x^2 + 2)
# ------------------------------------------------------------------
x = np.linspace(0.0, 2.35, 500)
E_bog = x * np.sqrt(x**2 + 2.0)
E_phonon = np.sqrt(2.0) * x
E_free = x**2

# Schematic strongly-interacting superfluid (He-4 style) with roton minimum
# Same linear phonon slope at small k, maxon peak around x~0.95, roton minimum around x~1.48
E_strong = (
    np.sqrt(2.0) * x * np.exp(-0.55 * x**2)
    + 0.42 * x**2
    + 0.88 * np.exp(-((x - 0.88) / 0.38) ** 2)
    - 0.62 * np.exp(-((x - 1.52) / 0.34) ** 2)
)
# Ensure E_strong(0) = 0 cleanly
E_strong = E_strong - E_strong[0] * np.exp(-4.0 * x**2)

ax1.plot(x, E_bog, color=NAVY, lw=2.1, label=heb(r"בוגוליובוב (חלשה)"))
ax1.plot(x, E_strong, color=BURGUNDY, lw=1.8, label=heb(r"אינטראקציה חזקה"))
ax1.plot(x, E_phonon, color=OCHRE, lw=1.35, ls="--", label=heb(r"פונונים $c_s k$"))
ax1.plot(x, E_free, color=SLATE, lw=1.2, ls=":", label=heb(r"חלקיק חופשי $k^2/(2m)$"))

# Mark roton minimum (direct label below dot, no arrow needed)
rot_mask = (x > 1.15) & (x < 1.9)
idx_rot = np.where(rot_mask)[0][np.argmin(E_strong[rot_mask])]
x_rot, y_rot = x[idx_rot], E_strong[idx_rot]
ax1.plot(x_rot, y_rot, "o", color=BURGUNDY, ms=4.2, zorder=5)
ax1.text(
    x_rot,
    y_rot - 0.24,
    heb(r"מינימום רוטון"),
    ha="center",
    va="top",
    fontsize=9.0,
    color=BURGUNDY,
)

ax1.set_xlim(0.0, 2.35)
ax1.set_ylim(0.0, 5.2)
ax1.set_xlabel(heb(r"תנע חסר ממד $k / \sqrt{2m\rho_0 V_0}$"))
ax1.set_ylabel(heb(r"אנרגיית עירור $E_k / (\rho_0 V_0)$"))
ax1.set_title(heb(r"(א) ספקטרום עירורי בוגוליובוב"), fontsize=10.2, pad=6)
ax1.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D0D7DE", fontsize=8.3)
ax1.grid(True, color="#E2E8F0", lw=0.6)

# ------------------------------------------------------------------
# Panel (b): Condensate density rho_0(T) and mu(T)/V_0 vs T/T_BEC
# ------------------------------------------------------------------
t = np.linspace(0.0, 1.55, 400)
# 3D BEC-like order parameter: rho_0(T)/rho = 1 - (T/T_c)^(3/2) for T < T_c, else 0
rho0 = np.where(t < 1.0, 1.0 - t**1.5, 0.0)
# Chemical potential mu/V_0 matches rho_0 for T < T_c and becomes negative for T > T_c
mu_over_V = np.where(t < 1.0, 1.0 - t**1.5, -1.15 * (t - 1.0) ** 1.25)

ax2.axhline(0.0, color=SLATE, lw=0.9, ls="-")
ax2.axvline(1.0, color=SLATE, lw=0.9, ls="--")

ax2.plot(t, mu_over_V, color=BURGUNDY, lw=2.0, label=heb(r"$\mu(T)/V_0$"))
ax2.plot(t, rho0, color=NAVY, lw=2.1, ls="--", label=heb(r"צפיפות עיבוי $\rho_0(T)$"))
ax2.plot(1.0, 0.0, "o", color=OCHRE, ms=5.0, zorder=5)

# Direct label southwest of orange dot (no arrow needed)
ax2.text(
    0.94,
    -0.06,
    r"$T_{\mathrm{BEC}}$",
    ha="right",
    va="top",
    fontsize=9.5,
    color=OCHRE,
)

ax2.set_xlim(0.0, 1.55)
ax2.set_ylim(-0.62, 1.18)
ax2.set_xlabel(heb(r"טמפרטורה $T / T_{\mathrm{BEC}}$"))
ax2.set_ylabel(heb(r"$\rho_0 / \rho,\; \mu / (\rho V_0)$"))
ax2.set_title(heb(r"(ב) צפיפות העיבוי והפוטנציאל הכימי"), fontsize=10.2, pad=6)
ax2.legend(loc="lower left", frameon=True, framealpha=0.92, edgecolor="#D0D7DE", fontsize=8.4)
ax2.grid(True, color="#E2E8F0", lw=0.6)

# Small clean inset in upper-right of ax2: sqrt(rho_0) vs mu
inset = ax2.inset_axes([0.58, 0.62, 0.38, 0.34])
mu_in = np.linspace(-0.35, 1.0, 200)
sq_rho = np.where(mu_in > 0, np.sqrt(np.maximum(mu_in, 0.0)), 0.0)
inset.axhline(0.0, color=SLATE, lw=0.6)
inset.axvline(0.0, color=SLATE, lw=0.6)
inset.plot(mu_in, sq_rho, color=NAVY, lw=1.6)
inset.set_xlim(-0.35, 1.05)
inset.set_ylim(-0.1, 1.15)
inset.set_xticks([0])
inset.set_yticks([])
inset.text(0.96, -0.07, r"$\mu$", transform=inset.transAxes, ha="right", va="top", fontsize=8.5)
inset.set_ylabel(r"$\sqrt{\rho_0}$", fontsize=8.2, labelpad=1)
inset.tick_params(labelsize=7.5)
inset.set_facecolor("#FAFBFC")

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out_path}")
