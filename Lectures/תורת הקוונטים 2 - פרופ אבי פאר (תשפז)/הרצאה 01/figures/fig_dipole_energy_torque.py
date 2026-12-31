from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.2, fig_height=2.85)

theta = np.linspace(0.0, np.pi, 400)
U_norm = -np.cos(theta)
tau_norm = -np.sin(theta)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 2.85), sharex=True)

# Panel (a): Potential energy U(theta) / (mu B)
ax1.axhline(0.0, color=SLATE, linestyle="--", linewidth=0.8, alpha=0.8)
ax1.plot(theta, U_norm, color=NAVY, linewidth=2.0)
ax1.scatter([0.0, np.pi / 2, np.pi], [-1.0, 0.0, 1.0], color=[NAVY, SLATE, BURGUNDY], zorder=5, s=30)

ax1.annotate(
    heb("מינימום יציב\n($\\vec{\\mu} \\parallel \\vec{B}$)"),
    xy=(0.04, -1.0),
    xytext=(1.22, -1.08),
    fontsize=8.5,
    color=NAVY,
    ha="center",
    va="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=6),
)
ax1.annotate(
    heb("שיווי משקל לא יציב\n($\\vec{\\mu} \\parallel -\\vec{B}$)"),
    xy=(np.pi - 0.04, 1.0),
    xytext=(1.92, 1.08),
    fontsize=8.5,
    color=BURGUNDY,
    ha="center",
    va="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax1.set_title(heb("(a) אנרגיה פוטנציאלית $U_B(\\theta)/(\\mu B)$"))
ax1.set_ylabel(heb("$U_B(\\theta) / (\\mu B)$"))
ax1.set_xlabel(heb("הזווית $\\theta$ בין $\\vec{\\mu}$ לבין $\\vec{B}$"))
ax1.set_ylim(-1.42, 1.42)
ax1.grid(True)

# Panel (b): Restoring torque tau_theta / (mu B)
ax2.axhline(0.0, color=SLATE, linestyle="--", linewidth=0.8, alpha=0.8)
ax2.plot(theta, tau_norm, color=BURGUNDY, linewidth=2.0)
ax2.fill_between(theta, tau_norm, 0.0, color=OCHRE, alpha=0.14)
ax2.scatter([0.0, np.pi / 2, np.pi], [0.0, -1.0, 0.0], color=[NAVY, BURGUNDY, BURGUNDY], zorder=5, s=30)

ax2.annotate(
    heb("מומנט מחזיר מקסימלי\n($\\vec{\\mu} \\perp \\vec{B}$)"),
    xy=(np.pi / 2, -1.0),
    xytext=(np.pi / 2, -0.35),
    fontsize=8.5,
    color=BURGUNDY,
    ha="center",
    va="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax2.set_title(heb("(b) מומנט מכני מחזיר $\\tau_\\theta(\\theta)/(\\mu B)$"))
ax2.set_ylabel(heb("$\\tau_\\theta(\\theta) / (\\mu B)$"))
ax2.set_xlabel(heb("הזווית $\\theta$ בין $\\vec{\\mu}$ לבין $\\vec{B}$"))
ax2.set_ylim(-1.3, 0.45)
ax2.grid(True)

for ax in (ax1, ax2):
    ax.set_xlim(-0.1, np.pi + 0.1)
    ax.set_xticks([0.0, np.pi / 2, np.pi])
    ax.set_xticklabels([r"$0$", r"$\pi/2$", r"$\pi$"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()
fig.savefig(Path(__file__).resolve().with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
