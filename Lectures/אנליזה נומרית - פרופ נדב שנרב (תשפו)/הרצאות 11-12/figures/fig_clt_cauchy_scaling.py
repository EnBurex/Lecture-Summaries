#!/usr/bin/env python3
"""Figure 1: Gaussian vs. Cauchy heavy tails and dt-rescaling invariance of random-walk variance."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.95)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.95))
fig.subplots_adjust(wspace=0.28)

# --- Panel (a): Gaussian vs. Cauchy ---
eta = np.linspace(-5.5, 5.5, 600)
p_gauss = np.exp(-0.5 * eta**2) / np.sqrt(2.0 * np.pi)
p_cauchy = 1.0 / (np.pi * (1.0 + eta**2))

ax1.plot(eta, p_gauss, color=NAVY, lw=2.0, label=heb(r"גאוסית $\mathcal{N}(0,1)$"))
ax1.plot(eta, p_cauchy, color=BURGUNDY, lw=2.0, ls="--",
         label=heb(r"קושי $1/[\pi(1+\eta^2)]$"))

mask_tail = np.abs(eta) >= 2.2
ax1.fill_between(eta[eta >= 2.2], p_gauss[eta >= 2.2], p_cauchy[eta >= 2.2],
                 color=OCHRE, alpha=0.25)
ax1.fill_between(eta[eta <= -2.2], p_gauss[eta <= -2.2], p_cauchy[eta <= -2.2],
                 color=OCHRE, alpha=0.25)

ax1.annotate(
    heb("זנב כבד:\n" + r"$\overline{\eta^2} = \infty$"),
    xy=(3.4, 1.0 / (np.pi * (1.0 + 3.4**2))),
    xytext=(3.2, 0.23),
    fontsize=8.8,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax1.set_title(heb(r"(a) התפלגות בעלת שונות סופית מול קושי"), pad=7)
ax1.set_xlabel(heb(r"מהירות אקראית $\eta$"))
ax1.set_ylabel(heb(r"צפיפות הסתברות $P(\eta)$"))
ax1.set_xlim(-5.8, 5.8)
ax1.set_ylim(0, 0.55)
ax1.grid(True)
ax1.legend(loc="upper left", frameon=True, framealpha=0.94, edgecolor="#D5DCE2", fontsize=8.2)

# --- Panel (b): Scaling Delta t -> Delta t / 2 ---
x = np.linspace(-11.0, 11.0, 600)
T = 10.0
dt = 1.0
sig = 1.0

var_ref = dt * T * sig**2           # 10
var_half = (dt / 2.0) * T * sig**2  # 5
var_rescaled = (dt / 2.0) * T * (np.sqrt(2.0) * sig)**2  # 10

p_ref = np.exp(-x**2 / (2.0 * var_ref)) / np.sqrt(2.0 * np.pi * var_ref)
p_half = np.exp(-x**2 / (2.0 * var_half)) / np.sqrt(2.0 * np.pi * var_half)
p_rescaled = np.exp(-x**2 / (2.0 * var_rescaled)) / np.sqrt(2.0 * np.pi * var_rescaled)

ax2.plot(x, p_ref, color=NAVY, lw=2.2,
         label=heb(r"$\Delta t,\;\sigma$ (בסיס)"))
ax2.plot(x, p_half, color=BURGUNDY, lw=1.9, ls="--",
         label=heb(r"$\Delta t/2,\;\sigma$ (הצרה)"))
idx_pts = np.linspace(25, len(x) - 26, 26, dtype=int)
ax2.plot(x[idx_pts], p_rescaled[idx_pts], color=OCHRE, ls="none", marker="o",
         ms=3.6, mfc="white", mew=1.2,
         label=heb(r"$\Delta t/2,\;\sqrt{2}\sigma$ (שימור)"))

ax2.set_title(heb(r"(b) שימור התפלגות $\Delta X(T)$ בהקטנת $\Delta t$"), pad=7)
ax2.set_xlabel(heb(r"העתק מצטבר $\Delta X(T)$"))
ax2.set_ylabel(heb(r"צפיפות $P(\Delta X; T)$"))
ax2.set_xlim(-11.0, 11.0)
ax2.set_ylim(0, 0.275)
ax2.grid(True)
ax2.legend(loc="upper right", frameon=True, framealpha=0.94, edgecolor="#D5DCE2", fontsize=8.0)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
