"""Bosonic instability vs Fermionic Dirac sea and hole (antiparticle) excitation."""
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
    "axes.titlesize": 11,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.8), sharey=True)

p = np.linspace(-3.0, 3.0, 400)
E = np.sqrt(p**2 + 1.0)

# --- Panel 1: Naive bosonic quantization (unbounded instability) ---
ax1.plot(p, E, color=NAVY, lw=2.2)
ax1.plot(p, -E, color=BURGUNDY, lw=2.2)
ax1.axhline(0, color=SLATE, lw=0.8, ls="--")
ax1.axhspan(-1.0, 1.0, color=SLATE, alpha=0.06)

# Cascade arrows showing unbounded bosonic piling into negative-energy states
for px, py in [(-1.3, -np.sqrt(1.3**2 + 1)), (0.0, -1.0), (1.3, -np.sqrt(1.3**2 + 1))]:
    ax1.scatter([px, px, px], [py, py - 0.16, py - 0.32], s=26, color=BURGUNDY, zorder=5)

ax1.annotate(
    r"Unbounded boson cascade" + "\n" + r"$(a^\dagger_{\vec{p}-})^n |0\rangle,\; E \to -\infty$",
    xy=(0.0, -1.55), xytext=(0.0, -2.95),
    ha="center", va="center", fontsize=8.8, color=BURGUNDY, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.28", fc="#FCF4F4", ec=BURGUNDY, lw=0.8),
    arrowprops=dict(arrowstyle="<-", color=BURGUNDY, lw=1.4),
)
ax1.text(0.0, 2.35, r"Positive branch $+E_{\vec{p}}$", ha="center", color=NAVY, fontsize=9.2)
ax1.text(2.85, 0.12, r"$E = 0$", ha="right", color=SLATE, fontsize=8.5)

ax1.set_xlim(-3.0, 3.0)
ax1.set_ylim(-3.55, 3.45)
ax1.set_xlabel(r"Momentum $p / m$")
ax1.set_ylabel(r"Energy $E / m$")
ax1.set_title(r"Bosonic Commutators: Unstable Vacuum", fontweight="bold", color=BURGUNDY)
ax1.grid(True, color=SLATE, alpha=0.16, lw=0.6)

# --- Panel 2: Fermionic quantization (Pauli-blocked Dirac sea + pair creation) ---
ax2.plot(p, E, color=NAVY, lw=2.2)
ax2.plot(p, -E, color=BURGUNDY, lw=2.2)
ax2.axhline(0, color=SLATE, lw=0.8, ls="--")

# Shade filled Dirac sea below -E(p)
ax2.fill_between(p, -3.55, -E, color=NAVY, alpha=0.18, hatch="///", edgecolor=NAVY, linewidth=0.0)
ax2.text(0.0, -2.85, r"Filled Dirac Sea (Pauli-blocked)", ha="center", va="center",
         fontsize=9.0, color=NAVY, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=NAVY, lw=0.7, alpha=0.92))

# Show particle-hole (pair) excitation from (-p0, -E0) to (+p0, +E0)
p_exc = 1.15
E_exc = np.sqrt(p_exc**2 + 1.0)
# Empty hole circle in lower band
ax2.scatter([p_exc], [-E_exc], s=65, facecolors="white", edgecolors=OCHRE, lw=2.0, zorder=6)
# Filled particle dot in upper band
ax2.scatter([p_exc], [E_exc], s=65, color=NAVY, zorder=6)
# Vertical excitation arrow
ax2.annotate(
    "", xy=(p_exc, E_exc - 0.14), xytext=(p_exc, -E_exc + 0.14),
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.8),
)
ax2.text(p_exc + 0.16, 0.25, r"$\Delta E \geq 2m$", color=OCHRE, fontsize=9.2, fontweight="bold",
         va="center", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
ax2.annotate(
    r"Particle ($a^\dagger_{\vec{p}+}$)", xy=(p_exc - 0.06, E_exc + 0.08), xytext=(-0.15, 2.38),
    color=NAVY, fontsize=8.9, ha="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
)
ax2.annotate(
    r"Hole / Antiparticle ($\tilde{a}^\dagger_{\vec{p}} = a_{\vec{p}-}$)",
    xy=(p_exc - 0.10, -E_exc - 0.04), xytext=(-0.85, -1.92),
    color=OCHRE, fontsize=8.4, ha="center",
    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.90),
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.0),
)

ax2.set_xlim(-3.0, 3.0)
ax2.set_xlabel(r"Momentum $p / m$")
ax2.set_title(r"Fermionic Anticommutators: Stable Dirac Sea", fontweight="bold", color=NAVY)
ax2.grid(True, color=SLATE, alpha=0.16, lw=0.6)

fig.align_xlabels()
fig.tight_layout(w_pad=1.8)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
print(f"Saved {out}")
