"""Figure 1: Intersecting Shankar momentum shells illustrating phase-space collapse.

Panel (a): Generic total momentum P = p1 + p2 != 0. Two thin momentum shells of radius k_F
and thickness 2*Lambda centered at 0 and P intersect only in two small patches of area
O(Lambda^2 / sin(theta_12)), collapsing to forward (direct/exchange) scattering as Lambda/k_F -> 0.

Panel (b): Zero total momentum P = 0 (BCS / Cooper channel). The two momentum shells overlap
completely around the entire Fermi circle, yielding O(2*pi) angular phase space for antipodal pairs.
"""

from pathlib import Path
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Circle, Polygon

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"
GREEN = "#1B7A43"
BLACK = "#111111"

mpl.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10,
    "axes.labelsize": 10.5,
    "axes.titlesize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.8,
})


def draw_annulus(ax, center, r_in, r_out, r_mid, fill_color, edge_color, alpha=0.22):
    """Draw a momentum shell annulus with highlighted Fermi circle."""
    cx, cy = center
    ring = Wedge((cx, cy), r_out, 0, 360, width=(r_out - r_in),
                 facecolor=fill_color, edgecolor="none", alpha=alpha, zorder=1)
    ax.add_patch(ring)
    for r, lw, ls, col in [
        (r_in, 0.9, "-", edge_color),
        (r_out, 0.9, "-", edge_color),
        (r_mid, 1.35, "-", BURGUNDY),
    ]:
        ax.add_patch(Circle((cx, cy), r, facecolor="none", edgecolor=col,
                            linewidth=lw, linestyle=ls, zorder=2))


def compute_intersection_polygon(P, r_in, r_out, upper=True, n_pts=80):
    """Compute exact intersection patch of two annuli centered at (0,0) and (P,0)."""
    # A point (x,y) is at distance r1 from (0,0) and r2 from (P,0):
    # x = (r1^2 - r2^2 + P^2) / (2P), y = +- sqrt(r1^2 - x^2)
    sign = 1.0 if upper else -1.0

    def pt(r1, r2):
        x = (r1**2 - r2**2 + P**2) / (2.0 * P)
        y_sq = max(r1**2 - x**2, 0.0)
        return np.array([x, sign * np.sqrt(y_sq)])

    # Trace 4 curved boundaries of the curvilinear diamond:
    # 1: r1 = r_in, r2 from r_in to r_out
    # 2: r2 = r_out, r1 from r_in to r_out
    # 3: r1 = r_out, r2 from r_out to r_in
    # 4: r2 = r_in, r1 from r_out to r_in
    t = np.linspace(0, 1, n_pts)
    r_vals = r_in + (r_out - r_in) * t
    r_rev = r_out - (r_out - r_in) * t

    pts = []
    for r2 in r_vals:
        pts.append(pt(r_in, r2))
    for r1 in r_vals:
        pts.append(pt(r1, r_out))
    for r2 in r_rev:
        pts.append(pt(r_out, r2))
    for r1 in r_rev:
        pts.append(pt(r1, r_in))
    return np.array(pts)


def main():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.4), gridspec_kw={"width_ratios": [1.35, 1.0]})

    kF = 1.0
    lam = 0.12
    r_in, r_out = kF - lam, kF + lam

    # ===== Panel (a): Generic P = p1 + p2 != 0 =====
    P = 1.18  # Total momentum magnitude along x-axis (0 < P < 2*kF)
    draw_annulus(ax1, (0.0, 0.0), r_in, r_out, kF, SLATE, NAVY, alpha=0.22)
    draw_annulus(ax1, (P, 0.0), r_in, r_out, kF, SLATE, NAVY, alpha=0.22)

    # Exact shaded intersection patches
    poly_up = compute_intersection_polygon(P, r_in, r_out, upper=True)
    poly_dn = compute_intersection_polygon(P, r_in, r_out, upper=False)
    for poly in (poly_up, poly_dn):
        ax1.add_patch(Polygon(poly, closed=True, facecolor=OCHRE, edgecolor=OCHRE,
                              alpha=0.55, linewidth=1.2, zorder=3))

    # Exact Fermi-circle intersection points: x = P/2, y = +- sqrt(kF^2 - (P/2)^2)
    x_int = P / 2.0
    y_int = np.sqrt(kF**2 - x_int**2)

    # Exact dot radius in points (with linewidths=0) so arrowheads kiss the dot's outer boundary
    dot_r = 3.0
    lw_p = 1.55
    lw_P = 1.85

    arrow_p13 = dict(arrowstyle="-|>,head_length=0.38,head_width=0.19",
                     lw=lw_p, color=BLACK, shrinkA=dot_r, shrinkB=0)
    arrow_p24 = dict(arrowstyle="-|>,head_length=0.38,head_width=0.19",
                     lw=lw_p, color=BLACK, shrinkA=0, shrinkB=dot_r/2)

    # P vector (green, touching outer perimeter of both dots)
    ax1.annotate("", xy=(P, 0.0), xytext=(0.0, 0.0),
                 arrowprops=dict(arrowstyle="-|>,head_length=0.40,head_width=0.20",
                                 lw=lw_P, color=GREEN, shrinkA=dot_r, shrinkB=dot_r/2),
                 zorder=5.5)
    ax1.text(P * 0.48, 0.09, r"$\vec{P}$", color=GREEN,
             ha="center", va="bottom", fontsize=11.0, fontweight="bold", zorder=6,
             bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.85))

    # p1: (0,0) -> (x_int, -y_int), p2: (x_int, -y_int) -> (P, 0)
    ax1.annotate("", xy=(x_int, -y_int), xytext=(0.0, 0.0),
                 arrowprops=arrow_p13, zorder=5)
    ax1.annotate("", xy=(P, 0.0), xytext=(x_int, -y_int),
                 arrowprops=arrow_p24, zorder=5)

    # p3: (0,0) -> (x_int, +y_int), p4: (x_int, +y_int) -> (P, 0)
    ax1.annotate("", xy=(x_int, y_int), xytext=(0.0, 0.0),
                 arrowprops=arrow_p13, zorder=5)
    ax1.annotate("", xy=(P, 0.0), xytext=(x_int, y_int),
                 arrowprops=arrow_p24, zorder=5)

    # Dots at origin and P (exact radius = dot_r points)
    ax1.scatter([0.0, P], [0.0, 0.0], s=(2.0 * dot_r) ** 2, linewidths=0, color=BLACK, zorder=6)

    # Vector labels (black)
    lbl_bg = dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.82)
    ax1.text(x_int * 0.30, -y_int * 0.54, r"$\vec{p}_1$", color=BLACK, fontsize=10.8, ha="right", va="top", bbox=lbl_bg, zorder=6)
    ax1.text(x_int + (P - x_int) * 0.70, -y_int * 0.54, r"$\vec{p}_2$", color=BLACK, fontsize=10.8, ha="left", va="top", bbox=lbl_bg, zorder=6)
    ax1.text(x_int * 0.30, y_int * 0.54, r"$\vec{p}_3$", color=BLACK, fontsize=10.8, ha="right", va="bottom", bbox=lbl_bg, zorder=6)
    ax1.text(x_int + (P - x_int) * 0.70, y_int * 0.54, r"$\vec{p}_4$", color=BLACK, fontsize=10.8, ha="left", va="bottom", bbox=lbl_bg, zorder=6)

    # Phase space callout annotations
    ax1.annotate(
        r"Allowed phase space ($\vec{p}_3,\vec{p}_4$)" + "\n" + r"shrinks to point as $\Lambda/k_F \to 0$",
        xy=(x_int, y_int + 0.05), xytext=(x_int + 0.05, 1.32),
        ha="center", va="bottom", fontsize=8.8, color="#333333",
        arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.2, connectionstyle="arc3,rad=-0.1"),
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=OCHRE, alpha=0.92, lw=0.8),
        zorder=7,
    )
    ax1.annotate(
        r"Allowed phase space ($\vec{p}_1,\vec{p}_2$)",
        xy=(x_int, -y_int - 0.05), xytext=(x_int + 0.05, -1.32),
        ha="center", va="top", fontsize=8.8, color="#333333",
        arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.2, connectionstyle="arc3,rad=0.1"),
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=OCHRE, alpha=0.92, lw=0.8),
        zorder=7,
    )

    ax1.set_xlim(-1.28, P + 1.28)
    ax1.set_ylim(-1.66, 1.72)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title(r"(a) Generic $\vec{P} \neq 0$: Direct / Exchange Only", color=NAVY, pad=6)

    # ===== Panel (b): BCS channel P = 0 =====
    draw_annulus(ax2, (0.0, 0.0), r_in, r_out, kF, OCHRE, NAVY, alpha=0.35)

    # Pair 1: (p1, p2 = -p1) at angle theta1 = 125 deg
    th1 = np.deg2rad(122)
    th3 = np.deg2rad(28)

    p1 = kF * np.array([np.cos(th1), np.sin(th1)])
    p2 = -p1
    p3 = kF * np.array([np.cos(th3), np.sin(th3)])
    p4 = -p3

    arrow_kw_b = dict(arrowstyle="-|>,head_length=0.52,head_width=0.28", lw=1.6, shrinkA=0, shrinkB=0)
    for vec, col, lbl, offset in [
        (p1, NAVY, r"$\vec{p}_1$", (-0.22, 0.14)),
        (p2, NAVY, r"$\vec{p}_2 = -\vec{p}_1$", (0.36, -0.22)),
        (p3, BURGUNDY, r"$\vec{p}_3$", (0.26, 0.10)),
        (p4, BURGUNDY, r"$\vec{p}_4 = -\vec{p}_3$", (-0.36, -0.14)),
    ]:
        ax2.annotate("", xy=vec, xytext=(0.0, 0.0),
                     arrowprops=dict(color=col, **arrow_kw_b), zorder=5)
        ax2.text(vec[0] * 1.15 + offset[0], vec[1] * 1.15 + offset[1], lbl,
                 color=col, fontsize=9.8, ha="center", va="center", zorder=6)

    # Curved scattering arrows along the Fermi circle from p1 -> p3 and p2 -> p4
    arc1 = np.linspace(th1 - 0.12, th3 + 0.12, 60)
    r_arc = kF + lam + 0.11
    ax2.plot(r_arc * np.cos(arc1), r_arc * np.sin(arc1), color=SLATE, lw=1.3, zorder=4)
    ax2.annotate("", xy=(r_arc * np.cos(arc1[-1]), r_arc * np.sin(arc1[-1])),
                 xytext=(r_arc * np.cos(arc1[-3]), r_arc * np.sin(arc1[-3])),
                 arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.25", color=SLATE, lw=1.3), zorder=4)

    arc2 = arc1 + np.pi
    ax2.plot(r_arc * np.cos(arc2), r_arc * np.sin(arc2), color=SLATE, lw=1.3, zorder=4)
    ax2.annotate("", xy=(r_arc * np.cos(arc2[-1]), r_arc * np.sin(arc2[-1])),
                 xytext=(r_arc * np.cos(arc2[-3]), r_arc * np.sin(arc2[-3])),
                 arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.25", color=SLATE, lw=1.3), zorder=4)

    # Angle theta_13 arc inside circle
    th_mid = np.linspace(th3, th1, 40)
    ax2.plot(0.32 * np.cos(th_mid), 0.32 * np.sin(th_mid), color="#333333", lw=1.0, zorder=4)
    ax2.text(0.45 * np.cos(0.5 * (th1 + th3)), 0.45 * np.sin(0.5 * (th1 + th3)),
             r"$\theta_{13}$", fontsize=9.8, ha="center", va="center", color="#222222")

    ax2.scatter([0.0], [0.0], s=22, color="#111111", zorder=6)
    ax2.text(0.0, -1.46, r"Full $2\pi$ shell overlap: arbitrary $\theta_{13}$ allowed",
             ha="center", va="top", fontsize=8.8, color="#333333",
             bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=OCHRE, alpha=0.92, lw=0.8))

    ax2.set_xlim(-1.72, 1.72)
    ax2.set_ylim(-1.68, 1.72)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title(r"(b) BCS Channel ($\vec{P} = 0$): Full Shell Overlap", color=NAVY, pad=6)

    fig.tight_layout(w_pad=1.0)
    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()