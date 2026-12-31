#!/usr/bin/env python3
"""Two-panel figure: (a) Parabolic Fermi sea and thermal shell; (b) Wiedemann-Franz L/L_0 comparison."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(6.35, 2.55), gridspec_kw={"width_ratios": [1.05, 1.0], "wspace": 0.30}
    )

    # ------------------------------------------------------------------
    # Panel (a): Parabolic dispersion, filled Fermi sea, thermal shell
    # ------------------------------------------------------------------
    p = np.linspace(-1.55, 1.55, 400)
    E = p**2  # units where p_F = 1, E_F = 1
    e_f = 1.0
    dkbt = 0.14  # thermal window half-width around E_F

    ax1.plot(p, E, color=NAVY, linewidth=2.0, zorder=3)

    # Frozen deep states: E <= E_F - dkbt
    p_frozen = p[E <= e_f - dkbt]
    ax1.fill_between(
        p_frozen,
        p_frozen**2,
        e_f - dkbt,
        color="#D6E4F0",
        alpha=0.95,
        zorder=1,
    )

    # Active thermal shell: E_F - dkbt <= E <= E_F + dkbt inside parabola
    p_shell = p[E <= e_f + dkbt]
    lower_shell = np.maximum(p_shell**2, e_f - dkbt)
    ax1.fill_between(
        p_shell,
        lower_shell,
        e_f + dkbt,
        color="#F6D5B0",
        alpha=0.95,
        zorder=2,
    )

    # Fermi energy dashed line
    ax1.axhline(e_f, color=BURGUNDY, linestyle="--", linewidth=1.2, zorder=4)
    ax1.plot([1.0, 1.0], [0.0, e_f], color=SLATE, linestyle=":", linewidth=1.0, zorder=2)
    ax1.plot([-1.0, -1.0], [0.0, e_f], color=SLATE, linestyle=":", linewidth=1.0, zorder=2)

    # Tangent arrow for v_F at p = +p_F
    p_tan = np.array([0.82, 1.24])
    e_tan = e_f + 2.0 * (p_tan - 1.0)
    ax1.annotate(
        "",
        xy=(p_tan[1], e_tan[1]),
        xytext=(p_tan[0], e_tan[0]),
        arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.6),
        zorder=5,
    )
    ax1.text(1.26, 1.55, r"$v_F$", color=BURGUNDY, fontsize=9.8, ha="left", va="center")

    # Thermal width bracket on left; label cleanly below in open whitespace
    ax1.annotate(
        "",
        xy=(-1.32, e_f + dkbt),
        xytext=(-1.32, e_f - dkbt),
        arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.1),
    )
    ax1.text(-1.34, e_f - dkbt - 0.14, r"$\sim k_B T$", color=OCHRE, fontsize=8.6, ha="center", va="top")

    # Labels inside regions
    ax1.text(0.0, 0.43, heb("ים פרמי\n(מצבים קפואים)"), color=NAVY, fontsize=8.4, ha="center", va="center")
    ax1.text(0.0, 1.88, r"$\varepsilon(p) = p^2 / (2m)$", color=NAVY, fontsize=9.0, ha="center")
    ax1.annotate(
        heb("חגורה תרמית פעילה"),
        xy=(0.25, e_f + 0.02),
        xytext=(-0.18, 1.52),
        fontsize=8.3,
        color=OCHRE,
        ha="center",
        arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=1.0, shrinkB=5),
    )

    ax1.set_xticks([-1.0, 0.0, 1.0])
    ax1.set_xticklabels([r"$-p_F$", r"$0$", r"$p_F$"])
    ax1.set_yticks([0.0, 1.0])
    ax1.set_yticklabels([r"$0$", r"$\varepsilon_F$"])
    ax1.set_xlim(-1.72, 1.62)
    ax1.set_ylim(0.0, 2.25)
    ax1.set_xlabel(heb("תנע $p$"))
    ax1.set_ylabel(heb(r"אנרגיה $\varepsilon$"))
    ax1.set_title(heb("(a) ים פרמי והחגורה התרמית"))

    # ------------------------------------------------------------------
    # Panel (b): Experimental L * 10^8 [W Ohm / K^2] vs Drude and Sommerfeld
    # ------------------------------------------------------------------
    materials = ["Li", "Na", "Cu", "Mg", "Fe", "Bi"]
    l_vals = [2.22, 2.12, 2.20, 2.53, 2.60, 3.53]
    y_pos = np.arange(len(materials))
    l_drude = 1.114
    l_somm = 2.443

    colors = [NAVY, NAVY, NAVY, NAVY, NAVY, BURGUNDY]
    bars = ax2.barh(y_pos, l_vals, height=0.56, color=colors, alpha=0.88, edgecolor="none", zorder=3)

    ax2.axvline(l_drude, color=OCHRE, linestyle="--", linewidth=1.4, zorder=4, label=heb("דרודה ($L_0$)"))
    ax2.axvline(
        l_somm,
        color=SLATE,
        linestyle="-.",
        linewidth=1.4,
        zorder=4,
        label=heb("זומרפלד ($L_S$)"),
    )

    for bar, val in zip(bars, l_vals):
        ax2.text(
            val - 0.08,
            bar.get_y() + bar.get_height() / 2.0,
            f"{val:.2f}",
            va="center",
            ha="right",
            fontsize=8.0,
            color="white",
            fontweight="bold",
            zorder=5,
        )

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(materials)
    ax2.invert_yaxis()
    ax2.set_xlim(0.0, 5.15)
    ax2.set_xlabel(heb(r"מספר לורנץ $L \times 10^8\;[\mathrm{W\cdot\Omega/K^2}]$"))
    ax2.set_title(heb("(b) חוק וידמן\u2013פרנץ במתכות"))
    ax2.grid(True, axis="x", color="#E2E8F0", linewidth=0.6, zorder=0)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.94, fontsize=8.0)

    for ax in (ax1, ax2):
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.align_xlabels()
    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
