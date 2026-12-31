#!/usr/bin/env python3
"""Validate merged notation data and resolve LaTeX-safe plain-text index anchors.

Inputs (inside <book_dir>/):
  - book_manifest.json
  - data/notation_rows.json      (produced by inspect_course.py)
  - data/notation_merged.json    (optional; curated topic-grouped merge)
  - data/index_spec.json         (optional; curated index entry list)

Outputs:
  - data/index_anchors.json      (resolved safe (chapter, line, col_end) anchor points)
  - data/index_xrefs.json        (validated 'see' and 'see_also' cross-references)

Schema of data/index_spec.json (list of objects; three entry kinds):
  1. Anchored entry:
     {
       "chapter": 1,                // 1-based chapter index in book_manifest.json
       "head_he": "דיספרסיה",        // canonical Hebrew concept-root headword
       "head_en": "Dispersion",     // optional English term (or "")
       "sub_he": "יחס דיספרסיה",     // optional Hebrew sub-entry (or "")
       "sub_en": "Dispersion relation", // optional English sub-entry term (or "")
       "pattern": "יחס דיספרסיה",    // regex matched in safe plain-text mode
       "min_line": 117,             // 1-based inclusive search start line in summary.tex
       "max_line": 152              // 1-based inclusive search end line in summary.tex
     }
  2. Pure cross-reference ('ראה') entry (no chapter/pattern needed):
     {
       "head_he": "יחס דיספרסיה",
       "head_en": "Dispersion relation",
       "see": "דיספרסיה"            // string or list of target head_he strings
     }
  3. Supplemental cross-reference ('ראה גם') entry attached to an anchored headword:
     {
       "head_he": "אוסצילטור",
       "see_also": "סימפלקטיות"      // string or list of target head_he strings
     }
"""
import argparse
import json
import re
import sys
from pathlib import Path

UNSAFE_ENVS = {
    "equation", "equation*", "align", "align*", "gather", "gather*",
    "multline", "multline*", "eqnarray", "eqnarray*", "flalign", "flalign*",
    "figure", "figure*", "table", "table*", "tabular", "tabular*", "longtable",
    "xtabular", "supertabular", "tikzpicture", "pgfpicture",
}


def compute_safe_mask(lines: list[str]) -> list[list[bool]]:
    """Mark every character position in every line as True iff in safe plain-text mode."""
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
        if re.match(
            r"\\(section|subsection|subsubsection|chapter|caption|label|"
            r"begin\{(defbox|rulebox|aibox|glancebox)\}|end\{(defbox|rulebox|aibox|glancebox)\})",
            stripped,
        ):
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

            if line[i : i + 2] == "\\[":
                in_display_bracket = True
                mask[i] = mask[i + 1] = False
                i += 2
                continue
            if line[i : i + 2] == "\\]":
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
                m = re.match(
                    r"\\(label|ref|eqref|pageref|href|url|timestamp|timestampfor|caption|includegraphics)\b",
                    line[i:comment_pos],
                )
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


def validate_notation(book_dir: Path) -> bool:
    rows_path = book_dir / "data" / "notation_rows.json"
    merged_path = book_dir / "data" / "notation_merged.json"
    if not merged_path.exists():
        print("  [notation] data/notation_merged.json not present (skipping merge validation).")
        return True
    rows = json.loads(rows_path.read_text(encoding="utf-8"))
    merged = json.loads(merged_path.read_text(encoding="utf-8"))
    all_ids = {r["id"] for r in rows}
    seen = []
    oversized = []
    for g in merged.get("groups", []):
        g_rows = g.get("rows", [])
        if len(g_rows) > 15:
            oversized.append((g.get("title", ""), len(g_rows)))
        for r in g_rows:
            seen.append(r["source_id"])
            seen.extend(r.get("merged_ids", []))
    missing = sorted(all_ids - set(seen))
    extra = sorted(set(seen) - all_ids)
    dupes = sorted({x for x in seen if seen.count(x) > 1})
    ok = not (missing or extra or dupes)
    total_out = sum(len(g.get("rows", [])) for g in merged.get("groups", []))
    print(f"  [notation] {len(all_ids)} original rows -> {total_out} rows across {len(merged.get('groups', []))} groups.")
    if missing:
        print(f"  [ERROR] Missing notation row IDs: {missing}")
    if extra:
        print(f"  [ERROR] Unknown notation row IDs: {extra}")
    if dupes:
        print(f"  [ERROR] Duplicate notation row IDs: {dupes}")
    if oversized:
        print(f"  [WARN] Groups with >15 rows may overflow a single page (split recommended): {oversized}")
    return ok


def _norm_targets(val) -> list[str]:
    if not val:
        return []
    if isinstance(val, str):
        return [val.strip()] if val.strip() else []
    return [str(v).strip() for v in val if str(v).strip()]


def resolve_index(book_dir: Path) -> bool:
    manifest = json.loads((book_dir / "book_manifest.json").read_text(encoding="utf-8"))
    spec_path = book_dir / "data" / "index_spec.json"
    if not spec_path.exists():
        print("  [index] data/index_spec.json not present (skipping anchor resolution).")
        return True

    specs = json.loads(spec_path.read_text(encoding="utf-8"))
    cache = {}
    for idx, ch in enumerate(manifest["chapters"], 1):
        lines = (Path(ch["dir"]) / "summary.tex").read_text(encoding="utf-8").splitlines()
        body_start = next((i for i, l in enumerate(lines) if l.startswith("\\section{")), 0) + 1
        cache[idx] = (lines, compute_safe_mask(lines), body_start)

    anchors = []
    xrefs = []
    misses = []
    anchored_spec_count = 0
    for i, item in enumerate(specs):
        head_he = item["head_he"].strip()
        head_en = item.get("head_en", "").strip()
        see_targets = _norm_targets(item.get("see"))
        seealso_targets = _norm_targets(item.get("see_also"))

        # Pure cross-reference ('see' or 'see_also') without a text anchor
        if (see_targets or seealso_targets) and "chapter" not in item:
            xrefs.append({
                "head_he": head_he,
                "head_en": head_en,
                "see": see_targets,
                "see_also": seealso_targets,
            })
            continue

        # Anchored entry (optionally carrying see_also as well)
        if seealso_targets:
            xrefs.append({
                "head_he": head_he,
                "head_en": head_en,
                "see": [],
                "see_also": seealso_targets,
            })

        anchored_spec_count += 1
        ch_idx = int(item["chapter"])
        sub_he = item.get("sub_he", "").strip()
        sub_en = item.get("sub_en", "").strip()
        pat = item["pattern"]
        lines, masks, body_start = cache[ch_idx]
        lo = max(body_start, int(item.get("min_line", body_start)))
        hi = min(len(lines), int(item.get("max_line", len(lines))))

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
            misses.append((i, ch_idx, head_he, sub_he, pat, lo, hi))
        else:
            ln, s, e, matched = found
            anchors.append({
                "chapter": ch_idx,
                "head_he": head_he,
                "head_en": head_en,
                "sub_he": sub_he,
                "sub_en": sub_en,
                "line": ln,
                "col_end": e,
                "matched": matched,
            })

    heads = {a["head_he"] for a in anchors}
    xref_errors = []
    for xr in xrefs:
        h = xr["head_he"]
        if xr["see"] and h in heads:
            xref_errors.append(f"Pure 'see' headword '{h}' also has anchored page entries (use 'see_also' or consolidate).")
        if xr["see_also"] and h not in heads:
            xref_errors.append(f"'see_also' headword '{h}' has no anchored entries.")
        for t in xr["see"] + xr["see_also"]:
            if t == h:
                xref_errors.append(f"Self-referencing cross-reference on '{h}'.")
            elif t not in heads:
                xref_errors.append(f"Broken cross-reference '{h}' -> '{t}' (target not found among anchored headwords).")

    out_path = book_dir / "data" / "index_anchors.json"
    out_path.write_text(json.dumps(anchors, ensure_ascii=False, indent=1), encoding="utf-8")
    xrefs_path = book_dir / "data" / "index_xrefs.json"
    xrefs_path.write_text(json.dumps(xrefs, ensure_ascii=False, indent=1), encoding="utf-8")

    see_cnt = sum(1 for x in xrefs if x["see"])
    seealso_cnt = sum(1 for x in xrefs if x["see_also"])
    print(
        f"  [index] Matched {len(anchors)} / {anchored_spec_count} anchored entries across {len(heads)} unique headwords "
        f"+ {see_cnt} 'see' / {seealso_cnt} 'see_also' xrefs -> {out_path}"
    )
    for m in misses:
        print("  [MISS]", m)
    for err in xref_errors:
        print(f"  [ERROR] {err}")
    return len(misses) == 0 and len(xref_errors) == 0


def main():
    ap = argparse.ArgumentParser(description="Validate merged notation data and resolve safe index anchors.")
    ap.add_argument("book_dir", help="Path to the combined book directory containing book_manifest.json.")
    ap.add_argument("--allow-misses", action="store_true", help="Exit 0 even if some index patterns miss.")
    args = ap.parse_args()

    book_dir = Path(args.book_dir).resolve()
    ok_not = validate_notation(book_dir)
    ok_idx = resolve_index(book_dir)
    if not ok_not or (not ok_idx and not args.allow_misses):
        sys.exit(1)


if __name__ == "__main__":
    main()
