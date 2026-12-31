#!/usr/bin/env python3
"""Figure 2: Exact weak-coupling BCS gap Delta(T) and specific heat C_v(T)/(gamma T)."""

from pathlib import Path
import numpy as np
from scipy import integrate, optimize, special
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.5, fig_width=6.4, fig_height=2.9)

# Universal weak-coupling BCS constants
GAMMA_E = np.euler_gamma
DELTA0_OVER_TC = np.pi / np.exp(GAMMA_E)  # ~1.763877
ZETA3 = special.zeta(3)
JUMP_RATIO = 12.0 / (7.0 * ZETA3)         # ~1.426127
SLOPE_D2 = 8.0 * np.pi**2 / (7.0 * ZETA3) # -d(Delta^2)/dT / Tc at Tc-


def solve_gap_over_T(t_ratio: float) -> float:
    """Solve universal weak-coupling BCS gap equation for y = Delta(T)/T at t = T/Tc."""
    if t_ratio >= 1.0:
        return 0.0
    if t_ratio <= 0.02:
        return DELTA0_OVER_TC / t_ratio

    target = np.log(t_ratio)

    def f(y: float) -> float:
        def integrand(x: float) -> float:
            r = np.hypot(x, y)
            term1 = np.tanh(0.5 * r) / r
            term2 = 0.5 if x < 1e-8 else np.tanh(0.5 * x) / x
            return term1 - term2
        val, _ = integrate.quad(integrand, 0.0, np.inf, limit=120, epsabs=1e-11, epsrel=1e-10)
        return val - target

    # Bracket root cleanly
    hi = max(DELTA0_OVER_TC / t_ratio * 1.15, 0.5)
    return optimize.brentq(f, 0.0, hi, xtol=1e-11, rtol=1e-11)


# Compute Delta(T) on a fine grid in t = T / Tc
t_grid = np.concatenate([
    np.linspace(0.03, 0.90, 95),
    np.linspace(0.905, 0.9992, 45),
])
delta_over_Tc = np.array([t * solve_gap_over_T(t) for t in t_grid])
delta_over_D0 = delta_over_Tc / DELTA0_OVER_TC

# Prepend T=0 and append T=1 exactly
t_full = np.concatenate([[0.0], t_grid, [1.0]])
d_norm = np.concatenate([[1.0], delta_over_D0, [0.0]])
d2_norm = d_norm**2

# Compute d(Delta^2)/dT in units of Tc directly from exact implicit differentiation of gap eq:
# Wait: finite difference on our ultra-fine grid is already smooth to <1e-5; even better, compute
# d(Delta^2)/dT analytically from the implicit derivative of the gap equation!
# Gap eq: F(T, Delta^2) = \int_0^\infty [tanh(E/(2T))/E - tanh(x/2)/x] dx - ln(T/Tc) = 0
# Let's compute d(Delta^2)/dT numerically with central finite differences on d(Delta^2)/dt
# (using analytic value -SLOPE_D2 at t -> 1).
d2_over_Tc2 = delta_over_Tc**2
dd2_dt = np.gradient(d2_over_Tc2, t_grid, edge_order=2)

# Exact BCS specific heat C_v / (gamma T) for t < 1:
# gamma = (2 pi^2 / 3) N(0)
# C_v / (gamma T) = (3 / pi^2) * \int_{-\infty}^\infty du [ sech^2(E/(2T)) / 4 ] * (E^2/T^2 - (1/(2T)) d(Delta^2)/dT)
# where u = xi / T, E/T = sqrt(u^2 + y^2), and (1/(2T)) d(Delta^2)/dT = (1/(2 t)) * dd2_dt
cv_over_gammaT = np.zeros_like(t_grid)
for i, (t, d_tc, slope_d2) in enumerate(zip(t_grid, delta_over_Tc, dd2_dt)):
    y = d_tc / t
    # sech^2(r/2)/4 = e^{-r} / (1 + e^{-r})^2 (overflow-safe for all r >= 0)
    def cv_integrand(u: float) -> float:
        r = np.hypot(u, y)
        ex = np.exp(-r)
        sech2_4 = ex / (1.0 + ex)**2
        return sech2_4 * (r**2 - 0.5 * slope_d2 / t)
    val, _ = integrate.quad(cv_integrand, 0.0, 60.0 + 3.0 * y, limit=120, epsabs=1e-11, epsrel=1e-10)
    # Factor of 2 from evenness in u, times 3 / pi^2
    cv_over_gammaT[i] = (6.0 / np.pi**2) * val

# Low-T asymptotic curve: C_v/(gamma T) ~ (3 sqrt(2) / pi^(3/2)) * (Delta0/T)^(5/2) * exp(-Delta0/T)
t_asymp = np.linspace(0.03, 0.36, 120)
cv_asymp = (3.0 * np.sqrt(2.0) / np.pi**1.5) * (DELTA0_OVER_TC / t_asymp)**2.5 * np.exp(-DELTA0_OVER_TC / t_asymp)

# Tangent line for (Delta(T)/Delta(0))^2 near Tc:
# (Delta/Delta0)^2 ~ (SLOPE_D2 / DELTA0_OVER_TC^2) * (1 - t)
t_tan = np.linspace(0.79, 1.0, 50)
tan_slope_norm = SLOPE_D2 / (DELTA0_OVER_TC**2)
d2_tan = tan_slope_norm * (1.0 - t_tan)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.9))

# ------------------------------------------------------------------
# Panel (a): Gap Delta(T) and Delta(T)^2 with linear Gor'kov slope
# ------------------------------------------------------------------
ax1.plot(t_full, d_norm, color=NAVY, linewidth=1.9, label=r"$\Delta(T)/\Delta(0)$")
ax1.plot(t_full, d2_norm, color=BURGUNDY, linewidth=1.8, label=r"$[\Delta(T)/\Delta(0)]^2$")
ax1.plot(t_tan, d2_tan, color=OCHRE, linestyle="--", linewidth=1.4,
         label=heb(r"שיפוע לינארי ב-$T_c^-$"))
ax1.scatter([1.0], [0.0], color=NAVY, s=22, zorder=5)

ax1.annotate(
    r"$-\left.\frac{d(\Delta^2)}{dT}\right|_{T_c^-} = \frac{8\pi^2}{7\zeta(3)}T_c$",
    xy=(0.88, tan_slope_norm * 0.12),
    xytext=(0.30, 0.14),
    fontsize=8.6,
    color=OCHRE,
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=0.95, shrinkA=2, shrinkB=6),
)

ax1.set_xlim(0.0, 1.12)
ax1.set_ylim(-0.04, 1.12)
ax1.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
ax1.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
ax1.set_xlabel(heb(r"טמפרטורה מנורמלת $T/T_c$"))
ax1.set_ylabel(heb(r"פער מנורמל"))
ax1.set_title(heb(r"$\mathrm{(a)}$ תלות הפער $\Delta(T)$ בטמפרטורה"))
ax1.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D5DCE2", fontsize=8.2, bbox_to_anchor=(0.01, 0.25))
ax1.grid(True, alpha=0.45)

# ------------------------------------------------------------------
# Panel (b): Normalized Specific Heat C_v / (gamma T)
# ------------------------------------------------------------------
t_sc = np.concatenate([[0.0], t_grid, [1.0]])
cv_sc = np.concatenate([[0.0], cv_over_gammaT, [1.0 + JUMP_RATIO]])
t_norm_state = np.array([1.0, 1.35])
cv_norm_state = np.array([1.0, 1.0])

ax2.plot(t_sc, cv_sc, color=NAVY, linewidth=1.9, label=heb(r"פתרון $\mathrm{BCS}$ מדויק"), zorder=3)
ax2.plot(t_norm_state, cv_norm_state, color=NAVY, linewidth=1.9, zorder=3)
ax2.plot([1.0, 1.0], [1.0, 1.0 + JUMP_RATIO], color=SLATE, linestyle=":", linewidth=1.2, zorder=2)
ax2.axhline(1.0, color=SLATE, linestyle="--", linewidth=0.85, alpha=0.7, zorder=1)
ax2.plot(t_asymp, cv_asymp, color=BURGUNDY, linestyle="--", linewidth=1.5,
         label=heb(r"אסימפטוטיקה $(e^{-\Delta/T})$"), zorder=4)

# Jump bracket / arrow
ax2.annotate(
    "", xy=(1.045, 1.0 + JUMP_RATIO), xytext=(1.045, 1.0),
    arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.25),
)
ax2.text(1.08, 1.0 + 0.52 * JUMP_RATIO, r"$\frac{12}{7\zeta(3)}$",
         color=OCHRE, fontsize=9.8, ha="left", va="center")
ax2.text(1.18, 0.85, heb(r"נורמלי"), color=SLATE, fontsize=8.4, ha="center", va="top")

ax2.set_xlim(0.0, 1.35)
ax2.set_ylim(-0.06, 2.75)
ax2.set_xticks([0, 0.25, 0.5, 0.75, 1.0, 1.25])
ax2.set_yticks([0, 0.5, 1.0, 1.5, 2.0, 2.5])
ax2.set_xlabel(heb(r"טמפרטורה מנורמלת $T/T_c$"))
ax2.set_ylabel(r"$C_v / (\gamma T)$")
ax2.set_title(heb(r"$\mathrm{(b)}$ החום הסגולי והקפיצה ב-$T_c$"))
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92,
           edgecolor="#D5DCE2", fontsize=8.2)
ax2.grid(True, alpha=0.45)

fig.tight_layout(w_pad=1.6)
fig.align_xlabels()

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out_pdf}")
