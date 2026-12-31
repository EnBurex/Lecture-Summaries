# Silent Corrections Log — Statistical Mechanics (Lectures 7b, 8, 9a)

All corrections below were verified against the audio transcripts, whiteboard keyframes, and analytical/Python calculations, and applied silently in `summary.tex` (never narrated in the lecture notes).

---

### 1. Conservation of Energy vs. Liouville's Theorem (`L7 | 00:47:31`)
- **Original speech:** While discussing the classical 1D harmonic oscillator's closed elliptical trajectories in $(x, \dot{x})$ phase space, the lecturer remarked that the system "doesn't leave your loop at all, according to the Liouville theorem."
- **Applied correction:** Stated accurately that the system remains on a closed constant-energy contour in phase space due to **conservation of energy** in an isolated Hamiltonian system (noting that Liouville's theorem concerns the conservation of phase-space volume of an ensemble of trajectories rather than confinement of a single trajectory to a constant-energy curve).
- **Justification:** Standard analytical mechanics; not a course convention.

### 2. Dummy Summation Index in Ensemble Average (`L7 | 00:57:26`, `lec07/keyframes/kf_009_01-00-10.jpg`)
- **Original board:** Wrote $\sum_{k=0}^\infty E_k P_k = \langle E_k \rangle$ on the right side of the board (subsequently corrected on the board to $\overline{E} = \langle E \rangle$ in red at `01:00:50`).
- **Applied correction:** Written cleanly as $\langle E \rangle = \sum_{k=0}^\infty P_k E_k$ throughout.
- **Justification:** $k$ is a bound dummy summation index; self-corrected on the board minutes later.

### 3. Accuracy Regime of Full vs. Truncated Stirling's Approximation (`L8 | 00:23:18`)
- **Original speech:** Stated that Stirling's approximation is already exceptionally accurate from $N \approx 2.5\text{--}3$, immediately before dropping the $\sqrt{2\pi N}$ prefactor to use $\ln(N!) \approx N\ln N - N$.
- **Applied correction:** Presented accurately (verified numerically in Python): the **full** Stirling formula $n! \approx \sqrt{2\pi n}(n/e)^n$ is indeed accurate to within $2.7\%$ already at $n = 3$ (and $<1\%$ for $n \ge 10$), whereas dropping $\frac{1}{2}\ln(2\pi n)$ to obtain the truncated form $\ln(n!) \approx n\ln n - n$ is justified in the thermodynamic limit $N \gg 1$ (where $\frac{1}{2}\ln(2\pi n)/(n\ln n) \to 0$; at $n=3$ the truncated formula has an $83.5\%$ relative error on $\ln(3!)$, dropping below $1\%$ for $n \gtrsim 100$).
- **Justification:** Prevents confusion for readers testing the truncated formula at small $n$.

### 4. Temporary Omission of $e^{\epsilon/(k_B T)}$ in Chain-Rule Derivative (`L9 | 00:05:06`)
- **Original speech/board:** Initially omitted the inner-derivative factor $e^{\epsilon/(k_B T)}$ when differentiating $(e^{\epsilon/(k_B T)} + 1)^{-1}$ with respect to $\epsilon/(k_B T)$; immediately corrected at `00:05:39` after a student pointed it out.
- **Applied correction:** Presented the complete, exact chain-rule differentiation directly.
- **Justification:** Immediate self-correction during the lecture.

### 5. High-Temperature Energy Saturation Limit of the Two-State System (`L9 | 00:13:20`, `00:14:52`)
- **Original speech:** While explaining why the heat capacity $C(T)$ decreases at high temperatures (Schottky anomaly), the lecturer stated that as $T \to \infty$, "the energy is converging to a constant value, which is $N$ multiplied by $\epsilon$" ($N\epsilon$), and similarly spoke as if all particles end up stuck in the excited state $\epsilon$.
- **Applied correction:** Derived and stated accurately from $E(T) = \frac{N\epsilon}{e^{\epsilon/(k_B T)} + 1}$ that as $T \to +\infty$, $e^{\epsilon/(k_B T)} \to 1$, so the average energy saturates to $E(T) \to \frac{1}{2} N\epsilon$ (equal average occupancy of $N/2$ particles in the ground state $0$ and $N/2$ in the excited state $\epsilon$, corresponding to the entropy maximum $S_{\max} = N k_B \ln 2$). Also noted briefly in a pedagogical clarification box that reaching $E > \frac{1}{2}N\epsilon$ (approaching $N\epsilon$) requires population inversion and negative absolute temperature ($T < 0$).
- **Justification:** Direct mathematical contradiction with the lecture's own exact formula $E(T) = \frac{N\epsilon}{e^{\epsilon/(k_B T)} + 1}$; genuine slip of the tongue.

### 6. Spelling of "Schottky Anomaly" (`L9 | 00:12:20`, `lec09/keyframes/kf_005_00-14-49.jpg`)
- **Original board:** Written as "Shottky Anomally".
- **Applied correction:** Spelled correctly as **Schottky Anomaly** (אנומליית שוטקי).
- **Justification:** Standard physics spelling (Walter H. Schottky).
