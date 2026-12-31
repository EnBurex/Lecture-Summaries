#!/usr/bin/env python3
"""Figure: Quantitative comparison of Debye and Einstein heat capacities across temperatures."""

from pathlib import Path
import numpy as np
from scipy import integrate
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.35)

def cv_debye_norm(t_ratio: np.ndarray) -> np.ndarray:
    """Return C_V / (3 N k_B) for the Debye model as a function of T / T_D."""
    out = np.zeros_like(t_ratio, dtype=float)
    for idx, tr in enumerate(t_ratio):
        if tr <= 0:
            out[idx] = 0.0
            continue
        u_max = 1.0 / tr
        # Split integral for numerical stability at large u_max
        val, _ = integrate.quad(
            lambda u: (u**4 * np.exp(-u)) / ((1.0 - np.exp(-u)) ** 2),
            0.0,
            min(u_max, 500.0),
            epsabs=1e-10,
            epsrel=1e-10,
        )
        out[idx] = 3.0 * (tr**3) * val
    return out

def cv_einstein_norm(t_ratio: np.ndarray, te_over_td: float = 1.0) -> np.ndarray:
    """Return C_V / (3 N k_B) for the Einstein model with T_E = te_over_td * T_D."""
    out = np.zeros_like(t_ratio, dtype=float)
    nz = t_ratio > 0
    x = te_over_td / t_ratio[nz]
    # Numerically stable x^2 e^{-x} / (1 - e^{-x})^2
    em = np.exp(-np.minimum(x, 700.0))
    out[nz] = np.where(x > 500.0, 0.0, (x**2 * em) / ((1.0 - em) ** 2))
    return out

t_full = np.linspace(0.005, 1.5, 220)
cv_d_full = cv_debye_norm(t_full)
cv_e_full = cv_einstein_norm(t_full, te_over_td=0.75)

t_t3_full = np.linspace(0.0, 0.234, 120)
cv_t3_full = (4.0 * np.pi**4 / 5.0) * (t_t3_full**3)

t_low = np.linspace(0.003, 0.22, 160)
cv_d_low = cv_debye_norm(t_low)
cv_e_low = cv_einstein_norm(t_low, te_over_td=0.75)
cv_t3_low = (4.0 * np.pi**4 / 5.0) * (t_low**3)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.35))
fig.subplots_adjust(wspace=0.30)

# ------------------------------------------------------------------------------
# Panel (a): Full temperature range
# ------------------------------------------------------------------------------
ax1.axhline(1.0, color=SLATE, linestyle=":", linewidth=1.2, label=heb(r"גבול דולונג–פטי $(1)$"))
ax1.plot(t_full, cv_d_full, color=NAVY, linewidth=2.2, label=heb(r"מודל דיביי"))
ax1.plot(t_full, cv_e_full, color=BURGUNDY, linewidth=1.8, linestyle="--", label=heb(r"מודל איינשטיין $(T_E = 0.75\,T_D)$"))
ax1.plot(t_t3_full, cv_t3_full, color=OCHRE, linewidth=1.6, linestyle="-.", label=heb(r"חוק $T^3$ של דיביי"))

ax1.set_xlim(0, 1.5)
ax1.set_ylim(0, 1.15)
ax1.set_xlabel(heb(r"טמפרטורה מנורמלת $T / T_D$"))
ax1.set_ylabel(heb(r"קיבול חום מנורמל $C_V / (3 N k_B)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ הטווח המלא והגבול הקלאסי"), pad=8)
ax1.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.95, edgecolor="#D0D7DE", fontsize=7.9)
ax1.grid(True, linestyle=":", alpha=0.55)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# ------------------------------------------------------------------------------
# Panel (b): Low-temperature zoom
# ------------------------------------------------------------------------------
ax2.plot(t_low, cv_d_low, color=NAVY, linewidth=2.2, label=heb(r"דיביי מדויק"))
ax2.plot(t_low, cv_t3_low, color=OCHRE, linewidth=1.7, linestyle="-.", label=heb(r"$\frac{4\pi^4}{5}(T/T_D)^3$"))
ax2.plot(t_low, cv_e_low, color=BURGUNDY, linewidth=1.8, linestyle="--", label=heb(r"איינשטיין $(e^{-T_E/T})$"))

ax2.annotate(
    heb(r"דעיכה מעריכית" + "\n" + r"מהירה מדי"),
    xy=(0.125, cv_einstein_norm(np.array([0.125]), 0.75)[0]),
    xytext=(0.172, 0.055),
    ha="center", va="center", fontsize=8.0, color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax2.set_xlim(0, 0.22)
ax2.set_ylim(0, 0.45)
ax2.set_xlabel(heb(r"טמפרטורה מנורמלת $T / T_D$"))
ax2.set_ylabel(heb(r"$C_V / (3 N k_B)$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ תקריב לטמפרטורות נמוכות"), pad=8)
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.95, edgecolor="#D0D7DE", fontsize=8.0)
ax2.grid(True, linestyle=":", alpha=0.55)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out}")
