#!/usr/bin/env python3
"""The silver pages, the way the gold pages are done: one reference page for each kind of page. python3 src/silver_pages.py

The site build writes the reference pages only: the five-tab city (Mumbai, and Pune for the wording of a city that is not the benchmark), three state pages (Maharashtra with priced cities,
Tamil Nadu with the longest name's table, Goa with no priced city) and the India page. Silver launches with the India page, the 15 priced cities and the states, so there is no one-page city.
Production fills every other place from the same template and the silver rate feed: see docs/GOLD_PAGES.md and src/silver-places.json.
SILVER_ALL=1 python3 src/silver_pages.py   writes every page (15 cities x 5 tabs, 35 states and the India page) for a preview and for tools/goldcheck.py."""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gold_data as G
import silver_data as V
import silver
import silver_region

ALL = os.environ.get('SILVER_ALL') == '1'
TABS = ['index', 'price-history', 'calculator', 'invest-in-silver', 'buying-guide']
REF_CITIES = {'Mumbai': TABS, 'Pune': ['index', 'buying-guide']}
REF_STATES = ['Maharashtra', 'Tamil Nadu', 'Goa']
OUT = os.path.join(os.path.dirname(HERE), 'pages', 'silver-rates')


def places():
    """Every place with a silver page and how production prints it: src/silver-places.json. A rate is never listed: production reads it from the feed."""
    out = []
    for c in G.CITIES:
        st = G.STATE_NAME.get(c[1], c[1])
        out.append(dict(name=c[0], slug=G.SLUG(c[0]), kind='city', page='five-tab city', state=st, state_slug=G.SLUG(st), nearby=G.NEARBY[c[0]], gold_page=f'/gold-rates/gold-rate-today-in-{G.SLUG(c[0])}'))
    for s in G.STATES:
        main = G.STATE_MAIN[s]
        out.append(dict(name=s, slug=G.SLUG(s), kind='state', page='state', state=s, state_slug=G.SLUG(s), headline=main,
                        cities_with_a_page=[c for c in G.STATE_PLACES.get(s, []) if c in V.MAJOR], gold_page=f'/gold-rates/gold-rate-today-in-{G.SLUG(s)}'))
    out.append(dict(name='India', slug='', kind='hub', page='India', gold_page='/gold-rates'))
    json.dump(dict(note='Every place with a silver page. Rates come from the silver rate feed; until it is connected they are derived from Mumbai (src/silver_data.py) and are for building the pages only.',
                   url='/silver-rates/silver-rate-today-in-{slug}  (India: /silver-rates)', places=out), open(os.path.join(HERE, 'silver-places.json'), 'w'), ensure_ascii=False, indent=1)
    return out


def write():
    shutil.rmtree(OUT, ignore_errors=True)
    total, names = 0, []
    for c in G.CITIES:
        name = c[0]
        if not ALL and name not in REF_CITIES: continue
        pages = silver.city_pages(name)
        d = os.path.join(OUT, f'silver-rate-today-in-{G.SLUG(name)}'); os.makedirs(d, exist_ok=True)
        keep = TABS if ALL else REF_CITIES[name]
        for stem, html_ in pages.items():
            if stem not in keep: continue
            open(os.path.join(d, stem + '.html'), 'w').write(html_); total += len(html_); names.append(f'silver-rates/silver-rate-today-in-{G.SLUG(name)}/{stem}')
    n, ns = silver_region.write(None if ALL else REF_STATES); total += n; names += ns
    G.use(G.BENCH)
    places()
    return total, names


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {len(names)} silver pages ({n:,} bytes)')
