#!/usr/bin/env python3
"""Plot Einstein heat capacity vs universal experimental (Debye T^3) behavior."""

from pathlib import Path
import numpy as np
from scipy.integrate import quad
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.25)


def cv_einstein(t_over_te: np.ndarray) -> np.ndarray:
    """Normalized heat capacity C_V / (3 N k_B) in the Einstein model."""
    out = np.zeros_like(t_over_te, dtype=float)
    mask = t_over_te > 1e-4
    x = 1.0 / t_over_te[mask]
    # Stable computation for large x: x^2 * exp(-x) / (1 - exp(-x))^2
    ex = np.exp(-x)
    out[mask] = (x ** 2) * ex / ((1.0 - ex) ** 2)
    return out


def cv_debye(t_over_td: np.ndarray) -> np.ndarray:
    """Exact 3D Debye heat capacity C_V / (3 N k_B) for experimental T^3 comparison."""
    out = np.zeros_like(t_over_td, dtype=float)
    for idx, t in enumerate(t_over_td):
        if t <= 1e-4:
            out[idx] = 0.0
        elif t < 0.05:
            # Exact low-T asymptote: (4*pi^4 / 5) * (T/T_D)^3 / 3? Wait: C_V/(3Nk_B) = (4*pi^4/5)*(T/T_D)^3?
            # Let's check: integral_0^inf y^4 e^y / (e^y-1)^2 dy = 4*pi^4/15, times 3 -> 4*pi^4/5!
            out[idx] = (4.0 * np.pi ** 4 / 5.0) * (t ** 3)
        else:
            x_d = 1.0 / t
            val, _ = quad(lambda y: (y ** 4) * np.exp(-y) / ((1.0 - np.exp(-y)) ** 2), 0.0, x_d)
            out[idx] = 3.0 * (t ** 3) * val
    return out


# Match high-T curvature: T_D / T_E = sqrt(5/3) ~ 1.291 (from matching leading O(1/T^2) term:
# Einstein: 1 - (1/12)(T_E/T)^2; Debye: 1 - (1/20)(T_D/T)^2 => T_D/T_E = sqrt(20/12) = sqrt(5/3))
TD_OVER_TE = np.sqrt(5.0 / 3.0)

# Quick numerical sanity checks
assert np.isclose(cv_einstein(np.array([100.0]))[0], 1.0, atol=1e-4)
assert np.isclose(cv_debye(np.array([100.0]))[0], 1.0, atol=1e-4)
assert np.isclose(cv_debye(np.array([0.04]))[0], (4.0 * np.pi ** 4 / 5.0) * (0.04 ** 3), rtol=1e-3)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.25))
fig.subplots_adjust(wspace=0.28)

# --- Panel (a): Full temperature range ---
t_full = np.linspace(0.001, 2.4, 400)
c_ein_full = cv_einstein(t_full)
c_deb_full = cv_debye(t_full / TD_OVER_TE)

ax1.plot(t_full, c_ein_full, color=NAVY, lw=1.9, label=heb(r"מודל איינשטיין"))
ax1.plot(t_full, c_deb_full, color=BURGUNDY, lw=1.8, ls="--",
         label=heb(r"התנהגות ניסיונית $(T^3)$"))
ax1.axhline(1.0, color=SLATE, ls=":", lw=1.1)
ax1.text(2.35, 1.025, heb(r"דולונג–פטי $C_V/(3Nk_B)=1$"),
         color=SLATE, fontsize=8.0, ha="right", va="bottom")

ax1.set_xlim(0.0, 2.4)
ax1.set_ylim(0.0, 1.14)
ax1.set_xlabel(heb(r"טמפרטורה חסרת-ממדים $T / T_E$"))
ax1.set_ylabel(heb(r"קיבול חום מנורמל $C_V / (3 N k_B)$"))
ax1.set_title(heb(r"$\mathrm{(a)}$ טווח טמפרטורות מלא"))
ax1.grid(True)
ax1.legend(loc="lower right", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=8.2)

# --- Panel (b): Low-temperature zoom ---
t_low = np.linspace(0.001, 0.32, 300)
c_ein_low = cv_einstein(t_low)
c_deb_low = cv_debye(t_low / TD_OVER_TE)
c_ein_asymp = ((1.0 / t_low) ** 2) * np.exp(-1.0 / t_low)

ax2.plot(t_low, c_ein_low, color=NAVY, lw=1.9, label=heb(r"איינשטיין מדויק"))
ax2.plot(t_low, c_ein_asymp, color=OCHRE, lw=1.3, ls=":",
         label=heb(r"גבול $(T_E/T)^2 e^{-T_E/T}$"))
ax2.plot(t_low, c_deb_low, color=BURGUNDY, lw=1.8, ls="--",
         label=heb(r"חוק ניסיוני $\propto T^3$"))

ax2.annotate(
    heb("דעיכה מעריכית\nמהירה מדי"),
    xy=(0.155, float(cv_einstein(np.array([0.155]))[0])),
    xytext=(0.255, 0.055),
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=7),
    color=NAVY, fontsize=8.0, ha="center", va="bottom",
)

ax2.set_xlim(0.0, 0.32)
ax2.set_ylim(0.0, 0.48)
ax2.set_xlabel(heb(r"טמפרטורה חסרת-ממדים $T / T_E$"))
ax2.set_ylabel(heb(r"$C_V / (3 N k_B)$"))
ax2.set_title(heb(r"$\mathrm{(b)}$ תקריב לטמפרטורות נמוכות"))
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=7.9)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
