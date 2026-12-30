"""Keep crawler metadata and text copies aligned with the public pages."""
import hashlib
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://helloredwan.me/'
CSS_VERSION = hashlib.sha256((ROOT / 'stage-light.css').read_bytes()).hexdigest()[:12]
PERSON = json.loads((ROOT / '_data/person.json').read_text())
PAGES = {
    'index.html': ('Redwan Meslem | Executive Director, Enterprise Ethereum Alliance',
                   'Redwan Meslem leads the Enterprise Ethereum Alliance, bringing financial institutions and Ethereum teams together on stablecoins, tokenization and open standards.', 'ProfilePage'),
    'projects.html': ('Work | Redwan Meslem',
                      'Redwan Meslem’s work leading the Enterprise Ethereum Alliance, launching Ethereum Intelligence and building developer tools at ChainSafe.', 'CollectionPage'),
    'writing.html': ('Writing | Redwan Meslem',
                     'Articles and research on investor eligibility, Shibui, Rialto, AP2 payments, Ethereum governance, privacy and AI agents.', 'CollectionPage'),
    'ai-operations.html': ('Running an Organization with Agents | Redwan Meslem',
                           'Redwan Meslem on using agents to coordinate organizational workflows, connect information and keep people responsible for decisions.', 'Article'),
    'speaking-media.html': ('Speaking | Redwan Meslem',
                            'Talks, panels and interviews with Redwan Meslem on Ethereum, institutional blockchain adoption, tokenization and financial infrastructure.', 'CollectionPage'),
    'passport-for-tokenized-markets.html': ('A passport for tokenized markets | Redwan Meslem',
                                           'How shared eligibility credentials could help assets circulate across Ethereum networks.', 'Article'),
    'choosing-ethereum-privacy.html': ('How to choose a privacy solution on Ethereum | Redwan Meslem',
                                      'A practical way to compare privacy options around a real institutional transaction.', 'Article'),
}
ARTICLE_TOPICS = {
    'ai-operations.html': ['Organizational operations', 'AI agents', 'Human oversight'],
    'passport-for-tokenized-markets.html': ['Tokenization', 'Investor eligibility', 'ERC-3643'],
    'choosing-ethereum-privacy.html': ['Ethereum privacy', 'Market infrastructure', 'Institutional adoption'],
}


class MainText(HTMLParser):
    """Export visible main content, including the details readers can expand."""
    def __init__(self, page_url):
        super().__init__()
        self.page_url = page_url
        self.out = []
        self.link_stack = []
        self.cards = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('h1', 'h2', 'h3'):
            self.out.append('\n\n' + '#' * int(tag[1]) + ' ')
        elif tag in ('p', 'div', 'section', 'article', 'details', 'summary', 'figure', 'figcaption'):
            self.out.append('\n\n')
        elif tag == 'li':
            self.out.append('\n- ')
        elif tag == 'br':
            self.out.append('\n')
        elif tag == 'a':
            self.out.append('[')
            url = urljoin(self.page_url, attrs['href'])
            card = 'card-link' in attrs.get('class', '').split()
            self.link_stack.append((url, card))
            if card:
                self.cards.append({'@type': 'ListItem', 'position': len(self.cards) + 1,
                                   'url': url, 'name': ''})

    def handle_endtag(self, tag):
        if tag == 'a' and self.link_stack:
            url, card = self.link_stack.pop()
            if card:
                self.cards[-1]['name'] = ' '.join(self.cards[-1]['name'].split())
            self.out.append('](' + url + ') ')
        elif tag in ('h1', 'h2', 'h3', 'p', 'div', 'section', 'summary', 'figure', 'figcaption'):
            self.out.append('\n\n')
        elif tag in ('span', 'strong'):
            self.out.append(' ')

    def handle_data(self, value):
        if self.link_stack and self.link_stack[-1][1]:
            self.cards[-1]['name'] += value
        self.out.append(re.sub(r'\s+', ' ', value))

    def text(self):
        result = re.sub(r'[ \t]+', ' ', ''.join(self.out))
        result = re.sub(r'[ \t]+\n', '\n', result)
        result = re.sub(r'\n[ \t]+', '\n', result)
        return re.sub(r'\n{3,}', '\n\n', result).strip() + '\n'


def main_content(source, canonical):
    main = re.search(r'<main\b[^>]*>(.*?)</main>', source, re.S).group(1)
    # Omit navigation that precedes the article or the archive.
    main = re.sub(r'<a class="story-back".*?</a>|<nav\b.*?</nav>', '', main, flags=re.S)
    parser = MainText(canonical)
    parser.feed(main)
    return parser


sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
directory = []
articles = []
for filename, (title, description, kind) in PAGES.items():
    path = ROOT / filename
    source = path.read_text()
    canonical = BASE if filename == 'index.html' else BASE + filename
    content = main_content(source, canonical)
    ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = canonical
    source = re.sub(r'stage-light\.css(?:\?v=[a-f0-9]+)?', 'stage-light.css?v=' + CSS_VERSION, source)
    source = re.sub(r'<title>.*?</title>', '<title>' + html.escape(title) + '</title>', source, count=1)
    source = re.sub(r'<meta name="description" content="[^"]*"\s*/?>', '', source)
    source = re.sub(r'\n?<!-- Discovery metadata -->.*?<!-- /Discovery metadata -->\n?', '', source, flags=re.S)
    website = {'@type': 'WebSite', '@id': BASE + '#website', 'name': 'Redwan Meslem', 'url': BASE,
               'publisher': {'@id': PERSON['@id']}, 'inLanguage': 'en'}
    page = {'@type': kind, '@id': canonical + '#page', 'url': canonical, 'name': title,
            'description': description, 'isPartOf': {'@id': website['@id']}, 'inLanguage': 'en'}
    if kind == 'ProfilePage':
        page['mainEntity'] = {'@id': PERSON['@id']}
    elif kind == 'Article':
        headline = ('Running an organization with agents' if filename == 'ai-operations.html'
                    else title.removesuffix(' | Redwan Meslem'))
        page.update(headline=headline, author={'@id': PERSON['@id']}, about=ARTICLE_TOPICS[filename],
                    mainEntityOfPage=canonical)
    else:
        page['about'] = {'@id': PERSON['@id']}
        if filename in ('writing.html', 'projects.html'):
            page['mainEntity'] = {'@type': 'ItemList', 'itemListElement': content.cards}
    label = page.get('headline', title.split(' | ')[0])
    listing = articles if kind == 'Article' else directory
    listing.append(f'- [{label}]({BASE}{filename}.md): {description}')
    schema = {'@context': 'https://schema.org', '@graph': [PERSON, website, page]}
    fields = {
        'description': description, 'author': PERSON['name'],
        'robots': 'index, follow, max-image-preview:large',
        'twitter:card': 'summary_large_image', 'twitter:title': title,
        'twitter:description': description, 'twitter:image': PERSON['image'],
    }
    metadata = ['<!-- Discovery metadata -->']
    metadata.extend('<meta name="' + key + '" content="' + html.escape(value, quote=True) + '">' for key, value in fields.items())
    for key, value in {'og:type': 'article' if kind == 'Article' else 'website',
                       'og:site_name': 'Redwan Meslem', 'og:title': title,
                       'og:description': description, 'og:url': canonical,
                       'og:image': PERSON['image'], 'og:image:alt': 'Redwan Meslem speaking at an event'}.items():
        metadata.append('<meta property="' + key + '" content="' + html.escape(value, quote=True) + '">')
    metadata.extend([
        '<link rel="canonical" href="' + canonical + '">',
        '<link rel="describedby" href="' + BASE + 'llms.txt" type="text/plain">',
        '<link rel="alternate" type="text/markdown" href="' + BASE + filename + '.md" title="Plain-text page">',
        '<script type="application/ld+json">\n' + json.dumps(schema, indent=2).replace('<', '\\u003c') + '\n</script>',
        '<!-- /Discovery metadata -->',
    ])
    source = source.replace('</head>', '\n' + '\n'.join(metadata) + '\n</head>')
    path.write_text(source)
    (ROOT / (filename + '.md')).write_text(content.text() + '\nSource: ' + canonical + '\n')

bio = (ROOT / 'aboutme.md').read_text()
bio = re.sub(r'^---\n.*?\n---\n', '# Redwan Meslem\n\n', bio, count=1, flags=re.S)
bio = bio.replace('](/', '](' + BASE)
(ROOT / 'profile.md').write_text(bio + '\nSource: ' + BASE + 'aboutme/\n')
ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = BASE + 'aboutme/'
ET.indent(sitemap)
xml = ET.tostring(sitemap, encoding='unicode')
(ROOT / 'sitemap-main.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + xml + '\n')

# Build the directory from the same titles, URLs and descriptions as the HTML.
guide = [
    '# ' + PERSON['name'], '', '> ' + PERSON['description'], '',
    '## Profile and work', '',
    f'- [Biography]({BASE}profile.md): Career history and public references.',
    *directory, '',
    '## Articles', '', *articles, '',
    '## Optional', '',
    '- [LinkedIn](https://www.linkedin.com/in/redwanmeslem/): Professional profile.',
    '- [GitHub](https://github.com/Redoudou): Public code and research.', '',
]
(ROOT / 'llms.txt').write_text('\n'.join(guide))
print(f'Updated discovery files for {len(PAGES)} pages and the profile.')
