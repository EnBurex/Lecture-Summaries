#!/usr/bin/env python3
"""
Computed comparison of quasiparticle damping rates and spectral functions:
Fermi liquid (Im Sigma^R = -gamma*omega^2) vs. Non-Fermi liquid (-c*|omega|^{2/3})
vs. Disordered metal (-1/(2*tau)).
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
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
    "xtick.color": "#222222",
    "ytick.color": "#222222",
    "font.size": 9.5,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw={"wspace": 0.26})

# --- Panel (a): Damping rate Gamma(omega) = -Im Sigma^R(omega) vs excitation energy omega ---
w = np.linspace(0.0, 1.0, 600)
gamma_fl = 0.65 * w**2
gamma_nfl = 0.55 * np.power(np.maximum(w, 1e-12), 2.0 / 3.0)
gamma_dis = np.full_like(w, 0.24)

ax1.plot(w, w, color=SLATE, linestyle="--", linewidth=1.35, label=r"Coherence line $\Gamma = \omega$")
ax1.fill_between(w, w, 1.25, color=SLATE, alpha=0.07)
ax1.plot(w, gamma_fl, color=NAVY, linewidth=2.1, label=r"Fermi liquid: $\gamma\omega^2$ ($\alpha=2$)")
ax1.plot(w, gamma_nfl, color=BURGUNDY, linewidth=2.0, label=r"Non-Fermi liquid: $c\,\omega^{2/3}$ ($\alpha<1$)")
ax1.plot(w, gamma_dis, color=OCHRE, linewidth=2.0, linestyle="-.", label=r"Disorder: $1/(2\tau) = \mathrm{const}$")

ax1.text(0.80, 1.05, "Overdamped\n" + r"($\Gamma > \omega$)", color=SLATE, fontsize=8.3, ha="center")
ax1.text(0.77, 0.11, "Underdamped\n" + r"($\Gamma < \omega$)", color=NAVY, fontsize=8.3, ha="center")

ax1.set_xlim(0.0, 1.0)
ax1.set_ylim(0.0, 1.22)
ax1.set_xlabel(r"Excitation energy $\omega / \omega_0$")
ax1.set_ylabel(r"Damping rate $\Gamma(\omega) = -\operatorname{Im}\Sigma^R(\omega)$")
ax1.set_title(r"(a) Low-energy damping vs. energy scale", color=NAVY, fontsize=10.2, pad=8)
ax1.grid(True, color=SLATE, alpha=0.18, linewidth=0.6)
ax1.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=SLATE, framealpha=0.96, fontsize=7.9)

# --- Panel (b): Spectral function A(omega, k) at fixed small eps_k = 0.25 ---
eps_k = 0.25
w2 = np.linspace(-0.25, 1.05, 1200)

def spectral_func(omega, eps, re_sigma, im_sigma_mag):
    return (1.0 / np.pi) * im_sigma_mag / ((omega - eps - re_sigma)**2 + im_sigma_mag**2)

im_fl = 0.80 * w2**2 + 0.002
A_fl = spectral_func(w2, eps_k, 0.0, im_fl)

c_nfl = 0.55
im_nfl = c_nfl * np.power(np.abs(w2) + 1e-6, 2.0 / 3.0)
re_nfl = -np.sqrt(3.0) * c_nfl * np.sign(w2) * np.power(np.abs(w2) + 1e-6, 2.0 / 3.0) * 0.5
A_nfl = spectral_func(w2, eps_k, re_nfl, im_nfl)

im_dis = np.full_like(w2, 0.16)
A_dis = spectral_func(w2, eps_k, 0.0, im_dis)

ax2.axvline(eps_k, color=SLATE, linestyle=":", linewidth=1.25, label=r"Bare pole $\varepsilon_{\vec{k}} = 0.25$")
ax2.plot(w2, A_fl, color=NAVY, linewidth=2.1, label=r"Fermi liquid (sharp peak)")
ax2.plot(w2, A_nfl, color=BURGUNDY, linewidth=2.0, label=r"Non-Fermi liquid (broad)")
ax2.plot(w2, A_dis, color=OCHRE, linewidth=2.0, linestyle="-.", label=r"Disorder (width $1/\tau$)")

ax2.set_xlim(-0.20, 1.12)
ax2.set_ylim(0.0, 7.6)
ax2.set_xlabel(r"Real frequency $\omega / \omega_0$")
ax2.set_ylabel(r"Spectral function $A(\omega,\vec{k}) = -(1/\pi)\operatorname{Im}G^R$")
ax2.set_title(r"(b) Spectral peak near Fermi surface ($\varepsilon_{\vec{k}} = 0.25$)", color=NAVY, fontsize=10.2, pad=8)
ax2.grid(True, color=SLATE, alpha=0.18, linewidth=0.6)
ax2.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=SLATE, framealpha=0.96, fontsize=8.0)

fig.align_xlabels()
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
