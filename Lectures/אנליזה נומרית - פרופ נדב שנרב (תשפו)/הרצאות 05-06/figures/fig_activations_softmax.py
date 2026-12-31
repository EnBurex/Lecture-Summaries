"""Figure 4: Activation functions (Sigmoid, tanh, ReLU) and Softmax temperature scaling."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.65)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.65))
fig.subplots_adjust(wspace=0.30)

# --- Panel (a): Activation functions ---
a = np.linspace(-4.0, 4.0, 500)
sig_a = 1.0 / (1.0 + np.exp(-a))
tanh_a = np.tanh(a)
relu_a = np.maximum(0.0, a)

ax1.axhline(0.0, color=SLATE, linewidth=0.7, alpha=0.6)
ax1.axvline(0.0, color=SLATE, linewidth=0.7, alpha=0.6)
ax1.axhline(1.0, color=NAVY, linewidth=0.75, linestyle=":", alpha=0.6)

ax1.plot(a, sig_a, color=NAVY, linewidth=1.9, label=heb(r"$\sigma(a) = (1+e^{-a})^{-1}$"))
ax1.plot(a, tanh_a, color=OCHRE, linewidth=1.6, linestyle="--", label=heb(r"$\tanh(a)$"))
ax1.plot(a, relu_a, color=BURGUNDY, linewidth=1.9, label=heb(r"$\mathrm{ReLU}(a) = \max(0,a)$"))

ax1.set_xlim(-4.0, 4.0)
ax1.set_ylim(-1.25, 3.6)
ax1.set_xlabel(heb(r"קלט $a$"))
ax1.set_ylabel(heb(r"פלט $h(a)$"))
ax1.set_title(heb("(a) פונקציות אקטיבציה לא-ליניאריות"))
ax1.grid(True)
ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.9)

# --- Panel (b): Softmax probabilities vs temperature T for B = (0.3, 0.5, 0.1) ---
B = np.array([0.3, 0.5, 0.1])
T_grid = np.logspace(-1.5, 0.9, 400)  # ~0.032 to 7.9
logits = B[None, :] / T_grid[:, None]
logits -= logits.max(axis=1, keepdims=True)
P = np.exp(logits)
P /= P.sum(axis=1, keepdims=True)

ax2.plot(T_grid, P[:, 1], color=BURGUNDY, linewidth=2.0, label=heb(r"$P_2$ ($B_2=0.5$)"))
ax2.plot(T_grid, P[:, 0], color=NAVY, linewidth=1.7, label=heb(r"$P_1$ ($B_1=0.3$)"))
ax2.plot(T_grid, P[:, 2], color=OCHRE, linewidth=1.7, linestyle="-.", label=heb(r"$P_3$ ($B_3=0.1$)"))

ax2.axvline(1.0, color=SLATE, linestyle="--", linewidth=1.1)
ax2.axhline(1.0 / 3.0, color=SLATE, linestyle=":", linewidth=1.0)

ax2.annotate(
    heb(r"$T=1$"),
    xy=(1.0, 0.86), xytext=(1.55, 0.86),
    fontsize=8.5, color=SLATE,
    arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.9, shrinkA=2, shrinkB=5),
)
ax2.text(3.3, 0.365, r"$1/3$", fontsize=8.3, color=SLATE)

ax2.set_xscale("log")
ax2.set_xlim(0.032, 8.0)
ax2.set_ylim(-0.03, 1.05)
ax2.set_xlabel(heb(r"טמפרטורה $T$ (סקאלה לוגריתמית)"))
ax2.set_ylabel(heb(r"הסתברות $P_i(T)$"))
ax2.set_title(heb(r"(b) התפלגות $\mathrm{Softmax}$ כפונקציה של $T$"))
ax2.grid(True, which="major")
ax2.legend(loc="center left", bbox_to_anchor=(0.01, 0.62), frameon=True, framealpha=0.92, fontsize=7.8)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
