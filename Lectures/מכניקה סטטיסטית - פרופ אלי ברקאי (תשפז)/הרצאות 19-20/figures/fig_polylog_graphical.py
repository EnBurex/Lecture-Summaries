#!/usr/bin/env python3
"""Figure: Graphical solution of rho*Lambda_T^3 = Li_{3/2}(lambda) in normal vs. condensed regimes."""

from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gamma, zeta
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, OCHRE_BG


def li_32_scalar(z: float) -> float:
    if z <= 0.0:
        return 0.0
    if z >= 1.0:
        return float(zeta(1.5))
    if z <= 0.7:
        l = np.arange(1, 200, dtype=float)
        return float(np.sum((z ** l) / (l ** 1.5)))
    val, _ = quad(lambda t: 2.0 * (t ** 2) / (np.exp(t * t) / z - 1.0), 0.0, 8.0, limit=200)
    return float(val / gamma(1.5))


def li_32(z: np.ndarray) -> np.ndarray:
    return np.array([li_32_scalar(float(v)) for v in z])


def main() -> None:
    setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=2.6)

    z_crit = float(zeta(1.5))  # ~ 2.612375
    lam = np.concatenate([np.linspace(0.0, 0.98, 250), np.linspace(0.98, 1.0, 120)])
    y_li = li_32(lam)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.0, 2.6), sharey=True)
    fig.subplots_adjust(wspace=0.16)

    # --- Panel (a): Normal phase (rho*Lambda_T^3 < zeta(3/2)) ---
    eta_hi = 1.32
    eta_lo = 0.28
    lam_hi = brentq(lambda z: float(li_32(np.array([z]))[0]) - eta_hi, 1e-9, 0.99999)
    lam_lo = brentq(lambda z: float(li_32(np.array([z]))[0]) - eta_lo, 1e-9, 0.99999)

    ax1.plot(lam, y_li, color=NAVY, linewidth=2.0, label=r"$\mathrm{Li}_{3/2}(\lambda)$", zorder=3)
    ax1.axhline(z_crit, color=SLATE, linestyle="--", linewidth=1.0, zorder=2)

    # Horizontal intersection lines
    ax1.axhline(eta_hi, color=BURGUNDY, linestyle="-", linewidth=1.25, zorder=2)
    ax1.plot([lam_hi, lam_hi], [0.0, eta_hi], color=BURGUNDY, linestyle=":", linewidth=1.1, zorder=2)
    ax1.scatter([lam_hi], [eta_hi], color=BURGUNDY, s=30, zorder=5)

    ax1.axhline(eta_lo, color=OCHRE, linestyle="-", linewidth=1.2, zorder=2)
    ax1.plot([lam_lo, lam_lo], [0.0, eta_lo], color=OCHRE, linestyle=":", linewidth=1.1, zorder=2)
    ax1.scatter([lam_lo], [eta_lo], color=OCHRE, s=28, zorder=5)

    ax1.scatter([1.0], [z_crit], color=NAVY, s=28, zorder=5)
    ax1.text(0.05, z_crit + 0.08, r"$\zeta(3/2) \approx 2.612$", color=SLATE, fontsize=8.5, ha="left", va="bottom")
    ax1.text(0.05, eta_hi + 0.08, r"$\rho\Lambda_T^3 < \zeta(3/2)$", color=BURGUNDY, fontsize=8.5, ha="left", va="bottom")
    ax1.text(0.05, eta_lo + 0.08, heb("גבול קלאסי"), color=OCHRE, fontsize=8.5, ha="left", va="bottom")
    ax1.text(lam_hi, -0.17, r"$\lambda$", color=BURGUNDY, fontsize=9.2, ha="center", va="top")
    ax1.text(lam_lo, -0.17, r"$\lambda_{\mathrm{cl}}$", color=OCHRE, fontsize=8.8, ha="center", va="top")

    ax1.set_title(heb(r"(a) פאזה רגילה ($T > T_c$)"), fontsize=10.2)
    ax1.set_xlabel(r"$\lambda = e^{\beta\mu}$")
    ax1.set_ylabel(r"$\mathrm{Li}_{3/2}(\lambda)$")
    ax1.set_xlim(0.0, 1.05)
    ax1.set_ylim(0.0, 3.65)
    ax1.set_xticks([0.0, 0.5, 1.0])
    ax1.grid(True, linestyle="--", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # --- Panel (b): Condensed phase (rho*Lambda_T^3 > zeta(3/2)) ---
    eta_cond = 3.25
    ax2.plot(lam, y_li, color=NAVY, linewidth=2.0, zorder=3)
    ax2.axhline(z_crit, color=SLATE, linestyle="--", linewidth=1.0, zorder=2)
    ax2.axhline(eta_cond, color=BURGUNDY, linestyle="-", linewidth=1.35, zorder=2)
    ax2.axhspan(z_crit, eta_cond, xmin=0.0, xmax=1.0 / 1.05, color=OCHRE_BG, alpha=0.9, zorder=1)
    ax2.scatter([1.0], [z_crit], color=NAVY, s=30, zorder=5)

    # Double-headed vertical bracket arrow showing condensate excess
    ax2.annotate(
        "", xy=(0.52, eta_cond), xytext=(0.52, z_crit),
        arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.3, shrinkA=1, shrinkB=1),
        zorder=4,
    )
    ax2.text(
        0.55, 0.5 * (z_crit + eta_cond),
        r"$\frac{N_0}{V}\Lambda_T^3$",
        color=OCHRE, fontsize=9.2, ha="left", va="center",
    )
    ax2.text(0.05, eta_cond + 0.08, r"$\rho\Lambda_T^3 > \zeta(3/2)$", color=BURGUNDY, fontsize=8.5, ha="left", va="bottom")
    ax2.text(0.45, 1.25, heb("אין פתרון ללא $N_0$"), color=SLATE, fontsize=8.8, ha="center", va="center")

    ax2.set_title(heb(r"(b) פאזה מעובה ($T < T_c$)"), fontsize=10.2)
    ax2.set_xlabel(r"$\lambda = e^{\beta\mu}$")
    ax2.set_xlim(0.0, 1.05)
    ax2.set_xticks([0.0, 0.5, 1.0])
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
