#!/usr/bin/env python3
"""Create a shot-change index and a sparse, OCR-backed subtitle index."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


PTS_RE = re.compile(r"pts_time:\s*([0-9]+(?:\.[0-9]+)?)")


def find_ffmpeg() -> str:
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as exc:
        raise SystemExit("Install ffmpeg or imageio-ffmpeg before running this script.") from exc


def detect_cuts(ffmpeg: str, source: Path, threshold: float) -> list[float]:
    command = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "info",
        "-i",
        str(source),
        "-vf",
        f"select='gt(scene,{threshold})',showinfo",
        "-an",
        "-f",
        "null",
        os.devnull,
    ]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    result.check_returncode()
    timestamps = [float(match.group(1)) for match in PTS_RE.finditer(result.stderr)]
    return sorted(set(round(value, 3) for value in timestamps))


def ocr_subtitles(ffmpeg: str, source: Path, interval: float, output: Path) -> list[dict]:
    try:
        import numpy as np
        from PIL import Image
        from rapidocr_onnxruntime import RapidOCR
    except ImportError as exc:
        raise SystemExit("Install rapidocr-onnxruntime, Pillow, and NumPy for subtitle OCR.") from exc

    engine = RapidOCR()
    results: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="cinema-subtitle-ocr-") as temporary_dir:
        temporary = Path(temporary_dir)
        pattern = temporary / "frame-%06d.jpg"
        vf = f"fps=1/{interval}:start_time=0:round=up,scale=1280:-2"
        subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(source), "-an", "-vf", vf, "-q:v", "3", str(pattern)],
            check=True,
        )
        for index, frame_path in enumerate(sorted(temporary.glob("frame-*.jpg"))):
            image = np.array(Image.open(frame_path).convert("RGB"))
            subtitle_band = image[int(image.shape[0] * 0.68) : int(image.shape[0] * 0.98)]
            ocr_result, _ = engine(subtitle_band)
            if not ocr_result:
                continue
            lines = []
            confidence = []
            for item in ocr_result:
                text = str(item[1]).strip()
                if text:
                    lines.append(text)
                    confidence.append(float(item[2]))
            if lines:
                results.append(
                    {
                        "timestamp_seconds": round(index * interval, 2),
                        "text": " | ".join(lines),
                        "mean_confidence": round(sum(confidence) / len(confidence), 4),
                    }
                )
    deduped: list[dict] = []
    for index, row in enumerate(results):
        previous = results[index - 1] if index else None
        if previous and row["text"] == previous["text"] and row["timestamp_seconds"] - previous["timestamp_seconds"] <= interval * 1.5:
            continue
        deduped.append(row)
    output.write_text(json.dumps(deduped, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return deduped


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--scene-threshold", type=float, default=0.35)
    parser.add_argument("--ocr-interval", type=float, default=10)
    parser.add_argument(
        "--skip-ocr",
        action="store_true",
        help="only build the scene-change index; do not require OCR dependencies",
    )
    args = parser.parse_args()
    source = args.video.expanduser().resolve()
    if not source.is_file():
        parser.error(f"video does not exist: {source}")
    if (
        not math.isfinite(args.ocr_interval)
        or not math.isfinite(args.scene_threshold)
        or args.ocr_interval <= 0
        or not 0 < args.scene_threshold < 1
    ):
        parser.error("--ocr-interval must be positive and --scene-threshold must be between 0 and 1")
    destination = args.output_dir.expanduser().resolve()
    destination.mkdir(parents=True, exist_ok=True)
    ffmpeg = find_ffmpeg()
    try:
        cuts = detect_cuts(ffmpeg, source, args.scene_threshold)
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"FFmpeg scene detection failed:\n{(exc.stderr or '')[-3000:]}\n")
    (destination / "shot-change-index.json").write_text(
        json.dumps({"scene_threshold": args.scene_threshold, "timestamps_seconds": cuts}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    subtitles: list[dict] = []
    outputs = ["shot-change-index.json"]
    if not args.skip_ocr:
        subtitle_path = destination / "subtitle-ocr-index.json"
        subtitles = ocr_subtitles(ffmpeg, source, args.ocr_interval, subtitle_path)
        outputs.append(subtitle_path.name)
    summary = {
        "source_file": source.name,
        "scene_threshold": args.scene_threshold,
        "shot_change_count": len(cuts),
        "subtitle_sample_interval_seconds": args.ocr_interval,
        "subtitle_observation_count": len(subtitles),
        "ocr_skipped": args.skip_ocr,
        "outputs": outputs,
    }
    (destination / "analysis-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
