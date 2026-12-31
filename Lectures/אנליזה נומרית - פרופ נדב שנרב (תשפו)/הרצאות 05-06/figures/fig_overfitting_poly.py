"""Figure 3: Underdetermined polynomial fitting and noise overfitting."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.0))
fig.subplots_adjust(wspace=0.28)

# --- Panel (a): 3 points with linear (underfit), quadratic (unique), two cubics (underdetermined) ---
x_pts = np.array([0.4, 1.6, 2.9])
y_pts = np.array([1.15, 2.25, 1.65])
xg = np.linspace(0.05, 3.35, 300)

# Linear least-squares fit
c1 = np.polyfit(x_pts, y_pts, 1)
# Exact quadratic fit
c2 = np.polyfit(x_pts, y_pts, 2)
# Exact cubics: y(x) = q(x) + a3 * (x-x1)(x-x2)(x-x3)
prod = (xg - x_pts[0]) * (xg - x_pts[1]) * (xg - x_pts[2])
y_quad = np.polyval(c2, xg)
y_cub1 = y_quad + 0.35 * prod
y_cub2 = y_quad - 0.32 * prod

ax1.plot(xg, np.polyval(c1, xg), color=SLATE, linewidth=1.4, linestyle="-",
         label=heb("קו ישר (2 פרמטרים)"))
ax1.plot(xg, y_quad, color=NAVY, linewidth=2.0,
         label=heb("פרבולה יחידה (3 פרמטרים)"))
ax1.plot(xg, y_cub1, color=BURGUNDY, linewidth=1.3, linestyle="--",
         label=heb("פולינום מעלה 3 (אינסוף פתרונות)"))
ax1.plot(xg, y_cub2, color=OCHRE, linewidth=1.3, linestyle="--")

ax1.scatter(x_pts, y_pts, color="black", edgecolor="white", linewidth=0.8, s=46, zorder=6)

ax1.set_xlim(0.05, 3.35)
ax1.set_ylim(0.35, 3.05)
ax1.set_xlabel(r"$x$")
ax1.set_ylabel(r"$y$")
ax1.set_title(heb("(a) התאמה ל-3 נקודות ותת-קביעה"))
ax1.grid(True)
ax1.legend(loc="lower center", frameon=True, framealpha=0.92, fontsize=7.5)

# --- Panel (b): Noisy linear trend vs high-degree polynomial stitching noise (overfitting) ---
rng = np.random.default_rng(21)
xn = np.linspace(0.3, 3.1, 7)
yn = 0.65 * xn + 0.5 + rng.normal(0.0, 0.24, size=len(xn))
xg2 = np.linspace(0.15, 3.25, 400)

p_lin = np.polyfit(xn, yn, 1)
p_deg6 = np.polyfit(xn, yn, 6)

ax2.plot(xg2, 0.65 * xg2 + 0.5, color=SLATE, linestyle=":", linewidth=1.4,
         label=heb("המגמה האמיתית"))
ax2.plot(xg2, np.polyval(p_lin, xg2), color=NAVY, linewidth=1.9,
         label=heb("מודל פשוט (ליניארי)"))
ax2.plot(xg2, np.polyval(p_deg6, xg2), color=BURGUNDY, linewidth=1.45, linestyle="--",
         label=heb(r"התאמת יתר (מעלה $6$)"))
ax2.scatter(xn, yn, color="black", edgecolor="white", linewidth=0.8, s=40, zorder=6)

ax2.set_xlim(0.15, 3.25)
ax2.set_ylim(0.1, 3.55)
ax2.set_xlabel(r"$x$")
ax2.set_ylabel(r"$y$")
ax2.set_title(heb("(b) התאמת יתר בנוכחות רעש"))
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.6)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
