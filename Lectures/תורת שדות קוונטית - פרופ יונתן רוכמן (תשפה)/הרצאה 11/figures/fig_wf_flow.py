from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10,
    "axes.linewidth": 0.9,
})

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=180)

# ---------------- Panel (a): Wilson-Fisher RG Flow in d = 4 - eps ----------------
ax = axes[0]
eps = 0.6
b_tilde = 3.0 / (8.0 * np.pi**2)  # exact d=4 value: 3 S_3 / (2pi)^4 = 3/(8pi^2)
# Dimensionless r_tilde = r / Lambda^2:
# dr_tilde/dl = 2 r_tilde + b_tilde u - b_tilde u r_tilde
# du/dl       = eps u - 3 b_tilde u^2
u_wf = eps / (3.0 * b_tilde)
r_wf = -(b_tilde * u_wf) / (2.0 - b_tilde * u_wf)  # exact fixed point of truncated ODE

def rhs(l, y):
    u, rt = y
    du = eps * u - 3.0 * b_tilde * u**2
    drt = 2.0 * rt + b_tilde * u - b_tilde * u * rt
    return [du, drt]

def rhs_back(l, y):
    du, drt = rhs(l, y)
    return [-du, -drt]

# Stable eigenvector at WF: (2 - b u_wf + eps) dr + (b - b r_wf) du = 0
slope_wf = -(b_tilde * (1.0 - r_wf)) / (2.0 - b_tilde * u_wf + eps)

# Compute exact separatrix by integrating backward from WF along +/- stable eigenvector
u_max = 1.92 * u_wf
r_min, r_max = -0.34, 0.24

def stop_left(l, y):
    return y[0] - 0.002 * u_wf
stop_left.terminal = True
stop_left.direction = -1

def stop_right(l, y):
    return y[0] - u_max
stop_right.terminal = True
stop_right.direction = 1

du_init = 0.008 * u_wf

# Left branch of separatrix (from Gaussian FP (0,0) to WF)
sol_sep_L = solve_ivp(rhs_back, [0, 30.0], [u_wf - du_init, r_wf - du_init * slope_wf],
                      events=stop_left, max_step=0.04, rtol=1e-9, atol=1e-11)
# Right branch of separatrix (from right edge u_max to WF)
sol_sep_R = solve_ivp(rhs_back, [0, 30.0], [u_wf + du_init, r_wf + du_init * slope_wf],
                      events=stop_right, max_step=0.02, rtol=1e-9, atol=1e-11)

def clip_curve(u_arr, r_arr):
    m = (u_arr >= -0.02) & (u_arr <= u_max) & (r_arr >= r_min) & (r_arr <= r_max)
    return u_arr[m], r_arr[m]

# Reverse backward solutions so arrays run in FORWARD RG flow direction (toward WF)
uL_raw = np.concatenate([[0.0], sol_sep_L.y[0][::-1], [u_wf]])
rL_raw = np.concatenate([[0.0], sol_sep_L.y[1][::-1], [r_wf]])
uR_raw = np.concatenate([sol_sep_R.y[0][::-1], [u_wf]])
rR_raw = np.concatenate([sol_sep_R.y[1][::-1], [r_wf]])

uL, rL = clip_curve(uL_raw, rL_raw)
uR, rR = clip_curve(uR_raw, rR_raw)

ax.plot(uL / u_wf, rL, color=BURGUNDY, lw=2.3, zorder=5, label="Critical separatrix")
ax.plot(uR / u_wf, rR, color=BURGUNDY, lw=2.3, zorder=5)

# Arrows along separatrix pointing INTO WF on BOTH left and right branches
for arr_u, arr_r, target_u in [(uL / u_wf, rL, 0.50), (uR / u_wf, rR, 1.48)]:
    idx = int(np.argmin(np.abs(arr_u - target_u)))
    if 1 <= idx < len(arr_u) - 2:
        ax.annotate(
            "", xy=(arr_u[idx + 2], arr_r[idx + 2]), xytext=(arr_u[idx], arr_r[idx]),
            arrowprops=dict(arrowstyle="-|>", color=BURGUNDY, lw=1.9, mutation_scale=13.5),
            zorder=6,
        )

# Relevant unstable manifold at u = u_wf (strictly vertical)
ax.plot([1.0, 1.0], [r_wf, r_max], color=OCHRE, lw=1.7, ls="--", zorder=4)
ax.plot([1.0, 1.0], [r_min, r_wf], color=OCHRE, lw=1.7, ls="--", zorder=4)
ax.annotate("", xy=(1.0, r_wf + 0.14), xytext=(1.0, r_wf + 0.04),
            arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=1.6, mutation_scale=12), zorder=5)
ax.annotate("", xy=(1.0, r_wf - 0.14), xytext=(1.0, r_wf - 0.04),
            arrowprops=dict(arrowstyle="-|>", color=OCHRE, lw=1.6, mutation_scale=12), zorder=5)

# Exact separatrix value at u = 1.85 * u_wf so right-hand trajectories frame it cleanly
r_sep_right = float(np.interp(1.85 * u_wf, uR[::-1], rR[::-1]))

# Sample flow trajectories around Gaussian FP and WF FP
ics = [
    (0.06 * u_wf, 0.015),
    (0.06 * u_wf, -0.002),
    (0.18 * u_wf, -0.013),
    (0.18 * u_wf, -0.032),
    (0.06 * u_wf, -0.035),
    (1.85 * u_wf, r_sep_right + 0.025),
    (1.85 * u_wf, r_sep_right + 0.080),
    (1.85 * u_wf, r_sep_right - 0.025),
    (1.85 * u_wf, r_sep_right - 0.075),
]

for u0, r0 in ics:
    sol = solve_ivp(rhs, [0, 6.0], [u0, r0], max_step=0.03, rtol=1e-8, atol=1e-10)
    uc, rc = clip_curve(sol.y[0], sol.y[1])
    if len(uc) > 8:
        ax.plot(uc / u_wf, rc, color=NAVY, lw=1.2, alpha=0.85, zorder=3)
        # place one arrow cleanly near the middle of the visible segment
        idx = int(0.42 * len(uc))
        if idx + 2 < len(uc):
            ax.annotate(
                "", xy=(uc[idx + 2] / u_wf, rc[idx + 2]), xytext=(uc[idx] / u_wf, rc[idx]),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.15, mutation_scale=10.5),
                zorder=4,
            )

# Fixed point markers
ax.scatter([0.0], [0.0], color=NAVY, s=55, zorder=7, edgecolor="white", lw=0.9)
ax.scatter([1.0], [r_wf], color=BURGUNDY, s=68, zorder=7, edgecolor="white", lw=0.9)

ax.text(0.06, 0.055, "Gaussian FP", fontsize=8.3, color=NAVY, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.95), zorder=8)
ax.annotate(
    "Wilson\u2013Fisher FP",
    xy=(1.03, r_wf + 0.005), xytext=(1.18, 0.06),
    fontsize=8.5, color=BURGUNDY, fontweight="bold",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.15, connectionstyle="arc3,rad=-0.12"),
    bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.95),
    zorder=8,
)
ax.text(0.48, 0.175, r"Disordered ($r > 0$)", fontsize=8.4, color=SLATE, ha="center",
        bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.85))
ax.text(0.48, -0.30, r"Ordered ($r < 0$)", fontsize=8.4, color=SLATE, ha="center",
        bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.85))

ax.axhline(0, color=SLATE, lw=0.75, ls=":", alpha=0.65)
ax.axvline(0, color=SLATE, lw=0.85)
ax.set_xlim(-0.08, 1.92)
ax.set_ylim(r_min, r_max)
ax.set_xticks([0, 1.0])
ax.set_xticklabels([r"$0$", r"$u_{\mathrm{WF}}$"])
ax.set_yticks([r_wf, 0.0, 0.2])
ax.set_yticklabels([r"$r_{\mathrm{WF}}/\Lambda^2$", r"$0$", r"$0.2$"])
ax.set_xlabel(r"$u$")
ax.set_ylabel(r"$r / \Lambda^2$")
ax.set_title(r"(a) Wilson–Fisher RG flow ($d = 4 - \varepsilon$)", fontsize=10.5, pad=8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# ---------------- Panel (b): Critical exponent nu(eps) ----------------
ax = axes[1]
eps_grid = np.linspace(0.0, 1.08, 250)
nu_mft = np.full_like(eps_grid, 0.5)
nu_lin = 0.5 + eps_grid / 12.0
nu_inv = 1.0 / (2.0 - eps_grid / 3.0)

ax.plot(eps_grid, nu_mft, color=SLATE, lw=1.5, ls="--", label=r"MFT: $\nu = 1/2$")
ax.plot(eps_grid, nu_lin, color=NAVY, lw=2.1, label=r"1-loop $O(\varepsilon)$: $\nu = 1/2 + \varepsilon/12$")
ax.plot(eps_grid, nu_inv, color=OCHRE, lw=1.8, ls="-.", label=r"1-loop inverse: $\nu = (2 - \varepsilon/3)^{-1}$")

# Mark d = 3 (eps = 1)
ax.axvline(1.0, color=SLATE, lw=0.8, ls=":", alpha=0.75)
ax.scatter([1.0], [7.0 / 12.0], color=NAVY, s=48, zorder=6)
ax.scatter([1.0], [0.630], color=BURGUNDY, s=70, marker="*", zorder=7,
           label=r"3D exp. / resummed ($\nu \approx 0.630$)")

ax.annotate(
    r"$7/12 \approx 0.583$",
    xy=(1.0, 7.0 / 12.0), xytext=(0.68, 0.525),
    fontsize=8.5, color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
    bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.9),
)
ax.annotate(
    r"$d = 3$ ($\nu_{\mathrm{exp}} \approx 0.63$)",
    xy=(0.99, 0.630), xytext=(0.59, 0.608),
    fontsize=8.3, color=BURGUNDY, fontweight="bold",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.05),
    bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.92),
)

ax.set_xlim(0.0, 1.08)
ax.set_ylim(0.48, 0.672)
ax.set_xlabel(r"$\varepsilon = 4 - d$")
ax.set_ylabel(r"Correlation length exponent $\nu$")
ax.set_title(r"(b) Exponent $\nu(\varepsilon)$ vs. 3D Ising / liquid–gas", fontsize=10.5, pad=8)
ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.95,
          edgecolor="#D0D5DA", fontsize=7.6)
ax.grid(True, ls=":", alpha=0.35, color=SLATE)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout(w_pad=2.5)
fig.align_xlabels()
out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print("Saved", out_path)
