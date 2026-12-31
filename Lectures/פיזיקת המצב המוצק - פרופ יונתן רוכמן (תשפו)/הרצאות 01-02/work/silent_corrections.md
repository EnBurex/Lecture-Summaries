# Silent Corrections Log — Solid State Physics (Lectures 1–2)

The following genuine slips of the tongue, board typos, missing factors, or sign errors were verified against both the audio transcripts and whiteboard keyframes (and Python numerical checks), confirmed NOT to be deliberate course conventions, and silently corrected in `summary.tex`.

*(Deliberate course conventions preserved faithfully: SI Lorentz force $\vec{F} = -e(\vec{E}+\vec{v}\times\vec{B})$, Fourier convention $e^{-i\omega t}$ yielding $\sigma(\omega) = \sigma_D/(1-i\omega\tau)$, and Hall coefficient sign convention $R_H \equiv \rho_{xy}/B = +1/(en)$, positive for electrons and negative for holes.)*

1. **L1 `00:21:54` (`work/lec01/keyframes/kf_009_00-29-07.jpg`, `kf_012_00-42-15.jpg`) — Amorphous metallic glass $\mathrm{FeB}$:**
   - **Original:** Board correctly wrote `FeB` (iron–boron amorphous metallic alloy), while speech said "ברזל-בריליום" (iron–beryllium).
   - **Applied correction:** Used $\mathrm{FeB}$ (ברזל–בור) in `summary.tex`.
   - **Justification:** Board notation matches the standard amorphous ferromagnet/metallic glass $\mathrm{FeB}$; "בריליום" was a slip of the tongue for "בור" (boron).

2. **L1 `01:08:16` (`work/lec01/keyframes/kf_020_01-14-15.jpg`, `kf_023_01-36-21.jpg`) — Dulong–Petit table column header:**
   - **Original:** Tabulated room-temperature values (`Al: 0.97`, `Cu: 1.01`, `Au: 1.02`, `Ag: 0.97`, `diamond: 0.25`) under column header `R/N`.
   - **Applied correction:** Labeled the column $C_V / (3R)$ (dimensionless ratio of measured molar heat capacity to the Dulong–Petit value $3R$).
   - **Justification:** $R/N = k_B$ is a universal constant, whereas $C_V/(3R)$ at room temperature equals $\approx 0.97\text{--}1.02$ for metals and $\approx 0.25$ for diamond.

3. **L1 `01:37:55`–`01:40:55` (`work/lec01/keyframes/kf_024_01-40-03.jpg`, `kf_026_01-44-09.jpg`) — Einstein model partition function, $\hbar$, $k_B$, and $3N$ factors:**
   - **Original:** (a) Wrote $Z = \frac{e^{-\beta\omega_0/2}}{1 - e^{-\beta\omega_0}} = \frac{2}{\sinh(\beta\omega_0/2)}$ (factor of $2$ in numerator instead of denominator); (b) omitted the zero-point term $+\frac{1}{2}$ in $H$ while including it in $\varepsilon_n = \hbar\omega_0(n+\frac{1}{2})$; (c) dropped $\hbar$ in $Z, U, C_V$ while keeping $\hbar\omega_0/k_B$ on the plot axis, and omitted $k_B$ (and $3N$) in $C_V = \frac{(\beta\omega_0/2)^2}{\sinh^2(\beta\omega_0/2)}$.
   - **Applied correction:** Restored exact $Z_1 = \frac{1}{2\sinh(\beta\hbar\omega_0/2)}$, zero-point energy in $H$, and full dimensional factors $\hbar$, $k_B$, and $3N$ in $U$ and $C_V$.
   - **Justification:** $e^{x} - e^{-x} = 2\sinh x \implies \frac{e^{-x}}{1-e^{-2x}} = \frac{1}{2\sinh x}$; restoring $\hbar, k_B, 3N$ ensures dimensional consistency across all equations and plots.

4. **L1 `01:42:55` (`work/lec01/keyframes/kf_026_01-44-09.jpg`, `kf_027_01-47-08.jpg`) — Low-$T$ asymptotic prefactor in Einstein model:**
   - **Original:** Annotated the low-temperature decay on the plot as $\beta e^{-\beta\omega_0}$.
   - **Applied correction:** Presented the exact low-temperature asymptotic form $C_V \approx 3 N k_B (\beta\hbar\omega_0)^2 e^{-\beta\hbar\omega_0}$.
   - **Justification:** As $x = \beta\hbar\omega_0 \to \infty$, $\frac{(x/2)^2}{\sinh^2(x/2)} \approx \frac{x^2/4}{(e^{x/2}/2)^2} = x^2 e^{-x}$, so the prefactor is quadratic in $\beta$, not linear.

5. **L1 `01:47:45`, `01:51:10` (`work/lec01/keyframes/kf_029_01-52-26.jpg`, `pdf2_early/page-06.png`) — 3D Debye $T^3$ prefactor:**
   - **Original:** Boxed $C_D \sim \frac{\pi^2 V k_B^4}{120(\hbar v)^3} T^3$ on the board (and confirmed `120` aloud). The handwritten notes (`pdf2_early/page-06.png`) show the exact source of the discrepancy: summing over a single polarization instead of $3$ (factor of $3$) and substituting $x = \hbar v_s k/(k_B T)$ into $\coth(\frac{\hbar v_s k}{2 k_B T})$ while dropping the factor of $1/2$ in the argument (scaling $\int x^3\,dx$ by $2^4 = 16$, total factor $3 \times 16 = 48$). Note that `pdf2_early/page-05.png` itself correctly states the dimensionless form $C_D \sim N \frac{12\pi^4}{5}(T/\Theta_D)^3$.
   - **Applied correction:** Presented the exact 3D isotropic Debye result $C_V(T) = \frac{2\pi^2 V k_B^4}{5(\hbar v)^3} T^3 = \frac{12\pi^4}{5} N k_B \left(\frac{T}{\Theta_D}\right)^3$ (with full derivation in an `aibox`).
   - **Justification:** For 3 acoustic polarizations in 3D, $U(T) = 3V \int_0^\infty \frac{4\pi k^2\,dk}{(2\pi)^3}\frac{\hbar v k}{e^{\beta\hbar v k}-1} = \frac{\pi^2 V k_B^4}{10(\hbar v)^3} T^4$ (verified numerically via SciPy: $\int_0^\infty \frac{x^3\,dx}{e^x-1} = \frac{\pi^4}{15}$), so $C_V = \partial U/\partial T = \frac{2\pi^2 V k_B^4}{5(\hbar v)^3} T^3$ (larger than $\pi^2/120$ by a factor of $48$).

6. **L2 `00:56:15`–`01:00:14` (`work/lec02/keyframes/kf_026_01-00-14.jpg`, `kf_028_01-04-16.jpg`, `pdf3_drude/page-05.png`) — Hall effect table column label:**
   - **Original:** Tabulated values (`Li: 0.8`, `Na: 1.2`, `K: 1.1`, `Cu: 1.5`, `Be: -0.2`, `Mg: -0.4`) alongside atomic valence (`1, 1, 1, 1 (?), 2, 2`), initially written on the board as $R_H / (en)$ and then changed to $R_H e n$.
   - **Applied correction:** Labeled the tabulated dimensionless quantity $(R_H e n_{\mathrm{atom}})^{-1} = n_{\mathrm{eff}} / n_{\mathrm{atom}}$ (matching both Ashcroft & Mermin Table 1.4 and the lecturer's own handwritten notes `pdf3_drude/page-05.png`, which explicitly write $(R_H e n)^{-1}$).
   - **Justification:** Confirmed both by `pdf3_drude/page-05.png` and by numerical verification against experimental Hall coefficients (e.g., $\mathrm{Be}$ gives $-0.21$, $\mathrm{Li}$ gives $0.78$).

7. **L2 `01:05:00` (`work/lec02/keyframes/kf_029_01-06-26.jpg`, `kf_031_01-10-16.jpg`) — High-frequency limit sign of AC Drude conductivity:**
   - **Original:** From $\sigma(\omega) = \frac{\sigma_D}{1 - i\omega\tau}$, wrote for $\omega \gg 1/\tau$: $\sigma = \frac{\sigma_D}{i\omega\tau} = \frac{e^2 n}{i m \omega}$ (dropped the minus sign).
   - **Applied correction:** Wrote $\sigma(\omega) \approx \frac{\sigma_D}{-i\omega\tau} = \frac{i e^2 n}{m\omega}$.
   - **Justification:** Consistent with the course Fourier convention $e^{-i\omega t}$ ($d/dt \to -i\omega$), for $\omega\tau \gg 1$ we have $1 - i\omega\tau \approx -i\omega\tau$, and directly from $-i\omega\vec{p}_\omega = -e\vec{E}_\omega$ we obtain $\vec{j}_\omega = -\frac{en}{m}\vec{p}_\omega = \frac{i e^2 n}{m\omega}\vec{E}_\omega$.

8. **L2 `01:19:00`–`01:20:30` (`work/lec02/keyframes/kf_035_01-19-46.jpg`, `kf_036_01-22-21.jpg`, `pdf3_drude/page-10.png`) — Numerical prefactor of $L_0$ and Wiedemann–Franz table column header:**
   - **Original:** (a) Wrote $L_0 = \frac{d k_B^2}{2 e^2} \approx d \times 3 \times 10^{-9}\,\mathrm{W\cdot\Omega/K^2}$ on the board (whereas `pdf3_drude/page-10.png` correctly states $L_0 = \frac{3 k_B^2}{2 e^2} \approx 1.11 \times 10^{-8}\,\mathrm{W\cdot\Omega/K^2}$ in 3D); (b) labeled the experimental table on the board as $L/L_0$ while copying the numerical values (`Li: 2.2`, `Na: 2.12`, `Cu: 2.2`, `Mg: 2.5`, `Bi: 3.5`) directly from `pdf3_drude/page-10.png`, where the column is actually $L \times 10^8\;[\mathrm{W\cdot\Omega/K^2}]$ (`Li: 2.22`, `Na: 2.12`, `Cu: 2.2`, `Fe: 2.6`, `Mg: 2.53`, `Bi: 3.53`, `Drude: 1.11`).
   - **Applied correction:** Used exact rounded value $L_0 = \frac{d k_B^2}{2 e^2} \approx d \times 3.71 \times 10^{-9}\,\mathrm{W\cdot\Omega/K^2}$ ($1.11 \times 10^{-8}\,\mathrm{W\cdot\Omega/K^2}$ in $d=3$), and tabulated/plotted the physical Lorenz numbers $L \times 10^8\;[\mathrm{W\cdot\Omega/K^2}]$ from `pdf3_drude/page-10.png` alongside Drude ($1.11$) and Sommerfeld ($2.44$).
   - **Justification:** Direct evaluation gives $\frac{k_B^2}{2e^2} = 3.7129 \times 10^{-9}\,\mathrm{W\cdot\Omega/K^2}$ and $L_0(d=3) = 1.1139 \times 10^{-8}\,\mathrm{W\cdot\Omega/K^2}$; the experimental values `2.22, 2.12, 2.20, 2.53, 2.60, 3.53` are indeed $L \times 10^8\;[\mathrm{W\cdot\Omega/K^2}]$ (confirmed by both Ashcroft & Mermin Table 1.6 and `pdf3_drude/page-10.png`).
