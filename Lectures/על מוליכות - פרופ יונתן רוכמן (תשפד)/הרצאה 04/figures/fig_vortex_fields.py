#!/usr/bin/env python3
"""Superfluid vortex phase configurations for winding numbers n = +1, -1, and +2."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=9.8)

fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.55))

configs = [
    (1, heb(r"(א) מערבולת $n = +1$"), NAVY, True),
    (-1, heb(r"(ב) אנטי-מערבולת $n = -1$"), BURGUNDY, False),
    (2, heb(r"(ג) מערבולת כפולה $n = +2$"), OCHRE, True),
]

radii = [0.46, 0.86]
n_angles = [8, 14]
arc_r = 1.08

for ax, (n, title, col, ccw) in zip(axes, configs):
    t = np.linspace(0, 2 * np.pi, 240)
    ax.plot(arc_r * np.cos(t), arc_r * np.sin(t), color="#CBD5E1", lw=0.95, ls="--", zorder=1)

    xs, ys, us, vs = [], [], [], []
    for r, na in zip(radii, n_angles):
        phis = np.linspace(0, 2 * np.pi, na, endpoint=False)
        for phi in phis:
            theta = n * phi
            xs.append(r * np.cos(phi))
            ys.append(r * np.sin(phi))
            us.append(np.cos(theta))
            vs.append(np.sin(theta))
    ax.quiver(
        xs,
        ys,
        us,
        vs,
        color=col,
        pivot="mid",
        scale=9.8,
        width=0.011,
        headwidth=3.8,
        headlength=4.5,
        zorder=3,
    )

    ax.plot(0, 0, "o", color="white", mec=col, mew=1.8, ms=6.2, zorder=5)
    ax.plot(0, 0, "o", color=col, ms=2.2, zorder=6)

    # Exact circular arc lying strictly ON the dashed circle r = 1.08
    if ccw:
        ang_arc = np.linspace(np.deg2rad(28), np.deg2rad(106), 80)
        tip_ang = np.deg2rad(113)
        prev_ang = np.deg2rad(102)
    else:
        ang_arc = np.linspace(np.deg2rad(112), np.deg2rad(34), 80)
        tip_ang = np.deg2rad(27)
        prev_ang = np.deg2rad(38)

    ax.plot(arc_r * np.cos(ang_arc), arc_r * np.sin(ang_arc), color=SLATE, lw=1.6, zorder=4)
    ax.annotate(
        "",
        xy=(arc_r * np.cos(tip_ang), arc_r * np.sin(tip_ang)),
        xytext=(arc_r * np.cos(prev_ang), arc_r * np.sin(prev_ang)),
        arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=1.6, mutation_scale=10.5, shrinkA=0, shrinkB=0),
        zorder=5,
    )
    # Place J tightly close to the circular arc midpoint (angle 68 deg)
    mid_ang = np.deg2rad(68)
    ax.text(
        (arc_r + 0.14) * np.cos(mid_ang),
        (arc_r + 0.14) * np.sin(mid_ang),
        r"$\mathbf{J}$",
        fontsize=9.2,
        color=SLATE,
        ha="center",
        va="bottom",
    )

    # Use d l . grad theta on the left of the equation with thin space after \oint
    if n == 1:
        sub = r"$\oint\;\, d\mathbf{l}\cdot\nabla\theta = +2\pi$"
    elif n == -1:
        sub = r"$\oint\;\, d\mathbf{l}\cdot\nabla\theta = -2\pi$"
    else:
        sub = r"$\oint\;\, d\mathbf{l}\cdot\nabla\theta = +4\pi$"
    ax.text(0.0, -1.28, sub, ha="center", va="top", fontsize=9.0, color=col)

    ax.set_xlim(-1.32, 1.32)
    ax.set_ylim(-1.58, 1.40)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9.8, pad=4)

fig.tight_layout(w_pad=0.8)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
