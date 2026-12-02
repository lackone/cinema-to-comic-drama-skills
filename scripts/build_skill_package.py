#!/usr/bin/env python3
"""Build a portable Agent Skills package without local runtimes or source videos."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

from validate_library import validate


SKILL_NAME = "cinema-to-comic-drama-skills"
EXCLUDED_DIRECTORIES = {".venv", ".git", "__pycache__", "tests", "dist", "build", ".pytest_cache"}
EXCLUDED_SUFFIXES = {".pyc", ".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".rm", ".rmvb"}
DISTRIBUTED_ROOT_ENTRIES = {
    "index.md", "SKILL.md", "library.json", "pyproject.toml", "uv.lock", "LICENSE", "LICENSE.md", "NOTICE",
    "scripts", "references", "films", "comic_drama_skills",
}


def is_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        # Windows junctions can redirect outside the selected source or output.
        return bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400)
    except FileNotFoundError:
        return False


def should_skip(path: Path, source_root: Path) -> bool:
    relative = path.relative_to(source_root)
    if relative.parts[0] not in DISTRIBUTED_ROOT_ENTRIES or is_link(path):
        return True
    if any(part in EXCLUDED_DIRECTORIES for part in relative.parts):
        return True
    if any(part.lower() == ".env" or part.lower().startswith(".env.") for part in relative.parts):
        return True
    return path.is_file() and path.suffix.lower() in EXCLUDED_SUFFIXES


def copy_tree(source_root: Path, destination: Path) -> int:
    copied = 0
    for current, directories, files in os.walk(source_root, followlinks=False):
        current_path = Path(current)
        directories[:] = [name for name in directories if not should_skip(current_path / name, source_root)]
        for name in directories:
            (destination / (current_path / name).relative_to(source_root)).mkdir(parents=True, exist_ok=True)
        for name in files:
            path = current_path / name
            if should_skip(path, source_root):
                continue
            target = destination / path.relative_to(source_root)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            copied += 1
    return copied


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="cinema-to-comic-drama-skills library root",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="parent directory for the generated skill folder",
    )
    parser.add_argument("--force", action="store_true", help="replace an existing generated folder")
    parser.add_argument("--zip", action="store_true", help="also generate a ZIP containing the skill folder")
    args = parser.parse_args()

    root = args.root.expanduser().resolve()
    if not (root / "SKILL.md").is_file():
        parser.error(f"library root has no SKILL.md: {root}")
    output = args.output.expanduser().resolve()
    destination = output / SKILL_NAME
    archive = output / f"{SKILL_NAME}.zip"
    if is_link(destination) or (args.zip and is_link(archive)):
        parser.error("output cannot replace a symbolic link or Windows junction")
    if destination.is_relative_to(root) or root.is_relative_to(destination):
        parser.error("source and generated skill folders must not contain one another")
    if destination.exists() and not destination.is_dir():
        parser.error(f"output is not a directory: {destination}")
    if args.zip and archive.exists() and not archive.is_file():
        parser.error(f"archive output is not a file: {archive}")
    if args.zip and archive.exists() and not args.force:
        parser.error(f"archive already exists: {archive}; use --force to replace it")
    issues = validate(root)
    if issues:
        parser.error("source library validation failed:\n" + "\n".join(issues))
    if destination.exists():
        if not args.force:
            parser.error(f"output already exists: {destination}; use --force to replace it")
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    copied = copy_tree(root, destination)
    issues = validate(destination)
    if issues:
        parser.error("generated library validation failed:\n" + "\n".join(issues))
    print(f"Built {destination} ({copied} files; local runtimes and source videos excluded).")
    print(f"Skill folder name: {SKILL_NAME}")
    if args.zip:
        shutil.make_archive(str(archive.with_suffix("")), "zip", root_dir=output, base_dir=SKILL_NAME)
        print(f"Archive: {archive}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
