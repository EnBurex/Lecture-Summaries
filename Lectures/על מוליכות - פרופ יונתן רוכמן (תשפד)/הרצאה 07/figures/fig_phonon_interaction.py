"""Acoustic phonon dispersion (Nb-like) and frequency-dependent effective e-e interaction Gamma(Omega)."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.45, 3.05), gridspec_kw={"width_ratios": [1.05, 1.05]})

    # Panel (a): Qualitative acoustic phonon dispersion of Nb (BCC)
    x1 = np.linspace(0.0, 1.0, 120)
    la1 = 0.85 * np.sin(0.5 * np.pi * x1) + 0.16 * np.sin(np.pi * x1)
    ta1 = 0.85 * np.sin(0.5 * np.pi * x1) - 0.12 * np.sin(np.pi * x1)

    x2 = np.linspace(1.0, 1.75, 90)
    u2 = (x2 - 1.0) / 0.75
    la2 = 0.85 - 0.08 * np.sin(np.pi * u2) - 0.05 * u2
    ta2 = 0.85 * (1.0 - 0.42 * u2) + 0.05 * np.sin(np.pi * u2)

    x3 = np.linspace(1.75, 2.75, 120)
    u3 = (x3 - 1.75) / 1.0
    la3 = 0.80 * np.cos(0.5 * np.pi * u3) + 0.10 * np.sin(np.pi * u3)
    ta3 = 0.49 * np.cos(0.5 * np.pi * u3) - 0.06 * np.sin(np.pi * u3)

    x4 = np.linspace(2.75, 3.6, 100)
    u4 = (x4 - 2.75) / 0.85
    la4 = 0.72 * np.sin(0.5 * np.pi * u4) + 0.14 * np.sin(np.pi * u4)
    ta4 = 0.62 * np.sin(0.5 * np.pi * u4) - 0.06 * np.sin(np.pi * u4)

    x5 = np.linspace(3.6, 4.35, 90)
    u5 = (x5 - 3.6) / 0.75
    la5 = 0.72 + 0.13 * u5 - 0.12 * np.sin(np.pi * u5)
    ta5 = 0.62 + 0.23 * u5 + 0.06 * np.sin(np.pi * u5)

    q_path = np.concatenate([x1, x2, x3, x4, x5])
    la = np.concatenate([la1, la2, la3, la4, la5])
    ta = np.concatenate([ta1, ta2, ta3, ta4, ta5])

    ax1.plot(q_path, la, color=NAVY, lw=2.0, label=heb("אקוסטי אורכי (LA)"))
    ax1.plot(q_path, ta, color=BURGUNDY, lw=1.6, ls="--", label=heb("אקוסטי רוחבי (TA)"))

    ticks = [0.0, 1.0, 1.75, 2.75, 3.6, 4.35]
    labels = [r"$\Gamma$", r"$H$", r"$N$", r"$\Gamma$", r"$P$", r"$H$"]
    for tx in ticks[1:-1]:
        ax1.axvline(tx, color=SLATE, lw=0.6, ls=":", alpha=0.6)

    ax1.axhline(0.95, color=OCHRE, lw=0.9, ls=":")
    ax1.annotate("", xy=(4.52, 0.0), xytext=(4.52, 0.95), arrowprops=dict(arrowstyle="<->", color=OCHRE, lw=1.2))
    ax1.text(4.56, 0.48, r"$\omega_D$", color=OCHRE, fontsize=9.5, va="center", ha="left", weight="bold")

    ax1.set_xlim(0.0, 4.90)
    ax1.set_ylim(0.0, 1.32)
    ax1.set_xticks(ticks)
    ax1.set_xticklabels(labels, fontsize=8.8)
    ax1.set_yticks([])
    ax1.set_xlabel(heb(r"מסלול תנע $q$ באזור ברילואן"))
    ax1.set_ylabel(r"$\omega_{\mathbf{q}}$")
    ax1.set_title(heb("יחס נפיצה פונוני בניוביום"), fontsize=9.8, pad=8)
    ax1.text(0.0, 1.04, "(a)", transform=ax1.transAxes, fontsize=9.2, fontweight="bold", ha="left")
    ax1.legend(loc="upper right", bbox_to_anchor=(0.98, 0.99), frameon=True, framealpha=0.94, fontsize=7.8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel (b): Effective electron-electron interaction Gamma(Omega)
    w = np.linspace(0.0, 2.4, 1200)
    wD = 1.0
    gamma = 0.11
    v_c = 1.10
    v_c_ren = 0.42
    g2 = 0.94

    v_ph = np.real(-g2 / (-(w + 1j * gamma) ** 2 + wD**2))
    gamma_bare = v_c + v_ph
    gamma_ren = v_c_ren + v_ph
    bcs_step = np.where(w < wD, -0.52, 0.0)

    ax2.axhline(0.0, color="black", lw=0.85, zorder=2)
    ax2.axvline(wD, color=SLATE, lw=0.9, ls=":")
    ax2.axhline(v_c, color=NAVY, lw=0.75, ls=":", alpha=0.6)

    mask_att = (w <= wD) & (gamma_ren < 0.0)
    ax2.fill_between(w, 0.0, np.where(mask_att, gamma_ren, 0.0), color=OCHRE, alpha=0.22, zorder=1)

    ax2.plot(w, gamma_bare, color=NAVY, lw=1.7, label=heb("גולמי (קולון + פונון)"))
    ax2.plot(w, gamma_ren, color=BURGUNDY, lw=2.0, label=heb("לאחר רנורמליזציה"))
    ax2.plot(w, bcs_step, color=OCHRE, lw=1.6, ls="--", label=heb("מודל BCS אפקטיבי"))

    ax2.text(2.34, 1.66, r"$\sim 4\pi e^2 / q_{\mathrm{TF}}^2$", color=NAVY, fontsize=8.5, ha="right", va="bottom")
    ax2.text(0.42, -0.27, heb("משיכה"), color=OCHRE, fontsize=8.6, ha="center", va="center", weight="bold")

    ax2.set_xlim(0.0, 2.4)
    ax2.set_ylim(-1.65, 2.35)
    ax2.set_xticks([0.0, 1.0])
    ax2.set_xticklabels([r"$0$", r"$\omega_D$"], fontsize=9.0)
    ax2.set_yticks([0.0])
    ax2.set_xlabel(heb(r"תדירות העברה $\Omega$"))
    ax2.set_ylabel(r"$\Gamma(\Omega)$")
    ax2.set_title(heb("אינטראקציה אפקטיבית כתלות בתדירות"), fontsize=9.8, pad=8)
    ax2.text(0.0, 1.04, "(b)", transform=ax2.transAxes, fontsize=9.2, fontweight="bold", ha="left")
    ax2.legend(loc="lower right", frameon=True, framealpha=0.94, fontsize=7.6)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout(w_pad=1.0)
    fig.align_xlabels()

    out = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
