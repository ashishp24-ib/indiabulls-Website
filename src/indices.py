#!/usr/bin/env python3
"""Indices pages, built from the v2 design system.   python3 src/indices.py   (src/build.py runs it)

Same method as the stock pages: the previous version's generator (../Website/pages/indices/build.py) is run with its file writing switched off, so the
index values, constituents, ETFs, F&O, technicals, global markets, titles, descriptions, JSON-LD, FAQ answers and paragraph text are exactly the live
page's. This file only prints v2 markup, from components and patterns: no page-only classes, no inline style except custom properties.
Output: pages/indices/index.html (all indices), pages/indices/nifty-50/{index,technicals,fno}.html"""
import logos as LG
import html, json, os, re, sys
from urllib.parse import quote
from datetime import date, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, HERE)
import render as R
import shell as S
E = html.escape
OLD = os.path.abspath(os.path.join(ROOT, '..', 'Website', 'pages', 'indices', 'build.py'))
OLD_STOCK = os.path.abspath(os.path.join(ROOT, '..', 'Website', 'site', 'stock', 'reliance-industries-ltd', 'index.html'))
inr = R.indian
MINUS = R.MINUS
SEO = r'<p class="seo">(.*?)</p>'


NIFTY_TILE = '<span class="ds-avatar ds-avatar--lg ds-avatar--logo"><img src="../../../dist/images/nifty.png" alt="Nifty" width="44" height="44" fetchpriority="high"></span>'   # the NSE index mark (foundations/images)

def load_old():
    """Run the old generator (not its __main__) with page() and write() replaced, so each page's title, texts and JSON-LD are captured instead of written.
    It imports its own shell and technicals, whose names clash with v2 modules: those are set aside while it runs and put back after."""
    before_path, before_mods = list(sys.path), dict(sys.modules)
    for k in ('icons', 'tokens', 'lint_css', 'ds_check', 'assets', 'technicals', 'shell', 'audit', 'smoke', 'responsive', 'gallery', 'docsite', 'render'): sys.modules.pop(k, None)
    ns = {'__file__': OLD, '__name__': 'old_indices_build'}
    try:
        exec(compile(open(OLD).read(), OLD, 'exec'), ns)
        got = []
        ns['page'] = lambda depth, title, desc, url, og_title, og_desc, pd, ldj, crumbs_top, main, rail_h, crumbs_foot, **k: got.append(dict(title=title, desc=desc, url=url, og_title=og_title, og_desc=og_desc, ld=ldj, main=main)) or ''
        ns['write'] = lambda rel, s: None
        ns['build_list'](); ns['build_index'](ns['N50'])
        T = ns['tech_data']()
    finally:
        sys.path[:] = before_path
        for k in list(sys.modules):
            if k not in before_mods: sys.modules.pop(k, None)
        sys.modules.update(before_mods)
    return ns, got, T


def sg(v, d=2): return ('+' if v >= 0 else MINUS) + inr(abs(v), d)
def bold(t): return R.minus_text(t.replace('<strong>', '<b>').replace('</strong>', '</b>'))
def grab(pat, s): return re.search(pat, s, re.S).group(1)
def unesc(t): return html.unescape(t)


def compact(v):
    return f'{v / 1e7:.2f}Cr' if v >= 1e7 else f'{v / 1e5:.2f}L' if v >= 1e5 else f'{v / 1e3:.1f}K' if v >= 1e3 else str(int(v))


def dual(v):   # full Indian grouping on web, compact on phone (option-chain)
    return f'<span class="ds-dual-full">{inr(v, 0)}</span><span class="ds-dual-short">{compact(v)}</span>'


def spark(vals, up, label='1 day trend'):
    mn, mx = min(vals), max(vals); span = (mx - mn) or 1
    poly = ' '.join(f'{i / (len(vals) - 1) * 64:.1f},{2 + (mx - v) / span * 20:.1f}' for i, v in enumerate(vals))
    d = 'up' if up else 'down'
    return f'<svg class="ds-sparkline ds-sparkline--{d}" viewBox="0 0 64 24" role="img" aria-label="{label}: {d}"><polyline points="{poly}"/></svg>'


def scale(l, h, cur, nl, nh):   # component scale, index points (no currency)
    pos = max(0, min(100, (cur - l) / (h - l) * 100)) if h > l else 50
    return (f'<div class="ds-scale" style="--p:{pos:.1f}%"><div class="ds-scale-ends"><div><span>{nl}</span><b>{inr(l, 2)}</b></div><div><span>{nh}</span><b>{inr(h, 2)}</b></div></div>'
            f'<div class="ds-scale-track" aria-hidden="true"><i></i><span class="ds-scale-value">{inr(cur, 2)}</span></div></div>')


def edu_section(html_, sid, h2=None):   # the old page's teaching paragraphs as v2 prose
    h2 = h2 or grab(r'<h2>(.*?)</h2>', html_)
    return f'<section class="ds-section" id="{sid}"><h2>{h2}</h2><div class="ds-prose">' + ''.join(f'<p>{bold(p)}</p>' for p in re.findall(r'<p>(.*?)</p>', html_, re.S)) + '</div></section>\n'


def faqs_of(ldj):
    g = json.loads(ldj)['@graph']
    f = [n for n in g if n['@type'] == 'FAQPage']
    return [(q['name'], q['acceptedAnswer']['text']) for q in f[0]['mainEntity']] if f else []


def build():
    o, got, T = load_old()
    LIST, OV, TE, FO = got
    idx, INDICES, N50, ASOF, ASOF_ISO, FNO, CAT, smp, GLB, REGIONS = (o[k] for k in ('idx', 'INDICES', 'N50', 'ASOF', 'ASOF_ISO', 'FNO', 'CAT', 'smp', 'GLB', 'REGIONS'))
    TECH, MON, dshort = o['TECH'], o['MON'], o['dshort']
    S.reset()
    info, links, chg, stat = S.info, S.links, S.chg, S.stat
    r = N50; n = E(r['name']); up = r['chg'] >= 0
    dirc = 'up' if up else 'down'
    chg_txt = f'{"+" if up else MINUS}{inr(abs(r["chg"]), 2)} ({abs(r["pct"]):.2f}%)'

    # ---------------- shared chrome
    search = [(f'/indices/{x["slug"]}', x['name'][0], x['name'], f'{x["sym"]} · {x["ex"]}') for x in INDICES] + [('/stock/reliance-industries-ltd', 'R', 'Reliance Industries Ltd', 'RELIANCE · NSE')]
    header = S.header(search)
    old_stock = open(OLD_STOCK).read()
    tab_links = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>(.*?)</div>' % pid, old_stock, re.S).group(1))
    idx_links = [(f'/indices/{x["slug"]}', E(x['name'])) for x in INDICES]
    source = 'Index values are from NSE and BSE through Indiabulls Securities market data.'
    footer = lambda cr: S.footer(cr, 'Indices', idx_links, tab_links('f2'), tab_links('f3'), ASOF, source)
    bar = S.bottom_bar(f'{E(r["sym"])} · {r["ex"]}', inr(r['ltp'], 2), 'Open account')

    # ---------------- the index pages: price block, chart, page tabs, section bar
    c = smp['candles']; end = date.fromisoformat(c['1D'][-1][0][:10])
    day = lambda v: [[x[0][:10] + ' 05:30', x[1], x[2], x[3], x[4]] for x in v]   # daily and longer candles: the chart labels them by date only
    since = lambda v, days: [x for x in v if x[0][:10] >= (end - timedelta(days=days)).isoformat()]
    cand = {'1D': c['1D'], '1W': c['1W'], '1M': c['1M'], '3M': day(since(c['1Y'], 92)), '6M': day(since(c['1Y'], 183)), '1Y': day(c['1Y']),
            '3Y': day(since(c['5Y'], 3 * 365 + 1)), '5Y': day(c['5Y']), 'ALL': day([x for x in c['MAX'] if x[0] < c['5Y'][0][0]] + c['5Y'])}
    block = f'''<section id="top" aria-label="{n} value">
<div class="ds-price-block">
  <div class="ds-price-block-top">
    {NIFTY_TILE if r["name"].upper().startswith("NIFTY") else f'<span class="ds-avatar ds-avatar--lg" aria-hidden="true">{E(r["name"][0])}</span>'}
    <div class="ds-price-block-actions">
      <button class="ds-icon-button ds-icon-button--outline" type="button" aria-label="Copy link to this page" data-ds-copy="{S.DOMAIN}/indices/{r["slug"]}"><i class="ds-icon ds-icon--link" aria-hidden="true"></i></button>
      <a class="ds-icon-button ds-icon-button--outline" href="{S.LOGIN}" rel="noopener" aria-label="Set a price alert"><i class="ds-icon ds-icon--notifications" aria-hidden="true"></i></a>
      <a class="ds-icon-button ds-icon-button--outline" href="{S.LOGIN}" rel="noopener" aria-label="Add to watchlist"><i class="ds-icon ds-icon--bookmark" aria-hidden="true"></i></a>
    </div>
  </div>
  <span class="ds-price-block-sym">{E(r["sym"])} · {r["ex"]} · INDEX</span>
  <h1 class="ds-price-block-title">{n} <span>Index</span></h1>
  <div class="ds-price-block-price">
    <b class="ds-price-block-ltp" id="price" data-ds-announce="{n} value">{inr(r["ltp"], 2)}</b>
    <span class="ds-change ds-change--{dirc} ds-change--plain" id="chg">{chg_txt}</span>
    <span class="ds-price-block-per">1D</span>
  </div>
  <p class="ds-asof">Delayed prices as of {ASOF}</p>
</div>
{R.price_chart(cand, r["prev"], bare=True, cur="")}
<noscript><p class="ds-prose">Last value {inr(r["ltp"], 2)}, open {inr(r["open"], 2)}, high {inr(r["high"], 2)}, low {inr(r["low"], 2)} as of {ASOF}. Turn on JavaScript for the interactive chart.</p></noscript>
</section>
'''
    FILES = {'overview': 'index.html', 'technicals': 'technicals.html', 'fno': 'fno.html'}
    TABS = [('overview', 'Overview'), ('technicals', 'Technicals'), ('fno', 'F&amp;O')]
    H1S = {'overview': 'Index', 'technicals': 'Technical Analysis', 'fno': 'Futures &amp; Options'}
    RAIL = {'overview': f'Want to invest in the {n}?', 'technicals': f'Want to trade the {n}?', 'fno': f'Want to trade {n} F&amp;O?'}
    cta = {k: S.cta_card(RAIL[k]) for k in RAIL}
    also = lambda key: links('Also see:', [(FILES[k], t) for k, t in (('overview', f'{n} live index and stocks'), ('technicals', 'Technical analysis'), ('fno', 'Futures and options')) if k != key])

    def index_page(key, cap, main, secs):
        name = dict(TABS)[key]
        cr = [('Home', '/'), ('Indices', '/indices')] + ([(n, None)] if key == 'overview' else [(n, 'index.html'), (name, None)])
        tabs = [(FILES[k], t, k == key) for k, t in TABS]
        top = block.replace('<span>Index</span>', f'<span>{H1S[key]}</span>') + S.page_tabs(tabs, 'Index pages') + S.secbar(n, inr(r['ltp'], 2), dirc, chg_txt, tabs, secs)
        return (S.head(cap['title'], cap['desc'], cap['url'], cap['ld'], '../../../', None, '', ASOF_ISO, cap['og_title'], cap['og_desc'])
                + S.body('../../../', header, S.crumbs(cr) + '\n', top, main, S.rail(RAIL[key], button='Open free account'), footer(S.crumbs(cr)), bar))

    def name_cell(name, sub, href=None, logo=None):
        pic = ''
        if logo:
            ini = E(name[0])
            pic = (f'<span class="ds-avatar ds-avatar--sm ds-avatar--logo"><img src="https://image.ibullssecurities.com/company-logos/80/{quote(logo.lower())}.webp" alt="" width="32" height="32" loading="lazy" '
                   f'onerror="this.replaceWith(document.createTextNode(\'{ini}\'))"></span>')
        country = str(sub).rsplit(' · ', 1)[-1]
        pic = pic or (LG.flag(country, '../../../') if country in LG.FLAGS and not LG.index_symbol(name) else LG.tile(name, LG.index_symbol(name)))
        nm = f'<a class="ds-link" href="{href}">{E(name)}</a>' if href else E(name)
        return f'<span class="ds-table-name">{pic}<span>{nm}<small>{sub}</small></span></span>'

    def sort_th(k, t): return f'<th scope="col" aria-sort="none"><button type="button" data-key="{k}">{t}</button></th>'
    chart_th = '<th scope="col"><span class="ds-sr-only">Today’s chart</span></th>'
    IDX_HEAD = (f'<thead><tr>{sort_th("n", "Index")}{chart_th}{sort_th("p", "Value")}{sort_th("c", "Day change")}<th scope="col">Open</th><th scope="col">High</th>'
                '<th scope="col">Low</th><th scope="col">Prev. close</th><th scope="col">52W low</th><th scope="col">52W high</th></tr></thead>')

    def idx_row(x):
        sub = f'{E(x["sym"])} · {x["ex"]}' + (' · F&amp;O' if x['slug'] in FNO else '')
        filt = (x['ex'].lower() + ' ' + CAT.get(x['slug'], '')).strip()
        return (f'<tr data-filter="{filt}" data-n="{E(x["name"])}" data-p="{x["ltp"]}" data-c="{x["pct"]}">'
                f'<td>{name_cell(x["name"], sub, "/indices/" + x["slug"])}</td><td>{spark(smp["spark"][x["slug"]], x["chg"] >= 0)}</td>'
                f'<td>{inr(x["ltp"], 2)}<small class="ds-phone-only">{chg(x["pct"], sg(x["pct"]) + "%")}</small></td><td>{chg(x["chg"], sg(x["chg"]))}<small>{chg(x["pct"], sg(x["pct"]) + "%")}</small></td>'
                f'<td>{inr(x["open"], 2)}</td><td>{inr(x["high"], 2)}</td><td>{inr(x["low"], 2)}</td><td>{inr(x["prev"], 2)}</td><td>{inr(x["w52l"], 2)}</td><td>{inr(x["w52h"], 2)}</td></tr>')

    pages = {}
    # =========================================================== overview
    om = OV['main']
    cons = sorted(smp['constituents'], key=lambda s: -s['mcap'])
    below = (r['w52h'] - r['ltp']) / r['w52h'] * 100; above = (r['ltp'] - r['w52l']) / r['w52l'] * 100; dchg = r['ltp'] - r['prev']
    day_chg = chg(dchg, f"{sg(dchg)} ({abs(r['pct']):.2f}%)")
    perf = f'''<section class="ds-section" id="performance"><h2>{n} index performance {info("Today’s range and the 52-week range", "About index performance")}</h2>
{scale(r["low"], r["high"], r["ltp"], "Today’s low", "Today’s high")}
{scale(r["w52l"], r["w52h"], r["ltp"], "52-week low", "52-week high")}
<p class="ds-prose"><b class="ds-change--plain ds-change--down">{below:.1f}% below</b> the 52-week high · <b class="ds-change--plain ds-change--up">{above:.1f}% above</b> the 52-week low</p>
<h3>Trading details</h3>
<dl class="ds-stats ds-stats--web-3">{stat("Open", inr(r["open"], 2))}{stat("Previous close", inr(r["prev"], 2))}{stat("Day change", day_chg)}{stat("Day range (points)", inr(r["high"] - r["low"], 2))}{stat("From 52-week high", inr(r["ltp"] - r["w52h"], 2))}{stat("Stocks in index", len(cons))}</dl>
<p class="ds-asof">Index values are in points. Updated {ASOF}.</p>
{links("Learn more:", [("/blog/sensex-vs-nifty-50", "Sensex vs Nifty 50"), ("/blog/gift-nifty-market-sentiment-india", "GIFT Nifty and market sentiment")])}
</section>
'''
    csp = smp['consSpark']
    pchg = lambda s: chg(s['chg'], f"{sg(s['chg'])} ({abs(s['chgPer']):.2f}%)")
    crow = lambda s: (f'<tr><td>{name_cell(s["name"], E(s["symbol"]), logo=s["symbol"])}</td><td>{spark(csp[s["symbol"]]["vals"], s["chg"] >= 0)}</td>'
                      f'<td>₹{inr(s["ltp"], 2)}<small>{pchg(s)}</small></td><td>{inr(s["mcap"], 0)}</td><td>{E(s["sector"])}</td></tr>')
    stocks = f'''<section class="ds-section" id="stocks"><h2>{n} stocks list ({len(cons)})</h2>
<p class="ds-prose">{grab(r'id="stocks">.*?<p class="ds-sub">(.*?)</p>', om)}</p>
<div class="ds-card ds-card--flush" data-ds-more="10"><div class="ds-table" role="region" aria-label="{n} stocks" tabindex="0"><table><caption class="ds-sr-only">{n} stocks with today’s chart, price, change, market cap and sector</caption>
<thead><tr><th scope="col">Stock</th>{chart_th}<th scope="col">Mkt price (1D)</th><th scope="col">Market cap (₹ Cr)</th><th scope="col">Sector</th></tr></thead><tbody>{"".join(crow(s) for s in cons)}</tbody></table></div>
<button class="ds-card-foot" type="button" data-ds-more-btn>See more</button></div>
</section>
'''
    erow = lambda s: (f'<tr><td>{name_cell(s["name"], E(s["symbol"]))}</td><td>₹{inr(s["ltp"], 2)}<small>{pchg(s)}</small></td>'
                      f'<td>{s["ter"]:.2f}%</td><td>{inr(s["aum"], 0)}</td></tr>')
    etfs = f'''<section class="ds-section" id="etfs"><h2>{n} ETFs ({len(smp["etfs"])})</h2>
<p class="ds-prose">{grab(r'id="etfs">.*?<p class="ds-sub">(.*?)</p>', om)}</p>
<div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="{n} ETFs" tabindex="0"><table><caption class="ds-sr-only">ETFs that track the {n} with price, change, expense ratio and AUM</caption>
<thead><tr><th scope="col">ETF</th><th scope="col">Mkt price (1D)</th><th scope="col">Expense ratio</th><th scope="col">AUM (₹ Cr)</th></tr></thead><tbody>{"".join(erow(s) for s in sorted(smp["etfs"], key=lambda e: -e["aum"]))}</tbody></table></div></div>
<p class="ds-asof">Check the fund’s factsheet before you invest.</p>
</section>
'''
    about = f'''<section class="ds-section" id="about"><h2>About {n}</h2>
<div class="ds-clamp"><p>{grab(r'<span id="abtx">(.*?)</span>', om)}</p><button type="button" class="ds-link" aria-expanded="false">Read more</button></div>
<dl class="ds-stats ds-stats--web-4">{stat("Exchange", "NSE")}{stat("Symbol", E(r["sym"]))}{stat("Launched in", "1996")}{stat("Base date", "03 Nov 1995")}{stat("Base value", "1,000")}{stat("Stocks", len(cons))}{stat("Reviewed", "Twice a year")}{stat("Managed by", "NSE Indices Ltd")}<div class="ds-stat ds-stat--wide"><dt>Method</dt><dd>Free-float market capitalisation</dd></div></dl>
{links("Learn more:", [("/blog/what-are-blue-chip-stocks-and-why-they-are-popular", "What are blue chip stocks"), ("/blog/difference-between-nse-and-bse", "Difference between NSE and BSE")])}
</section>
'''
    others = [x for x in INDICES if x['slug'] != r['slug']]
    peers = f'''<section class="ds-section" id="peers"><h2>Other indices</h2>
<div class="ds-card ds-card--flush" data-ds-more="4"><div class="ds-table" role="region" aria-label="Other NSE and BSE indices" tabindex="0"><table data-ds-sort data-ds-rowlink><caption class="ds-sr-only">Other NSE and BSE indices with today’s chart, value, day change, open, high, low, previous close and 52-week low and high</caption>
{IDX_HEAD}<tbody>{"".join(idx_row(x) for x in others)}</tbody></table></div>
<button class="ds-card-foot" type="button" data-ds-more-btn>See more</button></div>
<p class="ds-asof">Index values are in points. Tap Index, Value or Day change to sort, and tap a row to open the index.</p>
{links("Also see:", [("/indices", "All indices")])}
</section>
'''
    takes = ''.join(f'<li>{bold(t)}</li>' for t in re.findall(r'<li>(.*?)</li>', grab(r'<ul class="take">(.*?)</ul>', om), re.S))
    cmp_ = links('Compare:', [(f'/indices/{s}', unesc(f'Nifty 50 vs {idx[s]["name"].replace("BSE ", "")}')) for s in ('bse-sensex', 'nifty-bank', 'nifty-midcap-100', 'nifty-next-50') if s in idx])
    takeaway = f'''<section class="ds-section" id="about-price"><h2>{n} today: key takeaways</h2>
<div class="ds-prose"><p class="ds-asof">Last updated <time datetime="{ASOF_ISO}">{ASOF}</time></p><ul>{takes}</ul><p>{bold(grab(r'<p class="seo">(.*?)</p>', om))}</p></div>
{cmp_}
</section>
'''
    steps = ''.join(f'<li><div><b>{b}</b><p>{p}</p></div></li>' for b, p in re.findall(r'<li><span class="sn">\d+</span><div><b>(.*?)</b><p>(.*?)</p></div></li>', om))
    how = f'''<section class="ds-section" id="how"><h2>How to invest in the Nifty 50</h2>
<p class="ds-prose">{grab(r'id="how">.*?<p class="ds-sub">(.*?)</p>', om)}</p>
<div class="ds-card"><ol class="ds-steps">{steps}</ol>
<aside class="ds-cta ds-cta--inline" aria-label="Open a demat account"><div><h3>Flat ₹11 brokerage</h3><p>per executed order · statutory charges apply</p></div><a class="ds-button ds-button--primary" href="{S.ONB}" rel="noopener">Open a Demat account</a></aside></div>
{links("Learn more:", [("/calculators/brokerage-calculator", "Brokerage calculator"), ("/calculators/sip-calculator", "SIP calculator"), ("/blog/what-is-diversification-in-investing", "What is diversification")])}
</section>
'''
    main = perf + stocks + etfs + about + peers + takeaway + how + S.faq_section(faqs_of(OV['ld']), f'{n} index FAQs') + also('overview')
    secs = [('performance', 'Performance'), ('stocks', 'Stocks'), ('etfs', 'ETFs'), ('about', 'About'), ('peers', 'Other indices'), ('how', 'How to invest'), ('faq', 'FAQs')]
    pages['nifty-50/index'] = index_page('overview', OV, main, secs)

    # =========================================================== technicals
    tm = TE['main']; zone = TECH._zone
    chips, panels = R.tech_panels(T['ser'], T['meters'], zone)
    summary = f'''<section class="ds-section" id="tech-summary"><h2>{n} technical summary {info("Overall view from every oscillator and moving average for the timeframe you pick: value versus each average, and the standard overbought and oversold rules", "About the technical summary")}</h2>
<div class="ds-chips" data-ds-switch role="group" aria-label="Timeframe">{chips}</div>
{panels}
<p class="ds-asof">Calculated from index candles for the chosen timeframe. Indicator signals are for information and are not investment advice.</p>
{links("Learn more:", [("/blog/price-action-trading", "Price action trading"), ("/blog/intraday-trading-strategies", "Intraday trading strategies")])}
</section>
'''
    pivots = f'''<section class="ds-section" id="pivots"><h2>{n} pivot points {info("Support and resistance levels worked out from the previous session's open, high, low and close", "About pivot points")}</h2>
{R.pivot_tables(T["pivots"], TECH.PIV_LABELS, col="Value", unit="index points")}
<p class="ds-asof">Levels use the previous session. Current value {inr(r["ltp"], 2)}. Not every method has all eleven levels.</p>
</section>
'''
    tabout = f'<section class="ds-section" id="tech-about"><h2>{n} technical analysis today</h2><p class="ds-prose">{bold(grab(SEO, tm))}</p></section>\n'
    main = summary + pivots + tabout + edu_section(grab(r'(<section class="blk" id="tech-edu">.*?</section>)', tm), 'tech-edu') + cta['technicals'] + S.faq_section(faqs_of(TE['ld']), f'{n} technical analysis FAQs') + also('technicals')
    secs = [('tech-summary', 'Summary'), ('pivots', 'Pivot points'), ('tech-about', 'About'), ('tech-edu', 'How to read'), ('faq', 'FAQs')]
    pages['nifty-50/technicals'] = index_page('technicals', TE, main, secs)

    # =========================================================== f&o
    fm = FO['main']; f = smp['fno']; pcr = f['pcr']
    put_w = f['totalPutOI'] / (f['totalPutOI'] + f['totalCallOI']) * 100
    near = f['futures'][0]
    oi = f'''<section class="ds-section" id="fno-data"><h2>{n} open interest (OI) {info("Open interest is the number of option contracts still open. Put:Call ratio is total put OI divided by total call OI", "About open interest")}</h2>
<div class="ds-card ds-card--flush" data-reveal><div class="ds-card-head"><dl class="ds-stats ds-stats--ends">{stat("Total put OI", compact(f["totalPutOI"]))}{stat("Put:Call ratio", f"{pcr:.2f}")}{stat("Total call OI", compact(f["totalCallOI"]))}</dl>
<div class="ds-bar ds-bar--split" role="img" aria-label="Put open interest {put_w:.0f} percent, call open interest {100 - put_w:.0f} percent"><i style="--v:{put_w:.2f}%"></i><i style="--v:{100 - put_w:.2f}%"></i></div></div></div>
<p class="ds-asof"><b>How to read this:</b> {grab(r'<p class="oiread"><b>How to read this:</b> (.*?)</p>', fm)}</p>
<dl class="ds-stats ds-stats--web-4">{stat("Near expiry", dshort(near["expiry"]))}{stat("Near futures", inr(near["ltp"], 2))}{stat("Premium to spot", sg(near["ltp"] - r["ltp"]))}{stat("Monthly contracts", len(f["futures"]))}</dl>
<a class="ds-link ds-link--arrow" href="/option-chain/nifty-50">{n} option chain</a>
</section>
'''
    def fut_card(x):
        prem = (x['ltp'] / r['ltp'] - 1) * 100; fc = f"{sg(x['chg'])} ({abs(x['chgPer']):.2f}%)"
        return (f'<div class="ds-contract"><div><b>{E(r["sym"])} {MON[int(x["expiry"][5:7]) - 1]} Fut</b><small>{dshort(x["expiry"])}</small></div>'
                f'<div><b>₹{inr(x["ltp"], 2)}</b><small>{chg(x["chg"], fc)}</small><small>{("+" if prem >= 0 else MINUS)}{abs(prem):.2f}% vs spot</small></div></div>')
    futures = f'<section class="ds-section" id="futures"><h2>{n} futures</h2><div class="ds-contracts">{"".join(fut_card(x) for x in f["futures"])}</div></section>\n'

    def top_row(x):
        nm = 'Call' if x['type'] == 'CE' else 'Put'
        return (f'<tr data-filter="{nm.lower()}" data-p="{x["ltp"]}" data-o="{x["oi"]}" data-v="{x["vol"]}"><td><span class="ds-dual-full">{E(r["sym"])} </span>{inr(x["strike"], 0)} {nm}<small>{dshort(x["expiry"])}</small></td>'
                f'<td>₹{inr(x["ltp"], 2)}<small>{chg(x["chgPer"], sg(x["chgPer"]) + "%")}</small></td><td>{dual(x["oi"])}<small>{chg(x["oiChgPer"], sg(x["oiChgPer"]) + "%")}</small></td><td>{dual(x["vol"])}</td></tr>')
    trs = ''.join(top_row(x) for x in sorted(f['options'], key=lambda x: -x['vol']))
    top = f'''<section class="ds-section" id="top-options"><div class="ds-section-head"><h2>Top {n} options</h2>
<div class="ds-chips" data-ds-chipfilter="#top-opts" role="group" aria-label="Filter options"><button type="button" aria-pressed="true" data-value="all">All</button><button type="button" aria-pressed="false" data-value="put">Put</button><button type="button" aria-pressed="false" data-value="call">Call</button></div></div>
<div class="ds-card ds-card--flush" id="top-opts"><div class="ds-table ds-table--compact" role="region" aria-label="Most active {n} options by volume" tabindex="0"><table data-ds-sort><caption class="ds-sr-only">Most active {n} options by volume</caption>
<thead><tr><th scope="col">Contract</th><th scope="col" aria-sort="none"><button type="button" data-key="p">Price</button></th><th scope="col" aria-sort="none"><button type="button" data-key="o">OI</button></th><th scope="col" aria-sort="descending"><button type="button" data-key="v">Volume</button></th></tr></thead><tbody>{trs}</tbody></table></div></div>
<p class="ds-asof">Prices are delayed; check the trading platform before placing orders. Futures and options carry a high risk of loss.</p>
{links("Learn more:", [("/blog/covered-call", "Covered call"), ("/blog/bull-call-spread", "Bull call spread"), ("/blog/iron-condor", "Iron condor"), ("/blog/long-straddle", "Long straddle")])}
</section>
'''
    fabout = f'<section class="ds-section" id="fno-about"><h2>About {n} futures and options</h2><p class="ds-prose">{bold(grab(SEO, fm))}</p></section>\n'
    main = oi + futures + top + fabout + edu_section(grab(r'(<section class="blk" id="fno-edu">.*?</section>)', fm), 'fno-edu') + cta['fno'] + S.faq_section(faqs_of(FO['ld']), f'{n} futures and options FAQs') + also('fno')
    secs = [('fno-data', 'Open interest'), ('futures', 'Futures'), ('top-options', 'Top options'), ('fno-about', 'About'), ('fno-edu', 'Learn'), ('faq', 'FAQs')]
    pages['nifty-50/fno'] = index_page('fno', FO, main, secs)

    # =========================================================== all indices
    lm = LIST['main']
    nse = sum(1 for x in INDICES if x['ex'] == 'NSE'); bse = len(INDICES) - nse
    cnt = lambda k: sum(1 for x in INDICES if CAT.get(x['slug']) == k)
    chip = lambda v, t, k, on=False: f'<button type="button" aria-pressed="{"true" if on else "false"}" data-value="{v}">{t} ({k})</button>'
    in_chips = (chip('all', 'All', len(INDICES), True) + chip('nse', 'NSE', nse) + chip('bse', 'BSE', bse)
                + chip('broad', 'Broad market', cnt('broad')) + chip('sectoral', 'Sectoral', cnt('sectoral')) + chip('thematic', 'Thematic', cnt('thematic')))
    gl_chips = chip('all', 'All', len(GLB), True) + ''.join(chip(k, t, sum(1 for g in GLB if g['region'] == k)) for k, t in REGIONS)
    GL_HEAD = (f'<thead><tr>{sort_th("n", "Index")}{chart_th}{sort_th("p", "Value")}{sort_th("c", "Day change")}<th scope="col">Open</th><th scope="col">High</th>'
               '<th scope="col">Low</th><th scope="col">Prev. close</th></tr></thead>')
    gl_row = lambda g, i: (f'<tr data-globe="{i}" data-filter="{g["region"]}" data-n="{E(g["indName"])}" data-p="{g["ltp"]}" data-c="{g["pChg"]}">'
                           f'<td>{name_cell(g["indName"], E(g["sym"]) + " · " + E(g["country"]))}</td><td>{spark(g["spark"], g["chg"] >= 0)}</td>'
                           f'<td>{inr(g["ltp"], 2)}<small class="ds-phone-only">{chg(g["pChg"], sg(g["pChg"]) + "%")}</small></td><td>{chg(g["chg"], sg(g["chg"]))}<small>{chg(g["pChg"], sg(g["pChg"]) + "%")}</small></td>'
                           f'<td>{inr(g["open"], 2)}</td><td>{inr(g["high"], 2)}</td><td>{inr(g["low"], 2)}</td><td>{inr(g["close"], 2)}</td></tr>')
    gd = o['globe_data']()
    for m, g in zip(gd['mk'], GLB):   # the old feed's labels, with the true minus and two decimals
        m.update(pc=f'{sg(g["pChg"])}%', v=inr(g['ltp'], 2), ch=f'{sg(g["chg"])} ({sg(g["pChg"])}%)', o=inr(g['open'], 2), h=inr(g['high'], 2), l=inr(g['low'], 2), pv=inr(g['close'], 2))
    gjson = json.dumps(gd, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    g0 = GLB[gd['sel']]; gup = sum(1 for g in GLB if g['chg'] >= 0)

    def reg_row(k, t):
        gs = [g for g in GLB if g['region'] == k]; av = sum(g['pChg'] for g in gs) / len(gs); u = sum(1 for g in gs if g['chg'] >= 0)
        return f'<button type="button" aria-pressed="false" data-value="{k}"><span>{t}</span><small>{u} up · {len(gs) - u} down</small>{chg(av, sg(av) + "%")}</button>'
    globe = f'''<div class="ds-card ds-globe" data-ds-globe data-ds-globe-chips="#gl-chips">
<div class="ds-globe-view"><canvas width="440" height="440" role="img" aria-label="Globe with {len(GLB)} stock markets: {gup} up and {len(GLB) - gup} down. The global indices table lists them."></canvas>
<p class="ds-globe-key"><span>Day</span><span class="ds-globe-key--night">Night now, market closed</span><span class="ds-globe-key--cue">Global cue to India</span></p>
<p class="ds-globe-hint">Drag to turn the globe. Tap a market for its levels.</p></div>
<div class="ds-globe-side"><div class="ds-globe-sel" aria-live="polite"><small data-g="ct">{E(g0["country"])} · {E(g0["city"])}</small><h3 data-g="n">{E(g0["indName"])}</h3>
<p class="ds-globe-val"><b data-g="v">{inr(g0["ltp"], 2)}</b><span class="ds-change ds-change--plain ds-change--{"up" if g0["chg"] >= 0 else "down"}" data-g="ch">{sg(g0["chg"])} ({sg(g0["pChg"])}%)</span></p>
<dl class="ds-stats ds-stats--web-4"><div class="ds-stat"><dt>Open</dt><dd data-g="o">{inr(g0["open"], 2)}</dd></div><div class="ds-stat"><dt>High</dt><dd data-g="h">{inr(g0["high"], 2)}</dd></div><div class="ds-stat"><dt>Low</dt><dd data-g="l">{inr(g0["low"], 2)}</dd></div><div class="ds-stat"><dt>Prev. close</dt><dd data-g="pv">{inr(g0["close"], 2)}</dd></div></dl></div>
<div class="ds-globe-regions" role="group" aria-label="Markets by region">{"".join(reg_row(k, t) for k, t in REGIONS)}</div></div>
<script type="application/json">{gjson}</script>
</div>'''
    no_match = '<p class="ds-asof" data-ds-empty hidden>No indices match this filter.</p>'
    lst = f'''<section id="top" aria-label="All indices">
<h1 class="ds-price-block-title">All Indices <span>Indian &amp; Global Today</span></h1>
<p class="ds-asof">Delayed prices as of {ASOF}</p>
</section>
<section class="ds-section" id="all-indices"><h2 class="ds-sr-only">Indian and global indices today</h2>
<div class="ds-tabs" role="tablist" aria-label="Index markets"><button type="button" role="tab" id="tab-in" aria-controls="p-in" aria-selected="true" data-value="indian">Indian indices</button><button type="button" role="tab" id="tab-gl" aria-controls="p-gl" aria-selected="false" tabindex="-1" data-value="global">Global indices</button></div>
<div role="tabpanel" id="p-in" aria-labelledby="tab-in" data-hash="indian">
<p class="ds-prose">{R.minus_text(grab(r'id="p-in".*?<p class="ds-sub">(.*?)</p>', lm))}</p>
<div class="ds-chips" data-ds-chipfilter="#in-rows" role="group" aria-label="Filter Indian indices">{in_chips}</div>
<div class="ds-card ds-card--flush" id="in-rows"><div class="ds-table" role="region" aria-label="Indian stock market indices" tabindex="0"><table data-ds-sort data-ds-rowlink><caption class="ds-sr-only">Indian stock market indices with today’s chart, value, day change, open, high, low, previous close and 52-week low and high</caption>
{IDX_HEAD}<tbody>{"".join(idx_row(x) for x in INDICES)}</tbody></table></div></div>
{no_match}
<p class="ds-asof">Index values are in points. Tap Index, Value or Day change to sort, and tap a row to open the index. Updated {ASOF}.</p>
{links("Learn more:", [("/blog/sensex-vs-nifty-50", "Sensex vs Nifty 50"), ("/blog/difference-between-nse-and-bse", "Difference between NSE and BSE")])}
</div>
<div class="ds-globe-panel" role="tabpanel" id="p-gl" aria-labelledby="tab-gl" data-hash="global">
<p class="ds-prose">{grab(r'id="p-gl".*?<p class="ds-sub">(.*?)</p>', lm)}</p>
<div class="ds-chips" data-ds-chipfilter="#gl-rows" id="gl-chips" role="group" aria-label="Filter global indices by region">{gl_chips}</div>
{globe}
<div class="ds-card ds-card--flush" id="gl-rows"><div class="ds-table" role="region" aria-label="Global stock market indices" tabindex="0"><table data-ds-sort><caption class="ds-sr-only">Global stock market indices with today’s chart, value, day change, open, high, low and previous close</caption>
{GL_HEAD}<tbody>{"".join(gl_row(g, i) for i, g in enumerate(GLB))}</tbody></table></div></div>
{no_match}
<p class="ds-asof">Values are in each market’s own points; tap a row to find it on the globe.</p>
</div>
</section>
'''
    edu = grab(r'<div class="edu">(.*?)</div>', lm)
    lst += (f'<section class="ds-section" id="about-indices"><h2>What are stock market indices?</h2><div class="ds-prose">' + ''.join(f'<p>{bold(p)}</p>' for p in re.findall(r'<p>(.*?)</p>', edu, re.S)) + '</div>\n'
            + links('Learn more:', [('/blog/what-is-diversification-in-investing', 'What is diversification'), ('/calculators/sip-calculator', 'SIP calculator')]) + '</section>\n'
            + S.faq_section(faqs_of(LIST['ld']), 'Indices FAQs') + links('Also see:', [('/indices/nifty-50', 'Nifty 50 today'), ('/stock', 'Stocks')]))
    cr = [('Home', '/'), ('Indices', None)]
    pages['index'] = (S.head(LIST['title'], LIST['desc'], LIST['url'], LIST['ld'], '../../', None, '', ASOF_ISO, LIST['og_title'], LIST['og_desc'])
                      + S.body('../../', header, S.crumbs(cr) + '\n', '', lst, None, footer(S.crumbs(cr)), S.bottom_bar('NIFTY · NSE', inr(N50['ltp'], 2), 'Open account')))
    return pages


def write():
    out = os.path.join(ROOT, 'pages', 'indices'); n = 0
    pages = build()
    for name, page in pages.items():
        p = os.path.join(out, name + '.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(page); n += len(page)
    return n, sorted(pages)


if __name__ == '__main__':
    n, names = write()
    print(f'pages/indices/: {", ".join(names)} ({n:,} bytes)')
