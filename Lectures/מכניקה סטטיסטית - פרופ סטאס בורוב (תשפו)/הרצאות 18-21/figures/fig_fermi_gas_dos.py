#!/usr/bin/env python3
"""3D Free Fermi Gas density of states D(epsilon) ~ sqrt(epsilon) and occupied
state density D(epsilon)*f(epsilon) at T=0 vs finite temperature T = 0.08 T_F."""

from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.0, fig_height=3.55)

# Normalized units: mu_F = 1, D(mu_F) = 1 => D(x) = sqrt(x)
# Number conservation: integral_0^infty sqrt(x) f(x; mu, tau) dx = 2/3
x = np.linspace(0.0, 1.65, 1200)
dos = np.sqrt(x)

tau = 0.08  # k_B T / mu_F
x_quad = np.linspace(0.0, 5.0, 6000)

def num_residual(mu_val):
    arg = np.clip((x_quad - mu_val) / tau, -200.0, 200.0)
    f_val = 1.0 / (np.exp(arg) + 1.0)
    return np.trapezoid(np.sqrt(x_quad) * f_val, x_quad) - 2.0 / 3.0

mu_T = brentq(num_residual, 0.8, 1.05)
f_T = 1.0 / (np.exp(np.clip((x - mu_T) / tau, -200.0, 200.0)) + 1.0)
occ_T = dos * f_T
occ_0 = np.where(x <= 1.0, dos, 0.0)

fig, ax = plt.subplots()

# Envelope D(epsilon)
ax.plot(x, dos, color=SLATE, lw=1.5, ls="--", label=heb(r"צפיפות מצבים $D(\epsilon) \propto \sqrt{\epsilon}$"), zorder=3)

# T = 0 Fermi sea
ax.fill_between(x, 0.0, occ_0, where=(x <= 1.0), color=NAVY, alpha=0.14, zorder=1)
x_t0 = np.concatenate([x[x <= 1.0], [1.0, 1.0, 1.65]])
y_t0 = np.concatenate([dos[x <= 1.0], [1.0, 0.0, 0.0]])
ax.plot(x_t0, y_t0, color=NAVY, lw=2.0, label=heb(r"אכלוס ב-$T=0$ $(D(\epsilon)\Theta(\mu_F-\epsilon))$"), zorder=4)

# Finite T = 0.08 T_F occupied density
ax.plot(x, occ_T, color=BURGUNDY, lw=1.8, label=heb(r"אכלוס ב-$T = 0.08\,T_F$ $(D(\epsilon)f(\epsilon))$"), zorder=5)

# Highlight depleted holes below mu_F and thermally excited electrons above mu_F
ax.fill_between(x, occ_T, occ_0, where=(x <= 1.0) & (occ_0 > occ_T), color=OCHRE, alpha=0.32, zorder=2)
ax.fill_between(x, 0.0, occ_T, where=(x >= 1.0), color=BURGUNDY, alpha=0.25, zorder=2)

# Vertical marker at mu_F
ax.vlines(1.0, 0.0, 1.0, color=NAVY, lw=1.0, ls=":", zorder=3)

# Clean minimal annotations
ax.text(0.50, 0.34, heb(r"ים פרמי מאוכלס" "\n" r"$\bar{N} = \int_0^{\mu_F} D(\epsilon)\,d\epsilon$"),
        color=NAVY, fontsize=9.2, ha="center", va="center")

ax.annotate(
    heb(r"אלקטרונים מעוררים"),
    xy=(1.11, 0.16),
    xytext=(1.32, 0.42),
    fontsize=9.0,
    color=BURGUNDY,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.95, shrinkB=6),
)

ax.annotate(
    heb(r"חורים מתחת ל-$\mu_F$"),
    xy=(0.91, 0.82),
    xytext=(0.96, 1.19),
    fontsize=9.0,
    color=OCHRE,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=0.95, shrinkB=6),
)

ax.set_xlim(0.0, 1.65)
ax.set_ylim(0.0, 1.38)
ax.set_xticks([0.0, 0.5, 1.0, 1.5])
ax.set_xticklabels([r"$0$", r"$0.5\,\mu_F$", r"$\mu_F$", r"$1.5\,\mu_F$"])
ax.set_yticks([0.0, 0.5, 1.0])
ax.set_yticklabels([r"$0$", r"$0.5$", r"$1$"])
ax.set_xlabel(heb(r"אנרגיה $\epsilon$"))
ax.set_ylabel(heb(r"צפיפות מצבים מנורמלת $D(\epsilon) / D(\mu_F)$"))
ax.set_title(heb(r"צפיפות המצבים ואכלוס גז פרמי תלת-ממדי ב-$T=0$ וב-$T>0$"))
ax.grid(True)
ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.93, edgecolor="#D5DCE2", fontsize=8.6)

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path)
print(f"Saved {out_path} (mu(T)/mu_F = {mu_T:.5f})")
