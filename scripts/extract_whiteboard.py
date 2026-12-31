#!/usr/bin/env python3
"""Cross-platform static-camera whiteboard keyframe extractor (whiteboard-optimized):
- Fast ffprobe keyframe-density pre-check + streaming Pass-1 decoding (low RAM)
- True passthrough I-frame decoding (-skip_frame nokey -fps_mode passthrough) -> 10-25x faster Pass 1
- Lecture-wide bare-whiteboard BGR model rejects BOTH dark clothing and bright white shirts
- Color-aware min(R,G,B) Black-Hat stroke detection with lecturer-blob masking & auto-ROI
- Midpoint window timestamps + persistent pre-erasure verification + exact onset refinement
- Parallel Pass-2 full-res reconstruction with smooth occlusion rejection & 4:4:4 JPEG."""

from __future__ import annotations

import argparse
from bisect import bisect_left
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Iterator

import cv2
import numpy as np

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from common import (
    clean_whiteboard_median,
    configure_utf8_stdio,
    fast_uint8_median,
    format_ts,
    jpeg_high_quality_params,
    load_transcript,
    parse_norm_rect,
    parse_time,
    probe_video_info,
    read_exact,
    read_window_ffmpeg,
    read_window_opencv,
    save_image,
)

SHOWINFO_PTS_RE = re.compile(r"pts_time:\s*([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)")
SHOWINFO_FRAME_RE = re.compile(r"Parsed_showinfo.*\bn:\s*\d+")

_FFMPEG_PASSTHROUGH_FLAG: list[str] | None = None


def get_ffmpeg_passthrough_flag(ffmpeg_bin: str) -> list[str]:
    """Detect whether ffmpeg supports -fps_mode passthrough (5.1+) or needs legacy -vsync 0."""
    global _FFMPEG_PASSTHROUGH_FLAG
    if _FFMPEG_PASSTHROUGH_FLAG is not None:
        return list(_FFMPEG_PASSTHROUGH_FLAG)
    try:
        res = subprocess.run(
            [ffmpeg_bin, "-hide_banner", "-h", "full"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5.0,
        )
        if "-fps_mode" in res.stdout:
            _FFMPEG_PASSTHROUGH_FLAG = ["-fps_mode", "passthrough"]
        else:
            _FFMPEG_PASSTHROUGH_FLAG = ["-vsync", "0"]
    except Exception:
        _FFMPEG_PASSTHROUGH_FLAG = ["-fps_mode", "passthrough"]
    return list(_FFMPEG_PASSTHROUGH_FLAG)


def extract_whiteboard_ink_mask(
    min_ch: np.ndarray,
    kernel: np.ndarray,
    thresh: int = 18,
) -> np.ndarray:
    """Isolate thin whiteboard marker strokes via morphological Black-Hat on min(R,G,B).
    Wide solid objects (lecturer clothing, hair, shadows) evaluate to ~0."""
    strokes = cv2.morphologyEx(min_ch, cv2.MORPH_BLACKHAT, kernel)
    return (strokes > thresh).astype(np.uint8)


def pack_mask(mask: np.ndarray) -> np.ndarray:
    return np.packbits(mask.ravel())


def unpack_mask(packed: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    return np.unpackbits(packed)[: shape[0] * shape[1]].reshape(shape)


def probe_keyframe_gap(video_path: Path, eff_start: float, eff_end: float) -> float | None:
    """Fast container-level ffprobe check of average I-frame spacing (no video decoding)."""
    ffprobe_bin = shutil.which("ffprobe")
    if not ffprobe_bin:
        return None
    span = min(90.0, max(15.0, eff_end - eff_start))
    cmd = [
        ffprobe_bin,
        "-v", "error",
        "-select_streams", "v:0",
        "-read_intervals", f"{eff_start:.2f}%+{span:.2f}",
        "-show_entries", "packet=pts_time,flags",
        "-of", "csv=p=0",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0 or not res.stdout.strip():
        return None

    k_times: list[float] = []
    for line in res.stdout.splitlines():
        parts = line.strip().split(",")
        if len(parts) < 2:
            continue
        pts_s, flags = parts[0].strip(), parts[1].strip()
        if "K" not in flags or not pts_s or pts_s == "N/A":
            continue
        try:
            t = float(pts_s)
        except ValueError:
            continue
        if (eff_start - 15.0) <= t <= (eff_start + span + 15.0):
            k_times.append(t)

    if len(k_times) < 2:
        return None
    k_times.sort()
    gaps = [k_times[i] - k_times[i - 1] for i in range(1, len(k_times)) if k_times[i] > k_times[i - 1]]
    if not gaps:
        return None
    return float(np.mean(gaps))


def stream_pass1_ffmpeg_keyscan(
    video_path: Path,
    eff_start: float,
    eff_end: float,
    stream_start_time: float,
    sample_fps: float,
    out_w: int,
    out_h: int,
) -> Iterator[tuple[float, np.ndarray]]:
    """Stream unique decoded I-frames (BGR24) with exact PTS via ffmpeg
    (-discard nokey + -skip_frame nokey + -fps_mode passthrough + showinfo).
    Passing -discard nokey drops non-keyframe packets at the demuxer level
    (crucial for VP9/AV1 where -skip_frame nokey alone decodes every frame),
    and -fps_mode passthrough keeps stdout frames 1:1 with showinfo stderr lines."""
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return

    frame_bytes = out_w * out_h * 3
    min_dt = 0.85 / max(sample_fps, 0.05)
    passthrough_args = get_ffmpeg_passthrough_flag(ffmpeg_bin)
    use_pipe_meta = os.name != "nt" and Path("/dev/fd").exists()

    if use_pipe_meta:
        r_fd, w_fd = os.pipe()
        vf_str = (
            f"scale={out_w}:{out_h}:flags=area,"
            f"metadata=mode=add:key=k:value=1,"
            f"metadata=mode=print:file=/dev/fd/{w_fd}:direct=true"
        )
        loglevel = "error"
    else:
        r_fd, w_fd = -1, -1
        vf_str = f"scale={out_w}:{out_h}:flags=area,showinfo"
        loglevel = "info"

    cmd = [
        ffmpeg_bin,
        "-nostdin",
        "-hide_banner",
        "-loglevel", loglevel,
        "-threads", "0",
        "-discard", "nokey",
        "-skip_frame", "nokey",
    ]
    if eff_start > 0.0:
        cmd.extend(["-ss", f"{eff_start:.3f}"])
    cmd.extend([
        "-copyts",
        "-i", str(video_path),
        "-to", f"{eff_end + stream_start_time + 1.0:.3f}",
        "-an", "-sn", "-dn",
        "-vf", vf_str,
        *passthrough_args,
        "-f", "rawvideo",
        "-pix_fmt", "bgr24",
        "pipe:1",
    ])

    popen_kwargs: dict = {"stdout": subprocess.PIPE, "stderr": subprocess.PIPE}
    if use_pipe_meta:
        popen_kwargs["pass_fds"] = (w_fd,)
    proc = subprocess.Popen(cmd, **popen_kwargs)
    if use_pipe_meta:
        os.close(w_fd)
    assert proc.stdout is not None and proc.stderr is not None

    pts_q: queue.Queue[float | None] = queue.Queue()
    err_tail: deque[str] = deque(maxlen=20)

    def _read_pts_pipe() -> None:
        try:
            with os.fdopen(r_fd, "r", encoding="utf-8", errors="replace") as f:
                for raw_line in f:
                    line = raw_line.strip()
                    if line.startswith("frame:"):
                        m = SHOWINFO_PTS_RE.search(line)
                        if m:
                            pts_q.put(float(m.group(1)) - stream_start_time)
                        else:
                            pts_q.put(float("nan"))
        finally:
            pts_q.put(None)

    def _read_stderr() -> None:
        assert proc.stderr is not None
        try:
            for raw_line in proc.stderr:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not use_pipe_meta and SHOWINFO_FRAME_RE.search(line):
                    m = SHOWINFO_PTS_RE.search(line)
                    if m:
                        pts_q.put(float(m.group(1)) - stream_start_time)
                    else:
                        pts_q.put(float("nan"))
                elif line:
                    err_tail.append(line)
        finally:
            if not use_pipe_meta:
                pts_q.put(None)

    pts_thread = (
        threading.Thread(target=_read_pts_pipe, daemon=True) if use_pipe_meta else None
    )
    stderr_thread = threading.Thread(target=_read_stderr, daemon=True)
    if pts_thread is not None:
        pts_thread.start()
    stderr_thread.start()

    last_yield_t = -1e9
    try:
        while True:
            raw = read_exact(proc.stdout, frame_bytes)
            if len(raw) < frame_bytes:
                break
            try:
                pts = pts_q.get(timeout=15.0)
            except queue.Empty:
                pts = None
            if pts is None:
                break
            if math.isnan(pts):
                continue
            if pts < eff_start - 0.5:
                continue
            if pts > eff_end + 0.5:
                break
            if (pts - last_yield_t) < min_dt:
                continue

            bgr = np.frombuffer(raw, dtype=np.uint8).reshape((out_h, out_w, 3))
            last_yield_t = pts
            yield max(eff_start, min(eff_end, pts)), bgr
    finally:
        proc.stdout.close()
        if proc.poll() is None:
            proc.terminate()
        if pts_thread is not None:
            pts_thread.join(timeout=2.0)
        stderr_thread.join(timeout=2.0)
        proc.stderr.close()
        try:
            proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def stream_pass1_ffmpeg_full(
    video_path: Path,
    eff_start: float,
    eff_end: float,
    sample_fps: float,
    out_w: int,
    out_h: int,
) -> Iterator[tuple[float, np.ndarray]]:
    """Stream uniform-rate decoded BGR24 frames via multithreaded ffmpeg."""
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return

    span_sec = eff_end - eff_start
    frame_bytes = out_w * out_h * 3

    cmd = [
        ffmpeg_bin,
        "-nostdin",
        "-hide_banner",
        "-loglevel", "error",
        "-threads", "0",
    ]
    if sample_fps <= 2.0:
        cmd.extend(["-skip_frame", "noref"])
    if eff_start > 0.0:
        cmd.extend(["-ss", f"{eff_start:.3f}"])
    cmd.extend([
        "-i", str(video_path),
        "-t", f"{span_sec:.3f}",
        "-an", "-sn", "-dn",
        "-vf", f"fps={sample_fps}:start_time=0,scale={out_w}:{out_h}:flags=area",
        "-f", "rawvideo",
        "-pix_fmt", "bgr24",
        "pipe:1",
    ])

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdout is not None and proc.stderr is not None

    idx = 0
    try:
        while True:
            raw = read_exact(proc.stdout, frame_bytes)
            if len(raw) < frame_bytes:
                break
            bgr = np.frombuffer(raw, dtype=np.uint8).reshape((out_h, out_w, 3))
            t_sec = min(eff_end, eff_start + (idx / sample_fps))
            idx += 1
            yield t_sec, bgr
    finally:
        proc.stdout.close()
        proc.stderr.read()
        proc.stderr.close()
        proc.wait()


def stream_pass1_opencv(
    video_path: Path,
    eff_start: float,
    eff_end: float,
    fps: float,
    sample_fps: float,
    out_w: int,
    out_h: int,
) -> Iterator[tuple[float, np.ndarray]]:
    """Fallback streaming OpenCV Pass-1 scanner."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    start_frame = max(0, int(round(eff_start * fps)))
    end_frame = min(total_frames, int(round(eff_end * fps)))
    frame_stride = max(1, int(round(fps / sample_fps)))

    if start_frame > 0:
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        idx = int(round(cap.get(cv2.CAP_PROP_POS_FRAMES)))
    else:
        idx = 0

    try:
        while idx <= end_frame:
            if not cap.grab():
                break
            if idx >= start_frame and (idx - start_frame) % frame_stride == 0:
                ok, frame = cap.retrieve()
                if not ok:
                    break
                small = cv2.resize(frame, (out_w, out_h), interpolation=cv2.INTER_AREA)
                yield idx / fps, small
            idx += 1
    finally:
        cap.release()


def collect_streaming_snapshots(
    frame_iter: Iterator[tuple[float, np.ndarray]],
    eff_start: float,
    eff_end: float,
    rx1: int,
    ry1: int,
    rx2: int,
    ry2: int,
    window_sec: float,
    step_sec: float,
    ink_thresh: int,
    mode_label: str,
) -> tuple[
    list[float],
    list[tuple[float, float]],
    list[np.ndarray],
    list[np.ndarray],
    list[np.ndarray],
    list[float],
    list[np.ndarray],
    tuple[int, int],
    tuple[int, int],
    int,
]:
    """Consume Pass-1 BGR stream in constant RAM, emitting:
    - packed snapshot ink masks (at ROI resolution),
    - small closed BGR maps of the ROI (for lecturer-blob masking & occlusion checks),
    - small closed full-frame BGR maps (to build the lecture-wide bare-whiteboard reference for Pass 2),
    - lightweight per-frame packed small ink masks (for exact pre-erasure onset refinement)."""
    roi_h, roi_w = ry2 - ry1, rx2 - rx1
    small_w = 160
    small_h = max(2, int(round(roi_h * (small_w / max(roi_w, 1)))))
    stroke_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    close_small_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))

    span_sec = max(1.0, eff_end - eff_start)
    print(
        f"[extract_whiteboard] Pass 1 ({mode_label}) scanning "
        f"{format_ts(eff_start)}..{format_ts(eff_end)}...",
        flush=True,
    )

    t0 = time.monotonic()
    last_log = t0

    win_min_buf: deque[tuple[float, np.ndarray]] = deque()
    win_bgr_small_buf: deque[tuple[float, np.ndarray]] = deque()
    win_full_bgr_small_buf: deque[tuple[float, np.ndarray]] = deque()

    snap_times: list[float] = []
    snap_bounds: list[tuple[float, float]] = []
    snap_packed: list[np.ndarray] = []
    snap_closed_roi_small: list[np.ndarray] = []
    snap_closed_full_small: list[np.ndarray] = []

    frame_times: list[float] = []
    frame_ink_small: list[np.ndarray] = []

    next_emit_t = eff_start + window_sec
    frame_count = 0
    has_custom_roi: bool | None = None
    full_small_h: int | None = None

    def emit_window() -> None:
        if not win_min_buf:
            return
        t_first = win_min_buf[0][0]
        t_last = win_min_buf[-1][0]

        stack_min = np.stack([f for _, f in win_min_buf], axis=0)
        med_min = fast_uint8_median(stack_min)
        ink = extract_whiteboard_ink_mask(med_min, stroke_kernel, thresh=ink_thresh)

        stack_roi_bgr = np.stack([f for _, f in win_bgr_small_buf], axis=0)
        med_roi_bgr = fast_uint8_median(stack_roi_bgr)
        closed_roi_bgr = cv2.morphologyEx(med_roi_bgr, cv2.MORPH_CLOSE, close_small_kernel)

        # Midpoint timestamp eliminates the ~12s right-edge lag in erasure detection
        snap_times.append(0.5 * (t_first + t_last))
        snap_bounds.append((t_first, t_last))
        snap_packed.append(pack_mask(ink))
        snap_closed_roi_small.append(closed_roi_bgr)

        if has_custom_roi:
            stack_full_bgr = np.stack([f for _, f in win_full_bgr_small_buf], axis=0)
            med_full_bgr = fast_uint8_median(stack_full_bgr)
            closed_full_bgr = cv2.morphologyEx(med_full_bgr, cv2.MORPH_CLOSE, close_small_kernel)
            snap_closed_full_small.append(closed_full_bgr)

    for t_sec, full_bgr in frame_iter:
        frame_count += 1
        fh, fw = full_bgr.shape[:2]
        if has_custom_roi is None:
            has_custom_roi = not (rx1 == 0 and ry1 == 0 and rx2 == fw and ry2 == fh)
            full_small_h = max(2, int(round(fh * (small_w / max(fw, 1)))))

        roi_bgr = full_bgr[ry1:ry2, rx1:rx2] if has_custom_roi else full_bgr
        # min(R,G,B) preserves high contrast for blue/red/green/cyan whiteboard markers
        roi_min = np.minimum(np.minimum(roi_bgr[:, :, 0], roi_bgr[:, :, 1]), roi_bgr[:, :, 2])
        roi_bgr_s = cv2.resize(roi_bgr, (small_w, small_h), interpolation=cv2.INTER_AREA)

        win_min_buf.append((t_sec, roi_min))
        win_bgr_small_buf.append((t_sec, roi_bgr_s))
        if has_custom_roi:
            assert full_small_h is not None
            full_bgr_s = cv2.resize(full_bgr, (small_w, full_small_h), interpolation=cv2.INTER_AREA)
            win_full_bgr_small_buf.append((t_sec, full_bgr_s))

        # Store lightweight packed 160x90 ink mask per frame (~1.8 KB) for erasure-onset refinement
        frame_ink = extract_whiteboard_ink_mask(roi_min, stroke_kernel, thresh=ink_thresh)
        small_ink = (
            cv2.resize(frame_ink, (small_w, small_h), interpolation=cv2.INTER_AREA) > 0
        ).astype(np.uint8)
        frame_times.append(t_sec)
        frame_ink_small.append(pack_mask(small_ink))

        # Emit one or more snapshots if the sliding window has reached next_emit_t
        while t_sec >= next_emit_t:
            cutoff = next_emit_t - window_sec
            while len(win_min_buf) > 1 and win_min_buf[0][0] < cutoff:
                win_min_buf.popleft()
                win_bgr_small_buf.popleft()
                if has_custom_roi:
                    win_full_bgr_small_buf.popleft()
            emit_window()
            next_emit_t += step_sec

        # Evict old frames outside the active window
        evict_before = t_sec - window_sec
        while len(win_min_buf) > 3 and win_min_buf[0][0] < evict_before:
            win_min_buf.popleft()
            win_bgr_small_buf.popleft()
            if has_custom_roi:
                win_full_bgr_small_buf.popleft()

        now = time.monotonic()
        if (now - last_log) >= 5.0:
            pct = min(100.0, 100.0 * max(0.0, t_sec - eff_start) / span_sec)
            elapsed = now - t0
            eta = (elapsed / max(pct, 0.5)) * (100.0 - pct)
            print(
                f"  [Pass 1] {format_ts(t_sec)} ({pct:.0f}%) | "
                f"{frame_count} frames, {len(snap_times)} snaps | "
                f"elapsed {elapsed:.0f}s | ETA ~{eta:.0f}s",
                flush=True,
            )
            last_log = now

    # Flush trailing window if not recently emitted
    if win_min_buf and (not snap_bounds or (win_min_buf[-1][0] - snap_bounds[-1][1]) >= step_sec * 0.5):
        emit_window()

    elapsed_total = time.monotonic() - t0
    avg_gap = span_sec / max(frame_count, 1)
    print(
        f"[extract_whiteboard] Pass 1 processed {frame_count} frames -> "
        f"{len(snap_times)} snapshots (avg frame gap {avg_gap:.1f}s) in {elapsed_total:.1f}s.",
        flush=True,
    )
    out_full_small = snap_closed_full_small if has_custom_roi else snap_closed_roi_small
    return (
        snap_times,
        snap_bounds,
        snap_packed,
        snap_closed_roi_small,
        out_full_small,
        frame_times,
        frame_ink_small,
        (roi_h, roi_w),
        (small_h, small_w),
        frame_count,
    )


def refine_erasure_timestamp(
    erased_roi_mask: np.ndarray,
    search_start: float,
    search_end: float,
    fallback_t: float,
    frame_times: list[float],
    frame_ink_small: list[np.ndarray],
    small_shape: tuple[int, int],
) -> float:
    """Locate the exact last frame before the erased strokes started disappearing."""
    small_h, small_w = small_shape
    erased_small = (
        cv2.resize(erased_roi_mask.astype(np.uint8), (small_w, small_h), interpolation=cv2.INTER_AREA)
        > 0
    )
    target_px = int(erased_small.sum())
    if target_px < 12 or not frame_times:
        return fallback_t

    overlaps: list[tuple[float, float]] = []
    start_idx = bisect_left(frame_times, search_start)
    for idx in range(start_idx, len(frame_times)):
        t_f = frame_times[idx]
        if t_f > search_end:
            break
        f_mask = unpack_mask(frame_ink_small[idx], small_shape) > 0
        ov = float((f_mask & erased_small).sum()) / target_px
        overlaps.append((t_f, ov))

    if len(overlaps) < 3:
        return fallback_t

    # Peak ink presence should occur in the earlier part before erasure completes
    first_chunk = overlaps[: max(2, int(len(overlaps) * 0.7))]
    peak_idx = max(range(len(first_chunk)), key=lambda i: first_chunk[i][1])
    peak_ov = first_chunk[peak_idx][1]
    if peak_ov < 0.25:
        return fallback_t

    # Walk forward from peak to find the last frame where >= 85% of the peak ink is still intact
    keep_thresh = 0.85 * peak_ov
    last_intact_t = overlaps[peak_idx][0]
    for t_f, ov in overlaps[peak_idx:]:
        if ov >= keep_thresh:
            last_intact_t = t_f
        elif ov < 0.65 * peak_ov:
            break

    return last_intact_t


def pass1_scan_events(
    video_path: Path,
    start_sec: float,
    end_sec: float | None,
    sample_fps: float,
    window_sec: float,
    step_sec: float,
    erasure_thresh: float,
    add_thresh: float,
    min_gap: float,
    max_gap: float,
    ink_thresh: int,
    board_roi: tuple[float, float, float, float] | None,
    fast_keyscan: bool,
    video_info: dict | None = None,
) -> tuple[
    list[dict],
    float,
    float,
    float,
    int,
    int,
    tuple[float, float, float, float] | None,
    np.ndarray | None,
]:
    info = video_info if video_info is not None else probe_video_info(video_path)
    fps = info["fps"]
    orig_w = info["width"]
    orig_h = info["height"]
    full_duration = info["duration"]
    stream_start_time = info["start_time"]

    eff_start = max(0.0, start_sec)
    eff_end = min(full_duration, end_sec) if (end_sec is not None and end_sec > 0) else full_duration
    if eff_end <= eff_start:
        sys.exit(f"Error: Invalid scan range {eff_start:.1f}s..{eff_end:.1f}s")

    out_w = 640
    out_h = max(2, int(round(orig_h * (out_w / orig_w))))
    out_h -= out_h % 2

    rx1, ry1, rx2, ry2 = 0, 0, out_w, out_h
    if board_roi:
        rx1 = int(round(board_roi[0] * out_w))
        ry1 = int(round(board_roi[1] * out_h))
        rx2 = int(round(board_roi[2] * out_w))
        ry2 = int(round(board_roi[3] * out_h))

    span_sec = eff_end - eff_start
    use_keyscan = fast_keyscan and bool(shutil.which("ffmpeg"))
    if use_keyscan and span_sec >= 30.0:
        est_gap = probe_keyframe_gap(video_path, eff_start, eff_end)
        if est_gap is not None and est_gap > 10.0:
            print(
                f"[extract_whiteboard] ffprobe detected sparse keyframes (avg {est_gap:.1f}s > 10s); "
                f"using full Pass-1 decode directly.",
                flush=True,
            )
            use_keyscan = False

    snap_times: list[float] = []
    snap_bounds: list[tuple[float, float]] = []
    snap_packed: list[np.ndarray] = []
    snap_closed_roi_small: list[np.ndarray] = []
    snap_closed_full_small: list[np.ndarray] = []
    frame_times: list[float] = []
    frame_ink_small: list[np.ndarray] = []
    roi_shape = (ry2 - ry1, rx2 - rx1)
    small_shape = (90, 160)
    frame_count = 0

    if use_keyscan:
        (
            snap_times,
            snap_bounds,
            snap_packed,
            snap_closed_roi_small,
            snap_closed_full_small,
            frame_times,
            frame_ink_small,
            roi_shape,
            small_shape,
            frame_count,
        ) = collect_streaming_snapshots(
            stream_pass1_ffmpeg_keyscan(
                video_path, eff_start, eff_end, stream_start_time, sample_fps, out_w, out_h
            ),
            eff_start,
            eff_end,
            rx1,
            ry1,
            rx2,
            ry2,
            window_sec,
            step_sec,
            ink_thresh,
            "ffmpeg fast keyscan",
        )
        avg_gap = span_sec / max(frame_count, 1)
        if span_sec >= 60.0 and (frame_count < 3 or avg_gap > 12.0):
            print(
                f"[extract_whiteboard] Keyframes too sparse ({frame_count} frames, avg {avg_gap:.1f}s); "
                f"falling back to full Pass-1 decode.",
                flush=True,
            )
            snap_packed = []

    if not snap_packed and shutil.which("ffmpeg"):
        (
            snap_times,
            snap_bounds,
            snap_packed,
            snap_closed_roi_small,
            snap_closed_full_small,
            frame_times,
            frame_ink_small,
            roi_shape,
            small_shape,
            frame_count,
        ) = collect_streaming_snapshots(
            stream_pass1_ffmpeg_full(video_path, eff_start, eff_end, sample_fps, out_w, out_h),
            eff_start,
            eff_end,
            rx1,
            ry1,
            rx2,
            ry2,
            window_sec,
            step_sec,
            ink_thresh,
            "ffmpeg full decode",
        )

    if not snap_packed:
        (
            snap_times,
            snap_bounds,
            snap_packed,
            snap_closed_roi_small,
            snap_closed_full_small,
            frame_times,
            frame_ink_small,
            roi_shape,
            small_shape,
            frame_count,
        ) = collect_streaming_snapshots(
            stream_pass1_opencv(video_path, eff_start, eff_end, fps, sample_fps, out_w, out_h),
            eff_start,
            eff_end,
            rx1,
            ry1,
            rx2,
            ry2,
            window_sec,
            step_sec,
            ink_thresh,
            "OpenCV fallback",
        )

    if not snap_packed:
        sys.exit("Error: No frames could be read in the requested range.")

    # Build lecture-wide bare-whiteboard BGR references via temporal median (immune to BOTH
    # dark clothing and bright white shirts since the lecturer moves across the lecture)
    shared_roi_full = snap_closed_full_small is snap_closed_roi_small
    roi_bg_u8 = fast_uint8_median(np.stack(snap_closed_roi_small, axis=0))
    if shared_roi_full:
        full_bg_bgr = roi_bg_u8 if len(snap_closed_roi_small) >= 3 else None
    else:
        full_bg_bgr = (
            fast_uint8_median(np.stack(snap_closed_full_small, axis=0))
            if len(snap_closed_full_small) >= 3
            else None
        )
    del snap_closed_full_small

    if len(snap_packed) == 1:
        return (
            [{"time": round((eff_start + eff_end) * 0.5, 2), "reason": "single_snapshot"}],
            eff_start,
            eff_end,
            full_duration,
            orig_w,
            orig_h,
            board_roi,
            full_bg_bgr,
        )

    roi_h, roi_w = roi_shape
    small_h, small_w = small_shape
    n_snaps = len(snap_packed)

    roi_bg_bgr_f = roi_bg_u8.astype(np.float32)

    # Exclude permanently dark non-whiteboard surfaces (e.g., black panels below sliding boards)
    bg_luma_small = roi_bg_bgr_f[:, :, 1]
    p80_luma = float(np.percentile(bg_luma_small, 80))
    dark_bg_thresh = max(65.0, min(110.0, 0.52 * p80_luma))
    bright_bg_small = (bg_luma_small >= dark_bg_thresh).astype(np.uint8)
    bright_bg_full = (
        cv2.resize(bright_bg_small, (roi_w, roi_h), interpolation=cv2.INTER_NEAREST) > 0
        if int(bright_bg_small.sum()) >= int(0.15 * bright_bg_small.size)
        else np.ones(roi_shape, dtype=np.bool_)
    )

    # Precompute per-snapshot BGR distance maps to bare board (reused both for lecturer
    # foreground masking below and for min_bgr_dist inside the erasure lookahead loop)
    snap_bg_dist: list[np.ndarray] = [
        np.linalg.norm(closed_roi.astype(np.float32) - roi_bg_bgr_f, axis=2)
        for closed_roi in snap_closed_roi_small
    ]
    del snap_closed_roi_small

    # Build per-snapshot lecturer foreground masks (large blobs only, ignoring dense handwriting)
    fg_dilate_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    min_fg_blob_px = max(40, int(0.006 * small_h * small_w))
    snap_fg_small: list[np.ndarray] = []
    if n_snaps >= 5:
        for diff_small in snap_bg_dist:
            raw_fg = (diff_small > 24.0).astype(np.uint8)
            if np.any(raw_fg):
                n_lbl, lbls, stats, _ = cv2.connectedComponentsWithStats(raw_fg, connectivity=8)
                filtered_fg = np.zeros_like(raw_fg)
                for lbl_i in range(1, n_lbl):
                    if stats[lbl_i, cv2.CC_STAT_AREA] >= min_fg_blob_px:
                        filtered_fg[lbls == lbl_i] = 1
                fg_small = cv2.dilate(filtered_fg, fg_dilate_kernel) if np.any(filtered_fg) else filtered_fg
            else:
                fg_small = raw_fg
            snap_fg_small.append(fg_small)
    else:
        snap_fg_small = [np.zeros(small_shape, dtype=np.uint8) for _ in range(n_snaps)]

    # Mask out lecturer foreground blobs while tracking per-pixel unoccluded counts so permanent
    # room fixtures (board metal frame, wall trim) are still caught even when the lecturer walks past them
    presence = np.zeros(roi_shape, dtype=np.uint16)
    unocc_count = np.zeros(roi_shape, dtype=np.uint16)
    cleaned_packed: list[np.ndarray] = []
    for pk, fg_small in zip(snap_packed, snap_fg_small):
        ink = unpack_mask(pk, roi_shape)
        ink[~bright_bg_full] = 0
        if np.any(fg_small):
            fg_full = cv2.resize(fg_small, (roi_w, roi_h), interpolation=cv2.INTER_NEAREST) > 0
            ink[fg_full] = 0
            unocc_count += (~fg_full).astype(np.uint16)
        else:
            unocc_count += 1
        presence += ink
        cleaned_packed.append(pack_mask(ink))
    snap_packed = cleaned_packed

    fixture_mask = (
        (unocc_count >= max(10, int(n_snaps * 0.5))) & (presence >= (unocc_count * 0.94))
        if n_snaps >= 15
        else np.zeros(roi_shape, dtype=np.bool_)
    )
    if np.any(fixture_mask):
        keep_mask = (~fixture_mask).astype(np.uint8)
        snap_packed = [pack_mask(unpack_mask(pk, roi_shape) & keep_mask) for pk in snap_packed]

    # Automatic active-whiteboard ROI estimation when --board-roi was not passed
    bx1, by1, bx2, by2 = 0, 0, roi_w, roi_h
    detected_roi: tuple[float, float, float, float] | None = board_roi
    if board_roi is None:
        min_pres = max(3, int(n_snaps * 0.03))
        active_ink = (presence >= min_pres) & (~fixture_mask)
        if int(active_ink.sum()) < max(200, int(0.002 * active_ink.size)):
            active_ink = (presence >= 2) & (~fixture_mask)
        if int(active_ink.sum()) >= max(200, int(0.002 * active_ink.size)):
            ys, xs = np.nonzero(active_ink)
            pad_x = int(round(roi_w * 0.04))
            pad_y = int(round(roi_h * 0.04))
            cand_x1 = max(0, int(np.percentile(xs, 2)) - pad_x)
            cand_x2 = min(roi_w, int(np.percentile(xs, 98)) + pad_x)
            cand_y1 = max(0, int(np.percentile(ys, 2)) - pad_y)
            cand_y2 = min(roi_h, int(np.percentile(ys, 98)) + pad_y)
            if (cand_x2 - cand_x1) >= int(roi_w * 0.15) and (cand_y2 - cand_y1) >= int(roi_h * 0.15):
                bx1, by1, bx2, by2 = cand_x1, cand_y1, cand_x2, cand_y2
                detected_roi = (
                    round(bx1 / out_w, 3),
                    round(by1 / out_h, 3),
                    round(bx2 / out_w, 3),
                    round(by2 / out_h, 3),
                )
                print(
                    f"[extract_whiteboard] Auto-detected active board ROI: "
                    f"{detected_roi[0]:.3f},{detected_roi[1]:.3f},{detected_roi[2]:.3f},{detected_roi[3]:.3f}",
                    flush=True,
                )

    jitter_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    lookahead_steps = max(3, int(round(30.0 / max(step_sec, 1.0))))
    erasure_min_gap = max(40.0, min_gap * 0.65)
    same_zone_cooldown = max(80.0, min_gap * 1.3)
    # 5 monitored regions: 3 horizontal columns (zone_0..2) + 2 vertical halves (top, bottom for sliding boards)
    region_names = ("zone_0", "zone_1", "zone_2", "top", "bottom")
    last_zone_erasure_t = [eff_start - same_zone_cooldown] * len(region_names)

    active_board_area = max(1, (bx2 - bx1) * (by2 - by1))
    zone_area = max(1, active_board_area // 3)
    min_zone_ink = max(120, int(zone_area * 0.0035))
    min_removed_ink = max(70, int(zone_area * 0.0018))
    band_erasure_thresh = max(erasure_thresh + 0.08, 0.45)

    # Identify frames with abrupt board-wide ink displacement (e.g., slow ~10s vertical board slides)
    # so milestones/fallbacks never fire mid-slide and produce ghosted medians.
    # Mask frame_ink_small to the active bright whiteboard interior (~fixture_mask) so static room
    # fixtures cannot mask a sliding board.
    slide_times: list[float] = []
    if len(frame_times) >= 2:
        bright_ok_small = (
            (bright_bg_small > 0)
            if int(bright_bg_small.sum()) >= int(0.15 * bright_bg_small.size)
            else np.ones(small_shape, dtype=np.bool_)
        )
        sx1 = max(0, min(small_w - 1, int(round(bx1 * small_w / max(roi_w, 1)))))
        sx2 = max(sx1 + 1, min(small_w, int(round(bx2 * small_w / max(roi_w, 1)))))
        sy1 = max(0, min(small_h - 1, int(round(by1 * small_h / max(roi_h, 1)))))
        sy2 = max(sy1 + 1, min(small_h, int(round(by2 * small_h / max(roi_h, 1)))))
        roi_small_mask = np.zeros(small_shape, dtype=np.bool_)
        roi_small_mask[sy1:sy2, sx1:sx2] = True
        fixture_small = (
            cv2.resize(fixture_mask.astype(np.uint8), (small_w, small_h), interpolation=cv2.INTER_AREA) > 0
            if np.any(fixture_mask)
            else np.zeros(small_shape, dtype=np.bool_)
        )
        slide_valid_small = (bright_ok_small & roi_small_mask & (~fixture_small)).astype(np.uint8)
        if int(slide_valid_small.sum()) < int(0.05 * slide_valid_small.size):
            slide_valid_small = (~fixture_small).astype(np.uint8)

        small_dil_k = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        prev_fi = unpack_mask(frame_ink_small[0], small_shape) & slide_valid_small
        prev_fi_dil = cv2.dilate(prev_fi, small_dil_k)
        prev_fi_cnt = int(prev_fi.sum())
        for fi_idx in range(1, len(frame_times)):
            cur_fi = unpack_mask(frame_ink_small[fi_idx], small_shape) & slide_valid_small
            cur_fi_dil = cv2.dilate(cur_fi, small_dil_k)
            cur_fi_cnt = int(cur_fi.sum())
            if prev_fi_cnt >= 60 and cur_fi_cnt >= 60:
                ov1 = float((prev_fi & cur_fi_dil).sum()) / prev_fi_cnt
                ov2 = float((cur_fi & prev_fi_dil).sum()) / cur_fi_cnt
                if 0.5 * (ov1 + ov2) < 0.55:
                    slide_times.append(0.5 * (frame_times[fi_idx - 1] + frame_times[fi_idx]))
            prev_fi, prev_fi_dil, prev_fi_cnt = cur_fi, cur_fi_dil, cur_fi_cnt

    def is_near_board_slide(t_val: float, half_pad: float = 12.0) -> bool:
        return any(abs(t_val - st) <= half_pad for st in slide_times)

    events: list[dict] = []
    last_saved_t = eff_start - min_gap
    last_saved_mask = np.zeros(roi_shape, dtype=np.uint8)
    last_saved_dil = np.zeros(roi_shape, dtype=np.uint8)

    prev2_dil: np.ndarray | None = None
    prev_mask = unpack_mask(snap_packed[0], roi_shape)
    prev_dil: np.ndarray | None = None
    zone_edges = np.linspace(bx1, bx2, 4, dtype=int)
    by_mid = (by1 + by2) // 2

    # Sliding lookahead cache of (mask, dil) avoids unpacking & dilating each snapshot 6x
    lookahead_cache: deque[tuple[np.ndarray, np.ndarray]] = deque()
    init_end = min(n_snaps, 1 + lookahead_steps)
    for j in range(1, init_end):
        m_j = unpack_mask(snap_packed[j], roi_shape)
        lookahead_cache.append((m_j, cv2.dilate(m_j, jitter_kernel)))

    for k in range(1, n_snaps):
        prev_t = snap_times[k - 1]
        curr_t = snap_times[k]

        # Ensure cache covers [k .. fut_end - 1]
        fut_end = min(n_snaps, k + 1 + lookahead_steps)
        next_cache_idx = k + len(lookahead_cache)
        while next_cache_idx < fut_end:
            m_j = unpack_mask(snap_packed[next_cache_idx], roi_shape)
            lookahead_cache.append((m_j, cv2.dilate(m_j, jitter_kernel)))
            next_cache_idx += 1

        curr_mask, curr_dil = lookahead_cache.popleft()

        # Require erased ink to have been stably present across 2 consecutive snapshots
        # before disappearing (filters out any transient lecturer pose)
        stable_prev = (prev_mask & prev2_dil) if prev2_dil is not None else prev_mask

        if lookahead_cache:
            future_dil = lookahead_cache[0][1].copy()
            for j in range(1, len(lookahead_cache)):
                future_dil |= lookahead_cache[j][1]
        else:
            future_dil = curr_dil

        # Evaluate 3 horizontal columns + 2 vertical halves (top/bottom for sliding boards)
        region_boxes = [
            (by1, by2, int(zone_edges[0]), int(zone_edges[1]), erasure_thresh, min_zone_ink, min_removed_ink),
            (by1, by2, int(zone_edges[1]), int(zone_edges[2]), erasure_thresh, min_zone_ink, min_removed_ink),
            (by1, by2, int(zone_edges[2]), int(zone_edges[3]), erasure_thresh, min_zone_ink, min_removed_ink),
            (by1, by_mid, bx1, bx2, band_erasure_thresh, int(min_zone_ink * 1.5), int(min_removed_ink * 1.5)),
            (by_mid, by2, bx1, bx2, band_erasure_thresh, int(min_zone_ink * 1.5), int(min_removed_ink * 1.5)),
        ]

        # Per-pixel minimum BGR distance to bare board over [k, fut_end):
        # allows the lecturer to still be standing in front of the zone while erasing at k,
        # as long as the erased region is exposed as bare whiteboard within the lookahead window.
        min_bgr_dist = np.min(snap_bg_dist[k:fut_end], axis=0)

        erased_zone = -1
        max_drop = 0.0
        best_erased_full_mask: np.ndarray | None = None

        for z_idx, (ry_a, ry_b, rx_a, rx_b, req_thresh, req_ink, req_rem) in enumerate(region_boxes):
            if (prev_t - last_zone_erasure_t[z_idx]) < same_zone_cooldown:
                continue
            pz = stable_prev[ry_a:ry_b, rx_a:rx_b]
            p_count = int(pz.sum())
            if p_count < req_ink:
                continue

            cdz = curr_dil[ry_a:ry_b, rx_a:rx_b]
            fdz = future_dil[ry_a:ry_b, rx_a:rx_b]
            pers_removed = (pz == 1) & (cdz == 0) & (fdz == 0)
            removed_cnt = int(pers_removed.sum())
            if removed_cnt < req_rem:
                continue

            drop_ratio = removed_cnt / p_count
            if drop_ratio < req_thresh or drop_ratio <= max_drop:
                continue

            # Bare-whiteboard verification across [k, fut_end): rejects prolonged motionless occlusion
            full_removed = np.zeros(roi_shape, dtype=np.uint8)
            full_removed[ry_a:ry_b, rx_a:rx_b] = pers_removed.astype(np.uint8)
            rem_small = (
                cv2.resize(full_removed, (small_w, small_h), interpolation=cv2.INTER_AREA) > 0
            )
            if int(rem_small.sum()) >= 6:
                bare_frac = float(np.mean(min_bgr_dist[rem_small] <= 30.0))
                if bare_frac < 0.60:
                    continue

            max_drop = drop_ratio
            erased_zone = z_idx
            best_erased_full_mask = full_removed

        if erased_zone >= 0 and best_erased_full_mask is not None and (prev_t - last_saved_t) >= erasure_min_gap:
            refined_t = refine_erasure_timestamp(
                erased_roi_mask=best_erased_full_mask,
                search_start=max(eff_start, snap_bounds[k - 1][0]),
                search_end=min(eff_end, snap_bounds[k][1]),
                fallback_t=prev_t,
                frame_times=frame_times,
                frame_ink_small=frame_ink_small,
                small_shape=small_shape,
            )
            # If refined_t landed right inside a vertical board slide, nudge it before the slide
            # started; if that collapses into an already-saved pre-slide keyframe, skip duplicate.
            skip_dup_slide = False
            nearby_slides = [st for st in slide_times if abs(refined_t - st) <= 10.0]
            if nearby_slides:
                earliest_slide = min(nearby_slides)
                nudged_t = earliest_slide - 6.0
                if (nudged_t - last_saved_t) < erasure_min_gap:
                    skip_dup_slide = True
                else:
                    refined_t = max(eff_start, nudged_t)

            if not skip_dup_slide:
                refined_t = max(last_saved_t + 5.0, min(curr_t, refined_t))
                events.append({
                    "time": round(refined_t, 2),
                    "reason": f"pre_erasure_{region_names[erased_zone]}",
                    "drop_ratio": round(max_drop, 3),
                })
                last_saved_t = refined_t
                last_zone_erasure_t[erased_zone] = refined_t
                prev_fg_full = (
                    cv2.resize(snap_fg_small[k - 1], (roi_w, roi_h), interpolation=cv2.INTER_NEAREST) > 0
                )
                updated_mask = np.where(prev_fg_full, last_saved_mask, stable_prev)
                # Clear the erased strokes so new equations written in the cleared zone register cleanly
                updated_mask[best_erased_full_mask > 0] = 0
                last_saved_mask = updated_mask.astype(np.uint8)
                last_saved_dil = cv2.dilate(last_saved_mask, jitter_kernel)
        else:
            if lookahead_cache:
                stable_curr = curr_mask & lookahead_cache[0][1]
            else:
                stable_curr = curr_mask

            sc_roi = stable_curr[by1:by2, bx1:bx2]
            ls_roi = last_saved_mask[by1:by2, bx1:bx2]
            ls_dil_roi = last_saved_dil[by1:by2, bx1:bx2]
            cd_roi = curr_dil[by1:by2, bx1:bx2]

            added_pixels = int(((sc_roi == 1) & (ls_dil_roi == 0)).sum())
            removed_pixels = int(((ls_roi == 1) & (cd_roi == 0)).sum())
            added_frac = added_pixels / active_board_area
            removed_frac = removed_pixels / active_board_area
            time_since = curr_t - last_saved_t

            is_milestone = added_frac >= add_thresh and time_since >= min_gap
            has_visible_change = (
                added_frac >= (add_thresh * 0.25)
                or removed_frac >= 0.0025
                or len(events) == 0
            )
            is_fallback = time_since >= max_gap and has_visible_change

            # Defer milestones/fallbacks while a sliding board is actively moving (wait for it to settle)
            if (is_milestone or is_fallback) and k + 1 < n_snaps and is_near_board_slide(curr_t):
                is_milestone = False
                is_fallback = False

            if is_milestone or is_fallback:
                reason = "content_milestone" if is_milestone else "max_gap_fallback"
                events.append({
                    "time": round(curr_t, 2),
                    "reason": reason,
                    "added_frac": round(added_frac, 4),
                })
                last_saved_t = curr_t
                curr_fg_full = (
                    cv2.resize(snap_fg_small[k], (roi_w, roi_h), interpolation=cv2.INTER_NEAREST) > 0
                )
                # Preserve existing ink behind the lecturer so stepping aside does not cause fake milestones
                last_saved_mask = np.where(curr_fg_full, last_saved_mask, stable_curr).astype(np.uint8)
                last_saved_dil = cv2.dilate(last_saved_mask, jitter_kernel)

        prev2_dil = prev_dil if prev_dil is not None else cv2.dilate(prev_mask, jitter_kernel)
        prev_dil = curr_dil
        prev_mask = curr_mask

    # Emit final_board only if no events yet or board changed since last saved frame
    final_t = snap_times[-1]
    if not events:
        events.append({"time": round(final_t, 2), "reason": "final_board"})
    elif (final_t - events[-1]["time"]) >= 15.0:
        final_mask = unpack_mask(snap_packed[-1], roi_shape)
        final_dil = cv2.dilate(final_mask, jitter_kernel)
        fm_roi = final_mask[by1:by2, bx1:bx2]
        ls_roi = last_saved_mask[by1:by2, bx1:bx2]
        ls_dil_roi = last_saved_dil[by1:by2, bx1:bx2]
        fd_roi = final_dil[by1:by2, bx1:bx2]
        fin_added = int(((fm_roi == 1) & (ls_dil_roi == 0)).sum()) / active_board_area
        fin_removed = int(((ls_roi == 1) & (fd_roi == 0)).sum()) / active_board_area
        if fin_added >= (add_thresh * 0.20) or fin_removed >= 0.0025:
            events.append({"time": round(final_t, 2), "reason": "final_board"})

    counts = Counter(
        "pre_erasure" if e["reason"].startswith("pre_erasure") else e["reason"]
        for e in events
    )
    breakdown = ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))
    print(f"[extract_whiteboard] Selected {len(events)} keyframe events ({breakdown}).", flush=True)
    return events, eff_start, eff_end, full_duration, orig_w, orig_h, detected_roi, full_bg_bgr


def render_clean_keyframe(
    video_path: Path,
    t_sec: float,
    reason: str,
    start_sec: float,
    end_sec: float,
    orig_w: int,
    orig_h: int,
    ffmpeg_threads: int,
    n_samples: int = 7,
    reject_occlusion: bool = True,
    bg_ref_bgr: np.ndarray | None = None,
    board_roi: tuple[float, float, float, float] | None = None,
) -> tuple[np.ndarray, float]:
    """Reconstruct a full-res lecturer-free whiteboard image."""
    if reason.startswith("pre_erasure"):
        # End 3s before refined erasure onset so the eraser never enters the Pass-2 median window
        t_end = max(start_sec, min(end_sec, t_sec - 3.0))
        t_start = max(start_sec, t_end - 16.0)
    elif reason == "final_board":
        t_start = max(start_sec, t_sec - 16.0)
        t_end = min(end_sec, t_sec)
    else:
        t_start = max(start_sec, t_sec - 10.0)
        t_end = min(max(start_sec, end_sec - 0.5), t_sec + 10.0)

    frames = read_window_ffmpeg(
        video_path, t_start, t_end, n_samples, orig_w, orig_h, ffmpeg_threads=ffmpeg_threads
    )
    if not frames:
        frames = read_window_opencv(video_path, t_start, t_end, n_samples)
    if not frames:
        raise RuntimeError(f"Failed to read full-res frames around t={t_sec:.2f}s")

    stack = np.stack(frames, axis=0)
    frames.clear()
    prefer_side = "early" if (reason.startswith("pre_erasure") or reason == "final_board") else "late"
    return clean_whiteboard_median(
        stack,
        reject_occlusion=reject_occlusion,
        bg_ref_bgr=bg_ref_bgr,
        prefer_side=prefer_side,
        board_roi=board_roi,
    )


def align_transcript(
    segments: list[dict], start_t: float, end_t: float, is_last: bool = False
) -> str:
    """Align transcript blocks to [start_t, end_t) without duplicating boundary blocks."""
    texts = []
    for s in segments:
        s_start = float(s["start"])
        s_end = float(s["end"])
        if is_last:
            in_range = s_end > start_t and s_start <= end_t
        else:
            in_range = s_end > start_t and s_start < end_t
        if in_range:
            texts.append(f"[{format_ts(s_start)}]\n{s['text']}")
    return "\n\n".join(texts)


def main() -> None:
    configure_utf8_stdio()
    default_workers = min(4, max(1, os.cpu_count() or 2))

    parser = argparse.ArgumentParser(
        description="Extract clean whiteboard keyframes (static camera, whiteboard-optimized)."
    )
    parser.add_argument("--video", required=True, help="Path to lecture video")
    parser.add_argument("--transcript", default=None, help="Path to transcript_ai.txt (required unless --dry-run)")
    parser.add_argument("--out", required=True, help="Working directory")
    parser.add_argument("--meta", default=None, help="Optional lecture_meta.json path (auto-detected in --out)")
    parser.add_argument("--start-time", default=None, help="Override start time (inherits from meta/transcript if omitted)")
    parser.add_argument("--end-time", default=None, help="Override end time (inherits from meta/transcript if omitted)")
    parser.add_argument("--sample-fps", type=float, default=0.5, help="Pass-1 sampling rate (fps)")
    parser.add_argument("--window-sec", type=float, default=24.0, help="Pass-1 median window (sec)")
    parser.add_argument("--step-sec", type=float, default=6.0, help="Pass-1 sliding step (sec)")
    parser.add_argument("--erasure-thresh", type=float, default=0.35, help="Persistent zone ink drop ratio for erasure (default: 0.35)")
    parser.add_argument("--add-thresh", type=float, default=0.0085, help="Persistent new stroke fraction of active board area (default: 0.0085)")
    parser.add_argument("--pass2-samples", type=int, default=7, help="Frames sampled per keyframe window in Pass 2 (default: 7)")
    parser.add_argument("--ink-thresh", type=int, default=18, help="Black-Hat stroke intensity threshold on min(R,G,B)")
    parser.add_argument("--min-gap", type=float, default=60.0, help="Min seconds between content milestones")
    parser.add_argument("--max-gap", type=float, default=240.0, help="Max seconds without a keyframe (when board changed)")
    parser.add_argument("--board-roi", default=None, help="Optional normalized board region x1,y1,x2,y2 (auto-estimated if omitted)")
    parser.add_argument("--workers", type=int, default=default_workers, help="Parallel workers for Pass 2")
    parser.add_argument("--format", choices=("jpg", "png"), default="jpg", help="Output keyframe image format (default: jpg 4:4:4)")
    parser.add_argument("--no-occlusion-reject", action="store_true", help="Disable lecturer-blob occlusion rejection in Pass 2")
    parser.add_argument("--no-fast-keyscan", action="store_true", help="Disable Pass-1 -skip_frame nokey and decode all frames")
    parser.add_argument("--dry-run", action="store_true", help="Run Pass 1 only and print selected events without rendering images")
    args = parser.parse_args()

    if not args.dry_run and not args.transcript:
        sys.exit("Error: --transcript is required unless --dry-run is specified.")

    video_path = Path(args.video)
    if not video_path.exists():
        sys.exit(f"Error: Video not found: {video_path}")
    out_dir = Path(args.out)
    video_info = probe_video_info(video_path)
    actual_duration = float(video_info["duration"])

    meta_path = Path(args.meta) if args.meta else (out_dir / "lecture_meta.json")
    meta_data = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

    # Ignore stale auto-detected lecture_meta.json if it clearly belongs to a different video
    if meta_data and not args.meta and actual_duration > 0.0:
        meta_dur = float(meta_data.get("full_duration_sec") or 0.0)
        if meta_dur > 0.0 and abs(meta_dur - actual_duration) > 2.5:
            print(
                f"[extract_whiteboard] Warning: Ignoring stale {meta_path} "
                f"(meta duration {format_ts(meta_dur)} != video duration {format_ts(actual_duration)}).",
                flush=True,
            )
            meta_data = {}

    segments: list[dict] = []
    legacy_meta: dict = {}
    transcript_path: Path | None = None
    if args.transcript:
        transcript_path = Path(args.transcript)
        fallback_end = float(meta_data.get("end_sec", 0.0) or actual_duration or 0.0)
        segments, legacy_meta = load_transcript(transcript_path, default_end_sec=fallback_end)

    start_sec = parse_time(args.start_time)
    if start_sec is None:
        start_sec = float(meta_data.get("start_sec", legacy_meta.get("start_sec", 0.0)) or 0.0)

    end_sec = parse_time(args.end_time)
    if end_sec is None:
        raw_end = meta_data.get("end_sec", legacy_meta.get("end_sec"))
        if raw_end:
            end_sec = float(raw_end)

    board_roi = parse_norm_rect(args.board_roi, "--board-roi")

    t_total = time.monotonic()
    (
        events,
        eff_start,
        eff_end,
        full_duration,
        orig_w,
        orig_h,
        detected_roi,
        full_bg_bgr,
    ) = pass1_scan_events(
        video_path=video_path,
        start_sec=start_sec,
        end_sec=end_sec,
        sample_fps=args.sample_fps,
        window_sec=args.window_sec,
        step_sec=args.step_sec,
        erasure_thresh=args.erasure_thresh,
        add_thresh=args.add_thresh,
        min_gap=args.min_gap,
        max_gap=args.max_gap,
        ink_thresh=args.ink_thresh,
        board_roi=board_roi,
        fast_keyscan=not args.no_fast_keyscan,
        video_info=video_info,
    )

    if args.dry_run:
        for i, ev in enumerate(events, start=1):
            extra = ""
            if "drop_ratio" in ev:
                extra = f" drop={ev['drop_ratio']:.2f}"
            elif "added_frac" in ev:
                extra = f" added={ev['added_frac']:.4f}"
            print(f"  {i:02d}. {format_ts(ev['time'])}  ({ev['reason']}{extra})")
        print(f"[extract_whiteboard] Dry run finished in {time.monotonic() - t_total:.1f}s.")
        return

    kf_dir = out_dir / "keyframes"
    if kf_dir.exists():
        for ext in ("jpg", "png"):
            for old in kf_dir.glob(f"kf_*.{ext}"):
                old.unlink()
    kf_dir.mkdir(parents=True, exist_ok=True)

    total_ev = len(events)
    workers = max(1, min(args.workers, total_ev))
    ffmpeg_threads = 0 if workers == 1 else 1
    save_params = jpeg_high_quality_params(95) if args.format == "jpg" else []
    t_pass2 = time.monotonic()

    tasks: list[tuple[int, dict, float, bool]] = []
    prev_t = eff_start
    for i, ev in enumerate(events, start=1):
        tasks.append((i, ev, prev_t, i == total_ev))
        prev_t = ev["time"]

    def process_one(job: tuple[int, dict, float, bool]) -> dict:
        i, ev, interval_start, is_last = job
        t_sec = ev["time"]
        clean_img, motion_score = render_clean_keyframe(
            video_path=video_path,
            t_sec=t_sec,
            reason=ev["reason"],
            start_sec=eff_start,
            end_sec=eff_end,
            orig_w=orig_w,
            orig_h=orig_h,
            ffmpeg_threads=ffmpeg_threads,
            n_samples=args.pass2_samples,
            reject_occlusion=not args.no_occlusion_reject,
            bg_ref_bgr=full_bg_bgr,
            board_roi=detected_roi,
        )
        img_name = f"kf_{i:03d}_{format_ts(t_sec).replace(':', '-')}.{args.format}"
        img_path = kf_dir / img_name
        save_image(img_path, clean_img, save_params)

        return {
            "id": i,
            "timestamp": format_ts(t_sec),
            "time_sec": t_sec,
            "interval_start_sec": round(interval_start, 2),
            "interval_end_sec": t_sec,
            "reason": ev["reason"],
            "motion_score": motion_score,
            "image_path": str(img_path.resolve()),
            "transcript": align_transcript(segments, interval_start, t_sec, is_last=is_last),
        }

    print(
        f"[extract_whiteboard] Pass 2 rendering {total_ev} full-resolution clean keyframes "
        f"({workers} worker(s), format={args.format})...",
        flush=True,
    )

    manifest_items: list[dict] = []
    done_count = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(process_one, job) for job in tasks]
        for fut in as_completed(futures):
            item = fut.result()
            manifest_items.append(item)
            done_count += 1
            if done_count % 5 == 0 or done_count == total_ev:
                print(
                    f"  [Pass 2] {done_count}/{total_ev} completed | "
                    f"elapsed {time.monotonic() - t_pass2:.1f}s",
                    flush=True,
                )

    manifest_items.sort(key=lambda x: x["id"])

    manifest = {
        "video_path": str(video_path.resolve()),
        "transcript_path": str(transcript_path.resolve()) if transcript_path else None,
        "full_duration_sec": round(full_duration, 2),
        "start_sec": round(eff_start, 2),
        "end_sec": round(eff_end, 2),
        "range_str": f"{format_ts(eff_start)}..{format_ts(eff_end)}",
        "board_roi": list(detected_roi) if detected_roi else None,
        "keyframe_count": len(manifest_items),
        "keyframes": manifest_items,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[extract_whiteboard] Done in {time.monotonic() - t_total:.1f}s. Manifest: {manifest_path}",
        flush=True,
    )


if __name__ == "__main__":
    main()
