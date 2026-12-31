#!/usr/bin/env python3
"""Hebrew typography & unified academic palette helper for Matplotlib figures.

Provides:
- Unified color constants matching tex/lecture_preamble.tex (NAVY, BURGUNDY, OCHRE, SLATE)
- setup_hebrew_mpl(): configures Computer Modern mathtext, TrueType PDF font embedding
  (pdf.fonttype = 42), serif Hebrew font fallback chain (scanning TeX Live / Culmus font
  directories if needed), standard 10-11pt sizing, and ~6-inch figure width.
- heb(text): visual RTL conversion via python-bidi with per-line splitting and atomic
  protection for inline $...$ mathtext spans.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Iterable

import matplotlib as mpl
from cycler import cycler
from matplotlib import font_manager

# Unified Academic Color Palette (synced with tex/lecture_preamble.tex & tex/STYLE_GUIDE.md)
NAVY = "#163860"
BURGUNDY = "#8B1E24"
OCHRE = "#C06C28"
SLATE = "#5A6772"
NAVY_BG = "#F2F6FB"
BURGUNDY_BG = "#FCF4F4"
OCHRE_BG = "#FEF9F2"
TS_GRAY = "#98A2AC"

PALETTE: dict[str, str] = {
    "navy": NAVY,
    "burgundy": BURGUNDY,
    "ochre": OCHRE,
    "slate": SLATE,
    "navybg": NAVY_BG,
    "burgundybg": BURGUNDY_BG,
    "ochrebg": OCHRE_BG,
    "tsgray": TS_GRAY,
}

# Standard width (~6 in) matches A4 textwidth (16.9 cm) at ~1:1 native 10-11pt typography
DEFAULT_FIG_WIDTH = 6.0
DEFAULT_FIG_HEIGHT = 3.8

# Ordered Hebrew serif fallback chain matching David CLM in XeLaTeX
HEBREW_SERIF_CHAIN: tuple[str, ...] = (
    "David CLM",
    "Frank Ruehl CLM",
    "David",
    "David Libre",
    "Frank Ruhl Libre",
    "Hadasim CLM",
    "Ezra SIL",
    "Times New Roman",
    "Liberation Serif",
    "DejaVu Serif",
    "DejaVu Sans",
    "Arial",
)

HEBREW_SANS_CHAIN: tuple[str, ...] = (
    "David CLM",
    "DejaVu Sans",
    "Arial",
    "Liberation Sans",
)

_HEBREW_RE = re.compile(r"[\u0590-\u05FF]")
_MATH_SPAN_RE = re.compile(r"(?<!\\)\$(?:\\.|[^$\\])+\$")
_FONT_FILE_KEYWORDS = ("david", "frankruehl", "frankruhl", "hadasim", "culmus", "miriam")
_EXTRA_FONTS_SCANNED = False
_NATIVE_RTL_CACHED: bool | None = None


def _mpl_has_native_rtl() -> bool:
    """Detect at runtime whether Matplotlib's plain-text shaper (FreeType/libraqm,
    Matplotlib >= 3.10/3.11) natively reorders RTL Hebrew glyphs.

    Note: Even when native RTL shaping is active for plain text, Matplotlib routes
    any line containing inline $...$ spans through its mathtext parser, which lays
    out glyphs strictly LTR without libraqm BiDi reordering.
    """
    global _NATIVE_RTL_CACHED
    if _NATIVE_RTL_CACHED is not None:
        return _NATIVE_RTL_CACHED
    try:
        from matplotlib import ft2font as ft

        if not hasattr(ft.FT2Font, "_layout"):
            _NATIVE_RTL_CACHED = False
            return False
        fp = font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans"))
        font = ft.FT2Font(fp)
        font.set_size(12, 72)
        items = list(font._layout("אב", ft.LoadFlags.NO_HINTING))
        _NATIVE_RTL_CACHED = len(items) >= 2 and items[0].char == "ב"
    except Exception:
        _NATIVE_RTL_CACHED = False
    return _NATIVE_RTL_CACHED


def _candidate_font_dirs() -> list[Path]:
    """Return OS-specific TeX Live / Culmus / user font directories to scan if needed."""
    dirs: list[Path] = [
        Path("/usr/share/fonts"),
        Path("/usr/local/share/fonts"),
        Path("/usr/share/texmf/fonts"),
        Path("/usr/share/texlive"),
        Path("/usr/local/texlive"),
        Path.home() / ".local" / "share" / "fonts",
        Path.home() / ".fonts",
        Path.home() / "Library" / "Fonts",
        Path("/Library/Fonts"),
        Path("/Library/TeX/Root/texmf-dist/fonts"),
    ]
    if os.name == "nt":
        windir = Path(os.environ.get("WINDIR", r"C:\Windows"))
        localapp = Path(os.environ.get("LOCALAPPDATA", ""))
        dirs.extend([
            windir / "Fonts",
            localapp / "Microsoft" / "Windows" / "Fonts",
            Path(r"C:\texlive"),
        ])
    return [d for d in dirs if d.exists()]


def _installed_font_names() -> set[str]:
    return {f.name for f in font_manager.fontManager.ttflist}


def _register_extra_hebrew_fonts(preferred: Iterable[str] = ("David CLM", "Frank Ruehl CLM", "David")) -> None:
    """Scan TeX Live and OS font directories for Culmus/Hebrew fonts if none of the
    preferred serif Hebrew fonts are already registered in Matplotlib's FontManager."""
    global _EXTRA_FONTS_SCANNED
    if _EXTRA_FONTS_SCANNED:
        return
    _EXTRA_FONTS_SCANNED = True

    installed = _installed_font_names()
    if any(name in installed for name in preferred):
        return

    seen: set[Path] = set()
    for root in _candidate_font_dirs():
        for ext in ("*.ttf", "*.otf"):
            try:
                for font_path in root.rglob(ext):
                    stem_low = font_path.stem.lower()
                    if not any(kw in stem_low for kw in _FONT_FILE_KEYWORDS):
                        continue
                    resolved = font_path.resolve()
                    if resolved in seen:
                        continue
                    seen.add(resolved)
                    try:
                        font_manager.fontManager.addfont(str(resolved))
                    except Exception:
                        pass
            except OSError:
                continue


def setup_hebrew_mpl(
    font_size: float = 10.5,
    fig_width: float = DEFAULT_FIG_WIDTH,
    fig_height: float = DEFAULT_FIG_HEIGHT,
) -> dict[str, str]:
    """Configure Matplotlib rcParams for publication-grade Hebrew academic vector PDFs.

    Returns the unified PALETTE dictionary for convenient color access.
    """
    _register_extra_hebrew_fonts()
    installed = _installed_font_names()

    serif_fonts = [name for name in HEBREW_SERIF_CHAIN if name in installed]
    if not serif_fonts:
        serif_fonts = ["DejaVu Serif", "DejaVu Sans"]
    elif "DejaVu Serif" not in serif_fonts and "DejaVu Serif" in installed:
        serif_fonts.append("DejaVu Serif")
    if "DejaVu Sans" not in serif_fonts and "DejaVu Sans" in installed:
        serif_fonts.append("DejaVu Sans")

    sans_fonts = [name for name in HEBREW_SANS_CHAIN if name in installed]
    if not sans_fonts:
        sans_fonts = ["DejaVu Sans"]

    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": serif_fonts,
        "font.sans-serif": sans_fonts,
        "font.size": font_size,
        "axes.titlesize": font_size + 0.5,
        "axes.labelsize": font_size,
        "xtick.labelsize": max(8.5, font_size - 1.0),
        "ytick.labelsize": max(8.5, font_size - 1.0),
        "legend.fontsize": max(8.5, font_size - 1.0),
        "mathtext.fontset": "cm",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.unicode_minus": True,
        "figure.figsize": (fig_width, fig_height),
        "axes.prop_cycle": cycler(color=[NAVY, BURGUNDY, OCHRE, SLATE]),
        "grid.color": "#D5DCE2",
        "grid.linewidth": 0.6,
        "grid.alpha": 0.75,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.1,
    })
    return dict(PALETTE)


def _heb_single_line(line: str, get_display_fn) -> str:
    if not line or not _HEBREW_RE.search(line):
        return line

    has_math = bool(_MATH_SPAN_RE.search(line))
    if not has_math and _mpl_has_native_rtl():
        # Matplotlib routes plain lines (no $...$) through libraqm, which natively
        # performs Unicode BiDi reordering; running python-bidi here would double-reverse.
        return line

    math_spans: list[str] = []

    def _stash_math(match: re.Match[str]) -> str:
        idx = len(math_spans)
        math_spans.append(match.group(0))
        # Private Use Area codepoint (U+E000..) has Unicode Bidi class L (strong LTR),
        # so UBA positions the math span atomically without reordering or mirroring its interior.
        return chr(0xE000 + idx)

    masked = _MATH_SPAN_RE.sub(_stash_math, line)
    visual = get_display_fn(masked, base_dir="R")

    for idx, span in enumerate(math_spans):
        visual = visual.replace(chr(0xE000 + idx), span)
    return visual


def heb(text: str) -> str:
    """Convert logical Hebrew text (with optional multiline breaks and inline $...$ math)
    into visual-order strings suitable for Matplotlib titles, labels, legends, and annotations."""
    if not text or not _HEBREW_RE.search(text):
        return text

    try:
        from bidi.algorithm import get_display
    except ImportError as exc:
        raise ImportError(
            "python-bidi is required for mpl_hebrew.heb(). "
            "Install it via: pip install -r requirements.txt (or pip install python-bidi)"
        ) from exc

    lines = text.split("\n")
    return "\n".join(_heb_single_line(line, get_display) for line in lines)
