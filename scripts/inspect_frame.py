#!/usr/bin/env python3
"""Cross-platform on-demand whiteboard frame extractor, temporal-median cleaner,
cropper, and marker enhancer (Unicode-safe paths on Linux, macOS & Windows).
Supports both video extraction (via accurate ffmpeg seek + native pre-crop)
and direct enhancement/cropping of an existing keyframe image (--image)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import cv2
import numpy as np

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from common import (
    clean_whiteboard_median,
    configure_utf8_stdio,
    fast_uint8_median,
    load_image,
    norm_rect_to_pixels,
    parse_norm_rect,
    parse_time,
    probe_video_info,
    read_window_ffmpeg,
    read_window_opencv,
    save_image,
)


def enhance_whiteboard_native(bgr: np.ndarray) -> np.ndarray:
    """Normalize uneven whiteboard illumination and boost faint marker contrast
    at native resolution (before upscaling to prevent halo artifacts)."""
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)

    # Adaptive Gaussian sigma scaled to crop size so background tracks illumination, not strokes
    min_dim = min(bgr.shape[:2])
    sigma = float(np.clip(min_dim * 0.08, 15.0, 45.0))
    bg = cv2.GaussianBlur(l_ch, (0, 0), sigmaX=sigma, sigmaY=sigma)
    norm_l = cv2.divide(l_ch, np.maximum(bg, 1), scale=240)
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    enh_l = clahe.apply(norm_l)

    # Mildly boost chroma saturation so faint red/blue/green markers stand out cleanly
    a_boost = np.clip((a_ch.astype(np.float32) - 128.0) * 1.25 + 128.0, 0, 255).astype(np.uint8)
    b_boost = np.clip((b_ch.astype(np.float32) - 128.0) * 1.25 + 128.0, 0, 255).astype(np.uint8)

    merged = cv2.merge((enh_l, a_boost, b_boost))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)


def sharpen_image(bgr: np.ndarray) -> np.ndarray:
    """Crisp unsharp mask applied after upscaling."""
    blur = cv2.GaussianBlur(bgr, (0, 0), 1.2)
    return cv2.addWeighted(bgr, 1.35, blur, -0.35, 0)


def process_crop_enhance_upscale(
    img: np.ndarray,
    crop_px: tuple[int, int, int, int] | None,
    upscale: float,
    enhance: bool,
    already_cropped: bool = False,
) -> np.ndarray:
    """Crop (if not already cropped by ffmpeg), enhance at native resolution,
    upscale if cropped, and apply final sharpening."""
    out = img
    if crop_px is not None and not already_cropped:
        x1, y1, x2, y2 = crop_px
        out = out[y1:y2, x1:x2]
        if out.size == 0:
            sys.exit("Error: Empty crop region.")

    if enhance:
        out = enhance_whiteboard_native(out)

    if crop_px is not None and upscale > 1.0:
        out = cv2.resize(
            out,
            (int(round(out.shape[1] * upscale)), int(round(out.shape[0] * upscale))),
            interpolation=cv2.INTER_CUBIC,
        )

    if enhance:
        out = sharpen_image(out)

    return out


def format_crop_suffix(crop_norm: tuple[float, float, float, float] | None) -> str:
    if crop_norm is None:
        return ""
    pct = [int(round(v * 100)) for v in crop_norm]
    return f"_c{pct[0]:02d}-{pct[1]:02d}-{pct[2]:02d}-{pct[3]:02d}"


def sanitize_tag(tag: str | None) -> str:
    if not tag:
        return ""
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", tag.strip()).strip("_")
    return f"_{cleaned}" if cleaned else ""


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Inspect, crop, and enhance whiteboard frames.")
    parser.add_argument("--video", default=None, help="Path to lecture video")
    parser.add_argument("--time", default=None, help="Target time (HH:MM:SS, MM:SS, or seconds)")
    parser.add_argument("--image", default=None, help="Optional existing image/keyframe to crop/enhance directly (skips video decode)")
    parser.add_argument("--out", required=True, help="Output directory for inspected images")
    parser.add_argument("--window", type=float, default=0.0, help="Half-window in seconds around --time")
    parser.add_argument("--count", type=int, default=1, help="Number of frames to sample across window")
    parser.add_argument("--median", action="store_true", help="Combine sampled frames via lecturer-free temporal median")
    parser.add_argument("--no-occlusion-reject", action="store_true", help="Use plain temporal median without lecturer-blob rejection")
    parser.add_argument("--crop", default=None, help="Normalized crop x1,y1,x2,y2 (e.g. 0.5,0.0,1.0,0.6)")
    parser.add_argument("--upscale", type=float, default=2.0, help="Upscale factor when --crop is set")
    parser.add_argument("--enhance", action="store_true", help="Apply whiteboard illumination normalization & contrast enhancement")
    parser.add_argument("--tag", default=None, help="Optional custom suffix tag appended to the output filename")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    crop_norm = parse_norm_rect(args.crop, "--crop")
    extra_suffix = f"{format_crop_suffix(crop_norm)}{sanitize_tag(args.tag)}"

    # Fast image-only mode (crop/enhance an existing kf_*.jpg without touching the video)
    if args.image:
        img_path = Path(args.image)
        if not img_path.exists():
            sys.exit(f"Error: Image not found: {img_path}")
        img = load_image(img_path)
        h, w = img.shape[:2]
        crop_px = norm_rect_to_pixels(crop_norm, w, h) if crop_norm else None
        proc = process_crop_enhance_upscale(
            img, crop_px=crop_px, upscale=args.upscale, enhance=args.enhance, already_cropped=False
        )
        out_path = out_dir / f"inspect_{img_path.stem}{extra_suffix}.png"
        save_image(out_path, proc)
        print(out_path.resolve())
        return

    if not args.video or not args.time:
        sys.exit("Error: Provide either --image OR both --video and --time.")

    video_path = Path(args.video)
    if not video_path.exists():
        sys.exit(f"Error: Video not found: {video_path}")

    info = probe_video_info(video_path)
    orig_w, orig_h = info["width"], info["height"]
    duration = info["duration"]

    t_center = parse_time(args.time)
    assert t_center is not None

    if args.window > 0 and args.count > 1:
        t_start = max(0.0, t_center - args.window)
        t_end = min(max(0.0, duration - 0.1), t_center + args.window) if duration > 0 else (t_center + args.window)
        n_samples = args.count
    else:
        t_clamped = min(max(0.0, t_center), max(0.0, duration - 0.1)) if duration > 0 else max(0.0, t_center)
        t_start = t_clamped
        t_end = t_clamped
        n_samples = 1

    crop_px = norm_rect_to_pixels(crop_norm, orig_w, orig_h) if crop_norm else None
    # When occlusion-rejected median is active, decode full frames so board illumination plane
    # and stationary-frame checks see the whole whiteboard, then crop afterward.
    defer_crop = bool(args.median and n_samples > 1 and not args.no_occlusion_reject)
    extract_crop_px = None if defer_crop else crop_px

    frames = read_window_ffmpeg(
        video_path=video_path,
        t_start=t_start,
        t_end=t_end,
        n_samples=n_samples,
        orig_w=orig_w,
        orig_h=orig_h,
        ffmpeg_threads=0,
        crop_px=extract_crop_px,
    )
    if not frames:
        frames = read_window_opencv(video_path, t_start, t_end, n_samples, crop_px=extract_crop_px)
    if not frames:
        sys.exit("Error: Failed to extract any frames.")

    already_cropped = extract_crop_px is not None
    tag = f"{int(round(t_center)):05d}s"
    if args.median and len(frames) > 1:
        stack = np.stack(frames, axis=0)
        frames.clear()
        if args.no_occlusion_reject:
            img = fast_uint8_median(stack)
        else:
            img, _ = clean_whiteboard_median(stack, reject_occlusion=True)
        proc = process_crop_enhance_upscale(
            img, crop_px=crop_px, upscale=args.upscale, enhance=args.enhance, already_cropped=already_cropped
        )
        out_path = out_dir / f"inspect_{tag}_median{extra_suffix}.png"
        save_image(out_path, proc)
        print(out_path.resolve())
    else:
        times = (
            [t_start]
            if len(frames) == 1
            else list(np.linspace(t_start, max(t_start, t_end), len(frames)))
        )
        for idx, (t, img) in enumerate(zip(times, frames), start=1):
            proc = process_crop_enhance_upscale(
                img, crop_px=crop_px, upscale=args.upscale, enhance=args.enhance, already_cropped=already_cropped
            )
            out_path = out_dir / f"inspect_{tag}_{idx:02d}_t{int(round(t)):05d}s{extra_suffix}.png"
            save_image(out_path, proc)
            print(out_path.resolve())


if __name__ == "__main__":
    main()
