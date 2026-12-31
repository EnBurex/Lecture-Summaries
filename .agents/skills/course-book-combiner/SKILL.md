---
name: course-book-combiner
description: Combine multiple Hebrew LaTeX lecture summaries (created by lecture-summarizer) into a single publication-grade, two-sided Hebrew academic book PDF with an unnumbered title page, full Roman-numeral Table of Contents, topic-grouped merged notation table (Roman numerals), clean lecture chapter headers, RTL-aligned tables, clickable YouTube timestamps, and a sorted two-column Hebrew back-of-book index—without modifying or deleting any original lecture file. Use when the user asks to combine, merge, unify, or compile a course's lectures into one document/book (איחוד הרצאות, סיכום מאוחד, ספר קורס).
---

# Combined Course Book Builder (Hebrew LaTeX Lectures -> Single Book PDF)

Assemble a full series of standalone Hebrew `article` lecture notes (`Lectures/<prefix>_lec*/summary.tex`) into one publication-grade `book` PDF (`Lectures/<course>_combined/<course>_full.pdf`) using the bundled deterministic scripts under `.agents/skills/course-book-combiner/scripts/` and template `templates/book_preamble.tex`.

## Core Principles

1. **Strictly Non-Destructive (CRITICAL):** Never edit, move, or delete any original file in `Lectures/<lec>/` or `tex/`. All generated files live exclusively inside a new output folder (e.g., `Lectures/<course>_combined/`), referencing original figures directly via per-chapter `\graphicspath`.
2. **100% Verbatim Original Content:** Preserve every lecture's prose, equations, figures, TikZ diagrams, boxes (`glancebox`, `defbox`, `rulebox`, `aibox`), and clickable YouTube timestamps verbatim. Only invisible/structural adaptations are allowed inside generated `chapters/chapXX.tex`:
   - Invisible `\index{IDXnnnn}` anchors at curated plain-text positions;
   - Automatic scoped disambiguation of cross-chapter duplicate `\label`s (and matching `\ref`/`\eqref`/`\pageref`);
   - RTL alignment normalization on `\begin{tabular}{...}` specs (`\raggedleft` / bare `p{...}` -> `\raggedright` flush-right, keeping centered columns centered);
   - Optional `\clearpage` entries in `book_manifest.json` (`page_breaks`) to prevent an individual box from splitting awkwardly across pages.
3. **Deterministic Scripts & Shared-Asset Hygiene:** Use the bundled scripts in `.agents/skills/course-book-combiner/scripts/` rather than ad-hoc one-off scripts. Never modify shared `tex/` files without explicit user approval.
4. **Zero-Trust Targeted PNG Visual QA:** Never rely solely on `.tex` inspection or clean XeLaTeX exit codes. Always render key/modified pages to PNG via `compile_combined_book.py --render-pages ...` and visually inspect every modified page (title page, TOC, all notation table pages, chapter openers, modified tables, any `page_breaks` pages, and all index pages).

---

## Bundled Files

All paths relative to `.agents/skills/course-book-combiner/`:
- `templates/book_preamble.tex` — Unified XeLaTeX + `babel` (`bidi=default`) Hebrew `book` preamble compatible with **both** legacy (`2-arg \timestamp`, manual cover) and modern (`1-arg \timestamp`, `\timestampfor`, `\makelectureheader`, `R/C/L` columns, `\hebmath`, `lblbg`/`shortarrow`) lecture notes.
- `scripts/inspect_course.py` — Read-only scanner: discovers lectures, extracts metadata, audits duplicate labels & table specs, writes `data/notation_rows.json`, `data/index_survey.txt`, and starter `book_manifest.json`.
- `scripts/resolve_index_anchors.py` — Validates lossless `data/notation_merged.json` coverage, resolves `data/index_spec.json` into LaTeX-safe plain-text character offsets (`data/index_anchors.json`), and validates `"see"` / `"see_also"` cross-references (`data/index_xrefs.json`).
- `scripts/build_combined_book.py` — Assembles `book_preamble.tex`, `sections/titlepage.tex`, `sections/notation_table.tex`, `chapters/chapXX.tex`, and `<output_name>.tex` from `book_manifest.json` (supports optional `notation_ref_mode`: `"lecture"` | `"chapter"` and `notation_meaning_header`).
- `scripts/compile_hebrew_index.py` — Converts XeLaTeX's `<output_name>.idx` (`IDXnnnn`) + `data/index_xrefs.json` into a sorted, two-column RTL Hebrew `<output_name>.ind` with all-black letter headings, `ראה` / `ראה גם` cross-references, black clickable page links, and range compression.
- `scripts/compile_combined_book.py` — Runs multi-pass `xelatex` + Hebrew index compilation with automatic `TEXINPUTS`, audits the `.log` for zero errors/undefined refs/duplicate labels, runs automated 100% verbatim verification against every original `summary.tex`, and renders targeted PNG previews via `pdftoppm`.

---

## Workflow (Follow Strictly in Order)

Let `<SKILL>` = `.agents/skills/course-book-combiner` and `<BOOK_DIR>` = `Lectures/<course>_combined`.

### Step 0: Inspect Course Lectures & Extract Data

Run `inspect_course.py` (read-only on source lectures):
```bash
python3 "<SKILL>/scripts/inspect_course.py" \
  --glob "Lectures/<prefix>_lec*" \
  --out "<BOOK_DIR>" \
  --output-name "<course>_full"
```
(Pass `--lectures dir1 dir2 ...` instead of `--glob` if lectures need a custom order.)

Review stdout and `<BOOK_DIR>/book_manifest.json`:
- Verify lecture order, detected `course_title`, `subtitle`, `lecturer`, `institution`, `term`, `lecture_label` (supports both single `הרצאה \textenglish{1}` and combined `הרצאות \textenglish{5--6}`), and any duplicate `\label`s.

### Step 1: Confirm Book Design Options (Only If Ambiguous)

Default publication settings (apply directly unless the user asks otherwise, or confirm briefly if the user invoked `/grill-me` / asked for customization):
- **Layout:** `twoside` (`twoside,openright` — every lecture starts on an odd page with empty blank verso pages via `emptypage`; set `"layout": "oneside"` for screen-only reading without blank pages).
- **Title Page:** Unnumbered (`\thispagestyle{empty}`), displaying institution, course title, subtitle (`סיכומי הרצאות 1–N`), lecturer, and term/date range.
- **Front Matter (Roman numerals `i, ii, ...`, black centered):**
  1. Full Table of Contents (`tocdepth=2`: chapters + sections + subsections + notation table + index; all links & page numbers black and clickable).
  2. Merged Notation & Conventions Table right after TOC (continuing Roman numerals), grouped by topic with a narrow `הרצאה` column.
- **Lecture Chapter Openers (Arabic numerals `1, 2, ...`, black centered):**
  - Clean banner showing **only** the lecture label and title (no course name, lecturer, institution, or date), followed by the original `glancebox` and cover footer sentence, then `\clearpage` into Section `N.1`.
  - Two-sided slate running headers: even page = lecture title, odd page = current section title.
  - Equations numbered `(chapter.section.equation)` via `\numberwithin{equation}{section}`; internal `\ref`/`\eqref` update automatically.
- **Back Matter (Arabic numerals):** Two-column RTL Hebrew index (`מפתח עניינים`), ~150–300 curated key concepts with English parenthetical terms, sorted א–ת with black clickable page links.

Update `<BOOK_DIR>/book_manifest.json` with any refined metadata or flags (`include_glancebox`, `include_cover_footer`, `include_notation_table`, `include_index`, `normalize_tables_rtl`, and optionally `notation_ref_mode: "chapter"` + `notation_meaning_header: "משמעות והגדרות"` when chapters group multiple lectures or non-physics courses).

### Step 2: Merge Notation Tables (`data/notation_merged.json`)

Read `<BOOK_DIR>/data/notation_rows.json` and create `<BOOK_DIR>/data/notation_merged.json`:
```json
{
  "groups": [
    {
      "title": "יחידות, קינמטיקה ומוסכמות יסוד",
      "rows": [
        {"source_id": "C01R01", "merged_ids": ["C02R01"]},
        {"source_id": "C01R02", "merged_ids": []}
      ]
    }
  ],
  "notes": "Merged N original rows into M rows across K topic groups."
}
```
**Rules for merging:**
1. **Strict lossless deduplication:** Merge two rows **only** when they define the same symbols with the same meaning. Keep rows separate if they only partially overlap or reuse a symbol with a different meaning. Pick the richest row as `source_id` and place true duplicates in `merged_ids`.
2. **Page-safe group sizing (CRITICAL):** Keep each topic group to **7–13 rows** (max 15) so every group renders inside a native `babel`-patched RTL `tabular` without overflowing a page. Never use `longtable`/`xtab` for Hebrew RTL tables (they bypass `babel`'s RTL tabular layout).
3. **100% ID coverage:** Every row ID from `notation_rows.json` must appear **exactly once** across all `source_id` and `merged_ids`.
4. **Relative section references inside notation meanings:** If any original notation row mentions an internal section number (e.g. `בפרק~\textenglish{3}` from lecture 6), add an entry to `manifest["notation_meaning_replacements"]` (e.g. `{"C06R02": [["בפרק~\\textenglish{3}", "בסעיף~\\textenglish{6.3}"]]}`) rather than editing the original lecture file.

### Step 3: Curate Back-of-Book Index (`data/index_spec.json`)

Read `<BOOK_DIR>/data/index_survey.txt` (compact outline of every section, subsection, `defbox`/`rulebox`/`aibox`, and bold term with exact line numbers) and author `<BOOK_DIR>/data/index_spec.json` (~15–25 substantive entries per lecture, targeting ~150–300 anchored entries organized under concept-root headwords + `"see"` / `"see_also"` cross-references):
```json
[
  {
    "chapter": 7,
    "head_he": "דיספרסיה",
    "head_en": "Dispersion",
    "sub_he": "יחס דיספרסיה",
    "sub_en": "Dispersion relation",
    "pattern": "יחס דיספרסיה",
    "min_line": 117,
    "max_line": 152
  },
  {
    "head_he": "יחס דיספרסיה",
    "head_en": "Dispersion relation",
    "see": "דיספרסיה"
  },
  {
    "head_he": "אוסצילטור",
    "see_also": "סימפלקטיות"
  }
]
```
**Curation rules (Hebrew Academic Indexing — CRITICAL):**
1. **Concept-Root Headwords (מונח-אב רעיוני — do NOT fragment by Hebrew construct prefixes):** Because Hebrew puts construct/qualifier nouns *before* the core noun (`יחס דיספרסיה`, `מערכות סימפלקטיות`, `שיטת ניוטון--רפסון`, `משוואת שרדינגר`, `פונקציית אקטיבציה`, `תדר נייקוויסט`, `בעיות תנאי שפה`, `אינטגרציית איטו`, `אנליזת יציבות`), a naive index scatters closely related discussions across unrelated letters and dumps dozens of methods under `ש` (`שיטת ...`) or `מ` (`משוואת ...`, `מטריצת ...`). Instead:
   - Consolidate all discussions, theorems, variants, and tightly coupled properties under ONE canonical **concept-root headword**:
     - e.g. **`דיספרסיה`** owns `יחס דיספרסיה`, `דיספרסיה טהורה ודיסיפציה`, `דיספרסיה נומרית`;
     - e.g. **`סימפלקטיות`** owns `מערכות סימפלקטיות ושימור אנרגיה`, `סחיפת אנרגיה בשיטות לא-סימפלקטיות`, `שיטת ורלה ו-Leapfrog`, `מכניקה שמימית וכאוס`;
     - e.g. **`ניוטון--רפסון, שיטת`**, **`רונגה--קוטה, שיטות`**, **`פורייה, התמרת`**, **`איטו, חשבון ואינטגרציית`**, **`שרדינגר, משוואת`**, **`יעקוביאן, מטריצת ה-`** — place the substantive name FIRST so readers find it under its real letter, not under `ש` or `מ`.
2. **Mandatory `"see"` Cross-References (`ראה ...`):** For every consolidated qualifier/synonym/construct form that a reader might reasonably look up directly (e.g. `יחס דיספרסיה` -> `"see": "דיספרסיה"`, `שימור אנרגיה` -> `"see": "סימפלקטיות"`, `מערכות סימפלקטיות` -> `"see": "סימפלקטיות"`, `אי-יציבות נומרית` -> `"see": "יציבות נומרית"`, `שיטת ניוטון--רפסון` -> `"see": "ניוטון--רפסון, שיטת"`, `תדר נייקוויסט` -> `"see": "נייקוויסט--שנון, משפט הדגימה"`), add a pure `"see"` entry (`{"head_he": "...", "head_en": "...", "see": "..."}`). Use `"see_also"` (`ראה גם ...`) to link related anchored headwords (e.g., `אוסצילטור` -> `see_also: "סימפלקטיות"`).
3. **Zero Broken Cross-References:** `resolve_index_anchors.py` automatically verifies that every `"see"` / `"see_also"` target matches an exact anchored `head_he` and that no pure `"see"` entry collides with anchored page entries.
4. **Canonical Reuse & Substantive Anchors:** Reuse canonical Hebrew headwords across lectures so cross-chapter discussions merge cleanly; point `min_line..max_line` to where the concept is **defined or substantively developed**, not merely mentioned in passing.

Validate both the notation merge and index anchors/cross-references:
```bash
python3 "<SKILL>/scripts/resolve_index_anchors.py" "<BOOK_DIR>"
```
Fix any reported `[ERROR]` or `[MISS]` until it exits `0` with 0 misses, 0 broken cross-references, and 100% notation ID coverage.

### Step 4: Assemble the Combined Book TeX Files

```bash
python3 "<SKILL>/scripts/build_combined_book.py" "<BOOK_DIR>"
```
This copies `templates/book_preamble.tex` and writes `sections/titlepage.tex`, `sections/notation_table.tex`, `chapters/chapXX.tex`, and `<output_name>.tex`.

### Step 5: Multi-Pass Compile, Verbatim Audit & PNG Rendering

```bash
python3 "<SKILL>/scripts/compile_combined_book.py" "<BOOK_DIR>" --render-pages modified --dpi 120
```
- Runs 3–4 XeLaTeX passes interleaved with `compile_hebrew_index.py` until TOC, cross-references, and index page numbers converge with zero undefined references and zero multiply-defined labels.
- Automatically verifies 100% verbatim body integrity of every chapter against its original `summary.tex`.
- Renders front matter (title, TOC, all notation table pages), all chapter table pages, and all index pages to `<BOOK_DIR>/preview/pNNN.png`. (Also pass `--render-pages key` or explicit page ranges like `--render-pages 1,3,17-19,78-80` when inspecting specific chapter openers or `page_breaks`.)

### Step 6: Zero-Trust Visual QA & Targeted Fixes

Inspect the rendered PNGs in `<BOOK_DIR>/preview/` in batches of 6–8 images and verify:
- [ ] **Title page:** Unnumbered, centered, balanced rules, clean metadata, followed by blank unnumbered verso (in `twoside`).
- [ ] **Table of Contents:** Roman numerals (`i, ii, ...`), all entries and page numbers black, chapters + sections + subsections + notation table + index all present, no doubled chapter numbers.
- [ ] **Notation Tables:** Roman numerals right after TOC; columns ordered RIGHT-to-LEFT as `סימון | משמעות פיזיקלית והגדרות | הרצאה`; `משמעות` flush-right RTL; `סימון` and `הרצאה` centered; subheadings with parentheses (e.g., `(QED)`, `(RG)`) render with matching closing parentheses; no huge vertical stretching gaps.
- [ ] **Chapter Openers & Running Headers:** Clean lecture-only banner (no course name/date/lecturer), `glancebox` + footer fit cleanly on 1 page, even/odd running headers match, black centered Arabic page numbers, equations `(c.s.e)` on left.
- [ ] **All Chapter Tables:** Every text column is flush-right RTL (`R{...}` / `\raggedright`), every math/short column is centered, zero overflow.
- [ ] **Box Page Breaks:** If any `aibox`/`rulebox`/`defbox` splits awkwardly across two pages, add a `page_breaks` entry to `book_manifest.json`:
  ```json
  "page_breaks": [
    {"chapter": 4, "before_substring": "\\begin{aibox}{...}"}
  ]
  ```
  then re-run `build_combined_book.py` + `compile_combined_book.py --render-pages <affected_pages>` and visually re-verify only the affected pages.
- [ ] **Back-of-Book Index:** Two columns ordered RIGHT-to-LEFT (`א` in right column), every line flush-right RTL, **all letter headings (`א–ת`) and entries strictly uniform black** (zero blue/navy drift or color leakage), related concepts grouped under concept-root headwords with `ראה` / `ראה גם` cross-references, matching parentheses on wrapped English terms, black clickable page numbers.

After final QA passes, remove temporary `<BOOK_DIR>/preview/` PNGs if not needed and confirm via `git status` that zero original lecture files were modified or deleted.

---

## Known XeTeX + Hebrew `babel` (`bidi=default`) Pitfalls (Already Handled by Template & Scripts)

1. **`\raggedright` vs `\raggedleft` Inversion:** In XeTeX `babel` RTL (`bidi=default`), `\raggedright` aligns **flush-RIGHT** and `\raggedleft` aligns **flush-LEFT**. Both `book_preamble.tex` (`R{...}`) and `build_combined_book.py` enforce `\raggedright` for Hebrew table columns and `\raggedright` inside the 2-column index.
2. **OpenType Parenthesis Mirroring (`rtlm`):** Custom `fontspec` families (`\newfontfamily`) MUST include `Script=Hebrew` (as in `\navyhefont` and `\slatehefont`), otherwise parentheses around `\textenglish{...}` render unmirrored as `(QED(`.
3. **Wrapped English Parentheses in RTL:** Placing `(...)` outside `\textenglish{...}` flips closing `)` when the phrase wraps across lines. `compile_hebrew_index.py` always emits `\textenglish{(...)}`.
4. **PDF Color-Stack Leakage & Fontspec Color Drift in RTL `multicols`:** Never put `\color{...}` on inline rules inside RTL `multicols` (it leaks onto the next item), never use `fontspec` `Color=` fonts (such as `\navyhefont`) for `\idxletterhead` inside RTL `multicols` (XeTeX/`xdvipdfmx` can silently drop the font color mid-index after several headings, rendering `א–ט` blue and `י–ת` black), and never place `tikzpicture` directly inside RTL `multicols` without an LTR wrapper. Keep `\idxletterhead` strictly black (`\large\bfseries\normalcolor`) with plain `\rule{\linewidth}{0.4pt}`.
5. **`longtable` / `xtab` Bypass RTL:** `babel`'s `layout=sectioning.tabular.lists` patches standard `tabular` only. Therefore the merged notation table uses topic-grouped `tabular` blocks inside `minipage`s with `\raggedbottom`.
6. **Never Wrap Chapters in `\begingroup...\endgroup`:** `tcolorbox` environments call `\selectlanguage`, which triggers `babel Error: Multiple bidi settings inside a group` if enclosed in a TeX group. Per-chapter macros are reset cleanly at top level instead.
7. **Nested `\hat{\vec{p}}` with Clamped `\vec`:** `book_preamble.tex` guards `\vec`'s `\mathchoice` height-clamping with `\ifx\mathaccentV\cbk@orig@mathaccentV` so `amsmath` nested-accent depth counting never breaks.
8. **ASCII Index Keys (`IDXnnnn`):** Emitting `\index{IDX0042}` avoids all `makeindex`/XeTeX Hebrew escaping issues while capturing exact TeX page numbers (`\babelsublr {N}`) from `.idx`.
