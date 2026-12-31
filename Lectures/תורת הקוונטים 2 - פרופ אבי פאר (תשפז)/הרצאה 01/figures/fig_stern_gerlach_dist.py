from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.2, fig_height=2.85)

mu_z = np.linspace(-1.45, 1.45, 600)

# Classical isotropic distribution: cos(theta) is uniform on [-1, 1], so P(mu_z / mu) = 1/2
p_classical = np.where(np.abs(mu_z) <= 1.0, 0.5, 0.0)

# Quantum Stern-Gerlach (spin-1/2): two sharp discrete peaks at +/- 1 (narrow Gaussians for visual density)
sigma = 0.045
p_quantum = 0.5 * (
    np.exp(-0.5 * ((mu_z - 1.0) / sigma) ** 2) + np.exp(-0.5 * ((mu_z + 1.0) / sigma) ** 2)
) / (np.sqrt(2 * np.pi) * sigma)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 2.85), sharex=True)

# Panel (a): Classical continuous expectation
ax1.plot(mu_z, p_classical, color=NAVY, linewidth=2.0)
ax1.fill_between(mu_z, p_classical, 0.0, color=NAVY, alpha=0.16)
ax1.axvline(-1.0, color=SLATE, linestyle=":", linewidth=0.9)
ax1.axvline(1.0, color=SLATE, linestyle=":", linewidth=0.9)
ax1.annotate(
    heb("רצף אחיד לכל $\\theta \\in [0,\\pi]$"),
    xy=(0.0, 0.5),
    xytext=(0.0, 0.72),
    fontsize=8.5,
    color=NAVY,
    ha="center",
    va="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=6),
)
ax1.set_title(heb("(a) התחזית הקלאסית (רצף)"))
ax1.set_xlabel(heb("רכיב המומנט המגנטי $\\mu_z / \\mu$"))
ax1.set_ylabel(heb("צפיפות הסתברות $P(\\mu_z)$"))
ax1.set_ylim(0.0, 0.92)
ax1.grid(True)

# Panel (b): Quantum Stern-Gerlach observation
ax2.plot(mu_z, p_quantum, color=BURGUNDY, linewidth=2.0)
ax2.fill_between(mu_z, p_quantum, 0.0, color=BURGUNDY, alpha=0.18)
ax2.axvspan(-0.78, 0.78, color=OCHRE, alpha=0.10)
ax2.text(
    0.0,
    2.25,
    heb("אזור ריק:\nאפס אטומים במרכז"),
    fontsize=8.5,
    color=OCHRE,
    ha="center",
    va="center",
    fontweight="bold",
)
ax2.annotate(
    heb("$50\\%$"),
    xy=(1.0, 4.43),
    xytext=(0.55, 4.85),
    fontsize=8.5,
    color=BURGUNDY,
    ha="center",
    va="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)
ax2.annotate(
    heb("$50\\%$"),
    xy=(-1.0, 4.43),
    xytext=(-0.55, 4.85),
    fontsize=8.5,
    color=BURGUNDY,
    ha="center",
    va="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax2.set_title(heb("(b) תוצאת שטרן–גרלך (קוונטית)"))
ax2.set_xlabel(heb("רכיב המומנט המגנטי $\\mu_z / \\mu$"))
ax2.set_ylabel(heb("עוצמת פגיעה על המסך (יח' שרירותיות)"))
ax2.set_ylim(0.0, 5.5)
ax2.grid(True)

for ax in (ax1, ax2):
    ax.set_xlim(-1.45, 1.45)
    ax.set_xticks([-1.0, 0.0, 1.0])
    ax.set_xticklabels([r"$-1$", r"$0$", r"$+1$"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()
fig.savefig(Path(__file__).resolve().with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
