from pathlib import Path
import numpy as np
from scipy import integrate, special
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
    "legend.fontsize": 8.6,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
})

def S_area(D: int) -> float:
    return 2.0 * np.pi ** (D / 2.0) / special.gamma(D / 2.0)

def tadpole_integrand(q, D: int, m: float = 1.0):
    return (S_area(D) / (2.0 * np.pi) ** D) * (q ** (D - 1)) / (q ** 2 + m ** 2)

def tadpole_integral(lam: float, D: int, m: float = 1.0) -> float:
    val, _ = integrate.quad(lambda q: tadpole_integrand(q, D, m), 0.0, lam, epsabs=1e-11, epsrel=1e-10)
    return val

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.85))
fig.subplots_adjust(wspace=0.28)

styles = {
    1: (NAVY, "-", r"$D = 1$: UV finite ($\to 1/(2m)$)"),
    2: (OCHRE, "-", r"$D = 2$: $\sim \frac{1}{2\pi}\ln(\Lambda/m)$"),
    3: (BURGUNDY, "-", r"$D = 3$: $\sim \Lambda/(2\pi^2)$"),
    4: (SLATE, "--", r"$D = 4$: $\sim \Lambda^2/(16\pi^2)$"),
}

# Left panel: radial integrand g_D(q) vs q/m
q_vals = np.linspace(0.01, 10.0, 500)
for D, (col, ls, _) in styles.items():
    lbl = {
        1: r"$D = 1$ ($\propto q^0 / (q^2 + m^2)$)",
        2: r"$D = 2$ ($\propto q^1 / (q^2 + m^2)$)",
        3: r"$D = 3$ ($\propto q^2 / (q^2 + m^2)$)",
        4: r"$D = 4$ ($\propto q^3 / (q^2 + m^2)$)",
    }[D]
    ax1.plot(q_vals, tadpole_integrand(q_vals, D, m=1.0), color=col, ls=ls, lw=2.0, label=lbl)

ax1.set_xlim(0.0, 10.0)
ax1.set_ylim(0.0, 0.36)
ax1.set_xlabel(r"Euclidean momentum $q / m$")
ax1.set_ylabel(r"Radial integrand $[S_{D-1}/(2\pi)^D]\,q^{D-1}/(q^2 + m^2)$")
ax1.set_title(r"One-loop tadpole integrand ($m = 1$)")
ax1.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax1.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#D0D7DE", framealpha=0.95)

# Right panel: cutoff-regulated integral I_D(Lambda) vs Lambda/m (log-log)
lams = np.geomspace(0.5, 500.0, 90)
for D, (col, ls, lbl) in styles.items():
    vals = np.array([tadpole_integral(L, D, m=1.0) for L in lams])
    ax2.loglog(lams, vals, color=col, ls=ls, lw=2.0, label=lbl)

ax2.axhline(0.5, color=NAVY, lw=0.8, ls=":", alpha=0.65)
ax2.set_xlim(0.5, 500.0)
ax2.set_ylim(3e-3, 3e3)
ax2.set_xlabel(r"UV cutoff $\Lambda / m$")
ax2.set_ylabel(r"Regulated one-loop integral $I_D(\Lambda;\, m=1)$")
ax2.set_title(r"UV scaling of the one-loop integral")
ax2.grid(True, which="both", color=SLATE, alpha=0.16, lw=0.55)
ax2.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#D0D7DE", framealpha=0.95)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
