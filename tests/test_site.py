"""Contract checks against the exact files that GitHub Pages will receive."""
import json
import re
import unittest
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_site'
BASE = 'https://helloredwan.me/'


def read(name):
    return (OUT / name).read_text(encoding='utf-8')


def destination(url):
    path = urlsplit(url).path.lstrip('/')
    return path + 'index.html' if not path or path.endswith('/') else path


def sitemap(name):
    return [node.text for node in ET.parse(OUT / name).iterfind('.//{*}loc')]


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.ids = set()
        self.feed(read(path))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if 'href' in attrs or 'src' in attrs:
            self.links.append(attrs)


class SiteTest(unittest.TestCase):
    def test_artifact(self):
        self.assertEqual(read('CNAME').strip(), 'helloredwan.me')
        self.assertTrue((OUT / '.nojekyll').is_file())
        for path in ('kc-booze-planner/index.html', 'kc-booze-planner/support.js'):
            self.assertEqual((OUT / path).read_bytes(), (ROOT / path).read_bytes())
        for path in OUT.rglob('*'):
            self.assertNotIn(path.suffix, ('.py', '.json', '.yml', '.rb'))
            self.assertFalse({'scripts', 'templates', 'content', 'tests', '.git'} & set(path.parts))
        self.assertFalse((OUT / 'README.md').exists())
        self.assertIn('noindex', read('404.html'))
        for folder, target in [('projects', 'projects.html'), ('tags', 'writing.html')]:
            self.assertIn(f'content="0; url=/{target}"', read(f'{folder}/index.html'))

    def test_links_and_photos(self):
        docs = {p.relative_to(OUT).as_posix(): Document(p) for p in OUT.rglob('*.html')}
        for path, doc in docs.items():
            for link in doc.links:
                url = urlsplit(urljoin(BASE + path, link.get('href') or link['src']))
                # The governance research lives in another GitHub Pages repository.
                if url.netloc != 'helloredwan.me' or url.path.startswith('/Ethereum-Governance-Futures/'):
                    continue
                target = destination(url.geturl())
                self.assertTrue((OUT / target).is_file(), (path, target))
                if url.fragment:
                    self.assertIn(url.fragment, docs[target].ids, path)
        for path in ('index.html', 'speaking-media.html'):
            self.assertIn('assets/img/events/dtcc-fireside.webp', read(path))

    def test_featured_work(self):
        home = read('index.html')
        links = Document('index.html').links
        cards = [a['href'] for a in links if a.get('class') == 'card-link']
        work = json.loads((ROOT / 'content/work.json').read_text(encoding='utf-8'))
        program = next(p for p in work['programs'] if p.get('show_on_home'))
        self.assertEqual(program['id'], 'ethereum-intelligence')
        self.assertEqual(cards, [program['url'], 'https://luma.com/eea-dtcc-privacy'])
        self.assertIn(program['description'], unescape(home))
        self.assertNotIn('>Program</p>', home)
        self.assertIn('Event details', home)
        portrait = next(img for img in links if img.get('class') == 'direction-photo')
        sources = [item.split()[0] for item in portrait['srcset'].split(',')]
        self.assertIn(portrait['src'], sources)
        self.assertGreater(len(set(sources)), 1)
        for src in sources:
            self.assertTrue((OUT / src).is_file(), src)

    def test_speaking_entries(self):
        events = json.loads((ROOT / 'content/speaking.json').read_text(encoding='utf-8'))
        entries = [event for year in events.values() for event in year]
        page = read('speaking-media.html')
        notes = re.findall(r'<article class="appearance-note"[^>]*>(.*?)</article>', page, re.S)
        titles = [e['title'] for e in entries if not e.get('url')]
        self.assertEqual(len(notes), len(titles))
        for note, title in zip(notes, titles):
            self.assertIn(title, unescape(note))
            self.assertNotIn('<a ', note)
        links = [a['href'] for a in Document('speaking-media.html').links
                 if a.get('class') == 'card-link']
        self.assertEqual(links, [e['url'] for e in entries if e.get('url')])

    def test_cards(self):
        for path in ('index.html', 'projects.html', 'writing.html', 'speaking-media.html'):
            links = Document(path).links
            cards = [a for a in links if a.get('class') == 'card-link']
            self.assertTrue(cards, path)
            for a in cards + [x for x in links if x.get('class') == 'related-link']:
                self.assertEqual(a.get('target'), '_blank')
                self.assertIn('noopener', a.get('rel', '').split())
            if path == 'writing.html':
                self.assertIn('linkedin.com/pulse/', cards[0]['href'])
                related = [a['href'] for a in links if a.get('class') == 'related-link']
                self.assertTrue(any('erc3643' in url for url in related))
                self.assertTrue(any('atlas.html' in url for url in related))

    def test_discovery(self):
        urls = sitemap('sitemap-main.xml')
        self.assertEqual(len(set(urls)), len(urls))
        self.assertEqual(sitemap('sitemap.xml'), urls + [BASE + 'kc-booze-planner/'])
        self.assertIn(BASE + 'aboutme/', urls)
        self.assertIn(BASE + 'writing.html', urls)
        for xml in ('sitemap-main.xml', 'sitemap.xml'):
            self.assertIn('Sitemap: ' + BASE + xml, read('robots.txt'))
        articles = set()
        for url in urls:
            page = read(destination(url))
            self.assertIn(f'<link rel="canonical" href="{url}">', page)
            schema = re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
            metadata = json.loads(schema[1])['@graph'][-1]
            self.assertEqual(metadata['url'], url)
            if metadata['@type'] == 'Article':
                articles.add(url)
            markdown = re.search(r'type="text/markdown" href="([^"]+)"', page)[1]
            self.assertIn(markdown, read('llms.txt'))
            self.assertIn('Source: ' + url, read(destination(markdown)))
        self.assertTrue(articles)
        items = ET.parse(OUT / 'feed.xml').findall('channel/item/link')
        self.assertEqual({i.text for i in items}, articles)
