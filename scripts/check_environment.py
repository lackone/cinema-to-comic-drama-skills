#!/usr/bin/env python3
"""Check local media tooling; optionally run a small CPU OCR inference."""

from __future__ import annotations

import argparse
import importlib.metadata
import re
import shutil
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ocr", action="store_true", help="also initialize and run the bundled OCR models")
    args = parser.parse_args()
    failures: list[str] = []

    if (3, 10) <= sys.version_info[:2] < (3, 14):
        print(f"PASS Python {sys.version.split()[0]} (supported: 3.10-3.13)")
    else:
        failures.append(f"Python {sys.version.split()[0]} is outside the declared 3.10-3.13 range")

    try:
        from PIL import Image

        Image.new("RGB", (8, 8), "white")
        print(f"PASS Pillow {importlib.metadata.version('Pillow')}")
    except (ImportError, OSError) as exc:
        failures.append(f"Pillow is unavailable: {exc}")

    try:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            import imageio_ffmpeg

            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        result = subprocess.run(
            [ffmpeg, "-version"], check=True, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=15,
        )
        version_line = result.stdout.splitlines()[0]
        version = re.search(r"ffmpeg version\s+n?(\d+)", version_line)
        if version and int(version.group(1)) < 5:
            failures.append("FFmpeg 5+ is required for the frame-output options; update the system FFmpeg")
        else:
            print(f"PASS {version_line}")
    except (ImportError, RuntimeError, OSError, subprocess.SubprocessError) as exc:
        failures.append(f"FFmpeg is unavailable: {exc}")

    if args.ocr:
        try:
            import numpy as np
            from rapidocr_onnxruntime import RapidOCR

            engine = RapidOCR(det_use_cuda=False, cls_use_cuda=False, rec_use_cuda=False)
            engine(np.full((96, 320, 3), 255, dtype=np.uint8))
            print(f"PASS CPU OCR inference (RapidOCR {importlib.metadata.version('rapidocr-onnxruntime')})")
        except Exception as exc:
            failures.append(f"OCR initialization or inference failed: {exc}")
    else:
        print("INFO OCR was not checked; add --ocr to verify its dependencies and models")

    if failures:
        for failure in failures:
            print(f"FAIL {failure}", file=sys.stderr)
        print("Prepare the environment with: uv sync --locked --python 3.12", file=sys.stderr)
        return 1
    print("Environment checks passed. Supply your own video/subtitles for film analysis.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
