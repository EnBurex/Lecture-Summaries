#!/usr/bin/env python3
"""Compile XeLaTeX-emitted `qft_full.idx` into a sorted Hebrew two-column `qft_full.ind`.

`qft_full.idx` contains lines of the form:
    \\indexentry{IDX0042}{17}
We look up each IDX key in `data/index_anchors.json`, group by (head_he, head_en)
and optional (sub_he, sub_en), sort strictly in Hebrew alphabetical order (א-ת),
merge consecutive pages into ranges, and output `qft_full.ind`.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

HEBREW_LETTERS = "אבגדהוזחטיכלמנסעפצקרשת"
FINAL_TO_BASE = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}


def normalize_sort_key(text: str) -> str:
    """Strip LaTeX commands, math markup, and punctuation for Hebrew א-ת sorting."""
    s = text
    s = re.sub(r"\\textenglish\{([^}]*)\}", r"\1", s)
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
    """Deduplicate, sort, and compress consecutive page numbers into LTR clickable links."""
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
            parts.append(rf"\hyperlink{{page.{a}}}{{\textenglish{{{a}}}}}--\hyperlink{{page.{b}}}{{\textenglish{{{b}}}}}")
    return r"\textenglish{" + ", ".join(parts) + "}"


def format_label(he: str, en: str) -> str:
    if not en:
        return he
    # Keep parentheses inside \textenglish{(...)} so wrapped LTR phrases never flip closing ')'
    m = re.match(r"^(.*?)\s*\(\\textenglish\{([A-Za-z0-9\-]+)\}\)$", he.strip())
    if m:
        base, acr = m.group(1), m.group(2)
        if acr.lower() in en.lower():
            return rf"{base} \textenglish{{({en})}}"
        return rf"{base} \textenglish{{({en}, {acr})}}"
    return rf"{he} \textenglish{{({en})}}"


def main():
    anchors = json.loads((DATA / "index_anchors.json").read_text(encoding="utf-8"))
    by_key = {f"IDX{i:04d}": a for i, a in enumerate(anchors)}

    idx_path = ROOT / "qft_full.idx"
    if not idx_path.exists():
        raise SystemExit(f"Missing {idx_path}; run xelatex first.")

    # Map head_he -> {"en": ..., "pages": [...], "subs": {sub_he: {"en": ..., "pages": [...]}}}
    tree = {}
    matched_entries = 0
    for line in idx_path.read_text(encoding="utf-8").splitlines():
        m = re.match(
            r"\\indexentry\{(IDX\d+)(?:\|[^}]*)?\}\{(?:\\babelsublr\s*\{)?(\d+)\}?\}",
            line.strip(),
        )
        if not m:
            continue
        key, page_s = m.group(1), m.group(2)
        if key not in by_key:
            continue
        page = int(page_s)
        a = by_key[key]
        head_he = a["head_he"]
        head_en = a["head_en"]
        sub_he = a["sub_he"]
        sub_en = a["sub_en"]
        node = tree.setdefault(head_he, {"en": head_en, "pages": [], "subs": {}})
        if head_en and not node["en"]:
            node["en"] = head_en
        if sub_he:
            sub = node["subs"].setdefault(sub_he, {"en": sub_en, "pages": []})
            if sub_en and not sub["en"]:
                sub["en"] = sub_en
            sub["pages"].append(page)
        else:
            node["pages"].append(page)
        matched_entries += 1

    # Group heads by first Hebrew letter
    groups = defaultdict(list)
    for head_he, node in tree.items():
        letter = first_hebrew_letter(head_he)
        groups[letter].append((normalize_sort_key(head_he), head_he, node))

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
        entries = sorted(groups[letter], key=lambda x: x[0])
        for _, head_he, node in entries:
            label = format_label(head_he, node["en"])
            pg_str = format_pages(node["pages"])
            if pg_str:
                out_lines.append(rf"\idxitem{{{label}}}{{{pg_str}}}")
            else:
                out_lines.append(rf"\idxitem{{{label}}}{{}}")
            if node["subs"]:
                subs_sorted = sorted(
                    node["subs"].items(), key=lambda kv: normalize_sort_key(kv[0])
                )
                for sub_he, sub_node in subs_sorted:
                    s_label = format_label(sub_he, sub_node["en"])
                    s_pg = format_pages(sub_node["pages"])
                    out_lines.append(rf"\idxsubitem{{{s_label}}}{{{s_pg}}}")

    out_lines.append(r"\end{multicols}")
    out_lines.append("}")

    ind_path = ROOT / "qft_full.ind"
    ind_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(
        f"Compiled index: {matched_entries} raw entries -> "
        f"{len(tree)} headwords across {len(ordered_letters)} Hebrew letters -> {ind_path}"
    )


if __name__ == "__main__":
    main()
