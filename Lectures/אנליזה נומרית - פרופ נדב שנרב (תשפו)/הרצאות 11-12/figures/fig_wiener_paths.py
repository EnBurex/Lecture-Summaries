#!/usr/bin/env python3
"""Figure 2: Wiener process sample paths at different dt resolutions and variance invariance."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.95)

rng = np.random.default_rng(42)

T = 1.0
sigma = 1.0
dt_fine = 0.001
n_fine = int(T / dt_fine)
t_fine = np.linspace(0.0, T, n_fine + 1)

# Single fine path, subsampled at coarser dt values so trajectories share exact macroscopic path
dW = sigma * np.sqrt(dt_fine) * rng.standard_normal(n_fine)
W_fine = np.concatenate([[0.0], np.cumsum(dW)])

step_med = 25   # dt = 0.025
step_coarse = 125  # dt = 0.125

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.95))
fig.subplots_adjust(wspace=0.28)

# --- Panel (a): Sample path at 3 resolutions ---
ax1.plot(t_fine, W_fine, color=NAVY, lw=0.9, alpha=0.92,
         label=heb(r"$\Delta t = 0.001$"))
ax1.plot(t_fine[::step_med], W_fine[::step_med], color=BURGUNDY, lw=1.4, ls="-",
         label=heb(r"$\Delta t = 0.025$"))
ax1.plot(t_fine[::step_coarse], W_fine[::step_coarse], color=OCHRE, lw=1.7, ls="--",
         marker="o", ms=3.8, mfc="white", mew=1.2,
         label=heb(r"$\Delta t = 0.125$"))

ax1.axhline(0.0, color=SLATE, lw=0.7, ls=":")
ax1.set_title(heb(r"(a) מסלול תהליך וינר ברזולוציות $\Delta t$ שונות"), pad=7)
ax1.set_xlabel(heb(r"זמן $t$"))
ax1.set_ylabel(heb(r"מיקום $X(t)$"))
ax1.set_xlim(0.0, 1.0)
ax1.grid(True)
ax1.legend(loc="lower left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.5)

# --- Panel (b): Ensemble variance across M realizations ---
M = 6000
for dt_val, col, mk, lbl in [
    (0.125, OCHRE, "o", r"$\Delta t = 0.125$"),
    (0.025, BURGUNDY, "s", r"$\Delta t = 0.025$"),
    (0.005, NAVY, None, r"$\Delta t = 0.005$"),
]:
    n_steps = int(round(T / dt_val))
    t_grid = np.linspace(0.0, T, n_steps + 1)
    increments = sigma * np.sqrt(dt_val) * rng.standard_normal((M, n_steps))
    paths = np.hstack([np.zeros((M, 1)), np.cumsum(increments, axis=1)])
    var_emp = np.mean(paths**2, axis=0)
    if mk is not None:
        stride = max(1, len(t_grid) // 9)
        ax2.plot(t_grid[::stride], var_emp[::stride], color=col, ls="none",
                 marker=mk, ms=4.3, mfc="white", mew=1.25, label=heb(lbl))
    else:
        ax2.plot(t_grid, var_emp, color=col, lw=2.0, label=heb(lbl))

t_th = np.linspace(0.0, T, 100)
ax2.plot(t_th, sigma**2 * t_th, color=SLATE, lw=1.5, ls="--",
         label=heb(r"תיאוריה $\sigma^2 t$"))

ax2.set_title(heb(r"(b) אי-תלות השונות $\overline{X^2(t)}$ בצעד $\Delta t$"), pad=7)
ax2.set_xlabel(heb(r"זמן $t$"))
ax2.set_ylabel(heb(r"שונות $\overline{X^2(t)}$"))
ax2.set_xlim(0.0, 1.02)
ax2.set_ylim(0.0, 1.08)
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.5)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
