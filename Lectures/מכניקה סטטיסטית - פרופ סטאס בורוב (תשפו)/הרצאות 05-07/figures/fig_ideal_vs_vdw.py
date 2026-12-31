from pathlib import Path
import numpy as np
from scipy.optimize import root
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.0))
fig.subplots_adjust(wspace=0.28)

# --- Panel (a): Ideal gas isotherms P = N k_B T / V ---
V_id = np.linspace(0.45, 4.0, 400)
for T_val, col, lbl, x_lbl, dy in [
    (2.15, NAVY, r"$T_1$", 3.70, 0.10),
    (1.15, SLATE, r"$T_2$", 3.05, 0.10),
    (0.42, OCHRE, r"$T_3$", 2.40, -0.05),
]:
    P_id = T_val / V_id
    ax1.plot(V_id, P_id, color=col, lw=1.9)
    va_mode = "bottom" if dy > 0 else "top"
    ax1.text(x_lbl, T_val / x_lbl + dy, lbl, color=col, fontsize=9.2, ha="center", va=va_mode)

ax1.text(
    1.55, 2.55,
    heb(r"יציב בכל תחום:" + "\n" + r"$\left(\frac{\partial P}{\partial V}\right)_T = -\frac{Nk_BT}{V^2} < 0$"),
    color=NAVY, fontsize=8.8, ha="left", va="top",
    bbox=dict(boxstyle="round,pad=0.28", fc="#F2F6FB", ec=NAVY, lw=0.7),
)
ax1.set_xlim(0.35, 4.0)
ax1.set_ylim(0.0, 3.1)
ax1.set_xticks([])
ax1.set_yticks([])
ax1.set_xlabel(heb(r"נפח $V$"))
ax1.set_ylabel(heb(r"לחץ $P$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ גז אידיאלי $(T_1 > T_2 > T_3)$"), pad=8)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# --- Panel (b): Exact reduced van der Waals isotherms ---
def P_vdw(v, T):
    return 8.0 * T / (3.0 * v - 1.0) - 3.0 / (v ** 2)

def f_vdw(v, T):
    return -(8.0 / 3.0) * T * np.log(3.0 * v - 1.0) - 3.0 / v

def mu_vdw(v, T):
    return f_vdw(v, T) + P_vdw(v, T) * v

v_grid = np.linspace(0.46, 3.8, 600)
T1, T2, T3 = 1.15, 1.00, 0.87

ax2.plot(v_grid, P_vdw(v_grid, T1), color=NAVY, lw=1.8, label=r"$T_1 > T_c$")
ax2.plot(v_grid, P_vdw(v_grid, T2), color=SLATE, lw=1.7, ls="--", label=r"$T_2 = T_c$")
ax2.plot(v_grid, P_vdw(v_grid, T3), color=BURGUNDY, lw=1.9, label=r"$T_3 < T_c$")

# Critical point marker
ax2.scatter([1.0], [1.0], color=SLATE, s=30, zorder=6)

# Spinodal (unstable) segment for T3 = 0.87: dP/dv = 0 -> 4 T3 v^3 - 9 v^2 + 6 v - 1 = 0
roots_s = np.roots([4 * T3, -9.0, 6.0, -1.0])
real_s = sorted([r.real for r in roots_s if abs(r.imag) < 1e-8 and r.real > 1.0 / 3.0])
vs1, vs2 = real_s[0], real_s[1]

# Exact Maxwell coexistence for T3
sol = root(lambda x: [P_vdw(x[0], T3) - P_vdw(x[1], T3), mu_vdw(x[0], T3) - mu_vdw(x[1], T3)], [0.55, 2.7])
vA, vB = sol.x
Pm = P_vdw(vA, T3)

# Shade forbidden territory (spinodal region where dP/dV > 0)
ax2.axvspan(vs1, vs2, color=OCHRE, alpha=0.18, zorder=1)
v_spin = np.linspace(vs1, vs2, 150)
ax2.plot(v_spin, P_vdw(v_spin, T3), color=OCHRE, lw=2.8, zorder=4)

# Horizontal transition tie-line
ax2.plot([vA, vB], [Pm, Pm], color=NAVY, lw=1.5, ls=":", zorder=5)
ax2.scatter([vA, vB], [Pm, Pm], color=NAVY, s=26, zorder=6)
ax2.plot([vA, vA], [0.0, Pm], color=SLATE, lw=0.85, ls=":")
ax2.plot([vB, vB], [0.0, Pm], color=SLATE, lw=0.85, ls=":")
ax2.plot([0.35, vA], [Pm, Pm], color=SLATE, lw=0.85, ls=":")

ax2.text(
    1.72, 0.14,
    heb(r"אזור אסור" + "\n" + r"$(\partial P/\partial V > 0)$"),
    color="#8A4B18", fontsize=8.3, ha="center", va="bottom",
    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=OCHRE, lw=0.6, alpha=0.90),
    zorder=6,
)

ax2.set_xticks([vA, 1.0, vB])
ax2.set_xticklabels([r"$V_\alpha$", r"$V_c$", r"$V_\beta$"], fontsize=8.8)
ax2.set_yticks([Pm, 1.0])
ax2.set_yticklabels([r"$\tilde{P}$", r"$P_c$"], fontsize=8.8)
ax2.set_xlim(0.35, 3.8)
ax2.set_ylim(0.0, 2.05)
ax2.set_xlabel(heb(r"נפח $V$"))
ax2.set_ylabel(heb(r"לחץ $P$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ איזותרמות ואן דר ואלס"), pad=8)
ax2.legend(loc="upper right", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.2)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
