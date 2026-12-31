"""Non-perturbative essential singularity of the superconducting gap vs. algebraic phase transition."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 2.45))

    # --- Panel (a): BCS essential singularity Delta / omega_D = exp(-1/g) ---
    g = np.linspace(1e-4, 1.0, 600)
    delta_bcs = np.exp(-1.0 / g)

    ax1.plot(g, delta_bcs, color=NAVY, lw=2.1, label=heb(r"$\Delta/\omega_D = e^{-E_F/V_0}$"))
    ax1.axhline(0.0, color=BURGUNDY, lw=1.5, ls="--", label=heb(r"טור טיילור בכל סדר ($0$)"))
    ax1.fill_between(g, 0.0, delta_bcs, where=(g <= 0.22), color=OCHRE, alpha=0.25)

    ax1.annotate(
        heb("סינגולריות עיקרית\n" + r"($V_0 \to 0^+$)"),
        xy=(0.18, 0.012),
        xytext=(0.74, 0.068),
        ha="center",
        va="center",
        fontsize=8.5,
        color=OCHRE,
        arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=1.1, shrinkB=5),
    )

    ax1.set_xlim(0.0, 1.0)
    ax1.set_ylim(-0.02, 0.42)
    ax1.set_xlabel(heb(r"עוצמת משיכה חסרת ממד $V_0 / E_F$"))
    ax1.set_ylabel(heb(r"פער על-מוליך $\Delta / \omega_D$"))
    ax1.set_title(heb(r"(א) פתיחת פער לא-הפרעתית (על-מוליך)"))
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor=SLATE, fontsize=8.4)
    ax1.grid(True, alpha=0.22, color=SLATE)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # --- Panel (b): Algebraic breakdown at V = V_c ---
    v = np.linspace(0.0, 2.0, 600)
    vc = 1.0
    mott_gap = np.where(v > vc, (v - vc) ** 0.75, 0.0)
    mag_order = np.where(v > vc, (v - vc) ** 0.35, 0.0)

    ax2.plot(v, mott_gap, color=NAVY, lw=2.0, label=heb(r"פער מוט $\Delta \sim |V-V_c|^{\nu z}$"))
    ax2.plot(v, mag_order, color=BURGUNDY, lw=2.0, ls="-.", label=heb(r"סדר מגנטי $M \sim |V-V_c|^{\beta}$"))
    ax2.axvline(vc, color=SLATE, lw=1.0, ls=":")

    ax2.text(0.5, 0.55, heb(r"נוזל פרמי"), color=SLATE, ha="center", fontsize=9.0)
    ax2.text(1.52, 0.18, heb(r"פאזה חדשה"), color=BURGUNDY, ha="center", fontsize=9.0)

    ax2.set_xlim(0.0, 2.0)
    ax2.set_ylim(-0.04, 1.15)
    ax2.set_xticks([0.0, 1.0, 2.0])
    ax2.set_xticklabels([r"$0$", r"$V_c$", r"$2V_c$"])
    ax2.set_xlabel(heb(r"עוצמת אינטראקציה דוחה $V$"))
    ax2.set_ylabel(heb(r"פרמטר סדר / פער אנרגטי"))
    ax2.set_title(heb(r"(ב) שבירת רציפות מעל סף קריטי $V_c$"))
    ax2.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor=SLATE, fontsize=8.3)
    ax2.grid(True, alpha=0.22, color=SLATE)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.align_xlabels()
    fig.tight_layout(w_pad=1.6)
    out = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
