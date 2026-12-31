"""Figure 2: Trained XOR network continuous output surface and narrow-valley GD zig-zag."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE, NAVY_BG

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=3.05)

# --- Train real 2-2-1 sigmoid XOR network (exact GD, eta=1.0, 12000 epochs) ---
rng = np.random.default_rng(7)
W = rng.normal(0.0, 1.5, size=(2, 2))  # W[j, i] = w_{ij}
b = rng.normal(0.0, 0.5, size=2)
v = rng.normal(0.0, 1.5, size=2)
c = 0.0

X_xor = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
y_xor = np.array([0.0, 1.0, 1.0, 0.0])

sig = lambda u: 1.0 / (1.0 + np.exp(-np.clip(u, -40.0, 40.0)))

eta = 0.8
for _ in range(12000):
    A = X_xor @ W.T + b        # (4, 2)
    h = sig(A)                 # (4, 2)
    D = h @ v + c              # (4,)
    z = sig(D)                 # (4,)
    d_out = 2.0 * (z - y_xor) * z * (1.0 - z)          # (4,)
    d_hid = np.outer(d_out, v) * h * (1.0 - h)         # (4, 2)
    W -= eta * (d_hid.T @ X_xor)
    b -= eta * d_hid.sum(axis=0)
    v -= eta * (d_out @ h)
    c -= eta * d_out.sum()

final_loss = float(np.sum((sig(sig(X_xor @ W.T + b) @ v + c) - y_xor) ** 2))
print(f"XOR trained final loss: {final_loss:.6e}")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.0))
fig.subplots_adjust(wspace=0.52)

# --- Panel (a): Learned continuous surface z(x1, x2) ---
gx = np.linspace(-0.18, 1.18, 220)
gy = np.linspace(-0.18, 1.18, 220)
XX, YY = np.meshgrid(gx, gy)
pts = np.column_stack([XX.ravel(), YY.ravel()])
ZZ = sig(sig(pts @ W.T + b) @ v + c).reshape(XX.shape)

cmap = LinearSegmentedColormap.from_list("navy_ochre", [NAVY_BG, "#D7E3F0", "#F7E6D5", "#E8B98A", "#C06C28"])
cf = ax1.contourf(XX, YY, ZZ, levels=np.linspace(0.0, 1.0, 21), cmap=cmap, alpha=0.92)
cs = ax1.contour(XX, YY, ZZ, levels=[0.5], colors=[NAVY], linewidths=1.5, linestyles="--")
ax1.clabel(cs, fmt={0.5: r"$z=0.5$"}, fontsize=8.2, inline=True)

# Plot 4 XOR corners
for (x1, x2), yv in zip(X_xor, y_xor):
    if yv > 0.5:
        ax1.scatter([x1], [x2], color=BURGUNDY, edgecolor="white", linewidth=1.0, s=64, zorder=6)
        ax1.text(x1 + (0.04 if x1 < 0.5 else -0.15), x2 + (0.07 if x2 < 0.5 else -0.12),
                 r"$1$", color=BURGUNDY, fontsize=9.5, fontweight="bold")
    else:
        ax1.scatter([x1], [x2], color=NAVY, edgecolor="white", linewidth=1.0, s=64, zorder=6)
        ax1.text(x1 + (0.05 if x1 < 0.5 else -0.14), x2 + (0.06 if x2 < 0.5 else -0.13),
                 r"$0$", color=NAVY, fontsize=9.5, fontweight="bold")

cbar = fig.colorbar(cf, ax=ax1, fraction=0.042, pad=0.025, ticks=[0.0, 0.5, 1.0])
cbar.ax.tick_params(labelsize=7.8)
cbar.set_label(heb(r"פלט $z(x_1, x_2)$"), fontsize=8.4, labelpad=3)

ax1.set_xlim(-0.18, 1.18)
ax1.set_ylim(-0.18, 1.18)
ax1.set_xticks([0, 1])
ax1.set_yticks([0, 1])
ax1.set_xlabel(heb(r"קלט $x_1$"))
ax1.set_ylabel(heb(r"קלט $x_2$"))
ax1.set_title(heb(r"(a) משטח הפלט של רשת $\mathrm{XOR}$"))

# --- Panel (b): Narrow elongated valley GD zig-zag ---
# Rotated anisotropic quadratic L(u, v) = 0.5 * (u_rot^2 + 18 * v_rot^2)
angle = np.deg2rad(16.0)
ca, sa = np.cos(angle), np.sin(angle)
R = np.array([[ca, -sa], [sa, ca]])
H = R @ np.diag([1.0, 18.0]) @ R.T

t1 = np.linspace(-2.6, 2.2, 220)
t2 = np.linspace(-1.4, 1.4, 220)
T1, T2 = np.meshgrid(t1, t2)
L_grid = 0.5 * (H[0, 0] * T1**2 + 2.0 * H[0, 1] * T1 * T2 + H[1, 1] * T2**2)

levels = [0.12, 0.45, 1.1, 2.2, 3.8, 6.0, 9.0]
ax2.contour(T1, T2, L_grid, levels=levels, colors=NAVY, linewidths=0.95, alpha=0.65)

# Run GD with eta slightly below 2/lambda_max (= 2/18 = 0.111) to show zig-zag
theta = np.array([-2.2, -0.35])
traj = [theta.copy()]
eta_v = 0.098
for _ in range(18):
    grad = H @ theta
    theta = theta - eta_v * grad
    traj.append(theta.copy())
traj = np.array(traj)

ax2.plot(traj[:, 0], traj[:, 1], color=BURGUNDY, linewidth=1.45, marker="o",
         markersize=3.0, zorder=5, label=heb("מסלול ירידת גרדיאנט"))
ax2.scatter([0.0], [0.0], color=OCHRE, marker="*", s=95, zorder=7,
            edgecolor="black", linewidth=0.5, label=heb("מינימום"))

ax2.annotate(
    heb("זגזוג לרוחב העמק"),
    xy=(traj[3, 0], traj[3, 1]), xytext=(-1.92, 0.98),
    fontsize=8.3, color=BURGUNDY,
    bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.2),
    arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=0.9, shrinkA=2, shrinkB=6),
)

ax2.set_xlim(-2.55, 2.0)
ax2.set_ylim(-1.35, 1.35)
ax2.set_xlabel(heb(r"פרמטר $\theta_1$"))
ax2.set_ylabel(heb(r"פרמטר $\theta_2$"))
ax2.set_title(heb(r"(b) זגזוג בעמק צר וארוך"))
ax2.grid(True)
ax2.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=7.8)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
