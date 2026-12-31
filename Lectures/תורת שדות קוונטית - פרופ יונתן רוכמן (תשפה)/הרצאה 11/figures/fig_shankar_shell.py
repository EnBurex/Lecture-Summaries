from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge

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

fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.3), dpi=180,
                         gridspec_kw={"width_ratios": [1.05, 1.0]})

kF = 1.0
Lam = 0.16  # thin shell Lambda << k_F (exaggerated slightly for visibility)

# ---------------- Panel (a): Parabolic dispersion & linearized shell ----------------
ax = axes[0]
p = np.linspace(-1.42, 1.42, 400)
eps_p = p**2  # units of eps_F = k_F^2/(2m) = 1
eps_F = 1.0
vF = 2.0  # d(p^2)/dp at p=1 is 2

# Filled Fermi sea below eps_F
p_sea = np.linspace(-kF, kF, 200)
ax.fill_between(p_sea, p_sea**2, eps_F, color=NAVY, alpha=0.12, label="Filled Fermi sea")

# Energy shell band [eps_F - vF*Lam, eps_F + vF*Lam]
ax.axhspan(eps_F - vF * Lam, eps_F + vF * Lam, color=OCHRE, alpha=0.16,
           label=r"Active shell ($\varepsilon_F \pm v_F \Lambda$)")

# Exact parabolic dispersion
ax.plot(p, eps_p, color=NAVY, lw=2.1, label=r"$\varepsilon(p) = p^2 / (2m)$")

# Linearized dispersion near +kF and -kF
p_lin_r = np.linspace(kF - 1.35 * Lam, kF + 1.35 * Lam, 80)
ax.plot(p_lin_r, eps_F + vF * (p_lin_r - kF), color=OCHRE, lw=1.7, ls="--",
        label=r"Linearized: $\varepsilon_F + v_F k$")
p_lin_l = np.linspace(-kF - 1.35 * Lam, -kF + 1.35 * Lam, 80)
ax.plot(p_lin_l, eps_F - vF * (p_lin_l + kF), color=OCHRE, lw=1.7, ls="--")

# Horizontal lines for eps_F and shell edges
ax.axhline(eps_F, color=BURGUNDY, lw=1.4)
ax.axhline(eps_F + vF * Lam, color=OCHRE, lw=0.9, ls=":")
ax.axhline(eps_F - vF * Lam, color=OCHRE, lw=0.9, ls=":")

# Vertical drop lines for kF +/- Lam on right side
for xval, ls_style, col in [(kF - Lam, ":", OCHRE), (kF, "--", BURGUNDY), (kF + Lam, ":", OCHRE)]:
    ax.plot([xval, xval], [0.0, eps_F + vF * (xval - kF)], color=col, lw=0.95, ls=ls_style)

ax.text(1.43, eps_F, r"$\varepsilon_F$", color=BURGUNDY, va="center", fontsize=9.5)
ax.text(1.43, eps_F + vF * Lam, r"$\varepsilon_F + v_F \Lambda$", color=OCHRE, va="center", fontsize=8.4)
ax.text(1.43, eps_F - vF * Lam, r"$\varepsilon_F - v_F \Lambda$", color=OCHRE, va="center", fontsize=8.4)

# Annotate k = p - k_F
ax.annotate(
    "", xy=(kF + Lam, 0.14), xytext=(kF - Lam, 0.14),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.3),
)
ax.text(kF, 0.21, r"$2\Lambda$", color=OCHRE, ha="center", fontsize=9.0, fontweight="bold")

ax.set_xlim(-1.45, 1.45)
ax.set_ylim(0.0, 2.05)
ax.set_xticks([-kF, 0.0, kF - Lam, kF, kF + Lam])
ax.set_xticklabels([r"$-k_F$", r"$0$", r"$k_F\!-\!\Lambda$", r"$k_F$", r"$k_F\!+\!\Lambda$"], fontsize=8.6)
ax.set_yticks([])
ax.set_xlabel(r"Momentum $p$")
ax.set_ylabel(r"Energy $\varepsilon(p)$")
ax.set_title(r"(a) Linearized dispersion near $\varepsilon_F$ ($\Lambda \ll k_F$)", fontsize=10.3, pad=8)
ax.legend(loc="upper center", frameon=True, facecolor="white", framealpha=0.92,
          edgecolor="#D0D5DA", fontsize=7.9)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# ---------------- Panel (b): 2D Momentum Shell & Luttinger Constraint ----------------
ax = axes[1]
ax.set_aspect("equal")

# Filled Fermi disk (interior below kF - Lam)
inner_disk = Circle((0, 0), kF - Lam, facecolor=NAVY, alpha=0.10, edgecolor="none", zorder=1)
ax.add_patch(inner_disk)

# Annular shell kF - Lam < |p| < kF + Lam
shell_annulus = Wedge((0, 0), kF + Lam, 0, 360, width=2 * Lam,
                      facecolor=OCHRE, alpha=0.26, edgecolor="none", zorder=2)
ax.add_patch(shell_annulus)

# Circles: inner cutoff, Fermi surface, outer cutoff
theta = np.linspace(0, 2 * np.pi, 400)
ax.plot((kF - Lam) * np.cos(theta), (kF - Lam) * np.sin(theta), color=OCHRE, lw=1.1, zorder=3)
ax.plot((kF + Lam) * np.cos(theta), (kF + Lam) * np.sin(theta), color=OCHRE, lw=1.1, zorder=3)
ax.plot(kF * np.cos(theta), kF * np.sin(theta), color=BURGUNDY, lw=2.0, zorder=4, label="Fermi surface")

# Naive inflated Fermi surface (b * kF) shown as dashed gray warning circle
b_ex = 1.28
ax.plot(b_ex * kF * np.cos(theta), b_ex * kF * np.sin(theta), color=SLATE, lw=1.1, ls="--", zorder=2)
ax.annotate(
    r"Naive $b\,k_F$" + "\n" + r"(changes $n$)",
    xy=(-0.92, 0.89), xytext=(-1.44, 1.24),
    fontsize=7.8, color=SLATE, ha="left", va="center",
    arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.95),
    bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.92),
)

# Axes
ax.axhline(0, color=SLATE, lw=0.7, alpha=0.6)
ax.axvline(0, color=SLATE, lw=0.7, alpha=0.6)

# Momentum vector p = (kF + k) n_hat(theta)
ang = np.deg2rad(42)
p_len = kF + 0.65 * Lam
ax.annotate(
    "", xy=(p_len * np.cos(ang), p_len * np.sin(ang)), xytext=(0, 0),
    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.8, mutation_scale=13), zorder=6,
)
# Angle arc theta
arc_t = np.linspace(0, ang, 40)
ax.plot(0.32 * np.cos(arc_t), 0.32 * np.sin(arc_t), color=NAVY, lw=1.0, zorder=5)
ax.text(0.42, 0.16, r"$\theta$", color=NAVY, fontsize=9.5)
ax.annotate(
    r"$\vec{p} = (k_F + k)\hat{n}(\theta)$",
    xy=(p_len * np.cos(ang), p_len * np.sin(ang)), xytext=(0.48, 1.32),
    color=NAVY, fontsize=8.3, ha="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.95, connectionstyle="arc3,rad=-0.12"),
    bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor="none", alpha=0.94),
    zorder=7,
)

# kF radius arrow
ang_kf = np.deg2rad(-142)
ax.annotate(
    "", xy=(kF * np.cos(ang_kf), kF * np.sin(ang_kf)), xytext=(0, 0),
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.4, mutation_scale=11), zorder=5,
)
ax.text(-0.56, -0.25, r"$k_F$", color=BURGUNDY, fontsize=9.6, fontweight="bold")

# Width 2 Lambda indicator at angle -38 deg
ang_w = np.deg2rad(-38)
x1, y1 = (kF - Lam) * np.cos(ang_w), (kF - Lam) * np.sin(ang_w)
x2, y2 = (kF + Lam) * np.cos(ang_w), (kF + Lam) * np.sin(ang_w)
ax.annotate(
    "", xy=(x2, y2), xytext=(x1, y1),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.3, mutation_scale=9), zorder=6,
)
ax.annotate(
    r"Shell width $2\Lambda$",
    xy=(x2 + 0.02, y2 - 0.02), xytext=(0.86, -1.34),
    color=OCHRE, fontsize=8.4, ha="center", fontweight="bold",
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=0.95),
    bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.92),
)

ax.set_xlim(-1.55, 1.55)
ax.set_ylim(-1.55, 1.55)
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel(r"$p_x$")
ax.set_ylabel(r"$p_y$")
ax.set_title(r"(b) 2D Shankar momentum shell around $|\vec{p}| = k_F$", fontsize=10.3, pad=8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout(w_pad=2.8)
fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print("Saved", out_path)
