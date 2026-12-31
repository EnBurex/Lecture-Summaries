#!/usr/bin/env python3
"""Exact survival probability pi_n for the 1D biased random walk with shark at n=0."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=3.6)


def solve_survival(N: int, q: float) -> np.ndarray:
    """Solve the (N-1)x(N-1) tridiagonal linear system A * pi = b."""
    p = 1.0 - q
    A = np.eye(N - 1) - p * np.eye(N - 1, k=1) - q * np.eye(N - 1, k=-1)
    b = np.zeros(N - 1)
    b[-1] = p
    pi_inner = np.linalg.solve(A, b)
    return np.concatenate(([0.0], pi_inner, [1.0]))


N = 20
n_grid = np.arange(N + 1)

pi_away = solve_survival(N, 1.0 / 3.0)    # Lecture example: q = 1/3 left, 2/3 right
pi_sym = solve_survival(N, 0.5)           # Symmetric walk: q = 1/2
pi_toward = solve_survival(N, 2.0 / 3.0)  # Adverse bias: q = 2/3 left, 1/3 right

fig, ax = plt.subplots()

ax.plot(n_grid, pi_away, color=NAVY, lw=2.0, marker="o", ms=4.5,
        label=heb(r"$q = 1/3$ (בריחה מהכריש, דוגמת ההרצאה)"))
ax.plot(n_grid, pi_sym, color=SLATE, lw=1.8, ls="--",
        label=heb(r"$q = 1/2$ (הילוך מאוזן, $\pi_n = n/N$)"))
ax.plot(n_grid, pi_toward, color=BURGUNDY, lw=2.0, marker="s", ms=4.2,
        label=heb(r"$q = 2/3$ (הטיה לכיוון הכריש)"))

# Annotate absorbing boundaries cleanly without line collisions
ax.scatter([0, N], [0.0, 1.0], color=OCHRE, s=46, zorder=6, edgecolor="black", lw=0.6)
ax.annotate(
    heb(r"כריש: $\pi_0 = 0$"),
    xy=(0, 0.0),
    xytext=(4.0, 0.06),
    fontsize=9.2,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.95),
    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
)
ax.annotate(
    heb(r"הצלה: $\pi_N = 1$"),
    xy=(N, 1.0),
    xytext=(13.2, 0.87),
    fontsize=9.2,
    color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.95),
    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
)

ax.set_xlim(-0.6, N + 0.6)
ax.set_ylim(-0.05, 1.08)
ax.set_xticks(range(0, N + 1, 2))
ax.set_xlabel(heb(r"מיקום התחלתי $n$ על השריג ($N = 20$)"))
ax.set_ylabel(heb(r"הסתברות ההצלה $\pi_n$"))
ax.set_title(heb(r"הסתברות ההינצלות $\pi_n$ מפתרון המערכת התלת-אלכסונית"))
ax.grid(True)
ax.legend(loc="center left", bbox_to_anchor=(0.02, 0.62), frameon=True,
          framealpha=0.95, edgecolor="#CBD3DA")

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path}")
