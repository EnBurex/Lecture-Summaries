from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.0, fig_height=3.3)

N = np.logspace(1, 6, 300)
c_naive = N**2
c_half = 0.5 * N**2
c_fft = N * np.log2(N)
c_fft_mul = 0.5 * N * np.log2(N)

fig, ax = plt.subplots(figsize=(6.0, 3.3))

ax.loglog(N, c_naive, color=BURGUNDY, lw=2.0, label=heb("חישוב ישיר — $N^2$"))
ax.loglog(N, c_half, color=SLATE, lw=1.4, ls="--", label=heb("צמידות הרמיטית — $N^2 / 2$"))
ax.loglog(N, c_fft, color=NAVY, lw=2.1, label=heb("אלגוריתם קולי–טוקי — $N \\log_2 N$"))
ax.loglog(N, c_fft_mul, color=OCHRE, lw=1.5, ls=":", label=heb("כפלים מרוכבים בלבד — $(N/2)\\log_2 N$"))

ax.fill_between(N, c_fft, c_naive, color=OCHRE, alpha=0.10)

# Symbolic speedup gap indicator at N=10^4
N_pt = 1e4
y_top = N_pt**2
y_bot = N_pt * np.log2(N_pt)
ax.annotate(
    "", xy=(N_pt, y_bot * 1.28), xytext=(N_pt, y_top / 1.28),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.35)
)
y_mid = np.sqrt(y_top * y_bot)
ax.text(N_pt * 1.38, y_mid, heb("יחס ההאצה\n$N / \\log_2 N$"), color=OCHRE, fontsize=9.2,
        ha="left", va="center",
        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.88))

ax.set_xlim(10, 1e6)
ax.set_ylim(10, 2e12)
ax.set_xlabel(heb("אורך הסדרה $N$"))
ax.set_ylabel(heb("מספר פעולות אריתמטיות"))
ax.set_title(heb("השוואת סיבוכיות חישובית בין $\\mathrm{DFT}$ נאיבי ל-$\\mathrm{FFT}$"))
ax.grid(True, which="major", alpha=0.55)
ax.grid(True, which="minor", alpha=0.22)
ax.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D0D7DE")

plt.tight_layout()
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
