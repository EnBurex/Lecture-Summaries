"""Computed 3D Weyl cones with helical spin-momentum locking (chi vs eta)."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from mpl_toolkits.mplot3d import proj3d

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10.5,
    "axes.labelsize": 11,
    "axes.titlesize": 11.5,
})


def draw_cone_panel(ax, title, upper_outward=True):
    # Cone surface E = +- sqrt(px^2 + py^2)
    r = np.linspace(0, 1.0, 40)
    theta = np.linspace(0, 2 * np.pi, 80)
    R, TH = np.meshgrid(r, theta)
    X = R * np.cos(TH)
    Y = R * np.sin(TH)

    # Upper cone (E > 0) in Navy, lower cone (E < 0) in Burgundy
    ax.plot_surface(X, Y, R, color=NAVY, alpha=0.22, edgecolor="none", shade=True)
    ax.plot_surface(X, Y, -R, color=BURGUNDY, alpha=0.20, edgecolor="none", shade=True)

    # Rim ellipses at E = +1 and E = -1
    th_rim = np.linspace(0, 2 * np.pi, 200)
    ax.plot(np.cos(th_rim), np.sin(th_rim), np.ones_like(th_rim), color=NAVY, lw=1.4)
    ax.plot(np.cos(th_rim), np.sin(th_rim), -np.ones_like(th_rim), color=BURGUNDY, lw=1.4)

    # Subtle meridian lines
    for phi in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        ax.plot([0, np.cos(phi)], [0, np.sin(phi)], [0, 1.0], color=NAVY, lw=0.45, alpha=0.45)
        ax.plot([0, np.cos(phi)], [0, np.sin(phi)], [0, -1.0], color=BURGUNDY, lw=0.45, alpha=0.45)

    # Coordinate axes through origin
    ax.plot([-1.35, 1.35], [0, 0], [0, 0], color=SLATE, lw=0.9, ls="-")
    ax.plot([0, 0], [-1.35, 1.35], [0, 0], color=SLATE, lw=0.9, ls="-")
    ax.plot([0, 0], [0, 0], [-1.35, 1.42], color="#222222", lw=1.0)

    # Radial spin arrows on E = +1 and E = -1 rims (in pz = 0 plane, spin is radial!)
    angles = np.linspace(0, 2 * np.pi, 10, endpoint=False) + 0.18
    r_base = 1.0
    arrow_len = 0.34
    s_up = 1.0 if upper_outward else -1.0
    s_dn = -s_up

    for phi in angles:
        ux, uy = np.cos(phi), np.sin(phi)
        # Upper rim
        ax.quiver(
            r_base * ux, r_base * uy, 1.0,
            s_up * arrow_len * ux, s_up * arrow_len * uy, 0.0,
            color=NAVY, lw=1.4, arrow_length_ratio=0.38, normalize=False,
        )
        # Lower rim
        ax.quiver(
            r_base * ux, r_base * uy, -1.0,
            s_dn * arrow_len * ux, s_dn * arrow_len * uy, 0.0,
            color=BURGUNDY, lw=1.4, arrow_length_ratio=0.38, normalize=False,
        )

    # Clean axis labels in 3D coordinates
    ax.text(1.48, 0.0, -0.05, r"$p_x$", color="#222222", fontsize=11, ha="center")
    ax.text(0.0, 1.50, -0.05, r"$p_y$", color="#222222", fontsize=11, ha="center")
    ax.text(0.0, 0.0, 1.54, r"$p_0 = E$", color="#222222", fontsize=11, ha="center")

    # Branch tags
    up_tag = r"$E = +|\vec{p}|,\; \vec{\sigma}\cdot\hat{p} = +1$" if upper_outward else r"$E = +|\vec{p}|,\; \vec{\sigma}\cdot\hat{p} = -1$"
    dn_tag = r"$E = -|\vec{p}|,\; \vec{\sigma}\cdot\hat{p} = -1$" if upper_outward else r"$E = -|\vec{p}|,\; \vec{\sigma}\cdot\hat{p} = +1$"
    ax.text2D(0.50, 0.90, up_tag, transform=ax.transAxes, color=NAVY, fontsize=9.5, ha="center",
              bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
    ax.text2D(0.50, 0.04, dn_tag, transform=ax.transAxes, color=BURGUNDY, fontsize=9.5, ha="center",
              bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))

    ax.set_xlim(-1.45, 1.45)
    ax.set_ylim(-1.45, 1.45)
    ax.set_zlim(-1.42, 1.50)
    ax.set_box_aspect((1, 1, 1.05))
    ax.view_init(elev=19, azim=35)
    ax.set_axis_off()
    ax.set_title(title, pad=2, color="#1A1A1A", fontweight="bold")


fig = plt.figure(figsize=(8.4, 4.1))
ax1 = fig.add_subplot(121, projection="3d")
ax2 = fig.add_subplot(122, projection="3d")

draw_cone_panel(ax1, r"Right-handed Weyl ($\chi$): $(p_0 - \vec{\sigma}\cdot\vec{p})\chi = 0$", upper_outward=True)
draw_cone_panel(ax2, r"Left-handed Weyl ($\eta$): $(p_0 + \vec{\sigma}\cdot\vec{p})\eta = 0$", upper_outward=False)

fig.subplots_adjust(left=0.01, right=0.99, bottom=0.02, top=0.92, wspace=0.02)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
print(f"Saved {out}")
