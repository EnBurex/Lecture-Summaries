from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=5.8, fig_height=3.2)

x = np.linspace(0.32, 3.85, 600)
# Smooth asymmetric double-well potential: minimum at x_m ~ 1.25, maximum at x_M ~ 2.30, second minimum ~ 3.05
U = 0.55 * (x - 2.15) ** 4 - 1.15 * (x - 2.15) ** 2 + 0.25 * (x - 2.15) + 1.55
dU = 2.20 * (x - 2.15) ** 3 - 2.30 * (x - 2.15) + 0.25

# Exact extrema via roots of dU/dx = 0
roots = np.sort(np.roots([2.20, 0.0, -2.30, 0.25]).real) + 2.15
x_m = roots[0]      # stable local minimum
x_M = roots[1]      # unstable local maximum

x1 = x_m - 0.50     # left of minimum (dU/dx < 0 -> F > 0)
x2 = x_m + 0.58     # between x_m and x_M (dU/dx > 0 -> F < 0)

def eval_U(xv):
    return 0.55 * (xv - 2.15) ** 4 - 1.15 * (xv - 2.15) ** 2 + 0.25 * (xv - 2.15) + 1.55

fig, ax = plt.subplots()
ax.plot(x, U, color=NAVY, lw=2.2, label=heb(r"פוטנציאל מכני $U(x)$"))

# Mark special points and dashed drop lines
pts = [
    (x1, eval_U(x1), r"$x_1$", SLATE),
    (x_m, eval_U(x_m), r"$x_m$", NAVY),
    (x2, eval_U(x2), r"$x_2$", SLATE),
    (x_M, eval_U(x_M), r"$x_M$", BURGUNDY),
]
for xv, yv, lbl, col in pts:
    ax.plot([xv, xv], [0.0, yv], ls="--", lw=0.9, color=SLATE, alpha=0.75)
    ax.scatter([xv], [yv], color=col, s=38, zorder=5)

# Force arrows: F = -dU/dx
# At x1: force right (toward x_m)
ax.annotate(
    "", xy=(x1 + 0.34, eval_U(x1)), xytext=(x1 + 0.04, eval_U(x1)),
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.7, mutation_scale=12),
)
# At x2: force left (toward x_m)
ax.annotate(
    "", xy=(x2 - 0.34, eval_U(x2)), xytext=(x2 - 0.04, eval_U(x2)),
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.7, mutation_scale=12),
)
# Around x_M: destabilizing forces outward
ax.annotate(
    "", xy=(x_M - 0.36, eval_U(x_M) + 0.04), xytext=(x_M - 0.06, eval_U(x_M) + 0.04),
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.7, mutation_scale=12),
)
ax.annotate(
    "", xy=(x_M + 0.36, eval_U(x_M) + 0.04), xytext=(x_M + 0.06, eval_U(x_M) + 0.04),
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.7, mutation_scale=12),
)

# Concise Hebrew annotations
ax.text(
    x_m, eval_U(x_m) - 0.30,
    heb("מינימום יציב\n(כוחות מחזירים)"),
    color=NAVY, ha="center", va="top", fontsize=9.0,
    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
    zorder=7,
)
ax.text(
    x_M, eval_U(x_M) + 0.30,
    heb("מקסימום לא-יציב\n(כוחות מרחיקים)"),
    color=BURGUNDY, ha="center", va="bottom", fontsize=9.2,
)
ax.text(
    0.88, 2.70,
    r"$F = -\frac{dU}{dx}$",
    color=NAVY, ha="left", va="center", fontsize=11.0,
    bbox=dict(boxstyle="round,pad=0.25", fc="#F2F6FB", ec=NAVY, lw=0.7),
)

ax.set_xticks([x1, x_m, x2, x_M])
ax.set_xticklabels([r"$x_1$", r"$x_m$", r"$x_2$", r"$x_M$"])
ax.set_yticks([])
ax.set_xlim(0.25, 3.95)
ax.set_ylim(0.0, 3.25)
ax.set_xlabel(heb(r"קואורדינטה מוכללת $x$"))
ax.set_ylabel(heb(r"אנרגיה פוטנציאלית $U(x)$"))
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(False)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
