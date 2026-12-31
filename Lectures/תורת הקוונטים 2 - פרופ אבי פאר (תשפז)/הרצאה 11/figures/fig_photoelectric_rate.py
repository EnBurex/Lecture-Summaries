#!/usr/bin/env python3
"""Figure: Semi-classical photoelectric effect from Fermi's Golden Rule.
Panel (a): Ionization rate Gamma(omega_L) vs laser frequency showing threshold and intensity scaling.
Panel (b): Total ionization probability P_{i->all}(t) = Gamma * t in the linear Golden-Rule window."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, OCHRE_BG

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.85)


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(6.4, 2.85), gridspec_kw={"width_ratios": [1.15, 1.05]}
    )

    # Panel (a): Ionization rate vs dimensionless frequency omega_L / omega_th
    # Using a realistic 3D free-electron-like continuum DOS rho(E) ~ sqrt(E - E_th) above threshold
    w_ratio = np.linspace(0.0, 2.35, 700)
    dos = np.where(w_ratio > 1.0, np.sqrt(np.maximum(w_ratio - 1.0, 0.0)), 0.0)

    gamma_I1 = 0.85 * dos
    gamma_I2 = 1.70 * dos

    # Shade below-threshold forbidden zone
    ax1.axvspan(0.0, 1.0, color=SLATE, alpha=0.09)
    ax1.axvline(1.0, color=BURGUNDY, linestyle=":", linewidth=1.2)

    ax1.plot(
        w_ratio,
        gamma_I2,
        color=NAVY,
        linewidth=1.9,
        label=heb(r"עוצמה $2 I_0$"),
    )
    ax1.plot(
        w_ratio,
        gamma_I1,
        color=OCHRE,
        linestyle="--",
        linewidth=1.7,
        label=heb(r"עוצמה $I_0$"),
    )

    ax1.text(
        0.50,
        1.15,
        heb(r"מתחת לסף" + "\n" + r"$\rho(\varepsilon_i + \hbar\omega_L) = 0$" + "\n" + r"$\Gamma = 0$"),
        color=SLATE,
        ha="center",
        va="center",
        fontsize=8.6,
        bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#D5DCE2", alpha=0.92),
    )
    ax1.text(
        0.94,
        0.16,
        r"$\hbar\omega_{\mathrm{th}}$",
        color=BURGUNDY,
        ha="right",
        va="bottom",
        fontsize=9.2,
    )

    ax1.set_title(heb(r"$\mathrm{(a)}$ סף תדר ופרופורציונליות לעוצמה"), pad=7)
    ax1.set_xlabel(heb(r"יחס התדר $\omega_L / \omega_{\mathrm{th}}$"))
    ax1.set_ylabel(heb(r"קצב היינון $\Gamma$"))
    ax1.set_xlim(0.0, 2.35)
    ax1.set_ylim(-0.08, 2.25)
    ax1.grid(True)
    ax1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92, edgecolor="#D5DCE2")

    # Panel (b): Total ionization probability P(t) vs Gamma * t
    # Exact exponential depletion 1 - exp(-Gamma * t) vs linear first-order FGR Gamma * t
    gt = np.linspace(0.0, 1.35, 400)
    p_linear = gt
    p_deplete = 1.0 - np.exp(-gt)

    # Highlight first-order linear validity window (0.05 <= Gamma*t <= 0.35)
    ax2.axvspan(0.05, 0.35, color=OCHRE, alpha=0.14)
    ax2.plot(
        gt,
        p_linear,
        color=NAVY,
        linewidth=1.9,
        label=heb(r"כלל הזהב $P = \Gamma t$"),
    )
    ax2.plot(
        gt,
        p_deplete,
        color=BURGUNDY,
        linestyle="--",
        linewidth=1.6,
        label=heb(r"דעיכה עם התרוקנות $1 - e^{-\Gamma t}$"),
    )
    ax2.axhline(1.0, color=SLATE, linestyle=":", linewidth=1.1)

    ax2.text(
        0.20,
        0.80,
        heb(r"תחום תקפות" + "\n" + r"סדר ראשון" + "\n" + r"$\Gamma t \ll 1$"),
        color=OCHRE,
        ha="center",
        va="center",
        fontsize=8.3,
        bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.88),
    )

    ax2.set_title(heb(r"$\mathrm{(b)}$ גידול ליניארי בזמן ותחום התקפות"), pad=7)
    ax2.set_xlabel(heb(r"זמן חסר־ממדים $\Gamma t$"))
    ax2.set_ylabel(heb(r"הסתברות היינון $P_{i\to\mathrm{all}}(t)$"))
    ax2.set_xlim(0.0, 1.35)
    ax2.set_ylim(-0.04, 1.18)
    ax2.grid(True)
    ax2.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.92, edgecolor="#D5DCE2")

    fig.tight_layout(w_pad=1.6)
    fig.align_xlabels()

    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
