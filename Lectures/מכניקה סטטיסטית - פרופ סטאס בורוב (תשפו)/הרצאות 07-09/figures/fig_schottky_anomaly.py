#!/usr/bin/env python3
"""Schottky anomaly of the two-state model and multi-level thermal spectroscopy:
(a) Exact heat capacity C/(N k_B) vs. k_B T / eps with low-T and high-T asymptotes.
(b) Three-level system (0, eps_1, eps_2 = 15 eps_1) exhibiting two distinct Schottky humps.
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.05)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.05))

# --- Panel (a): Two-level Schottky anomaly + asymptotes ---
t = np.linspace(0.02, 3.0, 700)
x = 1.0 / t
c_exact = (x**2) * np.exp(x) / (np.exp(x) + 1.0) ** 2

t_low = np.linspace(0.02, 0.32, 250)
x_low = 1.0 / t_low
c_low = (x_low**2) * np.exp(-x_low)

t_high = np.linspace(0.82, 3.0, 300)
c_high = 0.25 / (t_high**2)

t_star = 0.416778
c_max = 0.439229

ax1.plot(t, c_exact, color=NAVY, linewidth=2.0, label=heb(r"קיבול חום מדויק $C/(N k_B)$"), zorder=4)
ax1.plot(
    t_low,
    c_low,
    color=BURGUNDY,
    linestyle="--",
    linewidth=1.4,
    label=heb(r"גבול $T \to 0$: $x^2 e^{-x}$"),
    zorder=3,
)
ax1.plot(
    t_high,
    c_high,
    color=OCHRE,
    linestyle=":",
    linewidth=1.7,
    label=heb(r"גבול $T \to \infty$: $x^2 / 4$"),
    zorder=3,
)
ax1.scatter([t_star], [c_max], color=BURGUNDY, s=30, zorder=5)
ax1.axvline(t_star, color=SLATE, linestyle="-.", linewidth=0.85, alpha=0.75, zorder=1)
ax1.text(
    t_star + 0.04,
    c_max + 0.038,
    heb(r"שיא שוטקי"),
    color=BURGUNDY,
    ha="center",
    va="bottom",
    fontsize=8.8,
    bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.88),
    zorder=6,
)

ax1.set_xlim(0.0, 3.0)
ax1.set_ylim(0.0, 0.58)
ax1.set_xlabel(heb(r"טמפרטורה מנורמלת $k_B T / \epsilon$"))
ax1.set_ylabel(heb(r"קיבול חום $C / (N k_B)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ אנומליית שוטקי ואסימפטוטיקה"))
ax1.legend(loc="upper right", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.0)
ax1.grid(True, linestyle=":", alpha=0.6)

# --- Panel (b): Three-level system (0, eps_1, eps_2 = 15 eps_1) on log T axis ---
t3 = np.logspace(np.log10(0.08), np.log10(60.0), 900)
beta = 1.0 / t3
e1, e2 = 1.0, 15.0

# Exact canonical C / (N k_B) = beta^2 * (<E^2> - <E>^2) for single non-interacting particle
w0 = np.ones_like(beta)
w1 = np.exp(-beta * e1)
w2 = np.exp(-beta * e2)
Z3 = w0 + w1 + w2
mean_e = (e1 * w1 + e2 * w2) / Z3
mean_e2 = (e1**2 * w1 + e2**2 * w2) / Z3
c3 = (beta**2) * (mean_e2 - mean_e**2)

# Two-level reference (0, eps_1)
c2_ref = (beta**2) * np.exp(beta) / (np.exp(beta) + 1.0) ** 2

ax2.semilogx(t3, c3, color=NAVY, linewidth=2.0, label=heb(r"שלוש רמות $(0, \epsilon_1, 15\epsilon_1)$"), zorder=4)
ax2.semilogx(
    t3,
    c2_ref,
    color=SLATE,
    linestyle="--",
    linewidth=1.2,
    alpha=0.85,
    label=heb(r"שתי רמות $(0, \epsilon_1)$"),
    zorder=3,
)

# Mark the two Schottky humps cleanly
idx_p1 = np.argmax(c3[t3 < 2.0])
idx_p2 = np.argmax(c3[t3 > 2.0]) + np.sum(t3 <= 2.0)
ax2.scatter([t3[idx_p1], t3[idx_p2]], [c3[idx_p1], c3[idx_p2]], color=BURGUNDY, s=28, zorder=5)
ax2.text(t3[idx_p1] * 0.95, c3[idx_p1] + 0.035, heb(r"פער $\Delta_1$"), color=BURGUNDY, ha="center", va="bottom", fontsize=8.8)
ax2.text(t3[idx_p2], c3[idx_p2] + 0.035, heb(r"פער $\Delta_2$"), color=BURGUNDY, ha="center", va="bottom", fontsize=8.8)

ax2.set_xlim(0.08, 60.0)
ax2.set_ylim(0.0, 0.72)
ax2.xaxis.set_major_locator(FixedLocator([0.1, 1.0, 10.0]))
ax2.xaxis.set_major_formatter(FixedFormatter(["0.1", "1", "10"]))
ax2.xaxis.set_minor_locator(FixedLocator([]))
ax2.set_xlabel(heb(r"טמפרטורה מנורמלת $k_B T / \epsilon_1$"))
ax2.set_ylabel(heb(r"קיבול חום $C / (N k_B)$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ ספקטרוסקופיה תרמית רב-רמתית"))
ax2.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.0)
ax2.grid(True, linestyle=":", alpha=0.6)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
