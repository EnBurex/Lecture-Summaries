"""Fraunhofer diffraction pattern for a single Josephson junction vs DC SQUID interference pattern."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main():
    phi = np.linspace(-3.4, 3.4, 2000)

    i_fraun = np.abs(np.sinc(phi))
    i_squid_ideal = np.abs(np.cos(np.pi * phi))
    i_squid_env = np.abs(np.sinc(phi / 7.0))
    i_squid_real = i_squid_ideal * i_squid_env

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.35, 2.95), sharey=True)

    # Panel (a)
    ax1.fill_between(phi, 0.0, i_fraun, color=NAVY, alpha=0.10)
    ax1.plot(phi, i_fraun, color=NAVY, lw=2.0)
    ax1.axvline(0.0, color=SLATE, lw=0.7, ls=":")
    ax1.set_xlim(-3.4, 3.4)
    ax1.set_ylim(0.0, 1.24)
    ax1.set_xticks([-3, -2, -1, 0, 1, 2, 3])
    ax1.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax1.set_xlabel(r"$\Phi / \Phi_0$")
    ax1.set_ylabel(heb("זרם קריטי מנורמל"))
    ax1.set_title(heb("צומת יחיד: תבנית פראונהופר"), fontsize=9.8, pad=8)
    ax1.text(0.0, 1.04, "(a)", transform=ax1.transAxes, fontsize=9.2, fontweight="bold", ha="left")
    ax1.text(0.85, 0.94, r"$|\mathrm{sinc}(\Phi/\Phi_0)|$", color=NAVY, fontsize=9.0, ha="left")
    ax1.grid(True, alpha=0.22, ls="--", lw=0.6)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel (b)
    ax2.plot(phi, i_squid_ideal, color=NAVY, lw=1.9, label=heb("צמתים נקודתיים"))
    ax2.plot(phi, i_squid_real, color=BURGUNDY, lw=1.4, ls="--", label=heb("מעטפת צומת סופי"))
    ax2.axvline(0.0, color=SLATE, lw=0.7, ls=":")

    phi_wp = 0.27
    y_wp = np.abs(np.cos(np.pi * phi_wp))
    ax2.scatter([phi_wp], [y_wp], color=OCHRE, edgecolor="black", s=34, zorder=6)
    ax2.annotate(
        heb("נקודת עבודה"),
        xy=(phi_wp, y_wp),
        xytext=(1.55, 1.12),
        fontsize=8.6,
        color=OCHRE,
        weight="bold",
        ha="center",
        arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=1.05, shrinkB=6),
    )

    ax2.set_xlim(-3.4, 3.4)
    ax2.set_xticks([-3, -2, -1, 0, 0.5, 1, 2, 3])
    ax2.set_xticklabels([r"$-3$", r"$-2$", r"$-1$", r"$0$", r"$\frac{1}{2}$", r"$1$", r"$2$", r"$3$"], fontsize=8.4)
    ax2.set_xlabel(r"$\Phi / \Phi_0$")
    ax2.set_title(heb("התאבכות בהתקן SQUID"), fontsize=9.8, pad=8)
    ax2.text(0.0, 1.04, "(b)", transform=ax2.transAxes, fontsize=9.2, fontweight="bold", ha="left")
    ax2.legend(loc="lower left", bbox_to_anchor=(0.01, 0.02), frameon=True, framealpha=0.93, fontsize=7.9)
    ax2.grid(True, alpha=0.22, ls="--", lw=0.6)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=1.0)
    fig.align_xlabels()

    out = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
