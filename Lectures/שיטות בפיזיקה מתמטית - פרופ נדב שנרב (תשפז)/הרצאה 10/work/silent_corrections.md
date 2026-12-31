# Silent Corrections Log — Methods in Mathematical Physics, Lecture 10

All items below were verified against the extracted whiteboard keyframes (`work/keyframes/`), high-resolution crops (`work/inspect/`), audio transcript (`work/transcript_ai.txt`), and Python numerical checks. Course conventions ($\epsilon^2 = \hbar^2/(2m)$, $Q(x) = V(x) - E$, harmonic potential $V(x) = x^2/4$, quartic potential $V(x) = x^4/4$, turning-point labels $b < a$) were preserved verbatim.

1. **`00:00:45` — Missing square on $\epsilon$ in speech (`kf_001`)**
   - **Original:** The lecturer verbally stated $\epsilon y'' = Q(x) y$ while writing the correct equation $\epsilon^2 y'' = Q(x) y$ on the board.
   - **Applied correction:** Used $\epsilon^2 y'' = Q(x) y$ consistently throughout `summary.tex`.
   - **Justification:** Consistent with the whiteboard, the exponential ansatz $\exp(\frac{1}{\epsilon}S_0 + S_1 + \cdots)$, and the subsequent mapping $\epsilon^2 = \hbar^2/(2m)$.

2. **`00:04:55` — Missing length scale in dimensional estimate for $\epsilon \ll 1$**
   - **Original:** The lecturer compared $\hbar^2/(2m_e) \sim 10^{-38}$ (which has SI units of $\mathrm{J \cdot m^2}$) directly against $V \sim 1\,\mathrm{eV} \approx 1.6 \times 10^{-19}\,\mathrm{J}$ without dividing by a squared characteristic length scale $L^2$.
   - **Applied correction:** Presented the dimensionally consistent comparison between $\frac{\hbar^2}{2m_e L^2}$ and $E, V$ (showing $\approx 3.8 \times 10^{-20}\,\mathrm{eV}$ at $L = 1\,\mathrm{m}$, $\approx 0.038\,\mathrm{eV}$ at $L = 1\,\mathrm{nm}$, vs. $\approx 3.81\,\mathrm{eV}$ at $L = 1\,\mathring{\mathrm{A}}$), expressing the true dimensionless semiclassical parameter as $\frac{\hbar}{L\sqrt{2mE}} = \frac{\lambda_{\mathrm{dB}}}{2\pi L} \ll 1$.
   - **Justification:** $\hbar^2/(2m)$ is dimensionful; only the ratio $\frac{\hbar^2}{2m L^2 E}$ is dimensionless and governs the validity of WKB.

3. **`00:11:52` — Constant phase factor from $(-1)^{1/4}$ when $Q(x) < 0$**
   - **Original:** Verbally referred to absorbing a factor of $i^{1/4}$ when replacing $Q^{1/4}$ by $(E - V)^{1/4}$ for $Q = V - E < 0$.
   - **Applied correction:** Wrote the exact phase factor $(-1)^{1/4} = e^{i\pi/4}$ absorbed into the arbitrary integration constants $A, B$.
   - **Justification:** Since $Q = -(E - V) = e^{i\pi}(E - V)$, taking the fourth root yields $e^{i\pi/4}(E - V)^{1/4}$ (whereas $i^{1/4} = e^{i\pi/8}$).

4. **`00:15:56`–`00:17:01` — Unevaluated variable $x$ in boundary prefactor (`kf_004`, `kf_005`)**
   - **Original:** When writing the boundary condition at $x = L$, the whiteboard showed $\frac{C}{[E - V(x)]^{1/4}} \sin\left(\frac{1}{\epsilon}\int_0^L \sqrt{E - V(t)}\,dt\right) = 0$.
   - **Applied correction:** Evaluated the prefactor at the boundary: $\frac{C}{[E - V(L)]^{1/4}}$.
   - **Justification:** The boundary condition $y(L) = 0$ evaluates the entire wave function at $x = L$.

5. **`00:27:10` — Axis label on harmonic oscillator whiteboard sketch (`kf_008`–`kf_011`)**
   - **Original:** The whiteboard sketched an upward parabola with minimum at the origin and a horizontal line $E > 0$ while labeling the parabola $Q(x)$ instead of $V(x)$.
   - **Applied correction:** Labeled the potential parabola $V(x) = x^2/4$ intersected by the energy line $E$, noting explicitly that $Q(x) = V(x) - E$ vanishes at the intersection points.
   - **Justification:** By definition $Q(x) = V(x) - E$ is shifted downward by $E$ and crosses the $x$-axis at the turning points.

6. **`00:57:32`–`01:03:02` — Transient board slip on lower integral limit (`kf_016`, `kf_017`)**
   - **Original:** The lower limit of the left oscillatory WKB integral for $x < 0$ was briefly altered on the board from $x$ to $-x$, then corrected back to $x$ (`kf_019`).
   - **Applied correction:** Used the correct positive-direction integral $\int_x^0 \sqrt{-Q(t)}\,dt$ throughout.
   - **Justification:** For $x < 0$ and $Q(t) \approx at$, $\int_x^0 \sqrt{-at}\,dt = \frac{2}{3}\sqrt{a}(-x)^{3/2} > 0$, matching the Airy asymptote.

7. **`01:05:30`–`01:12:40` — Transient omission of minus sign inside square root (`kf_019`, `kf_020`)**
   - **Original:** The two-turning-point oscillatory integrals were initially written with $\sqrt{Q(t)}$ instead of $\sqrt{-Q(t)}$; the lecturer caught and corrected this at `01:12:40`–`01:13:30` (`kf_021`).
   - **Applied correction:** Consistently wrote $\sqrt{-Q(t)} = \sqrt{E - V(t)}$ throughout the classically allowed region $b < x < a$.
   - **Justification:** Inside the well, $V(t) < E$, so $Q(t) < 0$ and $-Q(t) > 0$.

8. **`01:18:45` — Sign slip in harmonic oscillator board formula (`kf_024`)**
   - **Original:** Immediately after re-indexing $n'\pi - \frac{\pi}{2}$ ($n' = 1, 2, 3, \dots$) to $(n + \frac{1}{2})\pi$ ($n = 0, 1, 2, \dots$) and verbally stating $E_n = (n + \frac{1}{2})\epsilon$, the lecturer wrote $E_n = (n - \frac{1}{2})\epsilon$ on the board (matching the $n' \ge 1$ index rather than $n \ge 0$).
   - **Applied correction:** Consistently wrote $E_n = (n + \frac{1}{2})\epsilon$ for $n = 0, 1, 2, \dots$ (and explicitly distinguished the $n' = 1, 2, 3, \dots$ index in the derivation of the quantization condition).
   - **Justification:** Unifies the harmonic oscillator formula with the $(n + \frac{1}{2})\pi$ convention and the immediately following quartic formula $E_n \propto (n + \frac{1}{2})^{4/3}$.

9. **`01:20:40`–`01:21:30` — Equality sign and omitted prefactor/$\epsilon^{4/3}$ in quartic spectrum (`kf_024`)**
   - **Original:** The whiteboard wrote $E_n = (n + \frac{1}{2})^{4/3}$ (with $\epsilon = 1$ and omitting the Gamma-function proportionality constant, both noted verbally).
   - **Applied correction:** Wrote the general scaling $E_n \propto \left[\epsilon(n + \frac{1}{2})\right]^{4/3}$ and derived the exact WKB prefactor $\left(\frac{3\pi^{3/2}}{\Gamma(1/4)^2}\right)^{4/3} \approx 1.3765$ in an AI clarification box, verified numerically against exact finite-difference eigenvalues.
   - **Justification:** Preserves dimensional/parametric consistency in $\epsilon$ and distinguishes asymptotic scaling from exact numerical equality.
