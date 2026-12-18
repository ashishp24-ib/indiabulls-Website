"""The four pages beside the stock overview: Technicals, F&O, News, Events.   Built by src/build.py (build() calls siblings.build(ctx)).

Same method as the overview: numbers, indicator values, F&O contracts, events, news, FAQ answers, SEO titles and the how-to-read paragraphs come from the
old generator's own data (run up to its HTML step), and this file prints v2 markup from components only: no page-only classes, no inline style except custom properties.
"""
import re


def build(c):
    o, E, R, inr, info, links, chg, stat, faq_section, assemble, FILES, cta = (c[k] for k in ('o', 'E', 'R', 'inr', 'info', 'links', 'chg', 'stat', 'faq_section', 'assemble', 'FILES', 'cta_card'))
    ltp, asof = c['ltp'], c['asof']
    PG = o['PAGES']; zone = o['_zone']
    bold = lambda t: R.minus_text(t.replace('<strong>', '<b>').replace('</strong>', '</b>'))

    def compact(v):
        return f'{v / 1e7:.2f}Cr' if v >= 1e7 else f'{v / 1e5:.2f}L' if v >= 1e5 else f'{v / 1e3:.1f}K' if v >= 1e3 else str(int(v))

    def dual(v):   # one number, two spellings: full Indian grouping on web, compact on phone (option-chain)
        return f'<span class="ds-dual-full">{inr(v, 0)}</span><span class="ds-dual-short">{compact(v)}</span>'

    def also_see(key):
        return links('Also see:', [(FILES[k], t) for k, (u, t) in o['TABLINKS'].items() if k != key])

    def extra(key, sid, h2):   # the old page's "about" paragraph and how-to-read paragraphs, as v2 prose
        ex = PG[key]['extra']
        p = re.search(r'<p class="seo">(.*?)</p>', ex, re.S).group(1)
        p = re.sub(r'@@TAB:(\w+)@@', lambda m: FILES[m.group(1)], p).replace('<a ', '<a class="ds-link" ')
        return f'<section class="ds-section" id="{sid}"><h2>{h2}</h2><p class="ds-prose">{bold(p)}</p></section>\n'

    def edu(html_, sid):
        h2 = re.search(r'<h2>(.*?)</h2>', html_).group(1)
        return f'<section class="ds-section" id="{sid}"><h2>{h2}</h2><div class="ds-prose">' + ''.join(f'<p>{bold(p)}</p>' for p in re.findall(r'<p>(.*?)</p>', html_, re.S)) + '</div></section>\n'

    pages = {}

    # =========================================================== technicals
    chips, panels = R.tech_panels(o['SER_TF'], o['METERS'], zone)
    summary = f'''<section class="ds-section" id="tech-summary"><h2>Reliance technical summary {info("Overall view from every oscillator and moving average for the timeframe you pick: price versus each average, and the standard overbought and oversold rules", "About the technical summary")}</h2>
<div class="ds-chips" data-ds-switch role="group" aria-label="Timeframe">{chips}</div>
{panels}
<p class="ds-asof">Calculated from price candles for the chosen timeframe. Indicator signals are for information and are not investment advice.</p>
{links("Learn more:", o["LEARN"]["tech-summary"])}
</section>
'''
    PIV = o['PIVOTS']; LAB = o['PIV_LABELS']
    pivots = f'''<section class="ds-section" id="pivots"><h2>Reliance pivot points {info("Support and resistance levels worked out from the previous session's open, high, low and close", "About pivot points")}</h2>
{R.pivot_tables(PIV, LAB)}
<p class="ds-asof">Levels use the previous session. Current price ₹{inr(ltp, 2)}. Not every method has all eleven levels.</p>
</section>
'''
    v5, dl, vmax = o['v5'], o['deliv'], o['vmax']
    cols = ''.join(f'<li class="ds-column"><b>{compact(v)}</b><span class="ds-column-bar" style="--r:{v / vmax:.3f}"><i style="--in:{dl[k]["deliv"] / v:.3f}"></i></span><em>{o["dd"](d)}</em><small>{dl[k]["deliv"] / v * 100:.0f}%</small></li>' for k, (d, v) in enumerate(v5))
    lt, ld_ = v5[-1][1], dl[-1]['deliv']
    vol = f'''<section class="ds-section" id="vol"><h2>Reliance delivery volume percentage {info("Total shares traded and the part taken for delivery, over the last five completed sessions", "About delivery volume")}</h2>
<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-3">{stat("Total volume", compact(lt))}{stat("Delivery volume", compact(ld_))}{stat("Delivery %", f"{ld_ / lt * 100:.2f}%")}</dl>
<div class="ds-card" data-reveal><ul class="ds-column-key"><li>Total volume</li><li>Delivery volume</li></ul><ul class="ds-columns">{cols}</ul>
<div class="ds-card-part"><div class="ds-prose"><ul>{"".join(f"<li>{bold(i)}</li>" for i in o["ins"])}</ul></div></div></div>
<p class="ds-asof">Percentage under each date is the delivery share of that day’s traded volume. Last five sessions.</p>
</section>
'''
    tf = PG['technicals']
    main = (summary + pivots + vol + extra('technicals', 'tech-about', 'Reliance technical analysis today') + edu(o['tech_edu'], 'tech-edu')
            + cta + faq_section(tf['faq'], 'Reliance technical analysis FAQs') + also_see('technicals'))
    secs = [('tech-summary', 'Summary'), ('pivots', 'Pivot points'), ('vol', 'Volume'), ('tech-about', 'About'), ('tech-edu', 'How to read'), ('faq', 'FAQs')]
    pages['technicals'] = assemble('technicals', main, secs, 'Technicals', 'Technical Analysis', tf['faq'])

    # =========================================================== events
    EX = o['EX']; ts = o['ts']; MON = o['MON']; EV_CAT = o['EV_CAT']
    evs = EX.get('events') or []
    present = {EV_CAT.get(e['type'], 'other') for e in evs}
    echips = ''.join(f'<button type="button" aria-pressed="{"true" if k == "all" else "false"}" data-value="{k}">{n}</button>' for k, n in o['EV_CHIPS'] if k == 'all' or k in present)
    groups = ''
    for y in sorted({e['date'][:4] for e in evs}, reverse=True):
        rows = ''
        for e in sorted([e for e in evs if e['date'][:4] == y], key=lambda e: e['date'], reverse=True):
            _, m2, d2 = e['date'].split('-'); typ = e['type'] if e['type'] in ('AGM', 'EGM') else e['type'][:1] + e['type'][1:].lower()
            if e.get('amount'): end = f'<span class="ds-event-end"><b>₹{e["amount"]:g}</b><small>per share</small></span>'
            elif e.get('v'): end = f'<span class="ds-event-end"><b>{E(e["v"])}</b><small>{E(e.get("vl", ""))}</small></span>'
            else: end = '<a class="ds-link ds-link--arrow" href="index.html#financials">View financials</a>'
            badge = '<em class="ds-event-badge">Upcoming</em>' if e['date'] > ts[:10] else ''
            rows += (f'<li class="ds-event" data-filter="{EV_CAT.get(e["type"], "other")}"><span class="ds-event-date"><b>{int(d2)}</b><small>{MON[int(m2) - 1]}</small></span>'
                     f'<span class="ds-event-main"><b>{E(typ)}{badge}</b><small>{E(e.get("sub", ""))}</small></span>{end}</li>')
        groups += f'<div class="ds-group" data-ds-filter-group><h3>{y}</h3><div class="ds-card ds-card--flush"><ul class="ds-events">{rows}</ul></div></div>'
    divs = sorted(o['divs']); dmax = max(d for _, d in divs)
    dcols = ''.join(f'<li class="ds-column"><b>₹{d:g}</b><span class="ds-column-bar" style="--r:{d / dmax:.3f}"></span><em>FY{str(y)[2:]}</em></li>' for y, d in divs)
    dacc = ''.join(f'<details class="ds-accordion ds-accordion--row"><summary><span class="ds-event"><span class="ds-event-date"><b>FY{str(y)[2:]}</b><small>Year</small></span><span class="ds-event-main"><b>Dividend</b><small>Declared</small></span><span class="ds-event-end"><b>₹{d:g}</b><small>per share</small></span></span></summary><div class="ds-accordion-body"><p>For each share you hold, you will receive ₹{d:g} for the financial year ending March 20{str(y)[2:]}.</p></div></details>' for y, d in reversed(divs))
    events = f'''<section class="ds-section" id="events-list"><h2>Reliance dividends and events</h2>
<p class="ds-asof">Results, dividends and other company events.</p>
<div class="ds-chips" data-ds-chipfilter="#evlist" role="group" aria-label="Filter events by type">{echips}</div>
<div id="evlist">{groups}</div>
<p class="ds-asof" data-ds-empty hidden>No events of this type announced for Reliance Industries.</p>
{links("Learn more:", o["LEARN"]["events-list"])}
</section>
<section class="ds-section" id="dividends"><h2>Reliance dividend history</h2>
<div class="ds-card" data-reveal><p class="ds-column-head"><b>Dividend per share</b><span>₹ per share, by financial year</span></p><ul class="ds-columns ds-columns--few ds-columns--latest ds-columns--up">{dcols}</ul></div>
<p class="ds-asof">From the consolidated reported results.</p>
<div class="ds-card ds-card--flush">{dacc}</div>
</section>
'''
    ef = PG['events']
    main = events + extra('events', 'ev-about', 'Reliance dividend history explained') + edu(o['ev_edu'], 'ev-edu') + cta + faq_section(ef['faq'], 'Reliance dividend FAQs') + also_see('events')
    secs = [('events-list', 'Events'), ('dividends', 'Dividends'), ('ev-about', 'About'), ('ev-edu', 'How dividends work'), ('faq', 'FAQs')]
    pages['events'] = assemble('events', main, secs, 'Events', 'Dividends &amp; Events', ef['faq'])

    # =========================================================== news
    if EX.get('news'):
        items = ''.join(f'<li><p class="ds-news-meta"><b>{E(n["source"])}</b><span>{E(n["age"])}</span></p><p class="ds-news-title">{E(n["text"])}</p></li>' for n in EX['news'])
        news = f'<section class="ds-section" id="news-list"><h2>Reliance Industries latest news</h2><div class="ds-card ds-card--flush"><ul class="ds-news">{items}</ul></div></section>\n'
        main = news + extra('news', 'news-about', 'About Reliance Industries news') + cta + also_see('news')
        pages['news'] = assemble('news', main, [('news-list', 'Latest news'), ('news-about', 'About')], 'News', 'News', None)

    # =========================================================== f&o
    opts, lot, atm = o['opts'], o['lot'], o['atm']; tput, tcall, pcr, put_w = o['tput'], o['tcall'], o['pcr'], o['put_w']
    oi = f'''<section class="ds-section" id="fno-data"><h2>Reliance open interest (OI) {info("Open interest is the number of option contracts still open. Put:Call ratio is total put OI divided by total call OI", "About open interest")}</h2>
<div class="ds-card ds-card--flush" data-reveal><div class="ds-card-head"><dl class="ds-stats ds-stats--ends">{stat("Total put OI", compact(tput))}{stat("Put:Call ratio", f"{pcr:.2f}")}{stat("Total call OI", compact(tcall))}</dl>
<div class="ds-bar ds-bar--split" role="img" aria-label="Put open interest {put_w:.0f} percent, call open interest {100 - put_w:.0f} percent"><i style="--v:{put_w:.2f}%"></i><i style="--v:{100 - put_w:.2f}%"></i></div></div></div>
<p class="ds-asof"><b>How to read this:</b> {E(o["pcr_txt"])} It is an indicator, not advice.</p>
<dl class="ds-stats ds-stats--web-3">{stat("Expiry", opts[0]["expiry"])}{stat("Lot size", lot)}{stat("ATM strike", atm["strike"])}{stat("ATM IV", f"{o['atm_iv']:.1f}%")}{stat("ATM straddle", f"₹{inr(o['straddle'], 2)}")}{stat("Max pain", o["maxpain"])}</dl>
{links("Learn more:", o["LEARN"]["fno-data"])}
</section>
'''
    def sgn(v, d=2): return ('+' if v >= 0 else R.MINUS) + f'{abs(v):.{d}f}'

    def fut_card(f):
        ch = chg(f['chg'], sgn(f['chg']) + f' ({abs(f["chgPct"]):.2f}%)')
        prem = f'{(f["price"] / ltp - 1) * 100:.2f}% ' + ('premium' if f['price'] >= ltp else 'discount')
        return (f'<div class="ds-contract"><div><b>RELIANCE Fut</b><small>{f["expiry"]}</small><small>Lot {lot} · Value ₹{inr(f["price"] * lot / 1e5, 2)}L</small></div>'
                f'<div><b>₹{inr(f["price"], 2)}</b><small>{ch}</small><small>{prem}</small></div></div>')
    fut = ''.join(fut_card(f) for f in o['FNO']['futures'])
    futures = f'<section class="ds-section" id="futures"><h2>Reliance futures</h2><div class="ds-contracts">{fut}</div><p class="ds-asof">Futures prices are sample values until the derivatives feed is connected.</p></section>\n'
    maxoi = o['maxoi']; cut = o['_cut']; ai = opts.index(atm); lo_i = max(0, ai - 6); hi_i = min(len(opts), ai + 7)
    spot = f'<tr class="ds-chain-spot"><td colspan="5">Current price <b>₹{inr(ltp, 2)}</b></td></tr>'

    def crow(i, x):
        far = '' if lo_i <= i < hi_i else ' data-far'; itc = ' class="is-itm"' if x['strike'] < ltp else ''; itp = ' class="is-itm"' if x['strike'] > ltp else ''
        ce, pe = x['ce'], x['pe']
        atr = ' class="is-atm"' if x is atm else ''
        return (f'<tr{atr}{far}><td{itc}><span class="ds-chain-bar" style="--v:{ce["oi"] / maxoi * 100:.0f}%"></span><b>{dual(ce["oi"])}</b></td><td{itc}>{inr(ce["ltp"], 2)}</td>'
                f'<td class="ds-chain-strike">{x["strike"]}</td><td{itp}>{inr(pe["ltp"], 2)}</td><td{itp}><span class="ds-chain-bar" style="--v:{pe["oi"] / maxoi * 100:.0f}%"></span><b>{dual(pe["oi"])}</b></td></tr>')
    crows = ''.join((spot if i == cut else '') + crow(i, x) for i, x in enumerate(opts)) + (spot if cut == len(opts) else '')
    chain = f'''<section class="ds-section" id="chain"><h2>Reliance option chain</h2>
<p class="ds-asof">Expiry {opts[0]["expiry"]}. Strikes around the current price; bars show open interest and shaded cells are in the money.</p>
<div class="ds-card ds-card--flush ds-chain" data-ds-collapse><ul class="ds-chain-key"><li>Call open interest</li><li>Put open interest</li></ul>
<table><caption class="ds-sr-only">Option chain around the current price</caption><thead><tr><th scope="col">Call OI</th><th scope="col">Call LTP</th><th scope="col">Strike</th><th scope="col">Put LTP</th><th scope="col">Put OI</th></tr></thead><tbody>{crows}</tbody></table>
<button class="ds-card-foot" type="button" data-ds-expand-btn data-more="Show all strikes" data-less="Show fewer strikes">Show all strikes</button></div>
</section>
'''
    def top_row(n, oo, x_):
        ch = chg(x_['chgPct'], sgn(x_['chgPct']) + '%')
        return (f'<tr data-filter="{n.lower()}" data-p="{x_["ltp"]}" data-o="{x_["oi"]}" data-v="{x_["vol"]}"><td><span class="ds-dual-full">RELIANCE </span>{oo["strike"]} {n}<small>{oo["expiry"]}</small></td>'
                f'<td>₹{inr(x_["ltp"], 2)}<small>{ch}</small></td><td>{dual(x_["oi"])}<small>{chg(x_["oiChgPct"], sgn(x_["oiChgPct"]) + "%")}</small></td><td>{dual(x_["vol"])}</td></tr>')
    trs = ''.join(top_row(n, oo, x_) for n, oo, x_ in o['top'])
    top = f'''<section class="ds-section" id="top-options"><div class="ds-section-head"><h2>Top Reliance options</h2>
<div class="ds-chips" data-ds-chipfilter="#top-opts" role="group" aria-label="Filter options"><button type="button" aria-pressed="true" data-value="all">All</button><button type="button" aria-pressed="false" data-value="put">Put</button><button type="button" aria-pressed="false" data-value="call">Call</button></div></div>
<div class="ds-card ds-card--flush" id="top-opts"><div class="ds-table ds-table--compact" role="region" aria-label="Most active Reliance options by volume" tabindex="0"><table data-ds-sort><caption class="ds-sr-only">Most active Reliance options by volume</caption>
<thead><tr><th scope="col">Contract</th><th scope="col" aria-sort="none"><button type="button" data-key="p">Price</button></th><th scope="col" aria-sort="none"><button type="button" data-key="o">OI</button></th><th scope="col" aria-sort="descending"><button type="button" data-key="v">Volume</button></th></tr></thead><tbody>{trs}</tbody></table></div></div>
<p class="ds-asof">Spot ₹{inr(ltp, 2)}. Option and futures prices are not live; check the trading platform before placing orders. Futures and options carry a high risk of loss.</p>
</section>
'''
    ff = PG['fno']
    main = oi + futures + chain + top + extra('fno', 'fno-about', 'About Reliance futures and options') + edu(o['fno_edu'], 'fno-edu') + cta + faq_section(ff['faq'], 'Reliance futures and options FAQs') + also_see('fno')
    secs = [('fno-data', 'Open interest'), ('futures', 'Futures'), ('chain', 'Option chain'), ('top-options', 'Top options'), ('fno-about', 'About'), ('fno-edu', 'Learn'), ('faq', 'FAQs')]
    pages['fno'] = assemble('fno', main, secs, 'F&amp;O', 'Futures &amp; Options', ff['faq'])
    return pages
