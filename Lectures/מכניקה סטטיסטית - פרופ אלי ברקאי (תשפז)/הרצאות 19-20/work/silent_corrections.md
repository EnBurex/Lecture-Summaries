# Silent Corrections Log — Statistical Mechanics Lectures 19–20

This log records every confirmed slip of the tongue, board typo, or imprecise verbal statement from Lectures 19 and 20 that was silently corrected in `summary.tex` (after confirming it is not a deliberate course convention).

---

## Lecture 19 (`https://www.youtube.com/watch?v=UxFW9RsmXiA`)

1. **[L19 | 00:16:12] Temperature dependence of the Fermi gas chemical potential**
   - **Original speech:** Stated that the finite-temperature corrections to the electron gas chemical potential $\mu(T)$ "were small, they were linear in $T$."
   - **Applied correction:** Stated accurately that for a 3D ideal Fermi gas at $k_B T \ll \varepsilon_F$, the leading Sommerfeld correction to the chemical potential is quadratic in temperature, $\mu(T) \approx \varepsilon_F \left[1 - \frac{\pi^2}{12}\left(\frac{k_B T}{\varepsilon_F}\right)^2\right]$ (whereas the electronic heat capacity is linear in $T$).
   - **Justification:** Standard Sommerfeld expansion result; slip of the tongue, not a course convention.

2. **[L19 | 00:36:07] Omitted $-\langle N \rangle d\mu$ term in speech**
   - **Original speech:** Read $d\Omega_{\text{ther}} = -P\,dV - S\,dT$ verbally, omitting the third term.
   - **Applied correction:** Wrote the full differential $d\Omega_{\text{ther}} = -P\,dV - S\,dT - \langle N \rangle\,d\mu$, matching the whiteboard (`kf_010_00-39-46.jpg`).
   - **Justification:** Direct consequence of $\Omega = F - \mu N$ and $dF = -P\,dV - S\,dT + \mu\,dN$.

3. **[L19 | 00:44:00] Omitted $1/\Xi$ normalization factor in speech**
   - **Original speech:** Read $S = -k_B \sum_{i,N} e^{-\beta(E_{i,N}-\mu N)} \ln \frac{e^{-\beta(E_{i,N}-\mu N)}}{\Xi}$ verbally without the $1/\Xi$ prefactor outside the logarithm.
   - **Applied correction:** Included $P_{i,N} = \frac{e^{-\beta(E_{i,N}-\mu N)}}{\Xi}$ in both factors, matching the whiteboard (`kf_012_00-47-01.jpg`).
   - **Justification:** Required by the definition $S = -k_B \sum_{i,N} P_{i,N} \ln P_{i,N}$.

---

## Lecture 20 (`https://www.youtube.com/watch?v=9nY77T4ifnU`)

4. **[L20 | 00:11:20–00:12:40] Fermion occupation cutoff vs. total particle number**
   - **Original speech:** While listing occupation configurations for $N=0, 1, 2$, loosely said "What will happen if they are fermions? I have to stop here [at $N=1$]."
   - **Applied correction:** Stated precisely that Pauli exclusion restricts each single-particle state occupancy to $n_k \in \{0, 1\}$ ($n_{\max} = 1$), not the total particle number $N$ (e.g., for $N=2$ fermions, $(2,0,\dots)$ is forbidden while $(1,1,0,\dots)$ and $(1,0,1,\dots)$ are permitted).
   - **Justification:** Reflected immediately afterward in $\Xi_{\mathrm{FD}} = \prod_k \sum_{n_k=0}^{1} (\lambda e^{-\beta E_k})^{n_k} = \prod_k (1 + \lambda e^{-\beta E_k})$ (`kf_006_00-20-00.jpg`).

5. **[L20 | 00:41:46] Board typo $e^{-\lambda E l}$ inside integral**
   - **Original board (`kf_014_00-43-54.jpg`):** Wrote $N - N_0 = \sum_{l=1}^{\infty} \int_0^\infty g(E) \lambda^l e^{-\lambda E l}\,dE$.
   - **Applied correction:** Replaced $e^{-\lambda E l}$ with $e^{-\beta E l}$.
   - **Justification:** Spoken as $e^{-\beta E l}$ and evaluated on the right-hand side of the same board as $\int_0^\infty \sqrt{E}\,e^{-\beta E l}\,dE = \frac{\sqrt{\pi}}{2(l\beta)^{3/2}}$.

6. **[L20 | 00:48:20] Verbal slip in $PV$ prefactor**
   - **Original speech:** Said "$PV$ is equal to $V k_B T$ multiplied by the thermal de Broglie wavelength..."
   - **Applied correction:** Wrote $PV = \frac{V k_B T}{\Lambda_T^3} \sum_{l=1}^\infty \frac{\lambda^l}{l^{5/2}} = \frac{V k_B T}{\Lambda_T^3}\,\mathrm{Li}_{5/2}(\lambda)$, matching the whiteboard (`kf_016_00-49-54.jpg`).
   - **Justification:** Dimensional consistency ($V/\Lambda_T^3$ is dimensionless) and exact integration.

7. **[L20 | 01:18:55] Sign/direction of $\mu$ in the classical limit $\lambda \to 0$**
   - **Original speech:** Said "What does it mean it goes to $\lambda = 0$? Now it means the chemical potential is bigger and bigger."
   - **Applied correction:** Stated accurately that $\lambda = e^{\beta\mu} \to 0$ corresponds to $\mu \to -\infty$ (negative with increasingly large magnitude $|\mu|$), consistent with Lecture 19 (`00:24:50`).
   - **Justification:** $e^{\beta\mu} \to 0 \iff \beta\mu \to -\infty$.

8. **[L20 | 01:20:50] Reversed inequality for condensation relative to $T_c$**
   - **Original speech:** Momentarily stated "Below that [$T_c$], boom, there's no condensation; above it, the temperature goes up, there is a condensation" (confusing $T$ with $\rho \Lambda_T^3$).
   - **Applied correction:** Consistently stated that condensation occurs for $T < T_c$ (equivalently $\rho \Lambda_T^3 > \zeta(3/2)$) and no condensation for $T > T_c$ ($\rho \Lambda_T^3 < \zeta(3/2)$).
   - **Justification:** Self-corrected by the lecturer at `01:22:20` and `01:38:05` since $\Lambda_T \propto T^{-1/2}$.

9. **[L20 | 01:30:35] Side of $T_c$ on which the volume scale $a$ diverges**
   - **Original speech:** Remarked "this is when you're coming from high temperature" while noting that $a = \frac{\Lambda_T^3}{\rho\Lambda_T^3 - \zeta(3/2)}$ diverges at the critical point.
   - **Applied correction:** Stated accurately that the ansatz $\lambda = 1 - a/V$ with $a > 0$ applies in the condensed phase $T < T_c$ ($\rho\Lambda_T^3 > \zeta(3/2)$), so $a \to +\infty$ as $T \to T_c^-$ (approaching $T_c$ from below).
   - **Justification:** Positivity of $a$ requires $\rho\Lambda_T^3 > \zeta(3/2) \iff T < T_c$.

10. **[L20 | 01:35:30] Board exponent slip next to $\Lambda_T^3$**
    - **Original board (`kf_032_01-36-00.jpg`):** Wrote `~ 1 / T^{1/2}` next to $(\Lambda_T)^3$ in the denominator while writing the correct final exponent $T^{3/2}/T_c^{3/2}$.
    - **Applied correction:** Wrote $\Lambda_T \propto T^{-1/2}$ and $\Lambda_T^3 \propto T^{-3/2}$ explicitly.
    - **Justification:** $\Lambda_T = \sqrt{2\pi\hbar^2 / (m k_B T)} \propto T^{-1/2} \implies \Lambda_T^3 \propto T^{-3/2}$.
