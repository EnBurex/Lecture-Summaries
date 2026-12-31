from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.65)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.65))
fig.subplots_adjust(wspace=0.28)

# --- Panel (a): Concave (stable) vs Convex (unstable) S(E) ---
E = np.linspace(0.08, 3.20, 450)
E1, E2 = 0.22, 2.98
E0 = 0.5 * (E1 + E2)

# Pronounced textbook concavity: ~25% plot-height gap between S(E0) and chord midpoint
S_conc = lambda e: 3.75 * (1.0 - np.exp(-1.35 * e))
y1, y2 = S_conc(E1), S_conc(E2)
y_mid = 0.5 * (y1 + y2)

# Convex curve passing through the EXACT same two endpoints (E1, y1) and (E2, y2)
S_conv_fn = lambda e: y1 + (y2 - y1) * (0.25 * ((e - E1) / (E2 - E1)) + 0.75 * ((e - E1) / (E2 - E1)) ** 2)

ax1.plot(E, S_conc(E), color=NAVY, lw=2.1, label=heb(r"קעורה: יציב $(\partial^2 S/\partial E^2 \leq 0)$"))
mask_conv = E >= 0.16
ax1.plot(E[mask_conv], S_conv_fn(E[mask_conv]), color=BURGUNDY, lw=1.7, ls="--", label=heb(r"קמורה: לא יציב $(\partial^2 S/\partial E^2 > 0)$"))

# Shared chord between E1 and E2
ax1.plot([E1, E2], [y1, y2], color=OCHRE, lw=1.6, ls="-", zorder=4)
ax1.scatter([E1, E2], [y1, y2], color=OCHRE, s=24, zorder=5)
ax1.scatter([E0], [S_conc(E0)], color=NAVY, s=32, zorder=7)
ax1.scatter([E0], [y_mid], color=OCHRE, s=30, zorder=7)
ax1.scatter([E0], [S_conv_fn(E0)], color=BURGUNDY, s=26, zorder=7)

# Vertical dotted drop lines (stop at y_mid for E0 so the gap arrow above is completely unobstructed)
ax1.plot([E1, E1], [0.0, y1], ls=":", lw=0.85, color=SLATE)
ax1.plot([E0, E0], [0.0, y_mid], ls=":", lw=0.85, color=SLATE)
ax1.plot([E2, E2], [0.0, y2], ls=":", lw=0.85, color=SLATE)

# Crisp vertical double-arrow with clear visible shaft between orange chord midpoint and blue curve
ax1.annotate(
    "", xy=(E0, S_conc(E0)), xytext=(E0, y_mid),
    arrowprops=dict(arrowstyle="<|-|>", color=NAVY, lw=1.35, mutation_scale=8.5, shrinkA=4.5, shrinkB=4.5),
    zorder=6,
)
ax1.text(
    E0 - 0.12, 0.5 * (S_conc(E0) + y_mid) + 0.05,
    r"$S(E) \geq \bar{S}$", color=NAVY, fontsize=8.8, ha="right", va="center",
    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85),
    zorder=6,
)

ax1.set_xticks([E1, E0, E2])
ax1.set_xticklabels([r"$E-\Delta E$", r"$E$", r"$E+\Delta E$"], fontsize=8.8)
ax1.set_yticks([])
ax1.set_xlim(0.05, 3.25)
ax1.set_ylim(0.25, 5.25)
ax1.set_xlabel(heb(r"אנרגיה פנימית $E$"))
ax1.set_ylabel(heb(r"אנטרופיה $S$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ קעירות האנטרופיה $S(E)$"), pad=8)
ax1.legend(loc="upper left", frameon=True, framealpha=0.94, edgecolor="#D5DCE2", fontsize=7.8)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# --- Panel (b): Convex (stable) E(S) ---
S_grid = np.linspace(0.10, 2.95, 450)
S1, S2 = 0.30, 2.75
S0 = 0.5 * (S1 + S2)
E_of_S = lambda s: 0.14 * (np.exp(1.22 * s) - 1.0)
e1, e2 = E_of_S(S1), E_of_S(S2)
e_mid = 0.5 * (e1 + e2)

ax2.plot(S_grid, E_of_S(S_grid), color=NAVY, lw=2.1, label=heb(r"קמורה: יציב $(\partial^2 E/\partial S^2 \geq 0)$"))
ax2.plot([S1, S2], [e1, e2], color=OCHRE, lw=1.6, label=heb(r"מיתר מעל העקומה"))
ax2.scatter([S1, S2], [e1, e2], color=OCHRE, s=24, zorder=5)
ax2.scatter([S0], [E_of_S(S0)], color=NAVY, s=32, zorder=7)
ax2.scatter([S0], [e_mid], color=OCHRE, s=30, zorder=7)

# Vertical dotted drop lines (stop at lower blue dot at S0 so gap arrow above is completely unobstructed)
ax2.plot([S1, S1], [0.0, e1], ls=":", lw=0.85, color=SLATE)
ax2.plot([S0, S0], [0.0, E_of_S(S0)], ls=":", lw=0.85, color=SLATE)
ax2.plot([S2, S2], [0.0, e2], ls=":", lw=0.85, color=SLATE)

# Crisp vertical double-arrow with clear visible shaft between blue curve point and orange chord midpoint
ax2.annotate(
    "", xy=(S0, e_mid), xytext=(S0, E_of_S(S0)),
    arrowprops=dict(arrowstyle="<|-|>", color=NAVY, lw=1.35, mutation_scale=8.5, shrinkA=4.5, shrinkB=4.5),
    zorder=6,
)
ax2.text(
    S0 + 0.14, 0.5 * (e_mid + E_of_S(S0)) - 0.05,
    r"$E(S) \leq \bar{E}$", color=NAVY, fontsize=8.8, ha="left", va="center",
    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88),
    zorder=6,
)

ax2.set_xticks([S1, S0, S2])
ax2.set_xticklabels([r"$S-\Delta S$", r"$S$", r"$S+\Delta S$"], fontsize=8.8)
ax2.set_yticks([])
ax2.set_xlim(0.10, 3.00)
ax2.set_ylim(0.0, 4.95)
ax2.set_xlabel(heb(r"אנטרופיה $S$"))
ax2.set_ylabel(heb(r"אנרגיה פנימית $E$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ קמירות האנרגיה $E(S)$"), pad=8)
ax2.legend(loc="upper left", frameon=True, framealpha=0.94, edgecolor="#D5DCE2", fontsize=7.8)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out}")
