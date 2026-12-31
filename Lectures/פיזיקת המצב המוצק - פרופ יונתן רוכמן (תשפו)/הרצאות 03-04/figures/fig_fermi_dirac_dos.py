#!/usr/bin/env python3
"""Figure 1: Fermi-Dirac distribution and 3D free-electron density of states."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy import optimize, integrate

from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.05)


def solve_mu(t_ratio: float) -> float:
    """Solve dimensionless chemical potential mu/E_F for t = k_B T / E_F."""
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

        val, _ = integrate.quad(integrand, 0.0, max(5.0, m + 40.0 * t_ratio), limit=200)
        return val - 2.0 / 3.0

    return optimize.brentq(residual, -10.0, 1.5)


def n_fd(e, mu, t_ratio):
    arg = np.clip((e - mu) / t_ratio, -500.0, 500.0)
    return 1.0 / (np.exp(arg) + 1.0)


fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.05))

# --- Panel (a): Fermi-Dirac distribution ---
eps = np.linspace(0.0, 2.0, 600)
ax1.step([0.0, 1.0, 1.0, 2.0], [1.0, 1.0, 0.0, 0.0], where="post",
         color=NAVY, lw=2.0, label=heb(r"$T = 0$ (מדרגה)"))

for t_val, col, ls, lbl in [
    (0.05, BURGUNDY, "-", r"$k_B T/\varepsilon_F = 0.05$"),
    (0.15, OCHRE, "--", r"$k_B T/\varepsilon_F = 0.15$"),
    (0.40, SLATE, "-.", r"$k_B T/\varepsilon_F = 0.40$"),
]:
    mu_val = solve_mu(t_val)
    ax1.plot(eps, n_fd(eps, mu_val, t_val), color=col, ls=ls, lw=1.6, label=lbl)

ax1.axvline(1.0, color=SLATE, ls=":", lw=0.9, alpha=0.8)
ax1.axhline(0.5, color=SLATE, ls=":", lw=0.8, alpha=0.6)
ax1.annotate(
    heb(r"רוחב $\sim k_B T$"),
    xy=(1.10, 0.26),
    xytext=(1.46, 0.44),
    fontsize=8.4,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=5),
)
ax1.set_xlim(0.0, 2.0)
ax1.set_ylim(-0.04, 1.12)
ax1.set_xlabel(r"$\varepsilon / \varepsilon_F$")
ax1.set_ylabel(r"$n_{\mathrm{FD}}(\varepsilon)$")
ax1.set_title(heb(r"(a) התפלגות פרמי–דיראק"), pad=6)
ax1.grid(True)
ax1.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=8.0)

# --- Panel (b): 3D Density of States and Occupied States ---
eps2 = np.linspace(0.0, 1.75, 600)
dos = np.sqrt(eps2)
t_demo = 0.12
mu_demo = solve_mu(t_demo)
occ_0 = np.where(eps2 <= 1.0, dos, 0.0)
occ_T = dos * n_fd(eps2, mu_demo, t_demo)

ax2.plot(eps2, dos, color=SLATE, lw=1.6, ls="--", label=heb(r"$g(\varepsilon) \propto \sqrt{\varepsilon}$"))
ax2.fill_between(eps2, 0.0, occ_0, where=(eps2 <= 1.0), color=NAVY, alpha=0.22,
                 label=heb(r"אכלוס ב-$T=0$"))
ax2.plot(eps2, occ_T, color=BURGUNDY, lw=1.8, label=heb(r"$g(\varepsilon)n_{\mathrm{FD}}(\varepsilon)$ ($T>0$)"))

# Highlight thermally emptied (below E_F) and thermally excited (above E_F) regions
mask_low = (eps2 <= 1.0) & (occ_0 > occ_T)
mask_high = (eps2 >= 1.0)
ax2.fill_between(eps2, occ_T, occ_0, where=mask_low, color=OCHRE, alpha=0.45)
ax2.fill_between(eps2, 0.0, occ_T, where=mask_high, color=BURGUNDY, alpha=0.30)

ax2.axvline(1.0, color=NAVY, ls=":", lw=1.0)
ax2.axvline(mu_demo, color=BURGUNDY, ls=":", lw=1.0, alpha=0.85)
ax2.annotate(
    heb(r"מצבים מעוררים"),
    xy=(1.16, 0.22),
    xytext=(1.40, 0.56),
    fontsize=8.3,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=5),
)
ax2.annotate(
    heb(r"חורים בים פרמי"),
    xy=(0.86, 0.78),
    xytext=(0.56, 1.03),
    fontsize=8.3,
    color=OCHRE,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.0, shrinkB=5),
)
ax2.set_xlim(0.0, 1.75)
ax2.set_ylim(0.0, 1.56)
ax2.set_xlabel(r"$\varepsilon / \varepsilon_F$")
ax2.set_ylabel(r"$g(\varepsilon) / g(\varepsilon_F)$")
ax2.set_title(heb(r"(b) צפיפות המצבים והאכלוס התרמי בתלת-ממד"), pad=6)
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.8)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
plt.close(fig)
print(f"Saved {out_path}")
