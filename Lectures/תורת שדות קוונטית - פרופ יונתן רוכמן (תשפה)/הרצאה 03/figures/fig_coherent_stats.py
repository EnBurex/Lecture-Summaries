#!/usr/bin/env python3
"""
Computed Matplotlib figure for QFT Lecture 3:
Left panel:  Fock-space number distribution P(n) = e^{-|phi|^2} |phi|^{2n} / n!
             for bosonic coherent states at |phi|^2 = 1.5, 5.0, 12.0.
Right panel: Normalized coherent-state overlap |<phi_1|phi_2>|^2 / (<phi_1|phi_1><phi_2|phi_2>)
             = exp(-|phi_1 - phi_2|^2), illustrating non-orthogonality and overcompleteness.
"""
from pathlib import Path
import numpy as np
from scipy.special import gammaln
import matplotlib.pyplot as plt

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
    "xtick.color": "#222222",
    "ytick.color": "#222222",
    "text.color": "#1A1A1A",
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 3.85), gridspec_kw={"wspace": 0.28})

# --- Left Panel: Poisson Fock-number weights ---
n = np.arange(0, 23)
mus = [
    (1.5, NAVY, "o", r"$|\phi|^2 = 1.5$"),
    (5.0, BURGUNDY, "s", r"$|\phi|^2 = 5.0$"),
    (12.0, OCHRE, "^", r"$|\phi|^2 = 12.0$"),
]
for mu, color, marker, label in mus:
    p_n = np.exp(-mu + n * np.log(mu) - gammaln(n + 1))
    ax1.plot(n, p_n, color=color, lw=1.4, marker=marker, ms=4.2, label=label)
    ax1.vlines(mu, 0, np.max(p_n) * 1.04, color=color, ls=":", lw=0.9, alpha=0.65)

ax1.set_title(r"Fock-Number Distribution $P(n) = e^{-|\phi|^2}|\phi|^{2n}/n!$", fontsize=10.5, pad=8, color=NAVY)
ax1.set_xlabel(r"Occupation number $n$", fontsize=10)
ax1.set_ylabel(r"Probability $P(n)$", fontsize=10)
ax1.set_xlim(-0.5, 22.5)
ax1.set_ylim(0, 0.39)
ax1.grid(True, ls="--", lw=0.5, alpha=0.35, color=SLATE)
ax1.legend(frameon=True, facecolor="white", edgecolor="#D0D6DC", fontsize=8.8, loc="upper right")
ax1.text(13.2, 0.145, r"$\langle \hat{n}\rangle = \Delta n^2 = |\phi|^2$", fontsize=8.8, color=SLATE,
         bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#D0D6DC", alpha=0.9))

# --- Right Panel: Overcompleteness & Gaussian overlap ---
d = np.linspace(0.0, 3.5, 400)
ov = np.exp(-d**2)

ax2.fill_between(d, 0, ov, color=NAVY, alpha=0.10)
ax2.plot(d, ov, color=NAVY, lw=2.0, label=r"$|\langle\phi_1|\phi_2\rangle|^2 / (\langle\phi_1|\phi_1\rangle\langle\phi_2|\phi_2\rangle)$")
ax2.axhline(np.exp(-1.0), color=BURGUNDY, ls="--", lw=1.0, alpha=0.8)
ax2.axvline(1.0, color=BURGUNDY, ls="--", lw=1.0, alpha=0.8)
ax2.plot([1.0], [np.exp(-1.0)], "o", color=BURGUNDY, ms=5.5, zorder=5)
ax2.annotate(
    r"$|\phi_1 - \phi_2| = 1 \;\Rightarrow\; e^{-1} \approx 0.368$",
    xy=(1.0, np.exp(-1.0)),
    xytext=(1.32, 0.56),
    fontsize=8.6,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0),
    bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=BURGUNDY, lw=0.6, alpha=0.95),
)

ax2.set_title(r"Normalized Overlap $\exp(-|\phi_1 - \phi_2|^2) > 0$", fontsize=10.5, pad=8, color=NAVY)
ax2.set_xlabel(r"Phase-space separation $|\phi_1 - \phi_2|$", fontsize=10)
ax2.set_ylabel(r"Normalized squared overlap", fontsize=10)
ax2.set_xlim(0.0, 3.5)
ax2.set_ylim(0.0, 1.07)
ax2.grid(True, ls="--", lw=0.5, alpha=0.35, color=SLATE)
ax2.legend(frameon=True, facecolor="white", edgecolor="#D0D6DC", fontsize=8.3, loc="upper right")

for ax in (ax1, ax2):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.align_xlabels()
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out_pdf}")
