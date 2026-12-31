"""Shannon entropy concavity and MaxEnt transition from Microcanonical to Canonical ensemble."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def binary_entropy(p):
    p = np.asarray(p, dtype=float)
    out = np.zeros_like(p)
    mask = (p > 0) & (p < 1)
    pm = p[mask]
    out[mask] = -(pm * np.log(pm) + (1.0 - pm) * np.log(1.0 - pm))
    return out


def main():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 2.55), dpi=200)
    fig.subplots_adjust(wspace=0.32, bottom=0.22, top=0.84, left=0.11, right=0.98)

    # Panel (a): Binary Shannon entropy S(f_2)/k_B for a two-level system (E_1 = 0, E_2 = Delta)
    f2 = np.linspace(1e-4, 1.0 - 1e-4, 400)
    S = binary_entropy(f2)

    ax1.plot(f2, S, color=NAVY, lw=2.0, label=heb(r"$S/k_B = -\sum_i f_i \ln f_i$"))

    # Microcanonical maximum at f2 = 0.5
    S_max = np.log(2.0)
    ax1.axvline(0.5, color=SLATE, ls=":", lw=1.0)
    ax1.scatter([0.5], [S_max], color=NAVY, s=34, zorder=5)
    ax1.annotate(
        heb(r"מיקרו-קאנוני"),
        xy=(0.5, S_max),
        xytext=(0.73, 0.77),
        ha="center",
        fontsize=8.2,
        color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=6),
    )

    # Canonical constrained point at beta*Delta = 1.5 -> f2 = 1 / (1 + exp(1.5))
    beta_D = 1.5
    f2_can = 1.0 / (1.0 + np.exp(beta_D))
    S_can = float(binary_entropy(f2_can))
    slope = np.log((1.0 - f2_can) / f2_can)  # d(S/k_B)/d(f2) = beta * Delta = 1.5
    x_tan = np.linspace(max(0.03, f2_can - 0.13), min(0.45, f2_can + 0.17), 50)
    y_tan = S_can + slope * (x_tan - f2_can)
    ax1.plot(x_tan, y_tan, color=BURGUNDY, ls="--", lw=1.4, label=heb(r"שיפוע קאנוני $\beta\Delta$"))
    ax1.scatter([f2_can], [S_can], color=BURGUNDY, s=34, zorder=5)
    ax1.axvline(f2_can, color=BURGUNDY, ls=":", lw=0.9, alpha=0.7)
    ax1.annotate(
        heb(r"אילוץ $E$"),
        xy=(f2_can, S_can),
        xytext=(0.35, 0.34),
        ha="center",
        fontsize=8.2,
        color=BURGUNDY,
        arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
    )

    ax1.set_xlim(0.0, 1.0)
    ax1.set_ylim(0.0, 0.86)
    ax1.set_xlabel(heb(r"הסתברות הרמה המעוררת $f_2 = E/\Delta$"))
    ax1.set_ylabel(heb(r"אנטרופיה מנורמלת $S/k_B$"))
    ax1.set_title(heb(r"$\mathrm{(a)}$ קעירות אנטרופיית שנון"), fontsize=10.5)
    ax1.grid(True, alpha=0.25, color=SLATE, lw=0.6)
    ax1.legend(loc="lower center", frameon=True, framealpha=0.92, fontsize=7.6, edgecolor="0.82")

    # Panel (b): Canonical Boltzmann probabilities f_1, f_2 vs k_B T / Delta
    tau = np.linspace(0.08, 4.0, 400)  # k_B T / Delta
    f1_T = 1.0 / (1.0 + np.exp(-1.0 / tau))
    f2_T = 1.0 / (1.0 + np.exp(1.0 / tau))

    ax2.plot(tau, f1_T, color=NAVY, lw=1.8, label=heb(r"מצב יסוד $f_1$"))
    ax2.plot(tau, f2_T, color=BURGUNDY, ls="--", lw=1.8, label=heb(r"מצב מעורר $f_2$"))
    ax2.axhline(0.5, color=SLATE, ls=":", lw=1.1, label=heb(r"גבול אחיד $1/2$"))

    ax2.set_xlim(0.0, 4.0)
    ax2.set_ylim(0.0, 1.08)
    ax2.set_xlabel(heb(r"טמפרטורה מנורמלת $k_B T / \Delta$"))
    ax2.set_ylabel(heb(r"הסתברות אכלוס $f_i$"))
    ax2.set_title(heb(r"$\mathrm{(b)}$ התפלגות קאנונית כפונקציה של $T$"), fontsize=10.5)
    ax2.grid(True, alpha=0.25, color=SLATE, lw=0.6)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=8.0, edgecolor="0.82")

    fig.align_xlabels()
    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
