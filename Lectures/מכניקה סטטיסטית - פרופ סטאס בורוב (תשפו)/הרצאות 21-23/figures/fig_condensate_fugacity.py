#!/usr/bin/env python3
"""Two-panel exact plot: (a) BEC condensate & excited fractions, (b) fugacity xi(T)."""

from pathlib import Path
import numpy as np
from scipy.special import zeta, gamma
from scipy.optimize import brentq
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.3, fig_height=3.2)


def polylog_scalar(alpha: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return float(zeta(alpha))
    if x < 0.7:
        n = np.arange(1, 300, dtype=float)
        return float(np.sum((x ** n) / (n ** alpha)))
    t = -np.log(x)
    val = gamma(1.0 - alpha) * (t ** (alpha - 1.0))
    fact = 1.0
    for k in range(18):
        if k > 0:
            fact *= k
        val += (((-t) ** k) / fact) * float(zeta(alpha - k))
    return float(val)


z32 = float(zeta(1.5))

t_below = np.linspace(0.0, 1.0, 200)
t_above = np.linspace(1.0, 2.5, 250)
t_all = np.concatenate([t_below, t_above[1:]])

# Panel (a): fractions
n0_frac = np.where(t_all <= 1.0, 1.0 - np.minimum(t_all, 1.0) ** 1.5, 0.0)
nex_frac = 1.0 - n0_frac

# Panel (b): exact fugacity xi(T)
xi_vals = np.ones_like(t_all)
for i, tr in enumerate(t_all):
    if tr > 1.0:
        target = z32 * (tr ** -1.5)
        xi_vals[i] = brentq(lambda x: polylog_scalar(1.5, x) - target, 1e-12, 1.0 - 1e-14)

t_class = np.linspace(1.35, 2.5, 150)
xi_class = z32 * (t_class ** -1.5)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.05), gridspec_kw={"wspace": 0.32})

# Panel (a)
ax1.axvspan(0.0, 1.0, color="#F2F6FB", alpha=0.85, zorder=0)
ax1.axvline(1.0, color=SLATE, linestyle=":", linewidth=1.1, zorder=1)
ax1.plot(t_all, n0_frac, color=NAVY, linewidth=2.1,
         label=heb(r"עיבוי $\langle N_0 \rangle / \langle N \rangle$"))
ax1.plot(t_all, nex_frac, color=BURGUNDY, linewidth=2.0, linestyle="--",
         label=heb(r"מעוררים $\langle N_{\mathrm{ex}} \rangle / \langle N \rangle$"))
ax1.scatter([1.0], [0.0], color=NAVY, s=26, zorder=5)
ax1.text(0.30, 0.49, heb(r"פאזת עיבוי" + "\n" + r"$T < T_c$"), ha="center", va="center",
         fontsize=7.3, color=NAVY)
ax1.set_xlim(0.0, 2.5)
ax1.set_ylim(-0.04, 1.08)
ax1.set_xlabel(heb(r"טמפרטורה מנורמלת $T / T_c$"))
ax1.set_ylabel(heb(r"שבר האכלוס"))
ax1.set_title(heb(r"$\mathrm{(a)}$ אכלוס רמת היסוד והרמות המעוררות"))
ax1.grid(True)
ax1.legend(loc="center right", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.3)

# Panel (b)
ax2.axvspan(0.0, 1.0, color="#F2F6FB", alpha=0.85, zorder=0)
ax2.axvline(1.0, color=SLATE, linestyle=":", linewidth=1.1, zorder=1)
ax2.plot(t_all, xi_vals, color=NAVY, linewidth=2.1,
         label=heb(r"פליטות מדויקת $\xi(T)$"))
ax2.plot(t_class, np.minimum(xi_class, 1.1), color=OCHRE, linestyle="--", linewidth=1.5,
         label=heb(r"קירוב $T \gg T_c$: $\zeta(3/2)(T_c/T)^{3/2}$"))
ax2.scatter([1.0], [1.0], color=NAVY, s=26, zorder=5)
ax2.text(0.50, 0.90, r"$\xi \to 1^-$" + "\n" + r"$(\mu \to 0^-)$", ha="center", va="top",
         fontsize=8.4, color=NAVY)
ax2.set_xlim(0.0, 2.5)
ax2.set_ylim(0.0, 1.10)
ax2.set_xlabel(heb(r"טמפרטורה מנורמלת $T / T_c$"))
ax2.set_ylabel(heb(r"פליטות $\xi = e^{\beta\mu}$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ התנהגות הפליטות סביב $T_c$"))
ax2.grid(True)
ax2.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.1)

fig.align_xlabels()

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
plt.close(fig)
print(f"Saved {out_path}")
