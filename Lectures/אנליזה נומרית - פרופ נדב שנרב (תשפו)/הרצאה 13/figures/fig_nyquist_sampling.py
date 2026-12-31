from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=9.8, fig_width=6.0, fig_height=4.35)

t = np.linspace(0.0, 3.0, 1200)
y = np.sin(2 * np.pi * t)

fig, axes = plt.subplots(3, 1, figsize=(6.0, 4.35), sharex=True, sharey=True)

# (a) Delta t = 1 (undersampling at period T)
ax = axes[0]
ax.plot(t, y, color=SLATE, lw=1.3, alpha=0.65, label=heb("האות הרציף $f(t)=\\sin(2\\pi t)$"))
t_s1 = np.array([0.25, 1.25, 2.25])
y_s1 = np.sin(2 * np.pi * t_s1)
ax.axhline(1.0, color=BURGUNDY, lw=1.2, ls="--", alpha=0.85, label=heb("שחזור כוזב (קבוע)"))
ax.scatter(t_s1, y_s1, color=BURGUNDY, s=44, zorder=5, label=heb("דגימות $\\Delta t = 1$"))
ax.set_title(heb("(a) דגימת חסר ($\\Delta t = 1 = T$) — אובדן מלא של התנודה"))
ax.legend(loc="lower right", ncol=3, frameon=True, framealpha=0.92, fontsize=8.2, columnspacing=1.0)
ax.grid(True, alpha=0.4)

# (b) Delta t = 1/2 (critical boundary)
ax = axes[1]
ax.plot(t, y, color=SLATE, lw=1.3, alpha=0.65)
t_s2 = np.arange(0.25, 3.0, 0.5)
y_s2 = np.sin(2 * np.pi * t_s2)
ax.plot(t_s2, y_s2, color=NAVY, lw=1.1, ls="--", alpha=0.8, label=heb("פאזה גנרית ($\\pm 1$)"))
ax.scatter(t_s2, y_s2, color=NAVY, s=42, zorder=5)
t_zero = np.arange(0.0, 3.01, 0.5)
ax.scatter(t_zero, np.zeros_like(t_zero), facecolors="white", edgecolors=OCHRE,
           lw=1.6, s=44, zorder=6, label=heb("פאזה גרועה ביותר (אפסים)"))
ax.set_title(heb("(b) הגבול הקריטי ($\\Delta t = 1/2$) — לכידת התנודה אך תלות בפאזה"))
ax.legend(loc="lower right", ncol=2, frameon=True, framealpha=0.92, fontsize=8.2)
ax.grid(True, alpha=0.4)

# (c) Delta t = 0.4 < 1/2 (strict oversampling + sinc reconstruction)
ax = axes[2]
ax.plot(t, y, color=SLATE, lw=2.2, alpha=0.45, label=heb("האות המקורי"))
dt3 = 0.4
n_wide = np.arange(-40, 50)
t_wide = n_wide * dt3
y_wide = np.sin(2 * np.pi * t_wide)
y_rec = np.sum(y_wide[:, None] * np.sinc((t[None, :] - t_wide[:, None]) / dt3), axis=0)
mask_vis = (t_wide >= 0.0) & (t_wide <= 3.0)
ax.plot(t, y_rec, color=NAVY, lw=1.3, ls="--", label=heb("שחזור וויטאקר–שנון"))
ax.scatter(t_wide[mask_vis], y_wide[mask_vis], color=OCHRE, s=42, zorder=5, label=heb("דגימות $\\Delta t = 0.4$"))
ax.set_title(heb("(c) דגימת יתר ($\\Delta t = 0.4 < 1/2$) — שחזור מדויק של הגל"))
ax.legend(loc="lower right", ncol=3, frameon=True, framealpha=0.92, fontsize=8.2, columnspacing=1.0)
ax.grid(True, alpha=0.4)

for ax in axes:
    ax.axhline(0, color="#888888", lw=0.6, alpha=0.6)
    ax.set_ylim(-1.42, 1.35)
    ax.set_ylabel(r"$f(t)$")

axes[-1].set_xlim(0.0, 3.0)
axes[-1].set_xlabel(heb("זמן $t$ (ביחידות מחזור $T=1$)"))

fig.align_ylabels(axes)
plt.tight_layout(h_pad=0.62)
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
