#!/usr/bin/env python3
"""Figure 2: Exact vs Sommerfeld chemical potential mu(T) and Sommerfeld kernel."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy import optimize, integrate

from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.15)


def solve_mu(t_ratio: float) -> float:
    if t_ratio <= 1e-6:
        return 1.0

    def residual(m):
        def integrand(x):
            arg = (x - m) / t_ratio
            if arg > 500:
                return 0.0
            if arg < -500:
                return np.sqrt(x)
            return np.sqrt(x) / (np.exp(arg) + 1.0)

        upper = max(6.0, m + 40.0 * t_ratio)
        val, _ = integrate.quad(integrand, 0.0, upper, limit=200)
        return val - 2.0 / 3.0

    return optimize.brentq(residual, -15.0, 1.5)


fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.15))

# --- Panel (a): mu(T)/E_F exact vs Sommerfeld ---
t_grid = np.linspace(0.0, 1.45, 90)
mu_exact = np.array([solve_mu(t) for t in t_grid])
t_somm = np.linspace(0.0, 1.25, 100)
mu_somm = 1.0 - (np.pi**2 / 12.0) * t_somm**2

# Classical high-T Boltzmann asymptotic: mu/E_F = t * ln(4 / (3 * sqrt(pi) * t^(3/2)))
t_cl = np.linspace(0.55, 1.45, 60)
mu_cl = t_cl * np.log(4.0 / (3.0 * np.sqrt(np.pi) * t_cl**1.5))

ax1.plot(t_grid, mu_exact, color=NAVY, lw=2.0, label=heb(r"חישוב נומרי מדויק"))
ax1.plot(t_somm, mu_somm, color=BURGUNDY, ls="--", lw=1.6,
         label=heb(r"פיתוח זומרפלד $1 - \frac{\pi^2}{12}t^2$"))
ax1.plot(t_cl, mu_cl, color=SLATE, ls=":", lw=1.4,
         label=heb(r"גבול קלאסי (בולצמן)"))

ax1.axhline(0.0, color=SLATE, lw=0.8, alpha=0.7)
t_zero = 0.9887
ax1.plot([t_zero], [0.0], "o", color=OCHRE, ms=5.0, zorder=5)
ax1.annotate(
    heb(r"$\mu = 0$"),
    xy=(t_zero, 0.0),
    xytext=(0.58, -0.22),
    fontsize=8.6,
    color=OCHRE,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.1, shrinkB=6),
)

ax1.set_xlim(0.0, 1.45)
ax1.set_ylim(-1.25, 1.15)
ax1.set_xlabel(r"$t = k_B T / \varepsilon_F$")
ax1.set_ylabel(r"$\mu(T) / \varepsilon_F$")
ax1.set_title(heb(r"(a) הפוטנציאל הכימי $\mu(T)$ בתלת-ממד"), pad=6)
ax1.grid(True)
ax1.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=7.8)

# --- Panel (b): Sommerfeld integrand kernel x / (e^x + 1) ---
x = np.linspace(0.0, 8.5, 400)
kernel = x / (np.exp(x) + 1.0)
ax2.plot(x, kernel, color=NAVY, lw=2.0, label=r"$w(x) = \frac{x}{e^x + 1}$")
ax2.fill_between(x, 0.0, kernel, color=OCHRE, alpha=0.28,
                 label=heb(r"שטח $= \frac{\pi^2}{12}$"))

# Peak of x/(e^x+1)
idx_max = int(np.argmax(kernel))
ax2.plot([x[idx_max]], [kernel[idx_max]], "o", color=BURGUNDY, ms=4.5, zorder=5)
ax2.annotate(
    heb(r"שיא מקומי ב-$x \approx 1.28$"),
    xy=(x[idx_max], kernel[idx_max]),
    xytext=(4.55, 0.205),
    fontsize=8.2,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)
ax2.annotate(
    heb(r"דעיכה אקספוננציאלית $\sim x e^{-x}$"),
    xy=(4.85, 4.85 / (np.exp(4.85) + 1.0)),
    xytext=(5.75, 0.115),
    fontsize=8.1,
    color=NAVY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=6),
)

ax2.set_xlim(0.0, 8.5)
ax2.set_ylim(0.0, 0.33)
ax2.set_xlabel(r"$x = \beta(\varepsilon - \mu)$")
ax2.set_ylabel(r"$x / (e^x + 1)$")
ax2.set_title(heb(r"(b) גרעין האינטגרל בפיתוח זומרפלד"), pad=6)
ax2.grid(True)
ax2.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=8.0)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
plt.close(fig)
print(f"Saved {out_path}")
