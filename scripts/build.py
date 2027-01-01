"""Build the public site in _site/ using only the Python standard library."""
import hashlib
import re
import shutil
from html import escape, unescape
from pathlib import Path
from string import Template
from textwrap import indent

from cards import CONTENT, data, sections
from discovery import read_content, structured_data, write_indexes


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_site'
DOMAIN = (ROOT / 'CNAME').read_text().strip()
BASE = f'https://{DOMAIN}/'
NAV = {'projects.html': 'Work', 'speaking-media.html': 'Speaking', 'writing.html': 'Writing'}
STATIC = ('CNAME', 'stage-light.css', 'robots.txt', 'kc-booze-planner/index.html',
          'kc-booze-planner/support.js')
REDIRECTS = {'projects': 'projects.html', 'tags': 'writing.html'}


def navigation(filename, article):
    links = []
    for path, label in NAV.items():
        current = ''
        if path == filename:
            current = ' aria-current="page"'
        elif path == 'writing.html' and article:
            current = ' aria-current="location"'
        links.append(f'<a href="/{path}"{current}>{label}</a>')
    return '\n        '.join(links)


def write(path, content):
    dest = OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding='utf-8')


def build():
    person = data('person.json')
    if person['url'] != BASE:
        raise ValueError('CNAME must match the public profile URL')
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    version = hashlib.sha256((ROOT / 'stage-light.css').read_bytes()).hexdigest()[:12]
    layout = Template((ROOT / 'templates/page.html').read_text(encoding='utf-8'))
    fragments = sections()
    pages = []
    images = set()
    for filename, meta in data('pages.json').items():
        about = filename == 'aboutme.html'
        home = filename == 'index.html'
        article = meta['type'] == 'Article'
        route = 'aboutme/' if about else '' if home else filename
        markdown = 'profile.md' if about else filename + '.md'
        # Only lines containing a section placeholder are substituted.
        source = (CONTENT / filename).read_text(encoding='utf-8')
        main = re.sub(r'^( *)\$(\w+)$', lambda m: indent(fragments[m[2]], m[1]), source, flags=re.M)
        content = read_content(main, BASE + route)
        images.update(content.images)
        heading = unescape(re.search(r'<h1\b[^>]*>(.*?)</h1>', main)[1])
        meta.update(url=BASE + route, markdown=BASE + markdown, heading=heading)
        pages.append(meta)
        wrapper_id = {'index.html': 'stage-home', 'ai-operations.html': 'ai-operations'}.get(filename)
        page = layout.substitute(
            title=escape(meta['title']), description=escape(meta['description']),
            author=escape(person['name']), portrait=escape(person['image']),
            domain=DOMAIN, base=BASE, canonical=meta['url'], markdown=meta['markdown'],
            version=version, og_type='article' if article else 'website',
            schema=structured_data(person, meta, content), navigation=navigation(filename, article),
            section_id=f' id="{wrapper_id}"' if wrapper_id else '',
            home_current=' aria-current="page"' if home else '',
            skip='home' if home else 'main-content', main=indent(main.rstrip(), '    '),
        )
        write('aboutme/index.html' if about else filename, page)
        write(markdown, content.text() + '\nSource: ' + meta['url'] + '\n')

    for folder, target in REDIRECTS.items():
        write(f'{folder}/index.html', f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{NAV[target]} | Redwan Meslem</title>
  <link rel="canonical" href="{BASE}{target}">
  <meta http-equiv="refresh" content="0; url=/{target}">
</head>
<body><a href="/{target}">{NAV[target]}</a></body>
</html>
''')

    # Only referenced public images may be copied, never whole source folders.
    for image in images:
        path = (ROOT / image).resolve()
        if not path.is_relative_to(ROOT / 'assets/img') or path.suffix != '.webp':
            raise ValueError(f'Unexpected image path: {image}')
    for name in (*STATIC, *images):
        dest = OUT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    shutil.copyfile(ROOT / 'templates/404.html', OUT / '404.html')
    (OUT / '.nojekyll').touch()
    write_indexes(OUT, person, pages)
    print(f'Built {len(pages)} pages with {len(images)} photos in {OUT.name}/')


if __name__ == '__main__':
    build()
