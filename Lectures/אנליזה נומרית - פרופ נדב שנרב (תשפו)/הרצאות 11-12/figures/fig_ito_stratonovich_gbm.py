#!/usr/bin/env python3
"""Figure 4: Ito vs. Stratonovich divergence and Geometric Brownian Motion non-ergodic regime."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.05)

rng = np.random.default_rng(123)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.05))
fig.subplots_adjust(wspace=0.29)

# --- Panel (a): Ito vs. Stratonovich for x_dot = sigma * x * eta(t) ---
T1 = 2.0
sigma = 1.0
dt = 0.005
n1 = int(T1 / dt)
t1 = np.linspace(0.0, T1, n1 + 1)
M1 = 8000

delta = sigma * np.sqrt(dt) * rng.standard_normal((M1, n1))
# Ito (Euler-Maruyama): x_{k+1} = x_k * (1 + delta_k)
# Stratonovich (implicit midpoint): x_{k+1} = x_k * (1 + delta_k/2) / (1 - delta_k/2)
x_ito = np.ones((M1, n1 + 1))
x_str = np.ones((M1, n1 + 1))
x_ito[:, 1:] = np.cumprod(1.0 + delta, axis=1)
x_str[:, 1:] = np.cumprod((1.0 + 0.5 * delta) / (1.0 - 0.5 * delta), axis=1)

# Plot empirical medians and means vs exact curves
stride = 40
t_s = t1[::stride]

ax1.semilogy(t1, np.exp(0.5 * sigma**2 * t1), color=BURGUNDY, lw=1.9, ls="--",
             label=heb(r"סטרטונוביץ': $\overline{x}=e^{+\sigma^2 t/2}$"))
ax1.semilogy(t_s, np.mean(x_str[:, ::stride], axis=0), color=BURGUNDY, ls="none",
             marker="s", ms=3.5, mfc="white", mew=1.0)

ax1.semilogy(t1, np.ones_like(t1), color=SLATE, lw=1.8, ls="-",
             label=heb(r"$\overline{x}_{\mathrm{Ito}} = x_{\mathrm{med,Strat}} = 1$"))
ax1.semilogy(t_s, np.median(x_str[:, ::stride], axis=0), color=BURGUNDY, ls="none",
             marker="o", ms=3.5, mfc="white", mew=1.0)
ax1.semilogy(t_s, np.mean(x_ito[:, ::stride], axis=0), color=NAVY, ls="none",
             marker="^", ms=3.5, mfc="white", mew=1.0)

ax1.semilogy(t1, np.exp(-0.5 * sigma**2 * t1), color=NAVY, lw=2.1, ls="-",
             label=heb(r"איטו: $x_{\mathrm{med}}=e^{-\sigma^2 t/2}$"))
ax1.semilogy(t_s, np.median(x_ito[:, ::stride], axis=0), color=NAVY, ls="none",
             marker="o", ms=3.5, mfc="white", mew=1.0)

ax1.set_title(heb(r"(a) פער קבוע בין איטו לסטרטונוביץ' ($\sigma=1$)"), pad=7)
ax1.set_xlabel(heb(r"זמן $t$"))
ax1.set_ylabel(heb(r"ערך $x(t)/x_0$ (סולם לוגריתמי)"))
ax1.set_xlim(0.0, T1)
ax1.set_ylim(0.22, 4.8)
ax1.yaxis.set_major_locator(FixedLocator([0.25, 0.5, 1.0, 2.0, 4.0]))
ax1.yaxis.set_major_formatter(FixedFormatter(["0.25", "0.5", "1", "2", "4"]))
ax1.yaxis.set_minor_locator(FixedLocator([]))
ax1.grid(True, which="major")
ax1.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=7.9)

# --- Panel (b): Geometric Brownian Motion with 0 < lambda < mu^2 / 2 ---
lam = 0.30
mu = 1.00
T2 = 5.0
dt2 = 0.01
n2 = int(T2 / dt2)
t2 = np.linspace(0.0, T2, n2 + 1)

# Exact Ito solution: x(t) = exp((lam - mu^2/2)t + mu W(t))
n_sample = 14
dW2 = np.sqrt(dt2) * rng.standard_normal((n_sample, n2))
W2 = np.hstack([np.zeros((n_sample, 1)), np.cumsum(dW2, axis=1)])
x_paths = np.exp((lam - 0.5 * mu**2) * t2 + mu * W2)

for k in range(n_sample):
    ax2.semilogy(t2, x_paths[k], color=SLATE, lw=0.75, alpha=0.35)

ax2.semilogy(t2, np.exp(lam * t2), color=BURGUNDY, lw=2.1, ls="--",
             label=heb(r"תוחלת $\overline{x(t)} = e^{\lambda t}$"))
ax2.semilogy(t2, np.exp((lam - 0.5 * mu**2) * t2), color=NAVY, lw=2.2, ls="-",
             label=heb(r"חציון $e^{(\lambda - \mu^2/2)t}$"))
ax2.axhline(1.0, color=OCHRE, lw=0.9, ls=":")

ax2.set_title(heb(r"(b) תנועה בראונית גאומטרית ($\lambda=0.3,\;\mu=1$)"), pad=7)
ax2.set_xlabel(heb(r"זמן $t$"))
ax2.set_ylabel(heb(r"ערך $x(t)/x_0$ (סולם לוגריתמי)"))
ax2.set_xlim(0.0, T2)
ax2.set_ylim(0.015, 30.0)
ax2.yaxis.set_major_locator(FixedLocator([0.02, 0.1, 1.0, 10.0]))
ax2.yaxis.set_major_formatter(FixedFormatter(["0.02", "0.1", "1", "10"]))
ax2.yaxis.set_minor_locator(FixedLocator([]))
ax2.grid(True, which="major")
ax2.legend(loc="lower left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.3)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
