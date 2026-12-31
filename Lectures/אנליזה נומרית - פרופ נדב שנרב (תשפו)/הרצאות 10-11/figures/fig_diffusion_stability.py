#!/usr/bin/env python3
"""Figure 5: Diffusion amplification factor G(k) (FTCS vs Crank-Nicolson) and Schrodinger unitarity."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=9.8, fig_width=6.4, fig_height=3.05)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.05))
fig.subplots_adjust(wspace=0.33)

# --- Panel (a): Real amplification factor G(k*dx) for 1D diffusion ---
kd = np.linspace(0.0, np.pi, 400)
s2 = np.sin(kd / 2.0) ** 2

G_ftcs_04 = 1.0 - 4.0 * 0.4 * s2
G_ftcs_07 = 1.0 - 4.0 * 0.7 * s2
G_cn_04 = (1.0 - 2.0 * 0.4 * s2) / (1.0 + 2.0 * 0.4 * s2)
G_cn_30 = (1.0 - 2.0 * 3.0 * s2) / (1.0 + 2.0 * 3.0 * s2)

ax1.axhline(1.0, color=SLATE, linestyle="--", linewidth=1.0)
ax1.axhline(-1.0, color=SLATE, linestyle="--", linewidth=1.0)
ax1.fill_between(kd, -2.1, -1.0, color="#FCF4F4", alpha=0.65, zorder=0)

ax1.plot(kd, G_ftcs_07, color=BURGUNDY, linewidth=2.0, label=heb("FTCS ($q=0.7$, לא יציב)"))
ax1.plot(kd, G_ftcs_04, color=OCHRE, linewidth=1.8, linestyle="-.", label=heb("FTCS ($q=0.4$, יציב)"))
ax1.plot(kd, G_cn_04, color=NAVY, linewidth=2.0, label=heb("קראנק–ניקולסון ($q=0.4$)"))
ax1.plot(kd, G_cn_30, color=NAVY, linewidth=1.7, linestyle=":", label=heb("קראנק–ניקולסון ($q=3.0$)"))

ax1.set_xlim(0.0, np.pi)
ax1.set_ylim(-2.05, 1.25)
ax1.set_xticks([0.0, np.pi / 2.0, np.pi])
ax1.set_xticklabels(["$0$", "$\\pi/2$", "$\\pi$"])
ax1.set_xlabel(heb("פאזת סריג $k\\Delta x$"))
ax1.set_ylabel(heb("פקטור הגברה $G(k\\Delta x)$"))
ax1.set_title(heb("(a) יציבות פון נוימן למשוואת הדיפוזיה"), pad=6)
ax1.grid(True)
ax1.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.95, fontsize=7.2, handlelength=1.45)

ax1.text(np.pi * 0.87, -1.23, heb("$G < -1$\n(התבדרות)"), color=BURGUNDY, fontsize=7.2, ha="center", va="center")

# --- Panel (b): Schrodinger equation probability norm ||psi||^2 ---
# 1D free particle: i dpsi/dt = -0.5 d^2psi/dx^2 on N=120 periodic grid (hbar=m=1)
N = 120
L = 20.0
dx = L / N
x = np.linspace(0.0, L, N, endpoint=False)

# Discrete Hermitian Hamiltonian H = -(1 / (2 dx^2)) * Laplacian
H = np.zeros((N, N), dtype=np.complex128)
for j in range(N):
    H[j, j] = 1.0 / (dx ** 2)
    H[j, (j + 1) % N] = -0.5 / (dx ** 2)
    H[j, (j - 1) % N] = -0.5 / (dx ** 2)

# Normalized Gaussian wavepacket with momentum k0
psi0 = np.exp(-((x - 10.0) / 1.2) ** 2) * np.exp(1j * 2.0 * x)
psi0 /= np.sqrt(np.sum(np.abs(psi0) ** 2) * dx)

dt = 0.0205
steps = np.arange(0, 61)
I = np.eye(N, dtype=np.complex128)

U_eu = I - 1j * H * dt
U_cn = np.linalg.solve(I + 0.5j * H * dt, I - 0.5j * H * dt)

psi_eu = psi0.copy()
psi_cn = psi0.copy()
norm_eu = np.empty(len(steps))
norm_cn = np.empty(len(steps))

for idx in range(len(steps)):
    norm_eu[idx] = np.sum(np.abs(psi_eu) ** 2) * dx
    norm_cn[idx] = np.sum(np.abs(psi_cn) ** 2) * dx
    psi_eu = U_eu @ psi_eu
    psi_cn = U_cn @ psi_cn

ax2.plot(steps, norm_eu, color=BURGUNDY, linewidth=2.0, label=heb("אוילר מפורש (שובר אוניטריות)"))
ax2.plot(steps, norm_cn, color=NAVY, linewidth=2.1, label=heb("קראנק–ניקולסון (אוניטרי במדויק)"))
ax2.axhline(1.0, color=SLATE, linestyle="--", linewidth=0.9, alpha=0.6)

ax2.set_xlim(0, 60)
ax2.set_ylim(0.92, 1.48)
ax2.set_xlabel(heb("מספר צעדי זמן $n$"))
ax2.set_ylabel(heb("נורמת ההסתברות $\\|\\psi(t_n)\\|^2$"))
ax2.set_title(heb("(b) שימור ההסתברות במשוואת שרדינגר"), pad=6)
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92, fontsize=7.8, handlelength=1.6)

max_cn_err = np.max(np.abs(norm_cn - 1.0))
ax2.annotate(
    heb("$\\|\\psi\\|^2 = 1$ בדיוק מכונה"),
    xy=(45, 1.0),
    xytext=(45, 1.095),
    fontsize=7.8,
    color=NAVY,
    ha="center",
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.0, shrinkA=2, shrinkB=6),
)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path} (final Euler norm = {norm_eu[-1]:.3f}, max CN norm err = {max_cn_err:.2e})")
