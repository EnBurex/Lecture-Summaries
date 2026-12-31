#!/usr/bin/env python3
"""Figure 1: Magnetic induction B(H) and magnetization -4*pi*M(H) for Type I vs Type II superconductors."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.2)

# Parameterization with equal thermodynamic area under -4*pi*M(H) = 0.5 * Hc^2
# For Type II (illustrative kappa ~ 2.0): Hc1 = 0.45 Hc, Hc2 = 2.6 Hc
hc1 = 0.45
hc2 = 2.60

h_max = 3.2
h_meissner_1 = np.linspace(0.0, 1.0, 200)
h_normal_1 = np.linspace(1.0, h_max, 200)

# Construct smooth Type II -4*pi*M(H) curve on [hc1, hc2]:
# Starts at hc1 with infinite negative slope (logarithmic vortex entry),
# vanishes linearly at hc2 (Abrikosov lattice), and satisfies area conservation:
# int_0^{hc1} h dh + int_{hc1}^{hc2} m(h) dh = 0.5
h_mix = np.linspace(hc1, hc2, 500)
u = (h_mix - hc1) / (hc2 - hc1)  # in [0, 1]
# Model shape: hc1 * (1 - u^p)^q with p < 1 for infinite initial slope, q = 1 for linear vanishing at hc2
# Tune p so that total area equals 0.500 exactly
target_area = 0.5 - 0.5 * hc1**2
# Binary search for p in (0.05, 0.99)
lo, hi = 0.05, 0.99
for _ in range(60):
    mid = 0.5 * (lo + hi)
    m_try = hc1 * (1.0 - u**mid)
    area_try = np.trapezoid(m_try, h_mix)
    if area_try > target_area:
        hi = mid
    else:
        lo = mid
p_opt = 0.5 * (lo + hi)
m_mix = hc1 * (1.0 - u**p_opt)
b_mix = h_mix - m_mix

h_meissner_2 = np.linspace(0.0, hc1, 120)
h_normal_2 = np.linspace(hc2, h_max, 120)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.2), sharex=True)

# --- Panel (a): B(H) / Hc ---
# Reference normal-state line B = H
h_ref = np.linspace(0.0, h_max, 200)
ax1.plot(h_ref, h_ref, color=SLATE, ls=":", lw=1.0, alpha=0.8, label=heb(r"מצב נורמלי: $B = H$"))

# Shaded mixed phase region
ax1.axvspan(hc1, hc2, color=OCHRE, alpha=0.09, zorder=0)

# Type I
ax1.plot(h_meissner_1, np.zeros_like(h_meissner_1), color=NAVY, lw=2.0, label=heb(r"סוג $\mathrm{I}$, $\kappa < 1/\sqrt{2}$"))
ax1.plot([1.0, 1.0], [0.0, 1.0], color=NAVY, lw=1.5, ls="--")
ax1.plot(h_normal_1, h_normal_1, color=NAVY, lw=2.0)

# Type II
ax1.plot(h_meissner_2, np.zeros_like(h_meissner_2), color=BURGUNDY, lw=2.0, ls="-", label=heb(r"סוג $\mathrm{II}$, $\kappa > 1/\sqrt{2}$"))
ax1.plot(h_mix, b_mix, color=BURGUNDY, lw=2.0)
ax1.plot(h_normal_2, h_normal_2, color=BURGUNDY, lw=2.0)

# Vertical reference markers
for xv, lbl, col in [(hc1, r"$H_{c1}$", BURGUNDY), (1.0, r"$H_c$", NAVY), (hc2, r"$H_{c2}$", BURGUNDY)]:
    ax1.axvline(xv, color=col, ls=":", lw=0.85, alpha=0.65)

ax1.set_xticks([0, hc1, 1.0, hc2])
ax1.set_xticklabels([r"$0$", r"$H_{c1}$", r"$H_c$", r"$H_{c2}$"])
ax1.set_xlim(0, h_max)
ax1.set_ylim(-0.08, h_max)
ax1.set_xlabel(heb(r"שדה מגנטי חיצוני $H / H_c$"))
ax1.set_ylabel(heb(r"שדה מגנטי פנימי $B / H_c$"))
ax1.set_title(heb(r"השראת השדה הפנימי $B(H)$"), pad=8)
ax1.text(0.0, 1.03, "(a)", transform=ax1.transAxes, ha="left", va="bottom", fontsize=10.0, fontweight="bold")
ax1.grid(True, axis="y", alpha=0.5)
ax1.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D0D7DE", fontsize=8.3)

# --- Panel (b): -4*pi*M(H) / Hc ---
ax2.axvspan(hc1, hc2, color=OCHRE, alpha=0.09, zorder=0)

# Type I
ax2.plot(h_meissner_1, h_meissner_1, color=NAVY, lw=2.0, label=heb(r"סוג $\mathrm{I}$"))
ax2.plot([1.0, 1.0], [1.0, 0.0], color=NAVY, lw=1.5, ls="--")
ax2.plot(h_normal_1, np.zeros_like(h_normal_1), color=NAVY, lw=2.0)

# Type II
ax2.plot(h_meissner_2, h_meissner_2, color=BURGUNDY, lw=2.0, label=heb(r"סוג $\mathrm{II}$"))
ax2.plot(h_mix, m_mix, color=BURGUNDY, lw=2.0)
ax2.plot(h_normal_2, np.zeros_like(h_normal_2), color=BURGUNDY, lw=2.0)

# Fill equal-area hint gently under Type II mixed tail
ax2.fill_between(h_mix, 0, m_mix, color=BURGUNDY, alpha=0.10)

for xv, col in [(hc1, BURGUNDY), (1.0, NAVY), (hc2, BURGUNDY)]:
    ax2.axvline(xv, color=col, ls=":", lw=0.85, alpha=0.65)

# Phase labels placed cleanly in whitespace
ax2.text(0.22, 1.07, heb("מייסנר"), ha="center", va="bottom", fontsize=8.2, color=SLATE)
ax2.text(0.5 * (hc1 + hc2), 1.07, heb("פאזה מעורבת (מערבולות)"), ha="center", va="bottom", fontsize=8.2, color=OCHRE)
ax2.text(2.90, 1.07, heb("נורמלי"), ha="center", va="bottom", fontsize=8.2, color=SLATE)

ax2.set_xticks([0, hc1, 1.0, hc2])
ax2.set_xticklabels([r"$0$", r"$H_{c1}$", r"$H_c$", r"$H_{c2}$"])
ax2.set_xlim(0, h_max)
ax2.set_ylim(-0.05, 1.24)
ax2.set_xlabel(heb(r"שדה מגנטי חיצוני $H / H_c$"))
ax2.set_ylabel(heb(r"מגנטיזציה $-4\pi M / H_c$"))
ax2.set_title(heb(r"תגובת המגנטיזציה $-4\pi M(H)$"), pad=8)
ax2.text(0.0, 1.03, "(b)", transform=ax2.transAxes, ha="left", va="bottom", fontsize=10.0, fontweight="bold")
ax2.grid(True, axis="y", alpha=0.5)
ax2.legend(loc="center right", frameon=True, framealpha=0.92, edgecolor="#D0D7DE", fontsize=8.3)

for ax in (ax1, ax2):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.align_xlabels()
fig.tight_layout(w_pad=1.6)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
