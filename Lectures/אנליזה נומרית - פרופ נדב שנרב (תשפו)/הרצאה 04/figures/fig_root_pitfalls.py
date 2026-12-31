from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, axes = plt.subplots(1, 3, figsize=(6.3, 1.95), dpi=150)

# --- Panel (a): Tangent / near-zero without sign change ---
ax = axes[0]
x = np.linspace(-1.4, 1.4, 300)
ax.axhline(0, color=SLATE, lw=0.8)
ax.plot(x, 0.55 * x**2, color=NAVY, lw=1.8, label=heb("השקה ($f=0$)"))
ax.plot(x, 0.55 * x**2 + 0.16, color=OCHRE, lw=1.4, ls="--", label=heb("כמעט אפס"))
ax.scatter([0], [0], color=BURGUNDY, s=22, zorder=5)
ax.set_xlim(-1.4, 1.4)
ax.set_ylim(-0.22, 1.25)
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel("$x$")
ax.set_ylabel("$f(x)$")
ax.set_title(heb("(a) ללא שינוי סימן"))
ax.legend(loc="upper center", frameon=True, framealpha=0.9, fontsize=7.2)

# --- Panel (b): Multiple roots inside [a, b] ---
ax = axes[1]
x = np.linspace(-0.2, 3.3, 350)
y = np.sin(2.5 * (x - 0.15))
ax.axhline(0, color=SLATE, lw=0.8)
ax.plot(x, y, color=NAVY, lw=1.8)
a_pt, b_pt = 0.0, 2.95
ax.axvline(a_pt, color=SLATE, lw=0.9, ls=":")
ax.axvline(b_pt, color=SLATE, lw=0.9, ls=":")
roots = [0.15 + k * np.pi / 2.5 for k in range(3)]
ax.scatter(roots, [0, 0, 0], color=BURGUNDY, s=22, zorder=5)
ax.text(a_pt + 0.08, -1.12, "$a$", color=SLATE, fontsize=9.2)
ax.text(b_pt - 0.08, -1.12, "$b$", color=SLATE, ha="right", fontsize=9.2)
ax.set_xlim(-0.2, 3.25)
ax.set_ylim(-1.32, 1.32)
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel("$x$")
ax.set_title(heb("(b) מספר שורשים בקטע"))

# --- Panel (c): Singularity f(x) = 1/(x - x0) ---
ax = axes[2]
x0 = 0.0
xl = np.linspace(-1.4, -0.14, 200)
xr = np.linspace(0.14, 1.4, 200)
ax.axhline(0, color=SLATE, lw=0.8)
ax.axvline(x0, color=BURGUNDY, lw=1.1, ls="--")
ax.plot(xl, 0.5 / xl, color=NAVY, lw=1.8)
ax.plot(xr, 0.5 / xr, color=NAVY, lw=1.8)
ax.scatter([-1.0, 1.0], [-0.5, 0.5], color=OCHRE, s=22, zorder=5)
ax.text(-1.0, 0.42, "$a$", color=OCHRE, ha="center", fontsize=9.2)
ax.text(1.0, -0.78, "$b$", color=OCHRE, ha="center", fontsize=9.2)
ax.text(0.10, -2.55, "$x_0$", color=BURGUNDY, ha="left", fontsize=9.2)
ax.text(0.78, 2.05, "$\\frac{1}{x-x_0}$", color=NAVY, ha="center", fontsize=9.2)
ax.set_xlim(-1.4, 1.4)
ax.set_ylim(-3.1, 3.1)
ax.set_xticks([])
ax.set_yticks([])
ax.set_xlabel("$x$")
ax.set_title(heb("(c) סינגולריות (קוטב)"))

fig.align_xlabels()
fig.tight_layout(w_pad=1.0)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
