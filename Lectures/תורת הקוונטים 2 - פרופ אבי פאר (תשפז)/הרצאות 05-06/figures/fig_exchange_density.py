from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

# Two non-interacting identical particles in a 1D infinite well [0, L]
# occupying phi_1(x) = sqrt(2) sin(pi x) and phi_2(x) = sqrt(2) sin(2 pi x) (L = 1)
N = 260
x = np.linspace(0.0, 1.0, N)
X1, X2 = np.meshgrid(x, x, indexing="ij")

phi1_1 = np.sqrt(2.0) * np.sin(np.pi * X1)
phi2_1 = np.sqrt(2.0) * np.sin(2.0 * np.pi * X1)
phi1_2 = np.sqrt(2.0) * np.sin(np.pi * X2)
phi2_2 = np.sqrt(2.0) * np.sin(2.0 * np.pi * X2)

Phi_sym = (phi1_1 * phi2_2 + phi1_2 * phi2_1) / np.sqrt(2.0)
Phi_anti = (phi1_1 * phi2_2 - phi1_2 * phi2_1) / np.sqrt(2.0)

P_sym = Phi_sym**2
P_anti = Phi_anti**2
vmax = max(P_sym.max(), P_anti.max())

cmap = LinearSegmentedColormap.from_list(
    "navy_seq", ["#FFFFFF", "#DCE6F2", "#7FA1C9", NAVY]
)

fig, axes = plt.subplots(1, 2, figsize=(6.5, 3.05), sharey=True)
fig.subplots_adjust(wspace=0.14, right=0.87)

panels = [
    (axes[0], P_sym, r"(a) " + heb(r"בוזונים — מצב סימטרי ($|\Phi_+|^2$)")),
    (axes[1], P_anti, r"(b) " + heb(r"פרמיונים — מצב אנטי-סימטרי ($|\Phi_-|^2$)")),
]

for ax, data, title in panels:
    im = ax.imshow(
        data.T,
        origin="lower",
        extent=[0.0, 1.0, 0.0, 1.0],
        cmap=cmap,
        vmin=0.0,
        vmax=vmax,
        aspect="equal",
        interpolation="bilinear",
    )
    ax.contour(
        X1, X2, data,
        levels=[1.0, 2.5, 4.5, 6.5],
        colors=[SLATE],
        linewidths=0.6,
        alpha=0.55,
    )
    ax.plot([0.0, 1.0], [0.0, 1.0], linestyle="--", color=BURGUNDY, linewidth=1.2)
    ax.set_title(title, fontsize=10.0, pad=7)
    ax.set_xlabel(r"$x_1 / L$")
    ax.set_xticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])

axes[0].set_ylabel(r"$x_2 / L$")

# Short high-contrast callouts pointing to diagonal behavior
axes[0].annotate(
    heb("התקבצות על $x_1 = x_2$"),
    xy=(0.28, 0.28),
    xytext=(0.58, 0.14),
    fontsize=8.8,
    color=BURGUNDY,
    ha="center",
    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.88),
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=4),
)

axes[1].annotate(
    heb("התאפסות פאולי ($x_1 = x_2$)"),
    xy=(0.50, 0.50),
    xytext=(0.54, 0.14),
    fontsize=8.8,
    color=BURGUNDY,
    ha="center",
    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.88),
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=5),
)

cbar_ax = fig.add_axes([0.89, 0.16, 0.022, 0.69])
cbar = fig.colorbar(im, cax=cbar_ax)
cbar.set_label(heb(r"צפיפות הסתברות $L^2|\Phi_\pm|^2$"), fontsize=9.5, labelpad=6)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
