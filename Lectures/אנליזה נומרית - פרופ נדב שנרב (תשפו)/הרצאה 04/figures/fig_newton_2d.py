from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, ax = plt.subplots(figsize=(6.0, 2.18), dpi=150)

theta = np.linspace(0, 2 * np.pi, 400)
ax.plot(3.0 * np.cos(theta), 3.0 * np.sin(theta), color=NAVY, lw=1.7,
        label=heb("$f(x,y)=x^2+y^2-9=0$"))
ax.plot(np.sqrt(8.0) * np.cos(theta), np.sqrt(12.0) * np.sin(theta), color=BURGUNDY,
        lw=1.7, ls="--", label=heb("$g(x,y)=3x^2+2y^2-24=0$"))

rx, ry = np.sqrt(6.0), np.sqrt(3.0)
ax.scatter([rx, -rx, -rx, rx], [ry, ry, -ry, -ry], color=NAVY, edgecolor="white",
           lw=0.8, s=38, zorder=6, label=heb("שורשים משותפים"))

def F2(v):
    x, y = v
    return np.array([x**2 + y**2 - 9.0, 3 * x**2 + 2 * y**2 - 24.0])

def J2(v):
    x, y = v
    return np.array([[2 * x, 2 * y], [6 * x, 4 * y]])

v = np.array([1.2, 2.8])
traj = [v.copy()]
for _ in range(4):
    v = v + np.linalg.solve(J2(v), -F2(v))
    traj.append(v.copy())
traj = np.array(traj)

ax.plot(traj[:, 0], traj[:, 1], "o-", color=OCHRE, lw=1.5, ms=3.6, zorder=7,
        label=heb("מסלול ניוטון–רפסון"))

# Clean non-overlapping label placements strictly inside axes
ax.annotate(
    "$(x_0, y_0)$",
    xy=(traj[0, 0], traj[0, 1]),
    xytext=(2.35, 3.25),
    color=OCHRE,
    fontsize=8.3,
    ha="left",
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=0.9, shrinkB=5),
)
ax.text(traj[1, 0] + 0.08, traj[1, 1] - 0.65, "$(x_1, y_1)$", color=OCHRE, ha="left", fontsize=8.3)
ax.annotate(
    "$(\\sqrt{6},\\,\\sqrt{3})$",
    xy=(rx, ry),
    xytext=(-0.85, 0.72),
    color=NAVY,
    fontsize=8.3,
    ha="center",
    bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85),
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9, shrinkB=6),
)

ax.axhline(0, color=SLATE, lw=0.7, alpha=0.55)
ax.axvline(0, color=SLATE, lw=0.7, alpha=0.55)
ax.set_aspect("equal", adjustable="box")
ax.set_xlim(-3.75, 6.05)
ax.set_ylim(-3.85, 3.95)
ax.set_xlabel("$x$")
ax.set_ylabel("$y$")
ax.set_title(heb("חיתוך עקומות אפס בניוטון–רפסון הדו-ממדי"))
ax.legend(bbox_to_anchor=(1.03, 0.5), loc="center left", frameon=True, framealpha=0.95, fontsize=8.2)
ax.grid(True, alpha=0.22)

fig.tight_layout()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
