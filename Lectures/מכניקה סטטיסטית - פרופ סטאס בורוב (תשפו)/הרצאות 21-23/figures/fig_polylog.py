#!/usr/bin/env python3
"""Exact polylogarithm functions F_{3/2}(xi) and F_{5/2}(xi) on [0, 1]."""

from pathlib import Path
import numpy as np
from scipy.special import zeta, gamma
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=3.6)


def polylog_half_int(alpha: float, xi: np.ndarray) -> np.ndarray:
    """Compute F_alpha(xi) = sum_{n=1}^inf xi^n / n^alpha accurately on [0, 1]."""
    out = np.zeros_like(xi, dtype=float)
    n_idx = np.arange(1, 300, dtype=float)
    for idx, x in enumerate(xi):
        if x <= 0.0:
            out[idx] = 0.0
        elif x >= 1.0:
            out[idx] = float(zeta(alpha))
        elif x < 0.7:
            out[idx] = float(np.sum((x ** n_idx) / (n_idx ** alpha)))
        else:
            # Exact Robinson expansion in t = -ln(x) for non-integer alpha
            t = -np.log(x)
            val = gamma(1.0 - alpha) * (t ** (alpha - 1.0))
            fact = 1.0
            for k in range(18):
                if k > 0:
                    fact *= k
                val += (((-t) ** k) / fact) * float(zeta(alpha - k))
            out[idx] = val
    return out


xi = np.concatenate([np.linspace(0.0, 0.95, 250), np.linspace(0.95, 1.0, 250)])
f32 = polylog_half_int(1.5, xi)
f52 = polylog_half_int(2.5, xi)

z32 = float(zeta(1.5))
z52 = float(zeta(2.5))

fig, ax = plt.subplots()

ax.plot(xi, f32, color=NAVY, linewidth=2.2,
        label=heb(r"$F_{3/2}(\xi) = \sum_{n=1}^{\infty} \frac{\xi^n}{n^{3/2}}$"))
ax.plot(xi, f52, color=BURGUNDY, linewidth=2.2,
        label=heb(r"$F_{5/2}(\xi) = \sum_{n=1}^{\infty} \frac{\xi^n}{n^{5/2}}$"))
ax.plot(xi, xi, color=SLATE, linestyle="--", linewidth=1.3,
        label=heb(r"הגבול הקלאסי $F_\alpha(\xi) \approx \xi$"))

# Endpoint markers and dashed guides
ax.scatter([1.0, 1.0], [z32, z52], color=[NAVY, BURGUNDY], s=36, zorder=5)
ax.vlines(1.0, 0.0, z32, color=SLATE, linestyle=":", linewidth=1.1)
ax.hlines(z32, 0.0, 1.0, color=NAVY, linestyle=":", linewidth=1.0, alpha=0.75)
ax.hlines(z52, 0.0, 1.0, color=BURGUNDY, linestyle=":", linewidth=1.0, alpha=0.75)

# Direct adjacent endpoint labels
ax.text(0.97, z32 + 0.07, r"$\zeta(3/2) \approx 2.612$",
        ha="right", va="bottom", fontsize=9.5, color=NAVY)
ax.text(0.04, z52 + 0.06, r"$\zeta(5/2) \approx 1.341$",
        ha="left", va="bottom", fontsize=9.5, color=BURGUNDY)
ax.annotate(
    heb(r"נגזרת מתבדרת ב-$\xi \to 1^-$"),
    xy=(0.992, 2.38),
    xytext=(0.56, 2.15),
    fontsize=9.0,
    color=NAVY,
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=0.9, shrinkB=6),
)

ax.set_xlim(0.0, 1.06)
ax.set_ylim(0.0, 2.95)
ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_xlabel(heb(r"הפליטות $\xi = e^{\beta\mu}$"))
ax.set_ylabel(heb(r"ערך הפונקציה $F_\alpha(\xi)$"))
ax.set_title(heb(r"פונקציות הפולילוגריתם $F_{3/2}(\xi)$ ו-$F_{5/2}(\xi)$ בתחום הפיזיקלי $\xi \in [0,1]$"))
ax.grid(True)
ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92)

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
plt.close(fig)
print(f"Saved {out_path}")
