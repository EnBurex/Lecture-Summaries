# Lecture Notes LaTeX, Typography & Visual Style Guide

Read this file in full before **Step 5 (Figures)** and **Step 6 (LaTeX Authoring & Visual QA)**.

---

## 1. Document Architecture & Shared TeX Assets

All lectures use the shared workspace preamble (`tex/lecture_preamble.tex`, built on modern `babel` `bidi=default, layout=sectioning.tabular.lists` + `fontspec` with `David CLM` / `Miriam Mono CLM` / `Latin Modern`) and macros (`tex/lecture_macros.tex`):

```latex
\documentclass[11pt,a4paper,leqno]{article}
\newcommand{\coursename}{שם הקורס}
\newcommand{\lecturelabel}{הרצאה \textenglish{1}}
\newcommand{\lectureurl}{https://www.youtube.com/watch?v=VIDEO_ID} % or {} for local video
\newcommand{\pdftitletext}{שם הקורס — הרצאה 1: כותרת ההרצאה}
\newcommand{\pdfauthortext}{שם המרצה}
\input{lecture_preamble.tex} % resolved via TEXINPUTS at any folder depth (fallback: ../../tex/ or ../../../tex/)
```
*(Note: `compile_and_preview.py` automatically prepends `<workspace>/tex` to `TEXINPUTS`, and `lecture_preamble.tex` locates `lecture_macros.tex` via `TEXINPUTS` as well as `../../tex/` and `../../../tex/`, supporting both `Lectures/<lecture_slug>/` and course-nested `Lectures/<course>/<lecture_slug>/` layouts.)*

### Page-by-Page Layout
- **Page 1 (`\thispagestyle{empty}` — Cover + Glance):**
  - Use `\makelectureheader[מרצה / מוסד / תאריך]{כותרת ההרצאה}` (or matching custom cover header with **course name in `\Large`** and **lecture number + title in `\LARGE\bfseries`** — no operational `Source` paragraph).
  - Followed immediately by `glancebox` (`\begin{glancebox}...\end{glancebox}` — no `{title}` argument, as it hardcodes the solid-navy `ההרצאה במבט חטוף` header bar with right-aligned white bold title) with **4–6 concise, math-dense bullets** containing the actual key formulas and results.
  - Any Hebrew footer/note on Page 1 must be strictly **black** (with uniform color across wrapped lines).
- **Page 2 (`\clearpage`, `\thispagestyle{plain}` — TOC + Notation):**
  - `\tableofcontents`, followed immediately on the same page by **טבלת סימונים ומוסכמות** rendered strictly in **black**.
  - Use plain `\section*{טבלת סימונים ומוסכמות}` — **never** put `\color{navy}` inside `\section*`, which leaks navy onto the table under XeTeX `babel`.
  - Both `plain` (Page 2) and `fancy` (Chapter 1+) styles automatically render bottom page numbers strictly in **black** LTR.
- **Page 3 Onward (`\clearpage`, `\pagestyle{fancy}` — Chapters):**
  - Clean running headers (course name + current chapter) with strictly black page numbers at the bottom.
  - Start every main chapter (`\section`) on a new page (`\clearpage`). Choose the number of chapters strictly from **natural topic transitions and content density** (typically **2–7 substantial chapters**), maintaining a minimum length floor of **~1.5 pages per chapter** so `\clearpage` never produces half-empty orphan pages (group shorter topics as `\subsection`s inside a coherent chapter).
  - If a recording includes a **Tutorial**, give it its own dedicated chapter starting on a new page.

---

## 2. Clickable Timestamps & Strict Hyperlink Scope

- Place a **light-gray (`#98A2AC`)** clickable timestamp `\timestamp{HH:MM:SS}` inside every `\subsection` using an optional TOC title so timestamps stay out of the TOC (total seconds are parsed and computed automatically inside LaTeX):
  ```latex
  \subsection[כותרת לתוכן]{כותרת\timestamp{00:14:25}}
  ```
- Place `\timestamp` on a `\section` heading **only when that chapter has no `\subsection`s** (never stack redundant timestamps on both a chapter and its opening subsection). **Never** place `\timestamp` or `\timestampfor` inside a run-in `\paragraph{...}` heading: `\paragraph`'s `\everypar` mechanism interacts with `babel` language switches inside `\timestamp` and triggers an infinite TeX input-stack loop (`TeX capacity exceeded`). Use a dedicated `\subsection` instead.
- `\timestamp` (in `tex/lecture_macros.tex`) uses `fontspec`'s `Color=98A2AC` glyph feature so XeTeX bidi never leaks color onto headings or body text. It parses `HH:MM:SS` (or `MM:SS`) into seconds automatically, emitting `&t=<sec>s` for `watch?v=...` URLs, `?t=<sec>s` for `youtu.be/...` URLs, and a plain non-linked `[HH:MM:SS]` badge when `\lectureurl` is empty (`\newcommand{\lectureurl}{}`).
- For **combined multi-lecture notes**, use `\timestampfor{<url>}{<label>}{<HH:MM:SS>}` (also in `tex/lecture_macros.tex`, e.g., `\newcommand{\tsfive}[1]{\timestampfor{\urlfive}{L5}{#1}}`), which renders `[L5 | 00:22:20]` linked to the corresponding lecture URL.
- **Strict Hyperlink Scope:** The **only** hyperlinks in the compiled PDF must be:
  1. One-way links from TOC entries to headings (`linktoc=section`),
  2. Clickable YouTube timestamps (`?t=<sec>s` / `&t=<sec>s`),
  3. Cross-reference numbers (`\ref`, `\eqref`) citing figures, equations, tables, or chapters.
  Ensure zero runaway links (`h > 20pt`) and zero link-color leakage onto body text or figures.

---

## 3. Pedagogical Boxes (`tcolorbox`) & RTL Tables (`booktabs`)

### Unified `tcolorbox` Environments
All boxes inherit `lecturebox` in `tex/lecture_preamble.tex` (solid-colored header bar, flush-right white bold Hebrew titles, pure black body text, `boxrule=0.6pt`, `arc=2pt`) and accept optional `tcolorbox` overrides (`\begin{defbox}[breakable=false]{...}`):
- `defbox` (Deep Navy, breakable): Core definitions, theorems, and central results from the lecture.
- `rulebox` (Deep Burgundy, breakable): Concise 3–5 line operational rules, take-home messages, or brief numerical sanity checks.
- `aibox` (Warm Ochre, breakable): AI-added skipped algebraic steps, hidden assumptions, and rigorous clarifications — written in the same neutral academic voice.
- **Never** place `\ref` or `\eqref` inside colored `tcolorbox` title bars (dark link color clashes with the header bar).
- **Wrap English Phrases in `tcolorbox` Title Bars:** Always wrap multi-word English text inside Hebrew `defbox`/`rulebox`/`aibox` titles in `\textenglish{...}` (e.g., `טור דייסון (\textenglish{Dyson Series})`) so `babel` does not reverse word order or parentheses in the header bar.
- **Never Place a `tcolorbox` Immediately After a Heading:** Always include at least one introductory sentence of prose between any `\section`/`\subsection`/`\subsubsection` heading and `\begin{defbox}`/`rulebox`/`aibox`. Starting a `tcolorbox` directly after a heading on a page boundary clashes with LaTeX's `\@afterheading` + `babel` `\selectlanguage{english}`, which can corrupt the PDF graphics-state stack (`Restoring state when no valid states to pop`) and shift subsequent pages off-canvas.
- **Never Override `before skip` / `after skip` on `lecturebox` Environments:** Because `lecturebox` uses `tcolorbox`'s `before` and `after` keys to wrap each box in `\begin{english}...\end{english}`, passing `before skip=...` or `after skip=...` to `defbox`/`rulebox`/`aibox` overwrites `before`/`after`, strips the `\begin{english}` wrapper, and corrupts the XeTeX PDF graphics state (`Restoring state when no valid states to pop`). Use `top=...` / `bottom=...` for internal padding or external `\vspace{...}` outside the box instead.
- **Avoid Splitting Boxes Across Page Breaks or Floats:** A `tcolorbox` (`defbox`, `rulebox`, `aibox`) must **not** be split across a page break — and **never** interrupted in the middle by a floating figure or table — unless the box is genuinely too long to keep intact without creating an awkward large empty gap. Use `[breakable=false]` whenever a short or medium box would otherwise break across pages (or be split around a float); keep `breakable` only when a multi-paragraph box truly has no reasonable way to fit on a single page.

### RTL Tables (`booktabs`)
- Include compact `booktabs` comparison tables whenever the lecture compares methods, physical regimes, or approximation orders.
- **Strict RTL Column Ordering:** In **all** tables (including the Notation Table), the visually rightmost column holds the symbol/property/feature (right-aligned), followed leftward by primary and comparison columns. Under `babel` `layout=sectioning.tabular.lists`, the visually rightmost column is the **last** column in LaTeX source (`definition & symbol` renders `symbol` on the right and `definition` on the left).
- **Paragraph Columns for Multi-Word Hebrew:** Under `babel bidi=default`, **never** use horizontal `c`/`r`/`l` column types for cells containing multi-word Hebrew text (XeTeX reverses Hebrew word order in horizontal cells); always use paragraph columns via the preamble shortcuts `R{<width>}` (right-aligned), `C{<width>}` (centered), or `L{<width>}` (left-aligned). Note that under `babel bidi=default` in Hebrew (RTL), `\raggedright` aligns flush-right and `\raggedleft` aligns flush-left (`R{...}` is defined in `tex/lecture_preamble.tex` as `>{\raggedright\arraybackslash}p{...}`).
- **Line Breaks Inside Table Cells:** For an explicit line break inside a paragraph table cell, always use `\newline` (never `\\`, which ends the table row and shifts columns).

---

## 4. Equations, Notation & XeLaTeX Hebrew Typography Gotchas

- **Canonical Notation & Domains:** Use one consistent canonical symbol per physical quantity across the notation table, equations, prose, and figures. Write multi-dimensional integration domains rigorously (e.g., $\int_{k \le k_F} \dots d^3k$).
- **Uniform Left Equation Numbering:** Equations are numbered by section (`\numberwithin{equation}{section}`) and placed **uniformly on the LEFT** across both `equation` and `align`/`gather` environments (enforced automatically by `leqno` + `\let\veqno=\@@eqno` + LTR `\tagform@` in `tex/lecture_preamble.tex`).
- **Active Cross-Referencing:** Label all figures, tables, and key equations, and actively reference them (`איור~\ref{...}`, `משוואה~\eqref{...}`, `טבלה~\ref{...}`).
- **Subfigure / Panel Citations:** Never attach a Latin letter directly after `\ref` (`איור~\ref{fig:...}\textenglish{a}` reverses to `a7` under `babel bidi=default`); instead write `איור~\ref{fig:...} (סעיף \textenglish{(a)})`.
- **Math-Mode Text:**
  - Always use `\mathrm{...}` (never `\text{...}`) for English units, words, or super/subscripts in math mode. In particular, write the Ångström unit in math mode as `\mathring{\mathrm{A}}` — never `\text{\AA}`, because `\text{...}` inherits the Hebrew font (`David CLM`), which lacks the combining ring `U+030A` and renders a missing-glyph box.
  - For multi-word Hebrew inside math mode (e.g., underbraces or `cases`), use `\hebmath{...}` (defined in `tex/lecture_macros.tex` as `\text{\beginR ...\endR}`) so `babel bidi=default` does not reverse word order (or move longer remarks to regular prose outside display math), and always place an explicit math space (`\;`) *outside* `\hebmath{...}` before adjacent math tokens (e.g., `\hebmath{ומכאן}\;\theta_2 = \theta_3`) because trailing spaces inside `\beginR...\endR` can collapse visually in XeTeX.
- **Mixed Latin / Hyphenated / Slash Tokens in Hebrew Prose:** Wrap mixed Latin/math-hyphenated tokens and slash-joined Latin acronyms in a single `\textenglish{...}` block (e.g., `\textenglish{$c$-numbers}`, `\textenglish{IR/UV}` — never `\textenglish{IR}/\textenglish{UV}`) so `babel` does not flip adjacent hyphens, slashes, or parentheses.
- **Shared Math Macros (`tex/lecture_macros.tex` & `tex/lecture_preamble.tex`):**
  - **Identity operator:** Always use `\idop` (robust, native `Latin Modern Math` `U+1D7D9` `𝟙`) — never `\mathbb{1}` (missing glyph in Computer Modern) and never `\hat{I}`.
  - **Feynman slash:** Use `\slashed{k}`, `\slashed{\partial}`, `\slashed{D}`, `\slashed{A}` (via `\usepackage{slashed}`) — never `\not\!`.
  - **Raised `\dagger` & uniform subscript baseline:** Handled automatically by `tex/lecture_macros.tex` (`\fontdimen16 = \fontdimen17` + clamped script-style `\vec` height) so expressions like `a^\dagger_{\vec{p}+\vec{q}} a_{\vec{k}}` align cleanly using standard syntax.
  - **Nested accents on `\vec`:** Because `\vec` expands via `\mathchoice`, **never** nest another math accent around it (such as `\hat{\vec{J}}` or `\dot{\vec{x}}`, which trigger `amsmath`'s `\macc@adjust` error); write `\hat{\mathbf{J}}` / `\vec{\hat{J}}` or `\dot{\mathbf{x}}` / `\vec{\dot{x}}`.
- **Quotes, Dashes & Hebrew Prefixes:**
  - Hebrew font is loaded with `Ligatures=TeX` in the preamble so `--` and `---` render as proper dashes.
  - **Never** use TeX backticks (`` `` `` or `''`) in Hebrew prose; always use straight double quotes (`"`).
  - **Never** place a hyphen between a Hebrew prefix (`ב`, `ל`, `מ`, `כ`, `ש`, `ה`) and a Hebrew word (write `בפקטור $2$`, not `ב-פקטור $2$`); hyphenate only before math, numbers, or Latin text.
  - **Never** attach a Hebrew prefix + hyphen directly before a math factorial (`ב-$2!$`, `ב-$n!$`), because `babel bidi=default` visually flips the trailing `!`; write `בפקטור $2!$` / `בפקטור $n!$` (or wrap in `\textenglish{$2!$}`).

---

## 5. Unified Color Palette & Figures (Matplotlib + TikZ)

### Unified Palette (LaTeX + Matplotlib + TikZ)
- **Deep Navy:** `#163860` (`RGB{22,56,96}`, `navy`) — primary curves, headings, definition borders.
- **Deep Burgundy:** `#8B1E24` (`RGB{139,30,36}`, `burgundy`) — contrasting curves, branch cuts, upper bounds, rule borders.
- **Warm Ochre:** `#C06C28` (`RGB{192,108,40}`, `ochre`) — shaded regions, secondary highlights, AI clarification borders.
- **Slate Gray:** `#5A6772` (`RGB{90,103,114}`, `slate`) — reference lines, gridlines, annotations.
- **Plain Hebrew Color Names in Prose & Captions:** Never use esoteric shade names in Hebrew prose or captions; write everyday names instead (**כחול** not נייבי, **אדום** not ארגמן, **כתום** not אוכרה, **אפור** not אפור צפחה).

### Proactive Visuals, Hebrew-by-Default & Tool Selection
Do not limit visuals to whiteboard sketches — proactively add Matplotlib plots or TikZ schematics wherever they substantially improve geometric, physical, or asymptotic intuition.

- **Hebrew by Default in All Figures (Matplotlib & TikZ):** Write figure titles, axis labels, legends, and text annotations in **Hebrew by default**, keeping English only for mathematical symbols, standard technical acronyms (`IR/UV`, `BEC`, `RG`, `QFT`), proper identifiers, or when explicitly instructed otherwise.
- **Python (`Matplotlib`)** -> ALL function plots, dispersion curves, distributions, convergence plots, and phase portraits:
  - Whenever an explicit formula exists, **compute the curve accurately in Python** rather than drawing a rough schematic.
  - Start every figure script by importing the shared helper (`compile_and_preview.py` adds `scripts/` to `PYTHONPATH` automatically):
    ```python
    from pathlib import Path
    import matplotlib.pyplot as plt
    from mpl_hebrew import setup_hebrew_mpl, heb, NAVY, BURGUNDY, OCHRE, SLATE

    setup_hebrew_mpl()  # sets mathtext.fontset='cm', David CLM serif chain, pdf.fonttype=42, 10.5pt, ~6in width
    ```
  - **Fixed Typographic Standards:** `mathtext.fontset = 'cm'`, serif-matched Hebrew font (`David CLM` fallback chain), base font size **10–11pt** (`10.5pt` default), and standard figure width **~6 inches** (`6.0 in`) so figures sit at ~1:1 native text scale in the PDF without tiny or oversized labels.
  - Wrap **every** Hebrew title, axis label, legend entry, or annotation string in a **single** `heb(r"...")` call (which runs `python-bidi` per line while protecting `$...$` mathtext atomically). **Never** concatenate `heb("עברית") + r" $math$"` externally: when Matplotlib supports native `libraqm`, `heb()` skips `python-bidi` on pure-Hebrew lines without `$`, so appending `$...$` afterward routes the combined string through Matplotlib's LTR mathtext engine without BiDi reordering and reverses all Hebrew letters! Always pass the entire mixed Hebrew+math string into one `heb(r"עברית $math$")` call. Also avoid placing bare ASCII parentheses outside `$...$` spans in mixed Hebrew+math lines (since `python-bidi` in `base_dir="R"` can mirror outer parentheses around LTR spans, e.g., `($e^{-\Delta/T}$)` or `(a)`): place the parentheses *inside* the `$...$` span instead (e.g., `heb(r"מצב סימטרי $(|\Phi_+|^2)$")`, `heb(r"$\mathrm{(a)}$ כותרת עם $T_c$")`) so mathtext renders them atomically without BiDi mirroring.
  - Save tight vector PDFs (`bbox_inches='tight', pad_inches=0.1`) using `Path(__file__).resolve().with_suffix(".pdf")` inside `<lecture_dir>/figures/`.
  - On multi-panel figures, call `fig.align_xlabels()` (and `fig.align_ylabels()` when applicable).
  - Avoid cramped stacked `\frac` in subplot titles (prefer inline `/` such as `\hbar^2 k^2 / (2m)`).
  - Use Unicode en-dash (`–`, `\u2013`), **never** TeX `--`, in Matplotlib titles/legends (Matplotlib renders `--` literally).
  - Always use `\geq` / `\leq`, **never** `\ge` / `\le`, in Matplotlib mathtext strings (Matplotlib's mathtext parser rejects `\ge`/`\le`).
  - On narrow logarithmic axes (`semilogy`/`loglog` spanning fewer than ~2 decades), Matplotlib's default `LogFormatterMathtext` emits non-power-of-10 labels with `\times` (`U+00D7`), which is missing in `David CLM` and triggers dummy-glyph warnings; set explicit decimal ticks with `FixedLocator` + `FixedFormatter` (and `set_minor_locator(FixedLocator([]))`) instead.
- **TikZ** -> Geometric setups, coordinate systems, complex-plane branch cuts, vector diagrams, energy-level schematics, and conceptual flows:
  - Because every `tikzpicture` lives inside `\begin{english}...\end{english}`, wrap **every** Hebrew text label in `\texthebrew{...}` (defined in `tex/lecture_preamble.tex`) so XeTeX renders proper RTL `David CLM`. Never place raw Hebrew text directly in a TikZ node.
  - In **multi-line** TikZ nodes (`align=center` / `align=right`), wrap **each line individually** in `\texthebrew{...}` (e.g., `\texthebrew{שורה ראשונה}\\\texthebrew{שורה שנייה}`) so line breaks do not scramble RTL order.
  - In TikZ `plot` expressions, always parenthesize negative-domain variables before exponents (`(\x)^2`, `(\x)^4` — never bare `\x^2` or `\x^4`, because PGFmath gives `^` higher precedence than unary minus).
  - Place labels clear of curves/loops; when a label must cross a line/grid, apply the shared `lblbg=<color>` style (e.g., `node[lblbg=navy]` or `node[lblbg, text=navy]`, defined in `tex/lecture_preamble.tex` with translucent white background) — **never** write a bare color after `lblbg` (`[lblbg, navy]` overwrites `fill=white` in TikZ).
  - For short arrows, apply the shared `shortarrow` style (`-{Stealth[length=3.2pt,width=2.4pt]}`) so arrowheads never swallow the shaft.
- **Placement, Physical Accuracy & Zero Collisions:**
  - Never create misleading accidental intersections in qualitative plots; separate subplots when scales differ by orders of magnitude.
  - **Concise Symbolic Annotations (No Redundant Numerical Values):** In figure callouts and legends, show only the **symbolic expression** (e.g., `$\phi^{100}$`, `$h_{\mathrm{opt}} \sim \sqrt{\epsilon_m}$`, `$h_{\mathrm{opt}} \sim \epsilon_m^{1/3}$`) rather than appending approximate numerical values (avoid `$\phi^{100} \approx 1.3 \times 10^{-21}$` or `$h_{\mathrm{opt}} \sim \sqrt{\epsilon_m} \approx 2 \times 10^{-8}$`) when the axis scale already conveys the magnitude and numerical values belong in the prose/caption.
  - **Minimal, High-Contrast Annotations & Arrows:** Prefer **direct adjacent labels** (no arrow) whenever a label can sit unambiguously right beside a marked point (e.g., directly below a local minimum or diagonally beside a transition point), and omit redundant callouts for curves already identified in the legend so plots stay uncluttered. When an arrow is genuinely needed, keep it **short**, route it through open whitespace (never collinear with or overlapping same-colored curves, scatter clusters, or vertical/horizontal reference lines), and pull arrowheads cleanly back from the target curve or marker (`shrinkB=6`–`8` in Matplotlib `arrowprops`, or explicit tip clearance in TikZ) so every arrowhead is unmistakably visible.
  - **Multi-Panel Transition Arrows & Inset Labels:** In side-by-side TikZ diagrams connected by a transition arrow (e.g., contour deformation), center the arrow horizontally inside the **visual gap** between the left panel's rightmost label (such as `$\mathrm{Re}\,z$`) and the right panel's leftmost element — never floating over an axis label — and align it vertically with the shared horizontal axis (`y = 0`). On small Matplotlib insets, place the horizontal axis variable cleanly beneath the right end of the inset's bottom spine (`inset.text(0.96, -0.07, ..., transform=inset.transAxes, ha="right", va="top")`) rather than using a default centered `set_xlabel` pushed downward by tick labels.
  - Use **`[htbp]`** (or **`[htb!]`**) as the default figure placement specifier so LaTeX avoids ugly half-empty pages; reserve **`[H]`** strictly for rare cases where rigid anchoring immediately beneath a derivation is essential.
  - Wrap **every** figure (BOTH `\includegraphics` AND `tikzpicture`) in:
    ```latex
    \begin{figure}[htbp]
    \centering
    \begin{english}
    ...
    \end{english}
    \caption{...}
    \label{fig:...}
    \end{figure}
    ```
    Wrapping in `\begin{english}...\end{english}` is mandatory under `babel bidi=default` so XeTeX never shifts figures off-page.
  - Ensure zero legend/curve overlaps and zero clipped axis labels.

---

## 6. Visual QA Checklist (Inspect Every PNG in `preview/`)

1. **Front Matter & Paging:** Page 1 has the styled cover (`\Large` course, `\LARGE\bfseries` lecture title) + `ההרצאה במבט חטוף` (uniform black footer if present); Page 2 has `תוכן עניינים` + pure **black** RTL `טבלת סימונים`; every `\section` begins cleanly on a new page with no half-empty orphan pages and black page numbers at the bottom.
2. **Timestamps & Links:** Light-gray (`#98A2AC`) clickable timestamps appear flush-left on every `\subsection` (and on `\section` only when it has no `\subsection`s), resolve to valid `?t=`/`&t=` links (or plain non-linked badges for local videos), and produce **zero color-stack leakage** and **zero oversized/runaway links** in `compile_and_preview.py`'s audit.
3. **Math & Symbols:** All equation numbers sit **uniformly on the LEFT** (`equation`, `align`, `gather`), subscripts next to `^\dagger` align cleanly at normal height, and identity operators render via `\idop` (`𝟙`).
4. **Tables, Boxes & Hebrew Typography:** All tables are ordered RTL with `R`/`C`/`L` paragraph columns preserving Hebrew word order; all boxes (`glancebox`, `defbox`, `rulebox`, `aibox`) share the unified solid header bar with flush-right white bold titles (no `\ref`/`\eqref` in title bars) and do **not** split needlessly across page breaks or around intervening floats/figures (apply `[breakable=false]` unless a box is genuinely too long); zero severe Overfull boxes, broken RTL punctuation, literal `` `` `` / `--`, or Hebrew prefix hyphen/factorial bugs.
5. **Figures:** Tight vertical spacing, clean float placement (`[htbp]`/`[htb!]`, `[H]` only when strictly necessary), centered inside `\begin{english}...\end{english}`, unified color palette, Hebrew labels properly ordered via `\texthebrew{...}` (TikZ) / `heb(...)` (Matplotlib) with matching 10–11pt serif typography, plain Hebrew color names in captions/prose, zero clipped labels or legend/curve collisions, physically accurate curves.
6. **Voice & Cleanliness:** Zero classroom narration, zero verification notes, and zero pipeline meta-text.
