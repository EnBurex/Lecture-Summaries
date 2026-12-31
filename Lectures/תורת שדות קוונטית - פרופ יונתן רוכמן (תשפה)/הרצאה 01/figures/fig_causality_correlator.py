#!/usr/bin/env python3
"""Computed spacelike Wightman correlation D(0, r) vs. causal Pauli-Jordan commutator."""

from pathlib import Path
import numpy as np
from scipy import special
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "axes.edgecolor": "#5A6772",
    "axes.linewidth": 0.8,
    "xtick.color": "#2C353D",
    "ytick.color": "#2C353D",
    "font.size": 9.5,
})

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.0), gridspec_kw={"wspace": 0.30})

# --- Panel (a): Equal-time spacelike Wightman function D(0, r) ---
mr = np.linspace(0.25, 6.0, 600)
D_exact = special.kn(1, mr) / (4.0 * np.pi**2 * mr)
D_asymp = (1.0 / (4.0 * np.pi**2)) * np.sqrt(np.pi / (2.0 * mr**3)) * np.exp(-mr)

ax1.axvspan(1.0, 6.0, color=OCHRE, alpha=0.08, label=r"Spacelike tail ($r > m^{-1}$)")
ax1.semilogy(mr, D_exact, color=NAVY, lw=2.2, label=r"Exact $D(0,r)/m^2 = \frac{K_1(mr)}{4\pi^2 mr}$")
ax1.semilogy(mr, D_asymp, color=BURGUNDY, lw=1.5, ls="--", label=r"Asymptotic $\frac{e^{-mr}}{4\pi^2}\sqrt{\frac{\pi}{2(mr)^3}}$")

ax1.axvline(1.0, color=SLATE, lw=1.0, ls=":")
ax1.text(1.08, 1.8e-5, r"$r = m^{-1}$", color=SLATE, fontsize=8.5)

ax1.set_xlim(0.25, 6.0)
ax1.set_ylim(5e-6, 0.8)
ax1.set_xlabel(r"$m r = m|\vec{x} - \vec{y}|$", fontsize=10.5)
ax1.set_ylabel(r"$D(0, r) / m^2$", fontsize=10.5)
ax1.set_title(r"(a) Spacelike Correlator $D(0, r)$ (Non-zero)", fontsize=10, color=NAVY, pad=8)
ax1.grid(True, which="both", color=SLATE, alpha=0.16, lw=0.6)
ax1.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#D0D7DE", fontsize=8.0)

# --- Panel (b): Causal commutator i*[phi(t, r), phi(0, 0)] at fixed mt = 4 ---
mt = 4.0
mr_in = np.linspace(0.0, mt - 0.03, 500)
s_in = np.sqrt(mt**2 - mr_in**2)
comm_in = -special.jv(1, s_in) / (4.0 * np.pi * s_in)

mr_out = np.linspace(mt + 0.02, 7.0, 300)
comm_out = np.zeros_like(mr_out)

ax2.axvspan(0.0, mt, color=NAVY, alpha=0.06, label=r"Timelike ($r < t$, causal)")
ax2.axvspan(mt, 7.0, color=OCHRE, alpha=0.08, label=r"Spacelike ($r > t$, acausal)")
ax2.axhline(0.0, color=SLATE, lw=0.7, ls="-", alpha=0.5)
ax2.axvline(mt, color=BURGUNDY, lw=1.5, ls="--", label=r"Light cone $r = t$ ($\delta$-shell)")

ax2.plot(mr_in, comm_in, color=NAVY, lw=2.2, label=r"$-\frac{J_1(m\sqrt{t^2-r^2})}{4\pi m\sqrt{t^2-r^2}}$")
ax2.plot(mr_out, comm_out, color=BURGUNDY, lw=2.4, label=r"$[\varphi(x),\varphi(y)] \equiv 0$")

ax2.annotate(
    r"Identically zero",
    xy=(5.5, 0.0),
    xytext=(4.65, 0.026),
    fontsize=8.6,
    color=BURGUNDY,
    fontweight="bold",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0),
)

ax2.set_xlim(0.0, 7.0)
ax2.set_ylim(-0.052, 0.056)
ax2.set_xlabel(r"$m r$ (fixed $m t = 4$)", fontsize=10.5)
ax2.set_ylabel(r"$i\,[\varphi(t,\vec{r}),\,\varphi(0,\vec{0})] / m^2$", fontsize=10.5)
ax2.set_title(r"(b) Field Commutator Across Light Cone", fontsize=10, color=NAVY, pad=8)
ax2.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax2.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#D0D7DE", fontsize=7.5)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path}")
