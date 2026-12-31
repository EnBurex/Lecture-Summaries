# Silent Corrections Log — Numerical Analysis for Physicists, Lecture 1

1. **Timestamp `00:45:55` & `00:46:35` — Backsubstitution / Forward Substitution Complexity**
   - **Original speech:** Stated that backsubstitution for an $N\times N$ upper-triangular matrix requires $O(N)$ operations ("ה-backsubstitution הוא זול, הוא $O(N)$").
   - **Silent correction applied:** Stated $O(N^2)$ (specifically $\sim N^2$ arithmetic operations, i.e., $\frac{1}{2}N(N-1)$ multiplications and subtractions plus $N$ divisions) for dense triangular systems, while distinguishing $O(N)$ for banded/tridiagonal triangular systems.
   - **Justification:** Solving row $i$ from $i=N$ down to $1$ substitutes $N-i$ previously determined unknowns, totaling $\sum_{i=1}^{N}(N-i) = \frac{N(N-1)}{2} = O(N^2)$. The lecturer himself subsequently stated the correct $O(N^2)$ scaling at `01:00:35`, `01:03:05`, and `01:04:50`.

2. **Timestamp `00:49:50` — Swapped "Equations" and "Unknowns" in LU Parameter Counting**
   - **Original speech:** "יש לי $N^2 + N$ משוואות בשביל לקבוע $N^2$ נעלמים. מה זה אומר? שיש לי אקסטרה $N$ משוואות שאני יכול לבחור אותן."
   - **Silent correction applied:** Stated that the triangular matrices $L$ and $U$ contain $2 \cdot \frac{N(N+1)}{2} = N^2 + N$ unknown entries constrained by $N^2$ scalar equations ($LU = A$), leaving $N$ free degrees of freedom fixed by choosing $L_{ii} = 1$.
   - **Justification:** Verbal slip swapping "equations" and "unknowns"; the lecturer's immediate algebraic conclusion ($N$ free parameters set to $1$ on the diagonal of $L$) confirms the intended statement.

3. **Timestamp `01:12:25` (`kf_016`, `kf_017`) — Coefficient of $\pi_1$ in the $n=2$ Random-Walk Equation**
   - **Original board & speech:** Wrote and spoke $\pi_2 - \frac{2}{3}\pi_3 - \frac{2}{3}\pi_1 = 0$ (erroneous coefficient $-\frac{2}{3}$ on $\pi_1$).
   - **Silent correction applied:** Wrote $\pi_2 - \frac{2}{3}\pi_3 - \frac{1}{3}\pi_1 = 0$.
   - **Justification:** Confirmed board slip immediately caught by a student at `01:12:30` and already corrected in row 2 of the tridiagonal matrix on the board (`-1/3, 1, -2/3`).

4. **Timestamp `01:21:31` & `01:27:30` (`kf_018`–`kf_020`) — Singular Mapping Arrow & Ill-Conditioned Perturbation Entry**
   - **Original board & speech:**
     - Wrote $(0,1,0)^T = (1,0,0)^T$ instead of $(0,1,0)^T \mapsto (1,0,0)^T$ for the action of $S$ on $\hat{y}$.
     - For the ill-conditioned perturbation $S_\varepsilon$, wrote $S_\varepsilon(0,0,1)^T = (0, 0, 10^{-32})^T$, which still leaves the second row identically zero (so $S_\varepsilon$ would remain exactly singular rather than invertible/ill-conditioned, contrary to the lecturer's explicit statement that $S_\varepsilon \mathbf{x} = \mathbf{b}$ now has a unique solution for every $\mathbf{b}$).
   - **Silent correction applied:** Used the mapping arrow $\mapsto$ consistently, and placed the small entry $10^{-32}$ in the previously missing image direction, $S_\varepsilon \hat{z} = (0, 10^{-32}, 0)^T$ (i.e., $S_\varepsilon = \begin{pmatrix}0&1&0\\0&0&10^{-32}\\1&0&0\end{pmatrix}$), which is genuinely invertible with condition number $\kappa(S_\varepsilon) = 10^{32}$ and produces an exploding component $x_3 = 10^{32} b_2$ (mixing into all components in a generic rotated basis).
   - **Justification:** Preserves the exact geometric picture and numerical instability mechanism explained by the lecturer (`01:27:30`–`01:28:15`) while ensuring mathematical consistency.

5. **Timestamp `00:20:30` (`kf_003`) — Battery $V_2$ Polarity Drawing vs. KVL Sign**
   - **Original board:** Both loop currents $I_1, I_2$ were drawn clockwise and the right loop KVL was written $V_2 - I_2 R_2 - I_2 R_4 + I_3 R_6 = 0$, while the two parallel bars of $V_2$ were sketched casually with the top bar slightly longer.
   - **Silent correction applied:** Drew the right voltage source $V_2$ in the TikZ circuit diagram with its positive (long) terminal at the bottom, matching the clockwise loop orientation and the exact board KVL equation $V_2 - I_2 R_2 - I_2 R_4 + I_3 R_6 = 0$ and matrix $\begin{pmatrix}R_1+R_5+R_6 & -R_6 \\ -R_6 & R_2+R_4+R_6\end{pmatrix}\begin{pmatrix}I_1\\I_2\end{pmatrix}=\begin{pmatrix}V_1\\V_2\end{pmatrix}$.
   - **Justification:** Ensures full consistency between the schematic polarity, Kirchhoff's loop rule, and the board's exact matrix equation.
