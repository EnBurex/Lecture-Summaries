#!/usr/bin/env python3
"""
Figure 2: Finite-size discrete Lehmann poles merging into a continuous branch cut
in the thermodynamic limit.
Compares chi(omega + i*eta) = sum_k w_k / (E_k - omega - i*eta) for N=8 discrete levels
versus the thermodynamic continuum limit chi_cont(z) = int_a^b [rho(E)/(E - z)] dE
on a band [E_min, E_max] = [1, 3] with semi-elliptic spectral weight.
"""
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
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
})

# Band [a, b] = [1.0, 3.0], center c = 2.0, half-width R = 1.0
a, b = 1.0, 3.0
c, R = 2.0, 1.0
w = np.linspace(0.0, 4.2, 1200)

# Exact continuum response for semi-elliptic spectral weight
# rho(E) = (2 / (pi R^2)) * sqrt(R^2 - (E - c)^2) on [a, b], normalized int rho(E) dE = 1
# Exact Hilbert transform: int_a^b rho(E)/(E - z) dE = (2 / R^2) * [ (c - z) - sqrt((c - z)^2 - R^2) ]
# Choosing branch with Im chi(w + i0+) = +pi * rho(w) > 0 for w in (a, b):
def chi_continuum(w_arr, eps=1e-4):
    z = w_arr + 1j * eps
    zeta = z - c
    # Branch of sqrt(zeta^2 - R^2) that behaves like +zeta for |zeta| -> inf
    sq = np.sqrt(zeta - R) * np.sqrt(zeta + R)
    return (2.0 / R**2) * (sq - zeta)

chi_c = chi_continuum(w, eps=1e-4)

# Verify Im chi_c(w) == pi * rho(w) on the band!
mask = (w > a + 0.02) & (w < b - 0.02)
rho_exact = (2.0 / (np.pi * R**2)) * np.sqrt(np.maximum(0.0, R**2 - (w[mask] - c)**2))
err_im = np.max(np.abs(np.imag(chi_c[mask]) - np.pi * rho_exact))
print(f"[fig_spectral_continuum] Max Im(chi) vs pi*rho error: {err_im:.3e}")
assert err_im < 1e-2

# Discrete N=8 finite-size approximation with broadening eta = 0.07
N_disc = 8
edges = np.linspace(a, b, N_disc + 1)
E_k = 0.5 * (edges[:-1] + edges[1:])
dE = edges[1] - edges[0]
w_k = (2.0 / (np.pi * R**2)) * np.sqrt(np.maximum(0.0, R**2 - (E_k - c)**2)) * dE
w_k /= np.sum(w_k)

eta = 0.065
chi_disc = np.zeros_like(w, dtype=complex)
for Ek, wk in zip(E_k, w_k):
    chi_disc += wk / (Ek - w - 1j * eta)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.55), constrained_layout=True)

# Panel (a): Imaginary part chi''(omega) — discrete spikes vs smooth continuum
ax1.axvspan(a, b, color=OCHRE, alpha=0.10, label=r"Continuum band $[E_{\min}, E_{\max}]$")
ax1.plot(w, np.imag(chi_disc), color=SLATE, lw=1.35, ls="--",
         label=r"Finite system ($N=8$, $\varepsilon=0.065$)")
ax1.plot(w, np.imag(chi_c), color=BURGUNDY, lw=2.1,
         label=r"Thermodynamic limit ($\operatorname{Im}\chi^R$)")
ax1.scatter(E_k, np.zeros_like(E_k), marker="x", s=26, color=NAVY, lw=1.1, zorder=6,
            label=r"Discrete excitation energies $E_m - E_0$")
ax1.set_title(r"(a) Spectral Weight $\chi''(\omega)$: Poles $\to$ Branch Cut", fontsize=10.3, color=BURGUNDY, pad=6)
ax1.set_xlabel(r"$\omega$", fontsize=10.5)
ax1.set_ylabel(r"$\chi''(\omega) = \operatorname{Im}\chi^R(\omega)$", fontsize=10.5)
ax1.set_xlim(0.0, 4.2)
ax1.set_ylim(-0.18, 3.75)
ax1.grid(True, color=SLATE, alpha=0.16, lw=0.6)
ax1.legend(loc="upper right", fontsize=7.6, frameon=True, facecolor="white", framealpha=0.93, edgecolor=SLATE)

# Panel (b): Real part chi'(omega) — sign flips across discrete poles vs smooth continuum
ax2.axhline(0, color=SLATE, lw=0.7, ls="--", alpha=0.7)
ax2.axvspan(a, b, color=OCHRE, alpha=0.10)
ax2.plot(w, np.real(chi_disc), color=SLATE, lw=1.25, ls="--",
         label=r"Finite system ($N=8$, $\varepsilon=0.065$)")
ax2.plot(w, np.real(chi_c), color=NAVY, lw=2.1,
         label=r"Thermodynamic limit ($\operatorname{Re}\chi^R$)")
ax2.set_title(r"(b) Reactive Part $\chi'(\omega)$ Across the Band", fontsize=10.3, color=NAVY, pad=6)
ax2.set_xlabel(r"$\omega$", fontsize=10.5)
ax2.set_ylabel(r"$\chi'(\omega) = \operatorname{Re}\chi^R(\omega)$", fontsize=10.5)
ax2.set_xlim(0.0, 4.2)
ax2.set_ylim(-2.6, 2.6)
ax2.grid(True, color=SLATE, alpha=0.16, lw=0.6)
ax2.legend(loc="upper right", fontsize=8.0, frameon=True, facecolor="white", framealpha=0.93, edgecolor=SLATE)
ax2.annotate(r"Branch points $E_{\min}, E_{\max}$",
             xy=(b, -2.0), xytext=(2.55, -2.38),
             fontsize=8.2, color=NAVY,
             arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9))

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
