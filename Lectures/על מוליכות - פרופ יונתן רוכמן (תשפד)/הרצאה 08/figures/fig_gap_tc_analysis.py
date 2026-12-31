#!/usr/bin/env python3
"""Figure 2: Piecewise-linear tanh approximation for Tc and non-perturbative lambda dependence."""

from pathlib import Path
import numpy as np
from scipy import integrate
from scipy.optimize import brentq
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.1)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.1))
fig.subplots_adjust(wspace=0.30)

# --- Panel (a): Exact tanh(eps / 2Tc) vs piecewise-linear approximation ---
x = np.linspace(0.0, 5.5, 400)  # x = eps / Tc
y_exact = np.tanh(x / 2.0)
y_pw = np.minimum(x / 2.0, 1.0)

ax1.plot(x, y_exact, color=NAVY, lw=2.0,
         label=heb(r"מדויק ($\tanh(\epsilon / 2T_c)$)"))
ax1.plot(x, y_pw, color=BURGUNDY, lw=1.6, ls="--",
         label=heb(r"קירוב לינארי למקוטעין"))
ax1.axvline(2.0, color=OCHRE, lw=1.1, ls=":")
ax1.plot([2.0], [1.0], "o", color=OCHRE, ms=4.2, zorder=5)

ax1.text(1.32, 0.22, heb(r"תחום לינארי"), color=SLATE, fontsize=7.6, ha="center", va="center")
ax1.text(1.32, 0.10, r"$\epsilon/(2T_c)$", color=SLATE, fontsize=7.8, ha="center", va="center")
ax1.text(3.75, 0.77, heb(r"תחום לוגריתמי"), color=SLATE, fontsize=8.3, ha="center", va="center")
ax1.text(3.75, 0.64, r"$\approx 1$", color=SLATE, fontsize=8.3, ha="center", va="center")

ax1.set_xticks([0.0, 2.0, 4.0])
ax1.set_xticklabels([r"$0$", r"$2T_c$", r"$4T_c$"])
ax1.set_yticks([0.0, 0.5, 1.0])
ax1.set_xlim(0.0, 5.4)
ax1.set_ylim(0.0, 1.18)
ax1.set_xlabel(heb(r"אנרגיה $\epsilon$"))
ax1.set_ylabel(heb(r"מקדם הטמפרטורה"))
ax1.set_title(heb(r"(a) חיתוך אינפרא-אדום באינטגרל ל-$T_c$"), pad=7)
ax1.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D5DCE2", fontsize=7.8, handlelength=1.8)
ax1.grid(True, alpha=0.45)

# --- Panel (b): Non-perturbative essential singularity Delta(0)/wD and Tc/wD vs lambda ---
lam_grid = np.linspace(0.04, 0.55, 160)
delta_exact = 1.0 / np.sinh(1.0 / lam_grid)
delta_asy = 2.0 * np.exp(-1.0 / lam_grid)

# Solve exact BCS Tc equation 1/lam = int_0^1 (dx/x) tanh(x/(2*tc)) numerically
lam_tc = np.linspace(0.08, 0.55, 90)
tc_exact = []
for lam in lam_tc:
    def resid(tc):
        val, _ = integrate.quad(lambda u: np.tanh(u / (2.0 * tc)) / u, 0.0, 1.0, limit=200)
        return val - 1.0 / lam
    tc_exact.append(brentq(resid, 1e-8, 2.0))
tc_exact = np.array(tc_exact)
tc_asy = (2.0 * np.exp(np.euler_gamma) / np.pi) * np.exp(-1.0 / lam_grid)

ax2.plot(lam_grid, delta_exact, color=NAVY, lw=2.0,
         label=heb(r"$\Delta(0)/\omega_D = 1/\sinh(1/\lambda)$"))
ax2.plot(lam_grid, delta_asy, color=OCHRE, lw=1.35, ls="--",
         label=heb(r"צימוד חלש ($2e^{-1/\lambda}$)"))
ax2.plot(lam_tc, tc_exact, color=BURGUNDY, lw=2.0,
         label=heb(r"מדויק ($T_c/\omega_D$)"))
ax2.plot(lam_grid, tc_asy, color=SLATE, lw=1.0, ls=":", alpha=0.85,
         label=heb(r"אסימפטוטי ($T_c$)"))

# Highlight flat essential singularity near lambda = 0
ax2.axvspan(0.0, 0.16, color=OCHRE, alpha=0.09)
ax2.text(0.08, 0.210, heb(r"סינגולריות"), color=OCHRE, fontsize=7.6, ha="center", va="center")
ax2.text(0.08, 0.180, heb(r"עיקרית"), color=OCHRE, fontsize=7.6, ha="center", va="center")
ax2.text(0.08, 0.142, r"$e^{-1/\lambda}$", color=OCHRE, fontsize=8.3, ha="center", va="center")

ax2.set_xlim(0.0, 0.55)
ax2.set_ylim(0.0, 0.36)
ax2.set_xlabel(heb(r"קבוע הצימוד חסר הממד $\lambda = N(0)V$"))
ax2.set_ylabel(heb(r"סקאלת אנרגיה ביחידות $\omega_D$"))
ax2.set_title(heb(r"(b) תלות לא-הפרעתית ב-$\lambda$"), pad=7)
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D5DCE2", fontsize=7.5, handlelength=1.8)
ax2.grid(True, alpha=0.45)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
