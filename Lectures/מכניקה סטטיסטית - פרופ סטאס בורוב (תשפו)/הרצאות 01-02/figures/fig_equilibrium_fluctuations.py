#!/usr/bin/env python3
"""Figure 3: Statistical equilibrium (stationary average + fluctuations) vs. non-equilibrium drift."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

rng = np.random.default_rng(42)
t = np.linspace(0, 10.0, 500)

# Stationary equilibrium magnetization with microscopic thermal fluctuations (AR(1)-like noise)
M_eq_mean = 1.0
noise = np.zeros_like(t)
for i in range(1, len(t)):
    noise[i] = 0.86 * noise[i - 1] + 0.085 * rng.standard_normal()
M_eq = M_eq_mean + noise

# Non-equilibrium time-dependent macroscopic average (e.g. damped oscillation / drift)
M_noneq = 1.0 + 0.62 * np.sin(0.68 * t) * np.exp(-0.08 * t)

fig, ax = plt.subplots(figsize=(6.0, 3.1))

ax.axhline(M_eq_mean, color=NAVY, lw=2.0,
           label=heb(r"ממוצע בשיווי משקל: $\langle M \rangle = \mathrm{const}$"))
ax.plot(t, M_eq, color=BURGUNDY, lw=1.15, alpha=0.92,
        label=heb(r"מדידה רגעית $M(t)$ עם תנודות תרמיות"))
ax.plot(t, M_noneq, color=OCHRE, lw=1.9, ls="--",
        label=heb(r"ממוצע מחוץ לשיווי משקל: $\langle M(t) \rangle$"))

# Shaded fluctuation band around equilibrium mean
band = 2.0 * np.std(noise)
ax.fill_between(t, M_eq_mean - band, M_eq_mean + band, color=NAVY, alpha=0.08)

ax.set_xlabel(heb(r"זמן $t$"))
ax.set_ylabel(heb(r"מגנטיזציה כוללת $M(t) = \sum_i s_i(t)$"))
ax.set_title(heb(r"שיווי משקל סטטיסטי: תנודות מיקרוסקופיות סביב ממוצע קבוע בזמן"), fontsize=10.8, pad=7)
ax.set_xlim(0, 10.0)
ax.set_ylim(0.15, 1.88)
ax.grid(True, color=SLATE, alpha=0.22, lw=0.6)
ax.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.94,
          edgecolor=SLATE, fontsize=8.8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
