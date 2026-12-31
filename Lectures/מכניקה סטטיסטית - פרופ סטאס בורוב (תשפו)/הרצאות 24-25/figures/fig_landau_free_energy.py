#!/usr/bin/env python3
"""Figure 6: Exact mean-field Landau free energy per spin Delta f(m)/J_tilde
(showing single-well to double-well transition) and resulting spontaneous
magnetization bifurcation curve m*(T) vs. T/T_c."""

from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import matplotlib.pyplot as plt

from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.35, fig_height=2.9)


def delta_f_over_j(m: np.ndarray, t: float) -> np.ndarray:
    """Exact [f(m) - f(0)] / J_tilde = 0.5 m^2 - t * ln(cosh(m / t)), where t = T/T_c."""
    return 0.5 * m ** 2 - t * np.log(np.cosh(m / t))


def solve_m_star(t: float) -> float:
    if t <= 0.08:
        return 1.0
    if t >= 1.0:
        return 0.0
    return float(brentq(lambda x: x - np.tanh(x / t), 1e-12, 1.0001))


def main() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(6.35, 2.9))
    fig.subplots_adjust(wspace=0.30)

    # Panel (a): Landau Free-Energy Landscape
    ax = axes[0]
    m = np.linspace(-1.15, 1.15, 400)
    t_hi, t_cr, t_lo = 1.35, 1.00, 0.65

    ax.plot(m, delta_f_over_j(m, t_hi), color=OCHRE, lw=1.8, label=r"$T > T_c$")
    ax.plot(m, delta_f_over_j(m, t_cr), color=BURGUNDY, lw=1.6, ls="--", label=r"$T = T_c$")
    ax.plot(m, delta_f_over_j(m, t_lo), color=NAVY, lw=2.0, label=r"$T < T_c$")

    ax.axhline(0, color=SLATE, lw=0.75, alpha=0.7)
    ax.axvline(0, color=SLATE, lw=0.75, alpha=0.5)

    m_s = solve_m_star(t_lo)
    f_s = float(delta_f_over_j(np.array([m_s]), t_lo)[0])

    # Mark global minima +/- m* and unstable maximum at m = 0 for T < T_c
    ax.scatter([m_s, -m_s], [f_s, f_s], color=NAVY, s=34, zorder=6)
    ax.scatter([0.0], [0.0], facecolors="white", edgecolors=BURGUNDY, linewidths=1.5, s=34, zorder=6)

    ax.text(m_s, f_s - 0.025, r"$+m^*$", color=NAVY, fontsize=9.0, ha="center", va="top")
    ax.text(-m_s, f_s - 0.025, r"$-m^*$", color=NAVY, fontsize=9.0, ha="center", va="top")

    ax.set_title(heb(r"$\mathrm{(a)}$ נוף האנרגיה החופשית $(H = 0)$"), pad=6)
    ax.set_xlabel(r"$m$")
    ax.set_ylabel(r"$[f(m) - f(0)] / \tilde{J}$")
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-0.15, 0.28)
    ax.set_xticks([-1, 0, 1])
    ax.legend(loc="upper center", frameon=True, framealpha=0.92, edgecolor="#D5DCE2",
              ncol=3, handlelength=1.3, columnspacing=0.8, fontsize=8.4)
    ax.grid(True)

    # Panel (b): Mean-Field Spontaneous Magnetization vs. T/T_c
    ax = axes[1]
    t_sub = np.linspace(0.01, 1.0, 220)
    t_sup = np.linspace(1.0, 1.98, 80)
    m_pos = np.array([solve_m_star(t) for t in t_sub])

    ax.plot(t_sub, m_pos, color=NAVY, lw=2.0, label=heb(r"ענפים יציבים $(\pm m^*)$"))
    ax.plot(t_sub, -m_pos, color=NAVY, lw=2.0)
    ax.plot(t_sup, np.zeros_like(t_sup), color=NAVY, lw=2.0)
    ax.plot(t_sub, np.zeros_like(t_sub), color=BURGUNDY, lw=1.4, ls="--", label=heb(r"לא יציב $(m = 0)$"))

    # Near-Tc Landau square-root asymptote
    t_asym = np.linspace(0.80, 1.0, 70)
    m_asym = np.sqrt(3.0 * (1.0 - t_asym))
    ax.plot(t_asym, m_asym, color=OCHRE, lw=1.4, ls=":", label=r"$\sqrt{3(1 - T/T_c)}$")
    ax.plot(t_asym, -m_asym, color=OCHRE, lw=1.4, ls=":")

    ax.axvline(1.0, color=SLATE, ls="--", lw=0.85, alpha=0.75)
    ax.scatter([1.0], [0.0], color=NAVY, s=28, zorder=6)
    ax.text(1.06, -0.15, r"$T_c = \tilde{J}/k_B$", color=SLATE, fontsize=8.4, ha="left", va="top")

    ax.set_title(heb(r"$\mathrm{(b)}$ מגנטיזציה ספונטנית בשדה ממוצע"), pad=6)
    ax.set_xlabel(r"$T / T_c$")
    ax.set_ylabel(r"$\langle M_z \rangle / (\mu_0 N) = m$")
    ax.set_xlim(0.0, 1.98)
    ax.set_ylim(-1.18, 1.18)
    ax.set_xticks([0.0, 0.5, 1.0, 1.5])
    ax.set_yticks([-1, 0, 1])
    ax.legend(loc="upper right", frameon=True, framealpha=0.94, edgecolor="#D5DCE2",
              handlelength=1.3, fontsize=7.8)
    ax.grid(True)

    fig.align_xlabels()
    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


if __name__ == "__main__":
    main()
