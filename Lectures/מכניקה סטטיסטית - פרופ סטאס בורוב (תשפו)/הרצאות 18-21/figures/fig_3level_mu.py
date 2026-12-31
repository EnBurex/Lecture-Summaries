#!/usr/bin/env python3
"""Two-panel plot for the 3-level fermion model (e1=0, e2=1, e3=3, N_bar=4):
(a) Exact numerical mu(T) vs low-T closed-form approximation and T->0 midpoint;
(b) Thermal population of each spin-degenerate energy level 2*f(epsilon_j)."""

from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.5, fig_height=3.05)

e1, e2, e3 = 0.0, 1.0, 3.0
N_target = 4.0

kT = np.linspace(0.03, 1.5, 300)
mu_exact = np.empty_like(kT)
mu_approx = np.empty_like(kT)

for idx, t in enumerate(kT):
    beta = 1.0 / t
    func = lambda m: 2.0 * (
        1.0 / (1.0 + np.exp(np.clip(beta * (e1 - m), -200, 200)))
        + 1.0 / (1.0 + np.exp(np.clip(beta * (e2 - m), -200, 200)))
        + 1.0 / (1.0 + np.exp(np.clip(beta * (e3 - m), -200, 200)))
    ) - N_target
    mu_exact[idx] = brentq(func, -5.0, 10.0)
    # Stable evaluation of (1/(2 beta)) * ln((e^{beta e1} + e^{beta e2}) * e^{beta e3})
    mu_approx[idx] = 0.5 * (e2 + e3) + 0.5 * t * np.log1p(np.exp(-beta * (e2 - e1)))

n1 = 2.0 / (1.0 + np.exp((e1 - mu_exact) / kT))
n2 = 2.0 / (1.0 + np.exp((e2 - mu_exact) / kT))
n3 = 2.0 / (1.0 + np.exp((e3 - mu_exact) / kT))

fig, (ax1, ax2) = plt.subplots(1, 2, gridspec_kw={"wspace": 0.28})

# --- Panel (a): Chemical potential mu(T) ---
ax1.plot(kT, mu_exact, color=NAVY, lw=1.9, label=heb(r"פתרון נומרי מדויק $\mu(T)$"))
ax1.plot(kT, mu_approx, color=BURGUNDY, lw=1.6, ls="--", label=heb(r"קירוב טמפ' נמוכות"))
ax1.axhline(0.5 * (e2 + e3), color=SLATE, lw=1.2, ls=":", label=heb(r"גבול $T \to 0$: $(\epsilon_2+\epsilon_3)/2$"))
ax1.axhline(e2, color=OCHRE, lw=0.9, ls="-.", alpha=0.7)
ax1.axhline(e3, color=OCHRE, lw=0.9, ls="-.", alpha=0.7)
ax1.text(1.46, e2 + 0.06, r"$\epsilon_2$", color=OCHRE, fontsize=9.0, ha="right", va="bottom")
ax1.text(1.46, e3 - 0.07, r"$\epsilon_3$", color=OCHRE, fontsize=9.0, ha="right", va="top")

ax1.set_xlim(0.0, 1.5)
ax1.set_ylim(0.85, 3.15)
ax1.set_xlabel(heb(r"אנרגיה תרמית $k_B T / (\epsilon_2 - \epsilon_1)$"))
ax1.set_ylabel(heb(r"פוטנציאל כימי $\mu$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ פוטנציאל כימי $\mu(T)$ עבור $\bar{N}=4$"))
ax1.grid(True)
ax1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92, edgecolor="#D5DCE2", fontsize=7.9)

# --- Panel (b): Level occupations 2 f(epsilon_j) ---
ax2.plot(kT, n1, color=NAVY, lw=1.8, label=r"$2 f(\epsilon_1)$")
ax2.plot(kT, n2, color=OCHRE, lw=1.8, ls="-.", label=r"$2 f(\epsilon_2)$")
ax2.plot(kT, n3, color=BURGUNDY, lw=1.8, ls="--", label=r"$2 f(\epsilon_3)$")
ax2.axhline(4.0 / 3.0, color=SLATE, lw=1.1, ls=":")
ax2.text(1.46, 4.0 / 3.0 - 0.05, r"$4/3$", color=SLATE, fontsize=8.5, ha="right", va="top")

ax2.set_xlim(0.0, 1.5)
ax2.set_ylim(-0.08, 2.18)
ax2.set_yticks([0.0, 0.5, 1.0, 1.5, 2.0])
ax2.set_xlabel(heb(r"אנרגיה תרמית $k_B T / (\epsilon_2 - \epsilon_1)$"))
ax2.set_ylabel(heb(r"אכלוס ממוצע לרמה $2f(\epsilon_j)$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ אכלוס הרמות באילוץ $\bar{N}=4$"))
ax2.grid(True)
ax2.legend(
    loc="center left",
    bbox_to_anchor=(0.02, 0.43),
    frameon=True,
    facecolor="white",
    framealpha=0.95,
    edgecolor="#D5DCE2",
    fontsize=8.3,
)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
print(f"Saved {out_path}")
