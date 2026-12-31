#!/usr/bin/env python3
"""Monte Carlo hit-or-miss integration of int_1^4 ln(x) dx and 1/sqrt(N) convergence."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=3.2)


def main() -> None:
    rng = np.random.default_rng(42)
    a, b = 1.0, 4.0
    ymax = float(np.log(b))
    rect_area = (b - a) * ymax
    exact = float(b * np.log(b) - b - (a * np.log(a) - a))  # 4*ln(4) - 3 = 2.545177...

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.0, 3.1))
    fig.subplots_adjust(wspace=0.32)

    # Panel (a): Hit-or-miss scatter for N = 400
    n_scatter = 400
    xs = rng.uniform(a, b, n_scatter)
    ys = rng.uniform(0.0, ymax, n_scatter)
    hits = ys < np.log(xs)
    est_400 = rect_area * np.mean(hits)

    x_curve = np.linspace(a, b, 300)
    y_curve = np.log(x_curve)

    ax1.scatter(xs[hits], ys[hits], s=10, color=NAVY, alpha=0.78, label=heb("פגיעה ($y < \\ln x$)"))
    ax1.scatter(xs[~hits], ys[~hits], s=10, color=SLATE, alpha=0.35, label=heb("החטאה ($y \\geq \\ln x$)"))
    ax1.plot(x_curve, y_curve, color=BURGUNDY, lw=2.0, label=heb("$y = \\ln x$"))
    ax1.fill_between(x_curve, 0.0, y_curve, color=NAVY, alpha=0.07)

    ax1.set_xlim(a, b)
    ax1.set_ylim(0.0, ymax * 1.02)
    ax1.set_xlabel(heb("$x$"))
    ax1.set_ylabel(heb("$y$"))
    ax1.set_title(
        heb(f"(א) דגימת $N=400$: הערכה ${est_400:.3f}$, מדויק ${exact:.3f}$"),
        fontsize=9.3,
    )
    ax1.legend(loc="upper left", fontsize=7.6, frameon=True, framealpha=0.92)

    # Panel (b): Three independent Monte Carlo trajectories up to N = 10^5
    n_max = 100_000
    n_grid = np.unique(np.logspace(1, 5, 160).astype(int))
    colors = [NAVY, OCHRE, BURGUNDY]

    for idx, col in enumerate(colors):
        x_run = rng.uniform(a, b, n_max)
        y_run = rng.uniform(0.0, ymax, n_max)
        hit_run = (y_run < np.log(x_run)).astype(float)
        cum_mean = np.cumsum(hit_run) / np.arange(1, n_max + 1)
        est_curve = rect_area * cum_mean[n_grid - 1]
        ax2.semilogx(n_grid, est_curve, color=col, lw=1.25, alpha=0.9,
                     label=heb(f"הרצה {idx + 1}"))

    p_true = exact / rect_area
    sigma_n = rect_area * np.sqrt(p_true * (1.0 - p_true) / n_grid)
    ax2.axhline(exact, color="black", ls="-", lw=1.1, label=heb("ערך מדויק"))
    ax2.semilogx(n_grid, exact + 2.0 * sigma_n, "--", color=SLATE, lw=1.0,
                 label=heb("מעטפת $\\pm 2\\sigma \\propto 1/\\sqrt{N}$"))
    ax2.semilogx(n_grid, exact - 2.0 * sigma_n, "--", color=SLATE, lw=1.0)

    ax2.set_xlim(10, n_max)
    ax2.set_ylim(1.2, 3.9)
    ax2.set_xlabel(heb("מספר הדגימות $N$"))
    ax2.set_ylabel(heb("הערכת האינטגרל $S\\, m/N$"))
    ax2.set_title(heb("(ב) התכנסות ההערכה בקצב $1/\\sqrt{N}$"), fontsize=9.3)
    ax2.grid(True, which="major", alpha=0.4)
    ax2.legend(loc="upper right", fontsize=7.5, frameon=True, framealpha=0.92)

    fig.align_xlabels()
    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
