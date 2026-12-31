#!/usr/bin/env python3
"""Figure 5: Graphical solution of the mean-field self-consistency equation
m = tanh(beta * J_tilde * m) for T > T_c (single root) and T < T_c (three roots)."""

from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import matplotlib.pyplot as plt

from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.3, fig_height=2.8)


def main() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.8))
    fig.subplots_adjust(wspace=0.28)

    m = np.linspace(-1.25, 1.25, 400)

    # Panel (a): High temperature (beta * J_tilde = 0.65 < 1)
    ax = axes[0]
    bj_hi = 0.65
    y_hi = np.tanh(bj_hi * m)
    ax.plot(m, m, color=SLATE, ls="--", lw=1.4, label=r"$y = m$")
    ax.plot(m, y_hi, color=NAVY, lw=2.0, label=r"$y = \tanh(\beta\tilde{J}m)$")
    ax.axhline(0, color=SLATE, lw=0.7, alpha=0.6)
    ax.axvline(0, color=SLATE, lw=0.7, alpha=0.6)
    ax.scatter([0.0], [0.0], color=NAVY, s=36, zorder=6)
    ax.text(0.10, -0.14, r"$m = 0$", color=NAVY, fontsize=9.2, ha="left", va="top")
    ax.text(-0.55, 0.72, heb(r"שיפוע בראשית $\beta\tilde{J} < 1$"),
            color=OCHRE, fontsize=8.5, ha="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))

    ax.set_title(heb(r"$\mathrm{(a)}$ טמפרטורה גבוהה $(T > T_c)$"), pad=6)
    ax.set_xlabel(r"$m$")
    ax.set_ylabel(r"$y$")
    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-1.18, 1.18)
    ax.set_xticks([-1, 0, 1])
    ax.set_yticks([-1, 0, 1])
    ax.legend(loc="lower right", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", handlelength=1.6)
    ax.grid(True)

    # Panel (b): Low temperature (beta * J_tilde = 1.65 > 1)
    ax = axes[1]
    bj_lo = 1.65
    y_lo = np.tanh(bj_lo * m)
    m_star = brentq(lambda x: x - np.tanh(bj_lo * x), 1e-6, 1.0)

    ax.plot(m, m, color=SLATE, ls="--", lw=1.4, label=r"$y = m$")
    ax.plot(m, y_lo, color=NAVY, lw=2.0, label=r"$y = \tanh(\beta\tilde{J}m)$")
    ax.axhline(0, color=SLATE, lw=0.7, alpha=0.6)
    ax.axvline(0, color=SLATE, lw=0.7, alpha=0.6)

    # Drop lines to +/- m*
    ax.plot([m_star, m_star], [0, m_star], color=NAVY, ls=":", lw=1.0)
    ax.plot([-m_star, -m_star], [0, -m_star], color=NAVY, ls=":", lw=1.0)

    # Stable minima (+m*, -m*) as filled navy; unstable (0) as open burgundy
    ax.scatter([m_star, -m_star], [m_star, -m_star], color=NAVY, s=38, zorder=6)
    ax.scatter([0.0], [0.0], facecolors="white", edgecolors=BURGUNDY, linewidths=1.6, s=38, zorder=6)

    ax.text(m_star, -0.09, r"$+m^*$", color=NAVY, fontsize=9.2, ha="center", va="top")
    ax.text(-m_star, 0.09, r"$-m^*$", color=NAVY, fontsize=9.2, ha="center", va="bottom")
    ax.text(0.11, -0.11, r"$0$", color=BURGUNDY, fontsize=8.8, ha="left", va="top")
    ax.text(-0.55, 0.72, heb(r"שיפוע בראשית $\beta\tilde{J} > 1$"),
            color=BURGUNDY, fontsize=8.5, ha="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))

    ax.set_title(heb(r"$\mathrm{(b)}$ טמפרטורה נמוכה $(T < T_c)$"), pad=6)
    ax.set_xlabel(r"$m$")
    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-1.18, 1.18)
    ax.set_xticks([-1, 0, 1])
    ax.set_yticks([-1, 0, 1])
    ax.grid(True)

    fig.align_xlabels()
    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


if __name__ == "__main__":
    main()
