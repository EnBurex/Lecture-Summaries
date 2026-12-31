"""Exact London spatial profiles of B_z(x), A_y(x), and screening current J_y(x) across a Josephson junction."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main():
    lam = 1.0
    delta = 0.72
    x = np.linspace(-4.2, delta + 4.2, 1600)

    B = np.where(x < 0.0, np.exp(x / lam), np.where(x <= delta, 1.0, np.exp(-(x - delta) / lam)))

    A = np.where(
        x < 0.0,
        -0.5 * delta - lam * (1.0 - np.exp(x / lam)),
        np.where(
            x <= delta,
            x - 0.5 * delta,
            0.5 * delta + lam * (1.0 - np.exp(-(x - delta) / lam)),
        ),
    )
    a_inf = 0.5 * delta + lam
    a_plate = 1.15
    A_plot = A / a_inf * a_plate

    # Scale screening current J_y(x) to peak 0.72 so it stays cleanly distinct from B_z(x) on x > delta
    j_scale = 0.72
    J = np.where(x < 0.0, -j_scale * np.exp(x / lam), np.where(x <= delta, np.nan, j_scale * np.exp(-(x - delta) / lam)))

    fig, ax = plt.subplots(figsize=(6.0, 3.45))

    ax.axvspan(0.0, delta, color=OCHRE, alpha=0.16, zorder=0)
    ax.axvline(0.0, color=SLATE, ls="--", lw=0.9, zorder=1)
    ax.axvline(delta, color=SLATE, ls="--", lw=0.9, zorder=1)
    ax.axhline(0.0, color=SLATE, lw=0.8, zorder=1)

    ax.axhline(a_plate, color=NAVY, ls=":", lw=0.85, alpha=0.65)
    ax.axhline(-a_plate, color=NAVY, ls=":", lw=0.85, alpha=0.65)

    ax.plot(x, B, color=BURGUNDY, lw=2.2, label=heb(r"שדה מגנטי $B_z(x)/B_0$"))
    ax.plot(x, A_plot, color=NAVY, lw=2.1, label=heb(r"פוטנציאל וקטורי $A_y(x)$"))
    ax.plot(x, J, color=OCHRE, lw=1.9, ls="-.", label=heb(r"זרם מיסוך $J_y(x) \propto -\partial_x B_z$"))

    # Decay-length arrows placed cleanly in open whitespace
    ax.annotate("", xy=(-1.0, 0.14), xytext=(0.0, 0.14), arrowprops=dict(arrowstyle="<->", color=BURGUNDY, lw=1.0))
    ax.text(-0.5, 0.19, r"$\lambda$", color=BURGUNDY, ha="center", va="bottom", fontsize=9.2)

    ax.annotate("", xy=(delta, 0.14), xytext=(delta + 1.0, 0.14), arrowprops=dict(arrowstyle="<->", color=BURGUNDY, lw=1.0))
    ax.text(delta + 0.5, 0.19, r"$\lambda$", color=BURGUNDY, ha="center", va="bottom", fontsize=9.2)

    # Plateau labels clearly separated from region labels
    ax.text(delta + 4.05, a_plate + 0.05, r"$A_y(+\infty)$", color=NAVY, ha="right", va="bottom", fontsize=9.0)
    ax.text(-4.05, -a_plate + 0.05, r"$A_y(-\infty)$", color=NAVY, ha="left", va="bottom", fontsize=9.0)

    ax.text(0.5 * delta, -1.44, heb("מחסום"), color=OCHRE, ha="center", va="bottom", fontsize=8.1, weight="bold")
    ax.text(-2.35, -1.44, heb("על-מוליך 1"), color=SLATE, ha="center", va="bottom", fontsize=9.0)
    ax.text(delta + 2.35, -1.44, heb("על-מוליך 2"), color=SLATE, ha="center", va="bottom", fontsize=9.0)

    ax.set_xlim(-4.2, delta + 4.2)
    ax.set_ylim(-1.52, 1.56)
    ax.set_xticks([0.0, delta])
    ax.set_xticklabels([r"$0$", r"$\delta$"])
    ax.set_yticks([-1.0, 0.0, 1.0])
    ax.set_xlabel(heb(r"קואורדינטה בניצב לצומת $x/\lambda$"))
    ax.set_ylabel(heb("גודל מנורמל"))
    ax.set_title(heb("פרופיל השדה המגנטי, הפוטנציאל הווקטורי וזרמי המיסוך בצומת ג'וזפסון"), fontsize=10.2)
    ax.legend(loc="upper left", frameon=True, framealpha=0.94, fontsize=8.2)
    ax.grid(True, alpha=0.22, ls="--", lw=0.6)

    out = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
