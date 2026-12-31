# Silent Corrections Log — Quantum Mechanics 2 (Lectures 3–4, 2025)

This file logs verified mathematical, sign, factor, and notational errors observed on the whiteboard or in speech across Lecture 3 (`01:36:55`–end) and Lecture 4 (`00:00:00`–`02:12:08`), which were silently corrected in `summary.tex`.

---

## Lecture 3 (`10.11.2025`, `01:36:55`–`02:18:30`)

### 1. Three-Particle Permutation Count and Normalization Factor
- **Timestamp:** `L3 | 02:03:40`–`02:13:50`
- **Original board / speech:** Initially wrote $9$ permutations and normalization factor $\frac{1}{\sqrt{9}} = \frac{1}{3}$ on the board (`kf_012`: $\Phi(x_1,x_2,x_3) = \frac{1}{3}\det(Q)$). After student intervention (`02:12:50`), self-corrected on the board (`kf_014`) to $3! = 6$ permutations and $\frac{1}{\sqrt{3!}}$.
- **Applied correction:** Used $\frac{1}{\sqrt{3!}} = \frac{1}{\sqrt{6}}$ for 3 particles and $\frac{1}{\sqrt{N!}}$ for $N$ orthonormal single-particle states throughout.
- **Justification:** The symmetric group $S_N$ has $N!$ permutations ($3! = 6$, not $3^2 = 9$).

### 2. Missing Normalization Prefactor on Two-Particle Slater Determinant LHS
- **Timestamp:** `L3 | 02:11:22`–`02:15:26`
- **Original board:** On `kf_015`, the $2\times 2$ determinant on the LHS was written without $\frac{1}{\sqrt{2}}$, while the expanded RHS included $\frac{1}{\sqrt{2}}$: $\begin{vmatrix}\phi_1(x_1) & \phi_2(x_1) \\ \phi_1(x_2) & \phi_2(x_2)\end{vmatrix} = \frac{1}{\sqrt{2}}[\phi_1(x_1)\phi_2(x_2) - \phi_2(x_1)\phi_1(x_2)]$.
- **Applied correction:** Placed $\frac{1}{\sqrt{2}}$ explicitly in front of the $2\times 2$ determinant on the LHS as well.
- **Justification:** Algebraic equality and proper state normalization.

---

## Lecture 4 (`17.11.2025`, `00:00:00`–`02:12:08`)

### 3. Dimension of the Slater Determinant with Spin Degrees of Freedom
- **Timestamp:** `L4 | 00:12:04`–`00:18:30`
- **Original speech:** Briefly stated that $3$ fermions with $3$ spatial wavefunctions and $2$ spin states require a $6\times 6$ Slater determinant, then paused upon a student question and deferred a rigorous explanation.
- **Applied correction:** Presented the exact spin-orbital formulation: for $N$ fermions, the Slater determinant is always $N\times N$, constructed from $N$ chosen single-particle spin-orbitals $\chi_j(\vec{r}, s) = \phi_{k_j}(\vec{r})\sigma_j(s)$. Three spatial states with two spin projections yield $6$ *available* spin-orbitals (forming $\binom{6}{3}=20$ independent $3\times 3$ Slater determinants for $N=3$ fermions, or a single $6\times 6$ determinant only when $N=6$ fermions occupy all $6$ spin-orbitals).
- **Justification:** An $N$-particle wavefunction depends on $N$ particle coordinates $(\vec{r}_1,s_1),\dots,(\vec{r}_N,s_N)$, so the Slater matrix is strictly $N\times N$.

### 4. Normalization Factors and Coordinate Typo in Two-Fermion Space–Spin States
- **Timestamp:** `L4 | 00:15:20`–`00:20:06`
- **Original board:** On `kf_014` (bottom-left), normalization factors $\frac{1}{\sqrt{2}}$ were omitted from the spin singlet $(|\uparrow_1\downarrow_2\rangle - |\downarrow_1\uparrow_2\rangle)$, triplet $(|\uparrow_1\downarrow_2\rangle + |\downarrow_1\uparrow_2\rangle)$, and symmetric/antisymmetric spatial factors; additionally, the third line had a minor coordinate slip writing $\phi_1(x_2)\phi_2(x_2)$ instead of $\phi_1(x_2)\phi_2(x_1)$.
- **Applied correction:** Restored all $\frac{1}{\sqrt{2}}$ normalization factors and corrected the antisymmetric spatial factor to $\frac{1}{\sqrt{2}}[\phi_1(x_1)\phi_2(x_2) - \phi_1(x_2)\phi_2(x_1)]$.
- **Justification:** Normalization of orthonormal two-particle product states and antisymmetry under $x_1 \leftrightarrow x_2$.

### 5. Verbal Slip in Creation Operator Action $a^\dagger|n\rangle$
- **Timestamp:** `L4 | 00:25:05`
- **Original speech:** Verbally slipped "$\sqrt{n+1}$, סליחה $\sqrt{n}$" for $a^\dagger|n\rangle$ (while writing $a^\dagger|n\rangle = \sqrt{n+1}|n+1\rangle$ correctly on the board, `kf_012`).
- **Applied correction:** Used $a^\dagger|n\rangle = \sqrt{n+1}|n+1\rangle$ and $a|n\rangle = \sqrt{n}|n-1\rangle$.
- **Justification:** Follows directly from $[a, a^\dagger] = 1$ and $a^\dagger a |n\rangle = n|n\rangle$.

### 6. Sign Error in Time-Dependent Schrödinger Equation
- **Timestamp:** `L4 | 00:31:02`–`00:40:20`
- **Original board:** Written on `kf_014` as $-i\hbar \frac{\partial \psi}{\partial t} = \left(\frac{p^2}{2m} + V(x)\right)\psi$.
- **Applied correction:** Corrected to $+i\hbar \frac{\partial \psi}{\partial t} = \left(\frac{p^2}{2m} + V(x)\right)\psi$.
- **Justification:** Standard quantum mechanics convention ensuring stationary states evolve as $e^{-iEt/\hbar}$ with positive energy $E$.

### 7. Hydrogen Hamiltonian Coulomb Sign/SI Prefactor, Electron Magnetic Moment Sign, and Missing $\hbar$ in $L_z$
- **Timestamp:** `L4 | 00:53:36`–`01:01:22`
- **Original board:** On `kf_024`, wrote $H_{\mathrm{HA}} = -\frac{\hbar^2\nabla^2}{2m} + \frac{e^2}{r} - \vec{\mu}\cdot\vec{B}$ (repulsive `+` instead of attractive `-`, omitting $\frac{1}{4\pi\varepsilon_0}$ while using SI $\mu_0$ immediately afterward), $\vec{\mu} = \frac{e}{2m}(\vec{L} + g\vec{S})$ without the negative electron charge sign, and $L_z = -i\frac{\partial}{\partial \phi}$ (missing $\hbar$).
- **Applied correction:** Presented consistently in SI units (matching subsequent course lectures): $H_0 = -\frac{\hbar^2}{2m_e}\nabla^2 - \frac{e^2}{4\pi\varepsilon_0 r}$, $\vec{\mu} = -\frac{e}{2m_e}(\vec{L} + g_s\vec{S})$ with $V_Z = -\vec{\mu}\cdot\vec{B} = +\frac{e}{2m_e}(\vec{L} + g_s\vec{S})\cdot\vec{B}$ ($e > 0$, $q_e = -e$), and $L_z = -i\hbar\frac{\partial}{\partial \phi}$.
- **Justification:** Attractive Coulomb interaction in hydrogen, consistent SI unit system, negative electron charge, and canonical quantization of angular momentum.

### 8. Missing Relativistic Thomas Precession Factor of $\frac{1}{2}$ in Spin–Orbit Coupling
- **Timestamp:** `L4 | 01:04:40`–`01:15:10`
- **Original board / speech:** The semi-classical rest-frame estimate on `kf_024` gave $H_{\mathrm{SO}} = \frac{\mu_0 e^2}{4\pi m_e^2 r^3}\vec{S}\cdot\vec{L}$ (after fixing an intermediate $r^2 \to r^3$ slip at `01:08:38`), omitting the relativistic Thomas precession factor of $\frac{1}{2}$ from the accelerating electron rest frame (the lecturer explicitly noted the rest-frame transformation is subtle and the exact prefactor was not the focus).
- **Applied correction:** Presented the exact hydrogen spin–orbit Hamiltonian $H_{\mathrm{SO}} = \frac{\mu_0 e^2}{8\pi m_e^2 r^3}\vec{L}\cdot\vec{S} = \frac{e^2}{8\pi\varepsilon_0 m_e^2 c^2 r^3}\vec{L}\cdot\vec{S}$ and explained the kinematic Thomas precession factor of $\frac{1}{2}$ in a dedicated `aibox`.
- **Justification:** Standard relativistic/Dirac result for hydrogen fine structure (confirmed by experiment).

### 9. Sign Error and Index Swapping in First-Order State Correction $c_j$ and Second-Order Energy Correction $E_i^{(2)}$
- **Timestamp:** `L4 | 01:58:20`–`02:11:57`
- **Original board / speech:** On `kf_037`, the minus sign on the RHS of $(E_j^{(0)} - E_i^{(0)}) c_j = -\langle \psi_j^{(0)} | V | \psi_i^{(0)} \rangle$ was absorbed into an underbrace labeled $V_{ij}$ (also reversing $ji \to ij$), leading to $c_j = \frac{V_{ij}}{E_j^{(0)} - E_i^{(0)}}$ (`kf_039`) and a boxed board formula $E_i^{(2)} = \sum_{j\neq i}\frac{V_{ij}V_{ji}}{E_j^{(0)} - E_i^{(0)}} = \sum_{j\neq i}\frac{|V_{ij}|^2}{E_j^{(0)} - E_i^{(0)}}$ (`kf_041`) missing the minus sign (although the lecturer verbally noted the missing minus sign at `02:09:50`).
- **Applied correction:** Used the standard definition $V_{ji} \equiv \langle \psi_j^{(0)} | V | \psi_i^{(0)} \rangle$ consistently throughout, giving the exact sign-verified formulas:
  $$c_j = \frac{V_{ji}}{E_i^{(0)} - E_j^{(0)}}, \qquad |\psi_i^{(1)}\rangle = \sum_{j \neq i} \frac{V_{ji}}{E_i^{(0)} - E_j^{(0)}} |\psi_j^{(0)}\rangle, \qquad E_i^{(2)} = \sum_{j \neq i} \frac{|V_{ji}|^2}{E_i^{(0)} - E_j^{(0)}} = -\sum_{j \neq i} \frac{|V_{ji}|^2}{E_j^{(0)} - E_i^{(0)}}.$$
- **Justification:** Direct algebraic consequence of projecting $(H_0 - E_i^{(0)})|\psi_i^{(1)}\rangle = (E_i^{(1)} - V)|\psi_i^{(0)}\rangle$ onto $\langle \psi_j^{(0)}|$ and substituting into $E_i^{(2)} = \langle \psi_i^{(0)} | V | \psi_i^{(1)} \rangle$, ensuring $E_0^{(2)} \le 0$ for the ground state.
