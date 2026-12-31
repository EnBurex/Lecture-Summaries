from pathlib import Path
import numpy as np
from scipy.optimize import root, brentq
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.0, fig_height=4.8)

# Exact reduced van der Waals model at T/T_c = 0.85 (positive pressure everywhere, clear non-convex bulge)
T_r = 0.85

def P_vdw(v):
    return 8.0 * T_r / (3.0 * v - 1.0) - 3.0 / (v ** 2)

def f_vdw(v):
    return -(8.0 / 3.0) * T_r * np.log(3.0 * v - 1.0) - 3.0 / v

def mu_vdw(v):
    return f_vdw(v) + P_vdw(v) * v

sol = root(lambda x: [P_vdw(x[0]) - P_vdw(x[1]), mu_vdw(x[0]) - mu_vdw(x[1])], [0.55, 3.1])
vA, vB = sol.x
Pm = P_vdw(vA)
fA, fB = f_vdw(vA), f_vdw(vB)

# Middle crossing v_mid where P_vdw(v) == Pm between vA and vB
roots_s = np.roots([4 * T_r, -9.0, 6.0, -1.0])
real_s = sorted([r.real for r in roots_s if abs(r.imag) < 1e-8 and r.real > 1.0 / 3.0])
vs1, vs2 = real_s[0], real_s[1]
v_mid = brentq(lambda v: P_vdw(v) - Pm, vs1, vs2)

v_grid = np.linspace(0.47, 3.75, 700)
f_vals = f_vdw(v_grid)
P_vals = P_vdw(v_grid)

# Compute tight dynamic y-limits for F(V)
f_min = float(np.min(f_vals))
f_max = float(np.max(f_vals[v_grid >= 0.48]))
y_low = f_min - 0.16 * (f_max - f_min)
y_high = f_max + 0.10 * (f_max - f_min)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.0, 4.8), sharex=True, gridspec_kw={"height_ratios": [1.05, 1.0]})
fig.subplots_adjust(hspace=0.18)

# --- Top Panel (a): Helmholtz Free Energy F(V) and Common Tangent ---
m_left = v_grid <= vA
m_mid = (v_grid >= vA) & (v_grid <= vB)
m_right = v_grid >= vB

ax1.plot(v_grid[m_left], f_vals[m_left], color=NAVY, lw=2.1, label=heb(r"ענפים יציבים של $F(V)$"))
ax1.plot(v_grid[m_right], f_vals[m_right], color=NAVY, lw=2.1)
ax1.plot(v_grid[m_mid], f_vals[m_mid], color=BURGUNDY, lw=1.8, ls="--", label=heb(r"מקטע לא-קמור (לולאת ואן דר ואלס)"))
ax1.plot([vA, vB], [fA, fB], color=OCHRE, lw=2.2, zorder=5, label=heb(r"משיק משותף בשיפוע $-P$"))
ax1.scatter([vA, vB], [fA, fB], color=NAVY, s=36, zorder=6)

# Vertical guides down to bottom panel
for xv, yv in [(vA, fA), (vB, fB)]:
    ax1.plot([xv, xv], [y_low, yv], color=SLATE, ls=":", lw=0.95)

# Slope label placed cleanly in the open area below the tangent line
v_mid_tan = 0.5 * (vA + vB)
f_mid_tan = 0.5 * (fA + fB)
ax1.annotate(
    heb(r"שיפוע $-P = \frac{F_B - F_A}{V_B - V_A}$"),
    xy=(v_mid_tan - 0.10, f_mid_tan + 0.04),
    xytext=(v_mid_tan - 0.48, f_mid_tan - 0.42),
    color="#8A4B18", fontsize=8.8, ha="center", va="top",
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.0, shrinkB=4),
)

ax1.set_ylim(y_low, y_high)
ax1.set_yticks([])
ax1.set_ylabel(heb(r"אנרגיה חופשית $F(V)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ בניית המשיק המשותף באנרגיית הלמהולץ $(T/T_c = 0.85)$"), pad=6)
ax1.legend(loc="upper right", frameon=True, framealpha=0.93, edgecolor="#D5DCE2", fontsize=8.2)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# --- Bottom Panel (b): Aligned P(V) and Equal-Area Maxwell Construction ---
ax2.plot(v_grid[m_left], P_vals[m_left], color=NAVY, lw=2.1)
ax2.plot(v_grid[m_right], P_vals[m_right], color=NAVY, lw=2.1)
ax2.plot(v_grid[m_mid], P_vals[m_mid], color=BURGUNDY, lw=1.8, ls="--")
ax2.plot([vA, vB], [Pm, Pm], color=OCHRE, lw=2.2, zorder=5, label=heb(r"ישר הדו-קיום $P = \mathrm{const}$"))
ax2.scatter([vA, vB], [Pm, Pm], color=NAVY, s=36, zorder=6)

# Fill equal-area lobes
v_lobe1 = np.linspace(vA, v_mid, 200)
v_lobe2 = np.linspace(v_mid, vB, 200)
ax2.fill_between(v_lobe1, P_vdw(v_lobe1), Pm, color=NAVY, alpha=0.22, label=heb(r"שטחים שווים $(A_1 = A_2)$"))
ax2.fill_between(v_lobe2, Pm, P_vdw(v_lobe2), color=OCHRE, alpha=0.28)

# Lobe labels cleanly inside the shaded areas
ax2.text(0.75, 0.31, r"$A_1$", color=NAVY, fontsize=9.8, fontweight="bold", ha="center", va="center")
ax2.text(1.75, 0.56, r"$A_2$", color="#8A4B18", fontsize=9.8, fontweight="bold", ha="center", va="center")

# Vertical guides and horizontal P guide
for xv in [vA, vB]:
    ax2.plot([xv, xv], [0.0, 1.32], color=SLATE, ls=":", lw=0.95)
ax2.plot([0.42, vA], [Pm, Pm], color=SLATE, ls=":", lw=0.95)

ax2.text(
    2.58, 1.06,
    r"$\int_{V_A}^{V_B} P\,dV = P(V_B - V_A)$",
    color=NAVY, fontsize=9.8, ha="center", va="center",
    bbox=dict(boxstyle="round,pad=0.25", fc="#F2F6FB", ec=NAVY, lw=0.75),
)

ax2.set_xlim(0.42, 3.75)
ax2.set_ylim(0.0, 1.30)
ax2.set_xticks([vA, vB])
ax2.set_xticklabels([r"$V_A$", r"$V_B$"], fontsize=9.8)
ax2.set_yticks([Pm])
ax2.set_yticklabels([r"$P$"], fontsize=9.8)
ax2.set_xlabel(heb(r"נפח $V$"))
ax2.set_ylabel(heb(r"לחץ $P(V)$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ בניית מקסוול ושוויון השטחים במישור $P$–$V$"), pad=6)
ax2.legend(loc="lower right", frameon=True, framealpha=0.93, edgecolor="#D5DCE2", fontsize=8.2)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.align_ylabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
