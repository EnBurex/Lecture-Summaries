from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 10.5,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.9,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 3.9), gridspec_kw={"wspace": 0.28})

# --- Panel (a): Discrete vs continuous RG decay for h0/J < 1 ---
l_disc = np.arange(0, 6)
l_cont = np.linspace(0, 5.2, 300)

for h0, col, lbl in [(0.5, NAVY, r"$h_0/J = 0.5$"), (0.8, BURGUNDY, r"$h_0/J = 0.8$")]:
    h_disc = h0 ** (2.0 ** l_disc)
    h_cont = 1.0 / (1.0 + (1.0 / h0 - 1.0) * np.exp(l_cont))
    ax1.plot(l_cont, h_cont, color=col, lw=1.8, ls="--", alpha=0.85,
             label=f"{lbl} (continuous)")
    ax1.plot(l_disc, h_disc, "o-", color=col, lw=1.4, ms=5.2,
             label=f"{lbl} (discrete)")

ax1.annotate("Microscopic\nscale", xy=(0.06, 0.82), xytext=(0.45, 0.89),
             fontsize=8.8, color=SLATE,
             arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.9))
ax1.annotate("Macroscopic classical\nlimit ($h \\to 0$)", xy=(4.0, 0.03), xytext=(3.15, 0.34),
             fontsize=8.8, color=SLATE,
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.88, pad=1.5),
             arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.9))

ax1.set_xlim(-0.15, 5.25)
ax1.set_ylim(-0.04, 1.05)
ax1.set_xlabel(r"RG step $\ell$")
ax1.set_ylabel(r"Transverse field ratio $h_\ell / J$")
ax1.set_title(r"(a) RG decay of $h/J$ in the ordered phase ($J \gg h$)", fontsize=10.5, pad=8)
ax1.grid(True, color="#E2E6EA", lw=0.7)
ax1.legend(loc="upper right", fontsize=8.2, frameon=True, facecolor="white", framealpha=0.94, edgecolor="#D0D5DC")

# --- Panel (b): Beta function and 1D RG flow ---
x = np.linspace(0.0, 1.42, 400)
beta = x * (x - 1.0)

ax2.axvspan(0.0, 0.35, color=OCHRE, alpha=0.14, label=r"Perturbative regime ($h/J \ll 1$)")
ax2.axhline(0.0, color=SLATE, lw=1.1, zorder=2)
ax2.plot(x, beta, color=NAVY, lw=2.2, label=r"$\beta_h(h)/J = (h/J)(h/J - 1)$", zorder=3)

# Fixed points
ax2.plot(0.0, 0.0, "o", color=NAVY, ms=7.2, zorder=5)
ax2.plot(1.0, 0.0, "o", color=BURGUNDY, ms=7.2, zorder=5)

# Flow arrows along horizontal axis
for xa in [0.18, 0.45, 0.72, 0.90]:
    ax2.annotate("", xy=(xa - 0.08, 0.0), xytext=(xa, 0.0),
                 arrowprops=dict(arrowstyle="->,head_width=0.25,head_length=0.35", color=NAVY, lw=1.5),
                 zorder=4)
for xa in [1.10, 1.28]:
    ax2.annotate("", xy=(xa + 0.09, 0.0), xytext=(xa, 0.0),
                 arrowprops=dict(arrowstyle="->,head_width=0.25,head_length=0.35", color=BURGUNDY, lw=1.5),
                 zorder=4)

ax2.text(0.50, -0.31, "Irrelevant\n" + r"($\beta_h < 0$)", ha="center", va="top",
         fontsize=9.2, color=NAVY, fontweight="bold")
ax2.text(1.22, -0.13, "Relevant\n" + r"($\beta_h > 0$)", ha="center", va="top",
         fontsize=9.2, color=BURGUNDY, fontweight="bold")
ax2.annotate("QCP (marginal,\n" + r"$\beta_h = 0$)", xy=(0.99, 0.025), xytext=(0.73, 0.21),
             ha="center", fontsize=8.8, color=BURGUNDY,
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.88, pad=1.5),
             arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0))

ax2.set_xlim(-0.04, 1.44)
ax2.set_ylim(-0.46, 0.56)
ax2.set_xlabel(r"Dimensionless field $h / J$")
ax2.set_ylabel(r"Beta function $\beta_h(h) / J$")
ax2.set_title(r"(b) Beta function and 1D RG flow of TFIM", fontsize=10.5, pad=8)
ax2.grid(True, color="#E2E6EA", lw=0.7)
ax2.legend(loc="upper left", fontsize=8.2, frameon=True, facecolor="white", framealpha=0.94, edgecolor="#D0D5DC")

fig.align_xlabels()
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
print("Saved", out_pdf)
