from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.6, fig_height=3.1)

fig = plt.figure(figsize=(6.6, 3.1))
ax1 = fig.add_subplot(1, 2, 1, projection="3d")
ax2 = fig.add_subplot(1, 2, 2)
fig.subplots_adjust(wspace=0.40)

# Construct two smooth concave chemical potential surfaces mu_A(T, P) (liquid) and mu_B(T, P) (gas)
# Properties: dmu/dT = -s < 0, dmu/dP = v > 0, d2mu/dT2 < 0, d2mu/dP2 < 0
# Phase A (liquid): smaller entropy s_A, smaller volume v_A
# Phase B (gas): larger entropy s_B > s_A, larger volume v_B > v_A
# Intersection mu_A(T,P) = mu_B(T,P) yields a rising coexistence curve P_coex(T)!
T_grid = np.linspace(0.6, 1.8, 70)
P_grid = np.linspace(0.2, 2.0, 70)
TT, PP = np.meshgrid(T_grid, P_grid)

def mu_A(T, P):
    return 1.60 - 0.55 * T - 0.08 * T**2 + 0.35 * P - 0.04 * P**2

def mu_B(T, P):
    return 2.35 - 1.45 * T - 0.12 * T**2 + 1.05 * P - 0.10 * P**2

Z_A = mu_A(TT, PP)
Z_B = mu_B(TT, PP)

# Stable equilibrium surface is lower envelope min(mu_A, mu_B)
Z_A_stable = np.where(Z_A <= Z_B, Z_A, np.nan)
Z_B_stable = np.where(Z_B <= Z_A, Z_B, np.nan)

ax1.plot_surface(TT, PP, Z_A_stable, color=NAVY, alpha=0.72, rstride=3, cstride=3, edgecolor="#0E2540", lw=0.25)
ax1.plot_surface(TT, PP, Z_B_stable, color=OCHRE, alpha=0.72, rstride=3, cstride=3, edgecolor="#8A4B18", lw=0.25)

# Solve exact intersection curve P_coex(T) where mu_A(T, P) = mu_B(T, P)
# 0.06 P^2 - 0.70 P + (0.90 T + 0.04 T^2 - 0.75) = 0
T_c_vals = np.linspace(0.75, 1.78, 120)
c_quad = 0.90 * T_c_vals + 0.04 * T_c_vals**2 - 0.75
disc = 0.70**2 - 4 * 0.06 * c_quad
valid = disc >= 0
T_line = T_c_vals[valid]
P_line = (0.70 - np.sqrt(disc[valid])) / (2 * 0.06)
in_box = (P_line >= 0.2) & (P_line <= 2.0)
T_line, P_line = T_line[in_box], P_line[in_box]
Z_line = mu_A(T_line, P_line)

ax1.plot(T_line, P_line, Z_line, color=BURGUNDY, lw=2.5, zorder=10)
# Faint projection onto bottom plane
z_floor = -0.35
ax1.plot(T_line, P_line, np.full_like(T_line, z_floor), color=BURGUNDY, lw=1.2, ls="--", alpha=0.75)

ax1.text2D(0.45, 0.78, heb(r"פאזה $A$"), transform=ax1.transAxes, color=NAVY, fontsize=9.0, ha="center",
           bbox=dict(boxstyle="round,pad=0.16", fc="white", ec=NAVY, lw=0.5, alpha=0.92), zorder=20)
ax1.text2D(0.55, 0.34, heb(r"פאזה $B$"), transform=ax1.transAxes, color="#8A4B18", fontsize=9.0, ha="center",
           bbox=dict(boxstyle="round,pad=0.16", fc="white", ec=OCHRE, lw=0.5, alpha=0.92), zorder=20)

ax1.set_xlabel(r"$T$", labelpad=0)
ax1.set_ylabel(r"$P$", labelpad=0)
ax1.set_zlabel(r"$\mu(T,P)$", labelpad=-2)
ax1.set_xticks([])
ax1.set_yticks([])
ax1.set_zticks([])
ax1.set_zlim(z_floor, 2.25)
ax1.view_init(elev=25, azim=-52)
ax1.set_title(heb(r"$\mathrm{(a)}$ חיתוך יריעות $\mu_A$ ו-$\mu_B$"), pad=2)

# --- Panel (b): 2D (T, P) phase diagram and Clausius-Clapeyron ---
ax2.plot(T_line, P_line, color=BURGUNDY, lw=2.2, label=heb(r"קו דו-קיום $(\mu_A = \mu_B)$"))

# Highlight two neighboring points along the coexistence line
idx1 = 52
idx2 = 76
t1, p1 = T_line[idx1], P_line[idx1]
t2, p2 = T_line[idx2], P_line[idx2]
ax2.scatter([t1, t2], [p1, p2], color=NAVY, s=30, zorder=6)

# Infinitesimal displacement triangle (dT, dP)
ax2.plot([t1, t2], [p1, p1], color=SLATE, ls="--", lw=1.1)
ax2.plot([t2, t2], [p1, p2], color=SLATE, ls="--", lw=1.1)
ax2.text(0.5 * (t1 + t2), p1 - 0.08, r"$dT$", color=SLATE, ha="center", va="top", fontsize=9.5)
ax2.text(t2 + 0.04, 0.5 * (p1 + p2), r"$dP$", color=SLATE, ha="left", va="center", fontsize=9.5)

# Labels for Phase A and Phase B
ax2.text(0.95, 1.42, heb(r"פאזה $A$ (נוזל)"), color=NAVY, ha="center", fontsize=9.5, fontweight="bold")
ax2.text(1.48, 0.58, heb(r"פאזה $B$ (גז)"), color=OCHRE, ha="center", fontsize=9.5, fontweight="bold")

# Clausius-Clapeyron callout box
ax2.text(
    0.84, 1.88,
    r"$\frac{dP}{dT} = \frac{s_B - s_A}{v_B - v_A}$",
    color=BURGUNDY, fontsize=10.5, ha="left", va="top",
    bbox=dict(boxstyle="round,pad=0.25", fc="#FCF4F4", ec=BURGUNDY, lw=0.8),
)

ax2.set_xlim(0.72, 1.82)
ax2.set_ylim(0.18, 2.05)
ax2.set_xticks([])
ax2.set_yticks([])
ax2.set_xlabel(heb(r"טמפרטורה $T$"))
ax2.set_ylabel(heb(r"לחץ $P$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ קו הדו-קיום במישור $P$–$T$"), pad=8)
ax2.legend(loc="lower right", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.3)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
