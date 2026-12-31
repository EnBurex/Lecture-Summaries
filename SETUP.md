# Environment & System Dependencies (`lecture-summarizer`)

Keep `requirements.txt` strictly for Python packages (`pip install -r requirements.txt`) and keep this file out of `SKILL.md` so installation details never bloat agent context during lecture runs.

---

## 1. Required Components Overview

| Component | Purpose | Notes |
|---|---|---|
| **Python 3.10+** + `.venv/` | Runs `scripts/*.py` and Matplotlib figures | Always invoke via `.venv/bin/python` (Linux/macOS) or `.venv\Scripts\python.exe` (Windows) |
| **`requirements.txt`** | OpenCV, NumPy, SciPy, SymPy, Matplotlib, Pillow, `pypdfium2`, `pypdf`, `python-bidi` | Installed inside `.venv/` (`python-bidi` powers Hebrew RTL labels in `scripts/mpl_hebrew.py`) |
| **`yt-dlp[default,curl-cffi]` (nightly)** | YouTube downloading (`-4`, Deno EJS, cookies) | Installed separately with `--pre` so `requirements.txt` never downgrades it |
| **`ffmpeg` & `ffprobe`** | Audio chunking, Pass-1 I-frame scan, Pass-2 / `inspect_frame.py` | Required in `PATH` |
| **`deno`** | JS runtime for `yt-dlp` (`--remote-components ejs:github`) | Required in `PATH` or `~/.deno/bin` |
| **`xelatex` (TeX Live / MacTeX / MiKTeX)** | Compiles `summary.tex` with `babel bidi=default` + `fontspec` | Required in `PATH` |
| **Culmus + Latin Modern OpenType fonts** | `David CLM`, `Miriam Mono CLM`, `Latin Modern Roman/Sans/Mono/Math` | Must be discoverable by `fontspec` / `fontconfig` and Matplotlib (`mpl_hebrew.py`) |
| **`pdftoppm` (Poppler)** | Fast PDF -> PNG preview & notes rendering | Optional (`common.render_pdf_pages` falls back automatically to `pypdfium2`) |

### Exact TeX Packages Used (`tex/lecture_preamble.tex` & `tex/lecture_macros.tex`)
- **Core & Layout:** `geometry`, `fancyhdr`, `tocloft`, `caption`, `float`, `booktabs`, `array`, `xcolor`, `hyperref`, `rerunfilecheck`
- **Math & Physics:** `amsmath`, `amssymb`, `amsthm`, `mathtools`, `slashed`
- **Graphics & Boxes:** `graphicx`, `tikz` (`pgf` with `arrows.meta`, `calc`, `decorations.pathmorphing`, `positioning`, `patterns`), `tcolorbox` (`[most]`: `environ`, `trimspaces`, `etoolbox`, `tikzfill`, `pdfcol`, `listings`)
- **Fonts & Bidi:** `fontspec`, `babel` (`bidi=default`, `hebrew`, `english` locale files)

### Exact Fonts Used (XeLaTeX & Matplotlib)
- **Hebrew:** `David CLM` (Regular, Bold, Italic, Bold Italic), `Miriam Mono CLM`
- **English & Math:** `Latin Modern Roman`, `Latin Modern Sans`, `Latin Modern Mono`, `Latin Modern Math` (used by `\idop` for Unicode `U+1D7D9` `𝟙`)
- **Matplotlib Hebrew Figures (`scripts/mpl_hebrew.py`):** `setup_hebrew_mpl()` configures `mathtext.fontset = 'cm'`, `pdf.fonttype = 42`, and a serif Hebrew font fallback chain (`David CLM` -> `Frank Ruehl CLM` -> `David` -> `David Libre` -> `DejaVu Serif` / `DejaVu Sans`). If Matplotlib's default OS scan misses Culmus fonts installed only under TeX Live directories, `mpl_hebrew.py` automatically scans common TeX Live / Culmus font folders on Linux, macOS, and Windows and registers them via `font_manager.addfont()`.

### Pipeline Implementation Notes (Cross-OS: Linux, macOS & Windows)
- **`scripts/fetch_lecture.py`:** Invokes `yt-dlp` inside `.venv` with `-4` (IPv4), `--js-runtimes deno` (auto-detects `PATH` or `~/.deno/bin`), `--remote-components ejs:github`, `bestvideo[height<=1080]+bestaudio/best[height<=1080]/best` merged to `.mp4`, and writes `lecture.info.json`. Detects YouTube/Google blocks (exit code `42`) and expired cookies (`cookies_warning`). Also provides `--render-pdf`, `--inspect-seams`, `--stitch`, `--verify-transcript`, and selective `--cleanup-chunks`.
- **`scripts/extract_whiteboard.py`:** Static-camera whiteboard pipeline using `ffprobe` I-frame density pre-check + streaming Pass-1 decoding (`-skip_frame nokey` + `-fps_mode passthrough`), lecture-wide bare-whiteboard BGR modeling, auto-detected active `board_roi`, pre-erasure onset refinement, parallel Pass-2 full-res reconstruction with smooth lecturer occlusion rejection, and **4:4:4 chroma-subsampled JPEG** (`quality=95`, keeping thin colored markers sharp; `--format png` available for lossless output).
- **`scripts/compile_and_preview.py`:** Runs non-blocking static linting (`audit_sources`) on `summary.tex` and `figures/*.py`, executes outdated figure scripts in parallel with `scripts/` on `PYTHONPATH` (for direct `import mpl_hebrew`), compiles XeLaTeX with `<workspace>/tex` prepended to `TEXINPUTS` (up to 3 passes automatically), audits logs and PDF hyperlink annotations (`pypdf` with raw-stream fallback), renders PNGs via `common.render_pdf_pages` (`pdftoppm` + `pypdfium2` fallback with dynamic digit padding), and reports SHA-256 changed pages between runs.

---

## 2. OS Installation Guides

### Debian / Ubuntu / Linux Mint
```bash
sudo apt update
sudo apt install -y \
  python3 python3-venv ffmpeg poppler-utils fontconfig curl unzip \
  texlive-xetex texlive-lang-hebrew texlive-latex-recommended \
  texlive-latex-extra texlive-pictures texlive-fonts-recommended \
  fonts-lmodern fonts-culmus

# Install Deno (detected automatically in PATH or ~/.deno/bin)
curl -fsSL https://deno.land/install.sh | sh
```
*(On Arch / CachyOS: install `python`, `ffmpeg`, `poppler`, `deno`, `fontconfig`, `texlive-meta` — or the modular `texlive-xetex`, `texlive-latexrecommended`, `texlive-latexextra`, `texlive-fontsrecommended`, `texlive-pictures`, `texlive-langother` packages — plus the Culmus fonts from the `culmus` package / Culmus Project.)*

### macOS (Apple Silicon & Intel)
```bash
# CLI tools & Python
brew install python ffmpeg deno poppler

# Full MacTeX (includes xelatex, all required TeX packages, and Latin Modern fonts)
brew install --cask mactex-no-gui
```
- **Culmus Fonts (REQUIRED on macOS):** Neither macOS nor MacTeX bundles `David CLM` or `Miriam Mono CLM`. Download the Culmus font package from the Culmus Project (`https://culmus.sourceforge.io/`), extract the `.otf` / `.ttf` files for `DavidCLM` and `MiriamMonoCLM`, and copy them into `~/Library/Fonts/` (or install via Font Book).
- *(If using `basictex` instead of full `mactex-no-gui`, install the missing packages via `sudo tlmgr install babel-hebrew slashed tcolorbox tocloft caption booktabs float fancyhdr geometry mathtools pgf tikzfill environ trimspaces pdfcol listings hyperref rerunfilecheck lmodern lm-math`.)*

### Windows
```powershell
# CLI tools & Python
winget install Gyan.FFmpeg DenoLand.Deno Python.Python.3.12
```
- **TeX Distribution:** Install **TeX Live for Windows** (full) or **MiKTeX** (enable *Install missing packages on-the-fly = Always*), ensuring `xelatex.exe` is in `PATH`.
- **Culmus Fonts (REQUIRED on Windows):** Download `David CLM` and `Miriam Mono CLM` from the Culmus Project (`https://culmus.sourceforge.io/`), select the `.otf`/`.ttf` files, right-click, and choose **Install** (or **Install for all users**).
- `pdftoppm` is optional on Windows because `compile_and_preview.py` uses `pypdfium2` automatically.

---

## 3. Python Virtual Environment Setup

Run from the workspace root directory:

**Linux / macOS:**
```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install -U --pre "yt-dlp[default,curl-cffi]"
```

**Windows (PowerShell):**
```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pip install -U --pre "yt-dlp[default,curl-cffi]"
```

---

## 4. Quick Verification

Verify CLI tools, fonts, and Python imports before running a lecture:

```bash
# CLI binaries
ffmpeg -version | head -n 1
ffprobe -version | head -n 1
deno --version | head -n 1
xelatex --version | head -n 1
.venv/bin/yt-dlp --version

# Fonts (Linux / macOS with fontconfig)
fc-list : family | grep -iE "David CLM|Miriam Mono CLM|Latin Modern" | sort -u

# Python modules (including python-bidi and mpl_hebrew)
.venv/bin/python -c "import cv2, numpy, scipy, sympy, matplotlib, PIL, pypdfium2, pypdf, bidi; print('Python venv OK')"
.venv/bin/python -c "import sys; sys.path.insert(0, 'scripts'); import mpl_hebrew; mpl_hebrew.setup_hebrew_mpl(); print('mpl_hebrew OK:', mpl_hebrew.heb('אנרגיה $E_k$'))"
```
