#!/usr/bin/env python3
"""The gold pages above a city: one page for each state (/gold-rates/gold-rate-today-in-<state>) and the India page (/gold-rates).
Each is one page, not five tabs: the price block is the headline city's (Mumbai for India), the table is the state's cities, and every
city links to its own five-tab page. gold.py prints the pieces; this file only arranges them.   python3 src/gold_region.py"""
import html, importlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shell as S
import gold_data as G
import gold

E = html.escape
HUB = '/gold-rates'


def _load(city):
    G.use(city)
    return importlib.reload(gold)


def _near(m, rows):
    return ''.join(rows)


def city_table(m, cities, base, label, chips=False, more=None, noun='places', own=None):
    """The city rate table (the same markup as the city pages'): the headline place is the base of the last column. more: rows shown before 'See all'."""
    T0 = G.TODAY[24]; rs = m.rs; MINUS = m.MINUS
    rows = ''
    for c in cities:
        _, st, rg, a, b, d = G.ROW(c)
        sp = a - T0
        spread = 'Base' if c == base else (f'+{rs(sp, 0)}' if sp > 0 else f'{MINUS}{rs(-sp, 0)}' if sp < 0 else 'Same')
        name = c if c == own else f'<a class="ds-link" href="/gold-rates/gold-rate-today-in-{G.SLUG(c)}">{c}</a>'
        rows += (f'<tr data-filter="{rg}"><th scope="row">{name}<small>{st}</small></th>'
                 f'<td>{rs(a, 0)}</td><td>{rs(b, 0)}</td><td>{rs(d, 0)}</td><td class="ds-web-only">{spread}</td></tr>')
    chip = ('<div class="ds-chips" role="group" aria-label="Region" data-ds-chipfilter="#city-rows">' + ''.join(
        f'<button type="button" aria-pressed="{"true" if v == "all" else "false"}" data-value="{v}">{t}</button>'
        for v, t in (('all', 'All'), ('west', 'West'), ('north', 'North'), ('south', 'South'), ('east', 'East'))) + '</div>') if chips else ''
    big = more and len(cities) > more
    return (chip + f'<div class="ds-card ds-card--flush"{f" data-ds-more={chr(34)}{more}{chr(34)}" if big else ""}><div class="ds-table ds-table--compact" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}; the last column is the 24K difference from {base}</caption>'
            f'<thead><tr><th scope="col">City</th><th scope="col">24K</th><th scope="col">22K</th><th scope="col">18K</th><th scope="col" class="ds-web-only">24K gap</th></tr></thead>'
            f'<tbody id="city-rows">{rows}</tbody></table></div>' + (f'<button class="ds-card-foot" type="button" data-ds-more-btn>See all {len(cities)} {noun}</button>' if big else '') + '</div>')


def pills(label, names, skip=()):
    return (f'<h3>{label}</h3><nav class="ds-link-list ds-link-list--pills" aria-label="{label}">'
            + ''.join(f'<a href="/gold-rates/gold-rate-today-in-{G.SLUG(c)}">{c}</a>' for c in names if c not in skip) + '</nav>')


def ld(m, name, url, title, desc, crumbs, faqs, dataset=None):
    org = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO,
           'identifier': {'@type': 'PropertyValue', 'propertyID': 'SEBI registration (stock broker)', 'value': 'INZ000036136'}}
    page = {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'en-IN', 'dateModified': G.ASOF_ISO,
            'publisher': {'@id': S.DOMAIN + '/#org'}, 'breadcrumb': {'@id': url + '#crumbs'}}
    bc = {'@type': 'BreadcrumbList', '@id': url + '#crumbs', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': h} for i, (n, h) in enumerate(crumbs)]}
    graph = [org, page, bc]
    if dataset: graph.append(dataset)
    graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]})
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)


def finish(m, html_, main_slug, noindex=False):
    """Links to a section that lives on the headline city's tab pages go there; a single-city state is kept out of the index until it has more to say."""
    ids = set(re.findall(r'\bid="([^"]+)"', html_))
    def fix(mo):
        sid = mo.group(1)
        if sid in ids or sid not in m.SEC_PAGE: return mo.group(0)
        f = m.FILES[m.SEC_PAGE[sid]][:-5]
        return f'href="/gold-rates/gold-rate-today-in-{main_slug}{"" if f == "index" else "/" + f}#{sid}"'
    html_ = re.sub(r'href="#([a-z0-9-]+)"', fix, html_)
    html_ = html_.replace('class="ds-prose"', 'class="ds-prose ds-prose--full"')
    if noindex: html_ = html_.replace('content="index, follow, max-image-preview:large, max-snippet:-1"', 'content="noindex, follow"', 1)
    return html_


def common(m, h1, lead, secs, main, crumbs_vis, foot_label, bar_label, title, desc, url, og, ldj, watch, noindex, sel=''):
    hdr, rail_of, footer, bar = m.chrome(foot_label, bar_label)
    cr = S.crumbs(crumbs_vis)
    top = m.top_html(h1, lead, sel=sel) + S.secbar_plain(bar_label, secs, '#' + watch)
    also = S.links('Also see:', [('/gold-rates/gold-rate-today-in-mumbai/calculator', 'Gold price calculator'), ('/gold-rates/gold-rate-today-in-mumbai/invest-in-gold', 'Invest in gold'),
                                 ('/gold-rates/gold-rate-today-in-mumbai/buying-guide', 'Gold buying guide'), ('/commodity-trading', 'Commodity trading'), ('/open-demat-account', 'Demat account')])
    main += also + '\n' + S.cta_card('Invest in gold with zero making charges', 'Gold ETFs, gold funds and MCX gold in one account.', 'Open a Demat account')
    html_ = S.head(title, desc, url, ldj, m.BASE, None, '', G.ASOF_ISO, og) + S.body(m.BASE, hdr, cr, top, main, rail_of('overview'), footer, bar, spacious=True)
    return html_


def state_page(state):
    main = G.STATE_MAIN[state]; places = G.STATE_PLACES[state]
    m = _load(main)
    S.reset()
    rs, T, D1, P1 = m.rs, m.T, m.D1, m.P1; MINUS = m.MINUS
    sl = G.SLUG(state); url = S.DOMAIN + f'/gold-rates/gold-rate-today-in-{sl}'
    own = main == state                                   # the state is priced as a place of its own (no priced city in it)
    anchor = m.PL['anchor'] if own else None
    table = places if places else ([anchor] + [c for c in G.NEARBY.get(anchor, []) if c in G.MAJOR][:3])
    rows = [G.ROW(c) for c in places] if places else []
    multi = len(places) > 1; n = len(places)
    lo = min([r[3] for r in rows] or [T[24]]); hi = max([r[3] for r in rows] or [T[24]])
    where = f'shown for {main}' if not own else 'the state rate'
    names = (m._join(places[:4]) if n <= 4 else ', '.join(places[:3]) + f' and {n - 3} more') if places else main
    rng = f'from {rs(lo, 0)} to {rs(hi, 0)}' if lo != hi else f'at {rs(lo, 0)}'
    lead = (f'\n  <p class="ds-price-block-lead">Today\'s gold price in {state}' + ('' if own else f', shown for {main},') + f' is <b>{rs(T[24])}</b> per gram for 24 carat (99.9% pure), <b>{rs(T[22])}</b> for 22 carat (91.6%) '
            f'and <b>{rs(T[18])}</b> for 18 carat (75%).' + (f' Across {names}, 24K gold is {rng} per gram.' if multi else '') + '</p>')
    h1 = f'Gold Rate Today <span>in {state} ({G.ASOF})</span>'
    title = f'Gold Rate Today in {state}: 24K, 22K & 18K City-wise | Indiabulls' if len(state) < 24 else f'Gold Rate Today in {state} | Indiabulls'
    desc = (f'Gold rate in {state} today ({G.ASOF}): 24K {rs(T[24], 0)}, 22K {rs(T[22], 0)} and 18K {rs(T[18], 0)} per gram'
            + (f', with the rate in {n} cities' if multi else '') + '. Change from yesterday and links to each city page.')
    if multi:
        cheap = min(rows, key=lambda r: r[3]); dear = max(rows, key=lambda r: r[3])
        spread = (f'The 24K rate is the same in all {n} cities today: {rs(lo, 0)} per gram.' if lo == hi else
                  f'{cheap[0]} is the cheapest of the {n} cities at {rs(cheap[3], 0)} per gram and {dear[0]} the dearest at {rs(dear[3], 0)}, a gap of {rs(hi - lo, 0)} per gram.')
    faqs = [
        (f'What is the gold rate in {state} today?',
         f'On {G.ASOF}, 24K gold is {rs(T[24])} per gram ({rs(T[24] * 10)} per 10 grams), 22K is {rs(T[22])} per gram ({rs(T[22] * 10)} per 10 grams) and 18K is {rs(T[18])} per gram '
         f'({rs(T[18] * 10)} per 10 grams)' + ('' if own else f', {where}') + '. These rates are before 3% GST, making charges and the hallmarking fee.'),
        (f'What is the 22 carat gold rate in {state} today?',
         f'22K (916) gold is {rs(T[22])} per gram in {state} today, or {rs(T[22] * 10)} per 10 grams, before 3% GST and making charges.'),
        (f'Is the gold rate the same in every city of {state}?',
         (spread + ' ' if multi else '') + 'Local taxes and levies, transport and insurance, local demand and dealers\' margins all differ a little from city to city, so check the city page for your jeweller\'s market.'),
        (f'How is the gold price decided in {state}?',
         'The benchmark is set from the international gold price, the dollar-rupee rate and import duty, and published by the India Bullion and Jewellers Association (IBJA). '
         f'Jewellers in {state} follow it, then add the local difference and their own margin on top.'),
        (f'How much did the gold rate change today in {state}?',
         f'24K gold fell {rs(-D1[24])} per gram ({abs(P1[24]):.2f}%) from yesterday\'s {rs(m.Y[24])}, to {rs(T[24])}.'),
    ]
    crumbs_vis = [('Home', '/'), ('Markets', '/markets'), ('Gold Rates', HUB), (f'Gold Rate Today in {state}', None)]
    crumbs_ld = [('Home', S.DOMAIN + '/'), ('Markets', S.DOMAIN + '/markets'), ('Gold Rates', S.DOMAIN + HUB), (f'Gold Rate Today in {state}', url)]
    sec = m.DM.section
    overview = (f'<section class="ds-section" id="state-overview"><h2>Today\'s Gold Rate in {state} at a Glance</h2>'
                f'<div class="ds-prose"><p>The <b>24 carat gold rate in {state} today is {rs(T[24])} per gram</b> ({rs(T[24] * 10)} per 10 grams)' + ('' if own else f', shown for {main}') + '. '
                f'<b>22 carat gold is {rs(T[22])} per gram</b> ({rs(T[22] * 10)} per 10 grams) and <b>18 carat gold is {rs(T[18])} per gram</b> ({rs(T[18] * 10)} per 10 grams). '
                f'All three are down {abs(P1[24]):.2f}% from yesterday.</p><ul>'
                + (f'<li>{spread}</li>' if multi else '')
                + '<li>A jeweller\'s bill adds 3% GST, making charges, wastage and the hallmarking fee to these rates: <a href="#cost-calculator">work out the total</a>.</li></ul></div>\n'
                + S.links('Learn more:', [('#cost-calculator', 'Gold price calculator'), ('#invest-gold', 'Ways to invest in gold'), (HUB, 'Gold rate in India')])
                + '</section>\n')
    what = 'cities' if places else 'nearby cities'
    cities_sec = sec('state-cities', f'Gold Rate in {state} Cities Today' if places else f'Gold Rate in {state} and Nearby Cities',
                     f'<p class="ds-prose">24K, 22K and 18K gold per gram in {len(table)} {what}, with the 24K difference from {main}. Open a city for its 10-day history and buying guide.</p>'
                     + city_table(m, table, main, f'Gold rate per gram in {state} {what}', more=12, noun=what))
    why = (sec('state-differ', f'Why Gold Rates Differ Between {state} Cities', m.DM.features(m.CITY_WHY, 2, plain=True) +
             '<p class="ds-asof">Compare the day\'s rate with your jeweller\'s, and read the rate and the charges as two separate lines.</p>') if multi else '')
    near = sec('other-states', 'Gold Rate Today in Other Cities and States',
               '<p class="ds-prose">Gold rates in other major cities and in other states, today.</p>' + pills('Gold rate in major cities', G.MAJOR, skip=places) + pills('Gold rate by state', [x for x in G.STATES if x != state]) + m.every_place_fold(''))
    main_html = overview + cities_sec + why + m.faq_block(faqs, f'Gold Rate in {state}: Frequently Asked Questions', 'What people ask about today\'s rate, using the figures on this page.') + near + m.sections()['source']
    S.reset()
    secs = [('state-overview', 'At a glance'), ('state-cities', 'Cities')] + ([('state-differ', 'Why it differs')] if multi else []) + [('faq', 'FAQs'), ('other-states', 'Other states')]
    page = common(m, h1, lead, secs, main_html, crumbs_vis, f'Gold Rate Today in {state}', f'Gold rate in {state}', title, desc, url, f'Gold Rate Today in {state} | Indiabulls Securities',
                  ld(m, state, url, title, desc, crumbs_ld, faqs), 'state-overview', False)
    return f'gold-rate-today-in-{sl}', finish(m, page, G.SLUG(G.ANCHOR.get(main, main) if main not in G.MAJOR else main))


def city_page(name):
    """A city with no five-tab page of its own: one page with the price block, today against yesterday, nearby cities, the last ten days and the questions."""
    m = _load(name)
    S.reset()
    sections = m.sections(); P = m.PAGES['overview']; PL = m.PL; st = PL['state']; sec = m.DM.section
    anchor = PL['anchor']
    near = sec('nearby-cities', f'Gold Rate in Cities near {name}',
               f'<p class="ds-prose">24K, 22K and 18K gold per gram in {name} and the cities near it, with the 24K difference from {name}.</p>'
               + city_table(m, [name] + PL['nearby'], name, f'Gold rate per gram in {name} and nearby cities', own=name))
    faq = m.faq_block(m.faq_of('overview'), P['faq_h'], P['faq_i'])
    main_html = (sections['overview'] + sections['today-vs-yesterday'] + near + sections['history-10d'] + faq + sections['local-market']
                 + sections['other-cities'] + sections['source'])
    S.reset()
    secs = [('overview', 'At a glance'), ('today-vs-yesterday', 'Vs yesterday'), ('nearby-cities', 'Nearby'), ('history-10d', '10 days'), ('faq', 'FAQs'), ('other-cities', 'Other cities')]
    crumbs_vis = [('Home', '/'), ('Markets', '/markets'), ('Gold Rates', HUB)] + ([(f'Gold Rate in {st}', m.STATE_HREF)] if PL['has_state'] else []) + [(f'Gold Rate Today in {name}', None)]
    page = common(m, P['h1'], m.LEAD, secs, main_html, crumbs_vis, f'Gold Rate Today in {name}', f'Gold rate in {name}', P['title'], P['desc'], m.URL, P['og'], m.ld('overview'), 'overview', False, name)
    return f'gold-rate-today-in-{PL["slug"]}', finish(m, page, G.SLUG(anchor))


def india_page():
    m = _load(G.BENCH)
    m.BASE = '../../'                  # this page sits one folder higher than the city and state pages
    S.reset()
    rs, T, D1, P1 = m.rs, m.T, m.D1, m.P1; MINUS = m.MINUS
    url = S.DOMAIN + HUB
    rows = G.CITIES; lo = min(r[3] for r in rows); hi = max(r[3] for r in rows)
    cheap = [r[0] for r in rows if r[3] == lo]; dear = [r[0] for r in rows if r[3] == hi]
    lead = (f'\n  <p class="ds-price-block-lead">Today\'s benchmark gold price in India, set in Mumbai, is <b>{rs(T[24])}</b> per gram for 24 carat (99.9% pure), <b>{rs(T[22])}</b> for 22 carat (91.6%) '
            f'and <b>{rs(T[18])}</b> for 18 carat (75%). City rates run from {rs(lo, 0)} to {rs(hi, 0)} per gram for 24K gold.</p>')
    h1 = f'Gold Rate Today <span>in India ({G.ASOF})</span>'
    NCITY = sum(1 for k in G.KIND.values() if k == 'city')
    title = 'Gold Rate Today in India: 24K, 22K & 18K, City-wise | Indiabulls'
    desc = (f'Gold rate in India today ({G.ASOF}): 24K {rs(T[24], 0)}, 22K {rs(T[22], 0)} and 18K {rs(T[18], 0)} per gram, with the rate in {NCITY} cities and {len(G.STATES)} states, '
            'price history since 1964 and a calculator.')
    faqs = [
        ('What is the gold rate in India today?',
         f'On {G.ASOF}, the benchmark rate for 24K gold (99.9%) is {rs(T[24])} per gram ({rs(T[24] * 10)} per 10 grams), 22K gold (91.6%) is {rs(T[22])} per gram ({rs(T[22] * 10)} per 10 grams) and '
         f'18K gold (75%) is {rs(T[18])} per gram ({rs(T[18] * 10)} per 10 grams). These rates are before 3% GST, making charges and the hallmarking fee.'),
        ('Which city has the cheapest gold in India today?',
         f'Of the {len(rows)} major cities on this page, 24K gold is cheapest in {m._join(cheap[:4])} at {rs(lo, 0)} per gram' + (f' and dearest in {m._join(dear)} at {rs(hi, 0)}.' if hi != lo else '.')
         + ' The gap is small next to making charges and 3% GST, which decide the final bill.'),
        ('Why is the gold rate different in different cities?',
         'Local taxes and levies, transport and insurance, local demand and dealers\' margins all differ a little from city to city.'),
        ('How is the gold price decided in India?',
         'The benchmark is set from the international gold price, the dollar-rupee rate and import duty, and published by the India Bullion and Jewellers Association (IBJA), '
         'whose market is Mumbai\'s Zaveri Bazar. Jewellers and dealers add their own margin on top.'),
        ('What is the difference between 24K, 22K and 18K gold?',
         '24K gold is 99.9% pure (hallmark 999) and soft, so it is sold as coins and bars. 22K is 91.6% gold (916), mixed with other metals so ornaments hold their shape. '
         '18K is 75% gold (750), harder still, and used for diamond and studded jewellery. The rate falls with purity.'),
        ('How can I invest in gold without paying making charges?',
         'Buy Gold ETFs on NSE or BSE through a Demat account. An ETF is backed by 99.5% pure gold, is bought in units from as little as one, has no making charge or wastage, '
         'and can be sold on any market day. A yearly fund expense ratio applies.'),
    ]
    crumbs_vis = [('Home', '/'), ('Markets', '/markets'), ('Gold Rates', None)]
    crumbs_ld = [('Home', S.DOMAIN + '/'), ('Markets', S.DOMAIN + '/markets'), ('Gold Rates', url)]
    sec = m.DM.section
    sections = m.sections()
    overview = (f'<section class="ds-section" id="india-overview"><h2>Today\'s Gold Rate in India at a Glance</h2>'
                f'<div class="ds-prose"><p>The <b>24 carat gold rate in India today is {rs(T[24])} per gram</b> ({rs(T[24] * 10)} per 10 grams), the benchmark set in Mumbai. '
                f'<b>22 carat gold is {rs(T[22])} per gram</b> ({rs(T[22] * 10)} per 10 grams) and <b>18 carat gold is {rs(T[18])} per gram</b> ({rs(T[18] * 10)} per 10 grams). '
                f'All three are down {abs(P1[24]):.2f}% from yesterday.</p><ul>'
                f'<li>Across {len(rows)} major cities, 24K gold runs from {rs(lo, 0)} to {rs(hi, 0)} per gram.</li>'
                '<li>A jeweller\'s bill adds 3% GST, making charges, wastage and the hallmarking fee to these rates: <a href="#cost-calculator">work out the total</a>.</li></ul></div>\n'
                + S.links('Learn more:', [('/gold-rates/gold-rate-today-in-mumbai/price-history', 'Gold price history'), ('#cost-calculator', 'Gold price calculator'), ('#invest-gold', 'Ways to invest in gold')])
                + '</section>\n')
    cities_sec = sec('india-cities', 'Gold Rate Today in Major Indian Cities',
                     f'<p class="ds-prose">24K, 22K and 18K gold per gram in {len(rows)} major cities, with the 24K difference from Mumbai. {m.CMP} Pick a region, or a city to open its page.</p>'
                     + city_table(m, [r[0] for r in rows], 'Mumbai', 'Gold rate per gram in major Indian cities', chips=True))
    noun = lambda k: 'city' if k == 1 else 'cities'
    st_rows = ''.join(f'<tr><th scope="row"><a class="ds-link" href="/gold-rates/gold-rate-today-in-{G.SLUG(s_)}">{s_}</a><small>{len(G.STATE_PLACES[s_])} {noun(len(G.STATE_PLACES[s_]))}</small></th>'
                      f'<td>{rs(G.ROW(G.STATE_MAIN[s_])[3], 0)}</td><td>{rs(G.ROW(G.STATE_MAIN[s_])[4], 0)}</td></tr>' if G.STATE_PLACES[s_] else
                      f'<tr><th scope="row"><a class="ds-link" href="/gold-rates/gold-rate-today-in-{G.SLUG(s_)}">{s_}</a><small>Statewide rate</small></th><td>{rs(G.ROW(G.STATE_MAIN[s_])[3], 0)}</td><td>{rs(G.ROW(G.STATE_MAIN[s_])[4], 0)}</td></tr>' for s_ in G.STATES)
    states_sec = sec('india-states', 'Gold Rate by State',
                     '<p class="ds-prose">24K and 22K gold per gram in each state and union territory. Open a state for its cities.</p>'
                     f'<div class="ds-card ds-card--flush" data-ds-more="12"><div class="ds-table ds-table--compact" role="region" aria-label="Gold rate by state" tabindex="0"><table><caption class="ds-sr-only">Gold rate by state</caption>'
                     f'<thead><tr><th scope="col">State</th><th scope="col">24K</th><th scope="col">22K</th></tr></thead><tbody>{st_rows}</tbody></table></div>'
                     f'<button class="ds-card-foot" type="button" data-ds-more-btn>See all {len(G.STATES)} states</button></div>')
    groups = ''.join(f'<details class="ds-accordion" name="places"{" open" if i == 0 else ""}><summary>{st} · {n} {"city" if n == 1 else "cities"}</summary>'
                     f'<div class="ds-accordion-body"><nav class="ds-link-list ds-link-list--pills" aria-label="Gold rate in {st} cities">{pills}</nav></div></details>'
                     for i, (st, n, pills) in enumerate(m.state_groups('')))
    more = sec('other-cities', 'Gold Rate Today in Every City', '<p class="ds-prose">Today\'s gold rate in every city we cover. Open a state for its cities.</p><div>' + groups + '</div>')
    main_html = (overview + cities_sec + states_sec + sections['history-yearly'] + sections['why-rates-change'] +
                 m.faq_block(faqs, 'Gold Rate in India: Frequently Asked Questions', 'What people ask about today\'s rate, using the figures on this page.') + more + sections['source'])
    secs = [('india-overview', 'At a glance'), ('india-cities', 'Cities'), ('india-states', 'States'), ('history-yearly', 'Since 1964'), ('why-rates-change', 'Why it changes'), ('faq', 'FAQs'), ('other-cities', 'All cities')]
    dataset = {'@type': 'Dataset', 'name': 'Daily gold rate in India (24K, 22K and 18K)', 'description': 'Gold rate per gram for 24K, 22K and 18K gold in Indian cities, with the change from the previous day and yearly rates since 1964, '
               'as the IBJA and MCX spot benchmark before GST and making charges.', 'temporalCoverage': f'1964/{G.ASOF_ISO[:10]}', 'spatialCoverage': {'@type': 'Country', 'name': 'India'},
               'dateModified': G.ASOF_ISO[:10], 'creator': {'@id': S.DOMAIN + '/#org'}, 'inLanguage': 'en-IN'}
    page = common(m, h1, lead, secs, main_html, crumbs_vis, 'Gold Rates', 'Gold rate in India', title, desc, url, 'Gold Rate Today in India | Indiabulls Securities',
                  ld(m, 'India', url, title, desc, crumbs_ld, faqs, dataset), 'india-overview', False)
    return 'index', finish(m, page, 'mumbai')


def write(states=None, cities=None, hub=True):
    """states, cities: the names to print (None: all of them). hub: the India page."""
    total, names, derived = 0, [], []
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pages', 'gold-rates')
    put = lambda slug, page: (os.makedirs(os.path.join(out, slug), exist_ok=True), open(os.path.join(out, slug, 'index.html'), 'w').write(page))
    for state in (G.STATES if states is None else states):
        slug, page = state_page(state); put(slug, page); total += len(page); names.append(f'gold-rates/{slug}/index')
    for r in G.MORE:
        if G.KIND[r[0]] != 'city' or (cities is not None and r[0] not in cities): continue
        slug, page = city_page(r[0]); put(slug, page); total += len(page); names.append(f'gold-rates/{slug}/index'); derived.append(slug)
    if hub:
        slug, page = india_page()
        open(os.path.join(out, 'index.html'), 'w').write(page); total += len(page); names.append('gold-rates/index')
    open(os.path.join(out, 'derived.txt'), 'w').write('\n'.join(derived) + '\n')
    G.use(G.BENCH); importlib.reload(gold)
    return total, names


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {len(names)} gold region pages ({n:,} bytes)')
