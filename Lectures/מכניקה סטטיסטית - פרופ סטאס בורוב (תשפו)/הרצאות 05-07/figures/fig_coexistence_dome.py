from pathlib import Path
import numpy as np
from scipy.optimize import root
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.05)

def P_vdw(v, T):
    return 8.0 * T / (3.0 * v - 1.0) - 3.0 / (v ** 2)

def f_vdw(v, T):
    return -(8.0 / 3.0) * T * np.log(3.0 * v - 1.0) - 3.0 / v

def mu_vdw(v, T):
    return f_vdw(v, T) + P_vdw(v, T) * v

# Compute exact binodal V_A(T), V_B(T), P(T) for reduced T in [0.80, 0.999]
T_vals = np.concatenate([
    np.linspace(0.80, 0.985, 55),
    np.linspace(0.987, 0.9992, 25),
])
vA_list, vB_list, P_list = [], [], []
guess = [0.517, 4.17]
for T in T_vals:
    sol = root(lambda x: [P_vdw(x[0], T) - P_vdw(x[1], T), mu_vdw(x[0], T) - mu_vdw(x[1], T)], guess)
    vA, vB = sol.x
    vA_list.append(vA)
    vB_list.append(vB)
    P_list.append(P_vdw(vA, T))
    guess = [vA, vB]

vA_arr = np.array(vA_list)
vB_arr = np.array(vB_list)
P_arr = np.array(P_list)

# Full binodal curve passing smoothly through critical point (1, 1)
v_binodal = np.concatenate([vA_arr, [1.0], vB_arr[::-1]])
T_binodal = np.concatenate([T_vals, [1.0], T_vals[::-1]])

# Exact spinodal curve: dP/dv = 0 => T_s(v) = (3v - 1)^2 / (4 v^3)
v_sp = np.linspace(0.61, 2.15, 300)
T_sp = (3.0 * v_sp - 1.0) ** 2 / (4.0 * v_sp ** 3)
m_sp = T_sp >= 0.80

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.05))
fig.subplots_adjust(wspace=0.28)

# --- Panel (a): Exact T-V Coexistence Dome ---
ax1.fill_betweenx(T_vals, vA_arr, vB_arr, color=OCHRE, alpha=0.14)
ax1.plot(v_binodal, T_binodal, color=NAVY, lw=2.1, label=heb(r"עקומת דו-קיום $V_A(T), V_B(T)$"))
ax1.plot(v_sp[m_sp], T_sp[m_sp], color=BURGUNDY, lw=1.4, ls="--", label=heb(r"גבול הספינודה $(\partial P/\partial V = 0)$"))

# Horizontal tie-lines at T1, T2, T3
for T_mark, lbl in [(0.84, r"$T_1$"), (0.90, r"$T_2$"), (0.95, r"$T_3$")]:
    idx = np.argmin(np.abs(T_vals - T_mark))
    va, vb = vA_arr[idx], vB_arr[idx]
    ax1.plot([va, vb], [T_vals[idx], T_vals[idx]], color=SLATE, lw=1.0, ls=":")
    ax1.scatter([va, vb], [T_vals[idx], T_vals[idx]], color=NAVY, s=18, zorder=5)

# Critical point
ax1.scatter([1.0], [1.0], color=BURGUNDY, s=42, zorder=7)
ax1.plot([0.05, 1.0], [1.0, 1.0], color=BURGUNDY, ls=":", lw=0.9)
ax1.annotate(
    heb(r"נקודה קריטית $(V_c, T_c)$"),
    xy=(1.0, 1.003), xytext=(1.50, 1.022),
    color=BURGUNDY, fontsize=8.2, ha="center", va="bottom",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.85, shrinkB=5),
)

ax1.text(0.32, 0.94, heb(r"פאזה $A$" + "\n" + r"(נוזל)"), color=NAVY, fontsize=7.6, ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.82), zorder=6)
ax1.text(3.38, 0.92, heb(r"פאזה $B$" + "\n" + r"(גז)"), color=NAVY, fontsize=8.3, ha="center", va="center")
ax1.text(
    1.85, 0.822, heb(r"אזור אסור לפאזה אחידה"),
    color="#8A4B18", fontsize=7.9, ha="center", va="center",
    bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.85),
    zorder=6,
)

ax1.set_xlim(0.0, 4.15)
ax1.set_ylim(0.80, 1.11)
ax1.set_xlabel(heb(r"נפח מצומצם $V/V_c$"))
ax1.set_ylabel(heb(r"טמפרטורה מצומצמת $T/T_c$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ כיפת הדו-קיום במישור $T$–$V$"), pad=8)
ax1.legend(loc="upper right", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=7.6)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# --- Panel (b): Exact P-T Coexistence Curve terminating at (T_c, P_c) ---
ax2.plot(np.append(T_vals, 1.0), np.append(P_arr, 1.0), color=NAVY, lw=2.2, label=heb(r"קו מעבר מסדר ראשון"))
ax2.scatter([1.0], [1.0], color=BURGUNDY, s=46, zorder=7, label=heb(r"נקודה קריטית (סדר שני)"))

# Dashed guides to (T_c, P_c)
ax2.plot([1.0, 1.0], [0.3, 1.0], color=SLATE, ls=":", lw=0.9)
ax2.plot([0.80, 1.0], [1.0, 1.0], color=SLATE, ls=":", lw=0.9)

ax2.text(0.86, 0.85, heb(r"פאזה $A$ (נוזל)"), color=NAVY, fontsize=9.0, ha="center")
ax2.text(0.95, 0.50, heb(r"פאזה $B$ (גז)"), color=OCHRE, fontsize=9.0, ha="center")
ax2.text(1.06, 1.07, heb(r"זורם על-קריטי"), color=SLATE, fontsize=8.5, ha="center")

ax2.set_xlim(0.80, 1.12)
ax2.set_ylim(0.35, 1.18)
ax2.set_xlabel(heb(r"טמפרטורה מצומצמת $T/T_c$"))
ax2.set_ylabel(heb(r"לחץ מצומצם $P/P_c$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ קו הדו-קיום $P(T)$ מואן דר ואלס"), pad=8)
ax2.legend(loc="lower right", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=7.8)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
