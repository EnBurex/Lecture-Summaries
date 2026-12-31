#!/usr/bin/env python3
"""Romberg integration convergence on int_0^1 exp(x) dx = e - 1."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=3.6)


def trapezoidal(f, a: float, b: float, n: int) -> float:
    x = np.linspace(a, b, n + 1)
    y = f(x)
    h = (b - a) / n
    return float(h * (0.5 * y[0] + np.sum(y[1:-1]) + 0.5 * y[-1]))


def main() -> None:
    f = np.exp
    a, b = 0.0, 1.0
    exact = float(np.e - 1.0)

    ns = np.array([2, 4, 8, 16, 32, 64, 128, 256])
    hs = (b - a) / ns
    t_vals = np.array([trapezoidal(f, a, b, int(n)) for n in ns])
    err_t = np.abs(t_vals - exact)

    # Level 1 Romberg: R1(h) = (4/3) T(h/2) - (1/3) T(h), evaluated at the coarser h
    hs_r1 = hs[:-1]
    r1_vals = (4.0 * t_vals[1:] - t_vals[:-1]) / 3.0
    err_r1 = np.abs(r1_vals - exact)

    # Level 2 Romberg: R2(h) = (64 T(h/4) - 20 T(h/2) + T(h)) / 45
    hs_r2 = hs[:-2]
    r2_vals = (64.0 * t_vals[2:] - 20.0 * t_vals[1:-1] + t_vals[:-2]) / 45.0
    err_r2 = np.maximum(np.abs(r2_vals - exact), 1e-16)

    fig, ax = plt.subplots()
    ax.loglog(hs, err_t, "o-", color=NAVY, lw=1.8, ms=5.0,
              label=heb("טרפז $T(h)$: $O(h^2)$"))
    ax.loglog(hs_r1, err_r1, "s-", color=OCHRE, lw=1.8, ms=5.0,
              label=heb("רומברג שלב $1$, $R_1$: $O(h^4)$"))
    ax.loglog(hs_r2, err_r2, "^-", color=BURGUNDY, lw=1.8, ms=5.5,
              label=heb("רומברג שלב $2$, $R_2$: $O(h^6)$"))

    # Reference slope guides
    h_guide = np.array([0.02, 0.25])
    ax.loglog(h_guide, 0.14 * h_guide**2, "--", color=SLATE, lw=1.0, alpha=0.8)
    ax.text(0.06, 1.3e-3, heb("שיפוע $2$"), color=SLATE, fontsize=9.0)

    ax.loglog(h_guide, 0.008 * h_guide**4, ":", color=SLATE, lw=1.1, alpha=0.85)
    ax.text(0.08, 1.0e-7, heb("שיפוע $4$"), color=SLATE, fontsize=9.0)

    ax.axhline(2.2e-16, color=SLATE, ls="-.", lw=0.8, alpha=0.6)
    ax.text(0.0045, 5e-16, heb("דיוק מכונה $\\sim 10^{-16}$"), color=SLATE, fontsize=8.5)

    ax.set_xlabel(heb("גודל הצעד $h$"))
    ax.set_ylabel(heb("שגיאה מוחלטת $|I_{\\mathrm{num}} - I_{\\mathrm{exact}}|$"))
    ax.set_title(heb("התכנסות שיטת הטרפז ואקסטרפולציית רומברג עבור $\\int_0^1 e^x\\,dx$"))
    ax.grid(True, which="major", alpha=0.45)
    ax.set_ylim(1e-16, 0.2)
    ax.legend(loc="lower right", frameon=True, framealpha=0.92)

    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
