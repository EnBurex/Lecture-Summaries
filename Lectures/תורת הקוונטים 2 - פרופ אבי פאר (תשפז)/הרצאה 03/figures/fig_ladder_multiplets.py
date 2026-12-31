#!/usr/bin/env python3
"""Angular momentum multiplets j = 0, 1/2, 1, 3/2, 2 and ladder-operator structure."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.2, fig_height=4.0)


def main() -> None:
    fig, ax = plt.subplots()

    j_values = [0.0, 0.5, 1.0, 1.5, 2.0]
    j_labels = [r"$j = 0$", r"$j = \frac{1}{2}$", r"$j = 1$", r"$j = \frac{3}{2}$", r"$j = 2$"]
    x_positions = np.arange(len(j_values), dtype=float)

    # Dashed envelope lines m = +j and m = -j
    x_env = np.linspace(-0.35, 4.35, 100)
    j_env = 0.5 * x_env
    ax.plot(x_env, j_env, linestyle="--", color=SLATE, linewidth=0.9, alpha=0.65, zorder=1)
    ax.plot(x_env, -j_env, linestyle="--", color=SLATE, linewidth=0.9, alpha=0.65, zorder=1)

    ax.text(4.32, 2.25, r"$m_{\max} = +j$", color=SLATE, fontsize=9.0, ha="right", va="bottom")
    ax.text(3.45, -2.02, r"$m_{\min} = -j$", color=SLATE, fontsize=9.0, ha="right", va="top")

    rung_half = 0.25

    for idx, j in enumerate(j_values):
        x0 = x_positions[idx]
        is_half = (round(2 * j) % 2 == 1)
        color = BURGUNDY if is_half else NAVY
        ms = np.arange(-j, j + 1e-9, 1.0)

        for m in ms:
            ax.plot(
                [x0 - rung_half, x0 + rung_half],
                [m, m],
                color=color,
                linewidth=2.4,
                solid_capstyle="round",
                zorder=3,
            )

        # Draw ladder arrows J_+ (right side) and J_- (left side) for j >= 1/2
        if j >= 0.5:
            for k in range(len(ms) - 1):
                m_lo = ms[k]
                m_hi = ms[k + 1]
                ax.annotate(
                    "",
                    xy=(x0 + 0.12, m_hi - 0.12),
                    xytext=(x0 + 0.12, m_lo + 0.12),
                    arrowprops=dict(
                        arrowstyle="->,head_width=0.18,head_length=0.22",
                        color=color,
                        lw=1.0,
                        alpha=0.72,
                    ),
                    zorder=2,
                )
                ax.annotate(
                    "",
                    xy=(x0 - 0.12, m_lo + 0.12),
                    xytext=(x0 - 0.12, m_hi - 0.12),
                    arrowprops=dict(
                        arrowstyle="->,head_width=0.18,head_length=0.22",
                        color=SLATE,
                        lw=0.9,
                        alpha=0.60,
                    ),
                    zorder=2,
                )

        # Annotate multiplicity (2j + 1) cleanly below the plot envelope
        mult = int(round(2 * j + 1))
        ax.text(
            x0,
            -2.75,
            f"${mult}$",
            color=color,
            fontsize=9.2,
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor=color, lw=0.7, alpha=0.92),
        )

    # Clean labels for J_+ and J_- on the j = 3/2 column
    ax.text(3.27, 0.0, r"$J_+$", color=BURGUNDY, fontsize=9.2, ha="left", va="center")
    ax.text(2.73, 0.0, r"$J_-$", color=SLATE, fontsize=9.2, ha="right", va="center")

    # Label multiplicity row cleanly to the left of the j=0 box
    ax.text(-0.42, -2.75, heb(r"ממד $2j+1$:"), color=SLATE, fontsize=8.8, ha="right", va="center")

    # Highlight spin-1/2 doublet callout cleanly in open whitespace below j = 1/2
    ax.annotate(
        heb(r"מרחב הספין ($j=\frac{1}{2}$)"),
        xy=(1.0, -0.58),
        xytext=(0.75, -1.65),
        fontsize=9.2,
        color=BURGUNDY,
        ha="center",
        va="top",
        arrowprops=dict(
            arrowstyle="->,head_width=0.22,head_length=0.28",
            color=BURGUNDY,
            lw=1.1,
            shrinkB=6,
        ),
    )

    ax.set_xticks(x_positions)
    ax.set_xticklabels(j_labels, fontsize=10.0)
    ax.set_yticks([-2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0])
    ax.set_yticklabels([
        r"$-2$", r"$-\frac{3}{2}$", r"$-1$", r"$-\frac{1}{2}$",
        r"$0$", r"$+\frac{1}{2}$", r"$+1$", r"$+\frac{3}{2}$", r"$+2$",
    ], fontsize=9.0)

    ax.set_xlim(-1.25, 4.55)
    ax.set_ylim(-3.12, 2.68)
    ax.set_ylabel(heb(r"המספר הקוונטי $m$ (ערכי $J_z/\hbar$)"))
    ax.set_title(heb(r"מבנה סולמות התנע הזוויתי והמרחבים העצמיים של $J^2$ ו-$J_z$"))
    ax.grid(axis="y", linestyle=":", alpha=0.65)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    legend_handles = [
        Line2D([0], [0], color=NAVY, lw=2.4, label=heb(r"$j$ שלם – בוזונים")),
        Line2D([0], [0], color=BURGUNDY, lw=2.4, label=heb(r"$j$ חצי-שלם – פרמיונים")),
    ]
    ax.legend(handles=legend_handles, loc="upper left", frameon=True, facecolor="white", edgecolor="#D5DCE2")

    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf)
    plt.close(fig)


if __name__ == "__main__":
    main()
