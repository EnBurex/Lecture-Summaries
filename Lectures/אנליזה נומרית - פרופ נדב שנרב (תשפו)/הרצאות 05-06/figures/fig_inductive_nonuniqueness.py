"""Figure 1: Inductive non-uniqueness in Ohm's law and least-squares linear regression."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.75)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.75))
fig.subplots_adjust(wspace=0.30)

# --- Panel (a): Non-uniqueness of fitting finite measurements ---
V = np.linspace(0.0, 3.4, 600)
V_pts = np.array([1.0, 2.0, 3.0])
I_pts = V_pts / 2.0

ax1.plot(V, V / 2.0, color=NAVY, linestyle="--", linewidth=1.8,
         label=heb(r"$I = V/2$"))
ax1.plot(V, V / 2.0 + np.sin(2.0 * np.pi * V), color=BURGUNDY, linewidth=1.4,
         label=heb(r"$I = V/2 + \sin(2\pi V)$"))
ax1.plot(V, (V / 2.0) * np.cos(2.0 * np.pi * V), color=OCHRE, linestyle="-.", linewidth=1.4,
         label=heb(r"$I = (V/2)\cos(2\pi V)$"))

ax1.scatter(V_pts, I_pts, color=NAVY, edgecolor="white", linewidth=0.8, s=46, zorder=5,
            label=heb("מדידות ראשוניות"))
ax1.scatter([1.5], [0.75], color=BURGUNDY, marker="D", edgecolor="white", linewidth=0.8,
            s=44, zorder=6, label=heb("מדידת ביקורת"))

ax1.annotate(
    heb(r"$V=1.5$"),
    xy=(1.5, 0.75), xytext=(1.50, 2.28),
    ha="center", fontsize=8.8, color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9, shrinkA=2, shrinkB=6),
)

ax1.set_xlim(0, 3.4)
ax1.set_ylim(-1.6, 2.75)
ax1.set_xticks([1, 2, 3])
ax1.set_xlabel(heb(r"מתח $V$"))
ax1.set_ylabel(heb(r"זרם $I$"))
ax1.set_title(heb(r"(a) אי-יחידות התאמה לנתונים סופיים"))
ax1.grid(True)
ax1.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=7.6, handlelength=2.0)

# --- Panel (b): Noisy lab data and least-squares linear regression ---
rng = np.random.default_rng(7)
V_exp = np.array([0.6, 1.1, 1.6, 2.1, 2.6, 3.1])
I_exp = 0.50 * V_exp + rng.normal(0.0, 0.13, size=len(V_exp))
# Exact least-squares slope through the origin: min sum (I_exp - m V)^2
m_opt = np.dot(V_exp, I_exp) / np.dot(V_exp, V_exp)

V_line = np.linspace(0.0, 3.4, 200)
ax2.plot(V_line, m_opt * V_line, color=NAVY, linewidth=2.0,
         label=heb("שיפוע אופטימלי"))
ax2.plot(V_line, 0.74 * V_line, color=BURGUNDY, linestyle="--", linewidth=1.3,
         label=heb(r"$R$ קטן מדי"))
ax2.plot(V_line, 0.30 * V_line, color=OCHRE, linestyle="-.", linewidth=1.3,
         label=heb(r"$R$ גדול מדי"))

# Draw vertical residuals to the optimal line
for v_i, i_i in zip(V_exp, I_exp):
    ax2.plot([v_i, v_i], [i_i, m_opt * v_i], color=SLATE, linewidth=1.0, linestyle=":")

ax2.scatter(V_exp, I_exp, color="black", s=34, zorder=5, label=heb("מדידות עם רעש"))

ax2.set_xlim(0, 3.4)
ax2.set_ylim(0, 2.35)
ax2.set_xticks([0, 1, 2, 3])
ax2.set_xlabel(heb(r"מתח $V$"))
ax2.set_ylabel(heb(r"זרם $I$"))
ax2.set_title(heb(r"(b) רגרסיה ליניארית והפסד ריבועי"))
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.8, handlelength=2.0)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
