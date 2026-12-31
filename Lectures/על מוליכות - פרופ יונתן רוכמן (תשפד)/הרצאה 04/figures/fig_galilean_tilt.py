#!/usr/bin/env python3
"""Galilean-tilted excitation spectra eps_eff(p) = eps(p) - u0 * p across three regimes."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=9.6)

fig, axes = plt.subplots(1, 3, figsize=(6.6, 2.75))

x = np.linspace(0.0, 2.35, 500)
c_s = np.sqrt(2.0)

# Exact dimensionless dispersions matching fig_landau_criterion.py
E_bog = x * np.sqrt(x**2 + 2.0)
E_free = x**2

# Roton dispersion (avoid 0/0 at x=0)
bump_max = 0.28 * np.exp(-((x - 0.65) / 0.34) ** 2) - 0.28 * np.exp(-(0.65 / 0.34) ** 2)
dip_rot = -0.96 * np.exp(-((x - 1.56) / 0.42) ** 2) + 0.96 * np.exp(-(1.56 / 0.42) ** 2)
ratio_he4 = c_s + 0.22 * x**2 + bump_max + dip_rot
E_he4 = x * ratio_he4
vc_rot = float(np.min(ratio_he4[1:]))

# Panel (a): Weakly interacting Bose gas (Bogoliubov)
ax = axes[0]
ax.axhline(0.0, color=SLATE, lw=0.85, ls="-", alpha=0.65)
ax.plot(x, E_bog, color=NAVY, lw=2.0, label=r"$u_0 = 0$")
ax.plot(x, E_bog - 0.75 * c_s * x, color=OCHRE, lw=1.6, ls="--", label=r"$u_0 < c_s$")
ax.plot(x, E_bog - 1.38 * c_s * x, color=BURGUNDY, lw=1.8, ls="-.", label=r"$u_0 > c_s$")
y_neg = E_bog - 1.38 * c_s * x
ax.fill_between(x, y_neg, 0.0, where=(y_neg < 0), color=BURGUNDY, alpha=0.14)
ax.set_xlim(0.0, 2.2)
ax.set_ylim(-1.1, 4.3)
ax.set_xlabel(heb(r"תנע $p / p_*$"))
ax.set_ylabel(heb(r"אנרגיה $\varepsilon_{\mathrm{eff}}(p) / (\rho_0 V_0)$"))
ax.set_title(heb(r"(א) בוגוליובוב (חלשה)"), fontsize=9.5, pad=6)
ax.legend(loc="upper left", frameon=True, framealpha=0.93, edgecolor="#D0D7DE", fontsize=7.6)
ax.grid(True, color="#E2E8F0", lw=0.55)

# Panel (b): Strongly interacting superfluid (roton minimum)
ax = axes[1]
ax.axhline(0.0, color=SLATE, lw=0.85, ls="-", alpha=0.65)
ax.plot(x, E_he4, color=NAVY, lw=2.0, label=r"$u_0 = 0$")
ax.plot(x, E_he4 - 0.72 * vc_rot * x, color=OCHRE, lw=1.6, ls="--", label=r"$u_0 < v_c^{\mathrm{rot}}$")
y_rot_neg = E_he4 - 1.30 * vc_rot * x
ax.plot(x, y_rot_neg, color=BURGUNDY, lw=1.8, ls="-.", label=r"$v_c^{\mathrm{rot}} < u_0 < c_s$")
ax.fill_between(x, y_rot_neg, 0.0, where=(y_rot_neg < 0), color=BURGUNDY, alpha=0.14)
ax.set_xlim(0.0, 2.2)
ax.set_ylim(-1.1, 4.3)
ax.set_xlabel(heb(r"תנע $p / p_*$"))
ax.set_title(heb(r"(ב) נוזל חזק (רוטון)"), fontsize=9.5, pad=6)
ax.legend(loc="upper left", frameon=True, framealpha=0.93, edgecolor="#D0D7DE", fontsize=7.6)
ax.grid(True, color="#E2E8F0", lw=0.55)

# Panel (c): Free BEC (no interactions, parabolic)
ax = axes[2]
ax.axhline(0.0, color=SLATE, lw=0.85, ls="-", alpha=0.65)
ax.plot(x, E_free, color=NAVY, lw=2.0, label=r"$u_0 = 0$")
y_free_neg = E_free - 1.35 * x
ax.plot(x, y_free_neg, color=BURGUNDY, lw=1.8, ls="-.", label=r"$u_0 > 0$")
ax.fill_between(x, y_free_neg, 0.0, where=(y_free_neg < 0), color=BURGUNDY, alpha=0.14)
ax.set_xlim(0.0, 2.2)
ax.set_ylim(-1.1, 4.3)
ax.set_xlabel(heb(r"תנע $p / p_*$"))
ax.set_title(heb(r"(ג) BEC חופשי ($V_0 = 0$)"), fontsize=9.5, pad=6)
ax.legend(loc="upper left", frameon=True, framealpha=0.93, edgecolor="#D0D7DE", fontsize=7.6)
ax.grid(True, color="#E2E8F0", lw=0.55)

fig.align_xlabels()
fig.tight_layout(w_pad=1.0)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
