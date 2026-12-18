#!/usr/bin/env python3
"""The gold and silver pages, checked without a browser: the reference pages the site build writes, or every place's page after GOLD_ALL=1 python3 src/gold_pages.py and SILVER_ALL=1 python3 src/silver_pages.py.
python3 tools/goldcheck.py
One h1, unique ids, JSON-LD that parses, a canonical that is the page's own address, a title and description of a sensible length and found on no other page of that metal, no noindex, and every
internal link to a gold or silver page pointing at a place the pages cover (a city, a state or a tab of a five-tab city). The reference set links to places whose pages production prints,
so a link is checked against the list of places, not against the files on disk."""
import collections, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
import gold_data as G
import silver_data as V

STATE = {G.SLUG(x) for x in G.STATES}
METALS = {   # folder, address prefix of a place's page, the slugs of its cities, its tab pages
    'gold': dict(folder='gold-rates', prefix='gold-rate-today-in-', cities={G.SLUG(n) for n in G.ROWS if G.KIND[n] == 'city'}, five={G.SLUG(c[0]) for c in G.CITIES},
                 tabs={'index', 'price-history', 'calculator', 'invest-in-gold', 'buying-guide'}),
    'silver': dict(folder='silver-rates', prefix='silver-rate-today-in-', cities={G.SLUG(c) for c in V.MAJOR}, five={G.SLUG(c) for c in V.MAJOR},
                   tabs={'index', 'price-history', 'calculator', 'invest-in-silver', 'buying-guide'}),
}


def check_metal(m):
    folder = os.path.join(ROOT, 'pages', m['folder']); hub = '/' + m['folder']
    files = sorted(f for f in glob.glob(os.path.join(folder, '**', '*.html'), recursive=True) if not f.endswith('.check.html'))
    errs = []; titles = collections.defaultdict(list); descs = collections.defaultdict(list); h1s = collections.defaultdict(list)
    for f in files:
        rel = os.path.relpath(f, folder); s = open(f).read()
        err = lambda msg: errs.append(f'{m["folder"]}/{rel}: {msg}')
        if len(re.findall(r'<h1[ >]', s)) != 1: err('not one h1')
        dup = [i for i, c in collections.Counter(re.findall(r'\bid="([^"]+)"', s)).items() if c > 1]
        if dup: err('duplicate ids ' + ', '.join(dup[:3]))
        for mm in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            try: json.loads(mm.group(1))
            except ValueError: err('JSON-LD does not parse')
        t = re.search(r'<title>(.*?)</title>', s, re.S); d = re.search(r'name="description" content="([^"]*)"', s)
        if not t or not d: err('no title or description'); continue
        titles[t.group(1)].append(rel); descs[d.group(1)].append(rel); h1s[re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1))].append(rel)
        if len(t.group(1)) > 80: err(f'title is {len(t.group(1))} characters')
        if not 60 <= len(d.group(1)) <= 200: err(f'description is {len(d.group(1))} characters')
        if 'noindex' in s: err('noindex')
        c = re.search(r'rel="canonical" href="([^"]+)"', s)
        path = rel[:-len('index.html')] if rel.endswith('index.html') else rel[:-5]
        want = hub + ('/' + path.strip('/') if path.strip('/') else '')
        if not c or not c.group(1).endswith(want): err(f'canonical {c.group(1) if c else None} is not {want}')
        for h in set(re.findall(r'(?:href|<option value)="(' + hub + r'[^"#]*)', s)):
            p = h[len(hub):].strip('/')
            if not p or p.endswith('.html'): continue
            a = p.split('/'); slug = a[0][len(m['prefix']):] if a[0].startswith(m['prefix']) else None
            if slug is None or slug not in m['cities'] | STATE or (len(a) > 1 and (slug not in m['five'] or a[1] not in m['tabs'])): err('link to no place ' + h)
    for what, dd in (('title', titles), ('description', descs), ('h1', h1s)):
        for k, v in dd.items():
            if len(v) > 1: errs.append(f'{m["folder"]}: same {what} on {len(v)} pages: {v[0]}, {v[1]}')
    return len(files), errs


def run():
    n, errs = 0, []
    for m in METALS.values():
        a, e = check_metal(m); n += a; errs += e
    return n, errs


if __name__ == '__main__':
    n, errs = run()
    for e in errs[:40]: print('goldcheck:', e)
    if errs: print(f'goldcheck: {len(errs)} problems in {n} pages'); sys.exit(1)
    print(f'goldcheck ok: {n} gold and silver pages, each with one h1, unique ids and a unique title, description and h1, valid JSON-LD and working internal links')
