"""Figure 3: Kohn-Luttinger mechanism via exact angular-harmonic competition.

Compares the Fourier angular harmonics on the Fermi circle of:
  (1) A smooth, finite-range repulsive Yukawa potential U(theta) = 1 / (1 + alpha*(1 - cos(theta))),
      whose harmonics U_m decay strictly exponentially with |m|.
  (2) The exact 3D Lindhard polarization bubble Pi(q) evaluated at momentum transfer
      q = 2*k_F*|sin(theta/2)|, which is non-analytic at backscattering q = 2*k_F (theta = pi),
      giving harmonics delta V_m^(KL) = g * Pi_m that decay algebraically (~ m^-3) with
      alternating signs (-1)^(m-1).

Panel (a): Semilog comparison of |U_m| (exponential decay) vs |delta V_m^(KL)| (algebraic decay),
showing the inevitable crossover at m_c.
Panel (b): Net effective BCS coupling V_m(0) = U_m + delta V_m^(KL) for m >= 2, showing repulsion
at low angular momentum turning into guaranteed attraction (V_m < 0) at high even m >= m_c.
"""

from pathlib import Path
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

mpl.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10,
    "axes.labelsize": 10.5,
    "axes.titlesize": 11,
    "xtick.labelsize": 9.2,
    "ytick.labelsize": 9.2,
    "legend.fontsize": 8.6,
})


def lindhard_3d(x):
    """Dimensionless 3D static Lindhard function F_L(x), x = q / (2 k_F) in [0, 1]."""
    x_safe = np.clip(x, 1e-12, 1.0 - 1e-12)
    return 0.5 + (1.0 - x_safe**2) / (4.0 * x_safe) * np.log((1.0 + x_safe) / (1.0 - x_safe))


def main():
    N = 65536
    theta = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)

    # Smooth finite-range bare repulsion
    alpha = 1.2
    U_theta = 1.0 / (1.0 + alpha * (1.0 - np.cos(theta)))
    U_m = np.fft.rfft(U_theta).real / N

    # Exact Lindhard bubble at q = 2 k_F |sin(theta/2)| (non-analytic at theta = pi)
    Pi_theta = lindhard_3d(np.abs(np.sin(0.5 * theta)))
    Pi_m = np.fft.rfft(Pi_theta).real / N

    g = 0.55  # Dimensionless second-order weight U^2 * rho_F
    dV_kl = g * Pi_m
    V_net = U_m + dV_kl

    m_vals = np.arange(1, 15)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.1))

    # ===== Panel (a): Exponential vs Algebraic Decay (Semilog) =====
    ax1.semilogy(m_vals, np.abs(U_m[m_vals]), "o-", color=NAVY, lw=1.9, ms=5.2,
                 label=r"Bare repulsion $|U_m|$ (exponential)", zorder=4)
    ax1.semilogy(m_vals, np.abs(dV_kl[m_vals]), "s--", color=BURGUNDY, lw=1.9, ms=5.2,
                 label=r"Screening $|g\,\Pi_m|$ (algebraic $\sim m^{-3}$)", zorder=4)

    # Highlight crossover region
    ax1.axvspan(6.4, 14.5, color=OCHRE, alpha=0.12, zorder=1)
    ax1.axvline(6.4, color=OCHRE, lw=1.1, ls=":", zorder=2)
    ax1.annotate(r"Crossover $m_c$" + "\n" + r"$|g\,\Pi_m| > |U_m|$",
                 xy=(6.4, 2.3e-4), xytext=(8.2, 2.2e-2),
                 fontsize=8.8, color="#333333",
                 arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.1),
                 bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=OCHRE, alpha=0.92),
                 zorder=5)

    ax1.set_xlim(0.6, 14.4)
    ax1.set_ylim(1e-8, 0.5)
    ax1.set_xticks(np.arange(2, 15, 2))
    ax1.set_xlabel(r"Angular momentum harmonic $m$")
    ax1.set_ylabel(r"Harmonic magnitude (log scale)")
    ax1.set_title(r"(a) Exponential ($U_m$) vs. Algebraic ($\Pi_m$) Decay", color=NAVY, pad=8)
    ax1.grid(True, which="major", color=SLATE, alpha=0.20, lw=0.6)
    ax1.legend(loc="lower left", frameon=True, framealpha=0.94, edgecolor="#CCCCCC")

    # ===== Panel (b): Signed Effective Coupling V_m(0) = U_m + g*Pi_m =====
    m_b = np.arange(6, 15)
    v_b = V_net[m_b] * 1e4  # scale by 10^4 for clean y-axis ticks

    ax2.axhline(0.0, color=SLATE, lw=1.0, zorder=2)
    ax2.axhspan(-2.1, 0.0, color=BURGUNDY, alpha=0.08, zorder=1)

    colors = [NAVY if val >= 0 else BURGUNDY for val in v_b]
    ax2.bar(m_b, v_b, width=0.58, color=colors, edgecolor="#222222", linewidth=0.6, alpha=0.88, zorder=3)

    # Legend proxy patches
    from matplotlib.patches import Patch
    handles = [
        Patch(facecolor=NAVY, edgecolor="#222222", alpha=0.88, label=r"$V_m(0) > 0$ (repulsive, flows to $0$)"),
        Patch(facecolor=BURGUNDY, edgecolor="#222222", alpha=0.88, label=r"$V_m(0) < 0$ (attractive $\to$ BCS)"),
    ]
    ax2.legend(handles=handles, loc="upper right", frameon=True, framealpha=0.94, edgecolor="#CCCCCC")

    ax2.annotate(r"Inevitable attraction" + "\n" + r"at high $m$ ($V_8, V_{10}, \dots < 0$)",
                 xy=(8.0, v_b[m_b == 8][0]), xytext=(9.55, -1.32),
                 fontsize=8.5, color=BURGUNDY, ha="left", va="center",
                 arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.1),
                 bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=BURGUNDY, alpha=0.94),
                 zorder=5)

    ax2.set_xlim(5.3, 14.7)
    ax2.set_ylim(-2.05, 4.15)
    ax2.set_xticks(m_b)
    ax2.set_xlabel(r"Angular momentum harmonic $m$")
    ax2.set_ylabel(r"Net coupling $V_m(0) = U_m + g\,\Pi_m\; (\times 10^{-4})$")
    ax2.set_title(r"(b) Sign Reversal into Attractive BCS Channels ($m \geq m_c$)", color=NAVY, pad=8)
    ax2.grid(True, axis="y", color=SLATE, alpha=0.20, lw=0.6)

    fig.align_xlabels()
    fig.tight_layout(w_pad=1.8)
    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
