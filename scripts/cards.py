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
    css = 'card' if item.get('url') else 'appearance-note'
    if style:
        css += ' ' + style
    anchor = f' id="{escape(item["id"])}"' if 'id' in item and not home else ''
    lines = [f'<article class="{css}"{anchor}>']
    if 'image' in item:
        image = item['image']
        attrs = ' '.join(f'{key}="{escape(image[key])}"' for key in ('src', 'width', 'height', 'alt'))
        priority = 'fetchpriority="high"' if item.get('featured') else 'loading="lazy" decoding="async"'
        lines.append(f'  <img {attrs} {priority}>')
    lines.append('  <div class="card-copy">')
    if item.get('label'):
        lines.append(f'    <p class="card-label">{escape(item["label"])}</p>')
    lines.append(f'    <h{level}>{link(item, "card-link")}</h{level}>')
    if 'description' in item:
        lines.append(f'    <p class="card-description">{escape(item["description"])}</p>')
    if 'related' in item:
        lines.append('    ' + link(item['related'], 'related-link'))
    return '\n'.join([*lines, '  </div>', '</article>'])


def year_section(year, events):
    title = 'Undated appearances' if year == 'undated' else year
    # Keep items without a destination out of the grid of clickable cards.
    linked = [card(e, style='featured-appearance' if e.get('featured') else '')
              for e in events if e.get('url')]
    notes = [card(e) for e in events if not e.get('url')]
    parts = []
    if linked:
        parts.append('<div class="card-grid appearance-grid">\n' +
                     indent('\n'.join(linked), '  ') + '\n</div>')
    parts.extend(notes)
    appearances = indent('\n'.join(parts), '  ')
    return f'''<section class="appearance-year" id="year-{year}" aria-labelledby="heading-{year}">
  <h2 id="heading-{year}">{title}</h2>
{appearances}
</section>'''


def sections():
    work = data('work.json')
    events = data('speaking.json')
    writing = data('writing.json')
    # Put the program first in reading and keyboard order at every viewport.
    selected = [card({**p, 'label': None}, style='highlight', home=True)
                for p in work['programs'] if p.get('show_on_home')]
    selected.extend(card({**e, 'label': e['home_label']}, style='event-feature', home=True)
                    for group in events.values() for e in group if 'home_label' in e)
    return {
        'selected': '\n'.join(selected),
        'programs': '\n'.join(card(p, 2, 'highlight') for p in work['programs']),
        'research': '\n'.join(card(p) for p in work['research']),
        'chainsafe': '\n'.join(card(p) for p in work['chainsafe']),
        'writing': '\n'.join(card(w, 2, 'highlight' if i == 0 else '') for i, w in enumerate(writing)),
        'appearances': '\n'.join(year_section(year, items) for year, items in events.items()),
    }
