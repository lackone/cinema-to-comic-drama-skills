#!/usr/bin/env python3
"""Check paths, evidence references, skill metadata, and technique registration."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit


ABSOLUTE_PATH = re.compile(
    r"(?<![\w])(?:[A-Za-z]:[\\/]+|\\\\[^\s\\/]+[\\/]+|/Users/|/home/|file://)",
    re.IGNORECASE,
)
MARKDOWN_LINK = re.compile(r"!?\[(?:\\.|[^\]\\])*\]\(([^)]+)\)")
FRONTMATTER_NAME = re.compile(r"(?m)^name:\s*\S.*$")
FRONTMATTER_DESCRIPTION = re.compile(r"(?m)^description:\s*\S.*$")
RETIRED_NAMING = re.compile(r"(?:manhua[-_]skills|film-to-manhua)", re.IGNORECASE)
EXPECTED_ROOT_SKILL_NAME = "cinema-to-comic-drama-skills"
TECHNIQUE_ID = re.compile(
    r"(?<![A-Za-z0-9_-])[A-Z][A-Z0-9]{1,9}-\d{2}(?![A-Za-z0-9_-])"
)
FILM_PHASE_ROW = re.compile(
    r"^\|\s*`(P[1-7])`\s*\|\s*[^|]+\|\s*([^|]+)\|"
)
FILM_PHASE_SECTION = "按制作阶段调用本片技法"
REQUIRED_FILM_PHASES = frozenset(f"P{number}" for number in range(1, 8))
FILM_PHASE_COVERAGE_STATES = frozenset(
    {"可直接指导", "功能参考", "待补证", "项目自定"}
)
TECHNIQUE_RANGE = re.compile(
    r"(?<![A-Za-z0-9_-])([A-Z][A-Z0-9]{1,9}-)(\d{2})\s*[–—-]\s*"
    r"([A-Z][A-Z0-9]{1,9}-)(\d{2})(?![A-Za-z0-9_-])"
)
CUE_REFERENCE = re.compile(
    r"(?<![A-Za-z0-9_])cue\s*"
    r"(\d+(?![\d:：])(?:\s*[–—-]\s*\d+(?![\d:：]))?"
    r"(?:\s*[/、，,]\s*\d+(?![\d:：])(?:\s*[–—-]\s*\d+(?![\d:：]))?)*)",
    re.IGNORECASE,
)
CUE_PART = re.compile(r"(\d+)(?:\s*[–—-]\s*(\d+))?")


def technique_references(text: str) -> set[str]:
    """Expand an explicit same-family range without treating it as two cards."""
    result = set(TECHNIQUE_ID.findall(text))
    for match in TECHNIQUE_RANGE.finditer(text):
        prefix, start, end_prefix, end = match.groups()
        if prefix == end_prefix and int(start) <= int(end):
            result.update(f"{prefix}{number:02d}" for number in range(int(start), int(end) + 1))
    return result


def technique_cards(text: str) -> list[dict]:
    """Locate authored cards, excluding references, examples in fences, and summaries."""
    result: list[dict] = []
    lines = text.splitlines()
    in_cards, fence, active = False, None, None

    def finish(end: int) -> None:
        nonlocal active
        if active is not None:
            while end > active["line"] and not lines[end - 1].strip():
                end -= 1
            active["end_line"] = end
            active["text"] = "\n".join(lines[active["line"] - 1:end])
            active = None

    for number, line in enumerate(lines, 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            value = marker.group(1)
            if fence is None:
                fence = value
            elif value[0] == fence[0] and len(value) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        heading = re.match(r"^(#{1,3})\s+", line)
        if heading:
            finish(number - 1)
            level = len(heading.group(1))
            if level <= 2:
                in_cards = level == 2 and "技法卡" in line
                continue
        if not in_cards:
            continue
        is_row = line.startswith("|") and active is None
        if not is_row and not (heading and len(heading.group(1)) == 3):
            continue
        label = line.split("|", 2)[1] if is_row else line[heading.end():]
        label = label.strip().strip("*` ")
        match = TECHNIQUE_ID.match(label)
        if match:
            card = {"id": match.group(), "title": label[match.end():].strip("*` ｜|:：–—-"),
                    "line": number, "end_line": number, "text": line}
            result.append(card)
            if not is_row:
                active = card
    finish(len(lines))
    return result


def technique_definitions(text: str) -> list[str]:
    """Use the same card locations as search/trace so their definitions cannot drift."""
    return [card["id"] for card in technique_cards(text)]


def film_phase_rows(text: str) -> list[tuple[str, str]]:
    """Read production phase rows only from the authored phase table, not examples."""
    rows: list[tuple[str, str]] = []
    in_section = False
    fence: tuple[str, int] | None = None
    for line in text.splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            value = marker.group(1)
            if fence is None:
                fence = (value[0], len(value))
            elif value[0] == fence[0] and len(value) >= fence[1]:
                fence = None
            continue
        if fence is not None:
            continue
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading:
            level, title = len(heading.group(1)), heading.group(2).strip()
            if in_section and level <= 2:
                break
            if level <= 2:
                in_section = level == 2 and title == FILM_PHASE_SECTION
            continue
        if in_section:
            match = FILM_PHASE_ROW.match(line)
            if match:
                rows.append((match.group(1), match.group(2).strip()))
    return rows


def validate_technique_coverage(root: Path) -> list[str]:
    """Keep the case, per-film skill, and two technique registries in agreement."""
    issues: list[str] = []
    registered_paths = {}
    film_states = {}
    catalog_path = root / 'library.json'
    if catalog_path.is_file():
        try:
            catalog = json.loads(catalog_path.read_text(encoding='utf-8-sig'))
            registered_paths = {row['id']: row['path'] for row in catalog.get('documents', [])}
            film_states = {row['report']: row['status'] for row in catalog.get('films', [])}
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            pass  # Catalog validation below reports malformed registrations.
    for report in sorted((root / "films").glob("*.md")):
        text = report.read_text(encoding="utf-8-sig")
        definitions = technique_definitions(text)
        if not definitions:
            continue
        relative = report.relative_to(root).as_posix()
        expected = set(definitions)
        if film_states.get(relative) in {"partial", "current"}:
            evidence_folder = (root / "films/assets" / report.stem).resolve()
            for card in technique_cards(text):
                linked_evidence = False
                for raw_target in MARKDOWN_LINK.findall(card["text"]):
                    target = urlsplit(markdown_target(raw_target))
                    if target.scheme or target.netloc or not target.path:
                        continue
                    destination = (report.parent / target.path).resolve()
                    if destination.is_relative_to(evidence_folder) and destination.is_file():
                        linked_evidence = True
                        break
                if not linked_evidence:
                    issues.append(
                        f"{relative}:{card['line']}: {card['id']} has no direct local evidence link "
                        "for this film"
                    )
        duplicates = sorted(card for card, count in Counter(definitions).items() if count > 1)
        if duplicates:
            issues.append(f"{relative}: duplicate technique definitions: {', '.join(duplicates)}")
        prefixes = {card.rsplit("-", 1)[0] for card in expected}
        skill = root / "comic_drama_skills" / report.stem / "SKILL.md"
        if not skill.is_file():
            issues.append(f"{relative}: missing per-film skill: {skill.relative_to(root).as_posix()}")
        else:
            skill_text = skill.read_text(encoding="utf-8-sig")
            skill_ids = technique_references(skill_text)
            phase_rows = film_phase_rows(skill_text)
            phase_codes = [code for code, _ in phase_rows]
            missing_phases = sorted(REQUIRED_FILM_PHASES - set(phase_codes))
            duplicate_phases = sorted(
                phase for phase, count in Counter(phase_codes).items() if count > 1
            )
            invalid_phase_states = sorted(
                (phase, state.strip())
                for phase, state in phase_rows
                if state.strip() not in FILM_PHASE_COVERAGE_STATES
            )
            if missing_phases:
                issues.append(
                    f"{skill.relative_to(root).as_posix()}: missing production phase mapping rows: "
                    f"{missing_phases}"
                )
            if duplicate_phases:
                issues.append(
                    f"{skill.relative_to(root).as_posix()}: duplicate production phase mapping rows: "
                    f"{duplicate_phases}"
                )
            if invalid_phase_states:
                issues.append(
                    f"{skill.relative_to(root).as_posix()}: invalid production phase coverage states: "
                    f"{invalid_phase_states}"
                )
            own_ids = {card for card in skill_ids if card.rsplit("-", 1)[0] in prefixes}
            missing, extra = expected - own_ids, own_ids - expected
            if missing or extra:
                issues.append(
                    f"{skill.relative_to(root).as_posix()}: technique coverage mismatch; "
                    f"missing={sorted(missing)}, undefined={sorted(extra)}"
                )

        registries = (
            (root / registered_paths.get('techniques', 'techniques/index.md'), report, True),
            (root / registered_paths.get('skills', registered_paths.get('films', 'comic_drama_skills/index.md')), skill, False),
        )
        for registry, destination, first_cell_only in registries:
            if not registry.resolve().is_relative_to(root.resolve()):
                issues.append('library.json: technique registry path escapes library root')
                continue
            target = Path(os.path.relpath(destination, registry.parent)).as_posix()
            registry_text = registry.read_text(encoding="utf-8-sig") if registry.is_file() else ""
            registered: set[str] = set()
            for line_number, row in enumerate(registry_text.splitlines(), 1):
                if row.startswith("|") and f"]({target})" in row:
                    first_cell = row.split("|", 2)[1]
                    row_ids = technique_references(first_cell if first_cell_only else row)
                    matching_ids = {
                        card for card in row_ids if card.rsplit("-", 1)[0] in prefixes
                    }
                    if first_cell_only and matching_ids:
                        tags = set(re.findall(r"#[^`\s|]+", first_cell))
                        if len(tags) < 2:
                            issues.append(
                                f"{registry.relative_to(root).as_posix()}:{line_number}: "
                                f"{report.stem} technique index row requires at least two "
                                f"unique search tags; {sorted(matching_ids)} has {len(tags)}"
                            )
                    registered.update(matching_ids)
            missing, extra = expected - registered, registered - expected
            if missing or extra:
                issues.append(
                    f"{registry.relative_to(root).as_posix()}: {report.stem} technique registry mismatch; "
                    f"missing={sorted(missing)}, undefined={sorted(extra)}"
                )
        film_index = root / "films/index.md"
        index_text = film_index.read_text(encoding="utf-8-sig") if film_index.is_file() else ""
        if f"]({report.name})" not in index_text:
            issues.append(f"films/index.md: missing film registration: {report.name}")
    return issues


def validate_cue_references(document: Path, root: Path, film_slug: str | None = None) -> list[str]:
    """Validate explicit cue/cue-range citations, without claiming semantic accuracy."""
    cues_path = root / "films/assets" / (film_slug or document.stem) / "subtitle-cue-times.json"
    if not cues_path.is_file():
        return []
    try:
        data = json.loads(cues_path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ValueError):
        return []  # The ordinary file pass reports unreadable/invalid JSON.
    if not isinstance(data, dict) or not isinstance(data.get("cue_times"), list):
        return []
    numbers = {
        row["cue_number"] for row in data["cue_times"]
        if isinstance(row, dict) and type(row.get("cue_number")) is int
    }
    if not numbers:
        return []
    issues: list[str] = []
    relative = document.relative_to(root).as_posix()
    for line_number, line in enumerate(document.read_text(encoding="utf-8-sig").splitlines(), 1):
        for match in CUE_REFERENCE.finditer(line):
            for part in CUE_PART.finditer(match.group(1)):
                start = int(part.group(1))
                end = int(part.group(2)) if part.group(2) else start
                if start > end:
                    issues.append(f"{relative}:{line_number}: reversed subtitle cue range: cue {part.group()}")
                elif start not in numbers or end not in numbers:
                    issues.append(f"{relative}:{line_number}: subtitle cue reference not found: cue {part.group()}")
    return issues


def files_to_check(root: Path) -> list[Path]:
    excluded = {".git", ".venv", "__pycache__"}
    return sorted(
        path
        for path in root.rglob("*")
        if path.is_file()
        and path.suffix.lower() in {".md", ".json"}
        and not any(part in excluded for part in path.relative_to(root).parts)
    )


def markdown_target(raw_target: str) -> str:
    target = raw_target.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        target = target.split(maxsplit=1)[0] if target else ""
    return unquote(target)


def reject_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def validate_frame_index(path: Path, data: object, root: Path) -> list[str]:
    relative = path.relative_to(root).as_posix()
    if not isinstance(data, list):
        return [f"{relative}: contact-sheet index must be a list"]
    issues: list[str] = []
    locations: set[tuple[Path, int]] = set()
    previous_timestamp = None
    for number, row in enumerate(data, start=1):
        if not isinstance(row, dict) or not isinstance(row.get("sheet"), str):
            issues.append(f"{relative}: sample {number} has no persistent sheet reference")
            continue
        sheet = (path.parent / row["sheet"]).resolve()
        if not sheet.is_relative_to(root):
            issues.append(f"{relative}: sample {number} sheet escapes the library root")
        elif not sheet.is_file():
            issues.append(f"{relative}: sample {number} sheet does not exist: {row['sheet']}")
        for field in ("tile_number", "row", "column"):
            value = row.get(field)
            if type(value) is not int or value < 1:
                issues.append(f"{relative}: sample {number} {field} must be a positive integer")
        tile = row.get("tile_number")
        if type(tile) is int and tile > 0:
            location = (sheet, tile)
            if location in locations:
                issues.append(f"{relative}: sample {number} duplicates a sheet/tile location")
            locations.add(location)
        timestamp = row.get("timestamp_seconds")
        if type(timestamp) not in (int, float) or not math.isfinite(timestamp) or timestamp < 0:
            issues.append(f"{relative}: sample {number} timestamp_seconds must be finite and non-negative")
        else:
            if previous_timestamp is not None and timestamp <= previous_timestamp:
                issues.append(f"{relative}: sample {number} timestamps must be strictly increasing")
            previous_timestamp = timestamp
    return issues


def validate(root: Path) -> list[str]:
    root = root.resolve()
    issues: list[str] = []
    skill_names: dict[str, Path] = {}

    for path in files_to_check(root):
        relative = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as error:
            issues.append(f"{relative}: cannot read as UTF-8 ({error})")
            continue

        if ABSOLUTE_PATH.search(text):
            issues.append(f"{relative}: contains a machine-specific absolute path")
        if RETIRED_NAMING.search(text):
            issues.append(f"{relative}: contains a retired manhua naming reference")

        if path.suffix.lower() == ".json":
            try:
                data = json.loads(text, object_pairs_hook=reject_duplicate_json_keys)
                if path.name.endswith("frame-index.json"):
                    issues.extend(validate_frame_index(path, data, root))
            except json.JSONDecodeError as error:
                issues.append(f"{relative}: invalid JSON at line {error.lineno}: {error.msg}")
            except ValueError as error:
                issues.append(f"{relative}: invalid JSON ({error})")

        if path.name.lower() == "skill.md":
            if not text.startswith("---"):
                issues.append(f"{relative}: missing YAML frontmatter")
            else:
                closing = text.find("---", 3)
                frontmatter = text[3:closing] if closing >= 0 else ""
                name_match = FRONTMATTER_NAME.search(frontmatter)
                if closing < 0 or name_match is None:
                    issues.append(f"{relative}: frontmatter must include name")
                if closing < 0 or FRONTMATTER_DESCRIPTION.search(frontmatter) is None:
                    issues.append(f"{relative}: frontmatter must include description")
                if name_match is not None:
                    name = name_match.group(0).split(":", 1)[1].strip().strip("\"'")
                    if path.resolve() == (root / "SKILL.md").resolve() and name != EXPECTED_ROOT_SKILL_NAME:
                        issues.append(
                            f"{relative}: root skill name must be {EXPECTED_ROOT_SKILL_NAME!r}, got {name!r}"
                        )
                    previous = skill_names.get(name)
                    if previous is not None:
                        issues.append(
                            f"{relative}: duplicate skill name {name!r} also used by "
                            f"{previous.relative_to(root).as_posix()}"
                        )
                    else:
                        skill_names[name] = path

        if path.suffix.lower() == ".md":
            for match in MARKDOWN_LINK.finditer(text):
                target = markdown_target(match.group(1))
                if not target or target.startswith("#"):
                    continue
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                destination = (path.parent / parsed.path).resolve()
                try:
                    destination.relative_to(root)
                except ValueError:
                    issues.append(f"{relative}: link escapes the library root: {target}")
                    continue
                if not destination.exists():
                    issues.append(f"{relative}: broken local link: {target}")

    if not (root / "comic_drama_skills").is_dir():
        issues.append("comic_drama_skills: expected skill directory is missing")
    else:
        if not (root / "comic_drama_skills" / "index.md").is_file() and not (root / 'library.json').is_file():
            issues.append("comic_drama_skills/index.md: expected skill index is missing")
    for retired_directory in ("manhua-skills", "manhua_skills"):
        if (root / retired_directory).exists():
            issues.append(f"{retired_directory}: retired skill directory still exists")
    try:
        issues.extend(validate_technique_coverage(root))
        for report in sorted((root / "films").glob("*.md")):
            if report.stem != "index":
                issues.extend(validate_cue_references(report, root))
                skill = root / "comic_drama_skills" / report.stem / "SKILL.md"
                if skill.is_file():
                    issues.extend(validate_cue_references(skill, root, film_slug=report.stem))
    except (OSError, UnicodeError):
        # Ordinary file validation already reports unreadable documents.
        pass
    from manage_library import validate_catalog
    issues.extend(validate_catalog(root))
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate portable paths, links, JSON, skills, techniques, and subtitle references."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="library root (defaults to the parent directory of scripts/)",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"library root does not exist: {root}")

    issues = validate(root)
    if issues:
        for issue in issues:
            print(f"ERROR: {issue}", file=sys.stderr)
        print(f"Validation failed with {len(issues)} issue(s).", file=sys.stderr)
        return 1

    checked = len(files_to_check(root))
    print(f"Library validation passed ({checked} Markdown/JSON files checked).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
