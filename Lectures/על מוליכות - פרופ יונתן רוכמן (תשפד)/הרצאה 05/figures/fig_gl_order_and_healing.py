"""Two-panel GL figure: (a) T-dependence of |psi_0| and diverging xi(T), lambda(T); (b) healing f(x) vs B(x) for Type I vs Type II."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.05))

# --- Panel (a): Temperature dependence near T_c ---
t_sc = np.linspace(0.0, 1.0, 400)
t_norm = np.linspace(1.0, 1.28, 60)
psi_norm = np.sqrt(np.maximum(1.0 - t_sc, 0.0))

t_div = np.linspace(0.0, 0.925, 350)
len_div = 1.0 / np.sqrt(1.0 - t_div)

ax1.plot(t_sc, psi_norm, color=NAVY, linewidth=2.2,
         label=heb(r"$|\psi_0(T)| / |\psi_0(0)| \propto \sqrt{T_c - T}$"))
ax1.plot(t_norm, np.zeros_like(t_norm), color=NAVY, linewidth=2.2)
ax1.plot(t_div, len_div, color=BURGUNDY, linewidth=2.0, linestyle="--",
         label=heb(r"$\xi(T)/\xi_0,\; \lambda(T)/\lambda_0 \propto (T_c - T)^{-1/2}$"))

ax1.axvline(1.0, color=SLATE, linestyle=":", linewidth=1.1)
ax1.scatter([1.0], [0.0], color=NAVY, s=32, zorder=5)
ax1.text(1.03, 0.14, r"$T_c$", fontsize=10.0, color=NAVY, ha="left", va="bottom")

ax1.set_xlim(0.0, 1.25)
ax1.set_ylim(0.0, 3.85)
ax1.set_xticks([0.0, 0.5, 1.0])
ax1.set_xticklabels(["$0$", "$0.5$", "$1$"])
ax1.set_xlabel(heb(r"טמפרטורה מנורמלת $T / T_c$"))
ax1.set_ylabel(heb(r"יחס מנורמל"))
ax1.set_title(heb(r"(a) פרמטר הסדר והתבדרות $\xi, \lambda$"), fontsize=10.0)
ax1.grid(True, linestyle=":", alpha=0.35, color=SLATE)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.94, edgecolor="#D0D6DC", fontsize=7.8)

# --- Panel (b): Spatial healing f(x) vs magnetic decay B(x) ---
x = np.linspace(0.0, 5.0, 400)
f_heal = np.tanh(x / np.sqrt(2.0))
B_type1 = np.exp(-x / 0.35)   # kappa = 0.35 < 1/sqrt(2)
B_type2 = np.exp(-x / 2.6)    # kappa = 2.6 > 1/sqrt(2)

ax2.plot(x, f_heal, color=NAVY, linewidth=2.3,
         label=heb(r"ריפוי $f(x) = \tanh(x / (\sqrt{2}\xi))$"))
ax2.plot(x, B_type1, color=OCHRE, linewidth=2.0, linestyle="--",
         label=heb(r"$B/B_0$ בסוג $\mathrm{I}$, $\kappa < 1/\sqrt{2}$"))
ax2.plot(x, B_type2, color=BURGUNDY, linewidth=2.0, linestyle="-.",
         label=heb(r"$B/B_0$ בסוג $\mathrm{II}$, $\kappa > 1/\sqrt{2}$"))

ax2.axhline(1.0, color=SLATE, linestyle=":", linewidth=0.9)
ax2.set_xlim(0.0, 5.0)
ax2.set_ylim(0.0, 1.15)
ax2.set_xticks([0, 1, 2, 3, 4, 5])
ax2.set_xlabel(heb(r"מרחק מהשפה $x / \xi$"))
ax2.set_ylabel(heb(r"פרופיל מנורמל"))
ax2.set_title(heb(r"(b) תחרות הסקאלות $\lambda$ מול $\xi$"), fontsize=10.0)
ax2.grid(True, linestyle=":", alpha=0.35, color=SLATE)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.legend(loc="center right", bbox_to_anchor=(0.99, 0.50), frameon=True, facecolor="white",
           framealpha=0.94, edgecolor="#D0D6DC", fontsize=7.8)

fig.align_xlabels()
fig.tight_layout(w_pad=1.5)
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print(f"Saved {out_path}")
