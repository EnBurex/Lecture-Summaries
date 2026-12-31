"""Meissner exponential screening of magnetic field B_z(x) and surface supercurrent J_y(x)."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, ax = plt.subplots(figsize=(6.0, 3.5))

x_vac = np.linspace(-1.2, 0.0, 150)
x_sc = np.linspace(0.0, 4.2, 350)

B_vac = np.ones_like(x_vac)
B_sc = np.exp(-x_sc)
J_sc = np.exp(-x_sc)

# Regions
ax.axvspan(-1.2, 0.0, color=SLATE, alpha=0.07, zorder=0)
ax.axvspan(0.0, 1.0, color=OCHRE, alpha=0.14, zorder=0)
ax.axvline(0.0, color="#222222", linewidth=1.3, zorder=3)
ax.axvline(1.0, color=OCHRE, linestyle="--", linewidth=1.1, zorder=2)

# Curves
ax.plot(x_vac, B_vac, color=NAVY, linewidth=2.3)
ax.plot(x_sc, B_sc, color=NAVY, linewidth=2.3,
        label=heb(r"שדה מגנטי $B_z(x)/B_0 = e^{-x/\lambda}$"))
ax.plot(x_sc, J_sc, color=BURGUNDY, linewidth=2.0, linestyle="--",
        label=heb(r"זרם מיסוך $|J_y(x)|/J_0 = e^{-x/\lambda}$"))

# Highlight 1/e point at x = lambda
e_inv = np.exp(-1.0)
ax.scatter([1.0], [e_inv], color=NAVY, s=38, zorder=5)
ax.plot([0.0, 1.0], [e_inv, e_inv], color=SLATE, linestyle=":", linewidth=1.0)
ax.annotate(
    heb(r"$B_0 / e$"),
    xy=(1.0, e_inv),
    xytext=(1.42, e_inv + 0.16),
    fontsize=10.0,
    color=NAVY,
    ha="left",
    va="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkA=2, shrinkB=6),
)

# Penetration layer bracket
ax.annotate(
    "", xy=(0.0, 1.08), xytext=(1.0, 1.08),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.3),
)
ax.text(0.5, 1.13, heb(r"עומק חדירה $\lambda$"), ha="center", va="bottom",
        fontsize=9.8, color=OCHRE, fontweight="bold")

# Region labels
ax.text(-0.6, 0.52, heb(r"ריק / חוץ"), ha="center", va="center", fontsize=10.0, color=SLATE)
ax.text(2.75, 0.55, heb(r"פנים העל-מוליך ($B \to 0$)"), ha="center", va="center", fontsize=10.0, color=NAVY)

ax.set_xlim(-1.2, 4.2)
ax.set_ylim(0.0, 1.28)
ax.set_xticks([-1.0, 0.0, 1.0, 2.0, 3.0, 4.0])
ax.set_xticklabels([r"$-\lambda$", "$0$", r"$\lambda$", r"$2\lambda$", r"$3\lambda$", r"$4\lambda$"])
ax.set_yticks([0.0, e_inv, 1.0])
ax.set_yticklabels(["$0$", r"$e^{-1}$", "$1$"])
ax.set_xlabel(heb(r"עומק לתוך הדגם $x$"))
ax.set_ylabel(heb(r"גודל מנורמל"))
ax.set_title(heb(r"דעיכת השדה המגנטי וזרם המיסוך באפקט מייסנר"))
ax.grid(True, linestyle=":", alpha=0.32, color=SLATE)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.92, edgecolor="#D0D6DC", fontsize=9.0)

fig.tight_layout()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path}")
