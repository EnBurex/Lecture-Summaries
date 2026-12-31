#!/usr/bin/env python3
"""Fermi's Golden Rule: convergence of (t/4)*sinc^2((Delta*t)/2) to (pi/2)*delta(Delta)
and sampling of a smooth continuum density of states rho(E)."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.95)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.95), constrained_layout=True)

# ---------------------------------------------------------------------------
# Panel (a): Normalized kernel (t/4)*sinc^2(Delta * t / 2) -> (pi/2)*delta(Delta)
# Constant area = pi/2 independent of t!
# ---------------------------------------------------------------------------
delta = np.linspace(-3.2, 3.2, 1200)
times = [(2.0, SLATE, "--", r"$t = 2\,t_0$"),
         (6.0, OCHRE, "-.", r"$t = 6\,t_0$"),
         (16.0, NAVY, "-", r"$t = 16\,t_0$")]

for t_val, col, ls, lbl in times:
    kernel = (t_val / 4.0) * (np.sinc(delta * t_val / (2.0 * np.pi)) ** 2)
    ax1.plot(delta, kernel, color=col, ls=ls, lw=1.55, label=lbl)

ax1.fill_between(
    delta,
    0.0,
    (16.0 / 4.0) * (np.sinc(delta * 16.0 / (2.0 * np.pi)) ** 2),
    color=NAVY,
    alpha=0.12,
)

ax1.annotate(
    heb(r"שטח קבוע $\pi/2$"),
    xy=(0.22, 1.35),
    xytext=(1.75, 2.25),
    color=NAVY,
    fontsize=8.5,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=7),
)

ax1.set_xlim(-3.2, 3.2)
ax1.set_ylim(-0.1, 4.45)
ax1.set_xlabel(heb(r"אי-התאמת תדר $(\omega_{fi} - \omega_L)\,t_0$"))
ax1.set_ylabel(r"$(t/4)\,\mathrm{sinc}^2\![(\omega_{fi}-\omega_L)t/2]$")
ax1.set_title(heb(r"(a) התכנסות לפונקציית דלתא"))
ax1.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.0)
ax1.grid(True)

# ---------------------------------------------------------------------------
# Panel (b): Sampling smooth continuum density of states rho(E)
# ---------------------------------------------------------------------------
E = np.linspace(0.0, 5.0, 1000)
E_th = 1.2
# Free-particle 3D continuum DOS ~ sqrt(E - E_th) above threshold
rho = np.where(E > E_th, 1.15 * np.sqrt(np.maximum(E - E_th, 0.0)), 0.0)

E_res = 3.2  # E_i + hbar * omega_L
t_win = 14.0
# Scaled sinc^2 window centered at E_res
win = 2.6 * (np.sinc((E - E_res) * t_win / (2.0 * np.pi)) ** 2)

ax2.plot(E, rho, color=BURGUNDY, lw=1.8, label=heb(r"צפיפות מצבים $\rho(E_f)$"))
ax2.plot(E, win, color=NAVY, lw=1.45, label=heb(r"חלון $\mathrm{sinc}^2$"))
ax2.fill_between(E, 0.0, win, color=NAVY, alpha=0.14)

ax2.axvline(E_th, color=SLATE, ls="--", lw=0.95)
ax2.axvline(E_res, color=OCHRE, ls=":", lw=1.05)

# Mark rho(E_res)
rho_res = 1.15 * np.sqrt(E_res - E_th)
ax2.plot([E_res], [rho_res], "o", color=BURGUNDY, ms=5.0, zorder=5)

ax2.annotate(
    heb(r"סף יינון $E_{\mathrm{th}}$"),
    xy=(E_th, 0.55),
    xytext=(0.55, 1.35),
    color=SLATE,
    fontsize=8.3,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.95, shrinkB=6),
)

ax2.annotate(
    r"$\rho(E_i + \hbar\omega_L)$",
    xy=(E_res, rho_res),
    xytext=(4.15, 1.05),
    color=BURGUNDY,
    fontsize=8.5,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=7),
)

ax2.set_xlim(0.0, 5.0)
ax2.set_ylim(-0.08, 3.05)
ax2.set_xticks([E_th, E_res])
ax2.set_xticklabels([r"$E_{\mathrm{th}}$", r"$E_i + \hbar\omega_L$"])
ax2.set_yticks([])
ax2.set_xlabel(heb(r"אנרגיית מצב סופי $E_f$"))
ax2.set_ylabel(heb("ערך יחסי"))
ax2.set_title(heb(r"(b) דגימת רצף המצבים בתהודה"))
ax2.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.0)
ax2.grid(True, axis="y")

fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf)
print(f"Saved {out_pdf}")
