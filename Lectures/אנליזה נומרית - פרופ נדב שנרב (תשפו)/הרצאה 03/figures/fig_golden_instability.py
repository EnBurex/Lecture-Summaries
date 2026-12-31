#!/usr/bin/env python3
"""Figure: Numerical instability of the golden-ratio recursion phi^n = phi^{n-2} - phi^{n-1}."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

phi = (np.sqrt(5.0) - 1.0) / 2.0
theta = -(np.sqrt(5.0) + 1.0) / 2.0

N = 100
n = np.arange(N + 1)
phi_exact = phi ** n

# Unstable recursion in IEEE 754 float64
phi_rec = np.zeros(N + 1, dtype=np.float64)
phi_rec[0] = 1.0
phi_rec[1] = phi
for k in range(2, N + 1):
    phi_rec[k] = phi_rec[k - 2] - phi_rec[k - 1]

# Asymptotic parasitic mode envelope |c_0| * |theta|^n matched to high-n branch
c0 = abs(phi_rec[90]) / (abs(theta) ** 90)
parasitic_env = c0 * (abs(theta) ** n)

fig, ax = plt.subplots(figsize=(6.0, 3.7))

ax.semilogy(
    n, phi_exact,
    color=NAVY, lw=2.0,
    label=heb(r"ערך מדויק $\phi^n$"),
    zorder=3,
)
ax.semilogy(
    n, np.abs(phi_rec),
    color=BURGUNDY, lw=1.6, marker="o", markersize=2.6, markevery=3,
    label=heb(r"חישוב רקורסיבי $|\phi^n_{\mathrm{rec}}|$ בדיוק כפול"),
    zorder=4,
)
ax.semilogy(
    n[25:], parasitic_env[25:],
    color=OCHRE, lw=1.3, ls="--",
    label=heb(r"התבדרות המצב הטפילי $\propto |\theta|^n$"),
    zorder=2,
)

# Crossover vertical marker where recursive error overtakes exact value
cross_idx = int(np.argmax(np.abs(phi_rec - phi_exact) > 0.5 * phi_exact))
ax.axvline(cross_idx, color=SLATE, ls=":", lw=1.1, zorder=1)
ax.annotate(
    heb(rf"קריסת הדיוק ($n \approx {cross_idx}$)"),
    xy=(cross_idx, 1e-13),
    xytext=(7, 3e-15),
    ha="left",
    fontsize=9.5,
    color=SLATE,
    arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.95, shrinkA=3, shrinkB=5),
)

# Short arrows placed inside the open wedge between the red and blue curves:
# red arrow points UP to the red curve; blue arrow points DOWN to the blue curve
ax.annotate(
    r"$|\phi^{100}_{\mathrm{rec}}|$",
    xy=(100, abs(phi_rec[100])),
    xytext=(92, 5e-2),
    ha="center",
    va="top",
    fontsize=10.0,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.1, shrinkA=3, shrinkB=7),
)
ax.annotate(
    r"$\phi^{100}$",
    xy=(100, phi_exact[100]),
    xytext=(92, 1e-15),
    ha="center",
    va="bottom",
    fontsize=10.0,
    color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1, shrinkA=3, shrinkB=7),
)

ax.set_xlim(0, 104)
ax.set_ylim(1e-22, 2e6)
ax.set_xlabel(heb(r"מספר הצעד $n$"))
ax.set_ylabel(heb(r"גודל מוחלט (סקאלה לוגריתמית)"))
ax.set_title(heb(r"אי־יציבות נומרית בחישוב רקורסיבי של חזקות יחס הזהב $\phi^n$"))
ax.grid(True, which="major", color="#D8DDE2", lw=0.6)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#D0D7DE", fontsize=9.2)

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
