"""Written-from-the-data blocks for the generated category pages: returns summary, the top funds in words,
the neighbouring categories and the questions people ask. Nothing here is typed by hand per fund."""
import json, os, re

import logos as LG
import mf_category as C
import mf_content as T
import mf_editorial as ED
from mf_category import E, YEAR, pct, section, text_table

SIP_MIN = {int(k): v for k, v in json.load(open(os.path.join(C.ROOT, 'src', 'mf_sip.json'))).items()}     # {code: smallest monthly SIP in rupees}
PERIODS = [('r1', '1 year'), ('r3', '3 years'), ('r5', '5 years')]


def crore(x):
    """31234.5 -> "31,235"; 123456 -> "1,23,456"."""
    s = str(int(round(x)))
    head, tail = s[:-3], s[-3:]
    while len(head) > 2:
        head, tail = head[:-2], head[-2:] + ',' + tail
    return (head + ',' if head else '') + tail


def have(rows, key):
    return [f for f in rows if f[key] is not None]


def returns_block(name, noun, rows, as_of):
    """Average, highest and lowest return of the listed funds."""
    out = []
    for key, label in PERIODS:
        got = have(rows, key)
        if len(got) >= 3:
            out.append((label, pct(C.mean(rows, key)), pct(max(f[key] for f in got)), pct(min(f[key] for f in got))))
    if not out:
        return ''
    body = text_table(f'Returns of {noun}', ['Period', 'Average', 'Highest', 'Lowest'], out)
    heading = f'{cap(one_of(noun))} returns: 1, 3 and 5 years'
    return section('returns', heading, body + f'<p class="ds-asof">Of the {len(rows)} funds listed above, to {C.day(as_of)}. 3 and 5 years are a yearly average; a fund counts only for periods it has completed. Past returns do not tell what comes next.</p>')


def one_of(noun):
    """One of them: "small cap funds" -> "small cap fund", "ETFs" -> "ETF"; a fund of funds keeps its last word."""
    if noun.startswith('fund of funds'): return 'fund of funds'
    return noun[:-1] if noun.endswith(('funds', 'ETFs', 'plans')) else noun


def cap(text):
    return text[0].upper() + text[1:]


def low(text):
    """Lower case, keeping names and short forms: "Gold ETF" -> "gold ETF"."""
    return ' '.join(w if w.isupper() or w in ('Nifty', 'ETFs') else w.lower() for w in text.split())


def top_block(noun, rows, heading=None):
    """The five highest 3 year returns as a ranked list, with the figures to compare them by."""
    got = have(rows, 'r3')
    if len(got) < 5:
        return ''
    best = sorted(got, key=lambda f: -f['r3'])[:5]
    five = have(best, 'r5')
    say = f'<b>{E(best[0]["name"])}</b> leads the {noun} listed with a 3 year return of {best[0]["r3"]:.2f}% a year, followed by {E(best[1]["name"])} ({best[1]["r3"]:.2f}%) and {E(best[2]["name"])} ({best[2]["r3"]:.2f}%). The average is {C.mean(rows, "r3"):.2f}%.'
    risk = lambda f: (f['risk'] or '—').replace(' Risk', '').replace('Low to Moderate', 'Low–Mod').replace('Moderately High', 'Mod–High')
    cols = [('3Y', lambda f: pct(f['r3'])), ('5Y', lambda f: pct(f['r5']))] if five else [('3Y', lambda f: pct(f['r3']))]
    if any(f['expense'] is not None for f in best): cols.append(('Exp. %', lambda f: '—' if f['expense'] is None else f'{f["expense"]:.2f}'))
    if any(f['size'] is not None for f in best): cols.append(('Size ₹ Cr', lambda f: '—' if f['size'] is None else crore(f['size'])))
    if any(f['risk'] for f in best): cols.append(('Risk', risk))
    label = heading or f'Top 5 {noun} by 3 year return'
    th = ''.join(f'<th scope="col">{h}</th>' for h, _ in cols)
    tr = ''.join(f'<tr><th scope="row">{LG.named(f["name"], str(i) + ". " + E(f["name"]))}</th>' + ''.join(f'<td>{show(f)}</td>' for _, show in cols) + '</tr>' for i, f in enumerate(best, 1))
    return section('top-funds', label, C.prose(f'<p>{say}</p>')
                   + f'<div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}</caption>'
                   f'<thead><tr><th scope="col">Rank and fund</th>{th}</tr></thead><tbody>{tr}</tbody></table></div></div>'
                   '<p class="ds-asof">A ranking of past returns, not advice to buy. 3Y and 5Y are a yearly average.</p>')


def more_faqs(noun, rows):
    """Questions with an answer in the numbers: the 5 year leader, the usual cost and the smallest SIP."""
    one, qa = one_of(noun), []
    five = have(rows, 'r5')
    if len(five) >= 5:
        f = max(five, key=lambda f: f['r5'])
        qa.append((f'Which {one} has given the highest return in 5 years?', f'{f["name"]} leads the {noun} listed here over 5 years, with {f["r5"]:.2f}% a year. The average of the {len(five)} with a 5 year record is {C.mean(rows, "r5"):.2f}% a year. Past returns do not repeat reliably.'))
    cost = sorted(f['expense'] for f in rows if f['expense'] is not None)
    if len(cost) >= 5:
        qa.append((f'What is the average expense ratio of {noun}?', f'About {sum(cost) / len(cost):.2f}% a year for the direct plans listed here, from {cost[0]:.2f}% to {cost[-1]:.2f}%. Regular plans cost more, because they include a distributor’s commission.'))
    sips = [SIP_MIN[f['code']] for f in rows if SIP_MIN.get(f['code'])]
    if len(sips) >= 5 and 'ETF' not in noun:
        a, b = sum(x <= 100 for x in sips), sum(x <= 500 for x in sips)
        if b:
            qa.append((f'What is the minimum SIP amount for {noun}?', f'It is set by each scheme. Of the {len(sips)} listed here with a published minimum, {b} accept{"s" if b == 1 else ""} ₹500 a month or less' + (f', and {a} of them ₹100 or less' if a else '') + '.'))
    return qa


def peers_block(p, noun, schemes, shown):
    """This category beside its neighbours, each name a link to its page."""
    if not p['parent']:
        return ''
    sectors = [s for s, *_ in T.SECTORS] + ['international-funds']
    group = [q for q in T.PAGES if q['parent'] == p['parent'] and (q['slug'] == p['slug'] or q['slug'] not in sectors)]
    out = []
    for q in group:
        rows = schemes(q)[:shown]
        if len(have(rows, 'r3')) < 3:
            continue
        short = {'dynamic-asset-allocation-funds': 'Balanced Advantage', 'multi-asset-allocation-funds': 'Multi Asset', 'medium-to-long-duration-funds': 'Medium to Long',
                 'gilt-fund-with-10-year-constant-duration': '10Y Gilt', 'ultra-short-term-funds': 'Ultra Short'}.get(q['slug'], q['label'])
        label = f'<b>{short}</b>' if q['slug'] == p['slug'] else f'<a class="ds-link" href="{q["path"]}">{short}<span class="ds-sr-only"> funds</span></a>'
        out.append((label, *(pct(C.mean(rows, k)) if len(have(rows, k)) >= 3 else '—' for k, _ in PERIODS[1:])))
    if len(out) < 2:
        return ''
    out.sort(key=lambda r: -float(re.sub(r'<[^>]+>|%', '', r[1]).replace('−', '-').replace('+', '')))
    kind = p['parent'].split('-')[0]
    body = text_table(f'Average returns of {kind} fund categories', ['Category', '3Y', '5Y'], out)
    return section('compare', f'{noun[0].upper() + noun[1:]} compared with other {kind} funds',
                   body + '<p class="ds-asof">Average of the largest schemes in each category; 3 and 5 years are a yearly average. A higher average usually came with larger swings.</p>')


def faqs(p, noun, rows):
    """Cost, size, loss, holding period and tax, worded as people ask them."""
    one = one_of(noun)
    qa = []
    priced = [f for f in rows if f['expense'] is not None]
    if len(priced) >= 2:
        f = min(priced, key=lambda f: f['expense'])
        qa.append((f'Which {one} has the lowest expense ratio?', f'Among the {noun} listed here, {f["name"]} charges the least, {f["expense"]:.2f}% a year on the direct plan. Expense ratios change, so check before you invest.'))
    sized = [f for f in rows if f['size'] is not None]
    if len(sized) >= 2:
        f = max(sized, key=lambda f: f['size'])
        qa.append((f'Which is the largest {one} by size?', f'{f["name"]}, with about ₹{crore(f["size"])} crore under management. A large fund is not always a better one.'))
    if p['risks']:
        qa.append((f'Can you lose money in {noun}?', 'Yes. ' + ' '.join(f'{a}: {b[0].upper() + b[1:]}' for a, b in p['risks'][:2])))
    horizon = next((f'{a}: {x}' for a, x in p['who'] if 'year' in a + x), None)
    if horizon:
        qa.append((f'How long should I stay invested in {noun}?', 'Match it to your goal. ' + horizon))
    if p['tax'] == 'equity':
        qa.append((f'How are {noun} taxed?', 'As equity funds: 20% on gains from units held up to 12 months, and 12.5% on gains above ₹1.25 lakh a year after that, before surcharge and cess.'))
    elif p['tax'] == 'debt':
        qa.append((f'How are {noun} taxed?', 'For units bought on or after 1 April 2023, gains are added to your income and taxed at your slab rate, however long you hold them.'))
    return qa


def facts_block(p, noun):
    """What the category is, in a table a reader can scan."""
    ed = ED.E.get(p['slug'])
    if not ed:
        return ''
    _, holds, stay, risk, suits, _ = ed
    rows = [('What it must hold', holds), ('How long to stay', stay), ('Risk level', risk), ('Suits', suits), ('Tax on gains', ED.TAXED[p['tax']])]
    return section('facts', f'{noun[0].upper() + noun[1:]} at a glance', text_table(f'{noun} at a glance', ['Point', 'Detail'], rows))


def versus_block(p, noun):
    """The comparison people search for: "flexi cap vs multi cap"."""
    ed = ED.E.get(p['slug'])
    if not ed or not ed[5]:
        return ''
    other, slug, points_ = ed[5]
    pages = {q['slug']: q['path'] for q in T.PAGES + T.HUBS}
    pages['liquid-funds'] = '/mutual-funds/debt-funds/liquid-funds'
    one = 'fund of funds' if noun == 'fund of funds' else noun[:-len(' funds')] if noun.endswith(' funds') else one_of(noun)
    link = f'<p class="ds-asof"><a class="ds-link" href="{pages[slug]}">Compare {low(other)} returns and schemes</a></p>' if slug in pages else ''
    # "Mid cap vs large cap funds", "Gold fund vs gold ETF", "ELSS vs PPF"
    whole = re.search(r'(fund|ETF|deposit)$', other)
    left = cap(one_of(noun)) if whole else cap(one)
    title = f'{left} vs {low(other)}' + ('' if whole or other == 'PPF' else ' funds')
    return section('versus', title, text_table(title, ['Point', cap(one), other], points_) + link)


def tiles(links):
    """Onward links as compact tiles, three across on a computer. links: [(address, name, icon name, small line or '')]."""
    from mf_icons import icon
    out = ''.join(f'<li><span class="ds-features-icon" aria-hidden="true">{icon(art)}</span>'
                  f'<div><h3><a class="ds-link" href="{href}">{name}</a></h3>{f"<small>{line}</small>" if line else ""}</div></li>'
                  for href, name, art, line in links)
    return f'<ul class="ds-features ds-features--compact ds-features--web-3">{out}</ul>'


# one short line each, so every tile is the same height
RELATED_LINE = {'etfs-funds': 'Trade like shares', 'fund-of-funds': 'Buys other funds', 'passive-elss-funds': 'Tax saving index',
                'life-cycle-funds': 'Safer as years pass', 'childrens-funds': 'For a child’s goals', 'retirement-funds': 'For life after work',
                'gold-funds': 'Follows gold price', 'silver-funds': 'Follows silver price'}


def related_block(p):
    """Links onward for the pages that have no sibling comparison."""
    if p['parent'] in ('equity-funds', 'hybrid-funds', 'debt-funds'):      # these have the sibling comparison
        return ''
    import mf_categories as M
    hubs = [('equity-funds', 'Equity funds', 'Equity', 'Shares of companies'), ('hybrid-funds', 'Hybrid funds', 'Hybrid', 'Shares and bonds'),
            ('debt-funds', 'Debt funds', 'Debt', 'Bonds and deposits'), ('index-funds', 'Index funds', 'Index Funds', 'Copy a market index')]
    links = [(f'/mutual-funds/{slug}', name, art, line) for slug, name, art, line in hubs]
    named = {href: name for name, href in C.CATEGORIES}
    for q in T.PAGES:
        if q['parent'] or q['slug'] == p['slug'] or q['notice']:
            continue
        label = q['label'] if q['label'].endswith('Funds') or q['slug'] == 'etfs-funds' else q['label'] + ' funds'
        label = label if label == 'ETFs' else label.capitalize().replace('elss', 'ELSS')
        line = RELATED_LINE.get(q['slug'], '')
        a3 = M.facts_of(q['path'])[1]
        if a3 is not None:
            line = f'{line} · <b>{C.pct(a3)}</b> 3Y'
        links.append((q['path'], label, named[q['path']], line))
    # close the grid: add onward pages until the last row is full
    spare = [(M.PATH, 'All categories', 'Large Cap', 'Every fund type'),
             ('/mutual-funds/best-mutual-funds', 'Best mutual funds', 'Flexi Cap', 'Top funds by returns'),
             ('/mutual-funds/best-sip-funds', 'Best SIP funds', 'Multi Cap', 'For monthly investing')]
    links.append(spare.pop(0))
    while len(links) % 3 and spare:
        links.append(spare.pop(0))
    return section('related', 'Related mutual fund categories', tiles(links))