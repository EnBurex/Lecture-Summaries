from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, NullFormatter
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

# Exact CODATA constants
e = 1.602176634e-19
hbar = 1.054571817e-34
m_e = 9.1093837015e-31
m_p = 1.67262192369e-27
u_kg = 1.66053906660e-27
m_Ag = 107.8682 * u_kg
mu_B = e * hbar / (2.0 * m_e)

D = 0.05      # Magnet length: 5 cm
v0 = 500.0    # Thermal beam speed: 500 m/s

grad_B = np.logspace(0, 3, 300)  # 1 to 1000 T/m
alpha_H_mrad = (mu_B * grad_B * D / (m_p * v0**2)) * 1e3
alpha_Ag_mrad = (mu_B * grad_B * D / (m_Ag * v0**2)) * 1e3

fig, ax = plt.subplots(figsize=(6.0, 3.6))

ax.loglog(grad_B, alpha_H_mrad, color=NAVY, lw=2.0,
          label=heb(r"אטום מימן ($m \approx m_p$)"))
ax.loglog(grad_B, alpha_Ag_mrad, color=BURGUNDY, lw=2.0, ls="--",
          label=heb(r"אטום כסף ($m_{\mathrm{Ag}} \approx 108\,m_p$)"))

# Highlight lecture benchmark point: grad B = 1 T/m for H
g_ref = 1.0
a_H_ref = (mu_B * g_ref * D / (m_p * v0**2)) * 1e3
ax.scatter([g_ref], [a_H_ref], color=NAVY, s=42, zorder=5)
ax.annotate(
    heb(r"אומדן ההרצאה") + "\n" + r"($\partial B/\partial z = 1\,\mathrm{T/m}$)",
    xy=(g_ref, a_H_ref),
    xytext=(1.6, 0.24),
    fontsize=9.0,
    color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.1, shrinkB=6),
    ha="left",
    va="center",
)

# Highlight typical 1922 Ag regime: grad B ~ 200 T/m
g_sg = 200.0
a_Ag_sg = (mu_B * g_sg * D / (m_Ag * v0**2)) * 1e3
ax.scatter([g_sg], [a_Ag_sg], color=BURGUNDY, s=42, zorder=5)
ax.annotate(
    heb(r"משטר ניסוי שטרן–גרלך (כסף)"),
    xy=(g_sg, a_Ag_sg),
    xytext=(95.0, 0.085),
    fontsize=9.2,
    color=BURGUNDY,
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.1, shrinkB=6),
    ha="center",
    va="center",
)

# Shaded measurable band (~ 1 mrad to 10 mrad)
ax.axhspan(1.0, 10.0, color=OCHRE, alpha=0.12, zorder=0)
ax.text(
    24.0, 3.2,
    heb(r"תחום הסטה מדיד ($1$–$10\,\mathrm{mrad}$)"),
    color=OCHRE, fontsize=9.0, ha="center", va="center",
)

ax.set_xlim(0.8, 1200)
ax.set_ylim(5e-3, 2e3)
ax.xaxis.set_major_locator(LogLocator(base=10.0, numticks=5))
ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=7))
ax.xaxis.set_minor_formatter(NullFormatter())
ax.yaxis.set_minor_formatter(NullFormatter())

ax.set_xlabel(heb(r"גרדיאנט השדה המגנטי $\partial B/\partial z\;[\mathrm{T/m}]$"))
ax.set_ylabel(heb(r"זווית ההסטה $\Delta\alpha\;[\mathrm{mrad}]$"))
ax.set_title(heb(r"זווית ההסטה בניסוי שטרן–גרלך ($D = 5\,\mathrm{cm},\; v_0 = 500\,\mathrm{m/s}$)"))
ax.grid(True, which="major", color=SLATE, alpha=0.25, ls=":")
ax.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor=SLATE)

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
print("Saved:", out_path)
