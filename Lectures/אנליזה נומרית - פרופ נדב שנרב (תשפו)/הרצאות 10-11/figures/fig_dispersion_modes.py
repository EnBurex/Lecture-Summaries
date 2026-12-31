#!/usr/bin/env python3
"""Figure 1: Wave propagation, diffusion smearing, dispersion, and negative-diffusion blowup."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=9.8, fig_width=6.4, fig_height=2.95)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.95))
fig.subplots_adjust(wspace=0.32)

# --- Panel (a): Spatial profile evolution via exact FFT spectral propagation ---
N = 512
L = 12.0
x = np.linspace(0.0, L, N, endpoint=False)
k = 2.0 * np.pi * np.fft.fftfreq(N, d=L / N)

# Initial sharp asymmetric-ish pulse (Gaussian + narrow high-k bump) centered at x=3.5
y0 = np.exp(-((x - 3.5) / 0.55) ** 2) + 0.35 * np.exp(-((x - 4.1) / 0.16) ** 2)
y0_hat = np.fft.fft(y0)

t_eval = 2.2
v = 1.6
D = 0.12
alpha = 0.018

# 1. Rigid wave: omega = v*k
y_wave = np.real(np.fft.ifft(y0_hat * np.exp(-1j * v * k * t_eval)))
# 2. Diffusion (shifted at same center for direct shape comparison, or centered at x=3.5):
# Show diffusion at x=3.5 (no drift) to distinguish from moving wave, or shift? Better:
# plot initial pulse at x=3.5 (dashed slate), rigid wave shifted to x=7.02 (navy),
# diffusion smeared at x=3.5 (ochre), dispersive wave shifted to ~7.0 (burgundy).
y_diff = np.real(np.fft.ifft(y0_hat * np.exp(-D * (k ** 2) * t_eval)))
y_disp = np.real(np.fft.ifft(y0_hat * np.exp(-1j * (v * k + alpha * (k ** 3)) * t_eval)))

ax1.plot(x, y0, color=SLATE, linestyle="--", linewidth=1.3, label=heb("פרופיל התחלתי ($t=0$)"))
ax1.plot(x, y_diff, color=OCHRE, linewidth=1.8, label=heb("דיפוזיה ($D>0$)"))
ax1.plot(x, y_wave, color=NAVY, linewidth=1.8, label=heb("גל לא-דיספרסיבי ($\\omega=vk$)"))
ax1.plot(x, y_disp, color=BURGUNDY, linewidth=1.6, label=heb("גל דיספרסיבי ($\\omega=vk+\\alpha k^3$)"))

ax1.set_xlim(1.0, 10.8)
ax1.set_ylim(-0.35, 1.72)
ax1.axhline(0.0, color=SLATE, linewidth=0.6, alpha=0.5)
ax1.set_xlabel(heb("מיקום $x$"))
ax1.set_ylabel(heb("ערך הפונקציה $y(x,t)$"))
ax1.set_title(heb("(a) התפתחות פרופיל במרחב"), pad=6)
ax1.grid(True)
ax1.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.95, fontsize=7.6, handlelength=1.6)

# --- Panel (b): Mode amplitude |exp(-i*omega*t)| vs k ---
k_arr = np.linspace(0.0, 3.0, 400)
Dt = 0.25  # D * t

amp_wave = np.ones_like(k_arr)
amp_diff_pos = np.exp(-Dt * k_arr ** 2)
amp_diff_neg = np.exp(+Dt * k_arr ** 2)

ax2.plot(k_arr, amp_wave, color=NAVY, linewidth=1.8, label=heb("גל / דיספרסיה ($|e^{-i\\omega t}|=1$)"))
ax2.plot(k_arr, amp_diff_pos, color=OCHRE, linewidth=1.9, label=heb("דיפוזיה חיובית ($e^{-Dk^2 t}$)"))
ax2.plot(k_arr, amp_diff_neg, color=BURGUNDY, linewidth=1.9, label=heb("דיפוזיה שלילית ($e^{+|D|k^2 t}$)"))

ax2.set_xlim(0.0, 3.0)
ax2.set_ylim(0.0, 4.2)
ax2.set_xlabel(heb("מספר גל $k$"))
ax2.set_ylabel(heb("פקטור משרעת $|e^{-i\\omega t}|$"))
ax2.set_title(heb("(b) תלות המשרעת במספר הגל $k$"), pad=6)
ax2.grid(True)
ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.0, handlelength=1.6)

# Concise text label on blowup (no arrow)
ax2.text(
    0.92, 2.30,
    heb("התבדרות אקספוננציאלית\nב-$k$ גדול"),
    fontsize=8.2,
    color=BURGUNDY,
    ha="center",
    va="center",
)

fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path}")
