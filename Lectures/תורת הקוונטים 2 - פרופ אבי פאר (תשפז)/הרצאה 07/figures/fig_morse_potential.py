from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

# Morse potential parameters (illustrative diatomic molecule, e.g. H2-like in reduced units)
De = 1.0
a = 1.15
R0 = 1.4
hbar_omega = 0.28  # chosen so ~7 bound levels clearly illustrate crowding

R = np.linspace(0.55, 5.2, 600)
V_morse = De * (1.0 - np.exp(-a * (R - R0))) ** 2 - De

# Harmonic approximation around R0: V_harm(R) = -De + (1/2) * k * (R - R0)^2, k = 2 * De * a^2
k_eff = 2.0 * De * a ** 2
R_harm = np.linspace(0.68, 2.35, 300)
V_harm = -De + 0.5 * k_eff * (R_harm - R0) ** 2

# Exact Morse vibrational levels: E_v = -De + hbar*w*(v+1/2) - (hbar*w)^2/(4*De) * (v+1/2)^2
v_max = int(np.floor(2.0 * De / hbar_omega - 0.5))
levels = []
for v in range(v_max + 1):
    Ev = -De + hbar_omega * (v + 0.5) - (hbar_omega ** 2) / (4.0 * De) * (v + 0.5) ** 2
    if Ev < -0.015:
        # Classical turning points: (1 - exp(-a(R-R0)))^2 = (Ev + De)/De
        s = np.sqrt((Ev + De) / De)
        r_left = R0 - np.log(1.0 + s) / a
        r_right = R0 - np.log(1.0 - s) / a
        levels.append((v, Ev, r_left, r_right))

fig, ax = plt.subplots(figsize=(6.0, 3.85))

# Dissociation asymptote V = 0
ax.axhline(0.0, color=SLATE, linestyle=":", linewidth=1.1, zorder=1)
ax.axvline(R0, ymin=0.08, ymax=0.22, color=SLATE, linestyle="--", linewidth=0.9, zorder=1)

# Plot potentials
ax.plot(R, V_morse, color=NAVY, linewidth=2.1, label=heb("פוטנציאל מולקולרי $V(R)$"), zorder=4)
ax.plot(
    R_harm,
    V_harm,
    color=BURGUNDY,
    linestyle="--",
    linewidth=1.7,
    label=heb("קירוב הרמוני $V_0(R)$ סביב $R_0$"),
    zorder=5,
)

# Fill anharmonic deviation lightly near right shoulder
R_fill = np.linspace(R0, 2.25, 200)
V_m_f = De * (1.0 - np.exp(-a * (R_fill - R0))) ** 2 - De
V_h_f = -De + 0.5 * k_eff * (R_fill - R0) ** 2
ax.fill_between(R_fill, V_m_f, V_h_f, color=OCHRE, alpha=0.14, zorder=2)

# Plot vibrational levels
for idx, (v, Ev, rl, rr) in enumerate(levels):
    lbl = heb("רמות ויברציוניות (מצטופפות)") if idx == 0 else None
    ax.hlines(Ev, rl, rr, color=OCHRE, linewidth=1.35, zorder=3, label=lbl)

# Mark R0 inside plot above bottom spine and minimum point
ax.scatter([R0], [-De], color=NAVY, s=26, zorder=6)
ax.text(R0, -1.19, r"$R_0$", ha="center", va="bottom", fontsize=10.5, color=SLATE)

# Concise annotations with short arrows in open whitespace
ax.annotate(
    heb("דחייה קולונית\nבטווח קצר"),
    xy=(0.74, 0.25),
    xytext=(1.08, 0.50),
    ha="center",
    va="center",
    fontsize=9.5,
    color=NAVY,
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0, shrinkB=6),
)

ax.annotate(
    heb("סף פירוק\n(אטומים בלתי תלויים)"),
    xy=(4.35, 0.0),
    xytext=(4.15, 0.36),
    ha="center",
    va="center",
    fontsize=9.5,
    color=SLATE,
    arrowprops=dict(arrowstyle="->", color=SLATE, lw=1.0, shrinkB=6),
)

ax.annotate(
    heb("סטייה אנהרמונית\n$V_{\\mathrm{pert}}$"),
    xy=(2.05, -0.35),
    xytext=(3.55, -0.45),
    ha="center",
    va="center",
    fontsize=9.5,
    color=OCHRE,
    arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.0, shrinkB=6),
)

ax.set_xlim(0.55, 5.15)
ax.set_ylim(-1.22, 0.72)
ax.set_xlabel(heb("המרחק הבין-גרעיני $R$"))
ax.set_ylabel(heb("אנרגיה פוטנציאלית $V(R)$"))
ax.set_title(heb("פוטנציאל ויברציוני במולקולה דו-אטומית והקירוב ההרמוני"), pad=10)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(True, alpha=0.22, linestyle=":", color=SLATE)
ax.legend(loc="lower right", frameon=True, framealpha=0.95, edgecolor=SLATE, fontsize=9.2)

out_path = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_path, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
