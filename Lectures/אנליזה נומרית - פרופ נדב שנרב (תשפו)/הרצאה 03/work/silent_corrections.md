# Silent Corrections Log — Numerical Analysis for Physicists, Lecture 3

This file records confirmed mathematical slips, board errors, and imprecise numerical approximations from Lecture 3 (`https://www.youtube.com/watch?v=6Rzn3pmJz0w`) that were silently corrected in `summary.tex` after verifying they are genuine slips rather than course conventions.

1. **`[00:03:45]` (`kf_002`) — Unsigned 32-bit and 64-bit integer upper bounds**
   - **Original board/speech:** Wrote $2^{32} - 1 \sim 4.5 \cdot 10^9$ and verbally estimated $2^{64} - 1 \sim 10^{18}$.
   - **Applied correction:** Exact values $2^{32} - 1 = 4,294,967,295 \approx 4.29 \cdot 10^9$, $2^{31} - 1 = 2,147,483,647 \approx 2.15 \cdot 10^9$, $2^{64} - 1 \approx 1.84 \cdot 10^{19}$, and $2^{63} - 1 \approx 9.22 \cdot 10^{18}$.
   - **Justification:** Direct exact integer arithmetic (verified in Python).

2. **`[00:40:15]` & `[00:52:15]` — Decimal estimate of the golden ratio $\phi$**
   - **Original speech:** Briefly said $\phi \approx 0.68$ and $\phi \approx 0.69$ while estimating $(\sqrt{5}-1)/2$ aloud.
   - **Applied correction:** $\phi = \frac{\sqrt{5}-1}{2} \approx 0.618034$.
   - **Justification:** $\sqrt{5} \approx 2.236068 \implies (\sqrt{5}-1)/2 \approx 0.618034$.

3. **`[00:42:15]` & `[00:45:00]` — Spoken ordering of entries in matrix $A$**
   - **Original speech:** Momentarily dictated $A = \begin{pmatrix}\phi & \psi \\ 1 & 1\end{pmatrix}$ / $\begin{pmatrix}\theta & \phi \\ 1 & 1\end{pmatrix}$ aloud, while writing the correct matrix $A = \begin{pmatrix}\theta & 1 \\ \phi & 1\end{pmatrix}$ on the whiteboard (`kf_013`–`kf_016`).
   - **Applied correction:** Used the exact whiteboard matrix $A = \begin{pmatrix}\theta & 1 \\ \phi & 1\end{pmatrix}$.
   - **Justification:** Verified $AB = BA = \mathbb{1}$, $B\mathrm{diag}(\theta,\phi)A = M$, and $A\binom{\phi}{1} = \binom{0}{\phi^2+1}$.

4. **`[00:50:30]`–`[00:52:15]` (`kf_015`–`kf_016`) — Matrix power exponent for $\phi^{100}$**
   - **Original board/speech:** Correctly wrote $\binom{\phi^{100}}{\phi^{99}} = M^{99}\binom{\phi}{1}$ on the left side of the board, then wrote/said exponent $98$ in the diagonalized expression $B D^{98} A \binom{\phi}{1}$.
   - **Applied correction:** Consistent exponent $n-1$ in general ($\binom{\phi^n}{\phi^{n-1}} = M^{n-1}\binom{\phi}{1} = B D^{n-1} A \binom{\phi}{1}$), which gives $99$ for $n=100$.
   - **Justification:** Base case $M^0\binom{\phi}{1} = \binom{\phi^1}{\phi^0}$ and $M^1\binom{\phi}{1} = \binom{\phi^2}{\phi^1}$, so reaching $\phi^{100}$ requires $99$ applications of $M$.

5. **`[00:55:30]` (`ode_sketch2`) — Decaying ODE example for numerical instability**
   - **Original board/speech:** Initially mentioned $\frac{dx}{dt} = -x^2$, then wrote $\frac{dx}{dt} = -x$ on the board while describing a decaying solution that blows up exponentially if roundoff error pushes the numerical trajectory below $x=0$.
   - **Applied correction:** Explained accurately that numerical blow-up occurs when the underlying differential equation (or discretization) possesses an unstable/growing mode — e.g., a second-order equation $\frac{d^2 x}{dt^2} = x$ with modes $e^{-t}$ and $e^{+t}$ (directly analogous to $\phi^n$ and $\theta^n$), or the nonlinear equation $\frac{dx}{dt} = -x^2$ where crossing to $x<0$ diverges to $-\infty$ in finite time — rather than attributing divergence at $x<0$ to $\frac{dx}{dt} = -x$.
   - **Justification:** For $\frac{dx}{dt} = -x$, $x=0$ is globally asymptotically stable on both sides ($x<0 \implies \frac{dx}{dt} > 0$).

6. **`[00:58:25]` & `[01:14:00]` (`kf_018`–`kf_022`) — Sign and factor in Taylor truncation error terms**
   - **Original board:** On the second board, wrote $\frac{df}{dx} = \frac{f(x+h)-f(x)}{h} + \frac{1}{2} h f''$ (sign flip relative to the earlier correct board `kf_008`), and for the symmetric derivative wrote $\frac{df}{dx} = \frac{f(x+h)-f(x-h)}{2h} + \frac{1}{3} h^2 f'''$ (sign flip and factor of $2$ missed on the board, though verbally noted as $\frac{1}{6}$ at `01:14:00`).
   - **Applied correction:** Exact signs and coefficients: $f'(x) = \frac{f(x+h)-f(x)}{h} - \frac{1}{2} h f''(x) + O(h^2)$ and $f'(x) = \frac{f(x+h)-f(x-h)}{2h} - \frac{1}{6} h^2 f'''(x) + O(h^4)$.
   - **Justification:** Direct Taylor series expansion.

7. **`[01:17:20]`–`[01:18:55]` (`kf_023`) — Derivative order and prefactor in symmetric $h_{\mathrm{opt}}$**
   - **Original board/speech:** Reused the one-sided error line by changing $h$ to $h^2$, leaving $\Delta = \frac{1}{2} h^2 |f''| + \frac{\epsilon_m |f|}{h}$ and obtaining $h^3 = \frac{\epsilon_m |f|}{|f''|}$.
   - **Applied correction:** Used the exact symmetric error bound $\Delta_{\mathrm{sym}}(h) = \frac{1}{6} h^2 |f'''| + \frac{\epsilon_m |f|}{h}$, giving $h_{\mathrm{opt}} = \left(\frac{3\epsilon_m |f|}{|f'''|}\right)^{1/3} \sim O(\epsilon_m^{1/3})$ and $\Delta_{\mathrm{sym}}(h_{\mathrm{opt}}) = \frac{1}{2}\bigl(3\epsilon_m^2 |f|^2 |f'''|\bigr)^{1/3} \sim O(\epsilon_m^{2/3})$.
   - **Justification:** The leading truncation term of the central difference involves $\frac{1}{6} f'''(x)$, not $\frac{1}{2} f''(x)$.
