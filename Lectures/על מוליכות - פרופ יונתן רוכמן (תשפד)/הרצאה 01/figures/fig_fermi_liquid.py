"""Fermi gas vs. interacting Fermi liquid: momentum distribution n(k) and spectral function A(k_F, omega)."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 2.75))

    # --- Panel (a): Momentum distribution n(k) ---
    k_left = np.linspace(0.0, 1.0, 300, endpoint=False)
    k_right = np.linspace(1.0, 2.0, 300)
    Z = 0.45

    # Fermi gas: step function at k = k_F (normalized k_F = 1)
    ax1.plot(k_left, np.ones_like(k_left), color=NAVY, lw=2.0, label=heb(r"גז פרמי ($Z=1$)"))
    ax1.plot(k_right, np.zeros_like(k_right), color=NAVY, lw=2.0)
    ax1.plot([1.0, 1.0], [0.0, 1.0], color=NAVY, lw=1.1, ls="--", alpha=0.65)

    # Fermi liquid: smooth tails with discontinuity Z = 0.45 at k_F
    n_fl_left = 0.92 - 0.245 * (k_left**2.2)
    n_fl_right = 0.225 * np.exp(-3.2 * (k_right - 1.0))

    ax1.plot(k_left, n_fl_left, color=BURGUNDY, lw=2.0, label=heb(r"נוזל פרמי ($0<Z<1$)"))
    ax1.plot(k_right, n_fl_right, color=BURGUNDY, lw=2.0)
    ax1.plot([1.0, 1.0], [n_fl_right[0], n_fl_left[-1]], color=BURGUNDY, lw=1.2, ls=":")

    # Annotate jump Z
    ax1.annotate(
        "",
        xy=(1.08, n_fl_left[-1]),
        xytext=(1.08, n_fl_right[0]),
        arrowprops=dict(arrowstyle="<->", color=BURGUNDY, lw=1.2),
    )
    ax1.text(1.14, 0.5 * (n_fl_left[-1] + n_fl_right[0]), r"$Z$", color=BURGUNDY, va="center", fontsize=11)

    ax1.set_xlim(0.0, 1.95)
    ax1.set_ylim(-0.04, 1.15)
    ax1.set_xticks([0.0, 1.0])
    ax1.set_xticklabels([r"$0$", r"$k_F$"])
    ax1.set_yticks([0.0, 1.0])
    ax1.set_yticklabels([r"$0$", r"$1$"])
    ax1.set_xlabel(heb(r"תנע $k$"))
    ax1.set_ylabel(heb(r"התפלגות תנע $n(k)$"))
    ax1.set_title(heb(r"(א) התפלגות התנע"))
    ax1.legend(loc="upper right", frameon=True, framealpha=0.92, edgecolor=SLATE, fontsize=8.8)
    ax1.grid(True, alpha=0.22, color=SLATE)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # --- Panel (b): Spectral function A(k_F, omega) ---
    w = np.linspace(-3.0, 3.0, 800)
    # Broad incoherent background (normalized to weight 1 - Z = 0.55)
    a_incoh = 0.16 * np.exp(-0.5 * ((w + 0.9) / 0.85) ** 2) + 0.14 * np.exp(-0.5 * ((w - 1.1) / 0.95) ** 2)
    a_incoh *= (1.0 - Z) / np.trapezoid(a_incoh, w)

    # Narrow Lorentzian representing delta peak at omega = 0 for visual clarity
    gamma = 0.045
    delta_fg = (1.0 / np.pi) * (gamma / (w**2 + gamma**2))
    delta_fl = Z * delta_fg

    # Scale vertical axis nicely so peak & background are both legible
    scale = 1.0 / np.max(delta_fg)
    ax2.fill_between(w, 0.0, a_incoh * scale * 4.5, color=OCHRE, alpha=0.28, label=heb(r"רקע לא קוהרנטי"))
    ax2.plot(w, a_incoh * scale * 4.5, color=OCHRE, lw=1.2)

    # Plot sharp peaks as vertical spikes (delta functions)
    ax2.annotate(
        "",
        xy=(0.0, 0.90),
        xytext=(0.0, 0.0),
        arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.8, mutation_scale=11),
    )
    bg0 = a_incoh[len(w) // 2] * scale * 4.2
    ax2.annotate(
        "",
        xy=(0.20, Z * 0.90 + bg0),
        xytext=(0.20, bg0),
        arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.8, mutation_scale=11),
    )
    # Dummy lines for clean legend
    ax2.plot([], [], color=NAVY, lw=1.8, label=heb(r"$\delta(\omega)$ (גז פרמי)"))
    ax2.plot([], [], color=BURGUNDY, lw=1.8, label=heb(r"$Z\,\delta(\omega)$ (נוזל פרמי)"))

    # Peak annotations cleanly clear of upper-right legend
    ax2.text(-0.14, 0.87, r"$1$", color=NAVY, ha="right", va="top", fontsize=10)
    ax2.text(0.36, Z * 0.90 + bg0, r"$Z$", color=BURGUNDY, ha="left", va="center", fontsize=10)

    ax2.set_xlim(-3.0, 3.0)
    ax2.set_ylim(0.0, 1.38)
    ax2.set_xticks([0.0])
    ax2.set_xticklabels([r"$0$"])
    ax2.set_yticks([])
    ax2.set_xlabel(heb(r"אנרגיה $\omega$ מעל $\mu$"))
    ax2.set_ylabel(heb(r"פונקציה ספקטרלית $A(k_F,\omega)$"))
    ax2.set_title(heb(r"(ב) הפונקציה הספקטרלית עבור $k=k_F$"))
    ax2.legend(loc="upper right", frameon=True, framealpha=0.94, edgecolor=SLATE, fontsize=8.0)
    ax2.grid(True, axis="x", alpha=0.22, color=SLATE)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.align_xlabels()
    fig.tight_layout(w_pad=1.6)
    out = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
