#!/usr/bin/env python3
"""Figure 3: Kelly criterion logarithmic growth rate g(z) and typical vs. mean wealth."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter
from scipy.optimize import brentq
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.95)

p, q = 0.6, 0.4
z_star = p - q  # 0.2
g_func = lambda z: p * np.log(1.0 + z) + q * np.log(1.0 - z)
z_zero = brentq(g_func, z_star, 0.999)
g_star = g_func(z_star)

z = np.linspace(0.0, 0.72, 500)
g = g_func(z)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.95))
fig.subplots_adjust(wspace=0.30)

# --- Panel (a): Expected log-growth rate g(z) ---
ax1.axhline(0.0, color=SLATE, lw=0.9, ls="-")
ax1.fill_between(z, 0.0, g, where=(g >= 0.0), color=NAVY, alpha=0.12)
ax1.fill_between(z, 0.0, g, where=(g < 0.0), color=BURGUNDY, alpha=0.12)
ax1.plot(z, g, color=NAVY, lw=2.1)

ax1.plot([z_star, z_star], [0.0, g_star], color=NAVY, lw=1.1, ls=":")
ax1.plot([z_star], [g_star], "o", color=NAVY, ms=5.5, zorder=5)
ax1.plot([z_zero], [0.0], "o", color=BURGUNDY, ms=5.0, zorder=5)

ax1.annotate(
    heb(r"אופטימום קלי $z^* = p - q$"),
    xy=(z_star, g_star),
    xytext=(0.47, 0.048),
    fontsize=8.6,
    color=NAVY,
    ha="center",
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.0, shrinkB=6),
)
ax1.annotate(
    heb(r"סף התרוששות $z_0$"),
    xy=(z_zero, 0.0),
    xytext=(0.56, 0.017),
    fontsize=8.5,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.0, shrinkB=6),
)
ax1.annotate(
    heb("אזור הימור יתר\n" + r"($g(z) < 0$)"),
    xy=(0.54, -0.042),
    xytext=(0.24, -0.115),
    fontsize=8.5,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.0, shrinkB=4),
)

ax1.set_title(heb(r"(a) קצב צמיחה לוגריתמי $g(z)$ ($p=0.6$)"), pad=7)
ax1.set_xlabel(heb(r"שבר ההון המושקע בכל סיבוב $z$"))
ax1.set_ylabel(heb(r"תוחלת צמיחה $g(z) = \overline{\Delta\ln X}$"))
ax1.set_xlim(0.0, 0.72)
ax1.set_ylim(-0.18, 0.075)
ax1.grid(True)

# --- Panel (b): Mean vs. Typical (geometric) wealth after N = 20 rounds ---
N = 20
X0 = 100.0
z2 = np.linspace(0.0, 0.72, 500)
mean_wealth = X0 * (1.0 + (p - q) * z2) ** N
typ_wealth = X0 * np.exp(N * g_func(z2))

ax2.semilogy(z2, mean_wealth, color=BURGUNDY, lw=2.0, ls="--",
             label=heb(r"תוחלת אריתמטית $\overline{X_{20}}$"))
ax2.semilogy(z2, typ_wealth, color=NAVY, lw=2.2,
             label=heb(r"הון אופייני $X_0 e^{20 g(z)}$"))
ax2.axhline(X0, color=SLATE, lw=0.85, ls=":", label=heb(r"הון התחלתי $X_0$"))
ax2.axvline(z_star, color=NAVY, lw=1.0, ls=":")
ax2.plot([z_star], [X0 * np.exp(N * g_star)], "o", color=NAVY, ms=5.5, zorder=5)

ax2.set_title(heb(r"(b) תוחלת מול הון אופייני לאחר $N=20$ סיבובים"), pad=7)
ax2.set_xlabel(heb(r"שבר ההון המושקע $z$"))
ax2.set_ylabel(heb(r"הון $X_{20}$ (סולם לוגריתמי)"))
ax2.set_xlim(0.0, 0.72)
ax2.set_ylim(2.5, 2200.0)
ax2.yaxis.set_major_locator(FixedLocator([5, 20, 100, 500, 2000]))
ax2.yaxis.set_major_formatter(FixedFormatter(["5", "20", "100", "500", "2000"]))
ax2.yaxis.set_minor_locator(FixedLocator([]))
ax2.grid(True, which="major")
ax2.legend(loc="lower left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.2)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
