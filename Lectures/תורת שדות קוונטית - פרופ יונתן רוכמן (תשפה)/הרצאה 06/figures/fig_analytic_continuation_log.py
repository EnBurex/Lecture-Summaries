#!/usr/bin/env python3
"""
Computed illustration of the analytic continuation of sign(omega_n) -> +1
via the UV-regulated logarithm f_Lambda(z) = ln((z + Lambda)/(z - Lambda)):
  (a) Along the Matsubara axis z = i*omega_n: Im f_Lambda -> -pi * sign(omega_n)
  (b) Along the retarded real axis z = omega + i*eta (UHP): Im f_Lambda -> -pi (constant!)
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

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 3.7), gridspec_kw={"wspace": 0.26})

# --- Panel (a): Matsubara axis z = i * omega_n (plot negative & positive sides separately to show true jump) ---
wn_neg = np.linspace(-2.5, -1e-4, 500)
wn_pos = np.linspace(1e-4, 2.5, 500)
for Lam, col, ls, lbl in [
    (2.0, OCHRE, ":", r"$\Lambda = 2$"),
    (10.0, BURGUNDY, "--", r"$\Lambda = 10$"),
    (100.0, NAVY, "-", r"$\Lambda = 100$ ($\to -\pi\,\mathrm{sign}(\omega_n)$)"),
]:
    val_neg = np.imag(np.log((1j * wn_neg + Lam) / (1j * wn_neg - Lam))) / np.pi
    val_pos = np.imag(np.log((1j * wn_pos + Lam) / (1j * wn_pos - Lam))) / np.pi
    ax1.plot(wn_neg, val_neg, color=col, linestyle=ls, linewidth=1.9, label=lbl)
    ax1.plot(wn_pos, val_pos, color=col, linestyle=ls, linewidth=1.9)

# Open jump endpoints at omega_n = 0+-
ax1.plot([0, 0], [1.0, -1.0], "o", markersize=4.5, markerfacecolor="white", markeredgecolor=NAVY, markeredgewidth=1.4, zorder=5)
ax1.axhline(0.0, color=SLATE, linewidth=0.7, alpha=0.6)
ax1.axvline(0.0, color=SLATE, linewidth=0.7, linestyle=":", alpha=0.6)
ax1.set_xlim(-2.5, 2.5)
ax1.set_ylim(-1.25, 1.28)
ax1.set_yticks([-1, -0.5, 0, 0.5, 1])
ax1.set_yticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$", r"$\pi/2$", r"$\pi$"])
ax1.set_xlabel(r"Matsubara frequency $\omega_n$")
ax1.set_ylabel(r"$\operatorname{Im}\ln\!\left((i\omega_n + \Lambda)/(i\omega_n - \Lambda)\right)$")
ax1.set_title(r"(a) Imaginary axis $z = i\omega_n$ (jump at $\omega_n = 0$)", color=NAVY, fontsize=10.0, pad=8)
ax1.grid(True, color=SLATE, alpha=0.18, linewidth=0.6)
ax1.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=SLATE, framealpha=0.96, fontsize=7.9)

# --- Panel (b): Retarded axis z = omega + i*eta in Upper Half-Plane ---
w_real = np.linspace(-2.5, 2.5, 1000)
eta = 0.08
for Lam, col, ls, lbl in [
    (2.0, OCHRE, ":", r"$\Lambda = 2$ (band edge $|\omega|=\Lambda$)"),
    (10.0, BURGUNDY, "--", r"$\Lambda = 10$"),
    (100.0, NAVY, "-", r"$\Lambda = 100$ (constant $-\pi$ for all $\omega$)"),
]:
    z = w_real + 1j * eta
    val = np.imag(np.log((z + Lam) / (z - Lam))) / np.pi
    ax2.plot(w_real, val, color=col, linestyle=ls, linewidth=1.9, label=lbl)

ax2.axhline(0.0, color=SLATE, linewidth=0.7, alpha=0.6)
ax2.axvline(0.0, color=SLATE, linewidth=0.7, linestyle=":", alpha=0.6)
ax2.set_xlim(-2.5, 2.5)
ax2.set_ylim(-1.22, 0.55)
ax2.set_yticks([-1, -0.5, 0])
ax2.set_yticklabels([r"$-\pi$", r"$-\pi/2$", r"$0$"])
ax2.set_xlabel(r"Real frequency $\omega$ (with $z = \omega + i\eta,\; \eta > 0$)")
ax2.set_ylabel(r"$\operatorname{Im}\ln\!\left((\omega + i\eta + \Lambda)/(\omega + i\eta - \Lambda)\right)$")
ax2.set_title(r"(b) Upper half-plane $z = \omega + i0^+$ ($\mathrm{sign}(\omega_n) \to +1$)", color=NAVY, fontsize=10.0, pad=8)
ax2.grid(True, color=SLATE, alpha=0.18, linewidth=0.6)
ax2.legend(loc="upper center", frameon=True, facecolor="white", edgecolor=SLATE, framealpha=0.96, fontsize=7.8)

fig.align_xlabels()
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
