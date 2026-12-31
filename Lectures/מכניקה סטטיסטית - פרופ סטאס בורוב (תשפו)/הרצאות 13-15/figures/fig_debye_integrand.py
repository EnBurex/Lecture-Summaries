#!/usr/bin/env python3
"""Figure: Dimensionless Debye integrand g(u) = u^4 e^u / (e^u - 1)^2 and its two asymptotic regimes."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, NAVY_BG, BURGUNDY_BG

setup_hebrew_mpl(font_size=10.2, fig_width=6.0, fig_height=3.45)

def debye_integrand(u: np.ndarray) -> np.ndarray:
    res = np.zeros_like(u, dtype=float)
    nz = u > 0
    un = u[nz]
    em = np.exp(-un)
    res[nz] = (un**4 * em) / ((1.0 - em) ** 2)
    return res

u = np.linspace(0.0, 12.5, 600)
g = debye_integrand(u)

u_small = np.linspace(0.0, 2.25, 200)
g_small = u_small**2

u_large = np.linspace(4.2, 12.5, 250)
g_large = (u_large**4) * np.exp(-u_large)

fig, ax = plt.subplots(figsize=(6.0, 3.45))

# Shaded integration regions
u_hiT = 1.25
mask_hi = u <= u_hiT
ax.fill_between(u, 0, g, color=NAVY_BG, alpha=0.85, zorder=1)
ax.fill_between(u[mask_hi], 0, g[mask_hi], color=BURGUNDY_BG, alpha=0.95, zorder=2)

# Curves
ax.plot(u, g, color=NAVY, linewidth=2.2, zorder=4, label=heb(r"האינטגרנד המדויק $g(u) = \frac{u^4 e^u}{(e^u-1)^2}$"))
ax.plot(u_small, g_small, color=BURGUNDY, linewidth=1.6, linestyle="--", zorder=5, label=heb(r"קירוב $u \ll 1$: $g(u) \approx u^2$"))
ax.plot(u_large, g_large, color=OCHRE, linewidth=1.6, linestyle=":", zorder=5, label=heb(r"זנב $u \gg 1$: $g(u) \approx u^4 e^{-u}$"))

# High-T cutoff line
ax.axvline(u_hiT, color=BURGUNDY, linestyle="-.", linewidth=1.2, zorder=3)
ax.scatter([3.8301], [4.8810], color=NAVY, s=24, zorder=6)

# Clean annotations in whitespace
ax.annotate(
    heb(r"גבול $T \gg T_D$: $u_D \ll 1$"),
    xy=(u_hiT, 1.32), xytext=(2.45, 0.65),
    ha="left", va="center", fontsize=8.6, color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax.text(
    4.15, 2.35,
    heb(r"שטח כולל בגבול $T \to 0$") + "\n" + r"$A = \int_0^\infty g(u)\,du = \frac{4\pi^4}{15}$",
    ha="center", va="center", fontsize=8.6, color=NAVY,
    bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor="#D0D7DE", alpha=0.94),
)

ax.text(
    3.83, 5.10, r"$u_{\max} \approx 3.83$",
    ha="center", va="bottom", fontsize=8.5, color=SLATE,
)

ax.set_xlim(0, 12.5)
ax.set_ylim(0, 5.85)
ax.set_xlabel(heb(r"משתנה חסר ממד $u = \hbar\omega / (k_B T)$"))
ax.set_ylabel(heb(r"האינטגרנד $g(u)$"))
ax.set_title(heb(r"התנהגות האינטגרנד של דיביי ומיקום גבול האינטגרציה $u_D = \hbar\omega_D / (k_B T)$"), pad=8)
ax.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.95, edgecolor="#D0D7DE", fontsize=8.5)
ax.grid(True, linestyle=":", alpha=0.55)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out}")
