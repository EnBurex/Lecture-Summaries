#!/usr/bin/env python3
"""Figure: Forward vs symmetric numerical differentiation error for sin(x) at x = 0.5."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

x0 = 0.5
exact = np.cos(x0)
f_val = abs(np.sin(x0))
f2_val = abs(-np.sin(x0))
f3_val = abs(-np.cos(x0))
eps_m = np.finfo(np.float64).eps  # 2^-52 ≈ 2.22e-16

# Log-spaced step sizes from 10^-16 to 10^0
h = np.logspace(-16, 0, 180)
fwd_est = (np.sin(x0 + h) - np.sin(x0)) / h
sym_est = (np.sin(x0 + h) - np.sin(x0 - h)) / (2.0 * h)

err_fwd = np.abs(fwd_est - exact)
err_sym = np.abs(sym_est - exact)

# Theoretical error envelopes
h_smooth = np.logspace(-16, 0, 500)
env_fwd = eps_m * f_val / h_smooth + 0.5 * h_smooth * f2_val
env_sym = eps_m * f_val / h_smooth + (1.0 / 6.0) * (h_smooth ** 2) * f3_val

h_opt_fwd = np.sqrt(2.0 * eps_m * f_val / f2_val)
h_opt_sym = (3.0 * eps_m * f_val / f3_val) ** (1.0 / 3.0)
e_opt_fwd = eps_m * f_val / h_opt_fwd + 0.5 * h_opt_fwd * f2_val
e_opt_sym = eps_m * f_val / h_opt_sym + (1.0 / 6.0) * (h_opt_sym ** 2) * f3_val

fig, ax = plt.subplots(figsize=(6.1, 4.0))

# Mask exact zeros if any
m_fwd = err_fwd > 0
m_sym = err_sym > 0

ax.loglog(
    h[m_fwd], err_fwd[m_fwd],
    "o", color=NAVY, markersize=3.0, alpha=0.65,
    label=heb(r"נגזרת חד־צדדית (ניסוי נומרי)"),
    zorder=3,
)
ax.loglog(
    h[m_sym], err_sym[m_sym],
    "s", color=BURGUNDY, markersize=2.7, alpha=0.65,
    label=heb(r"נגזרת סימטרית (ניסוי נומרי)"),
    zorder=3,
)

ax.loglog(
    h_smooth, env_fwd,
    color=NAVY, lw=1.6,
    label=heb(r"מעטפת חד־צדדית $\epsilon_m |f|/h + \frac{1}{2}h|f''|$"),
    zorder=4,
)
ax.loglog(
    h_smooth, env_sym,
    color=BURGUNDY, lw=1.6, ls="--",
    label=heb(r"מעטפת סימטרית $\epsilon_m |f|/h + \frac{1}{6}h^2|f'''|$"),
    zorder=4,
)

# Optimal step markers
ax.axvline(h_opt_fwd, color=NAVY, ls=":", lw=1.0, alpha=0.7, zorder=1)
ax.axvline(h_opt_sym, color=BURGUNDY, ls=":", lw=1.0, alpha=0.7, zorder=1)
ax.plot([h_opt_fwd], [e_opt_fwd], "o", color=OCHRE, markersize=6.0, markeredgecolor="black", markeredgewidth=0.6, zorder=5)
ax.plot([h_opt_sym], [e_opt_sym], "s", color=OCHRE, markersize=5.8, markeredgecolor="black", markeredgewidth=0.6, zorder=5)

# Short, clear annotations pointing through open whitespace (stopped clear of markers/lines)
ax.annotate(
    r"$h_{\mathrm{opt}} \sim \sqrt{\epsilon_m}$",
    xy=(h_opt_fwd, e_opt_fwd),
    xytext=(1.8e-7, 6e-6),
    ha="center",
    va="bottom",
    fontsize=9.5,
    color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1, shrinkA=3, shrinkB=8),
)
ax.annotate(
    r"$h_{\mathrm{opt}} \sim \epsilon_m^{1/3}$",
    xy=(h_opt_sym, e_opt_sym),
    xytext=(1.2e-4, 3e-13),
    ha="center",
    va="top",
    fontsize=9.5,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.1, shrinkA=3, shrinkB=8),
)

ax.set_xlim(1e-16, 1.2)
ax.set_ylim(1e-15, 5e0)
ax.set_xlabel(heb(r"גודל הצעד $h$"))
ax.set_ylabel(heb(r"שגיאה מוחלטת $\Delta(h) = |f'_{\mathrm{num}} - \cos(0.5)|$"))
ax.set_title(heb(r"שגיאת גזירה נומרית של $f(x)=\sin x$ בנקודה $x=0.5$ (דיוק כפול)"))
ax.grid(True, which="major", color="#D8DDE2", lw=0.6)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(loc="lower left", frameon=True, facecolor="white", edgecolor="#D0D7DE", fontsize=8.6)

# Compute exact rendered screen angles on the log-log axes so slope labels match the curves precisely
fig.canvas.draw()


def _loglog_angle(slope: float) -> float:
    p0, p1 = ax.transData.transform([(1e-6, 1e-6), (1e-5, 1e-6 * (10.0 ** slope))])
    return float(np.degrees(np.arctan2(p1[1] - p0[1], p1[0] - p0[0])))


# Slope labels (neutral slate for shared left roundoff branch; navy/burgundy for right truncation branches)
ax.text(
    4e-13, 3e-3, heb(r"עיגול $O(\epsilon_m / h)$"),
    fontsize=8.8, color=SLATE, rotation=_loglog_angle(-1.0), rotation_mode="anchor",
)
ax.text(
    1.2e-3, 1.2e-2, heb(r"קטימה $O(h)$"),
    fontsize=8.8, color=NAVY, rotation=_loglog_angle(1.0), rotation_mode="anchor",
)
ax.text(
    2.5e-3, 6e-9, heb(r"קטימה $O(h^2)$"),
    fontsize=8.8, color=BURGUNDY, rotation=_loglog_angle(2.0), rotation_mode="anchor",
)

out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_pdf}")
