from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

# Dimensionless coordinate x_tilde = x / sqrt(hbar/(m*omega)), energy in units of hbar*omega
# V_0(x) = 0.5 * x^2,  V(x) = 0.5 * x^2 + alpha_tilde * x^3  (alpha_tilde < 0 matches whiteboard)
x = np.linspace(-3.4, 5.4, 600)
alpha_t = -0.095
V0 = 0.5 * x**2
V_anh = 0.5 * x**2 + alpha_t * x**3

fig, ax = plt.subplots(figsize=(6.0, 3.6))

# Shaded perturbative validity region around the minimum
ax.axvspan(-2.1, 2.1, color=OCHRE, alpha=0.11, zorder=0)
ax.text(
    0.0, 4.95,
    heb("תחום תקפות ההפרעה") + "\n" + r"$|\alpha x^3| \ll \frac{1}{2}m\omega^2 x^2$",
    ha="center", va="top", fontsize=9.0, color=OCHRE,
)

# Plot potentials
ax.plot(x, V0, linestyle="--", color=NAVY, linewidth=1.8, label=heb(r"הרמוני $V_0(x) = \frac{1}{2}m\omega^2 x^2$"))
ax.plot(x, V_anh, linestyle="-", color=BURGUNDY, linewidth=2.1, label=heb(r"אנהרמוני $V(x) = V_0(x) + \alpha x^3$"))

# Draw first 3 unperturbed energy levels inside the harmonic well
for n in range(3):
    En = n + 0.5
    x_turn = np.sqrt(2.0 * En)
    ax.hlines(En, -x_turn, x_turn, colors=SLATE, linestyles=":", linewidth=1.15)
    ax.text(
        -x_turn - 0.14, En,
        rf"$E_{n}^{{(0)}}$",
        ha="right", va="center", fontsize=8.8, color=SLATE,
    )

# Mark local maximum of V_anh at x_max = -1 / (3 * alpha_t)
x_max = -1.0 / (3.0 * alpha_t)
V_max = 0.5 * x_max**2 + alpha_t * x_max**3
ax.plot(x_max, V_max, "o", color=BURGUNDY, markersize=4.5, zorder=5)

ax.annotate(
    heb("קריסת הקירוב ההפרעתי") + "\n" + heb(r"איבר $\alpha x^3$ דומיננטי"),
    xy=(4.35, 0.5 * 4.35**2 + alpha_t * 4.35**3),
    xytext=(3.75, 0.45),
    ha="center", va="bottom",
    fontsize=8.8, color=BURGUNDY,
    bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.88),
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.1, shrinkB=6),
)

ax.axvline(0.0, color=SLATE, linewidth=0.7, alpha=0.45)
ax.set_xlim(-3.4, 5.4)
ax.set_ylim(-0.3, 5.4)
ax.set_xlabel(heb(r"קואורדינטה מנורמלת $x / \sqrt{\hbar/(m\omega)}$"))
ax.set_ylabel(heb(r"פוטנציאל ואנרגיה $V(x) / (\hbar\omega)$"))
ax.set_title(heb("אוסילטור הרמוני לעומת אנהרמוני ותחום התקפות של ההפרעה"), fontsize=10.5, pad=8)
ax.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.92, edgecolor="#D0D7DE", fontsize=8.8)
ax.grid(True, linestyle=":", alpha=0.35, color=SLATE)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
