"""Mutual fund category pages (/mutual-funds/<slug>): the fund list with returns, then what the category is, its types, risks, tax and how to invest.
Returns: src/mf_category_nav.json (AMFI NAVs, Direct plan, growth). One entry of PAGES is one category page. Run: python3 src/mf_category.py"""
import datetime, html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'src'), os.path.join(ROOT, 'tools')]
import shell as S
import render as R
import logos as LG
from demat import features
import mf as MF
import mf_content
from mf_icons import icon

E = html.escape
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
NAVS = json.load(open(os.path.join(ROOT, 'src', 'mf_category_nav.json')))['funds']
META = json.load(open(os.path.join(ROOT, 'src', 'mf_category_meta.json')))['funds']   # risk, expense ratio and fund size, by AMFI scheme code
RISKS = ['Low', 'Low to Moderate', 'Moderate', 'Moderately High', 'High', 'Very High']
YEARS = (('r1', '1Y'), ('r3', '3Y'), ('r5', '5Y'))


def day(s):
    d = datetime.date.fromisoformat(s) if isinstance(s, str) else s
    return f'{d.day} {MON[d.month - 1]} {d.year}'


def pct(v):
    if v is None: return '—'
    return f'<span class="ds-change ds-change--plain ds-change--{"up" if v >= 0 else "down"}">{"" if v >= 0 else "−"}{abs(v):.2f}%</span>'


def mean(rows, key):
    v = [r[key] for r in rows if r[key] is not None]
    return sum(v) / len(v) if v else None


def section(sid, h2, body):
    return f'<section class="ds-section" id="{sid}"><h2>{h2}</h2>{body}</section>\n'


def prose(*paras):
    return '<div class="ds-prose ds-prose--full">' + ''.join(paras) + '</div>'


def bullets(items):
    return '<ul>' + ''.join(f'<li><b>{t}:</b> {x}</li>' for t, x in items) + '</ul>'


# the layout's extra blocks: key points, the types grid, the card grids and the calculator
# the types by how long the money can stay: filter value, chip label, types
TIMES = [('year', 'Up to 1 year', ['Overnight', 'Liquid', 'Ultra short term', 'Ultra short to short term', 'Money market']),
         ('mid', '1–4 years', ['Short term', 'Corporate bond', 'Banking and PSU', 'Medium term']),
         ('long', 'Long term', ['Medium to long term', 'Long term', 'Dynamic term']),
         ('gilt', 'Gilt', ['Gilt', 'Gilt, 10 year constant duration']),
         ('other', 'Others', ['Credit risk', 'Floating interest rate', 'Sectoral debt'])]
WHO = [('Money needed soon', 'An emergency fund or a payment due within a year. Liquid and money market funds suit this.'),
       ('A goal 1 to 3 years away', 'Where a fall in the share market would hurt. Short term and corporate bond funds are common choices.'),
       ('A balance to equity', 'Investors whose portfolio is mostly shares and want it to move less.'),
       ('Regular income', 'Those drawing money through a systematic withdrawal plan (SWP) from savings already invested.'),
       ('Moving into equity slowly', 'Park a lump sum in a debt fund and shift it to an equity fund through a systematic transfer plan (STP).'),
       ('First-time investors', 'Those who want to start with smaller ups and downs before taking more risk.')]
# what can change a debt fund investor's year; no forecasts
# the year in the title, description, headings and FAQ: change it here at the year end
YEAR = 2027

AHEAD = [('Interest rates', 'if rates fall, bond prices rise and longer term funds tend to gain the most; if rates rise, they tend to lose the most. Nobody can say for sure which way they will move.'),
         ('Union Budget', 'usually presented on 1 February, it can change how debt fund gains are taxed. Check the tax rules after each Budget.'),
         ('Tax year', 'under the Income-tax Act, 2025, in force from 1 April 2026, “tax year” takes the place of previous year and assessment year.'),
         ('Category names', 'SEBI renamed several debt fund types in 2026, so a fund you hold may carry a different name from the one you bought.')]
BENEFITS = [('show_chart', 'Smaller ups and downs', 'The NAV usually moves far less than that of an equity fund.'),
            ('account_balance_wallet', 'Easy to redeem', 'Open-ended funds can be redeemed on any business day.'),
            ('pie_chart', 'Balance for your portfolio', 'They can offset the swings of the shares and equity funds you hold.'),
            ('calendar_month', 'SIP, one-time or withdrawals', 'Invest monthly or at once, and take out a fixed sum with a systematic withdrawal plan.'),
            ('monitoring', 'Professional management', 'A fund manager picks the bonds, spreads the money and watches credit quality.'),
            ('apartment', 'Access to the bond market', 'Government and company debt that is hard to buy directly in small amounts.')]


def points(kind, items):
    return f'<div class="ds-card ds-card--flush ds-points ds-points--{kind}"><ul>' + ''.join(f'<li><p>{x}</p></li>' for x in items) + '</ul></div>'


# each type as people search for it: the fund name, and the older name where SEBI changed it
SEARCHED = {'Overnight': 'Overnight funds', 'Liquid': 'Liquid funds', 'Ultra short term': 'Ultra short term funds (ultra short duration)',
            'Ultra short to short term': 'Ultra short to short term funds (low duration)', 'Money market': 'Money market funds',
            'Short term': 'Short term funds (short duration)', 'Medium term': 'Medium term funds (medium duration)', 'Corporate bond': 'Corporate bond funds',
            'Banking and PSU': 'Banking and PSU funds', 'Floating interest rate': 'Floating interest rate funds (floater)',
            'Medium to long term': 'Medium to long term funds', 'Long term': 'Long term funds (long duration)', 'Dynamic term': 'Dynamic term funds (dynamic bond)',
            'Gilt': 'Gilt funds', 'Gilt, 10 year constant duration': 'Gilt fund with 10 year constant duration', 'Credit risk': 'Credit risk funds', 'Sectoral debt': 'Sectoral debt funds'}


# the icon of a "who" or "how to choose" card, by the words in its title: the first rule that fits and is not yet used in the group
CARD_ICONS = [(r'expense|cost|price you pay|price against|minimum|salary|regular income|low cost|total cost', 'account-balance-wallet'), (r'demat|account|direct', 'smartphone'),
              (r'year|month|goal|horizon|time|weeks|soon|long.term|dated|maturity|patien|period|step.up|habit', 'calendar-month'),
              (r'credit|quality|emergency|risk|falls|safe|steadi|swings|caution|cautious|appetite|stomach|lock-in|storage|ups and downs|rated', 'shield'),
              (r'mix|split|spread|share|overlap|size|holding|portfolio|sector|diversif|balance|category|weight|core|two assets|allocation|slice|borrowers|bonds', 'pie-chart'),
              (r'tax|regime|notice|rule|method|load|index', 'newspaper'), (r'global|overseas|foreign|market|country', 'open-in-new'),
              (r'manager|investor|child|student|buyers|holders|believers|first', 'person'), (r'record|return|consisten|tracking|rates?\b|duration|cycle|volume', 'show-chart')]
SPARE_ICONS = ['bar-chart', 'monitoring', 'tune', 'search', 'star', 'check-circle', 'visibility', 'info']


def cards(items, cols=3):
    """Short points with an icon each, no icon twice in one group. items: [(title, text)]."""
    used, out = set(), []
    for title, text in items:
        art = next((a for rule, a in CARD_ICONS if a not in used and re.search(rule, title, re.I)), None) or next(a for a in SPARE_ICONS if a not in used)
        used.add(art); out.append((art, title, text))
    return icon_on_top(features(out, cols), len(out))


def steps_block(third=('Pick a fund', 'Compare returns, cost and risk.'), last=('Invest', 'Start a monthly SIP or invest once.')):
    """How to invest: four steps of about the same length, so the row lines up."""
    steps = [('Open an account', 'Get a free Demat and trading account.'), ('Complete KYC', 'Verify online with PAN and Aadhaar.'), third, last]
    return ('<div class="ds-card"><ol class="ds-steps">' + ''.join(f'<li><div><b>{t}</b><p>{x}</p></div></li>' for t, x in steps) + '</ol>'
            f'<aside class="ds-cta ds-cta--inline" aria-label="Open a demat account"><div><h3>Start investing online</h3><p>Paperless KYC, fully online</p></div>'
            f'<a class="ds-button ds-button--primary" href="{S.ONB}" rel="noopener">Open a Demat account</a></aside></div>')


def icon_on_top(cards, count):
    """Three to a row with the icon above the title: it goes inside the text column."""
    cards, moved = re.subn(r'<li>(<(?:svg|span)\b.*?</(?:svg|span)>)<div>', r'<li><div>\1<br>', cards, flags=re.S)
    assert moved == count
    return cards


# only pages that are built: add a line here with each new one
CATEGORIES = [('All debt funds', '/mutual-funds/debt-funds'), ('Liquid', '/mutual-funds/debt-funds/liquid-funds'), ('Index Funds', '/mutual-funds/index-funds')]

CATEGORIES += [(t['label'], t['path']) for t in mf_content.PAGES]


# every category, as brokers list them: a name becomes a link once its page is in CATEGORIES
ALL_CATEGORIES = [
    ('Debt', ['Liquid', 'Overnight', 'Ultra Short Duration', 'Low Duration', 'Money Market', 'Short Duration', 'Corporate Bond', 'Banking and PSU', 'Gilt',
              'Gilt with 10 year Constant Duration', 'Medium Duration', 'Medium to Long Duration', 'Long Duration', 'Dynamic Bond', 'Credit Risk', 'Floater', 'Sectoral Debt', 'Target Maturity']),
    ('Commodities', ['Gold', 'Silver']),
    ('Hybrid', ['Aggressive Hybrid', 'Conservative Hybrid', 'Balanced Hybrid', 'Dynamic Asset Allocation', 'Multi Asset Allocation', 'Arbitrage', 'Equity Savings']),
    ('Equity', ['Large Cap', 'Mid Cap', 'Small Cap', 'Flexi Cap', 'Multi Cap', 'Large & Mid Cap', 'ELSS', 'Focused', 'Value Oriented', 'Contra', 'Dividend Yield',
                'Sectoral', 'Thematic', 'International']),
    ('Others', ['Index Funds', 'ETFs', 'Fund of Funds', 'Passive ELSS', 'Life Cycle Funds', 'Children’s Funds', 'Retirement Funds', 'Infrastructure', 'PSU', 'Energy', 'Consumption', 'Banking', 'Technology']),
]


# fund houses, each with "Mutual Fund" after it: a name becomes a link once it has a page
FUND_HOUSES = ['SBI', 'HDFC', 'ICICI Prudential', 'Nippon India', 'Kotak Mahindra', 'Axis'] + sorted([
    'Aditya Birla Sun Life', 'UTI', 'Mirae Asset', 'DSP', 'Tata', 'Bandhan', 'Franklin Templeton', 'Edelweiss', 'Invesco', 'Canara Robeco', 'Motilal Oswal', 'PPFAS',
    'Quant', 'HSBC', 'Sundaram', 'LIC', 'Baroda BNP Paribas', 'PGIM India', 'Union', 'JM Financial', 'Quantum', 'Navi', 'Taurus', 'Shriram', 'Groww', 'Zerodha',
    'WhiteOak Capital', 'Bajaj Finserv', 'Mahindra Manulife', 'JioBlackRock', 'Helios', 'Abakkus', 'ITI', 'TRUST', 'NJ', '360 ONE', 'Bank of India', 'Samco',
    'The Wealth Company', 'Unifi', 'Capitalmind', 'ASK', 'AlphaGrep', 'Choice', 'Monarch', 'Carnelian', 'Lakshya', 'Nuvama'], key=str.lower)


def icon_named(name, inner):
    """The same tile as a logo, holding an icon."""
    return (f'<span class="ds-table-name"><span class="ds-avatar ds-avatar--sm" aria-hidden="true">{icon(name)}</span>'
            f'<span>{inner}</span></span>')


def list_card(title, rows, path, more=None, first=7):
    """A card of names. rows: a group heading is a string; anything else is (name, address or None, logo symbol or False).
    A name with a built page is a link with an arrow; the page you are on is highlighted; the rest are plain names."""
    body = ''
    for row in rows:
        if isinstance(row, str):
            body += f'<tr><th scope="row"><small>{E(row)}</small></th><td></td></tr>'
            continue
        name, href, sym = row
        here = href == path
        full = E(name) + (f'<span class="ds-sr-only"> {"mutual " if name in ("Debt", "Equity", "Hybrid") else ""}funds</span>' if href and not name.endswith('Funds') else '')
        cell = f'<a class="ds-link" href="{href}">{full}</a>' if href and not here else (f'<b>{full}</b>' if here else E(name))
        if isinstance(sym, str) and sym.startswith('icon:'):
            cell = icon_named(sym[5:], cell)
        elif sym is not False:
            cell = LG.named(name, cell, sym)
        # an arrow marks a name that opens a page; no fund counts, which would show on built pages only
        end = '<small aria-hidden="true">›</small>' if href and not here else ''
        mark = ' class="is-on" aria-current="page"' if here else ''
        body += f'<tr{mark}><th scope="row">{cell}</th><td>{end}</td></tr>'
    fold = f' data-ds-more="{first}"' if more else ''
    foot = f'<button class="ds-card-foot" type="button" data-ds-more-btn>{more}</button>' if more else ''
    return (f'<div class="ds-card ds-card--flush"{fold}><div class="ds-card-head"><h3>{title}</h3></div><div class="ds-table" role="region" aria-label="{title}" tabindex="0">'
            f'<table data-ds-rowlink><caption class="ds-sr-only">{title}</caption><tbody>{body}</tbody></table></div>{foot}</div>')


# the fund lists beside every mutual fund page: address under /mutual-funds, name, icon. Risk and debt duration lists are part of it
POPULAR = [('best-mutual-funds', 'Best Mutual Funds', 'Equity'), ('best-sip-funds', 'Best SIP Funds', 'Life Cycle Funds'),
           ('index-funds', 'Best Index Funds', 'Index Funds'), ('index-funds/nifty-50-index-funds', 'Nifty 50 Index Funds', 'Focused'),
           ('sip-from-500', 'SIPs Starting ₹500', 'Equity Savings'), ('mutual-funds-for-beginners', 'Funds for Beginners', 'Thematic'),
           ('high-risk-funds', 'High Risk & High Returns', 'risk:High'), ('moderate-risk-funds', 'Moderate Risk Funds', 'risk:Moderate'),
           ('low-risk-funds', 'Low Risk Funds', 'risk:Low'), ('sip-from-100', 'SIPs Starting ₹100', 'Children’s Funds'),
           ('mutual-funds-better-than-fd', 'Funds Better Than FD', 'Banking'), ('momentum-funds', 'Momentum Funds', 'Large Cap'),
           ('commodity-funds/gold-funds', 'Best Gold Funds', 'Gold'), ('debt-funds/low-duration-funds', 'Low Duration Funds', 'duration:Low'),
           ('debt-funds/medium-duration-funds', 'Medium Duration Funds', 'duration:Medium'), ('debt-funds/long-duration-funds', 'Long Duration Funds', 'duration:Long')]


def fund_lists(path):
    """Popular fund lists, categories and fund houses, beside every mutual fund page."""
    built = {n: h for n, h in CATEGORIES}
    hubs = {'Debt': built['All debt funds'], 'Equity': '/mutual-funds/equity-funds', 'Hybrid': '/mutual-funds/hybrid-funds'}
    rows = []
    for label, names in ALL_CATEGORIES:
        href = hubs.get(label)
        rows.append((label, href, 'icon:' + label) if href else label)
        rows += [(n, built.get(n), 'icon:' + n) for n in names]
    return (list_card('Popular mutual fund lists', [(n, f'/mutual-funds/{a}', f'icon:{i}') for a, n, i in POPULAR], path, 'See all lists')
            + list_card('Fund Categories', rows, path, 'See all categories')
            + list_card('AMC/Fund Houses', [(f'{n} Mutual Fund', None, LG.symbol(n)) for n in FUND_HOUSES], path, 'See all fund houses', 6))


def explore(path):
    """The same lists for screens with no side column (ds-cta--no-rail is hidden from 1025px, where the column shows)."""
    return f'<section class="ds-section ds-cta--no-rail" id="categories"><h2>Explore mutual funds</h2>{fund_lists(path)}</section>\n'


TYPE_PAGES = {n: '/mutual-funds/debt-funds/' + s for n, s in [
    ('Overnight', 'overnight-funds'), ('Liquid', 'liquid-funds'), ('Ultra short term', 'ultra-short-term-funds'), ('Ultra short to short term', 'low-duration-funds'),
    ('Money market', 'money-market-funds'), ('Short term', 'short-duration-funds'), ('Corporate bond', 'corporate-bond-funds'), ('Banking and PSU', 'banking-and-psu-funds'),
    ('Medium term', 'medium-duration-funds'), ('Medium to long term', 'medium-to-long-duration-funds'), ('Long term', 'long-duration-funds'), ('Gilt', 'gilt-funds'),
    ('Gilt, 10 year constant duration', 'gilt-fund-with-10-year-constant-duration'), ('Dynamic term', 'dynamic-funds'), ('Credit risk', 'credit-risk-funds'),
    ('Floating interest rate', 'floater-funds'), ('Sectoral debt', 'sectoral-debt-funds')]}


def type_table(c):
    """Every type in one table, shortest time first: the name with what it holds under it, and the time it suits."""
    by = {n: (holds, time) for n, holds, time in c['types']}
    assert sorted(by) == sorted(n for _, _, names in TIMES for n in names)
    chips = ('<div class="ds-chips" data-ds-chipfilter="#type-rows" role="group" aria-label="Filter types by time">'
             + ''.join(f'<button type="button" aria-pressed="{"true" if v == "all" else "false"}" data-value="{v}">{label}</button>'
                       for v, label in [('all', 'All')] + [(v, label) for v, label, _ in TIMES]) + '</div>')
    link = lambda n: f'<a class="ds-link" href="{TYPE_PAGES[n]}">{SEARCHED[n]}</a>'
    rows = ''.join(f'<tr data-filter="{v}"><th scope="row">{link(n)}<small>{by[n][0]}</small></th><td>{by[n][1]}</td></tr>' for v, _, names in TIMES for n in names)
    return (prose('<p>Pick a debt fund by how long your money can stay invested. Each type below shows what it holds and the time it suits.</p>') + chips
            + '<div id="type-rows"><div class="ds-card ds-card--flush"><div class="ds-table ds-table--text ds-table--label" role="region" aria-label="Types of debt mutual funds" tabindex="0">'
            '<table><caption class="ds-sr-only">Types of debt mutual funds</caption><thead><tr><th scope="col">Fund type and what it holds</th><th scope="col">Invest for</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div></div></div>')


# gold beside the calculator: SBI Gold Fund NAVs to the same date as the funds
GOLD = [(datetime.date.fromisoformat(d), v) for d, v in json.load(open(os.path.join(ROOT, 'src', 'mf_category_gold.json')))['nav']]


def gold_value(y):
    """Value of each rupee put into the gold fund: monthly, or all at the start of the period."""
    end = GOLD[-1][0]
    start = end.replace(year=end.year - y, day=min(end.day, 28) if end.month == 2 else end.day)
    return MF.sip(y, 1, GOLD)[1] / (12 * y), GOLD[-1][1] / [v for d, v in GOLD if d <= start][-1]


def calculator(n, funds, when, rates, own='Debt avg.'):
    """What an amount would be worth at the average yearly return of the funds listed, applied evenly."""
    def value(y):
        r = 1 + rates[y] / 100
        m = r ** (1 / 12) - 1
        return sum((1 + m) ** k for k in range(1, 12 * y + 1)) / (12 * y), r ** y
    worked = {y: value(y) for y in rates}
    fd = MF.DATA.FUND['fd_rate']
    def deposit(y):
        m = (1 + fd / 100) ** (1 / 12) - 1
        return sum((1 + m) ** k for k in range(1, 12 * y + 1)) / (12 * y), (1 + fd / 100) ** y
    mode = lambda fn: {m: {y: fn(y)[k] for y in rates} for k, m in enumerate(('sip', 'once'))}
    widget = MF.returns_widget(f'{n.lower()} on average', {'sip': (5000, 500, 100000, 500, 'Monthly investment'), 'once': (50000, 5000, 1000000, 5000, 'Investment')},
                               {m: {y: worked[y][k] for y in rates} for k, m in enumerate(('sip', 'once'))},
                               [('fd', 'Bank FD', mode(deposit)), ('gold', 'Gold', mode(gold_value))], own=own)
    return (widget + f'<p class="ds-asof">{own}: the average yearly return of the {len(funds)} funds listed, to {day(when)}, taken as steady each month; real returns go up and down. '
            f'Bank FD at {fd:g}% a year. Gold: SBI Gold Fund, Direct plan, actual NAVs to {day(GOLD[-1][0].isoformat())}. Before exit load and tax.</p>'
            + S.links('Learn more:', [('/calculators/sip-calculator', 'SIP calculator'), ('/calculators/lumpsum-calculator', 'Lumpsum calculator'), ('/calculators/swp-calculator', 'SWP calculator'), ('/calculators/fd-calculator', 'FD calculator')]))


def text_table(label, head, rows, stack=False):
    """stack: on a phone each row becomes a block with the column names beside the values, so nothing swipes."""
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    tr = ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(f'<td data-label="{h}">{c}</td>' if stack else f'<td>{c}</td>' for c, h in zip(r[1:], head[1:])) + '</tr>' for r in rows)
    return (f'<div class="ds-card ds-card--flush"><div class="ds-table ds-table--text ds-table--label{" ds-table--compact" if len(head) > 2 else ""}{" ds-table--stack" if stack else ""}" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></div>')


# ---------------------------------------------------------------- the categories
DEBT = dict(
    slug='debt-funds', name='Debt funds', h1='Best Debt Mutual Funds', tail=f'in India {YEAR}',
    title=f'Best Debt Funds to Invest in India {YEAR} | Indiabulls',
    desc=f'Compare the best debt mutual funds for {YEAR} by 1, 3 and 5 year returns. Check types of debt funds, SIP calculator, tax, risks and debt funds vs FD.',
    lead='Compare the best debt mutual funds (debt MF) by 1, 3 and 5 year returns, risk, expense ratio and fund size. Returns are not fixed.',
    # filter chips: value, label, the fund types it shows
    groups=[('park', 'Park money', ('liquid', 'overnight', 'money-market', 'ultra-short')), ('short', 'Short term', ('short',)),
            ('quality', 'Corp, PSU', ('corporate-bond', 'banking-psu')), ('gilt', 'Gilt', ('gilt', 'dynamic')), ('credit', 'Credit risk', ('credit-risk',))],
    kinds={'liquid': 'Liquid', 'overnight': 'Overnight', 'money-market': 'Money market', 'ultra-short': 'Ultra short', 'short': 'Short term', 'corporate-bond': 'Corporate bond',
           'banking-psu': 'Banking and PSU', 'gilt': 'Gilt', 'dynamic': 'Dynamic term', 'credit-risk': 'Credit risk'},
    what=prose(
        '<p>A debt mutual fund pools money from many investors and buys fixed-income securities: government bonds, treasury bills, corporate bonds, certificates of deposit and commercial paper. '
        'The fund earns interest on what it holds, and its NAV also moves when the market price of those securities changes.</p>',
        '<h3>How do debt funds work?</h3>',
        '<p>A debt fund earns in two ways. <b>Interest income</b> builds up every day on the bonds it holds. <b>Price change</b> adds to or takes from it: bond prices fall when interest rates rise, and rise when rates fall. A rating downgrade on a bond the fund holds lowers its price too.</p>',
        '<p>Modified duration tells you how much. A fund with a modified duration of 3 would lose about 3% in price if rates rose by 1 percentage point, before the interest it earns. You can find this figure in the fund’s monthly factsheet.</p>'),
    types=[('Overnight', 'Securities that mature in 1 day', 'A few days'), ('Liquid', 'Securities maturing within 91 days', 'A week to 3 months'),
           ('Ultra short term', 'Duration of 3 to 6 months', '3 to 6 months'), ('Ultra short to short term', 'Duration of 6 to 12 months', '6 to 12 months'),
           ('Money market', 'Money market instruments of up to 1 year', 'Up to 1 year'), ('Short term', 'Duration of 1 to 3 years', '1 to 3 years'),
           ('Corporate bond', 'At least 80% in the highest-rated company bonds (AA+ and above)', '2 to 4 years'), ('Banking and PSU', 'At least 80% in debt of banks and public sector bodies', '2 to 4 years'),
           ('Medium term', 'Duration of 3 to 4 years', '3 to 4 years'), ('Medium to long term', 'Duration of 4 to 7 years', '4 to 7 years'),
           ('Long term', 'Duration of more than 7 years', '7 years or more'), ('Gilt', 'At least 80% in government securities', '3 years or more'),
           ('Gilt, 10 year constant duration', 'At least 80% in government securities, held at about 10 years', '7 years or more'), ('Dynamic term', 'Any duration, changed as rates change', '3 years or more'),
           ('Credit risk', 'At least 65% in company bonds rated below the highest grade', '3 years or more'), ('Floating interest rate', 'At least 65% in floating-rate securities', '1 year or more'),
           ('Sectoral debt', 'At least 80% in AA+ and above debt of one sector', '3 years or more')],
    versus=[('Returns', 'Move with the market; not fixed', 'Fixed when you deposit'), ('Risk', 'Interest rate and credit risk', 'Low; insured up to ₹5 lakh per bank by DICGC'),
            ('Money back', 'Usually in 1 to 2 working days', 'On maturity, or early with a penalty'), ('Tax', 'At your slab rate, when you sell', 'At your slab rate, every year as interest accrues'),
            ('TDS for residents', 'None on redemption', 'Deducted above the yearly limit')],
    risks=[('Interest rate risk', 'bond prices fall when rates rise, and more so for long term and gilt funds.'),
           ('Credit risk', 'an issuer may pay late or not at all; a rating downgrade lowers the NAV at once.'),
            ('Liquidity risk', 'in a stressed market some bonds are hard to sell at a fair price, which can hurt the NAV or delay redemptions.'),
            ('Reinvestment risk', 'when rates fall, money from maturing bonds is lent again at lower rates.'),
            ('Inflation risk', 'if returns trail inflation, your money buys less over time.')],
    choose=[('Match the duration to your goal', 'money needed in months does not belong in a long term or gilt fund.'),
            ('Check credit quality', 'look at how much is in AAA and government securities in the factsheet.'),
            ('Compare the expense ratio', 'costs matter more when returns are modest; a Direct plan costs less than a Regular one.'),
            ('Read the exit load', 'liquid funds charge a small load for redemptions within 7 days; others differ by scheme.'),
            ('Do not pick on 1 year alone', 'a single year can be lifted or lowered by one rate move. Look at 3 and 5 years too.'),
            ('Look at the largest holdings', 'a big share lent to one company or group raises the risk.'),
            ('Check the fund manager and fund house', 'see how long the manager has run the fund and how it did when rates rose or a bond defaulted.'),
            ('Check rate sensitivity', 'the higher the modified duration, the more the NAV moves when interest rates change.')],
    tax=[('On or after 1 April 2023', 'Held for any period', 'Added to your income; taxed at your slab rate'),
         ('Before 1 April 2023', 'Held 24 months or less', 'Added to your income; taxed at your slab rate'),
         ('Before 1 April 2023, sold on or after 23 July 2024', 'Held more than 24 months', '12.5% long-term capital gains tax, without indexation')],
)
PAGES = [DEBT]


# ---------------------------------------------------------------- the page
FUND_PAGES = {119732: '/mutual-funds/sbi-psu-direct-plan-growth'}     # schemes with a page of their own: AMFI code, address


def fund_list(c, funds, when, META=META):
    noun, Noun = c.get('noun', 'debt mutual funds'), (lambda n: n[0].upper() + n[1:])(c.get('noun', 'debt mutual funds'))
    group_of = {k: g for g, _, kinds in c['groups'] for k in kinds}
    switch = MF.chips('Columns shown', [('t-returns', 'Returns'), ('t-ratios', 'Ratios')])
    pick = ('<div class="ds-field-control ds-field-control--select ds-field-control--chip"><select data-ds-chipfilter="#cat-funds" autocomplete="off" aria-label="Filter by fund type">'
            f'<option value="all" selected>{c.get("all_label", "All types")}</option>' +
            ''.join(f'<option value="{g}">{t}</option>' for g, t, _ in c['groups'] if any(group_of[f['type']] == g for f in funds)) + '</select></div>')

    def facts(f):
        m = META[str(f['code'])]
        risk = m['risk'].replace(' Risk', '')
        return m, risk, risk.replace('Low to Moderate', 'Low–Mod').replace('Moderately High', 'Mod–High') if risk in RISKS else '—'

    def table(tid, label, cols, cells, hidden):
        th = ''.join(f'<th scope="col" aria-sort="{"descending" if k == "r3" else "none"}"><button type="button" data-key="{k}">{h}</button></th>' for k, h in cols)
        tr = ''
        for f in sorted(funds, key=lambda f: -(f['r3'] or -99)):
            m, risk, shown = facts(f)
            values = {'risk': RISKS.index(risk) if risk in RISKS else -1, 'nav': f['nav'], 'er': m['expense'] if m['expense'] is not None else -99,
                      'size': m['size_cr'] if m['size_cr'] is not None else -99, **{k: f[k] if f[k] is not None else -99 for k, _ in YEARS}}
            data = ''.join(f' data-{k}="{values[k]}"' for k, _ in cols if k != 'n')
            name = E(f['name'][:-5]) + '<span class="ds-web-only"> Fund</span>' if f['name'].endswith(' Fund') else E(f['name'])
            if f.get('code') in FUND_PAGES: name = f'<a class="ds-link" href="{FUND_PAGES[f["code"]]}">{name}</a>'
            cell = LG.named(f['name'], f'{name}<small>{c["kinds"][f["type"]]}</small>')
            invest = f'<a class="ds-button ds-button--secondary ds-button--sm" href="{S.ONB}" rel="noopener">Invest<span class="ds-sr-only"> in {E(f["name"])}</span></a>'
            tr += (f'<tr data-filter="{group_of[f["type"]]}" data-n="{E(f["name"])}"{data}><th scope="row">{cell}</th>'
                   + ''.join(f'<td>{v}</td>' for v in cells(f, m, shown)) + f'<td>{invest}</td></tr>')
        return (f'<div id="{tid}"{" hidden" if hidden else ""}><div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="{label}" tabindex="0">'
                f'<table data-ds-sort><caption class="ds-sr-only">{label}</caption><thead><tr>{th}<th scope="col"><span class="ds-sr-only">Action</span></th></tr></thead><tbody>{tr}</tbody></table></div></div></div>')

    # a column no scheme here has a figure for is left out, not shown as a row of dashes
    rows_meta = [META[str(f['code'])] for f in funds]
    has = {'risk': any(m['risk'] for m in rows_meta), 'er': any(m['expense'] is not None for m in rows_meta), 'size': any(m['size_cr'] is not None for m in rows_meta)}
    keep = lambda cols: [(k, h) for k, h in cols if has.get(k, True)]
    ret = keep([('n', 'Fund name'), ('r1', '1Y'), ('r3', '3Y'), ('r5', '5Y'), ('risk', 'Risk')])
    rat = keep([('n', 'Fund name'), ('nav', 'NAV ₹'), ('er', 'Exp. %'), ('size', 'Size ₹ Cr'), ('risk', 'Risk')])
    value = {'r1': lambda f, m, shown: pct(f['r1']), 'r3': lambda f, m, shown: pct(f['r3']), 'r5': lambda f, m, shown: pct(f['r5']), 'risk': lambda f, m, shown: shown,
             'nav': lambda f, m, shown: R.indian(f['nav'], 2), 'er': lambda f, m, shown: '—' if m['expense'] is None else f'{m["expense"]:.2f}',
             'size': lambda f, m, shown: '—' if m['size_cr'] is None else R.indian(m['size_cr'], 0)}
    row_of = lambda cols: lambda f, m, shown: [value[k](f, m, shown) for k, _ in cols[1:]]
    views = (table('t-returns', f'{Noun} by 1, 3 and 5 year returns', ret, row_of(ret), False)
             + table('t-ratios', f'{Noun} by NAV{", expense ratio and fund size" if has["er"] or has["size"] else ""}', rat, row_of(rat), True))
    nav_day = day(max(f['date'] for f in funds))
    dates = [META[str(f['code'])]['expense_date'] for f in funds if META[str(f['code'])]['expense_date']]
    info = f' Risk, expense ratio and fund size as of {day(max(dates))}, from Kuvera.' if dates else ''
    listed = c.get('note', 'This is a list of large, well-known schemes, not every fund in the category.')
    note = (f'<p class="ds-asof">Direct plan, growth option. NAV to {nav_day} and returns from AMFI NAVs; 3Y and 5Y are a yearly average.{info} '
            f'{listed} It is not advice. Past returns do not tell what a fund will return.</p>')
    if c.get('summary'):
        summary = c['summary']
    else:
        lead3 = sorted((f for f in funds if f['r3'] is not None), key=lambda f: -f['r3'])[:3]
        best5 = max((f for f in funds if f['r5'] is not None), key=lambda f: f['r5'])
        summary = ('<div class="ds-prose ds-prose--full"><p>Top ' + noun + ' in this list by 3 year return: ' + ', '.join(f'<b>{E(f["name"])}</b> ({f["r3"]:.2f}%)' for f in lead3)
                        + f'. Over 5 years, {E(best5["name"])} leads at {best5["r5"]:.2f}% a year.'
                        + (' All three are credit risk funds, which carry a higher risk of default than other debt funds.' if all(f['type'] == 'credit-risk' for f in lead3) else '') + '</p></div>')
    if len(c['groups']) == 1:
        pick = ''
    return section('funds', c.get('list_heading', f'List of {noun} in India'), summary + f'<div class="ds-section-head">{switch}{pick}</div><div id="cat-funds">{views}</div>' + note)


def faqs(c, funds, when):
    best = max((f for f in funds if f['r3'] is not None), key=lambda f: f['r3'])
    return [
        ('What is a debt mutual fund?', 'A fund that invests mainly in fixed-income securities such as government bonds, treasury bills, corporate bonds and commercial paper. It earns interest, and its NAV moves with the price of what it holds.'),
        (f'Which are the best performing debt mutual funds for {YEAR}?', f'The best debt funds for you depend on when you need the money; no single fund is best for everyone. Pick the type first, then compare credit quality, duration, expense ratio and returns over 3 and 5 years. In the list on this page, {best["name"]} had the highest 3 year return to {day(when)}; that is not a recommendation.'),
        ('What are the types of debt mutual funds?', 'They include overnight funds, liquid funds, ultra short term funds, money market funds, short term and low duration funds, corporate bond funds, banking and PSU funds, gilt funds (including the 10 year constant maturity gilt fund), dynamic bond funds, credit risk funds, floater funds, and medium and long duration funds. SEBI renamed several of these in 2026.'),
        ('Can you lose money in a debt fund?', 'Yes. The NAV can fall if interest rates rise or if a company whose bonds the fund holds defaults or is downgraded. The risk is usually lower than in equity funds.'),
        ('Are debt funds better than fixed deposits?', 'They suit different needs. A fixed deposit gives a fixed rate and deposit insurance up to ₹5 lakh per bank. A debt fund can be redeemed on any business day and is taxed only when you sell, but its return can change.'),
        ('What is an example of a debt fund?', 'A liquid fund is one. It lends for up to 91 days through treasury bills, commercial paper and certificates of deposit, and is often used to hold money needed soon.'),
        ('What returns can I expect from debt funds?', f'Returns are not fixed. The funds listed here averaged {mean(funds, "r1"):.2f}% over 1 year, {mean(funds, "r3"):.2f}% a year over 3 years and {mean(funds, "r5"):.2f}% a year over 5 years, to {day(when)}. Future returns can be higher or lower.'),
        ('Are debt funds better than equity funds?', 'Neither is better for everyone. Debt funds usually move less and suit shorter goals. Equity funds can grow more over long periods but can fall sharply.'),
        ('How much should I invest in debt funds?', 'It depends on your goals. A common approach is to keep emergency money and goals due within a few years in debt, and longer goals partly in equity. Each scheme sets its own minimum.'),
        ('How are debt funds taxed?', 'For units bought on or after 1 April 2023, gains are added to your income and taxed at your slab rate, however long you hold them. Older units held over 24 months and sold on or after 23 July 2024 are taxed at 12.5% without indexation.'),
        ('Which debt fund is suitable for an emergency fund?', 'Liquid and overnight funds are the usual choice, because they hold very short-term securities and pay out within about one working day.'),
        ('Is there a lock-in period in debt funds?', 'Open-ended debt funds have no lock-in. Some charge an exit load for early redemption, so check the scheme document.'),
        ('Can I start a SIP in a debt fund?', 'Yes. Most debt funds accept a monthly SIP. The minimum amount is set by each scheme.'),
    ]


def build(c):
    S.reset()
    group_types = [k for _, _, kinds in c['groups'] for k in kinds]
    funds = [f for f in NAVS if f['type'] in group_types]
    when = min(f['date'] for f in funds)
    url = f'{S.DOMAIN}/mutual-funds/{c["slug"]}'
    n = c['name']; low = n[0].lower() + n[1:]
    a1, a3, a5 = (mean(funds, k) for k, _ in YEARS)

    tiles = MF.stats([('1Y average', pct(a1)), ('3Y average', pct(a3)), ('5Y average', pct(a5)), ('Lock-in', 'None')], 4, ' ds-stats--tiles ds-stats--read')
    head_block = (f'<section id="top" aria-label="{n}"><div class="ds-price-block"><h1 class="ds-price-block-title">{c["h1"]} <span>{c["tail"]}</span></h1>'
                  f'<p class="ds-price-block-lead">{c["lead"]}</p>{tiles}</div>'
                  f'<p class="ds-asof">Averages of the {len(funds)} funds listed below, to {day(when)}. 3Y and 5Y are a yearly average.</p></section>\n')

    secs = [('funds', 'Funds'), ('types', 'Types'), ('calculator', 'Calculator'), ('about', 'What it is'), ('benefits', 'Benefits'), ('risks', 'Risks'), ('tax', 'Tax'), ('how', 'How to invest'), ('faq', 'FAQs')]
    qa = faqs(c, funds, when) + mf_content.more('/mutual-funds/debt-funds')
    main = (fund_list(c, funds, when)
            + section('types', 'Types of debt mutual funds', type_table(c)
                      + '<h3>Target maturity funds, FMPs and debt ETFs</h3>' + prose('<p><b>Target maturity funds</b> hold bonds that mature around a set date. <b>Fixed maturity plans (FMPs)</b> are closed for a set term. '
                      '<b>Debt index funds</b> and <b>debt ETFs</b> follow a bond index. <b>International debt funds</b> lend outside India.</p>')
                      + '<p class="ds-asof">Names and limits follow SEBI’s circular of 26 February 2026, with older names in brackets. The time each suits is a guide, not advice.</p>' + ALL_LINK)
            + section('calculator', 'Debt fund SIP and return calculator', calculator(n, funds, when, {1: a1, 3: a3, 5: a5}))
            + section('about', 'What are debt mutual funds?', c['what'])
            + section('benefits', 'Benefits of investing in debt funds', icon_on_top(features(BENEFITS, 3), len(BENEFITS)))
            + section('who', 'Who should invest in debt funds?', cards(WHO))
            + section('choose', 'How to choose the best debt mutual fund', cards([(a, b[0].upper() + b[1:]) for a, b in c['choose']], 2))
            + section('risks', 'Risks of debt mutual funds', points('risk', [f'<b>{a}:</b> {b}' for a, b in c['risks']]))
            + section('year-ahead', f'Debt funds in {YEAR}: what to watch', prose(bullets(AHEAD)))
            + section('versus', 'Debt funds vs fixed deposit (FD)', text_table(f'{n} compared with a fixed deposit', ['', 'Debt fund', 'Fixed deposit'], c['versus']))
            + section('tax', 'Taxation of debt mutual funds', text_table('Tax on gains from debt funds', ['Units and holding period', 'How gains are taxed'], [(f'{a}<small>{b}</small>', x) for a, b, x in c['tax']]) +
                      '<p class="ds-asof">Rules as of December 2026, for resident individuals, before surcharge and cess. Dividends (IDCW) are taxed at your slab rate, with 10% TDS when they pass ₹10,000 a year from one fund house. Older units held over 36 months and sold before 23 July 2024 were taxed at 20% with indexation. Check your case with a tax adviser.</p>')
            + section('how', 'How to invest in debt funds online', steps_block(('Pick a fund', 'Match its type to your time.')))
            + explore('/mutual-funds/debt-funds')
            + S.faq_section(qa, 'Debt mutual funds FAQs')
            + '<p class="ds-asof">Mutual fund investments are subject to market risks. Read all scheme related documents carefully before investing.</p>\n')

    return frame(c, '/mutual-funds/debt-funds', funds, when, qa, head_block, secs, main, a3, 'Invest in debt funds', [('Home', '/'), ('Mutual Funds', '/mutual-funds'), ('Debt Funds', None)])


def rail_box(title, path):
    """The invest box with its two buttons, then the fund lists: the same on every mutual fund category page."""
    rail = S.rail(title, button='Start SIP', bullets=['Monthly SIP or one-time', '100% digital, paperless onboarding', 'SEBI registered stock broker'],
                  more=('/calculators/sip-calculator', 'Plan your SIP'), extra=fund_lists(path), legal=False)
    one_time = f'<a class="ds-button ds-button--secondary ds-button--block" href="{S.ONB}" rel="noopener">Invest one-time</a>'
    rail, gone = re.subn(r'\n?\s*<a href="/calculators/sip-calculator">Plan your SIP</a>', '', rail)
    assert gone == 1 and '>Start SIP</a>' in rail
    return rail.replace('>Start SIP</a>', '>Start SIP</a>' + one_time, 1)


def bottom_bar(label, value):
    return (f'<div class="ds-bottom-bar"><div><small>{label}</small><b>{value}</b></div>'
            f'<a class="ds-button ds-button--primary" href="{S.ONB}" rel="noopener">Start SIP</a>'
            f'<a class="ds-button ds-button--secondary" href="{S.ONB}" rel="noopener">Invest</a></div>\n')


ALL_LINK = '<a class="ds-link ds-link--arrow" href="/mutual-funds/category">All mutual fund categories</a>'


def frame(c, path, funds, when, qa, head_block, secs, main, a3, rail_title, crumbs):
    """Head, side column, bottom bar and footer around a category page's own sections."""
    n = c['name']
    url = S.DOMAIN + path
    title, desc = c['title'], c['desc']
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'en-IN', 'dateModified': when},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': t, 'item': S.DOMAIN + (h or path)} for k, (t, h) in enumerate(crumbs)]},
        {'@type': 'ItemList', 'name': f'{n} by 3 year return', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': f['name']} for k, f in enumerate(sorted(funds, key=lambda f: -(f['r3'] or -99)))]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': x}} for q, x in qa]}]}, ensure_ascii=False, indent=1)

    stock = open(os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    popular = [('/ipo', 'Upcoming IPOs'), ('/open-demat-account', 'Open Demat Account'), ('/stock', 'Stocks A to Z'), ('/indices', 'All indices'), ('/calculators', 'Calculators')]
    base = '../' * (path.count('/') + 1)
    hdr = S.header([(path, n[0], n, 'Mutual fund category'), ('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE')])
    cr = lambda: S.crumbs(crumbs)
    # not indexed until the fund feed is connected: the list is a fixed set of schemes and the figures stop at the date shown
    head = S.head(title, desc, url, ld, base, None, '', when + 'T23:00:00+05:30', title).replace('content="index, follow, max-image-preview:large, max-snippet:-1"', 'content="noindex, follow"', 1)
    rail = rail_box(rail_title, path)
    bar = bottom_bar('3Y average', f'{a3:.2f}%') if a3 is not None else bottom_bar('Mutual funds', 'SIP or one-time')
    top = head_block + S.secbar_plain(n, secs, '#funds')
    return head + S.body(base, hdr, cr(), top, main, rail, S.footer(cr(), 'Popular', popular, tab('ft-2'), tab('ft-3'), day(when), 'NAV history: AMFI.'), bar)


def liquid_funds():
    """The liquid funds: those on the debt page, then the ones only the liquid page lists."""
    more = json.load(open(os.path.join(ROOT, 'src', 'mf_liquid_nav.json')))['funds']
    return [f for f in NAVS if f['type'] == 'liquid'] + more


def write():
    size, names = 0, []
    for c in PAGES:
        p = os.path.join(ROOT, 'pages', 'mutual-funds', c['slug'], 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
        s = build(c); open(p, 'w', encoding='utf-8').write(s)
        size += len(s); names.append(f'mutual-funds/{c["slug"]}/index')
    import mf_liquid   # borrows the helpers above, so it is imported here
    s, extra = mf_liquid.write()
    size, names = size + s, names + extra
    import mf_index
    s, extra = mf_index.write()
    size, names = size + s, names + extra
    import mf_pages
    s, extra = mf_pages.write()
    size, names = size + s, names + extra
    import mf_collections
    s, extra = mf_collections.write()
    size, names = size + s, names + extra
    import mf_categories
    s, extra = mf_categories.write()
    return size + s, names + extra


if __name__ == '__main__':
    sys.modules['mf_category'] = sys.modules[__name__]
    n, names = write(); print(f'pages/: {", ".join(names)} ({n:,} bytes)')
