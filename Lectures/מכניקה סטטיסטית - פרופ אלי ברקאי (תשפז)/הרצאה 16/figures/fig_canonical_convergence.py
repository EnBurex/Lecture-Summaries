"""Generate comparison of quantum statistics and canonical-to-FD convergence."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import brentq

# Unified Academic Color Palette
NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10,
    "axes.labelsize": 10.5,
    "axes.titlesize": 10.5,
    "legend.fontsize": 8.8,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
})


def exact_canonical_fermion_occ(eps: np.ndarray, N: int, beta: float) -> np.ndarray:
    """Exact canonical <n_s> via dynamic programming on elementary symmetric polynomials."""
    M = len(eps)
    w = np.exp(-beta * eps)

    # Full Z_k for k = 0..N
    dp = np.zeros(N + 1, dtype=np.longdouble)
    dp[0] = 1.0
    for wi in w:
        dp[1:] = dp[1:] + wi * dp[:-1]

    # Exact occupation via Z_N^(s) and Z_{N-1}^(s)
    # Using polynomial division by (1 + w_s z):
    # Z_k^(s) = Z_k - w_s Z_{k-1}^(s)
    n_occ = np.zeros(M, dtype=float)
    Z_N = dp[N]
    for s in range(M):
        ws = w[s]
        # Compute Z_k^(s) cleanly by omitting s directly (O(M*N), exact & stable)
        dp_s = np.zeros(N + 1, dtype=np.longdouble)
        dp_s[0] = 1.0
        for j in range(M):
            if j == s:
                continue
            wj = w[j]
            dp_s[1:] = dp_s[1:] + wj * dp_s[:-1]
        n_occ[s] = float(ws * dp_s[N - 1] / Z_N)
    return n_occ


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), gridspec_kw={"wspace": 0.28})

    # --- Panel A: Exact canonical vs Fermi-Dirac convergence ---
    # Uniform spectrum eps_i = i * delta, keep fixed ratio beta*delta*N = 6
    # Compare N = 3 (M = 9) vs N = 25 (M = 75) on rescaled axis (eps - mu_FD) * beta
    for N, color, marker, label in [
        (3, BURGUNDY, "o", r"Exact canonical ($N=3$)"),
        (20, OCHRE, "s", r"Exact canonical ($N=20$)"),
    ]:
        M = 3 * N
        # Choose spacing so chemical potential is nicely centered and k_B T spans several levels
        eps = np.linspace(0.0, 12.0, M)
        beta = 1.0
        mu_fd = brentq(lambda mu: np.sum(1.0 / (np.exp(beta * (eps - mu)) + 1.0)) - N, -10.0, 20.0)
        n_exact = exact_canonical_fermion_occ(eps, N, beta)
        x_vals = beta * (eps - mu_fd)
        # Subsample N=20 slightly for crisp markers
        step = 1 if N == 3 else 3
        ax1.plot(
            x_vals[::step],
            n_exact[::step],
            linestyle="none",
            marker=marker,
            markersize=5.2 if N == 3 else 4.2,
            markerfacecolor="white" if N == 3 else color,
            markeredgecolor=color,
            markeredgewidth=1.2,
            label=label,
            zorder=4 if N == 3 else 3,
        )

    x_grid = np.linspace(-6.0, 6.0, 400)
    f_fd = 1.0 / (np.exp(x_grid) + 1.0)
    ax1.plot(x_grid, f_fd, color=NAVY, linewidth=2.0, label="Fermi\u2013Dirac ($N \\to \\infty$)", zorder=2)

    ax1.axvline(0.0, color=SLATE, linestyle=":", linewidth=0.9, zorder=1)
    ax1.axhline(0.5, color=SLATE, linestyle=":", linewidth=0.9, zorder=1)
    ax1.set_xlim(-5.5, 5.5)
    ax1.set_ylim(-0.04, 1.08)
    ax1.set_xlabel(r"$\beta(\varepsilon_s - \mu)$")
    ax1.set_ylabel(r"$\bar{n}_s$")
    ax1.set_title("(a) Canonical Ensemble $\\to$ Fermi\u2013Dirac Limit")
    ax1.grid(True, linestyle="--", alpha=0.25, color=SLATE)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.95, edgecolor="#D0D7DE")

    # --- Panel B: Fermions vs Photons vs Classical Boltzmann ---
    u = np.linspace(0.15, 5.0, 400)  # u = beta * eps_s
    n_photon = 1.0 / (np.exp(u) - 1.0)
    n_fermi_mu0 = 1.0 / (np.exp(u) + 1.0)
    n_fermi_mu2 = 1.0 / (np.exp(u - 2.0) + 1.0)
    n_boltz = np.exp(-u)

    ax2.plot(u, n_photon, color=BURGUNDY, linewidth=2.0, label=r"Photons: $(e^{\beta\varepsilon_s} - 1)^{-1}$")
    ax2.plot(u, n_boltz, color=SLATE, linewidth=1.6, linestyle="--", label=r"Classical: $e^{-\beta\varepsilon_s}$")
    ax2.plot(u, n_fermi_mu2, color=NAVY, linewidth=2.0, label=r"Fermions ($\beta\mu = 2$): $(e^{\beta(\varepsilon_s-\mu)} + 1)^{-1}$")
    ax2.plot(u, n_fermi_mu0, color=OCHRE, linewidth=1.7, linestyle="-.", label=r"Fermions ($\mu = 0$): $(e^{\beta\varepsilon_s} + 1)^{-1}$")

    ax2.axhline(1.0, color=NAVY, linestyle=":", linewidth=0.95, alpha=0.75)
    ax2.text(3.75, 1.09, r"Pauli bound $\bar{n}_s = 1$", color=NAVY, fontsize=8.5, ha="center",
             bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.9))

    ax2.set_xlim(0.0, 5.0)
    ax2.set_ylim(0.0, 3.2)
    ax2.set_xlabel(r"$\beta \varepsilon_s$")
    ax2.set_ylabel(r"$\bar{n}_s$")
    ax2.set_title(r"(b) Fermions ($+1$) vs. Photons ($-1$)")
    ax2.grid(True, linestyle="--", alpha=0.25, color=SLATE)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.95, edgecolor="#D0D7DE")

    fig.align_xlabels()
    fig.align_ylabels()

    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
