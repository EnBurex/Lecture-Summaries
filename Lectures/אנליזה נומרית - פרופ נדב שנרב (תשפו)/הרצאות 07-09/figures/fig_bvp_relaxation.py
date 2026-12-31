"""Figure 7: Relaxation method — sparse block-banded Jacobian pattern & O(h^2) convergence."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

def build_interleaved_jacobian_mask(N=8):
    """Build 2N x 2N sparsity pattern for interleaved unknowns [S0, y1, S1, y2, S2, ..., S_N]
    and interleaved equations [Fy_1, Fs_1, Fy_2, Fs_2, ..., Fy_N, Fs_N]."""
    M = 2 * N
    def idx_y(k): return 2 * k - 1
    def idx_s(k): return 0 if k == 0 else (2 * N - 1 if k == N else 2 * k)

    J = np.zeros((M, M), dtype=int)
    for n in range(N):
        r_y = 2 * n
        if n >= 1:     J[r_y, idx_y(n)] = 1
        if n + 1 < N:  J[r_y, idx_y(n + 1)] = 1
        J[r_y, idx_s(n)] = 1
        J[r_y, idx_s(n + 1)] = 1
        r_s = 2 * n + 1
        if n >= 1:     J[r_s, idx_y(n)] = 2
        if n + 1 < N:  J[r_s, idx_y(n + 1)] = 2
        J[r_s, idx_s(n)] = 2
        J[r_s, idx_s(n + 1)] = 2
    return J

def relax_error(N):
    h = 1.0 / N
    x = np.linspace(0.0, 1.0, N + 1)
    y_init = 4.0 - 3.0 * x
    s_init = np.full(N + 1, -3.0)
    V = np.concatenate([y_init[1:-1], s_init])
    for _ in range(30):
        y = np.concatenate([[4.0], V[:N - 1], [1.0]])
        s = V[N - 1:]
        Fy = y[1:] - y[:-1] - 0.5 * h * (s[:-1] + s[1:])
        Fs = s[1:] - s[:-1] - (3.0 * h / 8.0) * (y[1:] + y[:-1])**2
        F = np.concatenate([Fy, Fs])
        if np.max(np.abs(F)) < 1e-13:
            break
        J = np.zeros((2 * N, 2 * N))
        for n in range(N):
            if n + 1 <= N - 1: J[n, n] = 1.0
            if n >= 1:         J[n, n - 1] = -1.0
            J[n, (N - 1) + n] = -0.5 * h
            J[n, (N - 1) + n + 1] = -0.5 * h
            row = N + n
            d = -(3.0 * h / 4.0) * (y[n + 1] + y[n])
            if n + 1 <= N - 1: J[row, n] = d
            if n >= 1:         J[row, n - 1] = d
            J[row, (N - 1) + n] = -1.0
            J[row, (N - 1) + n + 1] = 1.0
        V += np.linalg.solve(J, -F)
    y = np.concatenate([[4.0], V[:N - 1], [1.0]])
    y_ex = 4.0 / (1.0 + x)**2
    return np.max(np.abs(y - y_ex))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.15))

# --- Panel (a): Block-banded sparsity structure of J for N=8 (16x16) ---
N_spy = 8
mask = build_interleaved_jacobian_mask(N_spy)
M = 2 * N_spy
rgb = np.ones((M, M, 3))
navy_rgb = np.array([22, 56, 96]) / 255.0
burg_rgb = np.array([139, 30, 36]) / 255.0
rgb[mask == 1] = navy_rgb
rgb[mask == 2] = burg_rgb

ax1.imshow(rgb, interpolation="nearest", aspect="equal")
ax1.set_xticks(np.arange(-0.5, M, 1), minor=True)
ax1.set_yticks(np.arange(-0.5, M, 1), minor=True)
ax1.grid(which="minor", color="#D8DEE4", lw=0.45)
ax1.tick_params(which="minor", length=0)
ax1.set_xticks([0, 4, 8, 12, 15])
ax1.set_xticklabels(["1", "5", "9", "13", "16"], fontsize=8.5)
ax1.set_yticks([0, 4, 8, 12, 15])
ax1.set_yticklabels(["1", "5", "9", "13", "16"], fontsize=8.5)

ax1.set_title("(a)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax1.set_title(heb("יעקוביאן דליל עבור $N=8$"), fontsize=10.2, pad=7)
ax1.set_xlabel(heb("אינדקס נעלם $(S_0, y_1, S_1, \\dots, S_8)$"))
ax1.set_ylabel(heb("אינדקס משוואה"))

# Annotate zero regions cleanly in open whitespace
ax1.text(12.2, 6.2, "$0$", fontsize=14, color=SLATE, ha="center", va="center", fontweight="bold")
ax1.text(3.4, 12.2, "$0$", fontsize=14, color=SLATE, ha="center", va="center", fontweight="bold")

legend_patches = [
    Patch(facecolor=NAVY, label=heb("משוואות $y'$")),
    Patch(facecolor=BURGUNDY, label=heb("משוואות $S'$")),
]
ax1.legend(handles=legend_patches, loc="upper right", fontsize=7.6, frameon=True, framealpha=0.95)

# --- Panel (b): O(h^2) convergence of relaxation ---
Ns = np.array([2, 4, 8, 16, 32, 64, 100])
hs = 1.0 / Ns
errs = np.array([relax_error(int(n)) for n in Ns])

ax2.loglog(hs, errs, "o-", color=NAVY, lw=1.8, ms=4.8, label=heb("שגיאת רלקסציה"))
h_ref = np.array([0.0085, 0.55])
ax2.loglog(h_ref, 0.36 * h_ref**2, "--", color=BURGUNDY, lw=1.4, label=heb("שיפוע ייחוס $O(h^2)$"))

ax2.set_title("(b)", loc="left", fontsize=10.0, fontweight="bold", pad=7)
ax2.set_title(heb("התכנסות השגיאה כפונקציה של $h$"), fontsize=10.2, pad=7)
ax2.set_xlabel(heb("מרווח הסריג $h = 1/N$"))
ax2.set_ylabel(heb("$\\max_n |y_n - y_{\\mathrm{exact}}(x_n)|$"))
ax2.set_xlim(7e-3, 0.75)
ax2.set_ylim(2e-5, 0.45)
ax2.grid(True, which="major", color=SLATE, alpha=0.25, ls=":")
ax2.legend(loc="lower right", fontsize=8.0, frameon=True, framealpha=0.95)

fig.align_xlabels()
plt.tight_layout(w_pad=1.8)
plt.savefig(Path(__file__).resolve().with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.1)
plt.close()
