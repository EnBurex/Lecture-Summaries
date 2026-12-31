from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.2, fig_height=3.05)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 3.05), gridspec_kw={"width_ratios": [1.15, 1.05]})

# Panel (a): Time-domain aliasing of f1 = 0.7 and f2 = f1 + 1/dt = 4.7 with dt = 0.25
dt = 0.25
f1 = 0.7
f2 = f1 + 1.0 / dt  # 4.7
t = np.linspace(0.0, 1.5, 1000)
tn = np.arange(0, 7) * dt

ax1.plot(t, np.sin(2 * np.pi * f2 * t), color=BURGUNDY, lw=1.0, alpha=0.72,
         label=heb("תדר גבוה $f_2 = f_1 + 1/\\Delta t$"))
ax1.plot(t, np.sin(2 * np.pi * f1 * t), color=NAVY, lw=1.9,
         label=heb("תדר נמוך $f_1$"))
ax1.scatter(tn, np.sin(2 * np.pi * f1 * tn), color=OCHRE, edgecolor="white",
            lw=0.7, s=54, zorder=6, label=heb("דגימות $t_n = n\\Delta t$"))

ax1.axhline(0, color=SLATE, lw=0.6, alpha=0.5)
ax1.set_xlim(0.0, 1.5)
ax1.set_ylim(-1.30, 1.95)
ax1.set_xlabel(heb("זמן $t$"))
ax1.set_ylabel(heb("אמפליטודת האות"))
ax1.set_title(heb("(a) התלכדות שני גלים בנקודות הדגימה"))
ax1.grid(True, alpha=0.35)
ax1.legend(loc="upper right", frameon=True, framealpha=0.94, fontsize=8.0)

# Panel (b): Frequency-domain folding onto [-f_N, f_N]
f_N = 0.5 / dt  # 2.0
ax2.axvspan(-f_N, f_N, color=NAVY, alpha=0.08, zorder=0)
ax2.axvline(-f_N, color=SLATE, lw=1.0, ls="--")
ax2.axvline(f_N, color=SLATE, lw=1.0, ls="--")
ax2.axhline(0, color=SLATE, lw=0.7)

amp1 = 0.62
amp2 = 0.42

# True component at f1 (navy)
ax2.vlines(f1, 0, amp1, color=NAVY, lw=2.4, zorder=4)
ax2.scatter([f1], [amp1], color=NAVY, s=42, zorder=5)

# Aliased addition stacked on top of f1 (ochre)
ax2.vlines(f1, amp1, amp1 + amp2, color=OCHRE, lw=2.4, zorder=4)
ax2.scatter([f1], [amp1 + amp2], color=OCHRE, s=42, zorder=5)

# Out-of-band component at f2 = f1 + 2*f_N (burgundy)
ax2.vlines(f2, 0, amp2, color=BURGUNDY, lw=2.4, zorder=4)
ax2.scatter([f2], [amp2], color=BURGUNDY, s=42, zorder=5)

# Curved folding arrow from f2 to f1 routed cleanly in open space
ax2.annotate(
    "", xy=(f1 + 0.22, amp1 + amp2 * 0.68), xytext=(f2 - 0.14, amp2 + 0.05),
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.4, connectionstyle="arc3,rad=0.28",
                    shrinkA=4, shrinkB=5)
)
# Shift label placed cleanly to the right of f_N
ax2.text(3.65, 0.96, heb("הסטה ב-$-1/\\Delta t$"),
         color=OCHRE, fontsize=8.3, ha="center", va="bottom",
         bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.88))

# Non-overlapping labels in completely separate regions
ax2.text(f1, amp1 + amp2 + 0.07, heb("סכום מדומה"), color=OCHRE, fontsize=8.2, ha="center", va="bottom")
ax2.text(f2, amp2 + 0.07, r"$f_2$", color=BURGUNDY, fontsize=9.2, ha="center", va="bottom")
ax2.text(-0.98, 0.78, heb("חלון\nנייקוויסט"), color=NAVY, fontsize=8.4, ha="center", va="center")

ax2.set_xticks([-f_N, 0, f1, f_N, f2])
ax2.set_xticklabels([r"$-f_N$", r"$0$", r"$f_1$", r"$f_N$", r"$f_2$"])
ax2.set_xlim(-2.6, 5.45)
ax2.set_ylim(0, 1.38)
ax2.set_xlabel(heb("תדר $f$"))
ax2.set_ylabel(heb("אמפליטודה ספקטרלית"))
ax2.set_title(heb("(b) קיפול ספקטרלי ($\\mathrm{Aliasing}$)"))
ax2.grid(True, axis="y", alpha=0.35)

fig.align_xlabels()
plt.tight_layout(w_pad=1.5)
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
