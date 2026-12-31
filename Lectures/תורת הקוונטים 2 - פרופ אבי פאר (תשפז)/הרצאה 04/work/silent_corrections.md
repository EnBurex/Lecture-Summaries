# Silent Corrections Log — Quantum Mechanics 2, Lecture 4 (`uImiHVffHcg`)

1. **`00:27:48`–`00:30:25` (`kf_005`, `kf_013`) — Time-evolution sign and $\hbar$:**
   - **Original board/speech:** Wrote $i\frac{\partial\psi}{\partial t} = H\psi \implies \psi(t+dt) = \psi(t) + i H dt\,\psi$ and $\psi(t,x) = e^{iHt}\psi(0,x)$ (verbally noting "פלוס או מינוס, זה לא מאוד חשוב כרגע" and omitting $\hbar$).
   - **Applied correction:** Restored the exact sign and $\hbar$: $i\hbar\frac{\partial\psi}{\partial t} = H\psi \implies \frac{\partial\psi}{\partial t} = -\frac{i}{\hbar}H\psi \implies \psi(t+dt) = \psi(t) - \frac{i}{\hbar}H dt\,\psi(t)$ and $\psi(t,x) = e^{-\frac{i}{\hbar}Ht}\psi(0,x)$.
   - **Justification:** Dividing $i\hbar\partial_t\psi = H\psi$ by $i\hbar$ yields $-i/\hbar$ (not $+i$), and matches the standard convention used across the course (e.g., Lecture 9).

2. **`00:31:10`–`00:34:00` (`kf_005`, `kf_013`) — Momentum operator sign, $\hbar$, and extraneous $i$ in differential exponential:**
   - **Original board/speech:** Wrote $\hat{p} = i\frac{\partial}{\partial x}$ (omitting minus sign and $\hbar$), $\frac{\partial\psi}{\partial x} = ip\psi$, and $e^{i x_0 \frac{\partial}{\partial x}}$ underneath $e^{i\hat{p}x_0}$.
   - **Applied correction:** Wrote the exact canonical momentum operator $\hat{p} = -i\hbar\frac{\partial}{\partial x}$, giving $\frac{\partial}{\partial x} = \frac{i}{\hbar}\hat{p}$ and $\psi(x+x_0) = e^{x_0\frac{\partial}{\partial x}}\psi(x) = e^{\frac{i}{\hbar}\hat{p}x_0}\psi(x)$.
   - **Justification:** Taylor's theorem gives $\psi(x+x_0) = e^{x_0\partial_x}\psi(x)$ with no $i$ multiplying $\partial_x$; substituting $\partial_x = \frac{i}{\hbar}\hat{p}$ reproduces $e^{\frac{i}{\hbar}\hat{p}x_0}$ and $e^{ikx_0}$ on plane waves $e^{ikx}$.

3. **`00:42:40`–`00:54:32` (`kf_011`, `kf_015`) — Missing $\hbar$ in spatial and spin rotation operators:**
   - **Original board/speech:** Dropped $\hbar$ in $e^{i\alpha\hat{n}\cdot\vec{L}}$, $e^{i\alpha L_z}\psi_m = e^{i\alpha m}\psi_m$, and $e^{i S_z \theta}$, whereas later in the lecture $\hbar$ was kept explicitly ($S_z|\uparrow\uparrow\rangle = \hbar|\uparrow\uparrow\rangle$, $J^2|j,m\rangle = \hbar^2 j(j+1)|j,m\rangle$).
   - **Applied correction:** Restored $1/\hbar$ in the rotation exponents ($e^{\frac{i}{\hbar}\alpha\hat{n}\cdot\vec{L}}$, $e^{\frac{i}{\hbar}\alpha L_z}$, $e^{\frac{i}{\hbar}\theta S_z}$) so eigenvalues $m\hbar$ and $\pm\frac{\hbar}{2}$ cancel $\hbar$ cleanly and units remain consistent throughout the notes.

4. **`01:04:27`, `01:46:45`, `02:11:30`, `02:43:10` (`kf_018`, `kf_019`, `kf_047`) — Direct sum ($\oplus$) vs. tensor product ($\otimes$):**
   - **Original board/speech:** Wrote $V_1 \oplus V_2$ and $(j=1)\oplus(j=\frac{1}{2})$ (and verbally mixed "סכום ישר" and "מכפלה ישרה/טנזורית") when forming the two-particle Hilbert space (while writing $\otimes$ on `kf_040` for $(j_2=1)\otimes(j_1=1)$).
   - **Applied correction:** Used the tensor product $\otimes$ consistently for composite two-particle Hilbert spaces ($V_1 \otimes V_2$, $\mathcal{H}^{(j_1)} \otimes \mathcal{H}^{(j_2)}$, dimension $(2j_1+1)(2j_2+1)$) and reserved the direct sum $\oplus$ strictly for decomposing the composite space into orthogonal invariant subspaces of total $J$ (e.g., $\frac{1}{2}\otimes\frac{1}{2} = 1\oplus 0$, $1\otimes 1 = 2\oplus 1\oplus 0$, $1\otimes\frac{1}{2} = \frac{3}{2}\oplus\frac{1}{2}$).

5. **`01:37:55`–`01:42:15`, `02:01:40`–`02:02:20` (`kf_028`, `kf_029`, `kf_033`) — Ladder-operator normalization factor:**
   - **Original board:** Wrote $|1,0\rangle = J_-|1,1\rangle = (S_{1-}+S_{2-})|\uparrow\uparrow\rangle = \frac{1}{\sqrt{2}}(|\uparrow\downarrow\rangle + |\downarrow\uparrow\rangle)$ and $|j,j-1\rangle = J_-|j,j\rangle$, omitting the normalization factor $1/(\hbar\sqrt{2j})$.
   - **Applied correction:** Wrote the exact normalized identity using $J_-|j,m\rangle = \hbar\sqrt{j(j+1)-m(m-1)}\,|j,m-1\rangle$, yielding $|1,0\rangle = \frac{1}{\sqrt{2}\hbar}J_-|1,1\rangle = \frac{1}{\sqrt{2}}(|\downarrow\uparrow\rangle + |\uparrow\downarrow\rangle)$ and the exact coefficients $\sqrt{\frac{j_1}{j_1+j_2}}, \sqrt{\frac{j_2}{j_1+j_2}}$ for $|j_1+j_2, j_1+j_2-1\rangle$.

6. **`02:07:35` (`kf_035`) — Singlet subspace terminology:**
   - **Original speech:** Called the 1D singlet subspace "מרחב מנוון כי זה מרחב של וקטור אחד".
   - **Applied correction:** Described it accurately as a one-dimensional (non-degenerate) singlet subspace.

7. **`02:25:40`, `02:43:10` (`kf_040`, `kf_047`) — Clebsch–Gordan spelling and missing minus sign on $M = -\frac{3}{2}$:**
   - **Original board:** Wrote `(C-J) Clebsch-Jordan` and wrote `M = 3/2` instead of `M = -3/2` on the rightmost block of the $1 \otimes \frac{1}{2}$ board.
   - **Applied correction:** Used standard spelling **קלבש--גורדן (`Clebsch–Gordan`, `CG`)** and exact label $M = -\frac{3}{2}$.

8. **`02:39:45`–`02:41:40`, `02:46:40` (`kf_046`, `kf_047`) — Sign symmetry of negative-$M$ Clebsch–Gordan blocks:**
   - **Original board/speech:** Stated that negative-$M$ blocks have identical entries with no sign changes when replacing $(m_1, m_2)\to(-m_1, -m_2)$.
   - **Applied correction:** Stated the exact Condon–Shortley symmetry relation $\langle j_1, j_2; -m_1, -m_2 \mid J, -M\rangle = (-1)^{J - j_1 - j_2}\langle j_1, j_2; m_1, m_2 \mid J, M\rangle$, clarifying that magnitudes and relative signs within each column are identical while columns with odd $j_1 + j_2 - J$ acquire an overall global factor $(-1)$.
