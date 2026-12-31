#!/usr/bin/env python3
"""Multi-pass XeLaTeX + Hebrew index compiler, verbatim verifier, and targeted PNG renderer.

Usage:
  python3 compile_combined_book.py <book_dir> [--render-pages key|modified|all|1,3,9-16] [--dpi 120] [--verify-only]
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = SKILL_DIR.parents[2]
TEX_DIR = WORKSPACE_ROOT / "tex"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compile_hebrew_index import compile_index


def build_tex_env() -> dict:
    env = os.environ.copy()
    sep = ";" if os.name == "nt" else ":"
    existing = env.get("TEXINPUTS", "")
    env["TEXINPUTS"] = f"{TEX_DIR.as_posix()}{sep}{existing}"
    return env


def run_xelatex(book_dir: Path, tex_name: str, env: dict, pass_label: str) -> str:
    cmd = ["xelatex", "-interaction=nonstopmode", "-halt-on-error", tex_name]
    res = subprocess.run(cmd, cwd=book_dir, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        print(f"[ERROR] XeLaTeX failed on {pass_label} (exit {res.returncode}). Last 35 lines:")
        print("\n".join(res.stdout.splitlines()[-35:]))
        sys.exit(res.returncode)
    return res.stdout


def audit_log(log_text: str) -> dict:
    undef = re.findall(r"LaTeX Warning: Reference `([^']+)' on page \S+ undefined", log_text)
    mult = re.findall(r"LaTeX Warning: Label `([^']+)' multiply defined", log_text)
    rerun = bool(re.search(r"Label\(s\) may have changed|Rerun to get", log_text))
    m_out = re.search(r"Output written on .+?\((\d+) pages?\)", log_text)
    pages = int(m_out.group(1)) if m_out else 0
    return {"pages": pages, "undefined_refs": sorted(set(undef)), "multiply_defined": sorted(set(mult)), "rerun": rerun}


def verify_verbatim(book_dir: Path, manifest: dict) -> bool:
    """Confirm every chapter's body matches its original summary.tex verbatim modulo non-visible tags."""
    disambig_path = book_dir / "data" / "disambiguated_labels.json"
    disambig = json.loads(disambig_path.read_text(encoding="utf-8")) if disambig_path.exists() else {}
    pb_by_chap = {}
    for pb in manifest.get("page_breaks", []):
        pb_by_chap.setdefault(int(pb["chapter"]), []).append(pb["before_substring"])

    ok = True
    for idx, ch in enumerate(manifest["chapters"], 1):
        orig_lines = (Path(ch["dir"]) / "summary.tex").read_text(encoding="utf-8").splitlines()
        o_start = next(i for i, l in enumerate(orig_lines) if l.startswith("\\section{"))
        o_end = next(i for i, l in enumerate(orig_lines) if l.strip() == "\\end{document}")
        orig_body = "\n".join(orig_lines[o_start:o_end]).strip()

        chap_lines = (book_dir / "chapters" / f"chap{idx:02d}.tex").read_text(encoding="utf-8").splitlines()
        c_start = next(i for i, l in enumerate(chap_lines) if l.startswith("\\section{"))
        c_end = len(chap_lines) - 1  # drop trailing \clearpage
        raw_chap_lines = chap_lines[c_start:c_end]

        # Undo inserted \clearpage lines from manifest["page_breaks"]
        cleaned_lines = []
        pbs = set(pb_by_chap.get(idx, []))
        i = 0
        while i < len(raw_chap_lines):
            if raw_chap_lines[i].strip() == r"\clearpage" and i + 1 < len(raw_chap_lines):
                if any(sub in raw_chap_lines[i + 1] for sub in pbs):
                    i += 1
                    continue
            cleaned_lines.append(raw_chap_lines[i])
            i += 1

        # Compare line-by-line (ignoring only invisible \index{IDXnnnn}, disambiguated labels, and \begin{tabular} RTL alignment)
        chap_text = "\n".join(cleaned_lines).strip()
        chap_text = re.sub(r"\\index\{IDX\d{4}\}", "", chap_text)
        for old_lbl, new_lbl in disambig.get(str(idx), {}).items():
            chap_text = chap_text.replace(new_lbl, old_lbl)

        # Normalize tabular spec lines on both sides for comparison when normalize_tables_rtl is enabled
        def norm_tab(s: str) -> str:
            out = []
            for l in s.splitlines():
                if r"\begin{tabular}" in l:
                    l = l.replace(r">{\raggedleft\arraybackslash}", r">{\raggedright\arraybackslash}")
                    l = re.sub(r"(?<!\})p\{", r">{\\raggedright\\arraybackslash}p{", l)
                out.append(l)
            return "\n".join(out)

        if manifest.get("normalize_tables_rtl", True):
            match = norm_tab(orig_body) == norm_tab(chap_text)
        else:
            match = orig_body == chap_text

        if not match:
            print(f"  [MISMATCH] Chapter {idx:02d} ({Path(ch['dir']).name}) differs from original summary.tex!")
            ok = False
        else:
            print(f"  [OK] Chapter {idx:02d} ({Path(ch['dir']).name}): 100% verbatim ({len(orig_body)} chars)")
    return ok


def compute_page_map(book_dir: Path, out_name: str, log_text: str) -> dict:
    m = re.search(r"chapters/chap01\.tex", log_text)
    offset = len(re.findall(r"\[\d+\]", log_text[: m.start()])) if m else 0
    total = int(re.search(r"Output written on .+?\((\d+) pages?\)", log_text).group(1))

    toc_text = (book_dir / f"{out_name}.toc").read_text(encoding="utf-8") if (book_dir / f"{out_name}.toc").exists() else ""
    aux_text = (book_dir / f"{out_name}.aux").read_text(encoding="utf-8") if (book_dir / f"{out_name}.aux").exists() else ""

    # Table physical pages
    tab_pages = sorted({
        int(m.group(1)) + offset
        for m in re.finditer(r"\\newlabel\{tab:[^}]+\}\{\{[^}]+\}\{(?:\\babelsublr\s*\{)?(\d+)\}?\}", aux_text)
    })

    # Chapter opener physical pages (use greedy title match anchored to trailing {anchor}%)
    chap_pages = []
    idx_start = None
    for line in toc_text.splitlines():
        m_ch = re.match(
            r"\\contentsline \{chapter\}\{(.+)\}\{(?:\\babelsublr\s*\{)?([^}]+)\}?\}\{[^}]*\}%?",
            line.strip(),
        )
        if not m_ch:
            continue
        title, pstr = m_ch.group(1), m_ch.group(2).strip()
        if "מפתח עניינים" in title and pstr.isdigit():
            idx_start = int(pstr) + offset
        elif pstr.isdigit():
            chap_pages.append(int(pstr) + offset)

    index_pages = list(range(idx_start, total + 1)) if idx_start else []
    front_pages = list(range(1, offset + 1))
    return {
        "offset": offset,
        "total": total,
        "front_pages": front_pages,
        "chap_pages": chap_pages,
        "table_pages": tab_pages,
        "index_pages": index_pages,
    }


def parse_page_spec(spec: str, pmap: dict) -> list[int]:
    if not spec:
        return []
    total = pmap["total"]
    if spec == "all":
        return list(range(1, total + 1))
    if spec == "key":
        # Title + TOC start + all front matter (notation) + first 2 chapters + sample body + all index pages
        pages = set(pmap["front_pages"]) | set(pmap["index_pages"])
        for cp in pmap["chap_pages"][:2]:
            pages.update([cp, cp + 1, cp + 2])
        if pmap["chap_pages"]:
            pages.add(pmap["chap_pages"][-1])
        return sorted(p for p in pages if 1 <= p <= total)
    if spec == "modified":
        # Front matter (notation) + all chapter table pages + all index pages
        pages = set(pmap["front_pages"]) | set(pmap["table_pages"]) | set(pmap["index_pages"])
        return sorted(p for p in pages if 1 <= p <= total)
    pages = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            pages.update(range(int(a), int(b) + 1))
        else:
            pages.add(int(part))
    return sorted(p for p in pages if 1 <= p <= total)


def render_pages(book_dir: Path, out_name: str, pages: list[int], dpi: int):
    if not pages:
        return
    prev_dir = book_dir / "preview"
    prev_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = book_dir / f"{out_name}.pdf"
    for p in pages:
        prefix = prev_dir / f"p{p:03d}"
        subprocess.run(
            ["pdftoppm", "-png", "-r", str(dpi), "-singlefile", "-f", str(p), "-l", str(p), str(pdf_path), str(prefix)],
            check=True,
        )
    print(f"Rendered {len(pages)} PNG page(s) -> {prev_dir}")


def main():
    ap = argparse.ArgumentParser(description="Multi-pass XeLaTeX + Hebrew index compiler for combined course book.")
    ap.add_argument("book_dir", help="Combined book directory containing book_manifest.json.")
    ap.add_argument("--render-pages", default="", help="'key', 'modified', 'all', or comma/range list e.g. '1,3,9-16,78-80'.")
    ap.add_argument("--dpi", type=int, default=120, help="PNG render DPI (default: 120).")
    ap.add_argument("--verify-only", action="store_true", help="Only run verbatim integrity check without compiling.")
    args = ap.parse_args()

    book_dir = Path(args.book_dir).resolve()
    manifest = json.loads((book_dir / "book_manifest.json").read_text(encoding="utf-8"))
    out_name = manifest["output_name"]

    print("=== Verbatim Content Verification ===")
    if not verify_verbatim(book_dir, manifest):
        sys.exit(1)
    if args.verify_only:
        return

    env = build_tex_env()
    tex_name = f"{out_name}.tex"
    has_index = manifest.get("include_index", True) and (book_dir / "data" / "index_anchors.json").exists()

    print("=== XeLaTeX Pass 1 ===")
    run_xelatex(book_dir, tex_name, env, "Pass 1")
    if has_index:
        compile_index(book_dir, out_name)

    print("=== XeLaTeX Pass 2 ===")
    run_xelatex(book_dir, tex_name, env, "Pass 2")
    if has_index:
        compile_index(book_dir, out_name)

    print("=== XeLaTeX Pass 3 ===")
    log3 = run_xelatex(book_dir, tex_name, env, "Pass 3")
    audit = audit_log(log3)
    if audit["rerun"]:
        print("=== XeLaTeX Pass 4 (convergence) ===")
        if has_index:
            compile_index(book_dir, out_name)
        log3 = run_xelatex(book_dir, tex_name, env, "Pass 4")
        audit = audit_log(log3)

    pmap = compute_page_map(book_dir, out_name, log3)
    print(f"=== Build Complete: {book_dir / (out_name + '.pdf')} ({audit['pages']} pages) ===")
    print(f"  Front matter physical pages: 1..{pmap['offset']}")
    print(f"  Chapter opener physical pages: {pmap['chap_pages']}")
    print(f"  Labeled chapter table physical pages ({len(pmap['table_pages'])}): {pmap['table_pages']}")
    print(f"  Index physical pages: {pmap['index_pages']}")
    print(f"  Undefined refs: {audit['undefined_refs']} | Multiply-defined labels: {audit['multiply_defined']}")

    if audit["undefined_refs"] or audit["multiply_defined"]:
        sys.exit(1)

    if args.render_pages:
        pages = parse_page_spec(args.render_pages, pmap)
        render_pages(book_dir, out_name, pages, args.dpi)


if __name__ == "__main__":
    main()
