#!/usr/bin/env python3
"""Figure: Convergence of (t^2 / 4) * sinc^2(Delta_omega * t / 2) to (pi / 2) * t * delta(Delta_omega)
and comparison of peak height (~ t^2) vs integrated continuum area (~ t)."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, NAVY_BG

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.85)


def kernel(dw: np.ndarray, t: float) -> np.ndarray:
    x = 0.5 * dw * t
    # np.sinc(u) = sin(pi*u)/(pi*u), so physics sinc(x) = np.sinc(x / np.pi)
    return 0.25 * (t**2) * (np.sinc(x / np.pi) ** 2)


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(6.4, 2.85), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )

    # Panel (a): Spectral kernel F_t(Delta_omega) for t = 1, 2, 4
    dw = np.linspace(-8.5, 8.5, 1800)
    curves = [
        (1.0, SLATE, "--", 1.35, heb(r"$t = 1$")),
        (2.0, OCHRE, "-.", 1.55, heb(r"$t = 2$")),
        (4.0, NAVY, "-", 1.85, heb(r"$t = 4$")),
    ]
    for t_val, color, ls, lw, label in curves:
        y = kernel(dw, t_val)
        ax1.plot(dw, y, color=color, linestyle=ls, linewidth=lw, label=label)

    # Light fill under the t=4 central lobe to emphasize its finite spectral width ~ 2*pi/t
    y4 = kernel(dw, 4.0)
    mask_lobe = np.abs(dw) <= 2.0 * np.pi / 4.0
    ax1.fill_between(dw[mask_lobe], 0.0, y4[mask_lobe], color=NAVY, alpha=0.11)

    # Mark FWHM of t=4 curve cleanly in open whitespace (y = 2.0, half-width ~ 0.696)
    fwhm_half = 0.696
    ax1.annotate(
        "",
        xy=(fwhm_half, 2.0),
        xytext=(-fwhm_half, 2.0),
        arrowprops=dict(arrowstyle="<->", color=BURGUNDY, lw=1.15, shrinkA=0, shrinkB=0),
    )
    ax1.text(
        1.10,
        2.0,
        r"$\Delta\omega \sim \frac{2\pi}{t}$",
        color=BURGUNDY,
        ha="left",
        va="center",
        fontsize=9.2,
    )

    # Direct peak label for t=4
    ax1.text(
        0.35,
        4.12,
        r"$t^2 / 4$",
        color=NAVY,
        ha="left",
        va="bottom",
        fontsize=9.0,
    )

    ax1.set_title(heb(r"$\mathrm{(a)}$ גרעין המעבר הספקטרלי $F_t(\Delta\omega)$"), pad=7)
    ax1.set_xlabel(heb(r"סטיית התדר $\Delta\omega = \omega_a - \omega_L$"))
    ax1.set_ylabel(r"$F_t(\Delta\omega) = \frac{t^2}{4}\mathrm{sinc}^2(\frac{\Delta\omega\,t}{2})$")
    ax1.set_xlim(-8.5, 8.5)
    ax1.set_ylim(-0.08, 4.75)
    ax1.grid(True)
    ax1.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.92, edgecolor="#D5DCE2")

    # Panel (b): Peak height (t^2 / 4) vs integrated area ((pi / 2) * t)
    t_grid = np.linspace(0.0, 5.0, 300)
    peak_curve = 0.25 * (t_grid**2)
    area_curve = 0.5 * np.pi * t_grid

    ax2.plot(
        t_grid,
        area_curve,
        color=NAVY,
        linewidth=1.9,
        label=heb(r"שטח משוקלל $\frac{\pi}{2}t$"),
    )
    ax2.plot(
        t_grid,
        peak_curve,
        color=BURGUNDY,
        linestyle="--",
        linewidth=1.7,
        label=heb(r"גובה השיא $t^2 / 4$"),
    )

    # Mark sample points t = 1, 2, 4 on both curves
    t_pts = np.array([1.0, 2.0, 4.0])
    ax2.scatter(t_pts, 0.5 * np.pi * t_pts, color=NAVY, s=20, zorder=5)
    ax2.scatter(t_pts, 0.25 * (t_pts**2), color=BURGUNDY, s=20, zorder=5)

    ax2.set_title(heb(r"$\mathrm{(b)}$ שיא ריבועי מול שטח ליניארי בזמן"), pad=7)
    ax2.set_xlabel(heb(r"זמן האינטראקציה $t$"))
    ax2.set_ylabel(heb(r"גודל חסר־ממדים"))
    ax2.set_xlim(0.0, 5.0)
    ax2.set_ylim(-0.2, 8.6)
    ax2.grid(True)
    ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92, edgecolor="#D5DCE2")

    fig.tight_layout(w_pad=1.6)
    fig.align_xlabels()

    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
