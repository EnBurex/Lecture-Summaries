"""Figure 4: Stiff 2x2 linear system (lambda1=-100, lambda2=-0.1) & stability factor."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 2.95))

# --- Panel (a): Coupled 2x2 stiff system with eigenvalues -100 and -0.1 ---
lam1, lam2 = -100.0, -0.1
S = np.array([[1.0, 1.0], [1.0, -1.0]]) / np.sqrt(2.0)
C = S @ np.diag([lam1, lam2]) @ S.T
z0 = np.array([0.6, 0.8])
x0 = S @ z0

t_fine = np.linspace(0, 0.45, 500)
x1_exact = (z0[0] * np.exp(lam1 * t_fine) + z0[1] * np.exp(lam2 * t_fine)) / np.sqrt(2.0)

# Explicit Euler with h = 0.022 (|lam1 * h| = 2.2 > 2 -> unstable; stop after 9 steps once diverging)
h_exp = 0.022
n_exp = 9
t_exp = np.arange(n_exp + 1) * h_exp
x_exp = np.zeros((n_exp + 1, 2))
x_exp[0] = x0
for i in range(n_exp):
    x_exp[i + 1] = x_exp[i] + h_exp * (C @ x_exp[i])

# Implicit Euler with LARGE step h = 0.075 (|lam1 * h| = 7.5 >> 2 -> rock solid!)
h_imp = 0.075
n_imp = 6
t_imp = np.arange(n_imp + 1) * h_imp
x_imp = np.zeros((n_imp + 1, 2))
x_imp[0] = x0
B_inv = np.linalg.inv(np.eye(2) - h_imp * C)
for i in range(n_imp):
    x_imp[i + 1] = B_inv @ x_imp[i]

ax1.plot(t_fine, x1_exact, color=SLATE, ls="--", lw=1.6, label=heb("מדויק"))
ax1.plot(t_imp, x_imp[:, 0], "o-", color=NAVY, lw=1.5, ms=4.5,
         label=heb("אימפליסיטי $h=0.075$"))
ax1.plot(t_exp, x_exp[:, 0], "^-", color=BURGUNDY, lw=1.35, ms=4.0,
         label=heb("מפורש $h=0.022$"))

ax1.set_title("(a)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax1.set_title(heb("קשיחות: $\\lambda_1=-100,\\;\\lambda_2=-0.1$"), fontsize=9.8, pad=7)
ax1.set_xlabel(heb("זמן $t$"))
ax1.set_ylabel(heb("$x_1(t)$"))
ax1.set_xlim(-0.015, 0.46)
ax1.set_ylim(-0.65, 1.45)
ax1.grid(True, color=SLATE, alpha=0.2, ls=":")
ax1.legend(loc="lower right", frameon=True, framealpha=0.95, fontsize=8.1)

# --- Panel (b): Amplification factor |g(lambda h)| vs |lambda| h ---
mu = np.linspace(0, 3.0, 400)
g_exp = np.abs(1.0 - mu)
g_imp = 1.0 / (1.0 + mu)

ax2.axvspan(2.0, 3.0, color=BURGUNDY, alpha=0.11)
ax2.axvspan(1.0, 2.0, color=OCHRE, alpha=0.10)
ax2.axhline(1.0, color=SLATE, ls="--", lw=1.1)
ax2.axvline(1.0, color=OCHRE, ls=":", lw=1.0)
ax2.axvline(2.0, color=BURGUNDY, ls=":", lw=1.0)

ax2.plot(mu, g_exp, color=BURGUNDY, lw=1.8, label=heb("מפורש $|1+\\lambda h|$"))
ax2.plot(mu, g_imp, color=NAVY, lw=1.8, label=heb("אימפליסיטי $|1-\\lambda h|^{-1}$"))

ax2.text(1.5, 1.38, heb("היפוך\nסימן"), ha="center", va="center", fontsize=8.3, color=OCHRE)
ax2.text(2.55, 0.65, heb("התבדרות\n$|g|>1$"), ha="center", va="center", fontsize=8.3, color=BURGUNDY)

ax2.set_title("(b)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax2.set_title(heb("מקדם הגברה $|g(\\lambda h)|$ ל-$\\lambda<0$"), fontsize=9.8, pad=7)
ax2.set_xlabel(heb("$|\\lambda| h$"))
ax2.set_ylabel(heb("מקדם הגברה $|g|$"))
ax2.set_xlim(0.0, 3.0)
ax2.set_ylim(0.0, 2.15)
ax2.grid(True, color=SLATE, alpha=0.2, ls=":")
ax2.legend(loc="upper left", frameon=True, framealpha=0.95, fontsize=8.1)

fig.align_xlabels()
plt.tight_layout(w_pad=2.0)
plt.savefig(Path(__file__).resolve().with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.1)
plt.close()
