#!/usr/bin/env python3
"""Quantitative spin-orbit energy-level splitting in hydrogen for n=2 and n=3,
computed directly from Delta E_SO = (alpha^4 m_e c^2 / 4n^3) * [j(j+1)-l(l+1)-3/4] / [l(l+1/2)(l+1)].
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.20)

# Physical constants (SI)
e_charge = 1.602176634e-19
hbar = 1.054571817e-34
m_e = 9.1093837015e-31
c_light = 299792458.0
eps0 = 8.8541878128e-12

alpha = e_charge**2 / (4.0 * np.pi * eps0 * hbar * c_light)
mc2_uev = (m_e * c_light**2 / e_charge) * 1e6  # in micro-eV


def delta_e_so_uev(n: int, l: int, j: float) -> float:
    if l == 0:
        return 0.0
    pref = (alpha**4 * mc2_uev) / (4.0 * n**3)
    num = j * (j + 1.0) - l * (l + 1.0) - 0.75
    den = l * (l + 0.5) * (l + 1.0)
    return pref * num / den


fig, (ax2, ax3) = plt.subplots(
    1,
    2,
    figsize=(6.4, 3.20),
    gridspec_kw={"wspace": 0.30},
)


def draw_panel(ax, n: int, levels, y_lim, panel_letter: str, title_str: str):
    # Subtle horizontal gridlines only over the level bars region
    ax.grid(True, axis="y", linestyle="--", alpha=0.35, zorder=0)

    # Unperturbed level on left
    ax.plot([0.08, 0.56], [0.0, 0.0], color=SLATE, linewidth=2.3, zorder=3)
    ax.plot([0.56, 1.54], [0.0, 0.0], color=SLATE, linestyle=":", linewidth=0.85, alpha=0.6, zorder=1)
    total_deg = 2 * n * n
    ax.text(
        0.32,
        y_lim[1] * 0.09 if n == 2 else y_lim[1] * 0.14,
        rf"$n={n}$",
        color=SLATE,
        fontsize=9.5,
        ha="center",
        va="bottom",
        fontweight="bold",
    )
    ax.text(
        0.31,
        -y_lim[1] * 0.11 if n == 2 else -y_lim[1] * 0.15,
        heb(f"{total_deg} מצבים"),
        color=SLATE,
        fontsize=8.0,
        ha="center",
        va="top",
    )

    # Split levels on right
    for l_val, j_val, spec_label, col in levels:
        de = delta_e_so_uev(n, l_val, j_val)
        deg = int(2 * j_val + 1)
        ax.plot([0.56, 1.02], [0.0, de], color=col, linestyle="--", linewidth=0.95, alpha=0.65, zorder=2)
        ax.plot([1.02, 1.52], [de, de], color=col, linewidth=2.4, zorder=3)
        ax.text(
            1.58,
            de,
            rf"${spec_label}$",
            color=col,
            fontsize=9.3,
            va="center",
            ha="left",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.82, pad=0.8),
        )
        ax.text(
            2.04,
            de,
            heb(f"({deg} מצבים)"),
            color=SLATE,
            fontsize=8.0,
            va="center",
            ha="left",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.82, pad=0.8),
        )

    ax.set_xlim(0.0, 2.74)
    ax.set_ylim(*y_lim)
    ax.spines["bottom"].set_bounds(0.0, 1.62)
    ax.set_xticks([0.32, 1.27])
    ax.set_xticklabels([heb("ללא צימוד"), heb(r"עם $V_{\mathrm{SO}}$")])
    ax.set_title(title_str, pad=9)
    ax.text(0.0, 1.04, panel_letter, transform=ax.transAxes, fontsize=10.5, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


levels_n2 = [
    (1, 1.5, r"2p_{3/2}", NAVY),
    (0, 0.5, r"2s_{1/2}", OCHRE),
    (1, 0.5, r"2p_{1/2}", BURGUNDY),
]

levels_n3 = [
    (1, 1.5, r"3p_{3/2}", NAVY),
    (2, 2.5, r"3d_{5/2}", NAVY),
    (0, 0.5, r"3s_{1/2}", OCHRE),
    (2, 1.5, r"3d_{3/2}", BURGUNDY),
    (1, 0.5, r"3p_{1/2}", BURGUNDY),
]

draw_panel(ax2, 2, levels_n2, (-35.5, 21.5), "(a)", heb(r"רמה $n=2$"))
draw_panel(ax3, 3, levels_n3, (-10.6, 6.4), "(b)", heb(r"רמה $n=3$"))

ax2.set_ylabel(heb(r"הסטת ספין-מסלול $\Delta E_{\mathrm{SO}}\;(\mu\mathrm{eV})$"))

# Clean symbolic splitting bracket on n=2 panel (between 2p_1/2 and 2p_3/2)
e_2p32 = delta_e_so_uev(2, 1, 1.5)
e_2p12 = delta_e_so_uev(2, 1, 0.5)
ax2.annotate(
    "",
    xy=(1.27, e_2p32 - 1.4),
    xytext=(1.27, e_2p12 + 1.4),
    arrowprops=dict(arrowstyle="<->", color=SLATE, lw=1.05),
)
ax2.text(
    1.36,
    -14.5,
    r"$\frac{\alpha^4 m_e c^2}{32}$",
    color=SLATE,
    fontsize=9.6,
    ha="left",
    va="center",
    bbox=dict(facecolor="white", edgecolor="none", alpha=0.88, pad=1.2),
)

fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
