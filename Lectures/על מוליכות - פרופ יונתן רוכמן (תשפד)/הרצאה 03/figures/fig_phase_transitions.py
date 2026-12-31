#!/usr/bin/env python3
"""Comparison of phase transitions without symmetry breaking (1st order) vs with symmetry breaking (2nd order)."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=9.8)

fig, axes = plt.subplots(2, 2, figsize=(6.5, 4.75))
(ax1, ax2), (ax3, ax4) = axes

# ------------------------------------------------------------------
# (a) Potential without symmetry: F(phi) = -alpha*phi - 0.5*phi^2 + 0.25*phi^4
# ------------------------------------------------------------------
phi = np.linspace(-1.7, 1.7, 500)
F_a1 = 0.28 * phi - 0.5 * phi**2 + 0.25 * phi**4    # alpha = -0.28 < 0 (A lower)
F_a2 = -0.28 * phi - 0.5 * phi**2 + 0.25 * phi**4   # alpha = +0.28 > 0 (B lower)

ax1.axhline(0.0, color=SLATE, lw=0.7, alpha=0.6)
ax1.axvline(0.0, color=SLATE, lw=0.7, alpha=0.6)
ax1.plot(phi, F_a1, color=NAVY, lw=2.0, label=heb(r"מינימום $A$, $\alpha < \alpha_c$"))
ax1.plot(phi, F_a2, color=BURGUNDY, lw=2.0, ls="--", label=heb(r"מינימום $B$, $\alpha > \alpha_c$"))

idx_A = np.argmin(F_a1[phi < 0])
idx_B = np.where(phi > 0)[0][np.argmin(F_a2[phi > 0])]
ax1.plot(phi[idx_A], F_a1[idx_A], "o", color=NAVY, ms=5.0, zorder=5)
ax1.plot(phi[idx_B], F_a2[idx_B], "o", color=BURGUNDY, ms=5.0, zorder=5)
ax1.text(phi[idx_A], F_a1[idx_A] - 0.14, r"$A$", ha="center", va="top", fontsize=9.5, color=NAVY, fontweight="bold")
ax1.text(phi[idx_B], F_a2[idx_B] - 0.14, r"$B$", ha="center", va="top", fontsize=9.5, color=BURGUNDY, fontweight="bold")

ax1.set_xlim(-1.7, 1.7)
ax1.set_ylim(-0.92, 1.02)
ax1.set_xlabel(heb(r"קואורדינטת מצב $\phi$"))
ax1.set_ylabel(heb(r"אנרגיה חופשית $F(\phi)$"))
ax1.set_title(heb(r"(א) ללא שינוי סימטריה: $-\alpha\phi$"), fontsize=9.7, pad=5)
ax1.legend(loc="upper center", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.8)
ax1.grid(True, color="#E2E8F0", lw=0.6)

# ------------------------------------------------------------------
# (b) Potential with symmetry: F(phi) = -0.5*alpha*phi^2 + 0.25*phi^4
# ------------------------------------------------------------------
F_s1 = 0.45 * phi**2 + 0.25 * phi**4
F_s2 = -0.65 * phi**2 + 0.25 * phi**4
F_s_1st = 0.22 * phi**2 - 0.36 * phi**4 + 0.14 * phi**6

ax2.axhline(0.0, color=SLATE, lw=0.7, alpha=0.6)
ax2.axvline(0.0, color=SLATE, lw=0.7, alpha=0.6)
ax2.plot(phi, F_s1, color=NAVY, lw=2.0, label=heb(r"מצב סימטרי ($\alpha < \alpha_c$)"))
ax2.plot(phi, F_s2, color=BURGUNDY, lw=2.0, label=heb(r"מינימה מנוונים ($\alpha > \alpha_c$)"))
ax2.plot(phi, F_s_1st, color=OCHRE, lw=1.35, ls=":", label=heb(r"סדר ראשון סימטרי ($u_4 < 0$)"))

p0 = np.sqrt(1.3)
ax2.plot(0.0, 0.0, "o", color=NAVY, ms=5.0, zorder=5)
ax2.plot([-p0, p0], [-0.4225, -0.4225], "o", color=BURGUNDY, ms=5.0, zorder=5)
ax2.text(-p0, -0.54, r"$B_1$", ha="center", va="top", fontsize=9.2, color=BURGUNDY, fontweight="bold")
ax2.text(p0, -0.54, r"$B_2$", ha="center", va="top", fontsize=9.2, color=BURGUNDY, fontweight="bold")

ax2.set_xlim(-1.7, 1.7)
ax2.set_ylim(-0.92, 1.02)
ax2.set_xlabel(heb(r"פרמטר סדר $\phi$"))
ax2.set_ylabel(heb(r"אנרגיה חופשית $F(\phi)$"))
ax2.set_title(heb(r"(ב) עם שבירת סימטריה: $-\alpha\phi^2$"), fontsize=9.7, pad=5)
ax2.legend(loc="upper center", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.5)
ax2.grid(True, color="#E2E8F0", lw=0.6)

# ------------------------------------------------------------------
# (c) F_min(alpha) for 1st-order transition (crossing minima) + P-T inset
# ------------------------------------------------------------------
al = np.linspace(-0.35, 0.35, 300)
FA_branch, FB_branch = [], []
for a in al:
    roots = np.roots([1.0, 0.0, -1.0, -a])
    real_r = np.sort(roots[np.isclose(roots.imag, 0)].real)
    phiA, phiB = real_r[0], real_r[-1]
    FA_branch.append(-a * phiA - 0.5 * phiA**2 + 0.25 * phiA**4)
    FB_branch.append(-a * phiB - 0.5 * phiB**2 + 0.25 * phiB**4)
FA_branch = np.array(FA_branch)
FB_branch = np.array(FB_branch)
Fmin_1st = np.minimum(FA_branch, FB_branch)

ax3.axvline(0.0, color=SLATE, lw=0.9, ls="--")
ax3.plot(al, FA_branch, color=NAVY, lw=1.25, ls=":", alpha=0.8)
ax3.plot(al, FB_branch, color=BURGUNDY, lw=1.25, ls=":", alpha=0.8)
ax3.plot(al[al <= 0], Fmin_1st[al <= 0], color=NAVY, lw=2.3, label=heb(r"ענף $A$"))
ax3.plot(al[al >= 0], Fmin_1st[al >= 0], color=BURGUNDY, lw=2.3, label=heb(r"ענף $B$"))
ax3.plot(0.0, -0.25, "o", color=OCHRE, ms=5.2, zorder=6)
# Place "קפיצה בשיפוע" cleanly to the LEFT of the orange dot
ax3.text(-0.04, -0.25, heb(r"קפיצה בשיפוע"), ha="right", va="center", fontsize=8.3, color=OCHRE)

# Compact P-T phase diagram inset in UPPER-RIGHT corner
ins = ax3.inset_axes([0.55, 0.50, 0.42, 0.46])
ins.set_facecolor("white")
ins.set_zorder(7)
t_sub = np.linspace(0.06, 0.32, 50)
p_sub = 0.05 + 0.25 * ((t_sub - 0.06) / 0.26) ** 1.5
t_fus = np.linspace(0.32, 0.38, 50)
p_fus = 0.30 + 0.62 * ((t_fus - 0.32) / 0.06)
t_vap = np.linspace(0.32, 0.72, 50)
p_vap = 0.30 + 0.34 * ((t_vap - 0.32) / 0.40) ** 1.35

ins.plot(t_sub, p_sub, color=SLATE, lw=1.2)
ins.plot(t_fus, p_fus, color=SLATE, lw=1.2)
ins.plot(t_vap, p_vap, color=NAVY, lw=1.5)
ins.plot(0.72, 0.64, "o", color=OCHRE, ms=4.0, zorder=5)
ins.text(0.16, 0.66, heb(r"מוצק"), fontsize=6.7, ha="center", color=SLATE)
ins.text(0.50, 0.78, heb(r"נוזל"), fontsize=6.7, ha="center", color=NAVY)
ins.text(0.68, 0.18, heb(r"גז"), fontsize=6.7, ha="center", color=BURGUNDY)
ins.text(0.86, 0.68, heb(r"נק'"), fontsize=6.3, ha="center", va="bottom", color=OCHRE)
ins.text(0.86, 0.56, heb(r"קריטית"), fontsize=6.3, ha="center", va="top", color=OCHRE)
ins.set_xlim(0, 1.08)
ins.set_ylim(0, 1.0)
ins.set_xticks([])
ins.set_yticks([])
# P at the top of the vertical axis (matching T at the right end of the horizontal axis)
ins.text(-0.06, 0.98, r"$P$", transform=ins.transAxes, ha="right", va="top", fontsize=7.5)
ins.text(0.98, -0.06, r"$T$", transform=ins.transAxes, ha="right", va="top", fontsize=7.5)
for sp in ["top", "right"]:
    ins.spines[sp].set_visible(False)

ax3.set_xlim(-0.35, 0.35)
ax3.set_ylim(-0.68, -0.02)
ax3.set_xlabel(heb(r"פרמטר כוונון $\alpha - \alpha_c$"))
ax3.set_ylabel(heb(r"ערך המינימום $F_{\min}(\alpha)$"))
ax3.set_title(heb(r"(ג) מעבר מסדר ראשון (חציית מינימה)"), fontsize=9.6, pad=5)
ax3.legend(loc="lower left", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.8)
ax3.grid(True, color="#E2E8F0", lw=0.6)

# ------------------------------------------------------------------
# (d) F_min(alpha) for 2nd-order symmetry-breaking transition
# ------------------------------------------------------------------
al2 = np.linspace(-0.8, 1.15, 400)
Fmin_2nd = np.where(al2 > 0, -0.25 * al2**2, 0.0)

ax4.axvline(0.0, color=SLATE, lw=0.9, ls="--")
ax4.plot(al2[al2 <= 0], Fmin_2nd[al2 <= 0], color=NAVY, lw=2.3, label=heb(r"פאזה סימטרית ($F_{\min}=0$)"))
ax4.plot(al2[al2 >= 0], Fmin_2nd[al2 >= 0], color=BURGUNDY, lw=2.3, label=heb(r"פאזה שבורה ($-\alpha^2/4u$)"))
ax4.plot(0.0, 0.0, "o", color=OCHRE, ms=5.2, zorder=6)
ax4.text(0.06, 0.028, heb(r"נגזרת ראשונה רציפה"), ha="left", va="bottom", fontsize=8.3, color=OCHRE)

ax4.set_xlim(-0.8, 1.15)
ax4.set_ylim(-0.40, 0.14)
ax4.set_xlabel(heb(r"פרמטר כוונון $\alpha - \alpha_c$"))
ax4.set_ylabel(heb(r"ערך המינימום $F_{\min}(\alpha)$"))
ax4.set_title(heb(r"(ד) מעבר מסדר שני (צמיחת מינימה מנוונים)"), fontsize=9.6, pad=5)
ax4.legend(loc="lower left", frameon=True, framealpha=0.94, edgecolor="#D0D7DE", fontsize=7.8)
ax4.grid(True, color="#E2E8F0", lw=0.6)

fig.align_xlabels()
fig.align_ylabels()
fig.tight_layout(h_pad=1.3, w_pad=1.5)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out}")
