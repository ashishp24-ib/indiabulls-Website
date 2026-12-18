#!/usr/bin/env python3
"""The words of three calculator pages: IRR, Future Value and FIRE (18 Dec 2026).

Same rules as src/calc_content.py. Every figure that comes from the calculator maths in a table, a worked example or an answer is worked out by src/calc_engine.py
(or by a formula in this file that is checked against it) from the same inputs the calculator uses, so a table and the calculator cannot disagree. No page says what any
investment, fund or scheme will return: the rates are the visitor's own assumptions. Tax and regulation are never stated as current fact; each page says to check the current rules.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

PAGES = {}


def run(slug, **o): return E.run(SPECS[slug], o)
def sp(v): return E.spct(v)
def nyr(n): return '1 year' if n == 1 else f'{n} years'
def inrL(v):
    """A short form for prose: ₹12.5 lakh or ₹1.31 crore."""
    v = E.rnd(v)
    if v >= 1e7: return '₹' + f'{v / 1e7:.2f}'.rstrip('0').rstrip('.') + ' crore'
    if v >= 1e5: return '₹' + f'{v / 1e5:.2f}'.rstrip('0').rstrip('.') + ' lakh'
    return inr(v)


def lakh(v):
    if v >= 1e7: return f'₹{v / 1e7:g} crore'
    return f'₹{v / 1e5:g} lakh'


def close(a, b, tol=1.0):
    """Check that a figure worked out here is the one the calculator gives."""
    assert abs(a - b) <= tol, (a, b)


# ================================================================ IRR
IR = 'irr-calculator'
_ib = run(IR); _iv = _ib['v']
_io, _ic, _in, _ie, _ih = _iv['out'], _iv['cf'], int(_iv['yrs']), _iv['exit'], _iv['hur']
_ir = _ib['head'] / 100


def ipv(r, cf, n, s):
    """The present value, at yearly rate r, of cf a year for n years (at each year end) plus s at the end."""
    return (cf * n if abs(r) < 1e-12 else cf * (1 - (1 + r) ** -n) / r) + s / (1 + r) ** n


def irr(**o): return run(IR, **o)['head']
def irx(**o): return run(IR, **o)['x']


close(ipv(_ir, _ic, _in, _ie), _io, 0.01)
_back = _ic * _in + _ie
_avg = (_back - _io) / _io / _in * 100                       # the simple average return a year
_npv = ipv(_ih / 100, _ic, _in, _ie) - _io
assert E.sinr(_npv) == _ib['x']['npv']
_pv_rows = [[f'Year {t}', inr(_ic), E.dec(1 / (1 + _ir) ** t, 4), inr(_ic / (1 + _ir) ** t)] for t in range(1, _in + 1)]
_pv_rows.append([f'Year {_in}, value at the end', inr(_ie), E.dec(1 / (1 + _ir) ** _in, 4), inr(_ie / (1 + _ir) ** _in)])
_pv_rows.append(['Total present value', inr(_back), '', inr(ipv(_ir, _ic, _in, _ie))])
_fv_of_cash = _ic * ((1 + _ir) ** _in - 1) / _ir + _ie       # the cash reinvested at the IRR, plus the exit value
close(_fv_of_cash, _io * (1 + _ir) ** _in, 1)

_exits = (0, 250000, 500000, 750000, 1000000)
_cfs = (150000, 200000, 250000, 300000, 350000)
_hurs = (0, 5, 8, 10, 12, 15, 18, 20)


def npv_rows():
    rows = []
    for h in _hurs:
        pvh = ipv(h / 100, _ic, _in, _ie); n_ = pvh - _io
        assert E.sinr(n_) == run(IR, hur=h)['x']['npv']
        rows.append([f'{h}%', inr(pvh), inr(_io), E.sinr(n_), 'Below the IRR' if n_ > 0 else 'Above the IRR'])
    return rows


_shapes = [('Everything at the end', dict(cf=0, exit=_back)),
           ('Small cash, large end value', dict(cf=100000, exit=_back - 100000 * _in)),
           ('Mixed (the calculator’s first answer)', dict(cf=_ic, exit=_ie)),
           ('Large cash, nothing at the end', dict(cf=_back / _in, exit=0))]


def shape_rows():
    rows = []
    for lab, o in _shapes:
        tb = o['cf'] * _in + o['exit']
        rows.append([lab, inr(o['cf']), inr(o['exit']), inr(tb), sp((tb - _io) / _io / _in * 100), sp(irr(**o))])
    return rows


_cagr_end = ((_back / _io) ** (1 / _in) - 1) * 100
close(_cagr_end, irr(cf=0, exit=_back), 1e-6)

_uses = [('A rented flat (net rent, then a sale)', dict(out=6000000, cf=240000, yrs=10, exit=9000000)),
         ('A machine that saves costs', dict(out=800000, cf=220000, yrs=5, exit=50000)),
         ('A fixed payout bought at its face value', dict(out=500000, cf=40000, yrs=8, exit=500000)),
         ('A venture that pays nothing until the sale', dict(out=1000000, cf=0, yrs=6, exit=2400000))]


def use_rows():
    rows = []
    for lab, o in _uses:
        r = run(IR, **o); v = r['v']
        rows.append([lab, inr(v['out']), inr(v['cf']), f'{int(v["yrs"])}', inr(v['exit']), sp(r['head']), r['x']['npv']])
    return rows


_pay_cf = (100000, 150000, 200000, 250000, 300000, 400000, 500000)


def pay_rows():
    rows = []
    for c in _pay_cf:
        r = run(IR, cf=c)
        rows.append([inr(c), r['x']['pay'], r['x']['back'], sp(r['head']), r['x']['npv']])
    return rows


_neg = run(IR, cf=100000, exit=0)

PAGES[IR] = dict(
    title='IRR Calculator: Internal Rate of Return Online | Indiabulls',
    desc='Free IRR calculator: enter what you put in, the cash you get each year and the value at the end to see the internal rate of return, NPV and payback period.',
    h1='IRR Calculator', tail='Internal Rate of Return',
    lead='Use this IRR calculator to find the internal rate of return on an investment that pays you cash every year and a value at the end. Enter what you put in, the yearly cash, the years and the exit value to get the IRR, the net present value and the payback period.',
    family=['irr-calculator', 'xirr-calculator', 'roi-calculator', 'cagr-calculator'],
    more=['xirr-calculator', 'roi-calculator', 'cagr-calculator', 'mutual-fund-returns-calculator', 'goal-planning-calculator', 'compound-interest-calculator'],
    cta='Start investing',
    note='Estimates only. The calculator takes one amount put in at the start, the same cash at the end of each year and one value at the end of the last year. Cash on other dates, more money put in later, tax, charges and inflation are not included. For cash on different dates use the XIRR calculator. Rates and values are your assumptions, not a promise.',
    sections=[
        dict(id='what-is', nav='What is IRR', h2='What Is an IRR Calculator?', blocks=[
            ('p', 'The internal rate of return (IRR) is the single yearly rate that makes the money you put in equal to all the money you get back, once each rupee back is discounted for the time you waited for it. An IRR calculator finds that rate for you. It is the figure to look at when an investment pays out in more than one go: rent every year and a sale at the end, savings from a machine and its scrap value, or a payout every year and the capital returned.'),
            ('p', 'On the first answer, you put in <b>' + inr(_io) + '</b>, get <b>' + inr(_ic) + '</b> at the end of each of ' + str(_in) + ' years and <b>' + inr(_ie) + '</b> at the end of the last year. In all you get back ' + inr(_back) + ', and the IRR is <b>' + sp(_ib['head']) + '</b> a year. At a discount rate of ' + E.pct(_ih) + ' the net present value is ' + _ib['x']['npv'] + ', and the cash you get each year pays back what you put in in ' + _ib['x']['pay'] + '.'),
            ('p', 'Change any number and the answer, the table of cash flows and the chart update at once.'),
            ('note', 'IRR describes the money you enter. It is not a forecast of what any property, business or fund will earn, and a high IRR on paper says nothing about how likely the cash is to arrive.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the IRR Calculator', blocks=[
            ('steps', [('Enter the money you put in', 'The amount you pay at the start, in one go: the price of a flat, a machine, a deal. The calculator accepts from ₹10,000 to ₹100 crore.'),
                       ('Enter the cash you get each year', 'The amount you receive at the end of every year, the same each time: net rent, savings, a payout. Use 0 if nothing comes in until the end.'),
                       ('Choose the number of years', 'How long you hold the investment, from 1 to 30 years.'),
                       ('Enter the value at the end', 'What you get at the end of the last year on top of the yearly cash: a sale price, scrap value or the capital returned. Use 0 if there is none.'),
                       ('Set a discount rate', 'The yearly return you need or could get elsewhere, also called the hurdle rate. It sets the net present value, not the IRR.'),
                       ('Read the result', 'The IRR, the total cash back, the net present value at your discount rate and the payback period.')]),
            ('p', 'If your cash arrives on different dates, use the ' + lk('xirr-calculator') + '. If there is only a start value and an end value, the ' + lk('cagr-calculator') + ' gives the same answer with fewer inputs.')]),
        dict(id='formula', nav='Formula', h2='IRR Formula With a Worked Example', blocks=[
            ('p', 'The IRR is the rate r that makes the net present value of all the cash flows equal to zero:'),
            ('formula', '0 = −Outlay + CF × [1 − (1 + r)<sup>−n</sup>] ÷ r + Exit ÷ (1 + r)<sup>n</sup>'),
            ('ul', ['<b>Outlay</b> is the money you put in at the start.', '<b>CF</b> is the cash you get at the end of each year.', '<b>n</b> is the number of years.', '<b>Exit</b> is the value you get at the end of year n.', '<b>r</b> is the IRR, written as a decimal, so 18% is 0.18.']),
            ('p', 'The equation cannot be rearranged to give r, so it is solved by trial: try a rate, see whether the discounted cash is more or less than the outlay, and narrow the range. This calculator does that 200 times, which settles the rate far beyond the two decimals it shows.'),
            ('p', 'Worked out for the first answer, the IRR is ' + sp(_ib['head']) + '. Check it: discount each rupee you get back at that rate and the total comes to exactly what you put in.'),
            ('table', 'Cash you get, discounted at the IRR of ' + sp(_ib['head']), ['When', 'Cash', 'Divide by (1 + r) to the power of the year', 'Present value'], _pv_rows, False),
            ('p', 'The present values add up to ' + inr(_io) + ', the amount put in, which is what makes ' + sp(_ib['head']) + ' the IRR. Rows are rounded to the rupee, so they can differ from the total by a rupee.'),
            ('h3', 'Another way to read it'),
            ('p', 'Suppose each yearly payout were put away at the IRR itself. The payouts would grow to ' + inr(_fv_of_cash - _ie) + ' by the end of year ' + str(_in) + ', and with the ' + inr(_ie) + ' at the end that is ' + inr(_fv_of_cash) + '. That is the same as growing the ' + inr(_io) + ' you put in at ' + sp(_ib['head']) + ' a year for ' + nyr(_in) + ': ' + inr(_io) + ' × (1 + ' + E.dec(_ir, 4) + ')<sup>' + str(_in) + '</sup> = ' + inr(_io * (1 + _ir) ** _in) + '. This also shows what IRR quietly assumes: that the cash you get along the way can be put to work at the IRR too.')]),
        dict(id='exit-cash', nav='Exit value and yearly cash', h2='IRR for Different Exit Values and Yearly Cash', blocks=[
            ('p', 'Two numbers move the IRR most: the cash each year and the value at the end. This table keeps the amount put in at ' + inr(_io) + ' and the period at ' + nyr(_in) + ', and varies the other two.'),
            ('matrix', matrix(IR, [(inr(e), {'exit': e}) for e in _exits], [(inr(c) + ' a year', {'cf': c}) for c in _cfs], lambda s, o: sp(val(s, **o)), 'Value at the end', 'IRR for different values at the end and different cash each year')),
            ('p', 'With no value at the end and ' + inr(150000) + ' a year, you get back ' + inr(150000 * _in) + ' on ' + inr(_io) + ' put in, so the IRR is ' + sp(irr(cf=150000, exit=0)) + ', negative. Add a value of ' + inr(_ie) + ' at the end and it becomes ' + sp(irr(cf=150000)) + '. Timing matters too: ' + inr(200000) + ' a year plus ' + inr(_ie) + ' at the end gives back ' + inr(200000 * _in + _ie) + ' and an IRR of ' + sp(irr(cf=200000)) + ', while ' + inr(300000) + ' a year with nothing at the end gives back the same ' + inr(300000 * _in) + ' with an IRR of ' + sp(irr(cf=300000, exit=0)) + '.'),
            ('note', 'A negative IRR means the cash you get back is less, in total, than what you put in. A rate of exactly 0% means you get your money back and nothing more.')]),
        dict(id='by-years', nav='IRR by years held', h2='How the Holding Period Changes the IRR', blocks=[
            ('p', 'More years bring more cash back. With ' + inr(_ie) + ' at the end and ' + inr(_io) + ' put in, this is what the IRR does as the years are added:'),
            ('matrix', matrix(IR, [(f'{y} years', {'yrs': y}) for y in (3, 5, 7, 10, 15)], [(inr(c) + ' a year', {'cf': c}) for c in _cfs], lambda s, o: sp(val(s, **o)), 'Years held', 'IRR for different holding periods and different cash each year')),
            ('p', 'Read down a column. With ' + inr(150000) + ' a year the IRR is ' + sp(irr(cf=150000, yrs=3)) + ' over 3 years, when the cash back (' + inr(150000 * 3 + _ie) + ') is less than the ' + inr(_io) + ' put in, and ' + sp(irr(cf=150000, yrs=15)) + ' over 15 years. With ' + inr(350000) + ' a year it is ' + sp(irr(cf=350000, yrs=3)) + ' over 3 years and ' + sp(irr(cf=350000, yrs=15)) + ' over 15. As the years grow, the end value counts for less and the IRR moves toward the yearly cash as a share of what you put in: ' + sp(150000 / _io * 100) + ' for ' + inr(150000) + ' a year and ' + sp(350000 / _io * 100) + ' for ' + inr(350000) + '.')]),
        dict(id='npv', nav='NPV and hurdle rate', h2='Net Present Value at Different Discount Rates', blocks=[
            ('p', 'The net present value (NPV) discounts every rupee you get back at a rate you choose and subtracts what you put in. A positive NPV means the cash back is worth more than the outlay at that rate; a negative one means less. The IRR is simply the discount rate at which the NPV is zero.'),
            ('table', 'Net present value for ' + inr(_io) + ' put in, ' + inr(_ic) + ' a year for ' + nyr(_in) + ' and ' + inr(_ie) + ' at the end', ['Discount rate', 'Present value of the cash back', 'Money you put in', 'Net present value', 'Rate compared with the IRR'], npv_rows(), False),
            ('p', 'The NPV falls as the discount rate rises, from ' + E.sinr(ipv(0, _ic, _in, _ie) - _io) + ' at 0%, where it is just the total cash back less the outlay, down to zero at ' + sp(_ib['head']) + ' and below zero beyond it. A common rule in business appraisal is to accept a project when its IRR is above the hurdle rate, which is the same as the NPV being positive at that rate. It is one input to a decision, not the decision.'),
            ('note', 'Choose the discount rate before you look at the answer: the return you need, or what a comparable alternative could earn. Nothing here says what rate suits you.')]),
        dict(id='vs-average', nav='IRR vs average return', h2='IRR vs the Simple Average Return', blocks=[
            ('p', 'It is tempting to work out the gain, divide by the years and call it the return. That figure, the simple average, ignores when the cash arrives. IRR does not. Here are four investments that put in ' + inr(_io) + ' and give back the same ' + inr(_back) + ' in total over ' + nyr(_in) + ', only at different times:'),
            ('table', 'The same total cash back, paid at different times', ['When the cash comes', 'Cash each year', 'Value at the end', 'Total cash back', 'Simple average return a year', 'IRR'], shape_rows(), False),
            ('p', 'All four have the same total gain and the same simple average of ' + sp(_avg) + ' a year. Their IRRs run from ' + sp(irr(cf=0, exit=_back)) + ' to ' + sp(irr(cf=_back / _in, exit=0)) + '. Money received early can be used again, so it is worth more than the same rupees at the end, and the IRR shows it. When all the money comes at the end, the IRR is the same as the compound annual growth rate: (' + inr(_back) + ' ÷ ' + inr(_io) + ')<sup>1 ÷ ' + str(_in) + '</sup> − 1 = ' + sp(_cagr_end) + '. The ' + lk('cagr-calculator') + ' and the ' + lk('roi-calculator') + ' show the other two measures.'),
            ('note', 'A higher IRR is not always the better deal. It says nothing about the size of the amount, the risk of the cash arriving or what you would do with the money back.')]),
        dict(id='uses', nav='Where it is used', h2='Where an IRR Calculator Is Used', blocks=[
            ('p', 'Any investment with money in once and cash back over time can be read this way. These four use figures we chose to show the arithmetic, not real offers or expected results:'),
            ('table', 'The IRR of four kinds of investment, with assumed cash flows', ['Investment', 'Money you put in', 'Cash a year', 'Years', 'Value at the end', 'IRR', 'NPV at ' + E.pct(_ih)], use_rows(), False),
            ('p', 'The third row has a useful check. Something bought at its face value, paying 8% of that value every year and returning the face value at the end, has an IRR equal to that 8%. If the calculator gives you that, it is working as it should. For a rented flat, a yield on today’s price is not the same as an IRR: the IRR also counts the sale price at the end and the year each rupee arrives.'),
            ('note', 'These figures are assumed to show the method. Real rent, costs, resale values and savings vary, and none of the rows is a view on any asset.')]),
        dict(id='payback', nav='Payback period', h2='Payback Period and IRR Side by Side', blocks=[
            ('p', 'The payback period is how long the yearly cash takes to return what you put in: the amount put in divided by the cash each year. It is easy to read, but it ignores the value at the end and when each rupee arrives. This table varies the yearly cash with ' + inr(_io) + ' put in, ' + nyr(_in) + ' and ' + inr(_ie) + ' at the end.'),
            ('table', 'Payback period, total cash back, IRR and NPV for different yearly cash', ['Cash each year', 'Payback period', 'Total cash back', 'IRR', 'NPV at ' + E.pct(_ih)], pay_rows(), False),
            ('p', 'At ' + inr(100000) + ' a year the yearly cash alone never pays back the outlay within ' + nyr(_in) + ', yet the total cash back, with the end value, is ' + irx(cf=100000)['back'] + ' and the IRR is ' + sp(irr(cf=100000)) + ': you get your money back and no more. That gap between payback and IRR is why the two are read together.')]),
        dict(id='compare', nav='IRR, XIRR, CAGR, ROI', h2='IRR vs XIRR, CAGR and ROI', blocks=[
            ('p', 'These four measures answer related questions. Which one to use depends on how the money moves.'),
            ('cards3', [('show_chart', 'IRR', 'A yearly rate for money in once, then cash at the end of each year and a value at the end. Used for projects, property and deals with a steady payout.'),
                        ('event', 'XIRR', 'The same idea with exact dates. It suits a SIP, several purchases or any cash that does not arrive at neat yearly gaps.'),
                        ('bar_chart', 'CAGR and ROI', 'CAGR links only a start and an end value into a yearly rate. ROI is the total gain as a share of what you put in, with no time in it.')]),
            ('table', 'Which measure for which money flow', ['Measure', 'Cash flows it takes', 'When the cash arrives', 'Calculator'], [
                ['IRR', 'Money in once, then equal cash each year and a value at the end', 'At each year end', lk('irr-calculator')],
                ['XIRR', 'Any number of amounts in and out', 'On any dates', lk('xirr-calculator')],
                ['CAGR', 'A start value and an end value', 'Only the two ends count', lk('cagr-calculator')],
                ['ROI', 'Money in and money out in total', 'Ignored', lk('roi-calculator')]], True),
            ('p', 'To see the yearly return on a mutual fund SIP or a lumpsum from what you put in and what it is worth, use the ' + lk('mutual-fund-returns-calculator') + '.')]),
        dict(id='mistakes', nav='Points to know', h2='Points to Know When You Read an IRR', blocks=[
            ('features', [('schedule', 'It assumes cash comes at year ends', 'Each yearly cash flow is taken at the end of its year. Cash that arrives monthly or on odd dates needs XIRR.'),
                          ('show_chart', 'It assumes the money back is reused at the IRR', 'A high IRR quietly assumes you can earn that rate on every payout. If you cannot, the real return on the whole sum is lower.'),
                          ('bar_chart', 'It ignores size', 'A small deal with a high IRR can add fewer rupees than a large one with a lower IRR. Look at the NPV and the total cash as well.'),
                          ('tune', 'It depends on your inputs', 'The cash and the end value are estimates. Try a lower cash figure and a lower end value to see how far the IRR falls.'),
                          ('info', 'Several outflows can give more than one IRR', 'This calculator has a single outlay at the start, so it has one answer. A project with money going out at several dates can have none or several.'),
                          ('check_circle', 'Compare with something', 'An IRR means little alone. Compare it with the hurdle rate, with what a comparable alternative could earn, and with inflation.')])]),
        dict(id='left-out', nav='What it leaves out', h2='What This Calculator Does Not Include', blocks=[
            ('p', 'The calculator is a clean model of one pattern of cash. It leaves out:'),
            ('ul', ['<b>Cash on other dates.</b> Every yearly amount is taken at a year end, and there is no cash inside a year. Use XIRR for dated cash.',
                    '<b>Uneven yearly cash.</b> The yearly cash is the same every year. If it grows or falls, the real IRR differs.',
                    '<b>More money put in later.</b> There is one outlay, at the start. Premiums, top-ups or repairs paid in later years are not modelled.',
                    '<b>Tax and charges.</b> Tax on the cash or the sale, brokerage, stamp duty and fees reduce what you keep. Check the current rules.',
                    '<b>Inflation.</b> The IRR is in rupees of each year, not in today’s buying power.',
                    '<b>Risk.</b> The cash is assumed to arrive. How likely that is does not enter the arithmetic.']),
            ('p', 'Use it to see how the pieces fit together and to compare two sets of figures on the same footing, not as a forecast.')]),
        dict(id='more', nav='Related calculators', h2='Nearby Calculators', blocks=[
            ('p', 'Other calculators for measuring a return or planning one:'),
            ('ul', [lk('xirr-calculator') + ': the yearly return when the money moves on different dates.',
                    lk('cagr-calculator') + ': the steady yearly rate between a start value and an end value.',
                    lk('roi-calculator') + ': the total gain on what you put in, and its yearly rate.',
                    lk('mutual-fund-returns-calculator') + ': the yearly return on a SIP or lumpsum from what it is worth now.',
                    lk('goal-planning-calculator') + ': the investment a goal needs, with inflation.'])]),
    ],
    faqs=[
        ('What is IRR?', 'The internal rate of return is the yearly rate at which the money you put in equals all the money you get back, with each rupee back discounted for the time you waited. It is the discount rate that makes the net present value zero.'),
        ('How is IRR calculated?', 'It is found by trial. Try a rate, discount every cash flow at it, and see whether the total is above or below what you put in; then adjust. Spreadsheets and this calculator repeat this until the net present value is zero. There is no neat formula for r.'),
        ('What is a good IRR?', 'There is no single good figure. An IRR is good or poor only against something: the return you need (the hurdle rate), what a comparable alternative could earn, inflation, and the risk of the cash arriving. Here the first answer is ' + sp(_ib['head']) + ' on figures we assumed.'),
        ('What is the difference between IRR and NPV?', 'The NPV is a rupee amount: the cash back, discounted at a rate you choose, less what you put in. The IRR is a rate: the discount rate at which the NPV is zero. At ' + E.pct(_ih) + ' the first answer’s NPV is ' + _ib['x']['npv'] + '.'),
        ('What is the hurdle rate?', 'The minimum yearly return you want before you will go ahead, often what a comparable alternative could earn plus something for the risk. You enter it as the discount rate. An IRR above it, or an NPV above zero at it, is the usual test a project has to pass.'),
        ('What is the difference between IRR and XIRR?', 'IRR assumes the cash comes at equal yearly gaps. XIRR uses the actual dates, so it suits a SIP, several purchases or cash that arrives on odd days. If your dates are not yearly, use the ' + lk('xirr-calculator') + '.'),
        ('What is the difference between IRR and CAGR?', 'CAGR needs only a start value and an end value. IRR also counts cash along the way. When all the money comes at the end the two are the same: ' + inr(_io) + ' growing to ' + inr(_back) + ' in ' + nyr(_in) + ' gives ' + sp(_cagr_end) + ' by either measure.'),
        ('Why is IRR different from the simple average return?', 'The simple average divides the total gain by the years and ignores timing. IRR counts when each rupee arrives, so money received early lifts it. For ' + inr(_back) + ' back on ' + inr(_io) + ', the average is ' + sp(_avg) + ' a year, but the IRR runs from ' + sp(irr(cf=0, exit=_back)) + ' to ' + sp(irr(cf=_back / _in, exit=0)) + ' by timing.'),
        ('Can IRR be negative?', 'Yes. If the cash you get back is less than you put in, the IRR is below zero. With ' + inr(_io) + ' put in, ' + inr(100000) + ' a year for ' + nyr(_in) + ' and nothing at the end, you get back ' + inr(100000 * _in) + ' and the IRR is ' + sp(_neg['head']) + '.'),
        ('What is the payback period?', 'The time the yearly cash takes to return what you put in: the outlay divided by the cash each year. On the first answer it is ' + _ib['x']['pay'] + '. It ignores the value at the end and the timing of each rupee, so read it alongside the IRR.'),
        ('How do I calculate IRR in Excel?', 'List the cash flows in a column with the money you put in as a negative number first, then each year’s cash, adding the exit value to the last year. Apply the IRR function to that range. For dated cash flows, use XIRR with the dates in a second column.'),
        ('Can I use IRR for a SIP or an insurance policy?', 'Not with this calculator. A SIP puts money in on many dates, which suits XIRR. A policy with premiums every year has money going out each year, but this calculator takes one outlay at the start. Use the ' + lk('xirr-calculator') + ' or a policy illustration.'),
        ('What does IRR assume about reinvestment?', 'It implicitly assumes each payout can be put to work at the IRR itself. If you cannot earn that rate on the cash you receive, your return on the whole sum is lower. That is one reason to read IRR with the NPV and the total cash back.'),
    ])


# ================================================================ Future value
FV = 'future-value-calculator'
SP = 'sip-calculator'
_fb = run(FV, comp='12'); _fvv = _fb['v']
_fp, _fa, _fr, _fn = _fvv['pv'], _fvv['add'], _fvv['rate'], int(_fvv['yrs'])


def fvv(**o): return run(FV, **dict(dict(comp='12'), **o))['head']
def fvx(**o): return run(FV, **dict(dict(comp='12'), **o))['x']


def fvf(P, M, r, n, m):
    """The future value by the formula on the page: the start amount compounded m times a year, the monthly additions at the end of each month."""
    g = (1 + r / m) ** (m * n); im = (1 + r / m) ** (m / 12) - 1
    return P * g + (M * 12 * n if abs(im) < 1e-12 else M * ((1 + im) ** (12 * n) - 1) / im)


close(fvf(_fp, _fa, _fr / 100, _fn, 12), _fb['head'], 0.01)
_g = (1 + _fr / 1200) ** (12 * _fn)
_im = (1 + _fr / 1200) ** 1 - 1
_ann = _fa * ((1 + _im) ** (12 * _fn) - 1) / _im
_put = _fp + _fa * 12 * _fn
_gain = _fb['head'] - _put
_yrs_tab = list(range(1, 11))
_rates = (6, 8, 10, 12)
_perods = (5, 10, 20, 30)
_adds = (1000, 2500, 5000, 10000, 25000)


def year_rows():
    rows = []
    for y in _yrs_tab:
        o = dict(yrs=y); v = fvv(**o); put = _fp + _fa * 12 * y
        rows.append([f'{y}', inr(put), inr(v - put), inr(v)])
    return rows


def comp_rows():
    rows = []
    for lab, m in (('Yearly', 1), ('Quarterly', 4), ('Monthly', 12)):
        eff = ((1 + .08 / m) ** m - 1) * 100
        rows.append([lab, E.pct(eff), inr(val(FV, comp=str(m), pv=100000, add=0, rate=8, yrs=10)), inr(val(FV, comp=str(m), pv=100000, add=0, rate=8, yrs=30)), inr(val(FV, comp=str(m), pv=0, add=5000, rate=8, yrs=10))])
    return rows


_r72 = (3, 4, 6, 8, 9, 12, 18)


def r72_rows():
    rows = []
    for r in _r72:
        y = 72 // r; assert 72 % r == 0
        exact = math.log(2) / math.log(1 + r / 100)
        rows.append([f'{r}%', E.dec(72 / r, 0) + ' years', E.dec(exact, 2) + ' years', inr(val(FV, comp='1', pv=100000, add=0, rate=r, yrs=y))])
    return rows


_horizon = 30
_delay = (0, 5, 10)


def delay_rows():
    base = fvv(pv=0, add=5000, rate=8, yrs=_horizon)
    rows = []
    for w in _delay:
        n = _horizon - w; v = fvv(pv=0, add=5000, rate=8, yrs=n)
        rows.append(['Start now' if w == 0 else f'Start after {w} years', nyr(n), inr(5000 * 12 * n), inr(v), '' if w == 0 else f'{(1 - v / base) * 100:.0f}% lower'])
    return rows


def real_matrix():
    return matrix(FV, [(f'After {y} years', {'yrs': y}) for y in (10, 20, 30)], [(f'{i}% inflation', {'infl': i}) for i in (4, 6, 8)],
                  lambda s, o: inr(val(s, **dict(dict(comp='12', pv=0, add=5000, rate=8), **{k: v for k, v in o.items() if k != 'infl'})) / (1 + o['infl'] / 100) ** o['yrs']),
                  'Period', 'What ₹5,000 a month at 8 percent is worth in today’s rupees')


def first_crore(add, rate, target=10000000):
    """The first whole year in which a monthly addition (no start amount, monthly compounding) reaches the target, or None within the calculator's 50 years."""
    for y in range(1, 51):
        if fvv(pv=0, add=add, rate=rate, yrs=y) >= target: return y
    return None


_sipv = val(SP, amt=5000, rate=8, yrs=10)
_fv5 = fvv(pv=0, add=5000, rate=8, yrs=10)
_lump10 = fvv(pv=100000, add=0, rate=8, yrs=10, comp='1')
_pv_for_10L = 1000000 / 1.08 ** 10
close(val(FV, comp='1', pv=_pv_for_10L, add=0, rate=8, yrs=10), 1000000, 1.0)
_fv10k = (fvv(pv=0, add=10000, rate=8, yrs=20), fvv(pv=0, add=10000, rate=12, yrs=20))
_cr10 = (first_crore(10000, 10), first_crore(25000, 10), first_crore(10000, 12))

PAGES[FV] = dict(
    title='Future Value Calculator: Grow Money Over Time | Indiabulls',
    desc='Free future value calculator: enter a starting amount, a monthly addition, the rate and years to see what your money could grow to, with monthly compounding.',
    h1='Future Value Calculator', tail='Start Amount and Monthly Additions',
    lead='Use this future value calculator to see what a starting amount and a monthly addition could grow to at a rate you choose. Pick yearly, quarterly or monthly compounding, move the sliders, and read the value, what you put in and the growth.',
    family=['future-value-calculator', 'compound-interest-calculator', 'sip-calculator', 'lumpsum-calculator'],
    more=['compound-interest-calculator', 'sip-calculator', 'lumpsum-calculator', 'goal-planning-calculator', 'inflation-calculator', 'fd-calculator'],
    cta='Start investing',
    note='Estimates only. The rate is an assumption that stays the same for every year, and the calculator takes whole years. Tax, charges and inflation are not included, and market-linked returns are not guaranteed. Additions are taken at the end of each month.',
    sections=[
        dict(id='what-is', nav='What is future value', h2='What Is a Future Value Calculator?', blocks=[
            ('p', 'Future value is what a sum of money today, plus any amount you keep adding, is worth at a later date if it grows at a steady rate. A future value calculator does the compounding for you, so you can see the end value for a given rate, a given number of years and a given way of compounding.'),
            ('p', 'On the first answer, a starting amount of <b>' + inr(_fp) + '</b> with <b>' + inr(_fa) + '</b> added every month, growing at ' + E.pct(_fr) + ' a year for ' + nyr(_fn) + ' and compounded monthly, becomes <b>' + inr(_fb['head']) + '</b>. You put in ' + inr(_put) + ' and the growth is ' + inr(_gain) + ', which is ' + f'{_gain / _fb["head"] * 100:.0f}' + '% of the end value.'),
            ('p', 'The tool covers a lumpsum, a regular addition, or both at once, so the same page can answer “what will my savings be worth?” and “what will a monthly deposit build?”.'),
            ('note', 'The rate is the figure you choose, not a forecast. A bank deposit rate is fixed for its term, but returns on shares and funds move every year and are not guaranteed.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Future Value Calculator', blocks=[
            ('steps', [('Enter the starting amount', 'What you have today, from ₹0 to ₹10 crore. Use 0 if you are starting from nothing.'),
                       ('Enter what you add every month', 'A fixed amount you add at the end of each month, from ₹0 to ₹10 lakh. Use 0 for a lumpsum alone.'),
                       ('Set the yearly rate', 'The return you assume for a year, from 1% to 30%.'),
                       ('Choose the number of years', 'From 1 to 50 whole years.'),
                       ('Pick the compounding', 'Yearly, quarterly or monthly: how often the interest is added to the sum so that it earns interest too.'),
                       ('Read the result', 'The future value, the total you put in and the growth. The table and the chart show how the value builds year by year.')]),
            ('p', 'If you are working backwards from a goal, the ' + lk('goal-planning-calculator') + ' gives the monthly amount a target needs.')]),
        dict(id='formula', nav='Formula', h2='Future Value Formula With a Worked Example', blocks=[
            ('p', 'The future value has two parts: the starting amount compounded, and the monthly additions, each of which grows for the months it stays in.'),
            ('formula', 'FV = PV × (1 + r ÷ m)<sup>m × n</sup> + M × [(1 + i)<sup>12n</sup> − 1] ÷ i &nbsp;&nbsp;&nbsp; i = (1 + r ÷ m)<sup>m ÷ 12</sup> − 1'),
            ('ul', ['<b>PV</b> is the starting amount.', '<b>M</b> is the amount added at the end of every month.', '<b>r</b> is the yearly rate as a decimal, so 8% is 0.08.', '<b>m</b> is the compounding periods in a year: 1, 4 or 12.', '<b>n</b> is the number of years.', '<b>i</b> is the rate for one month, the rate that gives the same growth as the chosen compounding.']),
            ('p', 'Worked out for the first answer, with m = 12:'),
            ('steps', [('The starting amount grows', inr(_fp) + ' × (1 + ' + E.dec(_fr / 1200, 5) + ')<sup>' + str(12 * _fn) + '</sup> = ' + inr(_fp) + ' × ' + E.dec(_g, 4) + ' = <b>' + inr(_fp * _g) + '</b>.'),
                       ('The monthly rate', 'With monthly compounding, i = (1 + ' + E.dec(_fr / 1200, 5) + ')<sup>1</sup> − 1 = ' + E.dec(_im * 100, 4) + '% a month.'),
                       ('The monthly additions grow', inr(_fa) + ' × [(1 + ' + E.dec(_im, 5) + ')<sup>' + str(12 * _fn) + '</sup> − 1] ÷ ' + E.dec(_im, 5) + ' = <b>' + inr(_ann) + '</b>.'),
                       ('Add the two', inr(_fp * _g) + ' + ' + inr(_ann) + ' = <b>' + inr(_fp * _g + _ann) + '</b>, the calculator’s answer.')]),
            ('p', 'With yearly or quarterly compounding the monthly rate i is a little different, because the interest is added in bigger steps; the formula is otherwise the same.')]),
        dict(id='year-by-year', nav='Year by year', h2='How the Value Builds Year by Year', blocks=[
            ('p', 'The same first answer, ' + inr(_fp) + ' to start and ' + inr(_fa) + ' a month at ' + E.pct(_fr) + ' compounded monthly, shown at the end of each year:'),
            ('table', 'Future value of ' + inr(_fp) + ' plus ' + inr(_fa) + ' a month at ' + E.pct(_fr) + ', year by year', ['Year', 'You put in', 'Growth', 'Future value'], year_rows(), False),
            ('p', 'In year 1 the growth is ' + inr(fvv(yrs=1) - (_fp + _fa * 12)) + '. In year ' + str(_fn) + ' it is ' + inr((fvv(yrs=_fn) - fvv(yrs=_fn - 1)) - _fa * 12) + ', because by then the growth earns growth. This is the effect people call compounding: the later years do more of the work.')]),
        dict(id='rates-periods', nav='Rates and periods', h2='The Same Money at Different Rates and Periods', blocks=[
            ('p', 'What ₹1,00,000, left alone and compounded yearly, grows to at four rates over four periods:'),
            ('matrix', matrix(FV, [(f'{r}% a year', {'rate': r, 'pv': 100000, 'add': 0, 'comp': '1'}) for r in _rates], [(f'{y} years', {'yrs': y}) for y in _perods], money, 'Rate', 'Future value of one lakh rupees, compounded yearly')),
            ('p', 'Look at the 30-year column. At ' + E.pct(6) + ' the ₹1,00,000 becomes ' + inr(val(FV, comp='1', pv=100000, add=0, rate=6, yrs=30)) + ' and at ' + E.pct(12) + ' it becomes ' + inr(val(FV, comp='1', pv=100000, add=0, rate=12, yrs=30)) + ', ' + f'{val(FV, comp="1", pv=100000, add=0, rate=12, yrs=30) / val(FV, comp="1", pv=100000, add=0, rate=6, yrs=30):.1f}' + ' times as much, from a rate that is only twice as high. Time and rate both work on the exponent, which is why a small change in either matters more as the years go on.'),
            ('note', 'The rates are examples for reading the table, not returns to expect. Use the rate that matches what you are actually looking at, such as a deposit’s stated rate.')]),
        dict(id='monthly-addition', nav='Monthly additions', h2='What a Monthly Addition Adds', blocks=[
            ('p', 'Adding a fixed amount every month is how most people build a sum. The table starts from zero, assumes ' + E.pct(8) + ' a year compounded monthly, and shows what different monthly amounts grow to.'),
            ('matrix', matrix(FV, [(inr(a) + ' a month', {'add': a, 'pv': 0, 'rate': 8, 'comp': '12'}) for a in _adds], [(f'{y} years', {'yrs': y}) for y in _perods], money, 'Monthly addition', 'Future value of a monthly addition at 8 percent, compounded monthly')),
            ('p', 'The table scales evenly with the amount: ' + inr(10000) + ' a month builds exactly twice what ' + inr(5000) + ' does, ' + inr(fvv(pv=0, add=10000, rate=8, yrs=20)) + ' against ' + inr(fvv(pv=0, add=5000, rate=8, yrs=20)) + ' over 20 years. Time does not scale that way. ' + inr(5000) + ' a month for 30 years gives ' + inr(fvv(pv=0, add=5000, rate=8, yrs=30)) + ', ' + f'{fvv(pv=0, add=5000, rate=8, yrs=30) / fvv(pv=0, add=5000, rate=8, yrs=20):.1f}' + ' times the 20-year figure, though the money put in is only 1.5 times as much.'),
            ('h3', 'The cost of waiting'),
            ('p', 'Starting later keeps the monthly amount but cuts the years it grows. Here is ' + inr(5000) + ' a month at ' + E.pct(8) + ' for a goal that is ' + nyr(_horizon) + ' away:'),
            ('table', 'The same monthly addition, started now or later, for a goal ' + nyr(_horizon) + ' away', ['When you start', 'Years of adding', 'You put in', 'Future value', 'Compared with starting now'], delay_rows(), False),
            ('p', 'Waiting 10 years cuts the amount put in by ' + f'{(1 - 20 / 30) * 100:.0f}' + '% (' + inr(5000 * 12 * 20) + ' instead of ' + inr(5000 * 12 * 30) + ') but the end value by ' + f'{(1 - fvv(pv=0, add=5000, rate=8, yrs=20) / fvv(pv=0, add=5000, rate=8, yrs=30)) * 100:.0f}' + '%, because the early money had the longest to grow.')]),
        dict(id='compounding', nav='Yearly, quarterly, monthly', h2='Yearly vs Quarterly vs Monthly Compounding', blocks=[
            ('p', 'The yearly rate is a headline figure. How often the interest is added decides what you really earn. Adding it more often means each addition starts earning sooner, so the effective yearly rate is a little above the stated one. At ' + E.pct(8) + ':'),
            ('table', 'The effect of compounding frequency at 8 percent a year', ['Compounding', 'Effective yearly rate', '₹1,00,000 after 10 years', '₹1,00,000 after 30 years', '₹5,000 a month for 10 years'], comp_rows(), False),
            ('p', 'The gap between yearly and monthly is small over a short period and bigger over a long one. After 30 years, monthly compounding gives ' + inr(val(FV, comp='12', pv=100000, add=0, rate=8, yrs=30) - val(FV, comp='1', pv=100000, add=0, rate=8, yrs=30)) + ' more than yearly on the same ₹1,00,000. Bank fixed deposits are usually quoted with quarterly compounding; check the compounding of the deposit or scheme you are actually looking at, because it changes the answer.'),
            ('p', 'To see the same effect on a loan or a deposit only, with no monthly additions, use the ' + lk('compound-interest-calculator') + '.')]),
        dict(id='rule-72', nav='Rule of 72', h2='The Rule of 72: A Quick Check on Doubling', blocks=[
            ('p', 'A shortcut for how long money takes to double: divide 72 by the yearly rate. At 9% that is 8 years. It is a mental check, not exact, and it assumes yearly compounding. The table compares it with the exact time and with the calculator’s value after the rule’s number of years.'),
            ('table', 'The rule of 72 against the exact doubling time, compounded yearly', ['Rate', 'Rule of 72', 'Exact doubling time', '₹1,00,000 after the rule’s years'], r72_rows(), False),
            ('p', 'The last column should be close to ₹2,00,000 and it is: from ' + inr(val(FV, comp='1', pv=100000, add=0, rate=18, yrs=4)) + ' at 18% to ' + inr(val(FV, comp='1', pv=100000, add=0, rate=3, yrs=24)) + ' at 3%. The rule drifts at the extremes and is closest at ' + E.pct(min(_r72, key=lambda r: abs(val(FV, comp="1", pv=100000, add=0, rate=r, yrs=72 // r) - 200000))) + ' in this table.')]),
        dict(id='todays-money', nav='In today’s money', h2='Future Value in Today’s Money', blocks=[
            ('p', 'A future value is in future rupees. Prices rise, so what those rupees buy is less. To read a future value in today’s buying power, divide it by (1 + inflation) for each year. For ₹5,000 a month at ' + E.pct(8) + ' compounded monthly, the sum for different periods and levels of inflation is:'),
            ('matrix', real_matrix()),
            ('p', 'After 20 years, ' + inr(fvv(pv=0, add=5000, rate=8, yrs=20)) + ' is worth ' + inr(fvv(pv=0, add=5000, rate=8, yrs=20) / 1.06 ** 20) + ' in today’s rupees if prices rise 6% a year. The ' + lk('inflation-calculator') + ' shows how prices change on their own.'),
            ('h3', 'Working backwards: present value'),
            ('p', 'If you know the sum you want and not the sum to start with, divide instead of multiplying: PV = FV ÷ (1 + r)<sup>n</sup>. To have ' + inr(1000000) + ' in 10 years at 8% compounded yearly, you would start with ' + inr(_pv_for_10L) + '. Put that into the calculator and it returns ' + inr(val(FV, comp='1', pv=_pv_for_10L, add=0, rate=8, yrs=10)) + '.')]),
        dict(id='uses', nav='When to use it', h2='When a Future Value Calculator Helps', blocks=[
            ('features', [('star', 'Test a goal', 'Enter what you have, what you can add and a rate you think is fair to see whether a goal is within reach.'),
                          ('lock', 'Compare deposit offers', 'Same amount, two rates or two compounding frequencies: read the end values side by side.'),
                          ('bar_chart', 'Value a lumpsum', 'Leave the monthly addition at 0 to see what a one-time amount grows to. The ' + lk('lumpsum-calculator') + ' gives a year-wise table.'),
                          ('calendar_month', 'See a regular habit build', 'Set the starting amount to 0 and a monthly figure to see what steady additions grow to. The ' + lk('sip-calculator') + ' does this for a SIP.'),
                          ('schedule', 'Compare time against rate', 'Hold the amount and change either the years or the rate. The tables above show how much more years can matter.'),
                          ('tune', 'Plan for a shortfall', 'If the end value is short, raise the monthly amount, give it more years or compare a different rate, and see which helps most.')])]),
        dict(id='mistakes', nav='Points to know', h2='Common Mistakes With Future Value', blocks=[
            ('features', [('info', 'Treating the rate as certain', 'Only a fixed-rate deposit has a known rate. For anything market-linked, try a cautious rate as well as a hopeful one.'),
                          ('monitoring', 'Forgetting inflation', 'A big number in future rupees buys less. Read it in today’s money as well.'),
                          ('event', 'Mixing yearly and monthly figures', 'Enter the yearly rate and the monthly amount as asked. Do not divide the rate by 12 yourself.'),
                          ('tune', 'Ignoring the compounding', 'The same stated rate gives a higher end value when compounded more often. Match the setting to the product.'),
                          ('account_balance_wallet', 'Leaving out tax and charges', 'The calculator shows growth before tax, expenses and fees. Check the current rules for what you will actually keep.'),
                          ('calendar_month', 'Expecting a straight line', 'Real returns do not arrive at one steady rate each year. The result is an average, not a path.')])]),
        dict(id='left-out', nav='What it leaves out', h2='What This Calculator Does Not Include', blocks=[
            ('p', 'This is a model of one steady rate and fixed additions. It leaves out:'),
            ('ul', ['<b>Tax.</b> Tax on interest or gains reduces what you keep. Check the current rules for the product you use.',
                    '<b>Fees and charges.</b> Fund expenses, account fees and exit loads are not deducted.',
                    '<b>Inflation.</b> The result is in future rupees. Use the section above or the inflation calculator to read it in today’s money.',
                    '<b>A changing rate.</b> One rate applies for every year. Real returns rise and fall.',
                    '<b>A rising monthly amount.</b> The addition is the same every month. If you raise it each year, the ' + lk('step-up-sip-calculator') + ' covers that.',
                    '<b>Withdrawals.</b> Nothing is taken out. For regular withdrawals use the ' + lk('swp-calculator') + '.']),
            ('p', 'Use it to compare choices on the same footing, not to predict a balance.')]),
        dict(id='more', nav='Related calculators', h2='Nearby Calculators', blocks=[
            ('p', 'Other calculators for growth and goals:'),
            ('ul', [lk('compound-interest-calculator') + ': the amount a sum grows to at compound interest.',
                    lk('sip-calculator') + ': what a monthly SIP could grow to, with a year-wise chart.',
                    lk('lumpsum-calculator') + ': the value of a one-time investment.',
                    lk('goal-planning-calculator') + ': the amount to save for a goal, with inflation.',
                    lk('inflation-calculator') + ': what rising prices do to money.'])]),
    ],
    faqs=[
        ('What is future value?', 'Future value is what money today will be worth at a later date if it grows at a given rate. It combines a starting amount, any amounts you add, the rate, the time and how often the interest is added. This calculator works it out for you.'),
        ('What is the formula for future value?', 'For a single sum, FV = PV × (1 + r ÷ m)<sup>m × n</sup>. Regular additions add a second term, M × [(1 + i)<sup>12n</sup> − 1] ÷ i, where i is the monthly rate. The formula section above works through an example in full.'),
        ('How do I calculate the future value of a lump sum?', 'Multiply it by (1 + r)<sup>n</sup> for yearly compounding. For ' + inr(100000) + ' at 8% for 10 years that is ' + inr(_lump10) + '. Enter it with a monthly addition of 0 in the calculator and choose Yearly to confirm.'),
        ('How do I calculate the future value of monthly investments?', 'Treat each month’s addition as growing for the months left. For ' + inr(5000) + ' a month at 8% for 10 years with monthly compounding, nothing to start with, the future value is ' + inr(_fv5) + ' on ' + inr(5000 * 120) + ' put in.'),
        ('How does compounding frequency change the future value?', 'Adding interest more often lets it earn interest sooner, so the same stated rate gives a higher end value. At 8%, ' + inr(100000) + ' left for 30 years is ' + inr(val(FV, comp='1', pv=100000, add=0, rate=8, yrs=30)) + ' with yearly compounding and ' + inr(val(FV, comp='12', pv=100000, add=0, rate=8, yrs=30)) + ' with monthly.'),
        ('What is the rule of 72?', 'A shortcut for the time money takes to double: divide 72 by the yearly rate. At 8% it is 9 years. The exact figure is ' + E.dec(math.log(2) / math.log(1.08), 2) + ' years, so it is close. It assumes yearly compounding and drifts at very high or very low rates.'),
        ('What is the difference between future value and present value?', 'Future value is what a sum today will be worth later. Present value is what a future sum is worth today, found by dividing by (1 + r)<sup>n</sup>. At 8% for 10 years, ' + inr(1000000) + ' later needs about ' + inr(_pv_for_10L) + ' today.'),
        ('Why does this differ from the SIP calculator?', 'They use different conventions. The SIP calculator turns the yearly rate into an exact monthly rate and invests at the start of each month. This one uses the rate divided by the compounding periods and adds money at the end of each month. For ' + inr(5000) + ' a month at 8% for 10 years: ' + inr(_sipv) + ' against ' + inr(_fv5) + '.'),
        ('What is the future value of ₹10,000 a month for 20 years?', 'It depends on the rate you assume. With monthly compounding and nothing to start with, ₹10,000 a month for 20 years is ' + inr(_fv10k[0]) + ' at 8% and ' + inr(_fv10k[1]) + ' at 12%, on ' + inr(10000 * 240) + ' put in. These are assumptions, not predictions.'),
        ('How long will it take to reach ₹1 crore?', 'It depends on the monthly amount and the rate. With monthly compounding and nothing to start with, ' + inr(10000) + ' a month at 10% first passes ₹1 crore in year ' + str(_cr10[0]) + ', and ' + inr(25000) + ' a month in year ' + str(_cr10[1]) + '. At 12%, ' + inr(10000) + ' a month takes ' + str(_cr10[2]) + ' years.'),
        ('Does the calculator include inflation?', 'No. The future value is in future rupees. To read it in today’s buying power, divide by (1 + inflation) for each year. On the first answer, ' + inr(_fb['head']) + ' is worth about ' + inr(_fb['head'] / 1.06 ** _fn) + ' today if prices rise 6% a year.'),
        ('Is this the future value of an annuity?', 'The monthly additions are an ordinary annuity: each is added at the end of its month and earns interest only from then. Money added at the start of each month would grow a little more. The starting amount compounds on top of that.'),
        ('Does it include tax?', 'No. The result is the growth before tax, fees and charges. Tax on interest or gains depends on the product and on the current rules, so check them for what you are investing in, and expect to keep less than the figure shown.'),
    ])


# ================================================================ FIRE
FR = 'fire-calculator'
_rb = run(FR); _rv = _rb['v']
_ra, _rex, _rbal, _rsv, _rret, _rinf, _rwr = int(_rv['age']), _rv['exp'], _rv['bal'], _rv['sav'], _rv['ret'], _rv['infl'], _rv['wr']
_rmo = _rb['head']
assert _rmo < 720 and _rex == 50000 and _rsv == 40000
_rim = (1 + _rret / 100) ** (1 / 12) - 1


def fire(**o): return run(FR, **o)
def when(**o): return E.ym(fire(**o)['head'])
def fage(**o): return fire(**o)['tool'][3][1]
def target_now(**o): return fire(**o)['tool'][0][1]


def sim(k):
    """The savings after k months and the target at that time, on the first answer's inputs: the calculator's own loop."""
    c = _rbal
    for _ in range(k): c = (c + _rsv) * (1 + _rim)
    return c, _rex * 12 * (1 + _rinf / 100) ** (k / 12) / (_rwr / 100)


_sc, _st = sim(_rmo); _sc1, _st1 = sim(_rmo - 1)
assert _sc >= _st and _sc1 < _st1
assert inr(_st) == _rb['tool'][1][1]
_now = _rex * 12 / (_rwr / 100)
assert inr(_now) == _rb['tool'][0][1]
_ks = list(range(0, _rmo, 60)) + [_rmo]
_exps = (30000, 40000, 50000, 75000)
_savs = (20000, 30000, 40000, 60000, 80000)


def path_rows():
    rows = []
    for k in _ks:
        c, t = sim(k)
        rows.append(['Today' if k == 0 else E.span(k), str(_ra + k // 12), inr(c), inr(t), E.pct(c / t * 100)])
    return rows


def need_matrix():
    return matrix(FR, [(inr(e) + ' a month', {'exp': e}) for e in (25000, 40000, 50000, 75000, 100000, 150000)], [(E.pct(w), {'wr': w}) for w in (3, 3.5, 4, 5)],
                  lambda s, o: run(s, **o)['tool'][0][1], 'Monthly expenses', 'The corpus needed, in today’s money, for different expenses and withdrawal rates')


def wr_rows():
    rows = []
    for w in (2, 3, 3.5, 4, 5, 6):
        r = fire(wr=w)
        rows.append([E.pct(w), f'{100 / w:.1f}'.rstrip('0').rstrip('.') + ' times', r['tool'][0][1], r['tool'][1][1], r['x']['when']])
    return rows


def share_rows():
    rows = []
    for s in (12500, 25000, 50000, 75000, 100000):
        r = fire(sav=s)
        rows.append([inr(s), E.pct(s / _rex * 100), r['x']['when'], r['tool'][3][1], r['tool'][1][1]])
    return rows


def infl_target():
    return 'The target in future rupees for ' + inr(_rex) + ' a month, at a ' + E.pct(_rwr) + ' withdrawal rate', ['Inflation'] + [f'After {y} years' for y in (10, 20, 30)], [
        [E.pct(i)] + [inr(_rex * 12 * (1 + i / 100) ** y / (_rwr / 100)) for y in (10, 20, 30)] for i in (4, 6, 8)]


def coast_rows():
    rows = []
    for b in (5000000, 7500000, 10000000, 12500000):
        r = fire(bal=b, sav=0)
        rows.append([inr(b), r['x']['when'], r['tool'][3][1], r['tool'][1][1]])
    return rows


def min_saving(months, step=1000):
    for s in range(step, 5000001, step):
        if fire(sav=s)['head'] <= months: return s
    return None


_m10 = min_saving(120); _m15 = min_saving(180)
_inf4, _inf8 = fire(infl=4), fire(infl=8)
_half = fire(exp=_rex - 20000)
_c25 = fire(bal=10000000, sav=0)

PAGES[FR] = dict(
    title='FIRE Calculator: Years to Financial Independence | Indiabulls',
    desc='Free FIRE calculator: enter your expenses, savings, return, inflation and withdrawal rate to see how long until financial independence and the corpus needed.',
    h1='FIRE Calculator', tail='Time to Financial Independence',
    lead='Use this FIRE calculator to estimate how many years it could take to reach financial independence. Enter your age, monthly expenses, savings, return, inflation and withdrawal rate, and it shows the date you could get there and the corpus you would need.',
    family=['fire-calculator', 'retirement-calculator', 'goal-planning-calculator', 'sip-calculator', 'inflation-calculator'],
    more=['retirement-calculator', 'goal-planning-calculator', 'sip-calculator', 'step-up-sip-calculator', 'inflation-calculator', 'swp-calculator'],
    cta='Start investing',
    note='Estimates only, and not a safe-withdrawal guarantee. The calculator assumes one steady return and one steady inflation rate, so it says nothing about the order in which returns arrive (sequence-of-returns risk), and it leaves out tax, medical and one-off costs, and how long you will live. The withdrawal rate is a rule of thumb you choose.',
    sections=[
        dict(id='what-is', nav='What is FIRE', h2='What Is a FIRE Calculator?', blocks=[
            ('p', 'FIRE stands for Financial Independence, Retire Early. It means building savings large enough that withdrawing a small share each year covers your expenses, so work becomes a choice. A FIRE calculator estimates how long that takes: it finds the corpus your expenses call for, then counts the months until your savings, with a monthly addition, reach it.'),
            ('p', 'On the first answer you are ' + str(_ra) + ', spend ' + inr(_rex) + ' a month, have ' + inr(_rbal) + ' saved and add ' + inr(_rsv) + ' a month at ' + E.pct(_rret) + ' a year, with ' + E.pct(_rinf) + ' inflation and a ' + E.pct(_rwr) + ' withdrawal rate. The target is <b>' + _rb['tool'][0][1] + '</b> in today’s money, which is <b>' + inr(_st) + '</b> by the time prices have risen. You get there in <b>' + _rb['x']['when'] + '</b>, at age ' + str(_ra + _rmo // 12) + '.'),
            ('p', 'Because the target keeps rising with prices while your savings grow, the calculator checks it month by month. It stops at the first month the savings have caught up with the inflated target, or reports that it is not within 60 years.'),
            ('note', 'This is an estimate on assumptions you set, not a plan and not a promise that a given sum will last. A corpus that lasts depends on how markets behave in the years you withdraw, which no calculator can know.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the FIRE Calculator', blocks=[
            ('steps', [('Enter your age', 'Your age today, from 18 to 60. It is only used to show the age at which you would get there.'),
                       ('Enter your monthly expenses', 'What you spend in a month today, in today’s rupees. The target is built from this, so be honest about it.'),
                       ('Enter your savings today', 'What you have already put aside for this goal, from ₹0.'),
                       ('Enter what you save every month', 'The amount you add at the start of each month, the same each month.'),
                       ('Set the return and inflation', 'The yearly return you assume on savings, and the yearly rise in prices you assume. Both stay the same in every year.'),
                       ('Choose a withdrawal rate', 'The share of the corpus you plan to take out each year, from 2% to 10%. It sets the size of the target.'),
                       ('Read the result', 'The time to get there, your age then, the target in today’s money and in future money, and a year-by-year table.')]),
            ('p', 'For a goal with a fixed date, such as retiring at 60, see the ' + lk('retirement-calculator') + '. For a one-off target like a house, use the ' + lk('goal-planning-calculator') + '.')]),
        dict(id='how-it-works', nav='How it works', h2='How the FIRE Number Is Worked Out', blocks=[
            ('p', 'There are two steps. First, the target, which is the corpus that lets you cover a year’s expenses from a chosen share of it:'),
            ('formula', 'Target = yearly expenses ÷ withdrawal rate'),
            ('p', 'At ' + inr(_rex) + ' a month, yearly expenses are ' + inr(_rex * 12) + '. At a ' + E.pct(_rwr) + ' withdrawal rate the target is ' + inr(_rex * 12) + ' ÷ ' + E.dec(_rwr / 100, 2) + ' = <b>' + inr(_now) + '</b>, which is ' + f'{100 / _rwr:g}' + ' times the yearly spending. That is where the “25 times your expenses” rule comes from.'),
            ('p', 'Second, prices rise, so the target does too. After k months the target is the one above times (1 + inflation)<sup>k ÷ 12</sup>. Meanwhile the savings grow at the return you set, with the monthly amount added at the start of each month. The calculator steps month by month and stops at the first month the savings reach the target.'),
            ('table', 'Savings against the target on the first answer', ['Time from now', 'Your age', 'Savings', 'Target, in future rupees', 'Savings as a share of the target'], path_rows(), False),
            ('p', 'The target does not stand still: it grew from ' + inr(_now) + ' to ' + inr(_st) + ' on the way. The savings do not close the gap steadily either. They are ' + E.pct(sim(_ks[3])[0] / sim(_ks[3])[1] * 100) + ' of the target after ' + E.span(_ks[3]) + ' and ' + E.pct(sim(_ks[-2])[0] / sim(_ks[-2])[1] * 100) + ' after ' + E.span(_ks[-2]) + ', which is compounding doing most of its work late.')]),
        dict(id='corpus', nav='Corpus needed', h2='How Much Do You Need to Be Financially Independent?', blocks=[
            ('p', 'The corpus you need depends on two things you choose: what you spend, and the withdrawal rate. This table gives the target in today’s rupees; it does not yet include inflation.'),
            ('matrix', need_matrix()),
            ('p', 'A person who spends ' + inr(100000) + ' a month needs ' + target_now(exp=100000) + ' at a ' + E.pct(4) + ' rate and ' + target_now(exp=100000, wr=3) + ' at ' + E.pct(3) + '. Halve the expenses and the target halves.'),
            ('note', 'These are the sums your own rates imply, not a statement of what is enough for any household. Medical costs, children and one-off spending are not in them.')]),
        dict(id='withdrawal-rate', nav='Withdrawal rate', h2='The 4% Rule and the Withdrawal Rate', blocks=[
            ('p', 'The 4% rule is a rule of thumb: take 4% of the corpus out in the first year, raise that amount with inflation each year after, and the money has often lasted about 30 years in studies of past US markets. It is a starting point for talking about a safe level, not a guarantee, and it was not built for retirements that start at 40 and may run for 50 years, or for Indian prices and returns. The calculator treats the rate as an input so you can test your own.'),
            ('table', 'The withdrawal rate against the corpus and the time to get there', ['Withdrawal rate', 'Corpus as a multiple of yearly expenses', 'Target in today’s money', 'Target in future rupees', 'Time to get there'], wr_rows(), False),
            ('p', 'A lower rate asks for a much bigger corpus. At ' + E.pct(2) + ' the target is ' + target_now(wr=2) + ', twice the ' + target_now(wr=4) + ' at ' + E.pct(4) + ', and the time to get there goes from ' + when(wr=4) + ' to ' + when(wr=2) + '. A higher rate is easier to reach and also asks the corpus to do more, so it is more likely to run short.'),
            ('note', 'Nothing here says which rate is safe for you. Use the rate as a way to see how sensitive the answer is. A lower rate is generally more cautious, particularly for a long retirement, but the safe level depends on returns, inflation, and when you start.')]),
        dict(id='years-by-saving', nav='Years by saving and expenses', h2='Years to FIRE by Monthly Saving and Expenses', blocks=[
            ('p', 'How long it takes depends on how much you save against how much you spend. This table keeps the savings today (' + inr(_rbal) + '), the return (' + E.pct(_rret) + '), inflation (' + E.pct(_rinf) + ') and the withdrawal rate (' + E.pct(_rwr) + ') as in the calculator, and varies the monthly saving and the monthly expenses.'),
            ('matrix', matrix(FR, [(inr(s) + ' saved a month', {'sav': s}) for s in _savs], [(inr(e) + ' spent a month', {'exp': e}) for e in _exps], lambda s, o: E.ym(run(s, **o)['head']), 'Monthly saving', 'Time to financial independence for different savings and expenses')),
            ('p', 'Spending less helps twice: it lowers the target and leaves more to save. Saving ' + inr(40000) + ' a month while spending ' + inr(30000) + ' takes ' + when(sav=40000, exp=30000) + ', against ' + when(sav=40000, exp=75000) + ' while spending ' + inr(75000) + '.'),
            ('h3', 'Saving as a share of what you spend'),
            ('p', 'What matters is the size of the saving compared with the spending. With expenses at ' + inr(_rex) + ' a month:'),
            ('table', 'Time to financial independence for different monthly savings', ['You save a month', 'As a share of monthly expenses', 'Time to get there', 'Your age then', 'Target in future rupees'], share_rows(), False),
            ('p', 'Doubling the monthly saving from ' + inr(25000) + ' to ' + inr(50000) + ' takes it from ' + when(sav=25000) + ' to ' + when(sav=50000) + ', a gain of ' + E.span(fire(sav=25000)['head'] - fire(sav=50000)['head']) + '. Doubling again to ' + inr(100000) + ' takes it to ' + when(sav=100000) + ', a further gain of ' + E.span(fire(sav=50000)['head'] - fire(sav=100000)['head']) + '.')]),
        dict(id='return', nav='Effect of return', h2='How the Return Rate Changes the Time', blocks=[
            ('p', 'The return you assume matters a great deal, and it is the figure you control least. The table varies the return against the monthly saving, with inflation at ' + E.pct(_rinf) + ' and the other inputs as in the calculator.'),
            ('matrix', matrix(FR, [(E.pct(r) + ' a year', {'ret': r}) for r in (6, 8, 10, 12, 14)], [(inr(s) + ' a month', {'sav': s}) for s in (20000, 40000, 60000)], lambda s, o: E.ym(run(s, **o)['head']), 'Return', 'Time to financial independence for different returns and savings')),
            ('p', 'What counts is the return after inflation. At ' + E.pct(6) + ' with ' + E.pct(6) + ' inflation your money grows in rupees but not in buying power, and a monthly saving fixed in rupees is worth less each year, so it takes ' + when(ret=6, sav=40000) + ' to get there, while at ' + E.pct(12) + ' it takes ' + when(ret=12, sav=40000) + '.'),
            ('note', 'Do not pick a return because it makes the answer short. Try a lower one too, and see how long it takes if returns disappoint.')]),
        dict(id='inflation', nav='Effect of inflation', h2='How Inflation Moves the Target', blocks=[
            ('p', 'A corpus that is enough today is not enough in 20 years. The calculator raises the target every month at the inflation rate you set. This table shows what the target becomes in future rupees for a ' + inr(_rex) + ' monthly expense.'),
            ('table', infl_target()[0], infl_target()[1], infl_target()[2], False),
            ('p', 'Inflation also stretches the time. Holding everything else as in the calculator, ' + E.pct(4) + ' inflation gives ' + _inf4['x']['when'] + ', ' + E.pct(6) + ' gives ' + _rb['x']['when'] + ' and ' + E.pct(8) + ' gives ' + _inf8['x']['when'] + '. The table below puts inflation against the withdrawal rate.'),
            ('matrix', matrix(FR, [(E.pct(i) + ' inflation', {'infl': i}) for i in (0, 3, 5, 6, 8)], [(E.pct(w) + ' withdrawal', {'wr': w}) for w in (3, 4, 5)], lambda s, o: E.ym(run(s, **o)['head']), 'Inflation', 'Time to financial independence for different inflation and withdrawal rates')),
            ('p', 'See how the two interact: a lower withdrawal rate makes the target bigger, and higher inflation keeps raising it, so they pile onto each other. The ' + lk('inflation-calculator') + ' shows what prices do on their own.')]),
        dict(id='types', nav='Lean, Fat, Coast', h2='Lean FIRE, Fat FIRE, Coast FIRE and Barista FIRE', blocks=[
            ('p', 'People use these labels for different versions of the goal. They are informal terms, not products.'),
            ('cards3', [('account_balance_wallet', 'Lean FIRE', 'Financial independence on a small budget. The target is low because the expenses are low, so it can come sooner, with less room for surprises.'),
                        ('star', 'Fat FIRE', 'Independence on a larger budget with more room to spend. The target is larger and takes longer, as the expenses table shows.'),
                        ('schedule', 'Coast FIRE', 'Your savings are already large enough to reach the target on growth alone. You stop adding and only cover current expenses.')]),
            ('p', '<b>Barista FIRE</b> is the middle path: part-time income covers some of your costs and the savings cover the rest. To test it, enter only the part the savings must cover as your monthly expenses. If part-time income covers ' + inr(20000) + ' of ' + inr(_rex) + ', enter ' + inr(_rex - 20000) + ' and the answer falls from ' + _rb['x']['when'] + ' to ' + _half['x']['when'] + '.'),
            ('h3', 'A Coast FIRE check'),
            ('p', 'To see whether growth alone could get you there, set the monthly saving to 0. On the calculator’s other inputs:'),
            ('table', 'Time to reach the target with no further saving', ['Savings today', 'Time to get there', 'Your age then', 'Target in future rupees'], coast_rows(), False),
            ('p', 'With ' + inr(10000000) + ' already saved and nothing added, the calculator reaches the target in ' + _c25['x']['when'] + '. With ' + inr(5000000) + ' it takes ' + fire(bal=5000000, sav=0)['x']['when'] + '. That shows how much the amount you already hold matters.')]),
        dict(id='by-40', nav='Can you reach it by 40', h2='What Would It Take to Get There in 10 or 15 Years?', blocks=[
            ('p', 'A shorter time means a bigger monthly saving. Using the first answer’s savings today, expenses, return, inflation and withdrawal rate, this is the smallest monthly saving, in steps of ₹1,000, that reaches the target within a set time from age ' + str(_ra) + ':'),
            ('table', 'Smallest monthly saving to reach the target within a time', ['Within', 'Your age then', 'Smallest monthly saving', 'As a share of monthly expenses'], [
                [nyr(m // 12), str(_ra + m // 12), inr(s) if s else 'More than ₹50 lakh a month', (E.pct(s / _rex * 100) if s else '')] for m, s in ((120, _m10), (180, _m15))], False),
            ('p', 'The sums show how steep a short timeline is, and they set the savings against expenses of ' + inr(_rex) + ' a month, not against income, which the calculator does not use. Whether such a saving is possible depends on income, and the calculator does not say.')]),
        dict(id='mistakes', nav='Points to know', h2='Mistakes to Avoid With a FIRE Estimate', blocks=[
            ('features', [('info', 'Treating the 4% rule as a promise', 'It is a rule of thumb from past data. A long retirement, high inflation or weak markets early on can make it fail.'),
                          ('monitoring', 'Using a hopeful return', 'The time depends on the return after inflation. Test a lower return before you plan around a high one.'),
                          ('home', 'Leaving out the big costs', 'Health care, a home, children’s education and one-off spending can sit outside everyday expenses. Plan for them separately.'),
                          ('calendar_month', 'Assuming your expenses stay put', 'Spending can change. The calculator holds yours steady in today’s rupees and raises them only with inflation.'),
                          ('shield', 'Forgetting tax', 'Tax on withdrawals and gains lowers what you spend. The calculator does not take it off. Check the current rules.'),
                          ('check_circle', 'Reading one number as a plan', 'The answer is a point on a range. Move the inputs and see how much it shifts before you rely on it.')])]),
        dict(id='left-out', nav='What it leaves out', h2='What This Calculator Does Not Include', blocks=[
            ('p', 'The FIRE calculator is a tidy model of a messy thing. It is not a safe-withdrawal guarantee. It leaves out:'),
            ('ul', ['<b>Sequence-of-returns risk.</b> It uses one steady return. In real life a fall just after you start withdrawing can hurt a corpus far more than the same fall later, and the average does not show it.',
                    '<b>Tax.</b> Tax on gains, interest and withdrawals is not deducted. Check the current rules.',
                    '<b>How long you will live.</b> There is no end date after you reach the target, and the 4% rule was studied over about 30 years.',
                    '<b>Changing expenses.</b> Costs are held at today’s level plus inflation. Health care and one-off costs are not added.',
                    '<b>Income.</b> The calculator works from savings and expenses, not income, so it cannot say whether a saving is affordable.',
                    '<b>A changing monthly saving.</b> You add the same rupee amount each month, so it is worth less as prices rise. If you raise it with your pay, use the ' + lk('step-up-sip-calculator') + '.',
                    '<b>A 60-year limit.</b> If the target is not reached within 60 years, it says so rather than counting further.']),
            ('p', 'For a view that covers these, speak to a qualified financial planner.')]),
        dict(id='more', nav='Related calculators', h2='Nearby Calculators', blocks=[
            ('p', 'Other calculators for planning a long-term goal:'),
            ('ul', [lk('retirement-calculator') + ': the corpus for a retirement at a set age, and the SIP that builds it.',
                    lk('goal-planning-calculator') + ': the investment a goal needs, with inflation.',
                    lk('sip-calculator') + ': what a monthly SIP could grow to.',
                    lk('step-up-sip-calculator') + ': what raising your SIP every year adds.',
                    lk('inflation-calculator') + ': what rising prices do to money.',
                    lk('swp-calculator') + ': how long a corpus lasts under monthly withdrawals.'])]),
    ],
    faqs=[
        ('What is FIRE?', 'FIRE stands for Financial Independence, Retire Early. It means saving enough that a small share of your savings each year covers your expenses, so you no longer need to work for money. The calculator estimates how long that takes from your inputs.'),
        ('What is the 25x rule?', 'It says the corpus you need is 25 times your yearly expenses, which is the same as a 4% withdrawal rate. At ' + inr(_rex) + ' a month, yearly expenses are ' + inr(_rex * 12) + ', so 25 times is ' + inr(_rex * 12 * 25) + '. It is a rule of thumb, not a guarantee.'),
        ('What is the 4% rule?', 'It says you can take 4% of your corpus in the first year and raise that with inflation after, and the money has often lasted about 30 years in studies of past US markets. It is not a guarantee and was not built for a retirement that starts very early.'),
        ('Is the 4% rule safe in India?', 'There is no assurance for any rate. The rule comes from studies of past US data, and Indian inflation, returns and tax differ. A longer retirement calls for caution. Use a lower withdrawal rate in the calculator to see the effect, and ask a financial planner.'),
        ('How much do I need to retire early with ₹50,000 a month?', 'At a ' + E.pct(4) + ' withdrawal rate you need ' + target_now() + ' in today’s money. With ' + E.pct(_rinf) + ' inflation that becomes ' + inr(_st) + ' by the time you reach it on the first answer. A lower withdrawal rate needs more.'),
        ('How many years will it take to reach FIRE if I save ₹40,000 a month?', 'On the first answer’s inputs, with ' + inr(_rbal) + ' saved, a ' + E.pct(_rret) + ' return, ' + E.pct(_rinf) + ' inflation and ' + inr(_rex) + ' of monthly expenses, it takes ' + _rb['x']['when'] + '. A different return, inflation or expense level changes the answer, so move the sliders.'),
        ('Can I reach FIRE by 40?', 'Only with a large saving. Starting at ' + str(_ra) + ' with the first answer’s other inputs, reaching the target in 10 years needs about ' + inr(_m10) + ' a month, and within 15 years about ' + inr(_m15) + '. Whether that is possible depends on your income, which the calculator does not use.'),
        ('What is Lean FIRE and Fat FIRE?', 'Informal labels. Lean FIRE aims for independence on a small budget, so the target is lower and comes sooner. Fat FIRE aims for a larger budget with more room to spend, so the target is bigger. Both come from the same calculation with different expenses.'),
        ('What is Coast FIRE?', 'It is when your savings are large enough to grow to the target on their own by the time you want to stop working, so you no longer need to add. To test it, set the monthly saving to 0 and see when the savings reach the target.'),
        ('What is Barista FIRE?', 'A middle path where part-time income covers some expenses and savings cover the rest. In the calculator, enter only the expenses your savings must cover. At ' + inr(_rex - 20000) + ' instead of ' + inr(_rex) + ', the first answer falls from ' + _rb['x']['when'] + ' to ' + _half['x']['when'] + '.'),
        ('What return and inflation should I assume?', 'Neither the calculator nor this page can say. Use a cautious return and an inflation rate you can defend, then test a worse case. What matters is the return after inflation: at ' + E.pct(6) + ' return and ' + E.pct(6) + ' inflation, your buying power does not grow.'),
        ('What is sequence-of-returns risk?', 'It is the risk that poor returns arrive early in retirement, when you are drawing money out. The same average return in a different order can leave a much smaller corpus. The calculator uses one steady return, so it cannot show this.'),
        ('How is the FIRE calculator different from the retirement calculator?', 'The ' + lk('retirement-calculator') + ' plans for a retirement at a set age and a life to a set age, and gives the corpus and the SIP. This one finds how long until your savings reach a corpus set by a withdrawal rate. It has no end date.'),
        ('Does the calculator include tax?', 'No. It does not deduct tax on gains, interest or withdrawals, and it does not include medical or one-off costs. Check the current tax rules for the products you use, and expect less than the figure shown to be spendable.'),
    ])
