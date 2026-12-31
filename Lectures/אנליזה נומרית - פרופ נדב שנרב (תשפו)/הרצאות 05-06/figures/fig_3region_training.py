"""Figure 5: Real 2-3-3 ReLU+Softmax+Cross-Entropy network trained via exact backprop."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

setup_hebrew_mpl(font_size=10.0, fig_width=6.4, fig_height=2.82)

# --- Generate 300 random points in [-2, 2]^2 split by two parallel lines ---
rng = np.random.default_rng(42)
N = 300
X = rng.uniform(-2.0, 2.0, size=(N, 2))
# Region 1 (below lower line): x2 < x1 - 0.8 -> class 0
# Region 2 (between lines): x1 - 0.8 <= x2 <= x1 + 0.8 -> class 1
# Region 3 (above upper line): x2 > x1 + 0.8 -> class 2
diff = X[:, 1] - X[:, 0]
labels = np.where(diff < -0.8, 0, np.where(diff <= 0.8, 1, 2))
Y_oh = np.eye(3)[labels]

# Initialize 2-3-3 network parameters (21 parameters total)
W = rng.normal(0.0, 0.6, size=(3, 2))  # W[j, i] = w_{ij}
b = np.zeros(3)
Q = rng.normal(0.0, 0.6, size=(3, 3))  # Q[j, i] = Q_{ij}
c = np.zeros(3)

eta = 0.1
n_epochs = 3000
loss_hist = np.empty(n_epochs)

for ep in range(n_epochs):
    # Forward pass
    A = X @ W.T + b                       # (N, 3)
    h = np.maximum(0.0, A)                # (N, 3)
    B = h @ Q.T + c                       # (N, 3)
    B_shift = B - B.max(axis=1, keepdims=True)
    expB = np.exp(B_shift)
    P = expB / expB.sum(axis=1, keepdims=True)
    loss_hist[ep] = -np.mean(np.sum(Y_oh * np.log(P + 1e-12), axis=1))

    # Backward pass (mean gradient over N samples)
    alpha = (P - Y_oh) / N                # (N, 3)
    dQ = alpha.T @ h                      # (3, 3) matching Q[j, i] = Q_{ij}
    dc = alpha.sum(axis=0)                # (3,)
    beta = (alpha @ Q) * (A > 0.0)        # (N, 3) = (M @ alpha) per sample
    dW = beta.T @ X                       # (3, 2) matching W[j, i] = w_{ij}
    db = beta.sum(axis=0)                 # (3,)

    # Gradient descent update
    W -= eta * dW
    b -= eta * db
    Q -= eta * dQ
    c -= eta * dc

# Evaluate final accuracy
A = X @ W.T + b
P_final = np.exp(np.maximum(0.0, A) @ Q.T + c)
preds = np.argmax(P_final, axis=1)
acc = 100.0 * np.mean(preds == labels)
print(f"3-region classifier: final loss={loss_hist[-1]:.4f}, train accuracy={acc:.1f}%")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.82))
fig.subplots_adjust(wspace=0.30)

# --- Panel (a): Learned decision regions + data points + true parallel lines ---
gx = np.linspace(-2.05, 2.05, 260)
gy = np.linspace(-2.05, 2.05, 260)
XX, YY = np.meshgrid(gx, gy)
grid_pts = np.column_stack([XX.ravel(), YY.ravel()])
Ag = grid_pts @ W.T + b
Bg = np.maximum(0.0, Ag) @ Q.T + c
pred_grid = np.argmax(Bg, axis=1).reshape(XX.shape)

bg_cmap = ListedColormap(["#D9E4F2", "#FCEADB", "#F4D9DB"])
ax1.contourf(XX, YY, pred_grid, levels=[-0.5, 0.5, 1.5, 2.5], cmap=bg_cmap, alpha=0.85)

# Plot true boundary lines
x_line = np.linspace(-2.1, 2.1, 100)
ax1.plot(x_line, x_line - 0.8, color=NAVY, linestyle="--", linewidth=1.2, alpha=0.85)
ax1.plot(x_line, x_line + 0.8, color=BURGUNDY, linestyle="--", linewidth=1.2, alpha=0.85)

# Scatter points (subset slightly for crispness or all 300 small)
styles = [
    (0, NAVY, "^", heb("אזור 1")),
    (1, OCHRE, "o", heb("אזור 2")),
    (2, BURGUNDY, "s", heb("אזור 3")),
]
for cls_id, col, mk, lbl in styles:
    mask = labels == cls_id
    ax1.scatter(X[mask, 0], X[mask, 1], color=col, marker=mk, s=13, alpha=0.85,
                edgecolor="white", linewidth=0.3, label=lbl, zorder=5)

ax1.set_xlim(-2.0, 2.0)
ax1.set_ylim(-2.0, 2.0)
ax1.set_xticks([-2, -1, 0, 1, 2])
ax1.set_yticks([-2, -1, 0, 1, 2])
ax1.set_xlabel(r"$x_1$")
ax1.set_ylabel(r"$x_2$")
ax1.set_title(heb("(a) אזורי המיון שנלמדו ברשת"))
ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.6, handletextpad=0.3)

# --- Panel (b): Mean Cross-Entropy Loss vs Epochs ---
epochs = np.arange(1, n_epochs + 1)
ax2.plot(epochs, loss_hist, color=BURGUNDY, linewidth=1.8)

ax2.set_xlim(0, n_epochs)
ax2.set_ylim(0.0, max(1.2, loss_hist[0] * 1.08))
ax2.set_xticks([0, 1000, 2000, 3000])
ax2.set_xlabel(heb(r"מספר צעדי אימון ($\mathrm{epochs}$)"))
ax2.set_ylabel(heb(r"הפסד ממוצע $L$"))
ax2.set_title(heb(r"(b) דעיכת ההפסד באימון ($\eta = 0.1$)"))
ax2.grid(True)

# Add small log-epoch inset to mirror the lecturer's remark at 01:17:20
ax_ins = ax2.inset_axes([0.44, 0.44, 0.51, 0.47])
ax_ins.plot(epochs, loss_hist, color=NAVY, linewidth=1.35)
ax_ins.set_xscale("log")
ax_ins.set_xlim(1, n_epochs)
ax_ins.set_ylim(0.0, max(1.2, loss_hist[0] * 1.08))
ax_ins.set_xlabel(heb(r"$\mathrm{epochs}$ (לוג)"), fontsize=7.3, labelpad=1.5)
ax_ins.set_ylabel(r"$L$", fontsize=7.5, labelpad=1.5)
ax_ins.tick_params(labelsize=6.8)
ax_ins.grid(True, linewidth=0.4)

fig.align_xlabels()
out = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print(f"Saved {out}")
