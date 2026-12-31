#!/usr/bin/env python3
"""Computed Fluctuation-Dissipation Theorem (FDT) visualization:
Panel (a): Quantum-to-classical FDT factor S(omega)/(2*chi''(omega)) = 1 / (1 - exp(-beta*omega)).
Panel (b): Dynamic structure factor S(omega) for a Lorentzian dissipative response chi''(omega)
at three temperatures showing Stokes (omega > 0) vs anti-Stokes (omega < 0) asymmetry."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

plt.rcParams.update({
    "text.usetex": False,
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10,
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
})

fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.85), dpi=300)
fig.subplots_adjust(wspace=0.28)

# --- Panel (a): FDT factor 1 / (1 - exp(-u)) vs u = beta * omega ---
ax = axes[0]
u_pos = np.linspace(0.22, 4.5, 400)
u_neg = np.linspace(-4.5, -0.22, 400)

fdt_pos = 1.0 / (1.0 - np.exp(-u_pos))
fdt_neg = 1.0 / (1.0 - np.exp(-u_neg))  # note: negative because chi''(omega)<0 for omega<0, so S>0!
# Better: plot S(omega) / (2 * |chi''(omega)|) = sign(omega) / (1 - exp(-beta*omega)) > 0 everywhere!
# Wait: for omega < 0, chi''(omega) = -|chi''(omega)|, so S(omega) = 2*chi''(omega)/(1 - exp(-beta*omega))
# = 2*|chi''(omega)| / (exp(beta*|omega|) - 1) = 2*|chi''(omega)| * n_B(|omega|) > 0!
# Plotting S(omega)/(2|chi''(omega)|) avoids the sign pole confusion and stays strictly positive!
s_norm_pos = 1.0 / (1.0 - np.exp(-u_pos))       # 1 + n_B(omega)
s_norm_neg = 1.0 / (np.exp(-u_neg) - 1.0)       # n_B(|omega|)

class_pos = 1.0 / u_pos
class_neg = 1.0 / np.abs(u_neg)

ax.axvline(0, color=SLATE, lw=0.8, ls="-", alpha=0.65)
ax.axhline(1.0, color=SLATE, lw=0.7, ls=":", alpha=0.75)

ax.plot(u_pos, s_norm_pos, color=NAVY, lw=2.1, label=r"Quantum: $S/(2|\chi''|)$")
ax.plot(u_neg, s_norm_neg, color=NAVY, lw=2.1)

ax.plot(u_pos, class_pos, color=OCHRE, lw=1.7, ls="--", label=r"Classical: $T/|\omega|$")
ax.plot(u_neg, class_neg, color=OCHRE, lw=1.7, ls="--")

# T=0 limit: step function theta(omega)
ax.plot([0.02, 4.5], [1.0, 1.0], color=BURGUNDY, lw=1.5, ls="-.", label=r"$T\to 0$: $\theta(\omega)$")
ax.plot([-4.5, -0.02], [0.03, 0.03], color=BURGUNDY, lw=1.5, ls="-.")

ax.set_xlim(-4.5, 4.5)
ax.set_ylim(0, 5.2)
ax.set_xlabel(r"$\beta\omega = \omega / T$", fontsize=11)
ax.set_ylabel(r"$S(\omega) / (2|\chi''(\omega)|)$", fontsize=11)
ax.set_title(r"(a) Quantum vs. Classical FDT Factor", fontsize=10.5, pad=8, color=NAVY)
ax.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=SLATE, framealpha=0.95, fontsize=8.0)

ax.annotate("Zero-point\nfluctuations\n" + r"($1 + n_B \to 1$)",
            xy=(3.3, 1.05), xytext=(2.65, 2.25),
            fontsize=8.2, color=NAVY, ha="center",
            arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9))
ax.annotate("Emission suppressed\n" + r"($n_B \sim e^{-\beta|\omega|}$)",
            xy=(-2.6, 0.09), xytext=(-2.65, 1.85),
            fontsize=8.2, color=BURGUNDY, ha="center",
            arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9))

# --- Panel (b): S(omega) for a damped mode at three temperatures ---
ax2 = axes[1]
w = np.linspace(-2.5, 2.5, 1200)
g = 0.35

def chi_pp(w_arr: np.ndarray, gamma: float) -> np.ndarray:
    return (gamma * w_arr) / ((1.0 - w_arr**2)**2 + (gamma * w_arr)**2)

def struct_factor(w_arr: np.ndarray, T: float, gamma: float) -> np.ndarray:
    # Safe evaluation around w=0: limit of 2*chi''(w)/(1 - exp(-w/T)) as w->0 is 2*T*gamma
    res = np.empty_like(w_arr)
    small = np.abs(w_arr / T) < 1e-5
    ws = w_arr[small]
    wl = w_arr[~small]
    res[small] = 2.0 * (gamma / ((1.0 - ws**2)**2 + (gamma * ws)**2)) * T
    # Avoid overflow for large negative wl/T
    arg = np.clip(-wl / T, -500.0, 500.0)
    res[~small] = 2.0 * chi_pp(wl, gamma) / (1.0 - np.exp(arg))
    return res

s_cold = struct_factor(w, 0.05, g)
s_mid = struct_factor(w, 0.60, g)
s_hot = struct_factor(w, 1.80, g)

# Verify detailed balance S(w)/S(-w) = exp(w/T) numerically!
idx_check = np.argmin(np.abs(w - 1.0))
idx_neg = len(w) - 1 - idx_check
assert np.isclose(s_mid[idx_check] / s_mid[idx_neg], np.exp(w[idx_check] / 0.60), rtol=1e-12)

ax2.axvline(0, color=SLATE, lw=0.8, ls="-", alpha=0.65)
ax2.plot(w, s_cold, color=NAVY, lw=2.0, label=r"$T / \omega_0 = 0.05$ (quantum)")
ax2.plot(w, s_mid, color=BURGUNDY, lw=2.0, ls="-", label=r"$T / \omega_0 = 0.60$ (intermediate)")
ax2.plot(w, s_hot, color=OCHRE, lw=1.9, ls="--", label=r"$T / \omega_0 = 1.80$ (classical)")

ax2.set_xlim(-2.4, 2.4)
ax2.set_ylim(-0.3, 15.2)
ax2.set_xlabel(r"$\omega / \omega_0$", fontsize=11)
ax2.set_ylabel(r"$S(\omega) \cdot (m\omega_0^2)$", fontsize=11)
ax2.set_title(r"(b) Structure Factor $S(\omega)$ ($\gamma/\omega_0 = 0.35$)", fontsize=10.5, pad=8, color=NAVY)
ax2.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax2.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=SLATE, framealpha=0.93, fontsize=8.4)

ax2.annotate("Stokes peak\n(absorption)", xy=(1.0, 13.0), xytext=(1.68, 12.1),
             fontsize=8.2, color=NAVY, ha="center",
             arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9))
ax2.annotate("Anti-Stokes\n" + r"($e^{-\beta\omega}$ smaller)", xy=(-1.0, 7.6), xytext=(-1.65, 9.6),
             fontsize=8.2, color=OCHRE, ha="center",
             arrowprops=dict(arrowstyle="->", color=OCHRE, lw=0.9))

fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out_pdf}")
