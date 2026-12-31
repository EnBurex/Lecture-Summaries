#!/usr/bin/env python3
"""Exact Airy function Ai(x_tilde) vs its left and right WKB asymptotic envelopes."""

from pathlib import Path
import numpy as np
from scipy import special
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.2, fig_height=3.15)

x_all = np.linspace(-10.0, 4.5, 1200)
ai_exact, _, _, _ = special.airy(x_all)

# Right WKB asymptote (x > 0): 1/(2 sqrt(pi)) x^{-1/4} exp(-2/3 x^{3/2})
x_pos = np.linspace(0.28, 4.5, 400)
ai_right = (1.0 / (2.0 * np.sqrt(np.pi))) * (x_pos ** -0.25) * np.exp(-(2.0 / 3.0) * (x_pos ** 1.5))

# Left WKB asymptote (x < 0): 1/sqrt(pi) (-x)^{-1/4} sin(2/3 (-x)^{3/2} + pi/4)
x_neg = np.linspace(-10.0, -0.32, 700)
ai_left = (1.0 / np.sqrt(np.pi)) * ((-x_neg) ** -0.25) * np.sin((2.0 / 3.0) * ((-x_neg) ** 1.5) + np.pi / 4.0)

fig, ax = plt.subplots(figsize=(6.2, 3.15))

# Highlight turning-point zone around x_tilde = 0
ax.axvspan(-0.85, 0.85, color=SLATE, alpha=0.11, zorder=0)
ax.axvline(0.0, color=SLATE, lw=0.9, ls=":", zorder=1)
ax.axhline(0.0, color=SLATE, lw=0.7, alpha=0.6, zorder=1)

ax.plot(x_all, ai_exact, color=NAVY, lw=2.0, label=heb(r"פתרון מדויק $\mathrm{Ai}(\tilde{x})$"), zorder=4)
ax.plot(x_neg, ai_left, color=OCHRE, lw=1.45, ls="--",
        label=heb(r"אסימפטוטיקה שמאלית: $\frac{1}{\sqrt{\pi}}(-\tilde{x})^{-1/4}\sin\!\left(\frac{2}{3}(-\tilde{x})^{3/2}+\frac{\pi}{4}\right)$"),
        zorder=5)
ax.plot(x_pos, ai_right, color=BURGUNDY, lw=1.55, ls="--",
        label=heb(r"אסימפטוטיקה ימנית: $\frac{1}{2\sqrt{\pi}}\tilde{x}^{-1/4}e^{-\frac{2}{3}\tilde{x}^{3/2}}$"),
        zorder=5)

# Clean direct annotations in open whitespace below the curves
ax.text(-5.6, -0.54, heb(r"תחום מותר קלאסית ($\tilde{x} < 0$)"), color=OCHRE, ha="center", va="center", fontsize=9.0)
ax.text(2.75, -0.54, heb(r"תחום אסור ($\tilde{x} > 0$)"), color=BURGUNDY, ha="center", va="center", fontsize=9.0)
ax.text(0.0, -0.66, heb(r"נקודת מפנה"), color=SLATE, ha="center", va="center", fontsize=8.4)

ax.set_xlim(-10.0, 4.5)
ax.set_ylim(-0.74, 0.98)
ax.set_yticks([-0.6, -0.3, 0.0, 0.3, 0.6, 0.9])
ax.set_xlabel(heb(r"קואורדינטה מותאמת $\tilde{x} = a^{1/3}\epsilon^{-2/3} x$"))
ax.set_ylabel(heb(r"$\mathrm{Ai}(\tilde{x})$"))
ax.set_title(heb(r"פונקציית איירי $\mathrm{Ai}(\tilde{x})$ וחיבור שתי האסימפטוטיקות של $\mathrm{WKB}$"))
ax.legend(loc="upper right", frameon=True, framealpha=0.95, edgecolor="#D5DCE2", fontsize=8.1)
ax.grid(True, alpha=0.45)

fig.tight_layout()
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf)
print(f"Saved {out_pdf}")
