from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import fsolve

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

# Dimensionless 1-loop RG flow equations (r_tilde = r/Lambda^2, u_tilde = 3 K_d Lambda^(d-4) u):
def rg_rhs(u, r, d):
    dr = 2.0 * r + u / (1.0 + r)
    du = (4.0 - d) * u - 3.0 * (u ** 2) / ((1.0 + r) ** 2)
    return du, dr

def integrate_traj(u0, r0, d, l_max=2.5, n=500, direction=1.0):
    dt = direction * l_max / n
    us, rs = [u0], [r0]
    u, r = u0, r0
    for _ in range(n):
        du1, dr1 = rg_rhs(u, r, d)
        du2, dr2 = rg_rhs(u + 0.5*dt*du1, r + 0.5*dt*dr1, d)
        du3, dr3 = rg_rhs(u + 0.5*dt*du2, r + 0.5*dt*dr2, d)
        du4, dr4 = rg_rhs(u + dt*du3, r + dt*dr3, d)
        u = u + (dt/6.0)*(du1 + 2*du2 + 2*du3 + du4)
        r = r + (dt/6.0)*(dr1 + 2*dr2 + 2*dr3 + dr4)
        if not (-0.005 <= u <= 0.65 and -0.45 <= r <= 0.45):
            break
        us.append(u)
        rs.append(r)
    return np.array(us), np.array(rs)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.15), gridspec_kw={"wspace": 0.28})

U, R = np.meshgrid(np.linspace(0.0, 0.52, 26), np.linspace(-0.34, 0.34, 26))

# --- Panel (a): d = 5 > d_uc = 4 ---
d1 = 5.0
dU1, dR1 = rg_rhs(U, R, d1)
ax1.streamplot(U, R, dU1, dR1, color="#A8B4C0", linewidth=0.95, density=1.05, arrowsize=0.95)

# Critical separatrix for d = 5: backward from near (0,0) along e2 = (3, -1)
u_sep1, r_sep1 = integrate_traj(0.004, -0.004/3.0, d1, l_max=5.0, n=1000, direction=-1.0)
ax1.plot(u_sep1, r_sep1, color=OCHRE, lw=2.3, label="Critical separatrix")
idx1 = len(u_sep1) // 2
ax1.annotate("", xy=(u_sep1[idx1-14], r_sep1[idx1-14]), xytext=(u_sep1[idx1], r_sep1[idx1]),
             arrowprops=dict(arrowstyle="->,head_width=0.28,head_length=0.38", color=OCHRE, lw=2.0), zorder=5)

# Highlighted trajectories above and below separatrix
for (u0, r0, col) in [(0.42, -0.05, NAVY), (0.42, -0.20, BURGUNDY)]:
    ut, rt = integrate_traj(u0, r0, d1, l_max=2.0, n=400, direction=1.0)
    ax1.plot(ut, rt, color=col, lw=1.9)
    k = max(2, len(ut)//3)
    ax1.annotate("", xy=(ut[k+6], rt[k+6]), xytext=(ut[k], rt[k]),
                 arrowprops=dict(arrowstyle="->,head_width=0.24,head_length=0.34", color=col, lw=1.7), zorder=5)

ax1.axhline(0, color=SLATE, lw=0.8, ls=":")
ax1.axvline(0, color=SLATE, lw=1.0)
ax1.plot(0, 0, "o", color=NAVY, ms=8.0, zorder=6, label="Gaussian FP $(0,0)$")

for y0, dy in [(0.08, 0.08), (-0.08, -0.08)]:
    ax1.annotate("", xy=(0.0, y0+dy), xytext=(0.0, y0),
                 arrowprops=dict(arrowstyle="->,head_width=0.25,head_length=0.35", color=NAVY, lw=1.7), zorder=6)

ax1.text(0.03, 0.24, "Disordered phase\n" + r"($\tilde{r} \to +\infty$)", fontsize=8.7, color=NAVY,
         bbox=dict(facecolor="white", edgecolor="none", alpha=0.86, pad=1.8))
ax1.text(0.22, -0.30, "Ordered phase\n" + r"($\tilde{r} \to -\infty$)", fontsize=8.7, color=BURGUNDY,
         bbox=dict(facecolor="white", edgecolor="none", alpha=0.86, pad=1.8))

ax1.set_xlim(-0.025, 0.50)
ax1.set_ylim(-0.34, 0.34)
ax1.set_xlabel(r"Dimensionless coupling $\tilde{u}$")
ax1.set_ylabel(r"Dimensionless mass $\tilde{r} = r / \Lambda^2$")
ax1.set_title(r"(a) $d > d_{\mathrm{uc}} = 4$ ($d = 5$): Gaussian FP is a saddle", fontsize=10.3, pad=8)
ax1.legend(loc="upper right", fontsize=8.2, frameon=True, facecolor="white", framealpha=0.94, edgecolor="#D0D5DC")

# --- Panel (b): d = 4 - eps (eps = 0.6, d = 3.4) ---
d2 = 3.4
dU2, dR2 = rg_rhs(U, R, d2)
ax2.streamplot(U, R, dU2, dR2, color="#A8B4C0", linewidth=0.95, density=1.05, arrowsize=0.95)

# Exact Wilson-Fisher fixed point for d = 3.4
sol = fsolve(lambda x: rg_rhs(x[0], x[1], d2), [0.2, -0.1])
u_wf, r_wf = sol[0], sol[1]

# Compute stable eigenvector of WF FP via numerical Jacobian
eps_fd = 1e-6
J_wf = np.array([
    [(rg_rhs(u_wf+eps_fd, r_wf, d2)[0] - rg_rhs(u_wf-eps_fd, r_wf, d2)[0])/(2*eps_fd),
     (rg_rhs(u_wf, r_wf+eps_fd, d2)[0] - rg_rhs(u_wf, r_wf-eps_fd, d2)[0])/(2*eps_fd)],
    [(rg_rhs(u_wf+eps_fd, r_wf, d2)[1] - rg_rhs(u_wf-eps_fd, r_wf, d2)[1])/(2*eps_fd),
     (rg_rhs(u_wf, r_wf+eps_fd, d2)[1] - rg_rhs(u_wf, r_wf-eps_fd, d2)[1])/(2*eps_fd)],
])
evals, evecs = np.linalg.eig(J_wf)
stab_idx = np.argmin(evals.real)
v_stab = evecs[:, stab_idx].real
if v_stab[0] < 0:
    v_stab = -v_stab

# Left branch of exact separatrix: integrate BACKWARD from WF FP toward Gaussian FP (0,0)
u_s2a, r_s2a = integrate_traj(u_wf - 0.002*v_stab[0], r_wf - 0.002*v_stab[1], d2, l_max=14.0, n=2500, direction=-1.0)
ax2.plot(u_s2a, r_s2a, color=OCHRE, lw=2.3, label="Critical separatrix")
# Since u_s2a goes backward (from WF to 0), forward flow is decreasing index
ka = int(len(u_s2a) * 0.25)
ax2.annotate("", xy=(u_s2a[ka-20], r_s2a[ka-20]), xytext=(u_s2a[ka], r_s2a[ka]),
             arrowprops=dict(arrowstyle="->,head_width=0.28,head_length=0.38", color=OCHRE, lw=2.0), zorder=5)

# Right branch of exact separatrix: integrate BACKWARD from WF FP outward to right
u_s2b, r_s2b = integrate_traj(u_wf + 0.003*v_stab[0], r_wf + 0.003*v_stab[1], d2, l_max=8.0, n=1200, direction=-1.0)
ax2.plot(u_s2b, r_s2b, color=OCHRE, lw=2.3)
kb = len(u_s2b) // 2
ax2.annotate("", xy=(u_s2b[kb-18], r_s2b[kb-18]), xytext=(u_s2b[kb], r_s2b[kb]),
             arrowprops=dict(arrowstyle="->,head_width=0.28,head_length=0.38", color=OCHRE, lw=2.0), zorder=5)

# Unstable manifold of WF FP (upward to disordered, downward to ordered)
u_up, r_up = integrate_traj(u_wf, r_wf + 0.012, d2, l_max=2.0, n=400, direction=1.0)
ax2.plot(u_up, r_up, color=NAVY, lw=1.8)
u_dn, r_dn = integrate_traj(u_wf, r_wf - 0.012, d2, l_max=2.0, n=400, direction=1.0)
ax2.plot(u_dn, r_dn, color=BURGUNDY, lw=1.8)
for (ut, rt, col) in [(u_up, r_up, NAVY), (u_dn, r_dn, BURGUNDY)]:
    k = len(ut) // 2
    ax2.annotate("", xy=(ut[k+8], rt[k+8]), xytext=(ut[k], rt[k]),
                 arrowprops=dict(arrowstyle="->,head_width=0.24,head_length=0.34", color=col, lw=1.7), zorder=5)

ax2.axhline(0, color=SLATE, lw=0.8, ls=":")
ax2.axvline(0, color=SLATE, lw=1.0)
ax2.plot(0, 0, "o", color=NAVY, mfc="white", mew=2.0, ms=8.0, zorder=6, label="Unstable Gaussian FP")
ax2.plot(u_wf, r_wf, "o", color=BURGUNDY, ms=8.2, zorder=7, label="Wilson\u2013Fisher FP")

ax2.annotate("Wilson\u2013Fisher\n" + r"FP ($\tilde{u}_*>0, \tilde{r}_*<0$)",
             xy=(u_wf, r_wf), xytext=(0.24, -0.29),
             fontsize=8.6, color=BURGUNDY, fontweight="bold",
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.88, pad=1.8),
             arrowprops=dict(arrowstyle="->", color=BURGUNDY, lw=1.1))

ax2.set_xlim(-0.025, 0.50)
ax2.set_ylim(-0.34, 0.34)
ax2.set_xlabel(r"Dimensionless coupling $\tilde{u}$")
ax2.set_ylabel(r"Dimensionless mass $\tilde{r} = r / \Lambda^2$")
ax2.set_title(r"(b) $d = 4 - \varepsilon < 4$ ($\varepsilon = 0.6$): Wilson" + "\u2013" + "Fisher FP emerges", fontsize=10.3, pad=8)
ax2.legend(loc="upper right", fontsize=8.2, frameon=True, facecolor="white", framealpha=0.94, edgecolor="#D0D5DC")

fig.align_xlabels()
out_pdf = Path(__file__).resolve().with_suffix(".pdf")
fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.1)
print(f"Saved {out_pdf} (WF FP at u={u_wf:.4f}, r={r_wf:.4f})")
