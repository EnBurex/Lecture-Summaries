# Silent Corrections Log — Superconductivity, Lecture 7 (2.7.2024)

All genuine slips of the tongue, board typos, missing numerical/algebraic factors, and handwritten-note typos confirmed by cross-checking keyframes, transcript, course conventions (Lectures 2, 5, and 6), and explicit derivations are logged below. Every item is presented silently in its exact, corrected form in `summary.tex`.

---

## 1. Constant-of-Motion Sign & Spoken Slips in the $\kappa = 1/\sqrt{2}$ Surface-Energy Proof
- **Timestamps:** `00:11:14`, `00:15:42` (also `notes/Lecture 6 - The Ginsburg-Landau Theory.pdf`, p. 14)
- **Original:**
  - In speech at `00:11:14`, the lecturer stated $f' = \frac{1}{2}af$ without the minus sign (whereas on the board, `kf_006`, he correctly wrote $f' = -\frac{1}{2}af$).
  - In the handwritten notes (`Lecture 6`, p. 14), rearranging $4(f')^2 + (2 - a^2)f^2 - f^4 + (a')^2 = 1$ contained a sign typo: $(1 - f^2)^2 = 4(f')^2 + a^2 f^2 + (a')^2 \implies 4(f')^2 + a^2 f^2 = 0$.
  - At `00:15:42`, a brief spoken slip said "vanishes at $\kappa = 2$" instead of $\kappa = 1/\sqrt{2}$ (board correctly showed $\kappa = 1/\sqrt{2}$).
- **Applied Correction:** Wrote the exact algebraic rearrangement $4(f')^2 - a^2 f^2 + (a')^2 = (1 - f^2)^2$, which upon substituting $a' = 1 - f^2$ gives $4(f')^2 = a^2 f^2$. Enforcing the domain-wall boundary signs ($f > 0$, $f' > 0$, $a < 0$ for $\eta: -\infty \to +\infty$) uniquely selects $f' = -\frac{1}{2}af$, yielding $a'' = -2ff' = af^2 = a(1-a')$ at $\kappa = 1/\sqrt{2}$.
- **Justification:** Direct algebraic identity, verified numerically to $4.4 \times 10^{-16}$ via `scipy.integrate.solve_ivp`.

## 2. Factor of $2$ in the Upper Critical Field $H_{c2}$
- **Timestamp:** `00:17:27` (`kf_008`, `kf_011`)
- **Original:** Written on the board and spoken as $H_{c2} = \frac{\Phi_0}{4\pi\xi^2}$.
- **Applied Correction:** $H_{c2} = \frac{\Phi_0}{2\pi\xi^2}$.
- **Justification:** Matches the exact derivation from Lecture 6 (`Lecture 6` notes, p. 26) and the required identity $H_{c2} = \sqrt{2}\kappa H_c$ with $H_c = \frac{1}{\sqrt{2}}\frac{\Phi_0}{2\pi\lambda\xi}$, ensuring $H_{c2} = H_c$ at the Type I / Type II boundary $\kappa = 1/\sqrt{2}$.

## 3. Gaussian Magnetization Sign Relation $\mathbf{B} = \mathbf{H} + 4\pi\mathbf{M}$
- **Timestamp:** `00:18:19` (`kf_008`, `kf_011`)
- **Original:** Written on the board and spoken as $B = H - 4\pi M$ with positive vertical axis labeled $M$; also spoken slip "stops at $T_c$" instead of $H_c$ (board labeled $H_c$).
- **Applied Correction:** Used the standard Gaussian constitutive relation $\mathbf{B} = \mathbf{H} + 4\pi\mathbf{M}$ (i.e., $\mathbf{H} = \mathbf{B} - 4\pi\mathbf{M}$, consistent with Lectures 5–6 and `Lecture 6` notes, p. 27), giving diamagnetic magnetization $M = -H/(4\pi)$ in the Meissner state ($B=0$) and plotting $-4\pi M$ (positive) vs $H$, dropping abruptly to zero at $H_c$ for Type I.
- **Justification:** Standard Gaussian electrodynamics and exact continuity with Lectures 5 and 6.

## 4. Missing $-e_*$ Prefactor in Gauss's Law & Sign Convention for Josephson Energy
- **Timestamps:** `00:43:18`, `00:45:42`–`00:46:57`, `00:48:20` (`kf_020`, `kf_021`, `Lecture 7` notes, p. 3)
- **Original:**
  - Board and notes wrote $\frac{\delta \tilde{S}_{XY}}{\delta\phi} = \nabla\cdot\mathbf{E} = \frac{4\pi}{V_0}(\partial_t\theta + e_*\phi) = 0$ (missing the factor $-e_*$ from varying $\frac{1}{2V_0}(\partial_t\theta + e_*\phi)^2$ with respect to $\phi$).
  - At `00:45:42` (`kf_020`), $\Delta\theta(t) = -e_* V$ initially omitted $t$ (self-corrected on the board at `00:46:57` after a student pointed it out).
  - In `Lecture 7` notes (p. 3), $\Delta E = \int_0^t P\,dt$ used $P = IV$ without matching the sign of $V \equiv \phi(\delta) - \phi(0)$ against $J_{LR}$.
- **Applied Correction:** Restored the exact Gauss law from Lecture 5, $\nabla\cdot\mathbf{E} = 4\pi e_*\,\delta\rho = -\frac{4\pi e_*}{V_0}(\partial_t\theta + e_*\phi)$, which sets $\partial_t\theta + e_*\phi = 0$ in the charge-neutral bulk and gives $\Delta\theta(t) = \Delta\theta(0) - e_* V t$ for $V \equiv \phi(\delta) - \phi(0)$. Computed the stored Josephson energy consistently via the supplied power $P_{\mathrm{in}} = I_{LR}(\phi(0) - \phi(\delta)) = -I_{LR}V$, giving $E_J(\Delta\tilde{\theta}) = -\frac{I_{\max}}{e_*}\cos(\Delta\tilde{\theta})$ (minimum at $\Delta\tilde{\theta}=0$).
- **Justification:** Exact functional derivative of $\tilde{S}_{XY}$ from Lecture 5 and exact energy conservation consistent with the discretized gradient energy $\frac{\rho}{2m^*\delta^2}|\psi(\delta)-\psi(0)|^2$.

## 5. Missing $\rho_0 / m^*$ Factors in Superfluid Velocity Definition
- **Timestamp:** `00:54:34` (`kf_026`, `kf_028`)
- **Original:** Written on the board as $\mathbf{J} = e_* \mathbf{v}$ and $v_y = \partial_y\theta - e_* A_y$.
- **Applied Correction:** Wrote $\mathbf{J} = e_*\rho_0 \mathbf{v}_s$ with $\mathbf{v}_s = \frac{1}{m^*}(\nabla\theta - e_*\mathbf{A})$ (matching Lecture 5); setting $v_{s,y} = 0$ deep inside the bulk yields $\int_0^y (\partial_{y'}\theta - e_* A_y)\,dy' = 0$ unchanged.
- **Justification:** Dimensional consistency and exact continuity with Lecture 5.

## 6. Missing $1/L_y$ Factor and Factor-of-$2$ Slip in the Fraunhofer Diffraction Integral
- **Timestamps:** `01:13:45`–`01:16:30` (`kf_030`, `kf_031`, `Lecture 7` notes, p. 6)
- **Original:**
  - On `kf_030`, the lecturer wrote $e_*\Phi(y) = 2\pi\frac{\Phi}{\Phi_0}y$ (omitting $1/L_y$), dropped the offset phase $\Delta\theta_0$, and wrote $I = L^2 J_{\max}\frac{\sin(2\pi\Phi/\Phi_0)}{2\pi\Phi/\Phi_0}$ (acknowledging aloud at `01:15:30` that a factor of $2$ was off relative to $\pi\Phi/\Phi_0$).
  - In `Lecture 7` notes (p. 6), integrating over $[0, L_y]$ produced the correct $\frac{\sin(\pi\Phi/\Phi_0)}{\pi\Phi/\Phi_0}$ factor but omitted the midpoint shift $+\pi\Phi/\Phi_0$ inside $\sin\Delta\theta(0)$.
- **Applied Correction:** Wrote $e_*\Phi(y) = 2\pi\frac{\Phi}{\Phi_0}\frac{y}{L_y}$ and integrated over the symmetric junction span $y \in [-L_y/2, L_y/2]$ (equivalently $[0, L_y]$ with midpoint phase $\Delta\theta_{\mathrm{mid}} = \Delta\theta(0) + \pi\Phi/\Phi_0$), yielding the exact Fraunhofer relation $I(\Delta\theta_0, \Phi) = I_c(0)\frac{\sin(\pi\Phi/\Phi_0)}{\pi\Phi/\Phi_0}\sin\Delta\theta_0$ and $I_{\max}(\Phi) = I_c(0)\left|\frac{\sin(\pi\Phi/\Phi_0)}{\pi\Phi/\Phi_0}\right|$ with zeros at integer flux quanta $\Phi = n\Phi_0$ ($n \neq 0$).
- **Justification:** Exact trigonometric integration of $\sin(\Delta\theta_0 + \frac{2\pi\Phi}{\Phi_0}\frac{y}{L_y})$.

## 7. Missing Factor of $2$ in the DC SQUID Total Current Formula
- **Timestamp:** `01:27:10` (`kf_036`, `kf_037`, `Lecture 7` notes, p. 8)
- **Original:** Written on the board and in the handwritten notes as $I = I_{\max}\bigl[\sin(\Delta\theta + \frac{\pi\Phi}{\Phi_0}) + \sin(\Delta\theta - \frac{\pi\Phi}{\Phi_0})\bigr] = I_{\max}\cos(\frac{\pi\Phi}{\Phi_0})\sin\Delta\theta$ (missing the factor of $2$; additionally, `Lecture 7` notes p. 8 mislabeled the zeros of $|\cos(\pi\Phi/\Phi_0)|$ as $\pm 1, \pm 2, \pm 3$, which the lecturer corrected on the board `kf_037` at `01:29:15` to zeros at $\pm\frac{1}{2}, \pm\frac{3}{2},\dots$ and peaks at $0, \pm 1, \pm 2,\dots$).
- **Applied Correction:** Restored the exact identity $\sin(\alpha+\beta) + \sin(\alpha-\beta) = 2\sin\alpha\cos\beta$, giving $I = 2 I_{\max}\cos\!\left(\frac{\pi\Phi}{\Phi_0}\right)\sin\Delta\theta$ and $\tilde{I}_{\max}(\Phi) = 2 I_{\max}\left|\cos\!\left(\frac{\pi\Phi}{\Phi_0}\right)\right|$.
- **Justification:** Exact trigonometric identity; physically, two identical parallel junctions at $\Phi = 0$ carry twice the critical current of a single junction ($2I_{\max}$).

## 8. Pair Symmetry Factor $\frac{1}{2}$ in $S_I$ & Precise $\mathrm{eV} \leftrightarrow \mathrm{K}$ Conversion
- **Timestamps:** `01:36:40` (`kf_042`), `01:58:15` (`Lecture 8` notes, pp. 1, 3)
- **Original:** On `kf_042`, $S_I$ omitted the pair-counting symmetry factor $\frac{1}{2}$ (included in `Lecture 8` notes, p. 1 as $\frac{T}{2L^3}$). In `Lecture 8` notes (p. 3), $\epsilon_F = 5.3\text{ eV}$ was crudely approximated as $\sim 53{,}000\text{ K}$ using $1\text{ eV} \approx 10^4\text{ K}$.
- **Applied Correction:** Included the standard $\frac{1}{2}$ symmetry factor in $S_I$ (noting the Matsubara field normalization $\psi(\tau) = \sqrt{T}\sum_{\omega_n} e^{-i\omega_n\tau}\psi_{\omega_n}$), and stated the accurate conversion $5.3\text{ eV} \approx 6.15 \times 10^4\text{ K}$ (within the lecture's order-of-magnitude range $\epsilon_F \sim 10^4\text{–}10^5\text{ K}$).
- **Justification:** Standard many-body interaction normalization matching `Lecture 8` notes p. 1 and CODATA $k_B = 8.6173 \times 10^{-5}\text{ eV/K}$.
