from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main() -> None:
    # Dimensionless temperature t = k_B T / eps_1
    t = np.linspace(0.05, 8.0, 600)
    beta = 1.0 / t
    r = 5.0  # eps_2 / eps_1 = 5

    # Two-level system: {0, eps_1}
    z2 = 1.0 + np.exp(-beta)
    f2 = -t * np.log(z2)
    e2 = np.exp(-beta) / z2

    # Three-level system: {0, eps_1, r * eps_1}
    z3 = 1.0 + np.exp(-beta) + np.exp(-beta * r)
    f3 = -t * np.log(z3)
    e3 = (np.exp(-beta) + r * np.exp(-beta * r)) / z3

    # Occupation probabilities for 3-level system
    p0 = 1.0 / z3
    p1 = np.exp(-beta) / z3
    p2 = np.exp(-beta * r) / z3

    # Numerical sanity check at high T
    print(f"At t=8: e2={e2[-1]:.4f} (lim 0.5), e3={e3[-1]:.4f} (lim {(1+r)/3:.4f})")
    print(f"At t=8: p0={p0[-1]:.4f}, p1={p1[-1]:.4f}, p2={p2[-1]:.4f} (lim 1/3)")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.05), gridspec_kw={"wspace": 0.31})

    # --- Panel (a): Average energy and Helmholtz free energy per particle ---
    ax1.plot(t, e2, color=NAVY, linewidth=1.9, label=heb(r"$\langle E \rangle/(N\epsilon_1)$ — שתי רמות"))
    ax1.plot(t, e3, color=BURGUNDY, linewidth=1.9, label=heb(r"$\langle E \rangle/(N\epsilon_1)$ — שלוש רמות"))
    ax1.plot(t, f2, "--", color=NAVY, linewidth=1.4, alpha=0.85, label=heb(r"$F/(N\epsilon_1)$ — שתי רמות"))
    ax1.plot(t, f3, "--", color=BURGUNDY, linewidth=1.4, alpha=0.85, label=heb(r"$F/(N\epsilon_1)$ — שלוש רמות"))

    # Horizontal asymptotes for average energy
    ax1.axhline(0.5, color=NAVY, linestyle=":", linewidth=1.0, alpha=0.6)
    ax1.axhline(2.0, color=BURGUNDY, linestyle=":", linewidth=1.0, alpha=0.6)
    ax1.axhline(0.0, color=SLATE, linewidth=0.7, alpha=0.6)

    ax1.text(7.85, 0.58, r"$\frac{1}{2}$", ha="right", va="bottom", fontsize=9.0, color=NAVY)
    ax1.text(7.85, 2.08, r"$2$", ha="right", va="bottom", fontsize=9.0, color=BURGUNDY)

    ax1.set_title(heb(r"$\mathrm{(a)}$ אנרגיה ממוצעת ואנרגיה חופשית"), fontsize=10.5, pad=8, color=NAVY)
    ax1.set_xlabel(heb(r"טמפרטורה חסרת ממד $k_B T / \epsilon_1$"), fontsize=10)
    ax1.set_ylabel(heb(r"אנרגיה לחלקיק ביחידות $\epsilon_1$"), fontsize=10)
    ax1.set_xlim(0, 8.0)
    ax1.set_ylim(-6.2, 2.6)
    ax1.grid(True, linestyle="--", alpha=0.35, color=SLATE)
    ax1.set_axisbelow(True)
    ax1.legend(loc="lower left", frameon=True, framealpha=0.95, fontsize=7.6, edgecolor="#D0D7DE")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # --- Panel (b): Boltzmann occupation probabilities of 3-level system ---
    ax2.plot(t, p0, color=NAVY, linewidth=2.0, label=heb(r"רמת יסוד $f_0$ $(E=0)$"))
    ax2.plot(t, p1, color=OCHRE, linewidth=2.0, label=heb(r"רמה ראשונה $f_1$ $(E=\epsilon_1)$"))
    ax2.plot(t, p2, color=BURGUNDY, linewidth=2.0, label=heb(r"רמה שנייה $f_2$ $(E=5\epsilon_1)$"))
    ax2.axhline(1.0 / 3.0, color=SLATE, linestyle=":", linewidth=1.1, alpha=0.85)
    ax2.text(7.85, 1.0 / 3.0 - 0.022, r"$\frac{1}{3}$", ha="right", va="top", fontsize=9.0, color=SLATE)

    ax2.set_title(heb(r"$\mathrm{(b)}$ אכלוס בולצמן במודל 3 רמות"), fontsize=10.5, pad=8, color=NAVY)
    ax2.set_xlabel(heb(r"טמפרטורה חסרת ממד $k_B T / \epsilon_1$"), fontsize=10)
    ax2.set_ylabel(heb(r"הסתברות אכלוס $f_n(T)$"), fontsize=10)
    ax2.set_xlim(0, 8.0)
    ax2.set_ylim(0, 1.05)
    ax2.grid(True, linestyle="--", alpha=0.35, color=SLATE)
    ax2.set_axisbelow(True)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=8.0, edgecolor="#D0D7DE")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.align_xlabels()
    fig.align_ylabels()

    out = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
