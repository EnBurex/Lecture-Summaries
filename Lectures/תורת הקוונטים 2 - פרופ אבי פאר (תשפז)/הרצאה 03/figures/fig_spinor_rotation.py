#!/usr/bin/env python3
"""2pi observable periodicity vs. 4pi spinor periodicity under z-axis rotations."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.3, fig_height=3.25)


def main() -> None:
    alpha = np.linspace(0.0, 4.0 * np.pi, 600)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.25), sharey=True)
    fig.subplots_adjust(wspace=0.14)

    xticks = [0, np.pi, 2 * np.pi, 3 * np.pi, 4 * np.pi]
    xticklabels = [r"$0$", r"$\pi$", r"$2\pi$", r"$3\pi$", r"$4\pi$"]

    # Panel (a): Expectation values <sigma_x>(alpha) and <sigma_y>(alpha) for |+>_x rotated about z
    ax1.plot(alpha, np.cos(alpha), color=NAVY, lw=2.0, label=r"$\langle\sigma_x\rangle = \cos\alpha$")
    ax1.plot(alpha, np.sin(alpha), color=OCHRE, lw=1.8, linestyle="--", label=r"$\langle\sigma_y\rangle = \sin\alpha$")
    ax1.axhline(0.0, color=SLATE, lw=0.7, alpha=0.6)
    ax1.axvline(2 * np.pi, color=SLATE, lw=0.9, linestyle=":", alpha=0.75)
    ax1.scatter([0.0, 2 * np.pi, 4 * np.pi], [1.0, 1.0, 1.0], color=NAVY, s=24, zorder=4)

    ax1.annotate(
        heb(r"מחזור $2\pi$"),
        xy=(2 * np.pi, 1.0),
        xytext=(2.55 * np.pi, 1.32),
        fontsize=8.6,
        color=NAVY,
        ha="center",
        arrowprops=dict(arrowstyle="->,head_width=0.2,head_length=0.25", color=NAVY, lw=0.95, shrinkB=6),
    )

    ax1.set_title(heb(r"(a) ערכי תצפית תחת סיבוב סביב $\hat{z}$"), fontsize=9.8)
    ax1.set_xlabel(heb(r"זווית הסיבוב $\alpha$"))
    ax1.set_ylabel(heb(r"ערך תצפית / משרעת פאזה"))
    ax1.set_xticks(xticks)
    ax1.set_xticklabels(xticklabels)
    ax1.set_xlim(-0.15, 4 * np.pi + 0.15)
    ax1.set_ylim(-1.60, 1.72)
    ax1.grid(True, linestyle=":", alpha=0.65)
    ax1.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="#D5DCE2", fontsize=8.3)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel (b): Phase factor Re(e^{-i m alpha}) for m = 1/2 (spinor) vs m = 1 (integer)
    ax2.plot(alpha, np.cos(0.5 * alpha), color=BURGUNDY, lw=2.1, label=heb(r"ספינור, $m=\frac{1}{2}$"))
    ax2.plot(alpha, np.cos(alpha), color=NAVY, lw=1.5, linestyle="--", alpha=0.85, label=heb(r"שלם, $m=1$"))
    ax2.axhline(0.0, color=SLATE, lw=0.7, alpha=0.6)
    ax2.axvline(2 * np.pi, color=SLATE, lw=0.9, linestyle=":", alpha=0.75)

    ax2.scatter([2 * np.pi], [-1.0], color=BURGUNDY, s=34, zorder=5)
    ax2.scatter([4 * np.pi], [1.0], color=BURGUNDY, s=30, zorder=5)

    ax2.annotate(
        r"$|\psi(2\pi)\rangle = -|\psi(0)\rangle$",
        xy=(2 * np.pi, -1.0),
        xytext=(2.0 * np.pi, -1.38),
        fontsize=8.4,
        color=BURGUNDY,
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="->,head_width=0.2,head_length=0.25", color=BURGUNDY, lw=0.95, shrinkB=6),
    )
    ax2.annotate(
        r"$|\psi(4\pi)\rangle = +|\psi(0)\rangle$",
        xy=(4 * np.pi, 1.0),
        xytext=(2.90 * np.pi, 1.38),
        fontsize=8.4,
        color=BURGUNDY,
        ha="center",
        va="bottom",
        arrowprops=dict(arrowstyle="->,head_width=0.2,head_length=0.25", color=BURGUNDY, lw=0.95, shrinkB=6),
    )

    ax2.set_title(heb(r"(b) היפוך פאזה ב-$2\pi$ ומחזוריות $4\pi$"), fontsize=9.8)
    ax2.set_xlabel(heb(r"זווית הסיבוב $\alpha$"))
    ax2.set_xticks(xticks)
    ax2.set_xticklabels(xticklabels)
    ax2.set_xlim(-0.15, 4 * np.pi + 0.15)
    ax2.grid(True, linestyle=":", alpha=0.65)
    ax2.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#D5DCE2", fontsize=8.0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.align_xlabels()

    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf)
    plt.close(fig)


if __name__ == "__main__":
    main()
