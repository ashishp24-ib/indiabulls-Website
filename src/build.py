#!/usr/bin/env python3
"""Stock overview page, built from the v2 design system.   python3 src/build.py   (build.py runs it)

Content and numbers come from the previous version's generator (../Website/pages/stock-details/build.py, run up to its data step, never its output),
so the quote, ratios, returns, financials, shareholding, FAQ answers and JSON-LD are the same as the live page. This file only prints v2 markup.
Page rule: built from components and patterns only, no page-only classes, no inline style except custom properties.
Output: pages/stock/reliance-industries-ltd/index.html"""
import logos as LG
import glob, html, json, os, random, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import render as R
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shell as S
E = html.escape
OLD = os.path.abspath(os.path.join(ROOT, '..', 'Website', 'pages', 'stock-details')) + '/'


def load_old():
    """Run the old generator up to its data step. It imports its own tools (icons, shell, technicals) whose names clash with v2's tools, so
    v2's modules are set aside while it runs and put back after."""
    src = open(OLD + 'build.py').read().split('\n')
    end = next(i for i, l in enumerate(src) if l.startswith('ico_search='))
    # the per-page texts (FAQs, how-to-read paragraphs, titles, descriptions) are written further down the old file, after its HTML step; they only read data
    t0 = next(i for i, l in enumerate(src) if l.startswith('ABOVE=M1')); t1 = next(i for i, l in enumerate(src) if l.startswith('ORDER=['))
    before_path, before_mods = list(sys.path), dict(sys.modules)
    for k in ('icons', 'tokens', 'lint_css', 'ds_check', 'assets', 'technicals', 'shell', 'audit', 'smoke', 'responsive', 'gallery', 'docsite'): sys.modules.pop(k, None)
    ns = {'__file__': OLD + 'build.py', '__name__': 'old_stock_build'}
    try:
        exec(compile('\n'.join(src[:end]), OLD + 'build.py', 'exec'), ns)
        exec(compile('\n' * t0 + '\n'.join(src[t0:t1]), OLD + 'build.py', 'exec'), ns)
    finally:
        sys.path[:] = before_path
        for k in list(sys.modules):
            if k not in before_mods: sys.modules.pop(k, None)
        sys.modules.update(before_mods)
    return ns


def build():
    o = load_old()
    ltp, prev, op, hi, lo, vol, up, pct, asof = (o[k] for k in ('ltp', 'prev', 'o', 'hi', 'lo', 'vol', 'up', 'pct', 'asof'))
    cand = o['cand']; EX = o['EX']; fd = o['fd']; ps = o['ps']; peers = o['peers']; SH = o['SH']; SHELL = o['SHELL']
    inr = R.indian
    iso = o['ts'].replace(' ', 'T')[:16] + ':00+05:30'
    # 6M and 5Y: derived from the real 1-year and all-time series (as the old page did), not made up
    cand = dict(cand)
    cand['6M'] = [r for r in cand['1Y'] if r[0][:10] >= '2026-06-04']
    cand['5Y'] = [r for r in cand['ALL'] if r[0][:10] >= '2021-12-04']
    S.reset()
    nid, info, links, chg, stat = S.nid, S.info, S.links, S.chg, S.stat

    def sgn_pct(v, d=1): return ('+' if v >= 0 else R.MINUS) + f'{abs(v):.{d}f}%'

    # ---------------- head
    title, desc, LD = o['title'], o['desc'], o['LD']
    make_head = lambda title, desc, url, ld: S.head(title, desc, url, ld, '../../../', 'https://www.indiabullssecurities.com/og/stock/reliance-industries-ltd.png', 'Reliance Industries share price on Indiabulls Securities', iso)
    # ---------------- header, breadcrumbs, price block, chart
    header = S.header([(f'/stock/{p["slug"]}', p['symbol'][0], p['compName'], f'{p["symbol"]} · NSE') for p in [{'slug': 'reliance-industries-ltd', 'symbol': 'RELIANCE', 'compName': 'Reliance Industries'}] + peers])
    crumbs = S.crumbs([('Home', '/'), ('Stocks', '/stock'), ('Reliance Industries', None)]) + '\n'
    dirc = 'down' if not up else 'up'
    chg_txt = f'{"+" if up else R.MINUS}{abs(o["chg"]):.2f} ({abs(pct):.2f}%)'
    block = f'''<section id="top" aria-label="Reliance Industries price">
<div class="ds-price-block">
  <div class="ds-price-block-top">
    <span class="ds-avatar ds-avatar--lg ds-avatar--logo"><img src="https://image.ibullssecurities.com/company-logos/80/reliance.webp" alt="Reliance Industries logo" width="44" height="44" fetchpriority="high" decoding="async" onerror="this.replaceWith(document.createTextNode('R'))"></span>
    <div class="ds-price-block-actions">
      <button class="ds-icon-button ds-icon-button--outline" type="button" aria-label="Copy link to this page" data-ds-copy="https://www.indiabullssecurities.com/stock/reliance-industries-ltd"><i class="ds-icon ds-icon--link" aria-hidden="true"></i></button>
      <a class="ds-icon-button ds-icon-button--outline" href="https://login.indiabullssecurities.com" rel="noopener" aria-label="Set a price alert"><i class="ds-icon ds-icon--notifications" aria-hidden="true"></i></a>
      <a class="ds-icon-button ds-icon-button--outline" href="https://login.indiabullssecurities.com" rel="noopener" aria-label="Add to watchlist"><i class="ds-icon ds-icon--bookmark" aria-hidden="true"></i></a>
    </div>
  </div>
  <button class="ds-price-block-sym" type="button" aria-label="Switch exchange between NSE and BSE" data-ds-cycle="RELIANCE · NSE|RELIANCE · BSE">RELIANCE · NSE<i class="ds-icon ds-icon--unfold-more" aria-hidden="true"></i></button>
  <h1 class="ds-price-block-title">Reliance Industries <span>Share Price</span></h1>
  <div class="ds-price-block-price">
    <b class="ds-price-block-ltp" id="price" data-ds-announce="Reliance Industries price">₹{inr(ltp, 2)}</b>
    <span class="ds-change ds-change--{dirc} ds-change--plain" id="chg">{chg_txt}</span>
    <span class="ds-price-block-per">1D</span>
  </div>
  <p class="ds-asof">Delayed prices as of {asof}</p>
</div>
{R.price_chart(cand, prev, bare=True)}
<noscript><p class="ds-prose">Last price ₹{inr(ltp, 2)}, open {inr(op, 2)}, high {inr(hi, 2)}, low {inr(lo, 2)} as of {asof}. Turn on JavaScript for the interactive chart.</p></noscript>
</section>
'''
    sections = [('performance', 'Performance'), ('depth', 'Market depth'), ('fundamentals', 'Fundamentals'), ('financials', 'Financials'), ('shareholding', 'Shareholding'),
                ('about', 'About'), ('mf', 'Mutual funds'), ('peers', 'Peers'), ('how', 'How to buy'), ('faq', 'FAQs')]
    def make_secbar(key, sections):
        return S.secbar('Reliance', '₹' + inr(ltp, 2), dirc, chg_txt, [(FILES[k], t, k == key) for k, t in TABS], sections)

    # ---------------- performance
    def scale(l, h, cur, nl, nh):
        pos = max(0, min(100, (cur - l) / (h - l) * 100)) if h > l else 50
        return (f'<div class="ds-scale" style="--p:{pos:.1f}%"><div class="ds-scale-ends"><div><span>{nl}</span><b>{inr(l, 2)}</b></div><div><span>{nh}</span><b>{inr(h, 2)}</b></div></div>'
                f'<div class="ds-scale-track" aria-hidden="true"><i></i><span class="ds-scale-value">₹{inr(cur, 2)}</span></div></div>')
    w52h, w52l = o['w52h'], o['w52l']
    below = abs((ltp / w52h - 1) * 100); above = (ltp / w52l - 1) * 100
    circ = EX['circuit']
    rets = o['rets']
    perf = f'''<section class="ds-section" id="performance"><h2>Reliance share price performance {info("Today's range, the 52-week range and volume", "About share price performance")}</h2>
{scale(lo, hi, ltp, "Today’s low", "Today’s high")}
{scale(w52l, w52h, ltp, "52-week low", "52-week high")}
<p class="ds-prose"><b class="ds-change--plain ds-change--down">{below:.1f}% below</b> the 52-week high · <b class="ds-change--plain ds-change--up">{above:.1f}% above</b> the 52-week low</p>
<h3>Trading details</h3>
<dl class="ds-stats ds-stats--web-3">{stat("Open price", inr(op, 2))}{stat("Previous close", inr(prev, 2))}{stat("Day change", chg(o["chg"], f"{'+' if up else R.MINUS}{abs(o['chg']):.2f} ({abs(pct):.2f}%)"))}{stat("Volume today", inr(vol, 0))}{stat("Lower circuit", inr(circ["lower"], 2))}{stat("Upper circuit", inr(circ["upper"], 2))}</dl>
<h3>Returns <small class="ds-asof">to latest price</small></h3>
<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-7">{"".join(stat(k, chg(v, sgn_pct(v))) for k, v in rets)}</dl>
<p class="ds-asof">Returns show the price change over each period up to the latest price. Updated {asof}. Lower and upper circuit limits are sample values until the exchange feed is connected.</p>
{links("Learn more:", [("/blog/understanding-stock-market-circuit-breakers", "Stock market circuit breakers explained"), ("/blog/candlestick-patterns-for-traders", "Candlestick patterns for traders")])}
</section>
'''
    # ---------------- depth (sample values: no depth feed)
    dp = EX['depth']; tb, ta = dp['bidTotal'], dp['askTotal']; bp = tb / (tb + ta) * 100
    mxq = max([q for _, q in dp['bid']] + [q for _, q in dp['ask']])
    drows = ''.join(f'<tr><td>{inr(b[0], 2)}</td><td class="ds-table-bar" style="--v:{b[1] / mxq * 100:.0f}%">{inr(b[1], 0)}</td><td>{inr(a[0], 2)}</td><td class="ds-table-bar ds-table-bar--down" style="--v:{a[1] / mxq * 100:.0f}%">{inr(a[1], 0)}</td></tr>' for b, a in zip(dp['bid'], dp['ask']))
    depth = f'''<section class="ds-section" id="depth"><h2>Reliance market depth</h2>
<div class="ds-card ds-card--flush" data-reveal>
<div class="ds-card-head"><dl class="ds-stats ds-stats--ends">{stat("Buy orders", f"{bp:.2f}%")}{stat("Sell orders", f"{100 - bp:.2f}%")}</dl>
<div class="ds-bar ds-bar--split" role="img" aria-label="Buy orders {bp:.0f} percent, sell orders {100 - bp:.0f} percent"><i style="--v:{bp:.2f}%"></i><i style="--v:{100 - bp:.2f}%"></i></div></div>
<div class="ds-table ds-table--depth" role="region" aria-label="Top five bid and ask prices with quantities" tabindex="0">
<table><caption class="ds-sr-only">Top five bid and ask prices with quantities</caption><thead><tr><th scope="col">Bid price</th><th scope="col">Qty</th><th scope="col">Ask price</th><th scope="col">Qty</th></tr></thead>
<tbody>{drows}</tbody><tfoot><tr><th scope="row">Bid total</th><td>{inr(tb, 0)}</td><th scope="row">Ask total</th><td>{inr(ta, 0)}</td></tr></tfoot></table></div></div>
<p class="ds-asof">Updated {asof} · Sample values: there is no depth feed yet</p>
</section>
'''
    # ---------------- fundamentals
    mcap, pe, pb, eps, bv, de, yrs = o['mcap'], o['pe'], o['pb'], o['eps'], o['bv'], o['de'], o['yrs']
    fy = f'FY{str(yrs[-1])[2:]}'; divs = o['divs']
    def kv(k, v, tip): return f'<div class="ds-stat"><dt>{k} {info(tip, "What is " + k + "?")}</dt><dd>{v}</dd></div>'
    fund = [kv('Market cap', f'₹{inr(mcap, 0)} Cr', 'Total value of all shares: price multiplied by shares outstanding.'),
            kv('ROE', f"{fd['roe']:.2f}%", 'Profit earned for every rupee of shareholder equity.'),
            kv('P/E ratio (TTM)', f'{pe:.2f}', 'Price divided by earnings per share of the last 12 months.'),
            kv('EPS (TTM)', f'{eps:.2f}', 'Net profit per share of the last 12 months.'),
            kv('P/B ratio', f'{pb:.2f}', 'Price divided by book value per share.'),
            kv('Dividend yield', f"{fd['divYield']:.2f}%", 'Annual dividend as a percentage of price.'),
            kv('Industry P/E', f"{fd['indPe']:.2f}", 'Average P/E of stocks in the same industry.'),
            kv('Book value', f'{bv:.2f}', f'Consolidated net worth per share ({fy}).'),
            kv('Debt to equity', f'{de:.2f}', f'Total debt divided by shareholder equity (consolidated, {fy}).'),
            kv('Face value', f"{fd['faceValue']}", 'Nominal value of one share on the books.')]
    gap = (pe / fd['indPe'] - 1) * 100
    def qc(k, head, sub, rows):   # the reading first, one short note, then the two numbers behind it as bars
        mx = max(v for _, v, _ in rows) or 1
        bars = ''.join(f'<span><em>{a}</em><b>{t}</b><span class="ds-bar" style="--v:{v / mx * 100:.0f}%"><i></i></span></span>' for a, v, t in rows)
        return (f'<div class="ds-stat"><dt>{k}</dt><dd>{head}<small>{sub}</small>'
                f'<span class="ds-stat-compare" role="img" aria-label="{", ".join(f"{a} {t}" for a, _, t in rows)}">{bars}</span></dd></div>')
    pe_head = f"{abs(gap):.0f}% {'above' if gap > 0 else 'below'} industry"
    pe_sub = "P/E, last 12 months"
    fyl = lambda y: f"FY{str(y)[2:]}"
    pe_rows = [("Reliance", pe, f"{pe:.2f}"), ("Industry", fd['indPe'], f"{fd['indPe']:.2f}")]
    div_rows = [(fyl(divs[0][0]), divs[0][1], f"₹{divs[0][1]:g}"), (fyl(divs[1][0]), divs[1][1], f"₹{divs[1][1]:g}")]
    de_rows = [("Debt", de, f"{de:.2f}"), ("Equity", 1, "1.00")]
    div_head = f"₹{divs[0][1]:g} per share"
    div_sub = f"{fd['divYield']:.2f}% yield, {fy}"
    fundamentals = f'''<section class="ds-section" id="fundamentals"><h2>Reliance fundamentals {info("Valuation and return ratios worked out from the latest price and reported results", "About fundamentals")}</h2>
<dl class="ds-stats ds-stats--web-5">{"".join(fund)}</dl>
<h3>Quick read</h3>
<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--phone-1 ds-stats--web-3" data-reveal>{qc("P/E ratio", pe_head, pe_sub, pe_rows)}{qc("Dividend", div_head, div_sub, div_rows)}{qc("Debt to equity", f"{de:.2f}× equity", f"Consolidated, {fy}", de_rows)}</dl>
<p class="ds-asof">Ratios use the last traded price. Book value and debt to equity are consolidated, {fy}. Data from Indiabulls Securities market data. Updated {asof}.</p>
{links("Learn more:", [("/blog/value-vs-growth-stocks", "Value vs growth stocks"), ("/blog/dividend-investing-explained", "Dividend investing explained")])}
</section>
'''
    # ---------------- financials
    rev, pro, g1, cg = o['rev'], o['pro'], o['g1'], o['cg']
    fin_in = {'y': {'l': o['FIN']['l'], 'rev': rev, 'profit': pro}}
    def tbl(title, rows, years):
        head = ''.join(f'<th scope="col">FY{str(y)[2:]}</th>' for y in years)
        body = ''.join(f'<tr><td>{E(n)}</td>' + ''.join(f'<td>{R.minus_text(o["num"](g(y)))}</td>' for y in years) + '</tr>' for n, g in rows)
        return (f'<div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="{title}" tabindex="0"><table><caption class="ds-sr-only">{title}, consolidated, rupees crore</caption>'
                f'<thead><tr><th scope="col">₹ Cr</th>{head}</tr></thead><tbody>{body}</tbody></table></div></div>')
    ydesc = o['yrs_d']
    panels = [('pl', 'Profit and loss', o['pl']), ('bs', 'Balance sheet', o['bsr']), ('cf', 'Cash flow', o['cfr'])]
    tabs = '<div class="ds-tabs" role="tablist" aria-label="Financial statement">' + ''.join(
        '<button role="tab" id="fin-t-%s" aria-selected="%s" aria-controls="fin-p-%s"%s data-value="%s">%s</button>' % (k, 'true' if i == 0 else 'false', k, '' if i == 0 else ' tabindex="-1"', k, t) for i, (k, t, _) in enumerate(panels)) + '</div>'
    pan = ''.join(f'<div role="tabpanel" id="fin-p-{k}" aria-labelledby="fin-t-{k}" tabindex="0">{tbl(t, rows, ydesc)}</div>' for k, t, rows in panels)
    growth = lambda a, f: chg(f(a), sgn_pct(f(a)))
    financials = f'''<section class="ds-section" id="financials"><h2>Reliance financial performance</h2>
<div class="ds-card" data-reveal>{R.fin_chart(fin_in)}
<p class="ds-card-part ds-bar-chart-foot">3-year CAGR, {o["FIN"]["l"][0]} to {fy}<span>Revenue {growth(rev, cg)}</span><span>Profit {growth(pro, cg)}</span></p></div>
<details class="ds-accordion ds-accordion--card"><summary><span>All financials<small>Profit and loss, balance sheet, cash flow</small></span></summary><div class="ds-accordion-body">{tabs}{pan}</div></details>
<p class="ds-asof">Select a year to see its figures. Consolidated, ₹ Cr, financial years ending March. Latest year: {fy}. Margins are on net sales; EPS is diluted. Minority interest and other items bridge profit before tax, less tax, to reported net profit.</p>
</section>
'''
    # ---------------- shareholding
    NM = {'Indian Promoters and Groups': ('Promoters', 3), 'Foreign Promoters and Groups': ('Foreign promoters', 3), 'Domestic Institutions': ('DII', 4), 'Foreign Institutions': ('FII', 1), 'Non-Promoter Non-Institutions': ('Public', 2)}
    chips = ''.join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" aria-controls="sh-{i}" data-value="{E(x["q"])}">{E(x["q"])}</button>' for i, x in enumerate(SH[:5]))
    panels_sh = ''
    for i, x in enumerate(SH[:5]):
        cu = x['h']; pv = SH[i + 1]['h'] if i + 1 < len(SH) else None
        top = max(range(len(cu)), key=lambda k: cu[k][1]); off = 0; arcs = ''; rows = ''; names = []
        for k, (nm, v) in enumerate(cu):
            if not v > 0: off += v; continue
            lab, sn = NM.get(nm, (nm, 1)); ln = max(0, v - 0.9)
            arcs += f'<circle class="ds-donut-slice ds-donut-slice--{sn}" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:{ln:.2f};--o:{off:.2f}"/>'
            off += v
            d = (v - pv[k][1]) if pv else None
            if d is None: pill = ''
            elif d > 0.004: pill = f'<span class="ds-change ds-change--up">+{d:.2f}%</span>'
            elif d < -0.004: pill = f'<span class="ds-change ds-change--down">{R.MINUS}{abs(d):.2f}%</span>'
            else: pill = '<span class="ds-change ds-change--flat">0.00%</span>'
            rows += f'<li class="ds-legend--{sn}"><span class="ds-legend-name">{lab}</span><b class="ds-legend-value">{v:.2f}%</b>{pill}<span class="ds-bar" aria-hidden="true" style="--v:{v:.2f}%"><i></i></span></li>'
            names.append(f'{lab} {v:.2f}%')
        tl = NM.get(cu[top][0], (cu[top][0], 1))[0]; tn = cu[top][1]
        panels_sh += (f'<div id="sh-{i}"{"" if i == 0 else " hidden"}><div class="ds-card ds-legend-card" data-ds-linked data-reveal>'
                      f'<div class="ds-donut ds-donut--lg" role="img" aria-label="{E(", ".join(names))}"><svg viewBox="0 0 36 36" aria-hidden="true"><circle class="ds-donut-track" cx="18" cy="18" r="15.9155" pathLength="100"/>{arcs}</svg>'
                      f'<div class="ds-donut-label"><b>{tn:.1f}%</b><span>{tl}</span></div></div><ul class="ds-legend">{rows}</ul></div>'
                      f'<p class="ds-asof">Quarter ended {E(x["q"])} · Data as per latest exchange filings.</p></div>')
    shareholding = f'''<section class="ds-section" id="shareholding"><h2>Reliance shareholding pattern</h2>
<div class="ds-chips" data-ds-switch role="group" aria-label="Quarter">{chips}</div>
{panels_sh}
<p class="ds-asof">DII and FII split is a sample: the filing gives one figure for non-promoter institutions.</p>
{links("Learn more:", [("/blog/fii-vs-dii-indian-market", "FII vs DII and the Indian market")])}
</section>
'''
    # ---------------- about, mutual funds, peers
    about = f'''<section class="ds-section" id="about"><h2>About Reliance Industries</h2>
<div class="ds-clamp"><p>{E(o["about_txt"], quote=False)}</p><button type="button" class="ds-link" aria-expanded="false">Read more</button></div>
<dl class="ds-stats ds-stats--web-4">{stat("CEO/MD", "Mukesh D Ambani")}{stat("Founded in", "1973")}{stat("NSE symbol", "RELIANCE")}{stat("Industry", "Refineries")}{stat("BSE code", "500325")}{stat("ISIN", "INE002A01018")}<div class="ds-stat ds-stat--wide"><dt>Auditors</dt><dd>Deloitte Haskins &amp; Sells LLP<br>Chaturvedi &amp; Shah LLP</dd></div></dl>
{links("Learn more:", [("/blog/what-are-blue-chip-stocks-and-why-they-are-popular", "What are blue chip stocks"), ("/blog/difference-between-nse-and-bse", "Difference between NSE and BSE")])}
</section>
'''
    mf = EX.get('mf') or []
    mfrows = ''.join(f'<tr><td><span class="ds-table-name">{LG.tile(f["name"])}<span>{E(f["name"])}</span></span></td><td>{f["aum"]:.2f}</td></tr>' for f in mf)
    mfs = (f'''<section class="ds-section" id="mf"><h2>Mutual funds holding Reliance ({len(mf)})</h2>
<div class="ds-card ds-card--flush" data-ds-more="4"><div class="ds-table" role="region" aria-label="Mutual funds that hold Reliance Industries" tabindex="0"><table><caption class="ds-sr-only">Mutual funds that hold Reliance Industries</caption><thead><tr><th scope="col">Fund name</th><th scope="col">AUM %</th></tr></thead><tbody>{mfrows}</tbody></table></div>
<button class="ds-card-foot" type="button" data-ds-more-btn>See more</button></div></section>
''' if mf else '')
    import hashlib
    def spark(p):
        rnd = random.Random(int(hashlib.md5(p['symbol'].encode()).hexdigest()[:8], 16))
        pts = SHELL.day_path(p['openPrice'], p['highPrice'], p['lowPrice'], p['ltp'], rnd); mn, mx = min(pts), max(pts); span = (mx - mn) or 1
        poly = ' '.join(f'{i / (len(pts) - 1) * 64:.1f},{2 + (mx - v) / span * 20:.1f}' for i, v in enumerate(pts))
        d = 'up' if p['chg'] >= 0 else 'down'
        return f'<svg class="ds-sparkline ds-sparkline--{d}" viewBox="0 0 64 24" role="img" aria-label="1 day trend: {d}"><polyline points="{poly}"/></svg>'
    def prow(p):
        x = EX.get('peers', {}).get(p['symbol']) or {}
        f2 = lambda v: '–' if v is None else f'{v:.2f}'
        pos = max(0, min(100, (p['ltp'] - p['week52Low']) / (p['week52High'] - p['week52Low']) * 100))
        nm = p['compName'].replace(' Ltd', '').replace(' Limited', '')
        c = p['chgPer']; sign = '+' if p['chg'] >= 0 else R.MINUS
        ch = chg(p['chg'], f"{sign}{abs(p['chg']):.2f} ({abs(c):.2f}%)")
        ini = E(p['symbol'][0])
        return (f'<tr><td><span class="ds-table-name"><span class="ds-avatar ds-avatar--sm ds-avatar--logo"><img src="{p["logoUrl"]}" alt="" width="32" height="32" loading="lazy" onerror="this.replaceWith(document.createTextNode(\'{ini}\'))"></span>'
                f'<span><a class="ds-link" href="/stock/{p["slug"]}">{E(nm)}</a><small>{E(p["symbol"])}</small></span></span></td><td>{spark(p)}</td>'
                f'<td>₹{inr(p["ltp"], 2)}<small>{ch}</small></td>'
                f'<td><div class="ds-range" role="img" aria-label="Price is {pos:.0f} percent of the way from the 52-week low to the high" style="--p:{pos:.0f}%"><span>L</span><i></i><span>H</span></div></td>'
                f'<td>{inr(p["mCap"], 2)}</td><td>{f2(x.get("pe"))}</td><td>{f2(x.get("pb"))}</td></tr>')
    peers_s = f'''<section class="ds-section" id="peers"><h2>Stocks similar to Reliance</h2>
<div class="ds-card ds-card--flush" data-ds-more="4"><div class="ds-table" role="region" aria-label="Stocks similar to Reliance Industries" tabindex="0"><table><caption class="ds-sr-only">Stocks similar to Reliance Industries with today’s chart, price, 52-week range and market cap</caption>
<thead><tr><th scope="col">Stock</th><th scope="col"><span class="ds-sr-only">Today’s chart</span></th><th scope="col">Mkt price (1D)</th><th scope="col">52-week range</th><th scope="col">Market cap (Cr)</th><th scope="col">P/E ratio</th><th scope="col">P/B ratio</th></tr></thead>
<tbody>{"".join(prow(p) for p in peers)}</tbody></table></div>
<button class="ds-card-foot" type="button" data-ds-more-btn>See more</button></div>
<p class="ds-asof">Today’s chart is a sample path through each stock’s open, high, low and last price until the intraday feed is connected.</p></section>
'''
    # ---------------- takeaways, how to buy, FAQ
    bold = lambda t: R.minus_text(t.replace('<strong>', '<b>').replace('</strong>', '</b>'))
    takes = ''.join(f'<li>{bold(t)}</li>' for t in o['takeaways'])
    cmp_ = links('Compare:', [(f'/stock/{p["slug"]}', f'Reliance vs {p["symbol"]}') for p in peers[:5]])
    takeaway = f'''<section class="ds-section" id="about-price"><h2>Reliance Industries share price today: key takeaways</h2>
<div class="ds-prose"><p class="ds-asof">Last updated <time datetime="{iso}">{asof}</time></p><ul>{takes}</ul><p>{bold(o["summary_txt"])}</p></div>
{cmp_}
</section>
'''
    steps = ''.join(f'<li><div><b>{E(a)}</b><p>{E(c)}</p></div></li>' for a, c in o['steps'])
    how = f'''<section class="ds-section" id="how"><h2>How to buy Reliance Industries shares</h2>
<p class="ds-prose">Five steps with Indiabulls Securities. Brokerage is a flat ₹11 per executed order; statutory charges apply.</p>
<div class="ds-card"><ol class="ds-steps">{steps}</ol>
<aside class="ds-cta ds-cta--inline" aria-label="Open a demat account"><div><h3>Flat \u20b911 brokerage</h3><p>per executed order · statutory charges apply</p></div><a class="ds-button ds-button--primary" href="https://stocks-onboarding.indiabullssecurities.com" rel="noopener">Open a Demat account</a></aside></div>
{links("Learn more:", [("/calculators/brokerage-calculator", "Brokerage calculator"), ("/calculators/sip-calculator", "SIP calculator"), ("/blog/what-are-different-types-of-stocks", "Types of stocks")])}
</section>
'''
    faq = ''.join(f'<details class="ds-accordion" name="faq"{" open" if i == 0 else ""}><summary>{E(q)}</summary><div class="ds-accordion-body"><p>{E(a)}</p></div></details>' for i, (q, a) in enumerate(o['faqs']))
    faq_s = f'<section class="ds-section" id="faq"><h2>Reliance Industries share price FAQs</h2><div>{faq}</div></section>\n'
    # ---------------- rail, footer, bottom bar
    rail = S.rail('Want to invest in this stock?')
    old_html = open(os.path.abspath(OLD + '../../site/stock/reliance-industries-ltd/index.html')).read()
    def tab_links(pid): return re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>(.*?)</div>' % pid, old_html, re.S).group(1))
    sim = [(f'/stock/{p["slug"]}', E(p['compName'])) for p in peers]
    footer = S.footer(S.crumbs([('Home', '/'), ('Stocks', '/stock'), ('Reliance Industries', None)]), 'Similar stocks', sim, tab_links('f2'), tab_links('f3'), asof,
                      'Price history, fundamentals and shareholding are sourced from Indiabulls Securities market data and exchange filings.')
    bar = S.bottom_bar('RELIANCE · NSE', '₹' + inr(ltp, 2))
    BASE = 'https://www.indiabullssecurities.com/stock/reliance-industries-ltd'
    PG = o['PAGES']
    FILES = {'overview': 'index.html', 'technicals': 'technicals.html', 'fno': 'fno.html', 'news': 'news.html', 'events': 'events.html'}
    TABS = [('overview', 'Overview'), ('technicals', 'Technicals'), ('fno', 'F&amp;O'), ('news', 'News'), ('events', 'Events')]
    url_of = lambda k: BASE if k == 'overview' else f'{BASE}/{k}'
    also = links('Also see:', [(FILES[k], t) for k, (u, t) in o['TABLINKS'].items() if k in FILES and k != 'overview'])
    main = ''.join([perf, depth, fundamentals, financials, shareholding, about, mfs, peers_s, takeaway, how, faq_s, also])

    def page_tabs(key):
        return S.page_tabs([(FILES[k], t, k == key) for k, t in TABS], 'Stock pages')

    def ld_for(key, name, faq):
        """The old page's JSON-LD, adjusted per page (own URL, breadcrumb step, FAQ of this page only)."""
        L = json.loads(LD); u = url_of(key); t = PG[key]['title']; d = PG[key]['desc']
        for node in L['@graph']:
            if node['@type'] == 'BreadcrumbList' and key != 'overview':
                node['itemListElement'].append({'@type': 'ListItem', 'position': 4, 'name': name, 'item': u})
            if node['@type'] == 'WebPage': node['url'] = u; node['name'] = t; node['@id'] = u + '#webpage'; node['description'] = d
        L['@graph'] = [x for x in L['@graph'] if x['@type'] != 'FAQPage']
        if faq: L['@graph'].append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]})
        return json.dumps(L, ensure_ascii=False, indent=1)

    faq_section = S.faq_section

    def assemble(key, main_html, secs, name, h1s, faq):
        t = PG[key]['title']; d = PG[key]['desc']
        body = S.body('../../../', header, crumbs, block.replace('<span>Share Price</span>', '<span>' + h1s + '</span>') + page_tabs(key) + make_secbar(key, secs), main_html, rail, footer, bar)
        if key != 'overview':
            body = body.replace('<li><span aria-current="page">Reliance Industries</span></li>', f'<li><a href="index.html">Reliance Industries</a></li><li><span aria-current="page">{name}</span></li>')
        return make_head(t, d, url_of(key), ld_for(key, name.replace('&amp;', '&'), faq)) + body

    pages = {'index': assemble('overview', main, sections, 'Overview', 'Share Price', o['faqs'])}
    import siblings
    cta_card = S.cta_card('Want to invest in Reliance?')
    ctx = dict(cta_card=cta_card, o=o, E=E, R=R, inr=inr, info=info, links=links, chg=chg, stat=stat, faq_section=faq_section, asof=asof, iso=iso, ltp=ltp, assemble=assemble, FILES=FILES, TABS=TABS)
    pages.update(siblings.build(ctx))
    return pages


V1 = os.path.abspath(os.path.join(ROOT, '..', 'Website'))   # the previous project, the source of the stock and indices data (see DEVELOPMENT.md)


def keep_existing():
    """Without the previous project beside this one, the stock and indices pages cannot be rebuilt: the ones already in pages/ are kept as they are."""
    rel = lambda f: os.path.relpath(f, os.path.join(ROOT, 'pages'))[:-len('.html')]
    stock = sorted(rel(f) for f in glob.glob(os.path.join(ROOT, 'pages', 'stock', '**', '*.html'), recursive=True))
    ind = sorted(rel(f) for f in glob.glob(os.path.join(ROOT, 'pages', 'indices', '**', '*.html'), recursive=True))
    print('previous project not found at ' + V1 + ': keeping the ' + str(len(stock)) + ' stock and ' + str(len(ind)) + ' indices pages already in pages/ (put the previous project beside this one to rebuild them)')
    return stock, ind


def write():
    out = os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd'); os.makedirs(out, exist_ok=True)
    if os.path.isdir(os.path.join(V1, 'pages', 'stock-details')) and os.path.isdir(os.path.join(V1, 'pages', 'indices')):
        pages = build(); n = 0
        for name, page in pages.items():
            open(os.path.join(out, name + '.html'), 'w').write(page); n += len(page)
        import indices   # the indices pages share the chrome (src/shell.py) and the shared blocks (tools/render.py)
        m, inames = indices.write()
        stock_names, ind_names = ['stock/reliance-industries-ltd/' + k for k in sorted(pages)], ['indices/' + k for k in inames]
    else:
        stock_names, ind_names = keep_existing(); n = m = 0
    import demat     # Open Demat Account: the same chrome; reads the footer link tabs from the stock page written above
    d, dnames = demat.write()
    import pricing     # Pricing: the Open Demat Account page's chrome, rhythm and hero family
    pr, pnames = pricing.write()
    import ipo   # IPO: the hub (the Open Demat Account page's hero and rhythm) and four list pages; the issue tables read src/ipo_data.py
    ip, ipnames = ipo.write()
    import mf   # Mutual fund details page; facts in src/mf_data.py, NAV history in src/mf_nav.json
    mn, mfnames = mf.write()
    import mf_category   # Mutual fund category pages; returns in src/mf_category_nav.json
    mc, mcnames = mf_category.write()
    import markets   # Market list pages (top gainers, top losers): one template, lists in src/markets_data.py
    mk, mknames = markets.write()
    import calculators   # Calculators: the hub and a page for each calculator built so far; the arithmetic is src/calc_engine.py, the words src/calc_content.py
    c, cnames = calculators.write()
    import gold_pages   # Gold Rate Today: a five-tab page for each city, a page for each state and the India page; the same chrome, the owner's gold rates (src/gold_data.py)
    g, gnames = gold_pages.write()
    import silver_pages   # Silver Rate Today: the gold pages' layout for silver (the India page, the 15 priced cities and the states)
    sv, snames = silver_pages.write()
    return n + m + d + pr + ip + mn + mc + mk + c + g + sv, stock_names + ind_names + dnames + pnames + ipnames + mfnames + mcnames + mknames + cnames + gnames + snames


if __name__ == '__main__':
    n, names = write()
    print(f'pages/: {", ".join(names)} ({n:,} bytes)')
