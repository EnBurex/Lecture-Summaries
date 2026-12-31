from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 2.55), dpi=150)

# --- Panel (a): 1D Gradient Descent on f(x)=x^2 for different eta ---
x = np.linspace(-1.35, 1.38, 300)
ax1.plot(x, x**2, color=NAVY, lw=1.8, zorder=2)

xs_good = [1.0 * (0.6**k) for k in range(6)]
ys_good = [v**2 for v in xs_good]
ax1.plot(xs_good, ys_good, "o-", color=OCHRE, lw=1.4, ms=4.2, zorder=5,
         label=heb("$\\eta = 0.2$ (התכנסות חלקה)"))

xs_bad = [1.0, -1.1, 1.21]
ys_bad = [v**2 for v in xs_bad]
ax1.plot(xs_bad, ys_bad, "s--", color=BURGUNDY, lw=1.25, ms=4.0, zorder=4,
         label=heb("$\\eta = 1.05$ (התבדרות)"))

ax1.text(1.10, 0.80, "$x_0$", color=SLATE, ha="left", fontsize=9.0)
ax1.text(0.68, 0.36 - 0.17, "$x_1$", color=OCHRE, ha="left", fontsize=8.8)
ax1.text(0.42, 0.13 - 0.18, "$x_2$", color=OCHRE, ha="left", fontsize=8.8)

ax1.set_xlim(-1.35, 1.42)
ax1.set_ylim(-0.18, 2.08)
ax1.set_xlabel("$x$")
ax1.set_ylabel("$f(x)=x^2$")
ax1.set_title(heb("(a) השפעת קצב הלמידה $\\eta$"))
ax1.legend(loc="upper center", frameon=True, framealpha=0.95, fontsize=7.8)
ax1.grid(True, alpha=0.22)

# --- Panel (b): 2D Gradient Descent on anisotropic potential f(x,y) = x^2 + 4y^2 ---
xg = np.linspace(-2.3, 2.3, 220)
yg = np.linspace(-1.65, 1.65, 220)
X, Y = np.meshgrid(xg, yg)
Z = X**2 + 4.0 * Y**2
levels = [0.25, 0.8, 1.8, 3.2, 5.2, 7.8]
ax2.contour(X, Y, Z, levels=levels, colors=[SLATE], linewidths=0.85, alpha=0.65)

p = np.array([1.9, 0.9])
eta2 = 0.18
pts2 = [p.copy()]
for _ in range(12):
    grad = np.array([2.0 * p[0], 8.0 * p[1]])
    p = p - eta2 * grad
    pts2.append(p.copy())
pts2 = np.array(pts2)

ax2.plot(pts2[:, 0], pts2[:, 1], "o-", color=BURGUNDY, lw=1.4, ms=3.4, zorder=5,
         label=heb("מסלול $-\\eta\\nabla f$"))
ax2.scatter([0], [0], color=NAVY, s=34, zorder=6)
ax2.text(1.88, 1.10, "$\\mathbf{x}_0$", color=BURGUNDY, ha="center", fontsize=9.0)
ax2.annotate(
    heb("מינימום"),
    xy=(0.0, 0.0),
    xytext=(-1.28, -1.05),
    color=NAVY,
    fontsize=8.3,
    ha="center",
    bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85),
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=6),
)

ax2.set_xlim(-2.25, 2.25)
ax2.set_ylim(-1.60, 1.60)
ax2.set_xlabel("$x$")
ax2.set_ylabel("$y$")
ax2.set_title(heb("(b) קווי שווה-גובה וירידת גרדיאנט"))
ax2.legend(loc="lower right", frameon=True, framealpha=0.95, fontsize=7.8)
ax2.grid(True, alpha=0.18)

fig.align_xlabels()
fig.tight_layout(w_pad=1.5)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
