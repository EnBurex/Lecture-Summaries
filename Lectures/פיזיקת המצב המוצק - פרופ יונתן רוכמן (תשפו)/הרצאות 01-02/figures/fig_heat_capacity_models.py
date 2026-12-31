#!/usr/bin/env python3
"""Exact comparison of Dulong-Petit, Einstein, and Debye heat capacity models."""

from pathlib import Path
import numpy as np
from scipy import integrate
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def c_einstein(t_ratio: np.ndarray) -> np.ndarray:
    """Normalized Einstein heat capacity C_V / (3 N k_B) as a function of T / Theta_E."""
    out = np.zeros_like(t_ratio, dtype=float)
    mask = t_ratio > 1e-4
    x = 1.0 / t_ratio[mask]
    # Avoid overflow for large x
    safe = x < 300.0
    xs = x[safe]
    vals = np.zeros_like(x)
    vals[safe] = (xs / 2.0) ** 2 / np.sinh(xs / 2.0) ** 2
    out[mask] = vals
    return out


def c_debye(t_ratio: np.ndarray) -> np.ndarray:
    """Normalized 3D Debye heat capacity C_V / (3 N k_B) as a function of T / Theta_D."""
    out = np.zeros_like(t_ratio, dtype=float)
    for idx, tr in enumerate(t_ratio):
        if tr <= 1e-4:
            out[idx] = 0.0
        elif tr < 0.03:
            out[idx] = (4.0 * np.pi**4 / 5.0) * (tr**3)
        else:
            x_d = 1.0 / tr
            integrand = lambda x: (x**4 * np.exp(x)) / (np.expm1(x) ** 2)
            val, _ = integrate.quad(integrand, 0.0, x_d, limit=200)
            out[idx] = 3.0 * (tr**3) * val
    return out


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.05), gridspec_kw={"wspace": 0.28})

    # Panel (a): Full temperature range T / Theta in [0, 2.0]
    t1 = np.linspace(0.0, 2.0, 320)
    ce1 = c_einstein(t1)
    cd1 = c_debye(t1)

    ax1.axhline(1.0, color=SLATE, linestyle="--", linewidth=1.15, label=heb("דולונג\u2013פטי ($3Nk_B$)"))
    ax1.plot(t1, cd1, color=NAVY, linewidth=2.0, label=heb("מודל דבאי"))
    ax1.plot(t1, ce1, color=BURGUNDY, linewidth=1.8, linestyle="-.", label=heb("מודל איינשטיין"))

    # Mark diamond room-temperature point on Debye curve: C/(3R) = 0.25 -> T/Theta_D ~ 0.165
    # Exact check: T_room / Theta_D for diamond (~300/1860 ~ 0.161 -> C/(3R) ~ 0.24)
    t_diam = 0.165
    c_diam = float(c_debye(np.array([t_diam]))[0])
    ax1.scatter([t_diam], [c_diam], color=OCHRE, edgecolor="white", linewidth=0.7, s=38, zorder=5)
    ax1.annotate(
        heb("יהלום (בטמפ' החדר)"),
        xy=(t_diam, c_diam),
        xytext=(0.46, 0.50),
        fontsize=8.8,
        color=OCHRE,
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=1.0, shrinkB=6),
    )

    ax1.set_xlim(0.0, 2.0)
    ax1.set_ylim(0.0, 1.13)
    ax1.set_xlabel(heb(r"טמפרטורה מנורמלת $T/\Theta$"))
    ax1.set_ylabel(heb(r"קיבול חום מנורמל $C_V / (3Nk_B)$"))
    ax1.set_title(heb("(a) התנהגות מ-$T=0$ עד רוויה"))
    ax1.grid(True, color="#E2E8F0", linewidth=0.6)
    ax1.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.3)

    # Panel (b): Low-temperature zoom T / Theta in [0, 0.30]
    t2 = np.linspace(0.0, 0.30, 260)
    ce2 = c_einstein(t2)
    cd2 = c_debye(t2)
    cd2_asym = (4.0 * np.pi**4 / 5.0) * (t2**3)

    ax2.plot(t2, cd2, color=NAVY, linewidth=2.0, label=heb("דבאי (מדויק)"))
    ax2.plot(
        t2[t2 <= 0.20],
        cd2_asym[t2 <= 0.20],
        color=OCHRE,
        linewidth=1.35,
        linestyle=":",
        label=heb(r"גבול $\propto T^3$"),
    )
    ax2.plot(t2, ce2, color=BURGUNDY, linewidth=1.8, linestyle="-.", label=heb("איינשטיין"))

    ax2.annotate(
        heb(r"$\propto (T/\Theta_D)^3$"),
        xy=(0.125, float(c_debye(np.array([0.125]))[0])),
        xytext=(0.015, 0.34),
        fontsize=8.8,
        color=NAVY,
        arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.0, shrinkB=6),
    )
    ax2.annotate(
        heb(r"דעיכה $\propto e^{-\Theta_E/T}$"),
        xy=(0.185, float(c_einstein(np.array([0.185]))[0])),
        xytext=(0.165, 0.035),
        fontsize=8.6,
        color=BURGUNDY,
        ha="left",
        va="bottom",
        arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.0, shrinkB=6),
    )

    ax2.set_xlim(0.0, 0.30)
    ax2.set_ylim(0.0, 0.68)
    ax2.set_xlabel(heb(r"טמפרטורה מנורמלת $T/\Theta$"))
    ax2.set_ylabel(heb(r"$C_V / (3Nk_B)$"))
    ax2.set_title(heb("(b) גבול טמפרטורות נמוכות"))
    ax2.grid(True, color="#E2E8F0", linewidth=0.6)
    ax2.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=8.3)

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
