#!/usr/bin/env python3
"""Curated index terms across QFT lectures 1-12 with LaTeX-safe anchor resolution.

Format of each entry:
    (lec, head_he, head_en, sub_he, sub_en, pattern, min_line, max_line)
`head_he` (+ optional `head_en`) is ALWAYS the top-level index headword.
`sub_he` (+ optional `sub_en`) is ALWAYS the indented sub-entry (or "" if top-level).
"""
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]  # course dir
DATA = Path(__file__).resolve().parents[1] / "data"

CURATED = [
    # ==================== LECTURE 1 ====================
    (1, "תורת שדות קוונטית", "Quantum Field Theory, QFT", "", "", r"תורת שדות קוונטית", 95, 115),
    (1, "פרופגטור", "Propagator", "", "", r"הפרופגטור", 103, 120),
    (1, "פרופגטור", "Propagator", "חלקיק חופשי לא-יחסותי", "", r"הפרופגטור המדויק", 125, 145),
    (1, "סיבוב ויק", "Wick rotation", "", "", r"סיבוב ויק", 108, 125),
    (1, "משוואת הדיפוזיה", "Diffusion equation", "", "", r"משוואת הדיפוזיה", 112, 125),
    (1, "זמן מדומה (אוקלידי)", "Imaginary / Euclidean time", "", "", r"זמן מדומה", 115, 130),
    (1, "סיבתיות", "Causality", "", "", r"סיבתיות", 150, 225),
    (1, "קונוס האור", "Light cone", "", "", r"קונוס האור", 165, 225),
    (1, "צפיפות הלגרנז'יאן", "Lagrangian density", "", "", r"צפיפות הלגרנז'יאן", 232, 248),
    (1, "עקרון הפעולה הסטציונרית", "Stationary action principle", "", "", r"הפעולה", 232, 248),
    (1, "משוואות אוילר--לגרנז'", "Euler--Lagrange equations", "", "", r"משוואות אוילר--לגרנז'", 240, 265),
    (1, "שדה קליין--גורדון", "Klein--Gordon field", "", "", r"קליין--גורדון", 258, 271),
    (1, "משפט נתר", "Noether's theorem", "", "", r"משפט נתר", 273, 305),
    (1, "משפט נתר", "Noether's theorem", "זרם שמור ומטען שמור", "Conserved current and charge", r"זרם נתר", 290, 305),
    (1, "סימטריית פאזה $U(1)$", "U(1) phase symmetry", "", "", r"סימטריית פאזה|סימטריית", 306, 340),
    (1, "טנזור האנרגיה--תנע", "Energy--momentum tensor", "", "", r"טנזור האנרגיה--תנע", 375, 402),
    (1, "תנע קנוני צמוד", "Canonical conjugate momentum", "", "", r"התנע הקנוני הצמוד", 405, 425),
    (1, "המילטוניאן", "Hamiltonian", "שדה קליין--גורדון", "", r"ההמילטוניאן", 405, 455),
    (1, "קוונטיזציה קנונית", "Canonical quantization", "", "", r"יחסי חילוף קנוניים|קוונטיזציה", 453, 470),
    (1, "יחסי חילוף קנוניים", "Canonical commutation relations", "", "", r"יחסי חילוף קנוניים", 453, 470),
    (1, "אופרטורי יצירה והשמדה", "Creation and annihilation operators", "", "", r"אופרטורי|השמדה|יצירה", 498, 525),
    (1, "אנרגיית נקודת האפס", "Zero-point energy", "", "", r"אנרגיית נקודת האפס", 515, 532),
    (1, "מצב הוואקום", "Vacuum state", "", "", r"מצב הוואקום", 533, 558),
    (1, "אינווריאנטיות לורנץ", "Lorentz invariance", "", "", r"אינווריאנטיות לורנץ|אינווריאנטי לורנץ", 534, 571),
    (1, "תמונת הייזנברג", "Heisenberg picture", "", "", r"תמונת הייזנברג", 577, 600),
    (1, "פונקציית קורלציה דו-נקודתית", "Two-point correlation function", "", "", r"פונקציית הקורלציה הדו-נקודתית", 617, 645),
    (1, "סיבתיות", "Causality", "מיקרו-סיבתיות ומרווח דמוי-מרחב", "Microcausality", r"מרווח דמוי-מרחב|התאבכות הורסת", 660, 690),
    (1, "אנטי-חלקיקים", "Antiparticles", "", "", r"אנטי-חלקיק", 675, 692),

    # ==================== LECTURE 2 ====================
    (2, "שדה קליין--גורדון", "Klein--Gordon field", "בעיית צפיפות ההסתברות", "", r"צפיפות ההסתברות|אינו חיובי מוגדר", 95, 130),
    (2, "משוואת דיראק", "Dirac equation", "", "", r"משוואת דיראק", 183, 196),
    (2, "אלגברת קליפורד", "Clifford algebra", "", "", r"אלגברת קליפורד", 180, 195),
    (2, "מטריצות פאולי", "Pauli matrices", "", "", r"פאולי", 196, 235),
    (2, "הצגת דיראק", "Dirac representation", "", "", r"הצגת דיראק", 200, 220),
    (2, "ספין", "Spin", "ספין $1/2$ ממשוואת דיראק", "", r"ספין", 210, 230),
    (2, "ספינור דיראק", "Dirac spinor", "", "", r"ספינור דיראק", 243, 265),
    (2, "משוואות וייל", "Weyl equations", "", "", r"משוואות וייל", 285, 305),
    (2, "פרמיוני וייל", "Weyl fermions", "", "", r"פרמיוני וייל", 295, 325),
    (2, "חרוטי דיראק", "Dirac cones", "", "", r"חרוטי דיראק", 305, 325),
    (2, "נעילת ספין--תנע", "Spin--momentum locking", "", "", r"נעילת ספין--תנע", 310, 330),
    (2, "כיראליות (הליסיות)", "Chirality / Helicity", "", "", r"כיראלי|הליסיות", 280, 330),
    (2, "ספינור דיראק", "Dirac spinor", "ספינור צמוד", "Dirac adjoint", r"הספינורים הצמודים|משוואת דיראק הצמודה|ספינור.*צמוד", 390, 495),
    (2, "צימוד ספין--מסילה", "Spin--orbit coupling", "", "", r"צימוד ספין--מסילה|הצימוד ספין--מסילה", 420, 432),
    (2, "מטריצות גאמה", "Gamma matrices", "", "", r"מטריצות גאמה", 437, 465),
    (2, "סימון הנטוי של פיינמן", "Feynman slash notation", "", "", r"סימון הנטוי של פיינמן", 445, 460),
    (2, "זרם ההסתברות של דיראק", "Dirac probability current", "", "", r"זרם.*שמור|ארבע-זרם", 480, 504),
    (2, "אינווריאנטיות לורנץ", "Lorentz invariance", "טרנספורמציית ספינורים", "", r"טרנספורמציית לורנץ|ספינורים", 506, 540),
    (2, "מטריצות גאמה", "Gamma matrices", "מטריצה כיראלית $\\gamma^5$", "", r"כיראל|פסאודו-סקלר", 545, 595),
    (2, "קוונטיזציה פרמיונית", "Fermionic quantization", "", "", r"אנטי-חילוף|אנטי-קומוטציה", 645, 675),
    (2, "עקרון האיסור של פאולי", "Pauli exclusion principle", "", "", r"פאולי", 650, 710),
    (2, "ים דיראק", "Dirac sea", "", "", r"ים דיראק", 670, 715),
    (2, "קשר ספין--סטטיסטיקה", "Spin--statistics connection", "", "", r"אנטי-קומוטטור|סטטיסטיקה", 717, 760),

    # ==================== LECTURE 3 ====================
    (3, "אינטגרל המסלול", "Path integral", "", "", r"אינטגרל המסלול", 110, 120),
    (3, "מצב קוהרנטי", "Coherent state", "בוזוני", "Bosonic", r"מצב קוהרנטי בוזוני", 120, 140),
    (3, "פירוק היחידה", "Resolution of identity", "", "", r"אופרטור היחידה", 181, 200),
    (3, "סדר נורמלי", "Normal ordering", "", "", r"סדר נורמלי", 210, 225),
    (3, "אינטגרל גאוסי", "Gaussian integral", "בוזוני", "Bosonic", r"האינטגרל הגאוסי הבוזוני", 275, 289),
    (3, "משתני גרסמן", "Grassmann variables", "", "", r"גרסמן", 295, 320),
    (3, "משתני גרסמן", "Grassmann variables", "אינטגרל ברזין", "Berezin integral", r"ברזין|אינטגרציה", 315, 335),
    (3, "אינטגרל גאוסי", "Gaussian integral", "פרמיוני", "Fermionic", r"אינטגרל גאוסי|דטרמיננטה", 336, 356),
    (3, "מצב קוהרנטי", "Coherent state", "פרמיוני", "Fermionic", r"מצבים קוהרנטיים פרמיוניים|מצב קוהרנטי פרמיוני", 358, 415),
    (3, "בוזונים ופרמיונים", "Bosons and fermions", "אינטגרל מסלול מאוחד", "", r"הבוזוני לפרמיוני", 415, 425),
    (3, "פונקציית החלוקה הגרנד-קנונית", "Grand canonical partition function", "", "", r"פונקציית החלוקה", 448, 465),
    (3, "אינטגרל המסלול", "Path integral", "פיצול טרוטר", "Trotter decomposition", r"טרוטר|חלוקת הזמן", 448, 485),
    (3, "פעולה אוקלידית", "Euclidean action", "", "", r"בגבול הרצף", 488, 505),
    (3, "תנאי שפה מחזוריים ואנטי-מחזוריים", "Periodic / anti-periodic boundary conditions", "", "", r"אנטי-מחזוריים", 493, 505),
    (3, "מיפוי קוונטי--קלאסי", "Quantum--classical mapping", "", "", r"המיפוי הקוונטי--קלאסי", 570, 583),
    (3, "בעיית הסימן", "Sign problem", "", "", r"בעיית הסימן", 575, 584),
    (3, "תדירויות מצוברה", "Matsubara frequencies", "", "", r"תדירויות מצוברה", 590, 615),
    (3, "גז קוונטי חופשי", "Free quantum gas", "", "", r"גז חופשי|הגז החופשי", 639, 670),
    (3, "אנרגיה חופשית", "Free energy", "גז קוונטי חופשי", "", r"האנרגיה החופשית", 640, 670),
    (3, "סכומי מצוברה", "Matsubara sums", "", "", r"הציר המדומה", 685, 705),
    (3, "פונקציונל יוצר", "Generating functional", "", "", r"פונקציונל יוצר|הפונקציונל היוצר", 835, 865),
    (3, "פונקציית גרין", "Green's function", "חופשית", "Free", r"פונקציית גרין", 865, 880),
    (3, "סיבוב ויק", "Wick rotation", "זמן מדומה לזמן ממשי", "", r"סיבוב וויק|סיבוב ויק", 882, 910),

    # ==================== LECTURE 4 ====================
    (4, "סכומי מצוברה", "Matsubara sums", "חתך ענף ואנרגיה חופשית", "", r"חתך ענף", 252, 285),
    (4, "התפלגות פרמי--דיראק ובוז--איינשטיין", "Fermi--Dirac and Bose--Einstein distributions", "", "", r"בוזונים", 285, 295),
    (4, "קוואזי-חלקיקים", "Quasiparticles", "", "", r"קווזי-חלקיקים", 346, 370),
    (4, "מבודד מוט", "Mott insulator", "", "", r"מבודד מוט", 349, 360),
    (4, "סדר נאל", "Néel order", "", "", r"סדר נאל", 349, 360),
    (4, "תסכול גאומטרי", "Geometric frustration", "", "", r"מתוסכל גאומטרית|סריג קגומה", 350, 365),
    (4, "שברור", "Fractionalization", "", "", r"שברור", 350, 370),
    (4, "פונקציית גרין", "Green's function", "הופכי גרעין הפעולה", "", r"פונקציית גרין", 435, 455),
    (4, "פונקציונל יוצר", "Generating functional", "שדות מקור", "Source fields", r"שדות מקור", 452, 470),
    (4, "תורת $\\phi^4$", "Phi-fourth theory", "", "", r"תורת \$\\phi\^4\$", 488, 505),
    (4, "תורת ההפרעות", "Perturbation theory", "", "", r"תורת ההפרעות", 560, 580),
    (4, "משפט ויק", "Wick's theorem", "", "", r"משפט וויק|משפט ויק", 581, 605),
    (4, "טרנספורמציית האברד--סטרטונוביץ'", "Hubbard--Stratonovich transformation", "", "", r"האברד--סטרטונוביץ'", 641, 665),
    (4, "דיאגרמות פיינמן", "Feynman diagrams", "", "", r"דיאגרמות פיינמן|דיאגרמה", 673, 710),
    (4, "דיאגרמות פיינמן", "Feynman diagrams", "דיאגרמות לא-קשירות (בועות ואקום)", "Disconnected diagrams", r"לא-קשירות|בועות", 765, 800),
    (4, "כללי פיינמן", "Feynman rules", "תורת $\\phi^4$ הממשית", "", r"מערכת כללים אוניברסלית", 815, 825),
    (4, "דיאגרמת הראשן (טדפול)", "Tadpole diagram", "", "", r"ראשן|לולאה בודדת|טדפול", 862, 900),
    (4, "התבדרויות אינפרה-אדום ואולטרה-סגול", "IR and UV divergences", "", "", r"אולטרה-סגול|אינפרה-אדום", 865, 905),
    (4, "גורם סימטריה", "Symmetry factor", "", "", r"גורמי הסימטריה", 912, 950),
    (4, "גורם סימטריה", "Symmetry factor", "חבורת האוטומורפיזמים", "Automorphism group", r"אוטומורפיזמים", 1005, 1050),

    # ==================== LECTURE 5 ====================
    (5, "גורם סימטריה", "Symmetry factor", "אלגוריתם החיבור ההדרגתי", "", r"חבורת האוטומורפיזמים|סימטריות פנימיות", 153, 180),
    (5, "שדה סקלרי מרוכב", "Complex scalar field", "", "", r"מרוכב", 381, 400),
    (5, "דיאגרמות פיינמן", "Feynman diagrams", "שדה סקלרי מרוכב", "", r"כיווניות הפרופגטור", 385, 415),
    (5, "תורת יוקאווה", "Yukawa theory", "", "", r"תורת יוקאווה", 418, 430),
    (5, "כללי פיינמן", "Feynman rules", "תורת יוקאווה", "", r"לולאה פרמיונית סגורה", 435, 450),
    (5, "צימוד אלקטרון--פונון", "Electron--phonon coupling", "", "", r"אלקטרון--פונון", 446, 460),
    (5, "אנרגיה עצמית", "Self-energy", "בוזונית (בועת הקיטוב)", "", r"פרופגטור הבוזון|אנרגיה עצמית", 543, 600),
    (5, "דיאגרמות פיינמן", "Feynman diagrams", "חוק הלולאות הפרמיוניות (סימן מינוס)", "Fermion loop sign", r"סימן מינוס", 560, 585),
    (5, "בועת הקיטוב הפרמיונית", "Fermionic polarization bubble", "", "", r"בועת הקיטוב הפרמיונית", 682, 710),
    (5, "פונקציית לינדהרד", "Lindhard function", "", "", r"לינדהרד", 710, 735),
    (5, "צפיפות המצבים על משטח פרמי", "Density of states at Fermi surface", "", "", r"צפיפות המצבים", 740, 815),
    (5, "קירוב הפאזה האקראית (\\textenglish{RPA})", "Random Phase Approximation", "", "", r"RPA", 850, 875),
    (5, "רנורמליזציית מסה", "Mass renormalization", "", "", r"רינורמליזציית|המסה המרונרמלת", 880, 925),
    (5, "ריסון לנדאו", "Landau damping", "", "", r"ריסון לנדאו", 932, 995),
    (5, "רצף חלקיק--חור", "Particle--hole continuum", "", "", r"חלקיק--חור", 932, 995),

    # ==================== LECTURE 6 ====================
    (6, "אנרגיה עצמית", "Self-energy", "פרמיונית (יוקאווה)", "", r"האנרגיה העצמית הפרמיונית", 142, 165),
    (6, "קירוב מיגדל", "Migdal's theorem", "", "", r"מיגדל|קצרת-טווח", 155, 345),
    (6, "משוואת דייסון", "Dyson equation", "", "", r"משוואת דייסון", 315, 332),
    (6, "נוזל פרמי", "Fermi liquid", "קריטריון לנדאו ליציבות", "", r"נוזל פרמי", 475, 520),
    (6, "פונקציה ספקטרלית", "Spectral function", "", "", r"ספקטרל", 495, 525),
    (6, "נוזל לא-פרמי", "Non-Fermi liquid", "", "", r"לא-פרמי", 500, 524),
    (6, "אלקטרודינמיקה קוונטית (\\textenglish{QED})", "Quantum Electrodynamics", "", "", r"QED", 530, 555),
    (6, "טנזור השדה האלקטרומגנטי", "Electromagnetic field tensor", "", "", r"שדה הפוטונים|מקסוול", 540, 555),
    (6, "צימוד מינימלי", "Minimal coupling", "", "", r"הצימוד המינימלי", 548, 560),
    (6, "אינווריאנטיות כיול", "Gauge invariance", "כיול פיינמן ולנדאו", "Feynman and Landau gauges", r"כיול פיינמן", 565, 575),
    (6, "כללי פיינמן", "Feynman rules", "\\textenglish{QED}", "", r"פרופגטור פוטוני", 575, 590),
    (6, "אינווריאנטיות כיול", "Gauge invariance", "", "", r"אינוואריאנטיות הכיול", 630, 645),
    (6, "מערכות לא-מסודרות (זיהומים)", "Disordered systems / Impurities", "", "", r"מתכת לא-מסודרת", 662, 680),
    (6, "גורם המבנה", "Structure factor", "זיהומים סטטיים", "", r"גורם המבנה", 670, 685),
    (6, "מערכות לא-מסודרות (זיהומים)", "Disordered systems / Impurities", "קירוב בורן (דיאגרמת האוהל)", "Born approximation", r"קירוב בורן|אוהל", 715, 765),
    (6, "המשכה אנליטית", "Analytic continuation", "פונקציית $\\operatorname{sign}(\\omega_n)$", "", r"המשכה אנליטית", 880, 915),
    (6, "זמן פיזור אלסטי", "Elastic scattering time", "", "", r"אלסטי|איבוד פאזה", 1019, 1045),

    # ==================== LECTURE 7 ====================
    (7, "טרנספורמציית האברד--סטרטונוביץ'", "Hubbard--Stratonovich transformation", "פירוק אינטראקציית קולון", "", r"טרנספורמציית האברד--סטרטונוביץ'", 120, 175),
    (7, "בוזוניזציה", "Bosonization", "", "", r"בוזוניזציה", 120, 145),
    (7, "אינטראקציית קולון", "Coulomb interaction", "", "", r"קולונית|קולון", 125, 165),
    (7, "טרנספורמציית האברד--סטרטונוביץ'", "Hubbard--Stratonovich transformation", "שדה עזר בוזוני", "Auxiliary bosonic field", r"שדה העזר", 190, 210),
    (7, "בעיית הסימן", "Sign problem", "אינטראקציה דוחה ופעולה מרוכבת", "", r"בעיית הסימן", 250, 278),
    (7, "זהות $\\ln\\det = \\operatorname{tr}\\ln$", "Log-det trace identity", "", "", r"לוגריתם של מטריצה", 300, 325),
    (7, "טרנספורמציית האברד--סטרטונוביץ'", "Hubbard--Stratonovich transformation", "ערוצי פירוק (צפיפות, ספין, על-מוליכות)", "Decoupling channels", r"ערוץ הצפיפות", 331, 345),
    (7, "אי-יציבות סטונר (מגנטיות)", "Stoner instability", "", "", r"סטונר|מגנט", 335, 360),
    (7, "קירוב נקודת האוכף", "Saddle-point approximation", "", "", r"נקודת האוכף", 358, 380),
    (7, "משוואת פואסון העקבית-עצמית", "Self-consistent Poisson equation", "", "", r"משוואת פואסון", 390, 420),
    (7, "תנודות גאוסיות", "Gaussian fluctuations", "", "", r"סדר שני|גאוסית", 428, 460),
    (7, "קירוב הפאזה האקראית (\\textenglish{RPA})", "Random Phase Approximation", "אינטראקציית קולון ומיסוך", "", r"RPA", 455, 545),
    (7, "מיסוך תומאס--פרמי", "Thomas--Fermi screening", "", "", r"תומאס--פרמי", 578, 615),
    (7, "פלזמון ותדירות הפלזמה", "Plasmon and plasma frequency", "", "", r"תדירות הפלזמה", 610, 640),
    (7, "מנגנון אנדרסון--היגס", "Anderson--Higgs mechanism", "", "", r"אנדרסון--היגס|היגס", 645, 725),
    (7, "תורת התגובה הלינארית", "Linear response theory", "", "", r"תגובה לינארית|התגובה הלינארית", 736, 765),
    (7, "פונקציית התגובה (סוספטיביליות)", "Response function / Susceptibility", "", "", r"פונקציית התגובה", 755, 780),
    (7, "תמונת האינטראקציה", "Interaction picture", "", "", r"תמונת האינטראקציה", 785, 815),

    # ==================== LECTURE 8 ====================
    (8, "תמונת האינטראקציה", "Interaction picture", "אופרטור ההתפתחות", "", r"אופרטור ההתפתחות בתמונת האינטראקציה", 155, 175),
    (8, "טור דייסון", "Dyson series", "", "", r"טור דייסון", 175, 195),
    (8, "אופרטור הסידור בזמן", "Time-ordering operator", "", "", r"אופרטור הסידור בזמן", 182, 205),
    (8, "נוסחת קובו", "Kubo formula", "", "", r"נוסחת קובו", 254, 285),
    (8, "דיסיפציית אנרגיה", "Energy dissipation", "", "", r"דיסיפציית האנרגיה", 308, 325),
    (8, "משפט ארנפסט", "Ehrenfest theorem", "", "", r"משפט ארנפסט", 325, 340),
    (8, "פונקציית התגובה (סוספטיביליות)", "Response function / Susceptibility", "חלק דיסיפטיבי $\\chi''$", "Dissipative part", r"פונקציית הקומוטטור|פונקציית עזר", 335, 360),
    (8, "פונקציית התגובה (סוספטיביליות)", "Response function / Susceptibility", "חלק ראקטיבי $\\chi'$", "Reactive part", r"הספק ראקטיבי|ראקטיבי", 390, 416),
    (8, "גורם המבנה הדינמי", "Dynamic structure factor", "", "", r"גורם המבנה הדינמי", 450, 470),
    (8, "פונקציית קורלציית התנודות", "Fluctuation correlation function", "", "", r"פונקציית קורלציית התנודות", 450, 470),
    (8, "תנאי \\textenglish{KMS} ומאזן מפורט", "KMS condition / Detailed balance", "", "", r"ציקליות העקבה|מאזן מפורט|KMS", 475, 505),
    (8, "משפט הפלקטואציה--דיסיפציה (\\textenglish{FDT})", "Fluctuation--Dissipation Theorem", "", "", r"החלק הדיסיפטיבי של פונקציית התגובה", 530, 545),
    (8, "התפלגות בוז--איינשטיין", "Bose--Einstein distribution", "", "", r"בוז--איינשטיין", 540, 560),
    (8, "סיבתיות", "Causality", "אנליטיות בחצי המישור העליון", "", r"סיבתיות", 584, 610),
    (8, "התמרת לפלס--פורייה", "Laplace--Fourier transform", "", "", r"לפלס|אנליטית", 659, 685),

    # ==================== LECTURE 9 ====================
    (9, "זהות סוחוצקי--פלמל (דיראק)", "Sokhotski--Plemelj / Dirac identity", "", "", r"זהות סוחוצקי--פלמל", 161, 185),
    (9, "ערך עיקרי של קושי", "Cauchy principal value", "", "", r"ערך העיקרי של קושי", 175, 195),
    (9, "יחסי קרמרס--קרוניג", "Kramers--Kronig relations", "", "", r"יחסי קרמרס--קרוניג", 280, 315),
    (9, "כלל הזהב של פרמי", "Fermi's golden rule", "", "", r"כלל הזהב של פרמי", 390, 408),
    (9, "הצגת להמן (ההצגה הספקטרלית)", "Lehmann / Spectral representation", "", "", r"הצגת להמן", 408, 435),
    (9, "חתך הסתעפות", "Branch cut", "", "", r"חתך הסתעפות", 435, 460),
    (9, "פונקציית התגובה (סוספטיביליות)", "Response function / Susceptibility", "מושהית ומוקדמת ($\\chi^R, \\chi^A$)", "Retarded and advanced", r"תגובה מושהית", 438, 465),
    (9, "פונקציית הצפיפות הספקטרלית", "Spectral density function", "", "", r"פונקציית הצפיפות הספקטרלית", 538, 555),
    (9, "כלל הסכום הספקטרלי", "Spectral sum rule", "", "", r"כלל הסכום הספקטרלי", 548, 565),
    (9, "פונקציית התגובה (סוספטיביליות)", "Response function / Susceptibility", "בזמן מדומה ($\\chi_M$)", "Imaginary time", r"פונקציית התגובה בזמן מדומה", 572, 595),
    (9, "תדירויות מצוברה", "Matsubara frequencies", "פונקציית תגובה בזמן מדומה", "", r"תדירויות מצוברה הבוזוניות", 645, 675),
    (9, "המשכה אנליטית", "Analytic continuation", "ממרחב מצוברה לזמן ממשי", "", r"בשיווי משקל תרמי|המשכה אנליטית", 678, 705),
    (9, "פיזור ראמאן", "Raman scattering", "", "", r"פיזור ראמאן", 774, 795),
    (9, "בועת הקיטוב הפרמיונית", "Fermionic polarization bubble", "תגובת צפיפות ופיזור ראמאן", "", r"בועת הקיטוב הפרמיונית", 790, 815),
    (9, "ריסון לנדאו", "Landau damping", "דרך הצגה ספקטרלית", "", r"ריסון לנדאו", 870, 895),
    (9, "משוואת דייסון", "Dyson equation", "ריסון עירורים והמשכה אנליטית", "", r"משוואת דייסון", 897, 915),
    (9, "אנרגיה עצמית", "Self-energy", "ריסון עירורים והמשכה אנליטית", "", r"האנרגיה העצמית", 900, 920),
    (9, "תורת אליאשברג", "Eliashberg theory", "", "", r"תורת אליאשברג", 915, 926),

    # ==================== LECTURE 10 ====================
    (10, "חבורת הרנורמליזציה (\\textenglish{RG})", "Renormalization Group", "", "", r"חבורת הרנורמליזציה", 99, 125),
    (10, "חבורת הרנורמליזציה (\\textenglish{RG})", "Renormalization Group", "גיסוי (\\textenglish{Coarse Graining})", "", r"גיסוי", 102, 120),
    (10, "חבורת הרנורמליזציה (\\textenglish{RG})", "Renormalization Group", "פונקציית הביתא", "Beta function", r"פונקציית הביתא", 118, 135),
    (10, "נקודת שבת", "Fixed point", "", "", r"נקודת שבת", 191, 210),
    (10, "אוניברסליות", "Universality", "", "", r"אוניברסליות", 195, 210),
    (10, "ספרטריקס", "Separatrix", "", "", r"ספרטריקס", 191, 211),
    (10, "מודל איזינג", "Ising model", "", "", r"מודל איזינג", 215, 440),
    (10, "מודל איזינג בשדה רוחבי (\\textenglish{TFIM})", "Transverse-Field Ising Model", "", "", r"מעבר פאזה קוונטי", 215, 230),
    (10, "מעבר פאזה קוונטי", "Quantum phase transition", "", "", r"הנקודה הקריטית הקוונטית", 220, 235),
    (10, "טרנספורמציית יורדן--ויגנר", "Jordan--Wigner transformation", "", "", r"יורדן--ויגנר", 222, 235),
    (10, "חבורת הרנורמליזציה (\\textenglish{RG})", "Renormalization Group", "הפרעות רלוונטיות, שוליות ובלתי-רלוונטיות", "", r"בלתי-רלוונטית", 405, 425),
    (10, "חבורת הרנורמליזציה (\\textenglish{RG})", "Renormalization Group", "רנורמליזציה וילסונית במרחב התנע", "Wilsonian RG", r"רנורמליזציה וילסונית במרחב התנע", 449, 465),
    (10, "קטיעה אולטרה-סגולה", "Ultraviolet cutoff", "", "", r"קטיעה אולטרה-סגולה", 450, 470),
    (10, "אופנים איטיים ומהירים", "Slow and fast modes", "", "", r"איטיים|מהירים", 460, 510),
    (10, "נקודת שבת", "Fixed point", "גאוסית", "Gaussian fixed point", r"הגאוסית", 529, 550),
    (10, "מימד סקאלינג", "Scaling dimension", "", "", r"סקאלינג", 580, 600),
    (10, "מימד אנומלי $\\eta$", "Anomalous dimension", "", "", r"המימד האנומלי", 595, 610),
    (10, "היריעה הקריטית", "Critical manifold", "", "", r"היריעה הקריטית", 614, 622),
    (10, "חבורת הרנורמליזציה (\\textenglish{RG})", "Renormalization Group", "רמת עץ (\\textenglish{Tree-Level})", "", r"רנורמליזציה ברמת עץ", 630, 645),
    (10, "ממד קריטי עליון", "Upper critical dimension", "", "", r"ממד קריטי עליון", 655, 672),
    (10, "תורת השדה הממוצע", "Mean-field theory", "", "", r"תורת השדה הממוצע", 710, 725),
    (10, "משתנה בלתי-רלוונטי מסוכן", "Dangerous irrelevant variable", "", "", r"משתנה בלתי-רלוונטי מסוכן", 715, 725),
    (10, "הרחבת הקומולנטים", "Cumulant expansion", "", "", r"קומולנטים|הקומולנטים", 737, 775),
    (10, "תורת $\\phi^4$", "Phi-fourth theory", "זרימת \\textenglish{RG} בלולאה אחת", "", r"קליפה דקה|ראשן", 783, 815),
    (10, "דיאגרמת הראשן (טדפול)", "Tadpole diagram", "תיקון לולאה אחת ב-\\textenglish{RG}", "", r"הראשן|ראשן", 785, 830),

    # ==================== LECTURE 11 ====================
    (11, "אורך הקורלציה $\\xi$", "Correlation length", "", "", r"אורך הקורלציה", 99, 155),
    (11, "נקודת שבת", "Fixed point", "יציבות הגאוסית ב-$d < 4$ ו-$d > 4$", "", r"נקודת השבת הגאוסית", 125, 215),
    (11, "מעריכים קריטיים", "Critical exponents", "", "", r"מעריך השדה הממוצע|מעריך", 145, 160),
    (11, "ספרטריקס", "Separatrix", "תורת $\\phi^4$", "", r"ספרטריקס קריטי", 205, 219),
    (11, "פיתוח $d = 4 - \\varepsilon$", "Epsilon expansion", "", "", r"משתנה רציף|הרחבת|פיתוח", 221, 255),
    (11, "נקודת שבת", "Fixed point", "וילסון--פישר", "Wilson--Fisher fixed point", r"נקודת השבת של וילסון--פישר", 255, 275),
    (11, "מעבר פאזה נוזל--גז", "Liquid--gas phase transition", "", "", r"מעבר הפאזה נוזל--גז", 276, 300),
    (11, "תנודות פרקטליות", "Fractal fluctuations", "", "", r"מבנה פרקטלי", 345, 360),
    (11, "תורת השדה הממוצע", "Mean-field theory", "השוואה למעריכים קריטיים", "", r"שדה ממוצע|השדה הממוצע", 412, 445),
    (11, "מימד אנומלי $\\eta$", "Anomalous dimension", "חישוב בנקודת וילסון--פישר", "", r"אנרגיה העצמית", 440, 465),
    (11, "מעריכים קריטיים", "Critical exponents", "יחס פישר ($\\gamma = \\nu(2-\\eta)$)", "Fisher relation", r"יחס פישר", 510, 525),
    (11, "סכימה מחדש (פאדה ובורל)", "Resummation (Padé and Borel)", "", "", r"סכימה מחדש", 554, 576),
    (11, "טורים אסימפטוטיים", "Asymptotic series", "", "", r"טורים אסימפטוטיים", 558, 575),
    (11, "משפט לטינג'ר", "Luttinger's theorem", "", "", r"משפט לטינג'ר", 583, 602),
    (11, "משטח פרמי", "Fermi surface", "", "", r"משטח פרמי", 583, 600),
    (11, "נוזל טומונגה--לטינג'ר", "Tomonaga--Luttinger liquid", "", "", r"נוזל טומונגה--לטינג'ר", 595, 603),
    (11, "חבורת הרנורמליזציה (\\textenglish{RG})", "Renormalization Group", "גישת שנקר לפרמיונים", "Shankar's fermionic RG", r"קטיעת התנע", 605, 630),
    (11, "נוזל פרמי", "Fermi liquid", "פעולה אפקטיבית ואינטראקציית לנדאו", "", r"נוזל פרמי של לנדאו", 630, 665),

    # ==================== LECTURE 12 ====================
    (12, "המשכה אנליטית", "Analytic continuation", "יחידות ומגבלת דגימה סופית", "", r"המשכה אנליטית", 112, 130),
    (12, "חבורת הרנורמליזציה (\\textenglish{RG})", "Renormalization Group", "אילוץ הקליפה וערוצי פיזור (שנקר)", "", r"גישת שנקר", 195, 212),
    (12, "משטח פרמי", "Fermi surface", "שלושת ערוצי הפיזור", "Scattering channels", r"שלושה ערוצי פיזור", 250, 275),
    (12, "פיזור קדמי (ישיר וחילוף)", "Forward scattering (direct and exchange)", "", "", r"פיזור ישיר", 270, 290),
    (12, "ערוץ \\textenglish{BCS} (קוואזי-זוגי)", "BCS / Cooper channel", "", "", r"BCS", 300, 390),
    (12, "קטיעה רכה", "Soft cutoff", "", "", r"קטיעה רכה", 402, 425),
    (12, "אופנים איטיים ומהירים", "Slow and fast modes", "קליפת התנע סביב משטח פרמי", "", r"אופנים איטיים", 435, 445),
    (12, "מעריכים קריטיים", "Critical exponents", "מעריך קריטי דינמי $z$", "Dynamic exponent", r"המעריך הקריטי הדינמי", 488, 505),
    (12, "נוזל פרמי", "Fermi liquid", "שוליות האינטראקציה הארבע-פרמיונית", "", r"שולי", 530, 545),
    (12, "הרמוניות זוויתיות", "Angular harmonics", "", "", r"הרמוניות זוויתיות", 650, 675),
    (12, "אי-יציבות \\textenglish{BCS} (קופר)", "BCS / Cooper instability", "", "", r"קופר|BCS", 665, 700),
    (12, "לוגריתם של טולמצ'ב", "Tolmachev logarithm", "", "", r"טולמצ'ב", 680, 695),
    (12, "אורך הקוהרנטיות $\\xi$ של מוליך-על", "Superconducting coherence length", "", "", r"אורך הקוהרנטיות", 710, 725),
    (12, "אי-יציבות \\textenglish{BCS} (קופר)", "BCS / Cooper instability", "טמפרטורת המעבר $T_c$", "", r"טמפרטורת המעבר", 705, 735),
    (12, "נוזל פרמי", "Fermi liquid", "נקודת השבת ופרמטרי לנדאו", "Landau parameters", r"נוזל פרמי", 845, 888),
    (12, "מנגנון קון--לטינג'ר", "Kohn--Luttinger mechanism", "", "", r"קון--לטינג'ר", 960, 1035),
    (12, "מוליכות-על", "Superconductivity", "", "", r"מוליכות-על", 1020, 1035),
]


UNSAFE_ENVS = {
    "equation", "equation*", "align", "align*", "gather", "gather*",
    "multline", "multline*", "eqnarray", "eqnarray*", "flalign", "flalign*",
    "figure", "figure*", "table", "table*", "tabular", "tabular*", "longtable",
    "tikzpicture", "pgfpicture",
}


def compute_safe_mask(lines):
    masks = []
    env_stack = []
    in_display_bracket = False
    for line in lines:
        n = len(line)
        mask = [True] * n
        i = 0
        comment_pos = n
        while i < n:
            if line[i] == "\\":
                i += 2
                continue
            if line[i] == "%":
                comment_pos = i
                break
            i += 1
        for k in range(comment_pos, n):
            mask[k] = False

        stripped = line[:comment_pos].lstrip()
        if re.match(r"\\(section|subsection|subsubsection|chapter|caption|label|begin\{(defbox|rulebox|aibox)\}|end\{(defbox|rulebox|aibox)\})", stripped):
            mask = [False] * n

        in_inline_math = False
        i = 0
        while i < comment_pos:
            m = re.match(r"\\begin\{([^}]+)\}", line[i:comment_pos])
            if m:
                env_stack.append(m.group(1))
                for k in range(i, i + len(m.group(0))):
                    mask[k] = False
                i += len(m.group(0))
                continue
            m = re.match(r"\\end\{([^}]+)\}", line[i:comment_pos])
            if m:
                if env_stack and env_stack[-1] == m.group(1):
                    env_stack.pop()
                for k in range(i, i + len(m.group(0))):
                    mask[k] = False
                i += len(m.group(0))
                continue

            if line[i:i + 2] == "\\[":
                in_display_bracket = True
                mask[i] = mask[i + 1] = False
                i += 2
                continue
            if line[i:i + 2] == "\\]":
                in_display_bracket = False
                mask[i] = mask[i + 1] = False
                i += 2
                continue

            if line[i] == "\\":
                if i + 1 < comment_pos and not line[i + 1].isalpha():
                    if any(e in UNSAFE_ENVS for e in env_stack) or in_display_bracket or in_inline_math:
                        mask[i] = mask[i + 1] = False
                    i += 2
                    continue
                m = re.match(r"\\(label|ref|eqref|pageref|href|url|timestamp|caption|includegraphics)\b", line[i:comment_pos])
                if m:
                    j = i + len(m.group(0))
                    while j < comment_pos and line[j] in "[{":
                        open_c = line[j]
                        close_c = "]" if open_c == "[" else "}"
                        depth = 0
                        while j < comment_pos:
                            if line[j] == "\\":
                                j += 2
                                continue
                            if line[j] == open_c:
                                depth += 1
                            elif line[j] == close_c:
                                depth -= 1
                                if depth == 0:
                                    j += 1
                                    break
                            j += 1
                    for k in range(i, j):
                        mask[k] = False
                    i = j
                    continue

            if line[i] == "$":
                in_inline_math = not in_inline_math
                mask[i] = False
                i += 1
                continue

            if any(e in UNSAFE_ENVS for e in env_stack) or in_display_bracket or in_inline_math:
                mask[i] = False
            i += 1

        masks.append(mask)
    return masks


def main():
    lecture_cache = {}
    for n in range(1, 13):
        lines = (BASE / f"הרצאה {n:02d}" / "summary.tex").read_text(encoding="utf-8").splitlines()
        body_start = next(i for i, l in enumerate(lines) if l.startswith("\\section{")) + 1
        lecture_cache[n] = (lines, compute_safe_mask(lines), body_start)

    anchors = []
    misses = []
    for idx, item in enumerate(CURATED):
        lec, head_he, head_en, sub_he, sub_en, pat, min_l, max_l = item
        lines, masks, body_start = lecture_cache[lec]
        lo = max(body_start, min_l)
        hi = min(len(lines), max_l)
        found = None
        for ln in range(lo, hi + 1):
            line = lines[ln - 1]
            mask = masks[ln - 1]
            for m in re.finditer(pat, line):
                s, e = m.span()
                end_ok = (e - 1 < len(mask) and mask[e - 1]) or (
                    line[e - 1] == "$" and (e == len(line) or mask[e])
                )
                if not end_ok:
                    continue
                if e < len(line) and line[e] == "{":
                    continue
                found = (ln, s, e, line[s:e])
                break
            if found:
                break
        if not found:
            misses.append((idx, lec, head_he, sub_he, pat, lo, hi))
        else:
            ln, s, e, matched = found
            anchors.append({
                "lecture": lec,
                "head_he": head_he,
                "head_en": head_en,
                "sub_he": sub_he,
                "sub_en": sub_en,
                "line": ln,
                "col_end": e,
                "matched": matched,
            })

    heads = sorted({a["head_he"] for a in anchors})
    print(f"Matched {len(anchors)} / {len(CURATED)} entries across {len(heads)} unique headwords. Misses: {len(misses)}")
    for m in misses:
        print("  MISS:", m)

    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "index_anchors.json").write_text(json.dumps(anchors, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
