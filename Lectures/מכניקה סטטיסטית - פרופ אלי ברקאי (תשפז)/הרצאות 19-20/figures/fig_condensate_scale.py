#!/usr/bin/env python3
"""Figure: Condensate fraction N_0/N and diverging volume scale a/Lambda_T^3 vs T/T_c."""

from pathlib import Path
import numpy as np
from scipy.special import zeta
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, NAVY_BG


def main() -> None:
    setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=2.45)

    z_crit = float(zeta(1.5))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.0, 2.45))
    fig.subplots_adjust(wspace=0.34)

    # --- Panel (a): Condensate fraction N_0 / N = 1 - (T/T_c)^(3/2) ---
    t_cond = np.linspace(0.0, 1.0, 200)
    frac_cond = 1.0 - t_cond ** 1.5
    t_norm = np.linspace(1.0, 2.0, 80)
    frac_norm = np.zeros_like(t_norm)

    ax1.axvspan(0.0, 1.0, color=NAVY_BG, alpha=0.9, zorder=0)
    ax1.axvline(1.0, color=BURGUNDY, linestyle="--", linewidth=1.0, zorder=2)
    ax1.plot(t_cond, frac_cond, color=NAVY, linewidth=2.2, zorder=4)
    ax1.plot(t_norm, frac_norm, color=NAVY, linewidth=2.2, zorder=4)
    ax1.scatter([1.0], [0.0], color=BURGUNDY, s=30, zorder=5)

    ax1.text(0.44, 0.25, r"$1 - (T/T_c)^{3/2}$", color=NAVY, fontsize=8.8, ha="center", va="center")
    ax1.text(1.50, 0.14, heb("אין עיבוי\n" + r"($N_0/N = 0$)"), color=SLATE, fontsize=8.5, ha="center", va="bottom")

    ax1.set_title(heb(r"(a) שבר העיבוי $N_0 / N$"), fontsize=9.8)
    ax1.set_xlabel(r"$T / T_c$")
    ax1.set_ylabel(r"$N_0 / N$")
    ax1.set_xlim(0.0, 2.0)
    ax1.set_ylim(-0.05, 1.12)
    ax1.set_xticks([0.0, 0.5, 1.0, 1.5, 2.0])
    ax1.set_yticks([0.0, 0.5, 1.0])
    ax1.grid(True, linestyle="--", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # --- Panel (b): Diverging volume scale a / Lambda_T^3 = 1 / [zeta(3/2)*((T_c/T)^(3/2) - 1)] ---
    t_scale = np.linspace(0.05, 0.965, 300)
    a_norm = 1.0 / (z_crit * (t_scale ** (-1.5) - 1.0))

    ax2.axvspan(0.0, 1.0, color=NAVY_BG, alpha=0.9, zorder=0)
    ax2.axvline(1.0, color=BURGUNDY, linestyle="--", linewidth=1.1, zorder=2)
    ax2.plot(
        t_scale, a_norm, color=OCHRE, linewidth=2.1, zorder=4,
        label=r"$\frac{a}{\Lambda_T^3} = \frac{1}{\rho\Lambda_T^3 - \zeta(3/2)}$",
    )
    ax2.text(0.84, 4.65, heb("התבדרות\n" + r"ב-$T \to T_c^-$"), color=BURGUNDY, fontsize=8.2, ha="right", va="top")
    ax2.legend(loc="upper left", frameon=True, framealpha=0.93, edgecolor="#D5DCE2", fontsize=8.5)

    ax2.set_title(heb(r"(b) קנה-המידה המתבדר $a / \Lambda_T^3$"), fontsize=9.8)
    ax2.set_xlabel(r"$T / T_c$")
    ax2.set_ylabel(r"$a / \Lambda_T^3$")
    ax2.set_xlim(0.0, 1.15)
    ax2.set_ylim(0.0, 7.0)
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
