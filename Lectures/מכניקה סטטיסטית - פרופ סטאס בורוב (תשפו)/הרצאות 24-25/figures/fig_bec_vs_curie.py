#!/usr/bin/env python3
"""Figure 1: Quantitative comparison between 3D ideal Bose-Einstein condensation
(heat capacity lambda-cusp & ground-state fraction) and the magnetic Curie
order-disorder transition at H = 0."""

from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gamma, zeta
import matplotlib.pyplot as plt

from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.45)


def bose_g(s: float, z: float) -> float:
    """Exact Bose-Einstein function g_s(z) = Li_s(z) via Gauss-Kronrod quadrature."""
    inv_z = 1.0 / z
    # Substitute x = u^2 so integrand is smooth near u = 0 for s = 0.5, 1.5, 2.5
    val, _ = quad(
        lambda u: 2.0 * (u ** (2.0 * s - 1.0)) / (inv_z * np.exp(u * u) - 1.0),
        0.0,
        np.inf,
        epsabs=1e-10,
        epsrel=1e-10,
        limit=100,
    )
    return val / gamma(s)


def mf_magnetization(t_vals: np.ndarray) -> np.ndarray:
    """Positive branch of m = tanh(m / t) for t = T / T_c."""
    m = np.zeros_like(t_vals)
    for i, t in enumerate(t_vals):
        if t <= 0.08:
            m[i] = 1.0
        elif t < 1.0:
            m[i] = brentq(lambda x: x - np.tanh(x / t), 1e-12, 1.0001)
        else:
            m[i] = 0.0
    return m


def main() -> None:
    fig, axes = plt.subplots(1, 3, figsize=(6.45, 2.5))
    fig.subplots_adjust(wspace=0.38)

    z32 = float(zeta(1.5))
    z52 = float(zeta(2.5))

    # Panel (a): BEC Heat Capacity (exact parametric curve for T > T_c)
    ax = axes[0]
    t_below = np.linspace(0.0, 1.0, 120)
    cv_below = (15.0 / 4.0) * (z52 / z32) * (t_below ** 1.5)

    # Parametric sweep in fugacity z from near 1 down to 0.35 (covers T/T_c in [1, 2.1])
    z_grid = np.concatenate([
        1.0 - np.geomspace(1e-5, 0.15, 60),
        np.linspace(0.84, 0.32, 60),
    ])
    t_above = []
    cv_above = []
    for z in z_grid:
        g52 = bose_g(2.5, z)
        g32 = bose_g(1.5, z)
        g12 = bose_g(0.5, z)
        t_val = (z32 / g32) ** (2.0 / 3.0)
        if t_val <= 2.02:
            t_above.append(t_val)
            cv_above.append((15.0 / 4.0) * (g52 / g32) - (9.0 / 4.0) * (g32 / g12))

    ax.plot(t_below, cv_below, color=NAVY, lw=1.8)
    ax.plot(t_above, cv_above, color=NAVY, lw=1.8)
    ax.axhline(1.5, color=SLATE, ls=":", lw=0.9)
    ax.axvline(1.0, color=SLATE, ls="--", lw=0.85, alpha=0.8)
    ax.text(1.52, 1.38, r"$3/2$", color=SLATE, fontsize=8.5, ha="center", va="top")
    ax.set_title(heb(r"$\mathrm{(a)}$ גז בוזה: קיבול חום"), pad=6)
    ax.set_xlabel(r"$T / T_c$")
    ax.set_ylabel(r"$C_V / (N k_B)$")
    ax.set_xlim(0, 2.0)
    ax.set_ylim(0, 2.2)
    ax.set_xticks([0, 1, 2])
    ax.grid(True)

    # Panel (b): BEC Ground-State Occupation
    ax = axes[1]
    t_all = np.linspace(0.0, 2.0, 240)
    n0 = np.where(t_all < 1.0, 1.0 - t_all ** 1.5, 0.0)
    ax.plot(t_all, n0, color=BURGUNDY, lw=1.8)
    ax.axvline(1.0, color=SLATE, ls="--", lw=0.85, alpha=0.8)
    ax.scatter([1.0], [0.0], color=BURGUNDY, s=18, zorder=5)
    ax.set_title(heb(r"$\mathrm{(b)}$ אכלוס מצב היסוד"), pad=6)
    ax.set_xlabel(r"$T / T_c$")
    ax.set_ylabel(r"$\langle N_0 \rangle / \langle N \rangle$")
    ax.set_xlim(0, 2.0)
    ax.set_ylim(-0.08, 1.15)
    ax.set_xticks([0, 1, 2])
    ax.set_yticks([0, 0.5, 1.0])
    ax.grid(True)

    # Panel (c): Magnetic Curie Transition (H = 0)
    ax = axes[2]
    t_sub = np.linspace(0.0, 1.0, 160)
    t_sup = np.linspace(1.0, 2.0, 60)
    m_pos = mf_magnetization(t_sub)
    ax.plot(t_sub, m_pos, color=NAVY, lw=1.8)
    ax.plot(t_sub, -m_pos, color=BURGUNDY, lw=1.6, ls="--")
    ax.plot(t_sup, np.zeros_like(t_sup), color=OCHRE, lw=1.8)
    ax.axvline(1.0, color=SLATE, ls="--", lw=0.85, alpha=0.8)
    ax.axhline(0.0, color=SLATE, lw=0.7, alpha=0.6)
    ax.scatter([1.0], [0.0], color=NAVY, s=18, zorder=5)
    ax.text(0.46, 0.42, heb("פרומגנט"), color=NAVY, fontsize=8.3, ha="center")
    ax.text(1.52, 0.28, heb("פאראמגנט"), color=OCHRE, fontsize=8.3, ha="center")
    ax.text(1.52, -0.35, r"$H = 0$", color=SLATE, fontsize=8.5, ha="center")
    ax.set_title(heb(r"$\mathrm{(c)}$ מעבר קירי מגנטי"), pad=6)
    ax.set_xlabel(r"$T / T_c$")
    ax.set_ylabel(r"$M_z / (\mu_0 N)$")
    ax.set_xlim(0, 2.0)
    ax.set_ylim(-1.18, 1.18)
    ax.set_xticks([0, 1, 2])
    ax.set_yticks([-1, 0, 1])
    ax.grid(True)

    fig.align_xlabels()
    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


if __name__ == "__main__":
    main()
