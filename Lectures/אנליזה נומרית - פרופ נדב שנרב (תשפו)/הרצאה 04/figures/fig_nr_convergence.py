from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 2.85), dpi=150)

# --- Panel (a): Convergence comparison on cos(x) - x = 0 ---
f = lambda x: np.cos(x) - x
df = lambda x: -np.sin(x) - 1.0
x_star = 0.7390851332151607

# Bisection on [0, 1]
a, b = 0.0, 1.0
bis_n, bis_e = [], []
for n in range(1, 21):
    m = 0.5 * (a + b)
    bis_n.append(n)
    bis_e.append(max(abs(m - x_star), 1e-16))
    if f(a) * f(m) < 0:
        b = m
    else:
        a = m

# Secant from x0=0, x1=1
x0, x1 = 0.0, 1.0
sec_n, sec_e = [0], [abs(x1 - x_star)]
for n in range(1, 8):
    denom = f(x1) - f(x0)
    if abs(denom) < 1e-16:
        break
    x2 = x1 - f(x1) * (x1 - x0) / denom
    err = abs(x2 - x_star)
    if err < 1e-16:
        sec_n.append(n)
        sec_e.append(1e-16)
        break
    sec_n.append(n)
    sec_e.append(err)
    x0, x1 = x1, x2

# Newton-Raphson from x0=1.0 (reaches machine accuracy at n=4)
xn = 1.0
nr_n, nr_e = [0], [abs(xn - x_star)]
for n in range(1, 7):
    xn = xn - f(xn) / df(xn)
    err = abs(xn - x_star)
    if err < 1e-16:
        nr_n.append(n)
        nr_e.append(1e-16)
        break
    nr_n.append(n)
    nr_e.append(err)

ax1.semilogy(bis_n, bis_e, "o-", color=NAVY, lw=1.4, ms=3.5, label=heb("ביסקציה"))
ax1.semilogy(sec_n, sec_e, "s-", color=OCHRE, lw=1.4, ms=3.8, label=heb("מיתר"))
ax1.semilogy(nr_n, nr_e, "D-", color=BURGUNDY, lw=1.5, ms=3.8, label=heb("ניוטון–רפסון"))

ax1.set_xlim(0, 20.5)
ax1.set_ylim(5e-17, 2.0)
ax1.set_yticks([1e0, 1e-4, 1e-8, 1e-12, 1e-16])
ax1.set_xlabel(heb("מספר צעדים $n$"))
ax1.set_ylabel(heb("שגיאה $|x_n - x^*|$"))
ax1.set_title(heb("(a) קצב התכנסות עבור $\\cos x = x$"))
ax1.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.3)
ax1.grid(True, which="major", alpha=0.25)

# --- Panel (b): Newton-Raphson overshoot near f'(x) ~ 0 ---
f_bad = lambda x: 0.2 * x**3 + 1.0
df_bad = lambda x: 0.6 * x**2
xb = np.linspace(-3.4, 1.8, 300)
ax2.axhline(0, color=SLATE, lw=0.8, zorder=1)
ax2.plot(xb, f_bad(xb), color=NAVY, lw=1.8, label=heb("$f(x)=\\frac{1}{5}x^3+1$"), zorder=3)

x0_b = 0.65
y0_b = f_bad(x0_b)
m0_b = df_bad(x0_b)
x_tan = np.linspace(-3.35, 1.3, 60)
ax2.plot(x_tan, y0_b + m0_b * (x_tan - x0_b), color=BURGUNDY, lw=1.35, ls="--",
         label=heb("משיק ליד $f'\\approx 0$"), zorder=4)
ax2.scatter([x0_b], [y0_b], color=BURGUNDY, s=26, zorder=5)
r_bad = -5.0**(1.0 / 3.0)
ax2.scatter([r_bad], [0], color=OCHRE, s=28, zorder=6)

ax2.text(x0_b + 0.08, y0_b - 0.42, "$x_0$", color=BURGUNDY, fontsize=9.5)
ax2.text(r_bad + 0.12, -0.46, "$x^*$", color=OCHRE, fontsize=9.5)
ax2.annotate(
    heb("חריגה רחוקה"),
    xy=(-3.25, 0.04),
    xytext=(-2.20, 1.55),
    color=BURGUNDY,
    fontsize=8.5,
    ha="center",
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.0, shrinkB=6),
)

ax2.set_xlim(-3.45, 1.85)
ax2.set_ylim(-2.2, 2.3)
ax2.set_xlabel("$x$")
ax2.set_ylabel("$f(x)$")
ax2.set_title(heb("(b) קפיצה גדולה ליד $f'(x)\\approx 0$"))
ax2.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.0)
ax2.grid(True, alpha=0.22)

fig.align_xlabels()
fig.tight_layout(w_pad=1.6)
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.1)
plt.close(fig)
