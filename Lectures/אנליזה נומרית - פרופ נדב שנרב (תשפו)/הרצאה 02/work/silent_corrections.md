# Silent Corrections Log — Numerical Analysis Lecture 2

1. **`[00:17:45]` (`kf_006`) — Trapezoidal rule total error scaling:**
   - **Original board:** $\sum_{\frac{b-a}{h}} \frac{1}{2} h^3 f'' \approx \frac{1}{h} h^3 \sim h^3$ (ambiguous/miswritten final exponent on the board, though stated correctly as $h^2$ in speech).
   - **Applied correction:** $O(h^2)$ total error ($\frac{b-a}{h} \cdot O(h^3) = O(h^2)$).
   - **Justification:** Summing $\frac{b-a}{h}$ intervals each contributing local error $O(h^3)$ yields global error $O(h^2)$.

2. **`[00:21:35]` (`kf_007`) — Halved-grid midpoint coordinates on $[1,3]$:**
   - **Original board/speech:** On $[1,3]$ with $h=1$ ($x=1,2,3$), halving to $h=1/2$ was labeled on the board and in speech as adding $1/2$ and $3/2$ (and in the next step $1/4, 3/4, \dots$).
   - **Applied correction:** Exact midpoint coordinates $\frac{3}{2}, \frac{5}{2}$ on $[1,3]$ (and $\frac{5}{4}, \frac{7}{4}, \frac{9}{4}, \frac{11}{4}$ on the second halving), or cleanly illustrated on $[0,2]$.
   - **Justification:** Midpoints between $1$ and $2$ and between $2$ and $3$ are $\frac{3}{2}$ and $\frac{5}{2}$, respectively.

3. **`[00:24:10]`–`[00:25:10]` (`kf_008`) — Euler–Maclaurin boundary derivative sign & Bernoulli signs:**
   - **Original board/speech:** $-\frac{B_2 h^2}{2!}[f'(a)-f'(b)] - \frac{B_4 h^4}{4!}[f^{(3)}(a)-f^{(3)}(b)] - \dots$, and spoken remark that $B_1 = -1/2$ is the only negative Bernoulli number (immediately contradicted on the board by $B_4 = -1/30$).
   - **Applied correction:** $-\frac{B_2 h^2}{2!}[f'(b)-f'(a)] - \frac{B_4 h^4}{4!}[f^{(3)}(b)-f^{(3)}(a)] - \dots$ (verified in Python on $f(x)=x^4$ over $[0,1]$: error drops to $2.8\times 10^{-17}$ with $[f'(b)-f'(a)]$, whereas $[f'(a)-f'(b)]$ doubles the error), and noted that $B_{4k} < 0, B_{4k+2} > 0$ for $k \ge 1$.
   - **Justification:** Standard Euler–Maclaurin sign convention for $B_2 = +1/6, B_4 = -1/30$; matches attached notes page 2.

4. **`[00:32:00]` (`kf_010`) — Spurious integral sign in antiderivative evaluation:**
   - **Original board/speech:** $\int_0^1 \frac{1}{\sqrt{t}}\,dt = \int_0^1 2\sqrt{t}\,dt = 2$.
   - **Applied correction:** $\int_0^1 \frac{1}{\sqrt{t}}\,dt = \left[2\sqrt{t}\right]_0^1 = 2$.
   - **Justification:** $2\sqrt{t}$ is already the antiderivative, not an integrand to integrate again.

5. **`[00:47:30]`–`[00:48:20]` (`kf_015`, `kf_016`) — Numerical value of $4\ln 4 - 3$ and `rand` interval:**
   - **Original board/speech:** $4\ln 4 - 3 \approx 2.52$; spoken "between $0$ and $4$" for $1 + 3\cdot\mathrm{rand}$.
   - **Applied correction:** $4\ln 4 - 3 \approx 2.545$ ($2.545177\dots$); range $[1,4]$ for $1 + 3\cdot\mathrm{rand}$ when $\mathrm{rand}\in[0,1)$.
   - **Justification:** Verified in Python (`4*math.log(4) - 3 = 2.545177`) and matches attached notes page 4.

6. **`[01:20:20]`–`[01:22:10]` (`kf_025`) — Two-state Metropolis trace alignment:**
   - **Original board/speech:** While stepping rapidly through the random-number list `0.51, 0.7, 0.9, 0.1, 0.2, 0.02, 0.6, 0.35, 0.45`, the lecturer accidentally crossed off `0.2` and `0.6` during downward transitions $E_2 \to E_1$ (which require no random draw) and wrote an extra $E_1$ row in the table.
   - **Applied correction:** Consistent 12-step Metropolis execution using the board's exact 9 random numbers strictly on upward proposals (`0.51, 0.7, 0.9, 0.1, -, 0.2, -, 0.02, -, 0.6, 0.35, 0.45`), yielding states $E_1, E_1, E_1, E_2, E_1, E_2, E_1, E_2, E_1, E_1, E_1, E_1$ (9 visits in $E_1$, 3 visits in $E_2$, exact $3:9 = 1/3$ Boltzmann ratio, $\langle E \rangle = \frac{9E_1 + 3E_2}{12}$).
   - **Justification:** Downward transitions ($\Delta E < 0$) are accepted with probability 1 without consuming a uniform random draw; keeping the board's exact random list yields the exact expected $1:3$ occupancy ratio.
