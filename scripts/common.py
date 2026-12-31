#!/usr/bin/env python3
"""Shared utilities for the lecture-summarizer pipeline (Linux, macOS & Windows)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np

TS_LINE_RE = re.compile(
    r"^\s*\[(\d{1,2}:\d{2}(?::\d{2})?(?:\.\d+)?)(?:\s*[-–]\s*(\d{1,2}:\d{2}(?::\d{2})?(?:\.\d+)?))?\]\s*(.*)$"
)


def configure_utf8_stdio() -> None:
    """Ensure UTF-8 stdout/stderr on Windows, macOS, and Linux."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def parse_time(val: str | None) -> float | None:
    """Parse HH:MM:SS, MM:SS, or raw seconds into float seconds."""
    if val is None:
        return None
    parts = val.strip().split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    return float(parts[0])


def format_ts(seconds: float) -> str:
    """Format seconds as HH:MM:SS."""
    total = max(0, int(round(seconds)))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def parse_norm_rect(
    rect_str: str | None, arg_name: str = "--crop"
) -> tuple[float, float, float, float] | None:
    """Parse normalized x1,y1,x2,y2 coordinates in [0, 1]."""
    if not rect_str:
        return None
    try:
        vals = [float(x) for x in rect_str.split(",")]
    except ValueError:
        sys.exit(f"Error: {arg_name} must be four numbers x1,y1,x2,y2 in 0..1.")
    if len(vals) != 4 or not (
        0.0 <= vals[0] < vals[2] <= 1.0 and 0.0 <= vals[1] < vals[3] <= 1.0
    ):
        sys.exit(
            f"Error: {arg_name} must be x1,y1,x2,y2 with 0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1."
        )
    return vals[0], vals[1], vals[2], vals[3]


def norm_rect_to_pixels(
    rect: tuple[float, float, float, float], width: int, height: int
) -> tuple[int, int, int, int]:
    """Convert normalized (x1, y1, x2, y2) to clamped integer pixel coordinates."""
    x1 = max(0, min(width - 1, int(round(rect[0] * width))))
    y1 = max(0, min(height - 1, int(round(rect[1] * height))))
    x2 = max(x1 + 1, min(width, int(round(rect[2] * width))))
    y2 = max(y1 + 1, min(height, int(round(rect[3] * height))))
    return x1, y1, x2, y2


def save_image(path: Path, img: np.ndarray, params: list[int] | None = None) -> None:
    """Unicode-safe image writer (works with Hebrew/non-ASCII paths on Windows)."""
    ok, buf = cv2.imencode(path.suffix, img, params or [])
    if not ok:
        raise RuntimeError(f"Failed to encode image: {path}")
    path.write_bytes(buf.tobytes())


def load_image(path: Path) -> np.ndarray:
    """Unicode-safe image loader (works with Hebrew/non-ASCII paths on Windows)."""
    raw = np.frombuffer(path.read_bytes(), dtype=np.uint8)
    img = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError(f"Failed to decode image: {path}")
    return img


def jpeg_high_quality_params(quality: int = 95) -> list[int]:
    """JPEG save parameters with 4:4:4 chroma subsampling when supported by OpenCV
    (keeps thin red/blue whiteboard marker strokes sharp)."""
    params = [int(cv2.IMWRITE_JPEG_QUALITY), int(quality)]
    if hasattr(cv2, "IMWRITE_JPEG_SAMPLING_FACTOR") and hasattr(
        cv2, "IMWRITE_JPEG_SAMPLING_FACTOR_444"
    ):
        params.extend([
            int(cv2.IMWRITE_JPEG_SAMPLING_FACTOR),
            int(cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444),
        ])
    return params


def read_exact(stream, n_bytes: int) -> bytes:
    """Read exactly n_bytes from a binary pipe (safe against partial reads)."""
    chunks = []
    remaining = n_bytes
    while remaining > 0:
        chunk = stream.read(remaining)
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def _make_batcher_network(n: int, median_only: bool = False) -> list[tuple[int, int]]:
    """Build an exact Batcher odd-even mergesort comparator network for n items.
    When median_only=True, prunes comparators that cannot affect the median index(es)."""
    ops: list[tuple[int, int]] = []
    p = 1
    while p < n:
        p *= 2

    def merge(lo: int, n_sub: int, r: int) -> None:
        step = r * 2
        if step < n_sub:
            merge(lo, n_sub, step)
            merge(lo + r, n_sub, step)
            for i in range(lo + r, lo + n_sub - r, step):
                if i + r < n:
                    ops.append((i, i + r))
        elif lo + r < n:
            ops.append((lo, lo + r))

    def sort(lo: int, n_sub: int) -> None:
        if n_sub > 1:
            m = n_sub // 2
            sort(lo, m)
            sort(lo + m, m)
            merge(lo, n_sub, 1)

    sort(0, p)
    if not median_only:
        return ops

    needed = {n // 2} if n % 2 == 1 else {n // 2 - 1, n // 2}
    kept: list[tuple[int, int]] = []
    for i, j in reversed(ops):
        if i in needed or j in needed:
            kept.append((i, j))
            needed.add(i)
            needed.add(j)
    kept.reverse()
    return kept


_MEDIAN_NETS = {n: _make_batcher_network(n, median_only=True) for n in range(3, 16)}
_FULL_SORT_NETS = {n: _make_batcher_network(n, median_only=False) for n in range(3, 16)}


def _apply_sort_network_inplace(stack: np.ndarray, ops: list[tuple[int, int]]) -> None:
    """Apply an in-place SIMD cv2.min/cv2.max comparator network along axis 0."""
    n = stack.shape[0]
    flat = stack.reshape(n, -1)
    slices = [flat[i] for i in range(n)]
    tmp = np.empty_like(slices[0])
    for i, j in ops:
        np.copyto(tmp, slices[i])
        cv2.min(tmp, slices[j], slices[i])
        cv2.max(tmp, slices[j], slices[j])


def fast_uint8_median(stack: np.ndarray) -> np.ndarray:
    """Exact temporal median computed in-place on uint8 (uses SIMD cv2 sorting networks
    for N <= 15 and in-place partition for larger N).
    WARNING: Mutates `stack` in place."""
    n = stack.shape[0]
    if n == 1:
        return stack[0].copy()
    if n == 2:
        return (
            (stack[0].astype(np.uint16) + stack[1].astype(np.uint16)) >> 1
        ).astype(np.uint8)
    mid = n // 2
    if (
        3 <= n <= 15
        and stack.dtype == np.uint8
        and stack.flags["C_CONTIGUOUS"]
        and stack.size > 0
    ):
        _apply_sort_network_inplace(stack, _MEDIAN_NETS[n])
        if n % 2 == 1:
            return stack[mid].copy()
        return (
            (stack[mid - 1].astype(np.uint16) + stack[mid].astype(np.uint16)) >> 1
        ).astype(np.uint8)
    if n % 2 == 1:
        stack.partition(mid, axis=0)
        return stack[mid].copy()
    stack.partition((mid - 1, mid), axis=0)
    return (
        (stack[mid - 1].astype(np.uint16) + stack[mid].astype(np.uint16)) >> 1
    ).astype(np.uint8)


def _estimate_local_board_plane(closed_bgr: np.ndarray) -> np.ndarray:
    """Robustly fit a smooth 2D illumination plane (a*x + b*y + c per BGR channel)
    to the temporal median of closed frames. Rejects BOTH dark clothing and bright
    white shirts so standalone windows without a lecture-wide reference still reject
    occlusions accurately."""
    med_bgr = np.median(closed_bgr, axis=0)  # (sh, sw, 3) float32
    sh, sw = med_bgr.shape[:2]
    yy, xx = np.mgrid[0:sh, 0:sw]
    xn = (xx.ravel().astype(np.float32) / max(sw - 1, 1)) - 0.5
    yn = (yy.ravel().astype(np.float32) / max(sh - 1, 1)) - 0.5
    design = np.column_stack([np.ones_like(xn), xn, yn])  # (P, 3)
    vals = med_bgr.reshape(-1, 3)

    # Initial inliers: pixels near the global median color of the frame (whiteboard majority)
    global_med = np.median(vals, axis=0)
    d0 = np.linalg.norm(vals - global_med[None, :], axis=1)
    thresh = max(18.0, float(np.percentile(d0, 65)))
    inliers = d0 <= thresh
    if int(inliers.sum()) < 20:
        return med_bgr

    # 2-pass trimmed least-squares plane fit
    coeffs, _, _, _ = np.linalg.lstsq(design[inliers], vals[inliers], rcond=None)
    pred = design @ coeffs
    resid = np.linalg.norm(vals - pred, axis=1)
    inliers2 = resid <= max(14.0, float(np.percentile(resid, 60)))
    if int(inliers2.sum()) >= 20:
        coeffs, _, _, _ = np.linalg.lstsq(design[inliers2], vals[inliers2], rcond=None)
        pred = design @ coeffs

    return np.clip(pred.reshape(sh, sw, 3), 0.0, 255.0).astype(np.float32)


def select_stationary_frames(
    stack: np.ndarray,
    prefer: str = "late",
    sim_thresh: float = 0.62,
    board_roi: tuple[float, float, float, float] | None = None,
) -> np.ndarray:
    """Detect if a short Pass-2 frame window straddles a vertical board slide or continuous
    board movement, and return only the consistent stationary subset of frames.

    Excludes outer borders and dark non-whiteboard panels so static room fixtures cannot
    mask a sliding board, and uses temporal-median ink retention as a direct safeguard
    against ghosted/washed-out medians.
    """
    n, h, w = stack.shape[:3]
    if n < 3 or h < 64 or w < 64:
        return stack

    step = max(1, min(4, min(h, w) // 64))
    sub = stack[:, ::step, ::step, :]
    sh, sw = sub.shape[1], sub.shape[2]

    # Restrict analysis to the interior whiteboard area (excluding frame borders & dark panels)
    if board_roi is not None:
        x1 = int(round(board_roi[0] * sw))
        y1 = int(round(board_roi[1] * sh))
        x2 = int(round(board_roi[2] * sw))
        y2 = int(round(board_roi[3] * sh))
    else:
        x1, y1, x2, y2 = 0, 0, sw, sh

    # Inset slightly to drop outer aluminum board frame
    mx = max(2, int(round((x2 - x1) * 0.04)))
    my = max(2, int(round((y2 - y1) * 0.04)))
    if (x2 - x1) > 2 * mx + 16 and (y2 - y1) > 2 * my + 16:
        x1, x2 = x1 + mx, x2 - mx
        y1, y2 = y1 + my, y2 - my

    roi_sub = sub[:, y1:y2, x1:x2, :]
    bh_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    close_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    dil_k = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))

    # Build bright whiteboard mask (excludes dark bottom wall panels & dark door frames)
    med_g = fast_uint8_median(np.ascontiguousarray(roi_sub[:, :, :, 1]))
    closed_g = cv2.morphologyEx(med_g, cv2.MORPH_CLOSE, close_k)
    p80 = float(np.percentile(closed_g, 80))
    bright_mask = closed_g >= max(65.0, min(115.0, 0.55 * p80))
    if int(bright_mask.sum()) < int(0.15 * bright_mask.size):
        bright_mask = np.ones(med_g.shape, dtype=np.bool_)

    inks: list[np.ndarray] = []
    dils: list[np.ndarray] = []
    counts: list[int] = []
    min_chs = np.empty((n, roi_sub.shape[1], roi_sub.shape[2]), dtype=np.uint8)

    for i in range(n):
        min_ch = np.minimum(
            np.minimum(roi_sub[i, :, :, 0], roi_sub[i, :, :, 1]), roi_sub[i, :, :, 2]
        )
        min_chs[i] = min_ch
        mask = (cv2.morphologyEx(min_ch, cv2.MORPH_BLACKHAT, bh_k) > 18).astype(np.uint8)
        mask[~bright_mask] = 0
        inks.append(mask)
        dils.append(cv2.dilate(mask, dil_k))
        counts.append(int(mask.sum()))

    max_cnt = max(counts)
    if max_cnt < 60:
        return stack

    # Physical invariant: on a stationary board (even with a walking lecturer), the temporal
    # median retains >=80% of individual-frame ink; during a slide, median ink collapses!
    med_min = fast_uint8_median(min_chs.copy())
    med_ink = (cv2.morphologyEx(med_min, cv2.MORPH_BLACKHAT, bh_k) > 18).astype(np.uint8)
    med_ink[~bright_mask] = 0
    med_cnt = int(med_ink.sum())
    typical_cnt = float(np.median(counts))
    ink_retention = med_cnt / max(typical_cnt, 1.0)

    def pair_sim(i: int, j: int) -> float:
        ci, cj = counts[i], counts[j]
        if ci < 35 and cj < 35:
            return 1.0
        if ci < 35 or cj < 35:
            return 0.0
        ov_ij = float((inks[i] & dils[j]).sum()) / ci
        ov_ji = float((inks[j] & dils[i]).sum()) / cj
        return 0.5 * (ov_ij + ov_ji)

    # Only accept the full stack untouched if BOTH endpoints match AND median retains sharp ink
    if pair_sim(0, n - 1) >= sim_thresh and ink_retention >= 0.72:
        # Also verify the midpoint frame matches at least one endpoint (catches mid-window motion)
        mid_i = n // 2
        if max(pair_sim(0, mid_i), pair_sim(mid_i, n - 1)) >= sim_thresh:
            return stack

    # Build clusters of mutually consistent stationary frames
    groups: list[list[int]] = []
    for i in range(n):
        if counts[i] < max(35, int(0.25 * max_cnt)):
            continue
        grp = [j for j in range(n) if pair_sim(i, j) >= sim_thresh]
        groups.append(grp)

    if not groups:
        best_i = max(range(n), key=lambda i: counts[i])
        return stack[best_i : best_i + 1]

    best_len = max(len(g) for g in groups)
    if best_len <= 1:
        # Board was continuously sliding across the whole window -> pick single sharpest frame
        best_i = max(range(n), key=lambda i: counts[i])
        return stack[best_i : best_i + 1]

    min_accept = max(2, best_len - 1) if best_len >= 3 else best_len
    candidates = [g for g in groups if len(g) >= min_accept]
    if prefer == "early":
        chosen = min(candidates, key=lambda g: (sum(g) / len(g), -len(g)))
    else:
        chosen = max(candidates, key=lambda g: (sum(g) / len(g), len(g)))

    chosen = sorted(set(chosen))
    # Final check: verify the chosen subset itself retains sharp ink in its median
    if len(chosen) >= 2:
        sub_med = fast_uint8_median(min_chs[chosen].copy())
        sub_ink = (cv2.morphologyEx(sub_med, cv2.MORPH_BLACKHAT, bh_k) > 18).astype(np.uint8)
        sub_ink[~bright_mask] = 0
        sub_typ = float(np.median([counts[i] for i in chosen]))
        if int(sub_ink.sum()) < 0.65 * max(sub_typ, 1.0):
            best_i = max(chosen, key=lambda i: counts[i])
            return stack[best_i : best_i + 1]

    if len(chosen) == n:
        return stack
    return stack[chosen]


def clean_whiteboard_median(
    stack: np.ndarray,
    reject_occlusion: bool = True,
    bg_ref_bgr: np.ndarray | None = None,
    prefer_side: str = "late",
    board_roi: tuple[float, float, float, float] | None = None,
) -> tuple[np.ndarray, float]:
    """Reconstruct a lecturer-free whiteboard image from a stack of BGR frames (N, H, W, 3).

    Uses morphological closing at ~1/4 resolution to isolate large foreground blobs
    (lecturer head/torso/arms/shadows — both dark clothing AND bright white shirts)
    without affecting thin marker ink. Occluded frames are excluded per-pixel before
    computing the temporal median.

    If `bg_ref_bgr` (a lecture-wide bare-whiteboard BGR image) is provided, it is used
    directly as the ground-truth background reference; otherwise a robust 2D illumination
    plane is fitted from the window itself.

    WARNING: May mutate `stack` in place.
    Returns (clean_bgr, motion_score).
    """
    n, h, w = stack.shape[:3]
    if n == 1:
        return stack[0].copy(), 0.0

    # Downsampled motion score over the raw window (before any slide-split pruning)
    step = max(1, min(4, min(h, w) // 64))
    sub_raw = stack[:, ::step, ::step, :]
    sub_luma = sub_raw[:, :, :, 1].astype(np.float32)
    motion_score = float(np.mean(np.var(sub_luma, axis=0) > 324.0))
    del sub_luma, sub_raw

    # Guard against windows straddling a slow vertical board slide (~10s)
    stack = select_stationary_frames(stack, prefer=prefer_side, board_roi=board_roi)
    n = stack.shape[0]
    if n == 1:
        return stack[0].copy(), round(motion_score, 4)

    sub = stack[:, ::step, ::step, :]

    if not reject_occlusion or n < 3 or n > 31 or h < 64 or w < 64:
        return fast_uint8_median(stack), round(motion_score, 4)

    sh, sw = sub.shape[1], sub.shape[2]
    # Close thin marker strokes while preserving large lecturer blobs
    close_k = max(7, (min(sh, sw) // 30) | 1)
    close_k = min(close_k, 17)
    close_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_k, close_k))
    dilate_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))

    closed_bgr = np.empty((n, sh, sw, 3), dtype=np.float32)
    frame_medians = np.empty(n, dtype=np.float32)

    for i in range(n):
        c_bgr = cv2.morphologyEx(sub[i], cv2.MORPH_CLOSE, close_kernel).astype(np.float32)
        closed_bgr[i] = c_bgr
        frame_medians[i] = float(np.median(c_bgr[:, :, 1]))

    # Compensate minor global auto-exposure flicker across the short window
    ref_med = float(np.median(frame_medians))
    if ref_med > 10.0:
        gains = np.clip(ref_med / np.maximum(frame_medians, 10.0), 0.88, 1.14)
        closed_bgr *= gains[:, None, None, None]

    if bg_ref_bgr is not None:
        bg_bgr_ref = cv2.resize(bg_ref_bgr, (sw, sh), interpolation=cv2.INTER_AREA).astype(
            np.float32
        )
        bg_med = float(np.median(bg_bgr_ref[:, :, 1]))
        if bg_med > 10.0 and ref_med > 10.0:
            bg_bgr_ref *= float(np.clip(ref_med / bg_med, 0.85, 1.18))
    else:
        bg_bgr_ref = _estimate_local_board_plane(closed_bgr)

    # Symmetric BGR distance catches BOTH dark clothing/hair/watch AND bright white shirts
    color_diff = np.linalg.norm(closed_bgr - bg_bgr_ref[None, :, :, :], axis=3)  # (n, sh, sw)
    min_diff = np.min(color_diff, axis=0)

    # Mark pixels whose closed background deviates from the true whiteboard background
    occ_small = color_diff > 22.0

    # Dilate occlusion masks to cleanly cover soft arm/sleeve boundaries, then upscale smoothly
    valid_small = np.empty((n, sh, sw), dtype=np.uint8)
    for i in range(n):
        occ_i = cv2.dilate(occ_small[i].astype(np.uint8), dilate_kernel) > 0
        valid_small[i] = (~occ_i).astype(np.uint8) * 255

    # Only repair pixels where at least 1 frame is genuinely clean AND at least 1 is occluded
    valid_counts = (valid_small > 0).sum(axis=0)
    has_occlusion = (valid_counts > 0) & (valid_counts < n) & (min_diff < 24.0)

    if not np.any(has_occlusion):
        return fast_uint8_median(stack), round(motion_score, 4)

    # Upscale per-frame validity with linear interpolation (avoids 4x4 blocky staircase seams)
    has_occ_full = (
        cv2.resize(has_occlusion.astype(np.uint8) * 255, (w, h), interpolation=cv2.INTER_LINEAR)
        > 89
    )
    if not np.any(has_occ_full):
        return fast_uint8_median(stack), round(motion_score, 4)

    occ_idx = np.flatnonzero(has_occ_full).astype(np.int32, copy=False)
    valid_occ = np.empty((n, occ_idx.shape[0]), dtype=np.bool_)
    for i in range(n):
        v_full = (
            cv2.resize(valid_small[i], (w, h), interpolation=cv2.INTER_LINEAR) > 127
        ).ravel()
        valid_occ[i] = v_full[occ_idx]

    valid_cnt = valid_occ.sum(axis=0)
    need_repair = (valid_cnt > 0) & (valid_cnt < n)
    if not np.any(need_repair):
        return fast_uint8_median(stack), round(motion_score, 4)

    rep_idx = occ_idx[need_repair]
    vc_rep = valid_cnt[need_repair]

    if 3 <= n <= 15 and stack.dtype == np.uint8 and stack.flags["C_CONTIGUOUS"]:
        # Mask occluded pixels to 255 so the m valid values sort to indices 0..m-1,
        # then run a single full SIMD sorting network in-place across the whole stack.
        stack_flat = stack.reshape(n, h * w, 3)
        for i in range(n):
            inv_i = ~valid_occ[i, need_repair]
            if np.any(inv_i):
                stack_flat[i, rep_idx[inv_i], :] = 255
        del valid_occ, occ_idx

        _apply_sort_network_inplace(stack, _FULL_SORT_NETS[n])
        mid = n // 2
        if n % 2 == 1:
            out = stack[mid].copy()
        else:
            out = (
                (stack[mid - 1].astype(np.uint16) + stack[mid].astype(np.uint16)) >> 1
            ).astype(np.uint8)

        out_flat = out.reshape(h * w, 3)
        for m in range(1, n):
            sel = vc_rep == m
            if not np.any(sel):
                continue
            s_idx = rep_idx[sel]
            mm = m // 2
            if m % 2 == 1:
                out_flat[s_idx] = stack_flat[mm, s_idx]
            else:
                out_flat[s_idx] = (
                    (
                        stack_flat[mm - 1, s_idx].astype(np.uint16)
                        + stack_flat[mm, s_idx].astype(np.uint16)
                    )
                    >> 1
                ).astype(np.uint8)
        return out, round(motion_score, 4)

    # Fallback for n > 15 (or non-contiguous stacks): single sort over occluded pixels only
    occ_vals = stack.reshape(n, h * w, 3)[:, rep_idx, :]
    occ_vals[~valid_occ[:, need_repair], :] = 255
    del valid_occ, occ_idx
    occ_vals_t = np.ascontiguousarray(np.moveaxis(occ_vals, 0, -1))
    del occ_vals
    occ_vals_t.sort(axis=-1)

    repaired = np.empty((rep_idx.shape[0], 3), dtype=np.uint8)
    for m in range(1, n):
        sel = vc_rep == m
        if not np.any(sel):
            continue
        mm = m // 2
        if m % 2 == 1:
            repaired[sel] = occ_vals_t[sel, :, mm]
        else:
            repaired[sel] = (
                (
                    occ_vals_t[sel, :, mm - 1].astype(np.uint16)
                    + occ_vals_t[sel, :, mm].astype(np.uint16)
                )
                >> 1
            ).astype(np.uint8)
    del occ_vals_t

    out = fast_uint8_median(stack)
    out.reshape(h * w, 3)[rep_idx] = repaired
    return out, round(motion_score, 4)


def probe_video_info(video_path: Path, info_json_path: Path | None = None) -> dict[str, Any]:
    """Return video metadata dict: width, height, fps, duration, start_time."""
    width, height, fps, duration, start_time = 0, 0, 0.0, 0.0, 0.0

    ffprobe_bin = shutil.which("ffprobe")
    if ffprobe_bin:
        cmd = [
            ffprobe_bin,
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,avg_frame_rate,start_time:format=duration,start_time",
            "-of", "json",
            str(video_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0 and res.stdout.strip():
            try:
                data = json.loads(res.stdout)
                streams = data.get("streams") or []
                fmt = data.get("format") or {}
                if streams:
                    s0 = streams[0]
                    width = int(s0.get("width") or 0)
                    height = int(s0.get("height") or 0)
                    for rate_key in ("avg_frame_rate", "r_frame_rate"):
                        rate_str = s0.get(rate_key, "")
                        if rate_str and "/" in rate_str:
                            num, den = rate_str.split("/", 1)
                            if float(den) > 0 and float(num) > 0:
                                fps = float(num) / float(den)
                                break
                    if s0.get("start_time") is not None:
                        start_time = float(s0["start_time"])
                if fmt.get("duration") is not None:
                    duration = float(fmt["duration"])
                if start_time == 0.0 and fmt.get("start_time") is not None:
                    start_time = float(fmt["start_time"])
            except Exception:
                pass

    if (width <= 0 or height <= 0 or duration <= 0.0) and video_path.exists():
        cap = cv2.VideoCapture(str(video_path))
        if cap.isOpened():
            width = width or int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = height or int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = fps or (cap.get(cv2.CAP_PROP_FPS) or 30.0)
            frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            if duration <= 0.0 and frames > 0 and fps > 0:
                duration = frames / fps
            cap.release()

    if duration <= 0.0 and info_json_path and info_json_path.exists():
        try:
            info = json.loads(info_json_path.read_text(encoding="utf-8"))
            if info.get("duration"):
                duration = float(info["duration"])
        except Exception:
            pass

    return {
        "width": width or 1920,
        "height": height or 1080,
        "fps": fps or 30.0,
        "duration": duration,
        "start_time": start_time,
    }


def read_window_ffmpeg(
    video_path: Path,
    t_start: float,
    t_end: float,
    n_samples: int,
    orig_w: int,
    orig_h: int,
    ffmpeg_threads: int = 1,
    crop_px: tuple[int, int, int, int] | None = None,
) -> list[np.ndarray]:
    """Fast, accurate input-seek extraction of n_samples BGR24 frames via ffmpeg,
    with optional native crop before raw pipe transfer."""
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return []

    span = max(0.0, t_end - t_start)
    vf_parts: list[str] = []

    if crop_px is not None:
        x1, y1, x2, y2 = crop_px
        out_w, out_h = x2 - x1, y2 - y1
        vf_parts.append(f"crop={out_w}:{out_h}:{x1}:{y1}")
    else:
        out_w, out_h = orig_w, orig_h

    frame_bytes = out_w * out_h * 3
    use_skip_noref = span >= 0.25 and n_samples > 1

    def _run_ffmpeg(skip_noref: bool) -> list[np.ndarray]:
        cmd = [
            ffmpeg_bin,
            "-nostdin",
            "-hide_banner",
            "-loglevel", "error",
            "-threads", str(ffmpeg_threads),
        ]
        if skip_noref:
            cmd.extend(["-skip_frame", "noref"])
        cmd.extend([
            "-ss", f"{max(0.0, t_start):.3f}",
            "-i", str(video_path),
            "-an", "-sn", "-dn",
        ])

        if span < 0.25 or n_samples <= 1:
            expected_n = 1
            if vf_parts:
                cmd.extend(["-vf", ",".join(vf_parts)])
            cmd.extend(["-frames:v", "1"])
        else:
            fps_val = n_samples / span
            # Place fps before crop so dropped frames aren't even cropped
            vf_chain = [f"fps={fps_val:.6f}"] + vf_parts
            cmd.extend([
                "-t", f"{span + 0.35:.3f}",
                "-vf", ",".join(vf_chain),
                "-frames:v", str(n_samples),
            ])
            expected_n = n_samples

        cmd.extend(["-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"])

        out_frames: list[np.ndarray] = []
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdout is not None and proc.stderr is not None
        try:
            for _ in range(expected_n):
                raw = read_exact(proc.stdout, frame_bytes)
                if len(raw) < frame_bytes:
                    break
                out_frames.append(
                    np.frombuffer(raw, dtype=np.uint8).reshape((out_h, out_w, 3)).copy()
                )
        finally:
            proc.stdout.close()
            proc.stderr.read()
            proc.stderr.close()
            proc.wait()
        return out_frames

    frames = _run_ffmpeg(use_skip_noref)
    if use_skip_noref and not frames:
        frames = _run_ffmpeg(False)
    return frames


def read_window_opencv(
    video_path: Path,
    t_start: float,
    t_end: float,
    n_samples: int,
    crop_px: tuple[int, int, int, int] | None = None,
) -> list[np.ndarray]:
    """Thread-safe OpenCV fallback if ffmpeg is unavailable."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return []
    times = (
        [t_start]
        if (n_samples <= 1 or t_end <= t_start)
        else list(np.linspace(t_start, t_end, n_samples))
    )
    frames: list[np.ndarray] = []
    try:
        for t in times:
            cap.set(cv2.CAP_PROP_POS_MSEC, float(t) * 1000.0)
            ok, frame = cap.read()
            if ok:
                if crop_px is not None:
                    x1, y1, x2, y2 = crop_px
                    frame = frame[y1:y2, x1:x2]
                frames.append(frame)
    finally:
        cap.release()
    return frames


def load_transcript(transcript_path: Path, default_end_sec: float) -> tuple[list[dict], dict]:
    """Load either plain-text AI transcript ([HH:MM:SS] blocks) or legacy JSON."""
    if transcript_path.suffix.lower() == ".json":
        data = json.loads(transcript_path.read_text(encoding="utf-8"))
        return data.get("segments", []), data

    lines = transcript_path.read_text(encoding="utf-8", errors="replace").splitlines()
    blocks: list[dict] = []
    curr_start: float | None = None
    curr_end: float | None = None
    curr_lines: list[str] = []

    def flush() -> None:
        if curr_start is None:
            return
        text = "\n".join(curr_lines).strip()
        if text:
            blocks.append({
                "start": round(curr_start, 2),
                "end": round(curr_end, 2) if curr_end is not None else None,
                "text": text,
            })

    for line in lines:
        m = TS_LINE_RE.match(line)
        if m:
            flush()
            curr_start = parse_time(m.group(1))
            curr_end = parse_time(m.group(2)) if m.group(2) else None
            inline_text = m.group(3).strip()
            curr_lines = [inline_text] if inline_text else []
        elif curr_start is not None:
            stripped = line.strip()
            if stripped:
                curr_lines.append(stripped)
    flush()

    for i, blk in enumerate(blocks):
        if blk["end"] is None:
            if i + 1 < len(blocks):
                blk["end"] = max(blk["start"], blocks[i + 1]["start"])
            else:
                blk["end"] = max(blk["start"], default_end_sec)

    return blocks, {}


def _pdf_page_sort_key(path: Path, prefix: str) -> tuple[int, str]:
    m = re.match(rf"^{re.escape(prefix)}-(\d+)\.png$", path.name)
    return (int(m.group(1)), path.name) if m else (10**9, path.name)


def render_pdf_pages(
    pdf_path: Path,
    out_dir: Path,
    dpi: int = 150,
    prefix: str = "page",
    clean_existing: bool = True,
) -> list[Path]:
    """Render all PDF pages to PNG via pdftoppm with automatic pypdfium2 fallback,
    consistent dynamic zero-padding (max(2, len(str(num_pages)))), and numeric sorting."""
    if not pdf_path.exists():
        sys.exit(f"Error: PDF file not found: {pdf_path}")

    out_dir.mkdir(parents=True, exist_ok=True)
    if clean_existing:
        for old in out_dir.glob(f"{prefix}-*.png"):
            old.unlink()

    pdftoppm_bin = shutil.which("pdftoppm")
    if pdftoppm_bin:
        out_prefix = out_dir / prefix
        subprocess.run(
            [pdftoppm_bin, "-png", "-r", str(dpi), str(pdf_path), str(out_prefix)],
            check=True,
        )
        raw_pages = sorted(
            out_dir.glob(f"{prefix}-*.png"),
            key=lambda p: _pdf_page_sort_key(p, prefix),
        )
        if not raw_pages:
            return []
        pad = max(2, len(str(len(raw_pages))))
        renames: list[tuple[Path, Path]] = []
        final_pages: list[Path] = []
        for p in raw_pages:
            m = re.match(rf"^{re.escape(prefix)}-(\d+)\.png$", p.name)
            if m:
                num = int(m.group(1))
                target = out_dir / f"{prefix}-{num:0{pad}d}.png"
                if target != p:
                    renames.append((p, target))
                final_pages.append(target)
            else:
                final_pages.append(p)
        for src, dst in reversed(renames):
            src.rename(dst)
        return sorted(final_pages, key=lambda p: _pdf_page_sort_key(p, prefix))

    try:
        import pypdfium2 as pdfium
    except ImportError:
        sys.exit(
            "Error: Neither 'pdftoppm' (Poppler) nor 'pypdfium2' is available.\n"
            f'Install pypdfium2 into the venv: "{sys.executable}" -m pip install pypdfium2'
        )

    pdf = pdfium.PdfDocument(str(pdf_path))
    pages: list[Path] = []
    try:
        num_pages = len(pdf)
        pad = max(2, len(str(max(1, num_pages))))
        scale = dpi / 72.0
        for idx, page in enumerate(pdf, start=1):
            bitmap = page.render(scale=scale)
            pil_img = bitmap.to_pil()
            out_path = out_dir / f"{prefix}-{idx:0{pad}d}.png"
            pil_img.save(out_path)
            pages.append(out_path)
    finally:
        pdf.close()

    return sorted(pages, key=lambda p: _pdf_page_sort_key(p, prefix))
