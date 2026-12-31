---
name: jellyfin-course-organizer
description: Organize academic course lecture recordings into a Jellyfin-ready TV Show directory structure and generate validated UTF-8 .nfo metadata files using scripts/build_course.py. Automatically extracts metadata from yt-dlp .info.json sidecar files when present. Use when the user asks to prepare, organize, tag, or generate Jellyfin metadata for a course, lecture series, or recorded tutorials.
---

# Jellyfin Course Organizer

Organize recorded university courses and lectures so Jellyfin displays them cleanly as a **Shows** library driven strictly by local `.nfo` metadata, using the bundled deterministic builder at `scripts/build_course.py`.

## Core Principles

1. **Deterministic Execution Only:** Never write `.nfo` XML files manually or via ad-hoc string templating. Always generate a `course_manifest.json` file and run `scripts/build_course.py`, which handles UTF-8 XML escaping, `<lockdata>true</lockdata>`, `Materials/.ignore`, file transfers, and post-build validation.
2. **Dry-Run Before Mutation:** Always run `scripts/build_course.py` **without** `--apply` first and show the dry-run plan to the user. Never pass `--apply` or `--overwrite` until the user explicitly approves.
3. **Token-Safe `yt-dlp` Ingestion:** Never read raw `*.info.json` files directly into context—they contain massive `formats`, `thumbnails`, and `automatic_captions` arrays. Always extract only the relevant fields with a compact Python script first.
4. **ASCII Media Filesystem, Localized Metadata & Materials:** Keep Jellyfin-scanned folder names (`Season 01`, `Season 02`, `Season 00`) and video filenames (`S01E01.mkv`) in clean, zero-padded ASCII. Put all Hebrew or localized display names, plots, and staff credits inside `course_manifest.json` (and thus inside the `.nfo` files). Because `Materials/` is ignored by Jellyfin via `.ignore`, copied lecture summary PDFs inside `Materials/` should use readable localized topic filenames (without filesystem-unsafe characters like `:` or `/`).

---

## Workflow

### Step 1: Read-Only Directory Scan & `yt-dlp` Metadata Extraction

Inspect the target source directory without modifying any files:
- List video files (`.mkv`, `.mp4`, `.webm`, `.mov`, `.avi`, `.m4v`, `.ts`), subtitle sidecars (`.srt`, `.vtt`, `.ass`), image files (`poster.*`, `backdrop.*`, per-video thumbnails), `yt-dlp` sidecars (`*.info.json`, `*.description`), and non-media materials (`.pdf`, `.pptx`, `.ipynb`, `.tex`, `.zip`).
- If `*.info.json` files are present, run a read-only Python extraction command to dump **only** the compact metadata fields needed for Jellyfin:

```bash
python3 -c '
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
rows = []
for p in sorted(root.rglob("*.info.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    raw_date = str(d.get("upload_date") or "")
    aired = f"{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:8]}" if len(raw_date) == 8 else None
    chapters = [
        {"start": int(c.get("start_time", 0)), "title": c.get("title", "")}
        for c in (d.get("chapters") or [])
    ]
    rows.append({
        "info_json": str(p.relative_to(root)),
        "stem": p.name[:-len(".info.json")],
        "playlist_title": d.get("playlist_title"),
        "playlist_index": d.get("playlist_index"),
        "title": d.get("title"),
        "aired": aired,
        "uploader": d.get("uploader") or d.get("channel"),
        "duration_string": d.get("duration_string"),
        "chapters": chapters,
        "description": (d.get("description") or "")[:1500],
    })
print(json.dumps(rows, ensure_ascii=False, indent=2))
' "<SOURCE_DIR>"
```

#### Mapping `yt-dlp` Fields to `course_manifest.json`

Use the extracted summary as the starting point for the manifest:
- `playlist_title` -> `course.original_title` (and draft for `course.title` if no localized title is given).
- `uploader` / `channel` -> candidate for `course.studio` or `course.staff[0].name` (confirm with user before assuming lecturer vs. institution).
- `playlist_index` (or lecture number parsed from `title`/filename) -> `episode.number`.
- `title` -> `episode.title` (strip repetitive course-name prefixes or video IDs in brackets like `[dQw4w9WgXcQ]`).
- `aired` (converted from `YYYYMMDD` to `YYYY-MM-DD`) -> `episode.aired`, and earliest lecture date -> `course.premiered` and `course.year`. If `description` contains an explicit lecture date (e.g., `27.3.2025`), prefer that actual lecture date over the YouTube `upload_date`.
- `chapters` and `description` -> `episode.plot`. Strip boilerplate links, social promos, and channel footers. If `chapters` exist, format them cleanly as timestamped lines (`MM:SS - Chapter Title` or `H:MM:SS - Chapter Title`) inside `plot`.
- Sidecar matching by `<stem>`:
  - Matching video (`<stem>.mkv`, `<stem>.mp4`, etc.) -> `episode.source`
  - Matching image (`<stem>.jpg`, `<stem>.png`, `<stem>.webp`) -> `episode.thumbnail`
  - Matching subtitles (`<stem>.he.srt`, `<stem>.en.vtt`, etc.) -> `episode.subtitles` with inferred `lang` code
- Leftover `*.info.json` and `*.description` files: do **not** leave them inside `Season XX/`. Either add them to `materials` (so they are archived inside `Materials/` behind `.ignore`) or leave them untouched if running in `--mode copy` / moving only videos.

#### `lecture-summarizer` Workspace Layout (`Lectures/<course>_lecXX/`)

When organizing lectures from this repository's `Lectures/` tree (where each lecture lives in `Lectures/<prefix>_lecXX/`):
- Videos sit at `Lectures/<prefix>_lecXX/work/lecture.mp4` and `yt-dlp` metadata at `work/lecture.info.json`.
- If `Lectures/<prefix>_lecXX/summary.tex` exists, prefer its localized Hebrew metadata over generic YouTube titles:
  - `\coursename` -> `course.title`, `\pdfauthortext` -> lecturer in `course.staff`
  - `\pdftitletext` (stripping the `<course> — ` prefix) -> `episode.title`
  - `\section{...}` headings (and nearby `HH:MM:SS` timestamps if present) -> structured Hebrew `episode.plot` when YouTube chapters are absent or in English.
- **Copy (never move) lecture summary PDFs into `Materials/`:** When `Lectures/<prefix>_lecXX/summary.pdf` exists, add it to `materials` with `"mode": "copy"` (and/or run with `--materials-mode copy`) so the original PDFs in `Lectures/` stay intact. Name each copied PDF after its main lecture title/topic—stripping the course name prefix, zero-padding the lecture number for clean sorting, and replacing `:` with ` - ` for cross-platform safety (e.g., `{ "source": "qft_lec01/summary.pdf", "name": "הרצאה 01 - מוטיבציה, שדות קלאסיים וקוונטיזציה של שדה קליין-גורדון.pdf", "mode": "copy" }`). Keep all other `Lectures/<prefix>_lecXX/` work files untouched.

### Step 2: Gather Missing Metadata

Infer everything possible from the filesystem, syllabus files, and `yt-dlp` output, then ask the user concisely **only** for what is missing or ambiguous:
- Course display title (`course.title`), ASCII `course.folder_name` (e.g., `Statistical Mechanics (2026)`), and `course.sort_title` (default: `YYYY-<Semester> <English Name>`).
- Academic metadata: `studio`, `genres`, `tags` (semester/year), and `staff` (`name` + `role`).
- Season split (default: `Season 01` = Lectures / הרצאות, `Season 02` = Tutorials / תרגולים, `Season 00` = Specials / חזרות והכנה למבחן).
- Transfer behavior: `move` (default) vs. `copy`, optional `--materials-mode copy` (to move videos while copying PDFs/materials), and renaming videos to `SXXEYY.<ext>` (default) vs. `--keep-names`.
- Multi-part lectures (if any): consecutive episode numbers (default, independent resume tracking) vs. Jellyfin multi-part stacking (`"part": 1`, `"part": 2`).
- Target `--output-root` directory (where `<folder_name>/` will be created; in this workspace default to `Jellyfin/`, which is listed in `.gitignore`).

### Step 3: Write `course_manifest.json` and Run Dry-Run

Draft `course_manifest.json` conforming strictly to the schema accepted by `scripts/build_course.py`:

```json
{
  "rename_videos": true,
  "create_materials_dir": true,
  "course": {
    "folder_name": "Statistical Mechanics (2026)",
    "title": "מכניקה סטטיסטית",
    "original_title": "Statistical Mechanics",
    "sort_title": "2026-A Statistical Mechanics",
    "year": 2026,
    "premiered": "2026-10-18",
    "plot": "Course overview and main syllabus topics.",
    "studio": "הפקולטה למדעים מדויקים",
    "genres": ["פיזיקה", "לימודים"],
    "tags": ["תשפ\"ז", "סמסטר א"],
    "poster": "raw/poster.jpg",
    "staff": [
      { "name": "פרופ' ישראל ישראלי", "role": "מרצה" },
      { "name": "דנה כהן", "role": "מתרגלת" }
    ]
  },
  "materials": [
    "raw/syllabus.pdf"
  ],
  "seasons": [
    {
      "number": 1,
      "title": "הרצאות",
      "plot": "הרצאות הקורס המרכזיות במהלך הסמסטר.",
      "default_director": "פרופ' ישראל ישראלי",
      "episodes": [
        {
          "number": 1,
          "title": "הרצאה 1: יסודות הסתברותיים והצבר המיקרוקנוני",
          "aired": "2026-10-18",
          "plot": "00:00 - מבוא\n14:20 - מרחב הפאזות\n42:10 - אנטרופיית בולצמן",
          "source": "raw/lec01.mkv",
          "thumbnail": "raw/lec01.jpg",
          "subtitles": [
            { "source": "raw/lec01.he.srt", "lang": "he" }
          ]
        }
      ]
    }
  ]
}
```

**Schema Notes:**
- `materials` accepts either plain path strings (`"raw/syllabus.pdf"`) or objects (`{ "source": "qft_lec01/summary.pdf", "name": "lec01_summary.pdf", "mode": "copy" }`) to avoid filename collisions and override transfer mode per item.
- For metadata-only runs on already-organized folders, pass `--metadata-only` (which safely ignores `source` transfers even on archived manifests) or omit `source` and provide `filename` (or `stem`) matching the existing video file in `Season XX/`.
- For stacked multi-part episodes, add `"part": 1` and `"part": 2` on the same episode `number`; the builder generates `- part1` / `- part2` filenames and writes a single `.nfo` automatically.
- Dates in `premiered` and `aired` must use `YYYY-MM-DD` format.

Run the script in **Dry-Run** mode (without `--apply`) and inspect exit status and plan output:

```bash
python3 "<SKILL_DIR>/scripts/build_course.py" course_manifest.json \
  --source-root "<SOURCE_DIR>" \
  --output-root "<OUTPUT_ROOT>" \
  --mode move \
  --archive-manifest
```

Add `--materials-mode copy` if moving videos while copying `materials` (e.g., `summary.pdf`). Present the dry-run plan (directory tree, file move/copy map, and key Hebrew metadata titles) to the user and **wait for explicit approval**.

### Step 4: Execute and Auto-Validate

Once approved, re-run the exact command with `--apply` (adding `--mode copy`, `--materials-mode copy`, `--keep-names`, `--metadata-only`, or `--overwrite` only if confirmed by the user):

```bash
python3 "<SKILL_DIR>/scripts/build_course.py" course_manifest.json \
  --source-root "<SOURCE_DIR>" \
  --output-root "<OUTPUT_ROOT>" \
  --mode move \
  --archive-manifest \
  --apply
```

To regenerate or update `.nfo` files later from an archived manifest (after videos have already been moved), dry-run and apply with `--metadata-only --overwrite`:

```bash
python3 "<SKILL_DIR>/scripts/build_course.py" "<COURSE_DIR>/Materials/course_manifest.json" \
  --output-root "<OUTPUT_ROOT>" \
  --metadata-only \
  --overwrite \
  --apply
```

The script automatically:
- Creates `Season XX/` directories and an empty `Materials/.ignore` (compatible with Jellyfin 10.11+ `.gitignore` semantics).
- Moves or copies videos, thumbnails (`<stem>-thumb.<ext>`), subtitles (`<stem>.<lang>.<ext>`), artwork, and materials.
- Writes UTF-8 `tvshow.nfo`, `season.nfo`, and `<stem>.nfo` files with `<lockdata>true</lockdata>`.
- Runs `validate_course_dir()` to verify XML validity, `<lockdata>true</lockdata>`, season number consistency, matching video-to-NFO pairs, and `Materials/.ignore`.

Fix any reported errors or warnings immediately and re-verify with `--validate-only`.

### Step 5: Optional Thumbnail Generation

Only if the user requested thumbnails and an episode has no `<stem>-thumb.*` yet, extract a representative frame with `ffmpeg` (default timestamp `00:03:00` to skip title cards, or a user-specified timestamp):

```bash
ffmpeg -ss 00:03:00 -i "<COURSE_DIR>/Season 01/S01E01.mkv" -frames:v 1 -q:v 2 "<COURSE_DIR>/Season 01/S01E01-thumb.jpg"
```

After generating thumbnails (or making any manual adjustments), re-run standalone validation:

```bash
python3 "<SKILL_DIR>/scripts/build_course.py" --validate-only "<COURSE_DIR>"
```

### Step 6: Handoff

- Confirm `course_manifest.json` was archived inside `<COURSE_DIR>/Materials/` (via `--archive-manifest`, recommended so future edits or added lectures can regenerate metadata cleanly with `--metadata-only --overwrite`) or remove temporary manifests if not needed.
- Remind the user to confirm the Jellyfin library is configured as **Shows** with **Nfo** enabled under **Metadata readers** (and external downloaders disabled), then trigger **Scan Library**.
