"""Phase diagrams (H-T) and diamagnetic magnetization curves (-4*pi*M vs H) for Type I and Type II superconductors."""
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main():
    fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.65), gridspec_kw={"width_ratios": [1.0, 1.08, 1.28]})
    t = np.linspace(0.0, 1.0, 300)

    # Panel (a): Type I
    ax = axes[0]
    hc_t = 1.0 - t**2
    ax.fill_between(t, 0.0, hc_t, color=NAVY, alpha=0.14)
    ax.plot(t, hc_t, color=NAVY, lw=2.0)
    ax.text(0.32, 0.34, heb("מייסנר"), fontsize=9.0, color=NAVY, ha="center")
    ax.text(0.70, 0.90, heb("נורמלי"), fontsize=9.0, color=SLATE, ha="center")
    ax.text(0.05, 1.05, r"$H_c$", fontsize=9.4, color=NAVY, ha="left")
    ax.set_xlim(0, 1.12)
    ax.set_ylim(0, 1.24)
    ax.set_xticks([0, 1.0])
    ax.set_xticklabels([r"$0$", r"$T_c$"])
    ax.set_yticks([])
    ax.set_xlabel(r"$T$")
    ax.set_ylabel(r"$H$")
    ax.set_title(heb("על-מוליך מסוג I"), fontsize=9.6, pad=8)
    ax.text(0.98, 0.96, r"$\kappa < 1/\sqrt{2}$", transform=ax.transAxes, fontsize=8.5, color=NAVY, ha="right", va="top")
    ax.text(0.0, 1.04, "(a)", transform=ax.transAxes, fontsize=9.2, fontweight="bold", ha="left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Panel (b): Type II
    ax = axes[1]
    hc1_t = 0.42 * (1.0 - t**2)
    hc_t2 = 0.85 * (1.0 - t**2)
    hc2_t = 1.75 * (1.0 - t**2)
    ax.fill_between(t, 0.0, hc1_t, color=NAVY, alpha=0.16)
    ax.fill_between(t, hc1_t, hc2_t, color=OCHRE, alpha=0.16)
    ax.plot(t, hc1_t, color=NAVY, lw=1.9)
    ax.plot(t, hc_t2, color=SLATE, lw=1.3, ls="--")
    ax.plot(t, hc2_t, color=BURGUNDY, lw=2.0)

    ax.text(0.27, 0.14, heb("מייסנר"), fontsize=8.3, color=NAVY, ha="center")
    ax.text(0.38, 0.96, heb("מצב מעורב"), fontsize=8.3, color=OCHRE, ha="center", weight="bold")
    ax.text(0.78, 1.50, heb("נורמלי"), fontsize=8.5, color=SLATE, ha="center")

    ax.text(0.04, 1.80, r"$H_{c2}$", fontsize=8.8, color=BURGUNDY)
    ax.text(0.04, 0.89, r"$H_c$", fontsize=8.5, color=SLATE)
    ax.text(0.04, 0.46, r"$H_{c1}$", fontsize=8.8, color=NAVY)

    ax.set_xlim(0, 1.12)
    ax.set_ylim(0, 2.02)
    ax.set_xticks([0, 1.0])
    ax.set_xticklabels([r"$0$", r"$T_c$"])
    ax.set_yticks([])
    ax.set_xlabel(r"$T$")
    ax.set_ylabel(r"$H$")
    ax.set_title(heb("על-מוליך מסוג II"), fontsize=9.6, pad=8)
    ax.text(0.98, 0.96, r"$\kappa > 1/\sqrt{2}$", transform=ax.transAxes, fontsize=8.5, color=BURGUNDY, ha="right", va="top")
    ax.text(0.0, 1.04, "(b)", transform=ax.transAxes, fontsize=9.2, fontweight="bold", ha="left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Panel (c): Magnetization -4*pi*M(H) with EQUAL AREA for Type I and Type II
    ax = axes[2]
    hc1, hc, hc2 = 0.56, 1.0, 2.55
    u = np.linspace(0.0, 1.0, 600)

    # Concave-up Abrikosov drop matching exact condensation-energy area = 0.5 * Hc^2
    def area_diff(alpha):
        m_u = hc1 * (1.0 - u) / (1.0 + alpha * np.power(u, 0.55))
        area_ii = 0.5 * hc1**2 + np.trapezoid(m_u, u) * (hc2 - hc1)
        return area_ii - 0.5 * hc**2

    alpha_opt = brentq(area_diff, 0.01, 50.0)
    h_ii_tail = hc1 + u * (hc2 - hc1)
    m_ii_tail = hc1 * (1.0 - u) / (1.0 + alpha_opt * np.power(u, 0.55))

    ax.plot([0.0, hc, hc, 2.75], [0.0, hc, 0.0, 0.0], color=NAVY, lw=1.9, label=heb("סוג I"))
    h_ii = np.concatenate([[0.0, hc1], h_ii_tail, [2.75]])
    m_ii = np.concatenate([[0.0, hc1], m_ii_tail, [0.0]])
    ax.plot(h_ii, m_ii, color=BURGUNDY, lw=2.0, ls="--", label=heb("סוג II"))

    ax.plot([hc1, hc1], [0, hc1], color=SLATE, ls=":", lw=0.8)
    ax.plot([hc, hc], [0, hc], color=SLATE, ls=":", lw=0.8)

    ax.set_xlim(0.0, 2.75)
    ax.set_ylim(0.0, 1.18)
    ax.set_xticks([hc1, hc, hc2])
    ax.set_xticklabels([r"$H_{c1}$", r"$H_c$", r"$H_{c2}$"], fontsize=8.6)
    ax.set_yticks([hc])
    ax.set_yticklabels([r"$H_c$"], fontsize=8.6)
    ax.set_xlabel(r"$H$")
    ax.set_ylabel(r"$-4\pi M$")
    ax.set_title(heb("עקומת המגנטיזציה"), fontsize=9.6, pad=8)
    ax.text(0.0, 1.04, "(c)", transform=ax.transAxes, fontsize=9.2, fontweight="bold", ha="left")
    ax.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=8.2, handlelength=1.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=1.0)
    fig.align_xlabels()

    out = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
