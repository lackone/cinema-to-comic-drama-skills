#!/usr/bin/env python3
"""Build library navigation, trace references, and scaffold draft films."""

from __future__ import annotations

import argparse
import hashlib
import json
import posixpath
import re
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit


CATALOG = "library.json"
EXCLUDED = {".git", ".venv", "__pycache__", "tests", "dist", "build"}
LINK = re.compile(r"!?\[(?:\\.|[^\]\\])*\]\(([^)]+)\)")
MANAGED = re.compile(
    r"\n*<!-- library-(?:nav|children|evidence):start -->.*?"
    r"<!-- library-(?:nav|children|evidence):end -->\n*", re.S
)
STATUS_LABEL = {"current": "现行", "partial": "部分核验", "draft": "待研究", "archive": "历史记录"}


def read_catalog(root: Path) -> dict:
    value = json.loads((root / CATALOG).read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict) or value.get("schema_version") != 1:
        raise ValueError("library.json: expected schema_version 1")
    if not isinstance(value.get("documents"), list) or not isinstance(value.get("films"), list):
        raise ValueError("library.json: documents and films must be lists")
    return value


def safe_path(root: Path, relative: str) -> Path:
    p = PurePosixPath(relative)
    if not relative or p.is_absolute() or ".." in p.parts or "\\" in relative or ":" in relative:
        raise ValueError(f"unsafe library path: {relative!r}")
    result = (root / relative).resolve()
    if not result.is_relative_to(root.resolve()):
        raise ValueError(f"path escapes library: {relative!r}")
    return result


def portable_files(root: Path, suffix: str | None = None) -> list[Path]:
    return sorted(p for p in root.rglob("*") if p.is_file()
                  and not any(part in EXCLUDED for part in p.relative_to(root).parts)
                  and (suffix is None or p.suffix.lower() == suffix))


def cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def md_link(source: str, target: str, label: str) -> str:
    relative = posixpath.relpath(target, posixpath.dirname(source) or ".")
    label = cell(label).replace("[", "\\[").replace("]", "\\]")
    return f"[{label}]({quote(relative, safe='/-._~')})"


def unmanaged(text: str) -> str:
    return MANAGED.sub("\n\n", text).strip() + "\n"


def local_links(path: Path) -> list[dict]:
    """Return local links outside fenced code with source line numbers."""
    result = []
    in_code = False
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if re.match(r"^\s*(```|~~~)", line):
            in_code = not in_code
        if in_code:
            continue
        for match in LINK.finditer(line):
            raw = match.group(1).strip()
            raw = raw[1:raw.index(">")] if raw.startswith("<") and ">" in raw else raw.split(maxsplit=1)[0] if raw else ""
            parsed = urlsplit(raw)
            if parsed.scheme or parsed.netloc or not raw:
                continue
            target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path.resolve()
            result.append({"line": number, "target": target, "fragment": unquote(parsed.fragment)})
    return result


def heading_anchors(text: str) -> set[str]:
    anchors, counts = set(), {}
    for line in text.splitlines():
        if not re.match(r"^#{1,6}\s+", line):
            continue
        title = re.sub(r"^#{1,6}\s+", "", line).strip().lower()
        slug = re.sub(r"\s", "-", re.sub(r"[^\w\-\s]", "", title))
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        anchors.add(slug if count == 0 else f"{slug}-{count}")
    return anchors


def film_cards(root: Path, film: dict) -> list[str]:
    from validate_library import technique_definitions
    path = root / film["report"]
    return technique_definitions(path.read_text(encoding="utf-8-sig")) if path.is_file() else []


def find_techniques(root: Path, query: str = "") -> list[dict]:
    """Search actual report cards and their registered index tags without a second catalog."""
    from validate_library import technique_cards, technique_references
    catalog = read_catalog(root)
    registry = next((r["path"] for r in catalog["documents"] if r["id"] == "techniques"), None)
    rows = {}
    if registry and safe_path(root, registry).is_file():
        for line in safe_path(root, registry).read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("|"):
                for identifier in technique_references(line.split("|", 2)[1]):
                    rows.setdefault(identifier, []).append(line)
    matches, seen = [], set()
    for film in catalog["films"]:
        report = safe_path(root, film["report"])
        if not report.is_file():
            continue
        for card in technique_cards(report.read_text(encoding="utf-8-sig")):
            if card["id"] in seen:
                raise ValueError(f"ambiguous technique definition: {card['id']}; repair duplicate cards first")
            seen.add(card["id"])
            searchable = "\n".join([film["slug"], film["title"], card["text"], *rows.get(card["id"], [])])
            if query.casefold() in searchable.casefold():
                matches.append({**card, "film": film["slug"], "film_title": film["title"],
                                "research_status": film["status"], "path": film["report"],
                                "skill": film["skill"], "evidence": film["evidence"]})
    return matches


def trace_technique(root: Path, target: str) -> dict:
    """Return a card's authority, exact lines, content fingerprint, and affected references."""
    from validate_library import technique_references
    card = next((row for row in find_techniques(root) if row["id"] == target.upper()), None)
    if card is None:
        raise ValueError(f"technique not defined in a film report: {target}; use find --techniques first")
    references = []
    for path in portable_files(root, ".md"):
        relative = path.relative_to(root).as_posix()
        fence = None
        for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            marker = re.match(r"^\s*(`{3,}|~{3,})", line)
            if marker:
                value = marker.group(1)
                if fence is None:
                    fence = value
                elif value[0] == fence[0] and len(value) >= len(fence):
                    fence = None
                continue
            if fence is not None or (relative == card["path"] and card["line"] <= number <= card["end_line"]):
                continue
            if card["id"] in technique_references(line):
                references.append({"path": relative, "line": number, "text": line.strip()[:240]})
    report = safe_path(root, card["path"])
    return {"requested": target, "kind": "technique-card", **card,
            "report_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
            "definition_sha256": hashlib.sha256(card["text"].encode("utf-8")).hexdigest(),
            "references": references,
            "note": "References are textual dependencies, not proof of film facts or project validation."}


def children_block(root: Path, catalog: dict, record: dict) -> str:
    source = record["path"]
    children = [r for r in catalog["documents"] if r.get("parent") == record["id"]]
    lines = []
    if record["id"] in {"films", "skills"}:
        lines += ["## 影片与技能", "", "| 影片 / 年份 / 类型 | 优先研究/调用方向 | 状态与技法 | 报告 / 技能 / 证据 |", "| --- | --- | --- | --- |"]
        for film in catalog["films"]:
            cards = film_cards(root, film)
            names = "、".join(cards) if cards else "尚未提炼技法"
            links = " · ".join(md_link(source, film[key], label) for key, label in
                               (("report", "分析"), ("skill", "技能"), ("evidence", "证据目录")))
            lines.append(f"| {cell(film['title'])} / {film['year']} / {cell(film['genre'])} | {cell(film.get('focus', '待研究'))} | "
                         f"{STATUS_LABEL[film['status']]}；{len(cards)}项；{names} | {links} |")
        children = [r for r in children if not r.get("film")]
    groups = [("下级目录与文档", children)]
    if record['id'] == 'methods':
        categories = [
            ('技法选用', {'technique'}), ('研究与分析', {'method'}),
            ('制作流程', {'production'}), ('模板', {'template'}),
            ('示例', {'example'}), ('维护与补证', {'maintenance'}), ('历史归档', {'archive'}),
        ]
        groups = [(title, [r for r in children if r['kind'] in kinds]) for title, kinds in categories]
        known = set().union(*(kinds for _, kinds in categories))
        groups.append(('其他资料', [r for r in children if r['kind'] not in known]))
    for title, members in groups:
        if not members:
            continue
        lines += ["", "## " + title, "", "| 稳定ID | 文档 / 入口 | 用途 | 状态 |", "| --- | --- | --- | --- |"]
        for child in members:
            lines.append(f"| `{child['id']}` | {md_link(source, child['path'], child['title'])} | "
                         f"{cell(child['summary'])} | {STATUS_LABEL[child['status']]} |")
    return ("<!-- library-children:start -->\n" + "\n".join(lines).strip()
            + "\n<!-- library-children:end -->\n") if lines else ""


def evidence_block(root: Path, record: dict) -> str:
    source = record["path"]
    folder = (root / source).parent
    groups: dict[str, list[Path]] = {}
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.resolve() == (root / source).resolve():
            continue
        relative = path.relative_to(folder)
        group = ("关键场次" if relative.parts[0] == "detailed-shots" else
                 "全片接触表" if path.suffix.lower() in {".jpg", ".png"} else
                 "字幕与定位" if "subtitle" in path.name or path.suffix.lower() == ".srt" else
                 "片源元数据与分析索引")
        groups.setdefault(group, []).append(path)
    lines = ["## 证据文件清单", "", "下表由实际文件生成；文件存在不等于完成连续观看、同步或声音核验。"]
    if not groups:
        lines += ["", "当前尚未归档证据文件。"]
    for group, paths in groups.items():
        lines += ["", f"### {group}", "", "| 文件 | 类型 |", "| --- | --- |"]
        for path in paths:
            label = path.relative_to(folder).as_posix()
            lines.append(f"| {md_link(source, path.relative_to(root).as_posix(), label)} | {path.suffix.lstrip('.')} |")
    return "<!-- library-evidence:start -->\n" + "\n".join(lines) + "\n<!-- library-evidence:end -->\n"


def rendered_documents(root: Path, catalog: dict) -> dict[str, str]:
    by_id = {r["id"]: r for r in catalog["documents"]}
    rendered = {}
    for record in catalog["documents"]:
        if not record["path"].endswith(".md"):
            continue
        path = safe_path(root, record["path"])
        if not path.is_file():
            raise ValueError(f"{record['path']}: missing source document; restore it before rebuilding navigation")
        text = unmanaged(path.read_text(encoding="utf-8-sig"))
        parent = by_id.get(record.get("parent"))
        nav = f"文档ID：`{record['id']}` · 状态：{STATUS_LABEL[record['status']]}"
        if record["id"] != "library-index":
            nav += " · " + md_link(record["path"], "index.md", "总索引")
        if parent:
            nav += " · " + md_link(record["path"], parent["path"], "上级目录")
        if record.get("film"):
            film = next(f for f in catalog["films"] if f["slug"] == record["film"])
            nav += " · " + " / ".join(md_link(record["path"], film[key], label) for key, label in
                                      (("report", "分析"), ("skill", "技能"), ("evidence", "证据")))
        block = "\n\n<!-- library-nav:start -->\n" + nav + "\n<!-- library-nav:end -->\n\n"
        heading = re.search(r"(?m)^# .*$", text)
        text = (text[:heading.end()] + block + text[heading.end():].lstrip("\n")) if heading else block.lstrip() + text
        text = text.rstrip() + "\n"
        if record["kind"] in {"index", "evidence-hub"}:
            child = children_block(root, catalog, record)
            if child:
                text += "\n" + child
        if record["kind"] == "evidence-hub":
            text += "\n" + evidence_block(root, record)
        rendered[record["path"]] = text
    return rendered


def validate_catalog(root: Path, check_generated: bool = True) -> list[str]:
    if not (root / CATALOG).exists():
        return []  # Small standalone evidence/test folders remain supported.
    issues = []
    try:
        catalog = read_catalog(root)
        by_id, by_path = {}, {}
        for record in catalog["documents"]:
            fields = ("id", "path", "title", "kind", "parent", "status", "summary")
            if not isinstance(record, dict) or any(k not in record for k in fields):
                raise ValueError("library.json: document requires id/path/title/kind/parent/status/summary")
            if not re.fullmatch(r"[a-z0-9][a-z0-9:._-]*", record["id"]):
                issues.append(f"library.json: invalid document id: {record['id']}")
            if record["id"] in by_id or record["path"].casefold() in by_path:
                issues.append(f"library.json: duplicate document id or path: {record['id']}")
            by_id[record["id"]] = record
            by_path[record["path"].casefold()] = record
            if record["status"] not in STATUS_LABEL:
                raise ValueError(f"library.json: unsupported status: {record['status']}")
            if not safe_path(root, record["path"]).is_file():
                issues.append(f"{record['path']}: registered file missing; restore or update library.json")
        if by_id.get("library-index", {}).get("path") != "index.md":
            issues.append("library.json: library-index must identify index.md")
        for record in catalog["documents"]:
            seen, cursor = set(), record
            while cursor.get("parent") is not None:
                if cursor["id"] in seen:
                    issues.append(f"library.json: parent cycle at {record['id']}")
                    break
                seen.add(cursor["id"])
                if cursor["parent"] not in by_id:
                    issues.append(f"library.json: unknown parent for {record['id']}: {cursor['parent']}")
                    break
                cursor = by_id[cursor["parent"]]
                if cursor["kind"] not in {"index", "evidence-hub"}:
                    issues.append(f"library.json: parent of {record['id']} must be an index or evidence hub")
                    break
            else:
                if cursor["id"] != "library-index":
                    issues.append(f"library.json: {record['id']} does not descend from library-index")
        for path in portable_files(root, ".md"):
            if path.relative_to(root).as_posix().casefold() not in by_path:
                issues.append(f"{path.relative_to(root).as_posix()}: document not registered in library.json")
        slugs, prefixes = set(), set()
        for film in catalog["films"]:
            fields = ("slug", "title", "year", "genre", "prefix", "status", "report", "skill", "evidence")
            if not isinstance(film, dict) or any(k not in film for k in fields):
                raise ValueError("library.json: incomplete film registration")
            if film["slug"] in slugs or film["prefix"] in prefixes:
                issues.append(f"library.json: duplicate film slug/prefix: {film['slug']}")
            slugs.add(film["slug"])
            prefixes.add(film["prefix"])
            if film["status"] not in {"draft", "partial", "current"}:
                raise ValueError(f"library.json: invalid film status: {film['status']}")
            for key in ("report", "skill", "evidence"):
                if film[key].casefold() not in by_path or not safe_path(root, film[key]).is_file():
                    issues.append(f"library.json: {film['slug']} missing registered {key}")
            if film["status"] != "draft":
                cards = film_cards(root, film)
                if not cards:
                    issues.append(f"{film['report']}: non-draft film has no technique definitions")
                if any(not card.startswith(film['prefix'] + '-') for card in cards):
                    issues.append(f"{film['report']}: technique prefix does not match film registration")
                if not (root / film["evidence"]).with_name("source-metadata.json").is_file():
                    issues.append(f"{film['evidence']}: non-draft film has no source-metadata.json")
        for path in (root / "films").glob("*.md"):
            if path.stem != "index" and path.stem not in slugs:
                issues.append(f"{path.relative_to(root).as_posix()}: film missing from library.json films")
        for record in catalog["documents"]:
            if record.get("film") and record["film"] not in slugs:
                issues.append(f"library.json: unknown film for {record['id']}")
        for move in catalog.get("migrations", []):
            safe_path(root, move["from"])
            if move["to"].casefold() not in by_path:
                issues.append(f"library.json: migration target not registered: {move['to']}")
        aliases = catalog.get('id_aliases', {})
        if not isinstance(aliases, dict):
            raise ValueError('library.json: id_aliases must be a map')
        for old_id, current_id in aliases.items():
            if old_id in by_id or current_id not in by_id:
                issues.append(f'library.json: invalid merged ID alias: {old_id} -> {current_id}')
        if issues:
            return issues
        graph = {}
        for path in portable_files(root, ".md"):
            source = path.relative_to(root).as_posix()
            graph[source] = set()
            for item in local_links(path):
                destination = item["target"]
                if not destination.is_relative_to(root):
                    issues.append(f"{source}:{item['line']}: local link escapes library")
                    continue
                relative = destination.relative_to(root).as_posix()
                if not destination.is_file():
                    issues.append(f"{source}:{item['line']}: broken link: {relative}; use trace to find callers")
                    continue
                graph[source].add(relative)
                if item["fragment"] and destination.suffix.lower() == ".md":
                    if item["fragment"] not in heading_anchors(destination.read_text(encoding="utf-8-sig")):
                        issues.append(f"{source}:{item['line']}: heading anchor missing: {relative}#{item['fragment']}")
        reached, pending = set(), ["index.md"]
        while pending:
            current = pending.pop()
            if current in reached:
                continue
            reached.add(current)
            pending.extend(graph.get(current, set()) - reached)
        for path in portable_files(root, ".md"):
            relative = path.relative_to(root).as_posix()
            if relative not in reached:
                issues.append(f"{relative}: unreachable from index.md; rebuild parent indexes")
        for path in (root / "films/assets").rglob("*"):
            if path.is_file() and path.relative_to(root).as_posix() not in reached:
                issues.append(f"{path.relative_to(root).as_posix()}: evidence not reachable from index.md")
        if check_generated:
            for relative, expected in rendered_documents(root, catalog).items():
                if (root / relative).read_text(encoding="utf-8-sig") != expected:
                    issues.append(f"{relative}: generated navigation stale; run python scripts/manage_library.py build")
    except (OSError, ValueError, KeyError, TypeError, StopIteration) as error:
        issues.append(f"catalog validation failed: {error}")
    return issues


def build(root: Path) -> int:
    catalog = read_catalog(root)
    records = catalog['documents']
    if len({r['id'] for r in records}) != len(records) or len({r['path'].casefold() for r in records}) != len(records):
        raise ValueError("duplicate catalog IDs/paths; fix library.json before rebuilding")
    outputs = rendered_documents(root, catalog)
    changed = 0
    for relative, text in outputs.items():
        path = safe_path(root, relative)
        if not path.is_file() or path.read_text(encoding="utf-8-sig") != text:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            changed += 1
    return changed


def trace(root: Path, target: str) -> dict:
    catalog = read_catalog(root)
    original = target
    for move in catalog.get("migrations", []):
        if target == move["from"]:
            target = move["to"]
            break
    target = catalog.get('id_aliases', {}).get(target, target)
    record = next((r for r in catalog["documents"] if target in (r["id"], r["path"])), None)
    if record is None:
        from validate_library import TECHNIQUE_ID
        if TECHNIQUE_ID.fullmatch(target.upper()):
            return trace_technique(root, original)
        raise ValueError(f"document not found: {original}; use find first")
    by_id = {r["id"]: r for r in catalog["documents"]}
    parents, seen, cursor = [], set(), record
    while cursor.get("parent") and cursor["id"] not in seen:
        seen.add(cursor["id"])
        cursor = by_id[cursor["parent"]]
        parents.append({"id": cursor["id"], "path": cursor["path"]})
    incoming, outgoing = [], []
    destination = (root / record["path"]).resolve()
    for path in portable_files(root, ".md"):
        for item in local_links(path):
            if item["target"] == destination:
                incoming.append({"path": path.relative_to(root).as_posix(), "line": item["line"]})
            if path.resolve() == destination:
                linked = item["target"]
                outgoing.append({"path": linked.relative_to(root).as_posix() if linked.is_relative_to(root) else str(linked),
                                 "line": item["line"], "exists": linked.is_file()})
    return {"requested": original, **record, "exists": destination.is_file(),
            "sha256": hashlib.sha256(destination.read_bytes()).hexdigest() if destination.is_file() else None,
            "parents": parents, "incoming": incoming, "outgoing": outgoing}


def rebase_links(text: str, source: str, destination: str) -> str:
    def replace(match):
        raw = match.group(1)
        parsed = urlsplit(raw)
        if parsed.scheme or parsed.netloc or not parsed.path:
            return match.group()
        target = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(parsed.path)))
        relative = posixpath.relpath(target, posixpath.dirname(destination) or ".")
        new_target = quote(relative, safe="/-._~") + ("#" + parsed.fragment if parsed.fragment else "")
        return match.group().replace(raw, new_target)
    return LINK.sub(replace, text)


def add_film(root: Path, slug: str, title: str, year: int, prefix: str, genre: str) -> dict:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("slug must contain lowercase letters, digits, and separated hyphens")
    if not re.fullmatch(r"[A-Z][A-Z0-9]{1,9}", prefix):
        raise ValueError("prefix must contain 2–10 uppercase letters/digits, starting with a letter")
    if not title.strip() or "\n" in title or not 1888 <= year <= 9999:
        raise ValueError("provide a non-empty single-line title and a valid catalog year")
    catalog = read_catalog(root)
    existing_issues = validate_catalog(root)
    if existing_issues:
        raise ValueError("repair existing catalog before adding a film: " + existing_issues[0])
    if any(f["slug"].casefold() == slug.casefold() or f["prefix"].casefold() == prefix.casefold()
           for f in catalog["films"]):
        raise ValueError("film slug or technique prefix already registered")
    film = {"slug": slug, "title": title, "year": year, "genre": genre, "prefix": prefix,
            "status": "draft", "focus": "待证据分析后填写", "report": f"films/{slug}.md",
            "skill": f"comic_drama_skills/{slug}/SKILL.md", "evidence": f"films/assets/{slug}/index.md"}
    for key in ("report", "skill", "evidence"):
        if safe_path(root, film[key]).exists():
            raise ValueError(f"refusing to overwrite existing file: {film[key]}")
    records = [
        {"id": f"film:{slug}", "path": film["report"], "title": title + "分析", "kind": "analysis",
         "parent": "films", "status": "draft", "summary": "待研究；不得视为已完成电影分析", "film": slug},
        {"id": f"skill:{slug}", "path": film["skill"], "title": title + "漫剧技能", "kind": "skill",
         "parent": "skills" if any(r['id'] == 'skills' for r in catalog['documents']) else "films",
         "status": "draft", "summary": "待证据支持后提炼；当前不可当作已验证技法", "film": slug},
        {"id": f"evidence:{slug}", "path": film["evidence"], "title": title + "证据目录", "kind": "evidence-hub",
         "parent": "evidence" if any(r['id'] == 'evidence' for r in catalog['documents']) else "films",
         "status": "draft", "summary": "归档实际得到的片源属性、字幕、静帧和回看记录", "film": slug},
    ]
    if any(r["id"] in {d["id"] for d in catalog["documents"]} for r in records):
        raise ValueError("document id already registered")
    paths = {r['id']: r['path'] for r in catalog['documents']}
    report_template = paths.get('template:analysis', 'templates/film-analysis-template.md')
    skill_template = paths.get('template:skill', 'templates/film-skill-template.md')
    report = unmanaged((root / report_template).read_text(encoding="utf-8-sig"))
    report = re.sub(r"(?m)^# .*", lambda _: f"# {year}｜{title}（待研究）", report, count=1)
    report = rebase_links(report, report_template, film["report"])
    skill = unmanaged((root / skill_template).read_text(encoding="utf-8-sig"))
    for old, new in (("{{film_slug}}", slug), ("{{film_title}}", title), ("{{technique_prefix}}", prefix)):
        skill = skill.replace(old, new)
    skill = rebase_links(skill, skill_template, film["skill"])
    outputs = {film["report"]: report, film["skill"]: skill,
               film["evidence"]: f"# {title}证据目录\n\n当前为建档阶段；仅登记实际获得的素材。\n"}
    # All reads and overwrite checks precede the first write. No evidence is fabricated.
    for relative, text in outputs.items():
        path = safe_path(root, relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    catalog["films"].append(film)
    catalog["documents"].extend(records)
    (root / CATALOG).write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build(root)
    return film


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build", help="rebuild managed navigation blocks only")
    commands.add_parser("check", help="check catalog, reachability, anchors, and generated blocks")
    find = commands.add_parser("find", help="search document metadata and Markdown content")
    find.add_argument("query", nargs="?", default="")
    find.add_argument("--techniques", action="store_true", help="search actual cards; omit query to list all")
    tracing = commands.add_parser("trace", help="trace a document ID/path or a technique ID")
    tracing.add_argument("target")
    adding = commands.add_parser("add-film", help="create an explicitly draft case, skill, and evidence hub")
    for name in ("slug", "title", "prefix"):
        adding.add_argument("--" + name, required=True)
    adding.add_argument("--year", type=int, required=True)
    adding.add_argument("--genre", default="待研究")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        if args.command == "build":
            print(f"Rebuilt navigation in {build(root)} document(s).")
        elif args.command == "check":
            issues = validate_catalog(root)
            if issues:
                for issue in issues:
                    print("ERROR: " + issue, file=sys.stderr)
                return 1
            print("Catalog, hierarchy, reachability, anchors, and generated navigation passed.")
        elif args.command == "trace":
            print(json.dumps(trace(root, args.target), ensure_ascii=False, indent=2))
        elif args.command == "find":
            if args.techniques:
                fields = ("id", "title", "film", "film_title", "research_status", "path", "line", "end_line")
                print(json.dumps([{key: row[key] for key in fields} for row in find_techniques(root, args.query)],
                                 ensure_ascii=False, indent=2))
                return 0
            if not args.query.strip():
                raise ValueError("provide a document query, or use find --techniques to list cards")
            query = args.query.casefold()
            matches = []
            for record in read_catalog(root)["documents"]:
                body = (root / record["path"]).read_text(encoding="utf-8-sig") if record["path"].endswith(".md") and (root / record["path"]).is_file() else ""
                if query in (json.dumps(record, ensure_ascii=False) + body).casefold():
                    matches.append({k: record[k] for k in ("id", "path", "title", "status", "summary")})
            print(json.dumps(matches, ensure_ascii=False, indent=2))
        else:
            film = add_film(root, args.slug, args.title, args.year, args.prefix, args.genre)
            print(json.dumps({"created": film, "note": "draft only; research and evidence are not completed"}, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
