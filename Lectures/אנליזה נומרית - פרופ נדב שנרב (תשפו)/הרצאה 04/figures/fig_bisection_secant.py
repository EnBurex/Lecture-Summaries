from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 2.75), dpi=150)

# --- Panel (a): Secant method convergence ---
f_good = lambda x: 0.45 * (x**2 - 1.5)
x_g = np.linspace(0.2, 2.2, 300)
ax1.axhline(0, color=SLATE, lw=0.8, zorder=1)
ax1.plot(x_g, f_good(x_g), color=NAVY, lw=1.8, label=heb("$f(x)$"), zorder=3)

x1, x2 = 0.4, 2.0
y1, y2 = f_good(x1), f_good(x2)
x3 = x2 - y2 * (x2 - x1) / (y2 - y1)
y3 = f_good(x3)
x4 = x3 - y3 * (x3 - x2) / (y3 - y2)

ax1.plot([x1, x2], [y1, y2], color=BURGUNDY, lw=1.2, ls="--", label=heb("מיתר (סקאנט)"), zorder=4)
ax1.plot([x3, x3], [0, y3], color=SLATE, lw=0.9, ls=":", zorder=2)
ax1.plot([x2, x3], [y2, y3], color=OCHRE, lw=1.2, ls="--", zorder=4)

ax1.scatter([x1, x2, x3], [y1, y2, y3], color=BURGUNDY, s=24, zorder=5)
ax1.scatter([x3, x4], [0, 0], color=OCHRE, s=22, marker="D", zorder=6)
r_exact = np.sqrt(1.5)
ax1.scatter([r_exact], [0], color=NAVY, s=30, zorder=7)

ax1.text(x1, y1 - 0.20, "$x_1$", color=BURGUNDY, ha="center", fontsize=9.5)
ax1.text(x2 - 0.16, y2 + 0.04, "$x_2$", color=BURGUNDY, ha="right", fontsize=9.5)
ax1.text(x3 - 0.08, 0.16, "$x_3$", color=OCHRE, ha="right", fontsize=9.5)
ax1.text(r_exact + 0.15, -0.22, "$x^*$", color=NAVY, ha="left", fontsize=9.5)

ax1.set_xlim(0.15, 2.25)
ax1.set_ylim(-0.95, 1.45)
ax1.set_xlabel("$x$")
ax1.set_ylabel("$f(x)$")
ax1.set_title(heb("(a) התכנסות שיטת המיתר"))
ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=8.5)
ax1.grid(True, alpha=0.22)

# --- Panel (b): Secant escape hazard on flat plateau ---
f_flat = lambda x: np.tanh(3.2 * (x - 0.35)) - 0.55
x_f = np.linspace(-1.3, 1.85, 350)
ax2.axhline(0, color=SLATE, lw=0.8, zorder=1)
ax2.plot(x_f, f_flat(x_f), color=NAVY, lw=1.8, zorder=3)

xf1, xf2 = -0.05, 1.65
yf1, yf2 = f_flat(xf1), f_flat(xf2)
xf3 = xf2 - yf2 * (xf2 - xf1) / (yf2 - yf1)
yf3 = f_flat(xf3)

ax2.plot([xf1, xf2], [yf1, yf2], color=SLATE, lw=1.1, ls="--", zorder=4)
ax2.plot([xf3, xf3], [0, yf3], color=SLATE, lw=0.8, ls=":", zorder=2)
x_esc = np.linspace(-1.25, xf2, 50)
slope_esc = (yf3 - yf2) / (xf3 - xf2)
y_esc = yf2 + slope_esc * (x_esc - xf2)
ax2.plot(x_esc, y_esc, color=BURGUNDY, lw=1.35, ls="--", label=heb("בריחה מהקטע"), zorder=4)
ax2.plot([xf1, xf3], [yf1, yf3], color=OCHRE, lw=1.35, ls="-.", label=heb("\u200eFalse Position"), zorder=4)

ax2.scatter([xf1, xf2, xf3], [yf1, yf2, yf3], color=BURGUNDY, s=24, zorder=5)
ax2.text(xf1 + 0.08, yf1 - 0.14, "$x_1$", color=BURGUNDY, ha="left", fontsize=9.5)
ax2.text(xf2 + 0.02, yf2 + 0.11, "$x_2$", color=BURGUNDY, ha="center", fontsize=9.5)
ax2.text(xf3 - 0.04, yf3 + 0.12, "$x_3$", color=BURGUNDY, ha="right", fontsize=9.5)

ax2.annotate(
    heb("חריגה שמאלה"),
    xy=(-1.18, yf2 + slope_esc * (-1.18 - xf2)),
    xytext=(-0.82, -0.45),
    color=BURGUNDY,
    fontsize=8.5,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax2.set_xlim(-1.3, 1.85)
ax2.set_ylim(-1.65, 0.85)
ax2.set_xlabel("$x$")
ax2.set_ylabel("$f(x)$")
ax2.set_title(heb("(b) בריחה באזור שטוח לעומת כליאה"))
ax2.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.0)
ax2.grid(True, alpha=0.22)

fig.align_xlabels()
fig.tight_layout(w_pad=1.6)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
