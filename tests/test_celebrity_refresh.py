import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import celebrity_refresh as c
import celebrity_editions as editions


class SourceParsingTests(unittest.TestCase):
    def setUp(self):
        c.WARNINGS.clear()

    def test_gates_ignores_tv_and_related_articles(self):
        html = '''<main><article><h1>Summer 2026</h1>
          <p>Best Fiction: Culpability, by Bruce Holsinger.</p>
          <p>Best Listen: Gray Matters, by Theodore H. Schwartz.</p>
          <p>Best Watch: Season 2 of The Pitt.</p></article></main>
          <aside><p><a>Wrong Year by Someone Else</a></p></aside>'''
        rows = c.gates_page(html, 'https://www.gatesnotes.com/books/reading-lists/reader/summer-best-2026', 2026, '夏季書單')
        self.assertEqual([r['original'] for r in rows], ['Culpability', 'Gray Matters'])
        self.assertEqual(rows[0]['author'], 'Bruce Holsinger')

    def test_gates_shell_is_failure_not_empty_success(self):
        with self.assertRaises(ValueError):
            c.gates_page('<div id="__next"></div>', 'https://www.gatesnotes.com/', 2026, '年終書單')

    def test_gates_numbered_list_keeps_author_outside_link(self):
        rows = c.gates_page('<main><h1>2012</h1><ol><li><a>Moonwalking with Einstein</a> by Joshua Foer</li></ol></main>', 'https://www.gatesnotes.com/my-top-reads-in-2012', 2012, '年度十大推薦')
        self.assertEqual(rows[0]['author'], 'Joshua Foer')

    def test_public_article_uses_publication_year_and_excludes_self(self):
        body = '''<script type="application/ld+json">{"@type":"Article","author":{"name":"Adam Grant"},"datePublished":"2015-12-21T12:54:50Z"}</script>
          <div class="article-main__content"><p>1. Grit by Angela Duckworth (May 3)</p><p>2. Originals by Adam Grant (February 2)</p></div>
          <aside><p>3. Fake Title by Fake Author</p></aside>'''
        rows = c.grant_public_article(body, 'https://www.linkedin.com/pulse/example')
        self.assertEqual([(r['original'], r['year']) for r in rows], [('Grit', 2015)])
        with self.assertRaises(ValueError):
            c.grant_public_article(body.replace('Adam Grant', 'Someone Else'), 'https://www.linkedin.com/pulse/example')

    def test_grant_classifies_own_book(self):
        rows = c.numbered_books('<p>1. Noise by Daniel Kahneman (May)</p><p>2. Vibe by Some Bald Guy</p>', 'https://adamgrant.substack.com/p/example', 2026)
        self.assertEqual(rows[0]['kind'], '新書推薦')
        self.assertEqual(rows[1]['kind'], '作者本人新作')
        self.assertTrue(rows[1]['note'])

    def test_grant_archive_fallback_reports_rss_failure(self):
        def fetch(url):
            if url.endswith('/feed'):
                raise ValueError('403 Forbidden')
            if url.endswith('/archive'):
                return '<a href="/p/books-example">The New Books</a>'
            return '<time datetime="2026-05-02"></time><div class="body markup"><p>1. Noise by Daniel Kahneman</p></div>'
        with patch.object(c, 'fetch', fetch):
            rows = c.grant('https://adamgrant.substack.com/feed')
        self.assertEqual(rows[0]['year'], 2026)
        self.assertIn('RSS:', c.WARNINGS['grant'][0])

    def test_grant_total_failure_is_explicit(self):
        with patch.object(c, 'fetch', side_effect=ValueError('403 Forbidden')):
            with self.assertRaisesRegex(ValueError, '403'):
                c.grant('https://adamgrant.substack.com/feed')

    def test_failed_refresh_preserves_all_history_and_manual_scope(self):
        old_root = c.ROOT
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ['docs/celebrity-history.json', 'docs/gates-history.json', 'docs/celebrities.json', 'docs/global.json', 'celebrity_aliases.json', 'celebrity_history_seed.json']:
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(old_root / name, root / name)
            before = json.loads((root / 'docs/celebrity-history.json').read_text())
            def fail(url):
                raise ValueError('deliberate source outage')
            sources = [dict(s, parser=fail) for s in c.SOURCES]
            with patch.object(c, 'ROOT', root), patch.object(c, 'SOURCES', sources):
                c.run(force=True)
            after = json.loads((root / 'docs/celebrity-history.json').read_text())
            key = lambda r: (r['person'], r['original'], r['year'], r['url'])
            self.assertTrue({key(r) for r in before['books']} <= {key(r) for r in after['books']})
            self.assertTrue(all(s['status'] == 'failed' for s in after['sources']))
            self.assertEqual(after['sources'][0]['manualChecked'], before['sources'][0]['manualChecked'])

    def test_edition_import_reuses_original_catalog_id(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'docs').mkdir()
            files = {
                'docs/global.json': {'books': []},
                'docs/catalog.json': {'34': [[8, 1, 'https://weread.qq.com/web/bookDetail/noise']]},
                'celebrity_aliases.json': [],
                'edition_queries.json': [{'original': 'Noise', 'aliases': ['噪声']}],
            }
            for name, data in files.items():
                (root / name).write_text(json.dumps(data))
            book = {'bookId': 'noise', 'readerLink': 'https://weread.qq.com/web/reader/noise'}
            with patch.object(editions, 'ROOT', root), patch.object(editions, 'lookup', side_effect=lambda row: (row, book)):
                editions.run()
            aliases = json.loads((root / 'celebrity_aliases.json').read_text())
            self.assertEqual(aliases[0]['bookId'], 34)
            self.assertEqual(json.loads((root / 'docs/global.json').read_text())['books'], [])


if __name__ == '__main__':
    unittest.main()

