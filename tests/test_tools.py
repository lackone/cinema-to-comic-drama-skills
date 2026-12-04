"""Regression checks using synthetic media and isolated temporary libraries."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import analyze_film
import build_contact_sheets
import build_skill_package
import build_subtitle_anchors
import validate_library


def ffmpeg_path() -> str | None:
    executable = shutil.which("ffmpeg")
    if executable:
        return executable
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        return None


FFMPEG = ffmpeg_path()


class SubtitleTests(unittest.TestCase):
    def test_gb18030_is_not_mistaken_for_bomless_utf16(self):
        text = "1\n00:00:00,000 --> 00:00:01,000\n你好\n\n"
        decoded, _ = build_subtitle_anchors.decode_srt(text.encode("gb18030"))
        self.assertEqual(decoded, text)

    def test_numeric_dialogue_is_retained(self):
        with tempfile.TemporaryDirectory() as directory:
            subtitle = Path(directory) / "numbers.srt"
            subtitle.write_text(
                "1\n00:00:00,000 --> 00:00:01,000\n100\n\n", encoding="utf-8"
            )
            cues, _ = build_subtitle_anchors.parse_srt(subtitle)
            self.assertEqual(cues[0]["lines"], ["100"])

    def test_utf16_subtitles_remain_supported(self):
        text = "1\n00:00:00,000 --> 00:00:01,000\n你好\n\n"
        decoded, _ = build_subtitle_anchors.decode_srt(text.encode("utf-16"))
        self.assertEqual(decoded, text)

    def test_source_cue_numbers_survive_empty_and_nonsequential_blocks(self):
        with tempfile.TemporaryDirectory() as directory:
            subtitle = Path(directory) / "source.srt"
            subtitle.write_text(
                "10\n00:00:01,000 --> 00:00:02,000\nfirst\n\n"
                "11\n00:00:03,000 --> 00:00:04,000\n\n"
                "12\n00:00:05,000 --> 00:00:06,000\nlast\n\n",
                encoding="utf-8",
            )
            cues, _ = build_subtitle_anchors.parse_srt(subtitle)
            self.assertEqual([cue["cue_number"] for cue in cues], [10, 12])
            self.assertEqual([cue["sequence_number"] for cue in cues], [1, 2])

    def test_invalid_time_components_are_not_silently_normalized(self):
        with tempfile.TemporaryDirectory() as directory:
            subtitle = Path(directory) / "invalid.srt"
            subtitle.write_text(
                "1\n00:65:00,000 --> 00:65:01,000\ninvalid\n\n", encoding="utf-8"
            )
            with self.assertRaises(ValueError):
                build_subtitle_anchors.parse_srt(subtitle)

    def test_explicit_big5_encoding_preserves_ambiguous_legacy_text(self):
        text = "1\n00:00:01,000 --> 00:00:02,000\n妳們請看這邊\n\n"
        decoded, encoding = build_subtitle_anchors.decode_srt(text.encode("big5"), encoding="big5")
        self.assertEqual(decoded, text)
        self.assertEqual(encoding, "big5")

    def test_source_order_and_coverage_use_all_cues(self):
        cues = [
            {"cue_number": 10, "sequence_number": 1, "start_seconds": 4.0, "end_seconds": 9.0, "lines": ["late"]},
            {"cue_number": 12, "sequence_number": 2, "start_seconds": 1.0, "end_seconds": 2.0, "lines": ["early"]},
        ]
        timing, _, summary = build_subtitle_anchors.build_reports(
            "video.mkv", "source.srt", "source.srt", cues, "utf-8", 10.0,
        )
        self.assertEqual(timing["first_cue_seconds"], 1.0)
        self.assertEqual(timing["last_cue_end_seconds"], 9.0)
        self.assertEqual(timing["uncovered_video_end_seconds"], 1.0)
        self.assertTrue(summary["timing_warnings"])


@unittest.skipUnless(FFMPEG, "FFmpeg is required for synthetic-media checks")
class MediaTests(unittest.TestCase):
    def test_subtitle_report_preserves_citations_and_checks_video_bounds(self):
        with tempfile.TemporaryDirectory(prefix="cinema-subtitle-test-") as directory:
            workspace = Path(directory)
            source = workspace / "sample.mkv"
            subprocess.run(
                [
                    FFMPEG, "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=black:size=96x96:rate=10:duration=2",
                    "-c:v", "ffv1", str(source),
                ],
                check=True, capture_output=True,
            )
            subtitle = workspace / "source.srt"
            subtitle.write_text(
                "10\n00:00:00,200 --> 00:00:00,600\nfirst\n\n"
                "20\n00:00:00,700 --> 00:00:00,800\n\n"
                "30\n00:00:01,500 --> 00:00:03,000\noutside\n\n",
                encoding="utf-8",
            )
            output = workspace / "evidence"
            result = subprocess.run(
                [
                    sys.executable, str(ROOT / "scripts/build_subtitle_anchors.py"),
                    str(source), str(subtitle), str(output),
                ],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads((output / "subtitle-cue-times.json").read_text(encoding="utf-8"))
            summary = json.loads((output / "subtitle-validation.json").read_text(encoding="utf-8"))
            self.assertEqual([cue["cue_number"] for cue in data["cue_times"]], [10, 30])
            self.assertEqual([cue["sequence_number"] for cue in data["cue_times"]], [1, 2])
            self.assertEqual(data["first_cue_seconds"], 0.2)
            self.assertEqual(data["synchronization"], {"status": "unverified", "offset_seconds": None})
            self.assertNotIn("first_cue_video_offset_seconds", data)
            self.assertNotIn("first_cue_video_offset_seconds", summary)
            self.assertTrue(any("video duration" in issue for issue in data["timing_warnings"]))

    def test_invalid_media_is_not_reported_as_zero_cuts(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.mkv"
            source.write_bytes(b"This is not a video.")
            with self.assertRaises(subprocess.CalledProcessError):
                analyze_film.detect_cuts(FFMPEG, source, 0.35)

    def test_contact_sheet_timestamp_and_persistent_tile_locations(self):
        from PIL import Image

        with tempfile.TemporaryDirectory(prefix="cinema-media-test-") as directory:
            workspace = Path(directory)
            source = workspace / "竖屏 sample.mkv"
            subprocess.run(
                [
                    FFMPEG, "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=red:size=96x160:rate=10:duration=0.5",
                    "-f", "lavfi", "-i", "color=blue:size=96x160:rate=10:duration=1.5",
                    "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]",
                    "-map", "[v]", "-c:v", "ffv1", str(source),
                ],
                check=True, capture_output=True,
            )
            output = workspace / "evidence"
            result = subprocess.run(
                [
                    sys.executable, str(ROOT / "scripts/build_contact_sheets.py"),
                    str(source), str(output), "--interval", "1", "--per-sheet", "1",
                ],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            rows = json.loads((output / "frame-index.json").read_text(encoding="utf-8"))
            self.assertEqual([row["timestamp_seconds"] for row in rows], [0.0, 1.0])
            for row in rows:
                self.assertTrue((output / row["sheet"]).is_file())
                self.assertEqual((row["row"], row["column"]), (1, 1))
            with Image.open(output / rows[0]["sheet"]) as sheet:
                red, green, blue = sheet.convert("RGB").getpixel((172, 120))
            self.assertGreater(red, 200, "The 0-second tile must show the initial red frame")
            self.assertLess(blue, 50)

    def test_continuous_ocr_subtitle_has_one_anchor(self):
        with tempfile.TemporaryDirectory(prefix="cinema-ocr-test-") as directory:
            workspace = Path(directory)
            source = workspace / "sample.mkv"
            subprocess.run(
                [
                    FFMPEG, "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=white:size=160x96:rate=10:duration=2",
                    "-c:v", "ffv1", str(source),
                ],
                check=True, capture_output=True,
            )
            with patch("rapidocr_onnxruntime.RapidOCR") as engine:
                engine.return_value.return_value = ([([], "stable subtitle", 0.99)], 0)
                rows = analyze_film.ocr_subtitles(FFMPEG, source, 0.5, workspace / "anchors.json")
            self.assertGreaterEqual(engine.return_value.call_count, 4)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["timestamp_seconds"], 0.0)


class PackagingTests(unittest.TestCase):
    def test_force_cannot_replace_an_ancestor_of_the_source(self):
        with tempfile.TemporaryDirectory(prefix="cinema-package-test-") as directory:
            workspace = Path(directory).resolve()
            root = workspace / build_skill_package.SKILL_NAME / "source"
            root.mkdir(parents=True)
            skill = root / "SKILL.md"
            skill.write_text("---\nname: example\ndescription: example\n---\n", encoding="utf-8")
            self.assertTrue(root.is_relative_to(workspace))
            result = subprocess.run(
                [
                    sys.executable, str(ROOT / "scripts/build_skill_package.py"),
                    "--root", str(root), "--output", str(workspace), "--force",
                ],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(skill.is_file(), "The source library must survive a rejected build")

    def test_local_runtime_tests_and_private_dotfiles_are_excluded(self):
        with tempfile.TemporaryDirectory(prefix="cinema-package-test-") as directory:
            root = Path(directory)
            for relative in (
                ".venv/runtime.txt", "tests/test_local.py", "films/assets/source.mp4",
                "films/assets/source.rm", "films/assets/source.RMVB",
                "references/.env", "references/.env.local", "references/guide.md", "SKILL.md",
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("sample", encoding="utf-8")
            for relative in (
                ".venv/runtime.txt", "tests/test_local.py", "films/assets/source.mp4",
                "films/assets/source.rm", "films/assets/source.RMVB",
                "references/.env", "references/.env.local",
            ):
                self.assertTrue(build_skill_package.should_skip(root / relative, root), relative)
            self.assertFalse(build_skill_package.should_skip(root / "references/guide.md", root))


class ValidationTests(unittest.TestCase):
    def test_contact_sheet_rejects_non_finite_time_options(self):
        for option, value in (
            ("--interval", "nan"),
            ("--start-seconds", "inf"),
            ("--end-seconds", "nan"),
        ):
            with self.subTest(option=option, value=value), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source = root / "input.mkv"
                source.write_bytes(b"placeholder")
                with patch(
                    "sys.argv",
                    ["build_contact_sheets.py", str(source), str(root / "out"), option, value],
                ):
                    with self.assertRaises(SystemExit) as raised:
                        build_contact_sheets.main()
                self.assertEqual(raised.exception.code, 2)

    def test_film_analysis_rejects_non_finite_ocr_interval(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "input.mkv"
            source.write_bytes(b"placeholder")
            with patch(
                "sys.argv",
                ["analyze_film.py", str(source), str(root / "out"), "--ocr-interval", "nan"],
            ):
                with self.assertRaises(SystemExit) as raised:
                    analyze_film.main()
            self.assertEqual(raised.exception.code, 2)

    def make_technique_library(self, root: Path, registry_end: int = 10) -> Path:
        documents = {
            "films/sample-2026.md": "# Sample\n\n## 技法卡\n" + "\n".join(
                f"### XY-{number:02d}｜Technique\n\nSource and observable decision.\n"
                for number in range(1, 11)
            ),
            "films/index.md": "[Film](sample-2026.md)\n",
            "comic_drama_skills/sample-2026/SKILL.md": (
                "XY-01–XY-10\n\n"
                "## 按制作阶段调用本片技法\n\n"
                "| 阶段码 | 制作环节 | 阶段覆盖状态 |\n| --- | --- | --- |\n"
                + "\n".join(
                    f"| `P{number}` | Stage {number} | 功能参考 |" for number in range(1, 8)
                )
                + "\n"
            ),
            "comic_drama_skills/index.md": (
                f"| XY-01–XY-{registry_end:02d} | [Skill](sample-2026/SKILL.md) |\n"
            ),
            "techniques/index.md": "\n".join(
                f"| `XY-{number:02d}` `#story` `#space` | [Film](../films/sample-2026.md) |"
                for number in range(1, 11)
            ),
        }
        for relative, text in documents.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return root / "films/sample-2026.md"

    def test_complete_technique_registration_accepts_new_film_prefix(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_technique_library(root)
            # One film can support another family's technique without owning it.
            with (root / "techniques/index.md").open("a", encoding="utf-8") as stream:
                stream.write("\n| AB-01 `#story` `#space` | [Also supported by this film](../films/sample-2026.md) |\n")
            self.assertEqual(validate_library.validate_technique_coverage(root), [])

    def test_technique_index_requires_two_search_tags(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_technique_library(root)
            index = root / "techniques/index.md"
            content = index.read_text(encoding="utf-8").replace("`#space`", "", 1)
            index.write_text(content, encoding="utf-8")
            issues = validate_library.validate_technique_coverage(root)
            self.assertTrue(any(
                "requires at least two unique search tags" in issue and "XY-01" in issue
                for issue in issues
            ))

    def test_shortened_index_range_does_not_hide_unregistered_cards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_technique_library(root, registry_end=8)
            issues = validate_library.validate_technique_coverage(root)
            self.assertTrue(any("XY-09" in issue and "XY-10" in issue for issue in issues))
            self.assertTrue(any("comic_drama_skills/index.md" in issue for issue in issues))

    def test_skill_card_without_report_evidence_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_technique_library(root)
            skill = root / "comic_drama_skills/sample-2026/SKILL.md"
            skill.write_text("XY-01–XY-11\n", encoding="utf-8")
            issues = validate_library.validate_technique_coverage(root)
            self.assertTrue(any("undefined=['XY-11']" in issue for issue in issues))

    def test_missing_film_skill_phase_mapping_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_technique_library(root)
            skill = root / "comic_drama_skills/sample-2026/SKILL.md"
            content = skill.read_text(encoding="utf-8")
            skill.write_text(
                "\n".join(line for line in content.splitlines() if "`P4`" not in line) + "\n",
                encoding="utf-8",
            )
            issues = validate_library.validate_technique_coverage(root)
            self.assertTrue(any("missing production phase mapping rows" in issue and "P4" in issue
                                for issue in issues))

    def test_invalid_film_skill_phase_coverage_state_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_technique_library(root)
            skill = root / "comic_drama_skills/sample-2026/SKILL.md"
            content = skill.read_text(encoding="utf-8").replace("| `P3` | Stage 3 | 功能参考 |", "| `P3` | Stage 3 | 待研究 |")
            skill.write_text(content, encoding="utf-8")
            issues = validate_library.validate_technique_coverage(root)
            self.assertTrue(any("invalid production phase coverage states" in issue and "P3" in issue
                                for issue in issues))

    def test_phase_rows_in_fenced_examples_do_not_satisfy_mapping(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_technique_library(root)
            skill = root / "comic_drama_skills/sample-2026/SKILL.md"
            phase_rows = "\n".join(
                f"| `P{number}` | Stage {number} | 功能参考 |" for number in range(1, 8)
            )
            skill.write_text(
                "XY-01–XY-10\n\n## 按制作阶段调用本片技法\n\n"
                "```markdown\n| 阶段码 | 制作环节 | 阶段覆盖状态 |\n| --- | --- | --- |\n"
                + phase_rows + "\n```\n",
                encoding="utf-8",
            )
            issues = validate_library.validate_technique_coverage(root)
            self.assertTrue(any("missing production phase mapping rows" in issue and "P1" in issue
                                for issue in issues))

    def test_compact_cards_do_not_count_cross_references_as_definitions(self):
        text = (
            "## Other\n### XY-99｜Not a card\n"
            "## 技法卡\n| ID | Source |\n"
            "| XY-01 Rule | Compare ZZ-02 and XY-03 |\n"
            "| XY-02 Rule | Source |\n"
            "## Production\n### XY-98｜Not a card\n"
        )
        self.assertEqual(validate_library.technique_definitions(text), ["XY-01", "XY-02"])

    def test_technique_references_work_next_to_chinese_and_exclude_task_ids(self):
        text = "使用DR-01，比较DR-03–DR-05及DBS-11；补证任务EV-DR-02与EV-DBS-10。"
        self.assertEqual(
            validate_library.technique_references(text),
            {"DR-01", "DR-03", "DR-04", "DR-05", "DBS-11"},
        )
        self.assertEqual(validate_library.technique_references("DR-01-DR-03"),
                         {"DR-01", "DR-02", "DR-03"})
        self.assertEqual(validate_library.technique_references("EV-DR-01–EV-DR-03"), set())

    def test_phase_table_under_subheading_still_belongs_to_phase_section(self):
        text = (
            "## 按制作阶段调用本片技法\n\n### 按需选择\n"
            "| `P1` | 剧本 | 功能参考 |\n"
            "## Other\n| `P2` | 分集 | 项目自定 |\n"
        )
        self.assertEqual(validate_library.film_phase_rows(text), [("P1", "功能参考")])

    def test_non_draft_card_needs_its_own_existing_film_evidence_link(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = self.make_technique_library(root)
            (root / "library.json").write_text(json.dumps({
                "films": [{"report": "films/sample-2026.md", "status": "partial"}],
                "documents": [],
            }), encoding="utf-8")
            own = root / "films/assets/sample-2026/source.srt"
            own.parent.mkdir(parents=True)
            own.write_text("1\n00:00:01,000 --> 00:00:02,000\nEvidence\n", encoding="utf-8")
            other = root / "films/assets/other-2026/source.srt"
            other.parent.mkdir(parents=True)
            other.write_bytes(own.read_bytes())
            content = report.read_text(encoding="utf-8")
            report.write_text(content.replace(
                "Source and observable decision.",
                "[Source](assets/sample-2026/source.srt)",
            ), encoding="utf-8")
            self.assertEqual(validate_library.validate_technique_coverage(root), [])
            report.write_text(report.read_text(encoding="utf-8").replace(
                "assets/sample-2026/source.srt", "assets/other-2026/source.srt", 1,
            ), encoding="utf-8")
            issues = validate_library.validate_technique_coverage(root)
            self.assertEqual(len(issues), 1)
            self.assertIn("XY-01 has no direct local evidence link", issues[0])

    def test_missing_per_film_skill_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_technique_library(root)
            (root / "comic_drama_skills/sample-2026/SKILL.md").unlink()
            issues = validate_library.validate_technique_coverage(root)
            self.assertTrue(any("missing per-film skill" in issue for issue in issues))

    def test_cue_citations_detect_reversed_or_unknown_endpoints(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = self.make_technique_library(root)
            cues = root / "films/assets/sample-2026/subtitle-cue-times.json"
            cues.parent.mkdir(parents=True)
            cues.write_text(json.dumps({"cue_times": [
                {"cue_number": 10}, {"cue_number": 20}, {"cue_number": 30},
            ]}), encoding="utf-8")
            # Source cue numbers may have gaps; a range needn't be renumbered.
            report.write_text("cue 10–30\ncue 30–10\ncue 40\n", encoding="utf-8")
            issues = validate_library.validate_cue_references(report, root)
            self.assertEqual(len(issues), 2)
            self.assertTrue(any("reversed subtitle cue range" in issue for issue in issues))
            self.assertTrue(any("subtitle cue reference not found" in issue for issue in issues))

    def test_cue_citations_next_to_chinese_include_every_list_item_and_skill(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_technique_library(root)
            cues = root / "films/assets/sample-2026/subtitle-cue-times.json"
            cues.parent.mkdir(parents=True)
            cues.write_text(json.dumps({"cue_times": [
                {"cue_number": 10}, {"cue_number": 20}, {"cue_number": 30},
            ]}), encoding="utf-8")
            skill = root / "comic_drama_skills/sample-2026/SKILL.md"
            skill.write_text(
                "原SRT的cue10/40、20–30与cue30–10；cue20,50；rescue999。\n"
                "cue10，00:12:30–00:12:35；cue20, 01:02:03；cue30、00:01:02。\n"
                "See cue60.\n",
                encoding="utf-8",
            )
            issues = validate_library.validate_cue_references(skill, root, film_slug="sample-2026")
            self.assertEqual(len(issues), 4)
            self.assertTrue(any("cue 40" in issue for issue in issues))
            self.assertTrue(any("cue 50" in issue for issue in issues))
            self.assertTrue(any("cue 60" in issue for issue in issues))
            self.assertTrue(any("reversed subtitle cue range" in issue for issue in issues))

    def test_broken_markdown_image_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "example.md").write_text("![Evidence](missing.jpg)\n", encoding="utf-8")
            issues = validate_library.validate(root)
            self.assertTrue(any("broken local link: missing.jpg" in issue for issue in issues))

    def test_missing_contact_sheet_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            index = root / "frame-index.json"
            data = [{"sheet": "missing.jpg", "tile_number": 1, "row": 1, "column": 1}]
            issues = validate_library.validate_frame_index(index, data, root)
            self.assertTrue(any("sheet does not exist" in issue for issue in issues))

    def test_frame_index_rejects_invalid_times_and_duplicate_locations(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "sheet.jpg").write_bytes(b"fixture")
            index = root / "frame-index.json"
            def sample(tile, timestamp):
                return {"sheet": "sheet.jpg", "tile_number": tile, "row": 1,
                        "column": tile, "timestamp_seconds": timestamp}
            self.assertEqual(validate_library.validate_frame_index(
                index, [sample(1, 0), sample(2, 1.5)], root,
            ), [])
            for timestamp in (None, True, -1, float("nan"), float("inf")):
                with self.subTest(timestamp=timestamp):
                    issues = validate_library.validate_frame_index(index, [sample(1, timestamp)], root)
                    self.assertTrue(any("timestamp_seconds must be finite" in issue for issue in issues))
            issues = validate_library.validate_frame_index(
                index, [sample(1, 2), sample(1, 1)], root,
            )
            self.assertTrue(any("duplicates a sheet/tile location" in issue for issue in issues))
            self.assertTrue(any("timestamps must be strictly increasing" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
