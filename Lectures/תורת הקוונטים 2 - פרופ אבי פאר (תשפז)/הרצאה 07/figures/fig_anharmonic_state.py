from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from math import factorial
from numpy.polynomial.hermite import hermval
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def ho_psi(n: int, x: np.ndarray) -> np.ndarray:
    """Normalized 1D harmonic oscillator eigenfunction in natural units (hbar=m=omega=1)."""
    c = np.zeros(n + 1)
    c[n] = 1.0
    norm = 1.0 / np.sqrt((2.0 ** n) * factorial(n) * np.sqrt(np.pi))
    return norm * np.exp(-0.5 * x ** 2) * hermval(x, c)


fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.35, 3.45), gridspec_kw={"width_ratios": [1.22, 1.0]})

# ------------------------------------------------------------------
# Panel (a): Ground state distortion under V = lambda * x^3 (lambda > 0)
# ------------------------------------------------------------------
lam = 0.08  # dimensionless perturbation strength in units hbar=m=omega=1
x = np.linspace(-3.1, 2.8, 500)

# Unperturbed and first-order perturbed ground state:
# |psi_0> = |0> - lam * 2^(-3/2) * (3 |1> + (sqrt(6)/3) |3>)
pref = lam * (2.0 ** -1.5)
phi0 = ho_psi(0, x)
phi1 = ho_psi(1, x)
phi3 = ho_psi(3, x)
psi0_unnorm = phi0 - pref * (3.0 * phi1 + (np.sqrt(6.0) / 3.0) * phi3)
norm_sq = 1.0 + (pref ** 2) * (9.0 + 6.0 / 9.0)
psi0 = psi0_unnorm / np.sqrt(norm_sq)

# Rescaled potentials for visual comparison alongside probability densities
V0_scaled = 0.14 * (0.5 * x ** 2)
V_scaled = 0.14 * (0.5 * x ** 2 + lam * x ** 3)

ax1.axvline(0.0, color=SLATE, linestyle=":", linewidth=0.9, zorder=1)
ax1.plot(x, V0_scaled, color=SLATE, linestyle="--", linewidth=1.2, label=heb("פוטנציאל $V_0(x)$"), zorder=2)
ax1.plot(x, V_scaled, color=OCHRE, linewidth=1.5, label=heb("$V_0(x) + \\lambda x^3$"), zorder=3)

ax1.plot(x, phi0 ** 2, color=BURGUNDY, linestyle="--", linewidth=1.55, label=heb("$|\\phi_0(x)|^2$ (סדר אפס)"), zorder=4)
ax1.plot(x, psi0 ** 2, color=NAVY, linewidth=2.0, label=heb("$|\\psi_0(x)|^2$ (סדר ראשון)"), zorder=5)
ax1.fill_between(x, phi0 ** 2, psi0 ** 2, where=(psi0 ** 2 > phi0 ** 2), color=NAVY, alpha=0.14, zorder=2)

# Mark shifted expectation value <x> = -3/2 * lam
x_mean = -1.5 * lam
ax1.annotate(
    heb("$\\langle x \\rangle < 0$"),
    xy=(x_mean - 0.10, 0.565),
    xytext=(-1.85, 0.67),
    ha="center",
    va="center",
    fontsize=9.5,
    color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=6),
)

ax1.set_xlim(-3.0, 2.7)
ax1.set_ylim(0.0, 0.90)
ax1.set_xlabel(heb("קואורדינטה חסרת ממדים $x / x_0$"))
ax1.set_ylabel(heb("צפיפות הסתברות ופוטנציאל"))
ax1.set_title(heb("(a) עיוות מצב היסוד ($\\lambda > 0$)"), pad=8)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.grid(True, alpha=0.22, linestyle=":", color=SLATE)
ax1.legend(loc="upper right", frameon=True, framealpha=0.95, edgecolor=SLATE, fontsize=7.8, labelspacing=0.28)

# ------------------------------------------------------------------
# Panel (b): First-order mixing coefficients c_j^(1) for n = 3
# ------------------------------------------------------------------
n_ref = 3
j_vals = np.arange(0, 7)
# Normalized coefficients c_j^(1) / [ (lam / hbar*omega) * (hbar/(2m*omega))^(3/2) ]
coeffs = np.zeros_like(j_vals, dtype=float)
coeffs[n_ref - 3] = np.sqrt(n_ref * (n_ref - 1) * (n_ref - 2)) / 3.0
coeffs[n_ref - 1] = 3.0 * (n_ref ** 1.5)
coeffs[n_ref + 1] = -3.0 * ((n_ref + 1) ** 1.5)
coeffs[n_ref + 3] = -np.sqrt((n_ref + 1) * (n_ref + 2) * (n_ref + 3)) / 3.0

colors = [NAVY if c > 0 else (BURGUNDY if c < 0 else SLATE) for c in coeffs]
bars = ax2.bar(j_vals, coeffs, width=0.58, color=colors, edgecolor="none", zorder=3)
ax2.axhline(0.0, color=SLATE, linewidth=1.0, zorder=2)

# Label the four active channels symbolically
chan_labels = {
    0: r"$n-3$",
    2: r"$n-1$",
    4: r"$n+1$",
    6: r"$n+3$",
}
for j, lbl in chan_labels.items():
    val = coeffs[j]
    dy = 1.6 if val > 0 else -2.2
    va = "bottom" if val > 0 else "top"
    col = NAVY if val > 0 else BURGUNDY
    ax2.text(j, val + dy, lbl, ha="center", va=va, fontsize=8.6, color=col)

# Mark j = n = 3 zero bar cleanly
ax2.text(n_ref, 1.4, r"$j=n$", ha="center", va="bottom", fontsize=8.5, color=SLATE)

ax2.set_xticks(j_vals)
ax2.set_xticklabels([f"${j}$" for j in j_vals])
ax2.set_ylim(-30.5, 22.0)
ax2.set_xlabel(heb("אינדקס המצב $|j\\rangle$ (עבור $n=3$)"))
ax2.set_ylabel(heb("מקדם ערבוב מנורמל $\\tilde{c}_j^{(1)}$"))
ax2.set_title(heb("(b) ערוצי הערבוב ב-$|\\phi_n^{(1)}\\rangle$"), pad=8)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.grid(True, axis="y", alpha=0.22, linestyle=":", color=SLATE)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
