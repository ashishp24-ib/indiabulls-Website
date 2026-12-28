#!/usr/bin/env python3
"""Market list pages (/market-movers/...), one template for every list in src/markets_data.py.   python3 src/markets.py   (build.py runs it)

A page is the heading, the lists as tabs with the index dropdown beside them, one sortable table and a short explainer with its own FAQs. Built from components only.
No price feed is connected yet, so the pages are noindex (see src/markets_data.py).
Output: pages/market-movers/<slug>/index.html"""
import html, json, os, random, re, sys
from urllib.parse import quote
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, HERE)
import render as R
import shell as S
import markets_data as D
E = html.escape
BASE = '../../../'
URL = S.DOMAIN + '/market-movers/'


def trend(symbol, change):
    """A day's trend line ending up or down with the change. The path is drawn from the symbol, so it is the same on every build."""
    rnd = random.Random(symbol)
    n = 25; end = 6 if change >= 0 else 18; y = 24 - end; pts = []
    for k in range(n):
        t = k / (n - 1)
        v = y + (end - y) * t + (0 if k in (0, n - 1) else rnd.uniform(-3.5, 3.5))
        pts.append(f'{k * 64 / (n - 1):.1f},{min(22, max(2, v)):.1f}')
    d = 'up' if change >= 0 else 'down'
    return f'<svg class="ds-sparkline ds-sparkline--{d}" viewBox="0 0 64 24" role="img" aria-label="1 day trend: {d}"><polyline points="{" ".join(pts)}"/></svg>'


def moved(price, change):
    """The change in rupees and percent, as the app shows it: 62.75 (13.75%), signed and coloured."""
    rupees = price - price / (1 + change / 100)
    return S.chg(change, f'{"+" if change >= 0 else R.MINUS}{R.indian(abs(rupees), 2)} ({abs(change):.2f}%)')


def where(r):
    high, low = D.RANGE_52W[r[1]]
    return round(min(100, max(0, (r[3] - low) / (high - low) * 100)))


def bar(v):
    return f'<div class="ds-range" role="img" aria-label="Price is {v} percent of the way from the 52-week low to the high" style="--p:{v}%"><span>L</span><i></i><span>H</span></div>'


# the columns a list can ask for after the price: heading, the figure it sorts by, how it reads
COLUMNS = {
    'vol': ('Volume', lambda r: r[5], lambda v: R.indian(v)),
    'xavg': ('Vs 1W avg', lambda r: D.SURGE[r[1]], lambda v: f'{v:.1f}×'),
    'range52': ('52W range', where, bar),
    'high52': ('52W high', lambda r: D.RANGE_52W[r[1]][0], lambda v: '₹' + R.indian(v, 2)),
    'low52': ('52W low', lambda r: D.RANGE_52W[r[1]][1], lambda v: '₹' + R.indian(v, 2)),
}


def logo(name, sym):
    """The company logo, as in the Nifty 50 constituents table; the first letter if the picture does not load."""
    return (f'<span class="ds-avatar ds-avatar--sm ds-avatar--logo"><img src="https://image.ibullssecurities.com/company-logos/80/{quote(sym.lower())}.webp" alt="" width="32" height="32" loading="lazy" '
            f'onerror="this.replaceWith(document.createTextNode(\'{E(name[0])}\'))"></span>')


# the figure a list is about, on a phone, under the name: its column is a swipe away there (the table's phone-only line, as on the IPO lists)
UNDER = {'xavg': '{} usual volume', 'high52': '52W high {}', 'low52': '52W low {}'}


def under(r, c):
    k = next((k for k in c['cols'] if k in UNDER), None)
    return f'<small class="ds-phone-only">{UNDER[k].format(COLUMNS[k][2](COLUMNS[k][1](r)))}</small>' if k else ''


def row(r, c):
    name, sym, group, price, change, volume = r
    href = D.STOCK_PAGES.get(sym)
    nm = f'<a href="{href}">{E(name)}</a>' if href else f'<span>{E(name)}</span>'
    news = ' · In news' if sym in D.IN_NEWS else ''
    data = ''.join(f' data-{k}="{COLUMNS[k][1](r)}"' for k in c['cols'])
    cells = ''.join(f'<td>{COLUMNS[k][2](COLUMNS[k][1](r))}</td>' for k in c['cols'])
    return (f'<tr data-filter="{group}" data-name="{E(name)}" data-chg="{change}"{data}>'
            f'<th scope="row"><span class="ds-table-name">{logo(name, sym)}<span>{nm}<small>{E(sym)}{news}</small></span></span>{under(r, c)}</th>'
            f'<td class="ds-web-only">{trend(sym, change)}</td>'
            f'<td>₹{R.indian(price, 2)}<small>{moved(price, change)}</small></td><td class="ds-phone-only">{trend(sym, change)}</td>{cells}</tr>')


def table(c):
    key = (lambda r: r[4]) if c['by'] == 'chg' else COLUMNS[c['by']][1]
    rows = sorted(c['rows'], key=key, reverse=c['down_first'])
    order = 'descending' if c['down_first'] else 'ascending'
    th = lambda k, label, cls='': f'<th scope="col" aria-sort="{order if k == c["by"] else "none"}"{cls}><button type="button" data-key="{k}">{label}</button></th>'
    head = (th('name', 'Company') + '<th scope="col" class="ds-web-only">Trend</th>' + th('chg', 'Price (1D)') + '<th scope="col" class="ds-phone-only">Trend</th>'
            + ''.join(th(k, COLUMNS[k][0]) for k in c['cols']))
    return (f'<div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="{c["name"]}" tabindex="0"><table data-ds-sort>'
            f'<caption class="ds-sr-only">{c["name"]} on NSE: share price and change on the day</caption><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(row(r, c) for r in rows)}</tbody></table></div></div>')


def chips(c, label, ident=''):
    """The six lists as bordered chips, the current one marked. Two labels are short so that the row and the dropdown share one line on web."""
    short = {'top-gainers': 'Gainers', 'top-losers': 'Losers'}
    cur = lambda o: ' aria-current="page"' if o is c else ''
    links = ''.join(f'<a class="ds-link" href="/market-movers/{o["slug"]}"{cur(o)}>{short.get(o["slug"], o["name"])}</a>' for o in D.LISTS)
    return f'<nav class="ds-link-list ds-link-list--pills ds-link-list--scroll"{ident} aria-label="{label}">{links}</nav>'


def stuck(c):
    """The chips again, in the section bar: it slides in under the header once the first row has scrolled away. All of them show on web; a phone swipes along one row."""
    return ('<div class="ds-secbar ds-secbar--plain" data-ds-watch="#lists"><div class="ds-wrap ds-secbar-in">'
            + chips(c, 'Market lists, pinned') + '</div></div>\n')


def summary(c):
    """Today's list in one or two sentences."""
    rows = sorted(c['rows'], key=(lambda r: r[4]) if c['by'] == 'chg' else COLUMNS[c['by']][1], reverse=c['down_first'])
    first = rows[0]
    move = f'{"up" if first[4] >= 0 else "down"} {abs(first[4]):.2f}% at ₹{R.indian(first[3], 2)}'
    large = sum(1 for r in rows if r[2] in ('n50', 'next50'))
    lead = {'top-gainers': f'{first[0]} leads today\'s gainers, {move}.',
            'top-losers': f'{first[0]} leads today\'s losers, {move}.',
            'volume-shockers': f'{first[0]} has the biggest volume jump, at {D.SURGE.get(first[1], 0):.1f} times its weekly average, and is {move}.',
            'most-traded': f'{first[0]} is the most traded, with {R.indian(first[5])} shares, and is {move}.',
            '52-week-high': f'{len(rows)} shares are at or near a 52-week high. {first[0]} rose the most, {move}.',
            '52-week-low': f'{len(rows)} shares are at or near a 52-week low. {first[0]} fell the most, {move}.'}[c['slug']]
    return f'{lead} {large} of the {len(rows)} shares listed are in the Nifty 100.'


def ld(c, url):
    crumbs = [('Home', S.DOMAIN + '/'), (c['name'], url)]
    graph = [{'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': c['title'], 'description': c['desc'], 'inLanguage': 'en-IN', 'dateModified': D.ASOF_ISO, 'breadcrumb': {'@id': url + '#crumbs'}},
             {'@type': 'BreadcrumbList', '@id': url + '#crumbs', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': n, 'item': u} for k, (n, u) in enumerate(crumbs)]},
             {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in c['faqs']]}]
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)


def page(c):
    S.reset()
    stock = open(os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    url = URL + c['slug']
    hdr = S.header([('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE'), ('/indices/nifty-50', 'N', 'Nifty 50', 'NIFTY · NSE · INDEX')])
    crumbs = S.crumbs([('Home', '/'), (c['name'], None)])
    top = (f'<section id="top" aria-label="{c["name"]}"><div class="ds-price-block"><h1 class="ds-price-block-title">{c["h1"]}</h1>'
           f'<p class="ds-price-block-lead">{c["lead"]} As on {D.ASOF}.</p></div></section>\n'
           )
    cur = lambda o: ' aria-current="page"' if o is c else ''
    nav = chips(c, 'Market lists', ' id="lists"')
    pick = ('<div class="ds-field-control ds-field-control--select ds-field-control--chip"><select data-ds-chipfilter="#list-rows" autocomplete="off" aria-label="Filter by index">'
            '<option value="all" selected>All</option>' + ''.join(f'<option value="{v}">{t}</option>' for v, t in D.GROUPS) + '</select></div>')
    listing = (f'<section class="ds-section" style="--sp:var(--space-4)" id="list"><h2 class="ds-sr-only">{c["name"]} today</h2><div class="ds-section-head">{nav}{pick}</div>'
               f'<div id="list-rows">{table(c)}</div><p class="ds-asof" data-ds-empty hidden>No stocks from this index in the list.</p></section>\n')
    about = (f'<section class="ds-section" id="about"><h2>{c["name"]} today</h2><div class="ds-prose ds-prose--full"><p>{summary(c)}</p></div>'
             + ''.join(f'<div class="ds-group"><h3>{h}</h3><p class="ds-prose ds-prose--full">{t}</p></div>' for h, t in c['sections'])
             + S.links('Related:', [('/indices/nifty-50', 'Nifty 50'), ('/indices', 'All indices'), ('/ipo', 'IPOs'), ('/calculators/brokerage-calculator', 'Brokerage calculator'),
                                    ('/open-demat-account', 'Demat account')], pills=True) + '</section>\n')
    main = listing + about + S.faq_section(c['faqs'], f'{c["name"]}: FAQs')   # phones have the account button in the bottom bar: no second card
    rail = S.rail('Want to invest in stocks?', button='Open a Demat account')
    foot = S.footer(crumbs, None, None, tab('ft-2'), tab('ft-3'), None, '')
    bar = S.bottom_bar('Per executed order', '₹11', 'Open account', mirror=False)
    head = S.head(c['title'], c['desc'], url, ld(c, url), BASE, None, '', D.ASOF_ISO)
    head = head.replace('content="index, follow, max-image-preview:large, max-snippet:-1"', 'content="noindex, follow"', 1)
    assert 'content="noindex, follow"' in head, 'the robots tag has changed: these pages must stay noindex while the figures are stand-ins'
    body = S.body(BASE, hdr + stuck(c), crumbs, top, main, rail, foot, bar)
    assert 'class="ds-layout"' in body
    return head + body.replace('class="ds-layout"', 'class="ds-layout" style="--sp:var(--space-8)"', 1)


def write():
    total, names = 0, []
    for c in D.LISTS:
        p = os.path.join(ROOT, 'pages', 'market-movers', c['slug'], 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
        s = page(c); open(p, 'w').write(s); total += len(s); names.append(f'market-movers/{c["slug"]}/index')
    return total, names


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {", ".join(names)} ({n:,} bytes)')
