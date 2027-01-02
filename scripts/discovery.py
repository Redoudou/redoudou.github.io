"""Generate Markdown, structured data and discovery indexes from visible content."""
import json
import re
from html.parser import HTMLParser
from urllib.parse import urljoin
from xml.etree import ElementTree as ET


class MainText(HTMLParser):
    """Export visible main content, including the details readers can expand."""
    def __init__(self, page_url):
        super().__init__()
        self.page_url = page_url
        self.out = []
        self.link_stack = []
        self.cards = []
        self.images = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'img':
            self.images.add(attrs['src'])
            if 'srcset' in attrs:
                self.images.update(option.split()[0] for option in attrs['srcset'].split(','))
        elif tag in ('h1', 'h2', 'h3'):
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
        elif tag == 'span':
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


def read_content(main, canonical):
    parser = MainText(canonical)
    # Omit back links and the archive's navigation from the text version.
    parser.feed(re.sub(r'<a class="story-back".*?</a>|<nav\b.*?</nav>', '', main, flags=re.S))
    parser.close()
    return parser


def structured_data(person, meta, content):
    base = person['url']
    url = content.page_url
    author = {'@id': person['@id']}
    site = {'@type': 'WebSite', '@id': base + '#website', 'name': person['name'],
            'url': base, 'publisher': author, 'inLanguage': 'en'}
    page = {'@type': meta['type'], '@id': url + '#page', 'url': url, 'name': meta['title'],
            'description': meta['description'], 'isPartOf': {'@id': site['@id']}, 'inLanguage': 'en'}
    if meta['type'] == 'ProfilePage':
        page['mainEntity'] = author
    elif meta['type'] == 'Article':
        page.update(headline=meta['heading'], author=author, about=meta['topics'], mainEntityOfPage=url)
    else:
        page['about'] = author
        if content.cards:
            page['mainEntity'] = {'@type': 'ItemList', 'itemListElement': content.cards}
    graph = {'@context': 'https://schema.org', '@graph': [person, site, page]}
    return json.dumps(graph, ensure_ascii=False).replace('<', '\\u003c')


def write_xml(path, root):
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)


def write_indexes(out, person, pages):
    base = person['url']
    directory, articles = [], []
    sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    feed = ET.Element('rss', version='2.0')
    channel = ET.SubElement(feed, 'channel')
    ET.SubElement(channel, 'title').text = person['name']
    ET.SubElement(channel, 'link').text = base + 'writing.html'
    ET.SubElement(channel, 'description').text = 'Articles by ' + person['name']

    for page in pages:
        ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = page['url']
        label = 'Biography' if page['url'] == base + 'aboutme/' else page['heading']
        entry = f'- [{label}]({page["markdown"]}): {page["description"]}'
        if page['type'] == 'Article':
            articles.append(entry)
            item = ET.SubElement(channel, 'item')
            ET.SubElement(item, 'title').text = page['heading']
            ET.SubElement(item, 'link').text = page['url']
            ET.SubElement(item, 'guid').text = page['url']
            ET.SubElement(item, 'description').text = page['description']
        else:
            directory.append(entry)

    write_xml(out / 'feed.xml', feed)
    write_xml(out / 'sitemap-main.xml', sitemap)
    ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = base + 'kc-booze-planner/'
    write_xml(out / 'sitemap.xml', sitemap)
    guide = [
        '# ' + person['name'], '', '> ' + person['description'], '',
        '## Profile and work', '', *directory, '',
        '## Articles', '', *articles, '',
        '## Optional', '',
        '- [LinkedIn](https://www.linkedin.com/in/redwanmeslem/): Professional profile.',
        '- [GitHub](https://github.com/Redoudou): Public code and research.', '',
    ]
    (out / 'llms.txt').write_text('\n'.join(guide), encoding='utf-8')
