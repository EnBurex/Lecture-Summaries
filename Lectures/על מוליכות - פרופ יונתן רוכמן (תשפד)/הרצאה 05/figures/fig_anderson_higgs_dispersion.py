"""Dispersion of Anderson-Higgs gapped gauge modes vs gapless neutral superfluid and vacuum photon."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, ax = plt.subplots(figsize=(6.0, 3.35))

# Dimensionless units: omega_p = 1, c = 1, c_s = 0.35 (exaggerated gently for visual clarity, c_s < c)
omega_p = 1.0
c = 1.0
c_s = 0.35
q = np.linspace(0.0, 2.4, 400)

omega_photon = c * q
omega_goldstone = c_s * q
omega_trans = np.sqrt(omega_p**2 + (c * q) ** 2)
omega_long = np.sqrt(omega_p**2 + (c_s * q) ** 2)

# Reference gapless lines (dashed)
ax.plot(q, omega_photon, linestyle="--", color=SLATE, linewidth=1.3,
        label=heb(r"פוטון בריק ($\omega = c q$)"))
ax.plot(q, omega_goldstone, linestyle=":", color=OCHRE, linewidth=1.8,
        label=heb(r"אופן גולדסטון בעל-נוזל נייטרלי ($\omega = c_s q$)"))

# Gapped Anderson-Higgs modes (solid)
ax.plot(q, omega_trans, color=NAVY, linewidth=2.2,
        label=heb(r"שני אופנים רוחביים ($\omega_q^\perp = \sqrt{\omega_p^2 + c^2 q^2}$)"))
ax.plot(q, omega_long, color=BURGUNDY, linewidth=2.2,
        label=heb(r"אופן אורכי יחיד ($\omega_q^\parallel = \sqrt{\omega_p^2 + c_s^2 q^2}$)"))

# Shaded mass gap region below omega_p
ax.axhspan(0.0, omega_p, color=OCHRE, alpha=0.10, zorder=0)
ax.axhline(omega_p, color=SLATE, linestyle="-.", linewidth=0.9, alpha=0.7)

# Mark plasma gap at q = 0
ax.scatter([0.0], [omega_p], color=BURGUNDY, s=42, zorder=5)
ax.annotate(
    heb(r"פער פלזמה $\omega_p$"),
    xy=(0.03, omega_p),
    xytext=(0.14, 0.72),
    fontsize=9.8,
    color=BURGUNDY,
    ha="left",
    va="center",
    bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.85),
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.1, shrinkA=2, shrinkB=6),
)

ax.text(
    1.62, 0.24,
    heb(r"תחום חסום ללא אופנים חסרי-פער"),
    fontsize=9.5,
    color=OCHRE,
    ha="center",
    va="center",
    bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.78),
)

ax.set_xlim(0.0, 2.4)
ax.set_ylim(0.0, 2.75)
ax.set_xticks([0.0, 0.5, 1.0, 1.5, 2.0])
ax.set_yticks([0.0, 1.0, 2.0])
ax.set_yticklabels(["$0$", r"$\omega_p$", r"$2\omega_p$"])
ax.set_xlabel(heb(r"וקטור גל חסר ממדים $c q / \omega_p$"))
ax.set_ylabel(heb(r"תדירות $\omega$"))
ax.set_title(heb(r"ספקטרום האופנים במנגנון אנדרסון–היגס ($c_s < c$)"))
ax.grid(True, linestyle=":", alpha=0.35, color=SLATE)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92, edgecolor="#D0D6DC", fontsize=8.8)

fig.tight_layout()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path}")
