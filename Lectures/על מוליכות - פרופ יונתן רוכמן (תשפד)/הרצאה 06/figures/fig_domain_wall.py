#!/usr/bin/env python3
"""Figure 3: Exact numerical solution of the 1D Ginzburg-Landau domain wall and surface energy sigma(kappa)."""

from pathlib import Path
import numpy as np
from scipy.integrate import solve_bvp
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.2)


def solve_domain_wall(kappa: float, L: float = 40.0, prev_sol=None):
    """Solve 1D GL domain wall BVP on [-L, L] with f(-L)=0, a'(-L)=1, f(L)=1, a(L)=0."""
    def ode(x, y):
        f, fp, a, ap = y
        fpp = (kappa**2) * ((0.5 * a**2 - 1.0) * f + f**3)
        app = a * (f**2)
        return np.vstack([fp, fpp, ap, app])

    def bc(ya, yb):
        return np.array([ya[0], ya[3] - 1.0, yb[0] - 1.0, yb[2]])

    # Smoothly clustered mesh around 0 for crisp resolution of steep f(eta) at large kappa
    s = np.linspace(-1.0, 1.0, 700)
    eta = L * np.sinh(2.2 * s) / np.sinh(2.2)
    if prev_sol is not None:
        # Center previous solution at f=0.5 before re-evaluating on [-L, L]
        px = prev_sol.x
        idx_c = np.argmin(np.abs(prev_sol.y[0] - 0.5))
        xc = px[idx_c]
        eta_q = np.clip(eta + xc, px[0], px[-1])
        y_init = prev_sol.sol(eta_q)
        left_mask = (eta + xc) < px[0]
        if np.any(left_mask):
            y_init[2, left_mask] = prev_sol.y[2, 0] + (eta[left_mask] + xc - px[0])
            y_init[3, left_mask] = 1.0
            y_init[0, left_mask] = 0.0
            y_init[1, left_mask] = 0.0
        right_mask = (eta + xc) > px[-1]
        if np.any(right_mask):
            y_init[0, right_mask] = 1.0
            y_init[1, right_mask] = 0.0
            y_init[2, right_mask] = 0.0
            y_init[3, right_mask] = 0.0
    else:
        f0 = 0.5 * (1.0 + np.tanh(kappa * eta / np.sqrt(2.0)))
        fp0 = 0.5 * (kappa / np.sqrt(2.0)) / np.cosh(kappa * eta / np.sqrt(2.0))**2
        ap0 = 0.5 * (1.0 - np.tanh(eta))
        a0 = np.zeros_like(eta)
        for i in range(len(eta) - 2, -1, -1):
            a0[i] = a0[i + 1] - 0.5 * (ap0[i] + ap0[i + 1]) * (eta[i + 1] - eta[i])
        y_init = np.vstack([f0, fp0, a0, ap0])

    sol = solve_bvp(ode, bc, eta, y_init, tol=1e-5, max_nodes=60000)
    assert sol.success, f"BVP failed at kappa={kappa}"
    x = sol.x
    f, fp, a, ap = sol.y
    I = (2.0 / kappa**2) * fp**2 + (2.0 - a**2) * f**2 - f**4 + ap**2
    assert np.max(np.abs(I - 1.0)) < 2e-2, f"First integral error at kappa={kappa}: {np.max(np.abs(I - 1.0))}"
    sigma = np.trapezoid((4.0 / kappa**2) * fp**2 + 2.0 * ap * (ap - 1.0), x)
    return sol, sigma


# Solve at critical point first, then continue downward and upward on consistent domains
kc = 1.0 / np.sqrt(2.0)
sol_c, sig_c = solve_domain_wall(kc, L=24.0)

k_down = [0.60, 0.50, 0.42, 0.35, 0.30, 0.25, 0.20, 0.16]
k_up = [0.85, 1.00, 1.18, 1.38, 1.62, 1.90, 2.20, 2.50, 3.00, 3.60]

results = {kc: (sol_c, sig_c)}
prev = sol_c
for k in k_down:
    L = max(24.0, 12.0 / k)
    sol, sig = solve_domain_wall(k, L=L, prev_sol=prev)
    results[k] = (sol, sig)
    prev = sol

prev = sol_c
for k in k_up:
    sol, sig = solve_domain_wall(k, L=14.0, prev_sol=prev)
    results[k] = (sol, sig)
    prev = sol

ks_sorted = np.array(sorted(results.keys()))
sigs_sorted = np.array([results[k][1] for k in ks_sorted])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.2))

# --- Panel (a): Spatial profiles f(eta) and b(eta) centered at b(eta)=0.5 ---
for k_plot, col, lbl_prefix in [
    (0.25, NAVY, r"\kappa = 0.25"),
    (2.50, BURGUNDY, r"\kappa = 2.5"),
]:
    sol = results[k_plot][0]
    x = sol.x
    f, fp, a, ap = sol.y
    # Shift coordinate so b(0) = 0.5 for clean visual comparison
    idx_b = np.argmin(np.abs(ap - 0.5))
    x0 = x[idx_b]
    xs = x - x0
    ax1.plot(xs, f, color=col, lw=2.0, ls="-", label=heb(rf"$f(\eta)$, ${lbl_prefix}$"))
    ax1.plot(xs, ap, color=col, lw=1.6, ls="--", label=heb(rf"$b(\eta)$, ${lbl_prefix}$"))

ax1.axvline(0.0, color=SLATE, ls=":", lw=0.85, alpha=0.7)
ax1.set_xlim(-4.5, 9.5)
ax1.set_ylim(-0.05, 1.12)
ax1.set_xlabel(heb(r"קואורדינטה חסרת-ממדים $\eta = x / \lambda$"))
ax1.set_ylabel(heb(r"שדות מנורמלים $f(\eta),\; b(\eta)$"))
ax1.set_title(heb(r"פרופילי דופן התחום ב-$H = H_c$"), pad=8)
ax1.text(0.0, 1.03, "(a)", transform=ax1.transAxes, ha="left", va="bottom", fontsize=10.0, fontweight="bold")
ax1.grid(True, alpha=0.5)
ax1.legend(loc="center right", frameon=True, framealpha=0.92, edgecolor="#D0D7DE", fontsize=8.0)

# --- Panel (b): Dimensionless surface energy vs kappa ---
ax2.axvspan(0.14, kc, color=NAVY, alpha=0.07, zorder=0)
ax2.axvspan(kc, 3.7, color=BURGUNDY, alpha=0.07, zorder=0)
ax2.axhline(0.0, color=SLATE, ls="-", lw=0.9, alpha=0.8)
ax2.axvline(kc, color=OCHRE, ls="--", lw=1.2)

ax2.plot(ks_sorted, sigs_sorted, color=NAVY, lw=2.1, zorder=3)
ax2.scatter([kc], [0.0], color=OCHRE, edgecolor="white", s=45, zorder=5, lw=0.9)

# Direct adjacent label for critical point
ax2.annotate(
    heb(r"$\kappa_c = 1/\sqrt{2}$"),
    xy=(kc, 0.0),
    xytext=(1.35, 1.45),
    fontsize=8.8,
    color=OCHRE,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.1, shrinkB=6),
)

ax2.text(0.45, 3.85, heb("סוג I\n" + r"$\sigma_{\mathrm{dw}} > 0$"), ha="center", va="center", fontsize=8.0, color=NAVY,
         bbox=dict(facecolor="white", alpha=0.82, edgecolor="none", pad=1.5))
ax2.text(2.35, -1.78, heb("סוג II — מצב מעורב\n" + r"$\sigma_{\mathrm{dw}} < 0$"), ha="center", va="center", fontsize=8.0, color=BURGUNDY)

ax2.set_xlim(0.14, 3.7)
ax2.set_ylim(-2.25, 5.2)
ax2.set_xlabel(heb(r"פרמטר גינזבורג–לנדאו $\kappa = \lambda / \xi$"))
ax2.set_ylabel(heb(r"אנרגיית דופן $\sigma_{\mathrm{dw}} / [(H_c^2/8\pi)\lambda]$"))
ax2.set_title(heb(r"מעבר הסימן של אנרגיית הממשק"), pad=8)
ax2.text(0.0, 1.03, "(b)", transform=ax2.transAxes, ha="left", va="bottom", fontsize=10.0, fontweight="bold")
ax2.grid(True, alpha=0.5)

for ax in (ax1, ax2):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.align_xlabels()
fig.tight_layout(w_pad=1.6)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
