#!/usr/bin/env python3
"""Cross-platform (Linux, macOS & Windows) lecture media preparer:
1. Downloads 1080p video + audio via yt-dlp (or ingests an existing local video),
   detecting YouTube/Google blocks (exit code 42) and expired cookies warnings.
2. Extracts lightweight overlapping audio-only chunks concurrently
   strictly within [start_time, end_time] for direct AI Clean Verbatim transcription.
3. Inspects batch seams (--inspect-seams), deterministically stitches batch transcripts
   (--stitch), validates the resulting AI transcript (monotonicity, range, chunk coverage,
   [No speech] silent chunks), and selectively cleans up temporary audio chunks while
   always retaining lecture.mp4 intact.
4. Renders attached lecture/notes/whiteboard PDFs to PNGs (--render-pdf)."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from common import (
    TS_LINE_RE,
    configure_utf8_stdio,
    format_ts,
    parse_time,
    probe_video_info,
    render_pdf_pages,
)

NO_SPEECH_RE = re.compile(r"\[\s*no\s+speech\s*\]", re.I)

# Exit code signaling a YouTube/Google anti-bot or rate-limit block (SKILL.md stop rule)
EXIT_CODE_YOUTUBE_BLOCKED = 42

BLOCK_PATTERNS = [
    re.compile(r"sign in to confirm you.?re not a bot", re.I),
    re.compile(r"confirm you.?re not a bot", re.I),
    re.compile(r"http error 403", re.I),
    re.compile(r"http error 429", re.I),
    re.compile(r"too many requests", re.I),
    re.compile(r"unable to download webpage:.*(?:403|429)", re.I),
    re.compile(r"this content isn.?t available, try again later", re.I),
]

COOKIES_WARN_PATTERNS = [
    re.compile(r"cookies?.*(?:expired|invalid|rotated|not valid|failed|rejected)", re.I),
    re.compile(r"provided youtube account cookies are no longer valid", re.I),
    re.compile(r"warning:.*cookies?", re.I),
]


def find_ytdlp() -> str:
    venv_dir = str(Path(sys.executable).parent)
    venv_bin = shutil.which("yt-dlp", path=venv_dir)
    if venv_bin:
        return venv_bin
    sys_bin = shutil.which("yt-dlp")
    if sys_bin:
        return sys_bin
    sys.exit("Error: 'yt-dlp' not found in .venv or PATH.")


def get_deno_runtime_arg() -> str:
    if shutil.which("deno"):
        return "deno"
    deno_home_bin = Path.home() / ".deno" / "bin"
    deno_bin = shutil.which("deno", path=str(deno_home_bin))
    return f"deno:{deno_bin}" if deno_bin else "deno"


def link_or_copy_local_video(src_path: Path, dst_path: Path) -> Path:
    src_resolved = src_path.resolve()
    if src_resolved == dst_path.resolve():
        return dst_path
    if dst_path.exists() or dst_path.is_symlink():
        dst_path.unlink()
    try:
        dst_path.symlink_to(src_resolved)
        return dst_path
    except OSError:
        pass
    try:
        os.link(src_resolved, dst_path)
        return dst_path
    except OSError:
        shutil.copy2(src_resolved, dst_path)
        return dst_path


def download_video(
    url: str,
    out_dir: Path,
    cookies: str | None,
    cookies_from_browser: str | None,
    overwrite: bool = False,
) -> tuple[Path, list[str]]:
    """Download <=1080p video + audio via yt-dlp while inspecting output for
    YouTube blocks (stops immediately with exit code 42) and expired cookies warnings."""
    existing = out_dir / "lecture.mp4"
    if existing.exists() and not overwrite:
        print(f"[fetch_lecture] Reusing existing video: {existing}")
        return existing, []

    ytdlp_bin = find_ytdlp()
    template = str(out_dir / "lecture.%(ext)s")

    cmd = [
        ytdlp_bin,
        "-4",
        "--js-runtimes", get_deno_runtime_arg(),
        "--remote-components", "ejs:github",
    ]
    if cookies:
        cmd.extend(["--cookies", cookies])
    elif cookies_from_browser:
        cmd.extend(["--cookies-from-browser", cookies_from_browser])

    cmd.extend([
        "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best",
        "--merge-output-format", "mp4",
        "--write-info-json",
        "-o", template,
        url,
    ])
    print("[fetch_lecture] Downloading video (<=1080p + audio)...", flush=True)

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert proc.stdout is not None

    block_hits: list[str] = []
    cookies_warnings: list[str] = []

    for raw_line in proc.stdout:
        line = raw_line.rstrip("\r\n")
        print(line, flush=True)
        for pat in BLOCK_PATTERNS:
            if pat.search(line):
                block_hits.append(line)
                break
        for pat in COOKIES_WARN_PATTERNS:
            if pat.search(line):
                cookies_warnings.append(line)
                break

    ret = proc.wait()
    if ret != 0:
        if block_hits:
            print(
                "\n[fetch_lecture] [YOUTUBE_BLOCKED] Download blocked by YouTube/Google "
                "(bot detection or HTTP 403/429). Stopping immediately per pipeline policy.",
                file=sys.stderr,
            )
            for hit in block_hits[:5]:
                print(f"  > {hit}", file=sys.stderr)
            sys.exit(EXIT_CODE_YOUTUBE_BLOCKED)
        sys.exit(f"Error: yt-dlp failed with exit code {ret}.")

    if cookies_warnings:
        print(
            "\n[fetch_lecture] [COOKIES_WARNING] Download succeeded, but yt-dlp reported "
            "expired/invalid cookies (notify user at end of run):",
            flush=True,
        )
        for w in cookies_warnings[:5]:
            print(f"  > {w}", flush=True)

    video_path = out_dir / "lecture.mp4"
    if not video_path.exists():
        candidates = [
            p for p in out_dir.glob("lecture.*") if p.suffix.lower() in {".mp4", ".mkv", ".webm"}
        ]
        if not candidates:
            sys.exit("Error: Downloaded video file not found.")
        video_path = candidates[0]
    return video_path, cookies_warnings


def cleanup_audio_chunks_dir(chunks_dir: Path) -> int:
    """Selectively remove only temporary chunk_*.mp3 files and chunks_manifest.json,
    preserving any other files and removing the directory only if empty."""
    if not chunks_dir.exists():
        return 0
    removed = 0
    for mp3 in chunks_dir.glob("chunk_*.mp3"):
        mp3.unlink()
        removed += 1
    manifest_file = chunks_dir / "chunks_manifest.json"
    if manifest_file.exists():
        manifest_file.unlink()
        removed += 1
    try:
        if not any(chunks_dir.iterdir()):
            chunks_dir.rmdir()
    except OSError:
        pass
    return removed


def extract_audio_chunks(
    video_path: Path,
    chunks_dir: Path,
    start_sec: float,
    end_sec: float,
    chunk_sec: float = 300.0,
    overlap_sec: float = 10.0,
    bitrate: str = "24k",
    workers: int | None = None,
) -> Path:
    """Split audio-only stream concurrently into compact overlapping MP3 chunks."""
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        sys.exit("Error: 'ffmpeg' not found in PATH.")
    if overlap_sec >= chunk_sec:
        sys.exit("Error: --overlap-sec must be smaller than --chunk-sec.")

    if chunks_dir.exists():
        cleanup_audio_chunks_dir(chunks_dir)
    chunks_dir.mkdir(parents=True, exist_ok=True)

    specs: list[dict] = []
    cur = start_sec
    idx = 1

    while cur < end_sec - 0.5:
        chunk_end = min(end_sec, cur + chunk_sec)
        # Avoid creating a tiny stub chunk at the very end
        if 0.0 < (end_sec - chunk_end) <= max(overlap_sec + 10.0, 20.0):
            chunk_end = end_sec

        dur = chunk_end - cur
        fname = (
            f"chunk_{idx:02d}_{format_ts(cur).replace(':', '-')}"
            f"_to_{format_ts(chunk_end).replace(':', '-')}.mp3"
        )
        out_path = chunks_dir / fname
        specs.append({
            "chunk_id": idx,
            "filename": fname,
            "path": str(out_path.resolve()),
            "start_sec": round(cur, 2),
            "end_sec": round(chunk_end, 2),
            "duration_sec": round(dur, 2),
            "start_str": format_ts(cur),
            "end_str": format_ts(chunk_end),
            "overlap_prev_sec": 0.0 if idx == 1 else round(overlap_sec, 2),
        })

        if chunk_end >= end_sec - 0.5:
            break
        cur = chunk_end - overlap_sec
        idx += 1

    n_workers = workers if workers is not None else min(4, max(1, os.cpu_count() or 2))
    n_workers = max(1, min(n_workers, len(specs) or 1))
    print(
        f"[fetch_lecture] Extracting {len(specs)} audio-only chunk(s) "
        f"({int(chunk_sec)}s, {int(overlap_sec)}s overlap, {n_workers} worker(s)) "
        f"for {format_ts(start_sec)}..{format_ts(end_sec)}...",
        flush=True,
    )

    def _encode_one(spec: dict) -> dict:
        cmd = [
            ffmpeg_bin,
            "-nostdin",
            "-hide_banner",
            "-y",
            "-v", "error",
            "-ss", f"{spec['start_sec']:.3f}",
            "-i", str(video_path),
            "-t", f"{spec['duration_sec']:.3f}",
            "-vn",
            "-ac", "1",
            "-ar", "16000",
            "-b:a", bitrate,
            spec["path"],
        ]
        subprocess.run(cmd, check=True)
        return spec

    chunks_meta: list[dict] = []
    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        futs = [pool.submit(_encode_one, sp) for sp in specs]
        for fut in as_completed(futs):
            chunks_meta.append(fut.result())

    chunks_meta.sort(key=lambda x: x["chunk_id"])

    manifest_path = chunks_dir / "chunks_manifest.json"
    manifest = {
        "video_path": str(video_path.resolve()),
        "start_sec": round(start_sec, 2),
        "end_sec": round(end_sec, 2),
        "range_str": f"{format_ts(start_sec)}..{format_ts(end_sec)}",
        "chunk_sec": chunk_sec,
        "overlap_sec": overlap_sec,
        "chunk_count": len(chunks_meta),
        "chunks": chunks_meta,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[fetch_lecture] Created {len(chunks_meta)} audio chunk(s) -> {manifest_path}")
    return manifest_path


def _batch_sort_key(path: Path) -> tuple[int, str]:
    m = re.search(r"(\d+)", path.stem)
    return (int(m.group(1)), path.name) if m else (10**9, path.name)


def list_batch_files(batches_dir: Path) -> list[Path]:
    if not batches_dir.exists():
        return []
    return sorted(batches_dir.glob("batch_*.txt"), key=_batch_sort_key)


def inspect_batch_seams(batches_dir: Path, seam_lines: int = 15) -> None:
    """Print only the overlapping seam lines (with 1-based line numbers) at each
    batch_XX.txt boundary so the coordinator can choose exact stitch cuts without
    reading full batch transcripts into context."""
    files = list_batch_files(batches_dir)
    if not files:
        sys.exit(f"Error: No batch_*.txt files found in {batches_dir}")

    print(f"[fetch_lecture] Found {len(files)} batch file(s) in {batches_dir}:")
    batch_lines: list[list[str]] = []
    for f in files:
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        batch_lines.append(lines)
        ts_vals = []
        for ln in lines:
            m = TS_LINE_RE.match(ln)
            if m:
                t = parse_time(m.group(1))
                if t is not None:
                    ts_vals.append(t)
        span = f"{format_ts(ts_vals[0])}..{format_ts(ts_vals[-1])}" if ts_vals else "no timestamps"
        print(f"  - {f.name}: {len(lines)} lines ({span})")

    if len(files) < 2:
        print("[fetch_lecture] Only 1 batch file — no seams to inspect (use --stitch directly).")
        return

    for idx in range(len(files) - 1):
        prev_f, next_f = files[idx], files[idx + 1]
        prev_l, next_l = batch_lines[idx], batch_lines[idx + 1]
        print(f"\n=== SEAM {idx + 1}: {prev_f.name} ({len(prev_l)} lines) -> {next_f.name} ({len(next_l)} lines) ===")
        tail_start = max(0, len(prev_l) - seam_lines)
        print(f"--- End of {prev_f.name} (lines {tail_start + 1}..{len(prev_l)}) ---")
        for ln_no in range(tail_start + 1, len(prev_l) + 1):
            print(f"{ln_no:5d}: {prev_l[ln_no - 1]}")
        head_end = min(len(next_l), seam_lines)
        print(f"--- Start of {next_f.name} (lines 1..{head_end}) ---")
        for ln_no in range(1, head_end + 1):
            print(f"{ln_no:5d}: {next_l[ln_no - 1]}")

    example = ",".join(f"{len(batch_lines[i])}:1" for i in range(len(files) - 1))
    print(
        f'\n[fetch_lecture] To stitch deterministically, run with --stitch --cuts "<end_prev>:<start_next>,..."\n'
        f'  (1-based inclusive line numbers per seam; e.g. --cuts "{example}")'
    )


def _parse_cut_specs(
    cuts_str: str | None,
    batch_lines: list[list[str]],
    files: list[Path],
) -> list[tuple[int, int]]:
    """Return [(start_line_1based, end_line_1based), ...] inclusive bounds for each batch."""
    n = len(files)
    starts = [1] * n
    ends = [len(lines) for lines in batch_lines]

    if n == 1:
        return [(1, len(batch_lines[0]))]

    if cuts_str is None:
        # Auto-trim overlapping leading timestamp blocks whose timestamp <= previous batch's last timestamp
        for i in range(n - 1):
            prev_ts = None
            for ln in reversed(batch_lines[i]):
                m = TS_LINE_RE.match(ln)
                if m:
                    prev_ts = parse_time(m.group(1))
                    if prev_ts is not None:
                        break
            if prev_ts is None:
                continue
            next_start = 1
            for ln_idx, ln in enumerate(batch_lines[i + 1], start=1):
                m = TS_LINE_RE.match(ln)
                if m:
                    t = parse_time(m.group(1))
                    if t is not None and t > prev_ts:
                        next_start = ln_idx
                        break
            starts[i + 1] = next_start
            if next_start > 1:
                print(
                    f"[stitch] Auto-seam {i + 1} ({files[i].name} -> {files[i + 1].name}): "
                    f"skipped leading overlap lines 1..{next_start - 1} of {files[i + 1].name}"
                )
        return list(zip(starts, ends))

    parts = [p.strip() for p in cuts_str.split(",") if p.strip() != ""]
    if len(parts) != n - 1:
        sys.exit(
            f"Error: --cuts requires exactly {n - 1} comma-separated seam spec(s) "
            f"for {n} batches (got {len(parts)}). Format: <end_prev>:<start_next>."
        )

    for i, spec in enumerate(parts):
        if ":" not in spec:
            sys.exit(
                f"Error: Invalid seam spec '{spec}' at seam {i + 1}. "
                "Expected '<end_prev>:<start_next>' (either side may be empty)."
            )
        end_s, start_s = [s.strip() for s in spec.split(":", 1)]
        if end_s:
            try:
                ends[i] = int(end_s)
            except ValueError:
                sys.exit(f"Error: Non-integer end line '{end_s}' at seam {i + 1}.")
        if start_s:
            try:
                starts[i + 1] = int(start_s)
            except ValueError:
                sys.exit(f"Error: Non-integer start line '{start_s}' at seam {i + 1}.")

    for i, f in enumerate(files):
        total = len(batch_lines[i])
        if total == 0:
            continue
        if not (1 <= starts[i] <= ends[i] <= total):
            sys.exit(
                f"Error: Invalid line range [{starts[i]}..{ends[i]}] for {f.name} "
                f"(file has {total} lines)."
            )

    return list(zip(starts, ends))


def stitch_batch_files(
    batches_dir: Path,
    out_transcript: Path,
    cuts_str: str | None = None,
) -> Path:
    """Deterministically concatenate batch_*.txt files using 1-based inclusive seam cuts."""
    files = list_batch_files(batches_dir)
    if not files:
        sys.exit(f"Error: No batch_*.txt files found in {batches_dir}")

    batch_lines = [f.read_text(encoding="utf-8", errors="replace").splitlines() for f in files]
    ranges = _parse_cut_specs(cuts_str, batch_lines, files)

    stitched_segments: list[str] = []
    for f, lines, (start_ln, end_ln) in zip(files, batch_lines, ranges):
        sliced = lines[start_ln - 1 : end_ln] if lines else []
        text = "\n".join(sliced).strip()
        if text:
            stitched_segments.append(text)
        print(
            f"[stitch] {f.name}: kept lines {start_ln}..{end_ln} / {len(lines)}"
        )

    out_transcript.parent.mkdir(parents=True, exist_ok=True)
    out_transcript.write_text("\n\n".join(stitched_segments) + "\n", encoding="utf-8")
    print(f"[stitch] Wrote stitched transcript -> {out_transcript}")
    return out_transcript


def verify_transcript_file(
    transcript_path: Path,
    meta_path: Path,
    chunks_manifest_path: Path | None = None,
    allow_gaps: bool = False,
) -> bool:
    """Validate transcript monotonicity, bounds against lecture_meta.json,
    and per-chunk coverage (including explicit [No speech] markers) against
    audio_chunks/chunks_manifest.json."""
    if not transcript_path.exists():
        print(f"[verify] Error: Transcript file not found: {transcript_path}")
        return False

    lines = transcript_path.read_text(encoding="utf-8", errors="replace").splitlines()
    timestamps: list[float] = []
    no_speech_timestamps: list[float] = []
    non_monotonic: list[tuple[str, str]] = []
    pending_ts: float | None = None

    for line in lines:
        m = TS_LINE_RE.match(line)
        if m:
            ts = parse_time(m.group(1))
            if ts is None:
                continue
            if timestamps and ts < timestamps[-1]:
                non_monotonic.append((format_ts(timestamps[-1]), format_ts(ts)))
            timestamps.append(ts)
            inline = m.group(3).strip()
            if NO_SPEECH_RE.search(inline):
                no_speech_timestamps.append(ts)
                pending_ts = None
            elif inline:
                pending_ts = None
            else:
                pending_ts = ts
        elif pending_ts is not None:
            stripped = line.strip()
            if stripped:
                if NO_SPEECH_RE.search(stripped):
                    no_speech_timestamps.append(pending_ts)
                pending_ts = None

    if not timestamps:
        print(f"[verify] Error: No [HH:MM:SS] or [MM:SS] timestamps found in {transcript_path}")
        return False

    gaps = [
        (timestamps[i] - timestamps[i - 1], timestamps[i - 1], timestamps[i])
        for i in range(1, len(timestamps))
    ]
    max_gap_info = max(gaps, key=lambda x: x[0]) if gaps else (0.0, timestamps[0], timestamps[0])
    max_gap = max_gap_info[0]

    ns_info = f" | [No speech]: {len(no_speech_timestamps)}" if no_speech_timestamps else ""
    print(
        f"[verify] Transcript blocks: {len(timestamps)} | "
        f"Span: {format_ts(timestamps[0])}..{format_ts(timestamps[-1])} | "
        f"Max block gap: {int(round(max_gap))}s{ns_info}"
    )

    ok = True
    if non_monotonic:
        print(f"[verify] Error: Non-monotonic timestamps detected: {non_monotonic[:5]}")
        ok = False

    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        target_start = float(meta.get("start_sec", 0.0))
        target_end = float(meta.get("end_sec", 0.0))
        if target_end > target_start:
            if timestamps[0] < target_start - 30.0:
                print(
                    f"[verify] Error: First timestamp {format_ts(timestamps[0])} precedes "
                    f"target start {format_ts(target_start)} by >30s."
                )
                ok = False
            if timestamps[-1] > target_end + 30.0:
                print(
                    f"[verify] Error: Last timestamp {format_ts(timestamps[-1])} exceeds "
                    f"target end {format_ts(target_end)} by >30s (likely timestamp drift)."
                )
                ok = False
            if (timestamps[0] - target_start) > 120.0:
                print(
                    f"[verify] Warning: First timestamp {format_ts(timestamps[0])} is >2m after "
                    f"target start {format_ts(target_start)}"
                )
            if (target_end - timestamps[-1]) > 150.0:
                print(
                    f"[verify] Warning: Last timestamp {format_ts(timestamps[-1])} is >2.5m before "
                    f"target end {format_ts(target_end)}"
                )

    # Cross-check against chunks_manifest.json to catch accidentally dropped chunks
    if chunks_manifest_path and chunks_manifest_path.exists():
        try:
            c_data = json.loads(chunks_manifest_path.read_text(encoding="utf-8"))
            chunks_list = c_data.get("chunks", [])
            overlap = float(c_data.get("overlap_sec", 10.0))
            margin = overlap + 5.0
            missing_chunks: list[str] = []
            for idx_ch, ch in enumerate(chunks_list):
                c_start = float(ch["start_sec"])
                c_end = float(ch["end_sec"])
                # Check the non-overlapping interior so boundary timestamps from adjacent
                # chunks cannot mask a completely dropped chunk; explicit [No speech] markers
                # anchored at [c_start - 2.0, c_end] count as covered.
                inner_start = c_start + (margin if idx_ch > 0 else 0.0)
                inner_end = c_end - (margin if idx_ch < len(chunks_list) - 1 else 0.0)
                if (inner_end - inner_start) < 45.0:
                    continue
                covered = any(inner_start <= ts <= inner_end for ts in timestamps) or any(
                    (c_start - 2.0) <= ns_ts <= c_end for ns_ts in no_speech_timestamps
                )
                if not covered:
                    missing_chunks.append(
                        f"chunk_{ch['chunk_id']:02d} ({ch['start_str']}..{ch['end_str']})"
                    )
            if missing_chunks:
                label = "Warning" if allow_gaps else "Error"
                print(
                    f"[verify] {label}: {len(missing_chunks)} audio chunk(s) have ZERO transcript "
                    f"timestamps: {', '.join(missing_chunks[:5])}"
                )
                if not allow_gaps:
                    print(
                        "[verify] Re-check whether a transcription batch was dropped, mark truly silent "
                        "chunks with '[HH:MM:SS] [No speech]', or re-run with --allow-gaps."
                    )
                    ok = False
        except Exception as exc:
            print(f"[verify] Warning: Could not read {chunks_manifest_path}: {exc}")

    large_gaps = [g for g in gaps if g[0] > 180.0]
    if large_gaps:
        formatted = ", ".join(
            f"{format_ts(a)}->{format_ts(b)} ({int(round(dt))}s)" for dt, a, b in large_gaps[:5]
        )
        print(f"[verify] Warning: Large timestamp gap(s) (>180s): {formatted}")

    return ok


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="Download lecture (1080p + audio) and prepare overlapping audio chunks for AI transcription."
    )
    parser.add_argument("source", nargs="?", default=None, help="YouTube URL or path to a local video file")
    parser.add_argument("--out", required=True, help="Working directory (e.g., <lecture_dir>/work)")
    parser.add_argument("--start-time", default=None, help="Lecture start timestamp (HH:MM:SS, MM:SS, or sec)")
    parser.add_argument("--end-time", default=None, help="Lecture end timestamp (HH:MM:SS, MM:SS, or sec)")
    parser.add_argument("--cookies", default=None, help="Path to Netscape cookies.txt file")
    parser.add_argument("--cookies-from-browser", default=None, help="Browser name for yt-dlp cookies")
    parser.add_argument("--chunk-sec", type=float, default=300.0, help="Audio chunk length in seconds (default: 300)")
    parser.add_argument("--overlap-sec", type=float, default=10.0, help="Overlap between chunks in seconds (default: 10)")
    parser.add_argument("--bitrate", default="24k", help="Mono MP3 bitrate for audio chunks (default: 24k)")
    parser.add_argument("--workers", type=int, default=None, help="Parallel workers for audio chunk extraction")
    parser.add_argument("--skip-chunks", action="store_true", help="Download/ingest video only without splitting audio")
    parser.add_argument("--overwrite", action="store_true", help="Re-download video even if lecture.mp4 exists")
    parser.add_argument("--verify-transcript", default=None, help="Validate an AI transcript file")
    parser.add_argument("--allow-gaps", action="store_true", help="Allow uncovered 5-min chunks (e.g. silent mid-lecture breaks) during verification")
    parser.add_argument("--cleanup-chunks", action="store_true", help="Selectively remove temporary chunk_*.mp3 & chunks_manifest.json (keeps lecture.mp4)")
    parser.add_argument("--batches-dir", default=None, help="Directory with batch_*.txt files (default: <out>/transcript_batches)")
    parser.add_argument("--inspect-seams", action="store_true", help="Print numbered overlap seam lines (default 15 per side) for all batch_*.txt files")
    parser.add_argument("--seam-lines", type=int, default=15, help="Lines to show on each side of a seam in --inspect-seams (default: 15)")
    parser.add_argument("--stitch", nargs="?", const="__DEFAULT__", default=None, help="Deterministically stitch batch_*.txt into transcript_ai.txt (or given path) and verify")
    parser.add_argument("--cuts", default=None, help="Comma-separated seam cut specs '<end_prev>:<start_next>' (1-based inclusive) for --stitch")
    parser.add_argument("--render-pdf", default=None, help="Render an attached PDF (handwritten notes / slides / Zoom board) into --out as PNGs")
    parser.add_argument("--pdf-dpi", type=int, default=150, help="DPI for --render-pdf (default: 150)")
    parser.add_argument("--pdf-prefix", default="page", help="Filename prefix for --render-pdf PNGs (default: page)")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    chunks_dir = out_dir / "audio_chunks"
    batches_dir = Path(args.batches_dir) if args.batches_dir else (out_dir / "transcript_batches")
    meta_path = out_dir / "lecture_meta.json"

    # Step 0 unified PDF rendering mode
    if args.render_pdf:
        pages = render_pdf_pages(
            pdf_path=Path(args.render_pdf),
            out_dir=out_dir,
            dpi=args.pdf_dpi,
            prefix=args.pdf_prefix,
        )
        print(f"[fetch_lecture] Rendered {len(pages)} PDF page(s) to {out_dir.resolve()}:")
        for p in pages:
            print(f"  {p.resolve()}")
        return

    # Step 2 seam inspection mode
    if args.inspect_seams:
        inspect_batch_seams(batches_dir, seam_lines=max(1, args.seam_lines))
        return

    # Step 2 deterministic stitch + verify (+ optional chunk cleanup) mode
    if args.stitch is not None:
        out_transcript = (
            (out_dir / "transcript_ai.txt") if args.stitch == "__DEFAULT__" else Path(args.stitch)
        )
        stitch_batch_files(batches_dir, out_transcript, cuts_str=args.cuts)
        verified = verify_transcript_file(
            out_transcript,
            meta_path,
            chunks_manifest_path=chunks_dir / "chunks_manifest.json",
            allow_gaps=args.allow_gaps,
        )
        if not verified:
            sys.exit("Error: Stitched transcript validation failed. Temporary audio chunks were NOT deleted.")
        if args.cleanup_chunks:
            removed = cleanup_audio_chunks_dir(chunks_dir)
            if removed:
                print(f"[fetch_lecture] Deleted {removed} temporary audio chunk file(s) from: {chunks_dir}")
            else:
                print(f"[fetch_lecture] No temporary audio chunk files found in: {chunks_dir}")
            print(f"[fetch_lecture] Video (with audio) remains retained at: {out_dir / 'lecture.mp4'}")
        return

    # Verification / cleanup mode after AI transcription completes
    if args.verify_transcript or args.cleanup_chunks:
        if args.verify_transcript:
            verified = verify_transcript_file(
                Path(args.verify_transcript),
                meta_path,
                chunks_manifest_path=chunks_dir / "chunks_manifest.json",
                allow_gaps=args.allow_gaps,
            )
            if not verified:
                sys.exit("Error: Transcript validation failed. Temporary audio chunks were NOT deleted.")
        if args.cleanup_chunks:
            removed = cleanup_audio_chunks_dir(chunks_dir)
            if removed:
                print(f"[fetch_lecture] Deleted {removed} temporary audio chunk file(s) from: {chunks_dir}")
            else:
                print(f"[fetch_lecture] No temporary audio chunk files found in: {chunks_dir}")
            print(f"[fetch_lecture] Video (with audio) remains retained at: {out_dir / 'lecture.mp4'}")
        return

    if not args.source:
        sys.exit(
            "Error: Provide a YouTube URL or local video path "
            "(or use --render-pdf / --inspect-seams / --stitch / --verify-transcript / --cleanup-chunks)."
        )

    prev_meta: dict = {}
    if meta_path.exists():
        try:
            prev_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:
            prev_meta = {}

    cookies_warnings: list[str] = []
    reused_video = False
    src_path = Path(args.source)
    if src_path.exists():
        video_path = link_or_copy_local_video(src_path, out_dir / "lecture.mp4")
    else:
        reused_video = (out_dir / "lecture.mp4").exists() and not args.overwrite
        video_path, cookies_warnings = download_video(
            args.source, out_dir, args.cookies, args.cookies_from_browser, overwrite=args.overwrite
        )

    if reused_video and not cookies_warnings and prev_meta.get("cookies_warning"):
        cookies_warnings = list(prev_meta.get("cookies_warning_details") or ["Previous download reported cookies warning"])
        cookies_warning_flag = True
    else:
        cookies_warning_flag = bool(cookies_warnings)

    info = probe_video_info(video_path, info_json_path=out_dir / "lecture.info.json")
    full_duration = float(info["duration"])

    start_sec = parse_time(args.start_time) or 0.0
    end_sec_req = parse_time(args.end_time)
    effective_end = (
        min(end_sec_req, full_duration)
        if (end_sec_req and full_duration > 0)
        else (end_sec_req or full_duration)
    )
    if effective_end <= start_sec:
        sys.exit(f"Error: Invalid time range {start_sec}s..{effective_end}s (video duration {full_duration:.1f}s).")

    chunks_manifest: Path | None = None
    if not args.skip_chunks:
        chunks_manifest = extract_audio_chunks(
            video_path=video_path,
            chunks_dir=chunks_dir,
            start_sec=start_sec,
            end_sec=effective_end,
            chunk_sec=args.chunk_sec,
            overlap_sec=args.overlap_sec,
            bitrate=args.bitrate,
            workers=args.workers,
        )

    meta = {
        "source": args.source,
        "video_path": str(video_path.resolve()),
        "full_duration_sec": round(full_duration, 2),
        "start_sec": round(start_sec, 2),
        "end_sec": round(effective_end, 2),
        "range_str": f"{format_ts(start_sec)}..{format_ts(effective_end)}",
        "chunks_manifest": str(chunks_manifest.resolve()) if chunks_manifest else None,
        "cookies_warning": cookies_warning_flag,
        "cookies_warning_details": cookies_warnings[:5],
    }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[fetch_lecture] Saved metadata to {meta_path}")
    print(f"[fetch_lecture] Video (with audio) retained at: {video_path}")


if __name__ == "__main__":
    main()
