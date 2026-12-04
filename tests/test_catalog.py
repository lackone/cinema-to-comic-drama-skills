"""Catalog behavior on isolated, synthetic libraries; never add test films to the source."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import manage_library as library


def save(root: Path, catalog: dict) -> None:
    (root / "library.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fixture(root: Path) -> dict:
    rows = [
        ("library-index", "index.md", "index", None),
        ("catalog", "library.json", "catalog", "library-index"),
        ("films", "films/index.md", "index", "library-index"),
        ("skills", "comic_drama_skills/index.md", "index", "library-index"),
        ("evidence", "films/assets/index.md", "index", "films"),
        ("templates", "templates/index.md", "index", "library-index"),
        ("template:analysis", "templates/film-analysis-template.md", "template", "templates"),
        ("template:skill", "templates/film-skill-template.md", "template", "templates"),
    ]
    catalog = {"schema_version": 1, "films": [], "migrations": [], "documents": []}
    for identifier, relative, kind, parent in rows:
        catalog["documents"].append(dict(id=identifier, path=relative, title=identifier,
                                        kind=kind, parent=parent, status="current", summary="Fixture"))
        if relative.endswith(".md"):
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"# {identifier}\n\nHuman-authored content remains.\n", encoding="utf-8")
    (root / "templates/film-analysis-template.md").write_text(
        "# YYYY Film\n\n[Template](film-skill-template.md)\n\n## 技法卡\n\nNot yet researched.\n", encoding="utf-8")
    (root / "templates/film-skill-template.md").write_text(
        "---\nname: '{{film_slug}}'\ndescription: Draft {{film_title}}\n---\n\n"
        "# {{film_title}}\n\n[Template](film-analysis-template.md)\n\n{{technique_prefix}} pending.\n", encoding="utf-8")
    save(root, catalog)
    library.build(root)
    return catalog


def compact_fixture(root: Path) -> dict:
    catalog = fixture(root)
    merged = {'skills': 'films', 'evidence': 'films', 'templates': 'methods'}
    removed = [r for r in catalog['documents'] if r['id'] in merged]
    for row in removed:
        (root / row['path']).unlink()
    catalog['documents'] = [r for r in catalog['documents'] if r['id'] not in merged]
    for row in catalog['documents']:
        if row['id'].startswith('template:'):
            old = row['path']
            row['path'] = 'references/' + old
            target = root / row['path']
            target.parent.mkdir(parents=True, exist_ok=True)
            (root / old).rename(target)
            row['parent'] = 'methods'
    path = root / 'references/index.md'
    path.write_text('# Shared references\n', encoding='utf-8')
    catalog['documents'].append(dict(id='methods', path='references/index.md', title='References',
                                    kind='index', parent='library-index', status='current', summary='Grouped references'))
    catalog['id_aliases'] = merged
    catalog['migrations'] = [{'from': r['path'], 'to': 'films/index.md' if r['id'] != 'templates' else 'references/index.md',
                              'reason': 'Merged navigation'} for r in removed]
    save(root, catalog)
    library.build(root)
    return catalog


def technique_fixture(root: Path) -> dict:
    compact_fixture(root)
    film = library.add_film(root, 'sample-2026', 'Synthetic film', 2026, 'XY', 'Synthetic')
    (root / film['report']).write_text(
        '# Film\n\nUnrelated introduction.\n\n## 技法卡\n\n'
        '| ID | Rule |\n| --- | --- |\n'
        '| XY-01 Space | Establish the exit; compare XY-03. |\n\n'
        '### XY-02｜Relay\n\n- Source 00:01:20; confirm readiness before release.\n\n'
        '```markdown\n### XY-98｜Fenced example, not a definition\n```\n\n'
        '## Production\n### XY-99｜Outside the card section\n', encoding='utf-8')
    (root / film['skill']).write_text(
        '---\nname: sample-2026\ndescription: Synthetic skill\n---\n\n'
        '# Execution\n\nUse XY-01–XY-02.\n', encoding='utf-8')
    registry = root / 'references/techniques.md'
    registry.write_text('# Registry\n\n| `XY-02` `#触发门槛` | Relay |\n', encoding='utf-8')
    catalog = library.read_catalog(root)
    catalog['documents'].append(dict(id='techniques', path='references/techniques.md', title='Techniques',
                                     kind='technique', parent='methods', status='current', summary='Rules'))
    save(root, catalog)
    library.build(root)
    return film


class CatalogTests(unittest.TestCase):
    def test_card_search_locates_table_and_heading_without_inventing_referenced_cards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            film = technique_fixture(root)
            cards = library.find_techniques(root)
            self.assertEqual([row['id'] for row in cards], ['XY-01', 'XY-02'])
            self.assertEqual(cards[0]['line'], cards[0]['end_line'])
            self.assertEqual(cards[1]['title'], 'Relay')
            self.assertIn('confirm readiness', cards[1]['text'])
            lines = (root / film['report']).read_text(encoding='utf-8').splitlines()
            self.assertEqual(lines[cards[0]['line'] - 1], cards[0]['text'])
            self.assertNotIn('## Production', cards[1]['text'])

    def test_card_search_includes_registry_tags_and_original_film_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            film = technique_fixture(root)
            self.assertEqual([c['id'] for c in library.find_techniques(root, '触发门槛')], ['XY-02'])
            self.assertEqual(len(library.find_techniques(root, film['slug'])), 2)
            self.assertEqual(library.find_techniques(root, 'Space')[0]['research_status'], 'draft')

    def test_card_trace_finds_range_references_and_preserves_exact_card_location(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            film = technique_fixture(root)
            with (root / film['skill']).open('a', encoding='utf-8') as stream:
                stream.write('\n采用XY-02。\n补证任务EV-XY-02。\n')
            traced = library.trace(root, 'xy-02')
            self.assertEqual(traced['id'], 'XY-02')
            self.assertEqual(traced['path'], film['report'])
            self.assertEqual(traced['kind'], 'technique-card')
            self.assertTrue(any(r['path'] == film['skill'] and 'XY-01–XY-02' in r['text']
                                for r in traced['references']))
            self.assertTrue(any(r['text'] == '采用XY-02。' for r in traced['references']))
            self.assertFalse(any('EV-XY-02' in r['text'] for r in traced['references']))
            self.assertFalse(any(r['path'] == film['report'] and traced['line'] <= r['line'] <= traced['end_line']
                                 for r in traced['references']))

    def test_card_fingerprint_separates_card_revision_from_unrelated_report_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            film = technique_fixture(root)
            before = library.trace(root, 'XY-02')
            report = root / film['report']
            report.write_text(report.read_text(encoding='utf-8').replace('Unrelated introduction.', 'Revised introduction.'),
                              encoding='utf-8')
            after = library.trace(root, 'XY-02')
            self.assertNotEqual(before['report_sha256'], after['report_sha256'])
            self.assertEqual(before['definition_sha256'], after['definition_sha256'])
            report.write_text(report.read_text(encoding='utf-8').replace('confirm readiness', 'check the signal'),
                              encoding='utf-8')
            self.assertNotEqual(after['definition_sha256'], library.trace(root, 'XY-02')['definition_sha256'])

    def test_trace_does_not_promote_undefined_references_or_fenced_examples_to_cards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            technique_fixture(root)
            for identifier in ('XY-03', 'XY-98', 'XY-99'):
                with self.subTest(identifier=identifier), self.assertRaisesRegex(ValueError, 'not defined'):
                    library.trace(root, identifier)

    def test_duplicate_card_ids_fail_instead_of_tracing_an_arbitrary_definition(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            film = technique_fixture(root)
            report = root / film['report']
            report.write_text(report.read_text(encoding='utf-8').replace('## Production', '### XY-02｜Duplicate\n\n## Production'),
                              encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'ambiguous technique'):
                library.trace(root, 'XY-02')

    def test_compact_catalog_adds_film_without_recreating_merged_indexes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            compact_fixture(root)
            film = library.add_film(root, 'compact-2026', 'Compact', 2026, 'XY', 'Synthetic')
            self.assertEqual(library.validate_catalog(root), [])
            rows = [r for r in library.read_catalog(root)['documents'] if r.get('film') == film['slug']]
            self.assertTrue(all(r['parent'] == 'films' for r in rows))
            self.assertIn('../../references/templates/film-analysis-template.md', (root / film['skill']).read_text(encoding='utf-8'))
            self.assertFalse((root / 'comic_drama_skills/index.md').exists())
            self.assertFalse((root / 'films/assets/index.md').exists())
            self.assertFalse((root / 'templates/index.md').exists())

    def test_merged_index_id_and_path_both_trace_to_current_parent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            compact_fixture(root)
            self.assertEqual(library.trace(root, 'templates')['id'], 'methods')
            self.assertEqual(library.trace(root, 'templates/index.md')['id'], 'methods')
            self.assertEqual(library.trace(root, 'skills')['id'], 'films')

    def test_alias_to_missing_document_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            catalog = compact_fixture(root)
            catalog['id_aliases']['missing-old-id'] = 'unknown-current-id'
            save(root, catalog)
            self.assertTrue(any('invalid merged ID alias' in issue for issue in library.validate_catalog(root)))

    def test_technique_validation_uses_registered_paths_in_compact_layout(self):
        import validate_library
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            compact_fixture(root)
            film = library.add_film(root, 'compact-2026', 'Compact', 2026, 'XY', 'Synthetic')
            (root / film['report']).write_text('# Film\n\n## 技法卡\n\n### XY-01｜Rule\n', encoding='utf-8')
            phase_map = "\n".join(
                f"| `P{number}` | Stage {number} | 功能参考 |"
                for number in range(1, 8)
            )
            (root / film['skill']).write_text(
                '---\nname: compact-2026\ndescription: Synthetic skill\n---\n\n'
                '# Skill\n\nXY-01\n\n## 按制作阶段调用本片技法\n\n'
                '| 阶段码 | 制作环节 | 阶段覆盖状态 |\n| --- | --- | --- |\n'
                + phase_map + '\n',
                encoding='utf-8',
            )
            (root / film['evidence']).with_name('source-metadata.json').write_text('{}\n', encoding='utf-8')
            (root / film['evidence']).with_name('source.srt').write_text(
                '1\n00:00:01,000 --> 00:00:02,000\nEvidence\n', encoding='utf-8')
            with (root / film['report']).open('a', encoding='utf-8') as stream:
                stream.write('\n[Source](assets/compact-2026/source.srt)\n')
            techniques = root / 'references/techniques.md'
            techniques.write_text(
                '# Techniques\n\n| XY-01 `#story` `#space` | [Film](../films/compact-2026.md) |\n',
                encoding='utf-8',
            )
            catalog = library.read_catalog(root)
            catalog['films'][0]['status'] = 'partial'
            catalog['documents'].append(dict(id='techniques', path='references/techniques.md', title='Techniques',
                                            kind='technique', parent='methods', status='current', summary='Rules'))
            save(root, catalog)
            library.build(root)
            self.assertEqual(validate_library.validate(root), [])

    def test_navigation_is_idempotent_and_keeps_authored_content(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            self.assertEqual(library.validate_catalog(root), [])
            self.assertEqual(library.build(root), 0)
            self.assertIn("Human-authored content remains.", (root / "index.md").read_text(encoding="utf-8"))

    def test_unregistered_document_is_detected_and_not_absorbed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            orphan = root / "orphan.md"
            orphan.write_text("# Unregistered\n", encoding="utf-8")
            library.build(root)
            self.assertTrue(any("not registered" in issue for issue in library.validate_catalog(root)))
            self.assertEqual(orphan.read_text(encoding="utf-8"), "# Unregistered\n")

    def test_parent_cycle_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            catalog = fixture(root)
            catalog["documents"][2]["parent"] = "skills"
            catalog["documents"][3]["parent"] = "films"
            save(root, catalog)
            self.assertTrue(any("parent cycle" in issue for issue in library.validate_catalog(root)))

    def test_duplicate_ids_refuse_to_rebuild(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            catalog = fixture(root)
            catalog["documents"].append(catalog["documents"][2].copy())
            save(root, catalog)
            before = (root / "index.md").read_bytes()
            with self.assertRaisesRegex(ValueError, "duplicate"):
                library.build(root)
            self.assertEqual(before, (root / "index.md").read_bytes())

    def test_heading_fragment_is_checked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            with (root / "index.md").open("a", encoding="utf-8") as stream:
                stream.write("\n[Wrong section](templates/index.md#missing-heading)\n")
            library.build(root)
            self.assertTrue(any("heading anchor missing" in issue for issue in library.validate_catalog(root)))

    def test_stale_generated_block_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            path = root / "index.md"
            path.write_text(path.read_text(encoding="utf-8").replace("文档ID", "Changed ID label", 1), encoding="utf-8")
            self.assertTrue(any("navigation stale" in issue for issue in library.validate_catalog(root)))
            library.build(root)
            self.assertEqual(library.validate_catalog(root), [])

    def test_draft_film_scaffold_registers_three_outputs_and_rebases_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            film = library.add_film(root, "sample-2026", "测试片", 2026, "XY", "Synthetic")
            self.assertEqual(film["status"], "draft")
            self.assertEqual(library.validate_catalog(root), [])
            self.assertIn("../../templates/film-analysis-template.md", (root / film["skill"]).read_text(encoding="utf-8"))
            self.assertIn("../templates/film-skill-template.md", (root / film["report"]).read_text(encoding="utf-8"))
            self.assertFalse((root / film["evidence"]).with_name("source-metadata.json").exists())
            self.assertIn("待研究", (root / "films/index.md").read_text(encoding="utf-8"))

    def test_draft_cannot_be_promoted_without_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            library.add_film(root, "sample-2026", "测试片", 2026, "XY", "Synthetic")
            catalog = library.read_catalog(root)
            catalog["films"][0]["status"] = "partial"
            save(root, catalog)
            issues = library.validate_catalog(root)
            self.assertTrue(any("no technique definitions" in issue for issue in issues))
            self.assertTrue(any("no source-metadata" in issue for issue in issues))

    def test_duplicate_prefix_refuses_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            library.add_film(root, "one-2026", "One", 2026, "XY", "Synthetic")
            before = (root / "library.json").read_bytes()
            with self.assertRaisesRegex(ValueError, "already registered"):
                library.add_film(root, "two-2026", "Two", 2026, "XY", "Synthetic")
            self.assertEqual(before, (root / "library.json").read_bytes())
            self.assertFalse((root / "films/two-2026.md").exists())

    def test_path_traversal_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            with self.assertRaises(ValueError):
                library.add_film(root, "../outside", "Bad", 2026, "XY", "Synthetic")
            with self.assertRaises(ValueError):
                library.safe_path(root, "../outside.md")

    def test_evidence_filename_with_brackets_is_reachable_after_rebuild(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            film = library.add_film(root, "sample-2026", "测试片", 2026, "XY", "Synthetic")
            evidence = (root / film["evidence"]).with_name("[字幕] source.srt")
            evidence.write_text("1\n00:00:00,000 --> 00:00:01,000\nTest\n", encoding="utf-8")
            self.assertTrue(any("evidence not reachable" in issue for issue in library.validate_catalog(root)))
            library.build(root)
            self.assertEqual(library.validate_catalog(root), [])

    def test_migrated_path_traces_to_current_document(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            catalog = fixture(root)
            catalog["migrations"].append({"from": "old-guide.md", "to": "templates/index.md", "reason": "Merged"})
            save(root, catalog)
            result = library.trace(root, "old-guide.md")
            self.assertEqual(result["id"], "templates")
            self.assertEqual(result["parents"][0]["id"], "library-index")
            self.assertTrue(result["incoming"])

    def test_missing_source_can_be_traced_but_is_not_recreated_by_build(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            path = root / "templates/film-analysis-template.md"
            path.unlink()
            result = library.trace(root, "template:analysis")
            self.assertFalse(result["exists"])
            self.assertIsNone(result["sha256"])
            self.assertTrue(result["incoming"])
            with self.assertRaisesRegex(ValueError, "missing source document"):
                library.build(root)
            self.assertFalse(path.exists())

    def test_missing_authored_index_is_not_replaced_with_an_empty_index(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            path = root / "templates/index.md"
            path.unlink()
            with self.assertRaisesRegex(ValueError, "missing source document"):
                library.build(root)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
