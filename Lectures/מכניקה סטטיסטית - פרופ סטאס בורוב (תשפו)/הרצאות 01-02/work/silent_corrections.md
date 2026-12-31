# Silent Corrections Log — Statistical Mechanics (Lectures 1–2)

All corrections below were checked against the course-convention safety boundary (keeping Prof. Stas Burov's exact course conventions: $dE = \dbar Q + \dbar W$ with work performed **on** the system, $\vec{f}$ for generalized forces and $\vec{x}$ for generalized variables, $-P_{\mathrm{ext}}\,dV$ for gas work, $+\tau\,dL$ for 1D elastic work, and $\bar{x}$ for the equilibrium membrane position).

1. **[L1 | 00:28:07–00:29:08] Power-law force vs. potential & screened interaction:**
   - **Original board/speech:** On the board (`lec01/keyframes/kf_009_00-30-35.jpg`), the lecturer wrote $1/r^2$ (force law for Coulomb and gravity) alongside $e^{-r/r_0}$ for screened electromagnetic interactions.
   - **Applied refinement:** In `summary.tex`, distinguished clearly between the long-range force ($\propto 1/r^2$) and corresponding pair potential ($u(r) \propto 1/r$), and presented the screened effective potential accurately as exponentially damped ($u_{\mathrm{eff}}(r) \propto \frac{1}{r}e^{-r/r_0}$, Yukawa/Debye–Hückel form), with an `aibox` verifying the 3D integral convergence criterion ($\alpha > 3$ vs. exponential cutoff).
   - **Justification:** Clarifies why a $1/r$ pair potential yields a divergent bulk interaction energy per particle in 3D while an exponentially screened interaction converges cleanly and restores extensivity.

2. **[L1 | 00:33:50] Solar energy source remark:**
   - **Original speech:** Passing remark that the Sun's energy comes from "burning of helium".
   - **Applied correction:** Omitted the inaccurate passing remark (main-sequence solar fusion burns hydrogen into helium, not helium); retained only the thermal power-plant heat-to-work illustration (fuel combustion $\to$ water $\to$ steam $\to$ turbine).
   - **Justification:** Avoids propagating a factual slip in a passing analogy.

3. **[L2 | 00:12:56] Inexact differential notation for work ($\dbar W$ vs. $dW$):**
   - **Original board/speech:** In Lecture 1 (`lec01/keyframes/kf_011_00-33-04.jpg`, `kf_012_00-35-14.jpg`), the lecturer wrote $dE = \dbar Q + \dbar W$ with bars on both $\dbar Q$ and $\dbar W$. In Lecture 2 (`lec02/keyframes/kf_002_00-03-08.jpg`–`kf_018_00-36-13.jpg`), the bar on $\dbar W$ was dropped and he remarked that work can be thought of as a function while heat cannot.
   - **Applied correction:** Consistently wrote $dE = \dbar Q + \dbar W$ throughout `summary.tex` (matching Lecture 1 and standard thermodynamics), and included an `aibox` explaining why **both** $\dbar Q$ and $\dbar W$ are inexact (path-dependent) differentials in general, while under **adiabatic** constraints ($\dbar Q = 0$), adiabatic work $\dbar W_{\mathrm{ad}} = dE$ does equal an exact differential between equilibrium states.
   - **Justification:** In general thermodynamic cycles (e.g., $\oint (-P\,dV) \neq 0$), work is path-dependent just like heat; preserving $\dbar W$ prevents a conceptual misconception while keeping the adiabatic derivation completely rigorous.

4. **[L2 | 00:41:25–00:42:45] Strict monotonicity and positivity of temperature ($T > 0$):**
   - **Original board/speech:** On `lec02/keyframes/kf_022_00-43-43.jpg`, the lecturer wrote $0 \le \frac{\partial S}{\partial E} = \frac{1}{\partial E/\partial S}$ and $T \ge 0$ (saying "greater than or equal"), and omitted the constant-$\vec{x}$ subscript on some intermediate lines.
   - **Applied correction:** Wrote strict inequalities $\left(\frac{\partial S}{\partial E}\right)_{\vec{x}} > 0$ and $T \equiv \left(\frac{\partial E}{\partial S}\right)_{\vec{x}} > 0$ for invertibility and finite temperature, and kept the held-constant subscripts $\vec{x}$ and $E$ explicitly across all partial derivatives.
   - **Justification:** $\partial S/\partial E = 0$ would make $T = (\partial E/\partial S)_{\vec{x}}$ diverge; strict monotonicity guarantees well-defined inversion between $S(E,\vec{x})$ and $E(S,\vec{x})$ and a finite positive temperature.
