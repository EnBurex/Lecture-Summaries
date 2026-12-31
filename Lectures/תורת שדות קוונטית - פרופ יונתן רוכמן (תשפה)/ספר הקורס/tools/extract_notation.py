#!/usr/bin/env python3
"""Extract the notation-table rows of every QFT lecture into a JSON file.

Each row keeps its original LaTeX verbatim.  The symbol cell is normalised to
*text mode* (lectures 1-6 used a math-mode column `>{$}c<{$}`, so their symbol
cell is wrapped in `$...$`; lectures 7-12 already contain `$...$`).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # course dir


def split_top_level_amp(row: str):
    """Split a tabular row on the last top-level '&' (outside braces)."""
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
        raise ValueError(f"no & in row: {row[:80]}")
    return row[:pos].strip(), row[pos + 1:].strip()


def extract(n: int):
    tex = (ROOT / f"הרצאה {n:02d}" / "summary.tex").read_text(encoding="utf-8")
    start = tex.index("טבלת סימונים ומוסכמות")
    tab_start = tex.index("\\begin{tabular}", start)
    spec_line = tex[tab_start:tex.index("\n", tab_start)]
    math_col = ">{$}c<{$}" in spec_line
    mid = tex.index("\\midrule", tab_start) + len("\\midrule")
    bot = tex.index("\\bottomrule", mid)
    body = tex[mid:bot]
    rows = [r.strip() for r in re.split(r"\\\\\s*\n", body) if r.strip()]
    out = []
    for r in rows:
        r = re.sub(r"\\\\\s*$", "", r).strip()
        meaning, symbol = split_top_level_amp(r)
        if math_col:
            symbol = f"${symbol}$"
        out.append({"lecture": n, "meaning": meaning, "symbol": symbol})
    return out


def main():
    allrows = []
    for n in range(1, 13):
        rows = extract(n)
        for k, r in enumerate(rows, 1):
            r["id"] = f"L{n:02d}R{k:02d}"
        allrows.extend(rows)
    dst = Path(__file__).resolve().parents[1] / "data" / "notation_rows.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(allrows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(allrows)} rows -> {dst}")


if __name__ == "__main__":
    main()
