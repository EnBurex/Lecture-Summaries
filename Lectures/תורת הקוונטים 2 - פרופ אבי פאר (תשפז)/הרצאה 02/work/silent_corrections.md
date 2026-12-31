# תיקונים שקטים — תורת הקוונטים 2, הרצאה 2

תיעוד פנימי של תיקוני סימנים, פקטורים וכתיב שבוצעו בשקט בסיכום (`summary.tex`) לאחר אימות מול תמונות הלוח (`work/keyframes/`) ובדיקה מתמטית/נומרית בפייתון. כל מקרה נבדק מראש לוודא שאינו מוסכמת קורס מכוונת.

---

## 1. סימן באופרטור התנע ופקטור $\hbar^2$ באופרטור האנרגיה הקינטית
- **חותמת זמן / לוח:** `00:31:45`–`00:33:05` (`kf_011`, `kf_012`), וכן `01:03:00` (`kf_022`).
- **בלוח/בדיבור:** נכתב $\hat{p}_x = i\hbar\frac{\partial}{\partial x}$, $\hat{\vec{p}} = i\hbar\nabla$, $p_z = i\hbar\frac{\partial}{\partial z}$ (ללא סימן מינוס), וכן $\frac{\hat{p}^2}{2m}\psi = \frac{-\nabla^2\psi}{2m}$ (ללא פקטור $\hbar^2$).
- **בדיקת מוסכמת קורס:** אינה מוסכמת קורס — מיד לאחר מכן (`00:34:40`, `kf_014`) נכתב יחס החילוף הקנוני $[x, p_x] = +i\hbar$ (המחייב $\hat{p}_x = -i\hbar\frac{\partial}{\partial x}$), ובהמשך (`00:58:25`, `kf_020`) נכתבים $L_z = -i\hbar\frac{\partial}{\partial\phi}$ ו-$L^2 = -\hbar^2[\dots]$.
- **תיקון שהוחל בסיכום:** הוצגו הביטויים המדויקים $\hat{p}_x = -i\hbar\frac{\partial}{\partial x}$, $\hat{\vec{p}} = -i\hbar\nabla$, ו-$\frac{\hat{p}^2}{2m}\psi = -\frac{\hbar^2}{2m}\nabla^2\psi$.

## 2. ביטויי $L_x$ ו-$L_y$ בקואורדינטות כדוריות
- **חותמת זמן / לוח:** `01:00:15` (`kf_020`–`kf_022`).
- **בלוח/בדיבור:** נכתבו על הלוח
  $$L_x = i\hbar\left(\sin\theta\frac{\partial}{\partial\theta} + \cot\theta\cos\phi\frac{\partial}{\partial\phi}\right), \qquad L_y = i\hbar\left(\cos\theta\frac{\partial}{\partial\theta} + \cot\theta\sin\phi\frac{\partial}{\partial\phi}\right).$$
- **אימות:** בדיקה נומרית בפייתון על פונקציית מבחן כללית הראתה כי הביטויים שעל הלוח מפירים את $[L_x, L_y] = i\hbar L_z$ (שגיאה $\sim 1.71$), בעוד הביטויים התקניים
  $$L_x = i\hbar\left(\sin\phi\frac{\partial}{\partial\theta} + \cot\theta\cos\phi\frac{\partial}{\partial\phi}\right), \qquad L_y = i\hbar\left(-\cos\phi\frac{\partial}{\partial\theta} + \cot\theta\sin\phi\frac{\partial}{\partial\phi}\right)$$
  מקיימים $[L_x, L_y] = i\hbar L_z$ בדיוק מכונה ($5\times 10^{-10}$) ומניבים ישירות את $L_\pm = \hbar e^{\pm i\phi}\left(\pm\frac{\partial}{\partial\theta} + i\cot\theta\frac{\partial}{\partial\phi}\right)$.
- **תיקון שהוחל בסיכום:** הוצגו הביטויים המדויקים עבור $L_x$ ו-$L_y$ בקואורדינטות כדוריות.

## 3. כפילות הפקטור $e^{im\phi}$ בכתיבת ההרמוניות הספריות
- **חותמת זמן / לוח:** `01:05:25` (`kf_022`).
- **בלוח/בדיבור:** נכתב $|\ell, m\rangle \longrightarrow Y_{\ell m}(\theta,\phi)\,e^{im\phi}$.
- **אימות:** ההרמוניה הספירית $Y_{\ell m}(\theta,\phi)$ כבר כוללת בתוכה את התלות האזימוטלית $e^{im\phi}$ (דרך $Y_{\ell m}(\theta,\phi) \propto P_\ell^m(\cos\theta)\,e^{im\phi}$).
- **תיקון שהוחל בסיכום:** נכתב $\langle\theta,\phi|\ell,m\rangle = Y_{\ell m}(\theta,\phi) \propto P_\ell^m(\cos\theta)\,e^{im\phi}$ ללא כפילות.

## 4. פקטור $i$ ביחס החילוף $[J_i, J_j]$ וסימנים בפיתוח $[J_z, J_\pm]$ (תוקן עצמית על הלוח)
- **חותמת זמן / לוח:** `01:10:25`–`01:21:15` (`kf_024`–`kf_027`) וכן `01:26:35`–`01:28:15` (`kf_030`).
- **בלוח/בדיבור:** בתחילה נשמט $i$ בכתיבת $[J_i, J_j] = \hbar\varepsilon_{ijk}J_k$, ובמהלך החישוב של $[J_z, J_\pm]$ ו-$J_z J_+|j,m\rangle$ היו טעויות סימן זמניות שתוקנו על הלוח בעקבות הערות סטודנטים.
- **תיקון שהוחל בסיכום:** הוצג הפיתוח הנקי והישיר מתוך $[J_i, J_j] = i\hbar\varepsilon_{ijk}J_k$, תוך קבלת $[J_z, J_\pm] = \pm\hbar J_\pm$ ו-$[J_+, J_-] = 2\hbar J_z$.

## 5. כתיב אחיד של קטים וסדר אינדקסים בחישוב $|C^\pm_{j,m}|^2$
- **חותמת זמן / לוח:** `01:36:04`–`01:51:04` (`kf_036`–`kf_040`).
- **בלוח/בדיבור:** נכתבו באופן רגעי $|C^+_{j,m}|j,m\rangle|^2$ במקום $\|C^+_{j,m}|j,m+1\rangle\|^2$, וכן $\langle m,j|\cdots|m,j\rangle$ בהיפוך אינדקסים במקום $\langle j,m|\cdots|j,m\rangle$, וכן $m(m+1)$ במקום $m(m-1)$ ב-$|C^-_{j,m}|^2$ שתוקן מיד בעל-פה ועל הלוח (`01:50:40`).
- **תיקון שהוחל בסיכום:** נעשה שימוש עקבי בכתיב $|j,m\rangle$ ו-$\langle j,m|$, עם הביטויים המדויקים $|C^\pm_{j,m}|^2 = \hbar^2[j(j+1) - m(m\pm 1)]$.
