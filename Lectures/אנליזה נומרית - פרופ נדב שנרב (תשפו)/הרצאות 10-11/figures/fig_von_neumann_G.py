#!/usr/bin/env python3
"""Figure 3: Von Neumann amplification factor G(k) in the complex plane and |G|^2 vs k*dx."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=9.8, fig_width=6.4, fig_height=3.65)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.65))
fig.subplots_adjust(wspace=0.32, bottom=0.31)

theta = np.linspace(0.0, 2.0 * np.pi, 500)

# --- Panel (a): Complex G-plane ---
# Unit circle
ax1.plot(np.cos(theta), np.sin(theta), color=SLATE, linestyle="--", linewidth=1.3, label=heb("מעגל היחידה $|G|=1$"))
ax1.fill(np.cos(theta), np.sin(theta), color="#F2F6FB", alpha=0.65, zorder=0)

# 1. FTFS / Upwind stable r = 0.6
r_st = 0.6
G_up_st = (1.0 - r_st) + r_st * np.exp(1j * theta)
ax1.plot(G_up_st.real, G_up_st.imag, color=NAVY, linewidth=2.0, label=heb("אוילר קדמי ($r=0.6$, יציב)"))

# 2. FTFS / Upwind unstable r = 1.25
r_un = 1.25
G_up_un = (1.0 - r_un) + r_un * np.exp(1j * theta)
ax1.plot(G_up_un.real, G_up_un.imag, color=BURGUNDY, linewidth=1.6, linestyle=":", label=heb("אוילר קדמי ($r=1.25$, לא יציב)"))

# 3. Lax-Friedrichs r = 0.6
G_lf = np.cos(theta) + 1j * r_st * np.sin(theta)
ax1.plot(G_lf.real, G_lf.imag, color=OCHRE, linewidth=1.9, label=heb("לקס–פרידריכס ($r=0.6$, יציב)"))

# 4. FTCS r = 0.6 (vertical segment Re G = 1, Im G in [-r, r])
G_ftcs = 1.0 + 1j * r_st * np.sin(theta)
ax1.plot(G_ftcs.real, G_ftcs.imag, color=BURGUNDY, linewidth=2.4, label=heb("נגזרת סימטרית FTCS"))

ax1.axhline(0.0, color=SLATE, linewidth=0.6, alpha=0.5)
ax1.axvline(0.0, color=SLATE, linewidth=0.6, alpha=0.5)
ax1.plot([1.0], [0.0], "o", color="black", markersize=3.5, zorder=5)

ax1.set_aspect("equal", adjustable="box")
ax1.set_xlim(-1.68, 1.42)
ax1.set_ylim(-1.42, 1.42)
ax1.set_xlabel(heb("חלק ממשי $\\mathrm{Re}(G)$"))
ax1.set_ylabel(heb("חלק מדומה $\\mathrm{Im}(G)$"))
ax1.set_title(heb("(a) מסלולי $G(k)$ במישור המרוכב"), pad=6)
ax1.grid(True)
ax1.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.29),
    ncol=2,
    frameon=True,
    facecolor="white",
    framealpha=0.95,
    fontsize=7.3,
    handlelength=1.4,
    columnspacing=0.9,
)

# --- Panel (b): |G(k*dx)|^2 vs k*dx in [0, pi] for r = 0.6 ---
kd = np.linspace(0.0, np.pi, 400)
G2_up = 1.0 - 2.0 * r_st * (1.0 - r_st) * (1.0 - np.cos(kd))
G2_ftcs = 1.0 + (r_st ** 2) * (np.sin(kd) ** 2)
G2_lf = (np.cos(kd) ** 2) + (r_st ** 2) * (np.sin(kd) ** 2)

ax2.axhline(1.0, color=SLATE, linestyle="--", linewidth=1.2, label=heb("גבול היציבות $|G|^2=1$"))
ax2.plot(kd, G2_ftcs, color=BURGUNDY, linewidth=2.0, label=heb("סכמת FTCS"))
ax2.plot(kd, G2_up, color=NAVY, linewidth=2.0, label=heb("אוילר קדמי"))
ax2.plot(kd, G2_lf, color=OCHRE, linewidth=2.0, label=heb("לקס–פרידריכס"))

ax2.fill_between(kd, 1.0, 1.55, color="#FCF4F4", alpha=0.55, zorder=0)
ax2.set_xlim(0.0, np.pi)
ax2.set_ylim(0.0, 1.55)
ax2.set_xticks([0.0, np.pi / 2.0, np.pi])
ax2.set_xticklabels(["$0$", "$\\pi/2$", "$\\pi$"])
ax2.set_xlabel(heb("פאזת סריג $k\\Delta x$"))
ax2.set_ylabel(heb("פקטור הגברה בריבוע $|G|^2$"))
ax2.set_title(heb("(b) ערך $|G(k\\Delta x)|^2$ עבור $r=0.6$"), pad=6)
ax2.grid(True)
ax2.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.29),
    ncol=2,
    frameon=True,
    facecolor="white",
    framealpha=0.95,
    fontsize=7.4,
    handlelength=1.4,
    columnspacing=1.0,
)

ax2.text(
    np.pi * 0.5, 1.43,
    heb("אזור אי-יציבות ($|G|^2 > 1$)"),
    color=BURGUNDY, fontsize=8.0, ha="center", va="center",
)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path}")
