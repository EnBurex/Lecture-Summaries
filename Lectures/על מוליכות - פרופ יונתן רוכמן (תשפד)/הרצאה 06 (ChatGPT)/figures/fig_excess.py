"""Signed local excess on the same stationary walls as fig_interface."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import simpson

from fig_interface import wall
from mpl_hebrew import setup_hebrew_mpl, save_vector, NAVY, BURGUNDY, SLATE

setup_hebrew_mpl()
fig, axes = plt.subplots(1, 3, figsize=(6.35, 1.92), sharey=True, layout="constrained")
cases = [
    (.2, "0.2", (-10, 16), [-8, 0, 8, 16]),
    (1/np.sqrt(2), r"1/\sqrt{2}", (-5, 9), [-4, 0, 4, 8]),
    (4., "4", (-3, 9), [-2, 0, 4, 8]),
]
for ax, (k, name, bounds, ticks) in zip(axes, cases):
    x, f, b, integral, local = wall(k)
    positive = simpson(np.maximum(local, 0), x=x)
    negative = simpson(np.minimum(local, 0), x=x)
    assert np.isclose(positive + negative, integral, atol=1e-8)
    if np.isclose(k, 1/np.sqrt(2)):
        assert positive > .1 and abs(integral) < 1e-6
    label = "0" if abs(integral) < 1e-6 else f"{integral:.2f}"
    ax.set_title(rf"$\kappa={name},\quad I={label}$", fontsize=10.5)
    inside = (x >= bounds[0]) & (x <= bounds[1])
    x, local = x[inside], local[inside]
    ax.axhline(0, color=SLATE, lw=.8)
    for sign, color in [(1, NAVY), (-1, BURGUNDY)]:
        y = np.where(sign*local > 0, local, 0)
        ax.fill_between(x, y, color=color, alpha=.24, lw=0)
        ax.plot(x, np.where(y != 0, y, np.nan), color=color, lw=1.55)
    ax.set(xlim=bounds, xticks=ticks, xlabel=r"$\eta=x/\lambda$",
           ylim=(-.59, .82), yticks=[-.5, 0, .5])
    ax.spines[["right", "top"]].set_visible(False)
axes[0].set_ylabel(r"$\widetilde g_{\mathrm{loc}}/g_0$")
fig.align_xlabels()
save_vector(fig, Path(__file__).resolve().with_suffix(".pdf"))
