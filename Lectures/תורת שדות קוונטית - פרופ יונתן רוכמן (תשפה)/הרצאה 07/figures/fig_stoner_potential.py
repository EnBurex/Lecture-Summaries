"""Figure: Charge-channel screening vs spin-channel Stoner instability in HS/RPA."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "font.size": 9.5,
    "axes.labelsize": 10,
    "axes.titlesize": 10,
    "legend.fontsize": 8.2,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
})


def main() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.55), gridspec_kw={"wspace": 0.28})

    # ---------- Panel (a): HS effective potential across Stoner transition ----------
    m = np.linspace(-1.55, 1.55, 500)
    b = 0.5

    # r = 1 - U N(0): >0 paramagnetic, =0 critical, <0 ferromagnetic
    v_para = 0.5 * (0.45) * m**2 + 0.25 * b * m**4
    v_crit = 0.25 * b * m**4
    v_ferro = 0.5 * (-0.55) * m**2 + 0.25 * b * m**4

    ax1.axhline(0.0, color=SLATE, lw=0.75, ls=":")
    ax1.axvline(0.0, color=SLATE, lw=0.75, ls=":")
    ax1.plot(m, v_para, color=NAVY, lw=1.9,
             label=r"$U N(0) < 1$ (paramagnetic, $M_{\mathrm{SP}} = 0$)")
    ax1.plot(m, v_crit, color=OCHRE, lw=1.7, ls="--",
             label=r"$U N(0) = 1$ (critical Stoner threshold)")
    ax1.plot(m, v_ferro, color=BURGUNDY, lw=2.0,
             label=r"$U N(0) > 1$ (ferromagnetic, $M_{\mathrm{SP}} \neq 0$)")

    # Mark symmetry-broken minima
    m_min = np.sqrt(0.55 / b)
    v_min = 0.5 * (-0.55) * m_min**2 + 0.25 * b * m_min**4
    ax1.scatter([-m_min, m_min], [v_min, v_min], color=BURGUNDY, s=26, zorder=6)
    ax1.annotate(
        r"$\pm M_{\mathrm{SP}} \neq 0$",
        xy=(m_min, v_min),
        xytext=(0.72, -0.46),
        fontsize=8.2,
        color=BURGUNDY,
        arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9),
    )

    ax1.set_xlim(-1.55, 1.55)
    ax1.set_ylim(-0.56, 1.15)
    ax1.set_xlabel(r"Magnetization HS field $M$")
    ax1.set_ylabel(r"Effective HS potential $S_{\mathrm{eff}}(M)$")
    ax1.set_title(r"(a) Spin-Channel HS Potential (Stoner Transition)", pad=8)
    ax1.grid(True, color=SLATE, alpha=0.22, lw=0.6)
    ax1.legend(loc="upper center", frameon=True, framealpha=0.95, edgecolor="#cccccc")

    # ---------- Panel (b): Static RPA enhancement factor: charge vs spin ----------
    g_ch = np.linspace(0.0, 1.4, 400)
    g_sp = np.linspace(0.0, 0.875, 400)

    enh_charge = 1.0 / (1.0 + g_ch)
    enh_spin = 1.0 / (1.0 - g_sp)

    ax2.plot(g_ch, enh_charge, color=NAVY, lw=2.0,
             label=r"Charge: $(1 + g)^{-1}$ ($i\phi\rho$)")
    ax2.plot(g_sp, enh_spin, color=BURGUNDY, lw=2.0,
             label=r"Spin: $(1 - g)^{-1}$ (real $M$)")
    ax2.axvline(1.0, color=BURGUNDY, ls=":", lw=1.2)
    ax2.axhline(1.0, color=SLATE, ls="--", lw=0.85, alpha=0.8)

    ax2.axvspan(1.0, 1.4, color=BURGUNDY, alpha=0.09)
    ax2.text(1.20, 4.3, "Stoner\ninstability\n" + r"($g > 1$)",
             fontsize=8.2, color=BURGUNDY, ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=BURGUNDY, lw=0.5, alpha=0.92))

    ax2.set_xlim(0.0, 1.40)
    ax2.set_ylim(0.0, 8.2)
    ax2.set_xlabel(r"Dimensionless coupling $g = V N(0)$ or $U N(0)$")
    ax2.set_ylabel(r"Static RPA factor $V_{\mathrm{RPA}} / V_{\mathrm{bare}}$")
    ax2.set_title(r"(b) Screening ($+$) vs. Ferromagnetic Instability ($-$)", pad=8)
    ax2.grid(True, color=SLATE, alpha=0.22, lw=0.6)
    ax2.legend(loc="upper left", fontsize=8.0, frameon=True, framealpha=0.95, edgecolor="#cccccc")

    fig.align_xlabels()
    out_pdf = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    print(f"Saved {out_pdf}")


if __name__ == "__main__":
    main()
