#!/usr/bin/env python3
"""Complex AC Drude conductivity Re[sigma(w)] and Im[sigma(w)] vs w*tau."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()


def main() -> None:
    fig, ax = plt.subplots(figsize=(6.0, 2.65))

    x = np.logspace(-1.5, 1.35, 500)  # w*tau
    re_s = 1.0 / (1.0 + x**2)
    im_s = x / (1.0 + x**2)

    # Shaded regime bands
    ax.axvspan(x[0], 0.35, color="#F2F6FB", alpha=0.8, zorder=0)
    ax.axvspan(3.0, x[-1], color="#FEF9F2", alpha=0.8, zorder=0)

    ax.axvline(1.0, color=SLATE, linestyle="--", linewidth=1.0, zorder=1)
    ax.plot(x, re_s, color=NAVY, linewidth=2.1, label=heb(r"חלק ממשי (דיסיפציה) $\mathrm{Re}\,\sigma(\omega)/\sigma_D$"))
    ax.plot(x, im_s, color=BURGUNDY, linewidth=2.0, linestyle="-.", label=heb(r"חלק מדומה (אינרציה) $\mathrm{Im}\,\sigma(\omega)/\sigma_D$"))

    # Asymptotic inertial tail 1/(w*tau) for w*tau >= 2.2
    mask_hi = x >= 2.2
    ax.plot(
        x[mask_hi],
        1.0 / x[mask_hi],
        color=OCHRE,
        linewidth=1.35,
        linestyle=":",
        label=heb(r"גבול אינרציאלי $1/(\omega\tau)$"),
    )

    # Mark crossover point w*tau = 1, Re = Im = 0.5
    ax.scatter([1.0], [0.5], color=SLATE, edgecolor="white", s=40, zorder=5)
    ax.annotate(
        heb(r"נקודת מעבר $\omega\tau = 1$"),
        xy=(1.0, 0.5),
        xytext=(1.7, 0.67),
        fontsize=9.0,
        color=SLATE,
        arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=1.0, shrinkB=6),
    )

    # Regime text labels in open whitespace
    ax.text(
        0.105,
        0.22,
        heb("משטר דיסיפטיבי\n") + r"$\omega\tau \ll 1:\; \sigma \approx \sigma_D$",
        fontsize=8.8,
        color=NAVY,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.8),
    )
    ax.text(
        8.5,
        0.48,
        heb("משטר אינרציאלי\n") + r"$\omega\tau \gg 1:\; \sigma \approx \frac{i e^2 n}{m\omega}$",
        fontsize=8.8,
        color=OCHRE,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.8),
    )

    ax.set_xscale("log")
    ticks = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0]
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_major_formatter(FixedFormatter(["0.05", "0.1", "0.2", "0.5", "1", "2", "5", "10", "20"]))
    ax.xaxis.set_minor_locator(FixedLocator([]))

    ax.set_xlim(x[0], x[-1])
    ax.set_ylim(-0.02, 1.12)
    ax.set_xlabel(heb(r"תדירות חסרת ממד $\omega\tau$"))
    ax.set_ylabel(heb(r"מוליכות מנורמלת $\sigma(\omega)/\sigma_D$"))
    ax.set_title(heb(r"המוליכות הדינמית במודל דרודה: $\sigma(\omega) = \sigma_D / (1 - i\omega\tau)$"))
    ax.grid(True, which="major", color="#E2E8F0", linewidth=0.6)
    ax.legend(loc="upper right", frameon=True, framealpha=0.94, fontsize=8.4)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    out_path = Path(__file__).resolve().with_suffix(".pdf")
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
