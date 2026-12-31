"""Quantitative convergence of Classical (with Gibbs 1/N!), Bose-Einstein, and Fermi-Dirac state counts."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def p_distinct(M: int, N: int) -> float:
    """Exact probability that N particles placed uniformly in M states occupy N distinct states."""
    return float(np.prod(1.0 - np.arange(N, dtype=float) / float(M)))


def main():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 2.55), dpi=200)
    fig.subplots_adjust(wspace=0.32, bottom=0.22, top=0.84, left=0.11, right=0.98)

    # Panel (a): N = 2 particles in M states (ratio to corrected classical M^2 / 2!)
    M_vals = np.arange(2, 51)
    r_be_2 = 1.0 + 1.0 / M_vals
    r_fd_2 = 1.0 - 1.0 / M_vals

    ax1.axhline(1.0, color=SLATE, ls=":", lw=1.1, label=heb(r"קלאסי מתוקן $(M^2/2!)$"))
    ax1.plot(M_vals, r_be_2, color=NAVY, lw=1.8, label=heb(r"בוזונים $\Omega_{\mathrm{BE}}/\Omega_{\mathrm{G}}$"))
    ax1.plot(M_vals, r_fd_2, color=BURGUNDY, ls="--", lw=1.8, label=heb(r"פרמיונים $\Omega_{\mathrm{FD}}/\Omega_{\mathrm{G}}$"))

    # Mark M = 2 (the lecture's 2-box example)
    ax1.scatter([2, 2], [1.5, 0.5], color=[NAVY, BURGUNDY], s=26, zorder=5)
    ax1.text(3.8, 1.48, r"$M=2:\; 3/2$", color=NAVY, fontsize=8.5, va="center")
    ax1.text(3.8, 0.52, r"$M=2:\; 1/2$", color=BURGUNDY, fontsize=8.5, va="center")

    ax1.set_xlim(1, 50)
    ax1.set_ylim(0.35, 1.65)
    ax1.set_xlabel(heb(r"מספר המצבים הזמינים $M$"))
    ax1.set_ylabel(heb(r"יחס מספר המצבים $\Omega/\Omega_{\mathrm{G}}$"))
    ax1.set_title(heb(r"$\mathrm{(a)}$ שני חלקיקים $(N=2)$"), fontsize=10.5)
    ax1.grid(True, alpha=0.25, color=SLATE, lw=0.6)
    ax1.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.0, edgecolor="0.82")

    # Panel (b): Exact probability of distinct occupation P_distinct = Omega_FD / Omega_G vs M/N^2
    x_grid = np.linspace(0.5, 12.0, 240)
    for N, color, ls in [(2, NAVY, "-"), (5, OCHRE, "-."), (10, BURGUNDY, "--")]:
        M_arr = sorted(set(int(m) for m in np.maximum(N, np.round(x_grid * (N ** 2)))))
        x_actual = [m / (N ** 2) for m in M_arr]
        probs = [p_distinct(m, N) for m in M_arr]
        ax2.plot(x_actual, probs, color=color, ls=ls, lw=1.7, label=heb(rf"$N = {N}$"))

    ax2.axhline(1.0, color=SLATE, ls=":", lw=1.0)
    ax2.set_xlim(0.4, 12.0)
    ax2.set_ylim(0.42, 1.05)
    ax2.set_xlabel(heb(r"פרמטר הדילול $M/N^2$"))
    ax2.set_ylabel(heb(r"הסתברות לאכלוס יחיד $P_{\mathrm{distinct}}$"))
    ax2.set_title(heb(r"$\mathrm{(b)}$ הזנחת אכלוס כפול בגבול דליל"), fontsize=10.5)
    ax2.grid(True, alpha=0.25, color=SLATE, lw=0.6)
    ax2.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.5, edgecolor="0.82")

    fig.align_xlabels()
    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
