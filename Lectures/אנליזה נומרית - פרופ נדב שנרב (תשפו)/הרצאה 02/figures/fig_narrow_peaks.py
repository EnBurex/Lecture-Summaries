#!/usr/bin/env python3
"""Two integrand pitfalls: narrow peaks missed by coarse grid h and extreme exponential spike."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=3.0)


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.0, 2.9))
    fig.subplots_adjust(wspace=0.30)

    # Panel (a): Narrow peaks missed by coarse grid
    x1 = np.linspace(0.0, 10.0, 1500)
    y1 = (
        0.04
        + 0.92 * np.exp(-((x1 - 2.35) / 0.14) ** 2)
        + 0.78 * np.exp(-((x1 - 6.70) / 0.14) ** 2)
    )
    x_coarse = np.linspace(0.5, 9.5, 7)  # spacing h = 1.5 skips both peaks
    y_coarse = (
        0.04
        + 0.92 * np.exp(-((x_coarse - 2.35) / 0.14) ** 2)
        + 0.78 * np.exp(-((x_coarse - 6.70) / 0.14) ** 2)
    )

    ax1.plot(x1, y1, color=NAVY, lw=1.6, label=heb("האינטגרנד האמיתי $f(x)$"))
    ax1.plot(x_coarse, y_coarse, "o--", color=BURGUNDY, lw=1.1, ms=5.0,
             label=heb("דגימה בצעד גס $h$"))
    ax1.annotate(
        heb("פיקים\nשאינם נראים"),
        xy=(2.50, 0.90),
        xytext=(4.52, 0.74),
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.1),
        color=OCHRE,
        fontsize=8.3,
    )
    ax1.set_xlabel(heb("$x$"))
    ax1.set_ylabel(heb("$f(x)$"))
    ax1.set_title(heb("(א) צעד $h$ גדול מדלג על פיקים צרים"), fontsize=9.8)
    ax1.set_ylim(-0.04, 1.15)
    ax1.grid(True, alpha=0.4)
    ax1.legend(loc="upper right", fontsize=8.0, frameon=True, framealpha=0.92)

    # Panel (b): Normalized extreme peak f(x) = ln(x) * exp(100x) / exp(400) on [1, 4]
    x2 = np.linspace(1.0, 4.0, 1200)
    y2 = np.log(x2) * np.exp(100.0 * (x2 - 4.0))
    ax2.plot(x2, y2, color=BURGUNDY, lw=1.8, label=heb("$e^{-400}\\ln x\\,e^{100x}$"))
    ax2.fill_between(x2, 0.0, y2, color=BURGUNDY, alpha=0.18)
    ax2.axvspan(1.0, 3.5, color=SLATE, alpha=0.08)
    ax2.text(
        2.25,
        0.48,
        heb("בתחום $x \\in [1, 3.5]$:\nתרומה $\\lesssim 10^{-22}$"),
        color=SLATE,
        fontsize=8.3,
        ha="center",
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=SLATE, lw=0.6, alpha=0.9),
    )
    ax2.set_xlabel(heb("$x$"))
    ax2.set_ylabel(heb("$f(x) / e^{400}$"))
    ax2.set_title(heb("(ב) ריכוז התרומה בקצה: $\\ln x\\, e^{100x}$"), fontsize=9.8)
    ax2.set_xlim(1.0, 4.05)
    ax2.set_ylim(-0.04, 1.50)
    ax2.grid(True, alpha=0.4)
    ax2.legend(loc="upper left", fontsize=8.0, frameon=True, framealpha=0.92)

    fig.align_xlabels()
    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
