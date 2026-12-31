# Silent Corrections Log — Numerical Analysis Lecture 4 (16.11.2025)

1. **Bisection step-count logarithm (`00:10:42`–`00:12:27`, `kf_003`–`kf_004`)**
   - **Original board / speech:** Initially wrote and stated $\ln(\epsilon_0 / \epsilon) = 2 \ln n$ from $\epsilon = \epsilon_0 / 2^n$; self-corrected at `00:12:27` to $\log_2(\epsilon_0 / \epsilon) = n$.
   - **Applied correction:** Presented the exact relation $2^n = \epsilon_0 / \epsilon \implies n = \log_2(\epsilon_0 / \epsilon)$.
   - **Justification:** Taking base-2 logarithm of $2^n = \epsilon_0 / \epsilon$ yields $n = \log_2(\epsilon_0 / \epsilon)$ (confirmed by the lecturer's own self-correction).

2. **Golden Section Search reduction factor (`00:43:30`–`00:45:05`, `kf_014`)**
   - **Original board / speech:** Approximated $1 - W \approx 0.3$ and stated the remaining interval shrinks roughly as $0.7$ / $0.7 \times 0.3$ per iteration.
   - **Applied correction:** Presented the exact reduction factor $W = \phi = \frac{\sqrt{5}-1}{2} \approx 0.618$ per step, giving $\epsilon_n = \phi^n \epsilon_0 \approx 0.618^n \epsilon_0$ (with discarded fraction $1 - \phi = \phi^2 \approx 0.382$ at each step).
   - **Justification:** Directly follows from the derived equation $W^2 + W - 1 = 0$ and the equal worst-case savings $1 - W = W - Z = 1 - \phi \approx 0.382$, leaving an interval of length $W = \phi \approx 0.618$ (also matching p. 5 of the attached lecture notes PDF).

3. **Newton-Raphson quadratic convergence prefactor (`01:04:40`–`01:06:30`)**
   - **Original speech:** Stated $\epsilon_{n+1} = \epsilon_n^2$ heuristically without the derivative ratio prefactor.
   - **Applied correction:** Derived and presented the exact asymptotic error relation $\epsilon_{n+1} = \frac{f''(x^*)}{2f'(x^*)} \epsilon_n^2 + O(\epsilon_n^3)$ for simple roots ($f'(x^*) \neq 0$), noting that when $|f''(x^*)/(2f'(x^*))| = O(1)$ the error roughly squares at each iteration.
   - **Justification:** Standard Taylor expansion around the root $x^*$ (also matching p. 3 of the attached lecture notes PDF); also clarifies why multiple roots with $f'(x^*) = 0$ (such as $f(x) = x^3$ at $x^* = 0$) degrade to linear convergence.

4. **2D Newton-Raphson circle–ellipse intersection example (`01:07:45`–`01:08:40`, `kf_020`–`kf_021`)**
   - **Original board / speech:** Wrote $f(x,y) = x^2 + y^2 - 9 = 0$ and $g(x,y) = 3x^2 + 2y^2 - 6 = 0$ and sketched them intersecting at four real points.
   - **Applied correction:** Adjusted the constant in $g$ from $6$ to $24$, i.e. $g(x,y) = 3x^2 + 2y^2 - 24 = 0$.
   - **Justification:** For $x^2 + y^2 = 9$ and $3x^2 + 2y^2 = 6$, eliminating $y^2$ gives $x^2 = -12 < 0$, so the ellipse (semi-axes $\sqrt{2} \approx 1.41$ and $\sqrt{3} \approx 1.73$) lies strictly inside the circle of radius $3$ with zero real intersections. Changing $6 \to 24$ preserves the quadratic coefficients $3$ and $2$ while giving semi-axes $\sqrt{8} \approx 2.83 < 3$ and $\sqrt{12} \approx 3.46 > 3$ and four exact real intersection points at $(\pm\sqrt{6}, \pm\sqrt{3})$.

5. **Gradient descent learning-rate slip on $f(x) = x^2$ (`01:16:30`–`01:19:30`, `kf_023`)**
   - **Original speech:** Initially mentioned $\eta = 0.1$ while computing $x_1 = 1 - 0.4 = 0.6$ and $x_2 = 0.6 - 0.24 = 0.36$; immediately self-corrected to $\eta = 0.2$ on the board and in speech.
   - **Applied correction:** Consistently used $\eta = 0.2$ throughout the worked example ($x_n = 0.6^n$).
   - **Justification:** Matches the arithmetic $x_{n+1} = x_n - 0.2 (2x_n) = 0.6 x_n$ and the lecturer's self-correction (as well as p. 5 of the attached PDF).
