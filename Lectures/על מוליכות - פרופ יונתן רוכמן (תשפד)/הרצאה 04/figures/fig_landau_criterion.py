#!/usr/bin/env python3
"""Graphical construction of Landau's critical velocity v_c = min_{p>0} eps(p)/p."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.15), gridspec_kw={"width_ratios": [1.15, 1.0]})

x = np.linspace(1e-3, 2.35, 600)
c_s = np.sqrt(2.0)

E_bog = x * np.sqrt(x**2 + 2.0)
E_free = x**2

bump_max = 0.28 * np.exp(-((x - 0.65) / 0.34) ** 2) - 0.28 * np.exp(-(0.65 / 0.34) ** 2)
dip_rot = -0.96 * np.exp(-((x - 1.56) / 0.42) ** 2) + 0.96 * np.exp(-(1.56 / 0.42) ** 2)
ratio_he4 = c_s + 0.22 * x**2 + bump_max + dip_rot
E_he4 = x * ratio_he4

ratio_bog = E_bog / x
ratio_free = E_free / x

idx_vc_he4 = int(np.argmin(ratio_he4))
x_tan, E_tan = x[idx_vc_he4], E_he4[idx_vc_he4]
vc_he4 = ratio_he4[idx_vc_he4]

# ------------------------------------------------------------------
# Panel (a): Dispersion curves and Landau tangent lines eps = v_c * p
# ------------------------------------------------------------------
ax1.plot(x, E_bog, color=NAVY, lw=2.1, label=heb(r"בוגוליובוב (חלשה)"))
ax1.plot(x, E_he4, color=BURGUNDY, lw=2.0, label=heb(r"נוזל חזק (רוטון)"))
ax1.plot(x, E_free, color=SLATE, lw=1.4, ls=":", label=heb(r"BEC חופשי ($p^2/2m$)"))

ax1.plot(x, c_s * x, color=NAVY, lw=1.25, ls="--", alpha=0.85)
ax1.plot(x, vc_he4 * x, color=BURGUNDY, lw=1.35, ls="--", alpha=0.9)

ax1.fill_between(x, 0.0, vc_he4 * x, color=OCHRE, alpha=0.11)

ax1.plot(x_tan, E_tan, "o", color=BURGUNDY, ms=5.0, zorder=6)
ax1.text(x_tan, E_tan - 0.32, heb(r"נק' השקה"), ha="center", va="top", fontsize=8.3, color=BURGUNDY)

# Place BOTH c_s p and v_c^rot p aligned on the same vertical line just past x = 2.0, beneath their dashed lines
x_lbl = 2.12
ax1.text(x_lbl, c_s * x_lbl - 0.16, r"$c_s p$", ha="center", va="top", fontsize=9.0, color=NAVY)
ax1.text(x_lbl, vc_he4 * x_lbl - 0.20, r"$v_c^{\mathrm{rot}} p$", ha="center", va="top", fontsize=9.0, color=BURGUNDY)

ax1.set_xlim(0.0, 2.35)
ax1.set_ylim(0.0, 5.1)
ax1.set_xlabel(heb(r"תנע חסר ממד $p / p_*$"))
ax1.set_ylabel(heb(r"אנרגיית עירור $\varepsilon(p) / (\rho_0 V_0)$"))
ax1.set_title(heb(r"(א) בנייה גיאומטרית של המהירות הקריטית"), fontsize=9.8, pad=6)
ax1.legend(loc="upper left", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.9)
ax1.grid(True, color="#E2E8F0", lw=0.6)

# ------------------------------------------------------------------
# Panel (b): Phase velocity ratio eps(p)/p vs p -> global minimum = v_c
# ------------------------------------------------------------------
ax2.plot(x, ratio_bog, color=NAVY, lw=2.1, label=heb(r"בוגוליובוב ($v_c = c_s$)"))
ax2.plot(x, ratio_he4, color=BURGUNDY, lw=2.0, label=heb(r"רוטון ($v_c^{\mathrm{rot}} < c_s$)"))
ax2.plot(x, ratio_free, color=SLATE, lw=1.4, ls=":", label=heb(r"BEC חופשי ($v_c = 0$)"))

ax2.axhline(c_s, color=NAVY, lw=1.0, ls="--", alpha=0.7)
ax2.axhline(vc_he4, color=BURGUNDY, lw=1.0, ls="--", alpha=0.7)

ax2.plot(0.0, c_s, "o", color=NAVY, ms=5.0, zorder=6, clip_on=False)
ax2.plot(x_tan, vc_he4, "o", color=BURGUNDY, ms=5.0, zorder=6)
ax2.plot(0.0, 0.0, "o", color=SLATE, ms=5.0, zorder=6, clip_on=False)

ax2.text(0.14, c_s + 0.07, r"$c_s$", ha="left", va="bottom", fontsize=9.2, color=NAVY)
ax2.text(x_tan, vc_he4 - 0.14, r"$v_c^{\mathrm{rot}}$", ha="center", va="top", fontsize=9.2, color=BURGUNDY)

ax2.set_xlim(0.0, 2.35)
ax2.set_ylim(0.0, 2.95)
ax2.set_xlabel(heb(r"תנע חסר ממד $p / p_*$"))
ax2.set_ylabel(heb(r"יחס $\varepsilon(p) / p$ ביחידות $c_s / \sqrt{2}$"))
ax2.set_title(heb(r"(ב) מינימיזציית $\varepsilon(p)/p$ לפי קריטריון לנדאו"), fontsize=9.8, pad=6)
ax2.legend(loc="upper left", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.9)
ax2.grid(True, color="#E2E8F0", lw=0.6)

fig.align_xlabels()
fig.tight_layout(w_pad=1.6)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out}")
