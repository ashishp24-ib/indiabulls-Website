"""/mutual-funds/index-funds: the index funds category page. Table, calculator and frame come from mf_category.
Returns: src/mf_index_nav.json (AMFI NAVs, Direct plan, growth). Risk, expense ratio and fund size: src/mf_index_meta.json."""
import json, os

import mf_category as C
import mf_content
from mf_category import E, MF, S, YEAR, features, icon_on_top, pct, points, section, text_table

PATH = '/mutual-funds/index-funds'
ROWS = json.load(open(os.path.join(C.ROOT, 'src', 'mf_index_nav.json')))['funds']
META = json.load(open(os.path.join(C.ROOT, 'src', 'mf_index_meta.json')))['funds']

# filter value, name, what the index holds, how it tends to behave
INDICES = [('nifty50', 'Nifty 50', '50 of the largest companies on NSE', 'Large companies; the usual starting point'),
           ('sensex', 'Sensex', '30 large companies on BSE', 'Very close to the Nifty 50'),
           ('next50', 'Nifty Next 50', 'Companies ranked 51 to 100 by size', 'Swings more than the Nifty 50'),
           ('midcap150', 'Nifty Midcap 150', 'Companies ranked 101 to 250', 'High ups and downs'),
           ('smallcap250', 'Nifty Smallcap 250', 'Companies ranked 251 to 500', 'Highest ups and downs here'),
           ('nifty500', 'Nifty 500', 'The 500 largest companies', 'The whole market in one fund')]
NAME = {k: n for k, n, _, _ in INDICES}

PAGE = dict(
    slug='index-funds', name='Index funds', noun='index funds', all_label='All indices', kinds=NAME, groups=[(k, n, (k,)) for k, n, _, _ in INDICES],
    title=f'Best Index Funds to Invest in India {YEAR} | Indiabulls',
    desc=f'Compare the best index funds for {YEAR}: Nifty 50, Sensex, Next 50, midcap and smallcap index mutual funds by returns and expense ratio. Tax, risks and SIP.',
    lead='Compare the best index mutual funds by the index they track, 1, 3 and 5 year returns, expense ratio and fund size. Returns are not fixed.',
)

WHAT = C.prose(
    '<p>An index fund is a mutual fund that copies a market index such as the Nifty 50 or the Sensex. It buys the same shares in the same proportion, so no fund manager picks stocks. This is called passive investing.</p>',
    '<h3>How do index funds work?</h3>',
    '<p>Suppose a share makes up 10% of the Nifty 50. A Nifty 50 index fund keeps about 10% of its money in that share. When the index adds or drops a company, the fund does the same.</p>',
    '<p>Your return is close to the index return, a little lower because of costs and the cash the fund keeps for withdrawals. The gap is the <b>tracking difference</b>. How much that gap moves about is the <b>tracking error</b>. Smaller is better for both, and each fund’s factsheet shows them.</p>',
    '<h3>Index fund or ETF?</h3>',
    '<p>Both follow an index. You buy an index fund from the fund house at the day’s NAV and can set up a SIP. An ETF trades on the exchange like a share, needs a Demat account, and its price can differ a little from its NAV.</p>')
BENEFITS = [('account_balance_wallet', 'Low cost', 'No stock picking to pay for, so the expense ratio is usually well below that of active funds.'),
            ('pie_chart', 'Instant spread', 'One fund holds 30 to 500 companies, depending on the index.'),
            ('check_circle', 'No manager bias', 'The index rules decide what is bought and sold.'),
            ('visibility', 'Easy to follow', 'You know what you own, and the index level is published every day.'),
            ('calendar_month', 'SIP or one-time', 'Invest monthly or at once; no Demat account is needed for an index fund.'),
            ('show_chart', 'Market return', 'You get close to what the index earns, without trying to beat it.')]
WHO = [('New to shares', 'You want a simple first equity fund.'),
       ('Long-term goals', 'Your money can stay for five years or more, through market falls.'),
       ('Happy with market returns', 'You would rather not judge fund managers or switch funds often.')]
CHOOSE = [('Pick the index first', 'It decides most of your return and risk. The fund house matters much less.'),
          ('Tracking error', 'Choose a fund that has stayed close to its index.'),
          ('Expense ratio', 'Funds on the same index hold the same shares, so lower cost helps.'),
          ('Fund size', 'A very small fund can find it harder to track closely.'),
          ('Exit load', 'Most charge little or nothing, but check the scheme document.'),
          ('Direct or Regular', 'A Direct plan has no distributor commission, so it costs less.')]
RISKS = [('Market risk', 'the fund falls when its index falls; no manager moves to cash to soften it.'),
         ('Tracking error', 'costs, cash and timing make the fund differ from the index.'),
         ('Concentration', 'a few large companies can carry much of an index’s weight.'),
         ('Higher risk down the size scale', 'midcap and smallcap index funds can fall much more than large cap ones.'),
         ('No outperformance', 'by design, the fund will not beat its index.')]
VERSUS = [('Who picks the shares', 'The index rules', 'A fund manager'), ('Cost', 'Usually low', 'Usually higher'),
          ('Aim', 'Match the index', 'Beat the index'), ('Return', 'Close to the index, slightly below', 'Can be above or below the index'),
          ('What to check', 'Tracking error and expense ratio', 'Manager, strategy and record against the benchmark')]
TAX = [('Equity index funds<small>Nifty, Sensex and other Indian share indices</small>', 'Held up to 12 months: 20%. Longer: 12.5% on gains above ₹1.25 lakh a year.'),
       ('Debt index funds<small>Units bought on or after 1 April 2023</small>', 'Added to your income and taxed at your slab rate.'),
       ('International index funds<small>Such as a Nasdaq 100 fund</small>', 'Held up to 24 months: slab rate. Longer: 12.5%.')]
AHEAD = [('Cost', 'fund houses revise expense ratios; compare funds on the same index once a year.'),
         ('Index changes', 'the exchanges review index members every six months, and your fund follows.'),
         ('Union Budget', 'usually presented on 1 February, it can change capital gains tax.'),
         ('Category rules', 'SEBI issued new categorisation rules in February 2026; check your scheme’s latest document.')]


def best(rows, key, lowest=False):
    have = [f for f in rows if f[key] is not None]
    return (min if lowest else max)(have, key=lambda f: f[key])


def faqs(rows, nifty, when):
    a1, a3, a5 = (C.mean(nifty, k) for k, _ in C.YEARS)
    top = best(nifty, 'r3')
    cheap = min(nifty, key=lambda f: META[str(f['code'])]['expense'])
    return [
        ('What is an index fund?', 'A mutual fund that holds the shares of a market index, such as the Nifty 50, in the same proportion, aiming to match its return.'),
        (f'Which is the best index fund for {YEAR}?', f'No single fund is best for everyone. Choose the index first. Among the Nifty 50 funds listed here, {top["name"]} has the highest 3 year return, {top["r3"]:.2f}% a year to {C.day(when)}, and {cheap["name"]} has the lowest expense ratio. These are not recommendations.'),
        ('What returns do index funds give?', f'They follow the market, so returns are not fixed. The Nifty 50 funds listed here averaged {a1:.2f}% over 1 year, {a3:.2f}% a year over 3 years and {a5:.2f}% a year over 5 years, to {C.day(when)}.'),
        ('Can you lose money in an index fund?', 'Yes. The fund falls when its index falls, and equity indices can drop sharply in a short time.'),
        ('Is an index fund better than an active fund?', 'It costs less and does not depend on a manager. An active fund may beat its index, and may also trail it.'),
        ('What is tracking error?', 'It shows how much a fund’s return strays from its index from one day to the next. A lower figure means the fund follows the index more closely.'),
        ('What is the difference between an index fund and an ETF?', 'An index fund is bought from the fund house at the day’s NAV. An ETF is bought on the exchange through a Demat account at the market price.'),
        ('Do I need a Demat account for index funds?', 'No. A Demat account is needed for ETFs, not for index mutual funds.'),
        ('How much should I invest in an index fund?', 'It depends on your goal and how much fall you can sit through. Many start with a monthly SIP; each scheme sets its own minimum.'),
        ('How long should I stay invested?', 'Equity index funds suit goals five years or more away.'),
        ('How are index funds taxed?', 'Equity index funds: 20% on gains from units held up to 12 months, and 12.5% on gains above ₹1.25 lakh a year after that. Debt and international index funds are taxed differently.'),
        ('Do index funds pay dividends?', 'A growth option keeps dividends from the shares inside the fund, which raises the NAV. An IDCW option pays out from time to time, taxed at your slab rate.'),
    ]


def build():
    S.reset()
    c = dict(PAGE)
    when = min(f['date'] for f in ROWS)
    nifty = [f for f in ROWS if f['type'] == 'nifty50']
    a1, a3, a5 = (C.mean(nifty, k) for k, _ in C.YEARS)
    top, cheap = best(nifty, 'r3'), min(nifty, key=lambda f: META[str(f['code'])]['expense'])
    cost = META[str(cheap['code'])]['expense']
    lead = (f'<b>{E(top["name"])}</b> has both the highest 3 year return ({top["r3"]:.2f}% a year) and the lowest expense ratio ({cost:.2f}%).' if top is cheap else
            f'<b>{E(top["name"])}</b> has the highest 3 year return ({top["r3"]:.2f}% a year) and <b>{E(cheap["name"])}</b> the lowest expense ratio ({cost:.2f}%).')
    c['summary'] = C.prose(f'<p>Compare funds that track the same index. Among the Nifty 50 funds here, {lead} Next 50, midcap and smallcap funds hold different, riskier shares, '
                           'so their returns are not a like-for-like comparison.</p>')
    tiles = MF.stats([('Nifty 50, 1Y', pct(a1)), ('Nifty 50, 3Y', pct(a3)), ('Nifty 50, 5Y', pct(a5)), ('Lock-in', 'None')], 4, ' ds-stats--tiles ds-stats--read')
    head_block = (f'<section id="top" aria-label="{c["name"]}"><div class="ds-price-block"><h1 class="ds-price-block-title">Best Index Mutual Funds <span>in India {YEAR}</span></h1>'
                  f'<p class="ds-price-block-lead">{c["lead"]}</p>{tiles}</div>'
                  f'<p class="ds-asof">Averages of the {len(nifty)} Nifty 50 index funds listed below, to {C.day(when)}. 3Y and 5Y are a yearly average.</p></section>\n')
    secs = [('funds', 'Funds'), ('indices', 'Indices'), ('calculator', 'Calculator'), ('about', 'What it is'), ('benefits', 'Benefits'), ('risks', 'Risks'), ('tax', 'Tax'), ('how', 'How to invest'), ('faq', 'FAQs')]
    qa = faqs(ROWS, nifty, when) + mf_content.more(PATH)
    counts = {k: sum(f['type'] == k for f in ROWS) for k, *_ in INDICES}
    main = (C.fund_list(c, ROWS, when, META)
            + section('indices', 'Which index should you choose?', C.prose('<p>The index decides what your money is invested in. Start here, then compare the funds that track it.</p>')
                      + text_table('Popular indices that index funds track', ['Index and what it holds', 'How it behaves'], [(f'{n}<small>{holds}</small>', how) for _, n, holds, how in INDICES])
                      + S.links('Track the index:', [('/indices/nifty-50', 'Nifty 50 today'), ('/indices', 'All indices')]) + C.ALL_LINK)
            + section('calculator', 'Index fund SIP and return calculator', C.calculator('Nifty 50 index funds', nifty, when, {1: a1, 3: a3, 5: a5}, own='Nifty 50 avg.'))
            + section('about', 'What are index funds?', WHAT)
            + section('benefits', 'Benefits of index funds', icon_on_top(features(BENEFITS, 3), len(BENEFITS)))
            + section('who', 'Who should invest in index funds?', C.cards(WHO))
            + section('choose', 'How to choose the best index fund', C.cards(CHOOSE))
            + section('risks', 'Risks of index funds', points('risk', [f'<b>{a}:</b> {b}' for a, b in RISKS]))
            + section('year-ahead', f'Index funds in {YEAR}: what to watch', C.prose(C.bullets(AHEAD)))
            + section('versus', 'Index funds vs active funds', text_table('Index funds compared with actively managed funds', ['', 'Index fund', 'Active fund'], VERSUS))
            + section('tax', 'Taxation of index funds', text_table('Tax on gains from index funds', ['Type of index fund', 'How gains are taxed'], TAX)
                      + C.prose('<p><b>Example:</b> you make a gain of ₹2,00,000 on an equity index fund held for more than 12 months, with no other such gains that year. The first ₹1,25,000 is not taxed. The remaining ₹75,000 is taxed at 12.5%, which is ₹9,375 before surcharge and cess.</p>')
                      + '<p class="ds-asof">Rules as of December 2026, for resident individuals. Check your case with a tax adviser.</p>')
            + section('how', 'How to invest in index funds online', C.steps_block(('Pick an index fund', 'Compare tracking error and cost.')))
            + C.explore(PATH)
            + S.faq_section(qa, 'Index funds FAQs')
            + '<p class="ds-asof">Mutual fund investments are subject to market risks. Read all scheme related documents carefully before investing.</p>\n')
    assert sum(counts.values()) == len(ROWS)
    crumbs = [('Home', '/'), ('Mutual Funds', '/mutual-funds'), ('Index Funds', None)]
    return C.frame(c, PATH, ROWS, when, qa, head_block, secs, main, a3, 'Invest in index funds', crumbs)


def write():
    p = os.path.join(C.ROOT, 'pages', *PATH.strip('/').split('/'), 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = build(); open(p, 'w', encoding='utf-8').write(s)
    return len(s), [PATH.strip('/') + '/index']
