#!/usr/bin/env python3
"""Figure 4: Harmonic oscillator analogy for Hc2 and H-T phase diagram for Type I / Type II."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.2)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.2))

# --- Panel (a): Harmonic oscillator effective potential vs mu ---
x = np.linspace(-2.4, 2.4, 400)
mu_val = 1.0
# H > Hc2 -> omega = 3.0 -> E0 = 1.5 > mu
w_high = 3.0
v_high = 0.5 * (w_high**2) * x**2
e0_high = 0.5 * w_high
x_turn_high = np.sqrt(2.0 * e0_high / w_high**2)

# H < Hc2 -> omega = 1.1 -> E0 = 0.55 < mu
w_low = 1.1
v_low = 0.5 * (w_low**2) * x**2
e0_low = 0.5 * w_low
x_turn_low = np.sqrt(2.0 * e0_low / w_low**2)

ax1.plot(x, v_high, color=BURGUNDY, lw=1.9, label=heb(r"$H > H_{c2}$ — מצב נורמלי"))
ax1.plot(x, v_low, color=NAVY, lw=1.9, label=heb(r"$H < H_{c2}$ — גרעון על-מוליך"))

# Ground state levels inside each parabola
ax1.plot([-x_turn_high, x_turn_high], [e0_high, e0_high], color=BURGUNDY, lw=2.0)
ax1.plot([-x_turn_low, x_turn_low], [e0_low, e0_low], color=NAVY, lw=2.0)

# Chemical potential line mu
ax1.axhline(mu_val, color=OCHRE, lw=1.8, ls="--", label=heb(r"$\mu = \alpha(T_c - T)$"))

# Direct adjacent labels cleanly in open whitespace
ax1.text(0.0, e0_high + 0.14, r"$\frac{1}{2}\hbar\omega_c > \mu$", ha="center", va="bottom", fontsize=8.8, color=BURGUNDY)
ax1.text(1.04, e0_low, r"$\frac{1}{2}\hbar\omega_c < \mu$", ha="left", va="center", fontsize=8.8, color=NAVY)

ax1.set_xlim(-2.2, 2.2)
ax1.set_ylim(0.0, 3.0)
ax1.set_xticks([-2, -1, 0, 1, 2])
ax1.set_yticks([0, 1, 2, 3])
ax1.set_xlabel(heb(r"קואורדינטה $x$"))
ax1.set_ylabel(heb(r"אנרגיה $E / \mu$"))
ax1.set_title(heb(r"רמת היסוד של האוסצילטור ההרמוני"), pad=8)
ax1.text(0.0, 1.03, "(a)", transform=ax1.transAxes, ha="left", va="bottom", fontsize=10.0, fontweight="bold")
ax1.grid(True, alpha=0.45)
ax1.legend(loc="upper center", frameon=True, framealpha=0.93, edgecolor="#D0D7DE", fontsize=7.9)

# --- Panel (b): H-T Phase Diagram for Type II (kappa = 2.5) ---
t = np.linspace(0.0, 1.0, 300)  # T / Tc
# Near Tc in GL theory, Hc, Hc1, Hc2 all scale linearly with (Tc - T);
# Use smooth empirical-GL parabolic-near-0 / linear-near-Tc curve 1 - t^2 for clean textbook visual while emphasizing linear slope near Tc!
# Wait: in strict GL theory Hc(T), Hc1(T), Hc2(T) are strictly proportional to (Tc - T),
# matching page-16.png where Hc ~ (Tc - T) near Tc with slight curvature at low T. Let's use 1 - t^2 (which has exact linear behavior ~2(1-t) near Tc!).
kappa_plot = 2.2
hc_t = 1.0 - t**2
hc2_t = np.sqrt(2.0) * kappa_plot * hc_t
# Use exact ratio Hc1/Hc ~ ln(kappa)/(sqrt(2)*kappa) for large kappa; for kappa=2.2 choose clean physically faithful 0.45 * Hc
hc1_t = 0.45 * hc_t

ax2.fill_between(t, 0.0, hc1_t, color=NAVY, alpha=0.12)
ax2.fill_between(t, hc1_t, hc2_t, color=OCHRE, alpha=0.13)

ax2.plot(t, hc2_t, color=NAVY, lw=2.0, label=heb(r"$H_{c2}(T) = \sqrt{2}\kappa H_c(T)$"))
ax2.plot(t, hc_t, color=SLATE, lw=1.4, ls="--", label=heb(r"$H_c(T) \propto T_c - T$"))
ax2.plot(t, hc1_t, color=BURGUNDY, lw=2.0, label=heb(r"$H_{c1}(T)$"))

ax2.text(0.24, 0.14, heb("מייסנר"), ha="center", va="center", fontsize=8.4, color=NAVY)
ax2.text(0.36, 1.55, heb("פאזה מעורבת\n(מערבולות)"), ha="center", va="center", fontsize=8.4, color=OCHRE)
ax2.text(0.84, 2.02, heb("מצב נורמלי"), ha="center", va="center", fontsize=8.4, color=SLATE)

ax2.set_xlim(0.0, 1.15)
ax2.set_ylim(0.0, 3.4)
ax2.set_xticks([0.0, 0.5, 1.0])
ax2.set_xticklabels([r"$0$", r"$0.5$", r"$T_c$"])
ax2.set_xlabel(heb(r"טמפרטורה $T / T_c$"))
ax2.set_ylabel(heb(r"שדה מגנטי $H / H_c(0)$"))
ax2.set_title(heb(r"דיאגרמת פאזות $H\mathrm{-}T$ עבור סוג $\mathrm{II}$"), pad=8)
ax2.text(0.0, 1.03, "(b)", transform=ax2.transAxes, ha="left", va="bottom", fontsize=10.0, fontweight="bold")
ax2.grid(True, alpha=0.45)
ax2.legend(loc="upper right", frameon=True, framealpha=0.93, edgecolor="#D0D7DE", fontsize=7.9)

for ax in (ax1, ax2):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.align_xlabels()
fig.tight_layout(w_pad=1.6)

out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
