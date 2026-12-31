"""Exact numerical solution of the self-dual GL domain-wall equations at kappa = 1/sqrt(2)."""
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main():
    def rhs(eta, y):
        f, a = y
        return [-0.5 * a * f, 1.0 - f**2]

    sol = solve_ivp(
        rhs,
        [10.0, -8.0],
        [1.0 - 2e-4, -4e-4],
        dense_output=True,
        rtol=1e-12,
        atol=1e-14,
    )
    eta_raw = np.linspace(-6.0, 9.0, 1500)
    f_raw, a_raw = sol.sol(eta_raw)

    idx_mid = np.argmin(np.abs(f_raw**2 - 0.5))
    eta0 = eta_raw[idx_mid]

    eta = np.linspace(-5.5, 5.5, 1000)
    f, a = sol.sol(eta + eta0)
    b = 1.0 - f**2

    fig, ax = plt.subplots(figsize=(6.0, 3.35))

    ax.axvspan(-5.5, 0.0, color=BURGUNDY, alpha=0.045, zorder=0)
    ax.axvspan(0.0, 5.5, color=NAVY, alpha=0.045, zorder=0)
    ax.axvline(0.0, color=SLATE, ls=":", lw=1.0, zorder=1)

    ax.plot(eta, f, color=NAVY, lw=2.2, label=heb(r"פרמטר סדר $f(\eta) = \psi/\sqrt{\rho_0}$"))
    ax.plot(eta, f**2, color=OCHRE, lw=1.8, ls="--", label=heb(r"צפיפות עיבוי $f^2(\eta) = |\psi|^2/\rho_0$"))
    ax.plot(eta, b, color=BURGUNDY, lw=2.2, label=heb(r"שדה מגנטי $b(\eta) = a'(\eta) = B/H_c$"))

    ax.scatter([0.0], [0.5], color="black", s=26, zorder=5)
    ax.annotate(
        r"$b(0) = f^2(0) = 1/2$",
        xy=(0.0, 0.5),
        xytext=(1.15, 0.36),
        fontsize=9.2,
        color="black",
        arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=0.95, shrinkB=6),
    )

    ax.text(-5.25, 0.30, heb("אזור נורמלי"), fontsize=8.8, color=BURGUNDY, ha="left", va="center", weight="bold")
    ax.text(-5.25, 0.19, r"$(b \to 1,\; f \to 0)$", fontsize=8.5, color=BURGUNDY, ha="left", va="center")
    ax.text(5.25, 0.30, heb("אזור על-מוליך"), fontsize=8.8, color=NAVY, ha="right", va="center", weight="bold")
    ax.text(5.25, 0.19, r"$(b \to 0,\; f \to 1)$", fontsize=8.5, color=NAVY, ha="right", va="center")

    ax.set_xlim(-5.5, 5.5)
    ax.set_ylim(-0.04, 1.36)
    ax.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xlabel(heb(r"קואורדינטה חסרת ממדים $\eta = x/\lambda$"))
    ax.set_ylabel(heb("שדות מנורמלים"))
    ax.set_title(heb(r"פרופיל קיר התחום המדויק בנקודת הגבול $\kappa = 1/\sqrt{2}$"), fontsize=10.4)
    ax.grid(True, alpha=0.24, ls="--", lw=0.6)
    ax.legend(loc="upper center", ncol=2, frameon=True, framealpha=0.94, fontsize=8.3, columnspacing=1.0)

    out = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
