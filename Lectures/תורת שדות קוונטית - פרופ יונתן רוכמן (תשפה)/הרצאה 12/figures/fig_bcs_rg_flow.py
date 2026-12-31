"""Figure 2: One-loop BCS RG flow and non-perturbative superconducting scales.

Panel (a): Exact solution of the one-loop Cooper-channel RG equation
    d(v_m)/dl = -v_m^2  =>  v_m(l) = v_m(0) / (1 + v_m(0) * l),
where v_m = V_m / (4*pi*v_F) is the dimensionless coupling and l = ln(Lambda_0 / Lambda).
Repulsive couplings (v_m(0) > 0) decay logarithmically to the Fermi liquid fixed point v_m = 0,
while attractive couplings (v_m(0) < 0) diverge at the finite scale l* = 1 / |v_m(0)|.

Panel (b): Non-perturbative BCS critical temperature T_c / omega_D = exp(-1 / |v_m(0)|)
vs |v_m(0)|, highlighting the essential singularity at v_m(0) -> 0^- (flat to all orders
in perturbation theory) and the exponential separation between T_c and omega_D.
"""

from pathlib import Path
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

mpl.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10,
    "axes.labelsize": 10.5,
    "axes.titlesize": 11,
    "xtick.labelsize": 9.2,
    "ytick.labelsize": 9.2,
    "legend.fontsize": 8.6,
})


def main():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.1))

    # ===== Panel (a): Running coupling v_m(l) =====
    l_rep = np.linspace(0.0, 5.2, 400)
    ax1.axhline(0.0, color=SLATE, lw=1.0, ls="-", zorder=1)

    # Repulsive trajectories (v0 > 0)
    rep_configs = [
        (1.0, NAVY, "-", r"$\tilde{V}_m(0) = +1.0$ (repulsive)"),
        (0.4, "#3B6998", "--", r"$\tilde{V}_m(0) = +0.4$ (repulsive)"),
    ]
    for v0, col, ls, lbl in rep_configs:
        v = v0 / (1.0 + v0 * l_rep)
        ax1.plot(l_rep, v, color=col, lw=1.9, ls=ls, label=lbl, zorder=3)

    # Attractive trajectories (v0 < 0), stopping before asymptote l* = 1/|v0|
    att_configs = [
        (-0.5, BURGUNDY, "-", r"$\tilde{V}_m(0) = -0.5$ ($l^* = 2.0$)"),
        (-0.25, OCHRE, "--", r"$\tilde{V}_m(0) = -0.25$ ($l^* = 4.0$)"),
    ]
    for v0, col, ls, lbl in att_configs:
        l_star = -1.0 / v0
        l_att = np.linspace(0.0, l_star * 0.94, 300)
        v = v0 / (1.0 + v0 * l_att)
        mask = v >= -2.5
        ax1.plot(l_att[mask], v[mask], color=col, lw=1.9, ls=ls, label=lbl, zorder=3)
        ax1.axvline(l_star, color=col, lw=1.0, ls=":", alpha=0.85, zorder=2)

    # Asymptote annotations
    ax1.annotate(r"$l^* = 1/|\tilde{V}_m(0)|$", xy=(2.0, -2.02), xytext=(0.18, -2.24),
                 fontsize=8.8, color=BURGUNDY, ha="left", va="center",
                 arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0),
                 bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.85))
    ax1.text(4.08, -1.65, r"$l^* = 4.0$", fontsize=8.8, color=OCHRE, ha="left", va="center")
    ax1.text(4.52, -0.14, r"FL fixed point" + "\n" + r"($\tilde{V}_m = 0$)", fontsize=8.3,
             color=SLATE, ha="center", va="top")

    ax1.set_xlim(0.0, 5.2)
    ax1.set_ylim(-2.5, 1.62)
    ax1.set_xlabel(r"RG flow parameter $l = \ln(\Lambda_0 / \Lambda)$")
    ax1.set_ylabel(r"Dimensionless coupling $\tilde{V}_m(l) = V_m(l) / (4\pi v_F)$")
    ax1.set_title(r"(a) One-Loop BCS Flow: $\tilde{V}_m(l) = \tilde{V}_m(0) / (1 + \tilde{V}_m(0)\,l)$", color=NAVY, pad=8)
    ax1.grid(True, color=SLATE, alpha=0.18, lw=0.6)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.94, edgecolor="#CCCCCC")

    # ===== Panel (b): Non-perturbative T_c / omega_D =====
    g = np.linspace(0.005, 0.85, 500)
    tc_ratio = np.exp(-1.0 / g)

    ax2.plot(g, tc_ratio, color=NAVY, lw=2.2, label=r"$T_c / \omega_D = \exp(-1 / |\tilde{V}_m(0)|)$", zorder=3)
    ax2.fill_between(g, 0.0, tc_ratio, color=NAVY, alpha=0.09, zorder=2)

    # Mark typical weak-coupling point g = 0.25 -> T_c/w_D = e^-4 ~ 0.0183 and g = 0.5 -> e^-2 ~ 0.135
    for g_pt, txt_xy, txt in [
        (0.25, (0.06, 0.095), r"$|\tilde{V}_m(0)|=0.25$" + "\n" + r"$T_c/\omega_D = e^{-4}\approx 0.018$"),
        (0.50, (0.28, 0.235), r"$|\tilde{V}_m(0)|=0.50$" + "\n" + r"$T_c/\omega_D = e^{-2}\approx 0.135$"),
    ]:
        y_pt = np.exp(-1.0 / g_pt)
        ax2.scatter([g_pt], [y_pt], color=BURGUNDY, s=30, zorder=5)
        ax2.annotate(txt, xy=(g_pt, y_pt), xytext=txt_xy,
                     fontsize=8.4, color="#222222",
                     arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0),
                     bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#CCCCCC", alpha=0.92),
                     zorder=6)

    # Essential singularity note
    ax2.text(0.61, 0.032, r"Superconducting phase ($T < T_c$)", fontsize=8.6,
             color=NAVY, ha="center", va="bottom", fontweight="bold")
    ax2.text(0.62, 0.305, r"Normal FL ($T > T_c$)", fontsize=8.8,
             color=SLATE, ha="center", va="bottom")

    ax2.set_xlim(0.0, 0.85)
    ax2.set_ylim(0.0, 0.36)
    ax2.set_xlabel(r"Bare attraction strength $|\tilde{V}_m(0)| = |V_m(0)| / (4\pi v_F)$")
    ax2.set_ylabel(r"Critical temperature ratio $T_c / \omega_D = a / \xi$")
    ax2.set_title(r"(b) Non-Perturbative BCS Scale $T_c / \omega_D = e^{-1 / |\tilde{V}_m(0)|}$", color=NAVY, pad=8)
    ax2.grid(True, color=SLATE, alpha=0.18, lw=0.6)
    ax2.legend(loc="upper left", frameon=True, framealpha=0.94, edgecolor="#CCCCCC")

    fig.align_xlabels()
    fig.tight_layout(w_pad=1.8)
    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
