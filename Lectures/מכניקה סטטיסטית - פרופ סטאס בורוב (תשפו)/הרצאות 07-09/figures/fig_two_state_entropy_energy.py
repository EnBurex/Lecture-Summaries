#!/usr/bin/env python3
"""Two-state model in the microcanonical ensemble:
(a) Dimensionless entropy S / (N k_B) vs. E / (N eps), showing symmetry around E/(N eps) = 1/2.
(b) Average energy E / (N eps) vs. dimensionless temperature k_B T / eps, saturating at 1/2.
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, NAVY_BG, OCHRE_BG

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.75)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.75))

# --- Panel (a): Entropy S / (N k_B) vs. x = E / (N eps) ---
x = np.linspace(1e-5, 1.0 - 1e-5, 600)
s = -((1.0 - x) * np.log(1.0 - x) + x * np.log(x))
s_max = np.log(2.0)

ax1.axvspan(0.0, 0.5, color=NAVY_BG, alpha=0.85, zorder=0)
ax1.axvspan(0.5, 1.0, color=OCHRE_BG, alpha=0.85, zorder=0)
ax1.plot(x, s, color=NAVY, linewidth=2.0, zorder=3)
ax1.axvline(0.5, color=SLATE, linestyle="--", linewidth=1.0, zorder=2)
ax1.scatter([0.5], [s_max], color=BURGUNDY, s=30, zorder=5)

ax1.text(
    0.50,
    s_max + 0.04,
    r"$\ln 2$",
    color=BURGUNDY,
    ha="center",
    va="bottom",
    fontsize=9.5,
    bbox=dict(facecolor="white", edgecolor="none", pad=1.2, alpha=0.88),
    zorder=6,
)
ax1.text(0.24, 0.14, heb(r"$T > 0$"), color=NAVY, ha="center", va="center", fontsize=9.5)
ax1.text(0.76, 0.14, heb(r"$T < 0$"), color=OCHRE, ha="center", va="center", fontsize=9.5)

ax1.set_xlim(0.0, 1.0)
ax1.set_ylim(0.0, 0.85)
ax1.set_xticks([0.0, 0.25, 0.5, 0.75, 1.0])
ax1.set_xticklabels(["0", "0.25", "0.5", "0.75", "1"])
ax1.set_xlabel(heb(r"אנרגיה מנורמלת $E / (N\epsilon)$"))
ax1.set_ylabel(heb(r"אנטרופיה $S / (N k_B)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ אנטרופיה כפונקציה של האנרגיה"))
ax1.grid(True, linestyle=":", alpha=0.6)

# --- Panel (b): Energy E / (N eps) vs. t = k_B T / eps ---
t = np.linspace(1e-3, 5.0, 600)
e_norm = 1.0 / (np.exp(1.0 / t) + 1.0)

ax2.plot(t, e_norm, color=NAVY, linewidth=2.0, zorder=3)
ax2.axhline(0.5, color=SLATE, linestyle="--", linewidth=1.1, zorder=2)
ax2.text(
    2.55,
    0.535,
    heb(r"רוויה אסימפטוטית $E \to N\epsilon / 2$"),
    color=SLATE,
    ha="center",
    va="bottom",
    fontsize=9.0,
)

ax2.set_xlim(0.0, 5.0)
ax2.set_ylim(0.0, 0.64)
ax2.set_yticks([0.0, 0.25, 0.5])
ax2.set_yticklabels(["0", "0.25", "0.5"])
ax2.set_xlabel(heb(r"טמפרטורה מנורמלת $k_B T / \epsilon$"))
ax2.set_ylabel(heb(r"אנרגיה ממוצעת $E / (N\epsilon)$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ אנרגיה כפונקציה של הטמפרטורה"))
ax2.grid(True, linestyle=":", alpha=0.6)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
