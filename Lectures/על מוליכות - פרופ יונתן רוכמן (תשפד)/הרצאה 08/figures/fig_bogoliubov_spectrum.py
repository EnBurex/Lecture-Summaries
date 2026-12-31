#!/usr/bin/env python3
"""Figure 1: Bogoliubov quasiparticle dispersion (band hybridization & positive-energy picture)."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.15)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.15))
fig.subplots_adjust(wspace=0.30)

# Parameters (dimensionless units with mu = 1, k_F = 1, Delta = 0.24)
k = np.linspace(-1.45, 1.45, 600)
eps = k**2 - 1.0  # k^2/(2m) - mu
Delta = 0.24
E_k = np.sqrt(eps**2 + Delta**2)

# --- Panel (a): Semiconductor / particle-hole hybridization picture ---
ax1.axhline(0.0, color=SLATE, lw=0.85, ls=":")
ax1.plot(k, eps, color=NAVY, lw=1.1, ls="--", alpha=0.55,
         label=heb(r"פס חלקיקים ($\epsilon_k$)"))
ax1.plot(k, -eps, color=BURGUNDY, lw=1.1, ls="--", alpha=0.55,
         label=heb(r"פס חורים ($-\epsilon_{-k}$)"))
ax1.plot(k, E_k, color=NAVY, lw=2.0,
         label=heb(r"ענף עליון ($+E_k, \alpha$)"))
ax1.plot(k, -E_k, color=BURGUNDY, lw=2.0,
         label=heb(r"ענף תחתון ($-E_k, \beta^\dagger$)"))

# Lightly shade occupied lower branch states (semiconductor picture)
ax1.fill_between(k, -E_k, -1.35, color=BURGUNDY, alpha=0.07)

# Mark 2*Delta avoided crossing gap at +k_F
ax1.annotate(
    "", xy=(1.0, Delta), xytext=(1.0, -Delta),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.4, shrinkA=1, shrinkB=1),
)
ax1.text(1.07, 0.0, r"$2\Delta$", color=OCHRE, fontsize=9.5, va="center", ha="left",
         fontweight="bold")

# Mark k_F and -k_F ticks
ax1.set_xticks([-1.0, 0.0, 1.0])
ax1.set_xticklabels([r"$-k_F$", r"$0$", r"$k_F$"])
ax1.set_yticks([-Delta, 0.0, Delta])
ax1.set_yticklabels([r"$-\Delta$", r"$0$", r"$+\Delta$"])
ax1.set_xlim(-1.42, 1.42)
ax1.set_ylim(-1.25, 1.52)
ax1.set_xlabel(heb(r"תנע $k$"))
ax1.set_ylabel(heb(r"אנרגיה"))
ax1.set_title(heb(r"(a) היברידיזציית חלקיק–חור ופער $2\Delta$"), pad=7)
ax1.legend(loc="upper center", frameon=True, facecolor="white", framealpha=0.94,
           edgecolor="#D5DCE2", fontsize=7.4, handlelength=1.7, ncol=1)
ax1.grid(True, alpha=0.45)

# --- Panel (b): Positive-energy Bogoliubov excitation spectrum ---
k_pos = np.linspace(0.0, 1.45, 400)
eps_pos = k_pos**2 - 1.0
E_pos = np.sqrt(eps_pos**2 + Delta**2)

ax2.plot(k_pos, np.abs(eps_pos), color=SLATE, lw=1.15, ls="--",
         label=heb(r"מתכת רגילה ($|\epsilon_k|$)"))
ax2.plot(k_pos, E_pos, color=NAVY, lw=2.1,
         label=heb(r"קוואזי-חלקיקים ($E_k$)"))

# Horizontal dashed line at E = Delta (gap edge)
ax2.axhline(Delta, color=OCHRE, lw=1.0, ls=":")
ax2.plot([1.0], [Delta], "o", color=BURGUNDY, ms=4.5, zorder=5)
ax2.annotate(
    "", xy=(1.0, Delta), xytext=(1.0, 0.0),
    arrowprops=dict(arrowstyle="<->", color=BURGUNDY, lw=1.3, shrinkA=1, shrinkB=2),
)
ax2.text(1.06, Delta * 0.48, r"$\Delta$", color=BURGUNDY, fontsize=9.5,
         va="center", ha="left", fontweight="bold")

# Annotate hole-like vs electron-like character in open whitespace
ax2.text(0.42, 0.56, heb(r"אופי חורי"), color=SLATE, fontsize=8.4, ha="center")
ax2.text(1.34, 0.41, heb(r"אופי"), color=SLATE, fontsize=8.2, ha="center")
ax2.text(1.34, 0.32, heb(r"חלקיקי"), color=SLATE, fontsize=8.2, ha="center")

ax2.set_xticks([0.0, 1.0])
ax2.set_xticklabels([r"$0$", r"$k_F$"])
ax2.set_yticks([0.0, Delta, 1.0])
ax2.set_yticklabels([r"$0$", r"$\Delta$", r"$\mu$"])
ax2.set_xlim(0.0, 1.46)
ax2.set_ylim(0.0, 1.32)
ax2.set_xlabel(heb(r"גודל התנע $|\mathbf{k}|$"))
ax2.set_ylabel(heb(r"אנרגיית עירור $E_{\mathbf{k}}$"))
ax2.set_title(heb(r"(b) ספקטרום עירורי בוגוליובוב ($\alpha, \beta$)"), pad=7)
ax2.legend(loc="upper center", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D5DCE2", fontsize=7.8, handlelength=1.8)
ax2.grid(True, alpha=0.45)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
