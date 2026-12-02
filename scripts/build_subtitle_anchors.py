#!/usr/bin/env python3
"""Validate user-supplied SRT timing and build short, film-timed dialogue anchors."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


TIME = re.compile(
    r"(?P<sh>\d{2,}):(?P<sm>\d{2}):(?P<ss>\d{2})[,.](?P<sms>\d{3})"
    r"\s*-->\s*"
    r"(?P<eh>\d{2,}):(?P<em>\d{2}):(?P<es>\d{2})[,.](?P<ems>\d{3})"
)


def seconds(match: re.Match[str], prefix: str = "s") -> float:
    return (
        int(match[f"{prefix}h"]) * 3600
        + int(match[f"{prefix}m"]) * 60
        + int(match[f"{prefix}s"])
        + int(match[f"{prefix}ms"]) / 1000
    )


def timestamp(value: float) -> str:
    total_ms = round(value * 1000)
    hrs, total_ms = divmod(total_ms, 3_600_000)
    mins, total_ms = divmod(total_ms, 60_000)
    secs, millis = divmod(total_ms, 1_000)
    return f"{hrs:02}:{mins:02}:{secs:02}.{millis:03}"


def decode_srt(data: bytes, encoding: str | None = None) -> tuple[str, str]:
    if encoding is not None:
        text = data.decode(encoding).lstrip("\ufeff")
        if not TIME.search(text):
            raise ValueError(f"Cannot find SRT timing using the requested encoding {encoding!r}.")
        return text, encoding
    for candidate in ("utf-8-sig", "utf-8", "utf-16", "gb18030", "big5"):
        try:
            text = data.decode(candidate)
        except UnicodeDecodeError:
            continue
        # BOM-less legacy encodings can decode as meaningless UTF-16 without
        # raising an exception. Accept a decoding only if SRT timing survives.
        if TIME.search(text):
            return text, candidate
    raise ValueError("Cannot find SRT timing in UTF-8, UTF-16, GB18030 or Big5 text.")


def parse_srt(path: Path, encoding: str | None = None) -> tuple[list[dict], str]:
    text, encoding = decode_srt(path.read_bytes(), encoding=encoding)
    cues = []
    for cue in re.split(r"\n\s*\n", text.replace("\r\n", "\n").replace("\r", "\n")):
        timing = TIME.search(cue)
        if timing is None:
            continue
        source_number = cue[: timing.start()].strip()
        cue_number = int(source_number) if re.fullmatch(r"\d+", source_number) else None
        for component in ("sm", "ss", "em", "es"):
            if int(timing[component]) >= 60:
                raise ValueError(
                    f"Invalid SRT minute/second component in cue {cue_number}: {timing.group(0)}"
                )
        content = cue[timing.end() :]
        lines = [re.sub(r"\s+", " ", line).strip() for line in content.splitlines()]
        lines = [line for line in lines if line]
        if not lines:
            continue
        cues.append(
            {
                "cue_number": cue_number,
                "sequence_number": len(cues) + 1,
                "start_seconds": round(seconds(timing, "s"), 3),
                "end_seconds": round(seconds(timing, "e"), 3),
                "lines": lines,
            }
        )
    if not cues:
        raise ValueError(f"No standard SRT cues found in {path}")
    return cues, encoding


def cue_label(cue: dict) -> str:
    number = cue["cue_number"]
    sequence = cue["sequence_number"]
    return f"cue {number} (sequence {sequence})" if number is not None else f"unnumbered cue (sequence {sequence})"


def timing_warnings(cues: list[dict], duration: float | None = None) -> list[str]:
    warnings: list[str] = []
    previous: dict | None = None
    for cue in cues:
        label = cue_label(cue)
        if cue["end_seconds"] <= cue["start_seconds"]:
            warnings.append(
                f"{label} ends at or before its start "
                f"({cue['start_seconds']:.3f}–{cue['end_seconds']:.3f})"
            )
        if duration is not None and max(cue["start_seconds"], cue["end_seconds"]) > duration:
            warnings.append(
                f"{label} exceeds video duration "
                f"({cue['start_seconds']:.3f}–{cue['end_seconds']:.3f} > {duration:.3f})"
            )
        if previous is not None and cue["start_seconds"] < previous["start_seconds"]:
            warnings.append(f"{label} starts before the preceding cue in source order")
        elif previous is not None and cue["start_seconds"] < previous["end_seconds"]:
            warnings.append(
                f"{label} overlaps the preceding cue "
                f"({previous['end_seconds']:.3f} > {cue['start_seconds']:.3f})"
            )
        previous = cue
    return warnings


def video_duration(ffmpeg: str, video: Path) -> float:
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(video)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", result.stderr)
    if not match:
        raise ValueError(f"Could not read media duration: {video}")
    hours, minutes, secs = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(secs)


def bundled_ffmpeg() -> str:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        return ffmpeg
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as exc:
        raise SystemExit("Install ffmpeg or Python package imageio-ffmpeg before running this script.") from exc


def build_reports(
    video_file: str,
    subtitle_source_file: str,
    subtitle_reference: str,
    cues: list[dict],
    encoding: str,
    duration: float,
    block_seconds: int = 240,
    anchors_per_block: int = 2,
    max_characters: int = 72,
    *,
    duration_source: str = "ffmpeg",
) -> tuple[dict, str, dict]:
    """Build portable reports; duration provenance is explicit for archived media."""
    timing_issues = timing_warnings(cues, duration)
    first_time = min(cue["start_seconds"] for cue in cues)
    last_time = max(cue["end_seconds"] for cue in cues)
    in_video = [
        cue for cue in cues
        if cue["start_seconds"] < duration and cue["end_seconds"] > max(0, cue["start_seconds"])
    ]
    lead_in = round(max(0, min(cue["start_seconds"] for cue in in_video)), 3) if in_video else None
    tail = round(max(0, duration - max(cue["end_seconds"] for cue in in_video)), 3) if in_video else None
    common = {
        "schema_version": 2,
        "video_file": video_file,
        "video_duration_seconds": round(duration, 3),
        "video_duration_source": duration_source,
        "subtitle_source_file": subtitle_source_file,
        "subtitle_file": subtitle_reference,
        "encoding": encoding,
        "cue_count": len(cues),
        "first_cue_seconds": round(first_time, 3),
        "last_cue_end_seconds": round(last_time, 3),
        "synchronization": {"status": "unverified", "offset_seconds": None},
        "timing_warnings": timing_issues,
        "uncovered_video_lead_in_seconds": lead_in,
        "uncovered_video_end_seconds": tail,
    }
    timing = dict(common)
    timing["cue_times"] = [
        {field: cue[field] for field in ("cue_number", "sequence_number", "start_seconds", "end_seconds")}
        for cue in cues
    ]
    report = [
        f"# 字幕时间锚点｜{video_file}",
        "",
        f"- 本地影片文件：`{video_file}`；时长来源：`{duration_source}`。",
        f"- 字幕文件：`{subtitle_reference}`（原文件名：`{subtitle_source_file}`；{encoding}）",
        f"- 影片时长：{timestamp(duration)}；字幕共 {len(cues)} 条；首条 {timestamp(first_time)}；末条结束于 {timestamp(last_time)}。",
        "- 同步未核验：首条字幕开始时间不是音画同步偏移；格式、时长范围和重叠检查不能证明字幕与本版片源匹配。需在片头、中段、末段核对实际对白。",
        "- 编号：cue 为原 SRT 编号（缺失时为 null），sequence 为保留的非空字幕顺序；引用时同时给出文件和时码。旧数据中的 first_cue_video_offset_seconds 已移除，请读取 first_cue_seconds。",
        f"- 下列摘录按 {block_seconds} 秒分段，每段最多 {anchors_per_block} 条；仅用于对白定位，文字、说话者和翻译仍须核对，编码错误可用 --encoding 显式指定。",
        "",
    ]
    if in_video:
        report.extend([
            f"- 视频范围内的字幕未覆盖：片头 00:00:00 至 {timestamp(lead_in)}；片尾 {timestamp(duration - tail)} 至 {timestamp(duration)}。中间无字幕区间另行核对，未覆盖不等于没有对白。",
            "",
        ])
    else:
        report.extend(["- 没有有效字幕区间落在视频范围内；无法据此建立片头/片尾覆盖。", ""])
    if timing_issues:
        report.extend(
            [
                f"- 时码校验警告（{len(timing_issues)} 条）：" + "；".join(timing_issues),
                "",
            ]
        )
    total_blocks = int(duration // block_seconds) + 1
    for block in range(total_blocks):
        start = block * block_seconds
        end = min((block + 1) * block_seconds, duration)
        bucket = sorted(
            [cue for cue in cues if start <= cue["start_seconds"] < end],
            key=lambda cue: cue["start_seconds"],
        )
        if not bucket:
            continue
        if len(bucket) <= anchors_per_block:
            chosen = bucket
        else:
            last_index = len(bucket) - 1
            sample_indexes = sorted(
                {round(n * last_index / (anchors_per_block - 1)) for n in range(anchors_per_block)}
                if anchors_per_block > 1
                else {0}
            )
            chosen = [bucket[index] for index in sample_indexes]
        report.append(f"## {timestamp(start)}–{timestamp(end)}（{len(bucket)} 条字幕）")
        report.append("")
        for cue in chosen:
            text = " / ".join(cue["lines"])
            if len(text) > max_characters:
                text = text[: max_characters - 1] + "…"
            report.append(f"- {timestamp(cue['start_seconds'])}–{timestamp(cue['end_seconds'])}（{cue_label(cue)}）：{text}")
        report.append("")
    summary = dict(common)
    summary["output_files"] = ["subtitle-cue-times.json", "subtitle-dialogue-anchors.md"]
    return timing, "\n".join(report).rstrip() + "\n", summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("subtitle", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--block-seconds", type=int, default=240)
    parser.add_argument("--anchors-per-block", type=int, default=2)
    parser.add_argument("--max-characters", type=int, default=72)
    parser.add_argument("--encoding", help="explicit subtitle encoding, e.g. big5; auto-detection is best effort")
    args = parser.parse_args()
    video = args.video.expanduser().resolve()
    subtitle = args.subtitle.expanduser().resolve()
    if not video.is_file() or not subtitle.is_file():
        parser.error("Both the video and the caller-supplied subtitle must exist.")
    if min(args.block_seconds, args.anchors_per_block, args.max_characters) <= 0:
        parser.error("Block duration, anchor count and excerpt length must be positive.")
    try:
        cues, encoding = parse_srt(subtitle, encoding=args.encoding)
        duration = video_duration(bundled_ffmpeg(), video)
    except (ValueError, LookupError) as error:
        parser.error(str(error))
    destination = args.output_dir.expanduser().resolve()
    destination.mkdir(parents=True, exist_ok=True)
    try:
        subtitle_reference = subtitle.relative_to(destination).as_posix()
    except ValueError:
        subtitle_reference = subtitle.name
    timing, report, summary = build_reports(
        video.name, subtitle.name, subtitle_reference, cues, encoding, duration,
        args.block_seconds, args.anchors_per_block, args.max_characters,
    )
    for name, data in (("subtitle-cue-times.json", timing), ("subtitle-validation.json", summary)):
        (destination / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (destination / "subtitle-dialogue-anchors.md").write_text(report, encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
