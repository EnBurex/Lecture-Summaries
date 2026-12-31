#!/usr/bin/env python3
"""Compile XeLaTeX-emitted `<name>.idx` into a sorted Hebrew two-column RTL `<name>.ind`.

Reads:
  - <book_dir>/<output_name>.idx   (containing \\indexentry{IDX0042|hyperpage}{\\babelsublr {17}})
  - <book_dir>/data/index_anchors.json

Writes:
  - <book_dir>/<output_name>.ind   (sorted Hebrew א-ת, \\RLmulticolcolumns, \\raggedright,
                                    directional \\textenglish{(...)} parentheses, black clickable links)
"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

HEBREW_LETTERS = "אבגדהוזחטיכלמנסעפצקרשת"
FINAL_TO_BASE = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}


def normalize_sort_key(text: str) -> str:
    """Strip LaTeX commands, math markup, and punctuation for Hebrew א-ת sorting."""
    s = text
    s = re.sub(r"\\textenglish\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\texthebrew\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\operatorname\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\[a-zA-Z]+", " ", s)
    s = re.sub(r"[$^{}()\[\],.\-:;'\"`~]", " ", s)
    out = []
    for ch in s:
        ch2 = FINAL_TO_BASE.get(ch, ch)
        if "\u05d0" <= ch2 <= "\u05ea" or ch2.isalnum() or ch2 == " ":
            out.append(ch2.lower())
    return re.sub(r"\s+", " ", "".join(out)).strip()


def first_hebrew_letter(text: str) -> str:
    sk = normalize_sort_key(text)
    for ch in sk:
        if ch in HEBREW_LETTERS:
            return ch
    return "#"


def format_pages(pages: list[int]) -> str:
    """Deduplicate, sort, and compress consecutive pages into LTR clickable black links."""
    uniq = sorted(set(pages))
    if not uniq:
        return ""
    ranges = []
    start = prev = uniq[0]
    for p in uniq[1:]:
        if p == prev + 1:
            prev = p
        else:
            ranges.append((start, prev))
            start = prev = p
    ranges.append((start, prev))

    parts = []
    for a, b in ranges:
        if a == b:
            parts.append(rf"\idxpage{{{a}}}")
        elif b == a + 1:
            parts.append(rf"\idxpage{{{a}}}, \idxpage{{{b}}}")
        else:
            parts.append(
                rf"\hyperlink{{page.{a}}}{{\textenglish{{{a}}}}}--\hyperlink{{page.{b}}}{{\textenglish{{{b}}}}}"
            )
    return r"\textenglish{" + ", ".join(parts) + "}"


def format_label(he: str, en: str) -> str:
    if not en:
        return he
    # Keep parentheses INSIDE \textenglish{(...)} so wrapped LTR phrases never flip closing ')'
    m = re.match(r"^(.*?)\s*\(\\textenglish\{([A-Za-z0-9\-]+)\}\)$", he.strip())
    if m:
        base, acr = m.group(1), m.group(2)
        if acr.lower() in en.lower():
            return rf"{base} \textenglish{{({en})}}"
        return rf"{base} \textenglish{{({en}, {acr})}}"
    return rf"{he} \textenglish{{({en})}}"


def compile_index(book_dir: Path, output_name: str) -> Path:
    anchors_path = book_dir / "data" / "index_anchors.json"
    xrefs_path = book_dir / "data" / "index_xrefs.json"
    idx_path = book_dir / f"{output_name}.idx"
    ind_path = book_dir / f"{output_name}.ind"

    if not anchors_path.exists():
        raise SystemExit(f"Missing {anchors_path}")
    if not idx_path.exists():
        raise SystemExit(f"Missing {idx_path}; run xelatex first.")

    anchors = json.loads(anchors_path.read_text(encoding="utf-8"))
    by_key = {f"IDX{i:04d}": a for i, a in enumerate(anchors)}

    tree = {}
    matched = 0
    for line in idx_path.read_text(encoding="utf-8").splitlines():
        m = re.match(
            r"\\indexentry\{(IDX\d+)(?:\|[^}]*)?\}\{(?:\\babelsublr\s*\{)?(\d+)\}?\}",
            line.strip(),
        )
        if not m:
            continue
        key, page = m.group(1), int(m.group(2))
        if key not in by_key:
            continue
        a = by_key[key]
        head_he = a["head_he"]
        head_en = a.get("head_en", "")
        sub_he = a.get("sub_he", "")
        sub_en = a.get("sub_en", "")
        node = tree.setdefault(head_he, {"en": head_en, "pages": [], "subs": {}, "see": [], "see_also": []})
        if head_en and not node["en"]:
            node["en"] = head_en
        if sub_he:
            sub = node["subs"].setdefault(sub_he, {"en": sub_en, "pages": []})
            if sub_en and not sub["en"]:
                sub["en"] = sub_en
            sub["pages"].append(page)
        else:
            node["pages"].append(page)
        matched += 1

    xref_see_count = 0
    xref_seealso_count = 0
    if xrefs_path.exists():
        xrefs = json.loads(xrefs_path.read_text(encoding="utf-8"))
        for xr in xrefs:
            head_he = xr["head_he"].strip()
            head_en = xr.get("head_en", "").strip()
            see_targets = xr.get("see", [])
            seealso_targets = xr.get("see_also", [])
            if see_targets:
                node = tree.setdefault(head_he, {"en": head_en, "pages": [], "subs": {}, "see": [], "see_also": []})
                if head_en and not node["en"]:
                    node["en"] = head_en
                for t in see_targets:
                    if t not in node["see"]:
                        node["see"].append(t)
                xref_see_count += 1
            if seealso_targets and head_he in tree:
                node = tree[head_he]
                for t in seealso_targets:
                    if t not in node["see_also"]:
                        node["see_also"].append(t)
                xref_seealso_count += 1

    groups = defaultdict(list)
    for head_he, node in tree.items():
        groups[first_hebrew_letter(head_he)].append((normalize_sort_key(head_he), head_he, node))

    out_lines = [
        "% Auto-generated Hebrew back-of-book index (do not edit manually)",
        r"{\hypersetup{linkcolor=black}",
        r"\small\normalcolor",
        r"\setlength{\parskip}{1.8pt}",
        r"\setlength{\columnsep}{1.6em}",
        r"\RLmulticolcolumns",
        r"\begin{multicols}{2}",
        r"\raggedright",
    ]

    ordered_letters = [ch for ch in HEBREW_LETTERS if ch in groups]
    if "#" in groups:
        ordered_letters.append("#")

    for letter in ordered_letters:
        out_lines.append(rf"\idxletterhead{{{letter}}}")
        for _, head_he, node in sorted(groups[letter], key=lambda x: x[0]):
            label = format_label(head_he, node["en"])
            if node["see"] and not node["pages"] and not node["subs"]:
                targets = "; ".join(node["see"])
                out_lines.append(rf"\idxsee{{{label}}}{{{targets}}}")
                continue
            pg_str = format_pages(node["pages"])
            out_lines.append(rf"\idxitem{{{label}}}{{{pg_str}}}")
            for sub_he, sub_node in sorted(node["subs"].items(), key=lambda kv: normalize_sort_key(kv[0])):
                s_label = format_label(sub_he, sub_node["en"])
                s_pg = format_pages(sub_node["pages"])
                out_lines.append(rf"\idxsubitem{{{s_label}}}{{{s_pg}}}")
            if node["see_also"]:
                targets = "; ".join(node["see_also"])
                out_lines.append(rf"\idxseealso{{{targets}}}")

    out_lines.append(r"\end{multicols}")
    out_lines.append("}")

    ind_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    anchored_heads = sum(1 for n in tree.values() if n["pages"] or n["subs"])
    print(
        f"Compiled index: {matched} raw entries -> {anchored_heads} headwords "
        f"+ {xref_see_count} 'see' + {xref_seealso_count} 'see_also' xrefs "
        f"across {len(ordered_letters)} Hebrew letters -> {ind_path}"
    )
    return ind_path


def main():
    ap = argparse.ArgumentParser(description="Compile Hebrew RTL two-column .ind from XeLaTeX .idx.")
    ap.add_argument("book_dir", help="Combined book directory containing book_manifest.json.")
    ap.add_argument("--name", default="", help="Base filename (defaults to output_name in book_manifest.json).")
    args = ap.parse_args()

    book_dir = Path(args.book_dir).resolve()
    output_name = args.name
    if not output_name:
        manifest = json.loads((book_dir / "book_manifest.json").read_text(encoding="utf-8"))
        output_name = manifest["output_name"]
    compile_index(book_dir, output_name)


if __name__ == "__main__":
    main()
