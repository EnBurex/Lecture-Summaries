from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(6.3, 3.3), gridspec_kw={"width_ratios": [1.22, 1.0]}
)

# ------------------------------------------------------------------
# Panel (a): Ladder coefficient |C^+_{j,m}| / hbar vs m
# ------------------------------------------------------------------
j_styles = [
    (0.5, BURGUNDY, "o", r"$j = 1/2$"),
    (1.0, NAVY, "s", r"$j = 1$"),
    (1.5, OCHRE, "^", r"$j = 3/2$"),
    (2.0, SLATE, "D", r"$j = 2$"),
]

for j, color, marker, lbl in j_styles:
    m_cont = np.linspace(-j, j, 200)
    c_cont = np.sqrt(np.maximum(0.0, j * (j + 1) - m_cont * (m_cont + 1)))
    ax1.plot(m_cont, c_cont, color=color, lw=1.3, alpha=0.55)

    m_disc = np.arange(-j, j + 0.1, 1.0)
    c_disc = np.sqrt(np.maximum(0.0, j * (j + 1) - m_disc * (m_disc + 1)))
    ax1.plot(
        m_disc, c_disc, linestyle="none", marker=marker, markersize=5.2,
        color=color, label=lbl, zorder=4
    )

ax1.axhline(0.0, color=SLATE, lw=0.8, alpha=0.6)
ax1.annotate(
    heb(r"עצירה") + "\n" + heb(r"ב-$m = j$"),
    xy=(2.0, 0.0),
    xytext=(2.32, 0.88),
    fontsize=8.6,
    color=SLATE,
    arrowprops=dict(arrowstyle="->", color=SLATE, lw=1.0, shrinkB=6),
    ha="center",
    va="center",
)

ax1.set_xlim(-2.35, 2.85)
ax1.set_ylim(-0.18, 2.75)
ax1.set_xticks([-2, -1, 0, 1, 2])
ax1.set_xlabel(heb(r"המספר הקוונטי $m$"))
ax1.set_ylabel(r"$|C^{+}_{j,m}|/\hbar = \sqrt{j(j+1)-m(m+1)}$")
ax1.set_title(heb(r"(a) מקדם הנרמול של $J_+$"))
ax1.grid(True, color=SLATE, alpha=0.22, ls=":")
ax1.legend(loc="upper left", fontsize=8.8, frameon=True, framealpha=0.92, edgecolor=SLATE)

# ------------------------------------------------------------------
# Panel (b): Vector quantization cones for j = 1/2 and j = 1
# ------------------------------------------------------------------
ax2.set_aspect("equal")
theta_arc = np.linspace(-np.pi / 2, np.pi / 2, 200)

# Draw quarter/semi-circles for |J|/hbar = sqrt(j(j+1))
for j, color, ls_arc in [(0.5, BURGUNDY, "--"), (1.0, NAVY, "-")]:
    R = np.sqrt(j * (j + 1))
    ax2.plot(R * np.cos(theta_arc), R * np.sin(theta_arc), color=color, lw=1.2, ls=ls_arc, alpha=0.65)
    ms = np.arange(-j, j + 0.1, 1.0)
    for m in ms:
        x_end = np.sqrt(max(0.0, R**2 - m**2))
        ax2.annotate(
            "",
            xy=(x_end, m),
            xytext=(0.0, 0.0),
            arrowprops=dict(
                arrowstyle="-|>,head_width=0.22,head_length=0.38",
                color=color,
                lw=1.6,
                shrinkA=0,
                shrinkB=0,
            ),
        )
        ax2.plot([0.0, x_end], [m, m], color=color, lw=0.8, ls=":", alpha=0.6)
        ax2.scatter([0.0], [m], color=color, s=22, zorder=5)

# Labels for m projections on the left of z-axis
for m_val, lbl, col in [
    (1.0, r"$+1$", NAVY),
    (0.5, r"$+\frac{1}{2}$", BURGUNDY),
    (0.0, r"$0$", NAVY),
    (-0.5, r"$-\frac{1}{2}$", BURGUNDY),
    (-1.0, r"$-1$", NAVY),
]:
    ax2.text(-0.10, m_val, lbl, color=col, fontsize=8.8, ha="right", va="center")

# Radius labels placed cleanly in open whitespace
ax2.text(0.88, 0.22, r"$\sqrt{3}/2$", color=BURGUNDY, fontsize=8.0, ha="left", va="center")
ax2.text(1.18, 1.12, r"$\sqrt{2}$", color=NAVY, fontsize=9.0, ha="center")

# z-axis arrow
ax2.annotate(
    "", xy=(0.0, 1.62), xytext=(0.0, -1.52),
    arrowprops=dict(arrowstyle="->,head_width=0.2,head_length=0.3", color="black", lw=1.0),
)
ax2.text(0.07, 1.56, r"$J_z/\hbar$", fontsize=9.5, ha="left", va="center")

# x-y transverse plane axis
ax2.annotate(
    "", xy=(1.75, 0.0), xytext=(0.0, 0.0),
    arrowprops=dict(arrowstyle="->,head_width=0.18,head_length=0.28", color=SLATE, lw=0.9),
)
ax2.text(1.50, -0.18, r"$\sqrt{J_x^2+J_y^2}/\hbar$", fontsize=8.4, color=SLATE, ha="left", va="top")

ax2.set_xlim(-0.52, 2.48)
ax2.set_ylim(-1.60, 1.70)
ax2.set_xticks([])
ax2.set_yticks([])
for spine in ax2.spines.values():
    spine.set_visible(False)
ax2.set_title(heb(r"(b) חרוטי הקוונטיזציה ($j = 1/2,\,1$)"))

fig.tight_layout(w_pad=1.6)
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print("Saved:", out_path)
