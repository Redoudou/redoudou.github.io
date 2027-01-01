"""Render the same accessible card links on all four landing pages."""
import json
from html import escape
from pathlib import Path
from textwrap import indent


CONTENT = Path(__file__).resolve().parents[1] / 'content'


def data(name):
    return json.loads((CONTENT / name).read_text(encoding='utf-8'))


def link(item, css):
    title = escape(item['title'])
    if not item.get('url'):
        return title
    return (f'<a class="{css}" href="{escape(item["url"])}" target="_blank" '
            f'rel="noopener noreferrer" aria-describedby="new-tab">{title}</a>')


def card(item, level=3, style='', home=False):
    css = 'card ' + style if style else 'card'
    anchor = f' id="{escape(item["id"])}"' if 'id' in item and not home else ''
    lines = [f'<article class="{css}"{anchor}>']
    if 'image' in item:
        image = item['image']
        attrs = ' '.join(f'{key}="{escape(image[key])}"' for key in ('src', 'width', 'height', 'alt'))
        priority = 'fetchpriority="high"' if item.get('featured') else 'loading="lazy" decoding="async"'
        lines.append(f'  <img {attrs} {priority}>')
    lines.append('  <div class="card-copy">')
    if 'label' in item:
        lines.append(f'    <p class="card-label">{escape(item["label"])}</p>')
    lines.append(f'    <h{level}>{link(item, "card-link")}</h{level}>')
    if 'description' in item:
        lines.append(f'    <p class="card-description">{escape(item["description"])}</p>')
    if 'related' in item:
        lines.append('    ' + link(item['related'], 'related-link'))
    return '\n'.join([*lines, '  </div>', '</article>'])


def year_section(year, events):
    title = 'Undated appearances' if year == 'undated' else year
    cards = '\n'.join(card(e, style='featured-appearance' if e.get('featured') else '') for e in events)
    return f'''<section class="appearance-year" id="year-{year}" aria-labelledby="heading-{year}">
  <h2 id="heading-{year}">{title}</h2>
  <div class="card-grid appearance-grid">
{indent(cards, '    ')}
  </div>
</section>'''


def sections():
    work = data('work.json')
    events = data('speaking.json')
    writing = data('writing.json')
    # Reuse the original event, image, program and URLs on the homepage.
    selected = [card({**e, 'label': e['home_label']}, style='event-feature', home=True)
                for group in events.values() for e in group if 'home_label' in e]
    selected.extend(card({**p, 'description': p['home_description']}, style='highlight', home=True)
                    for p in work['programs'] if 'home_description' in p)
    return {
        'selected': '\n'.join(selected),
        'programs': '\n'.join(card(p, 2, 'highlight') for p in work['programs']),
        'research': '\n'.join(card(p) for p in work['research']),
        'chainsafe': '\n'.join(card(p) for p in work['chainsafe']),
        'writing': '\n'.join(card(w, 2, 'highlight' if i == 0 else '') for i, w in enumerate(writing)),
        'appearances': '\n'.join(year_section(year, items) for year, items in events.items()),
    }
