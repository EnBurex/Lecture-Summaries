#!/usr/bin/env python3
"""Bogoliubov coherence factors u_k^2, v_k^2 and 3D quantum depletion momentum weight."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.85))

# Dimensionless momentum x = k / sqrt(2 m rho_0 V_0)
x = np.linspace(0.06, 3.0, 600)
xi_tilde = x**2 + 1.0
E_tilde = x * np.sqrt(x**2 + 2.0)

u2 = 0.5 * (xi_tilde / E_tilde + 1.0)
v2 = 0.5 * (xi_tilde / E_tilde - 1.0)

# ------------------------------------------------------------------
# Panel (a): Coherence factors u_k^2 and v_k^2
# ------------------------------------------------------------------
ax1.plot(x, u2, color=NAVY, lw=2.0, label=r"$u_k^2$")
ax1.plot(x, v2, color=BURGUNDY, lw=2.0, label=r"$v_k^2 = \langle a_k^\dagger a_k\rangle_{T=0}$")
ax1.axhline(1.0, color=SLATE, lw=0.95, ls="--")

ax1.annotate(
    heb(r"גבול חלקיק חופשי ($u_k^2 \to 1$)"),
    xy=(2.15, 1.0),
    xytext=(1.75, 2.55),
    ha="center",
    fontsize=8.5,
    color=SLATE,
    arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=0.9, shrinkB=6),
)

ax1.set_xlim(0.0, 3.0)
ax1.set_ylim(0.0, 4.2)
ax1.set_xlabel(heb(r"תנע חסר ממד $x = k / \sqrt{2m\rho_0 V_0}$"))
ax1.set_ylabel(heb(r"מקדמי בוגוליובוב"))
ax1.set_title(heb(r"(א) מקדמי הקוהרנטיות $u_k^2$ ו-$v_k^2$"), fontsize=10.0, pad=6)
ax1.legend(loc="upper right", frameon=True, framealpha=0.92, edgecolor="#D0D7DE", fontsize=8.5)
ax1.grid(True, color="#E2E8F0", lw=0.6)

# ------------------------------------------------------------------
# Panel (b): 3D quantum depletion integrand x^2 v_k^2
# ------------------------------------------------------------------
x_full = np.linspace(0.0, 3.5, 600)
x_safe = np.maximum(x_full, 1e-6)
v2_full = 0.5 * ((x_safe**2 + 1.0) / (x_safe * np.sqrt(x_safe**2 + 2.0)) - 1.0)
weight_3d = x_full**2 * v2_full
weight_3d[0] = 0.0

ax2.plot(x_full, weight_3d, color=OCHRE, lw=2.1, label=r"$x^2 v_k^2$")
ax2.fill_between(x_full, 0.0, weight_3d, color=OCHRE, alpha=0.16)

idx_peak = np.argmax(weight_3d)
ax2.plot(x_full[idx_peak], weight_3d[idx_peak], "o", color=BURGUNDY, ms=4.2, zorder=5)
ax2.annotate(
    heb(r"עיקר הדלדול ב-$k \sim \sqrt{2m\rho_0 V_0}$"),
    xy=(x_full[idx_peak], weight_3d[idx_peak]),
    xytext=(2.18, 0.130),
    ha="center",
    fontsize=8.4,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=0.95, shrinkB=6),
)

ax2.set_xlim(0.0, 3.5)
ax2.set_ylim(0.0, 0.215)
ax2.set_xlabel(heb(r"תנע חסר ממד $x = k / \sqrt{2m\rho_0 V_0}$"))
ax2.set_ylabel(heb(r"משקל דלדול תלת-ממדי $x^2 v_k^2$"))
ax2.set_title(heb(r"(ב) התפלגות הדלדול הקוונטי ($T=0$)"), fontsize=10.0, pad=6)
ax2.legend(loc="upper right", frameon=True, framealpha=0.92, edgecolor="#D0D7DE", fontsize=8.5)
ax2.grid(True, color="#E2E8F0", lw=0.6)

fig.tight_layout(w_pad=1.5)
fig.align_xlabels()

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out_path}")
