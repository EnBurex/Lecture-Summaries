#!/usr/bin/env python3
"""Read-only course inspector & metadata/notation/survey extractor for course-book-combiner.

Scans a set of lecture directories (each containing `summary.tex`), audits labels,
tables, macros, and metadata, and writes:
  - <out>/data/notation_rows.json   (all notation-table rows across lectures)
  - <out>/data/index_survey.txt     (sections, subsections, boxes, bold terms w/ line numbers)
  - <out>/book_manifest.json        (starter manifest if absent or --overwrite-manifest)
"""
import argparse
import glob
import json
import re
from collections import Counter
from pathlib import Path


def natural_sort_key(path: Path):
    parts = re.split(r"(\d+)", path.name)
    return [int(p) if p.isdigit() else p.lower() for p in parts]


def extract_braced_arg(text: str, pos: int):
    """Given index `pos` pointing at `{`, return (content, end_index_exclusive)."""
    if pos >= len(text) or text[pos] != "{":
        return None, pos
    depth = 0
    i = pos
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[pos + 1 : i], i + 1
        i += 1
    return None, pos


def extract_bracket_arg(text: str, pos: int):
    """Given index `pos` pointing at `[`, return (content, end_index_exclusive)."""
    if pos >= len(text) or text[pos] != "[":
        return None, pos
    depth = 0
    i = pos
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return text[pos + 1 : i], i + 1
        i += 1
    return None, pos


def extract_macro(tex: str, name: str) -> str:
    m = re.search(rf"\\(?:re|provide)?newcommand\{{\\{name}\}}\{{", tex)
    if not m:
        return ""
    val, _ = extract_braced_arg(tex, m.end() - 1)
    return (val or "").strip()


def extract_lecture_title_and_meta(tex: str, lecture_label: str):
    """Support BOTH modern \\makelectureheader[meta]{title} and legacy manual cover banner."""
    # 1. Modern \makelectureheader[meta]{title}
    m = re.search(r"\\makelectureheader\b", tex)
    if m:
        pos = m.end()
        while pos < len(tex) and tex[pos].isspace():
            pos += 1
        meta = ""
        if pos < len(tex) and tex[pos] == "[":
            meta, pos = extract_bracket_arg(tex, pos)
            meta = (meta or "").strip()
            while pos < len(tex) and tex[pos].isspace():
                pos += 1
        title, _ = extract_braced_arg(tex, pos)
        title = (title or "").strip()
        return title, meta, "makelectureheader"

    # 2. Legacy manual header: {\LARGE\bfseries ... }\...
    m = re.search(r"\{\\LARGE\\bfseries(?:\s*\\color\{[^}]+\})?\s*(.*?)\}\\\\\[", tex, re.S)
    title = ""
    if m:
        raw = m.group(1).strip()
        title = re.sub(r"^הרצא(?:ה|ות)\s+(?:\\textenglish\{)?[\d\-\u2013]+(?:\})?\s*:\s*", "", raw).strip()
    meta_m = re.search(r"\{\\normalsize(?:\\color\{slate\})?\s*(.*?)\}\\\\\[", tex, re.S)
    meta = meta_m.group(1).strip() if meta_m else ""
    return title, meta, "legacy"


def clean_short_lecture_num(lecture_label: str, fallback_idx: int) -> str:
    """Turn e.g. 'הרצאה \\textenglish{1}' -> '1', 'הרצאות \\textenglish{5--6}' -> '5--6'."""
    s = re.sub(r"\\textenglish\{([^}]*)\}", r"\1", lecture_label)
    m = re.search(r"(\d+(?:\s*(?:--|-|–)\s*\d+)?)", s)
    if m:
        return re.sub(r"\s*[-–]+\s*", "--", m.group(1).strip())
    return str(fallback_idx)


def split_top_level_amp(row: str):
    depth = 0
    pos = -1
    i = 0
    while i < len(row):
        c = row[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c == "&" and depth == 0:
            pos = i
        i += 1
    if pos < 0:
        raise ValueError(f"No top-level '&' in notation row: {row[:100]}")
    return row[:pos].strip(), row[pos + 1 :].strip()


def extract_notation_rows(tex: str, chap_idx: int, lec_short: str, dir_name: str):
    m = re.search(r"\\section\*\{[^}]*סימונים[^}]*\}", tex)
    if not m:
        return []
    tab_start = tex.find("\\begin{tabular}", m.end())
    if tab_start < 0:
        return []
    spec_line = tex[tab_start : tex.find("\n", tab_start)]
    math_col = ">{$}c<{$}" in spec_line
    mid = tex.find("\\midrule", tab_start)
    bot = tex.find("\\bottomrule", mid)
    if mid < 0 or bot < 0:
        return []
    body = tex[mid + len("\\midrule") : bot]
    raw_rows = [r.strip() for r in re.split(r"\\\\\s*\n", body) if r.strip()]
    out = []
    for k, r in enumerate(raw_rows, 1):
        r = re.sub(r"\\\\\s*$", "", r).strip()
        if not r or r.startswith("%"):
            continue
        meaning, symbol = split_top_level_amp(r)
        if math_col and not (symbol.startswith("$") and symbol.endswith("$")):
            symbol = f"${symbol}$"
        out.append({
            "id": f"C{chap_idx:02d}R{k:02d}",
            "chapter": chap_idx,
            "lecture": lec_short,
            "lecture_dir": dir_name,
            "meaning": meaning,
            "symbol": symbol,
        })
    return out


def build_index_survey(lines: list[str], chap_idx: int, dir_name: str) -> str:
    body_start = next((i for i, l in enumerate(lines) if l.startswith("\\section{")), 0)
    out = [f"=== CHAPTER {chap_idx:02d}: {dir_name} (body starts line {body_start + 1}) ==="]
    bolds = []
    seen_bolds = set()
    for idx in range(body_start, len(lines)):
        line = lines[idx]
        ln = idx + 1
        if line.startswith("\\section{") or line.startswith("\\subsection"):
            clean = re.sub(r"\\(?:timestamp(?:for)?|ts[a-z]+)\{[^}]*\}(?:\{[^}]*\})*", "", line)
            out.append(f"  L{ln:4d} {clean[:130]}")
        elif re.search(r"\\begin\{(defbox|rulebox|aibox)\}", line):
            out.append(f"  L{ln:4d} BOX: {line.strip()[:120]}")
        for bm in re.finditer(r"\\textbf\{([^{}]{3,55})\}", line):
            t = bm.group(1).strip()
            if t not in seen_bolds and not t.startswith(("שלב", "דוגמה")):
                seen_bolds.add(t)
                bolds.append(f"{ln}:{t}")
    if bolds:
        out.append("  BOLD: " + " | ".join(bolds[:50]))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Inspect lecture directories for combined course book creation.")
    ap.add_argument("--lectures", nargs="*", default=[], help="Explicit lecture directories (in desired order).")
    ap.add_argument("--glob", dest="glob_pat", default="", help="Glob pattern matching lecture directories.")
    ap.add_argument("--out", required=True, help="Output directory for the combined book (created if missing).")
    ap.add_argument("--output-name", default="course_full", help="Base filename for the combined .tex/.pdf.")
    ap.add_argument("--overwrite-manifest", action="store_true", help="Overwrite existing book_manifest.json.")
    args = ap.parse_args()

    dirs = [Path(d).resolve() for d in args.lectures]
    if args.glob_pat:
        matched = [Path(p).resolve() for p in glob.glob(args.glob_pat) if Path(p).is_dir()]
        matched.sort(key=natural_sort_key)
        for p in matched:
            if p not in dirs:
                dirs.append(p)

    lec_dirs = [d for d in dirs if (d / "summary.tex").is_file()]
    if not lec_dirs:
        raise SystemExit("No lecture directories with summary.tex found.")

    out_dir = Path(args.out).resolve()
    data_dir = out_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    all_notation = []
    survey_blocks = []
    label_counter = Counter()
    labels_per_chap = []
    chapters_meta = []
    courses_seen = []
    authors_seen = []
    dates_seen = []
    institutions_seen = []

    for chap_idx, ldir in enumerate(lec_dirs, 1):
        tex = (ldir / "summary.tex").read_text(encoding="utf-8")
        lines = tex.splitlines()

        coursename = extract_macro(tex, "coursename")
        leclabel = extract_macro(tex, "lecturelabel") or rf"הרצאה~\textenglish{{{chap_idx}}}"
        url = extract_macro(tex, "lectureurl")
        author = extract_macro(tex, "pdfauthortext")
        display_title, meta_line, hdr_style = extract_lecture_title_and_meta(tex, leclabel)
        toc_title = re.sub(r"\\\\(?:\[[^\]]*\])?\s*", " ", display_title)
        toc_title = re.sub(r"\s+", " ", toc_title).strip()
        lec_short = clean_short_lecture_num(leclabel, chap_idx)

        if coursename and coursename not in courses_seen:
            courses_seen.append(coursename)
        if author and author not in authors_seen:
            authors_seen.append(author)
        for dm in re.findall(r"\b\d{1,2}\.\d{1,2}\.\d{4}\b", meta_line):
            dates_seen.append(dm)
        if "בר-אילן" in meta_line and "אוניברסיטת בר-אילן" not in institutions_seen:
            institutions_seen.append("אוניברסיטת בר-אילן")

        rows = extract_notation_rows(tex, chap_idx, lec_short, ldir.name)
        all_notation.extend(rows)
        survey_blocks.append(build_index_survey(lines, chap_idx, ldir.name))

        # Labels in body
        body_start = next((i for i, l in enumerate(lines) if l.startswith("\\section{")), 0)
        body_text = "\n".join(lines[body_start:])
        chap_labels = re.findall(r"\\label\{([^}]*)\}", body_text)
        label_counter.update(chap_labels)
        labels_per_chap.append((chap_idx, ldir.name, chap_labels))

        # Tables in body
        tab_specs = [l.strip() for l in lines[body_start:] if "\\begin{tabular" in l]
        rtl_fix_needed = sum(1 for s in tab_specs if "\\raggedleft" in s or re.search(r"(?<!\})p\{", s))

        try:
            rel_path = str(ldir.relative_to(out_dir.parent))
        except ValueError:
            rel_path = str(ldir)

        chapters_meta.append({
            "chapter": chap_idx,
            "dir": str(ldir),
            "rel_hint": rel_path,
            "lecture_label": leclabel,
            "lecture_short": lec_short,
            "toc_title": toc_title,
            "display_title": display_title,
            "header_style": hdr_style,
            "lecture_url": url,
            "notation_rows": len(rows),
            "body_tables": len(tab_specs),
            "tables_needing_rtl_fix": rtl_fix_needed,
        })

    dup_labels = sorted(lbl for lbl, cnt in label_counter.items() if cnt > 1)

    (data_dir / "notation_rows.json").write_text(
        json.dumps(all_notation, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (data_dir / "index_survey.txt").write_text(
        "\n\n".join(survey_blocks) + "\n", encoding="utf-8"
    )

    manifest_path = out_dir / "book_manifest.json"
    if args.overwrite_manifest or not manifest_path.exists():
        first_short = chapters_meta[0]["lecture_short"].split("--")[0]
        last_short = chapters_meta[-1]["lecture_short"].split("--")[-1]
        subtitle = rf"סיכומי הרצאות \textenglish{{{first_short}--{last_short}}}"
        manifest = {
            "output_name": args.output_name,
            "layout": "twoside",
            "titlepage": {
                "institution": institutions_seen[0] if institutions_seen else "",
                "course_title": courses_seen[0] if courses_seen else "שם הקורס",
                "subtitle": subtitle,
                "lecturer": authors_seen[0] if authors_seen else "",
                "term": f"{dates_seen[0]} -- {dates_seen[-1]}" if len(dates_seen) >= 2 else (dates_seen[0] if dates_seen else ""),
            },
            "include_glancebox": True,
            "include_cover_footer": True,
            "include_notation_table": bool(all_notation),
            "include_index": True,
            "normalize_tables_rtl": True,
            "chapters": [
                {
                    "dir": c["dir"],
                    "lecture_label": c["lecture_label"],
                    "lecture_short": c["lecture_short"],
                    "toc_title": c["toc_title"],
                    "display_title": c["display_title"],
                }
                for c in chapters_meta
            ],
            "notation_meaning_replacements": {},
            "page_breaks": [],
        }
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Inspected {len(lec_dirs)} lectures -> {out_dir}")
    print(f"  Course: {', '.join(courses_seen) or '(unknown)'}")
    print(f"  Lecturer: {', '.join(authors_seen) or '(unknown)'}")
    print(f"  Dates detected: {dates_seen[0]} .. {dates_seen[-1]}" if dates_seen else "  Dates detected: none")
    print(f"  Notation rows extracted: {len(all_notation)} -> {data_dir / 'notation_rows.json'}")
    print(f"  Index survey written: {data_dir / 'index_survey.txt'}")
    print(f"  Duplicate labels across lectures ({len(dup_labels)}): {dup_labels}")
    for c in chapters_meta:
        print(
            f"  Ch {c['chapter']:02d} [{c['lecture_short']:>5s}] ({c['header_style']:17s}) "
            f"not={c['notation_rows']:2d} tabs={c['body_tables']:2d} (rtl_fix={c['tables_needing_rtl_fix']}) | {c['toc_title'][:65]}"
        )


if __name__ == "__main__":
    main()
