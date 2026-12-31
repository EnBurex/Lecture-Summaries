#!/usr/bin/env python3
"""Figure 3: BCS Cooper-pair occupancy v_k^2, pairing amplitude |u_k v_k|, and condensation energy."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.1)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.1))
fig.subplots_adjust(wspace=0.31)

# --- Panel (a): v_k^2 = sin^2(theta_k/2) and |u_k v_k| = Delta / (2 E_k) ---
x = np.linspace(-4.5, 4.5, 500)  # x = eps_k / Delta
E = np.sqrt(x**2 + 1.0)
v2 = 0.5 * (1.0 - x / E)
uv = 0.5 / E
fermi_step = (x < 0.0).astype(float)

ax1.plot(x, fermi_step, color=SLATE, lw=1.25, ls="--",
         label=heb(r"ים פרמי רגיל ($\Delta = 0$)"))
ax1.plot(x, v2, color=NAVY, lw=2.0,
         label=heb(r"הסתברות אכלוס ($v_{\mathbf{k}}^2 = \sin^2\frac{\theta_{\mathbf{k}}}{2}$)"))
ax1.plot(x, uv, color=BURGUNDY, lw=1.8,
         label=heb(r"משרעת זיווג ($|u_{\mathbf{k}} v_{\mathbf{k}}| = \frac{\Delta}{2E_{\mathbf{k}}}$)"))
ax1.fill_between(x, 0.0, uv, color=BURGUNDY, alpha=0.09)

# Shade pairing window [-Delta, +Delta]
ax1.axvspan(-1.0, 1.0, color=OCHRE, alpha=0.09)
ax1.axvline(0.0, color=SLATE, lw=0.75, ls=":")

ax1.set_xticks([-4, -2, -1, 0, 1, 2, 4])
ax1.set_xticklabels([r"$-4$", r"$-2$", r"$-1$", r"$0$", r"$1$", r"$2$", r"$4$"])
ax1.set_yticks([0.0, 0.5, 1.0])
ax1.set_xlim(-4.5, 4.5)
ax1.set_ylim(-0.04, 1.18)
ax1.set_xlabel(heb(r"אנרגיה יחסית $\epsilon_{\mathbf{k}} / \Delta$"))
ax1.set_ylabel(heb(r"משקל הסתברותי"))
ax1.set_title(heb(r"(a) מריחת אכלוס הזוגות סביב $E_F$"), pad=7)
ax1.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D5DCE2", fontsize=7.3, handlelength=1.7)
ax1.grid(True, alpha=0.45)

# --- Panel (b): Condensation energy density delta_E(Delta) / (N(0) Delta_0^2) ---
# Exact weak-coupling BCS functional at T=0:
# delta_E(Delta) / (N(0) Delta_0^2) = 0.5 * r^2 * (2 ln r - 1), where r = Delta / Delta_0
r = np.linspace(1e-4, 1.85, 400)
f_cond = 0.5 * (r**2) * (2.0 * np.log(r) - 1.0)

ax2.axhline(0.0, color=SLATE, lw=0.85, ls=":")
ax2.plot(r, f_cond, color=NAVY, lw=2.1,
         label=heb(r"$\delta\mathcal{E}(\Delta) / [N(0)\Delta_0^2]$"))

# Mark minimum at r = 1, f = -0.5 with clean bounded guide segments
ax2.plot([1.0], [-0.5], "o", color=BURGUNDY, ms=5.0, zorder=5)
ax2.plot([1.0, 1.0], [-0.5, 0.0], color=BURGUNDY, lw=1.0, ls="--", alpha=0.75)
ax2.plot([0.0, 1.0], [-0.5, -0.5], color=BURGUNDY, lw=1.0, ls="--", alpha=0.75)
ax2.fill_between(r, f_cond, 0.0, where=(f_cond < 0.0), color=OCHRE, alpha=0.11)

ax2.text(1.0, -0.57, heb(r"מינימום בשיווי משקל"), color=BURGUNDY, fontsize=8.0, ha="center", va="top")
ax2.text(1.0, -0.68, r"$\delta\mathcal{E} = -\frac{1}{2}N(0)\Delta_0^2$", color=BURGUNDY, fontsize=8.2, ha="center", va="top")

ax2.set_xticks([0.0, 0.5, 1.0, 1.5])
ax2.set_xticklabels([r"$0$", r"$0.5$", r"$1$", r"$1.5$"])
ax2.set_yticks([-0.5, 0.0, 0.5])
ax2.set_yticklabels([r"$-0.5$", r"$0$", r"$+0.5$"])
ax2.set_xlim(0.0, 1.82)
ax2.set_ylim(-0.85, 0.62)
ax2.set_xlabel(heb(r"פרמטר הפער המנורמל $\Delta / \Delta_0$"))
ax2.set_ylabel(heb(r"$\delta\mathcal{E} / [N(0)\Delta_0^2]$"))
ax2.set_title(heb(r"(b) רווח אנרגיית העיבוי ב-$T = 0$"), pad=7)
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D5DCE2", fontsize=7.8, handlelength=1.8)
ax2.grid(True, alpha=0.45)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
