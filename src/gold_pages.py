#!/usr/bin/env python3
"""The gold pages, the way the stock page is done: one reference page for each kind of page, not one for every place.   python3 src/gold_pages.py

The site build writes the reference pages only (REF_*): the five-tab city (Mumbai, and Pune for the wording of a city that is not the benchmark), the one-page city (Lucknow, and
Thiruvananthapuram, the longest single word), the state page (Maharashtra with a priced city, Tamil Nadu with the longest table, Goa with no city) and the India page. Production fills every other place
from its rate feed with the same template: see docs/GOLD_PAGES.md and src/gold-places.json (every place, its page type and its anchor).
GOLD_ALL=1 python3 src/gold_pages.py   writes a page for every place (375), for preview and for tools/goldcheck.py over all of them.
gold.py computes its text and numbers when it is imported, so it is reloaded once for each place after gold_data.use() points the rates at it."""
import importlib, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gold_data as G
import gold

ALL = os.environ.get('GOLD_ALL') == '1'
TABS = ['index', 'price-history', 'calculator', 'invest-in-gold', 'buying-guide']
REF_PRICED = {'Mumbai': TABS, 'Pune': ['index', 'buying-guide']}     # city -> the tab pages kept
REF_CITIES = ['Lucknow', 'Thiruvananthapuram']
REF_STATES = ['Maharashtra', 'Tamil Nadu', 'Goa']
FULL = ['Mumbai', 'Chennai', 'Kolkata']      # with GOLD_ALL: the cities whose five tabs the browser gates open


def places():
    """Every place and how production prints it: src/gold-places.json. A rate here is never listed: production reads it from the feed."""
    out = []
    for c in G.CITIES:
        st = G.STATE_NAME.get(c[1], c[1])
        out.append(dict(name=c[0], slug=G.SLUG(c[0]), kind='city', page='five-tab city', state=st, state_slug=G.SLUG(st), anchor=None, nearby=G.NEARBY[c[0]], rate_in_draft=True))
    for r in G.MORE:
        n = r[0]
        if G.KIND[n] == 'city':
            out.append(dict(name=n, slug=G.SLUG(n), kind='city', page='one-page city', state=r[1], state_slug=G.SLUG(r[1]) if r[1] in G.STATE_MAIN else None, anchor=G.ANCHOR[n], nearby=G._nearby(n, r[1]), rate_in_draft=False))
    for s in G.STATES:
        main = G.STATE_MAIN[s]
        out.append(dict(name=s, slug=G.SLUG(s), kind='state', page='state', state=s, state_slug=G.SLUG(s), anchor=None if main in G.MAJOR else G.ANCHOR[main], headline=main,
                        cities=[c for c in G.STATE_PLACES[s]], rate_in_draft=main in G.MAJOR))
    out.append(dict(name='India', slug='', kind='hub', page='India', state=None, state_slug=None, anchor='Mumbai', rate_in_draft=True))
    json.dump(dict(note='Every place the gold pages cover. rate_in_draft: the owner draft has a rate for it; every other rate is derived from the anchor city until a feed is connected.',
                   url='/gold-rates/gold-rate-today-in-{slug}  (India: /gold-rates)', places=out), open(os.path.join(HERE, 'gold-places.json'), 'w'), ensure_ascii=False, indent=1)
    return out


def sample(names):
    """GOLD_ALL only: pages/gold-rates/checked.txt, the pages the browser gates open (tools/pagecheck.py); tools/goldcheck.py checks every page without a browser."""
    out = os.path.join(os.path.dirname(HERE), 'pages', 'gold-rates')
    derived = open(os.path.join(out, 'derived.txt')).read().split()
    longest = sorted(derived, key=len)[-3:]
    pick = [d for i, d in enumerate(derived) if i % 16 == 0] + longest
    states = sorted(G.STATES, key=lambda s: -len(G.STATE_PLACES[s]))
    st = [G.SLUG(s) for s in states[:6] + states[6::4]]
    files = ['index.html'] + [f'gold-rate-today-in-{G.SLUG(s)}/index.html' for s in st if s]
    files += [f'{d}/index.html' for d in pick]
    for c in G.MAJOR:
        d = f'gold-rate-today-in-{G.SLUG(c)}'
        files += [f'{d}/{t}.html' for t in (TABS if c in FULL else ['index'])]
    open(os.path.join(out, 'checked.txt'), 'w').write('\n'.join(sorted(set(files))) + '\n')


def write():
    out = os.path.join(os.path.dirname(HERE), 'pages', 'gold-rates'); shutil.rmtree(out, ignore_errors=True)
    total, names = 0, []
    for city in G.CITIES:
        if not ALL and city[0] not in REF_PRICED: continue
        G.use(city[0])
        m = importlib.reload(gold)
        n, ns = m.write(); total += n; names += ns
        if not ALL:                                   # keep the tab pages the reference set names
            d = os.path.join(out, f'gold-rate-today-in-{G.SLUG(city[0])}')
            for t in TABS:
                if t not in REF_PRICED[city[0]]:
                    f = os.path.join(d, t + '.html')
                    total -= os.path.getsize(f); os.remove(f); names.remove(f'gold-rates/gold-rate-today-in-{G.SLUG(city[0])}/{t}')
    import gold_region                       # the state pages and the India page, from the same pieces
    n, ns = gold_region.write(None if ALL else REF_STATES, None if ALL else REF_CITIES); total += n; names += ns
    G.use(G.BENCH)
    places()
    if ALL: sample(names)
    dt = os.path.join(out, 'derived.txt')
    if os.path.exists(dt): os.remove(dt)          # only the sample list above reads it
    return total, names


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {len(names)} gold pages ({n:,} bytes)')
