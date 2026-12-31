#!/usr/bin/env python3
"""Plot exact force-extension curve and entropic spring constant for the 2D lattice polymer."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.25)

# Numerical verification: <L_x> == -dF/dtau
beta_val, a_val, eps_val, N_val = 1.3, 1.0, 0.8, 100
tau_test = np.linspace(0.05, 3.0, 50)
dtau = 1e-6
F_plus = -(N_val / beta_val) * np.log(2 * np.exp(-beta_val * eps_val) + 2 * np.cosh(beta_val * (tau_test + dtau) * a_val))
F_minus = -(N_val / beta_val) * np.log(2 * np.exp(-beta_val * eps_val) + 2 * np.cosh(beta_val * (tau_test - dtau) * a_val))
Lx_num = -(F_plus - F_minus) / (2 * dtau)
Lx_ana = N_val * a_val * np.sinh(beta_val * tau_test * a_val) / (np.exp(-beta_val * eps_val) + np.cosh(beta_val * tau_test * a_val))
assert np.allclose(Lx_num, Lx_ana, rtol=1e-7, atol=1e-9), "Free energy derivative mismatch!"

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.25))
fig.subplots_adjust(wspace=0.30)

# --- Panel (a): Force-extension curve <L_x>/(Na) vs beta*tau*a ---
x = np.linspace(0.0, 4.8, 400)
styles = [
    (0.0, NAVY, "-", r"$\beta\epsilon = 0$"),
    (1.0, BURGUNDY, "-", r"$\beta\epsilon = 1$"),
    (2.5, OCHRE, "-", r"$\beta\epsilon = 2.5$"),
]
for beps, col, ls, lbl in styles:
    y = np.sinh(x) / (np.exp(-beps) + np.cosh(x))
    ax1.plot(x, y, color=col, ls=ls, lw=1.8, label=lbl)

# Linear Hookean tangent for beta*eps = 0 (slope 1/2)
x_lin = np.linspace(0.0, 1.55, 100)
ax1.plot(x_lin, x_lin / 2.0, color=NAVY, ls="--", lw=1.1, alpha=0.85,
         label=heb(r"קירוב ליניארי $(\beta\epsilon=0)$"))

ax1.axhline(1.0, color=SLATE, ls=":", lw=1.0)
ax1.text(4.65, 1.03, heb(r"רוויה $\langle L_x\rangle = Na$"), color=SLATE,
         fontsize=8.3, ha="right", va="bottom")

ax1.set_xlim(0.0, 4.8)
ax1.set_ylim(0.0, 1.15)
ax1.set_xlabel(heb(r"כוח חסר-ממדים $\beta\tau a$"))
ax1.set_ylabel(heb(r"התארכות יחסית $\langle L_x\rangle / (Na)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ עקומת כוח–התארכות"))
ax1.grid(True)
ax1.legend(loc="lower right", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.0)

# --- Panel (b): Entropic spring constant k(T)*Na^2/eps vs k_B T / eps ---
T_tilde = np.linspace(0.05, 3.0, 400)
k_tilde = T_tilde * (1.0 + np.exp(-1.0 / T_tilde))

ax2.plot(T_tilde, k_tilde, color=NAVY, lw=2.0, label=heb(r"$k(T)\,\frac{Na^2}{\epsilon}$ מדויק"))
ax2.plot(T_tilde, 2.0 * T_tilde, color=BURGUNDY, ls="--", lw=1.2,
         label=heb(r"אסימפטוטה $2 k_B T / \epsilon$"))
ax2.plot(T_tilde, T_tilde, color=SLATE, ls=":", lw=1.2,
         label=heb(r"גבול $k_B T / \epsilon$"))

ax2.axvspan(0.0, 0.35, color=OCHRE, alpha=0.12)
ax2.text(0.175, 2.35, heb(r"תחום לא ליניארי"), color=OCHRE,
         fontsize=8.0, ha="center", va="center", rotation=90)

ax2.set_xlim(0.0, 3.0)
ax2.set_ylim(0.0, 6.4)
ax2.set_xlabel(heb(r"טמפרטורה חסרת-ממדים $k_B T / \epsilon$"))
ax2.set_ylabel(heb(r"קבוע קפיץ $k(T)\cdot Na^2 / \epsilon$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ קבוע הקפיץ האנטרופי"))
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, framealpha=0.94, edgecolor="#D5DCE2", fontsize=8.0)

# Inset: transverse fraction p_perp = e^{-1/T} / (1 + e^{-1/T}) at tau = 0
inset = ax2.inset_axes([0.54, 0.14, 0.43, 0.27])
inset.set_zorder(6)
inset.patch.set_facecolor("white")
inset.patch.set_alpha(1.0)
p_perp = np.exp(-1.0 / T_tilde) / (1.0 + np.exp(-1.0 / T_tilde))
inset.plot(T_tilde, p_perp, color=OCHRE, lw=1.6)
inset.axhline(0.5, color=SLATE, ls=":", lw=0.8)
inset.set_xlim(0.0, 3.0)
inset.set_ylim(0.0, 0.75)
inset.set_xticks([])
inset.set_yticks([])
inset.tick_params(bottom=False, left=False, labelbottom=False, labelleft=False)
inset.text(0.50, 0.93, heb(r"אכלוס רוחבי $f_\uparrow+f_\downarrow$"),
           transform=inset.transAxes, ha="center", va="top",
           fontsize=6.4, color=OCHRE,
           bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.95))
inset.text(0.98, -0.06, r"$k_B T/\epsilon$", transform=inset.transAxes,
           ha="right", va="top", fontsize=7.5,
           bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.9))

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
