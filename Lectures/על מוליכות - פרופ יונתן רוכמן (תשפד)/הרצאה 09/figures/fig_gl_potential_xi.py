#!/usr/bin/env python3
"""Figure 3: Microscopic Ginzburg-Landau potential f(|Delta|) and coherence length xi(T)."""

from pathlib import Path
import numpy as np
from scipy import special
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.4, fig_height=2.85)

ZETA3 = special.zeta(3)
GAMMA_E = np.euler_gamma
# Dimensionless quartic coupling u * Tc^2 / N(0) = 7 zeta(3) / (8 pi^2)
U_TILDE = 7.0 * ZETA3 / (8.0 * np.pi**2)
# Ratio xi_GL(T) / xi_0 where xi_0 = v_F / (pi Delta(0))
# xi_GL(T) = sqrt(7 zeta(3) / (48 pi^2)) * (v_F / Tc) * (1 - T/Tc)^(-1/2)
# => xi_GL(T) / xi_0 = (pi / exp(gamma)) * sqrt(7 zeta(3) / 48) * (1 - T/Tc)^(-1/2) ~ 0.7394
XI_PREF = (np.pi / np.exp(GAMMA_E)) * np.sqrt(7.0 * ZETA3 / 48.0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.85))

# ------------------------------------------------------------------
# Panel (a): Effective Landau potential f(Delta)/(N(0) Tc^2)
# ------------------------------------------------------------------
d_tilde = np.linspace(-2.5, 2.5, 500)


def f_gl(d: np.ndarray, t_ratio: float) -> np.ndarray:
    return (t_ratio - 1.0) * d**2 + 0.5 * U_TILDE * d**4


ax1.axhline(0.0, color=SLATE, linestyle=":", linewidth=0.85, zorder=1)
ax1.axvline(0.0, color=SLATE, linestyle=":", linewidth=0.85, zorder=1)

ax1.plot(d_tilde, f_gl(d_tilde, 1.25), color=SLATE, linewidth=1.65,
         label=r"$T > T_c\ (r > 0)$")
ax1.plot(d_tilde, f_gl(d_tilde, 1.00), color=OCHRE, linestyle="--", linewidth=1.55,
         label=r"$T = T_c\ (r = 0)$")
ax1.plot(d_tilde, f_gl(d_tilde, 0.75), color=NAVY, linewidth=1.9,
         label=r"$T < T_c\ (r < 0)$")

# Mark symmetric minima for T/Tc = 0.75
d_min = np.sqrt(0.25 / U_TILDE)
f_min = f_gl(d_min, 0.75)
ax1.scatter([-d_min, d_min], [f_min, f_min], color=BURGUNDY, s=30, zorder=5)
ax1.text(d_min, f_min - 0.14, r"$+\sqrt{-r/u}$", fontsize=8.8, color=BURGUNDY, ha="center", va="top")
ax1.text(-d_min, f_min - 0.14, r"$-\sqrt{-r/u}$", fontsize=8.8, color=BURGUNDY, ha="center", va="top")

ax1.set_xlim(-2.5, 2.5)
ax1.set_ylim(-0.82, 1.65)
ax1.set_xticks([-2, -1, 0, 1, 2])
ax1.set_xlabel(heb(r"פרמטר הפער $\Delta / T_c$"))
ax1.set_ylabel(r"$f(\Delta) / [N(0)\,T_c^2]$")
ax1.set_title(heb(r"$\mathrm{(a)}$ פוטנציאל גינצבורג–לנדאו"))
ax1.legend(loc="upper center", frameon=True, facecolor="white", framealpha=0.93,
           edgecolor="#D5DCE2", fontsize=8.0)
ax1.grid(True, alpha=0.45)

# ------------------------------------------------------------------
# Panel (b): Coherence length divergence xi(T)/xi_0 near Tc
# ------------------------------------------------------------------
t_arr = np.linspace(0.50, 0.991, 400)
xi_over_xi0 = XI_PREF / np.sqrt(1.0 - t_arr)

ax2.axvline(1.0, color=BURGUNDY, linestyle="--", linewidth=1.15, zorder=2)
ax2.axhline(1.0, color=SLATE, linestyle=":", linewidth=0.95, zorder=1)
ax2.plot(t_arr, xi_over_xi0, color=NAVY, linewidth=1.9,
         label=r"$\xi(T)/\xi_0 \propto (1 - T/T_c)^{-1/2}$", zorder=3)

ax2.text(0.53, 0.86, r"$\xi_0 = \frac{v_F}{\pi\Delta(0)}$", color=SLATE,
         fontsize=8.8, ha="left", va="top")
ax2.text(0.975, 5.8, r"$T = T_c$", color=BURGUNDY, fontsize=8.8, ha="right", va="top")

ax2.annotate(
    r"$\xi(T) = \frac{v_F}{\sqrt{6}\,|\Delta(T)|}$",
    xy=(0.91, XI_PREF / np.sqrt(0.09)),
    xytext=(0.56, 4.05),
    fontsize=9.2,
    color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.95, shrinkA=2, shrinkB=6),
)

ax2.set_xlim(0.50, 1.04)
ax2.set_ylim(0.0, 6.5)
ax2.set_xticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
ax2.set_yticks([0, 1, 2, 3, 4, 5, 6])
ax2.set_xlabel(heb(r"טמפרטורה מנורמלת $T/T_c$"))
ax2.set_ylabel(r"$\xi(T) / \xi_0$")
ax2.set_title(heb(r"$\mathrm{(b)}$ התבדרות אורך הקוהרנטיות ב-$T_c$"))
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.93,
           edgecolor="#D5DCE2", fontsize=8.0)
ax2.grid(True, alpha=0.45)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out_pdf}")
