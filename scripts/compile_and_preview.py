#!/usr/bin/env python3
"""Cross-platform compiler & visual QA renderer:
- Runs static source linter (audit_sources) on summary.tex and figures/*.py
- Runs outdated Matplotlib figure scripts in parallel (with scripts/ on PYTHONPATH)
- Compiles XeLaTeX with <workspace>/tex on TEXINPUTS and automatic 3rd pass
- Audits XeLaTeX log (Overfull hbox/vbox, undefined/duplicate labels, missing chars)
- Audits PDF hyperlink annotations per page (runaway links h>20pt & YouTube &t= validity)
- Renders PNG previews via common.render_pdf_pages and reports SHA-256 changed pages."""

from __future__ import annotations

import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import os
import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

SCRIPT_DIR = str(Path(__file__).resolve().parent)
WORKSPACE_DIR = Path(__file__).resolve().parent.parent
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from common import configure_utf8_stdio, render_pdf_pages

RERUN_PATTERNS = [
    re.compile(r"Rerun to get cross-references right"),
    re.compile(r"Rerun to get outlines right"),
    re.compile(r"Label\(s\) may have changed"),
    re.compile(r"Table widths have changed"),
]

YT_URL_RE = re.compile(r"(?:youtube\.com/watch|youtu\.be/)", re.I)
YT_TIME_RE = re.compile(r"[?&]t=\d+s?(?:&|$)")

_HEBREW_CHAR_RE = re.compile(r"[\u0590-\u05FF]")
_UNESCAPED_PERCENT_RE = re.compile(r"(?<!\\)(?:\\\\)*%")
_INLINE_MATH_RE = re.compile(r"(?<!\\)\$(?:\\.|[^$\\])+\$")
_HEB_PREFIX_WORD_RE = re.compile(r"(?:^|[\s(\[{\"'\u2013\u2014])([בלמכשה])-([\u0590-\u05FF]{2,})")
_HEB_PREFIX_FACT_RE = re.compile(r"(?:^|[\s(\[{\"'\u2013\u2014])[בלמכשה]-\s*\$[^$]*!\s*\$")
_FORBIDDEN_COLOR_RE = re.compile(
    r"(?:^|[\s(\[{\"'\u2013\u2014])[והבכלמש]?(נייבי|ארגמן|אוכרה|אפור\s+צפחה)(?=$|[\s.,;:!?)\]}\"'\u2013\u2014-])"
)
_REF_TEXTENG_RE = re.compile(r"\\(?:eq)?ref\{[^}]+\}\\textenglish\{")
_TS_CMD_RE = re.compile(r"\\timestamp\b")
_TSFOR_CMD_RE = re.compile(r"\\timestampfor\b")
_TS_VALID_RE = re.compile(r"^(\d{1,2}):(\d{2})(?::(\d{2}))?$")
_HEADING_CMD_RE = re.compile(r"\\(?:sub){0,2}section\*?\s*(?:\[|\{)")
_TCOLORBOX_BEGIN_RE = re.compile(r"\\begin\{(defbox|rulebox|aibox)\}")
_MPL_GE_LE_RE = re.compile(r"(?<!\\)\\(?:ge|le)(?![A-Za-z])")


def _strip_tex_comment(line: str) -> str:
    m = _UNESCAPED_PERCENT_RE.search(line)
    return line[: m.end() - 1] if m else line


def _extract_braced(text: str, open_idx: int) -> tuple[str, int] | None:
    """Extract balanced {...} content starting at open_idx (pointing to '{')."""
    if open_idx >= len(text) or text[open_idx] != "{":
        return None
    depth = 0
    i = open_idx
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[open_idx + 1 : i], i + 1
        i += 1
    return None


def _strip_macro_braced(text: str, macro_name: str) -> str:
    """Remove all occurrences of \\macro_name{...} (balanced braces) from text."""
    token = f"\\{macro_name}"
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        idx = text.find(token, i)
        if idx == -1:
            out.append(text[i:])
            break
        after = idx + len(token)
        if after < n and text[after].isalpha():
            out.append(text[i:after])
            i = after
            continue
        j = after
        while j < n and text[j].isspace():
            j += 1
        extracted = _extract_braced(text, j) if j < n and text[j] == "{" else None
        if extracted is not None:
            out.append(text[i:idx])
            i = extracted[1]
        else:
            out.append(text[i:after])
            i = after
    return "".join(out)


def _audit_tex_source(tex_path: Path) -> list[str]:
    warnings: list[str] = []
    raw_lines = tex_path.read_text(encoding="utf-8", errors="replace").splitlines()
    clean_lines = [_strip_tex_comment(ln) for ln in raw_lines]

    in_tikz = False
    in_display_math = False
    in_figure = False
    fig_start_ln = 0
    fig_has_english = False
    after_heading_ln: int | None = None

    display_math_envs = ("equation", "equation*", "align", "align*", "gather", "gather*", "multline", "multline*")

    for lineno, line in enumerate(clean_lines, start=1):
        # Track figure environments
        if re.search(r"\\begin\{figure\*?\}", line):
            in_figure = True
            fig_start_ln = lineno
            fig_has_english = "\\begin{english}" in line
        elif in_figure:
            if "\\begin{english}" in line:
                fig_has_english = True
        if in_figure and re.search(r"\\end\{figure\*?\}", line):
            if not fig_has_english:
                warnings.append(
                    f"{tex_path.name}:{fig_start_ln}: figure environment missing \\begin{{english}}...\\end{{english}} wrapper"
                )
            in_figure = False

        # Track tikzpicture environments
        if "\\begin{tikzpicture}" in line:
            in_tikz = True

        # Track display math to avoid false positives on double-prime f''(x)
        if "\\[" in line or any(f"\\begin{{{e}}}" in line for e in display_math_envs):
            in_display_math = True

        # 1. TeX quotes `` / ''
        if "``" in line:
            warnings.append(f'{tex_path.name}:{lineno}: TeX backtick quotes "``" found (use straight double quotes ")')
        if "''" in line and not in_display_math:
            no_math = _INLINE_MATH_RE.sub(" ", line)
            if "''" in no_math:
                warnings.append(f"{tex_path.name}:{lineno}: TeX closing quotes \"''\" found outside math (use straight double quotes \")")

        # 2. \mathbb{1} / \hat{I}
        if re.search(r"\\mathbb\{\s*1\s*\}|\\hat\{\s*I\s*\}", line):
            warnings.append(f"{tex_path.name}:{lineno}: Use \\idop instead of \\mathbb{{1}} / \\hat{{I}}")

        # 3. \not\!
        if "\\not\\!" in line:
            warnings.append(f"{tex_path.name}:{lineno}: Use \\slashed{{...}} instead of \\not\\!")

        # 4. \hat{\vec{...}}
        if re.search(r"\\hat\{\s*\\vec\{", line):
            warnings.append(f"{tex_path.name}:{lineno}: Nested \\hat{{\\vec{{...}}}} triggers amsmath error (use \\hat{{\\mathbf{{...}}}} or \\vec{{\\hat{{...}}}})")

        # 5. \ref / \eqref in tcolorbox titles
        for m_box in re.finditer(r"\\begin\{(defbox|rulebox|aibox|glancebox|tcolorbox)\}", line):
            pos = m_box.end()
            while pos < len(line) and line[pos].isspace():
                pos += 1
            if pos < len(line) and line[pos] == "[":
                # Skip optional [...] (and check if title=... inside options has \ref)
                opt_end = line.find("]", pos + 1)
                if opt_end != -1:
                    opt_txt = line[pos + 1 : opt_end]
                    if "title=" in opt_txt and re.search(r"\\(?:eq)?ref\{", opt_txt):
                        warnings.append(f"{tex_path.name}:{lineno}: \\ref/\\eqref inside {m_box.group(1)} title bar")
                    pos = opt_end + 1
                    while pos < len(line) and line[pos].isspace():
                        pos += 1
            if pos < len(line) and line[pos] == "{":
                ext = _extract_braced(line, pos)
                if ext and re.search(r"\\(?:eq)?ref\{", ext[0]):
                    warnings.append(f"{tex_path.name}:{lineno}: \\ref/\\eqref inside {m_box.group(1)} title bar")

        # 6. \color{ inside \section*
        for m_sec in re.finditer(r"\\section\*", line):
            pos = m_sec.end()
            while pos < len(line) and line[pos].isspace():
                pos += 1
            ext = _extract_braced(line, pos) if pos < len(line) and line[pos] == "{" else None
            if ext and re.search(r"\\(?:text)?color\{", ext[0]):
                warnings.append(f"{tex_path.name}:{lineno}: \\color{{...}} inside \\section* causes XeTeX bidi color leaks")

        # 7. Hyphen after Hebrew prefix before Hebrew word or before factorial
        no_math_line = _INLINE_MATH_RE.sub(" ", line)
        if not in_display_math and _HEB_PREFIX_WORD_RE.search(no_math_line):
            m_pw = _HEB_PREFIX_WORD_RE.search(no_math_line)
            assert m_pw is not None
            warnings.append(
                f"{tex_path.name}:{lineno}: Hyphen after Hebrew prefix before Hebrew word ('{m_pw.group(1)}-{m_pw.group(2)}')"
            )
        if _HEB_PREFIX_FACT_RE.search(line):
            warnings.append(
                f"{tex_path.name}:{lineno}: Hebrew prefix + hyphen directly before math factorial (flips '!' under bidi; write 'בפקטור $n!$')"
            )

        # 8. \textenglish{ immediately after \ref / \eqref
        if _REF_TEXTENG_RE.search(line):
            warnings.append(
                f"{tex_path.name}:{lineno}: \\textenglish{{...}} attached directly after \\ref/\\eqref reverses under bidi"
            )

        # 10. Forbidden Hebrew color shade names
        for m_col in _FORBIDDEN_COLOR_RE.finditer(no_math_line):
            warnings.append(
                f"{tex_path.name}:{lineno}: Esoteric Hebrew color name '{m_col.group(1)}' (use plain כחול/אדום/כתום/אפור)"
            )

        # 11. \timestamp validity (single-arg HH:MM:SS or MM:SS, valid minutes/seconds)
        for m_ts in _TS_CMD_RE.finditer(line):
            pos = m_ts.end()
            while pos < len(line) and line[pos].isspace():
                pos += 1
            ext1 = _extract_braced(line, pos) if pos < len(line) and line[pos] == "{" else None
            if ext1 is None:
                warnings.append(f"{tex_path.name}:{lineno}: Malformed \\timestamp (missing {{HH:MM:SS}} argument)")
                continue
            ts_arg, after1 = ext1
            # Check for legacy 2-argument form \timestamp{HH:MM:SS}{sec}
            nxt = after1
            while nxt < len(line) and line[nxt].isspace():
                nxt += 1
            if nxt < len(line) and line[nxt] == "{":
                ext2 = _extract_braced(line, nxt)
                if ext2 and re.fullmatch(r"\s*\d+\s*", ext2[0]):
                    warnings.append(
                        f"{tex_path.name}:{lineno}: Legacy 2-argument \\timestamp{{{ts_arg}}}{{{ext2[0]}}} (use single-arg \\timestamp{{{ts_arg}}})"
                    )
            m_val = _TS_VALID_RE.match(ts_arg.strip())
            if not m_val:
                warnings.append(f"{tex_path.name}:{lineno}: Invalid \\timestamp format '{ts_arg}' (expected HH:MM:SS)")
            else:
                if m_val.group(3) is not None:
                    mm, ss = int(m_val.group(2)), int(m_val.group(3))
                else:
                    mm, ss = int(m_val.group(1)), int(m_val.group(2))
                if mm >= 60 or ss >= 60:
                    warnings.append(f"{tex_path.name}:{lineno}: Out-of-range minutes/seconds in \\timestamp{{{ts_arg}}}")

        # 11b. \timestampfor{url}{label}{HH:MM:SS} validity (skip macro definitions with #3)
        for m_tsf in _TSFOR_CMD_RE.finditer(line):
            pos = m_tsf.end()
            args: list[str] = []
            for _ in range(3):
                while pos < len(line) and line[pos].isspace():
                    pos += 1
                ext = _extract_braced(line, pos) if pos < len(line) and line[pos] == "{" else None
                if ext is None:
                    break
                args.append(ext[0])
                pos = ext[1]
            if len(args) < 3:
                warnings.append(f"{tex_path.name}:{lineno}: Malformed \\timestampfor (expected 3 braced arguments)")
            elif "#" not in args[2]:
                ts_arg = args[2].strip()
                m_val = _TS_VALID_RE.match(ts_arg)
                if not m_val:
                    warnings.append(f"{tex_path.name}:{lineno}: Invalid \\timestampfor time '{ts_arg}' (expected HH:MM:SS)")
                else:
                    if m_val.group(3) is not None:
                        mm, ss = int(m_val.group(2)), int(m_val.group(3))
                    else:
                        mm, ss = int(m_val.group(1)), int(m_val.group(2))
                    if mm >= 60 or ss >= 60:
                        warnings.append(f"{tex_path.name}:{lineno}: Out-of-range minutes/seconds in \\timestampfor{{...}}{{{ts_arg}}}")

        # 12. Raw Hebrew inside tikzpicture without \texthebrew{...}
        if in_tikz and _HEBREW_CHAR_RE.search(line):
            stripped_heb = _strip_macro_braced(_strip_macro_braced(line, "texthebrew"), "hebmath")
            if _HEBREW_CHAR_RE.search(stripped_heb):
                warnings.append(
                    f"{tex_path.name}:{lineno}: Raw Hebrew inside tikzpicture without \\texthebrew{{...}}"
                )

        # 13. tcolorbox immediately following a \section/\subsection heading without intervening prose
        stripped_line = line.strip()
        if _HEADING_CMD_RE.search(stripped_line):
            after_heading_ln = lineno
        elif after_heading_ln is not None:
            if not stripped_line or re.fullmatch(r"\\label\{[^}]+\}", stripped_line):
                pass
            elif _TCOLORBOX_BEGIN_RE.search(stripped_line):
                m_tb = _TCOLORBOX_BEGIN_RE.search(stripped_line)
                assert m_tb is not None
                warnings.append(
                    f"{tex_path.name}:{lineno}: \\begin{{{m_tb.group(1)}}} immediately follows heading at line {after_heading_ln} without intervening prose (risks XeTeX bidi page-break graphics-state corruption)"
                )
                after_heading_ln = None
            else:
                after_heading_ln = None

        if "\\end{tikzpicture}" in line:
            in_tikz = False
        if "\\]" in line or any(f"\\end{{{e}}}" in line for e in display_math_envs):
            in_display_math = False

    return warnings


def _audit_figure_scripts(figures_dir: Path) -> list[str]:
    warnings: list[str] = []
    if not figures_dir.exists():
        return warnings

    for py_path in sorted(figures_dir.glob("*.py")):
        try:
            source = py_path.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(source, filename=str(py_path))
        except SyntaxError as exc:
            warnings.append(f"{py_path.name}:{exc.lineno or 0}: Python syntax error: {exc.msg}")
            continue

        parent_map: dict[ast.AST, ast.AST] = {}
        doc_nodes: set[ast.AST] = set()
        for node in ast.walk(tree):
            for child in ast.iter_child_nodes(node):
                parent_map[child] = node
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if (
                    node.body
                    and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)
                ):
                    doc_nodes.add(node.body[0].value)

        def _inside_call(node: ast.AST, names: set[str]) -> bool:
            cur = parent_map.get(node)
            while cur is not None:
                if isinstance(cur, ast.Call):
                    fn = cur.func
                    if isinstance(fn, ast.Name) and fn.id in names:
                        return True
                    if isinstance(fn, ast.Attribute) and fn.attr in names:
                        return True
                cur = parent_map.get(cur)
            return False

        for node in ast.walk(tree):
            if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
                continue
            if node in doc_nodes:
                continue
            val = node.value
            lineno = getattr(node, "lineno", 0)
            if "$" in val and _MPL_GE_LE_RE.search(val):
                warnings.append(
                    f"{py_path.name}:{lineno}: Matplotlib mathtext uses \\ge/\\le (use \\geq/\\leq instead)"
                )
            if _HEBREW_CHAR_RE.search(val):
                if not _inside_call(node, {"heb", "print"}):
                    warnings.append(
                        f"{py_path.name}:{lineno}: Hebrew string literal not wrapped in heb(...)"
                    )

    return warnings


def audit_sources(tex_path: Path, figures_dir: Path) -> None:
    """Run non-blocking static linter checks on summary.tex and figures/*.py."""
    warnings = _audit_tex_source(tex_path) + _audit_figure_scripts(figures_dir)
    print("\n--- Static Source Audit ---")
    if warnings:
        print(f"Warnings: {len(warnings)}")
        for w in warnings[:40]:
            print(f"  - {w}")
        if len(warnings) > 40:
            print(f"  ... ({len(warnings) - 40} more)")
    else:
        print("Warnings: 0")
    print("---------------------------\n")


def run_figure_scripts(figures_dir: Path, force: bool = False, workers: int | None = None) -> None:
    if not figures_dir.exists():
        return
    scripts = sorted(figures_dir.glob("*.py"))
    to_run: list[Path] = []
    for script in scripts:
        out_pdf = script.with_suffix(".pdf")
        if not force and out_pdf.exists() and out_pdf.stat().st_mtime >= script.stat().st_mtime:
            print(f"[compile_and_preview] Up-to-date figure (skipping): {script.name}")
            continue
        to_run.append(script)

    if not to_run:
        return

    n_workers = workers if workers is not None else min(4, max(1, os.cpu_count() or 2))
    n_workers = max(1, min(n_workers, len(to_run)))
    print(
        f"[compile_and_preview] Running {len(to_run)} figure script(s) ({n_workers} worker(s))...",
        flush=True,
    )

    fig_env = os.environ.copy()
    existing_pp = fig_env.get("PYTHONPATH", "")
    fig_env["PYTHONPATH"] = f"{SCRIPT_DIR}{os.pathsep}{existing_pp}" if existing_pp else SCRIPT_DIR

    def _run_one(script: Path) -> tuple[Path, int, str, str]:
        res = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(figures_dir),
            env=fig_env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return script, res.returncode, res.stdout, res.stderr

    failed: list[tuple[Path, str, str]] = []
    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        futs = [pool.submit(_run_one, sc) for sc in to_run]
        for fut in as_completed(futs):
            script, rc, out, err = fut.result()
            if rc == 0:
                print(f"  [OK] {script.name}")
            else:
                failed.append((script, out, err))
                print(f"  [FAIL] {script.name}")

    if failed:
        for script, out, err in failed:
            print(f"\n--- Error output for {script.name} ---")
            if out.strip():
                print(out[-1500:])
            if err.strip():
                print(err[-1500:])
        sys.exit(f"Error: {len(failed)} figure script(s) failed.")


def needs_another_pass(log_path: Path) -> bool:
    if not log_path.exists():
        return False
    text = log_path.read_text(encoding="utf-8", errors="replace")
    return any(p.search(text) for p in RERUN_PATTERNS)


def compile_xelatex(tex_path: Path, max_passes: int = 3) -> Path:
    xelatex_bin = shutil.which("xelatex")
    if not xelatex_bin:
        sys.exit("Error: 'xelatex' not found in PATH.")

    work_dir = tex_path.parent
    log_path = tex_path.with_suffix(".log")
    cmd = [xelatex_bin, "-interaction=nonstopmode", "-halt-on-error", tex_path.name]

    tex_env = os.environ.copy()
    tex_dir = str(WORKSPACE_DIR / "tex")
    existing_ti = tex_env.get("TEXINPUTS", "")
    if existing_ti:
        if not existing_ti.endswith(os.pathsep):
            existing_ti += os.pathsep
        tex_env["TEXINPUTS"] = f".{os.pathsep}{tex_dir}{os.pathsep}{existing_ti}"
    else:
        tex_env["TEXINPUTS"] = f".{os.pathsep}{tex_dir}{os.pathsep}"

    for run_idx in range(1, max_passes + 1):
        print(f"[compile_and_preview] XeLaTeX pass {run_idx}/{max_passes}...", flush=True)
        res = subprocess.run(
            cmd,
            cwd=str(work_dir),
            env=tex_env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            print(res.stdout[-3000:])
            print(res.stderr[-1500:])
            sys.exit(f"Error: XeLaTeX compilation failed on pass {run_idx}.")

        if run_idx >= 2 and not needs_another_pass(log_path):
            break

    pdf_path = tex_path.with_suffix(".pdf")
    if not pdf_path.exists():
        sys.exit("Error: Expected PDF was not produced.")
    return pdf_path


def audit_log(log_path: Path) -> None:
    if not log_path.exists():
        return
    text = log_path.read_text(encoding="utf-8", errors="replace")

    overfull_h = []
    for m in re.finditer(
        r"Overfull \\hbox \((\d+\.\d+)pt too wide\).{0,160}?lines? (\d+--\d+|\d+)",
        text,
        re.S,
    ):
        pts = float(m.group(1))
        if pts >= 10.0:
            overfull_h.append((pts, m.group(2)))

    overfull_v = []
    for m in re.finditer(r"Overfull \\vbox \((\d+\.\d+)pt too high\)", text):
        pts = float(m.group(1))
        if pts >= 10.0:
            overfull_v.append(pts)

    undef_refs = sorted(set(re.findall(r"LaTeX Warning: Reference `([^']+)' on page \d+ undefined", text)))
    undef_cites = sorted(set(re.findall(r"LaTeX Warning: Citation `([^']+)' on page \d+ undefined", text)))
    dup_labels = sorted(set(re.findall(r"LaTeX Warning: Label `([^']+)' multiply defined", text)))
    missing_chars = re.findall(r"Missing character:.*", text)

    print("\n--- LaTeX Log Audit ---")
    if overfull_h:
        print(f"Severe Overfull \\hbox (>=10pt): {len(overfull_h)}")
        for pts, lines in overfull_h[:15]:
            print(f"  - {pts:.1f}pt too wide at line(s) {lines}")
    else:
        print("Overfull \\hbox (>=10pt): 0")

    if overfull_v:
        print(f"Severe Overfull \\vbox (>=10pt): {len(overfull_v)} (max {max(overfull_v):.1f}pt)")
    else:
        print("Overfull \\vbox (>=10pt): 0")

    if undef_refs:
        print(f"Undefined references: {undef_refs}")
    if undef_cites:
        print(f"Undefined citations: {undef_cites}")
    if dup_labels:
        print(f"Multiply defined labels: {dup_labels}")
    if missing_chars:
        print(f"Missing characters ({len(missing_chars)}): {missing_chars[:5]}")
    print("-----------------------\n")


def _audit_pdf_links_pypdf(pdf_path: Path) -> tuple[int, Counter[str], list[tuple[int | None, str, float, float]], list[tuple[int | None, str]]] | None:
    """Accurate per-page link annotation audit via pypdf (when installed)."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return None

    reader = PdfReader(str(pdf_path))
    kinds: Counter[str] = Counter()
    oversized: list[tuple[int | None, str, float, float]] = []
    bad_yt: list[tuple[int | None, str]] = []
    total = 0

    for page_num, page in enumerate(reader.pages, start=1):
        annots = page.get("/Annots")
        if not annots:
            continue
        for annot_ref in annots:
            annot = annot_ref.get_object()
            if annot.get("/Subtype") != "/Link":
                continue
            total += 1
            rect = annot.get("/Rect") or [0, 0, 0, 0]
            vals = [float(x) for x in rect]
            w, h = abs(vals[2] - vals[0]), abs(vals[3] - vals[1])

            dest = "?"
            action = annot.get("/A")
            if action is not None:
                action_obj = action.get_object() if hasattr(action, "get_object") else action
                if "/URI" in action_obj:
                    dest = str(action_obj["/URI"])
                elif "/D" in action_obj:
                    dest = str(action_obj["/D"])
            elif "/Dest" in annot:
                dest = str(annot["/Dest"])

            prefix = "URI" if dest.startswith("http") else dest.split(".")[0]
            kinds[prefix] += 1
            if h > 20.0:
                oversized.append((page_num, dest, w, h))
            if YT_URL_RE.search(dest) and not YT_TIME_RE.search(dest):
                bad_yt.append((page_num, dest))

    return total, kinds, oversized, bad_yt


def _audit_pdf_links_raw(pdf_path: Path) -> tuple[int, Counter[str], list[tuple[int | None, str, float, float]], list[tuple[int | None, str]]]:
    """Fallback regex-based PDF annotation audit when pypdf is not installed."""
    data = pdf_path.read_bytes()
    chunks = [data]
    # Decompress every FlateDecode stream (including /ObjStm) using /Length when
    # present and zlib.decompressobj() so streams lacking a newline before
    # 'endstream' or containing stray trailing whitespace are never skipped.
    for m in re.finditer(rb"\bstream(?:\r\n|\n)", data):
        start = m.end()
        header = data[max(0, m.start() - 512) : m.start()]
        lm = None
        for cand in re.finditer(rb"/Length\s+(\d+)(?!\s+\d+\s+R\b)", header):
            lm = cand
        if lm is not None:
            length = int(lm.group(1))
            buf = data[start : start + length]
        else:
            end = data.find(b"endstream", start)
            if end == -1:
                continue
            buf = data[start:end]
        try:
            chunks.append(zlib.decompressobj().decompress(buf))
        except Exception:
            pass
    all_text = b"\n".join(chunks)

    # Flexible pattern tolerating whitespace between tokens and either /A<<...>> or /Dest
    annots = re.findall(
        rb"<<[^>]*?/Subtype\s*/Link\b.*?(?:/A\s*<<[^>]*?>>|/Dest\s*\([^)]*\))[^>]*?>>",
        all_text,
        re.S,
    )

    kinds: Counter[str] = Counter()
    oversized: list[tuple[int | None, str, float, float]] = []
    bad_yt: list[tuple[int | None, str]] = []

    for annot in annots:
        rm = re.search(rb"/Rect\s*\[\s*([^\]]+)\]", annot)
        dm = re.search(rb"/D\s*\(([^)]+)\)|/URI\s*\(([^)]+)\)|/Dest\s*\(([^)]+)\)", annot)
        vals = [float(x) for x in rm.group(1).split()] if rm else [0.0, 0.0, 0.0, 0.0]
        w, h = abs(vals[2] - vals[0]), abs(vals[3] - vals[1])
        dest_bytes = (dm.group(1) or dm.group(2) or dm.group(3)) if dm else None
        dest = dest_bytes.decode(errors="replace") if dest_bytes else "?"
        prefix = "URI" if dest.startswith("http") else dest.split(".")[0]
        kinds[prefix] += 1
        if h > 20.0:
            oversized.append((None, dest, w, h))
        if YT_URL_RE.search(dest) and not YT_TIME_RE.search(dest):
            bad_yt.append((None, dest))

    return len(annots), kinds, oversized, bad_yt


def audit_pdf_links(pdf_path: Path) -> None:
    """Audit PDF hyperlink annotations to detect runaway links (h > 20pt) and malformed YouTube links."""
    if not pdf_path.exists():
        return
    res = _audit_pdf_links_pypdf(pdf_path)
    if res is None:
        res = _audit_pdf_links_raw(pdf_path)
    total, kinds, oversized, bad_yt = res

    print("--- PDF Hyperlink Audit ---")
    print(f"Total Link annotations: {total} | By kind: {dict(kinds)}")
    if oversized:
        print(f"WARNING: Oversized Link annotations (h > 20pt): {len(oversized)}")
        for page_num, dest, w, h in oversized[:10]:
            pg = f"p.{page_num} " if page_num is not None else ""
            print(f"  - {pg}target={dest} (w={w:.1f}pt, h={h:.1f}pt)")
    else:
        print("Oversized Link annotations (h > 20pt): 0")

    if bad_yt:
        print(f"WARNING: YouTube links missing &t=<sec>s parameter: {len(bad_yt)}")
        for page_num, dest in bad_yt[:5]:
            pg = f"p.{page_num} " if page_num is not None else ""
            print(f"  - {pg}{dest}")
    print("---------------------------\n")


def _preview_page_num(path: Path) -> int | None:
    m = re.match(r"^page-(\d+)\.png$", path.name)
    return int(m.group(1)) if m else None


def render_previews(pdf_path: Path, preview_dir: Path, dpi: int) -> list[Path]:
    old_hashes: dict[int, str] = {}
    if preview_dir.exists():
        for old in preview_dir.glob("page-*.png"):
            pnum = _preview_page_num(old)
            if pnum is not None:
                old_hashes[pnum] = hashlib.sha256(old.read_bytes()).hexdigest()

    pages = render_pdf_pages(pdf_path, preview_dir, dpi=dpi, prefix="page", clean_existing=True)

    new_hashes: dict[int, tuple[Path, str]] = {}
    for p in pages:
        pnum = _preview_page_num(p)
        if pnum is not None:
            new_hashes[pnum] = (p, hashlib.sha256(p.read_bytes()).hexdigest())

    print(f"[compile_and_preview] Rendered {len(pages)} preview page(s):")
    for p in pages:
        print(f"  {p.resolve()}")

    if not old_hashes:
        print(f"[compile_and_preview] Diff summary: initial render ({len(pages)} page(s); inspect all).")
    else:
        if len(old_hashes) != len(new_hashes):
            print(
                f"[compile_and_preview] Diff summary: PAGE COUNT CHANGED "
                f"({len(old_hashes)} -> {len(new_hashes)}); pagination shifted — inspect affected/all pages."
            )
        changed = [
            p for pnum, (p, h) in sorted(new_hashes.items()) if old_hashes.get(pnum) != h
        ]
        if changed:
            names = ", ".join(p.name for p in changed)
            print(f"[compile_and_preview] Changed page(s) ({len(changed)}/{len(pages)}): {names}")
        elif len(old_hashes) == len(new_hashes):
            print(f"[compile_and_preview] Changed page(s): 0 (all {len(pages)} page(s) identical).")

    return pages


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Compile lecture notes and render PNG previews.")
    parser.add_argument("tex_file", help="Path to summary.tex")
    parser.add_argument("--figures-dir", default=None, help="Directory with Matplotlib .py scripts")
    parser.add_argument("--preview-dir", default=None, help="Output directory for preview PNGs")
    parser.add_argument("--dpi", type=int, default=150, help="Preview PNG DPI")
    parser.add_argument("--workers", type=int, default=None, help="Parallel workers for figure scripts")
    parser.add_argument("--skip-figures", action="store_true", help="Skip running all figure scripts")
    parser.add_argument("--force-figures", action="store_true", help="Force re-running all figure scripts even if PDFs are up-to-date")
    args = parser.parse_args()

    tex_path = Path(args.tex_file).resolve()
    if not tex_path.exists():
        sys.exit(f"Error: TeX file not found: {tex_path}")

    figures_dir = Path(args.figures_dir).resolve() if args.figures_dir else tex_path.parent / "figures"
    preview_dir = Path(args.preview_dir).resolve() if args.preview_dir else tex_path.parent / "preview"

    audit_sources(tex_path, figures_dir)

    if not args.skip_figures:
        run_figure_scripts(figures_dir, force=args.force_figures, workers=args.workers)

    pdf_path = compile_xelatex(tex_path)
    audit_log(tex_path.with_suffix(".log"))
    audit_pdf_links(pdf_path)
    render_previews(pdf_path, preview_dir, args.dpi)
    print(f"[compile_and_preview] Done. PDF: {pdf_path}")


if __name__ == "__main__":
    main()
