"""Figure 6: Shooting method for the nonlinear BVP y'' = (3/2)y^2, y(0)=4, y(1)=1."""
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

def ode(x, z):
    y, s = z
    return [s, 1.5 * y**2]

def integrate_traj(s0, n_pts=300):
    xs = np.linspace(0.0, 1.0, n_pts)
    sol = solve_ivp(ode, [0.0, 1.0], [4.0, s0], t_eval=xs, rtol=1e-10, atol=1e-12)
    return xs, sol.y[0]

def shoot(s0):
    sol = solve_ivp(ode, [0.0, 1.0], [4.0, s0], rtol=1e-10, atol=1e-12)
    return sol.y[0, -1] - 1.0

s_root1 = -8.0
s_root2 = brentq(shoot, -40.0, -30.0, xtol=1e-12)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.35, 3.35))

# --- Panel (a): Shooting trajectories y(x) ---
x_grid, y_m7 = integrate_traj(-7.0)
_, y_m8 = integrate_traj(s_root1)
_, y_m9 = integrate_traj(-9.0)
_, y_r2 = integrate_traj(s_root2)

l1, = ax1.plot(x_grid, y_m7, color=BURGUNDY, lw=1.45, ls="-.", label=heb("מעל המטרה $S_0 = -7$"))
l2, = ax1.plot(x_grid, y_m9, color=OCHRE, lw=1.55, ls=":", label=heb("מתחת למטרה $S_0 = -9$"))
l3, = ax1.plot(x_grid, y_m8, color=NAVY, lw=2.0, label=heb("פתרון ראשון $S_0 = -8$"))
l4, = ax1.plot(x_grid, y_r2, color=SLATE, lw=1.55, ls="--", label=heb("פתרון שני $S_0 \\approx -35.86$"))

# Boundary points
ax1.plot([0.0, 1.0], [4.0, 1.0], "o", color="black", ms=5.0, zorder=6)
ax1.text(1.02, 1.55, heb("מטרה"), ha="right", va="bottom", fontsize=8.3, color="black")

ax1.set_title("(a)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax1.set_title(heb("מסלולי ירי $y(x)$"), fontsize=10.2, pad=7)
ax1.set_xlabel(heb("קואורדינטה $x$"))
ax1.set_ylabel(heb("$y(x)$"))
ax1.set_xlim(-0.04, 1.06)
ax1.set_ylim(-11.8, 5.4)
ax1.axhline(0.0, color=SLATE, lw=0.6, alpha=0.45)
ax1.grid(True, color=SLATE, alpha=0.22, ls=":")

# --- Panel (b): Discrepancy function F(S0) = y(1; S0) - 1 ---
s_vals = np.linspace(-42.5, -5.8, 260)
f_vals = np.array([shoot(s) for s in s_vals])

ax2.axhline(0.0, color=SLATE, lw=0.9, ls="--")
ax2.plot(s_vals, f_vals, color=NAVY, lw=1.9)

# Highlight bracketing interval [-11, -6.5] around root 1
ax2.axvspan(-11.0, -6.5, color=OCHRE, alpha=0.16)
ax2.text(-8.75, -5.8, heb("תיחום"), fontsize=7.8, color=OCHRE, ha="center", va="center", fontweight="bold")

# Mark the two roots with short high-contrast arrows
ax2.plot([s_root1, s_root2], [0.0, 0.0], "o", color=BURGUNDY, ms=5.5, zorder=6)
ax2.annotate(heb("$S_0 = -8$"), xy=(s_root1, 0.0), xytext=(-17.2, 2.8),
             fontsize=8.4, color=BURGUNDY,
             arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=0.95, shrinkB=7))
ax2.annotate(heb("$S_0 \\approx -35.86$"), xy=(s_root2, 0.0), xytext=(-32.8, 2.8),
             fontsize=8.4, color=BURGUNDY,
             arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=0.95, shrinkB=7))

ax2.set_title("(b)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax2.set_title(heb("פונקציית הסטייה $F(S_0)$"), fontsize=10.2, pad=7)
ax2.set_xlabel(heb("ניחוש שיפוע התחלתי $S_0 = y'(0)$"))
ax2.set_ylabel(heb("$F(S_0) = y(1; S_0) - 1$"))
ax2.set_xlim(-43.0, -4.5)
ax2.set_ylim(-6.8, 6.8)
ax2.grid(True, color=SLATE, alpha=0.22, ls=":")

fig.legend(handles=[l1, l2, l3, l4], loc="lower center", ncol=4,
           frameon=True, framealpha=0.95, fontsize=7.9, bbox_to_anchor=(0.51, -0.02),
           columnspacing=1.0, handlelength=1.8)
fig.align_xlabels()
plt.tight_layout(rect=[0, 0.09, 1, 1], w_pad=1.8)
plt.savefig(Path(__file__).resolve().with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.1)
plt.close()
