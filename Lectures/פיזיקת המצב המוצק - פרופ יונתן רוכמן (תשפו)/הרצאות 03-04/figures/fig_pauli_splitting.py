#!/usr/bin/env python3
"""Figure 4: Pauli paramagnetism - Zeeman-split dispersions and back-to-back spin DOS."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.5, fig_height=3.08)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.08))

# Dimensionless units: E_F = 1, delta = (g_s/2) mu_B H = 0.22 (exaggerated for visual clarity)
delta = 0.22
ef = 1.0
k = np.linspace(-1.42, 1.42, 500)
e0 = k**2
e_up = k**2 - delta
e_dn = k**2 + delta

kF_up = np.sqrt(ef + delta)
kF_dn = np.sqrt(ef - delta)

# --- Panel (a): Zeeman-split dispersion curves ---
ax1.plot(k, e0, color=SLATE, ls="--", lw=1.1, alpha=0.75, label=r"$H = 0$")
ax1.plot(k, e_up, color=NAVY, lw=1.9, label=heb(r"ענף $\uparrow$ (מורד ב-$\frac{g_s}{2}\mu_B H$)"))
ax1.plot(k, e_dn, color=BURGUNDY, lw=1.9, label=heb(r"ענף $\downarrow$ (מועלה ב-$\frac{g_s}{2}\mu_B H$)"))

# Fill occupied states up to E_F
m_up = np.abs(k) <= kF_up
m_dn = np.abs(k) <= kF_dn
ax1.fill_between(k[m_up], e_up[m_up], ef, color=NAVY, alpha=0.14)
ax1.fill_between(k[m_dn], e_dn[m_dn], ef, color=BURGUNDY, alpha=0.14)

ax1.axhline(ef, color=OCHRE, lw=1.5, ls="-.")
ax1.text(1.36, ef + 0.05, r"$\varepsilon_F$", color=OCHRE, fontsize=9.5, ha="right")

# Mark k_{F,up} and k_{F,dn}
ax1.plot([kF_dn, kF_up], [ef, ef], "o", color=OCHRE, ms=4.2, zorder=5)
ax1.vlines([kF_dn], -0.30, ef, color=BURGUNDY, ls=":", lw=1.0)
ax1.vlines([kF_up], -0.30, ef, color=NAVY, ls=":", lw=1.0)
ax1.text(kF_dn - 0.04, -0.27, r"$k_{F\downarrow}$", color=BURGUNDY, fontsize=8.8, ha="right")
ax1.text(kF_up + 0.04, -0.27, r"$k_{F\uparrow}$", color=NAVY, fontsize=8.8, ha="left")

# Double-headed arrow showing total splitting g_s mu_B H at k = 0
ax1.annotate(
    "", xy=(0.0, delta), xytext=(0.0, -delta),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.3),
)
ax1.text(
    0.07, 0.01, r"$g_s \mu_B H$", color=OCHRE, fontsize=8.5, va="center", ha="left",
    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85),
)

ax1.set_xlim(-1.42, 1.42)
ax1.set_ylim(-0.34, 1.88)
ax1.set_xlabel(r"$k / k_F$")
ax1.set_ylabel(r"$\varepsilon / \varepsilon_F$")
ax1.set_title(heb(r"(a) פיצול זימן של יחס הדיספרסיה"), pad=6)
ax1.grid(True)
ax1.legend(loc="upper center", frameon=True, framealpha=0.92, fontsize=7.5)

# --- Panel (b): Back-to-back spin-resolved DOS ---
e_grid = np.linspace(-delta, 1.65, 500)
g_up = np.where(e_grid >= -delta, 0.5 * np.sqrt(np.maximum(0.0, e_grid + delta)), 0.0)
g_dn = np.where(e_grid >= delta, 0.5 * np.sqrt(np.maximum(0.0, e_grid - delta)), 0.0)

ax2.plot(g_up, e_grid, color=NAVY, lw=1.9, label=r"$g_\uparrow(\varepsilon)$")
ax2.plot(-g_dn, e_grid, color=BURGUNDY, lw=1.9, label=r"$g_\downarrow(\varepsilon)$")

# Fill occupied states up to E_F
mask_occ = e_grid <= ef
ax2.fill_betweenx(e_grid[mask_occ], 0.0, g_up[mask_occ], color=NAVY, alpha=0.18)
ax2.fill_betweenx(e_grid[mask_occ], -g_dn[mask_occ], 0.0, color=BURGUNDY, alpha=0.18)

# Highlight net excess spin-up strip near E_F (equivalent to transferring a band of width g_s mu_B H/2)
mask_strip = (e_grid >= ef - 2.0 * delta) & (e_grid <= ef)
# Show the uncompensated excess visually by plotting g_dn mirrored onto the right side
g_dn_occ = np.where(e_grid <= ef, g_dn, 0.0)
ax2.fill_betweenx(e_grid[mask_occ], g_dn[mask_occ], g_up[mask_occ],
                  color=OCHRE, alpha=0.52, label=heb(r"עודף ספין $\uparrow$"))

ax2.axvline(0.0, color="black", lw=0.9)
ax2.axhline(ef, color=OCHRE, lw=1.5, ls="-.")
ax2.text(-0.84, ef + 0.06, r"$\varepsilon_F$", color=OCHRE, fontsize=9.5, ha="left")

ax2.annotate(
    heb("מצבים מזווגים\n(קפואים)"),
    xy=(-0.22, 0.56),
    xytext=(-0.63, 0.14),
    fontsize=7.9,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)
ax2.annotate(
    heb("עודף ספין\n" + r"ליד $\varepsilon_F$"),
    xy=(0.50, 0.84),
    xytext=(0.28, 1.50),
    fontsize=7.9,
    color=OCHRE,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.0, shrinkB=6),
)

ax2.set_xlim(-0.88, 0.92)
ax2.set_ylim(-0.34, 1.88)
ax2.set_xticks([-0.5, 0.0, 0.5])
ax2.set_xticklabels([r"$0.5$", r"$0$", r"$0.5$"])
ax2.set_xlabel(heb(r"$g_\downarrow(\varepsilon)\;\leftarrow\;\;g_\sigma(\varepsilon)/g(\varepsilon_F)\;\;\rightarrow\;g_\uparrow(\varepsilon)$"))
ax2.set_ylabel(r"$\varepsilon / \varepsilon_F$")
ax2.set_title(heb(r"(b) צפיפות מצבים מופרדת לפי ספין"), pad=6)
ax2.grid(True)
ax2.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=7.4)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
plt.close(fig)
print(f"Saved {out_path}")
