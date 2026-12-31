#!/usr/bin/env python3
"""Figure 4: Numerical simulation of 1D advection dy/dt = c*dy/dx comparing Upwind, Lax-Friedrichs, and FTCS."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=9.8, fig_width=6.4, fig_height=3.05)

L = 10.0
Nx = 200
dx = L / Nx
x = np.linspace(0.0, L, Nx, endpoint=False)
c = 1.0

def initial_pulse(x_arr: np.ndarray) -> np.ndarray:
    return np.exp(-((x_arr - 7.0) / 0.55) ** 2)

def run_scheme(scheme: str, r: float, T_end: float) -> tuple[np.ndarray, float]:
    dt = r * dx / c
    n_steps = int(round(T_end / dt))
    T_actual = n_steps * dt
    y = initial_pulse(x).copy()
    for _ in range(n_steps):
        yp = np.roll(y, -1)  # y(x + dx)
        ym = np.roll(y, +1)  # y(x - dx)
        if scheme == "upwind":
            y = (1.0 - r) * y + r * yp
        elif scheme == "lf":
            y = 0.5 * (yp + ym) + 0.5 * r * (yp - ym)
        elif scheme == "ftcs":
            y = y + 0.5 * r * (yp - ym)
    return y, T_actual

# Panel (a): Stable schemes at T = 4.0 (pulse travels left from x=7 to x=3)
T_a = 4.0
y_exact_a = initial_pulse((x + c * T_a) % L)
y_up_05, _ = run_scheme("upwind", 0.5, T_a)
y_lf_05, _ = run_scheme("lf", 0.5, T_a)
y_lf_095, T_lf95 = run_scheme("lf", 0.95, T_a)
y_exact_95 = initial_pulse((x + c * T_lf95) % L)

# Panel (b): FTCS blowup at r=0.5 after T = 1.6 (64 steps) from a tiny 1e-3 grid-scale seed
T_b = 1.6
y_exact_b = initial_pulse((x + c * T_b) % L)
dt_b = 0.5 * dx / c
n_steps_b = int(round(T_b / dt_b))
y_ftcs_b = initial_pulse(x) + 1.0e-3 * np.sin(0.5 * np.pi * np.arange(Nx))  # tiny k*dx = pi/2 perturbation
for _ in range(n_steps_b):
    yp = np.roll(y_ftcs_b, -1)
    ym = np.roll(y_ftcs_b, +1)
    y_ftcs_b = y_ftcs_b + 0.5 * 0.5 * (yp - ym)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.05))
fig.subplots_adjust(wspace=0.30)

# Panel (a)
ax1.plot(x, y_exact_a, color="black", linestyle="--", linewidth=1.4, label=heb("פתרון מדויק"))
ax1.plot(x, y_lf_095, color=NAVY, linewidth=1.8, label=heb("לקס–פרידריכס ($r=0.95$)"))
ax1.plot(x, y_up_05, color=OCHRE, linewidth=1.7, label=heb("אוילר קדמי ($r=0.5$)"))
ax1.plot(x, y_lf_05, color=BURGUNDY, linewidth=1.7, linestyle="-.", label=heb("לקס–פרידריכס ($r=0.5$)"))

ax1.set_xlim(0.4, 6.8)
ax1.set_ylim(-0.08, 1.52)
ax1.set_xlabel(heb("מיקום $x$"))
ax1.set_ylabel(heb("ערך הפונקציה $y(x,t)$"))
ax1.set_title(heb("(a) דיפוזיה נומרית בסכמות יציבות ($t=4$)"), pad=6)
ax1.grid(True)
ax1.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.95, fontsize=7.6, handlelength=1.5)

# Panel (b)
ax2.plot(x, y_exact_b, color=NAVY, linestyle="--", linewidth=1.5, label=heb("פתרון מדויק ($t=1.6$)"))
ax2.plot(x, y_ftcs_b, color=BURGUNDY, linewidth=1.05, label=heb("FTCS ($r=0.5$)"))

ax2.set_xlim(2.5, 8.2)
ax2.set_ylim(-1.6, 2.55)
ax2.axhline(0.0, color=SLATE, linewidth=0.6, alpha=0.5)
ax2.set_xlabel(heb("מיקום $x$"))
ax2.set_ylabel(heb("ערך הפונקציה $y(x,t)$"))
ax2.set_title(heb("(b) התפוצצות תנודתית בסכמת FTCS"), pad=6)
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.95, fontsize=7.8, handlelength=1.5)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path} (max |y_ftcs| = {np.max(np.abs(y_ftcs_b)):.2f})")
