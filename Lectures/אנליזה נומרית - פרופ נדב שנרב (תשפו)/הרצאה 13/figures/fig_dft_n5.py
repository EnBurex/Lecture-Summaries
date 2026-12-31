from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.2, fig_height=2.82)

phi = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
N = len(phi)
k = np.arange(N)
A = np.fft.fft(phi)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 2.82), gridspec_kw={"width_ratios": [1.05, 1.12]})

# Panel (a): 5th roots of unity on the unit circle
theta = np.linspace(0, 2 * np.pi, 400)
ax1.plot(np.cos(theta), np.sin(theta), color=SLATE, lw=1.0, ls="-", alpha=0.65)
ax1.axhline(0, color=SLATE, lw=0.7, alpha=0.55)
ax1.axvline(0, color=SLATE, lw=0.7, alpha=0.55)

roots = np.exp(-2j * np.pi * np.arange(N) / N)

# Vertical conjugation lines
ax1.plot([roots[1].real, roots[4].real], [roots[1].imag, roots[4].imag],
         color=NAVY, lw=1.1, ls="--", alpha=0.75)
ax1.plot([roots[2].real, roots[3].real], [roots[2].imag, roots[3].imag],
         color=BURGUNDY, lw=1.1, ls="--", alpha=0.75)

colors_roots = [SLATE, NAVY, BURGUNDY, BURGUNDY, NAVY]
for m in range(N):
    ax1.scatter(roots[m].real, roots[m].imag, color=colors_roots[m], s=42, zorder=5)

# Labels placed cleanly in open whitespace with zero axis/line collisions
label_pos = {
    0: (1.28, 0.16, r"$x^0 = 1$"),
    1: (0.48, -1.18, r"$x^1$"),
    2: (-1.05, -0.82, r"$x^2$"),
    3: (-0.98, 0.90, r"$x^3 = (x^2)^*$"),
    4: (0.86, 1.15, r"$x^4 = (x^1)^*$"),
}
for m, (lx, ly, lbl) in label_pos.items():
    ax1.text(lx, ly, lbl, color=colors_roots[m], fontsize=8.8, ha="center", va="center")

ax1.set_aspect("equal", "box")
ax1.set_xlim(-1.62, 1.65)
ax1.set_ylim(-1.42, 1.42)
ax1.set_xticks([-1, 0, 1])
ax1.set_yticks([-1, 0, 1])
ax1.set_xlabel(r"$\mathrm{Re}(z)$")
ax1.set_ylabel(r"$\mathrm{Im}(z)$")
ax1.set_title(heb("(a) שורשי היחידה $x^m = e^{-2\\pi i m/5}$"))
ax1.grid(True, alpha=0.35)

# Panel (b): DFT amplitude spectrum |A_k|
mag = np.abs(A)
bar_colors = [SLATE, NAVY, BURGUNDY, BURGUNDY, NAVY]
ax2.bar(k, mag, width=0.52, color=bar_colors, alpha=0.88, edgecolor="none", zorder=3)

ax2.text(0, mag[0] + 0.38, r"$A_0 = 15$",
         ha="center", va="bottom", fontsize=8.8, color=SLATE)

# Symmetric pairing arrows above k=1,4 and k=2,3
ax2.annotate(
    "", xy=(4, 6.2), xytext=(1, 6.2),
    arrowprops=dict(arrowstyle="<->", color=NAVY, lw=1.0, ls="--", shrinkA=2, shrinkB=2)
)
ax2.text(2.5, 6.55, r"$A_4 = A_1^*$", color=NAVY, fontsize=9.0, ha="center", va="bottom")

ax2.annotate(
    "", xy=(3, 4.35), xytext=(2, 4.35),
    arrowprops=dict(arrowstyle="<->", color=BURGUNDY, lw=1.0, ls="--", shrinkA=2, shrinkB=2)
)
ax2.text(2.5, 4.70, r"$A_3 = A_2^*$", color=BURGUNDY, fontsize=9.0, ha="center", va="bottom")

ax2.set_xticks(k)
ax2.set_xticklabels([f"${m}$" for m in k])
ax2.set_xlim(-0.6, 4.6)
ax2.set_ylim(0, 17.6)
ax2.set_xlabel(heb("אינדקס המוד $k$"))
ax2.set_ylabel(r"$|A_k|$")
ax2.set_title(heb("(b) ספקטרום האמפליטודה של $\\vec{\\phi}=(1,2,3,4,5)$"))
ax2.grid(True, axis="y", alpha=0.45)

fig.align_xlabels()
plt.tight_layout(w_pad=1.5)
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
