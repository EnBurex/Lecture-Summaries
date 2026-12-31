from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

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
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.85))
fig.subplots_adjust(wspace=0.28)

x_f = np.linspace(-4.0, 4.0, 600)
x_b = np.linspace(0.06, 4.0, 500)
x_mb = np.linspace(0.06, 4.0, 400)

# Left panel: beta * f_zeta(eps) = zeta * ln(1 - zeta * exp(-x))
f_fermi = -np.logaddexp(0.0, -x_f)
f_bose = np.log(1.0 - np.exp(-x_b))
f_mb = -np.exp(-x_mb)
f_zero_T = np.minimum(x_f, 0.0)

ax1.axhline(0.0, color=SLATE, lw=0.7, alpha=0.55)
ax1.axvline(0.0, color=SLATE, lw=0.7, ls="--", alpha=0.55)
ax1.plot(x_f, f_zero_T, color=SLATE, lw=1.2, ls="--", label=r"$T \to 0$ Fermi asymptote $\beta\varepsilon\,\Theta(-\varepsilon)$")
ax1.plot(x_f, f_fermi, color=BURGUNDY, lw=2.1, label=r"Fermions ($\zeta = -1$): $-\ln(1 + e^{-\beta\varepsilon})$")
ax1.plot(x_b, f_bose, color=NAVY, lw=2.1, label=r"Bosons ($\zeta = +1$): $+\ln(1 - e^{-\beta\varepsilon})$")
ax1.plot(x_mb, f_mb, color=OCHRE, lw=1.5, ls=":", label=r"Classical limit: $-e^{-\beta\varepsilon}$")

ax1.set_xlim(-4.0, 4.0)
ax1.set_ylim(-4.3, 0.45)
ax1.set_xlabel(r"$\beta\varepsilon_{\vec{k}} = (\epsilon_{\vec{k}} - \mu)/T$")
ax1.set_ylabel(r"$\beta f_\zeta(\varepsilon_{\vec{k}})$")
ax1.set_title(r"Free-energy contribution per mode")
ax1.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax1.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#D0D7DE", framealpha=0.95)

# Right panel: occupation number n_zeta(eps) = 1 / (exp(x) - zeta)
x_b_occ = np.linspace(0.24, 4.0, 500)
n_fermi = 1.0 / (np.exp(x_f) + 1.0)
n_bose = 1.0 / (np.exp(x_b_occ) - 1.0)
n_mb = np.exp(-x_b_occ)

ax2.axhline(1.0, color=SLATE, lw=0.8, ls="--", alpha=0.65)
ax2.axvline(0.0, color=SLATE, lw=0.7, ls="--", alpha=0.55)
ax2.plot(x_f, n_fermi, color=BURGUNDY, lw=2.1, label=r"Fermi–Dirac $n_{-1}(\varepsilon)$")
ax2.plot(x_b_occ, n_bose, color=NAVY, lw=2.1, label=r"Bose–Einstein $n_{+1}(\varepsilon)$")
ax2.plot(x_b_occ, n_mb, color=OCHRE, lw=1.5, ls=":", label=r"Maxwell–Boltzmann $e^{-\beta\varepsilon}$")

ax2.annotate(
    r"Pauli ceiling ($n_F \leq 1$)",
    xy=(-2.4, 1.0), xytext=(-3.65, 1.55),
    fontsize=8.5, color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9),
)
ax2.annotate(
    r"BEC divergence ($\varepsilon \to 0^+$)",
    xy=(0.36, 2.35), xytext=(-3.65, 2.40),
    fontsize=8.5, color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9),
)

ax2.set_xlim(-4.0, 4.0)
ax2.set_ylim(-0.08, 4.0)
ax2.set_xlabel(r"$\beta\varepsilon_{\vec{k}} = (\epsilon_{\vec{k}} - \mu)/T$")
ax2.set_ylabel(r"$n_\zeta(\varepsilon_{\vec{k}})$")
ax2.set_title(r"Thermal occupation distributions")
ax2.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax2.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#D0D7DE", framealpha=0.95)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
