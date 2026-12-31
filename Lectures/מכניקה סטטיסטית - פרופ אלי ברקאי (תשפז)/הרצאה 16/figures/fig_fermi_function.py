"""Generate computed Fermi-Dirac function f(eps) and thermal window -df/deps."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import quad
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


def solve_mu_3d(tau: float) -> float:
    """Exact chemical potential mu/E_F for a 3D ideal Fermi gas at tau = k_B T / E_F."""
    if tau <= 1e-6:
        return 1.0

    def residual(mu: float) -> float:
        def integrand(x: float) -> float:
            arg = (x - mu) / tau
            if arg > 500.0:
                return 0.0
            if arg < -500.0:
                return np.sqrt(x)
            return np.sqrt(x) / (np.exp(arg) + 1.0)

        upper = max(1.0, mu) + 40.0 * tau
        val, _ = quad(integrand, 0.0, upper, limit=200)
        return val - 2.0 / 3.0

    return brentq(residual, -2.0, 1.05)


def fermi_dirac(x: np.ndarray, mu: float, tau: float) -> np.ndarray:
    if tau == 0.0:
        return np.where(x < mu, 1.0, np.where(x > mu, 0.0, 0.5))
    arg = np.clip((x - mu) / tau, -500.0, 500.0)
    return 1.0 / (np.exp(arg) + 1.0)


def neg_df_deps(x: np.ndarray, mu: float, tau: float) -> np.ndarray:
    arg = np.clip(0.5 * (x - mu) / tau, -250.0, 250.0)
    return 1.0 / (4.0 * tau * np.cosh(arg) ** 2)


def main() -> None:
    x = np.linspace(0.0, 2.0, 1200)

    tau_cu = 300.0 / 81748.0  # Copper at 300 K (~0.00367)
    tau_mid = 0.05
    tau_high = 0.15

    mu_cu = solve_mu_3d(tau_cu)
    mu_mid = solve_mu_3d(tau_mid)
    mu_high = solve_mu_3d(tau_high)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), gridspec_kw={"wspace": 0.28})

    # --- Panel A: Fermi-Dirac function f(eps) ---
    # Shade thermal smearing band for tau_mid around E_F
    ax1.axvspan(1.0 - 2.0 * tau_mid, 1.0 + 2.0 * tau_mid, color=OCHRE, alpha=0.14, zorder=1)

    # T = 0 exact step
    ax1.plot([0.0, 1.0, 1.0, 2.0], [1.0, 1.0, 0.0, 0.0], color=NAVY, linewidth=2.1, label=r"$T = 0$ (step at $\mu_0^F = E_F$)", zorder=4)
    ax1.plot(x, fermi_dirac(x, mu_cu, tau_cu), color=SLATE, linewidth=1.5, linestyle=":", label=r"Cu at $300\,\mathrm{K}$ ($k_B T/E_F \approx 0.0037$)", zorder=5)
    ax1.plot(x, fermi_dirac(x, mu_mid, tau_mid), color=OCHRE, linewidth=1.9, label=r"$k_B T / E_F = 0.05$", zorder=3)
    ax1.plot(x, fermi_dirac(x, mu_high, tau_high), color=BURGUNDY, linewidth=1.8, linestyle="--", label=r"$k_B T / E_F = 0.15$", zorder=2)

    # Annotate Pauli-blocked interior and thermal window
    ax1.annotate(
        r"Pauli-blocked sea",
        xy=(0.35, 0.99),
        xytext=(0.40, 0.62),
        fontsize=8.8,
        color=NAVY,
        ha="center",
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9),
    )
    ax1.annotate(
        "",
        xy=(1.0 - 2.0 * tau_mid, 0.14),
        xytext=(1.0 + 2.0 * tau_mid, 0.14),
        arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.1),
    )
    ax1.text(1.14, 0.14, r"$\sim 4 k_B T$", color=OCHRE, fontsize=8.8, ha="left", va="center",
             bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.92))

    ax1.set_xlim(0.0, 2.0)
    ax1.set_ylim(-0.04, 1.09)
    ax1.set_xlabel(r"$\varepsilon / E_F$")
    ax1.set_ylabel(r"$f(\varepsilon)$")
    ax1.set_title("(a) Fermi\u2013Dirac Occupation Function")
    ax1.grid(True, linestyle="--", alpha=0.25, color=SLATE)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.95, edgecolor="#D0D7DE")

    # --- Panel B: Thermal excitation profile -df/deps ---
    ax2.plot(x, neg_df_deps(x, mu_mid, tau_mid), color=OCHRE, linewidth=2.0, label=r"$k_B T / E_F = 0.05$")
    ax2.fill_between(x, 0.0, neg_df_deps(x, mu_mid, tau_mid), color=OCHRE, alpha=0.16)
    ax2.plot(x, neg_df_deps(x, mu_high, tau_high), color=BURGUNDY, linewidth=1.9, linestyle="--", label=r"$k_B T / E_F = 0.15$")
    ax2.axvline(1.0, color=NAVY, linestyle=":", linewidth=1.1, label=r"$T \to 0$: $\delta(\varepsilon - E_F)$")

    # Show FWHM arrow on tau_mid peak
    fwhm_mid = 4.0 * np.arccosh(np.sqrt(2.0)) * tau_mid
    peak_mid = 1.0 / (4.0 * tau_mid)
    ax2.annotate(
        "",
        xy=(mu_mid - 0.5 * fwhm_mid, 0.5 * peak_mid),
        xytext=(mu_mid + 0.5 * fwhm_mid, 0.5 * peak_mid),
        arrowprops=dict(arrowstyle="<->", color=NAVY, lw=1.1),
    )
    ax2.text(
        mu_mid + 0.5 * fwhm_mid + 0.06,
        0.5 * peak_mid,
        r"$\mathrm{FWHM} \approx 3.53\, k_B T$",
        color=NAVY,
        fontsize=8.6,
        va="center",
        ha="left",
    )

    ax2.set_xlim(0.0, 2.0)
    ax2.set_ylim(0.0, 5.6)
    ax2.set_xlabel(r"$\varepsilon / E_F$")
    ax2.set_ylabel(r"$-E_F \, \partial f / \partial \varepsilon$")
    ax2.set_title(r"(b) Active Thermal Excitation Window")
    ax2.grid(True, linestyle="--", alpha=0.25, color=SLATE)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.95, edgecolor="#D0D7DE")

    fig.align_xlabels()
    fig.align_ylabels()

    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"Saved {out_path} (mu_cu={mu_cu:.6f}, mu_mid={mu_mid:.6f}, mu_high={mu_high:.6f})")


if __name__ == "__main__":
    main()
