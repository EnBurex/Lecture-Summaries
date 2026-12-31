"""Figure 1: Explicit Euler vs RK2 on dy/dt = -y^3 and log-log convergence order on dy/dt = -y."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 2.95))

# --- Panel (a): dy/dt = -y^3, y(0) = 1, h = 0.25 ---
f_cub = lambda y: -y**3
t_fine = np.linspace(0, 1.0, 300)
y_exact = 1.0 / np.sqrt(1.0 + 2.0 * t_fine)

h_demo = 0.25
t_grid = np.arange(0, 1.0 + 1e-9, h_demo)
y_eul = np.zeros_like(t_grid)
y_rk2 = np.zeros_like(t_grid)
y_eul[0] = 1.0
y_rk2[0] = 1.0
for i in range(len(t_grid) - 1):
    y_eul[i + 1] = y_eul[i] + h_demo * f_cub(y_eul[i])
    k1 = h_demo * f_cub(y_rk2[i])
    k2 = h_demo * f_cub(y_rk2[i] + 0.5 * k1)
    y_rk2[i + 1] = y_rk2[i] + k2

ax1.plot(t_fine, y_exact, color=NAVY, lw=1.9, label=heb("מדויק: $(1+2t)^{-1/2}$"))
ax1.plot(t_grid, y_rk2, "s-", color=OCHRE, lw=1.35, ms=4.5, label=heb("נקודת אמצע $\\mathrm{RK2}$"))
ax1.plot(t_grid, y_eul, "o--", color=BURGUNDY, lw=1.35, ms=4.5, label=heb("אוילר מפורש"))

ax1.set_title("(a)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax1.set_title(heb("פתרון $\\dot{y}=-y^3$ עבור $h=0.25$"), fontsize=10.2, pad=7)
ax1.set_xlabel(heb("זמן $t$"))
ax1.set_ylabel(heb("$y(t)$"))
ax1.set_xlim(-0.03, 1.05)
ax1.set_ylim(0.50, 1.05)
ax1.grid(True, color=SLATE, alpha=0.2, ls=":")
ax1.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=8.5)

# --- Panel (b): Log-log global error at t = 1 for dy/dt = -y, y(0) = 1 ---
hs = np.array([0.5, 0.25, 0.2, 0.1, 0.05, 0.025, 0.01])
err_eul, err_rk2, err_rk4 = [], [], []
y_true_1 = np.exp(-1.0)

for h in hs:
    n_steps = int(round(1.0 / h))
    ye, y2, y4 = 1.0, 1.0, 1.0
    for _ in range(n_steps):
        ye = ye - h * ye
        k1 = -h * y2
        k2 = -h * (y2 + 0.5 * k1)
        y2 = y2 + k2
        a1 = -h * y4
        a2 = -h * (y4 + 0.5 * a1)
        a3 = -h * (y4 + 0.5 * a2)
        a4 = -h * (y4 + a3)
        y4 = y4 + (a1 + 2 * a2 + 2 * a3 + a4) / 6.0
    err_eul.append(abs(ye - y_true_1))
    err_rk2.append(abs(y2 - y_true_1))
    err_rk4.append(abs(y4 - y_true_1))

ax2.loglog(hs, err_eul, "o-", color=BURGUNDY, lw=1.6, ms=4.2, label=heb("אוילר $\\propto h$"))
ax2.loglog(hs, err_rk2, "s-", color=OCHRE, lw=1.6, ms=4.2, label=heb("$\\mathrm{RK2} \\propto h^2$"))
ax2.loglog(hs, err_rk4, "^-", color=NAVY, lw=1.6, ms=4.5, label=heb("$\\mathrm{RK4} \\propto h^4$"))

ax2.set_title("(b)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax2.set_title(heb("שגיאה ב-$t=1$ עבור $\\dot{y}=-y$"), fontsize=10.2, pad=7)
ax2.set_xlabel(heb("גודל צעד $h$"))
ax2.set_ylabel(heb("שגיאה מוחלטת $|y_{\\mathrm{num}}(1)-e^{-1}|$"))
ax2.set_xlim(0.008, 0.65)
ax2.set_ylim(1e-11, 0.5)
ax2.grid(True, which="major", color=SLATE, alpha=0.22, ls=":")
ax2.legend(loc="lower right", frameon=True, framealpha=0.95, fontsize=8.5)

fig.align_xlabels()
plt.tight_layout(w_pad=2.0)
plt.savefig(Path(__file__).resolve().with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.1)
plt.close()
