#!/usr/bin/env python3
"""The words of three small-savings calculator pages: NSC, SCSS and Post Office MIS (18 Dec 2026).

Same rules as src/calc_content.py. Every figure that comes from the calculator maths in a table, a worked example or an answer is worked out by
src/calc_engine.py (or by the plain formula printed next to it) from the same inputs the calculator uses, so a table and the calculator cannot disagree.
Scheme rates are set by the government every quarter and the rules change: each page calls the starting rate the calculator's own assumption, never quotes a
rate as current, and states a rule (a limit, an age, a tax treatment) only as "at the time of writing" with a pointer to the India Post and Ministry of Finance
sites. No page says what any scheme will pay, recommends a scheme or states a penalty.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

PAGES = {}

NSC, SCSS, MIS = 'nsc-calculator', 'scss-calculator', 'post-office-mis-calculator'
SITES = 'the India Post and Ministry of Finance sites'


def run(slug, **o): return E.run(SPECS[slug], o)
def rate(x): return f'{x:g}%'
def ceil100(x): return math.ceil(x / 100 - 1e-9) * 100
def lakh(v):
    """A round amount in lakh for a table heading: ₹5 lakh, ₹7.5 lakh."""
    return '₹' + f'{v / 1e5:g}' + ' lakh'
def times(x): return f'{x:.2f}'.rstrip('0').rstrip('.') + ' times'


# ================================================================ NSC
_nb = run(NSC); _nv = _nb['v']; _nr = _nv['rate'] / 100; _nP = _nv['amt']; _nN = _nv['yrs']
_n_val, _n_int = _nb['head'], _nb['parts'][1]
_n_rows = _nb['rows']
assert abs(_n_val - _nP * (1 + _nr) ** _nN) < 1e-6
_n_fd_same = val('fd-calculator', amt=_nP, rate=_nv['rate'], yrs=_nN)
_n_fd_own = val('fd-calculator')
_n_fd_own_rate = SPECS['fd-calculator']['inputs'][1]['val']
_n_simple = _nP * (1 + _nr * _nN)
_n_double = math.log(2) / math.log(1 + _nr)


def nsc_year_rows():
    out = []; prev = 0
    for y, p, i, v, _a, _b in _n_rows:
        out.append([f'Year {y}', inr(v), inr(i - prev), inr(i)]); prev = i
    return out


def nsc_goal_rows():
    rows = []
    for t in (100000, 200000, 500000, 1000000, 2500000):
        cells = []
        for r in (7, _nv['rate'], 8.5):
            need = ceil100(t / (1 + r / 100) ** _nN)
            assert val(NSC, amt=need, rate=r, yrs=_nN) >= t - 1e-6, 'the amount must reach the target'
            cells.append(inr(need))
        rows.append([inr(t)] + cells)
    return rows


_n_goal_rows = nsc_goal_rows()
_n_goal_head = ['Target at maturity'] + [f'At {rate(r)}' for r in (7, _nv['rate'], 8.5)]


def nsc_val(amt, r, yrs=5): return val(NSC, amt=amt, rate=r, yrs=yrs)


_n_cmp_rows = [
    ['NSC at ' + rate(_nv['rate']) + ', compounded yearly, paid at maturity', inr(_n_val), inr(_n_int)],
    ['FD at ' + rate(_nv['rate']) + ', compounded every quarter', inr(_n_fd_same), inr(_n_fd_same - _nP)],
    ['FD at ' + rate(_n_fd_own_rate) + ' (the FD calculator’s own starting rate), compounded every quarter', inr(_n_fd_own), inr(_n_fd_own - _nP)],
    ['Simple interest at ' + rate(_nv['rate']) + ', never added to the amount', inr(_n_simple), inr(_n_simple - _nP)]]

_n_lump_pa = val('lumpsum-calculator', amt=_nP, rate=_nv['rate'], yrs=_nN)
assert abs(_n_lump_pa - _n_val) < 1e-6

PAGES[NSC] = dict(
    title='NSC Calculator: Maturity Value and Interest | Indiabulls',
    desc='Free NSC calculator: enter your amount, an interest rate and the years to see the maturity value and interest of a National Savings Certificate, year by year.',
    h1='NSC Calculator', tail='Maturity Value and Interest',
    lead='Use this NSC calculator to estimate what a National Savings Certificate could be worth when it matures. Enter the amount, an interest rate and the years: interest is compounded yearly and paid at maturity.',
    family=['nsc-calculator', 'ppf-calculator', 'fd-calculator', 'scss-calculator', 'post-office-mis-calculator'],
    more=['fd-calculator', 'ppf-calculator', 'rd-calculator', 'compound-interest-calculator', 'inflation-calculator', 'income-tax-calculator'],
    cta='Start investing',
    note='Estimates only. The calculator starts at an assumed interest rate that you can change; scheme rates are set by the government every quarter, so check the current rate and rules on the India Post and Ministry of Finance sites. Tax, early encashment and the exact dates of issue and maturity are not included.',
    sections=[
        dict(id='what-is', nav='What is an NSC calculator', h2='What Is an NSC Calculator?', blocks=[
            ('p', 'The National Savings Certificate (NSC) is a post office saving scheme run by the Government of India. You buy a certificate for an amount, hold it for 5 years and get the amount back with interest. At the time of writing, the interest is compounded yearly and paid only at maturity. An NSC calculator shows what that comes to.'),
            ('p', 'The calculator starts at an assumed rate of ' + rate(_nv['rate']) + ', which is its own starting value and not the current rate. At that rate, ' + inr(_nP) + ' held for ' + str(_nN) + ' years grows to about <b>' + inr(_n_val) + '</b>, an interest of <b>' + inr(_n_int) + '</b>, or ' + times(_n_val / _nP) + ' the amount you put in.'),
            ('note', 'Check the current rate and rules on ' + SITES + ' before you buy. The calculator multiplies the rate you give it; it cannot tell you what a certificate will pay.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the NSC Calculator', blocks=[
            ('steps', [('Enter the amount', 'The sum you plan to put into the certificate, from ₹1,000 up.'),
                       ('Set the interest rate', 'The calculator starts at ' + rate(_nv['rate']) + '. Replace it with the current rate, or try a few rates to see how much a change matters.'),
                       ('Pick the years', 'An NSC runs for 5 years. The shorter periods show what the same rate would give over fewer years, so you can compare with other options.'),
                       ('Read the result', 'The maturity value, the interest earned and the value at the end of every year, in the chart and the table.')])]),
        dict(id='formula', nav='Formula', h2='NSC Maturity Formula: How the Value Is Worked Out', blocks=[
            ('p', 'Interest is added to the amount once a year, and the next year’s interest is earned on the larger amount. You receive it all at maturity:'),
            ('formula', 'A = P × (1 + r)<sup>t</sup>'),
            ('ul', ['<b>A</b> is the maturity value.', '<b>P</b> is the amount you invest.', '<b>r</b> is the yearly interest rate as a decimal, ' + rate(_nv['rate']) + ' being ' + f'{_nr:g}' + '.', '<b>t</b> is the number of years.']),
            ('p', 'Worked out: ' + inr(_nP) + ' × (1 + ' + f'{_nr:g}' + ')<sup>' + str(_nN) + '</sup> = <b>' + inr(_n_val) + '</b>. The interest is ' + inr(_n_int) + '. Here is how it builds, year by year:'),
            ('table', 'Value and interest of an NSC year by year', ['At the end of', 'Value', 'Interest earned that year', 'Interest so far'], nsc_year_rows(), False),
            ('note', 'The interest earned each year is a little larger than the year before, because it is worked out on the amount plus the interest already added. In the real certificate the money is paid only at maturity.')]),
        dict(id='returns-table', nav='Maturity tables', h2='NSC Maturity Value by Amount, Period and Rate', blocks=[
            ('p', 'The value of a certificate at ' + rate(_nv['rate']) + ' for different amounts and numbers of years:'),
            ('matrix', matrix(NSC, [(inr(a), {'amt': a}) for a in (10000, 50000, 100000, 500000, 1000000)], [(yr_, {'yrs': n}) for n, yr_ in ((1, '1 year'), (2, '2 years'), (3, '3 years'), (4, '4 years'), (5, '5 years'))], money, 'Amount', 'NSC value at the calculator’s starting rate for different amounts and periods')),
            ('h3', 'The same certificate at different rates'),
            ('p', 'The government sets the rate and revises it, so test a few. The value after 5 years at each rate:'),
            ('matrix', matrix(NSC, [(rate(r), {'rate': r}) for r in (6.5, 7, 7.5, 8, 8.5)], [(inr(a), {'amt': a, 'yrs': 5}) for a in (50000, 100000, 500000, 1000000)], money, 'Rate', 'NSC value after 5 years at different interest rates')),
            ('note', 'These rates are assumptions to test, not predictions. A difference of half a point looks small, but on ' + inr(1000000) + ' it is ' + inr(nsc_val(1e6, 7.5) - nsc_val(1e6, 7)) + ' over 5 years between 7% and 7.5%.')]),
        dict(id='target', nav='Invest for a target', h2='How Much to Invest in NSC to Reach a Target', blocks=[
            ('p', 'You can also work backwards. If you know what you want at maturity, divide it by (1 + r)<sup>t</sup>. The amount to invest for each target after ' + str(_nN) + ' years, rounded up to the next ₹100 so the target is met:'),
            ('table', 'Amount to invest in an NSC to reach a target after 5 years at different rates', _n_goal_head, _n_goal_rows, False),
            ('p', 'Use it for a goal that falls 5 years away, such as a down payment or a course fee. For a goal further out or one that must keep pace with prices, see the ' + lk('goal-planning-calculator') + ' and the ' + lk('inflation-calculator') + '.'),
            ('note', 'These are the amounts at an assumed rate. If the rate on the certificate you buy is lower, you need to invest more.')]),
        dict(id='compounding', nav='Why it differs from an FD', h2='Why an NSC and an FD Show Different Numbers', blocks=[
            ('p', 'Two things set the result: the rate and how often interest is added. An NSC compounds once a year. Most bank fixed deposits add interest every quarter, which gives a slightly larger figure at the same rate. Here is ' + inr(_nP) + ' over ' + str(_nN) + ' years four ways:'),
            ('table', 'The same amount over 5 years at different rates and compounding', ['How it earns', 'Maturity value', 'Interest'], _n_cmp_rows, False),
            ('p', 'Compounding is worth the most when you leave the interest in, which is why the last row, with no interest on interest, is the smallest. The gap between yearly and quarterly compounding at the same rate is ' + inr(_n_fd_same - _n_val) + ' here, so the rate matters more than the compounding. The ' + lk('compound-interest-calculator') + ' lets you change how often interest is added, and the ' + lk('simple-interest-calculator') + ' shows the no-compounding case.'),
            ('note', 'These rates are only for comparison. Banks and the government set their own rates, and they differ. Compare with the rates on offer today.')]),
        dict(id='who', nav='Who it suits', h2='Who an NSC Suits and Who It Does Not', blocks=[
            ('h3', 'It may suit you if'),
            ('ul', ['You have a sum you will not need for 5 years and want a government-run scheme with a rate fixed by the government rather than the market.',
                    'You want to let interest build up and receive it all at the end, instead of taking it as income.',
                    'You want a simple, low-effort place for a medium-term goal that sits about 5 years away.']),
            ('h3', 'It may not suit you if'),
            ('ul', ['You need regular income. An NSC pays nothing until maturity; look at the ' + lk('scss-calculator') + ' or the ' + lk('post-office-mis-calculator') + ' instead.',
                    'You may need the money before 5 years. Early encashment is allowed only in specific cases, so check the rules.',
                    'You want growth that can beat inflation by a wide margin. A fixed rate can fall behind rising prices.',
                    'You are in a higher tax slab and the interest is fully taxed. Check the current rules before you decide.'])]),
        dict(id='compare', nav='NSC vs FD vs PPF', h2='NSC vs FD vs PPF and the Other Post Office Schemes', blocks=[
            ('table', 'NSC compared with PPF, a bank FD, SCSS and Post Office MIS', ['', 'NSC', 'PPF', 'Bank FD', 'SCSS', 'Post Office MIS'], [
                ['Term', '5 years', '15 years, extendable in blocks of five', 'You choose', '5 years, extendable once by 3', '5 years'],
                ['How you invest', 'A lump sum', 'Yearly deposits', 'A lump sum', 'A lump sum', 'A lump sum'],
                ['When interest is paid', 'At maturity, compounded yearly', 'Credited yearly, with the balance', 'At maturity, or as a payout', 'Every quarter', 'Every month'],
                ['Who sets the rate', 'The government, every quarter', 'The government, every quarter', 'The bank', 'The government, every quarter', 'The government, every quarter'],
                ['Best for', 'Growing a sum for a goal 5 years away', 'Long-term saving', 'A goal of any length', 'Regular income for seniors', 'Regular income']], True),
            ('p', 'See each one on its own numbers: the ' + lk('ppf-calculator') + ', the ' + lk('fd-calculator') + ', the ' + lk('scss-calculator') + ' and the ' + lk('post-office-mis-calculator') + '. Rates differ between schemes and change, so compare them with the rates on offer on the day you decide.'),
            ('note', 'Details such as the deposit limits and who can open an account are set by the government and can change. Check the current rules on ' + SITES + '.')]),
        dict(id='tax', nav='Tax on NSC', h2='Tax on NSC in General Terms', blocks=[
            ('features', [('newspaper', 'The interest is taxable', 'At the time of writing, the interest on an NSC is added to your income and taxed at your slab rate. Check the current rules on when it is counted, since it is paid only at maturity.'),
                          ('check_circle', 'A deduction may apply', 'A deduction for money put into NSC has been available under the old tax regime up to a yearly limit. Check whether it applies to you, and whether it is allowed in the regime you choose.'),
                          ('info', 'Your slab decides the real return', 'The higher your slab, the more of the interest goes in tax, so your return after tax is lower than the figure here.'),
                          ('tune', 'Rules change', 'The limit and the treatment are set by the Finance Act and can change every year. Use the ' + lk('income-tax-calculator') + ' for your own tax and check with a tax adviser.')])]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Five Mistakes to Avoid When You Use an NSC Calculator', blocks=[
            ('features', [('info', 'Treating the starting rate as the current one', 'The calculator starts at ' + rate(_nv['rate']) + ' as an assumption. Look up the current rate and enter it.'),
                          ('tune', 'Comparing at different compounding', 'An FD that compounds quarterly shows a larger figure than an NSC at the same rate. Compare after tax and at the rates on offer, not on the headline alone.'),
                          ('newspaper', 'Forgetting the tax on interest', 'The result is before tax. In a higher slab, the interest left in your hands is noticeably smaller.'),
                          ('lock', 'Planning to take the money out early', 'Early encashment is allowed only in specific cases. Choose an amount you can leave alone for 5 years.'),
                          ('show_chart', 'Ignoring inflation', 'If prices rise faster than the rate, the money buys less at maturity. Check with the ' + lk('inflation-calculator') + '.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the NSC Calculator Leaves Out', blocks=[
            ('features', [('info', 'A changing rate', 'The calculator uses one rate for the whole term. Check the current rate, and check how the scheme treats a rate change after you buy a certificate.'),
                          ('event', 'Exact dates', 'It counts whole years. The real certificate runs from its date of issue to its date of maturity.'),
                          ('lock', 'Early encashment', 'Closing before maturity is allowed only in specific cases, and the amount paid can differ. The calculator assumes you hold to the end.'),
                          ('newspaper', 'Tax', 'Neither the tax on the interest nor any deduction is included. Check the current rules.'),
                          ('monitoring', 'Inflation', 'The result is in rupees of the day it is paid. What those rupees buy then is not shown.')])]),
    ],
    faqs=[
        ('What is the NSC interest rate?', 'The government sets it and revises it every quarter, so it changes. This calculator starts at an assumed ' + rate(_nv['rate']) + ' that you can change. Check the current rate on the India Post and Ministry of Finance sites before you rely on the result.'),
        ('How is the NSC maturity amount calculated?', 'The amount is multiplied by (1 + the yearly rate) once for every year: A = P × (1 + r)^t. For ' + inr(_nP) + ' at ' + rate(_nv['rate']) + ' for ' + str(_nN) + ' years that is ' + inr(_n_val) + '. Interest is compounded yearly and paid at maturity.'),
        ('How much will ₹1 lakh become in NSC after 5 years?', 'At the calculator’s starting rate of ' + rate(_nv['rate']) + ', ₹1 lakh grows to about ' + inr(_n_val) + ', an interest of ' + inr(_n_int) + '. At 7% it would be ' + inr(nsc_val(1e5, 7)) + ' and at 8.5% ' + inr(nsc_val(1e5, 8.5)) + '. The real figure depends on the rate on the day you buy.'),
        ('How much will ₹5 lakh become in NSC after 5 years?', 'At the calculator’s starting rate of ' + rate(_nv['rate']) + ', ₹5 lakh grows to about ' + inr(nsc_val(5e5, _nv['rate'])) + ' after 5 years, an interest of ' + inr(nsc_val(5e5, _nv['rate']) - 5e5) + '. At 7% the result is ' + inr(nsc_val(5e5, 7)) + '. Rates change, so check the current one.'),
        ('Is NSC interest paid every year or at maturity?', 'At the time of writing, the interest is compounded yearly and paid together with the amount at maturity. You do not receive it each year. Check the current rules on the India Post site, and see the Tax section above for how the interest is taxed.'),
        ('Is the interest on NSC taxable?', 'At the time of writing, yes: the interest is added to your income and taxed at your slab rate. Check the current rules, including when the interest is counted, because it is paid at maturity. The calculator’s result is before tax.'),
        ('Can I claim a tax deduction on NSC?', 'A deduction for money invested in NSC has been available under the old tax regime up to a yearly limit. Whether you can use it depends on the regime you choose and on the current rules, so check them or ask a tax adviser.'),
        ('What is the minimum amount for an NSC?', 'The calculator accepts amounts from ₹1,000, which is its own starting range. The scheme’s minimum, the multiples allowed and any maximum are set by the government. Check the current rules on the India Post site before you buy.'),
        ('NSC or FD: which gives more?', 'It depends on the rates on the day. At ' + rate(_nv['rate']) + ' an NSC gives ' + inr(_n_val) + ' on ' + inr(_nP) + ' over 5 years; a bank FD at ' + rate(_n_fd_own_rate) + ' compounded quarterly gives ' + inr(_n_fd_own) + '. Both rates are only assumptions here, so compare current ones and the tax on each.'),
        ('NSC or PPF: which is better?', 'They differ. An NSC is a lump sum held for 5 years. PPF takes yearly deposits for 15 years and can be extended. Both carry government-set rates that change. Pick by the length of your goal and how you will invest, and compare them with the ' + lk('ppf-calculator') + '.'),
        ('Can I withdraw my NSC before 5 years?', 'Early encashment is allowed only in specific cases under the scheme’s rules, and the amount paid can differ from the maturity value. Check the current rules on the India Post site before you buy, and invest only what you can leave for 5 years.'),
        ('How long does it take for an NSC to double?', 'At ' + rate(_nv['rate']) + ' compounded yearly, money doubles in about ' + f'{_n_double:.1f}' + ' years, longer than the 5-year term. After 5 years the amount is ' + times(_n_val / _nP) + ' what you put in. A different rate changes the time; this is only an estimate.'),
        ('Does the NSC calculator show the return after tax?', 'No. It shows the interest and the maturity value before tax. The interest is taxable at the time of writing, so your return after tax is lower. Use the ' + lk('income-tax-calculator') + ' to see how your own slab affects it.'),
    ])


# ================================================================ SCSS
_sb = run(SCSS); _sv = _sb['v']; _sP = _sv['amt']; _sr = _sv['rate'] / 100
_s_q = _sb['head']; _s_year = _s_q * 4; _s_tot5 = _s_q * 4 * 5
_s_b8 = run(SCSS, term='8'); _s_tot8 = _s_b8['head'] * 4 * 8
assert abs(_s_q - _sP * _sr / 4) < 1e-6
_s_max = SPECS[SCSS]['inputs'][0]['max']
_s_rate_own = _sv['rate']


def scss_q(slug, o): return inr(run(SCSS, **o)['head'])
def scss_tot(slug, o): return run(SCSS, **o)['x']['tot']


_s_deposits = (100000, 500000, 1000000, 1500000, 2000000, 3000000)
_s_rates = (7, 7.5, 8, 8.5, 9)

_s_term_rows = []
for _d in (500000, 1000000, 1500000, 2000000, 3000000):
    _a = run(SCSS, amt=_d); _b = run(SCSS, amt=_d, term='8')
    _t5 = _a['head'] * 4 * 5; _t8 = _b['head'] * 4 * 8
    _s_term_rows.append([inr(_d), inr(_a['head']), inr(_t5), inr(_t8), inr(_t8 - _t5)])

_s_month_rows = []
for _d in _s_deposits:
    _a = run(SCSS, amt=_d)
    _s_month_rows.append([inr(_d), inr(_a['head']), inr(_a['head'] / 3), inr(_a['head'] * 4)])

_s_infl = (4, 6, 8)
_s_infl_rows = [[f'{i}% a year'] + [inr(_s_q / (1 + i / 100) ** y) for y in (3, 5, 8)] for i in _s_infl]

# the monthly equivalent on the largest MIS deposit, in the three income options (each at its own calculator's starting rate)
_mis_cap = SPECS[MIS]['inputs'][0]['max']
_s9 = run(SCSS, amt=_mis_cap)['head'] / 3
_m9 = run(MIS, amt=_mis_cap)['head']
_fd_pay_rate = SPECS['fd-calculator']['inputs'][1]['val']
_f9 = _mis_cap * _fd_pay_rate / 100 / 4 / 3
_s_cmp_rows = [
    ['SCSS at ' + rate(_s_rate_own) + ', paid every quarter', inr(_s9 * 3), inr(_s9)],
    ['Post Office MIS at ' + rate(SPECS[MIS]['inputs'][1]['val']) + ', paid every month', inr(_m9 * 3), inr(_m9)],
    ['A bank FD with a payout at ' + rate(_fd_pay_rate) + ', paid every quarter', inr(_f9 * 3), inr(_f9)]]

_s30 = run(SCSS, amt=_s_max)
_s30_q = _s30['head']

PAGES[SCSS] = dict(
    title='SCSS Calculator: Quarterly Interest and Returns | Indiabulls',
    desc='Free SCSS calculator: enter your deposit, an interest rate and 5 or 8 years to see the quarterly interest, yearly interest and total for a senior citizen.',
    h1='SCSS Calculator', tail='Quarterly Interest for Seniors',
    lead='Use this SCSS calculator to see the interest a Senior Citizens Savings Scheme deposit pays every quarter, in a year and over 5 or 8 years. Enter your deposit and a rate; the deposit comes back at the end.',
    family=['scss-calculator', 'post-office-mis-calculator', 'nsc-calculator', 'fd-calculator'],
    more=['fd-calculator', 'post-office-mis-calculator', 'nsc-calculator', 'swp-calculator', 'inflation-calculator', 'income-tax-calculator'],
    cta='Start investing',
    note='Estimates only. The calculator starts at an assumed interest rate that you can change; scheme rates are set by the government every quarter, so check the current rate and rules on the India Post and Ministry of Finance sites. Tax and TDS, early closure and the exact payout dates are not included.',
    sections=[
        dict(id='what-is', nav='What is an SCSS calculator', h2='What Is an SCSS Calculator?', blocks=[
            ('p', 'The Senior Citizens Savings Scheme (SCSS) is a government-backed deposit scheme for people aged 60 and above, with some conditions for retirees from 55. You put in a lump sum, receive interest every quarter, and get the deposit back at the end. An SCSS calculator shows how much that interest comes to.'),
            ('p', 'The calculator starts at an assumed rate of ' + rate(_s_rate_own) + ', its own starting value and not the current rate. On a deposit of ' + inr(_sP) + ', that is <b>' + inr(_s_q) + '</b> every quarter, <b>' + inr(_s_year) + '</b> a year and <b>' + inr(_s_tot5) + '</b> over 5 years. Your ' + inr(_sP) + ' is returned at the end.'),
            ('note', 'Check the current rate and rules on ' + SITES + '. The calculator multiplies the rate you give it; it cannot tell you what the scheme will pay.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the SCSS Calculator', blocks=[
            ('steps', [('Enter your deposit', 'The lump sum you plan to put in, up to ' + inr(_s_max) + ', which is the maximum at the time of writing.'),
                       ('Set the interest rate', 'The calculator starts at ' + rate(_s_rate_own) + '. Replace it with the current rate, or test a few.'),
                       ('Choose 5 or 8 years', 'The scheme runs for 5 years and can be extended once by 3 years. Pick 8 years to include the extension.'),
                       ('Read the result', 'The interest paid every quarter, in a year and over the term, and the amount you get back at the end.')])]),
        dict(id='formula', nav='Formula', h2='SCSS Interest Formula: How the Quarterly Income Is Worked Out', blocks=[
            ('p', 'SCSS pays the interest out instead of adding it to the deposit, so it does not compound. Each quarter pays a quarter of the yearly interest:'),
            ('formula', 'Quarterly interest = P × r ÷ 4 &nbsp;&nbsp;|&nbsp;&nbsp; Total interest = Quarterly interest × 4 × years'),
            ('ul', ['<b>P</b> is your deposit.', '<b>r</b> is the yearly interest rate as a decimal, ' + rate(_s_rate_own) + ' being ' + f'{_sr:g}' + '.', '<b>years</b> is 5, or 8 with the extension.']),
            ('p', 'Worked out for ' + inr(_sP) + ': ' + inr(_sP) + ' × ' + f'{_sr:g}' + ' ÷ 4 = <b>' + inr(_s_q) + '</b> a quarter. Over 5 years that is ' + inr(_s_q) + ' × 4 × 5 = <b>' + inr(_s_tot5) + '</b>, and over 8 years ' + inr(_s_tot8) + '. Add the deposit back at the end and you have received ' + inr(_sP + _s_tot5) + ' in all over 5 years.'),
            ('note', 'Because the interest is paid out and not reinvested, the total grows in a straight line. It is not what a compounding scheme would give. See the ' + lk('nsc-calculator') + ' for that.')]),
        dict(id='returns-table', nav='Interest tables', h2='SCSS Interest by Deposit and Rate', blocks=[
            ('p', 'The interest paid every quarter for different deposits at some rates to test:'),
            ('matrix', matrix(SCSS, [(lakh(d), {'amt': d}) for d in _s_deposits], [(rate(r), {'rate': r}) for r in _s_rates], scss_q, 'Deposit', 'SCSS interest every quarter for different deposits and rates')),
            ('h3', 'The total interest over 5 years'),
            ('matrix', matrix(SCSS, [(lakh(d), {'amt': d}) for d in _s_deposits], [(rate(r), {'rate': r}) for r in _s_rates], scss_tot, 'Deposit', 'SCSS total interest over 5 years for different deposits and rates')),
            ('note', 'The rates are assumptions to test, not predictions. Even a small change in the rate adds up: on ' + inr(_s_max) + ' a half point changes the quarterly interest by ' + inr(run(SCSS, amt=_s_max, rate=8.5)['head'] - run(SCSS, amt=_s_max, rate=8)['head']) + '.')]),
        dict(id='term', nav='5 years or 8 years', h2='5 Years or 8 Years: What the Extension Adds', blocks=[
            ('p', 'An SCSS account runs for 5 years and, at the time of writing, can be extended once by 3 years. The extension does not change the quarterly interest at the same rate; it adds 12 more quarters. At ' + rate(_s_rate_own) + ':'),
            ('table', 'SCSS interest over 5 years and over 8 years with the extension', ['Deposit', 'Every quarter', 'Over 5 years', 'Over 8 years', 'Added by the extension'], _s_term_rows, False),
            ('note', 'The extension is your choice at the end of 5 years. Check which rate applies to the extra years: the 8-year figure assumes the same rate throughout, which may not hold.')]),
        dict(id='monthly', nav='Quarterly interest as monthly income', h2='Turning Quarterly Interest into a Monthly Budget', blocks=[
            ('p', 'SCSS pays every quarter, but most household bills come every month. Dividing the quarterly interest by 3 gives the income you can spread across the months, as long as you set the money aside when it arrives. At ' + rate(_s_rate_own) + ':'),
            ('table', 'SCSS interest as a quarterly amount, a monthly average and a yearly amount', ['Deposit', 'Every quarter', 'A month on average', 'A year'], _s_month_rows, False),
            ('p', 'If you want an income paid every month, see the ' + lk('post-office-mis-calculator') + '. To plan what to draw from savings besides a deposit like this, use the ' + lk('swp-calculator') + '.'),
            ('h3', 'What the same income buys later'),
            ('p', 'The quarterly interest stays the same for the whole term while prices usually rise. What a quarter’s ' + inr(_s_q) + ' would buy in today’s money, if prices rise at the rates below (assumptions, not forecasts):'),
            ('table', 'The value in today’s money of a fixed quarterly interest if prices rise', ['If prices rise', 'After 3 years', 'After 5 years', 'After 8 years'], _s_infl_rows, False),
            ('note', 'The interest is fixed in rupees. Plan so that the budget still works as prices rise, and see the ' + lk('inflation-calculator') + ' for your own figures.')]),
        dict(id='rules', nav='SCSS at a glance', h2='SCSS Eligibility and Rules in Plain Terms', blocks=[
            ('table', 'Senior Citizens Savings Scheme at a glance, at the time of writing', ['', 'Rule'], [
                ['Who can open one', 'People aged 60 and above, and some retirees from 55, with conditions'],
                ['Term', '5 years, which can be extended once by 3 years'],
                ['Maximum deposit', inr(_s_max) + ' at the time of writing'],
                ['Interest', 'Set by the government, revised every quarter and paid every quarter'],
                ['Tax', 'The interest is taxable, and rules on tax deducted at source apply'],
                ['Closing early', 'Allowed with conditions. Check the current rules']], True),
            ('note', 'This is a summary. The age conditions, the limit, the tax treatment and the rules for closing early are set by the government and can change. Check the current rules on ' + SITES + ' or with the bank or post office where you open the account.')]),
        dict(id='compare', nav='SCSS vs FD and MIS', h2='SCSS vs a Bank FD vs Post Office MIS', blocks=[
            ('p', 'All three can give a regular income. Here is the monthly average on ' + inr(_mis_cap) + ', each at the starting rate of its own calculator. These rates are assumptions and they differ from scheme to scheme:'),
            ('table', 'Income on 9 lakh rupees from SCSS, Post Office MIS and a bank FD with a payout', ['Option', 'Per quarter', 'A month on average'], _s_cmp_rows, False),
            ('table', 'SCSS compared with Post Office MIS, a bank FD and NSC', ['', 'SCSS', 'Post Office MIS', 'Bank FD with payout', 'NSC'], [
                ['Who can invest', 'Seniors, with conditions', 'Individuals, check the rules', 'Most adults', 'Individuals, check the rules'],
                ['How often it pays', 'Every quarter', 'Every month', 'Monthly, quarterly or yearly', 'Once, at maturity'],
                ['Term', '5 years, extendable once by 3', '5 years', 'You choose', '5 years'],
                ['Who sets the rate', 'The government', 'The government', 'The bank', 'The government']], True),
            ('p', 'Compare with the ' + lk('fd-calculator') + ', the ' + lk('post-office-mis-calculator') + ' and the ' + lk('nsc-calculator') + '. Check the current rates on the day you decide, since each moves independently.'),
            ('note', 'Who can invest, the limits and the tax treatment can change. Check the current rules before you choose.')]),
        dict(id='who', nav='Who it suits', h2='Who SCSS Suits and Who It Does Not', blocks=[
            ('h3', 'It may suit you if'),
            ('ul', ['You are 60 or above, or a retiree who meets the conditions, and want a steady quarterly payout from money you will not need for several years.',
                    'You prefer a government-run scheme with a rate set by the government to a market-linked return.',
                    'You are comfortable leaving the deposit alone for 5 years.']),
            ('h3', 'It may not suit you if'),
            ('ul', ['You do not meet the age conditions. The scheme is open only to those who do.',
                    'You want growth. The interest is paid out, not added to the deposit, so nothing compounds; the ' + lk('nsc-calculator') + ' shows a scheme that does.',
                    'You may need the deposit before 5 years. Closing early is allowed with conditions, so check the rules first.',
                    'You want to invest more than the limit. The scheme caps the deposit at ' + inr(_s_max) + ' at the time of writing.'])]),
        dict(id='tax', nav='Tax on SCSS', h2='Tax on SCSS in General Terms', blocks=[
            ('features', [('newspaper', 'The interest is taxable', 'At the time of writing, the interest is added to your income and taxed at your slab rate. The result in the calculator is before tax.'),
                          ('info', 'TDS can apply', 'Tax can be deducted at source when the interest goes above a limit set by the tax rules. Check the current threshold and what you can do about it with your post office or bank.'),
                          ('person', 'Seniors’ allowances', 'The tax rules for senior citizens differ from those for others, including the basic exemption and some deductions. Check the current rules for your age.'),
                          ('tune', 'Rules change', 'They are set by the Finance Act and can change every year. Use the ' + lk('income-tax-calculator') + ' for your own tax and check with a tax adviser.')])]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Five Mistakes to Avoid When You Use an SCSS Calculator', blocks=[
            ('features', [('info', 'Treating the starting rate as the current one', 'The calculator starts at ' + rate(_s_rate_own) + ' as an assumption. Look up the current rate and enter it.'),
                          ('calendar_month', 'Counting on monthly cash', 'SCSS pays every quarter. If your bills are monthly, set the money aside as it arrives, or look at a scheme that pays monthly.'),
                          ('newspaper', 'Forgetting tax and TDS', 'The quarterly figure is before tax. The interest left in your hands can be noticeably smaller.'),
                          ('lock', 'Locking in more than you can spare', 'Closing before the term is allowed only with conditions. Keep enough money outside the scheme for emergencies.'),
                          ('show_chart', 'Ignoring inflation', 'The interest does not rise with prices. Check what the income buys in later years, with the table above or the ' + lk('inflation-calculator') + '.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the SCSS Calculator Leaves Out', blocks=[
            ('features', [('info', 'A changing rate', 'The calculator uses one rate for the whole term. Check the current rate, and check how the scheme treats the rate when you extend.'),
                          ('event', 'Payout dates', 'It treats the interest as four equal quarterly payments. Check the real payout dates and the amount of the first payment with your post office or bank.'),
                          ('lock', 'Early closure', 'Closing before the term is allowed with conditions, and the amount paid can differ. The calculator assumes you stay to the end.'),
                          ('newspaper', 'Tax', 'Tax on the interest and any TDS are not included. Check the current rules.'),
                          ('monitoring', 'Reinvesting the income', 'The interest is paid out and spent or reinvested by you. Anything it earns after that is not shown.')])]),
    ],
    faqs=[
        ('What is the SCSS interest rate?', 'The government sets it and revises it every quarter, so it changes. This calculator starts at an assumed ' + rate(_s_rate_own) + ' that you can change. Check the current rate on the India Post and Ministry of Finance sites before you rely on the result.'),
        ('How much interest will I get on ₹10 lakh in SCSS every quarter?', 'At the calculator’s starting rate of ' + rate(_s_rate_own) + ', ₹10 lakh pays ' + inr(_s_q) + ' every quarter, ' + inr(_s_year) + ' a year. At 7.5% it would be ' + inr(run(SCSS, amt=1e6, rate=7.5)['head']) + ' a quarter and at 9% ' + inr(run(SCSS, amt=1e6, rate=9)['head']) + '. The real rate changes.'),
        ('How is SCSS interest calculated?', 'The yearly interest is the deposit multiplied by the rate, and one quarter of it is paid each quarter: P × r ÷ 4. The interest is paid out, not added to the deposit, so it does not compound. The deposit is returned at the end of the term.'),
        ('How much monthly income can I get from ₹30 lakh in SCSS?', 'At the calculator’s starting rate of ' + rate(_s_rate_own) + ', ' + inr(_s_max) + ' pays ' + inr(_s30_q) + ' every quarter, which averages ' + inr(_s30_q / 3) + ' a month. The scheme pays quarterly, so you would set the money aside. The maximum deposit is set by the rules and can change.'),
        ('Is SCSS interest paid monthly or quarterly?', 'Quarterly. The calculator shows the amount for each quarter, plus the yearly and the total interest. If you want to spread it across months, divide by 3. For an income paid every month, look at the ' + lk('post-office-mis-calculator') + '.'),
        ('Who can open an SCSS account?', 'At the time of writing, people aged 60 and above can open one, and some retirees from 55 can, with conditions. Check the current age rules and the conditions for retirees with the post office or bank where you plan to open the account.'),
        ('What is the maximum deposit in SCSS?', 'The maximum is ' + inr(_s_max) + ' at the time of writing, which is the top of this calculator’s deposit range. The limit and any rules for several accounts are set by the government. Check the current rules before you plan.'),
        ('What is the SCSS tenure, and can I extend it?', 'The tenure is 5 years and, at the time of writing, the account can be extended once by 3 years. At the calculator’s starting rate, ' + inr(_sP) + ' earns ' + inr(_s_tot5) + ' over 5 years and ' + inr(_s_tot8) + ' over 8 years.'),
        ('Is SCSS interest taxable?', 'At the time of writing, yes: it is added to your income and taxed at your slab rate, and tax can be deducted at source above a limit. The calculator shows interest before tax. Check the current rules and thresholds, or ask a tax adviser.'),
        ('SCSS or a bank FD: which pays more?', 'It depends on the rates on the day. At the calculator’s starting rate of ' + rate(_s_rate_own) + ', ' + inr(_mis_cap) + ' gives ' + inr(_s9) + ' a month on average; a bank FD with a payout at ' + rate(_fd_pay_rate) + ' gives ' + inr(_f9) + '. Both rates are only assumptions, so compare current ones.'),
        ('SCSS or Post Office MIS: which is better?', 'They differ in who can invest, how often they pay and the limit. SCSS is for seniors and pays quarterly; MIS pays monthly and is open to more people. Rates differ too, so compare them with the ' + lk('post-office-mis-calculator') + ' and current rates.'),
        ('Can I close my SCSS account before 5 years?', 'Closing early is allowed with conditions, and the amount paid can differ from what a full term gives. Check the current rules on the India Post site before you open the account, and keep enough money outside it for emergencies.'),
        ('Is the SCSS deposit returned at the end?', 'Yes. You receive the quarterly interest through the term and the deposit itself at the end. In the calculator, the result adds the two: ' + inr(_sP) + ' back plus ' + inr(_s_tot5) + ' of interest, ' + inr(_sP + _s_tot5) + ' in all over 5 years.'),
    ])


# ================================================================ Post Office MIS
_mb = run(MIS); _mv = _mb['v']; _mP = _mv['amt']; _mr = _mv['rate'] / 100
_m_month = _mb['head']; _m_year = _m_month * 12; _m_tot = _m_month * 60
assert abs(_m_month - _mP * _mr / 12) < 1e-6
_m_single = SPECS[MIS]['inputs'][0]['max']      # the single account limit, at the time of writing: the top of the calculator's range
_m_joint = 1500000                              # the joint account limit, at the time of writing (a fact to confirm; the calculator's range stops at the single limit)
_m_rate_own = _mv['rate']


def mis_month(slug, o): return inr(run(MIS, **o)['head'])
def mis_tot(slug, o): return run(MIS, **o)['x']['tot']


_m_deposits = (100000, 200000, 300000, 500000, 700000, 900000)
_m_rates = (6.5, 7, 7.5, 8, 8.5)

_m_lim_rows = []
for _lab, _p in (('Single account', _m_single), ('Joint account', _m_joint)):
    _mm = _p * _mr / 12
    _m_lim_rows.append([_lab, inr(_p), inr(_mm), inr(_mm * 12), inr(_mm * 60)])

_m_goal_rows = []
for _inc in (5000, 10000, 15000, 20000):
    _cells = []
    for _r in (7, _m_rate_own, 8):
        _need = math.ceil(_inc * 12 / (_r / 100) / 1000 - 1e-9) * 1000
        _cells.append(inr(_need) + ('' if _need <= _m_single else ' (above both limits)' if _need > _m_joint else ' (joint account only)'))
    _m_goal_rows.append([inr(_inc) + ' a month'] + _cells)

# spend the income, save the income in an RD, or let the deposit compound (a scheme such as NSC)
_rd_rate = SPECS['rd-calculator']['inputs'][1]['val']
_m_inc = _m_single * _mr / 12
_m_inc_tot = _m_inc * 60
_m_rd = val('rd-calculator', amt=_m_inc, rate=_rd_rate, yrs=5)
_m_comp = val('lumpsum-calculator', amt=_m_single, rate=_m_rate_own, yrs=5)
_m_use_rows = [
    ['Spend the monthly income', inr(_m_single), inr(_m_inc_tot), inr(_m_single + _m_inc_tot)],
    ['Put each month’s income into a recurring deposit at ' + rate(_rd_rate), inr(_m_single), inr(_m_rd), inr(_m_single + _m_rd)],
    ['For comparison: the same sum in a scheme that compounds yearly at ' + rate(_m_rate_own) + ', paid at maturity', inr(_m_single), inr(_m_comp - _m_single), inr(_m_comp)]]

PAGES[MIS] = dict(
    title='Post Office MIS Calculator: Monthly Income | Indiabulls',
    desc='Free Post Office MIS calculator: enter your deposit and an interest rate to see the monthly income, yearly income and 5-year total of a Monthly Income Scheme.',
    h1='Post Office MIS Calculator', tail='Monthly Income on Your Deposit',
    lead='Use this Post Office MIS calculator to see the monthly income a Monthly Income Scheme deposit pays. Enter your deposit and a rate; the income is paid every month for 5 years and the deposit comes back at the end.',
    family=['post-office-mis-calculator', 'scss-calculator', 'nsc-calculator', 'fd-calculator'],
    more=['fd-calculator', 'scss-calculator', 'rd-calculator', 'swp-calculator', 'inflation-calculator', 'income-tax-calculator'],
    cta='Start investing',
    note='Estimates only. The calculator starts at an assumed interest rate that you can change; scheme rates are set by the government every quarter, so check the current rate and rules on the India Post and Ministry of Finance sites. Tax, early closure and the exact payout dates are not included.',
    sections=[
        dict(id='what-is', nav='What is a Post Office MIS calculator', h2='What Is a Post Office MIS Calculator?', blocks=[
            ('p', 'The Post Office Monthly Income Scheme (MIS) is a government-run deposit scheme that pays you a fixed income every month. You put in a lump sum, collect the interest each month for 5 years and get the deposit back at the end. A Post Office MIS calculator shows what that monthly income comes to.'),
            ('p', 'The calculator starts at an assumed rate of ' + rate(_m_rate_own) + ', its own starting value and not the current rate. On a deposit of ' + inr(_mP) + ', that is <b>' + inr(_m_month) + '</b> every month, <b>' + inr(_m_year) + '</b> a year and <b>' + inr(_m_tot) + '</b> over 5 years. Your ' + inr(_mP) + ' is returned at the end.'),
            ('note', 'Check the current rate and rules on ' + SITES + '. The calculator multiplies the rate you give it; it cannot tell you what the scheme will pay.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Post Office MIS Calculator', blocks=[
            ('steps', [('Enter your deposit', 'The lump sum you plan to put in, up to ' + inr(_m_single) + ', the limit for a single account at the time of writing.'),
                       ('Set the interest rate', 'The calculator starts at ' + rate(_m_rate_own) + '. Replace it with the current rate, or test a few.'),
                       ('Read the monthly income', 'The income paid every month, with the yearly and 5-year totals.'),
                       ('Check what comes back', 'The deposit is returned at the end of the 5 years, so the last line adds it to the income you received.')])]),
        dict(id='formula', nav='Formula', h2='MIS Interest Formula: How the Monthly Income Is Worked Out', blocks=[
            ('p', 'MIS pays the interest out each month instead of adding it to the deposit, so it does not compound. One month’s income is a twelfth of the yearly interest:'),
            ('formula', 'Monthly income = P × r ÷ 12 &nbsp;&nbsp;|&nbsp;&nbsp; Five-year income = Monthly income × 60'),
            ('ul', ['<b>P</b> is your deposit.', '<b>r</b> is the yearly interest rate as a decimal, ' + rate(_m_rate_own) + ' being ' + f'{_mr:g}' + '.', '<b>60</b> is the number of months in the 5-year term.']),
            ('p', 'Worked out for ' + inr(_mP) + ': ' + inr(_mP) + ' × ' + f'{_mr:g}' + ' ÷ 12 = <b>' + inr(_m_month) + '</b> a month. Over 5 years that is ' + inr(_m_month) + ' × 60 = <b>' + inr(_m_tot) + '</b>. Add the deposit back at the end and you have received ' + inr(_mP + _m_tot) + ' in all.'),
            ('note', 'Because the income is paid out and not reinvested, the total grows in a straight line. If you want interest on interest, see the ' + lk('nsc-calculator') + ' or the ' + lk('fd-calculator') + '.')]),
        dict(id='returns-table', nav='Income tables', h2='Post Office MIS Income by Deposit and Rate', blocks=[
            ('p', 'The monthly income for different deposits at some rates to test:'),
            ('matrix', matrix(MIS, [(lakh(d), {'amt': d}) for d in _m_deposits], [(rate(r), {'rate': r}) for r in _m_rates], mis_month, 'Deposit', 'Post Office MIS monthly income for different deposits and rates')),
            ('h3', 'The total income over 5 years'),
            ('matrix', matrix(MIS, [(lakh(d), {'amt': d}) for d in _m_deposits], [(rate(r), {'rate': r}) for r in _m_rates], mis_tot, 'Deposit', 'Post Office MIS total income over 5 years for different deposits and rates')),
            ('note', 'The rates are assumptions to test, not predictions. On ' + inr(_m_single) + ', a half point changes the monthly income by ' + inr(run(MIS, amt=_m_single, rate=8)['head'] - run(MIS, amt=_m_single, rate=7.5)['head']) + '.')]),
        dict(id='limits', nav='Single and joint accounts', h2='Single Account vs Joint Account: The Income You Can Reach', blocks=[
            ('p', 'The scheme sets a limit for a single account and a larger one for a joint account. At the time of writing they are ' + inr(_m_single) + ' and ' + inr(_m_joint) + '. At ' + rate(_m_rate_own) + ' the income at each limit is:'),
            ('table', 'Post Office MIS income at the single account limit and at the joint account limit', ['Account', 'Deposit', 'Every month', 'A year', 'Over 5 years'], _m_lim_rows, False),
            ('p', 'The calculator’s deposit range stops at the single account limit. For a joint account use the same formula, P × r ÷ 12, as in the table. Check the current limits and the rules for joint accounts on ' + SITES + '.'),
            ('h3', 'The deposit a monthly income needs'),
            ('p', 'Working backwards: the deposit is the yearly income divided by the rate. The deposit for each monthly income, rounded up to the next ₹1,000:'),
            ('table', 'The deposit needed for a monthly income at different rates', ['Monthly income you want'] + ['At ' + rate(r) for r in (7, _m_rate_own, 8)], _m_goal_rows, False),
            ('note', 'At these rates a larger income can need more than the limits allow. If so, you may need other sources, such as the ' + lk('scss-calculator') + ' for those who are eligible, or a ' + lk('swp-calculator') + ' plan from investments.')]),
        dict(id='use', nav='Spending or saving the income', h2='Spend the Income, Save It or Let It Grow?', blocks=[
            ('p', 'MIS pays out every month, and what you do with the income changes your total. Over 5 years on ' + inr(_m_single) + ' at ' + rate(_m_rate_own) + ', three ways to look at it:'),
            ('table', 'The total over 5 years on 9 lakh rupees if the income is spent, saved in a recurring deposit or left to compound', ['What happens to the money', 'Deposit', 'Income, or what it grows to', 'Total at the end'], _m_use_rows, False),
            ('p', 'The third row is not an MIS option; it shows what a scheme that compounds yearly would give at the same rate. Do not read the rows as a ranking: the recurring deposit earns interest on each month’s income as it arrives, and its rate and compounding differ. The ' + lk('rd-calculator') + ' shows the second row for any monthly amount, and the ' + lk('nsc-calculator') + ' the third.'),
            ('note', 'The recurring deposit rate here is the RD calculator’s own starting rate, an assumption. Rates differ and change.')]),
        dict(id='rules', nav='MIS at a glance', h2='Post Office MIS Rules in Plain Terms', blocks=[
            ('table', 'Post Office Monthly Income Scheme at a glance, at the time of writing', ['', 'Rule'], [
                ['Term', '5 years'],
                ['Income', 'Interest paid every month'],
                ['Limit, single account', inr(_m_single)],
                ['Limit, joint account', inr(_m_joint)],
                ['Interest', 'Set by the government and revised every quarter'],
                ['Tax', 'The interest is taxable'],
                ['Closing early', 'Allowed with conditions. Check the current rules']], True),
            ('note', 'This is a summary. The limits, who can open an account, the tax treatment and the rules for closing early are set by the government and can change. Check the current rules on ' + SITES + '.')]),
        dict(id='compare', nav='MIS vs FD and SCSS', h2='Post Office MIS vs a Bank FD vs SCSS', blocks=[
            ('table', 'Post Office MIS compared with SCSS, a bank FD with a payout and NSC', ['', 'Post Office MIS', 'SCSS', 'Bank FD with payout', 'NSC'], [
                ['How often it pays', 'Every month', 'Every quarter', 'Monthly, quarterly or yearly', 'Once, at maturity'],
                ['Term', '5 years', '5 years, extendable once by 3', 'You choose', '5 years'],
                ['Who can invest', 'Individuals, check the rules', 'Seniors, with conditions', 'Most adults', 'Individuals, check the rules'],
                ['Who sets the rate', 'The government', 'The government', 'The bank', 'The government']], True),
            ('p', 'For seniors, see the ' + lk('scss-calculator') + ', which pays quarterly and, at its own starting rate, ' + inr(run(SCSS, amt=_m_single)['head']) + ' a quarter on ' + inr(_m_single) + ' against ' + inr(run(MIS, amt=_m_single)['head'] * 3) + ' a quarter from MIS at its own. The two rates are assumptions and differ. Compare an FD with the ' + lk('fd-calculator') + ' and the compounding option with the ' + lk('nsc-calculator') + '.'),
            ('note', 'Check the current rates on the day you decide: each scheme’s rate moves independently.')]),
        dict(id='who', nav='Who it suits', h2='Who Post Office MIS Suits and Who It Does Not', blocks=[
            ('h3', 'It may suit you if'),
            ('ul', ['You want a fixed income every month from a lump sum you will not need for 5 years, for example to meet a regular household cost.',
                    'You prefer a government-run scheme with a rate set by the government to a market-linked return.',
                    'You are comfortable with the limit: ' + inr(_m_single) + ' for a single account and ' + inr(_m_joint) + ' for a joint one, at the time of writing.']),
            ('h3', 'It may not suit you if'),
            ('ul', ['You want growth. The income is paid out, so nothing compounds, and a fixed rate can fall behind rising prices.',
                    'You may need the deposit before 5 years. Closing early is allowed with conditions, so check the rules.',
                    'You need an income larger than the limits allow at today’s rates. See the table above.',
                    'You are in a higher tax slab, where more of the income goes in tax.'])]),
        dict(id='tax', nav='Tax on Post Office MIS', h2='Tax on Post Office MIS in General Terms', blocks=[
            ('features', [('newspaper', 'The interest is taxable', 'At the time of writing, the interest is added to your income and taxed at your slab rate. The monthly figure in the calculator is before tax.'),
                          ('info', 'Check TDS', 'The tax rules on tax deducted at source can change. Check whether they apply to the interest on your deposit.'),
                          ('person', 'Your slab decides the real income', 'The higher your slab, the less of each month’s income stays with you. Work out your own figure with the ' + lk('income-tax-calculator') + '.'),
                          ('tune', 'Rules change', 'They are set by the Finance Act and can change every year. Check the current rules or ask a tax adviser.')])]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Five Mistakes to Avoid When You Use a Post Office MIS Calculator', blocks=[
            ('features', [('info', 'Treating the starting rate as the current one', 'The calculator starts at ' + rate(_m_rate_own) + ' as an assumption. Look up the current rate and enter it.'),
                          ('newspaper', 'Forgetting tax', 'The monthly figure is before tax. In a higher slab, the income left in your hands is noticeably smaller.'),
                          ('show_chart', 'Ignoring inflation', 'The income does not rise over the 5 years, while prices usually do. Check what it buys later with the ' + lk('inflation-calculator') + '.'),
                          ('lock', 'Locking in more than you can spare', 'Closing before 5 years is allowed only with conditions. Keep enough money outside the scheme for emergencies.'),
                          ('account_balance_wallet', 'Spending the income without a plan', 'Income that is all spent leaves only the deposit at the end. Decide up front what share goes to bills and what is saved.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Post Office MIS Calculator Leaves Out', blocks=[
            ('features', [('info', 'A changing rate', 'The calculator uses one rate for the whole term. Check the current rate, and check how the scheme treats a rate change after you open the account.'),
                          ('event', 'Payout dates', 'It treats the income as 60 equal monthly payments. Check when the first payment falls and how it reaches you.'),
                          ('lock', 'Early closure', 'Closing before 5 years is allowed with conditions, and the amount paid can differ. The calculator assumes you stay to the end.'),
                          ('newspaper', 'Tax', 'Tax on the interest is not included. Check the current rules.'),
                          ('monitoring', 'What you do with the income', 'Whatever you earn by saving the monthly income elsewhere is not shown; the table above gives one example.')])]),
    ],
    faqs=[
        ('What is the Post Office MIS interest rate?', 'The government sets it and revises it every quarter, so it changes. This calculator starts at an assumed ' + rate(_m_rate_own) + ' that you can change. Check the current rate on the India Post and Ministry of Finance sites before you rely on the result.'),
        ('How much monthly income will I get on ₹5 lakh in Post Office MIS?', 'At the calculator’s starting rate of ' + rate(_m_rate_own) + ', ₹5 lakh pays ' + inr(_m_month) + ' a month, ' + inr(_m_year) + ' a year and ' + inr(_m_tot) + ' over 5 years. At 7% it would be ' + inr(run(MIS, amt=5e5, rate=7)['head']) + ' a month. The real rate changes.'),
        ('How much monthly income will I get on ₹9 lakh in Post Office MIS?', 'At the calculator’s starting rate of ' + rate(_m_rate_own) + ', ' + inr(_m_single) + ' pays ' + inr(_m_inc) + ' a month and ' + inr(_m_inc_tot) + ' over 5 years. ₹9 lakh is the single account limit at the time of writing. Check the current rate and limit.'),
        ('How is the Post Office MIS monthly income calculated?', 'The yearly interest is the deposit multiplied by the rate, and a twelfth of it is paid each month: P × r ÷ 12. The interest is paid out, not added to the deposit, so it does not compound. The deposit is returned after 5 years.'),
        ('What is the maximum deposit in Post Office MIS?', 'At the time of writing, ' + inr(_m_single) + ' for a single account and ' + inr(_m_joint) + ' for a joint account. The calculator’s range stops at the single limit. Limits are set by the government and can change, so check the current rules.'),
        ('What is the monthly income on ₹15 lakh in a joint MIS account?', 'At the calculator’s starting rate of ' + rate(_m_rate_own) + ', ' + inr(_m_joint) + ' gives ' + inr(_m_joint * _mr / 12) + ' a month, from the formula P × r ÷ 12. That is the joint account limit at the time of writing. Check the current limit and rate.'),
        ('Is the Post Office MIS income paid every month?', 'Yes. The interest is paid monthly for the 5 years of the scheme, and the deposit comes back at the end. The calculator shows the monthly amount, the yearly amount and the 5-year total. Check how the payment reaches you when you open the account.'),
        ('Is the interest on Post Office MIS taxable?', 'At the time of writing, yes: it is added to your income and taxed at your slab rate. The calculator shows income before tax. Check the current rules, including any TDS, or ask a tax adviser.'),
        ('Post Office MIS or a bank FD: which is better?', 'It depends on the rates on the day and on how you want the income. At ' + rate(_m_rate_own) + ', ' + inr(_m_single) + ' gives ' + inr(_m_inc) + ' a month; an FD at ' + rate(_fd_pay_rate) + ' with a quarterly payout gives about ' + inr(_f9) + ' a month. Both are only assumptions, so compare current rates.'),
        ('Post Office MIS or SCSS: which is better?', 'They differ in who can invest, how often they pay and the limit. MIS pays monthly and is open to more people; SCSS is for seniors and pays quarterly. Rates differ, so compare them with the ' + lk('scss-calculator') + ' and current rates.'),
        ('Can I close Post Office MIS before 5 years?', 'Closing early is allowed with conditions, and the amount paid can differ from what a full term gives. Check the current rules on the India Post site before you open the account, and keep enough money outside it for emergencies.'),
        ('Does the Post Office MIS give interest on interest?', 'No. The income is paid out every month and not added to the deposit, so nothing compounds inside the scheme. If you save the income elsewhere, that is separate. On ' + inr(_m_single) + ', saving it in an RD at ' + rate(_rd_rate) + ' would add about ' + inr(_m_rd - _m_inc_tot) + ' over 5 years.'),
        ('What happens at the end of the 5 years?', 'The scheme matures and the deposit is returned to you. You will have received ' + inr(_m_tot) + ' of income on ' + inr(_mP) + ' at the calculator’s starting rate. You can decide then what to do with the money, and check the rules for any renewal.'),
    ])
