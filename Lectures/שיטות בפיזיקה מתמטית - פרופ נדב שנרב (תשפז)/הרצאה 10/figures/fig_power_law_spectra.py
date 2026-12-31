#!/usr/bin/env python3
"""Power-law potentials V(x) = |x|^nu / 4 and WKB vs exact eigenvalues."""

from pathlib import Path
import numpy as np
from scipy import special, linalg
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.3, fig_height=3.05)

# Panel (a): Potentials V(x) = x^2/4, x^4/4, and high-power / infinite well on [-1, 1]
x = np.linspace(-2.4, 2.4, 800)
V2 = x**2 / 4.0
V4 = x**4 / 4.0
V20 = np.where(np.abs(x) < 1.25, x**20 / 4.0, np.nan)

# Panel (b): Spectra for eps = 1 (n = 0..6)
n_arr = np.arange(0, 7)
E_ho = n_arr + 0.5  # exact = WKB for V = x^2/4

# Quartic oscillator V = x^4/4 exact numerical via FD on [-8, 8]
N_grid = 2000
xg = np.linspace(-8.0, 8.0, N_grid)
dx = xg[1] - xg[0]
diag = 2.0 / dx**2 + xg**4 / 4.0
off = -np.ones(N_grid - 1) / dx**2
E_q_exact = linalg.eigh_tridiagonal(diag, off, select="i", select_range=(0, len(n_arr) - 1))[0]

c4 = special.gamma(0.25) ** 2 / (3.0 * np.sqrt(np.pi))
prefac_q = (np.pi / c4) ** (4.0 / 3.0)
n_dense = np.linspace(0.0, 6.2, 200)
E_q_wkb_dense = prefac_q * (n_dense + 0.5) ** (4.0 / 3.0)

# Infinite square well on [-1, 1] (L = 2, eps = 1): E_n = pi^2 (n+1)^2 / 4
n_well = np.arange(0, 3)  # m = 1, 2, 3 -> E = 2.47, 9.87, 22.21
E_well = (np.pi**2 / 4.0) * (n_well + 1) ** 2
n_well_dense = np.linspace(0.0, 2.45, 100)
E_well_dense = (np.pi**2 / 4.0) * (n_well_dense + 1) ** 2

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.05), gridspec_kw={"width_ratios": [1.0, 1.08]})

# --- Panel (a): Potential shapes ---
ax1.plot(x, V2, color=NAVY, lw=1.9, label=heb(r"הרמוני $x^2/4$"))
ax1.plot(x, V4, color=BURGUNDY, lw=1.9, label=heb(r"רביעי $x^4/4$"))
ax1.plot(x, V20, color=OCHRE, lw=1.5, ls="--", label=heb(r"חזקה גבוהה $x^{20}/4$"))
ax1.plot([-1.0, -1.0, 1.0, 1.0], [3.6, 0.0, 0.0, 3.6], color=SLATE, lw=1.4, ls=":",
         label=heb(r"בור אינסופי ($|x|<1$)"))

ax1.set_xlim(-2.35, 2.35)
ax1.set_ylim(-0.15, 3.55)
ax1.set_xticks([-2, -1, 0, 1, 2])
ax1.set_xlabel(heb(r"מיקום $x$"))
ax1.set_ylabel(heb(r"פוטנציאל $V(x)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ מעבר לפוטנציאל בור אינסופי"))
ax1.legend(loc="upper center", frameon=True, framealpha=0.93, edgecolor="#D5DCE2", fontsize=8.0)
ax1.grid(True, alpha=0.45)

# --- Panel (b): Eigenenergies E_n vs n (eps = 1) ---
ax2.plot(n_well_dense, E_well_dense, color=SLATE, lw=1.45, ls=":", zorder=2)
ax2.plot(n_well, E_well, "s", color=SLATE, ms=4.5,
         label=heb(r"בור אינסופי: $\propto (n+1)^2$"), zorder=3)

ax2.plot(n_dense, E_q_wkb_dense, color=BURGUNDY, lw=1.8,
         label=heb(r"רביעי: $\mathrm{WKB}\;\propto (n+\frac{1}{2})^{4/3}$"), zorder=3)
ax2.plot(n_arr, E_q_exact, "o", color=BURGUNDY, mfc="white", mew=1.4, ms=5.0,
         label=heb(r"רביעי מדויק (נומרי)"), zorder=5)

ax2.plot(n_arr, E_ho, "^-", color=NAVY, lw=1.7, ms=4.5,
         label=heb(r"הרמוני: $n+\frac{1}{2}$ (מדויק)"), zorder=4)

ax2.set_xlim(-0.35, 6.65)
ax2.set_ylim(-0.8, 30.5)
ax2.set_xticks(range(0, 7))
ax2.set_xlabel(heb(r"מספר קוונטי $n$"))
ax2.set_ylabel(heb(r"אנרגיה עצמית $E_n$ עבור $\epsilon=1$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ ספקטרום אנרגיות: מדויק מול $\mathrm{WKB}$"))
ax2.legend(loc="upper right", frameon=True, framealpha=0.95, edgecolor="#D5DCE2", fontsize=7.6, borderpad=0.35, handlelength=1.8)
ax2.grid(True, alpha=0.45)

fig.align_xlabels()
fig.tight_layout(w_pad=1.5)
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf)
print(f"Saved {out_pdf}")
