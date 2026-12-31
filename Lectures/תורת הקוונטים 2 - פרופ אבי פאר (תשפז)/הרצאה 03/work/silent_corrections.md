# תיקונים שקטים — תורת הקוונטים 2, הרצאה 3

קובץ זה מתעד את כל התיקונים המתמטיים והפיזיקליים שהוטמעו בשקט בסיכום ההרצאה (`summary.tex`) בעקבות אימות צולב מול תמונות הלוח, התמלול ובדיקות אלגבריות.

---

### 1. סדר וסימן ביחס החילוף של אופרטורי הסולם עם $J_z$ (`00:05:00`–`00:08:16`, `kf_003`, `kf_007`)
- **במקור (על הלוח):** נכתב $[J_\pm, J_z] = \pm \hbar J_\pm$ (ובדיבור נאמר "פלוס או מינוס $\hbar J_\pm$").
- **התיקון שהוטמע:** $[J_z, J_\pm] = \pm \hbar J_\pm$, ובאופן שקול $[J_\pm, J_z] = \mp \hbar J_\pm$.
- **נימוק:** מיחס החילוף היסודי $[J_i, J_j] = i\hbar\varepsilon_{ijk}J_k$ נובע $[J_z, J_\pm] = [J_z, J_x \pm i J_y] = i\hbar J_y \pm i(-i\hbar J_x) = \pm \hbar(J_x \pm i J_y) = \pm\hbar J_\pm$, בהתאמה גם למוסכמה מהרצאה 2.

---

### 2. זהות המכפלה של מטריצות פאולי (`00:42:08`–`00:43:30`, `kf_015`, `kf_017`)
- **במקור (על הלוח ובדיבור):** נכתב $\sigma_i \sigma_j = \delta_{ij} I$ ונאמר שהמטריצות אורתוגונליות זו לזו תחת כפל מטריצות עבור $i \ne j$.
- **התיקון שהוטמע:** הוצגה האלגברה המלאה והנכונה של מטריצות פאולי:
  $$\sigma_i^2 = \idop, \qquad \{\sigma_i, \sigma_j\} = 2\delta_{ij}\idop, \qquad [\sigma_i, \sigma_j] = 2i\varepsilon_{ijk}\sigma_k, \qquad \sigma_i\sigma_j = \delta_{ij}\idop + i\varepsilon_{ijk}\sigma_k,$$
  לצד האורתוגונליות ביחס למכפלה הפנימית של הילברט–שמידט (עקבה): $\frac{1}{2}\mathrm{Tr}(\sigma_i\sigma_j) = \delta_{ij}$.
- **נימוק:** עבור $i \neq j$ מכפלת שתי מטריצות פאולי שונות אינה אפס (למשל $\sigma_x \sigma_y = i\sigma_z \neq 0$). רק האנטי-קומוטטור והעקבה מתאפסים עבור $i \neq j$.

---

### 3. פקטור $1/\hbar$ ועקביות סימן ביוצרי הזזה בזמן ובמרחב (`00:56:45`–`01:00:39`, `01:29:00`, `01:37:22`, `kf_019`, `kf_029`, `kf_032`)
- **במקור (על הלוח ובדיבור):**
  - באופרטור ההתפתחות בזמן הושמט $1/\hbar$ ($e^{-iHt}$ ולעיתים $e^{+iHt_0}$ ללא מינוס ו-$1/\hbar$, תוך אמירה מפורשת שהקבוע $\hbar$ והסימן הושמטו לקיצור).
  - באופרטור ההזזה במרחב נכתב $e^{-\frac{i}{\hbar}\vec{p}\cdot\vec{x}_0}|\psi(x)\rangle = |\psi(x+x_0)\rangle$ (ולאחר מכן $U(x_0) = e^{i p_x x_0}$).
- **התיקון שהוטמע:** שוחזר באופן עקבי בכל המשוואות הפקטור $1/\hbar$ והסימן התקני של טרנספורמציות אקטיביות:
  $$U(\tau) = e^{-\frac{i}{\hbar}H\tau}, \qquad T(\vec{x}_0) = e^{-\frac{i}{\hbar}\vec{p}\cdot\vec{x}_0}, \qquad \bigl(T(\vec{x}_0)\psi\bigr)(\vec{r}) = \psi(\vec{r} - \vec{x}_0)$$
  (בעוד ש-$e^{+\frac{i}{\hbar}\vec{p}\cdot\vec{x}_0}\psi(\vec{r}) = \psi(\vec{r} + \vec{x}_0)$).
- **נימוק:** מהצגת התנע $\vec{p} = -i\hbar\nabla$ מתקבל $-\frac{i}{\hbar}\vec{p}\cdot\vec{x}_0 = -\vec{x}_0\cdot\nabla$, ומטור טיילור $e^{-\vec{x}_0\cdot\nabla}\psi(\vec{r}) = \psi(\vec{r}-\vec{x}_0)$ (הזזה אקטיבית של חבילת הגל ב-$+\vec{x}_0$ מעתיקה את ערכה מ-$\vec{r}-\vec{x}_0$ ל-$\vec{r}$).

---

### 4. סימנים בגזירת יוצר הסיבובים ובטרנספורמציית אופרטורים תחת סיבוב (`01:01:15`–`01:46:22`, `kf_021`–`kf_035`)
- **במקור (על הלוח):**
  1. במעבר מהזהות הווקטורית המשולשת (`kf_026`) נכתב $-\nabla\psi\cdot(d\vec{\alpha}\times\vec{r}) = -[(\nabla\times\vec{r})\cdot\hat{n}\,d\alpha]\psi$ במקום $+[(\nabla\times\vec{r})\cdot\hat{n}\,d\alpha]\psi = -[(\vec{r}\times\nabla)\cdot\hat{n}\,d\alpha]\psi$.
  2. במעבר לאופרטור התנע הזוויתי (`kf_028`) נכתב $\nabla\times\vec{r} = -\frac{i}{\hbar}\vec{p}\times\vec{r} = -\frac{i}{\hbar}\vec{L}$, תוך שני היפוכי סימן שהתקזזו חלקית ($\nabla = +\frac{i}{\hbar}\vec{p}$ ולא $-\frac{i}{\hbar}\vec{p}$, ו-$\vec{p}\times\vec{r} = -\vec{r}\times\vec{p} = -\vec{L}$), מה שהוביל בטעות לסימן פלוס באקספוננט של סיבוב אקטיבי: $U(\alpha,\hat{n}) = e^{+\frac{i}{\hbar}\alpha\,\vec{J}\cdot\hat{n}}$.
  3. בדוגמת הסיבוב של $J_x$ ו-$S_x$ סביב ציר $z$ (`kf_033`):
     - היפוך סימנים באקספוננטים ביחס ל-$O' = U O U^\dagger$ שנקבע בלוח העליון (`kf_030`), תוך כתיבת $J_x' = e^{-\frac{i}{\hbar}J_z\alpha} J_x e^{+\frac{i}{\hbar}J_z\alpha}$.
     - השמטת הפקטור $\frac{\hbar}{2}$ בצד ימין של המשוואה עבור $S_x'$ (כך שמהמטריצה חושב למעשה $\sigma_x'$).
     - תוצאת מכפלת המטריצות $\begin{pmatrix} e^{-i\alpha/2} & 0 \\ 0 & e^{i\alpha/2} \end{pmatrix}\begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}\begin{pmatrix} e^{i\alpha/2} & 0 \\ 0 & e^{-i\alpha/2} \end{pmatrix}$ היא $\begin{pmatrix} 0 & e^{-i\alpha} \\ e^{i\alpha} & 0 \end{pmatrix} = \cos\alpha\,\sigma_x + \sin\alpha\,\sigma_y$, בעוד שעל הלוח נרשם $\sigma_x' = \cos\alpha\,\sigma_x - \sin\alpha\,\sigma_y$.
- **התיקון שהוטמע:**
  - תוקנו כל שלבי הגזירה האלגברית כך שיתקבלו בעקביות מלאה מהסיבוב האקטיבי $\psi'(\vec{r}) = \psi(\vec{r} - d\vec{\alpha}\times\vec{r})$:
    $$(d\vec{\alpha}\times\vec{r})\cdot\nabla = d\vec{\alpha}\cdot(\vec{r}\times\nabla) = \frac{i}{\hbar}d\vec{\alpha}\cdot(\vec{r}\times\vec{p}) = \frac{i}{\hbar}(\vec{L}\cdot\hat{n})\,d\alpha,$$
    ומכאן אופרטור הסיבוב האקטיבי התקני:
    $$U(\alpha, \hat{n}) = e^{-\frac{i}{\hbar}\alpha\,\vec{J}\cdot\hat{n}}, \qquad |\psi'\rangle = U(\alpha,\hat{n})|\psi\rangle.$$
  - בטרנספורמציית אופרטורים המשמרת ערכי תצפית ($\langle\psi'|O|\psi'\rangle = \langle\psi|O'|\psi\rangle$, בהקבלה ישירה לתמונת הייזנברג שהוצגה על הלוח):
    $$O' = U^\dagger(\alpha,\hat{n})\,O\,U(\alpha,\hat{n}) = e^{+\frac{i}{\hbar}\alpha\,\vec{J}\cdot\hat{n}}\,O\,e^{-\frac{i}{\hbar}\alpha\,\vec{J}\cdot\hat{n}}.$$
  - בחישוב המטריציוני המפורש עבור ספין-$1/2$ תחת סיבוב בזווית $\alpha$ סביב ציר $z$:
    $$S_x' = U^\dagger(\alpha,\hat{z})\,S_x\,U(\alpha,\hat{z}) = \frac{\hbar}{2}\begin{pmatrix} e^{i\alpha/2} & 0 \\ 0 & e^{-i\alpha/2} \end{pmatrix}\begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}\begin{pmatrix} e^{-i\alpha/2} & 0 \\ 0 & e^{i\alpha/2} \end{pmatrix} = \frac{\hbar}{2}\begin{pmatrix} 0 & e^{i\alpha} \\ e^{-i\alpha} & 0 \end{pmatrix} = \cos\alpha\,S_x - \sin\alpha\,S_y$$
    (ובהתאמה $\sigma_x' = \cos\alpha\,\sigma_x - \sin\alpha\,\sigma_y$, ועבור $\alpha = \pi/2$ מתקבל $\sigma_x' = -\sigma_y$), ובמצב הספינורי $|\psi'\rangle = U(\alpha,\hat{z})\binom{a}{b} = \binom{a\,e^{-i\alpha/2}}{b\,e^{+i\alpha/2}}$, אשר מקיים $|\psi(2\pi)\rangle = -|\psi(0)\rangle$.
- **נימוק:** מוסכמת הסימנים המתוקנת מבטיחה עקביות מלאה בין (א) הגזירה מפונקציית הגל $\psi'(\vec{r}) = \psi(\vec{r}-d\vec{\alpha}\times\vec{r})$, (ב) הפעולה האקטיבית על פונקציות קונקרטיות (כגון $f(x,y)=x \mapsto y$ בסיבוב $\pi/2$), (ג) הגדרת טרנספורמציית האופרטור $O' = U^\dagger O U$ מערכי תצפית, ו-(ד) התוצאה הסופית $\sigma_x' = \cos\alpha\,\sigma_x - \sin\alpha\,\sigma_y$ ו-$|\psi(2\pi)\rangle = -|\psi(0)\rangle$ שנרשמו על הלוח.

---

### 5. נרמול מפורש ופרשנות גאומטרית של המצב $|j_{\mathrm{tot}}=1, m_{\mathrm{tot}}=0\rangle$ (`02:01:36`–`02:04:50`, `kf_040`, `kf_041`)
- **במקור (על הלוח ובדיבור):**
  - על הלוח נכתב $|j_{\mathrm{tot}}=1, m_{\mathrm{tot}}=0\rangle = J_-^{\mathrm{tot}}|\frac{1}{2},\frac{1}{2}\rangle = |-\frac{1}{2},\frac{1}{2}\rangle + |\frac{1}{2},-\frac{1}{2}\rangle$ תוך השמטת מקדמי הנרמול ($\sqrt{2}\hbar$ ו-$\hbar$) וציון מילולי שחסר פקטור נרמול $\frac{1}{\sqrt{2}}$.
  - בדיבור (`02:01:36`) הוזכר באופן לא-פורמלי שהמצב $M=0$ הוא "בדיוק המצב שהם מאונכים אחד לשני".
- **התיקון שהוטמע:**
  - הוצג הגזירה המנורמלת המלאה: $J_-^{\mathrm{tot}}|1,1\rangle = \sqrt{2}\hbar|1,0\rangle$ מול $(S_-^{(1)} + S_-^{(2)})|\uparrow\uparrow\rangle = \hbar(|\downarrow\uparrow\rangle + |\uparrow\downarrow\rangle)$, ומכאן $|1,0\rangle = \frac{1}{\sqrt{2}}(|\downarrow\uparrow\rangle + |\uparrow\downarrow\rangle)$.
  - הובהר שהמצב $|1,0\rangle$ הוא חלק משלישיית $j_{\mathrm{tot}}=1$ בעל היטל כולל $m_{\mathrm{tot}}=0$ על ציר $z$ (ספינים מקבילים במישור $xy$ בעלי תנע זוויתי כולל $j_{\mathrm{tot}}=1$, ולא מאונכים).
- **נימוק:** שוויון מדויק בין צדדי המשוואה דורש את מקדמי הנרמול המלאים $C^-_{1,1} = \sqrt{2}\hbar$ ו-$C^-_{1/2,1/2} = \hbar$, וההסבר הפיזיקלי מונע בלבול עם המצב הסינגלטי $j_{\mathrm{tot}}=0$.
