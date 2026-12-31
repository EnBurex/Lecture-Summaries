#!/usr/bin/env python3
"""Two-panel exact plot: (a) internal energy E/(N k_B T_c), (b) heat capacity C_V/(N k_B)."""

from pathlib import Path
import numpy as np
from scipy.special import zeta, gamma
from scipy.optimize import brentq
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.3, fig_height=3.25)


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
z52 = float(zeta(2.5))
ratio_tc = z52 / z32
cv_peak = 3.75 * ratio_tc  # 15/4 * zeta(5/2)/zeta(3/2) ~ 1.9257

t_below = np.linspace(0.0, 1.0, 180)
# Dense grid just above T_c to capture the sharp cusp cleanly
t_above = np.concatenate([
    np.linspace(1.0 + 1e-4, 1.05, 80),
    np.linspace(1.05, 3.0, 220)[1:],
])

e_below = 1.5 * ratio_tc * (t_below ** 2.5)
cv_below = cv_peak * (t_below ** 1.5)

e_above = np.zeros_like(t_above)
cv_above = np.zeros_like(t_above)

for i, tr in enumerate(t_above):
    target = z32 * (tr ** -1.5)
    xi = brentq(lambda x: polylog_scalar(1.5, x) - target, 1e-12, 1.0 - 1e-14)
    f32 = target
    f52 = polylog_scalar(2.5, xi)
    f12 = polylog_scalar(0.5, xi)
    e_above[i] = 1.5 * tr * (f52 / f32)
    cv_above[i] = 3.75 * (f52 / f32) - 2.25 * (f32 / f12)

t_all = np.concatenate([t_below, t_above])
e_all = np.concatenate([e_below, e_above])
cv_all = np.concatenate([cv_below, cv_above])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.05), gridspec_kw={"wspace": 0.32})

# Panel (a): Internal energy
ax1.axvspan(0.0, 1.0, color="#F2F6FB", alpha=0.85, zorder=0)
ax1.axvline(1.0, color=SLATE, linestyle=":", linewidth=1.1, zorder=1)
ax1.plot(t_all, 1.5 * t_all, color=SLATE, linestyle="--", linewidth=1.4,
         label=heb(r"גז אידיאלי קלאסי $\frac{3}{2} N k_B T$"))
ax1.plot(t_all, e_all, color=NAVY, linewidth=2.1,
         label=heb(r"גז בוז אידיאלי $E(T)$"))
ax1.scatter([1.0], [1.5 * ratio_tc], color=NAVY, s=26, zorder=5)
ax1.annotate(
    r"$E \propto T^{5/2}$",
    xy=(0.76, 1.5 * ratio_tc * (0.76 ** 2.5)),
    xytext=(1.35, 0.45),
    fontsize=9.0,
    color=NAVY,
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=0.9, shrinkB=6),
)
ax1.set_xlim(0.0, 3.0)
ax1.set_ylim(0.0, 4.7)
ax1.set_xlabel(heb(r"טמפרטורה מנורמלת $T / T_c$"))
ax1.set_ylabel(heb(r"אנרגיה $E / (N k_B T_c)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ האנרגיה הפנימית כפונקציה של $T$"))
ax1.grid(True)
ax1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.0)

# Panel (b): Heat capacity C_V
ax2.axvspan(0.0, 1.0, color="#FCF4F4", alpha=0.70, zorder=0)
ax2.axvline(1.0, color=SLATE, linestyle=":", linewidth=1.1, zorder=1)
ax2.axhline(1.5, color=SLATE, linestyle="--", linewidth=1.3,
            label=heb(r"חוק החלוקה השווה $\frac{3}{2} N k_B$"))
ax2.plot(t_all, cv_all, color=BURGUNDY, linewidth=2.1,
         label=heb(r"גז בוז אידיאלי $C_V(T)$"))
ax2.scatter([1.0], [cv_peak], color=BURGUNDY, s=28, zorder=5)
ax2.text(1.10, cv_peak + 0.02, r"$1.926\,N k_B$", ha="left", va="bottom",
         fontsize=8.8, color=BURGUNDY)
ax2.annotate(
    r"$C_V \propto T^{3/2}$",
    xy=(0.68, cv_peak * (0.68 ** 1.5)),
    xytext=(0.08, 1.58),
    fontsize=8.8,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=0.9, shrinkB=6),
)
ax2.set_xlim(0.0, 3.0)
ax2.set_ylim(0.0, 2.22)
ax2.set_xlabel(heb(r"טמפרטורה מנורמלת $T / T_c$"))
ax2.set_ylabel(heb(r"קיבול חום $C_V / (N k_B)$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ קיבול החום ושפיץ מעבר $\lambda$"))
ax2.grid(True)
ax2.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.1)

fig.align_xlabels()

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
plt.close(fig)
print(f"Saved {out_path}")
