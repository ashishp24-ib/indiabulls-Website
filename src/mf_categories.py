"""/mutual-funds/category: every mutual fund category with what it holds, a way to choose one, and how each is taxed.
The names, icons and side lists are those of the category pages (mf_category.py). A card becomes a link when its page is added to C.CATEGORIES. Run: python3 src/mf_category.py"""
import json, os, re
import mf_category as C
from mf_icons import icon
S, E = C.S, C.E

PATH = '/mutual-funds/category'
UPDATED = '2026-12-29'
TITLE = f'Types of Mutual Funds: All Categories {C.YEAR} | Indiabulls'
DESC = f'Types of mutual funds in India: equity, debt, hybrid, index and more. Compare categories by risk, 3 year returns, time horizon and tax ({C.YEAR}).'
LEAD = 'Compare all types of mutual funds in India: large cap, mid cap, small cap, ELSS, liquid, hybrid, gold and index funds, with 3 year returns, risk and tax.'

# section id, section bar label, heading, one line on the group, then (name as in C.ALL_CATEGORIES, what it holds)
GROUPS = [
    ('equity', 'Equity', 'Equity mutual funds: types and returns', 'Equity mutual funds invest mainly in shares. Compare large cap, mid cap, small cap, flexi cap and ELSS funds for goals five years or more away.', [
        ('Large Cap', 'At least 80% in the 100 largest listed companies.'), ('Mid Cap', 'At least 65% in companies ranked 101 to 250 by size.'),
        ('Small Cap', 'At least 65% in companies ranked 251 and below.'), ('Flexi Cap', 'Shares of any size, in any mix the manager chooses.'),
        ('Multi Cap', 'At least 25% each in large, mid and small companies.'), ('Large & Mid Cap', 'At least 35% each in large and mid sized companies.'),
        ('ELSS', 'Tax saving equity fund with a 3 year lock-in.'), ('Focused', 'A tight portfolio of no more than 30 shares.'),
        ('Value Oriented', 'Shares that look cheap against what the business is worth.'), ('Contra', 'Shares that are out of favour with the market.'),
        ('Dividend Yield', 'Companies that pay higher dividends for their price.'), ('Sectoral', 'At least 80% in one sector, such as banking or pharma.'),
        ('Thematic', 'At least 80% in one idea that runs across sectors.'), ('International', 'Shares of companies listed outside India.')]),
    ('sectors', 'Sectors', 'Sectoral and thematic mutual funds', 'Sector funds invest in one industry and thematic funds in one idea. Both are more concentrated than diversified equity funds.', [
        ('Infrastructure', 'Construction, power, transport and related companies.'), ('PSU', 'Shares of government owned companies.'),
        ('Energy', 'Oil, gas, power and renewable energy companies.'), ('Consumption', 'Companies that sell to households.'),
        ('Banking', 'Banks and financial services companies.'), ('Technology', 'Software, IT services and digital companies.')]),
    ('debt', 'Debt', 'Debt mutual funds: types and returns', 'Debt mutual funds lend to the government and companies. Liquid, overnight, corporate bond and gilt funds differ mainly by how soon you need the money.', [
        ('Liquid', 'Debt that matures within 91 days.'), ('Overnight', 'Securities that mature in 1 day.'),
        ('Ultra Short Duration', 'Now called ultra short term: duration of 3 to 6 months.'), ('Low Duration', 'Now ultra short to short term: 6 to 12 months.'),
        ('Money Market', 'Money market instruments of up to 1 year.'), ('Short Duration', 'Now called short term: duration of 1 to 3 years.'),
        ('Corporate Bond', 'At least 80% in the highest rated company bonds.'), ('Banking and PSU', 'At least 80% in debt of banks and public sector bodies.'),
        ('Gilt', 'At least 80% in government securities.'), ('Gilt with 10 year Constant Duration', 'Government securities held at about 10 years’ duration.'),
        ('Medium Duration', 'Now called medium term: duration of 3 to 4 years.'), ('Medium to Long Duration', 'Now medium to long term: duration of 4 to 7 years.'),
        ('Long Duration', 'Now called long term: duration of more than 7 years.'), ('Dynamic Bond', 'Now called dynamic term: shifts between short and long bonds.'),
        ('Credit Risk', 'At least 65% in company bonds below the top rating.'), ('Floater', 'Now floating interest rate: at least 65% floating rate debt.'),
        ('Sectoral Debt', 'At least 80% in highly rated debt of one sector.'),
        ('Target Maturity', 'Bonds that mature around a set date.')]),
    ('hybrid', 'Hybrid', 'Hybrid mutual funds: types and returns', 'Hybrid mutual funds mix shares and debt. Balanced advantage, multi asset allocation and arbitrage funds differ by how much equity risk they carry.', [
        ('Aggressive Hybrid', '65% to 80% in shares, the rest mainly in debt.'), ('Conservative Hybrid', '10% to 25% in shares, the rest mainly in debt.'),
        ('Balanced Hybrid', '40% to 60% each in shares and debt.'), ('Dynamic Asset Allocation', 'Shifts between shares and debt; also called balanced advantage.'),
        ('Multi Asset Allocation', 'At least three asset classes, 10% or more in each.'), ('Arbitrage', 'Earns from price gaps between the cash and futures markets.'),
        ('Equity Savings', 'A blend of shares, arbitrage and debt.')]),
    ('commodities', 'Gold, silver', 'Gold funds and silver funds', 'Gold and silver funds let you invest in precious metals by SIP, without a Demat account or storage.', [
        ('Gold', 'Invests in gold through gold ETF units.'), ('Silver', 'Invests in silver through silver ETF units.')]),
    ('passive', 'Index, others', 'Index funds, ETFs and fund of funds', 'Passive and goal based funds: index funds and ETFs copy a market index, and fund of funds invest in other schemes.', [
        ('Index Funds', 'Copies an index such as the Nifty 50, at low cost.'), ('ETFs', 'An index or commodity fund that trades like a share.'),
        ('Fund of Funds', 'Invests in other mutual funds instead of shares or bonds.'), ('Passive ELSS', 'A tax saving index fund with a 3 year lock-in.'),
        ('Life Cycle Funds', 'New in 2026: the mix turns safer as a target year nears.'), ('Children’s Funds', 'Ended as a category by SEBI in 2026.'),
        ('Retirement Funds', 'Ended as a category by SEBI in 2026.')]),
]

PICK = [('A few days to 3 months', 'Overnight, Liquid', 'Low to moderate'), ('3 months to 1 year', 'Ultra Short Duration, Low Duration, Money Market', 'Low to moderate'),
        ('1 to 3 years', 'Short Duration, Corporate Bond, Banking and PSU, Arbitrage', 'Moderate'),
        ('3 to 5 years', 'Conservative Hybrid, Equity Savings, Dynamic Asset Allocation', 'Moderate to high'),
        ('5 years or more', 'Large Cap, Flexi Cap, Index Funds, Aggressive Hybrid', 'Very high'),
        ('7 years or more, with higher risk', 'Mid Cap, Small Cap', 'Very high')]
COMPARE = [('Equity funds', 'Mostly company shares', 'Very high', '5 years or more', 'Equity rules'),
           ('Debt funds', 'Bonds and money market instruments', 'Low to moderately high', 'Days to 3 years or more', 'Slab rate'),
           ('Hybrid funds', 'Shares and debt, sometimes gold', 'Low to very high', '1 to 5 years or more', 'Depends on the share of equity'),
           ('Index funds and ETFs', 'What their index or metal holds', 'Same as what they follow', 'Depends on the index', 'Depends on what they hold')]
OTHER = [('By investment goal', 'Growth, income, liquidity, tax saving', 'What the money is meant to do'),
         ('By structure', 'Open-ended, close-ended, interval', 'When you can buy and sell units'),
         ('By management', 'Active, passive', 'A manager picks holdings, or the fund copies an index'),
         ('By plan', 'Direct, regular', 'A direct plan has no distributor commission, so it costs less'),
         ('By payout', 'Growth, IDCW', 'Gains stay invested, or are paid out from time to time')]

TAX = [('Equity funds, and hybrid or other funds with 65% or more in Indian shares', 'Held up to 12 months: 20%. Longer: 12.5% on gains above ₹1.25 lakh a year.'),
       ('Debt funds, units bought on or after 1 April 2023', 'Added to your income and taxed at your slab rate.'),
       ('Gold and silver funds that are not listed', 'Held up to 24 months: slab rate. Longer: 12.5%.'),
       ('Listed gold and silver ETFs', 'Held up to 12 months: slab rate. Longer: 12.5%.')]
FAQS = [
    ('What are the types of mutual funds in India?', 'The main types are equity funds, which buy shares; debt funds, which lend through bonds and short-term paper; hybrid funds, which do both; and index funds, ETFs, fund of funds and life cycle funds.'),
    ('What are equity mutual funds?', 'Funds that invest mainly in company shares. They are grouped by company size, such as large cap and small cap, or by style, such as value, contra and ELSS.'),
    ('What are debt mutual funds?', 'Funds that lend to the government and companies through bonds and money market instruments. Liquid, overnight, corporate bond and gilt funds are examples.'),
    ('What are hybrid mutual funds?', 'Funds that hold both shares and debt in one scheme. Aggressive hybrid, balanced advantage, multi asset allocation and arbitrage funds are common types.'),
    ('How many mutual fund categories are there as per SEBI?', 'SEBI groups schemes into around 40 categories. This page lists more, because it also covers popular sector themes and fund types that investors search for by name.'),
    ('Which type of mutual fund is best for beginners?', 'There is no single best one. For long term goals many start with an index, large cap or flexi cap fund; for money needed within a year, a liquid fund.'),
    ('Which type of mutual fund gives the highest return?', 'No type does so every year. Over long periods equity funds have usually earned more than debt funds, with much larger falls on the way. Past returns do not assure future ones.'),
    ('Which mutual fund category has the lowest risk?', 'Overnight funds, followed by liquid funds, carry the least risk among mutual funds. They can still lose value and are not insured like bank deposits.'),
    ('What is the difference between large cap, mid cap and small cap funds?', 'It is the size of the companies. Large cap funds invest in the top 100 by market value, mid cap in those ranked 101 to 250, and small cap in 251 and below. Smaller companies usually swing more.'),
    ('Which mutual fund category saves tax under 80C?', 'ELSS funds qualify for the section 80C deduction of up to ₹1.5 lakh under the old tax regime, with a 3 year lock-in. The new regime does not give this deduction.'),
    ('What is the difference between active and passive mutual funds?', 'In an active fund the manager chooses what to hold. A passive fund, such as an index fund or ETF, copies an index and usually charges less.'),
    ('What is the difference between direct and regular mutual funds?', 'Both hold the same portfolio. A direct plan is bought from the fund house or a direct platform and pays no distributor commission, so its expense ratio is lower.'),
    ('Why does SEBI categorise mutual funds?', 'So that schemes with the same name hold similar things and can be compared, and so that a fund house cannot run several near identical schemes in one category.'),
    ('What are the new SEBI mutual fund categories in 2026?', 'SEBI’s circular of 26 February 2026 added life cycle funds and a sectoral debt category, and ended the children’s and retirement fund categories.'),
]


# what SEBI changed, as searched for after its February 2026 circular
CHANGES = [('Life cycle funds added', 'A new category whose mix of shares and debt turns safer as a target year nears.'),
           ('Children’s and retirement funds ended', 'The solution oriented categories stopped taking new investments.'),
           ('Debt categories renamed', 'Several are now named by term: short duration is now short term, for example.'),
           ('Sectoral debt funds added', 'Debt funds that lend within one sector.'),
           ('Limits on overlap', 'Sectoral and thematic schemes must hold portfolios less alike, with a period to comply.')]


def facts_of(href):
    """(risk level, average 3 year return of the largest schemes) of the category at an address."""
    import mf_pages as P, mf_editorial as ED
    page = next((p for p in P.T.PAGES + P.T.HUBS if p['path'] == href), None)
    if page:
        rows, risk = P.schemes(page)[:P.SHOWN], ED.E[page['slug']][3]
    elif href.endswith('/liquid-funds'):
        rows, risk = sorted((f for f in P.ALL if 'Liquid Fund' in f['cat']), key=lambda f: -(f['size'] or 0))[:P.SHOWN], 'Low to moderate'
    else:
        return 'Very high', None      # index funds mix many indices, so one average would mislead
    have = [f for f in rows if f['r3'] is not None]
    return risk, C.mean(rows, 'r3') if len(have) >= 3 else None


SHORT = {'Gilt with 10 year Constant Duration': '10Y Gilt'}


def cards(names, built):
    """Compact tiles, as brokers list categories: icon, name, one figure. What each holds is set out lower on the page."""
    out = ''
    for name, _ in names:
        a3 = facts_of(built[name])[1]
        tail = '' if name.endswith(('Funds', 'ETFs')) else '<span class="ds-sr-only"> mutual funds</span>'
        line = f'<small>3Y avg. <b>{C.pct(a3)}</b></small>' if a3 is not None else ''
        if name in ('Children’s Funds', 'Retirement Funds'):
            line = '<small>Category ended by SEBI</small>'
        out += (f'<li><span class="ds-features-icon" aria-hidden="true">{icon(name)}</span>'
                f'<div><h3><a class="ds-link" href="{built[name]}">{E(SHORT.get(name, name))}{tail}</a></h3>{line}</div></li>')
    return f'<ul class="ds-features ds-features--compact ds-features--web-3">{out}</ul>'   # three across on a computer


# the two categories with no editorial note of their own
EXTRA = {'Liquid': ('A few days to 3 months', 'Low to moderate'), 'Index Funds': ('5 years or more for share indices', 'Depends on the index')}


# link text in the list: the phrase searched for, where the tile's short name is not it
ANCHOR = {'Dynamic Asset Allocation': 'Balanced advantage (dynamic asset allocation) funds', 'ETFs': 'Exchange traded funds (ETFs)', 'Fund of Funds': 'Fund of funds',
          'Gilt with 10 year Constant Duration': '10 year constant duration gilt funds', 'Ultra Short Duration': 'Ultra short term (ultra short duration) funds',
          'Multi Asset Allocation': 'Multi asset allocation funds', 'Index Funds': 'Index mutual funds', 'Children’s Funds': 'Children’s mutual funds'}


# the risk label a category usually carries, lowest first, and who it tends to suit
LEVELS = [('Low', 'Money needed in days'), ('Low to moderate', 'Money needed in months'), ('Moderate', 'One to three years'),
          ('Moderately high', 'About three years, small swings are fine'), ('High', 'Three years or more'), ('Very high', 'Five years or more')]


def by_risk(built):
    """Categories grouped by the risk note each one carries, so this table and the full list below agree."""
    import mf_content as T, mf_editorial as ED
    slugs = {p['path']: p['slug'] for p in T.PAGES + T.HUBS}
    at = {}
    for _, _, _, _, names in GROUPS:
        for n, _ in names:
            note = ED.E.get(slugs.get(built[n]))
            risk = note[3] if note else EXTRA[n][1]
            at.setdefault(risk, []).append(f'<a class="ds-link" href="{built[n]}">{E(SHORT.get(n, n))}</a>')
    rows = [(level, ', '.join(at[level][:6]), suits) for level, suits in LEVELS if level in at]
    return C.section('risk', 'Types of mutual funds by risk',
                     C.prose('<p>Every scheme carries a risk label from low to very high. These are the usual labels by category; check the label of the scheme you pick.</p>')
                     + C.text_table('Mutual fund categories by risk level', ['Risk level', 'Categories', 'Often suits'], rows, True)
                     + S.links('Fund lists by risk:', [('/mutual-funds/low-risk-funds', 'Low risk funds'), ('/mutual-funds/moderate-risk-funds', 'Moderate risk funds'),
                                                       ('/mutual-funds/high-risk-funds', 'High risk funds')]))


CHOOSE = [('Start with the goal', 'Decide what the money is for and when you will need it.'),
          ('Know your risk', 'Ask how much fall in value you can sit through without selling.'),
          ('Compare like with like', 'Judge a fund against others in its own category, over more than one period.'),
          ('Check the cost', 'A lower expense ratio leaves more of the return with you. Direct plans cost less.')]


FOLDS = {'equity': 'Equity funds', 'sectors': 'Sector and theme funds', 'debt': 'Debt funds', 'hybrid': 'Hybrid funds',
         'commodities': 'Gold and silver funds', 'passive': 'Index funds, ETFs and others'}


def meanings(built):
    """Every category in a fold per group: what it invests in, how long to stay and its risk."""
    import mf_content as T, mf_editorial as ED
    slugs = {p['path']: p['slug'] for p in T.PAGES + T.HUBS}
    out = ''
    for sid, _, _, _, names in GROUPS:
        h2, rows = FOLDS[sid], []
        for n, holds in names:
            note = ED.E.get(slugs.get(built[n]))
            stay, risk = (note[2], note[3]) if note else EXTRA[n]
            full = E(ANCHOR.get(n) or (n if n.endswith('Funds') else n + ' mutual funds'))
            rows.append((f'<a class="ds-link" href="{built[n]}">{full}</a>', E(holds), E(stay), E(risk)))
        table = C.text_table(h2, ['Category', 'Invests in', 'Time to stay', 'Risk'], rows, True)
        out += f'<details class="ds-accordion"><summary>{h2}</summary><div class="ds-accordion-body">{table}</div></details>'
    return C.section('meaning', 'Mutual fund categories list: what each invests in',
                     C.prose('<p>SEBI fixes what every category may hold. Open a group to compare how long to stay invested and the risk.</p>') + f'<div>{out}</div>')


def side_lists():
    """This page lists every category itself, so the category card is left out beside it."""
    mark = '<div class="ds-card ds-card--flush"'
    cards_ = [mark + c for c in C.fund_lists(PATH).split(mark)[1:]]
    keep = [c for c in cards_ if '>Fund Categories</h3>' not in c]
    assert len(cards_) - len(keep) == 1
    return ''.join(keep)


# the top funds tabs: id, name, the category pages they draw on, where "see all" goes
TOPS = [('top-equity', 'Equity', ['large-cap-funds', 'mid-cap-funds', 'small-cap-funds', 'flexi-cap-funds', 'large-and-midcap-funds', 'multi-cap-funds'], '/mutual-funds/equity-funds', 'equity funds'),
        ('top-tax', 'Tax saving', ['elss-funds'], '/mutual-funds/equity-funds/elss-funds', 'ELSS funds'),
        ('top-hybrid', 'Hybrid', ['aggressive-funds', 'dynamic-asset-allocation-funds', 'multi-asset-allocation-funds'], '/mutual-funds/hybrid-funds', 'hybrid funds'),
        ('top-debt', 'Debt', ['short-duration-funds', 'corporate-bond-funds', 'banking-and-psu-funds', 'gilt-funds', 'money-market-funds'], '/mutual-funds/debt-funds', 'debt funds')]


def top_funds():
    """The five highest 5 year returns in four groups, one tab each."""
    import mf_collections as L, mf_pages as P
    tabs = C.MF.chips('Fund type', [(i, n) for i, n, *_ in TOPS])
    panels = ''
    for k, (tid, name, slugs, href, words) in enumerate(TOPS):
        rows = ''
        for f in L.top(L.big(L.pool(*slugs)), 'r5', 5):
            er = '—' if f['expense'] is None else f'{f["expense"]:.2f}%'
            label = E(f['name']) + '<small>' + P.short(f['cat']) + '</small>'
            rows += (f'<tr><th scope="row">{C.LG.named(f["name"], label)}</th><td class="ds-web-only">{er}</td>'
                     f'<td class="ds-web-only">{C.pct(f["r3"])}</td><td>{C.pct(f["r5"])}</td>'
                     f'<td class="ds-web-only"><a class="ds-button ds-button--secondary ds-button--sm" href="{S.ONB}" rel="noopener">Invest<span class="ds-sr-only"> in {E(f["name"])}</span></a></td></tr>')
        head = ('<th scope="col">Fund name</th><th scope="col" class="ds-web-only">Exp. ratio</th><th scope="col" class="ds-web-only">3Y</th><th scope="col">5Y</th>'
                '<th scope="col" class="ds-web-only"><span class="ds-sr-only">Action</span></th>')
        panels += (f'<div id="{tid}"{" hidden" if k else ""}><div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="Top {name.lower()} funds" tabindex="0">'
                   f'<table><caption class="ds-sr-only">Top {name.lower()} funds by 5 year return</caption><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div></div>'
                   f'<p><a class="ds-button ds-button--secondary" href="{href}">See all {words}</a></p></div>')
    note = (f'<p class="ds-asof">Direct plans with at least ₹{L.BIG:,} crore, ranked by yearly return over 5 years to {C.day(P.AS_OF)}. A list by rule, not a recommendation. '
            'Past returns do not tell what comes next.</p>')
    return C.section('top-funds', f'Best performing mutual funds in India {C.YEAR}', f'<div class="ds-section-head">{tabs}</div><div>{panels}</div>' + note)


def build():
    S.reset()
    import mf_pages as P
    built = dict(C.CATEGORIES)
    listed = [n for g in GROUPS for n, _ in g[4]]
    assert sorted(listed) == sorted(n for _, names in C.ALL_CATEGORIES for n in names), 'the page and the side list name different categories'
    debt_link = f'<a class="ds-link ds-link--arrow" href="{built["All debt funds"]}">Compare debt fund returns</a>'
    secs = [('equity', 'Equity'), ('debt', 'Debt'), ('hybrid', 'Hybrid'), ('passive', 'Index & ETFs'), ('top-funds', 'Top funds'), ('choose', 'By goal'),
            ('risk', 'By risk'), ('compare', 'Compare'), ('how-to-choose', 'How to choose'), ('tax', 'Tax'), ('faq', 'FAQs')]
    groups = ''.join(C.section(sid, h2, C.prose(f'<p>{line}</p>') + cards(names, built) + (debt_link if sid == 'debt' else '')) for sid, _, h2, line, names in GROUPS)
    # each category named in the picker is a link to its page
    def linked(text):
        return ', '.join(f'<a class="ds-link" href="{built[n]}">{n}</a>' if n in built else n for n in text.split(', '))
    pick = [(a, linked(b), c) for a, b, c in PICK]
    main = groups + top_funds()
    main += C.section('choose', 'Which mutual fund is best for your goal?', C.prose('<p>Start with when you need the money, then check how much fall in value you can sit through.</p>')
                      + C.text_table('Mutual fund categories by time and risk', ['You need the money in', 'Categories to look at', 'Risk'], pick, True)
                      + '<p class="ds-asof">A guide, not advice. Returns are not fixed.</p>'
                      + S.links('Plan with:', [('/calculators/sip-calculator', 'SIP calculator'), ('/calculators/lumpsum-calculator', 'Lumpsum calculator'), ('/calculators/swp-calculator', 'SWP calculator')]))
    main += by_risk(built)
    main += C.section('compare', 'Equity vs debt vs hybrid mutual funds',
                      C.prose('<p>The four main types differ in what they hold, how much they can fall and how they are taxed.</p>')
                      + C.text_table('Main types of mutual funds compared', ['Type', 'What it holds', 'Risk', 'Time to stay', 'Tax'], COMPARE, True)
                      + C.prose('<h3>Other ways to classify mutual funds</h3>')
                      + C.text_table('Other ways to group mutual funds', ['Grouping', 'Types', 'What differs'], OTHER, True))
    main += C.section('how-to-choose', 'How to choose a mutual fund category', C.features([(None, a, b) for a, b in CHOOSE], 2))
    main += C.section('how', 'How to invest in mutual funds online', C.steps_block())
    main += meanings(built)
    main += C.section('sebi', 'SEBI mutual fund categories 2026: what changed',
                      C.prose('<p>SEBI defines what each category may hold, so that schemes with the same name can be compared. Its circular of 26 February 2026 changed several of them.</p>')
                      + C.prose('<ul>' + ''.join(f'<li><b>{a}:</b> {b}</li>' for a, b in CHANGES) + '</ul>'))
    main += C.section('tax', 'Mutual fund taxation by category', C.prose('<p>Tax depends on what the fund holds and how long you keep the units.</p>') + C.text_table('Tax on mutual fund gains by category', ['Fund type', 'How gains are taxed'], TAX, True)
                      + '<p class="ds-asof">Rules as of December 2026, for resident individuals, before surcharge and cess. Check your case with a tax adviser.</p>')
    lists = side_lists()
    main += (f'<section class="ds-section ds-cta--no-rail" id="explore"><h2>Explore mutual funds</h2>{lists}</section>\n'
             + S.faq_section(FAQS, 'FAQs on types of mutual funds')
             + '<p class="ds-asof">Mutual fund investments are subject to market risks. Read all scheme related documents carefully before investing.</p>\n')

    url = S.DOMAIN + PATH
    crumbs = [('Home', '/'), ('Mutual Funds', '/mutual-funds'), ('Categories', None)]
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': url + '#page', 'url': url, 'name': TITLE, 'description': DESC, 'inLanguage': 'en-IN', 'dateModified': UPDATED},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': t, 'item': S.DOMAIN + (h or PATH)} for k, (t, h) in enumerate(crumbs)]},
        {'@type': 'ItemList', 'name': 'Mutual fund categories', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': n, **({'url': S.DOMAIN + built[n]} if n in built else {})} for k, n in enumerate(listed)]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': x}} for q, x in FAQS]}]}, ensure_ascii=False, indent=1)

    stock = open(os.path.join(C.ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    popular = [('/ipo', 'Upcoming IPOs'), ('/open-demat-account', 'Open Demat Account'), ('/stock', 'Stocks A to Z'), ('/indices', 'All indices'), ('/calculators', 'Calculators')]
    base = '../' * (PATH.count('/') + 1)
    hdr = S.header([(PATH, 'M', 'Mutual Fund Categories', 'Mutual funds'), ('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE')])
    cr = lambda: S.crumbs(crumbs)
    head = S.head(TITLE, DESC, url, ld, base, None, '', UPDATED + 'T23:00:00+05:30', TITLE).replace('content="index, follow, max-image-preview:large, max-snippet:-1"', 'content="noindex, follow"', 1)
    rail = C.rail_box('Invest in mutual funds', PATH).replace(C.fund_lists(PATH), lists)
    assert 'Fund Categories</h3>' not in rail
    bar = C.bottom_bar('Mutual funds', 'SIP or one-time')
    head_block = (f'<section id="top" aria-label="Mutual fund categories"><div class="ds-price-block"><h1 class="ds-price-block-title">Types of Mutual Funds <span>all categories in India {C.YEAR}</span></h1>'
                  f'<p class="ds-price-block-lead">{LEAD}</p></div>'
                  + f'<p class="ds-asof">{len(listed)} categories. 3Y avg. is the average yearly return over 3 years of the largest direct plans, to {C.day(UPDATED)}. Past returns do not tell what comes next.</p>'
                  + '</section>\n')
    top = head_block + S.secbar_plain('Fund categories', secs, '#equity')
    return head + S.body(base, hdr, cr(), top, main, rail, S.footer(cr(), 'Popular', popular, tab('ft-2'), tab('ft-3'), C.day(UPDATED), 'Categories: SEBI.'), bar)


def write():
    p = os.path.join(C.ROOT, 'pages', 'mutual-funds', 'category', 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = build(); open(p, 'w', encoding='utf-8').write(s)
    return len(s), ['mutual-funds/category/index']
