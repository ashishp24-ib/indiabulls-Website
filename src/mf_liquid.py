"""/mutual-funds/debt-funds/liquid-funds: the liquid funds category page. Table, calculator and frame come from mf_category."""
import json, os

import mf_category as C
import mf_content
import mf_faqs
from mf_category import E, MF, S, YEAR, features, icon_on_top, pct, points, section, text_table

PATH = '/mutual-funds/debt-funds/liquid-funds'
META = {**{k: v for k, v in C.META.items()}, **json.load(open(os.path.join(C.ROOT, 'src', 'mf_liquid_meta.json')))['funds']}


def funds():
    return C.liquid_funds()


PAGE = dict(
    slug='liquid-funds', name='Liquid funds', noun='liquid funds', kinds={'liquid': 'Liquid'}, groups=[('liquid', 'Liquid', ('liquid',))],
    title=f'Best Liquid Funds to Invest in India {YEAR} | Indiabulls',
    desc=f'Compare the best liquid funds for {YEAR} by 1, 3 and 5 year returns, expense ratio and fund size. See liquid fund risks, exit load, tax and liquid funds vs FD.',
    lead='Compare the best liquid mutual funds (liquid MF) by 1, 3 and 5 year returns, risk, expense ratio and fund size. Returns are not fixed.',
)

WHAT = C.prose(
    '<p>A liquid fund is a debt mutual fund that lends for up to 91 days. It buys treasury bills, commercial paper, certificates of deposit and similar money market securities.</p>',
    '<h3>How do liquid funds work?</h3>',
    '<p>The fund earns interest on these short loans, and that interest shows up in its NAV. Because the securities mature soon, the NAV moves very little when interest rates change.</p>',
    '<p>A redemption usually reaches your bank account in one working day. Some schemes also offer instant redemption of up to ₹50,000 or 90% of your holding a day, whichever is lower.</p>')
BENEFITS = [('schedule', 'Money back quickly', 'Usually in one working day, with instant redemption in some schemes.'),
            ('show_chart', 'Small ups and downs', 'The NAV moves less than in most other debt funds.'),
            ('check_circle', 'No lock-in', 'Redeem any time; a small exit load applies only in the first 7 days.'),
            ('account_balance_wallet', 'For idle money', 'A place for cash you will need in weeks or a few months.'),
            ('calendar_month', 'SIP or one-time', 'Add money monthly or at once, and withdraw in parts.'),
            ('monitoring', 'Start of an STP', 'Hold a lump sum here and move it into an equity fund in steps.')]
WHO = [('Building an emergency fund', 'You want money you can reach within a day.'),
       ('Holding money for a few weeks', 'A bonus, sale proceeds or a payment due in a few months.'),
       ('Moving into equity slowly', 'You plan a systematic transfer (STP) from a lump sum.')]
CHOOSE = [('Credit quality', 'Check how much is in government securities and top-rated paper.'),
          ('Expense ratio', 'Returns are close across liquid funds, so cost matters more.'),
          ('Fund size', 'A large fund can meet big withdrawals more easily.'),
          ('Exit load', 'Money redeemed within 7 days carries a small, falling charge.'),
          ('Instant redemption', 'See whether the scheme offers it, and its limit.'),
          ('Returns over 3 and 5 years', 'Look for steadiness, not the single highest figure.')]
RISKS = [('Credit risk', 'an issuer may pay late or not at all, which lowers the NAV.'),
         ('Liquidity risk', 'in a stressed market some paper is hard to sell at a fair price.'),
         ('Interest rate risk', 'small, since holdings mature within 91 days, but not zero.'),
         ('Falling returns', 'when short-term rates fall, the fund earns less.'),
         ('No deposit insurance', 'unlike a bank deposit, your money is not insured.')]
VERSUS = [('Returns', 'Move with short-term rates; not fixed', 'Fixed when you deposit'), ('Money back', 'Usually in 1 working day', 'On maturity, or early with a penalty'),
          ('Risk', 'Low, but not zero', 'Low; insured up to ₹5 lakh per bank by DICGC'), ('Tax', 'At your slab rate, when you sell', 'At your slab rate, every year as interest accrues')]


def faqs(rows, when):
    a1, a3, a5 = (C.mean(rows, k) for k, _ in C.YEARS)
    best = max((f for f in rows if f['r3'] is not None), key=lambda f: f['r3'])
    return [
        ('What is a liquid fund?', 'A debt mutual fund that invests in money market and debt securities maturing within 91 days. It is used to hold money needed soon.'),
        (f'Which are the best liquid funds for {YEAR}?', f'No single fund is best for everyone. Among the funds listed here, {best["name"]} has the highest 3 year return, {best["r3"]:.2f}% a year to {C.day(when)}. Returns across liquid funds are close, so also compare expense ratio, fund size and credit quality.'),
        ('What returns do liquid funds give?', f'They are not fixed. The funds listed here averaged {a1:.2f}% over 1 year, {a3:.2f}% a year over 3 years and {a5:.2f}% a year over 5 years, to {C.day(when)}.'),
        ('Is a liquid fund better than a savings account?', 'A liquid fund has often earned more than a savings account, but its return is not fixed and it is not insured. A savings account gives your money at once.'),
        ('Is there an exit load in liquid funds?', 'A small exit load applies to money redeemed within 7 days, and it falls each day. There is none after that.'),
        ('How quickly can I withdraw from a liquid fund?', 'Usually in one working day. Some schemes offer instant redemption of up to ₹50,000 or 90% of your holding a day, whichever is lower.'),
        ('Can a liquid fund lose money?', 'Yes, though it is uncommon. A default or a rating downgrade of something the fund holds can lower the NAV.'),
        ('How are liquid funds taxed?', 'For units bought on or after 1 April 2023, gains are added to your income and taxed at your slab rate, however long you hold them.'),
        ('What is the difference between a liquid fund and an overnight fund?', 'An overnight fund holds securities that mature in one day. A liquid fund holds securities maturing within 91 days, so it carries a little more risk and may earn a little more.'),
    ]


def build():
    S.reset()
    c, rows = PAGE, funds()
    when = min(f['date'] for f in rows)
    a1, a3, a5 = (C.mean(rows, k) for k, _ in C.YEARS)
    tiles = MF.stats([('1Y average', pct(a1)), ('3Y average', pct(a3)), ('5Y average', pct(a5)), ('Lock-in', 'None')], 4, ' ds-stats--tiles ds-stats--read')
    head_block = (f'<section id="top" aria-label="{c["name"]}"><div class="ds-price-block"><h1 class="ds-price-block-title">Best Liquid Mutual Funds <span>in India {YEAR}</span></h1>'
                  f'<p class="ds-price-block-lead">{c["lead"]}</p>{tiles}</div>'
                  f'<p class="ds-asof">Averages of the {len(rows)} funds listed below, to {C.day(when)}. 3Y and 5Y are a yearly average.</p></section>\n')
    secs = [('funds', 'Funds'), ('calculator', 'Calculator'), ('about', 'What it is'), ('benefits', 'Benefits'), ('risks', 'Risks'), ('tax', 'Tax'), ('how', 'How to invest'), ('faq', 'FAQs')]
    qa = faqs(rows, when) + mf_content.more(PATH) + mf_faqs.Q['liquid-funds']
    debt = C.DEBT
    main = (C.fund_list(c, rows, when, META)
            + section('calculator', 'Liquid fund SIP and return calculator', C.calculator(c['name'], rows, when, {1: a1, 3: a3, 5: a5}, own='Liquid avg.'))
            + section('about', 'What are liquid funds?', WHAT + C.ALL_LINK)
            + section('benefits', 'Benefits of liquid funds', icon_on_top(features(BENEFITS, 3), len(BENEFITS)))
            + section('who', 'Who should invest in liquid funds?', C.cards(WHO))
            + section('choose', 'How to choose the best liquid fund', C.cards(CHOOSE))
            + section('risks', 'Risks of liquid funds', points('risk', [f'<b>{a}:</b> {b}' for a, b in RISKS]))
            + section('versus', 'Liquid funds vs fixed deposit (FD)', text_table('Liquid funds compared with a fixed deposit', ['', 'Liquid fund', 'Fixed deposit'], VERSUS))
            + section('tax', 'Taxation of liquid funds', text_table('Tax on gains from liquid funds', ['Units and holding period', 'How gains are taxed'], [(f'{a}<small>{b}</small>', x) for a, b, x in debt['tax']])
                      + '<p class="ds-asof">Rules as of December 2026, for resident individuals, before surcharge and cess. Dividends (IDCW) are taxed at your slab rate, with 10% TDS when they pass ₹10,000 a year from one fund house. Check your case with a tax adviser.</p>')
            + section('how', 'How to invest in liquid funds online', C.steps_block(('Pick a liquid fund', 'Compare cost and credit quality.')))
            + C.explore(PATH)
            + S.faq_section(qa, 'Liquid funds FAQs')
            + '<p class="ds-asof">Mutual fund investments are subject to market risks. Read all scheme related documents carefully before investing.</p>\n')
    crumbs = [('Home', '/'), ('Mutual Funds', '/mutual-funds'), ('Debt Funds', '/mutual-funds/debt-funds'), ('Liquid Funds', None)]
    return C.frame(c, PATH, rows, when, qa, head_block, secs, main, a3, 'Invest in liquid funds', crumbs)


def write():
    p = os.path.join(C.ROOT, 'pages', *PATH.strip('/').split('/'), 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = build(); open(p, 'w', encoding='utf-8').write(s)
    return len(s), [PATH.strip('/') + '/index']
