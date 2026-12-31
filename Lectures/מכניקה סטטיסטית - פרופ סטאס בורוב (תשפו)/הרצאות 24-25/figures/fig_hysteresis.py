#!/usr/bin/env python3
"""Figure 2: Reversible paramagnetic response M(H) vs. irreversible ferromagnetic
hysteresis loop illustrating history dependence and magnetic memory."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.3, fig_height=2.7)


def add_direction_arrow(ax, x_arr, y_arr, idx, forward=True, color=NAVY):
    """Place a small directional arrowhead tangent to a curve."""
    step = 4 if forward else -4
    x0, y0 = x_arr[idx], y_arr[idx]
    x1, y1 = x_arr[idx + step], y_arr[idx + step]
    ax.annotate(
        "",
        xy=(x1, y1),
        xytext=(x0, y0),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.3, mutation_scale=11),
        zorder=6,
    )


def main() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.75))
    fig.subplots_adjust(wspace=0.30)

    h = np.linspace(-3.5, 3.5, 400)

    # Panel (a): Paramagnet (reversible)
    ax = axes[0]
    m_para = np.tanh(0.85 * h)
    ax.plot(h, m_para, color=NAVY, lw=2.0)
    ax.axhline(0, color=SLATE, lw=0.8)
    ax.axvline(0, color=SLATE, lw=0.8)
    ax.axhline(1.0, color=SLATE, ls=":", lw=0.8, alpha=0.8)
    ax.axhline(-1.0, color=SLATE, ls=":", lw=0.8, alpha=0.8)

    # Bidirectional arrows showing reversible sweep
    add_direction_arrow(ax, h, m_para, 245, forward=True, color=NAVY)
    add_direction_arrow(ax, h, m_para, 155, forward=False, color=BURGUNDY)
    ax.text(2.15, 0.42, heb("הפיך"), color=NAVY, fontsize=9.0, ha="center")
    ax.text(2.15, 0.20, heb("ללא זיכרון"), color=SLATE, fontsize=8.5, ha="center")

    ax.set_title(heb(r"$\mathrm{(a)}$ פאראמגנט $(T > T_c)$"), pad=6)
    ax.set_xlabel(heb(r"שדה מגנטי חיצוני $H$"))
    ax.set_ylabel(r"$M_z / M_{\mathrm{sat}}$")
    ax.set_xlim(-3.5, 3.5)
    ax.set_ylim(-1.22, 1.22)
    ax.set_xticks([-2, 0, 2])
    ax.set_yticks([-1, 0, 1])
    ax.grid(True)

    # Panel (b): Ferromagnet (hysteresis loop)
    ax = axes[1]
    hc = 0.95
    k = 1.45
    # Closed smooth hysteresis loop connecting at saturation +/- 3.2
    h_loop = np.linspace(-3.2, 3.2, 400)
    m_up = np.tanh(k * (h_loop - hc))
    m_dn = np.tanh(k * (h_loop + hc))
    # Smoothly blend endpoints into shared saturation tails
    w = np.exp(-((h_loop / 2.6) ** 8))
    m_avg = 0.5 * (m_up + m_dn)
    m_up_s = m_avg + 0.5 * w * (m_up - m_dn)
    m_dn_s = m_avg - 0.5 * w * (m_up - m_dn)

    ax.plot(h_loop, m_up_s, color=NAVY, lw=2.0, label=heb(r"הגדלת $H$"))
    ax.plot(h_loop, m_dn_s, color=BURGUNDY, lw=2.0, label=heb(r"הקטנת $H$"))
    ax.axhline(0, color=SLATE, lw=0.8)
    ax.axvline(0, color=SLATE, lw=0.8)

    # Arrows on upper (decreasing H) and lower (increasing H) branches
    add_direction_arrow(ax, h_loop, m_up_s, 255, forward=True, color=NAVY)
    add_direction_arrow(ax, h_loop, m_up_s, 140, forward=True, color=NAVY)
    add_direction_arrow(ax, h_loop, m_dn_s, 145, forward=False, color=BURGUNDY)
    add_direction_arrow(ax, h_loop, m_dn_s, 260, forward=False, color=BURGUNDY)

    # Mark remanent magnetization at H = 0 (labels inside open loop interior)
    m_rem = float(np.interp(0.0, h_loop, m_dn_s))
    ax.scatter([0.0, 0.0], [m_rem, -m_rem], color=[BURGUNDY, NAVY], s=24, zorder=6)
    ax.text(0.18, m_rem - 0.12, r"$+M_r$", color=BURGUNDY, fontsize=8.8, ha="left", va="top")
    ax.text(-0.18, -m_rem + 0.12, r"$-M_r$", color=NAVY, fontsize=8.8, ha="right", va="bottom")

    ax.text(0.0, 0.0, heb("לולאת\nהיסטרזיס"), color=OCHRE, fontsize=8.1, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88))

    ax.set_title(heb(r"$\mathrm{(b)}$ פרומגנט $(T < T_c)$"), pad=6)
    ax.set_xlabel(heb(r"שדה מגנטי חיצוני $H$"))
    ax.set_xlim(-3.5, 3.5)
    ax.set_ylim(-1.22, 1.22)
    ax.set_xticks([-2, 0, 2])
    ax.set_yticks([-1, 0, 1])
    ax.legend(loc="lower right", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", handlelength=1.4)
    ax.grid(True)

    fig.align_xlabels()
    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


if __name__ == "__main__":
    main()
