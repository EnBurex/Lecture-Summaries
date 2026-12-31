#!/usr/bin/env python3
"""Assemble ספר הקורס/qft_full.tex and its chapter/section files
from הרצאה 01..הרצאה 12/summary.tex WITHOUT modifying any original file.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]       # ספר הקורס
LECTURES_DIR = ROOT.parent                       # course dir
DATA = ROOT / "data"
CHAPTERS = ROOT / "chapters"
SECTIONS = ROOT / "sections"


def extract_preamble_extras(tex: str) -> str:
    """Return per-lecture macros / tikzset defined between lecture_preamble and begin{document}."""
    m = re.search(
        r"\\input\{[^}]*lecture_preamble\.tex\}(.*?)\\begin\{document\}",
        tex,
        re.S,
    )
    if not m:
        return ""
    block = m.group(1)
    lines = []
    for line in block.splitlines():
        s = line.strip()
        if s.startswith("\\usepackage") or s.startswith("\\usetikzlibrary"):
            continue
        line = re.sub(r"\\newcommand\{\\fslash\}", r"\\renewcommand{\\fslash}", line)
        lines.append(line)
    out = "\n".join(lines).strip()
    return out


def build_titlepage():
    content = r"""% ==================== TITLE PAGE (UNNUMBERED) ====================
\thispagestyle{empty}
\begin{titlepage}
  \thispagestyle{empty}
  \begin{center}
    \vspace*{1.6cm}
    {\color{navy}\rule{\textwidth}{2.2pt}}\\[0.35em]
    {\color{navy!50}\rule{\textwidth}{0.7pt}}

    \vspace{2.4cm}
    {\Large\color{slate} אוניברסיטת בר-אילן}\\[1.6cm]

    {\fontsize{34}{42}\selectfont\bfseries\navyhefont תורת שדות קוונטית}\\[0.9cm]
    {\LARGE\color{slate} סיכומי הרצאות \textenglish{1--12}}

    \vspace{1.8cm}
    {\color{navy}\rule{0.42\textwidth}{1.0pt}}

    \vspace{1.8cm}
    {\Large\bfseries פרופ' יונתן רוכמן}\\[0.55cm]
    {\large\color{slate} סמסטר אביב \textenglish{2025} (מרץ--יולי \textenglish{2025})}

    \vfill
    {\color{navy!50}\rule{\textwidth}{0.7pt}}\\[0.35em]
    {\color{navy}\rule{\textwidth}{2.2pt}}
    \vspace*{0.6cm}
  \end{center}
\end{titlepage}
"""
    (SECTIONS / "titlepage.tex").write_text(content, encoding="utf-8")


def build_notation_table():
    rows = json.loads((DATA / "notation_rows.json").read_text(encoding="utf-8"))
    merged = json.loads((DATA / "notation_merged.json").read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in rows}

    lines = [
        "% ==================== MERGED NOTATION & CONVENTIONS TABLE ====================",
        r"\frontbackchapter{טבלת סימונים ומוסכמות}{טבלת סימונים ומוסכמות}",
        r"\raggedbottom",
    ]

    for g_idx, g in enumerate(merged["groups"]):
        if g_idx > 0:
            lines.append(r"\vspace{0.30cm}")
        lines.extend([
            r"\noindent\begin{minipage}{\textwidth}",
            rf"{{\normalsize\bfseries\navyhefont {g['title']}}}\par\vspace{{0.10cm}}",
            r"\begin{center}",
            r"\small",
            r"\renewcommand{\arraystretch}{1.12}",
            r"\begin{tabular}{@{} >{\centering\arraybackslash}p{1.2cm} >{\raggedright\arraybackslash}p{10.6cm} >{\centering\arraybackslash}p{4.1cm} @{}}",
            r"\toprule",
            r"\textbf{הרצאה} & \textbf{משמעות פיזיקלית והגדרות} & \textbf{סימון} \\",
            r"\midrule",
        ])
        for entry in g["rows"]:
            src = by_id[entry["source_id"]]
            lecs = sorted({src["lecture"]} | {by_id[mid]["lecture"] for mid in entry["merged_ids"]})
            lec_str = r"\textenglish{" + ", ".join(str(x) for x in lecs) + "}"
            meaning = src["meaning"]
            # Clarify internal chapter ref in L06R02 for the combined book
            if entry["source_id"] == "L06R02":
                meaning = meaning.replace(r"בפרק~\textenglish{3}", r"בסעיף~\textenglish{6.3}")
            symbol = src["symbol"]
            lines.append(f"{lec_str} & {meaning} & {symbol} \\\\")

        lines.extend([
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{center}",
            r"\end{minipage}\par",
        ])

    lines.append(r"\clearpage\flushbottom")
    (SECTIONS / "notation_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_chapters():
    anchors = json.loads((DATA / "index_anchors.json").read_text(encoding="utf-8"))
    anchors_by_lec_line = defaultdict(lambda: defaultdict(list))
    for i, a in enumerate(anchors):
        anchors_by_lec_line[a["lecture"]][a["line"]].append((a["col_end"], f"IDX{i:04d}"))

    for n in range(1, 13):
        src_path = LECTURES_DIR / f"הרצאה {n:02d}" / "summary.tex"
        tex = src_path.read_text(encoding="utf-8")
        lines = tex.splitlines()

        # 1. URL
        m_url = re.search(r"\\newcommand\{\\lectureurl\}\{([^}]*)\}", tex)
        assert m_url, f"Missing lectureurl in lec {n}"
        url = m_url.group(1)

        # 2. Title
        m_tit = re.search(r"\{\\LARGE\\bfseries(?:\s*\\color\{navy\})?\s*(.*?)\}\\\\\[", tex, re.S)
        assert m_tit, f"Missing title in lec {n}"
        raw_title = m_tit.group(1).strip()
        display_title = re.sub(r"^הרצאה\s+\d+:\s*", "", raw_title).strip()
        toc_title = re.sub(r"\\\\\[[^\]]*\]\s*", " ", display_title)
        toc_title = re.sub(r"\s+", " ", toc_title).strip()

        # 3. Preamble extras (TikZ styles, \fslash)
        extras = extract_preamble_extras(tex)

        # 4. Glancebox + bottom caption
        m_gl = re.search(
            r"(\\begin\{glancebox\}.*?)%\s*=+\s*PAGE 2.*?\\clearpage\s*\\thispagestyle\{plain\}",
            tex,
            re.S,
        )
        if not m_gl:
            m_gl = re.search(
                r"(\\begin\{glancebox\}.*?)\\clearpage\s*\\thispagestyle\{plain\}",
                tex,
                re.S,
            )
        assert m_gl, f"Missing glancebox in lec {n}"
        glance_block = m_gl.group(1).strip()

        # 5. Body lines from first \section{ to \end{document}
        body_start_idx = next(i for i, l in enumerate(lines) if l.startswith("\\section{"))
        end_doc_idx = next(i for i, l in enumerate(lines) if l.strip() == "\\end{document}")

        body_lines = []
        for idx in range(body_start_idx, end_doc_idx):
            ln = idx + 1  # 1-based original line number
            line = lines[idx]

            # Insert invisible \index{IDXnnnn} commands at exact curated positions
            # (from right to left so earlier column offsets remain valid)
            if ln in anchors_by_lec_line[n]:
                inserts = sorted(anchors_by_lec_line[n][ln], key=lambda x: x[0], reverse=True)
                for col_end, key in inserts:
                    line = line[:col_end] + rf"\index{{{key}}}" + line[col_end:]

            # Disambiguate the sole duplicate label across lectures (lec 2 sec:quantization)
            if n == 2:
                line = line.replace(r"\label{sec:quantization}", r"\label{sec:quantization_lec02}")
                line = line.replace(r"\ref{sec:quantization}", r"\ref{sec:quantization_lec02}")

            # Ensure all tabular text columns are flush-right RTL under XeTeX babel bidi=default
            # (\raggedright = flush-right in XeTeX RTL; centered columns stay centered)
            if r"\begin{tabular}" in line:
                line = line.replace(r">{\raggedleft\arraybackslash}", r">{\raggedright\arraybackslash}")
                # Convert bare p{...} columns (e.g., lec 1 tables) to flush-right RTL
                line = re.sub(r"(?<!\})p\{", r">{\\raggedright\\arraybackslash}p{", line)

            # Prevent orange aibox on Arabic page 62 (lec 4) from being split across pages
            if n == 4 and r"\begin{aibox}{הסבר קומבינטורי לנוסחת הזיווגים" in line:
                body_lines.append(r"\clearpage")

            body_lines.append(line)

        chap_parts = [
            f"% ==================== LECTURE {n:02d} ====================",
            rf"\renewcommand{{\lectureurl}}{{{url}}}",
            rf"\graphicspath{{{{../הרצאה {n:02d}/}}}}",
            r"\renewcommand{\fslash}[1]{\slashed{#1}}",
        ]
        if extras:
            chap_parts.append(extras)
        chap_parts.extend([
            rf"\lecturechapter{{{toc_title}}}{{{display_title}}}",
            "",
            glance_block,
            "",
            r"\clearpage",
            r"\pagestyle{fancy}",
            "",
            "\n".join(body_lines),
            "",
            r"\clearpage",
        ])

        out_path = CHAPTERS / f"lec{n:02d}.tex"
        out_path.write_text("\n".join(chap_parts) + "\n", encoding="utf-8")
        print(f"Wrote {out_path.name} ({len(body_lines)} body lines, {sum(len(v) for v in anchors_by_lec_line[n].values())} index anchors)")


def build_master():
    chap_inputs = "\n".join(rf"\input{{chapters/lec{n:02d}.tex}}" for n in range(1, 13))
    master = rf"""\documentclass[11pt,a4paper,leqno,twoside,openright]{{book}}
\input{{book_preamble.tex}}

\begin{{document}}

% ==================== COVER PAGE (UNNUMBERED) ====================
\input{{sections/titlepage.tex}}
\cleardoublepage

% ==================== FRONT MATTER (ROMAN NUMERALS) ====================
\pagenumbering{{roman}}
\setcounter{{page}}{{1}}
\pagestyle{{fancy}}
\renewcommand{{\cftmarktoc}}{{\markboth{{תוכן עניינים}}{{תוכן עניינים}}}}
\thispagestyle{{plain}}
{{\hypersetup{{linkcolor=black}}\setlength{{\parskip}}{{0pt}}\tableofcontents}}

\input{{sections/notation_table.tex}}

% ==================== MAIN MATTER (ARABIC NUMERALS) ====================
\cleardoublepage
\pagenumbering{{arabic}}
\setcounter{{page}}{{1}}
\pagestyle{{fancy}}

{chap_inputs}

% ==================== BACK MATTER: INDEX ====================
\frontbackchapter{{מפתח עניינים}}{{מפתח עניינים}}
\IfFileExists{{qft_full.ind}}{{\input{{qft_full.ind}}}}{{}}

\end{{document}}
"""
    (ROOT / "qft_full.tex").write_text(master, encoding="utf-8")
    print(f"Wrote {ROOT / 'qft_full.tex'}")


def main():
    CHAPTERS.mkdir(parents=True, exist_ok=True)
    SECTIONS.mkdir(parents=True, exist_ok=True)
    build_titlepage()
    build_notation_table()
    build_chapters()
    build_master()


if __name__ == "__main__":
    main()
