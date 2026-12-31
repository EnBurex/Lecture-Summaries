#!/usr/bin/env python3
"""Figure 2: Extensivity limits — surface-to-volume scaling and screening."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 3.0))

# --- Panel (a): Bare 1/r potential vs. screened Yukawa potential e^{-r/r0}/r ---
x = np.linspace(0.28, 4.5, 400)  # r / r0
u_bare = 1.0 / x
u_screened = np.exp(-x) / x

ax1.plot(x, u_bare, color=BURGUNDY, lw=2.0, ls="--",
         label=heb(r"אינטראקציה חשופה $(1/r)$"))
ax1.plot(x, u_screened, color=NAVY, lw=2.1,
         label=heb(r"אינטראקציה ממוסכת $(e^{-r/r_0}/r)$"))

ax1.axvline(1.0, color=OCHRE, lw=1.1, ls=":")
ax1.text(1.08, 2.35, heb(r"$r = r_0$"), color=OCHRE, fontsize=9.0, ha="left", va="center")

ax1.set_xlabel(heb(r"מרחק מנורמל $r / r_0$"))
ax1.set_ylabel(heb(r"פוטנציאל זוגי $u(r)$ (יח' שרירותיות)"))
ax1.set_title(heb(r"$\mathrm{(a)}$ מיסוך אלקטרומגנטי וטווח אינטראקציה"), fontsize=10.3, pad=6)
ax1.set_xlim(0.25, 4.5)
ax1.set_ylim(0, 3.6)
ax1.grid(True, color=SLATE, alpha=0.22, lw=0.6)
ax1.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor=SLATE, fontsize=8.4)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# --- Panel (b): Surface-to-volume fraction N_surf / N_bulk ~ N^{-1/3} ---
N = np.logspace(1, 24, 400)
ratio_3d = 6.0 * (N ** (-1.0 / 3.0))  # cube of side N^{1/3}
ratio_3d = np.minimum(ratio_3d, 1.0)

ax2.loglog(N, ratio_3d, color=NAVY, lw=2.1,
           label=heb(r"גוף תלת-ממדי $(N_{\mathrm{surf}}/N \sim N^{-1/3})$"))
ax2.axhline(1.0, color=BURGUNDY, lw=1.6, ls="--",
            label=heb(r"שכבה דקה / גבול דומיננטי $(\sim O(1))$"))

ax2.scatter([6.02e23], [6.0 * (6.02e23 ** (-1.0 / 3.0))], color=OCHRE, s=36,
            zorder=5, edgecolor="white", lw=0.7)
ax2.text(3.5e23, 2.5e-6, heb(r"$N \sim N_A$"), color=OCHRE, fontsize=8.8, ha="right", va="bottom")

ax2.set_xlabel(heb(r"מספר חלקיקים $N$"))
ax2.set_ylabel(heb(r"יחס שפה לנפח $N_{\mathrm{surf}} / N$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ הזנחת אנרגיית השפה בגבול המקרוסקופי"), fontsize=10.3, pad=6)
ax2.set_xlim(1e1, 1e24)
ax2.set_ylim(1e-9, 3.0)
ax2.set_xticks([1e2, 1e8, 1e14, 1e20])
ax2.set_yticks([1e0, 1e-3, 1e-6, 1e-9])
ax2.minorticks_off()
ax2.grid(True, color=SLATE, alpha=0.22, lw=0.6)
ax2.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor=SLATE, fontsize=8.0)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
