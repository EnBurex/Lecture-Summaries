"""Figure 5: Harmonic oscillator phase space and energy conservation — Euler vs Implicit vs Verlet."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

h = 0.1
n_periods_phase = 3
n_steps_phase = int(round(n_periods_phase * 2.0 * np.pi / h))

n_periods_en = 5
n_steps_en = int(round(n_periods_en * 2.0 * np.pi / h))

def integrate_all(n_steps, h):
    xe, ve = np.zeros(n_steps + 1), np.zeros(n_steps + 1)
    xe[0], ve[0] = 1.0, 0.0
    xi, vi = np.zeros(n_steps + 1), np.zeros(n_steps + 1)
    xi[0], vi[0] = 1.0, 0.0
    xv, vv_sync = np.zeros(n_steps + 1), np.zeros(n_steps + 1)
    xv[0], vv_sync[0] = 1.0, 0.0
    v_half = 0.0 - 0.5 * h * xv[0]

    denom = 1.0 + h * h
    for k in range(n_steps):
        xe[k + 1] = xe[k] + h * ve[k]
        ve[k + 1] = ve[k] - h * xe[k]
        xi[k + 1] = (xi[k] + h * vi[k]) / denom
        vi[k + 1] = (-h * xi[k] + vi[k]) / denom
        xv[k + 1] = xv[k] + h * v_half
        v_next_half = v_half - h * xv[k + 1]
        vv_sync[k + 1] = 0.5 * (v_half + v_next_half)
        v_half = v_next_half

    return (xe, ve), (xi, vi), (xv, vv_sync)

(xe, ve), (xi, vi), (xv, vv) = integrate_all(n_steps_en, h)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.25))

# --- Panel (a): Phase space (x, v) over 3 periods ---
theta = np.linspace(0, 2 * np.pi, 300)
l_ex, = ax1.plot(np.cos(theta), np.sin(theta), "--", color=SLATE, lw=1.4, label=heb("מדויק"))
l_ee, = ax1.plot(xe[:n_steps_phase + 1], ve[:n_steps_phase + 1], color=BURGUNDY, lw=1.25,
                 label=heb("אוילר מפורש"))
l_ie, = ax1.plot(xi[:n_steps_phase + 1], vi[:n_steps_phase + 1], color=OCHRE, lw=1.25,
                 label=heb("אוילר אימפליסיטי"))
l_vl, = ax1.plot(xv[:n_steps_phase + 1], vv[:n_steps_phase + 1], color=NAVY, lw=1.7,
                 label=heb("ורלה $\\mathrm{Verlet}$"))
ax1.plot(1.0, 0.0, "ko", ms=4.0, zorder=5)

ax1.set_aspect("equal")
ax1.set_title("(a)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax1.set_title(heb("מרחב הפאזה $(x,v)$"), fontsize=10.2, pad=7)
ax1.set_xlabel(heb("מיקום $x$"))
ax1.set_ylabel(heb("מהירות $v$"))
ax1.set_xlim(-2.75, 2.75)
ax1.set_ylim(-2.75, 2.75)
ax1.grid(True, color=SLATE, alpha=0.2, ls=":")

# --- Panel (b): Relative energy E(t)/E(0) over 5 periods (log scale) ---
periods = np.arange(n_steps_en + 1) * h / (2.0 * np.pi)
Ee = xe**2 + ve**2
Ei = xi**2 + vi**2
Ev = xv**2 + vv**2

ax2.axhline(1.0, color=SLATE, ls="--", lw=1.3)
ax2.semilogy(periods, Ee, color=BURGUNDY, lw=1.6)
ax2.semilogy(periods, Ev, color=NAVY, lw=1.8)
ax2.semilogy(periods, Ei, color=OCHRE, lw=1.6)

ax2.set_title("(b)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax2.set_title(heb("אנרגיה יחסית $E(t)/E(0)$"), fontsize=10.2, pad=7)
ax2.set_xlabel(heb("מספר מחזורים $t/(2\\pi)$"))
ax2.set_ylabel(heb("$E(t)/E(0)$"))
ax2.set_xlim(0, n_periods_en)
ax2.set_ylim(0.025, 40.0)
ax2.grid(True, which="major", color=SLATE, alpha=0.22, ls=":")

fig.legend(handles=[l_ex, l_ee, l_ie, l_vl], loc="lower center", ncol=4,
           frameon=True, framealpha=0.95, fontsize=8.4, bbox_to_anchor=(0.52, -0.02))
fig.align_xlabels()
plt.tight_layout(rect=[0, 0.08, 1, 1], w_pad=1.8)
plt.savefig(Path(__file__).resolve().with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.1)
plt.close()
