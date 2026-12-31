#!/usr/bin/env python3
"""Deterministic Jellyfin course organizer and NFO generator/validator.

Reads a JSON or YAML course manifest, plans or applies the Jellyfin TV Show
directory structure, writes UTF-8 XML .nfo files with <lockdata>true</lockdata>,
and validates the resulting course tree.

Default mode is dry-run (no filesystem mutations). Pass --apply to execute.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

VIDEO_EXTENSIONS = {".mkv", ".mp4", ".webm", ".mov", ".avi", ".m4v", ".ts"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SEASON_DIR_RE = re.compile(r"^Season (\d{2})$")


@dataclass(frozen=True)
class FileOp:
    src: Path
    dst: Path
    kind: str  # "video", "subtitle", "artwork", "material", "manifest"
    transfer_mode: str = "move"  # "move" or "copy"


@dataclass(frozen=True)
class NfoFile:
    path: Path
    content: str


def load_manifest(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Manifest not found: {path}")

    suffix = path.suffix.lower()
    raw = path.read_text(encoding="utf-8")

    if suffix == ".json":
        data = json.loads(raw)
    elif suffix in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as exc:
            raise RuntimeError(
                "PyYAML is required to read .yaml/.yml manifests. "
                "Install it with 'pip install pyyaml' or use a .json manifest."
            ) from exc
        data = yaml.safe_load(raw)
    else:
        raise ValueError(f"Unsupported manifest extension '{suffix}'. Use .json, .yaml, or .yml.")

    if not isinstance(data, dict):
        raise ValueError("Manifest root must be a mapping/object.")
    return data


def _add_text(parent: ET.Element, tag: str, value: Any) -> None:
    if value is None:
        return
    text = str(value).strip()
    if text:
        elem = ET.SubElement(parent, tag)
        elem.text = text


def _serialize_xml(root: ET.Element) -> str:
    ET.indent(root, space="  ")
    body = ET.tostring(root, encoding="unicode")
    return f'<?xml version="1.0" encoding="utf-8"?>\n{body}\n'


def build_tvshow_nfo(course: dict[str, Any]) -> str:
    root = ET.Element("tvshow")
    _add_text(root, "title", course["title"])
    _add_text(root, "originaltitle", course.get("original_title"))
    _add_text(root, "sorttitle", course.get("sort_title"))
    _add_text(root, "year", course.get("year"))
    _add_text(root, "premiered", course.get("premiered"))
    _add_text(root, "plot", course.get("plot"))
    _add_text(root, "studio", course.get("studio"))

    for genre in course.get("genres", []) or []:
        _add_text(root, "genre", genre)

    for tag in course.get("tags", []) or []:
        _add_text(root, "tag", tag)

    for person in course.get("staff", []) or []:
        name = str(person.get("name", "")).strip()
        if not name:
            continue
        actor = ET.SubElement(root, "actor")
        _add_text(actor, "name", name)
        _add_text(actor, "role", person.get("role"))

    _add_text(root, "lockdata", "true")
    return _serialize_xml(root)


def build_season_nfo(season: dict[str, Any], default_year: Any) -> str:
    root = ET.Element("season")
    _add_text(root, "title", season["title"])
    _add_text(root, "seasonnumber", int(season["number"]))
    _add_text(root, "plot", season.get("plot"))
    _add_text(root, "year", season.get("year", default_year))
    _add_text(root, "lockdata", "true")
    return _serialize_xml(root)


def build_episode_nfo(
    episode: dict[str, Any],
    show_title: str,
    season_num: int,
    default_director: str | None,
) -> str:
    root = ET.Element("episodedetails")
    _add_text(root, "title", episode["title"])
    _add_text(root, "showtitle", show_title)
    _add_text(root, "season", season_num)
    _add_text(root, "episode", int(episode["number"]))
    _add_text(root, "aired", episode.get("aired"))
    _add_text(root, "plot", episode.get("plot"))
    _add_text(root, "director", episode.get("director", default_director))
    _add_text(root, "lockdata", "true")
    return _serialize_xml(root)


def _check_date(label: str, value: Any, errors: list[str]) -> None:
    if value is None or str(value).strip() == "":
        return
    if not DATE_RE.fullmatch(str(value).strip()):
        errors.append(f"{label} must use YYYY-MM-DD format, got '{value}'.")


def validate_manifest_schema(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    course = manifest.get("course")
    if not isinstance(course, dict):
        return ["Missing required top-level 'course' object."]

    if not str(course.get("title", "")).strip():
        errors.append("course.title is required.")
    if not str(course.get("folder_name", "")).strip():
        errors.append("course.folder_name is required (ASCII recommended, e.g. 'Statistical Mechanics (2026)').")
    _check_date("course.premiered", course.get("premiered"), errors)

    materials = manifest.get("materials")
    if materials is not None:
        if not isinstance(materials, list):
            errors.append("'materials' must be a list of paths or objects.")
        else:
            for m_idx, item in enumerate(materials):
                if isinstance(item, str):
                    if not item.strip():
                        errors.append(f"materials[{m_idx}] must not be empty.")
                elif isinstance(item, dict):
                    if not str(item.get("source", "")).strip():
                        errors.append(f"materials[{m_idx}].source is required.")
                    m_mode = item.get("mode")
                    if m_mode is not None and m_mode not in {"move", "copy"}:
                        errors.append(f"materials[{m_idx}].mode must be 'move' or 'copy', got '{m_mode}'.")
                    m_name = item.get("name")
                    if m_name is not None and (not isinstance(m_name, str) or not m_name.strip() or "/" in m_name or "\\" in m_name):
                        errors.append(f"materials[{m_idx}].name must be a plain filename without path separators.")
                else:
                    errors.append(f"materials[{m_idx}] must be a string path or an object with 'source'.")

    seasons = manifest.get("seasons")
    if not isinstance(seasons, list) or not seasons:
        errors.append("Manifest must include a non-empty 'seasons' list.")
        return errors

    seen_seasons: set[int] = set()
    for s_idx, season in enumerate(seasons):
        if not isinstance(season, dict):
            errors.append(f"seasons[{s_idx}] must be an object.")
            continue
        if "number" not in season or not isinstance(season["number"], int) or season["number"] < 0 or season["number"] > 99:
            errors.append(f"seasons[{s_idx}].number must be an integer between 0 and 99.")
            continue
        s_num = season["number"]
        if s_num in seen_seasons:
            errors.append(f"Duplicate season number: {s_num}.")
        seen_seasons.add(s_num)

        if not str(season.get("title", "")).strip():
            errors.append(f"Season {s_num}: 'title' is required.")

        episodes = season.get("episodes", [])
        if not isinstance(episodes, list):
            errors.append(f"Season {s_num}: 'episodes' must be a list.")
            continue

        seen_ep_keys: set[tuple[int, int | None]] = set()
        for e_idx, ep in enumerate(episodes):
            if not isinstance(ep, dict):
                errors.append(f"Season {s_num} episodes[{e_idx}] must be an object.")
                continue
            if "number" not in ep or not isinstance(ep["number"], int) or ep["number"] < 0:
                errors.append(f"Season {s_num} episodes[{e_idx}].number must be a non-negative integer.")
                continue
            e_num = ep["number"]
            part = ep.get("part")
            if part is not None and (not isinstance(part, int) or part < 1):
                errors.append(f"Season {s_num} episode {e_num}: 'part' must be a positive integer.")
            key = (e_num, part)
            if key in seen_ep_keys:
                errors.append(f"Season {s_num}: duplicate episode entry {key}.")
            seen_ep_keys.add(key)

            if not str(ep.get("title", "")).strip():
                errors.append(f"Season {s_num} episode {e_num}: 'title' is required.")
            _check_date(f"Season {s_num} episode {e_num} aired", ep.get("aired"), errors)

    return errors


def _resolve_source(raw_path: str, base_dir: Path) -> Path:
    p = Path(raw_path)
    return p if p.is_absolute() else (base_dir / p)


def plan_course(
    manifest: dict[str, Any],
    output_root: Path,
    source_root: Path,
    rename_videos: bool,
    transfer_mode: str = "move",
    materials_mode: str = "inherit",
    metadata_only: bool = False,
    archive_manifest_src: Path | None = None,
) -> tuple[Path, list[Path], list[FileOp], list[NfoFile], bool, list[str]]:
    errors: list[str] = []
    course = manifest["course"]
    course_dir = output_root / course["folder_name"]

    dirs_to_create: list[Path] = [course_dir]
    file_ops: list[FileOp] = []
    nfo_files: list[NfoFile] = []

    nfo_files.append(NfoFile(course_dir / "tvshow.nfo", build_tvshow_nfo(course)))

    # Root artwork
    if not metadata_only:
        for art_key in ("poster", "backdrop", "logo"):
            art_src_raw = course.get(art_key)
            if art_src_raw:
                src = _resolve_source(art_src_raw, source_root)
                dst = course_dir / f"{art_key}{src.suffix.lower()}"
                file_ops.append(FileOp(src=src, dst=dst, kind="artwork", transfer_mode=transfer_mode))

    # Non-media course materials
    materials = manifest.get("materials") or []
    effective_materials_mode = transfer_mode if materials_mode == "inherit" else materials_mode
    create_materials = (
        bool(materials)
        or bool(manifest.get("create_materials_dir", False))
        or archive_manifest_src is not None
    )
    if create_materials:
        materials_dir = course_dir / "Materials"
        dirs_to_create.append(materials_dir)
        if not metadata_only:
            for item in materials:
                if isinstance(item, dict):
                    src = _resolve_source(item["source"], source_root)
                    dst_name = str(item.get("name") or src.name).strip()
                    item_mode = str(item.get("mode") or effective_materials_mode)
                else:
                    src = _resolve_source(item, source_root)
                    dst_name = src.name
                    item_mode = effective_materials_mode
                dst = materials_dir / dst_name
                file_ops.append(FileOp(src=src, dst=dst, kind="material", transfer_mode=item_mode))
        if archive_manifest_src is not None:
            m_dst = materials_dir / f"course_manifest{archive_manifest_src.suffix.lower()}"
            file_ops.append(FileOp(src=archive_manifest_src, dst=m_dst, kind="manifest", transfer_mode="copy"))

    # Default director from first staff member if not overridden
    staff = course.get("staff") or []
    default_director = str(staff[0].get("name")).strip() if staff and staff[0].get("name") else None

    for season in sorted(manifest["seasons"], key=lambda s: s["number"]):
        s_num = int(season["number"])
        season_dir = course_dir / f"Season {s_num:02d}"
        dirs_to_create.append(season_dir)

        nfo_files.append(
            NfoFile(season_dir / "season.nfo", build_season_nfo(season, course.get("year")))
        )

        if not metadata_only and season.get("poster"):
            src = _resolve_source(season["poster"], source_root)
            dst = season_dir / f"poster{src.suffix.lower()}"
            file_ops.append(FileOp(src=src, dst=dst, kind="artwork", transfer_mode=transfer_mode))

        season_director = season.get("default_director", default_director)

        for ep in sorted(season.get("episodes", []), key=lambda e: (e["number"], e.get("part") or 0)):
            e_num = int(ep["number"])
            part = ep.get("part")
            src_raw = ep.get("source")
            existing_name = ep.get("filename")

            if ep.get("stem"):
                target_stem = str(ep["stem"]).strip()
            elif rename_videos:
                target_stem = f"S{s_num:02d}E{e_num:02d}"
                if part is not None:
                    target_stem += f" - part{part}"
            elif src_raw:
                target_stem = Path(src_raw).stem
            elif existing_name:
                target_stem = Path(existing_name).stem
            else:
                target_stem = f"S{s_num:02d}E{e_num:02d}"

            if not metadata_only:
                if src_raw:
                    src = _resolve_source(src_raw, source_root)
                    ext = src.suffix.lower()
                    if ext not in VIDEO_EXTENSIONS:
                        errors.append(f"Unrecognized video extension for '{src}': '{ext}'.")
                    dst = season_dir / f"{target_stem}{ext}"
                    file_ops.append(FileOp(src=src, dst=dst, kind="video", transfer_mode=transfer_mode))

                if ep.get("thumbnail"):
                    t_src = _resolve_source(ep["thumbnail"], source_root)
                    t_dst = season_dir / f"{target_stem}-thumb{t_src.suffix.lower()}"
                    file_ops.append(FileOp(src=t_src, dst=t_dst, kind="artwork", transfer_mode=transfer_mode))

                for sub in ep.get("subtitles") or []:
                    s_src = _resolve_source(sub["source"], source_root)
                    lang = str(sub.get("lang", "")).strip()
                    lang_part = f".{lang}" if lang else ""
                    s_dst = season_dir / f"{target_stem}{lang_part}{s_src.suffix.lower()}"
                    file_ops.append(FileOp(src=s_src, dst=s_dst, kind="subtitle", transfer_mode=transfer_mode))

            # For multi-part stacking, Jellyfin reads a single NFO on part 1 (or matching stem)
            if part is None or part == 1:
                nfo_stem = f"S{s_num:02d}E{e_num:02d}" if (part == 1 and rename_videos) else target_stem
                nfo_files.append(
                    NfoFile(
                        season_dir / f"{nfo_stem}.nfo",
                        build_episode_nfo(ep, course["title"], s_num, season_director),
                    )
                )

    # Validate planned file operations for missing sources and collisions
    seen_dsts: set[Path] = set()
    for op in file_ops:
        if not op.src.exists():
            errors.append(f"Source file does not exist: {op.src}")
        resolved_dst = op.dst.resolve()
        if resolved_dst in seen_dsts:
            errors.append(f"Destination collision: {op.dst}")
        seen_dsts.add(resolved_dst)

    return course_dir, dirs_to_create, file_ops, nfo_files, create_materials, errors


def _validate_nfo_xml(path: Path, expected_root: str) -> tuple[ET.Element | None, list[str]]:
    errs: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
        root = ET.fromstring(text)
    except Exception as exc:
        return None, [f"Invalid UTF-8 XML in {path}: {exc}"]

    if root.tag != expected_root:
        errs.append(f"{path}: expected root <{expected_root}>, found <{root.tag}>.")

    lock = root.find("lockdata")
    if lock is None or (lock.text or "").strip().lower() != "true":
        errs.append(f"{path}: missing <lockdata>true</lockdata>.")

    return root, errs


def validate_course_dir(course_dir: Path) -> tuple[list[str], list[str]]:
    """Audit a Jellyfin course directory. Returns (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []

    if not course_dir.is_dir():
        return [f"Course directory does not exist: {course_dir}"], warnings

    tvshow_nfo = course_dir / "tvshow.nfo"
    if not tvshow_nfo.is_file():
        errors.append(f"Missing root metadata file: {tvshow_nfo}")
    else:
        _, errs = _validate_nfo_xml(tvshow_nfo, "tvshow")
        errors.extend(errs)

    materials_dir = course_dir / "Materials"
    if materials_dir.is_dir():
        ignore_file = materials_dir / ".ignore"
        if not ignore_file.is_file():
            errors.append(f"Materials/ exists without a .ignore file: {ignore_file}")
        elif ignore_file.stat().st_size != 0:
            warnings.append(
                f"{ignore_file} is non-empty; Jellyfin 10.11+ parses non-empty .ignore files with .gitignore rules."
            )

    season_dirs = [p for p in sorted(course_dir.iterdir()) if p.is_dir() and p.name != "Materials"]
    if not season_dirs:
        errors.append(f"No Season XX directories found in {course_dir}.")

    for s_dir in season_dirs:
        match = SEASON_DIR_RE.fullmatch(s_dir.name)
        if not match:
            errors.append(f"Invalid season directory name '{s_dir.name}' (must match 'Season XX').")
            continue

        s_num = int(match.group(1))
        season_nfo = s_dir / "season.nfo"
        if not season_nfo.is_file():
            errors.append(f"Missing season metadata file: {season_nfo}")
        else:
            root, errs = _validate_nfo_xml(season_nfo, "season")
            errors.extend(errs)
            if root is not None:
                sn = root.find("seasonnumber")
                if sn is None or (sn.text or "").strip() != str(s_num):
                    errors.append(f"{season_nfo}: <seasonnumber> does not match directory '{s_dir.name}'.")

        videos = [
            p for p in sorted(s_dir.iterdir())
            if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS
        ]
        ep_nfos = [
            p for p in sorted(s_dir.iterdir())
            if p.is_file() and p.suffix.lower() == ".nfo" and p.name != "season.nfo"
        ]

        video_stems = {v.stem for v in videos}
        nfo_stems = {n.stem for n in ep_nfos}

        # Account for multi-part stacking (e.g. "S01E01 - part1" covered by "S01E01.nfo")
        covered_video_stems: set[str] = set()
        for v_stem in video_stems:
            base_stem = re.sub(r"\s*-\s*part\d+$", "", v_stem, flags=re.IGNORECASE)
            if v_stem in nfo_stems or base_stem in nfo_stems:
                covered_video_stems.add(v_stem)
            else:
                errors.append(f"Missing episode .nfo for video: {s_dir / v_stem}")

        for nfo in ep_nfos:
            root, errs = _validate_nfo_xml(nfo, "episodedetails")
            errors.extend(errs)
            if root is not None:
                sn = root.find("season")
                if sn is None or (sn.text or "").strip() != str(s_num):
                    errors.append(f"{nfo}: <season> does not match directory '{s_dir.name}'.")

            matches_video = any(
                v_stem == nfo.stem or re.sub(r"\s*-\s*part\d+$", "", v_stem, flags=re.IGNORECASE) == nfo.stem
                for v_stem in video_stems
            )
            if not matches_video:
                warnings.append(f"Orphaned episode .nfo (no matching video file): {nfo}")

    return errors, warnings


def print_plan(
    course_dir: Path,
    dirs_to_create: list[Path],
    file_ops: list[FileOp],
    nfo_files: list[NfoFile],
    create_materials: bool,
    metadata_only: bool = False,
) -> None:
    print(f"Course target: {course_dir}")
    print("\nDirectories:")
    for d in dirs_to_create:
        status = "exists" if d.exists() else "create"
        print(f"  [{status}] {d}")

    if create_materials:
        print(f"  [touch]  {course_dir / 'Materials' / '.ignore'} (empty)")

    if file_ops:
        print(f"\nFile operations ({len(file_ops)}):")
        for op in file_ops:
            if op.src.resolve() == op.dst.resolve():
                print(f"  [{op.kind}/skip] already in place: {op.dst}")
            else:
                print(f"  [{op.kind}/{op.transfer_mode}] {op.src} -> {op.dst}")
    else:
        reason = "--metadata-only" if metadata_only else "no source files listed"
        print(f"\nFile operations: none ({reason})")

    print(f"\nNFO files to write ({len(nfo_files)}):")
    for nfo in nfo_files:
        status = "overwrite" if nfo.path.exists() else "create"
        print(f"  [{status}] {nfo.path}")


def execute_plan(
    course_dir: Path,
    dirs_to_create: list[Path],
    file_ops: list[FileOp],
    nfo_files: list[NfoFile],
    create_materials: bool,
    overwrite: bool,
) -> None:
    if not overwrite:
        conflicts = [nfo.path for nfo in nfo_files if nfo.path.exists()]
        conflicts.extend(
            op.dst for op in file_ops if op.dst.exists() and op.src.resolve() != op.dst.resolve()
        )
        if conflicts:
            joined = "\n  ".join(str(p) for p in conflicts)
            raise FileExistsError(
                f"Refusing to overwrite existing files without --overwrite:\n  {joined}"
            )

    for d in dirs_to_create:
        d.mkdir(parents=True, exist_ok=True)

    if create_materials:
        ignore_path = course_dir / "Materials" / ".ignore"
        ignore_path.write_bytes(b"")

    for op in file_ops:
        if op.src.resolve() == op.dst.resolve():
            continue
        op.dst.parent.mkdir(parents=True, exist_ok=True)
        if op.transfer_mode == "copy":
            if op.src.is_dir():
                shutil.copytree(op.src, op.dst, dirs_exist_ok=overwrite)
            else:
                shutil.copy2(op.src, op.dst)
        else:
            shutil.move(str(op.src), str(op.dst))

    for nfo in nfo_files:
        nfo.path.parent.mkdir(parents=True, exist_ok=True)
        nfo.path.write_text(nfo.content, encoding="utf-8", newline="\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build and validate a Jellyfin-ready course directory from a JSON/YAML manifest."
    )
    parser.add_argument(
        "manifest",
        nargs="?",
        type=Path,
        help="Path to course manifest (.json, .yaml, or .yml).",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("."),
        help="Parent directory where the course folder will be created (default: current directory).",
    )
    parser.add_argument(
        "--source-root",
        type=Path,
        default=None,
        help="Base directory for relative source paths in the manifest (default: manifest directory).",
    )
    parser.add_argument(
        "--mode",
        choices=("move", "copy"),
        default="move",
        help="Whether to move or copy media/materials into the target structure (default: move).",
    )
    parser.add_argument(
        "--materials-mode",
        choices=("inherit", "move", "copy"),
        default="inherit",
        help="Override transfer mode specifically for materials (default: inherit from --mode).",
    )
    parser.add_argument(
        "--metadata-only",
        action="store_true",
        help="Skip moving/copying media and materials; write/update .nfo files only (useful when re-running archived manifests).",
    )
    parser.add_argument(
        "--archive-manifest",
        action="store_true",
        help="Copy the manifest file into <COURSE_DIR>/Materials/course_manifest.<ext>.",
    )
    parser.add_argument(
        "--keep-names",
        action="store_true",
        help="Keep original video filenames instead of renaming to SXXEYY.<ext>.",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply changes to disk. Without this flag, runs in dry-run mode.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow overwriting existing .nfo or destination files.",
    )
    parser.add_argument(
        "--validate-only",
        type=Path,
        metavar="COURSE_DIR",
        help="Validate an existing course directory without reading a manifest.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.validate_only:
        errors, warnings = validate_course_dir(args.validate_only)
        for w in warnings:
            print(f"[WARN]  {w}")
        for e in errors:
            print(f"[ERROR] {e}", file=sys.stderr)
        if errors:
            print(f"\nValidation failed with {len(errors)} error(s).", file=sys.stderr)
            return 1
        print(f"Validation passed ({len(warnings)} warning(s)): {args.validate_only}")
        return 0

    if not args.manifest:
        print("Error: provide a manifest path or --validate-only COURSE_DIR.", file=sys.stderr)
        return 2

    try:
        manifest = load_manifest(args.manifest)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    schema_errors = validate_manifest_schema(manifest)
    if schema_errors:
        for e in schema_errors:
            print(f"[SCHEMA ERROR] {e}", file=sys.stderr)
        return 1

    source_root = args.source_root if args.source_root is not None else args.manifest.parent
    rename_videos = not args.keep_names and bool(manifest.get("rename_videos", True))

    course_dir, dirs_to_create, file_ops, nfo_files, create_materials, plan_errors = plan_course(
        manifest=manifest,
        output_root=args.output_root,
        source_root=source_root,
        rename_videos=rename_videos,
        transfer_mode=args.mode,
        materials_mode=args.materials_mode,
        metadata_only=args.metadata_only,
        archive_manifest_src=args.manifest if args.archive_manifest else None,
    )

    if plan_errors:
        for e in plan_errors:
            print(f"[PLAN ERROR] {e}", file=sys.stderr)
        return 1

    print_plan(
        course_dir=course_dir,
        dirs_to_create=dirs_to_create,
        file_ops=file_ops,
        nfo_files=nfo_files,
        create_materials=create_materials,
        metadata_only=args.metadata_only,
    )

    if not args.apply:
        print("\nDry-run complete. No files were modified. Re-run with --apply to execute.")
        return 0

    try:
        execute_plan(
            course_dir=course_dir,
            dirs_to_create=dirs_to_create,
            file_ops=file_ops,
            nfo_files=nfo_files,
            create_materials=create_materials,
            overwrite=args.overwrite,
        )
    except Exception as exc:
        print(f"\n[EXECUTION ERROR] {exc}", file=sys.stderr)
        return 1

    print("\nApplied successfully. Running post-build validation...")
    errors, warnings = validate_course_dir(course_dir)
    for w in warnings:
        print(f"[WARN]  {w}")
    for e in errors:
        print(f"[ERROR] {e}", file=sys.stderr)

    if errors:
        print(f"\nPost-build validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    print(f"Validation passed ({len(warnings)} warning(s)): {course_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
