# helloredwan.me

Redwan Meslem’s personal website. GitHub Pages serves the static output of a Python build.

## Run locally

From the repository root with Python 3.10 or later, run

```sh
python3 scripts/build.py
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open [localhost:8000](http://localhost:8000/). Rebuild after editing. The build replaces `_site/` each time and uses only the Python standard library.

## Make changes

| Change | Source |
| --- | --- |
| Homepage, biography or article text | The matching HTML fragment in `content/` |
| Page titles, search descriptions and article topics | `content/pages.json` |
| Public profile and affiliations | `content/person.json` |
| Work, Speaking and Writing cards | `content/work.json`, `content/speaking.json`, `content/writing.json` |
| Shared layout, styling and navigation | `templates/page.html`, `stage-light.css`, `scripts/build.py` |
| Card markup and homepage selections | `scripts/cards.py` |
| Crawler rules and generated discovery files | `robots.txt`, `scripts/discovery.py` |

To add a hosted article, add its HTML fragment and a matching Article entry in `content/pages.json`, then link it in `content/writing.json`. To link an external article, add only a Writing card. The first Writing card is highlighted. A card with a URL opens in a new tab. An optional related link opens independently.

Event photos go in `assets/img/events/`. Include the WebP path, width, height and alt text in the event record. Set `featured` for the wide Speaking card. Appearances without a URL are listed as plain entries after each year's links. The homepage leads with programs marked `show_on_home`, using the description from Work, followed by events with a `home_label`.

## Publishing

Pull requests build and test without deploying. Merging to `master` publishes `_site/` through GitHub Actions. Keep Pages configured for GitHub Actions and the custom domain set to [helloredwan.me](https://helloredwan.me/).

The build generates the HTML, Markdown versions, structured data, RSS feed, sitemaps and `llms.txt`. It copies the public photos, stylesheet, crawler rules, domain file and the standalone planner at `/kc-booze-planner/`. Keep the planner files together. Its generated runtime is independent of the portfolio.

Existing links to `/projects/` and `/tags/` forward to Work and Writing. The biography remains at `/aboutme/`. Ethereum Governance Futures runs from a separate repository.

Everything in `_site/` is public, even if the source repository is private. Keep secrets and drafts out of the published content.
