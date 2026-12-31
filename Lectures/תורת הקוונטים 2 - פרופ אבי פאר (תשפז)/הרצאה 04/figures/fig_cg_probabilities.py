from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 3.05), gridspec_kw={"width_ratios": [1.18, 1.0]})

# ------------------------------------------------------------------
# Panel (a): 1 x 1, M = 0 block (3 coupled states J = 2, 1, 0)
# ------------------------------------------------------------------
states_a = [r"$|2,0\rangle$", r"$|1,0\rangle$", r"$|0,0\rangle$"]
# Squared CG coefficients for basis (m1, m2) = (1,-1), (0,0), (-1,1)
p_1m1 = np.array([1 / 6, 1 / 2, 1 / 3])
p_00  = np.array([2 / 3, 0.0,   1 / 3])
p_m11 = np.array([1 / 6, 1 / 2, 1 / 3])

x1 = np.arange(len(states_a))
w = 0.25

b1 = ax1.bar(x1 - w, p_1m1, width=w, color=NAVY, label=r"$|1,-1\rangle$")
b2 = ax1.bar(x1,     p_00,  width=w, color=OCHRE, label=r"$|0,0\rangle$")
b3 = ax1.bar(x1 + w, p_m11, width=w, color=BURGUNDY, label=r"$|-1,1\rangle$")

labels_a = [
    [r"$\frac{1}{6}$", r"$\frac{1}{2}$", r"$\frac{1}{3}$"],
    [r"$\frac{2}{3}$", r"$0$",           r"$\frac{1}{3}$"],
    [r"$\frac{1}{6}$", r"$\frac{1}{2}$", r"$\frac{1}{3}$"],
]
for bars, lbls in zip((b1, b2, b3), labels_a):
    for bar, lbl in zip(bars, lbls):
        h = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.025,
            lbl,
            ha="center",
            va="bottom",
            fontsize=8.5,
            color="#222222",
        )

ax1.set_xticks(x1)
ax1.set_xticklabels(states_a)
ax1.set_ylim(0, 0.96)
ax1.set_yticks([0, 0.25, 0.5, 0.75])
ax1.set_ylabel(heb(r"הסתברות $|\langle m_1, m_2 | J, M \rangle|^2$"))
ax1.set_xlabel(heb(r"מצב מצומד $|J, M\rangle$"))
ax1.set_title(heb(r"בלוק $M=0$ בחיבור $1 \otimes 1$"), fontsize=10.0, pad=10)
ax1.grid(axis="y", linestyle="--", alpha=0.35, color=SLATE)
ax1.set_axisbelow(True)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.legend(
    loc="upper center",
    frameon=True,
    facecolor="white",
    edgecolor="#CCCCCC",
    fontsize=8.2,
    ncol=3,
    columnspacing=0.9,
    handlelength=1.2,
)

# ------------------------------------------------------------------
# Panel (b): 1 x 1/2, M = +1/2 block (2 coupled states J = 3/2, 1/2)
# ------------------------------------------------------------------
states_b = [r"$|\frac{3}{2}, \frac{1}{2}\rangle$", r"$|\frac{1}{2}, \frac{1}{2}\rangle$"]
p_b1 = np.array([1 / 3, 2 / 3])  # |1, -1/2>
p_b2 = np.array([2 / 3, 1 / 3])  # |0, +1/2>

x2 = np.arange(len(states_b))
w2 = 0.28

c1 = ax2.bar(x2 - w2 / 2, p_b1, width=w2, color=NAVY, label=r"$|1,-\frac{1}{2}\rangle$")
c2 = ax2.bar(x2 + w2 / 2, p_b2, width=w2, color=OCHRE, label=r"$|0,+\frac{1}{2}\rangle$")

labels_b = [
    [r"$\frac{1}{3}$", r"$\frac{2}{3}$"],
    [r"$\frac{2}{3}$", r"$\frac{1}{3}$"],
]
for bars, lbls in zip((c1, c2), labels_b):
    for bar, lbl in zip(bars, lbls):
        h = bar.get_height()
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.025,
            lbl,
            ha="center",
            va="bottom",
            fontsize=8.5,
            color="#222222",
        )

ax2.set_xticks(x2)
ax2.set_xticklabels(states_b)
ax2.set_ylim(0, 0.96)
ax2.set_yticks([0, 0.25, 0.5, 0.75])
ax2.set_yticklabels([])
ax2.set_xlabel(heb(r"מצב מצומד $|J, M\rangle$"))
ax2.set_title(heb(r"בלוק $M=1/2$ בחיבור $1 \otimes 1/2$"), fontsize=10.0, pad=10)
ax2.grid(axis="y", linestyle="--", alpha=0.35, color=SLATE)
ax2.set_axisbelow(True)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.legend(
    loc="upper center",
    frameon=True,
    facecolor="white",
    edgecolor="#CCCCCC",
    fontsize=8.2,
    ncol=2,
    columnspacing=0.9,
    handlelength=1.2,
)

# Clean panel labels (a), (b) with generous clearance from titles
ax1.text(-0.04, 1.05, "(a)", transform=ax1.transAxes, fontsize=10, fontweight="bold", color=NAVY, va="bottom", ha="left")
ax2.text(-0.04, 1.05, "(b)", transform=ax2.transAxes, fontsize=10, fontweight="bold", color=NAVY, va="bottom", ha="left")

fig.align_xlabels()
fig.tight_layout(w_pad=1.8)
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.08)
print(f"Saved {out_pdf}")
