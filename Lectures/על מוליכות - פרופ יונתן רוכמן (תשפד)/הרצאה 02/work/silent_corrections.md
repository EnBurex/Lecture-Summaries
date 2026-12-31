# תיעוד תיקונים שקטים (Silent Corrections Log) — על-מוליכות, הרצאה 2

קובץ זה מתעד טעויות חישוב, שגיאות סימן, השמטות פקטורים או פליטות עט מהלוח ומרשימות ההרצאה (`Lecture 2 - many body path integrals.pdf` עמודים 11–23 ו-`Lecture 3 - The weakly interacting Bose gas.pdf` עמודים 1–5) שתוקנו בשקט ב-`summary.tex` לאחר אימות מתמטי ומול מוסכמות הקורס.

---

1. **ייצוג קוטבי (צפיפות--פאזה) של האיבר הדינמי** (`Lecture 2 PDF`, עמ' 13 — דולג בהרצאה ב-`00:32:22`)
   - **מקור (רשימות):** נכתב $\bar\psi\partial_\tau\psi \approx -i\dot\theta\,\delta\rho + \rho_0(-i\dot\theta + \tfrac{\delta\dot\rho}{2})$ עבור $\psi = \sqrt{\rho_0+\delta\rho}\,e^{i\theta}$, $\bar\psi = \sqrt{\rho_0+\delta\rho}\,e^{-i\theta}$.
   - **תיקון שהוחל:** $\bar\psi\partial_\tau\psi = i\,\delta\rho\,\partial_\tau\theta + \partial_\tau\bigl(i\rho_0\theta + \tfrac{1}{2}\delta\rho\bigr)$ (וללא קירוב — הזהות מדויקת).
   - **הנמקה:** גזירה ישירה מניבה $\partial_\tau(\sqrt{\rho}\,e^{i\theta}) = (\tfrac{\dot\rho}{2\sqrt{\rho}} + i\sqrt{\rho}\,\dot\theta)e^{i\theta}$, ובהכפלה ב-$\sqrt{\rho}\,e^{-i\theta}$ מתקבל $+i(\rho_0+\delta\rho)\dot\theta + \tfrac{1}{2}\delta\dot\rho$. ברשימות הופיע מינוס שגוי לפני $i\dot\theta$ ופקטור מיותר של $\rho_0$ לפני $\tfrac{\delta\dot\rho}{2}$ (אף בלתי עקבי ממדית).

2. **סימן האנרגיה החופשית $F$ מתוך פונקציית החלוקה $Z$** (`00:42:15`–`00:45:33`, `01:09:56`, `Lecture 2 PDF`, עמ' 15)
   - **מקור (לוח/רשימות):** ברשימות ובתחילה על הלוח נכתב $F = -\frac{\ln Z}{\beta} = -\frac{\xi}{\beta}\sum_{n,k}\ln(-i\omega_n + \varepsilon_k)$ מתוך $Z = \det[\beta(-i\hat\omega + \hat H - \mu\hat N)]^{-\xi}$.
   - **תיקון שהוחל:** $F = -\frac{1}{\beta}\ln Z = +\frac{\xi}{\beta}\sum_{n,k}\ln\bigl[\beta(-i\omega_n + \varepsilon_k)\bigr]$ (תוקן גם במהלך השיעור בעקבות הערת סטודנטים ב-`00:45:33` ו-`01:09:56`).
   - **הנמקה:** $\ln(\det A^{-\xi}) = -\xi\operatorname{Tr}\ln A$, ולכן $-\frac{1}{\beta}\ln Z = +\frac{\xi}{\beta}\sum_{n,k}\ln[\beta(-i\omega_n+\varepsilon_k)]$.

3. **סימן נוסחת השאריות בסכומי מצוברה ודוגמת פונקציית גרין** (`00:59:43`–`01:08:55`, `Lecture 2 PDF`, עמ' 18)
   - **מקור (לוח/רשימות):** נכתב $\sum_n h(i\omega_n) = +\sum_k \mathrm{Res}_{z=z_k}[h(z)g(z)]$ ללא סימן מינוס מהיפוך כיוון המסלול, וכתוצאה מכך בדוגמה $\frac{1}{\beta}\sum_n \frac{1}{-i\omega_n + \varepsilon}$ התקבל $\frac{-\xi}{e^{\beta\varepsilon}-\xi}$ (כלומר $+n_{\mathrm{FD}}$ לפרמיונים ו-$-n_{\mathrm{BE}}$ לבוזונים, ללא גורם ההתכנסות $e^{i\omega_n 0^+}$).
   - **תיקון שהוחל:**
     $$\sum_n h(i\omega_n) = -\sum_k \mathrm{Res}_{z=z_k}\bigl[h(z)g(z)\bigr], \qquad \frac{1}{\beta}\sum_n \frac{e^{i\omega_n 0^+}}{-i\omega_n + \varepsilon} = +\frac{\xi}{e^{\beta\varepsilon}-\xi} = \begin{cases} +n_{\mathrm{BE}}(\varepsilon), & \xi=+1,\\ -n_{\mathrm{FD}}(\varepsilon), & \xi=-1. \end{cases}$$
   - **הנמקה:** המסלול סביב הציר המדומה מכוון נגד כיוון השעון, ולכן בניפוחו לאינסוף הלולאות סביב קטבי $h(z)$ מכוונות עם כיוון השעון ותורמות סימן מינוס. עם $g(z)=\frac{\xi\beta}{e^{\beta z}-\xi}$ (שארית $+1$ ב-$z=i\omega_n$) ו-$h(z)=\frac{e^{z0^+}}{\beta(-z+\varepsilon)}$ (שארית $-\frac{1}{\beta}g(\varepsilon)$ ב-$z=\varepsilon$), המינוס הכפול מניב $+\frac{\xi}{e^{\beta\varepsilon}-\xi}$, התואם גם לחישוב נומרי ישיר בפייתון ולסדר הזמן $\langle\mathcal{T}_\tau a(\tau)a^\dagger(\tau+0^+)\rangle = \xi\langle a^\dagger a\rangle$.

4. **כיוון חתך הענף וסימני אינטגרציה בחלקים בחישוב האנרגיה החופשית** (`01:10:34`–`01:20:35`, `Lecture 2 PDF`, עמ' 19–20)
   - **מקור (רשימות/לוח):** ברשימות עמ' 19 שורטט חתך הענף של $\ln(\varepsilon_k - z)$ שמאלה ל-$-\infty$ עם גבול עליון $-\varepsilon_k$ (על הלוח תוקן הכיוון ימינה ל-$+\infty$), וכן בצעדי הביניים של האינטגרציה בחלקים היו סימני מינוס לא עקביים וזהות סוחוצקי--פלמל נרשמה ללא הערך העיקרי $\mathcal{P}\frac{1}{x}$.
   - **תיקון שהוחל:** הוצג גזירה עקבית ומלאה עם חתך ענף ב-$[\varepsilon_k,+\infty)$, כיוון מסלול מדויק ($\varepsilon_k \to +\infty$ מעל החתך, $+\infty \to \varepsilon_k$ מתחתיו), אנטי-נגזרת $v(x)=\ln(1-\xi e^{-\beta x})$ (המקיימת $v'(x) = +g(x)$), וזהות סוחוצקי--פלמל המלאה $\frac{1}{x \pm i0^+} = \mathcal{P}\frac{1}{x} \mp i\pi\delta(x)$, המובילות בבטחה ל-$F = \frac{\xi}{\beta}\sum_k \ln(1 - \xi e^{-\beta\varepsilon_k})$.

5. **השלמה לריבוע בפונקציונל היוצר $Z[\bar J, J]$** (`Lecture 2 PDF`, עמ' 21 — דולג בהרצאה ב-`01:21:30`)
   - **מקור (רשימות):** בשורת ההשלמה לריבוע ובאקספוננט שאחריה נכתב $(\psi_{k\omega} + G_{k\omega}\bar J_{k\omega})$ ו-$\bar J_{k\omega} G_{k\omega} \bar J_{k\omega}$ (קו עליון מיותר על $J_{k\omega}$).
   - **תיקון שהוחל:** $(\bar\psi_{k\omega} + \bar J_{k\omega} G_{k\omega}) G_{k\omega}^{-1} (\psi_{k\omega} + G_{k\omega} J_{k\omega}) - \bar J_{k\omega} G_{k\omega} J_{k\omega}$, כך שהאקספוננט הוא $\exp\bigl(+\sum_{k,\omega_n}\bar J_{k\omega_n} G_{k\omega_n} J_{k\omega_n}\bigr)$. כמו כן צוינה במפורש מוסכמת הנרמול היחידתי של התמרת פורייה ($\psi(\tau)=\frac{1}{\sqrt{\beta}}\sum_{\omega_n}e^{-i\omega_n\tau}\psi_{\omega_n}$) כדי שהגורם $\beta$ יהיה עקבי בין הפרקים.

6. **פעולת השדה האלקטרומגנטי בזמן ממשי ובזמן מדומה** (`Lecture 2 PDF`, עמ' 22–23 — דולג בהרצאה ב-`01:21:30`)
   - **מקור (רשימות):** בעמ' 22 נכתב $\frac{1}{16\pi}F_{\mu\nu}F^{\mu\nu}$ (ללא סימן מינוס), $\mathbf{B} = \nabla\times\mathbf{B}$ (במקום $\nabla\times\mathbf{A}$), ו-$\mathbf{E} = -\nabla A_0 + \partial_t\mathbf{A}$ (פלוס במקום מינוס).
   - **תיקון שהוחל:** $S_M[A_\mu] = -\frac{1}{16\pi}\int dt\,d^3x\,F_{\mu\nu}F^{\mu\nu} = \frac{1}{8\pi}\int dt\,d^3x\,(\mathbf{E}^2 - \mathbf{B}^2)$ עם $\mathbf{B} = \nabla\times\mathbf{A}$ ו-$\mathbf{E} = -\nabla A_0 - \partial_t\mathbf{A}$, כך שתחת סיבוב ויק $t = -i\tau$ ($\partial_t = i\partial_\tau$) ו-$A_0 \to iA_0^E$ מתקבל $\mathbf{E} \to i(-\nabla A_0^E - \partial_\tau\mathbf{A}) = i\mathbf{E}_E$ ומכאן $iS_M \to -S_E$ עם $S_E[A_\mu^E] = \frac{1}{8\pi}\int d\tau\,d^3x\,(\mathbf{E}_E^2 + \mathbf{B}^2) \ge 0$.

7. **המילטוניאן השדה הממוצע $H_{\mathrm{MF}}$ לגז בוזונים: איבר פוק וסימן קבוע העיבוי** (`01:36:40`–`01:48:40`, `Lecture 3 PDF`, עמ' 2)
   - **מקור (רשימות/לוח):** ברשימות עמ' 2 הופיע $2V_0 a_k^\dagger a_k + 2V_0 a_k^\dagger a_k$ (תוקן על הלוח ב-`01:37:40` ל-$2V_0 a_k^\dagger a_k + 2V_k a_k^\dagger a_k$). בנוסף, במסגרת של $H_{\mathrm{MF}}$ בעמ' 2 ועל הלוח (`kf_027`) נכתב האיבר הקבוע $-\frac{\rho_0^2\Omega V_0}{2}$ בסימן שלילי והושמט האיבר $-\mu\Omega\rho_0$ של מצב $k=0$, למרות שב-$E_{\mathrm{gs}}$ (עמ' 3 ו-`kf_030`) שניהם חזרו בסימנם הנכון $\Omega(\tfrac{1}{2}\rho_0^2 V_0 - \mu\rho_0)$.
   - **תיקון שהוחל:** $H_{\mathrm{MF}} = \Omega\bigl(\tfrac{1}{2}\rho_0^2 V_0 - \mu\rho_0\bigr) + \sum_{k\neq 0}\bigl(\tfrac{k^2}{2m}-\mu_k\bigr)a_k^\dagger a_k + \sum_{k\neq 0}\tfrac{\rho_0 V_k}{2}(a_k^\dagger a_{-k}^\dagger + a_{-k}a_k)$ עם $\mu_k = \mu - \rho_0 V_0 - \tfrac{\rho_0}{2}(V_k+V_{-k})$, באופן עקבי לחלוטין עם ההתפתחות של איבר האינטראקציה ועם $E_{\mathrm{gs}}$.

8. **פיתוח איבר אנרגיית נקודת האפס ב-$E_{\mathrm{gs}}$ בסדר נמוך ב-$V_0$** (`02:08:05`–`02:10:46`, `Lecture 3 PDF`, עמ' 4)
   - **מקור (לוח/רשימות):** ברשימות עמ' 4 ועל הלוח (`kf_033`) נכתב הפיתוח $\frac{1}{2}\bigl[\xi_k - \sqrt{\xi_k^2 - (\rho_0 V_0)^2}\bigr] \approx \frac{\rho_0^2 V_0^2}{2\sqrt{2m}}|k|$ (או $\frac{\rho_0 V^2|k|}{2\sqrt{2m}}$ על הלוח), שאינו עקבי ממדית (ממדי אנרגיה בחזקת $5/2$), וכן ברשימות עמ' 4 נכתב $E_{\mathrm{gs}} \approx \rho_0 V_0 - \mu + O(V_0^2)$ במקום צפיפות האנרגיה $\frac{E_{\mathrm{gs}}}{\Omega} \approx \frac{1}{2}\rho_0^2 V_0 - \mu\rho_0 + O(V_0^2)$.
   - **תיקון שהוחל:** הוצג הפיתוח המדויק בסדר נמוך באינטראקציה $V_0$ (עבור $\xi_k = \tfrac{k^2}{2m}-\mu+2\rho_0 V_0 \gg \rho_0 V_0$):
     $$\frac{1}{2}\left[\xi_k - \sqrt{\xi_k^2 - (\rho_0 V_0)^2}\right] = \frac{(\rho_0 V_0)^2}{4\xi_k} + O(V_0^4),$$
     המראה באופן ישיר ומדויק מדוע סכום נקודת האפס הוא מסדר $O(V_0^2)$, וכן הובהרה ההבחנה בין אנרגיית מצב היסוד $E_{\mathrm{gs}}$ לבין צפיפות האנרגיה $\mathcal{E}_{\mathrm{gs}} = E_{\mathrm{gs}}/\Omega = \frac{1}{2}\rho_0^2 V_0 - \mu\rho_0 + O(V_0^2)$.

9. **משוואת העקביות העצמית לשבר העיבוי** (`02:06:10`, `kf_032`)
   - **מקור (לוח):** נכתב בע"פ ובתוך מסגרת זמנית $\langle a_k a_{-k}\rangle = N_0$ (תוך שהמרצה ציין בעל-פה שאינו בטוח בנוסחה).
   - **תיקון שהוחל:** שימוש במשוואות העקביות העצמית המדויקות מרשימות הקורס (`Lecture 3 PDF`, עמ' 3): $\frac{\partial F}{\partial N_0} = 0$ (או $\frac{\partial E_{\mathrm{gs}}}{\partial N_0} = 0$ ב-$T=0$) ושימור מספר החלקיקים $N_0 + \sum_{k\neq 0}\langle a_k^\dagger a_k\rangle = N$, כאשר ב-$T=0$ מתקיים $\langle a_k^\dagger a_k\rangle = |v_k|^2$ (דלדול קוונטי), ובטמפרטורה סופית $\langle a_k^\dagger a_k\rangle = (|u_k|^2 + |v_k|^2)\,n_{\mathrm{BE}}(E_k) + |v_k|^2$.
