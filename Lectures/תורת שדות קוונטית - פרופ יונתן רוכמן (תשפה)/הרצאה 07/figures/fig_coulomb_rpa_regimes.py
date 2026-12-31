"""Figure: Static Thomas-Fermi screening and dynamic 3D RPA plasmon dispersion."""
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 9.5,
    "axes.labelsize": 10,
    "axes.titlesize": 10,
    "legend.fontsize": 8.2,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
})


def lindhard_small_q_real(w_over_vfq: float) -> float:
    """Re Pi^R(w, q) / N(0) in 3D small-q regime for w > v_F q (outside continuum)."""
    s = w_over_vfq
    return 1.0 - 0.5 * s * np.log((s + 1.0) / (s - 1.0))


def solve_plasmon_dispersion(q_vals: np.ndarray, alpha: float = 1.0) -> np.ndarray:
    """
    Solve 1 + V_q Re Pi^R(w, q) = 0 in dimensionless units:
      x = v_F q / w_p,  y = w / w_p.
    Since w_p^2 = (4 pi e^2 / eps) N(0) v_F^2 / 3 = q_TF^2 v_F^2 / 3,
    we have V_q N(0) = q_TF^2 / q^2 = 3 / x^2.
    Equation: 1 + (3 / x^2) * [1 - (y / (2x)) * ln((y + x) / (y - x))] = 0  for y > x.
    """
    y_out = np.full_like(q_vals, np.nan, dtype=float)
    for idx, x in enumerate(q_vals):
        if x < 1e-4:
            y_out[idx] = 1.0
            continue

        def f(y: float) -> float:
            return 1.0 + (3.0 / (x * x)) * lindhard_small_q_real(y / x)

        # Just above y = x, ln((y+x)/(y-x)) -> +inf, so f(y) -> -inf.
        # For large y, f(y) -> 1 - 1/y^2 > 0 (when y > 1).
        y_lo = x * (1.0 + 1e-7)
        y_hi = max(2.5, np.sqrt(1.0 + 0.6 * x * x) + 1.5)
        if f(y_lo) < 0 < f(y_hi):
            y_out[idx] = brentq(f, y_lo, y_hi, xtol=1e-10)
    return y_out


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.65), gridspec_kw={"wspace": 0.28})

    # ---------- Panel (a): Real-space Coulomb vs Thomas-Fermi Yukawa ----------
    r = np.linspace(0.28, 3.5, 500)  # in units of r_TF = q_TF^{-1}
    v_coul = 1.0 / r
    v_tf = np.exp(-r) / r

    ax1.plot(r, v_coul, color=BURGUNDY, ls="--", lw=1.7,
             label=r"Bare Coulomb: $e^2 / (\varepsilon r)$")
    ax1.plot(r, v_tf, color=NAVY, lw=2.0,
             label=r"Thomas\u2013Fermi: $(e^2 / \varepsilon r)\,e^{-q_{\mathrm{TF}} r}$".replace(r"\u2013", "\u2013"))
    ax1.fill_between(r, v_tf, v_coul, color=OCHRE, alpha=0.14)

    # Mark screening length r = q_TF^{-1}
    ax1.axvline(1.0, color=SLATE, ls=":", lw=1.1)
    ax1.scatter([1.0], [np.exp(-1.0)], color=NAVY, s=24, zorder=5)
    ax1.annotate(
        r"$r = q_{\mathrm{TF}}^{-1}$" + "\n" + r"(factor $e^{-1}$)",
        xy=(1.0, np.exp(-1.0)),
        xytext=(1.68, 1.28),
        fontsize=8.3,
        color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9),
        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=NAVY, lw=0.5, alpha=0.95),
    )

    ax1.set_xlim(0.25, 3.5)
    ax1.set_ylim(0.0, 3.4)
    ax1.set_xlabel(r"Distance $q_{\mathrm{TF}}\, r$")
    ax1.set_ylabel(r"Potential $V(r) / (e^2 q_{\mathrm{TF}} / \varepsilon)$")
    ax1.set_title(r"(a) Static Limit ($v_F q \gg \omega$): Thomas–Fermi Screening", pad=8)
    ax1.grid(True, color=SLATE, alpha=0.22, lw=0.6)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.95, edgecolor="#cccccc")

    # ---------- Panel (b): Dynamic RPA Plasmon & Particle-Hole Continuum ----------
    x = np.linspace(0.0, 1.55, 400)  # x = v_F q / omega_p
    y_exact = solve_plasmon_dispersion(x)
    y_asymp = np.sqrt(1.0 + 0.6 * x * x)

    # Shade particle-hole continuum: omega <= v_F q (Landau damping)
    ax2.fill_between(x, 0.0, x, color=OCHRE, alpha=0.20,
                     label=r"Particle–hole continuum ($\omega < v_F q$)")
    ax2.plot(x, x, color=OCHRE, lw=1.3, ls="-")

    # Exact RPA plasmon dispersion & small-q asymptotic curve
    valid = ~np.isnan(y_exact)
    ax2.plot(x[valid], y_exact[valid], color=NAVY, lw=2.1,
             label=r"3D RPA plasmon: $1 + V_q\,\mathrm{Re}\,\Pi^R = 0$")
    ax2.plot(x[x <= 1.2], y_asymp[x <= 1.2], color=BURGUNDY, ls="--", lw=1.35,
             label=r"Small-$q$: $\sqrt{\omega_p^2 + (3/5) v_F^2 q^2}$")

    # Mark plasma gap omega = omega_p at q = 0
    ax2.scatter([0.0], [1.0], color=NAVY, s=30, zorder=6, clip_on=False)
    ax2.annotate(
        r"Plasmon gap $\omega_p$",
        xy=(0.03, 0.98),
        xytext=(0.05, 0.63),
        fontsize=8.1,
        color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9),
        bbox=dict(boxstyle="round,pad=0.20", fc="white", ec=NAVY, lw=0.5, alpha=0.95),
    )

    # Regime labels
    ax2.text(0.95, 0.36, "Landau damping\n" + r"($v_F q > \omega$, static)",
             fontsize=8.0, color="#8A4B16", ha="center", va="center")
    ax2.text(0.54, 0.94, "Dynamic\n" + r"($\omega > v_F q$)",
             fontsize=7.7, color=SLATE, ha="center", va="center")

    ax2.set_xlim(0.0, 1.50)
    ax2.set_ylim(0.0, 2.02)
    ax2.set_xlabel(r"Dimensionless momentum $v_F q / \omega_p$")
    ax2.set_ylabel(r"Frequency $\omega / \omega_p$")
    ax2.set_title(r"(b) Dynamic Limit ($v_F q \ll \omega$): Gapped Plasmon Mode", pad=8)
    ax2.grid(True, color=SLATE, alpha=0.22, lw=0.6)
    ax2.legend(loc="upper left", frameon=True, framealpha=0.95, edgecolor="#cccccc")

    fig.align_xlabels()
    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"Saved {out_pdf}")


if __name__ == "__main__":
    main()
