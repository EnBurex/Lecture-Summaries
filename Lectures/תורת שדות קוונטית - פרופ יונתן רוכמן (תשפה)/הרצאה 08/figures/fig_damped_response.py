#!/usr/bin/env python3
"""Computed linear response chi'(omega), chi''(omega), and absorbed power P_bar(omega)
for a damped harmonic oscillator: chi(omega) = (1/m) / (omega_0^2 - omega^2 - i*gamma*omega)."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# Unified academic color palette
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

# Dimensionless frequency x = omega / omega_0, units m * omega_0^2 = 1
x = np.linspace(-2.8, 2.8, 1200)

def chi_complex(x_arr: np.ndarray, g: float) -> np.ndarray:
    return 1.0 / (1.0 - x_arr**2 - 1j * g * x_arr)

g_low = 0.25   # sharp resonance (underdamped)
g_high = 0.70  # broader damping

chi_low = chi_complex(x, g_low)
chi_high = chi_complex(x, g_high)

# Sanity check: oddness of chi'', evenness of chi', positivity of omega * chi''(omega)
assert np.allclose(chi_low.real, chi_low.real[::-1], atol=1e-12)
assert np.allclose(chi_low.imag, -chi_low.imag[::-1], atol=1e-12)
assert np.all(x * chi_low.imag >= -1e-15)

fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.85), dpi=300)
fig.subplots_adjust(wspace=0.28)

# --- Panel (a): Real (reactive) and Imaginary (dissipative) parts of chi(omega) ---
ax = axes[0]
ax.axhline(0, color=SLATE, lw=0.7, ls="-", alpha=0.6)
ax.axvline(0, color=SLATE, lw=0.7, ls="-", alpha=0.6)
ax.axvline(1.0, color=SLATE, lw=0.7, ls=":", alpha=0.7)
ax.axvline(-1.0, color=SLATE, lw=0.7, ls=":", alpha=0.7)

ax.plot(x, chi_low.real, color=NAVY, lw=2.0, label=r"$\chi'(\omega)$ (reactive, even)")
ax.plot(x, chi_low.imag, color=BURGUNDY, lw=2.0, label=r"$\chi''(\omega)$ (dissipative, odd)")
ax.fill_between(x, 0, chi_low.imag, where=(x >= 0), color=BURGUNDY, alpha=0.10)
ax.fill_between(x, 0, chi_low.imag, where=(x <= 0), color=OCHRE, alpha=0.10)

ax.set_xlim(-2.6, 2.6)
ax.set_ylim(-4.6, 4.6)
ax.set_xlabel(r"$\omega / \omega_0$", fontsize=11)
ax.set_ylabel(r"$\chi(\omega) \cdot (m\omega_0^2)$", fontsize=11)
ax.set_title(r"(a) Reactive $\chi'(\omega)$ vs. Dissipative $\chi''(\omega)$ ($\gamma/\omega_0 = 0.25$)",
             fontsize=10.5, pad=8, color=NAVY)
ax.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=SLATE, framealpha=0.92, fontsize=8.8)

# Annotate peaks cleanly
ax.annotate(r"$\chi''(\omega) > 0$", xy=(1.05, 3.8), xytext=(1.35, 3.35),
            fontsize=8.8, color=BURGUNDY,
            arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9))
ax.annotate(r"$\chi''(-\omega) = -\chi''(\omega)$", xy=(-1.05, -3.8), xytext=(-2.50, -3.55),
            fontsize=8.5, color=OCHRE,
            arrowprops=dict(arrowstyle="->", color=OCHRE, lw=0.9))

# --- Panel (b): Cycle-averaged absorbed power P_bar(omega) = (omega/2) |f_omega|^2 chi''(omega) ---
ax2 = axes[1]
p_low = 0.5 * x * chi_low.imag
p_high = 0.5 * x * chi_high.imag

ax2.axhline(0, color=SLATE, lw=0.7, ls="-", alpha=0.6)
ax2.axvline(0, color=SLATE, lw=0.7, ls="-", alpha=0.6)
ax2.axvline(1.0, color=SLATE, lw=0.7, ls=":", alpha=0.7)
ax2.axvline(-1.0, color=SLATE, lw=0.7, ls=":", alpha=0.7)

ax2.plot(x, p_low, color=NAVY, lw=2.0, label=r"$\gamma/\omega_0 = 0.25$ (narrow resonance)")
ax2.fill_between(x, 0, p_low, color=NAVY, alpha=0.10)
ax2.plot(x, p_high, color=OCHRE, lw=1.9, ls="--", label=r"$\gamma/\omega_0 = 0.70$ (broad damping)")

ax2.set_xlim(-2.6, 2.6)
ax2.set_ylim(-0.10, 2.78)
ax2.set_xlabel(r"$\omega / \omega_0$", fontsize=11)
ax2.set_ylabel(r"$\overline{P}(\omega) / \left(|f_\omega|^2 / (m\omega_0)\right)$", fontsize=11)
ax2.set_title(r"(b) Absorbed Power $\overline{P}(\omega) = \frac{1}{2}\omega|f_\omega|^2\chi''(\omega) \geq 0$",
              fontsize=10.5, pad=8, color=NAVY)
ax2.grid(True, color=SLATE, alpha=0.18, lw=0.6)
ax2.legend(loc="upper center", ncol=1, frameon=True, facecolor="white", edgecolor=SLATE, framealpha=0.95, fontsize=8.8)

ax2.text(0.0, 0.92, r"Even & $\geq 0$" + "\n" + r"for all $\omega \in \mathbb{R}$",
         ha="center", va="center", fontsize=8.4, color=NAVY,
         bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor=NAVY, alpha=0.94, lw=0.7))

fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out_pdf}")
