from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 2.45), dpi=150)

# --- Panel (a): Golden Section triplet bracketing (strictly f(a) > f(b) < f(c)) ---
phi = (np.sqrt(5) - 1.0) / 2.0  # ~0.618
# Asymmetric unimodal well with minimum at x = 0.44
f_pot = lambda x: 3.8 * (x - 0.44)**2 + 0.28 + 0.5 * (x - 0.44)**3
x = np.linspace(0.0, 1.0, 300)
a, c = 0.05, 0.95
b = a + phi * (c - a)              # ~0.6062
x_case2 = b - (2 * phi - 1) * (c - a)  # ~0.3938 (Golden section trial point: f(x2) < f(b))
x_case1 = 0.16                     # Case 1 trial point: f(x1) > f(b)

# Rigorous sanity check of bracketing and both cases
assert f_pot(a) > f_pot(b) and f_pot(c) > f_pot(b), "Bracketing condition violated!"
assert f_pot(x_case1) > f_pot(b), "Case 1 condition violated!"
assert f_pot(x_case2) < f_pot(b), "Case 2 condition violated!"

ax1.plot(x, f_pot(x), color=NAVY, lw=1.8, zorder=3)
pts = [a, x_case1, x_case2, b, c]
colors = [SLATE, BURGUNDY, OCHRE, NAVY, SLATE]
for xp, col in zip(pts, colors):
    ax1.plot([xp, xp], [0.05, f_pot(xp)], color=col, lw=0.9, ls=":", zorder=2)
    ax1.scatter([xp], [f_pot(xp)], color=col, s=24, zorder=5)

# Horizontal dimension bars for W, 1-W, Z in clean top whitespace
y_bar1 = 1.56
ax1.annotate("", xy=(a, y_bar1), xytext=(b, y_bar1),
             arrowprops=dict(arrowstyle="<->", color=NAVY, lw=0.9))
ax1.text(0.5 * (a + b), y_bar1 + 0.06, "$W$", color=NAVY, ha="center", fontsize=9.2)

ax1.annotate("", xy=(b, y_bar1), xytext=(c, y_bar1),
             arrowprops=dict(arrowstyle="<->", color=SLATE, lw=0.9))
ax1.text(0.5 * (b + c), y_bar1 + 0.06, "$1-W$", color=SLATE, ha="center", fontsize=9.2)

y_bar2 = 1.18
ax1.annotate("", xy=(x_case2, y_bar2), xytext=(b, y_bar2),
             arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=0.9))
ax1.text(0.5 * (x_case2 + b), y_bar2 + 0.06, "$Z$", color=OCHRE, ha="center", fontsize=9.2)

ax1.set_xticks([a, x_case1, x_case2, b, c])
ax1.set_xticklabels(["$a$", "$x_1$", "$x_2$", "$b$", "$c$"])
ax1.set_yticks([])
ax1.set_xlim(-0.02, 1.02)
ax1.set_ylim(0.05, 1.88)
ax1.set_xlabel("$x$")
ax1.set_ylabel("$f(x)$")
ax1.set_title(heb("(a) כליאת מינימום וחתך הזהב"))
ax1.grid(True, axis="y", alpha=0.2)

# --- Panel (b): Two true local minima + one sharp narrow global minimum ---
x2 = np.linspace(0.0, 1.0, 800)
# Smooth double-well background with minima near x=0.22 and x=0.80, plus narrow deep needle at x=0.55
y_land = (
    0.72
    - 0.42 * np.exp(-((x2 - 0.22) / 0.14)**2)
    - 0.34 * np.exp(-((x2 - 0.80) / 0.13)**2)
    - 1.02 * np.exp(-((x2 - 0.55) / 0.015)**2)
)
ax2.plot(x2, y_land, color=NAVY, lw=1.7, zorder=3)

idx_loc1 = np.argmin(y_land[:320])
idx_glob = np.argmin(y_land)
idx_loc2 = 520 + np.argmin(y_land[520:])

ax2.scatter([x2[idx_loc1], x2[idx_loc2]], [y_land[idx_loc1], y_land[idx_loc2]],
            color=OCHRE, s=26, zorder=5)
ax2.scatter([x2[idx_glob]], [y_land[idx_glob]], color=BURGUNDY, s=30, zorder=6)

ax2.annotate(
    heb("מינימום מקומי"),
    xy=(x2[idx_loc1], y_land[idx_loc1]),
    xytext=(0.24, -0.10),
    color=OCHRE,
    fontsize=8.3,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.0, shrinkB=6),
)
ax2.annotate(
    heb("מינימום גלובלי"),
    xy=(x2[idx_glob], y_land[idx_glob]),
    xytext=(0.79, -0.25),
    color=BURGUNDY,
    fontsize=8.3,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax2.set_xlim(0.0, 1.0)
ax2.set_ylim(-0.48, 0.96)
ax2.set_xticks([])
ax2.set_yticks([])
ax2.set_xlabel("$x$")
ax2.set_ylabel("$f(x)$")
ax2.set_title(heb("(b) מינימה מקומיים לעומת גלובלי"))
ax2.grid(True, alpha=0.2)

fig.align_xlabels()
fig.tight_layout(w_pad=1.6)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
