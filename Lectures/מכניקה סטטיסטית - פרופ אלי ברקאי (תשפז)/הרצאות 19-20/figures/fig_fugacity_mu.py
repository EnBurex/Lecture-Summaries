#!/usr/bin/env python3
"""Figure: Non-analytic behavior of fugacity lambda(rho*Lambda_T^3) and chemical potential mu(T)/(k_B T_c)."""

from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gamma, zeta
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, NAVY_BG


def li_32_scalar(z: float) -> float:
    if z <= 0.0:
        return 0.0
    if z >= 1.0:
        return float(zeta(1.5))
    if z <= 0.7:
        l = np.arange(1, 200, dtype=float)
        return float(np.sum((z ** l) / (l ** 1.5)))
    # Exact Bose-Einstein integral with x = t^2 substitution to remove sqrt singularity at 0
    # int_0^inf x^{1/2} / (z^{-1} e^x - 1) dx = int_0^inf 2 t^2 / (z^{-1} e^{t^2} - 1) dt
    val, _ = quad(lambda t: 2.0 * (t ** 2) / (np.exp(t * t) / z - 1.0), 0.0, 8.0, limit=200)
    return float(val / gamma(1.5))


def main() -> None:
    setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=2.6)

    z_crit = float(zeta(1.5))

    # --- Data for Panel (a): lambda vs rho * Lambda_T^3 ---
    lam_below = np.concatenate([np.linspace(0.0, 0.96, 120), np.linspace(0.96, 1.0, 80)])
    eta_below = np.array([li_32_scalar(float(z)) for z in lam_below])
    eta_above = np.linspace(z_crit, 4.5, 80)
    lam_above = np.ones_like(eta_above)

    eta_all = np.concatenate([eta_below, eta_above])
    lam_all = np.concatenate([lam_below, lam_above])

    # --- Data for Panel (b): mu / (k_B T_c) vs T / T_c ---
    # Note: rho * Lambda_T^3 = zeta(3/2) * (T_c / T)^(3/2)
    t_below = np.linspace(0.0, 1.0, 60)
    mu_below = np.zeros_like(t_below)

    t_above = np.linspace(1.001, 2.5, 160)
    mu_above = np.zeros_like(t_above)
    for i, tau in enumerate(t_above):
        rhs = z_crit * (tau ** (-1.5))
        lam_sol = brentq(lambda z: li_32_scalar(z) - rhs, 1e-12, 1.0)
        # mu / (k_B T_c) = (T / T_c) * ln(lambda)
        mu_above[i] = tau * np.log(lam_sol)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.0, 2.6))
    fig.subplots_adjust(wspace=0.34)

    # --- Panel (a): Fugacity ---
    ax1.axvspan(z_crit, 4.5, color=NAVY_BG, alpha=0.9, zorder=0)
    ax1.axvline(z_crit, color=BURGUNDY, linestyle="--", linewidth=1.0, zorder=2)
    ax1.plot(eta_all, lam_all, color=NAVY, linewidth=2.0, zorder=4)
    ax1.scatter([z_crit], [1.0], color=BURGUNDY, s=30, zorder=5)

    ax1.text(z_crit + 0.14, 0.24, heb("פאזה מעובה\n" + r"($\lambda = 1$)"), color=NAVY, fontsize=8.5, ha="left", va="bottom")
    ax1.text(1.50, 0.38, heb("פאזה רגילה"), color=SLATE, fontsize=8.5, ha="center", va="bottom")

    ax1.set_title(heb(r"(a) פוגסיטיות $\lambda$ כתלות ב-$\rho\Lambda_T^3$"), fontsize=9.8)
    ax1.set_xlabel(r"$\rho \Lambda_T^3$")
    ax1.set_ylabel(r"$\lambda = e^{\beta\mu}$")
    ax1.set_xlim(0.0, 4.5)
    ax1.set_ylim(0.0, 1.12)
    ax1.set_xticks([0.0, 1.0, z_crit, 4.0])
    ax1.set_xticklabels(["0", "1", r"$\zeta(3/2)$", "4"])
    ax1.get_xticklabels()[2].set_color(BURGUNDY)
    ax1.set_yticks([0.0, 0.5, 1.0])
    ax1.grid(True, linestyle="--", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # --- Panel (b): Chemical potential ---
    ax2.axvspan(0.0, 1.0, color=NAVY_BG, alpha=0.9, zorder=0)
    ax2.axvline(1.0, color=BURGUNDY, linestyle="--", linewidth=1.0, zorder=2)
    ax2.axhline(0.0, color=SLATE, linestyle=":", linewidth=0.9, zorder=1)
    ax2.plot(t_below, mu_below, color=NAVY, linewidth=2.2, zorder=4)
    ax2.plot(t_above, mu_above, color=NAVY, linewidth=2.0, zorder=4)
    ax2.scatter([1.0], [0.0], color=BURGUNDY, s=30, zorder=5)

    ax2.text(0.50, -0.40, heb("עיבוי\n($\\mu = 0$)"), color=NAVY, fontsize=8.5, ha="center", va="top")
    ax2.text(1.52, -1.65, heb("פאזה רגילה\n($\\mu < 0$)"), color=SLATE, fontsize=8.5, ha="center", va="top")

    ax2.set_title(heb(r"(b) פוטנציאל כימי $\mu(T)$"), fontsize=9.8)
    ax2.set_xlabel(r"$T / T_c$")
    ax2.set_ylabel(r"$\mu / (k_B T_c)$")
    ax2.set_xlim(0.0, 2.5)
    ax2.set_ylim(-2.6, 0.32)
    ax2.set_xticks([0.0, 0.5, 1.0, 1.5, 2.0, 2.5])
    ax2.grid(True, linestyle="--", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.align_xlabels()

    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"Saved {out_pdf}")


if __name__ == "__main__":
    main()
