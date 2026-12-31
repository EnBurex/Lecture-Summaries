#!/usr/bin/env python3
"""Infinite square well with V(x) = V0*sin(pi*x/L): energy regimes & WKB accuracy."""

from pathlib import Path
import numpy as np
from scipy import integrate, optimize
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.3, fig_height=2.95)

# Panel (a): V(x) = V0 * sin(pi*x/L) inside [0, L] (L = 1, V0 = 1)
L = 1.0
V0 = 1.0
x = np.linspace(0.0, L, 400)
Vx = V0 * np.sin(np.pi * x / L)

# Panel (b): Exact spectral Fourier sine-basis eigenvalues vs WKB for -eps^2 y'' + sin(pi x) y = E y on [0, 1]
eps = 0.25  # E_1 > V0 = 1 (no turning points for any n >= 1)
M_basis = 60
H = np.zeros((M_basis, M_basis))
for j in range(1, M_basis + 1):
    H[j - 1, j - 1] = (eps * j * np.pi / L) ** 2
    for k in range(1, M_basis + 1):
        val = 0.0
        for sign, m in ((1, abs(j - k)), (-1, j + k)):
            if m % 2 == 0:
                val += sign * (2.0 * V0 / (np.pi * (1.0 - m * m)))
        H[j - 1, k - 1] += val

n_vals = np.arange(1, 13)
E_exact = np.linalg.eigvalsh(H)[: len(n_vals)]

E_wkb = np.zeros_like(E_exact)
for idx, n in enumerate(n_vals):
    target = eps * n * np.pi
    def resid(E):
        val, _ = integrate.quad(lambda t: np.sqrt(E - V0 * np.sin(np.pi * t / L)), 0.0, L)
        return val - target
    E_wkb[idx] = optimize.brentq(resid, V0 + 1e-9, (eps * n * np.pi / L) ** 2 + V0 + 2.0)

rel_err_pct = 100.0 * np.abs(E_wkb - E_exact) / E_exact

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 2.95), gridspec_kw={"width_ratios": [1.05, 1.0]})

# --- Panel (a): Potential & turning points ---
ax1.plot(x, Vx, color=NAVY, lw=2.0)
ax1.axvline(0.0, color=SLATE, lw=2.0)
ax1.axvline(L, color=SLATE, lw=2.0)
ax1.axvspan(-0.12, 0.0, color=SLATE, alpha=0.14)
ax1.axvspan(L, 1.12, color=SLATE, alpha=0.14)

E_high_line = 1.56
E_low_line = 0.68
x_tp1 = np.arcsin(E_low_line / V0) / np.pi
x_tp2 = 1.0 - x_tp1

mask_forb = (x >= x_tp1) & (x <= x_tp2)
ax1.fill_between(x[mask_forb], E_low_line, Vx[mask_forb], color=BURGUNDY, alpha=0.17)

ax1.hlines(E_high_line, 0.0, L, color=OCHRE, lw=1.6, ls="--")
ax1.hlines(E_low_line, 0.0, L, color=BURGUNDY, lw=1.6, ls="-.")
ax1.plot([x_tp1, x_tp2], [E_low_line, E_low_line], "o", color=BURGUNDY, ms=5.0, zorder=5)

ax1.text(0.50, E_high_line + 0.07, heb(r"$E > \max V$: ללא נקודות מפנה"),
         color=OCHRE, ha="center", va="bottom", fontsize=8.6)
ax1.text(0.50, 0.30, heb(r"$E < \max V$" + "\n" + r"שתי נקודות מפנה"),
         color=BURGUNDY, ha="center", va="center", fontsize=8.4)
ax1.text(x_tp1 - 0.025, E_low_line + 0.06, r"$x_1$", color=BURGUNDY, ha="right", va="bottom", fontsize=9.0)
ax1.text(x_tp2 + 0.025, E_low_line + 0.06, r"$x_2$", color=BURGUNDY, ha="left", va="bottom", fontsize=9.0)

ax1.set_xlim(-0.10, 1.10)
ax1.set_ylim(-0.08, 1.96)
ax1.set_xticks([0.0, 0.5, 1.0])
ax1.set_xticklabels([r"$0$", r"$L/2$", r"$L$"])
ax1.set_yticks([0.0, 1.0])
ax1.set_yticklabels([r"$0$", r"$V_0$"])
ax1.set_xlabel(heb(r"מיקום $x$"))
ax1.set_ylabel(heb(r"אנרגיה"))
ax1.set_title(heb(r"$\mathrm{(a)}$ משטרי אנרגיה בבור אינסופי"))
ax1.grid(True, alpha=0.45)

# --- Panel (b): WKB relative error vs n ---
ax2.semilogy(n_vals, rel_err_pct, "o-", color=NAVY, lw=1.7, ms=4.4,
             label=heb(r"שגיאה יחסית של $\mathrm{WKB}$"))
ref_n = np.linspace(1.6, 12.0, 100)
ref_curve = (rel_err_pct[-1] * (n_vals[-1] ** 4)) * (ref_n ** -4.0)
ax2.semilogy(ref_n, ref_curve, "--", color=OCHRE, lw=1.35,
             label=heb(r"דעיכה אסימפטוטית $\propto n^{-4}$"))

ax2.set_xlim(0.5, 12.5)
ax2.set_ylim(5e-4, 30.0)
ax2.set_xticks([1, 3, 6, 9, 12])
ax2.set_xlabel(heb(r"מספר קוונטי $n$"))
ax2.set_ylabel(heb(r"שגיאה יחסית ($\%$)"))
ax2.set_title(heb(r"$\mathrm{(b)}$ התכנסות $\mathrm{WKB}$ באנרגיות גבוהות"))
ax2.legend(loc="upper right", frameon=True, framealpha=0.94, edgecolor="#D5DCE2", fontsize=8.4)
ax2.grid(True, which="major", alpha=0.55)

fig.align_xlabels()
fig.tight_layout(w_pad=1.6)
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf)
print(f"Saved {out_pdf} | err[0]={rel_err_pct[0]:.3f}%, err[-1]={rel_err_pct[-1]:.5f}%")
