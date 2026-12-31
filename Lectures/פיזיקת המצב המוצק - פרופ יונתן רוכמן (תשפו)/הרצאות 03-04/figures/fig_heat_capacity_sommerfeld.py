#!/usr/bin/env python3
"""Figure 3: Electronic heat capacity c_v(T) (exact vs Sommerfeld vs Drude) and C_V/T plot."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy import optimize, integrate

from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.95)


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


def energy_per_particle(t_ratio: float) -> float:
    """Return U / (N * E_F) for dimensionless temperature t = k_B T / E_F."""
    if t_ratio <= 1e-6:
        return 0.6
    m = solve_mu(t_ratio)

    def integrand(x):
        arg = (x - m) / t_ratio
        if arg > 500:
            return 0.0
        if arg < -500:
            return x**1.5
        return x**1.5 / (np.exp(arg) + 1.0)

    upper = max(8.0, m + 45.0 * t_ratio)
    val, _ = integrate.quad(integrand, 0.0, upper, limit=200)
    return 1.5 * val


# Compute exact c_v / k_B = d(U/(N E_F))/dt via central differences
t_pts = np.linspace(0.015, 1.50, 75)
dt = 1e-3
cv_exact = np.array([
    (energy_per_particle(t + dt) - energy_per_particle(t - dt)) / (2.0 * dt)
    for t in t_pts
])
t_pts = np.concatenate([[0.0], t_pts])
cv_exact = np.concatenate([[0.0], cv_exact])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 2.95))

# --- Panel (a): Electronic heat capacity per particle ---
t_lin = np.linspace(0.0, 0.36, 50)
cv_somm = (np.pi**2 / 2.0) * t_lin

ax1.plot(t_pts, cv_exact, color=NAVY, lw=2.0, label=heb(r"חישוב נומרי מדויק"))
ax1.plot(t_lin, cv_somm, color=BURGUNDY, ls="--", lw=1.6,
         label=heb(r"קירוב זומרפלד $\frac{\pi^2}{2}\frac{k_B T}{\varepsilon_F}$"))
ax1.axhline(1.5, color=OCHRE, ls=":", lw=1.6, label=heb(r"גבול דרודה קלאסי ($\frac{3}{2}k_B$)"))

# Mark room temperature region
ax1.axvspan(0.0, 0.03, color=NAVY, alpha=0.12)
ax1.annotate(
    heb(r"מתכות בטמפ' החדר ($t \ll 1$)"),
    xy=(0.03, 0.14),
    xytext=(0.74, 0.72),
    fontsize=8.1,
    color=NAVY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=6),
)

ax1.set_xlim(0.0, 1.50)
ax1.set_ylim(0.0, 1.72)
ax1.set_xlabel(r"$k_B T / \varepsilon_F$")
ax1.set_ylabel(r"$c_v(T) / k_B$")
ax1.set_title(heb(r"(a) קיבול חום אלקטרוני לחלקיק"), pad=6)
ax1.grid(True)
ax1.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=7.6)

# --- Panel (b): Total low-T metal heat capacity C_V/T = gamma + beta_D T^2 ---
# Realistic Cu parameters: gamma = 0.695 mJ/(mol*K^2), beta_D = 0.0478 mJ/(mol*K^4) (Theta_D = 343 K)
T2 = np.linspace(0.0, 100.0, 200)  # T up to 10 K
gamma_cu = 0.695
beta_cu = 0.0478
cv_over_T = gamma_cu + beta_cu * T2

ax2.plot(T2, cv_over_T, color=NAVY, lw=2.0, label=r"$C_V/T = \gamma + \beta_D T^2$")
ax2.axhline(gamma_cu, color=BURGUNDY, ls="--", lw=1.3, label=heb(r"תרומת אלקטרונים ($\gamma$)"))
ax2.fill_between(T2, 0.0, gamma_cu, color=BURGUNDY, alpha=0.10)
ax2.fill_between(T2, gamma_cu, cv_over_T, color=OCHRE, alpha=0.15,
                 label=heb(r"תרומת פונונים ($\beta_D T^2$)"))

ax2.plot([0.0], [gamma_cu], "o", color=BURGUNDY, ms=5.0, zorder=5)
ax2.annotate(
    heb(r"חותך $\gamma \propto g(\varepsilon_F)$"),
    xy=(2.5, gamma_cu + 0.04),
    xytext=(54.0, 1.35),
    fontsize=8.2,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax2.set_xlim(0.0, 100.0)
ax2.set_ylim(0.0, 5.8)
ax2.set_xlabel(r"$T^2\;[\mathrm{K}^2]$")
ax2.set_ylabel(r"$C_V / T\;[\mathrm{mJ/(mol\cdot K^2)}]$")
ax2.set_title(heb(r"(b) הפרדת אלקטרונים ופונונים (נחושת)"), pad=6)
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.6)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
plt.close(fig)
print(f"Saved {out_path}")
