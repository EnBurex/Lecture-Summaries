"""Figure 2: Adaptive step-size control (RK45) on a multi-scale ODE."""
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

def y_exact(t):
    return 1.0 / (1.0 + 80.0 * (t - 3.0) ** 2) + 0.12 * np.exp(-0.25 * t)

def dydt(t, y):
    denom = (1.0 + 80.0 * (t - 3.0) ** 2) ** 2
    return -160.0 * (t - 3.0) / denom - 0.03 * np.exp(-0.25 * t)

sol = solve_ivp(dydt, [0.0, 8.0], [y_exact(0.0)], method="RK45", rtol=1e-4, atol=1e-6)
t_nodes = sol.t
y_nodes = sol.y[0]
dt_steps = np.diff(t_nodes)
t_mids = 0.5 * (t_nodes[:-1] + t_nodes[1:])

t_fine = np.linspace(0.0, 8.0, 600)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 2.85))

# Panel (a): Solution and adaptive sampling points
ax1.plot(t_fine, y_exact(t_fine), color=NAVY, lw=1.7, label=heb("פתרון $y(t)$"))
ax1.plot(t_nodes, y_nodes, "o", color=BURGUNDY, ms=3.8, mfc="white", mew=1.2,
         label=heb("צעדי $\\mathrm{RK45}$"))
ax1.axvspan(2.45, 3.55, color=OCHRE, alpha=0.14)
ax1.annotate(
    heb("השתנות חדה\nצעדים צפופים"),
    xy=(3.20, 0.56), xytext=(4.55, 0.50),
    fontsize=8.5, color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)
ax1.set_title("(a)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax1.set_title(heb("דגימה מסתגלת של הפתרון"), fontsize=10.2, pad=7)
ax1.set_xlabel(heb("זמן $t$"))
ax1.set_ylabel(heb("$y(t)$"))
ax1.set_xlim(-0.1, 8.1)
ax1.set_ylim(-0.02, 1.22)
ax1.grid(True, color=SLATE, alpha=0.2, ls=":")
ax1.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=8.5)

# Panel (b): Step size h(t) chosen automatically
ax2.semilogy(t_mids, dt_steps, "o-", color=NAVY, lw=1.5, ms=3.8)
ax2.axvspan(2.45, 3.55, color=OCHRE, alpha=0.14)
ax2.annotate(
    heb("הקטנה אוטומטית של $h$"),
    xy=(3.15, dt_steps.min()), xytext=(4.2, 0.032),
    fontsize=8.5, color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=6),
)
ax2.set_title("(b)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax2.set_title(heb("גודל הצעד הנבחר $h(t)$"), fontsize=10.2, pad=7)
ax2.set_xlabel(heb("זמן $t$"))
ax2.set_ylabel(heb("גודל צעד $h$"))
ax2.set_xlim(-0.1, 8.1)
ax2.set_ylim(0.015, 3.2)
ax2.grid(True, which="major", color=SLATE, alpha=0.22, ls=":")

fig.align_xlabels()
plt.tight_layout(w_pad=2.0)
plt.savefig(Path(__file__).resolve().with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.1)
plt.close()
