#!/usr/bin/env python3
"""Two-panel plot of the Fermi-Dirac occupation probability f(epsilon) and its
negative derivative -df/depsilon showing thermal activity localized in mu +/- k_B T."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.5, fig_height=2.85)

fig, (ax1, ax2) = plt.subplots(1, 2, gridspec_kw={"wspace": 0.28})

# Energy axis normalized by mu: x = epsilon / mu
x = np.linspace(0.0, 2.45, 1200)

def fermi(x_val, tau):
    arg = np.clip((x_val - 1.0) / tau, -200.0, 200.0)
    return 1.0 / (np.exp(arg) + 1.0)

def neg_dfermi(x_val, tau):
    arg = np.clip((x_val - 1.0) / tau, -200.0, 200.0)
    ex = np.exp(arg)
    return ex / (tau * (ex + 1.0) ** 2)

# --- Panel (a): Fermi-Dirac distribution across temperature regimes ---
x_step = np.array([0.0, 1.0, 1.0, 2.45])
y_step = np.array([1.0, 1.0, 0.0, 0.0])

tau_low = 0.08
tau_mid = 0.30

# Shaded 2 k_B T window for tau_low with crisp dashed boundary lines
ax1.axvspan(1.0 - tau_low, 1.0 + tau_low, color=OCHRE, alpha=0.16, zorder=1)
ax1.vlines([1.0 - tau_low, 1.0 + tau_low], 0.0, 1.13, color=OCHRE, lw=0.85, ls=":", zorder=2)

ax1.plot(x_step, y_step, color=NAVY, lw=1.9, label=heb(r"$T \to 0$ — מדרגה"), zorder=4)
ax1.plot(x, fermi(x, tau_low), color=BURGUNDY, lw=1.7, label=r"$k_B T / \mu = 0.08$", zorder=3)
ax1.plot(x, fermi(x, tau_mid), color=OCHRE, lw=1.6, ls="-.", label=r"$k_B T / \mu = 0.30$", zorder=3)
ax1.axhline(0.5, color=SLATE, lw=1.3, ls="--", label=heb(r"$T \to \infty$ בקיבוע $\mu$"), zorder=2)

# Clear external dimension arrows above y=1 showing the 2 k_B T band width
y_dim = 1.09
ax1.annotate(
    "",
    xy=(1.0 - tau_low, y_dim),
    xytext=(0.56, y_dim),
    arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.25", color=OCHRE, lw=1.15),
    zorder=5,
)
ax1.annotate(
    "",
    xy=(1.0 + tau_low, y_dim),
    xytext=(1.44, y_dim),
    arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.25", color=OCHRE, lw=1.15),
    zorder=5,
)
ax1.plot([1.0 - tau_low, 1.0 + tau_low], [y_dim, y_dim], color=OCHRE, lw=0.9, ls="-", zorder=4)
ax1.text(1.48, y_dim, r"$2 k_B T$", color=OCHRE, fontsize=9.0, ha="left", va="center")

ax1.set_xlim(0.0, 2.45)
ax1.set_ylim(-0.04, 1.20)
ax1.set_xticks([1.0])
ax1.set_xticklabels([r"$\mu$"])
ax1.set_yticks([0.0, 0.5, 1.0])
ax1.set_yticklabels([r"$0$", r"$\frac{1}{2}$", r"$1$"])
ax1.set_xlabel(heb(r"אנרגיה $\epsilon$"))
ax1.set_ylabel(heb(r"הסתברות אכלוס $f(\epsilon)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ התפלגות פרמי–דיראק בגבולות $T$"))
ax1.grid(True)
# Legend tucked cleanly into the empty upper-right quadrant (x > 1.15, y in [0.54, 0.99])
ax1.legend(
    loc="upper right",
    bbox_to_anchor=(0.99, 0.84),
    frameon=True,
    facecolor="white",
    framealpha=0.95,
    edgecolor="#D5DCE2",
    fontsize=7.7,
    handlelength=1.8,
    borderpad=0.35,
    labelspacing=0.3,
)

# --- Panel (b): -df/depsilon thermal activity kernel ---
tau_a = 0.05
tau_b = 0.14
y_a = neg_dfermi(x, tau_a)
y_b = neg_dfermi(x, tau_b)

ax2.fill_between(x, 0.0, y_a, where=(np.abs(x - 1.0) <= tau_a), color=NAVY, alpha=0.14)
ax2.plot(x, y_a, color=NAVY, lw=1.8, label=r"$k_B T / \mu = 0.05$")
ax2.plot(x, y_b, color=BURGUNDY, lw=1.6, ls="--", label=r"$k_B T / \mu = 0.14$")
ax2.axvline(1.0, color=SLATE, lw=0.85, ls=":")

ax2.annotate(
    heb(r"תחום פעיל" "\n" r"$\mu \pm k_B T$"),
    xy=(1.05, 3.15),
    xytext=(1.50, 3.65),
    fontsize=8.6,
    color=NAVY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9, shrinkB=6),
)

ax2.set_xlim(0.05, 1.95)
ax2.set_ylim(0.0, 5.9)
ax2.set_xticks([1.0])
ax2.set_xticklabels([r"$\mu$"])
ax2.set_xlabel(heb(r"אנרגיה $\epsilon$"))
ax2.set_ylabel(r"$-\mu\,\partial f / \partial \epsilon$")
ax2.set_title(heb(r"$\mathrm{(b)}$ מיקום הפעילות התרמית סביב $\mu$"))
ax2.grid(True)
ax2.legend(
    loc="upper left",
    frameon=True,
    facecolor="white",
    framealpha=0.95,
    edgecolor="#D5DCE2",
    fontsize=7.9,
    handlelength=1.8,
    borderpad=0.35,
)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
print(f"Saved {out_path}")
