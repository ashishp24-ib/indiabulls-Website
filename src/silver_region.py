#!/usr/bin/env python3
"""The silver pages that are not a five-tab city: a page for each state and the India page (/silver-rates). Same pieces as the gold state and India pages (src/gold_region.py)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shell as S
import demat as DM
import gold as GD
import gold_data as G
import silver_data as V
import silver as SV

rs, r2, inr, MINUS, SD, GU, HUB = SV.rs, SV.r2, SV.inr, SV.MINUS, SV.SD, SV.GU, SV.HUB
chgc, sgp, word = SV.chgc, SV.sgp, SV.word
OUT = os.path.join(ROOT, 'pages', 'silver-rates')


def city_table(names, base, label, chips=False, more=None, noun='cities', own=None):
    """The silver city table: 999, 925 and 800 per gram, and the 999 difference from the base."""
    b = V.row(base)[3]; rows = ''
    for c in names:
        _, st, rg, a, b2, d = V.row(c)
        sp = a - b
        spread = 'Base' if c == base else (f'+{r2(sp)}' if sp > .004 else f'{MINUS}{r2(-sp)}' if sp < -.004 else 'Same')
        link = c if c == own else f'<a class="ds-link" href="{SD(V.SLUG(c))}">{c}</a>'
        rows += f'<tr data-filter="{rg}"><th scope="row">{link}<small>{st}</small></th><td>{r2(a)}</td><td>{r2(b2)}</td><td>{r2(d)}</td><td class="ds-web-only">{spread}</td></tr>'
    chip = ('<div class="ds-chips" role="group" aria-label="Region" data-ds-chipfilter="#city-rows">' + ''.join(
        f'<button type="button" aria-pressed="{"true" if v == "all" else "false"}" data-value="{v}">{t}</button>' for v, t in (('all', 'All'), ('west', 'West'), ('north', 'North'), ('south', 'South'), ('east', 'East'))) + '</div>') if chips else ''
    big = more and len(names) > more
    return (chip + f'<div class="ds-card ds-card--flush"{f" data-ds-more={chr(34)}{more}{chr(34)}" if big else ""}><div class="ds-table ds-table--compact" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}; the last column is the 999 difference from {base}.</caption>'
            '<thead><tr><th scope="col">City</th><th scope="col">999</th><th scope="col">925</th><th scope="col">800</th><th scope="col" class="ds-web-only">999 gap</th></tr></thead>'
            f'<tbody id="city-rows">{rows}</tbody></table></div>' + (f'<button class="ds-card-foot" type="button" data-ds-more-btn>See all {len(names)} {noun}</button>' if big else '') + '</div>')


def common(p, base, h1, lead, secs, main, crumbs_vis, foot_label, bar_label, title, desc, url, og, ldj, watch, sel=''):
    hdr, rail_of, footer, bar = SV.chrome(p, foot_label, bar_label)
    cr = S.crumbs(crumbs_vis)
    top = SV.top_html(p, base, h1, lead, sel=sel) + S.secbar_plain(bar_label, secs, '#' + watch)
    main += S.links('Also see:', [(SD('mumbai') + '/calculator', 'Silver price calculator'), (SD('mumbai') + '/invest-in-silver', 'Invest in silver'), (SD('mumbai') + '/buying-guide', 'Silver buying guide'),
                                  ('/gold-rates', 'Gold rates'), ('/commodity-trading', 'Commodity trading'), ('/open-demat-account', 'Demat account')])
    main += '\n' + S.cta_card('Invest in silver with zero making charges', 'Silver ETFs, silver funds and MCX silver in one account.', 'Open a Demat account')
    html_ = S.head(title, desc, url, ldj, base, None, '', V.ASOF_ISO, og) + S.body(base, hdr, cr, top, main, rail_of('overview'), footer, bar, spacious=True)
    return html_.replace('class="ds-prose"', 'class="ds-prose ds-prose--full"')


def ld(url, title, desc, crumbs, faqs, name, state=None):
    org = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO,
           'identifier': {'@type': 'PropertyValue', 'propertyID': 'SEBI registration (stock broker)', 'value': 'INZ000036136'}}
    page = {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'en-IN', 'dateModified': V.ASOF_ISO, 'publisher': {'@id': S.DOMAIN + '/#org'}, 'breadcrumb': {'@id': url + '#crumbs'}}
    bc = {'@type': 'BreadcrumbList', '@id': url + '#crumbs', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': h} for i, (n, h) in enumerate(crumbs)]}
    faq = {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]}
    return json.dumps({'@context': 'https://schema.org', '@graph': [org, page, bc, faq]}, ensure_ascii=False, indent=1)


def other(p, skip_state=None):
    link = lambda c: SD(V.SLUG(c))
    return DM.section('other-cities', 'Silver Rate Today in Other Cities and States', '<p class="ds-prose">Silver rates in the major cities and in every state, today.</p>' +
                      SV.pills('Silver rate in major cities', V.MAJOR, link) + SV.pills('Silver rate by state', [x for x in V.STATES if x != skip_state], link))


def state_page(state):
    G.use(G.BENCH)
    main = G.STATE_MAIN[state]; own = main == state
    p = V.place(main); p['name'] = state; p['slug'] = V.SLUG(state)
    S.reset()
    T, D1, P1, Y = p['T'], p['D1'], p['P1'], p['Y']; kg = T['999'] * 1000
    priced = [c for c in G.STATE_PLACES.get(state, []) if c in V.MAJOR]
    anchor = G.ANCHOR.get(main) if own else None
    table = priced or ([anchor] + [c for c in G.NEARBY.get(anchor, []) if c in V.MAJOR][:3] if anchor else [main])
    base = main if not own else table[0]
    n = len(priced); multi = n > 1
    what = 'cities' if priced else 'places'
    sl = V.SLUG(state); url = S.DOMAIN + SD(sl)
    where = '' if own else f', shown for {main},'
    lead = SV.lead_html(p, cn=state, shown=where)
    h1 = f'Silver Rate Today <span>in {state} ({V.ASOF})</span>'
    title = f'Silver Rate Today in {state}: 999 & 925 Price per Gram | Indiabulls' if len(state) < 17 else f'Silver Rate Today in {state} | Indiabulls'
    desc = (f"Silver rate in {state} today ({V.ASOF}): 999 {r2(T['999'])} per gram ({rs(kg)} per kg), 925 {r2(T['925'])} and 800 {r2(T['800'])}. Change from yesterday and links to the major cities.")
    rows = [V.row(c) for c in priced]
    spread = ''
    if multi:
        lo = min(r[3] for r in rows); hi = max(r[3] for r in rows)
        spread = (f'The 999 rate is the same in all {n} cities today: {r2(lo)} per gram.' if abs(hi - lo) < .005 else
                  f'Across {GD._join(priced)}, 999 silver runs from {r2(lo)} to {r2(hi)} per gram.')
    faqs = [
        (f'What is the silver rate in {state} today?',
         f"On {V.ASOF}, 999 silver is {r2(T['999'])} per gram ({rs(kg)} per kg), 925 sterling is {r2(T['925'])} per gram and 800 silver is {r2(T['800'])} per gram" + ('' if own else f', shown for {main}') + '. These rates are before 3% GST and making charges.'),
        (f'What is the 925 silver rate in {state} today?', f"925 sterling silver is {r2(T['925'])} per gram in {state} today, or {rs(T['925'] * 1000)} per kg, before 3% GST and making charges."),
        (f'Is the silver rate the same in every city of {state}?', (spread + ' ' if spread else '') + "Silver rates stay close from city to city. Local taxes and levies, transport and dealers' margins differ a little, so check the city page for your market."),
        (f'How is the silver price decided in {state}?', f"The benchmark follows the international silver price, the dollar-rupee rate and import duty. Shops in {state} follow it, then add the local difference and their own margin."),
        (f'How much did the silver rate change today in {state}?', f"999 silver {word(D1['999'])} {r2(abs(D1['999']))} per gram ({abs(P1['999']):.2f}%) from yesterday's {r2(Y['999'])}, to {r2(T['999'])}."),
    ]
    overview = (f'<section class="ds-section" id="state-overview"><h2>Today\'s Silver Rate in {state} at a Glance</h2><div class="ds-prose">'
                f'<p>The <b>999 silver rate in {state} today is {r2(T["999"])} per gram</b> ({rs(kg)} per kg)' + ('' if own else f', shown for {main}') +
                f'. <b>925 sterling is {r2(T["925"])} per gram</b> and <b>800 silver is {r2(T["800"])} per gram</b>. All three {word(D1["999"])} {abs(P1["999"]):.2f}% from yesterday.</p>'
                f'<ul>' + (f'<li>{spread}</li>' if spread else '') +
                '<li>A jeweller\'s bill adds 3% GST and making charges to these rates: <a href="#cost-calculator">work out the total</a>.</li></ul></div>'
                + S.links('Learn more:', [('#cost-calculator', 'Silver price calculator'), ('#invest-silver', 'Ways to invest in silver'), (GU(sl), f'Gold rate in {state}')]) + '</section>\n')
    cities_sec = DM.section('state-cities', f'Silver Rate in {state} Cities Today' if priced else f'Silver Rate in {state} and Nearby Cities',
                            f'<p class="ds-prose">999, 925 and 800 silver per gram in {len(table)} {what}, with the 999 difference from {base}. Open a city for its 10-day history and buying guide.</p>'
                            + city_table(table, base, f'Silver rate per gram in {state} {what}', more=12, noun=what))
    main_html = overview + cities_sec + GD.faq_block(faqs, f'Silver Rate in {state}: Frequently Asked Questions', 'What people ask about today\'s rate, using the figures on this page.') + other(p, state) + SV.sections(p)['source']
    S.reset()
    secs = [('state-overview', 'At a glance'), ('state-cities', 'Cities'), ('faq', 'FAQs'), ('other-cities', 'Other states')]
    crumbs_vis = [('Home', '/'), ('Markets', '/markets'), ('Silver Rates', HUB), (f'Silver Rate Today in {state}', None)]
    crumbs_ld = [('Home', S.DOMAIN + '/'), ('Markets', S.DOMAIN + '/markets'), ('Silver Rates', S.DOMAIN + HUB), (f'Silver Rate Today in {state}', url)]
    page = common(p, '../../../', h1, lead, secs, main_html, crumbs_vis, f'Silver Rate Today in {state}', f'Silver rate in {state}', title, desc, url,
                  f'Silver Rate Today in {state} | Indiabulls Securities', ld(url, title, desc, crumbs_ld, faqs, state), 'state-overview', sel='')
    return f'silver-rate-today-in-{sl}', finish(page)


def finish(page):
    """A link to a section that lives on a city's tab pages goes to Mumbai's."""
    import re
    ids = set(re.findall(r'\bid="([^"]+)"', page)); where = {'cost-calculator': 'calculator', 'invest-silver': 'invest-in-silver', 'history-monthly': 'price-history', 'purity-guide': 'buying-guide'}
    return re.sub(r'href="#([a-z0-9-]+)"', lambda m: m.group(0) if m.group(1) in ids or m.group(1) not in where else f'href="{SD("mumbai")}/{where[m.group(1)]}#{m.group(1)}"', page)


def india_page():
    G.use(G.BENCH)
    p = V.place(G.BENCH); p['name'] = 'India'; p['slug'] = ''
    S.reset()
    T, D1, P1, Y = p['T'], p['D1'], p['P1'], p['Y']; kg = T['999'] * 1000
    url = S.DOMAIN + HUB
    rows = [V.row(c) for c in V.MAJOR]
    lo = min(r[3] for r in rows); hi = max(r[3] for r in rows)
    lead = SV.lead_html(p, cn='India', shown=', the benchmark set in Mumbai,')
    h1 = f'Silver Rate Today <span>in India ({V.ASOF})</span>'
    title = 'Silver Rate Today in India: 999 & 925 Price per Gram, kg | Indiabulls'
    desc = f"Silver rate in India today ({V.ASOF}): 999 {r2(T['999'])} per gram ({rs(kg)} per kg), 925 {r2(T['925'])}. City-wise and state-wise rates, history and calculator."
    faqs = [
        ("What is today's silver rate in India?", f"On {V.ASOF}, 999 silver is {r2(T['999'])} per gram ({rs(kg)} per kg), 925 sterling is {r2(T['925'])} per gram and 800 silver is {r2(T['800'])} per gram, the benchmark set in Mumbai. These rates are before 3% GST and making charges."),
        ('How much did the silver rate change today?', f"999 silver {word(D1['999'])} {r2(abs(D1['999']))} per gram ({abs(P1['999']):.2f}%) from yesterday's {r2(Y['999'])}, to {r2(T['999'])}."),
        ('Is the silver rate the same in every Indian city?', f"Silver rates stay close from city to city. Across the {len(V.MAJOR)} major cities on this page, 999 silver runs from {r2(lo)} to {r2(hi)} per gram. Local taxes, transport and dealers' margins explain the gap."),
        ('How is the silver price decided in India?', 'It follows the international silver price in dollars, the dollar-rupee rate and import duty. Shops and dealers add their own margin, making charges and 3% GST.'),
        ('What is the difference between 999 and 925 silver?', '999 is fine silver, 99.9% pure and soft, sold as coins and bars. 925 is sterling silver, 92.5% silver mixed with other metals so jewellery and silverware keep their shape.'),
        ('How can I invest in silver without paying making charges?', 'Buy Silver ETFs on NSE or BSE through a Demat account. There is no making charge or wastage, units can be sold on any market day, and a yearly fund expense ratio applies. You can open a Demat account with Indiabulls Securities online.'),
    ]
    overview = (f'<section class="ds-section" id="india-overview"><h2>Today\'s Silver Rate in India at a Glance</h2><div class="ds-prose">'
                f'<p>The <b>999 silver rate in India today is {r2(T["999"])} per gram</b> ({rs(kg)} per kg), the benchmark set in Mumbai. <b>925 sterling is {r2(T["925"])} per gram</b> and <b>800 silver is {r2(T["800"])} per gram</b>. All three {word(D1["999"])} {abs(P1["999"]):.2f}% from yesterday.</p>'
                f'<ul><li>Across {len(V.MAJOR)} major cities, 999 silver runs from {r2(lo)} to {r2(hi)} per gram.</li>'
                '<li>A jeweller\'s bill adds 3% GST and making charges to these rates: <a href="#cost-calculator">work out the total</a>.</li></ul></div>'
                + S.links('Learn more:', [(SD('mumbai') + '/price-history', 'Silver price history'), ('#cost-calculator', 'Silver price calculator'), ('#invest-silver', 'Ways to invest in silver')]) + '</section>\n')
    cities_sec = DM.section('india-cities', 'Silver Rate Today in Major Indian Cities',
                            f'<p class="ds-prose">999, 925 and 800 silver per gram in {len(V.MAJOR)} major cities, with the 999 difference from Mumbai. Pick a region, or a city to open its page.</p>'
                            + city_table(V.MAJOR, 'Mumbai', 'Silver rate per gram in major Indian cities', chips=True))
    noun = lambda k: 'city' if k == 1 else 'cities'
    pr = lambda s_: V.row(G.STATE_MAIN[s_])
    st_rows = ''.join(f'<tr><th scope="row"><a class="ds-link" href="{SD(V.SLUG(s_))}">{s_}</a><small>{len([c for c in G.STATE_PLACES.get(s_, []) if c in V.MAJOR])} {noun(len([c for c in G.STATE_PLACES.get(s_, []) if c in V.MAJOR]))} with a page</small></th>'
                      f'<td>{r2(pr(s_)[3])}</td><td>{r2(pr(s_)[4])}</td></tr>' for s_ in V.STATES)
    states_sec = DM.section('india-states', 'Silver Rate by State',
                            '<p class="ds-prose">999 and 925 silver per gram in each state and union territory. Open a state for its rate and nearby cities.</p>'
                            f'<div class="ds-card ds-card--flush" data-ds-more="12"><div class="ds-table ds-table--compact" role="region" aria-label="Silver rate by state" tabindex="0"><table><caption class="ds-sr-only">Silver rate by state</caption>'
                            f'<thead><tr><th scope="col">State</th><th scope="col">999</th><th scope="col">925</th></tr></thead><tbody>{st_rows}</tbody></table></div>'
                            f'<button class="ds-card-foot" type="button" data-ds-more-btn>See all {len(V.STATES)} states</button></div>')
    ratio = p['gold24'] / T['999']
    gl = ''.join(GD.tile(k, v) for k, v in (('Gold 24K per gram', rs(p['gold24'])), ('Silver 999 per gram', r2(T['999'])), ('Gold : silver', f'~{ratio:.1f}×')))
    gold_sec = DM.section('gold-rate', 'Gold Rate and Silver Rate in India', f'<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-3">{gl}</dl>'
                          f'<p class="ds-asof">About {ratio:.0f} grams of silver buy 1 gram of 24K gold at today\'s rates.</p>' + S.links('See also:', [('/gold-rates', 'Gold rate in India')]))
    why = DM.section('why-rates-change', 'What Moves the Silver Rate in India?',
                     '<p class="ds-prose">Silver is priced in dollars worldwide and quoted in rupees per kg in India, so every city follows the international price and the rupee. It moves with six things.</p>' + DM.features(SV.drivers('India'), 2))
    main_html = overview + cities_sec + states_sec + gold_sec + why + GD.faq_block(faqs, 'Silver Rate in India: Frequently Asked Questions', 'What people ask about today\'s rate, using the figures on this page.') + other(p) + SV.sections(p)['source']
    S.reset()
    secs = [('india-overview', 'At a glance'), ('india-cities', 'Cities'), ('india-states', 'States'), ('gold-rate', 'Gold'), ('why-rates-change', 'Why it changes'), ('faq', 'FAQs'), ('other-cities', 'Other cities')]
    crumbs_vis = [('Home', '/'), ('Markets', '/markets'), ('Silver Rates', None)]
    crumbs_ld = [('Home', S.DOMAIN + '/'), ('Markets', S.DOMAIN + '/markets'), ('Silver Rates', url)]
    page = common(p, '../../', h1, lead, secs, main_html, crumbs_vis, 'Silver Rates', 'Silver rate in India', title, desc, url,
                  'Silver Rate Today in India | Indiabulls Securities', ld(url, title, desc, crumbs_ld, faqs, 'India'), 'india-overview', sel='')
    return finish(page)


def write(states=None, hub=True):
    total, names = 0, []
    for st in (V.STATES if states is None else states):
        slug, page = state_page(st)
        os.makedirs(os.path.join(OUT, slug), exist_ok=True); open(os.path.join(OUT, slug, 'index.html'), 'w').write(page); total += len(page); names.append(f'silver-rates/{slug}/index')
    if hub:
        page = india_page(); os.makedirs(OUT, exist_ok=True); open(os.path.join(OUT, 'index.html'), 'w').write(page); total += len(page); names.append('silver-rates/index')
    G.use(G.BENCH)
    return total, names


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {len(names)} silver region pages ({n:,} bytes)')
