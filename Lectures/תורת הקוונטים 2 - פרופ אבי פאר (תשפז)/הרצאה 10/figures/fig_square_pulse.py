#!/usr/bin/env python3
"""Two-level square-pulse transition probability: spectral sinc^2 response and
comparison of first-order perturbation theory with exact two-level dynamics."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.95)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.95), constrained_layout=True)

# ---------------------------------------------------------------------------
# Panel (a): Normalized spectral response sinc^2(Delta_omega * T / 2)
# ---------------------------------------------------------------------------
u = np.linspace(-3.5, 3.5, 1000)  # u = Delta_omega * T / (2*pi)
# Note: np.sinc(u) = sin(pi * u) / (pi * u) = sin(Delta_omega * T / 2) / (Delta_omega * T / 2)
y_sinc2 = np.sinc(u) ** 2

ax1.plot(u, y_sinc2, color=NAVY, lw=1.7)
ax1.fill_between(u, 0, y_sinc2, where=(np.abs(u) <= 1.0), color=OCHRE, alpha=0.18)

# Mark zeros at +/- 1
ax1.axvline(-1.0, color=SLATE, ls="--", lw=0.85, alpha=0.75)
ax1.axvline(1.0, color=SLATE, ls="--", lw=0.85, alpha=0.75)
ax1.axhline(0.0, color=SLATE, lw=0.7)

# Double-headed arrow indicating main lobe width
ax1.annotate(
    "",
    xy=(1.0, 0.28),
    xytext=(-1.0, 0.28),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.1, shrinkA=2, shrinkB=2),
)
ax1.text(
    0.0,
    0.34,
    r"$\Delta\omega = \pm 2\pi / T$",
    color=OCHRE,
    ha="center",
    va="bottom",
    fontsize=8.5,
    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.85),
)

ax1.set_xlim(-3.5, 3.5)
ax1.set_ylim(-0.04, 1.14)
ax1.set_xticks([-3, -2, -1, 0, 1, 2, 3])
ax1.set_xlabel(heb(r"אי-התאמה מנורמלת $\Delta\omega T / (2\pi)$"))
ax1.set_ylabel(r"$P_{1\to 2}(T) \,/\, (V T / \hbar)^2$")
ax1.set_title(heb(r"(a) תגובה ספקטרלית $\mathrm{sinc}^2(\Delta\omega T / 2)$"))
ax1.grid(True)

# ---------------------------------------------------------------------------
# Panel (b): Time evolution — 1st-order PT vs exact Rabi dynamics
# ---------------------------------------------------------------------------
# Dimensionless time tau = (V / hbar) * T
tau = np.linspace(0.0, 1.35, 600)

# Case 1: Resonant (Delta_omega = 0)
p_pert_res = tau**2
p_exact_res = np.sin(tau) ** 2

# Case 2: Detuned (Delta_omega = 2.5 * V / hbar)
d_ratio = 2.5
omega_eff = np.sqrt(d_ratio**2 + 4.0)
p_pert_det = (tau**2) * (np.sinc(d_ratio * tau / (2.0 * np.pi)) ** 2)
p_exact_det = (4.0 / (omega_eff**2)) * (np.sin(omega_eff * tau / 2.0) ** 2)

ax2.plot(tau, p_exact_res, color=NAVY, lw=1.7, label=heb(r"מדויק ($\Delta\omega=0$)"))
ax2.plot(tau, p_pert_res, color=NAVY, lw=1.4, ls="--", label=heb(r"סדר ראשון ($\Delta\omega=0$)"))
ax2.plot(tau, p_exact_det, color=BURGUNDY, lw=1.6, label=heb(r"מדויק ($\Delta\omega = 2.5\,V/\hbar$)"))
ax2.plot(tau, p_pert_det, color=BURGUNDY, lw=1.35, ls=":", label=heb(r"סדר ראשון ($\Delta\omega = 2.5\,V/\hbar$)"))

# Highlight perturbative regime P << 1
ax2.axvspan(0.0, 0.35, color=OCHRE, alpha=0.14)
ax2.axhline(1.0, color=SLATE, ls="-.", lw=0.8, alpha=0.8)

ax2.annotate(
    heb("תחום תקפות"),
    xy=(0.35, 0.64),
    xytext=(0.72, 0.64),
    color=OCHRE,
    fontsize=8.5,
    ha="center",
    va="center",
    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.88),
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.0, shrinkB=5),
)

ax2.set_xlim(0.0, 1.35)
ax2.set_ylim(-0.04, 1.28)
ax2.set_xlabel(heb(r"זמן חסר ממדים $V T / \hbar$"))
ax2.set_ylabel(heb(r"הסתברות מעבר $P_{1\to 2}(T)$"))
ax2.set_title(heb(r"(b) קירוב סדר ראשון מול פתרון מדויק"))
ax2.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#D5DCE2", fontsize=7.6)
ax2.grid(True)

fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf)
print(f"Saved {out_pdf}")
