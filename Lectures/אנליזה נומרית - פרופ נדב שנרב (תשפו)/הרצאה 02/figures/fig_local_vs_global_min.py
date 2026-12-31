#!/usr/bin/env python3
"""Double-well potential landscape showing local minimum trap vs global minimum contribution."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=5.8, fig_height=3.1)


def main() -> None:
    r = np.linspace(0.25, 4.15, 600)
    # Double-well potential: shallow local minimum near R~1.2, barrier near R~2.15, deep global min near R~3.25
    e_pot = 0.28 * (r - 2.15) ** 4 - 0.85 * (r - 2.15) ** 2 - 0.38 * (r - 2.15) + 0.65

    idx_barrier = int(np.argmax(e_pot[(r > 1.3) & (r < 2.9)]) + np.sum(r <= 1.3))
    idx_loc = int(np.argmin(e_pot[r < 2.0]))
    idx_glob = int(np.argmin(e_pot[r > 2.2]) + np.sum(r <= 2.2))

    fig, ax = plt.subplots()
    ax.plot(r, e_pot, color=NAVY, lw=2.2)

    # Mark local minimum, barrier, and global minimum
    ax.plot(r[idx_loc], e_pot[idx_loc], "o", color=BURGUNDY, ms=6.5, zorder=5)
    ax.plot(r[idx_glob], e_pot[idx_glob], "o", color=NAVY, ms=6.5, zorder=5)

    # Greedy-descent trapped trajectory arrow (left well)
    ax.annotate(
        "",
        xy=(r[idx_loc] - 0.08, e_pot[idx_loc] + 0.10),
        xytext=(0.55, e_pot[np.argmin(np.abs(r - 0.55))] + 0.14),
        arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.4, ls="-"),
    )
    ax.text(
        r[idx_loc],
        e_pot[idx_loc] - 0.30,
        heb("מינימום מקומי\n(מלכודת ללא צעדים מעלי אנרגיה)"),
        color=BURGUNDY,
        fontsize=8.8,
        ha="center",
        va="top",
    )

    # Metropolis uphill jump over barrier
    ax.annotate(
        "",
        xy=(r[idx_barrier] + 0.32, e_pot[idx_barrier] + 0.06),
        xytext=(r[idx_loc] + 0.08, e_pot[idx_loc] + 0.12),
        arrowprops=dict(
            arrowstyle="->",
            color=OCHRE,
            lw=1.7,
            ls="--",
            connectionstyle="arc3,rad=-0.38",
        ),
    )
    ax.text(
        r[idx_barrier] + 0.05,
        e_pot[idx_barrier] + 0.42,
        heb("חציית מחסום בהסתברות $e^{-\\Delta E / k_B T}$"),
        color=OCHRE,
        fontsize=9.0,
        ha="center",
    )

    ax.text(
        r[idx_glob],
        e_pot[idx_glob] - 0.25,
        heb("מינימום גלובלי\n(התרומה העיקרית לאינטגרל)"),
        color=NAVY,
        fontsize=8.8,
        ha="center",
        va="top",
    )

    ax.axhline(0.0, color=SLATE, lw=0.8, alpha=0.5)
    ax.set_xlabel(heb("פרמטר קונפיגורציה $R$"))
    ax.set_ylabel(heb("אנרגיה $E(R)$"))
    ax.set_title(heb("חשיבות קבלת צעדים מעלי אנרגיה: בריחה ממינימום מקומי"))
    ax.set_xlim(0.25, 4.15)
    ax.set_ylim(-1.15, 1.85)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
