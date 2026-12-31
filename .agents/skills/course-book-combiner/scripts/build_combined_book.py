#!/usr/bin/env python3
"""Deterministic combined-course book assembler driven by book_manifest.json.

Reads original Lectures/<lec>/summary.tex files strictly READ-ONLY (never modifies
or deletes any original file) and writes all combined book files into <book_dir>/:
  - book_preamble.tex
  - sections/titlepage.tex
  - sections/notation_table.tex
  - chapters/chapXX.tex
  - <output_name>.tex
"""
import argparse
import json
import os
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
TEMPLATE_PREAMBLE = SKILL_DIR / "templates" / "book_preamble.tex"


def extract_preamble_extras(tex: str) -> str:
    """Extract per-lecture macros and \\tikzset between lecture_preamble and \\begin{document}."""
    m = re.search(
        r"\\input\{[^}]*lecture_preamble\.tex\}(.*?)\\begin\{document\}",
        tex,
        re.S,
    )
    if not m:
        return ""
    lines = []
    for line in m.group(1).splitlines():
        s = line.strip()
        if s.startswith("\\usepackage") or s.startswith("\\usetikzlibrary"):
            continue
        # Convert \newcommand{\foo}... -> \providecommand{\foo}{}\renewcommand{\foo}...
        # so per-lecture macros (e.g., \fslash, \tsone, \urlone) never collide across chapters.
        m_nc = re.match(r"^(\s*)\\newcommand\{(\\[a-zA-Z@]+)\}(.*)$", line)
        if m_nc:
            indent, cmd, rest = m_nc.groups()
            lines.append(f"{indent}\\providecommand{{{cmd}}}{{}}")
            lines.append(f"{indent}\\renewcommand{{{cmd}}}{rest}")
            continue
        lines.append(line)
    return "\n".join(lines).strip()


def extract_glance_and_footer(tex: str, include_glance: bool, include_footer: bool) -> str:
    """Extract the glancebox and optional cover footer sentence before Page 2 (TOC)."""
    if not include_glance and not include_footer:
        return ""
    m_gl_start = re.search(r"\\begin\{glancebox\}", tex)
    m_gl_end = re.search(r"\\end\{glancebox\}", tex)
    if not m_gl_start or not m_gl_end:
        return ""

    glance_only = tex[m_gl_start.start() : m_gl_end.end()].strip()
    if not include_footer:
        return glance_only if include_glance else ""

    # Capture optional footer between \end{glancebox} and the \clearpage before TOC
    after = tex[m_gl_end.end() :]
    m_cut = re.search(r"(?:%\s*=+\s*(?:PAGE|Page)\s*2[^\n]*\n)?\s*\\clearpage\b", after)
    footer_raw = after[: m_cut.start()] if m_cut else ""
    # Strip trailing banner comments
    footer_lines = [l for l in footer_raw.splitlines() if not re.match(r"^\s*%\s*={4,}", l)]
    footer_clean = "\n".join(footer_lines).strip()

    parts = []
    if include_glance:
        parts.append(glance_only)
    if footer_clean:
        parts.append(footer_clean)
    return "\n\n".join(parts)


def build_titlepage(book_dir: Path, manifest: dict):
    tp = manifest.get("titlepage", {})
    inst = tp.get("institution", "").strip()
    course = tp.get("course_title", "קורס").strip()
    subtitle = tp.get("subtitle", "").strip()
    lecturer = tp.get("lecturer", "").strip()
    term = tp.get("term", "").strip()

    body = [
        "% ==================== TITLE PAGE (UNNUMBERED) ====================",
        r"\thispagestyle{empty}",
        r"\begin{titlepage}",
        r"  \thispagestyle{empty}",
        r"  \begin{center}",
        r"    \vspace*{1.6cm}",
        r"    {\color{navy}\rule{\textwidth}{2.2pt}}\\[0.35em]",
        r"    {\color{navy!50}\rule{\textwidth}{0.7pt}}",
        "",
        r"    \vspace{2.4cm}",
    ]
    if inst:
        body.append(rf"    {{\Large\color{{slate}} {inst}}}\\[1.6cm]")
    body.append(rf"    {{\fontsize{{34}}{{42}}\selectfont\bfseries\navyhefont {course}}}\\[0.9cm]")
    if subtitle:
        body.append(rf"    {{\LARGE\color{{slate}} {subtitle}}}")
    body.extend([
        "",
        r"    \vspace{1.8cm}",
        r"    {\color{navy}\rule{0.42\textwidth}{1.0pt}}",
        "",
        r"    \vspace{1.8cm}",
    ])
    if lecturer:
        body.append(rf"    {{\Large\bfseries {lecturer}}}\\[0.55cm]")
    if term:
        body.append(rf"    {{\large\color{{slate}} {term}}}")
    body.extend([
        "",
        r"    \vfill",
        r"    {\color{navy!50}\rule{\textwidth}{0.7pt}}\\[0.35em]",
        r"    {\color{navy}\rule{\textwidth}{2.2pt}}",
        r"    \vspace*{0.6cm}",
        r"  \end{center}",
        r"\end{titlepage}",
    ])
    (book_dir / "sections" / "titlepage.tex").write_text("\n".join(body) + "\n", encoding="utf-8")


def sort_lecture_tokens(tokens: set[str]) -> list[str]:
    def key(t: str):
        m = re.match(r"(\d+)", t)
        return (int(m.group(1)) if m else 9999, t)
    return sorted(tokens, key=key)


def build_notation_table(book_dir: Path, manifest: dict) -> bool:
    if not manifest.get("include_notation_table", True):
        return False
    rows_path = book_dir / "data" / "notation_rows.json"
    if not rows_path.exists():
        return False
    rows = json.loads(rows_path.read_text(encoding="utf-8"))
    if not rows:
        return False
    by_id = {r["id"]: r for r in rows}

    merged_path = book_dir / "data" / "notation_merged.json"
    if merged_path.exists():
        groups = json.loads(merged_path.read_text(encoding="utf-8")).get("groups", [])
    else:
        # Fallback: group by lecture if user/agent skipped manual topic merge
        by_chap = defaultdict(list)
        for r in rows:
            by_chap[r["chapter"]].append({"source_id": r["id"], "merged_ids": []})
        groups = []
        for idx, ch in enumerate(manifest["chapters"], 1):
            if idx in by_chap:
                groups.append({
                    "title": f"{ch['lecture_label']}: {ch['toc_title']}",
                    "rows": by_chap[idx],
                })

    repls = manifest.get("notation_meaning_replacements", {})
    ref_mode = manifest.get("notation_ref_mode", "lecture")
    ref_col_header = "פרק" if ref_mode == "chapter" else "הרצאה"
    meaning_col_header = manifest.get("notation_meaning_header", "משמעות פיזיקלית והגדרות")

    lines = [
        "% ==================== MERGED NOTATION & CONVENTIONS TABLE ====================",
        r"\frontbackchapter{טבלת סימונים ומוסכמות}{טבלת סימונים ומוסכמות}",
        r"\raggedbottom",
    ]
    for g_idx, g in enumerate(groups):
        if g_idx > 0:
            lines.append(r"\vspace{0.30cm}")
        lines.extend([
            r"\noindent\begin{minipage}{\textwidth}",
            rf"{{\normalsize\bfseries\navyhefont {g['title']}}}\par\vspace{{0.10cm}}",
            r"\begin{center}",
            r"\small",
            r"\renewcommand{\arraystretch}{1.12}",
            # Under XeTeX babel RTL tabular: Col1=LEFT (הרצאה/פרק), Col2=MIDDLE (משמעות, flush-right R), Col3=RIGHT (סימון)
            r"\begin{tabular}{@{} C{1.3cm} R{10.5cm} C{4.1cm} @{}}",
            r"\toprule",
            rf"\textbf{{{ref_col_header}}} & \textbf{{{meaning_col_header}}} & \textbf{{סימון}} \\",
            r"\midrule",
        ])
        for entry in g["rows"]:
            sid = entry["source_id"]
            src = by_id[sid]
            if ref_mode == "chapter":
                lecs = {str(src["chapter"])} | {str(by_id[mid]["chapter"]) for mid in entry.get("merged_ids", [])}
            else:
                lecs = {str(src["lecture"])} | {str(by_id[mid]["lecture"]) for mid in entry.get("merged_ids", [])}
            lec_str = r"\textenglish{" + ", ".join(sort_lecture_tokens(lecs)) + "}"
            meaning = src["meaning"]
            for old, new in repls.get(sid, []):
                meaning = meaning.replace(old, new)
            symbol = src["symbol"]
            lines.append(f"{lec_str} & {meaning} & {symbol} \\\\")
        lines.extend([
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{center}",
            r"\end{minipage}\par",
        ])

    lines.append(r"\clearpage\flushbottom")
    (book_dir / "sections" / "notation_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return True


def normalize_tabular_line(line: str) -> str:
    """Convert flush-left \\raggedleft and bare p{...} in \\begin{tabular}{...} to RTL flush-right."""
    if r"\begin{tabular}" not in line:
        return line
    line = line.replace(r">{\raggedleft\arraybackslash}", r">{\raggedright\arraybackslash}")
    line = re.sub(r"(?<!\})p\{", r">{\\raggedright\\arraybackslash}p{", line)
    return line


def build_chapters(book_dir: Path, manifest: dict):
    chapters_dir = book_dir / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)

    # Load curated index anchors if present
    anchors_by_chap_line = defaultdict(lambda: defaultdict(list))
    anchors_path = book_dir / "data" / "index_anchors.json"
    if manifest.get("include_index", True) and anchors_path.exists():
        anchors = json.loads(anchors_path.read_text(encoding="utf-8"))
        for i, a in enumerate(anchors):
            ch_num = int(a.get("chapter", a.get("lecture")))
            anchors_by_chap_line[ch_num][int(a["line"])].append((int(a["col_end"]), f"IDX{i:04d}"))

    # Pre-scan all chapter bodies to detect cross-chapter duplicate \label{...}
    chap_texts = []
    label_occurrences = defaultdict(list)
    for chap_idx, ch in enumerate(manifest["chapters"], 1):
        tex = (Path(ch["dir"]) / "summary.tex").read_text(encoding="utf-8")
        lines = tex.splitlines()
        body_start = next(i for i, l in enumerate(lines) if l.startswith("\\section{"))
        end_doc = next(i for i, l in enumerate(lines) if l.strip() == "\\end{document}")
        body_str = "\n".join(lines[body_start:end_doc])
        for lbl in set(re.findall(r"\\label\{([^}]*)\}", body_str)):
            label_occurrences[lbl].append(chap_idx)
        chap_texts.append((chap_idx, ch, tex, lines, body_start, end_doc))

    # For any label defined in >1 chapter, disambiguate occurrences from the 2nd chapter onward
    disambig_map = defaultdict(dict)  # chap_idx -> {old_lbl: new_lbl}
    for lbl, chaps in label_occurrences.items():
        if len(chaps) > 1:
            for c_idx in chaps[1:]:
                disambig_map[c_idx][lbl] = f"{lbl}_c{c_idx:02d}"

    # Group configured page_breaks by chapter
    pb_by_chap = defaultdict(list)
    for pb in manifest.get("page_breaks", []):
        pb_by_chap[int(pb["chapter"])].append(pb["before_substring"])

    include_glance = manifest.get("include_glancebox", True)
    include_footer = manifest.get("include_cover_footer", True)
    norm_rtl = manifest.get("normalize_tables_rtl", True)

    for chap_idx, ch, tex, lines, body_start, end_doc in chap_texts:
        ldir = Path(ch["dir"]).resolve()
        rel_fig_root = Path(os.path.relpath(ldir, book_dir)).as_posix()

        m_url = re.search(r"\\newcommand\{\\lectureurl\}\{([^}]*)\}", tex)
        url = m_url.group(1) if m_url else ""
        extras = extract_preamble_extras(tex)
        glance_block = extract_glance_and_footer(tex, include_glance, include_footer)

        body_lines = []
        used_pbs = set()
        for idx in range(body_start, end_doc):
            ln = idx + 1
            line = lines[idx]

            # 1. Insert invisible \index{IDXnnnn} anchors right-to-left on the line
            if ln in anchors_by_chap_line[chap_idx]:
                for col_end, key in sorted(anchors_by_chap_line[chap_idx][ln], key=lambda x: x[0], reverse=True):
                    line = line[:col_end] + rf"\index{{{key}}}" + line[col_end:]

            # 2. Disambiguate colliding labels strictly within this chapter
            for old_lbl, new_lbl in disambig_map.get(chap_idx, {}).items():
                for cmd in ("label", "ref", "eqref", "pageref"):
                    line = line.replace(rf"\{cmd}{{{old_lbl}}}", rf"\{cmd}{{{new_lbl}}}")

            # 3. Normalize RTL table column alignment
            if norm_rtl:
                line = normalize_tabular_line(line)

            # 4. Insert optional non-invasive \clearpage before split boxes
            for sub in pb_by_chap.get(chap_idx, []):
                if sub in line and sub not in used_pbs:
                    body_lines.append(r"\clearpage")
                    used_pbs.add(sub)

            body_lines.append(line)

        chap_parts = [
            f"% ==================== CHAPTER {chap_idx:02d} ({ldir.name}) ====================",
            rf"\renewcommand{{\lectureurl}}{{{url}}}",
            rf"\graphicspath{{{{{rel_fig_root}/}}}}",
            r"\renewcommand{\fslash}[1]{\slashed{#1}}",
        ]
        if extras:
            chap_parts.append(extras)
        chap_parts.append(
            rf"\lecturechapter{{{ch['lecture_label']}}}{{{ch['toc_title']}}}{{{ch['display_title']}}}"
        )
        if glance_block:
            chap_parts.extend(["", glance_block, "", r"\clearpage", r"\pagestyle{fancy}"])
        else:
            chap_parts.extend(["", r"\pagestyle{fancy}"])
        chap_parts.extend(["", "\n".join(body_lines), "", r"\clearpage"])

        out_path = chapters_dir / f"chap{chap_idx:02d}.tex"
        out_path.write_text("\n".join(chap_parts) + "\n", encoding="utf-8")
        idx_cnt = sum(len(v) for v in anchors_by_chap_line[chap_idx].values())
        print(f"Wrote {out_path.name} <- {ldir.name} ({len(body_lines)} body lines, {idx_cnt} index anchors)")

    # Save disambiguation metadata for verify_verbatim
    (book_dir / "data" / "disambiguated_labels.json").write_text(
        json.dumps({str(k): v for k, v in disambig_map.items()}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def build_master(book_dir: Path, manifest: dict, has_notation: bool):
    layout = manifest.get("layout", "twoside")
    cls_opts = "11pt,a4paper,leqno,twoside,openright" if layout == "twoside" else "11pt,a4paper,leqno,oneside,openany"
    tp = manifest.get("titlepage", {})
    course = tp.get("course_title", "קורס")
    subtitle = re.sub(r"\\textenglish\{([^}]*)\}", r"\1", tp.get("subtitle", ""))
    author = tp.get("lecturer", "")
    out_name = manifest["output_name"]

    chap_inputs = "\n".join(
        rf"\input{{chapters/chap{i:02d}.tex}}" for i in range(1, len(manifest["chapters"]) + 1)
    )
    notation_block = r"\input{sections/notation_table.tex}" if has_notation else ""
    index_block = ""
    if manifest.get("include_index", True):
        index_block = (
            "% ==================== BACK MATTER: INDEX ====================\n"
            r"\frontbackchapter{מפתח עניינים}{מפתח עניינים}" + "\n"
            rf"\IfFileExists{{{out_name}.ind}}{{\input{{{out_name}.ind}}}}{{}}"
        )

    master = rf"""\documentclass[{cls_opts}]{{book}}
\newcommand{{\coursename}}{{{course}}}
\newcommand{{\pdftitletext}}{{{course} — {subtitle}}}
\newcommand{{\pdfauthortext}}{{{author}}}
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

{notation_block}

% ==================== MAIN MATTER (ARABIC NUMERALS) ====================
\cleardoublepage
\pagenumbering{{arabic}}
\setcounter{{page}}{{1}}
\pagestyle{{fancy}}

{chap_inputs}

{index_block}

\end{{document}}
"""
    tex_path = book_dir / f"{out_name}.tex"
    tex_path.write_text(master, encoding="utf-8")
    print(f"Wrote {tex_path}")


def main():
    ap = argparse.ArgumentParser(description="Assemble combined Hebrew course book TeX files from book_manifest.json.")
    ap.add_argument("book_dir", help="Path to the combined book directory containing book_manifest.json.")
    ap.add_argument("--keep-preamble", action="store_true", help="Do not overwrite existing book_preamble.tex.")
    args = ap.parse_args()

    book_dir = Path(args.book_dir).resolve()
    manifest = json.loads((book_dir / "book_manifest.json").read_text(encoding="utf-8"))
    (book_dir / "sections").mkdir(parents=True, exist_ok=True)
    (book_dir / "chapters").mkdir(parents=True, exist_ok=True)
    (book_dir / "data").mkdir(parents=True, exist_ok=True)

    preamble_dst = book_dir / "book_preamble.tex"
    if not args.keep_preamble or not preamble_dst.exists():
        shutil.copy2(TEMPLATE_PREAMBLE, preamble_dst)
        print(f"Copied template preamble -> {preamble_dst}")

    build_titlepage(book_dir, manifest)
    has_notation = build_notation_table(book_dir, manifest)
    build_chapters(book_dir, manifest)
    build_master(book_dir, manifest, has_notation)


if __name__ == "__main__":
    main()
