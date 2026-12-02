#!/usr/bin/env python3
"""Build compact, timestamp-labelled visual references from supplied video files."""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TIME_RE = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")
VIDEO_RE = re.compile(
    r"Video:\s*([^,\s]+).*?,\s*(\d{2,5})x(\d{2,5}).*?,\s*([\d.]+)\s*fps"
)


def bundled_ffmpeg() -> str:
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as exc:
        raise SystemExit("Install ffmpeg or Python package imageio-ffmpeg to read video files.") from exc


def capture_metadata(ffmpeg: str, source: Path) -> tuple[float, str]:
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(source)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    details = result.stderr
    duration_match = TIME_RE.search(details)
    video_match = VIDEO_RE.search(details)
    if not duration_match or not video_match:
        raise ValueError(f"Could not find video duration or dimensions: {source}")
    hours, minutes, seconds = duration_match.groups()
    duration = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    width, height = map(int, video_match.group(2, 3))
    metadata = {
        "file_name": source.name,
        "file_size_bytes": source.stat().st_size,
        "duration_seconds": round(duration, 2),
        "video_codec": video_match.group(1),
        "width": width,
        "height": height,
        "frame_rate_fps": float(video_match.group(4)),
        "tracks_excerpt": details.split("At least one output file must be specified")[0]
        .replace(str(source), source.name)
        .replace(source.as_posix(), source.name),
    }
    return duration, json.dumps(metadata, ensure_ascii=False, indent=2)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, help="path to the supplied video file")
    parser.add_argument("output_dir", type=Path, help="folder for evidence sheets and metadata")
    parser.add_argument("--interval", type=float, default=5, help="seconds between samples; default: 5")
    parser.add_argument("--per-sheet", type=int, default=25, help="maximum images per sheet; default: 25")
    parser.add_argument("--start-seconds", type=float, default=0, help="first film-relative timestamp to analyse")
    parser.add_argument("--end-seconds", type=float, help="exclusive last film-relative timestamp to analyse")
    parser.add_argument("--prefix", default="contact-sheet", help="prefix for segment-specific evidence files")
    args = parser.parse_args()
    source = args.video.expanduser().resolve()
    if not source.is_file():
        parser.error(f"input file does not exist: {source}")
    numeric_values = [args.interval, args.start_seconds]
    if args.end_seconds is not None:
        numeric_values.append(args.end_seconds)
    if not all(math.isfinite(value) for value in numeric_values):
        parser.error("--interval, --start-seconds and --end-seconds must be finite numbers")
    if args.interval <= 0 or args.per_sheet <= 0 or args.start_seconds < 0:
        parser.error("--interval and --per-sheet must be positive; --start-seconds cannot be negative")

    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise SystemExit(
            "This script requires Pillow. Install it with `python -m pip install Pillow`."
        ) from exc

    ffmpeg = bundled_ffmpeg()
    duration, metadata = capture_metadata(ffmpeg, source)
    end_seconds = min(duration if args.end_seconds is None else args.end_seconds, duration)
    if end_seconds <= args.start_seconds:
        parser.error("--end-seconds must exceed --start-seconds and fall within the film")
    destination = args.output_dir.expanduser().resolve()
    destination.mkdir(parents=True, exist_ok=True)
    prefix = re.sub(r"[^a-zA-Z0-9_-]+", "-", args.prefix).strip("-")
    if not prefix:
        parser.error("--prefix must contain at least one letter or number")
    file_prefix = "" if prefix == "contact-sheet" else f"{prefix}-"
    metadata_name = "source-metadata.json" if not file_prefix else f"{prefix}-metadata.json"
    index_name = "frame-index.json" if not file_prefix else f"{prefix}-frame-index.json"
    extra_metadata = {
        "sample_interval_seconds": args.interval,
        "segment_start_seconds": args.start_seconds,
        "segment_end_seconds": end_seconds,
        "samples_per_sheet": args.per_sheet,
        "sheet_columns": 5,
    }
    metadata_object = json.loads(metadata)
    metadata_object.update(extra_metadata)
    (destination / metadata_name).write_text(
        json.dumps(metadata_object, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    width, height = 320, 200
    columns, gutter, top_margin = 5, 12, 34
    rows = math.ceil(args.per_sheet / columns)
    sheet_width = columns * width + (columns + 1) * gutter
    sheet_height = rows * height + (rows + 1) * gutter + top_margin
    font = None
    for font_name in ("Arial.ttf", "DejaVuSans.ttf", "NotoSansCJK-Regular.ttc"):
        try:
            font = ImageFont.truetype(font_name, 14)
            break
        except OSError:
            continue
    if font is None:
        try:
            font = ImageFont.truetype("arial.ttf", 14)
        except OSError:
            font = ImageFont.load_default()

    with tempfile.TemporaryDirectory(prefix="cinema-film-review-") as temporary_dir:
        temp = Path(temporary_dir)
        pattern = temp / "frame-%05d.jpg"
        image_height = height - 26
        filter_expression = (
            f"fps=1/{args.interval}:start_time=0:round=up,"
            f"scale={width}:{image_height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{image_height}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1"
        )
        segment_duration = end_seconds - args.start_seconds
        subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-ss", str(args.start_seconds),
             "-i", str(source), "-t", str(segment_duration),
             "-an", "-vf", filter_expression, "-fps_mode", "passthrough", "-q:v", "3", str(pattern)],
            check=True,
        )
        frames = sorted(temp.glob("frame-*.jpg"))
        if not frames:
            raise SystemExit("No frame samples were generated; check the video file.")

        manifest = []
        for index, frame_path in enumerate(frames):
            timestamp = args.start_seconds + index * args.interval
            with Image.open(frame_path) as frame_image:
                image = frame_image.convert("RGB")
            tile_index = index % args.per_sheet
            if tile_index == 0:
                start_index = index // args.per_sheet
                sheet_name = f"{file_prefix}contact-sheet-{start_index + 1:02d}.jpg"
                sheet = Image.new("RGB", (sheet_width, sheet_height), "#f5f2eb")
                draw = ImageDraw.Draw(sheet)
                draw.text((gutter, 8), source.name[:90], fill="#243145", font=font)
            row, column = divmod(tile_index, columns)
            left = gutter + column * (width + gutter)
            top = top_margin + gutter + row * (height + gutter)
            sheet.paste(image, (left, top))
            draw.rectangle((left, top + height - 25, left + width, top + height), fill="#152230")
            hours = int(timestamp // 3600)
            mins = int((timestamp % 3600) // 60)
            secs = int(timestamp % 60)
            label = f"{hours:02}:{mins:02}:{secs:02}   sample every {args.interval:g}s"
            draw.text((left + 7, top + height - 22), label, fill="white", font=font)
            if tile_index + 1 == args.per_sheet or index + 1 == len(frames):
                sheet.save(destination / sheet_name, quality=88)
            manifest.append(
                {
                    "sheet": sheet_name,
                    "tile_number": tile_index + 1,
                    "row": row + 1,
                    "column": column + 1,
                    "timestamp_seconds": round(timestamp, 3),
                }
            )

    (destination / index_name).write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Duration: {duration:.2f}s; frames: {len(manifest)}; sheets: {math.ceil(len(manifest) / args.per_sheet)}")
    print(f"Range: {args.start_seconds:.1f}s to {end_seconds:.1f}s; interval: {args.interval:g}s")
    print(f"Evidence: {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
