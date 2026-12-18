#!/usr/bin/env python3
"""The words of three return pages: the mutual fund returns calculator, the XIRR calculator and the ROI calculator.

Written for these pages (18 Dec 2026), in the same shape as the finished entries of calc_content.py. Every number in a table, a worked example or an answer is worked
out here by src/calc_engine.py (or by a formula in this file that is checked against the engine) from the same inputs the calculator uses, so a table and the
calculator cannot disagree. The amounts, periods and rates in the tables are inputs to test, not the result of any fund, share or scheme, and no page says what any
investment will return. Nothing here is tax advice: where tax, exit loads or rules come up, the page says to check the current rules.
"""
import datetime, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

PAGES = {}
M, X, R = 'mutual-fund-returns-calculator', 'xirr-calculator', 'roi-calculator'
sp = E.spct


def run(slug, **o): return E.run(SPECS[slug], o)
def tl(res): return dict(res['tool'])
def pc(v): return f'{v:g}%'
def perc(v): return sp(v * 100)


# ================================================================ mutual fund returns
def mf(**o): return run(M, **o)


_m = mf()                                                    # the calculator's first answer: ₹10,000 a month for 5 years, now worth ₹7,50,000
_mt = tl(_m)
_mA, _mN, _mV = _m['v']['amt'], 12 * int(_m['v']['yrs']), _m['v']['val']
_m_abs = (_mV - _mA * 12 * int(_m['v']['yrs'])) / (_mA * 12 * int(_m['v']['yrs'])) * 100
_mi = (1 + _m['head'] / 100) ** (1 / 12) - 1                 # the monthly rate the calculator solved for
assert abs(E._fvsip(_mA, _mi, _mN) - _mV) < 1e-3
_m_avg_t = (_mN + 1) / 2 / 12                                # the average time an instalment stays invested, in years
_lump_v = val(M, mode='lump', amt=100000, yrs=5, val=180000)
_lump_abs = (180000 - 100000) / 100000 * 100
assert abs(_lump_v - ((1.8) ** (1 / 5) - 1) * 100) < 1e-9
_lump_t = tl(mf(mode='lump', amt=100000, yrs=5, val=180000))
_sip_inv = _mA * _mN


def sipv(mult, yrs, amt=10000): return val(M, mode='sip', amt=amt, yrs=yrs, val=round(amt * 12 * yrs * mult))


_same_vals = (700000, 800000, 900000, 1000000, 1200000)
_same_rows = []
for _v in _same_vals:
    _s = mf(mode='sip', amt=10000, yrs=5, val=_v); _l = mf(mode='lump', amt=600000, yrs=5, val=_v)
    _same_rows.append([inr(_v), tl(_s)['Absolute return'], sp(_s['head']), sp(_l['head'])])
    assert _s['head'] > _l['head'] or _v <= 600000
_sip800, _lump800 = val(M, mode='sip', amt=10000, yrs=5, val=800000), val(M, mode='lump', amt=600000, yrs=5, val=800000)

_per_years = (2, 3, 5, 7, 10, 15)
_per_rows = [[f'{y} years', sp(val(M, mode='lump', amt=100000, yrs=y, val=150000)), sp(sipv(1.5, y))] for y in _per_years]
_mult = (1.1, 1.25, 1.5, 2)
_mult_head = ['Value as a share of what you put in'] + [f'{y} years' for y in (3, 5, 10)]
_mult_rows = [[f'{m * 100:g}%'] + [sp(sipv(m, y)) for y in (3, 5, 10)] for m in _mult]
_neg = mf(mode='sip', amt=10000, yrs=5, val=550000)
_neg_t = tl(_neg)
_lump_neg = mf(mode='lump', amt=100000, yrs=3, val=85000)
_sip_neg_loss = tl(_neg)['Gain or loss']
_sip3 = mf(mode='sip', amt=5000, yrs=3, val=200000)

PAGES[M] = dict(
    title='Mutual Fund Returns Calculator: SIP and Lumpsum | Indiabulls',
    desc='Free mutual fund returns calculator: enter what you invested and what it is worth now to find the absolute and annualised return on a SIP or a lumpsum.',
    h1='Mutual Fund Returns Calculator', tail='for a SIP or a Lumpsum',
    lead='Use this mutual fund returns calculator to find what your SIP or lumpsum has earned: enter what you put in, how long ago and what it is worth today, and see the gain and the yearly return.',
    family=['mutual-fund-returns-calculator', 'xirr-calculator', 'roi-calculator', 'cagr-calculator', 'sip-calculator'],
    more=['sip-calculator', 'lumpsum-calculator', 'step-up-sip-calculator', 'swp-calculator', 'goal-planning-calculator', 'inflation-calculator'],
    cta='Start investing',
    note='Past returns do not guarantee future returns. The result is worked out from the figures you enter. Tax, exit load and other charges that apply when you redeem are not included, and a SIP is treated as equal instalments at the start of each month. Mutual fund investments are subject to market risks. Read all scheme related documents carefully.',
    sections=[
        dict(id='what-is', nav='What is it', h2='What Is a Mutual Fund Returns Calculator?', blocks=[
            ('p', 'A mutual fund returns calculator works out how much a mutual fund investment has earned. You enter what you put in, for how long, and what it is worth today. It shows the gain or loss, the absolute return and the annualised return, which is the yearly rate that links the two values.'),
            ('p', 'It works the other way round from the ' + lk('sip-calculator') + ' and the ' + lk('lumpsum-calculator') + '. Those start from a return you assume and show a future value. This one starts from a value you already have and shows the return you actually got, so you can set it beside a fixed deposit, an index or another fund over the same period.'),
            ('p', f'A monthly SIP of ₹10,000 for 5 years puts in {inr(_sip_inv)}. If it is worth {inr(_mV)} today, the gain is {_mt["Gain or loss"]}, which is {_mt["Absolute return"]} in all, and the annualised return is <b>{sp(_m["head"])}</b>. The 25% looks much bigger than the yearly figure because the gain came over five years, and because most instalments were invested for far less than five years.'),
            ('note', 'The calculator reports what already happened to the money. It does not say what the fund will do next.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Mutual Fund Returns Calculator', blocks=[
            ('steps', [('Choose SIP or one-time', 'Pick Monthly SIP if you invested the same amount every month, or One-time if you invested a single amount.'),
                       ('Enter the amount', 'For a SIP, the monthly instalment. For a one-time investment, the whole amount you invested.'),
                       ('Set the time invested', 'The number of years since you started. The calculator takes whole years, from 1 to 40.'),
                       ('Enter the current value', 'What the holding is worth today, from your account statement or app.'),
                       ('Read the result', 'See the amount invested, the gain or loss, the absolute return and the annualised return, for a SIP as XIRR and for a one-time investment as CAGR.')])]),
        dict(id='formula', nav='Formula', h2='Mutual Fund Return Formula: Absolute Return, CAGR and XIRR', blocks=[
            ('p', 'Three numbers describe the same investment. The first needs only the two totals:'),
            ('formula', 'Absolute return = ( Current value − Amount invested ) ÷ Amount invested'),
            ('h3', 'One-time investment: CAGR'),
            ('p', 'Money invested once stays invested for the whole period, so the yearly rate is the compound annual growth rate:'),
            ('formula', 'CAGR = ( Current value ÷ Amount invested )<sup>1 ÷ years</sup> − 1'),
            ('p', f'Worked out: ₹1,00,000 that is worth ₹1,80,000 after 5 years has an absolute return of {_lump_t["Absolute return"]}. The CAGR is (1,80,000 ÷ 1,00,000)<sup>1/5</sup> − 1 = <b>{sp(_lump_v)}</b> a year.'),
            ('h3', 'Monthly SIP: XIRR'),
            ('p', 'A SIP is not one amount held for n years. The first instalment is invested for the whole period and the last for one month. So the calculator finds the monthly rate <b>i</b> at which the instalments, each invested at the start of its month, would grow to your current value:'),
            ('formula', 'Current value = P × [ (1 + i)<sup>n</sup> − 1 ] ÷ i × (1 + i)'),
            ('ul', ['<b>P</b> is the monthly instalment.', '<b>i</b> is the monthly rate, which the calculator solves for.', '<b>n</b> is the number of instalments (years × 12).']),
            ('p', f'There is no tidy way to isolate i, so the calculator narrows it down by repeated halving until the instalments grow to your value, then annualises it:'),
            ('formula', 'Annualised return = ( 1 + i )<sup>12</sup> − 1'),
            ('p', f'For ₹10,000 a month for 5 years that is now worth {inr(_mV)}, i = {_mi * 100:.4f}%. Check: ₹10,000 a month at that rate for {_mN} months grows to {inr(E._fvsip(_mA, _mi, _mN))}. The annualised return is (1 + i)<sup>12</sup> − 1 = <b>{sp(_m["head"])}</b>.'),
            ('p', 'This is the XIRR of a SIP whose instalments fall exactly one month apart. If your instalments were on uneven dates, use the ' + lk('xirr-calculator') + ' or a spreadsheet.')]),
        dict(id='sip-vs-lump', nav='SIP vs lumpsum', h2='SIP vs Lumpsum: Same Money, Same Value, Different Return', blocks=[
            ('p', f'Put ₹10,000 a month into a fund for 5 years and you invest {inr(_sip_inv)}. Put {inr(_sip_inv)} in all at once and you also invest {inr(_sip_inv)}. If both end at the same value, the gain and the absolute return are the same, but the yearly rate is not:'),
            ('table', 'Annualised return of a SIP and a lumpsum of the same total that end at the same value after 5 years', ['Value after 5 years', 'Absolute return', 'SIP (XIRR)', 'Lumpsum (CAGR)'], _same_rows, False),
            ('p', f'The SIP shows the higher yearly rate because its money was invested for less time. An instalment stays in the fund for about {_m_avg_t:.1f} years on average, against 5 years for the lumpsum, so the same gain has to come from money that worked for about half as long. At {inr(800000)} the SIP shows {sp(_sip800)} a year and the lumpsum {sp(_lump800)}.'),
            ('note', 'A higher yearly rate does not mean a better outcome. Both investors ended with the same rupees. The rate is a measure of how hard each rupee worked, not of how much you have.')]),
        dict(id='by-period', nav='Same gain, different years', h2='The Same 50% Gain Over Different Periods', blocks=[
            ('p', 'A gain means little without the time it took. A lumpsum of ₹1,00,000 that becomes ₹1,50,000, and a ₹10,000 monthly SIP that ends at 1.5 times the money put in, both show a 50% absolute return. Their yearly returns over different periods:'),
            ('table', 'Annualised return for a 50 percent gain over different periods, for a lumpsum and a monthly SIP', ['Years invested', 'Lumpsum (CAGR)', 'SIP (XIRR)'], _per_rows, False),
            ('note', 'The same 50% over twice the time is far less than half the yearly return of the shorter period. Always read a return with its period.')]),
        dict(id='returns-table', nav='SIP returns table', h2='Annualised Return of a SIP at Different Values', blocks=[
            ('p', 'For a monthly SIP of ₹10,000, the annualised return that each final value works out to, as a share of the money put in:'),
            ('table', 'Annualised return of a 10,000 rupee monthly SIP for different final values and periods', _mult_head, _mult_rows, False),
            ('p', 'Read across a row to see how the same ratio of value to money put in is a lower yearly rate as the years grow. Find your own ratio with the calculator above: divide your current value by the amount you put in.'),
            ('note', 'These ratios are inputs to test, not what any fund has delivered.')]),
        dict(id='reading', nav='Reading the result', h2='How to Read Your Mutual Fund Return', blocks=[
            ('features', [('bar_chart', 'Absolute return', 'The total gain as a share of the money put in. It ignores time, so use it for a quick check and never to compare investments of different lengths.'),
                          ('show_chart', 'Annualised return', 'The yearly rate that links your money to its value. It lets you compare a 3-year SIP with a 10-year lumpsum on one scale.'),
                          ('monitoring', 'A negative figure', f'A value below the money put in gives a negative return. A SIP of ₹10,000 a month for 5 years that is worth {inr(550000)} is a {_neg_t["Gain or loss"].replace("−", "loss of ")} and an annualised return of {sp(_neg["head"])}.'),
                          ('schedule', 'The period you pick', 'The result is for your own dates only. A different start or end date gives a different return from the same fund.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What This Calculator Leaves Out', blocks=[
            ('features', [('newspaper', 'Tax on the gain', 'Tax on mutual fund gains depends on the type of fund and how long you held it, and the rules change. The result is before tax. Check the current rules.'),
                          ('lock', 'Exit load', 'Some schemes charge an exit load if you redeem within a set period. It is taken when you sell, so check your scheme’s terms and subtract it if it applies.'),
                          ('account_balance_wallet', 'Expense ratio', 'A fund’s running costs are already taken out of its NAV, so a value taken from your statement already reflects them. A return you assume for a future plan does not, which is why a plan should use a net rate.'),
                          ('event', 'Uneven instalments', 'The SIP mode assumes equal instalments at the start of every month. A missed instalment, a top-up or a withdrawal changes the answer. Use the XIRR calculator for those.'),
                          ('info', 'Dividends and payouts', 'Payouts you received are not in the current value. Adding them to the value gives a rough figure, but they were paid on different dates, so it is not exact.'),
                          ('monitoring', 'Inflation', 'The return is in rupees, not in what the rupees buy. Compare it with inflation to see what it did to your purchasing power.')])]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes When You Work Out Mutual Fund Returns', blocks=[
            ('features', [('edit', 'Using CAGR for a SIP', f'Treating {inr(_sip_inv)} of SIP instalments as one amount held for 5 years understates the yearly rate. At {inr(800000)} it shows {sp(_lump800)} when the SIP return is {sp(_sip800)}.'),
                          ('info', 'Quoting the absolute return alone', 'A 50% gain after 2 years and after 15 years are very different results. Quote the yearly return and the period together.'),
                          ('calendar_month', 'Starting and ending on a good or bad day', 'A fund’s return over a short window depends heavily on the dates picked. Look at more than one period.'),
                          ('bar_chart', 'Comparing different periods', 'Two funds can only be compared over the same dates. A fund’s one-year return and another fund’s five-year return say little about each other.'),
                          ('check_circle', 'Reading the result as a forecast', 'A return that has happened does not promise the next one. Use it to understand the past, not to promise a future figure.')])]),
        dict(id='compare', nav='Other calculators', h2='Mutual Fund Returns vs CAGR, XIRR, ROI and SIP Calculators', blocks=[
            ('p', 'Several calculators measure a return. They differ in the cash flows they accept:'),
            ('table', 'Which return calculator to use for which investment', ['Calculator', 'Use it when', 'Money in'], [
                [lk(M), 'You know what you put in and what it is worth', 'A one-time amount, or equal monthly SIP instalments'],
                [lk('xirr-calculator'), 'You invested on different dates', 'Up to two dated investments'],
                [lk('roi-calculator'), 'You want the total gain and a quick yearly rate', 'One amount'],
                [lk('cagr-calculator'), 'You know a start value, an end value and the years', 'One amount, nothing added'],
                [lk('sip-calculator'), 'You want to project what a SIP could grow to', 'Equal monthly instalments at a rate you assume']], True)]),
    ],
    faqs=[
        ('How do I calculate mutual fund returns?', 'Take the current value less the amount invested and divide by the amount invested for the absolute return. For a yearly rate on a one-time investment, use CAGR = (current value ÷ amount invested)^(1 ÷ years) − 1. For a SIP, use XIRR, which this calculator works out.'),
        ('How do I calculate the return on a SIP?', f'Because instalments go in at different dates, a SIP’s return is an XIRR. The calculator finds the monthly rate at which your instalments grow to the current value and annualises it. {inr(_mA)} a month for 5 years now worth {inr(_mV)} gives {sp(_m["head"])} a year.'),
        ('What is the difference between absolute return and annualised return?', f'Absolute return is the total gain as a share of what you put in, with no sense of time. Annualised return is the yearly rate. A {E.pct(_m_abs)} gain on a 5-year SIP is {sp(_m["head"])} a year here, and the same gain in 2 years would be far higher.'),
        ('Why is the SIP return different from the fund’s return?', 'A fund’s return is for money invested on one day. A SIP adds money on many dates, so each instalment is invested for a different time, and the weight of the early and late months changes the result. Your SIP can be higher or lower than the fund’s own figure.'),
        ('How do I calculate the return on a lumpsum mutual fund investment?', f'Use CAGR: (current value ÷ amount invested)^(1 ÷ years) − 1. For ₹1,00,000 that is now ₹1,80,000 after 5 years, that is {sp(_lump_v)} a year. Choose One-time in the calculator, enter the amount, the years and the current value.'),
        ('Why does a SIP show a higher yearly return than a lumpsum for the same gain?', f'The instalments are invested for less time than a lumpsum, about {_m_avg_t:.1f} years on average over 5 years. The same rupee gain from money that worked for less time is a higher yearly rate: {sp(_sip800)} for the SIP against {sp(_lump800)} for the lumpsum in the table above.'),
        ('Can I use it if I raised my SIP or missed instalments?', 'Not exactly. The SIP mode assumes the same instalment at the start of every month. If you have a top-up or a gap, the closest tools are the XIRR calculator for two dated investments or a spreadsheet XIRR with every date and amount.'),
        ('What if my fund paid dividends or IDCW payouts?', 'The calculator does not take payouts, because they came on different dates. Adding the total payouts to the current value gives a rough figure. For an exact one, list every payout as a dated cash flow in a spreadsheet XIRR.'),
        ('Does the result include tax and exit load?', 'No. It uses the current value you enter, before tax and any exit load that applies when you redeem. Tax depends on the type of fund and the holding period, and the rules change, so check the current rules.'),
        ('What does a negative mutual fund return mean?', f'It means the current value is below what you put in. A one-time ₹1,00,000 that is worth ₹85,000 after 3 years has a return of {sp(_lump_neg["head"])} a year. A negative result is still a result: it tells you the loss rate, not what happens next.'),
        ('Is this suitable for ELSS, index funds and debt funds?', 'Yes. The arithmetic depends only on the amount invested, the time and the current value, so it works for any mutual fund, including equity, debt, hybrid, index and ELSS schemes. For ELSS, remember each instalment has its own lock-in.'),
        ('Where can I find the current value of my investment?', 'Look in your account statement, your investment app or the statement sent by the fund house or its registrar. Use the value as on the day you want to measure to, and the amount actually invested, which is shown as the cost or invested value.'),
        ('How long should I look at when I judge a fund’s returns?', 'There is no fixed answer. A very short window mostly reflects the market’s mood in those weeks. Many investors look at several periods and compare with a suitable index and with a fixed deposit rate, over the same dates, rather than one number.'),
    ])


# ================================================================ XIRR
def xr(**o): return run(X, **o)


_x = xr()                                                    # ₹1,00,000 on day 0, ₹50,000 after 180 days, worth ₹1,90,000 after 365 days
_xt = tl(_x)
_xr = _x['head'] / 100
_xa1, _xa2, _xd2, _xT, _xV = (_x['v'][k] for k in ('a1', 'a2', 'd2', 'days', 'val'))
_xinv = _xa1 + _xa2
_xlhs = _xa1 * (1 + _xr) ** (_xT / 365) + _xa2 * (1 + _xr) ** ((_xT - _xd2) / 365)
assert abs(_xlhs - _xV) < 1e-3
_xf1, _xf2 = (1 + _xr) ** (_xT / 365), (1 + _xr) ** ((_xT - _xd2) / 365)
_x_abs = (_xV - _xinv) / _xinv


def _cagr_days(V, inv, days): return ((V / inv) ** (365 / days) - 1) * 100


_x_d2_rows = [[E.days(d), E.days(_xT - d), sp(xr(d2=d)['head'])] for d in (1, 30, 90, 180, 270, 360)]
_x_val_rows = (140000, 160000, 190000, 220000, 260000)
_x_periods = (365, 730, 1095)
_x_matrix = matrix(X, [(inr(v), {'val': v}) for v in _x_val_rows], [(f'{t:,} days', {'days': t}) for t in _x_periods], lambda s, o: sp(val(s, **o)), 'Value at the end', 'XIRR for different final values and periods with 1,00,000 rupees on day 0 and 50,000 rupees after 180 days')
_x_short = []
for _t in (60, 90, 180, 365, 730):
    _x_short.append([f'{_t} days', sp(((153000 / _xinv) - 1) * 100), sp(val(X, d2=30, days=_t, val=153000))])
_x_cmp = []
for _t in (365, 730, 1095, 1460):
    _r = val(X, days=_t)
    _lo, _hi = _cagr_days(_xV, _xinv, _t), _cagr_days(_xV, _xinv, _t - _xd2)
    assert _lo < _r < _hi
    _x_cmp.append([f'{_t:,} days', sp(_r), sp(_lo), sp(_hi)])
_d0 = datetime.date(2025, 4, 1)
_dt = lambda n: (_d0 + datetime.timedelta(days=n)).strftime('%d %b %Y').lstrip('0')
_x_sheet = [[_dt(0), '−' + inr(_xa1), 'Your first investment'], [_dt(_xd2), '−' + inr(_xa2), 'Your second investment'], [_dt(_xT), '+' + inr(_xV), 'What it is worth, entered as money you could take out']]
_x_one = ((_xV / _xinv) ** (365 / _xT) - 1) * 100
_x_neg = xr(val=140000)
_x_d2_1, _x_d2_360 = val(X, d2=1), val(X, d2=360)
_x_90 = val(X, d2=30, days=90, val=153000)
_x_2yr = val(X, days=730)

PAGES[X] = dict(
    title='XIRR Calculator: Annualised Return Across Dates | Indiabulls',
    desc='Free XIRR calculator: enter two investments made on different dates and what they are worth now to find the annualised return, on a spreadsheet’s basis.',
    h1='XIRR Calculator', tail='for Investments on Different Dates',
    lead='Use this XIRR calculator to find the annualised return when you invested on different dates: enter two investments and what they are worth now, and see the yearly rate that fits both dates.',
    family=['xirr-calculator', 'mutual-fund-returns-calculator', 'roi-calculator', 'cagr-calculator', 'irr-calculator'],
    more=['sip-calculator', 'lumpsum-calculator', 'stock-average-calculator', 'future-value-calculator', 'swp-calculator', 'inflation-calculator'],
    cta='Start investing',
    note='This calculator handles up to two investments and one value at the end. Annualised on a 365-day year, the same basis as the spreadsheet XIRR function. The result is before tax, charges and any exit load. Past returns do not guarantee future returns.',
    sections=[
        dict(id='what-is', nav='What is XIRR', h2='What Is an XIRR Calculator?', blocks=[
            ('p', 'XIRR is the extended internal rate of return: the single yearly rate that explains what you put in, on which dates, and what you have now. It is built for the case a plain growth rate cannot handle, where money went in at different times and so was invested for different lengths of time.'),
            ('p', f'Take ₹1,00,000 invested on day 0 and a further ₹50,000 after {_xd2} days, worth {inr(_xV)} on day {_xT}. The total gain is {_xt["Gain or loss"]} on {inr(_xinv)}, an absolute return of {_xt["Absolute return"]}. But the second ₹50,000 was in for only {_xT - _xd2} days, so that part of the money earned its share of the gain in less time, and the XIRR is <b>{sp(_x["head"])}</b>, higher than the absolute return.'),
            ('p', 'This calculator handles up to two investments. For a regular monthly SIP, the ' + lk('mutual-fund-returns-calculator') + ' does the same sum for you, and for more dates you can use a spreadsheet, as explained below.'),
            ('note', 'XIRR describes what already happened. It is not a forecast of what the investment will do next.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the XIRR Calculator', blocks=[
            ('steps', [('Enter the first investment', 'The amount you put in on day 0, your first date.'),
                       ('Enter the second investment', 'The second amount, and the number of days after the first one that you made it.'),
                       ('Enter the value and the day', 'What the investments are worth now, and the number of days from the first date to the date of that value.'),
                       ('Read the result', 'See the total invested, the gain or loss, the absolute return and the annualised return, XIRR.')]),
            ('note', 'The second investment must come before the date of the value. If you enter a day at or after it, the calculator moves it to the day before, so the answer is always defined.')]),
        dict(id='formula', nav='Formula', h2='XIRR Formula: How the Rate Is Worked Out', blocks=[
            ('p', 'XIRR is the rate r that makes every cash flow, brought to the same date, add up to what you have. With two investments A<sub>1</sub> on day 0 and A<sub>2</sub> on day d, and a value V on day T, the calculator solves:'),
            ('formula', 'A<sub>1</sub> × ( 1 + r )<sup>T ÷ 365</sup> + A<sub>2</sub> × ( 1 + r )<sup>( T − d ) ÷ 365</sup> = V'),
            ('ul', ['<b>A<sub>1</sub></b> and <b>A<sub>2</sub></b> are the two amounts invested.', '<b>d</b> is the number of days between the first and the second.', '<b>T</b> is the number of days from the first date to the date of the value.', '<b>V</b> is the value at the end.']),
            ('p', 'Each amount grows at r for the time it was invested, measured in days ÷ 365. There is no neat way to isolate r when the exponents differ, so the calculator narrows it down by repeated halving until the two sides match. This is the same day count the spreadsheet XIRR function uses.'),
            ('p', f'Worked out for the first example: r = {sp(_x["head"])}. The first ₹1,00,000 grows for {_xT} ÷ 365 = {_xT / 365:.2f} years, a factor of {_xf1:.4f}, to {inr(_xa1 * _xf1)}. The second ₹50,000 grows for {_xT - _xd2} ÷ 365 = {(_xT - _xd2) / 365:.3f} years, a factor of {_xf2:.4f}, to {inr(_xa2 * _xf2)}. Together they make {inr(_xlhs)}, which is the value, so the rate fits.'),
            ('p', f'With a single investment XIRR is the same as CAGR on a day count. The {inr(_xinv)} here, if put in all on day 0, would show {sp(_x_one)}.')]),
        dict(id='second-date', nav='Date of the second investment', h2='How the Date of the Second Investment Changes XIRR', blocks=[
            ('p', f'Keep the amounts and the final value the same: {inr(_xa1)} on day 0, {inr(_xa2)} later, and {inr(_xV)} after {_xT} days. The only thing that changes below is when the second amount went in. The absolute return is {_xt["Absolute return"]} in every row.'),
            ('table', 'XIRR when the second investment of 50,000 rupees is made at different dates', ['Second investment after', 'Time it was invested', 'XIRR'], _x_d2_rows, False),
            ('p', f'The later the money goes in, the less time it has to earn the same gain, so the yearly rate rises. Putting the second amount in after 1 day gives {sp(_x_d2_1)}, and after 360 days {sp(_x_d2_360)}. That is why a pure gain figure cannot replace XIRR when timing differs.')]),
        dict(id='final-value', nav='Final value and period', h2='XIRR for Different Final Values and Periods', blocks=[
            ('p', 'With ₹1,00,000 invested on day 0 and ₹50,000 after 180 days, the XIRR for each value at the end, and the number of days from the first date to that value:'),
            ('matrix', _x_matrix),
            ('p', 'A value below ₹1,50,000 is a loss and gives a negative rate. Moving across a row, the same value reached after a longer time is a lower yearly rate.'),
            ('note', 'These values and periods are inputs to test, not what any investment has returned.')]),
        dict(id='vs-cagr', nav='XIRR vs CAGR', h2='XIRR vs CAGR on the Same Money', blocks=[
            ('p', f'CAGR needs one start date. With two investments you must pick one, and either choice gives the wrong answer. Counting all {inr(_xinv)} from day 0 understates the rate, because the second amount was not there yet. Counting it all from the second date overstates the rate, because the first amount was there longer. XIRR sits between them, for the value of {inr(_xV)} reached after different periods:'),
            ('table', 'XIRR compared with CAGR counted from the first date and from the second date, for 1,90,000 rupees reached after different periods', ['Period', 'XIRR', 'CAGR from day 0', 'CAGR from day 180'], _x_cmp, False),
            ('note', 'CAGR here is worked out with days ÷ 365 for the exponent. The ' + lk('cagr-calculator') + ' takes whole years, so use this table’s method for periods in days.')]),
        dict(id='short-periods', nav='Short periods', h2='Why XIRR Looks Extreme Over a Short Period', blocks=[
            ('p', f'XIRR is a yearly rate, so a small gain over a few weeks is scaled up to a year. Here ₹1,00,000 on day 0 and ₹50,000 after 30 days end at {inr(153000)}, a gain of {sp(((153000 / _xinv) - 1) * 100)} in every row, over different periods:'),
            ('table', 'XIRR for a 2 percent gain over different periods', ['Period', 'Absolute return', 'XIRR'], _x_short, False),
            ('p', f'A 2% gain in 90 days is {sp(_x_90)} a year, which says the money earned at that pace and for that long only. It does not mean the investment will keep earning it for a year. Treat XIRR on periods under a year with care.')]),
        dict(id='more-dates', nav='More than two investments', h2='What to Do With More Than Two Investments', blocks=[
            ('p', 'The calculator takes two investments, so for three or more you need a spreadsheet. List every cash flow with its date, money you put in as a negative number and what you have now, or any money you took out, as a positive number. Then use the XIRR function on the amounts and the dates. For the example above:'),
            ('table', 'How to lay out the example in a spreadsheet for XIRR', ['Date', 'Amount', 'What it is'], _x_sheet, True),
            ('p', f'The spreadsheet XIRR of these three rows works out to {sp(_x["head"])}, the same as this calculator. Add a row for each further investment or withdrawal, and the same function handles it. For a regular monthly SIP, the {lk("mutual-fund-returns-calculator")} does this for you, with the instalments one month apart.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes With XIRR', blocks=[
            ('features', [('edit', 'Mixing up the signs', 'In a spreadsheet, money you put in and money you get back must have opposite signs. With the same sign the function cannot find a rate and gives an error.'),
                          ('event', 'Counting the wrong dates', 'Use the dates the money actually left and arrived, not the date you decided. A week’s difference changes a short-period rate a lot.'),
                          ('schedule', 'Reading a short-period rate as a promise', f'A 2% gain in 90 days shows as {sp(_x_90)} a year. That is the pace, not a forecast.'),
                          ('bar_chart', 'Comparing XIRR over different periods', 'An XIRR over 6 months and one over 6 years are not like for like. Compare over the same dates.'),
                          ('info', 'Forgetting costs', 'The rate is before tax, brokerage and exit load. Count them, and use what you actually received, if you want the return you kept.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What This Calculator Leaves Out', blocks=[
            ('features', [('newspaper', 'Tax', 'The result is before tax on any gain. Tax depends on the asset and how long you held it, and the rules change. Check the current rules.'),
                          ('account_balance_wallet', 'Charges and exit loads', 'Brokerage, fund charges and exit loads are not in the result. If you know them, take them off the value at the end.'),
                          ('download', 'Money taken out', 'The calculator has no withdrawals. A part-redemption is a cash flow in a spreadsheet, and it changes the rate.'),
                          ('event', 'A third investment', 'Only two investments are allowed here. A spreadsheet takes as many as you have.'),
                          ('monitoring', 'Inflation', 'The rate is in rupees, not in what the rupees buy. Compare it with inflation to see the change in your purchasing power.')])]),
        dict(id='compare', nav='XIRR vs IRR and CAGR', h2='XIRR vs CAGR vs IRR', blocks=[
            ('cards3', [('show_chart', 'CAGR', 'One amount, a start and an end. The steady yearly rate between two values. See the ' + lk('cagr-calculator') + '.'),
                        ('event', 'XIRR', 'Cash flows on real dates, with any gap between them. The yearly rate across all of them. This page.'),
                        ('monitoring', 'IRR', 'Cash flows at equal intervals, such as one a year, treated as evenly spaced. See the ' + lk('irr-calculator') + '.')]),
            ('p', 'To find the return on a regular SIP use the ' + lk('mutual-fund-returns-calculator') + ', and for a quick total gain with a simple yearly rate use the ' + lk('roi-calculator') + '.')]),
    ],
    faqs=[
        ('What is XIRR?', 'XIRR is the extended internal rate of return: the yearly rate that connects the money you invested, on the dates you invested it, with what it is worth now. It is the right measure when money goes in at different times, as in a SIP or an investment you topped up.'),
        ('How is XIRR calculated?', 'XIRR is the rate r at which every amount, grown for the time it was invested in days ÷ 365, adds up to the final value. The equation has no closed solution, so software finds r by trial and refinement. This calculator uses repeated halving.'),
        ('How do I calculate XIRR in Excel or Google Sheets?', 'Put your dates in one column and the amounts in another, with money invested as negative and the value you hold, or any money taken out, as positive. Then use =XIRR(amounts, dates). Check that the first row is your earliest date.'),
        ('What is the difference between XIRR and CAGR?', 'CAGR links one start value to one end value over a period, so it suits a single investment with nothing added. XIRR accepts several dated cash flows, so it suits a SIP or a top-up. For one investment, both give the same rate.'),
        ('What is the difference between XIRR and IRR?', 'IRR assumes the cash flows come at equal intervals, such as once a year. XIRR uses the actual dates, so it is correct when the gaps are uneven. For flows that really are evenly spaced, the IRR calculator is the simpler tool.'),
        ('Why is my XIRR so high over a short period?', f'XIRR is a yearly rate, so a small gain over a few weeks is scaled to a year. A 2% gain in 90 days shows as {sp(_x_90)} a year. It reflects the pace over those days, not what the investment will keep earning.'),
        ('Can XIRR be negative?', f'Yes. If the value at the end is below what you put in, the rate is negative. With ₹1,00,000 and ₹50,000 after {_xd2} days worth {inr(140000)} after {_xT} days, XIRR is {sp(_x_neg["head"])}. The more time passes with the same loss, the smaller the yearly fall.'),
        ('How many investments can this calculator handle?', 'Up to two investments and one value at the end. For three or more, or for withdrawals along the way, use a spreadsheet XIRR with a row for every dated cash flow. For equal monthly SIP instalments, use the mutual fund returns calculator.'),
        ('How do I calculate the XIRR of a SIP?', 'List every instalment with its date as a negative amount and the current value with today’s date as a positive amount, then use the spreadsheet XIRR function. For equal instalments at the start of each month, the mutual fund returns calculator does it from three numbers.'),
        ('Does the date of the second investment change XIRR much?', f'Yes. With the same amounts and the same final value, putting the second ₹50,000 in after 1 day gives {sp(_x_d2_1)}, and after 360 days gives {sp(_x_d2_360)}. A later investment has less time to earn the same gain, so the yearly rate is higher.'),
        ('Why does XIRR use a 365-day year?', 'Spreadsheet XIRR counts the actual days between dates and divides by 365, so the answer is a rate for a 365-day year. This calculator follows the same convention, so its answer matches what a spreadsheet gives for the same amounts and dates.'),
        ('Is XIRR after tax and charges?', 'No. It uses the amounts you give it, so it is before tax, brokerage, exit load and fund costs. To see what you kept, take those off the value at the end first, and check the current tax rules for your holding.'),
        ('Why does my spreadsheet show an error for XIRR?', 'Common causes are amounts that all have the same sign, a date typed as text, a first value that is zero, or a range of amounts and dates that do not match in length. Fix these and try again.'),
    ])


# ================================================================ ROI
def ro(**o): return run(R, **o)


_r = ro()                                                    # ₹1,00,000 that became ₹1,50,000 in 3 years
_rt = tl(_r)
_rI, _rF, _rN = _r['v']['amt'], _r['v']['fin'], int(_r['v']['yrs'])
_r_roi = (_rF - _rI) / _rI * 100
assert abs(_r['head'] - _r_roi) < 1e-9
_r_cagr = ((_rF / _rI) ** (1 / _rN) - 1) * 100
assert sp(_r_cagr) == _rt['Annualised return (CAGR)']
_r_simple = _r_roi / _rN
_ry = (1, 2, 3, 5, 7, 10)
_r_year_rows = []
for _y in _ry:
    _q = ro(yrs=_y)
    _r_year_rows.append([f'{_y} year' + ('' if _y == 1 else 's'), sp(_q['head']), tl(_q)['Annualised return (CAGR)'], sp(_q['head'] / _y)])
_r_fin = (120000, 150000, 200000, 300000, 500000)
_r_fin_rows = [[inr(f), sp(ro(fin=f)['head'])] + [tl(ro(fin=f, yrs=y))['Annualised return (CAGR)'] for y in (3, 5, 10)] for f in _r_fin]
_r_opts = [('Option A', 2, 140000), ('Option B', 5, 160000), ('Option C', 1, 120000)]
_r_opt_rows = []
for _n, _y, _f in _r_opts:
    _q = ro(amt=100000, fin=_f, yrs=_y)
    _r_opt_rows.append([_n, f'{_y} year' + ('' if _y == 1 else 's'), inr(_f), sp(_q['head']), tl(_q)['Annualised return (CAGR)']])
_best_roi = max(_r_opts, key=lambda o: o[2])[0]
_best_cagr = max(_r_opts, key=lambda o: (o[2] / 100000) ** (1 / o[1]))[0]
assert _best_roi != _best_cagr
_r_loss_rows = []
for _f in (10, 20, 30, 40, 50, 60):
    _left = 100000 * (1 - _f / 100)
    _q = ro(amt=100000, fin=_left, yrs=3)
    assert abs(_q['head'] + _f) < 1e-9
    _back = ro(amt=_left, fin=100000, yrs=3)
    _need = 1 / (1 - _f / 100) - 1
    assert abs(_back['head'] / 100 - _need) < 1e-9
    _r_loss_rows.append([f'{_f}%', inr(_left), sp(_back['head']), tl(_back)['Annualised return (CAGR)']])
_need20 = ro(amt=80000, fin=100000)['head']
_need50 = ro(amt=50000, fin=100000)['head']
_r_cost_rows = []
for _c in (0.1, 0.5, 1, 2):
    _k = _c / 100
    _be = (1 / (1 - _k) ** 2 - 1) * 100
    _q = ro(amt=100000, fin=100000 * (1 - _k) * 1.5 * (1 - _k))
    _r_cost_rows.append([f'{_c:g}%', sp(_be), sp(_q['head'])])
_r_inf_rows = []
for _i in (4, 5, 6, 7):
    _real = ((1 + _r_cagr / 100) / (1 + _i / 100) - 1) * 100
    _r_inf_rows.append([f'{_i}%', sp(_r_cagr), sp(_real), sp((((1 + _r_cagr / 100) / (1 + _i / 100)) ** _rN - 1) * 100)])
_r_loss_q = ro(amt=100000, fin=80000, yrs=2)
_r_roi_20 = tl(_r_loss_q)['Annualised return (CAGR)']

PAGES[R] = dict(
    title='ROI Calculator: Return on Investment and CAGR | Indiabulls',
    desc='Free ROI calculator: enter the amount invested, the final value and the years to find your return on investment as a percentage and as a yearly rate.',
    h1='ROI Calculator', tail='Return on Investment and Yearly Rate',
    lead='Use this ROI calculator to find the return on an investment: enter what you put in, what it became and how long it took, and see the total gain and the yearly rate.',
    family=['roi-calculator', 'cagr-calculator', 'mutual-fund-returns-calculator', 'xirr-calculator', 'lumpsum-calculator'],
    more=['sip-calculator', 'lumpsum-calculator', 'inflation-calculator', 'compound-interest-calculator', 'stock-average-calculator', 'fd-calculator'],
    cta='Start investing',
    note='ROI is a total gain with no sense of time, and the yearly rate shown is a smoothed average. Add income you received to the final value, and take off costs and tax, to see the return you kept. Past returns do not guarantee future returns.',
    sections=[
        dict(id='what-is', nav='What is ROI', h2='What Is an ROI Calculator?', blocks=[
            ('p', 'An ROI calculator works out the return on investment: the profit or loss as a percentage of the money you put in. You enter the amount invested, what it is worth now or what you sold it for, and the number of years you held it.'),
            ('p', f'If ₹1,00,000 became ₹1,50,000 after {_rN} years, the profit is {_rt["Profit or loss"]} and the ROI is <b>{sp(_r["head"])}</b>. The calculator also gives the yearly rate that gets there, <b>{_rt["Annualised return (CAGR)"]}</b>, because 50% over three years is a very different thing from 50% in one.'),
            ('p', 'ROI suits any one-time investment, from a share or a mutual fund to a property or a business project, wherever you know the cost and the outcome. For money added on several dates, use the ' + lk('xirr-calculator') + ' or the ' + lk('mutual-fund-returns-calculator') + '.'),
            ('note', 'ROI looks back at what happened. It says nothing about what an investment will do next.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the ROI Calculator', blocks=[
            ('steps', [('Enter the amount invested', 'The total you put in, including any cost of buying.'),
                       ('Enter the final value', 'What it is worth now or the amount you got when you sold. Add any income you received along the way, such as dividends, interest or rent.'),
                       ('Set the holding period', 'The number of whole years between the two. The calculator takes 1 to 50 years.'),
                       ('Read the result', 'See the profit or loss, the ROI as a percentage, and the annualised return (CAGR) that links the start to the end.')])]),
        dict(id='formula', nav='Formula', h2='ROI Formula: How to Calculate Return on Investment', blocks=[
            ('formula', 'ROI = ( Final value − Amount invested ) ÷ Amount invested × 100'),
            ('p', f'Worked out: ( {inr(_rF)} − {inr(_rI)} ) ÷ {inr(_rI)} × 100 = <b>{sp(_r_roi)}</b>. A negative answer means a loss.'),
            ('p', 'ROI ignores time. To compare investments held for different periods, turn it into a yearly rate with the compound annual growth rate:'),
            ('formula', 'Annualised return = ( Final value ÷ Amount invested )<sup>1 ÷ years</sup> − 1'),
            ('p', f'Worked out: ({inr(_rF)} ÷ {inr(_rI)})<sup>1/{_rN}</sup> − 1 = <b>{sp(_r_cagr)}</b> a year. Dividing the ROI by the years gives {sp(_r_simple)}, which is too high because it ignores that each year’s gain also earns the next. That is why the yearly rate is the fair one to compare.')]),
        dict(id='roi-vs-yearly', nav='ROI vs yearly rate', h2='The Same ROI Over Different Periods', blocks=[
            ('p', f'₹1,00,000 that becomes ₹1,50,000 is a {sp(_r_roi)} ROI whether it takes one year or ten. The yearly rate is what differs:'),
            ('table', 'ROI, annualised return and a simple average for the same 50 percent gain over different periods', ['Time to get there', 'ROI', 'Annualised (CAGR)', 'ROI ÷ years'], _r_year_rows, False),
            ('p', 'Where the years are many, dividing ROI by the years overstates the yearly rate, because it leaves out compounding. The column on the right is shown to warn against that shortcut.'),
            ('h3', 'ROI and yearly rate for different final values'),
            ('p', 'What ₹1,00,000 becomes, the ROI it works out to, and the yearly rate over 3, 5 and 10 years:'),
            ('table', 'ROI and annualised return of 1,00,000 rupees for different final values and periods', ['Final value', 'ROI', '3 years', '5 years', '10 years'], _r_fin_rows, False),
            ('note', 'These values are inputs to test, not the result of any investment.')]),
        dict(id='misleads', nav='Why ROI alone misleads', h2='Why ROI Alone Can Mislead', blocks=[
            ('p', 'A higher ROI is not always the better investment, because it ignores how long the money was tied up. Three options, each starting with ₹1,00,000:'),
            ('table', 'ROI and annualised return of three options held for different periods', ['Option', 'Held for', 'Final value', 'ROI', 'Per year'], _r_opt_rows, False),
            ('p', f'{_best_roi} has the highest ROI, but it took the longest. {_best_cagr} has the highest yearly rate. Which is better depends on what else the money could have done during the extra years, which a single ROI cannot tell you. It is the yearly rate that lets you compare them on one scale.'),
            ('p', 'ROI also says nothing about risk. Two investments with the same ROI can have had very different falls on the way. And an ROI taken from a good or bad starting date can give a very different picture from a longer view.')]),
        dict(id='loss', nav='Loss and break-even', h2='Break-Even: What a Loss Needs to Recover', blocks=[
            ('p', f'A loss needs a bigger percentage gain to undo, because the gain is on a smaller amount. A fall of 20% needs a gain of {E.pct(_need20)}, and a fall of 50% needs {E.pct(_need50)}. Starting with ₹1,00,000, the gain needed to get back, and the yearly rate that does it in 3 years:'),
            ('table', 'The gain needed to recover from a loss, and the yearly rate to do it in 3 years', ['Fall in value', 'Value left', 'Gain needed', 'Per year for 3 years'], _r_loss_rows, False),
            ('h3', 'Costs raise the break-even point'),
            ('p', 'Costs on the way in and on the way out add to what you must earn before you are ahead. Suppose a percentage cost is taken both when you buy and when you sell. The rise in price needed to break even, and the ROI on a 50% rise, after costs:'),
            ('table', 'Rise in price needed to break even and the ROI on a 50 percent rise, for costs taken on both sides', ['Cost each way', 'Rise to break even', 'ROI on a 50% rise'], _r_cost_rows, False),
            ('note', 'The costs here are inputs to test, not the charges of any product. Use the real figures for your investment.')]),
        dict(id='inflation', nav='ROI and inflation', h2='ROI After Inflation', blocks=[
            ('p', f'Rupees lose purchasing power as prices rise, so a return is worth less than it looks. The real yearly return is (1 + yearly return) ÷ (1 + inflation) − 1. For the {_rt["Annualised return (CAGR)"]} a year in the first example, at different inflation rates you might test:'),
            ('table', 'Real yearly return and real ROI over the holding period at different inflation rates', ['Inflation', 'Yearly return', 'Real yearly return', f'Real ROI, {_rN} years'], _r_inf_rows, False),
            ('p', 'The ' + lk('inflation-calculator') + ' shows what a given rate of inflation does to a sum over the years.'),
            ('note', 'The inflation rates are inputs to test, not a forecast.')]),
        dict(id='uses', nav='Where it is used', h2='Where You Can Use an ROI Calculator', blocks=[
            ('features', [('candlestick_chart', 'Shares', 'Final value is the sale price times the shares plus dividends, and the amount invested includes the cost of buying.'),
                          ('pie_chart', 'Mutual funds', 'For a one-time investment, use the current value. For a monthly SIP, the mutual fund returns calculator gives a fairer yearly rate.'),
                          ('home', 'Property', 'Add the rent you received to the sale value, and add buying costs and upkeep to the amount invested.'),
                          ('apartment', 'A business project', 'Compare the profit the project produced with the money you put into it. Count only what it cost and earned.')])]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes When You Calculate ROI', blocks=[
            ('features', [('edit', 'Leaving out costs and income', 'Brokerage, stamp duty and upkeep belong in the amount invested. Dividends, interest and rent belong in the final value.'),
                          ('schedule', 'Ignoring the period', f'A {E.pct(_r_roi)} ROI in 1 year and in 10 years are very different returns. Quote the yearly rate with the ROI.'),
                          ('info', 'Averaging by dividing by years', f'ROI ÷ years gave {sp(_r_simple)} against the true {_rt["Annualised return (CAGR)"]}. Use the compound rate.'),
                          ('bar_chart', 'Comparing ROI across different periods', 'An ROI is only comparable to another measured over the same time and, ideally, on the same dates.'),
                          ('monitoring', 'Using it for a SIP', 'Money added over time is invested for different lengths of time. Use the mutual fund returns calculator or XIRR for that.')])]),
        dict(id='compare', nav='ROI vs other measures', h2='ROI vs CAGR, XIRR and IRR', blocks=[
            ('table', 'How ROI differs from the other return measures', ['Measure', 'What it tells you', 'Use it for'], [
                ['ROI', 'The total gain as a percentage of the amount invested, with no time', 'A quick total for one investment'],
                [lk('cagr-calculator'), 'The steady yearly rate between a start value and an end value', 'Comparing investments held for different periods'],
                [lk('xirr-calculator'), 'The yearly rate across investments made on different dates', 'A top-up, or an investment made in two parts'],
                [lk('mutual-fund-returns-calculator'), 'The yearly return on a SIP or a lumpsum, from the value today', 'Checking a mutual fund you hold'],
                [lk('irr-calculator'), 'The yearly rate across cash flows at equal intervals', 'A project or plan with regular cash back']], True)]),
    ],
    faqs=[
        ('What is ROI?', 'ROI, or return on investment, is the profit or loss from an investment as a percentage of the money you put in. A positive ROI means a gain and a negative ROI a loss. It tells you how much you made relative to cost, but not how long it took.'),
        ('What is the formula for ROI?', f'ROI = (final value − amount invested) ÷ amount invested × 100. For {inr(_rI)} that became {inr(_rF)}, it is ({inr(_rF)} − {inr(_rI)}) ÷ {inr(_rI)} × 100 = {sp(_r_roi)}. Use the rupees you actually put in and got back.'),
        ('How do I calculate ROI as a percentage?', f'Subtract the amount invested from the final value, divide by the amount invested and multiply by 100. For {inr(_rI)} growing to {inr(_rF)}, the gain is {_rt["Profit or loss"]}, and dividing by {inr(_rI)} gives {sp(_r_roi)}. The calculator above does it as you type.'),
        ('What is the difference between ROI and annualised return?', f'ROI is the total gain with no sense of time. Annualised return is the steady yearly rate behind it. A {sp(_r_roi)} ROI over {_rN} years is {_rt["Annualised return (CAGR)"]} a year, while the same ROI over 10 years is {tl(ro(yrs=10))["Annualised return (CAGR)"]} a year.'),
        ('Is a higher ROI always better?', f'No. ROI ignores the time taken and the risk. An option that returns 40% in 2 years has a yearly rate of {tl(ro(fin=140000, yrs=2))["Annualised return (CAGR)"]}, while one that returns 60% in 5 years has {tl(ro(fin=160000, yrs=5))["Annualised return (CAGR)"]}. The higher ROI is the lower yearly rate.'),
        ('What does a negative ROI mean?', f'It means the final value is below what you invested, so you made a loss. ₹1,00,000 that fell to ₹80,000 has an ROI of {sp(ro(fin=80000)["head"])}. To recover you would need a gain of {E.pct(_need20)} on the smaller amount, not the same percentage.'),
        ('How do I calculate the ROI on shares?', 'Add what you spent to buy, including brokerage and charges, as the amount invested. Use the sale proceeds plus any dividends received as the final value. If you bought in several lots, the stock average calculator gives your average buy price.'),
        ('How do I calculate the ROI on property?', 'Count the purchase price plus buying costs and upkeep as the amount invested, and the sale price plus rent received as the final value. It is an approximation, because the rent came in over time, so for exactness list each flow in a spreadsheet XIRR.'),
        ('Can I use ROI for a mutual fund SIP?', 'Not accurately. A SIP’s instalments go in at different dates, so each is invested for a different time and a single ROI hides that. Use the mutual fund returns calculator, which finds the yearly return for equal monthly instalments.'),
        ('How do I calculate ROI in Excel or Google Sheets?', 'Put the amount invested in one cell and the final value in another, then type =(B1-A1)/A1 in a third and format it as a percentage. For the yearly rate use =(B1/A1)^(1/years)-1, with the years in place of the word. Here A1 is the amount invested and B1 the final value.'),
        ('How much gain do I need to recover a 20% loss?', f'A gain of {E.pct(_need20)}, because the gain is applied to the smaller amount. ₹1,00,000 that falls to ₹80,000 needs ₹20,000 more, which is {E.pct(_need20)} of ₹80,000. A 50% fall needs a {E.pct(_need50)} gain.'),
        ('Does ROI include inflation, tax and costs?', 'Not unless you put them in. The calculator uses the two amounts you give it. Add buying costs to the amount invested, add income to the final value, and take off tax and selling costs. Inflation needs a separate step, as in the table above.'),
        ('What is a good ROI?', 'There is no single number, because it depends on the asset, the risk, the period and what else the money could have done. Compare the yearly rate with a relevant benchmark, a fixed deposit rate and inflation over the same period.'),
    ])
