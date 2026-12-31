#!/usr/bin/env python3
"""Figure 4: Exact numerical BCS gap Delta(T)/Delta(0) and preview of superconducting DOS."""

from pathlib import Path
import numpy as np
from scipy import integrate
from scipy.optimize import brentq
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.1)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.1))
fig.subplots_adjust(wspace=0.31)

# --- Panel (a): Exact numerical BCS gap Delta(T) / Delta(0) vs T / Tc ---
# Universal weak-coupling BCS equation:
# ln(Delta_0 / Delta) = 2 * int_0^inf dx / (sqrt(x^2 + 1) * (exp((Delta/T)*sqrt(x^2 + 1)) + 1))
# equivalently solve with weak coupling lam = 0.15 where wD >> Delta_0, Tc
lam = 0.15
Delta0 = 1.0 / np.sinh(1.0 / lam)

def gap_integral(D, T):
    val, _ = integrate.quad(
        lambda e: np.tanh(np.sqrt(e**2 + D**2) / (2.0 * T)) / np.sqrt(e**2 + D**2),
        0.0, 1.0, limit=200,
    )
    return val

Tc = brentq(lambda T: gap_integral(0.0, T) - 1.0 / lam, 1e-6, 0.5)

t_grid = np.concatenate([
    np.linspace(0.0, 0.90, 55),
    np.linspace(0.905, 0.998, 40),
    np.array([1.0]),
])
d_vals = []
for t in t_grid:
    if t == 0.0:
        d_vals.append(1.0)
    elif t >= 1.0:
        d_vals.append(0.0)
    else:
        T = t * Tc
        D = brentq(lambda d: gap_integral(d, T) - 1.0 / lam, 0.0, Delta0 * 1.01)
        d_vals.append(D / Delta0)
d_vals = np.array(d_vals)

ax1.plot(t_grid, d_vals, color=NAVY, lw=2.1,
         label=heb(r"פתרון משוואת הפער $\Delta(T)$"))
ax1.axhline(1.0, color=SLATE, lw=0.85, ls=":")
ax1.axvspan(0.0, 0.39, color=OCHRE, alpha=0.10)

ax1.text(0.195, 0.52, r"$T \ll T_c$", color=OCHRE, fontsize=8.4, ha="center", va="center")
ax1.text(0.195, 0.37, r"$\frac{d(\Delta^2)}{dT} \approx 0$", color=OCHRE, fontsize=8.4, ha="center", va="center")
ax1.plot([1.0], [0.0], "o", color=BURGUNDY, ms=4.5, zorder=5)

ax1.set_xticks([0.0, 0.25, 0.5, 0.75, 1.0])
ax1.set_xticklabels([r"$0$", r"$0.25$", r"$0.5$", r"$0.75$", r"$1$"])
ax1.set_yticks([0.0, 0.5, 1.0])
ax1.set_yticklabels([r"$0$", r"$0.5$", r"$1$"])
ax1.set_xlim(0.0, 1.12)
ax1.set_ylim(0.0, 1.14)
ax1.set_xlabel(heb(r"טמפרטורה מנורמלת $T / T_c$"))
ax1.set_ylabel(heb(r"פער מנורמל $\Delta(T) / \Delta(0)$"))
ax1.set_title(heb(r"(a) תלות הפער בטמפרטורה"), pad=7)
ax1.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D5DCE2", fontsize=7.8, handlelength=1.8)
ax1.grid(True, alpha=0.45)

# --- Panel (b): Preview of superconducting tunneling DOS nu_tun(eps) / N(0) ---
eps_neg = np.linspace(-3.5, -1.008, 350)
eps_pos = np.linspace(1.008, 3.5, 350)
eps_gap = np.linspace(-1.0, 1.0, 50)
dos_neg = np.abs(eps_neg) / np.sqrt(eps_neg**2 - 1.0)
dos_pos = np.abs(eps_pos) / np.sqrt(eps_pos**2 - 1.0)

# Broadened (Dynes) DOS for realistic STM tunneling smearing
eps_all = np.linspace(-3.5, 3.5, 700)
Gamma = 0.06
z = np.abs(eps_all) - 1j * Gamma
dos_stm = np.real(z / np.sqrt(z**2 - 1.0))

ax2.axhline(1.0, color=SLATE, lw=1.0, ls=":",
            label=heb(r"מתכת רגילה ($1$)"))
ax2.axvline(-1.0, color=SLATE, lw=0.75, ls="--", alpha=0.6)
ax2.axvline(1.0, color=SLATE, lw=0.75, ls="--", alpha=0.6)

ax2.plot(eps_neg, dos_neg, color=NAVY, lw=2.0,
         label=heb(r"BCS אידיאלי"))
ax2.plot(eps_pos, dos_pos, color=NAVY, lw=2.0)
ax2.plot(eps_gap, np.zeros_like(eps_gap), color=NAVY, lw=2.2)

ax2.plot(eps_all, dos_stm, color=BURGUNDY, lw=1.55, ls="--",
         label=heb(r"מריחה במדידות STM"))

ax2.axvspan(-1.0, 1.0, color=OCHRE, alpha=0.08)
ax2.text(0.0, 1.72, heb(r"פער אנרגיה"), color=OCHRE, fontsize=8.2, ha="center", va="center")
ax2.text(0.0, 1.38, r"$2\Delta$", color=OCHRE, fontsize=9.0, ha="center", va="center")
ax2.annotate(
    "", xy=(0.94, 1.10), xytext=(-0.94, 1.10),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.1, shrinkA=1, shrinkB=1),
)

ax2.set_xticks([-3.0, -1.0, 0.0, 1.0, 3.0])
ax2.set_xticklabels([r"$-3\Delta$", r"$-\Delta$", r"$0$", r"$+\Delta$", r"$+3\Delta$"])
ax2.set_yticks([0.0, 1.0, 2.0, 3.0])
ax2.set_xlim(-3.4, 3.4)
ax2.set_ylim(0.0, 3.6)
ax2.set_xlabel(heb(r"אנרגיה $\varepsilon$"))
ax2.set_ylabel(heb(r"$\nu_{\mathrm{tun}}(\varepsilon) / N(0)$"))
ax2.set_title(heb(r"(b) צפיפות המצבים העל-מוליכה"), pad=7)
ax2.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.94,
           edgecolor="#D5DCE2", fontsize=7.0, handlelength=1.6)
ax2.grid(True, alpha=0.45)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
