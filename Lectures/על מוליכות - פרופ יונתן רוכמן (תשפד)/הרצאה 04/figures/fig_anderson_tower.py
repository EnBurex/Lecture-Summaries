#!/usr/bin/env python3
"""Anderson tower rotor localization and non-commuting order of limits."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=9.8)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.0), gridspec_kw={"width_ratios": [1.05, 1.0]})

# ------------------------------------------------------------------
# Panel (a): Ground-state phase distribution |psi_0(theta)|^2
# ------------------------------------------------------------------
theta = np.linspace(-np.pi, np.pi, 600)

# Exact ground state of rotor with V(theta) = -k cos(theta) approximated
# cleanly by von Mises / wrapped Gaussian for small to large I*omega_0
# (exact uniform 1/(2pi) when theta_0 -> inf; narrow Gaussian for small theta_0)
def rotor_prob(th, kappa_eff):
    # Normalized density proportional to exp(kappa_eff * cos(th)) -> exact
    # periodic generalization matching Gaussian with theta_0^2 = 1/(2*kappa_eff)
    # Wait: in harmonic approx, |psi|^2 ~ exp(-th^2 / (2 theta_0^2)), matching
    # exp(cos(th) / theta_0^2) near th=0!
    raw = np.exp(kappa_eff * (np.cos(th) - 1.0))
    return raw / np.trapezoid(raw, th)

ax1.plot(theta, rotor_prob(theta, 0.0), color=SLATE, lw=1.6, ls=":", label=heb(r"$\eta = 0$ (אחיד)"))
ax1.plot(theta, rotor_prob(theta, 1.8), color=OCHRE, lw=1.8, ls="--", label=heb(r"נפח קטן ($\Omega_1$)"))
ax1.plot(theta, rotor_prob(theta, 10.0), color=BURGUNDY, lw=1.9, label=heb(r"נפח בינוני ($\Omega_2$)"))
ax1.plot(theta, rotor_prob(theta, 45.0), color=NAVY, lw=2.1, label=heb(r"נפח גדול ($\Omega_3$)"))

ax1.set_xlim(-np.pi, np.pi)
ax1.set_ylim(0.0, 2.95)
ax1.set_xticks([-np.pi, -np.pi / 2, 0.0, np.pi / 2, np.pi])
ax1.set_xticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$", r"$\pi/2$", r"$\pi$"])
ax1.set_xlabel(heb(r"פאזה גלובלית $\theta$"))
ax1.set_ylabel(heb(r"צפיפות הסתברות $|\psi_0(\theta)|^2$"))
ax1.set_title(heb(r"(א) התמרכזות הפאזה בגידול הנפח $\Omega$"), fontsize=9.7, pad=6)
ax1.legend(loc="upper right", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.7)
ax1.grid(True, color="#E2E8F0", lw=0.6)

# ------------------------------------------------------------------
# Panel (b): Order parameter <psi>/sqrt(rho_0) = exp(-theta_0^2 / 2) vs eta
# theta_0^2 = 1 / (2 * Omega * sqrt(eta)) in dimensionless units
# ------------------------------------------------------------------
eta = np.linspace(1e-4, 1.0, 600)

vols = [
    (1.0, SLATE, ":", r"$\Omega = 1$"),
    (4.0, OCHRE, "--", r"$\Omega = 4$"),
    (16.0, BURGUNDY, "-.", r"$\Omega = 16$"),
    (80.0, NAVY, "-", r"$\Omega = 80$"),
]

for om, col, ls, lbl in vols:
    theta0_sq = 1.0 / (2.0 * om * np.sqrt(eta))
    # Smoothly bounded order parameter (exact Gaussian suppression exp(-theta_0^2/2))
    op = np.exp(-0.5 * theta0_sq)
    ax2.plot(eta, op, color=col, lw=1.95 if om == 80.0 else 1.65, ls=ls, label=lbl)

ax2.plot(0.0, 1.0, "o", color=NAVY, ms=5.2, zorder=6, clip_on=False)
ax2.plot(0.0, 0.0, "o", color=SLATE, ms=5.2, zorder=6, clip_on=False)

ax2.annotate(
    r"$\lim_{\eta\to 0}\lim_{\Omega\to\infty} = 1$",
    xy=(0.0, 1.0),
    xytext=(0.22, 1.13),
    fontsize=8.3,
    color=NAVY,
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.0, shrinkB=5),
)
ax2.annotate(
    r"$\lim_{\Omega\to\infty}\lim_{\eta\to 0} = 0$",
    xy=(0.0, 0.0),
    xytext=(0.24, 0.11),
    fontsize=8.3,
    color=SLATE,
    arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=1.0, shrinkB=5),
)

ax2.set_xlim(0.0, 1.0)
ax2.set_ylim(-0.04, 1.25)
ax2.set_xlabel(heb(r"שדה שובר-סימטריה $\eta / \eta_*$"))
ax2.set_ylabel(heb(r"פרמטר סדר מנורמל $\langle\psi\rangle / \sqrt{\rho_0}$"))
ax2.set_title(heb(r"(ב) אי-חילופיות הגבולות $\Omega\to\infty$ ו-$\eta\to 0$"), fontsize=9.7, pad=6)
ax2.legend(loc="center right", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.8)
ax2.grid(True, color="#E2E8F0", lw=0.6)

fig.align_xlabels()
fig.tight_layout(w_pad=1.5)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
