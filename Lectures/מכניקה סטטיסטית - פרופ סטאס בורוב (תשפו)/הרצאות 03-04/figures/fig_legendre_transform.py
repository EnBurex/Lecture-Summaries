#!/usr/bin/env python3
"""Geometric construction of the Legendre transform E(S) -> F(T) = E - TS."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, NAVY_BG, BURGUNDY_BG

setup_hebrew_mpl(font_size=10.0)

# Strictly increasing convex model: E(S) = 0.35 S^2 + 0.4 S + 0.8
# Slope T(S) = dE/dS = 0.7 S + 0.4  =>  S(T) = (T - 0.4) / 0.7
# Legendre transform: F(T) = E(S(T)) - T S(T) = 0.8 - (T - 0.4)^2 / 1.4
S = np.linspace(0.0, 3.1, 400)
E = 0.35 * S**2 + 0.4 * S + 0.8

S1 = 2.0
E1 = 0.35 * S1**2 + 0.4 * S1 + 0.8  # 3.0
T1 = 0.7 * S1 + 0.4                  # 1.8
F1 = E1 - T1 * S1                    # -0.6

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.45), gridspec_kw={"wspace": 0.32})

# --- Panel (a): E(S) and tangent-line intercept F1 ---
# Subtle envelope of additional tangent lines
for s_env in [0.5, 1.0, 1.5, 2.5, 2.9]:
    e_env = 0.35 * s_env**2 + 0.4 * s_env + 0.8
    t_env = 0.7 * s_env + 0.4
    f_env = e_env - t_env * s_env
    s_seg = np.linspace(0.0, min(3.15, s_env + 0.55), 40)
    ax1.plot(s_seg, f_env + t_env * s_seg, color=SLATE, lw=0.7, alpha=0.30, zorder=1)

# Primary curve E(S)
ax1.plot(S, E, color=NAVY, lw=2.3, zorder=4, label=r"$E(S)$")

# Highlighted tangent line at (S1, E1)
S_tan = np.linspace(0.0, 2.85, 100)
ax1.plot(
    S_tan,
    F1 + T1 * S_tan,
    color=BURGUNDY,
    lw=1.7,
    ls="--",
    zorder=5,
    label=heb(r"משיק בשיפוע $T_1$"),
)

# Coordinate axes guide at y = 0
ax1.axhline(0.0, color=SLATE, lw=0.8, alpha=0.55, zorder=1)

# Dotted projections & right triangle
ax1.plot([S1, S1], [F1, E1], color=OCHRE, lw=1.1, ls=":", zorder=3)
ax1.plot([0.0, S1], [E1, E1], color=SLATE, lw=0.95, ls=":", zorder=2)
ax1.plot([0.0, S1], [F1, F1], color=OCHRE, lw=1.1, ls=":", zorder=3)

# Highlighted points
ax1.scatter([S1], [E1], color=OCHRE, edgecolor="white", s=54, lw=1.0, zorder=6)
ax1.scatter([0.0], [F1], color=BURGUNDY, edgecolor="white", s=54, lw=1.0, zorder=6, clip_on=False)

# Clean adjacent labels
ax1.text(S1 - 0.08, E1 + 0.25, r"$(S_1, E_1)$", color=NAVY, fontsize=9.2, ha="right", va="bottom")
ax1.text(S1 + 0.07, 0.5 * (E1 + F1), r"$\Delta E = T_1 S_1$", color=OCHRE, fontsize=8.8, ha="left", va="center")
ax1.text(0.5 * S1, F1 - 0.16, r"$\Delta S = S_1$", color=OCHRE, fontsize=8.8, ha="center", va="top")
ax1.annotate(
    r"$F_1 = E_1 - T_1 S_1$",
    xy=(0.0, F1),
    xytext=(0.76, -1.62),
    color=BURGUNDY,
    fontsize=9.0,
    ha="left",
    va="center",
    bbox=dict(facecolor="white", alpha=0.88, edgecolor="none", pad=1.2),
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.1, shrinkA=2, shrinkB=6),
    zorder=7,
)

ax1.set_xlim(0.0, 3.25)
ax1.set_ylim(-2.1, 5.2)
ax1.set_xticks([0.0, S1, 3.0])
ax1.set_xticklabels(["0", "$S_1$", "3"])
ax1.set_yticks([F1, 0.0, E1, 5.0])
ax1.set_yticklabels(["$F_1$", "0", "$E_1$", "5"])
ax1.set_xlabel(heb(r"אנטרופיה $S$"))
ax1.set_ylabel(heb(r"אנרגיה $E$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ בנייה גאומטרית של $F = E - TS$"), pad=7)
ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=8.5)
ax1.grid(True, alpha=0.20, lw=0.6)

# --- Panel (b): Resulting Legendre transform F(T) ---
T_grid = np.linspace(0.4, 2.6, 300)
F_grid = 0.8 - (T_grid - 0.4) ** 2 / 1.4

ax2.plot(T_grid, F_grid, color=BURGUNDY, lw=2.3, zorder=4, label=r"$F(T)$")
ax2.fill_between(T_grid, -2.9, F_grid, color=BURGUNDY_BG, alpha=0.55, zorder=1)
ax2.axhline(0.0, color=SLATE, lw=0.8, alpha=0.55, zorder=1)

# Tangent line to F(T) at T1 with slope -S1
T_tan = np.linspace(T1 - 0.55, T1 + 0.55, 60)
ax2.plot(
    T_tan,
    F1 - S1 * (T_tan - T1),
    color=NAVY,
    lw=1.4,
    ls="--",
    zorder=5,
    label=heb(r"משיק בשיפוע $-S_1$"),
)
ax2.plot([T1, T1], [-2.9, F1], color=OCHRE, lw=1.0, ls=":", zorder=3)
ax2.plot([0.35, T1], [F1, F1], color=OCHRE, lw=1.0, ls=":", zorder=3)
ax2.scatter([T1], [F1], color=OCHRE, edgecolor="white", s=54, lw=1.0, zorder=6)

ax2.annotate(
    r"$(T_1, F_1)$",
    xy=(T1, F1),
    xytext=(T1 + 0.16, F1 + 0.62),
    color=OCHRE,
    fontsize=9.2,
    fontweight="bold",
    ha="left",
    va="bottom",
    arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=1.1, shrinkA=2, shrinkB=7),
)
ax2.text(
    1.00,
    -1.48,
    r"$\left(\frac{\partial F}{\partial T}\right)_{V,N} = -S$",
    color=NAVY,
    fontsize=9.2,
    ha="center",
    va="center",
    bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.5),
    zorder=6,
)

ax2.set_xlim(0.35, 2.68)
ax2.set_ylim(-2.9, 1.35)
ax2.set_xticks([0.4, T1, 2.5])
ax2.set_xticklabels(["0.4", "$T_1$", "2.5"])
ax2.set_yticks([-2.0, F1, 0.0, 1.0])
ax2.set_yticklabels(["$-2$", "$F_1$", "0", "1"])
ax2.set_xlabel(heb(r"טמפרטורה $T$"))
ax2.set_ylabel(heb(r"אנרגיית הלמהולץ $F$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ הפוטנציאל המותמר $F(T)$"), pad=7)
ax2.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=8.5)
ax2.grid(True, alpha=0.20, lw=0.6)

fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
