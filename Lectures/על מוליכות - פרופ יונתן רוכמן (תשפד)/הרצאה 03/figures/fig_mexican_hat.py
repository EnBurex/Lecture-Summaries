#!/usr/bin/env python3
"""Mexican-hat potential U(|psi|^2) across mu=0 and thermodynamic non-analyticity."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0)

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(6.5, 3.1), gridspec_kw={"width_ratios": [1.18, 1.0]}
)

# ------------------------------------------------------------------
# Panel (a): Cross-section U(psi) = -mu |psi|^2 + (V0/2) |psi|^4 (V0 = 1)
# ------------------------------------------------------------------
psi = np.linspace(-1.75, 1.75, 500)
U_norm = 0.6 * psi**2 + 0.5 * psi**4       # mu = -0.6 < 0
U_crit = 0.5 * psi**4                      # mu = 0
U_sf = -1.0 * psi**2 + 0.5 * psi**4        # mu = +1.0 > 0

ax1.axhline(0.0, color=SLATE, lw=0.75, alpha=0.7)
ax1.axvline(0.0, color=SLATE, lw=0.75, alpha=0.7)

ax1.plot(psi, U_norm, color=NAVY, lw=2.0, label=heb(r"פאזה נורמלית ($\mu < 0$)"))
ax1.plot(psi, U_crit, color=SLATE, lw=1.4, ls="--", label=heb(r"נקודה קריטית ($\mu = 0$)"))
ax1.plot(psi, U_sf, color=BURGUNDY, lw=2.1, label=heb(r"פאזה על-נוזלית ($\mu > 0$)"))

# Mark minima and label every marked point
ax1.plot(0.0, 0.0, "o", color=NAVY, ms=4.8, zorder=5)
ax1.plot([-1.0, 1.0], [-0.5, -0.5], "o", color=BURGUNDY, ms=4.8, zorder=5)

ax1.text(0.0, 0.16, r"$\psi = 0$", ha="center", va="bottom", fontsize=8.8, color=NAVY)
ax1.text(1.0, -0.62, r"$+\sqrt{\mu/V_0}$", ha="center", va="top", fontsize=9.2, color=BURGUNDY)
ax1.text(-1.0, -0.62, r"$-\sqrt{\mu/V_0}$", ha="center", va="top", fontsize=9.2, color=BURGUNDY)

# Small ring inset in upper-right showing complex psi plane minimum circle
inset = ax1.inset_axes([0.69, 0.60, 0.28, 0.36])
inset.set_facecolor("white")
inset.set_zorder(7)
phi = np.linspace(0, 2 * np.pi, 200)
inset.axhline(0, color=SLATE, lw=0.6)
inset.axvline(0, color=SLATE, lw=0.6)
inset.plot(np.cos(phi), np.sin(phi), color=BURGUNDY, lw=1.7)
ang = np.deg2rad(42)
inset.annotate(
    "",
    xy=(np.cos(ang), np.sin(ang)),
    xytext=(0, 0),
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2, shrinkA=0, shrinkB=1),
)
inset.plot(np.cos(ang), np.sin(ang), "o", color=NAVY, ms=3.3, zorder=5)
inset.text(0.46, 0.10, r"$\theta_0$", fontsize=7.8, color=NAVY)
inset.set_xlim(-1.55, 1.55)
inset.set_ylim(-1.55, 1.55)
inset.set_aspect("equal")
inset.set_xticks([])
inset.set_yticks([])
inset.text(1.48, -0.45, r"$\mathrm{Re}\,\psi$", fontsize=7.2, ha="right", va="top", color=SLATE)
inset.text(0.14, 1.48, r"$\mathrm{Im}\,\psi$", fontsize=7.2, ha="left", va="top", color=SLATE)
for sp in inset.spines.values():
    sp.set_color("#CBD5E1")
    sp.set_linewidth(0.75)

ax1.set_xlim(-1.75, 1.75)
ax1.set_ylim(-0.98, 2.40)
ax1.set_xlabel(heb(r"שדה סדר ממשי $\mathrm{Re}\,\psi$ עבור $\mathrm{Im}\,\psi = 0$"))
ax1.set_ylabel(heb(r"צפיפות פוטנציאל $U(|\psi|^2)$"))
ax1.set_title(heb(r"(א) פוטנציאל הכובע המקסיקני"), fontsize=10.2, pad=6)
ax1.legend(loc="upper left", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.8)
ax1.grid(True, color="#E2E8F0", lw=0.6)

# ------------------------------------------------------------------
# Panel (b): Non-analyticity at mu = 0 (rho_0, U_min, and -d^2 U_min / d mu^2)
# ------------------------------------------------------------------
mu = np.linspace(-1.0, 1.35, 500)
rho0 = np.where(mu > 0, mu, 0.0)
Umin = np.where(mu > 0, -0.5 * mu**2, 0.0)
d2U = np.where(mu > 0, 1.0, 0.0)

ax2.axhline(0.0, color=SLATE, lw=0.8)
ax2.axvline(0.0, color=SLATE, lw=0.9, ls="--")

# Shaded step for compressibility jump -d^2 U_min / d mu^2 = 1/V_0
ax2.fill_between(mu, 0.0, d2U, where=(mu > 0), color=OCHRE, alpha=0.14)
ax2.step(mu, d2U, where="post", color=OCHRE, lw=1.6, ls="-.", label=heb(r"$-\partial^2 U_{\min}/\partial\mu^2$"))

ax2.plot(mu, rho0, color=NAVY, lw=2.1, label=heb(r"צפיפות עיבוי $\rho_0 = |\psi_0|^2$"))
ax2.plot(mu, Umin, color=BURGUNDY, lw=2.0, label=heb(r"מינימום $U_{\min}(\mu)$"))
ax2.plot(0.0, 0.0, "o", color=OCHRE, ms=5.0, zorder=6)

# Label critical point beside orange dot
ax2.text(-0.08, -0.10, r"$\mu = 0$", ha="right", va="top", fontsize=8.8, color=OCHRE)

ax2.text(-0.52, -0.82, heb(r"נורמלי"), ha="center", va="bottom", fontsize=9.0, color=NAVY)
ax2.text(0.72, -0.82, heb(r"על-נוזל"), ha="center", va="bottom", fontsize=9.0, color=BURGUNDY)
ax2.text(0.36, 1.05, r"$1/V_0$", ha="center", va="bottom", fontsize=8.8, color=OCHRE)

ax2.set_xlim(-1.0, 1.35)
ax2.set_ylim(-0.95, 1.48)
ax2.set_xlabel(heb(r"פוטנציאל כימי $\mu$ ביחידות $V_0 = 1$"))
ax2.set_ylabel(heb(r"גדלים תרמודינמיים"))
ax2.set_title(heb(r"(ב) אי-אנליטיות של מעבר מסדר שני"), fontsize=10.2, pad=6)
ax2.legend(loc="upper left", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.8)
ax2.grid(True, color="#E2E8F0", lw=0.6)

fig.align_xlabels()
fig.tight_layout(w_pad=1.6)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out}")
