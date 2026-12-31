"""Figure 3: Explicit vs Implicit Euler stability on dy/dt = -cy for hc = 0.5, 1.5, 2.5."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.15))

ct_fine = np.linspace(0, 8.0, 300)
y_ex = np.exp(-ct_fine)

cases = [
    (0.5, NAVY, "o-", "$hc = 0.5$"),
    (1.5, OCHRE, "s-", "$hc = 1.5$"),
    (2.5, BURGUNDY, "^-", "$hc = 2.5$"),
]

# Panel (a): Explicit Euler (1 - hc)^n
ax1.axhline(0, color=SLATE, lw=0.8, alpha=0.6)
l_ex, = ax1.plot(ct_fine, y_ex, "--", color=SLATE, lw=1.5, label=heb("מדויק $e^{-ct}$"))
handles = [l_ex]
for hc, col, fmt, lbl in cases:
    n_max = 16 if hc == 0.5 else (6 if hc == 1.5 else 3)
    ns = np.arange(0, n_max + 1)
    ct = ns * hc
    y_exp = (1.0 - hc) ** ns
    ln, = ax1.plot(ct, y_exp, fmt, color=col, lw=1.45, ms=4.2, label=lbl)
    handles.append(ln)

ax1.set_title("(a)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax1.set_title(heb("אוילר מפורש: $(1-hc)^n$"), fontsize=10.2, pad=7)
ax1.set_xlabel(heb("זמן חסר ממדים $ct$"))
ax1.set_ylabel(heb("$y(t)$"))
ax1.set_xlim(-0.2, 8.0)
ax1.set_ylim(-2.5, 2.5)
ax1.grid(True, color=SLATE, alpha=0.2, ls=":")

# Panel (b): Implicit Euler (1 + hc)^(-n)
ax2.axhline(0, color=SLATE, lw=0.8, alpha=0.6)
ax2.plot(ct_fine, y_ex, "--", color=SLATE, lw=1.5)
for hc, col, fmt, lbl in cases:
    n_max = int(np.floor(8.0 / hc))
    ns = np.arange(0, n_max + 1)
    ct = ns * hc
    y_imp = (1.0 + hc) ** (-ns)
    ax2.plot(ct, y_imp, fmt, color=col, lw=1.45, ms=4.2)

ax2.set_title("(b)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax2.set_title(heb("אוילר אימפליסיטי: $(1+hc)^{-n}$"), fontsize=10.2, pad=7)
ax2.set_xlabel(heb("זמן חסר ממדים $ct$"))
ax2.set_ylabel(heb("$y(t)$"))
ax2.set_xlim(-0.2, 8.0)
ax2.set_ylim(-0.08, 1.12)
ax2.grid(True, color=SLATE, alpha=0.2, ls=":")

fig.legend(handles=handles, loc="lower center", ncol=4, frameon=True,
           framealpha=0.95, fontsize=8.8, bbox_to_anchor=(0.52, -0.02))
fig.align_xlabels()
plt.tight_layout(rect=[0, 0.08, 1, 1], w_pad=2.0)
plt.savefig(Path(__file__).resolve().with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.1)
plt.close()
