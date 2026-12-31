from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def dice_sum_counts(num_dice: int) -> dict[int, int]:
    """Exact multiplicity of sums for num_dice fair 6-sided dice."""
    if num_dice == 0:
        return {0: 1}
    counts = {0: 1}
    for _ in range(num_dice):
        nxt: dict[int, int] = {}
        for s, c in counts.items():
            for face in range(1, 7):
                nxt[s + face] = nxt.get(s + face, 0) + c
        counts = nxt
    return counts


def conditional_die_dist(k_res: int, total_sum: int) -> np.ndarray:
    """Conditional distribution P(n_1 = m | n_1 + sum_{r=1}^{k_res} n_r = total_sum)."""
    res_counts = dice_sum_counts(k_res)
    ways = np.array([res_counts.get(total_sum - m, 0) for m in range(1, 7)], dtype=float)
    return ways / ways.sum()


def main() -> None:
    faces = np.arange(1, 7)

    # Panel (a): exact lecture examples (total sum = 6)
    p_1die = np.full(6, 1.0 / 6.0)
    p_2dice = conditional_die_dist(k_res=1, total_sum=6)
    p_3dice = conditional_die_dist(k_res=2, total_sum=6)

    # Panel (b): larger reservoir (K=20 reservoir dice, mean 2.0 per die -> total_sum = 42)
    # compared with K=2 (sum=6) and exact Boltzmann exponential fit on K=20
    k_large = 20
    total_large = 2 * (k_large + 1)  # 42, well below mean 3.5*(21)=73.5 so T_eff > 0
    p_large = conditional_die_dist(k_res=k_large, total_sum=total_large)

    # Exact canonical exponential with same mean energy <n_1> = 2.0
    # Solve sum_{m=1}^6 m e^{-beta m} / sum e^{-beta m} = 2.0
    betas = np.linspace(0.0, 2.0, 20001)
    means = np.array([
        np.sum(faces * np.exp(-b * faces)) / np.sum(np.exp(-b * faces)) for b in betas
    ])
    beta_star = betas[np.argmin(np.abs(means - 2.0))]
    p_boltz = np.exp(-beta_star * faces)
    p_boltz /= p_boltz.sum()

    # Print verification table
    print("p_2dice:", np.round(p_2dice, 4))
    print("p_3dice:", np.round(p_3dice, 4))
    print(f"K={k_large} (sum={total_large}):", np.round(p_large, 4))
    print(f"Boltzmann (beta*={beta_star:.4f}):", np.round(p_boltz, 4))
    print("Max abs diff (K=20 vs Boltzmann):", np.max(np.abs(p_large - p_boltz)))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.05), gridspec_kw={"wspace": 0.30})

    # --- Panel (a): Grouped bar chart of the 3 lecture cases ---
    w = 0.25
    ax1.bar(
        faces - w, p_1die, width=w, color=SLATE, alpha=0.82, edgecolor="white", linewidth=0.5,
        label=heb(r"קובייה אחת (אחיד, $1/6$)"),
    )
    ax1.bar(
        faces, p_2dice, width=w, color=OCHRE, alpha=0.90, edgecolor="white", linewidth=0.5,
        label=heb(r"2 קוביות, סכום $6$ $(1/5)$"),
    )
    ax1.bar(
        faces + w, p_3dice, width=w, color=NAVY, alpha=0.95, edgecolor="white", linewidth=0.5,
        label=heb(r"3 קוביות, סכום $6$ (לא אחיד)"),
    )

    # Annotate exact fractions above the 3-dice bars for m=1..4
    for m, frac, dx in zip(
        [1, 2, 3, 4],
        [r"$\frac{4}{10}$", r"$\frac{3}{10}$", r"$\frac{2}{10}$", r"$\frac{1}{10}$"],
        [0.0, 0.0, 0.04, 0.07],
    ):
        ax1.text(
            m + w + dx, p_3dice[m - 1] + 0.014, frac,
            ha="center", va="bottom", fontsize=8.3, color=NAVY,
        )

    ax1.set_title(heb(r"$\mathrm{(a)}$ אילוץ סכום $6$ על קוביות"), fontsize=10.5, pad=8, color=NAVY)
    ax1.set_xlabel(heb(r"תוצאת קוביית המערכת $n_1$"), fontsize=10)
    ax1.set_ylabel(heb(r"הסתברות מותנית $f(n_1)$"), fontsize=10)
    ax1.set_xticks(faces)
    ax1.set_ylim(0, 0.50)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color=SLATE)
    ax1.set_axisbelow(True)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.94, fontsize=8.0, edgecolor="#D0D7DE")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # --- Panel (b): Approach to Boltzmann exponential as reservoir grows ---
    ax2.plot(
        faces[:4], p_3dice[:4], "s--", color=OCHRE, markersize=5.2, linewidth=1.4,
        label=heb(r"מאגר קטן: $K=2$, סכום $6$"),
    )
    ax2.plot(
        faces, p_large, "o-", color=NAVY, markersize=5.2, linewidth=1.7,
        label=heb(r"מאגר גדול: $K=20$, ממוצע $2$"),
    )
    x_fine = np.linspace(1.0, 6.0, 200)
    z_boltz = np.sum(np.exp(-beta_star * faces))
    ax2.plot(
        x_fine, np.exp(-beta_star * x_fine) / z_boltz, ":", color=BURGUNDY, linewidth=2.0,
        label=heb(r"גבול בולצמן $\propto e^{-\beta n_1}$"),
    )

    ax2.set_title(heb(r"$\mathrm{(b)}$ התכנסות להתפלגות בולצמן"), fontsize=10.5, pad=8, color=NAVY)
    ax2.set_xlabel(heb(r"תוצאת קוביית המערכת $n_1$"), fontsize=10)
    ax2.set_ylabel(heb(r"הסתברות $f(n_1)$"), fontsize=10)
    ax2.set_xticks(faces)
    ax2.set_ylim(0, 0.50)
    ax2.grid(True, linestyle="--", alpha=0.35, color=SLATE)
    ax2.set_axisbelow(True)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.94, fontsize=8.0, edgecolor="#D0D7DE")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.align_xlabels()
    fig.align_ylabels()

    out = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
