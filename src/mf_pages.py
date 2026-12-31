"""The mutual fund category pages that are generated: content from mf_content.py, funds from mf_all.json (every open Direct Growth scheme in AMFI's file).
Head, side column, table and calculator come from mf_category. Run: python3 src/mf_category.py"""
import json, os, re

import mf_category as C
import mf_content as T
import mf_extra as X
import mf_editorial as ED
import mf_faqs as Q
from mf_category import E, MF, S, YEAR, features, icon_on_top, pct, points, section, text_table

PATH_DATA = os.path.join(C.ROOT, 'src', 'mf_all.json')
ALL = json.load(open(PATH_DATA))['funds']
AS_OF = max(f['date'] for f in ALL)
for f in ALL:     # AMFI names carry stray dashes and full stops: "UTI - Flexi Cap Fund.", "... Liquid Fund -"
    f['name'] = re.sub(r'\s+-\s+(?=Flexi|Liquid)', ' ', f['name']).rstrip(' .-')
SHOWN = 30      # rows in one table: the largest schemes of the category

# words a category's AMFI name must not hold ("Long Term Fund" is also inside "Medium to Long Term Fund")
NOT_CAT = {'long-duration-funds': r'Medium', 'short-duration-funds': r'Ultra', 'target-maturity-funds': r'Equity', 'large-cap-funds': r'&', 'mid-cap-funds': r'&'}
LOCK = {'elss-funds': '3 years', 'passive-elss-funds': '3 years'}
PARENTS = {'equity-funds': ('Equity Funds', '/mutual-funds/equity-funds'), 'hybrid-funds': ('Hybrid Funds', '/mutual-funds/hybrid-funds'), 'debt-funds': ('Debt Funds', '/mutual-funds/debt-funds')}
TAX_HEAD = ['Units and holding period', 'How gains are taxed']
TAX = {'equity': [('Held up to 12 months', '20% on the gain'), ('Held more than 12 months', '12.5% on gains above ₹1.25 lakh a year')],
       'debt': [(f'{a}<small>{b}</small>', x) for a, b, x in C.DEBT['tax']],
       'other': [('Unlisted fund units held up to 24 months', 'Added to your income; taxed at your slab rate'), ('Unlisted fund units held more than 24 months', '12.5%, without indexation'),
                 ('Listed ETF units', 'Long term after 12 months: 12.5%. Equity ETFs follow the equity rules.')],
       'mixed': [('65% or more in Indian shares', 'Equity rules: 20% up to 12 months; 12.5% above ₹1.25 lakh a year after'), ('35% to under 65% in Indian shares', 'Slab rate up to 24 months; 12.5% after'),
                 ('Under 35% in Indian shares', 'Depends on the debt share; often taxed at your slab rate')]}
CRUMB = {'gilt-fund-with-10-year-constant-duration': '10Y Gilt', 'medium-to-long-duration-funds': 'Medium to Long', 'dynamic-asset-allocation-funds': 'Balanced Advantage',
         'multi-asset-allocation-funds': 'Multi Asset', 'aggressive-funds': 'Aggressive', 'conservative-funds': 'Conservative'}


def schemes(p):
    """The schemes of one category, largest first."""
    def fits(f):
        cat = f['cat']
        if not any(w in cat for w in p['cats']): return False
        if p['slug'] in NOT_CAT and re.search(NOT_CAT[p['slug']], cat): return False
        if p['parent'] == 'equity-funds' and p['tax'] == 'equity' and 'Equity' not in cat: return False
        if p.get('name') and not re.search(p['name'], f['name'], re.I): return False
        return not (p.get('notname') and re.search(p['notname'], f['name'], re.I))
    return sorted((f for f in ALL if fits(f)), key=lambda f: (-(f['size'] or 0), f['r3'] is None, f['name']))


def meta(rows):
    return {str(f['code']): {'risk': f['risk'] or '', 'expense': f['expense'], 'expense_date': f['expense_date'], 'size_cr': f['size']} for f in rows}


def short(cat):
    """The category as a reader says it: the part after the dash of AMFI's name, shortened where it would not fit a phone's filter."""
    name = re.sub(r'\s*Fund$', '', cat.split(' - ', 1)[-1]).replace('- Tax Saver', '').strip()
    if cat.startswith('Index Funds'): return 'Index Funds'
    if 'Balanced Advantage' in name: return 'Balanced Advantage'
    if 'Life Cycle' in name: return 'Life Cycle'
    if 'Fund of Funds' in name: return 'Overseas FoF' if 'overseas' in name.lower() else 'Fund of Funds'
    return {'10-year Constant Maturity Gilt': '10Y Gilt', 'Ultra Short to Short Term': 'Low Duration', 'Multi Asset Allocation': 'Multi Asset', 'Floating Interest Rates': 'Floater',
            'ETFs investing overseas': 'Overseas ETFs'}.get(name, name)


def noun_of(h1):
    """"Small Cap Mutual Funds" -> "small cap funds", keeping ELSS, ETF and PSU in capitals."""
    if '(ETFs)' in h1: return 'ETFs'
    if 'Gilt Fund with' in h1: return 'constant duration gilt funds'
    n = re.sub(r'^Best |\s*\(.*?\)| to Invest| in India', '', h1).replace(' Mutual Funds', ' Funds')
    return ' '.join(w if w.isupper() or w.startswith('ETF') else w.lower() for w in n.split())


def table(c, rows, total, noun):
    """The fund list with a line that says what is in it."""
    have3 = [f for f in rows if f['r3'] is not None]
    priced = [f for f in rows if f['expense'] is not None]
    if have3:
        top = max(have3, key=lambda f: f['r3'])
        line = f'Among the {noun} listed, <b>{E(top["name"])}</b> has the highest 3 year return, {top["r3"]:.2f}% a year.'
    else:
        line = f'These schemes are too new, or have too little history, to show 3 year returns.'
    cheap = min(priced, key=lambda f: f['expense']) if priced else None
    if cheap and have3 and cheap is top:
        line = line[:-1] + f', and also the lowest expense ratio, {cheap["expense"]:.2f}%.'
    elif cheap:
        line += f' <b>{E(cheap["name"])}</b> has the lowest expense ratio, {cheap["expense"]:.2f}%.'
    c['summary'] = C.prose(f'<p>{line} A higher past return is not a reason on its own to choose a fund.</p>')
    c['note'] = (f'The {len(rows)} largest of {total} schemes in this group by fund size.' if total > len(rows) else
                 ('The one scheme in this group.' if total == 1 else f'All {total} schemes in this group.'))
    return C.fund_list(c, rows, AS_OF, meta(rows))


def head_tiles(h1, tail, lead, rows, noun, lock):
    a1, a3, a5 = (C.mean(rows, k) for k, _ in C.YEARS)
    if a3 is None:      # too new to average: say what there is instead of showing empty returns
        cells = [('Schemes', str(len(rows))), ('NAV date', C.day(AS_OF)), ('Lock-in', lock)]
        asof = f'Too new for 3 year returns. AMFI NAVs to {C.day(AS_OF)}.' if rows else 'No schemes to show yet.'
    else:
        cells = [('1Y average', pct(a1)), ('3Y average', pct(a3)), ('5Y average', pct(a5)), ('Lock-in', lock)]
        asof = f'Averages of the {len(rows)} {noun} listed below, to {C.day(AS_OF)}. 3Y and 5Y are a yearly average.'
    tiles = MF.stats(cells, len(cells), ' ds-stats--tiles ds-stats--read')
    block = (f'<section id="top" aria-label="{E(h1)}"><div class="ds-price-block"><h1 class="ds-price-block-title">{h1} <span>{tail}</span></h1>'
             f'<p class="ds-price-block-lead">{lead}</p>{tiles}</div><p class="ds-asof">{asof}</p></section>\n')
    return block, (a1, a3, a5)


def mf_of(noun):
    """The same phrase with "mutual" in it, as people also search it: "small cap funds" -> "small cap mutual funds"."""
    if 'fund of' in noun or not noun.endswith(' funds'):      # "mutual" would read wrongly
        return noun
    return noun[:-len(' funds')] + ' mutual funds'


def data_faqs(noun, rows, total, avgs):
    qa = []
    a1, a3, a5 = avgs
    if a3 is not None:
        top = max((f for f in rows if f['r3'] is not None), key=lambda f: f['r3'])
        qa.append((f'Which are the best performing {mf_of(noun)} for {YEAR}?', f'No single fund is best for everyone. Among the top {noun} listed here, {top["name"]} has the highest 3 year return, {top["r3"]:.2f}% a year to {C.day(AS_OF)}. Compare cost, size and holdings too. This is not a recommendation.'))
        qa.append((f'What returns do {noun} give?', f'Returns are not fixed. The {noun} listed here averaged {a3:.2f}% a year over 3 years' + (f' and {a5:.2f}% a year over 5 years' if a5 is not None else '') + f', to {C.day(AS_OF)}. The future can be different.'))
    if total:
        kind = f'{noun[:-len(" funds")]} MF' if mf_of(noun) != noun else X.one_of(noun)
        qa.append((f'How many {noun} are there?', f'There {"is" if total == 1 else "are"} {total} open-ended {kind} {"scheme" if total == 1 else "schemes"} with a current NAV in AMFI’s file of {C.day(AS_OF)}.'))
    return qa


def once(qa):
    """Each question once: "How are gilt funds taxed?" may come from the page and from the data."""
    seen, out = set(), []
    for q, a in qa:
        key = 'tax' if re.match(r'how (are|is) .*taxed', q, re.I) else re.sub(r'mutual |\W', '', q.lower())
        if key not in seen:
            seen.add(key); out.append((q, a))
    return out


def page(c, path, rows, qa, head_block, secs, main, avgs, crumbs):
    main += (C.explore(path) + S.faq_section(qa, f'{c.get("faq_name") or c["name"]} FAQs')
             + '<p class="ds-asof">Mutual fund investments are subject to market risks. Read all scheme related documents carefully before investing.</p>\n')
    return C.frame(c, path, rows, AS_OF, qa, head_block, secs, main, avgs[1], 'Invest in mutual funds', crumbs)


def category(p):
    S.reset()
    found = schemes(p)
    rows, total = found[:SHOWN], len(found)
    noun = noun_of(p['h1'])
    name = noun[0].upper() + noun[1:]
    kw = p['h1'].replace('Best ', '').replace(' to Invest', '')
    the = 'a fund of funds' if noun == 'fund of funds' else noun
    ended = bool(p['notice'])      # an ended category is not offered as "best to invest in"
    brief = re.sub(r'\s*\(.*?\)', '', kw).replace(' Mutual Funds', ' Funds')
    title = f'{brief} in India {YEAR}: Changes & Options | Indiabulls' if ended else f'Best {brief} to Invest in India {YEAR} | Indiabulls'
    if len(title) > 62 and not ended: title = f'Best {brief} in India {YEAR} | Indiabulls'
    if p['slug'] == 'etfs-funds': title = f'Best ETFs to Invest in India {YEAR} | Indiabulls'
    if len(title) > 65: title = f'{brief} {YEAR} | Indiabulls'
    heading, tail = (kw, f'in India {YEAR}: what changed') if ended else (f'Best {kw}', f'in India {YEAR}')
    c = dict(slug=p['slug'], name=name, noun=noun, title=title, kinds={f['cat']: short(f['cat']) for f in rows}, groups=[('all', 'All', tuple({f['cat'] for f in rows}))],
             desc=f'{p["lead"]} Compare {noun} for {YEAR} by returns, expense ratio and fund size, with risks and tax.'[:165])
    for f in rows: f['type'] = f['cat']
    a3 = C.mean(rows, 'r3')
    if not ended and a3 is not None:
        desc = f'Compare {total} {noun} by returns, expense ratio and risk. Average 3 year return {a3:.2f}% a year as of {C.day(AS_OF)}. Top funds, tax and SIP.'
        c['desc'] = desc if len(desc) <= 160 else desc.replace(' Top funds, tax and SIP.', '')
    lead = ED.E[p['slug']][0] if p['slug'] in ED.E else p['lead']
    if not ended:
        c['list_heading'] = f'Top {mf_of(noun)} in India'
    head_block, avgs = head_tiles(heading, tail, lead, rows, noun, LOCK.get(p['slug'], 'None'))
    secs, main = [], ''
    if p['notice']:
        main += section('notice', 'What changed', C.prose(f'<p><b>{p["notice"]}</b></p>')); secs.append(('notice', 'What changed'))
    if rows:
        main += table(c, rows, total, noun); secs.append(('funds', 'Funds'))
    a1, a3, a5 = avgs
    blocks = [('facts', 'At a glance', '' if ended else X.facts_block(p, noun)), ('returns', 'Returns', X.returns_block(name, noun, rows, AS_OF)), ('top-funds', 'Top 5', X.top_block(noun, rows))] if not ended else []
    for sid, label, block in blocks:
        if block:
            main += block; secs.append((sid, label))
    if None not in avgs:
        main += section('calculator', f'{X.cap(X.one_of(noun))} {"return" if noun == "ETFs" else "SIP and return"} calculator', C.calculator(name, rows, AS_OF, {1: a1, 3: a3, 5: a5}, own='Group avg.'))
        secs.append(('calculator', 'Calculator'))
    main += (section('about', 'What is a fund of funds (FoF)?' if noun == 'fund of funds' else f'What are {mf_of(noun)}?', C.prose(f'<p>{p["what"]}</p>', f'<h3>How do {noun} work?</h3>', f'<p>{p["how"]}</p>') + C.ALL_LINK)
             + X.versus_block(p, noun) + X.peers_block(p, noun, schemes, SHOWN)
             + section('who', f'Who should invest in {the}?', C.cards(p['who']))
             + section('choose', f'How to choose {the}', C.cards(p['choose']))
             + section('risks', f'Risks of {noun}', points('risk', [f'<b>{a}:</b> {b}' for a, b in p['risks']]))
             + section('tax', f'Taxation of {noun}', text_table(f'Tax on gains from {noun}', TAX_HEAD, TAX[p['tax']])
                       + '<p class="ds-asof">Rules as of December 2026, for resident individuals, before surcharge and cess. Dividends (IDCW) are taxed at your slab rate. Check your case with a tax adviser.</p>')
             + section('how', f'How to invest in {the} online', C.steps_block())
             + X.related_block(p))
    secs += [('about', 'What it is'), ('who', 'Who'), ('risks', 'Risks'), ('tax', 'Tax'), ('how', 'How to invest'), ('faq', 'FAQs')]
    qa = [(f'What are {noun}?', p['what'])] + data_faqs(noun, rows, total, avgs) + p['faq'] + ([] if ended else X.faqs(p, noun, rows) + X.more_faqs(noun, rows)) + T.more(p['path']) + Q.Q.get(p['slug'], [])
    qa = once(qa)
    crumbs = [('Home', '/'), ('Mutual Funds', '/mutual-funds')] + ([PARENTS[p['parent']]] if p['parent'] in PARENTS else []) + [(CRUMB.get(p['slug'], p['label']), None)]
    return page(c, p['path'], rows, qa, head_block, secs, main, avgs, crumbs)


def hub(h):
    """Equity and hybrid: the largest schemes of every sub category, with a filter, and a table of the sub categories."""
    S.reset()
    subs = [p for p in T.PAGES if p['parent'] == h['slug']]
    found = sorted((f for f in ALL if any(w in f['cat'] for w in h['cats'])), key=lambda f: (-(f['size'] or 0), f['name']))
    rows, total = found[:SHOWN], len(found)
    noun = noun_of(h['h1'])
    name = noun.capitalize()
    for f in rows: f['type'] = short(f['cat'])
    kinds = sorted({f['type'] for f in rows})
    c = dict(slug=h['slug'], name=name, noun=noun, title=f'Best {name.title()} to Invest in India {YEAR} | Indiabulls',
             desc=f'{h["lead"]} See the types of {noun}, compare returns and expense ratio of the largest schemes, and check tax and risk.'[:165],
             kinds={k: k for k in kinds}, groups=[(re.sub(r'\W+', '-', k.lower()), k, (k,)) for k in kinds])
    head_block, avgs = head_tiles(f'Best {h["h1"]}', f'in India {YEAR}', ED.E[h['slug']][0], rows, noun, 'None')
    types = text_table(f'Types of {noun}', ['Type and what it holds', 'Schemes'],
                       [(f'<a class="ds-link" href="{p["path"]}">{p["h1"]}</a><small>{p["lead"]}</small>', str(len(schemes(p)))) for p in subs if p['slug'] not in [s for s, *_ in T.SECTORS] + ['international-funds']])
    main = (table(c, rows, total, noun)
            + X.returns_block(name, noun, rows, AS_OF) + X.top_block(noun, rows)
            + section('types', f'Types of {noun}', types + C.ALL_LINK)
            + section('about', f'What are {noun}?', C.prose(f'<p>{h["what"]}</p>', f'<p>{h["how"]}</p>'))
            + section('who', f'Who should invest in {noun}?', C.cards(h['who'])) + section('choose', f'How to choose {noun}', C.cards(h['choose']))
            + section('risks', f'Risks of {noun}', points('risk', [f'<b>{a}:</b> {b}' for a, b in h['risks']]))
            + section('tax', f'Taxation of {noun}', text_table(f'Tax on gains from {noun}', TAX_HEAD, TAX[h['tax']]) + '<p class="ds-asof">Rules as of December 2026, for resident individuals, before surcharge and cess.</p>')
            + section('how', f'How to invest in {noun} online', C.steps_block(('Pick a fund', 'Match its type to your goal.'))))
    qa = ([(f'What are {noun}?', h['what'])] + data_faqs(noun, rows, total, avgs)
          + [(f'What are the types of {noun}?', 'They include ' + ', '.join(p['h1'] for p in subs[:10]) + '.'),
             (f'Are {noun} good for long-term goals?', 'They can be, where the time horizon and your comfort with falls match the sub category.')] + X.more_faqs(noun, rows) + T.more(h['path']) + Q.Q[h['slug']])
    secs = [('funds', 'Funds'), ('returns', 'Returns'), ('top-funds', 'Top 5'), ('types', 'Types'), ('about', 'What it is'), ('who', 'Who'), ('risks', 'Risks'), ('tax', 'Tax'), ('how', 'How to invest'), ('faq', 'FAQs')]
    return page(c, h['path'], rows, qa, head_block, secs, main, avgs, [('Home', '/'), ('Mutual Funds', '/mutual-funds'), (name.title(), None)])


def write():
    size, names = 0, []
    for p, make in [(h, hub) for h in T.HUBS] + [(p, category) for p in T.PAGES]:
        out = os.path.join(C.ROOT, 'pages', *p['path'].strip('/').split('/'), 'index.html'); os.makedirs(os.path.dirname(out), exist_ok=True)
        s = make(p); open(out, 'w', encoding='utf-8').write(s)
        size += len(s); names.append(p['path'].strip('/') + '/index')
    return size, names
