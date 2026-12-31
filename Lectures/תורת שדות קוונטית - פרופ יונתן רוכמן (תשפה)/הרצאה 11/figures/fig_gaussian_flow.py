from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10,
    "axes.linewidth": 0.9,
})

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.1), dpi=180)

alpha = 1.0  # dimensionless slope parameter for linearized Gaussian flow

# ---------------- Panel (a): d > 4 (e.g., d = 5) ----------------
ax = axes[0]
d_high = 5.0
lam1 = 2.0
lam2 = 4.0 - d_high  # -1.0
# Eigenvectors: e1 = (u=0, r=1), e2 = (u=d-2, r=-alpha) -> slope r/u = -alpha/(d-2)
slope_sep = -alpha / (d_high - 2.0)

# Separatrix (u > 0, flowing INTO Gaussian FP)
u_sep = np.linspace(0.0, 2.3, 200)
r_sep = slope_sep * u_sep
ax.plot(u_sep, r_sep, color=BURGUNDY, lw=2.2, label="Critical separatrix", zorder=4)
for u_pos in [1.75, 0.85]:
    du = -0.18
    dr = slope_sep * du
    ax.annotate(
        "", xy=(u_pos + du, slope_sep * (u_pos + du)),
        xytext=(u_pos, slope_sep * u_pos),
        arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.8, mutation_scale=13),
        zorder=5,
    )

# Vertical r-axis trajectories (u = 0)
ax.annotate("", xy=(0.0, 1.35), xytext=(0.0, 0.45),
            arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.5, mutation_scale=12), zorder=5)
ax.annotate("", xy=(0.0, -1.55), xytext=(0.0, -0.55),
            arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.5, mutation_scale=12), zorder=5)

# Trajectories above and below separatrix: u(l) = u0 e^{lam2 l}, r(l) = c1 e^{lam1 l} + slope_sep u(l)
l_vals = np.linspace(-0.7, 2.6, 400)
for u0, c1 in [(2.2, 0.08), (2.2, 0.30), (2.2, 0.85), (2.2, -0.08), (2.2, -0.28), (2.2, -0.75)]:
    u_t = u0 * np.exp(lam2 * l_vals)
    r_t = c1 * np.exp(lam1 * l_vals) + slope_sep * u_t
    mask = (u_t >= 0.0) & (u_t <= 2.35) & (r_t >= -1.85) & (r_t <= 1.85)
    u_m, r_m = u_t[mask], r_t[mask]
    if len(u_m) > 10:
        ax.plot(u_m, r_m, color=NAVY, lw=1.25, alpha=0.88, zorder=3)
        mid = len(u_m) // 2
        if mid + 2 < len(u_m):
            ax.annotate(
                "", xy=(u_m[mid + 2], r_m[mid + 2]), xytext=(u_m[mid], r_m[mid]),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.25, mutation_scale=11),
                zorder=4,
            )

ax.scatter([0.0], [0.0], color=NAVY, s=55, zorder=6, edgecolor="white", linewidth=0.9)
ax.text(0.10, 0.14, "Gaussian FP", fontsize=8.8, color=NAVY, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.85))
ax.text(0.18, 1.48, r"Disordered ($r \to +\infty$)", fontsize=8.8, color=SLATE,
        bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85))
ax.text(0.18, -1.62, r"Ordered ($r \to -\infty$)", fontsize=8.8, color=SLATE,
        bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85))
ax.text(1.30, -0.96, r"$\hat{e}_2$ ($\lambda_2 < 0$)", fontsize=8.5, color=BURGUNDY,
        bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.82))

ax.axhline(0, color=SLATE, lw=0.75, ls="--", alpha=0.65)
ax.axvline(0, color=SLATE, lw=0.85)
ax.set_xlim(-0.12, 2.35)
ax.set_ylim(-1.85, 1.85)
ax.set_xlabel(r"$u$")
ax.set_ylabel(r"$r / \Lambda^2$")
ax.set_title(r"(a) $d > 4$ ($\lambda_1 = 2,\ \lambda_2 = 4 - d < 0$)", fontsize=10.5, pad=8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# ---------------- Panel (b): d < 4 (e.g., d = 3) ----------------
ax = axes[1]
d_low = 3.0
lam1 = 2.0
lam2 = 4.0 - d_low  # +1.0
slope_e2 = -alpha / (d_low - 2.0)  # -1.0

# Eigenvector e2 line (now UNSTABLE, flowing AWAY from Gaussian FP)
u_e2 = np.linspace(0.0, 1.75, 200)
r_e2 = slope_e2 * u_e2
ax.plot(u_e2, r_e2, color=OCHRE, lw=2.0, ls="--", zorder=4)
for u_pos in [0.55, 1.25]:
    du = 0.16
    ax.annotate(
        "", xy=(u_pos + du, slope_e2 * (u_pos + du)),
        xytext=(u_pos, slope_e2 * u_pos),
        arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=1.7, mutation_scale=12),
        zorder=5,
    )

# Vertical r-axis trajectories
ax.annotate("", xy=(0.0, 1.35), xytext=(0.0, 0.45),
            arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.5, mutation_scale=12), zorder=5)
ax.annotate("", xy=(0.0, -1.55), xytext=(0.0, -0.55),
            arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.5, mutation_scale=12), zorder=5)

# Trajectories flowing OUT of Gaussian FP
l_vals2 = np.linspace(-3.5, 2.4, 500)
for u0, c1 in [(0.15, 0.45), (0.15, 0.12), (0.15, 0.03), (0.15, 0.008),
               (0.15, -0.015), (0.15, -0.08), (0.15, -0.35)]:
    u_t = u0 * np.exp(lam2 * l_vals2)
    r_t = c1 * np.exp(lam1 * l_vals2) + slope_e2 * u_t
    mask = (u_t >= 0.0) & (u_t <= 2.35) & (r_t >= -1.85) & (r_t <= 1.85)
    u_m, r_m = u_t[mask], r_t[mask]
    if len(u_m) > 15:
        ax.plot(u_m, r_m, color=NAVY, lw=1.25, alpha=0.88, zorder=3)
        idx = int(0.72 * len(u_m))
        if idx + 2 < len(u_m):
            ax.annotate(
                "", xy=(u_m[idx + 2], r_m[idx + 2]), xytext=(u_m[idx], r_m[idx]),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.25, mutation_scale=11),
                zorder=4,
            )

ax.scatter([0.0], [0.0], color=BURGUNDY, s=55, zorder=6, edgecolor="white", linewidth=0.9)
ax.text(0.10, 0.18, "Unstable\nGaussian FP", fontsize=8.5, color=BURGUNDY, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.85))
ax.text(1.18, 0.58, r"Strong coupling" + "\n" + r"($u \to \infty$)", fontsize=8.6, color=SLATE,
        ha="center", bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.88))
ax.text(1.42, -1.20, r"$\hat{e}_2$ ($\lambda_2 > 0$)", fontsize=8.5, color=OCHRE,
        bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.85))

ax.axhline(0, color=SLATE, lw=0.75, ls="--", alpha=0.65)
ax.axvline(0, color=SLATE, lw=0.85)
ax.set_xlim(-0.12, 2.35)
ax.set_ylim(-1.85, 1.85)
ax.set_xlabel(r"$u$")
ax.set_ylabel(r"$r / \Lambda^2$")
ax.set_title(r"(b) $d < 4$ ($\lambda_1 = 2,\ \lambda_2 = 4 - d > 0$)", fontsize=10.5, pad=8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout(w_pad=2.4)
fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print("Saved", out_path)
