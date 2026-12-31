#!/usr/bin/env python3
"""Log-log scaling of arithmetic operation counts for linear solvers."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=3.7)

N = np.logspace(1, 5, 400)

ops_gj = N**3                      # Gauss-Jordan (~N^3)
ops_lu = (2.0 / 3.0) * N**3        # Gaussian elimination / LU (~2/3 N^3 FLOPs)
ops_subcubic = N**2.7              # Sub-cubic reference (N^2.7)
ops_tri = N**2                     # Dense triangular substitution (~N^2 FLOPs)
ops_tridiag = 8.0 * N              # Tridiagonal LU + solve (~8N FLOPs)

fig, ax = plt.subplots()

ax.loglog(N, ops_gj, color=BURGUNDY, lw=2.1,
          label=heb(r"גאוס–ג'ורדן ($\sim N^3$)"))
ax.loglog(N, ops_lu, color=NAVY, lw=2.1,
          label=heb(r"אלימינציה גאוסית / $\mathrm{LU}\;(\sim \frac{2}{3}N^3)$"))
ax.loglog(N, ops_subcubic, color=SLATE, lw=1.6, ls="--",
          label=heb(r"שיטות תת-קוביות ($\sim N^{2.7}$)"))
ax.loglog(N, ops_tri, color=OCHRE, lw=2.0,
          label=heb(r"הצבה במשולשית ($\sim N^2$)"))
ax.loglog(N, ops_tridiag, color=NAVY, lw=1.8, ls="-.",
          label=heb(r"מטריצה תלת-אלכסונית ($\sim 8N$)"))

# Vertical reference lines at N=100 and N=1000 (10x size -> 1000x work for O(N^3))
for n_ref in (100.0, 1000.0):
    ax.axvline(n_ref, color=SLATE, lw=0.8, ls=":", alpha=0.7)

# Highlight the 1000x jump on the N^3 curve
ax.scatter([100.0, 1000.0], [100.0**3, 1000.0**3], color=BURGUNDY, s=28, zorder=5)
ax.annotate(
    heb(r"הגדלת $N$ פי $10$") + "\n" + heb(r"מגדילה עלות פי $10^3$"),
    xy=(1000.0, 1000.0**3),
    xytext=(2200.0, 5e6),
    fontsize=9.2,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, connectionstyle="arc3,rad=-0.18"),
    bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=BURGUNDY, alpha=0.94, lw=0.75),
)

ax.set_xlim(10, 1e5)
ax.set_ylim(5e1, 2e15)
ax.set_xlabel(heb(r"ממד המטריצה $N$"))
ax.set_ylabel(heb(r"מספר פעולות אריתמטיות ($T(N)$)"))
ax.set_title(heb(r"סיבוכיות חישובית של פתרון $A\mathbf{x} = \mathbf{b}$ כפונקציה של $N$"))
ax.grid(True, which="major")
ax.legend(loc="upper left", frameon=True, framealpha=0.95, edgecolor="#CBD3DA")

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path}")
