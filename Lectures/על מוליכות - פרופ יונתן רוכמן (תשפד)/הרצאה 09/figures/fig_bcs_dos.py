#!/usr/bin/env python3
"""Figure 1: BCS tunneling density of states with coherence peaks and 1D band-bottom pile-up."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, OCHRE_BG

setup_hebrew_mpl(font_size=10.5, fig_width=6.4, fig_height=2.85)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.85), gridspec_kw={"width_ratios": [1.18, 1.0]})

# ------------------------------------------------------------------
# Panel (a): BCS Tunneling DOS (ideal vs. broadened coherence peaks)
# ------------------------------------------------------------------
eps_pos = np.linspace(1.006, 3.55, 650)
eps_neg = -eps_pos[::-1]
dos_pos = eps_pos / np.sqrt(eps_pos**2 - 1.0)
dos_neg = np.abs(eps_neg) / np.sqrt(eps_neg**2 - 1.0)

# Dynes / pair-breaking broadened DOS: Re[|(eps + i*Gamma)| / sqrt((eps + i*Gamma)^2 - Delta^2)]
eps_all = np.linspace(-3.55, 3.55, 1300)
gamma_br = 0.08
z = np.abs(eps_all) + 1j * gamma_br
dos_broad = np.real(z / np.sqrt(z**2 - 1.0))

ax1.axvspan(-1.0, 1.0, color=OCHRE_BG, alpha=0.85, zorder=0)
ax1.axhline(1.0, color=SLATE, linestyle="--", linewidth=0.9, zorder=1)
ax1.axvline(-1.0, color=SLATE, linestyle=":", linewidth=0.85, zorder=1)
ax1.axvline(1.0, color=SLATE, linestyle=":", linewidth=0.85, zorder=1)

# Ideal BCS (zero inside gap, diverging at +-Delta)
ax1.plot(eps_pos, dos_pos, color=NAVY, linewidth=1.8, label=heb(r"$\mathrm{BCS}$ אידיאלית"), zorder=3)
ax1.plot(eps_neg, dos_neg, color=NAVY, linewidth=1.8, zorder=3)
ax1.plot([-1.0, 1.0], [0.0, 0.0], color=NAVY, linewidth=2.0, zorder=3)

# Broadened coherence peaks
ax1.plot(eps_all, dos_broad, color=BURGUNDY, linewidth=1.55, linestyle="-",
         label=heb(r"מריחת שיאים"), zorder=4)

# Direct annotations in open whitespace
ax1.annotate(
    heb(r"שיא קוהרנטיות"),
    xy=(-1.05, 2.16),
    xytext=(-2.18, 3.12),
    fontsize=8.6,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.95, shrinkA=3, shrinkB=6),
)
ax1.text(0.0, 0.72, heb(r"פער ספקטרלי" + "\n" + r"$2|\Delta|$"),
         color=OCHRE, fontsize=8.8, ha="center", va="center")
ax1.text(-2.98, 1.15, r"$N(0)$", color=SLATE, fontsize=8.8, ha="left", va="bottom")

ax1.set_xlim(-3.55, 3.55)
ax1.set_ylim(-0.08, 4.15)
ax1.set_xticks([-2, -1, 0, 1, 2])
ax1.set_xticklabels([r"$-2|\Delta|$", r"$-|\Delta|$", r"$0$", r"$|\Delta|$", r"$2|\Delta|$"])
ax1.set_yticks([0, 1, 2, 3, 4])
ax1.set_xlabel(heb(r"אנרגיה $\varepsilon$"))
ax1.set_ylabel(heb(r"צפיפות מצבים $\nu_{\mathrm{el}}(\varepsilon)/N(0)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ צפיפות המצבים החד-חלקיקית"))
ax1.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.95,
           edgecolor="#D5DCE2", fontsize=7.3, handlelength=1.45, borderpad=0.3)
ax1.grid(True, alpha=0.45)

# ------------------------------------------------------------------
# Panel (b): Geometric origin of 1/sqrt(eps - Delta) divergence
# ------------------------------------------------------------------
xi = np.linspace(-2.5, 2.5, 500)
E = np.sqrt(xi**2 + 1.0)

# Highlight two equal-width energy slices dE = 0.28
dE = 0.28
E_low = 1.0
E_high = 2.05
ax2.axhspan(E_low, E_low + dE, color=OCHRE, alpha=0.18, zorder=0)
ax2.axhspan(E_high, E_high + dE, color=SLATE, alpha=0.16, zorder=0)

ax2.plot(xi, E, color=NAVY, linewidth=1.9, zorder=3)

# Uniformly spaced k-points projected onto E(k)
xi_pts = np.linspace(-2.25, 2.25, 19)
E_pts = np.sqrt(xi_pts**2 + 1.0)
in_low = (E_pts >= E_low) & (E_pts <= E_low + dE)
in_high = (E_pts >= E_high) & (E_pts <= E_high + dE)

for xp, ep, fl, fh in zip(xi_pts, E_pts, in_low, in_high):
    c = OCHRE if fl else (BURGUNDY if fh else SLATE)
    sz = 26 if (fl or fh) else 12
    alpha_l = 0.55 if (fl or fh) else 0.22
    ax2.plot([xp, xp], [0.0, ep], color=c, linestyle=":", linewidth=0.75, alpha=alpha_l, zorder=1)
    ax2.scatter([xp], [ep], color=c, s=sz, zorder=4)

# Equal delta-E labels on right side
ax2.text(2.42, E_low + dE / 2.0, heb(r"צפיפות גבוהה"), color=OCHRE,
         fontsize=8.5, ha="right", va="center",
         bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.82))
ax2.text(0.0, E_high + dE / 2.0, heb(r"אותו חלון $\delta E$: מעט מצבים"), color=BURGUNDY,
         fontsize=8.4, ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85))
ax2.text(0.0, 0.36, heb(r"דגימה אחידה ב-$k$ סביב משטח פרמי"), color=SLATE,
         fontsize=8.3, ha="center", va="center")

ax2.set_xlim(-2.55, 2.55)
ax2.set_ylim(0.0, 3.0)
ax2.set_xticks([-2, -1, 0, 1, 2])
ax2.set_yticks([0, 1, 2, 3])
ax2.set_yticklabels([r"$0$", r"$|\Delta|$", r"$2|\Delta|$", r"$3|\Delta|$"])
ax2.set_xlabel(heb(r"אנרגיה נורמלית $v_F(k - k_F)/|\Delta|$"))
ax2.set_ylabel(heb(r"דיספרסיה $E_k$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ הצטברות מצבים בתחתית הפס"))
ax2.grid(True, alpha=0.45)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out_pdf}")
