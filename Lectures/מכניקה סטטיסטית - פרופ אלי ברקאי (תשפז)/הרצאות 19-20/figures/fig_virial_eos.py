#!/usr/bin/env python3
"""Figure: Quantum corrections to the ideal gas equation of state PV/(N k_B T) vs rho * Lambda_T^3."""

from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gamma, zeta
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, NAVY_BG


def li_s(s: float, z: float) -> float:
    if z <= 0.0:
        return 0.0
    if z >= 1.0:
        return float(zeta(s))
    if z <= 0.7:
        l = np.arange(1, 200, dtype=float)
        return float(np.sum((z ** l) / (l ** s)))
    val, _ = quad(lambda t: 2.0 * (t ** (2.0 * s - 1.0)) / (np.exp(t * t) / z - 1.0), 0.0, 8.0, limit=200)
    return float(val / gamma(s))


def fd_s_from_u(s: float, u: float) -> float:
    # u = beta * mu = ln(lambda)
    upper = max(60.0, u + 40.0)
    val, _ = quad(lambda x: (x ** (s - 1.0)) / (np.exp(np.clip(x - u, -700.0, 700.0)) + 1.0), 0.0, upper, limit=200)
    return float(val / gamma(s))


def main() -> None:
    setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=3.2)

    z_crit = float(zeta(1.5))
    z_52 = float(zeta(2.5))
    eta_max = 5.4
    eta_grid = np.linspace(0.0, eta_max, 220)

    be_exact = np.ones_like(eta_grid)
    fd_exact = np.ones_like(eta_grid)
    for i, eta in enumerate(eta_grid):
        if eta == 0.0:
            continue
        if eta < z_crit:
            lam_be = brentq(lambda z: li_s(1.5, z) - eta, 1e-12, 1.0)
            be_exact[i] = li_s(2.5, lam_be) / eta
        else:
            be_exact[i] = z_52 / eta

        u_fd = brentq(lambda u: fd_s_from_u(1.5, u) - eta, -30.0, 25.0)
        fd_exact[i] = fd_s_from_u(2.5, u_fd) / eta

    # First-order perturbative approximations
    c1 = 2.0 ** (-2.5)
    be_pert = 1.0 - c1 * eta_grid
    fd_pert = 1.0 + c1 * eta_grid

    fig, ax = plt.subplots(figsize=(6.0, 3.2))

    # Mark BEC onset for exact BE curve
    ax.axvline(z_crit, color=SLATE, linestyle=":", linewidth=1.0, zorder=1)
    ax.scatter([z_crit], [z_52 / z_crit], color=NAVY, s=26, zorder=5)
    ax.text(z_crit + 0.08, 0.07, heb(r"סף עיבוי: $\zeta(3/2)$"), color=SLATE, fontsize=8.3, ha="left", va="bottom")

    # Classical ideal gas baseline
    ax.axhline(1.0, color=SLATE, linestyle="-", linewidth=1.2, label=heb("גז אידיאלי קלאסי ($1$)"), zorder=2)

    # Exact curves
    ax.plot(eta_grid, fd_exact, color=BURGUNDY, linewidth=2.1, label=heb(r"פרמי–דיראק (מדויק)"), zorder=4)
    ax.plot(eta_grid, be_exact, color=NAVY, linewidth=2.1, label=heb(r"בוזה–איינשטיין (מדויק)"), zorder=4)

    # First-order linear approximations (clearly diverging from exact at larger eta)
    ax.plot(
        eta_grid, fd_pert, color=BURGUNDY, linestyle="--", linewidth=1.35, alpha=0.88,
        label=heb(r"קירוב סדר ראשון ($1 + \rho\Lambda_T^3 / 2^{5/2}$)"), zorder=3,
    )
    ax.plot(
        eta_grid, be_pert, color=NAVY, linestyle="--", linewidth=1.35, alpha=0.88,
        label=heb(r"קירוב סדר ראשון ($1 - \rho\Lambda_T^3 / 2^{5/2}$)"), zorder=3,
    )

    # Direct physical annotations
    ax.text(4.55, 1.48, heb("לחץ גבוה יותר"), color=BURGUNDY, fontsize=8.8, ha="center", va="bottom")
    ax.text(4.45, 0.44, heb("לחץ נמוך יותר"), color=NAVY, fontsize=8.8, ha="center", va="bottom")

    ax.set_xlim(0.0, eta_max)
    ax.set_ylim(0.0, 2.05)
    ax.set_xlabel(heb(r"פרמטר הניוון הקוונטי $\rho \Lambda_T^3$"))
    ax.set_ylabel(r"$PV / (N k_B T)$")
    ax.set_title(heb("תיקונים קוונטיים למשוואת המצב של גז אידיאלי והשוואה לקירוב סדר ראשון"))
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.legend(loc="upper left", frameon=True, framealpha=0.93, edgecolor="#D5DCE2", fontsize=8.2)

    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"Saved {out_pdf}")


if __name__ == "__main__":
    main()
