#!/usr/bin/env python3
"""The words of three calculator pages: GST, HRA and gratuity.

Written for these pages (17 Dec 2026), in the same shape as the finished entries of calc_content.py. Every number in a table or an answer is worked out here
by src/calc_engine.py (or by a formula in this file, checked against the engine) from the same inputs the calculator uses, so a table and the calculator cannot disagree.
Rates, limits and rules that can change (the GST rates, the metro list for HRA, the service period and the tax-free ceiling for gratuity) are stated as the usual rule,
with a pointer to check the current rules. Nothing here is tax advice.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

GS, HR, GR = 'gst-calculator', 'hra-calculator', 'gratuity-calculator'
FAMILY = ['gst-calculator', 'income-tax-calculator', 'hra-calculator', 'gratuity-calculator']


def run(slug, **o): return E.run(SPECS[slug], o)
def tool(slug, i, **o): return run(slug, **o)['tool'][i][1]
def words_n(t):
    import re
    return len(re.sub(r'<[^>]+>', '', t).split())


PAGES = {}

# ================================================================ GST
_a = run(GS, mode='add', amt=10000, rate=18)
_a_gst, _a_tot = _a['tool'][3][1], _a['tool'][4][1]
_r = run(GS, mode='remove', amt=11800, rate=18)
_r_net, _r_gst = _r['tool'][0][1], _r['tool'][3][1]
_s = run(GS, mode='add', amt=50000, rate=18)
_s_c, _s_i = _s['tool'][1][1], _s['tool'][3][1]
_five = run(GS, mode='add', amt=10000, rate=5)
_fort = run(GS, mode='add', amt=10000, rate=40)
_wrong = 11800 * (1 - .18)                                   # taking 18 percent off a price that already includes GST
_wrong_gap = abs(_wrong - run(GS, mode='remove', amt=11800, rate=18)['head'])


def gst_add(slug, o, i): return tool(slug, i, **dict(o, mode='add'))
def gst_rem(slug, o, i): return tool(slug, i, **dict(o, mode='remove'))
def share_of_price(rate):                                    # the GST inside a price that includes it, as a share of that price
    r = run(GS, mode='remove', amt=10000, rate=rate)
    return E.pct((10000 - r['head']) / 10000 * 100)


_lines = [('Item A', 20000, 5), ('Item B', 30000, 18), ('Item C', 10000, 40)]
_inv = [(n, a, r, run(GS, mode='add', amt=a, rate=r)) for n, a, r in _lines]
_inv_rows = [[n, inr(a), f'{r}%', inr2(x['head'] - a), inr2(x['head'])] for n, a, r, x in _inv]
_inv_gst = sum(x['head'] - a for n, a, r, x in _inv)
_inv_tot = sum(x['head'] for n, a, r, x in _inv)
_inv_rows.append(['<b>Whole bill</b>', '<b>' + inr(sum(a for n, a, r, x in _inv)) + '</b>', '', '<b>' + inr2(_inv_gst) + '</b>', '<b>' + inr2(_inv_tot) + '</b>'])
_inv_eff = _inv_gst / sum(a for n, a, r, x in _inv) * 100

PAGES[GS] = dict(
    title='GST Calculator: Add or Remove GST Online | Indiabulls',
    desc='Free GST calculator: add GST to a price or take it out of one that includes it, and see CGST, SGST and IGST, with tables for the 5%, 18% and 40% rates.',
    h1='GST Calculator', tail='Add or Remove GST',
    lead='Use this GST calculator to add GST to a price or to take it out of a price that already includes it. Enter the amount and the rate and see the GST, the split into CGST and SGST or IGST, and the total.',
    family=FAMILY,
    more=['income-tax-calculator', 'brokerage-calculator', 'simple-interest-calculator', 'compound-interest-calculator', 'fd-calculator', 'inflation-calculator'],
    cta='Start investing',
    note='Estimates only. Use the rate on the product’s or service’s official notification and on your invoice. The calculator shows paise; an invoice may round differently. Cess, input tax credit and other levies are not included. Check the current rules.',
    sections=[
        dict(id='what-is', nav='What is a GST calculator', h2='What Is a GST Calculator?', blocks=[
            ('p', 'GST, the Goods and Services Tax, is the tax added to most goods and services sold in India. A GST calculator does the sum for you in either direction: it adds GST to a price that is before tax, or it works backwards from a price that already includes GST to find the price before tax and the tax inside it.'),
            ('p', 'Take a price of ₹10,000 before GST. At 18% the GST is <b>' + _a_gst + '</b> and the price with GST is <b>' + _a_tot + '</b>. Going the other way, a bill of ₹11,800 that includes 18% GST is a price of <b>' + _r_net + '</b> plus <b>' + _r_gst + '</b> of tax. The calculator also shows how the tax splits between the central and state governments, which is what an invoice shows.'),
            ('note', 'The calculator applies the rate you enter. It does not know which rate belongs to your product or service; that comes from the official rate notification and your invoice.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the GST Calculator', blocks=[
            ('steps', [('Choose what you enter', 'Pick “Price before GST” if the amount is the base price and GST is still to be added. Pick “Price with GST” if the amount is what you paid, tax included.'),
                       ('Enter the amount', 'Type the amount or drag the slider, from ₹100 up to ₹1 crore.'),
                       ('Set the GST rate', 'Use the rate that applies, from 0% to 40% in steps of 0.5. Common rates are in the table further down.'),
                       ('Read the breakdown', 'See the price before GST, the CGST and the SGST or UTGST, the total GST and the price with GST. On a sale between states, read the total GST as IGST.')])]),
        dict(id='formula', nav='GST formula', h2='GST Formula: How to Calculate GST', blocks=[
            ('p', 'To add GST, multiply the price before GST by the rate. To take GST out, divide the price that includes it by one plus the rate:'),
            ('formula', 'GST = Price before GST × Rate ÷ 100 &nbsp;&nbsp;&nbsp; Price with GST = Price before GST + GST'),
            ('formula', 'Price before GST = Price with GST ÷ ( 1 + Rate ÷ 100 ) &nbsp;&nbsp;&nbsp; GST = Price with GST − Price before GST'),
            ('p', 'Worked out, to add: ₹10,000 × 18 ÷ 100 = <b>' + _a_gst + '</b>, so the price with GST is ₹10,000 + ' + _a_gst + ' = <b>' + _a_tot + '</b>.'),
            ('p', 'Worked out, to remove: ₹11,800 ÷ 1.18 = <b>' + _r_net + '</b>, so the GST inside the bill is ₹11,800 − ' + _r_net + ' = <b>' + _r_gst + '</b>.'),
            ('p', 'The tax is the same ' + _a_gst + ' both ways. What changes is the number you start from, and that is the one thing people most often get wrong, as the section on common mistakes shows.')]),
        dict(id='add-table', nav='Add GST', h2='GST and Total Price on Common Amounts', blocks=[
            ('p', 'The GST, and then the price with GST, on some round prices before GST, at the three rates most often quoted. Find your amount, or add up two rows for a bigger one.'),
            ('matrix', matrix(GS, [(inr(a), {'amt': a}) for a in (1000, 5000, 10000, 50000, 100000, 500000)], [(f'{r}% GST', {'rate': r}) for r in (5, 18, 40)], lambda s, o: gst_add(s, o, 3), 'Price before GST', 'GST to add to a price, at 5, 18 and 40 percent')),
            ('matrix', matrix(GS, [(inr(a), {'amt': a}) for a in (1000, 5000, 10000, 50000, 100000, 500000)], [(f'{r}% GST', {'rate': r}) for r in (5, 18, 40)], lambda s, o: gst_add(s, o, 4), 'Price before GST', 'Price with GST, at 5, 18 and 40 percent')),
            ('note', 'GST is a percentage, so the table scales: GST on ₹10,000 is ten times the GST on ₹1,000.')]),
        dict(id='remove-table', nav='Remove GST', h2='Price Before GST When the Bill Includes It', blocks=[
            ('p', 'A shop price or a bill is often GST-inclusive. The price before GST, and the GST inside it, for some round GST-inclusive amounts:'),
            ('matrix', matrix(GS, [(inr(a), {'amt': a}) for a in (1000, 5000, 10000, 50000, 100000, 500000)], [(f'{r}% GST', {'rate': r}) for r in (5, 18, 40)], lambda s, o: gst_rem(s, o, 0), 'Price with GST', 'Price before GST, when the price includes GST')),
            ('matrix', matrix(GS, [(inr(a), {'amt': a}) for a in (1000, 5000, 10000, 50000, 100000, 500000)], [(f'{r}% GST', {'rate': r}) for r in (5, 18, 40)], lambda s, o: gst_rem(s, o, 3), 'Price with GST', 'GST inside a price that includes it')),
            ('p', 'Notice that the GST inside a ₹10,000 bill at 18% is not ₹1,800. It is ' + tool(GS, 3, mode='remove', amt=10000, rate=18) + ', because the ₹10,000 already contains the tax and the rate applies to the smaller price before it.')]),
        dict(id='rates', nav='GST rates', h2='GST Rates in India', blocks=[
            ('p', 'GST has had rates of 0%, 5%, 18% and 40% since 22 September 2025, when the GST Council cut the earlier 5%, 12%, 18% and 28% slabs to two main rates, 5% and 18%, and kept a 40% rate for sin goods and select luxury goods. A bill dated before that day can still show the older rates. Some items, gold for example, have their own special rates.'),
            ('p', 'The same ₹10,000 price before GST, at each rate:'),
            ('table', 'GST on a price of ten thousand rupees at each rate', ['GST rate', 'GST', 'Price with GST', 'GST as a share of the price with GST'],
             [[f'{r}%', tool(GS, 3, mode='add', amt=10000, rate=r), tool(GS, 4, mode='add', amt=10000, rate=r), share_of_price(r)] for r in (0, 5, 18, 40)], False),
            ('p', 'The last column is a useful check on a bill. At 18%, the tax is ' + share_of_price(18) + ' of what you pay, not 18%.'),
            ('note', 'Which rate applies depends on the item, its HSN code for goods or SAC code for services, and the notification in force on the date of supply. Rates can change; check the current rules and the rate on your invoice.')]),
        dict(id='split', nav='CGST, SGST and IGST', h2='CGST, SGST, UTGST and IGST: How the GST Splits', blocks=[
            ('p', 'GST is collected as one tax but shared between governments. On a sale within one state, half goes to the central government as CGST and half to the state as SGST, or to a union territory as UTGST. On a sale from one state to another, the whole amount is charged as IGST, which the system then shares. The total is the same either way.'),
            ('p', 'For a price before GST of ₹50,000 at 18%, the total GST is ' + _s_i + ': ' + _s_c + ' CGST and ' + _s_c + ' SGST or UTGST within a state, or ' + _s_i + ' IGST between states.'),
            ('table', 'How the GST splits on a price of fifty thousand rupees', ['GST rate', 'CGST', 'SGST or UTGST', 'Or IGST between states'],
             [[f'{r}%', tool(GS, 1, mode='add', amt=50000, rate=r), tool(GS, 2, mode='add', amt=50000, rate=r), tool(GS, 3, mode='add', amt=50000, rate=r)] for r in (5, 18, 40)], False),
            ('note', 'Whether a sale is within a state or between states is decided by the place of supply, not just by where the buyer lives. Your invoice shows which applies.')]),
        dict(id='invoice', nav='Bill with several rates', h2='GST on a Bill With More Than One Rate', blocks=[
            ('p', 'A single bill can carry items at different rates. Work out each line on its own, then add up. Here is a bill of three items, each at a different rate, with every line worked out by the calculator:'),
            ('table', 'GST on a bill with items at 5, 18 and 40 percent', ['Item', 'Price before GST', 'Rate', 'GST', 'With GST'], _inv_rows, False),
            ('p', 'The bill’s average rate is ' + E.pct(_inv_eff) + ' of the price before GST, which is a blend of the three. So never apply a single rate to a mixed bill; add the lines.')]),
        dict(id='mistakes', nav='Common mistakes', h2='Common Mistakes When Working Out GST', blocks=[
            ('h3', 'Taking the percentage off the total'),
            ('p', 'To remove 18% GST from ₹11,800, many people subtract 18% of ₹11,800, which gives ' + inr2(_wrong) + '. The correct price before GST is ' + _r_net + ', so the shortcut is out by ' + inr2(_wrong_gap) + '. The error grows with the rate:'),
            ('table', 'Taking the percentage off a price that includes GST, against dividing by one plus the rate', ['GST rate', 'Price with GST', 'Wrong: subtract the rate', 'Right: divide by 1 + rate', 'Out by'],
             [[f'{r}%', inr(10000), inr2(10000 * (1 - r / 100)), tool(GS, 0, mode='remove', amt=10000, rate=r), inr2(abs(10000 * (1 - r / 100) - run(GS, mode='remove', amt=10000, rate=r)['head']))] for r in (5, 18, 40)], False),
            ('ul', ['<b>Using the wrong rate.</b> The rate depends on the item and the date. Do not carry one rate over from another product.',
                    '<b>Using an old rate.</b> A bill from before 22 September 2025 can show a rate that no longer applies to new sales.',
                    '<b>Mixing the two modes.</b> Check whether the price you start with includes GST before you choose a mode.',
                    '<b>Ignoring discounts.</b> The tax is generally worked out on the price after a discount shown on the invoice. Check the current rules for your case.',
                    '<b>Expecting a rounded bill.</b> The calculator shows paise. A seller may round the final bill to the rupee.'])]),
        dict(id='who-uses', nav='Who uses it', h2='Who Uses a GST Calculator?', blocks=[
            ('features', [('person', 'Shoppers and buyers', 'To see how much of a price is tax, to check that a bill adds up, or to compare a GST-inclusive price with a quote that is before GST.'),
                          ('apartment', 'Small businesses and freelancers', 'To price a product or an invoice, and to show the GST as a separate line. A registered business can generally claim credit for GST paid on business purchases; ask your accountant how.'),
                          ('account_balance_wallet', 'Investors and traders', 'Charges for services, brokerage among them, can carry GST too. See the ' + lk('brokerage-calculator') + ' for every charge on a trade.'),
                          ('newspaper', 'Salaried people', 'To compare quotes for a service, or to check the tax inside a bill you want to claim back from an employer. For your own income tax, use the ' + lk('income-tax-calculator') + '.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the GST Calculator Leaves Out', blocks=[
            ('ul', ['<b>Which rate applies.</b> You enter the rate; the calculator does not look up your product or service.',
                    '<b>Cess and other levies.</b> A cess or another charge on some goods is not included.',
                    '<b>Input tax credit.</b> Credit a business may claim on its purchases is not worked out.',
                    '<b>Rounding rules.</b> The calculator shows paise; an invoice may round differently.',
                    '<b>Registration and filing.</b> Whether you must register, and when to file, are not covered. Check the current rules or ask a tax professional.'])]),
    ],
    faqs=[
        ('How do I calculate GST on a price?', 'Multiply the price before GST by the rate and divide by 100. On ₹10,000 at 18%, the GST is ' + _a_gst + ' and the price with GST is ' + _a_tot + '. Choose “Price before GST” in the calculator and it shows the CGST, SGST and total.'),
        ('How do I remove GST from a price that includes it?', 'Divide the GST-inclusive price by one plus the rate. ₹11,800 at 18% gives ' + _r_net + ' before GST, with ' + _r_gst + ' of GST inside. Choose “Price with GST” in the calculator to do this for any amount and rate.'),
        ('How do I calculate 18% GST on an amount?', 'Multiply by 0.18 for the GST, or by 1.18 for the price with GST. On ₹10,000 that is ' + _a_gst + ' of GST and ' + _a_tot + ' in all. To remove 18% from a price that includes it, divide by 1.18 instead.'),
        ('How do I calculate 5% GST?', 'Multiply the price before GST by 0.05 for the GST, or by 1.05 for the total. On ₹10,000 the GST is ' + _five['tool'][3][1] + ' and the total ' + _five['tool'][4][1] + '. To take 5% out of a bill that includes it, divide by 1.05.'),
        ('What are the GST rates in India now?', 'Since 22 September 2025 the rates are 0%, 5%, 18% and 40%, after the GST Council cut the earlier 5%, 12%, 18% and 28% slabs to 5% and 18%, with 40% on sin and select luxury goods. Some items have special rates. Check the official notification for yours.'),
        ('What is the difference between CGST, SGST and IGST?', 'CGST is the central government’s half of GST on a sale within a state, and SGST is the state’s half. IGST is the whole tax charged on a sale between states. The total is the same either way; only the way it is shared differs.'),
        ('What is UTGST?', 'UTGST is the union territory’s share of GST, charged in place of SGST on a sale within a union territory. It is equal to the central half, so on an 18% bill, UTGST is 9% and CGST is 9%. The calculator labels it together with SGST.'),
        ('When is IGST charged instead of CGST and SGST?', 'IGST is generally charged when the place of supply is in a different state from the supplier, and on imports. Within a state the tax splits into CGST and SGST. Your invoice shows which applies; the place of supply rules can be technical.'),
        ('Why does subtracting 18% not give the price before GST?', 'Because the 18% was charged on the smaller price before GST, not on the total. Taking 18% off ₹11,800 gives ' + inr2(_wrong) + ' instead of ' + _r_net + '. Divide by 1.18 instead, as the calculator does.'),
        ('What GST rate should I use for gold or other special items?', 'Use the rate in the official notification for that item. Gold and some other goods have their own special rates, separate from the main slabs. The calculator takes any rate from 0% to 40%, so enter the one that applies. Check the current rules.'),
        ('Is GST charged on brokerage and other financial charges?', 'Fees for services, including broking, are generally subject to GST, which your contract note or invoice shows as a separate line. Check the rate charged on yours. The ' + lk('brokerage-calculator') + ' shows how the charges on a trade add up.'),
        ('Can I claim input tax credit on the GST I pay?', 'A registered business can generally claim credit for GST paid on purchases used for business, subject to conditions. A consumer buying for personal use cannot. The rules are detailed, so check the current rules or ask a tax professional.'),
        ('Is GST worked out before or after a discount?', 'GST is generally charged on the price after a discount that is shown on the invoice at the time of the sale. Discounts given later may be treated differently. Check the current rules for your case or ask your accountant.'),
        ('Why does my bill differ by a few paise from the calculator?', 'The calculator shows the exact figure to the paise. A seller’s billing software may round each line or the whole bill to the nearest rupee. A small difference is usually rounding, but ask the seller if the gap is large.'),
    ])

# ================================================================ HRA
def three(sal, hra, rent, city):
    """The three limits, in rupees a year, worked out from the rule; checked against the calculator so a table and the tool cannot disagree."""
    S, H, R = sal * 12, hra * 12, rent * 12
    a, b, c = H, max(R - .1 * S, 0), (.5 if city == 'metro' else .4) * S
    assert abs(min(a, b, c) - run(HR, sal=sal, hra=hra, rent=rent, city=city)['head']) < 1e-6
    return a, b, c


def binding(sal, hra, rent, city):
    a, b, c = three(sal, hra, rent, city)
    names = ['HRA you receive', 'Rent minus 10% of salary', ('50%' if city == 'metro' else '40%') + ' of salary']
    m = min(a, b, c)
    return ' and '.join(n for n, x in zip(names, (a, b, c)) if abs(x - m) < 1e-6)


def hra_cell(slug, o): return inr(val(slug, **o))


_h = run(HR, sal=50000, hra=20000, rent=18000, city='metro')
_ha, _hb, _hc, _hex, _htx = [t[1] for t in _h['tool']]
_hmo = _h['x']['mex']
_ho = run(HR, sal=50000, hra=20000, rent=18000, city='other')
_ho_c, _ho_ex = _ho['tool'][2][1], _ho['tool'][3][1]
_cases = [('Rent is low', 50000, 20000, 10000), ('HRA is low', 50000, 8000, 25000), ('Salary is low, rent is high', 20000, 15000, 20000)]
_case_rows = []
for _n, _sl, _hr, _rn in _cases:
    _x = run(HR, sal=_sl, hra=_hr, rent=_rn, city='metro')['tool']
    _case_rows.append([f'{_n}: salary {inr(_sl)}, HRA {inr(_hr)}, rent {inr(_rn)} a month', _x[0][1], _x[1][1], _x[2][1], '<b>' + _x[3][1] + '</b>', binding(_sl, _hr, _rn, 'metro')])
_hsal = (30000, 40000, 50000, 60000)
_city_rows = [[inr(s) + ' a month', hra_cell(HR, dict(sal=s, hra=20000, rent=20000, city='metro')), hra_cell(HR, dict(sal=s, hra=20000, rent=20000, city='other'))] for s in _hsal]
_new_taxable = inr(20000 * 12)

PAGES[HR] = dict(
    title='HRA Calculator: Calculate HRA Exemption | Indiabulls',
    desc='Free HRA calculator: enter basic salary with DA, HRA and rent to see tax-exempt and taxable HRA, with the three limits and tables for metros and other cities.',
    h1='HRA Calculator', tail='Tax-Exempt House Rent Allowance',
    lead='Use this HRA calculator to find how much of your house rent allowance is tax-exempt under the old tax regime. Enter your monthly basic salary with DA, your HRA and your rent, and choose your city.',
    family=FAMILY,
    more=['income-tax-calculator', 'home-loan-emi-calculator', 'gratuity-calculator', 'epf-calculator', 'ppf-calculator', 'nps-calculator'],
    cta='Start investing',
    note='Estimates only, for the old tax regime; the HRA exemption is not available in the new regime. The calculator uses whole-year amounts and your entered figures; proof, your employer’s treatment and the current rules decide your actual exemption. Consult a tax professional.',
    sections=[
        dict(id='what-is', nav='What is an HRA calculator', h2='What Is an HRA Calculator?', blocks=[
            ('p', 'House rent allowance, or HRA, is a part of the salary that many employers pay to cover rent. If you pay rent, part or all of that allowance can be exempt from income tax. An HRA calculator finds the exempt part for a year, and so also the part that stays taxable, from your salary, your HRA, your rent and the city you live in.'),
            ('p', 'On a basic salary of ₹50,000 a month, HRA of ₹20,000 and rent of ₹18,000 in a metro, the exempt HRA is <b>' + _hex + '</b> a year, or <b>' + _hmo + '</b> a month. The other <b>' + _htx + '</b> is taxable. The next sections show where that figure comes from.'),
            ('note', 'The HRA exemption belongs to the old tax regime. It is not available in the new tax regime. For which regime suits you, try the ' + lk('income-tax-calculator') + ' and consult a tax professional.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the HRA Calculator', blocks=[
            ('steps', [('Enter your basic salary with DA', 'The monthly basic salary plus dearness allowance, from your payslip. This is the “salary” the HRA rule uses.'),
                       ('Enter the HRA you receive', 'The monthly HRA paid by your employer, shown on your payslip.'),
                       ('Enter the rent you pay', 'The monthly rent you actually pay for the home you live in.'),
                       ('Choose your city', 'Pick “Metro city” or “Other city”. The metro list is in the next sections.'),
                       ('Read the three limits', 'The calculator shows each limit, the exempt HRA (the least of the three) and the taxable HRA.')])]),
        dict(id='formula', nav='HRA formula', h2='HRA Exemption Formula: The Three Limits', blocks=[
            ('p', 'The exempt HRA for a year is the least of three amounts. Salary here means basic salary plus dearness allowance:'),
            ('ul', ['<b>(a)</b> The HRA you actually receive in the year.', '<b>(b)</b> The rent you pay in the year, minus 10% of your salary.', '<b>(c)</b> 50% of your salary if you live in a metro, or 40% of your salary in any other city.']),
            ('formula', 'Exempt HRA = least of ( HRA received , Rent paid − 10% of salary , 50% or 40% of salary )'),
            ('p', 'Worked out for a salary of ₹50,000 a month, HRA of ₹20,000, rent of ₹18,000, in a metro (yearly figures):'),
            ('ul', ['(a) HRA received: ₹20,000 × 12 = <b>' + _ha + '</b>', '(b) Rent minus 10% of salary: ₹18,000 × 12 − 10% of ₹50,000 × 12 = <b>' + _hb + '</b>', '(c) 50% of salary: 50% of ₹50,000 × 12 = <b>' + _hc + '</b>']),
            ('p', 'The least of the three is (b), so the exempt HRA is <b>' + _hex + '</b> and the taxable HRA is ' + _ha + ' − ' + _hex + ' = <b>' + _htx + '</b>.'),
            ('p', 'If the same person lived in a city that is not a metro, limit (c) would be 40% of salary, ' + _ho_c + ', which is still above (b), so the exempt HRA would stay at ' + _ho_ex + '. The city matters only when limit (c) is the lowest, as the later table shows.')]),
        dict(id='cities', nav='Metro and other cities', h2='Metro Cities and Other Cities for HRA', blocks=[
            ('p', 'Under the Income-tax Rules, 2026, effective 1 April 2026, the 50% rate applies to eight cities: Mumbai, Delhi, Kolkata, Chennai, Bengaluru, Hyderabad, Pune and Ahmedabad. Every other city gets 40%. Articles written before this change may show a shorter list, so check the date of what you read, and check the current rules.'),
            ('p', 'The city that counts is the city where you live and pay rent, not necessarily where your office is. Here is the exempt HRA for the same HRA and rent as the salary changes, in a metro and in another city, with HRA of ₹20,000 and rent of ₹20,000 a month:'),
            ('table', 'Exempt HRA in a year, metro and other city, HRA and rent of twenty thousand rupees a month', ['Basic salary with DA', 'Metro city', 'Other city'], _city_rows, False),
            ('note', 'A higher metro percentage only helps when limit (c) is the one holding your exemption down, which happens when your salary is low next to your rent and HRA.')]),
        dict(id='metro-table', nav='Exemption table: metro', h2='Exempt HRA in a Metro: Salary and Rent', blocks=[
            ('p', 'The yearly exempt HRA in a metro city for different monthly salaries (basic with DA) and rents. For each row, the HRA you receive is taken as half of the salary, so you can read the effect of salary and rent on their own.'),
            ('matrix', matrix(HR, [(inr(s) + ' a month', {'sal': s, 'hra': s // 2, 'city': 'metro'}) for s in (25000, 40000, 60000, 80000, 100000)], [(inr(r) + ' rent', {'rent': r}) for r in (10000, 15000, 20000, 30000, 40000)], hra_cell, 'Salary', 'Exempt HRA in a year in a metro city, with HRA at half of salary')),
            ('note', 'Read across a row: the exemption rises with the rent until it reaches a cap, the HRA you receive or 50% of salary. A zero means the rent is no more than 10% of the salary, so limit (b) is nil.')]),
        dict(id='other-table', nav='Exemption table: other cities', h2='Exempt HRA in Other Cities: Salary and Rent', blocks=[
            ('p', 'The same table for a city that is not on the metro list, with the 40% limit in place of 50%, and the HRA you receive again half of the salary:'),
            ('matrix', matrix(HR, [(inr(s) + ' a month', {'sal': s, 'hra': s // 2, 'city': 'other'}) for s in (25000, 40000, 60000, 80000, 100000)], [(inr(r) + ' rent', {'rent': r}) for r in (10000, 15000, 20000, 30000, 40000)], hra_cell, 'Salary', 'Exempt HRA in a year in another city, with HRA at half of salary')),
            ('p', 'Compare the two tables cell by cell. They match wherever rent minus 10% of salary is the lowest limit, and differ only where the percentage of salary is the limit that applies, which is where the rent is high.')]),
        dict(id='which-limit', nav='Which limit applies', h2='Which of the Three Limits Holds Your Exemption Down', blocks=[
            ('p', 'It helps to know which limit applies, because that is the one to look at if you want to understand the figure. Three people in a metro city, each with a different limit as the lowest:'),
            ('table', 'The three limits for three people in a metro city, in rupees a year', ['Case', '(a) HRA received', '(b) Rent minus 10% of salary', '(c) 50% of salary', 'Exempt HRA', 'Limit that applied'], _case_rows, True),
            ('ul', ['If the limit is <b>(a)</b>, you already get less HRA than the rule would allow. More HRA from the employer would raise your exemption, up to the next limit.',
                    'If the limit is <b>(b)</b>, your rent decides the figure. Paying more rent raises the exemption, until (a) or (c) takes over.',
                    'If the limit is <b>(c)</b>, your salary decides the figure, and the city matters because it sets 50% or 40%.']),
            ('note', 'Changing how your pay is split between basic and allowances changes the limits. Ask your employer or a tax professional before you change anything.')]),
        dict(id='who-can-claim', nav='Who can claim HRA', h2='Who Can Claim HRA, and What You Need', blocks=[
            ('ul', ['<b>You must get HRA.</b> The exemption applies to the HRA your employer pays you. If your salary has no HRA, this exemption does not apply. A separate deduction for rent exists for some people who get no HRA; check the current rules.',
                    '<b>You must pay rent.</b> No rent, no exemption. The rent must be for the home you live in.',
                    '<b>You must be in the old regime.</b> The HRA exemption is not available in the new tax regime.',
                    '<b>Rent to a family member.</b> Rent paid to a parent, for example, can be accepted if it is genuine and the owner declares it as income. Take advice, because the proof and the tax effect on the owner matter.',
                    '<b>Part of a year.</b> If your rent, HRA or city changed during the year, the figures are worked out for each period and added. The calculator takes one set of monthly figures.']),
            ('h3', 'Documents and the landlord’s PAN'),
            ('p', 'Employers usually ask for proof that you pay rent: a rent agreement, rent receipts, and often the landlord’s name and address. Above a certain yearly rent, the landlord’s PAN is generally needed as well. The level is set in the rules and can change, so check the current rules, and ask your employer what it needs and by when. Paying by bank transfer leaves a record that helps.'),
            ('p', 'If you did not claim HRA through your employer, you may still be able to claim it when you file your tax return, if you can show the proof. Ask a tax professional.')]),
        dict(id='home-loan', nav='HRA and home loan', h2='HRA vs Home Loan Benefit: How They Fit Together', blocks=[
            ('p', 'Renting and owning get different tax treatment, and some people have both: they own a home in one city and rent in another. In general terms:'),
            ('cards3', [('home', 'If you rent', 'You may be able to claim HRA, if you get it in your salary, pay rent and are in the old regime.'),
                        ('apartment', 'If you own and live in your home', 'You do not pay rent, so there is no HRA exemption. The home loan interest may qualify for a deduction, with a ceiling, in the old regime. Check the current rules.'),
                        ('info', 'If you own one home and rent another', 'You may be able to claim both, for example if you work in a city away from the home you own. The rules have conditions; take advice.')]),
            ('p', 'Which gives the larger tax saving depends on your income, your tax slab and your regime. Compare the old regime, with HRA and loan interest, against the new regime in the ' + lk('income-tax-calculator') + ', and size a loan with the ' + lk('home-loan-emi-calculator') + '. This is general information, not tax advice.')]),
        dict(id='regime', nav='HRA in the new regime', h2='HRA and the New Tax Regime', blocks=[
            ('p', 'In the new tax regime there is no HRA exemption: the whole HRA is added to your income and taxed. For a person with HRA of ₹20,000 a month, that is ' + _new_taxable + ' a year that is taxable in full. In the old regime, part of it could be exempt, but then the old regime’s slab rates apply instead.'),
            ('p', 'So the exempt HRA from this calculator is one input to the choice, not the whole answer. The old regime lets you claim HRA and other deductions, such as those on investments, insurance and home loan interest. Add them up, enter them in the old regime deductions box of the ' + lk('income-tax-calculator') + ', and see which regime leaves you with less tax. If you are unsure, ask a tax professional.')]),
        dict(id='mistakes', nav='Points to know', h2='Common Mistakes When Claiming HRA', blocks=[
            ('ul', ['<b>Using the full salary.</b> The rule uses basic salary plus dearness allowance, not the total pay. Check with your employer which pay components count.',
                    '<b>Forgetting the 10% of salary.</b> Limit (b) is rent minus 10% of salary, not the whole rent.',
                    '<b>Using the wrong city.</b> The 50% rate is for the eight metros in the rules; other cities, including large ones not on the list, get 40%.',
                    '<b>Claiming without paying rent.</b> The exemption needs rent that you actually paid, with proof.',
                    '<b>Claiming in the new regime.</b> HRA exemption is not available there. If you move to the new regime, the full HRA is taxable.',
                    '<b>Missing the landlord’s PAN.</b> If the rent crosses the level in the rules, your employer may need the PAN.',
                    '<b>Ignoring a change in the year.</b> A new job, a new city or a change in rent means the figures are worked out in parts.'])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the HRA Calculator Leaves Out', blocks=[
            ('ul', ['<b>Your total tax.</b> The calculator finds the exempt HRA only; it does not work out your tax. Use the ' + lk('income-tax-calculator') + '.',
                    '<b>Salary components.</b> It uses the basic salary plus DA you enter. If your employer’s definition has more or less in it, your figure will differ.',
                    '<b>Part-year and changing figures.</b> It takes one set of monthly figures for the whole year.',
                    '<b>Proof and conditions.</b> Rent proof, the landlord’s PAN and your employer’s deadlines decide what you can claim.',
                    '<b>Rule changes.</b> The metro list and the limits can change. Check the current rules and consult a tax professional.'])]),
    ],
    faqs=[
        ('How is HRA exemption calculated?', 'The exempt HRA for a year is the least of three amounts: the HRA you receive, your rent minus 10% of basic salary plus DA, and 50% of that salary in a metro or 40% elsewhere. The part not exempt is taxable. The calculator shows all three.'),
        ('Is HRA exemption available in the new tax regime?', 'No. The HRA exemption is available only in the old tax regime. In the new regime, the full HRA is added to your income and taxed. Compare the two regimes in the ' + lk('income-tax-calculator') + ' and ask a tax professional.'),
        ('Which cities are metro cities for HRA?', 'Under the Income-tax Rules, 2026, effective 1 April 2026, the 50% rate applies to Mumbai, Delhi, Kolkata, Chennai, Bengaluru, Hyderabad, Pune and Ahmedabad. All other cities get 40%. Check the current rules, as lists can change.'),
        ('What salary is used to calculate HRA exemption?', 'The calculator uses basic salary plus dearness allowance, as shown on your payslip. Other allowances are normally left out, and some employers’ definitions differ. Check with your employer or a tax professional which components count for you.'),
        ('What is the 10% of salary rule in HRA?', 'One of the three limits is the rent you pay minus 10% of your salary. If your rent is no more than 10% of salary, that limit is nil and so is the exemption. Rent above that level counts toward the exemption.'),
        ('Can I claim HRA if I pay rent to my parents?', 'It can be allowed if the rent is genuine, paid to them and supported by an agreement and bank transfers, and they declare it as income. The rules and the tax effect on them matter, so take advice before you claim.'),
        ('What documents do I need to claim HRA?', 'Usually a rent agreement or rent receipts, proof of payment such as bank transfers, and your landlord’s name and address. Above a certain rent, the landlord’s PAN is generally needed. Ask your employer what it needs and by when.'),
        ('Do I need the landlord’s PAN for HRA?', 'Generally, when the yearly rent crosses a level set in the rules, the landlord’s PAN is needed. The level can change, so check the current rules and ask your employer. Below it, the landlord’s name and address may be enough.'),
        ('Can I claim both HRA and home loan benefits?', 'In some cases, for example when you own a home in one city and rent in another because you work there. Conditions apply and the home loan benefits differ by regime. Check the current rules or consult a tax professional.'),
        ('What if I do not receive HRA in my salary?', 'The HRA exemption needs HRA from your employer, so it does not apply. A separate deduction for rent exists for some people who get no HRA, subject to conditions and the regime. Check the current rules or ask a tax professional.'),
        ('What happens to the HRA that is not exempt?', 'It is taxable and added to your income, taxed at your slab rate. In the example above, ' + _htx + ' of the ' + _ha + ' HRA is taxable. Use the ' + lk('income-tax-calculator') + ' to see the effect on your tax.'),
        ('Can I calculate HRA exemption monthly?', 'Yes. The exemption is worked out for the year, so divide by 12 for a monthly figure. In the example above it is ' + _hmo + ' a month. If your rent, HRA or city changed during the year, work out each period separately.'),
        ('Is the metro percentage based on where I work or where I live?', 'It is based on the city in which you live and pay rent, which is usually where you work. Rent paid for a home in a metro counts at 50% of salary; a home elsewhere at 40%. Ask your employer if your case is unusual.'),
    ])

# ================================================================ Gratuity
def gr(sal, yrs, cov='act'): return val(GR, sal=sal, yrs=yrs, cov=cov)


def gcell(slug, o): return inr(val(slug, **o))


_g = run(GR, sal=50000, yrs=10, cov='act')
_g_per, _g_tot = _g['tool'][2][1], _g['tool'][3][1]
_gn = run(GR, sal=50000, yrs=10, cov='no')
_gn_per, _gn_tot = _gn['tool'][2][1], _gn['tool'][3][1]
_g5 = inr(gr(50000, 5))
_ratio = gr(50000, 10) / gr(50000, 10, 'no')
_up = gr(55000, 10) - gr(50000, 10)
_cov_rows = [[f'{y} years', inr(gr(50000, y)), inr(gr(50000, y, 'no')), inr(gr(50000, y) - gr(50000, y, 'no'))] for y in (5, 10, 15, 20, 25, 30)]
_yrs_rows = [['7 years 3 months', '7', inr(gr(50000, 7))], ['7 years 8 months', '7 (completed years), or 8 if the part year is rounded up', inr(gr(50000, 7)) + ' or ' + inr(gr(50000, 8))], ['10 years exactly', '10', inr(gr(50000, 10))]]
_lakh20 = [[inr(s) + ' a month', str(math.ceil(2000000 / (s * 15 / 26))) + ' years'] for s in (100000, 150000, 200000, 300000)]
_g_sal = (30000, 50000, 75000, 100000, 150000)

PAGES[GR] = dict(
    title='Gratuity Calculator: Calculate Gratuity Online | Indiabulls',
    desc='Free gratuity calculator: enter your last drawn basic with DA and years of service to see your gratuity, with the formula, tables and tax rules explained.',
    h1='Gratuity Calculator', tail='Gratuity from Salary and Service',
    lead='Use this gratuity calculator to estimate the gratuity you could receive when you leave a job. Enter your last drawn basic salary with DA, your completed years of service, and whether the Payment of Gratuity Act covers you.',
    family=FAMILY,
    more=['income-tax-calculator', 'epf-calculator', 'nps-calculator', 'retirement-calculator', 'fd-calculator', 'sip-calculator'],
    cta='Start investing',
    note='Estimates only. The calculator counts completed years you enter and applies no ceiling. Eligibility, the part-year rule, the amount actually payable and the tax-free limit depend on the law and on your employer’s terms. Check the current rules and consult a professional.',
    sections=[
        dict(id='what-is', nav='What is gratuity', h2='What Is Gratuity, and What Does a Gratuity Calculator Do?', blocks=[
            ('p', 'Gratuity is a lump sum an employer pays an employee as thanks for long service, usually when the employee leaves through retirement, resignation, or on death or disablement. The Payment of Gratuity Act sets the rules for the employees it covers. A gratuity calculator turns your last drawn salary and your years of service into the amount.'),
            ('p', 'For a last drawn basic salary with DA of ₹50,000 a month and 10 years of service, the gratuity under the Act’s formula is <b>' + _g_tot + '</b>: ' + _g_per + ' for each year of service. If the Act does not cover you, the same figures give <b>' + _gn_tot + '</b>.'),
            ('note', 'The calculator is an estimate. The amount your employer pays depends on the law, your employer’s own policy and how your service is counted.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Gratuity Calculator', blocks=[
            ('steps', [('Choose your cover', 'Pick “Covered” if the Payment of Gratuity Act applies to your employer, “Not covered” if it does not. Your offer letter or HR can tell you.'),
                       ('Enter your last drawn salary', 'The monthly basic salary plus dearness allowance you were paid last, not the total pay.'),
                       ('Enter your years of service', 'The number of completed years, from 1 to 50. For a part year, see the section on how years are counted.'),
                       ('Read the result', 'See the gratuity for each year of service and the total gratuity.')])]),
        dict(id='formula', nav='Gratuity formula', h2='Gratuity Formula: How to Calculate Gratuity', blocks=[
            ('p', 'Gratuity is 15 days of salary for every completed year of service. The month is taken as 26 days if the Act covers you, and 30 days if it does not:'),
            ('formula', 'Gratuity = Last drawn salary × 15 ÷ 26 × Years of service &nbsp;&nbsp;&nbsp; (covered by the Act)'),
            ('formula', 'Gratuity = Last drawn salary × 15 ÷ 30 × Years of service &nbsp;&nbsp;&nbsp; (not covered)'),
            ('p', 'Here, salary means the last drawn basic salary plus dearness allowance for a month. Worked out for ₹50,000 and 10 years, covered: ₹50,000 × 15 ÷ 26 = <b>' + _g_per + '</b> for each year, and ' + _g_per + ' × 10 = <b>' + _g_tot + '</b>.'),
            ('p', 'Not covered: ₹50,000 × 15 ÷ 30 = <b>' + _gn_per + '</b> for each year, and ' + _gn_per + ' × 10 = <b>' + _gn_tot + '</b>.'),
            ('p', 'The 26 comes from counting a month as 26 working days; the 30 counts a full calendar month. The Act’s divisor is smaller, so a day’s pay is worth more and the gratuity is larger.')]),
        dict(id='table', nav='Gratuity table', h2='Gratuity by Salary and Years of Service', blocks=[
            ('p', 'The gratuity for employees covered by the Payment of Gratuity Act, from the last drawn basic salary with DA and the completed years of service:'),
            ('matrix', matrix(GR, [(inr(s) + ' a month', {'sal': s, 'cov': 'act'}) for s in _g_sal], [(f'{y} years', {'yrs': y}) for y in (5, 10, 15, 20, 30)], gcell, 'Last drawn salary', 'Gratuity by last drawn salary and years of service, for employees covered by the Act')),
            ('note', 'The amount rises in proportion to both: double the years or double the salary and you double the gratuity. The calculator applies no ceiling; see the tax section for the tax-free limit.')]),
        dict(id='covered', nav='Covered vs not covered', h2='Gratuity: Covered by the Act vs Not Covered', blocks=[
            ('p', 'The Act applies to establishments above a size set in the law, so some employees are covered and some are not. Those who are not may still get a gratuity under their employer’s own policy, and the usual way to work it out is on a 30-day month. For a last drawn salary of ₹50,000 a month:'),
            ('table', 'Gratuity for a covered and a not covered employee, at fifty thousand rupees a month', ['Years of service', 'Covered (15 ÷ 26)', 'Not covered (15 ÷ 30)', 'Difference'], _cov_rows, False),
            ('p', 'The covered amount is ' + f'{_ratio:.3f}' + ' times the other at every length of service, because 30 ÷ 26 is the same whatever the years or the salary.'),
            ('note', 'Whether you are covered depends on the law and on your employer. Check your offer letter, your gratuity policy or ask HR.')]),
        dict(id='eligibility', nav='Eligibility', h2='Who Is Eligible for Gratuity?', blocks=[
            ('p', 'The usual rule is that gratuity is payable to a covered employee who has completed five years of continuous service with the employer. The usual exceptions are death or disablement of the employee, where gratuity can be payable even if the five years are not complete. Under the new labour codes, fixed-term employees can be eligible after one year of service. This is the usual rule only; check the current rules and your employer’s policy.'),
            ('ul', ['<b>When it is paid.</b> On leaving the job through retirement, resignation, superannuation, or death or disablement. The law sets a time limit by which the employer should pay; check the current rules.',
                    '<b>Continuous service.</b> Breaks that the law counts as service, such as authorised leave, usually do not interrupt it. Ask HR how yours is counted.',
                    '<b>Not the same as PF.</b> Provident fund is a separate saving. See the ' + lk('epf-calculator') + '.',
                    '<b>Part of the pay package.</b> Some employers include gratuity in the cost to company. Read your offer letter.'])]),
        dict(id='tax', nav='Tax on gratuity', h2='Tax on Gratuity: How It Is Treated', blocks=[
            ('p', 'In general terms, gratuity from a covered private-sector employer is tax-free up to the least of three amounts: the gratuity actually received, the amount worked out by the formula above, and an overall ceiling. The long-standing ceiling is ₹20 lakh. Any gratuity above the exempt amount is added to your income and taxed as salary. The treatment differs for government employees, and for employees not covered by the Act. Check the current rules and consult a tax professional.'),
            ('p', 'To see how far the formula takes you towards the ceiling, here are the years of service at which a covered employee’s gratuity reaches ₹20 lakh at different salaries:'),
            ('table', 'Years of service at which gratuity reaches twenty lakh rupees, for employees covered by the Act', ['Last drawn salary', 'Years to reach ₹20 lakh'], _lakh20, False),
            ('note', 'Gratuity is also treated differently when it is received in the middle of a career, and when an employer pays more than the formula. Ask a tax professional about your case.')]),
        dict(id='rounding', nav='How years are counted', h2='How Years of Service Are Counted', blocks=[
            ('p', 'The formula uses completed years. Under the usual rule for covered employees, a part of a year of more than six months is rounded up to the next full year when working out the amount. The calculator takes whole years, so if the rule applies to you, enter the rounded figure. Whether the rounding applies, and how a part year counts toward the five-year test, can depend on the facts and the employer, so ask HR and check the current rules.'),
            ('table', 'How a part year changes the gratuity at fifty thousand rupees a month', ['Service', 'Years to enter', 'Gratuity'], _yrs_rows, True),
            ('p', 'Count from the date of joining to the last working day. Your employer’s record of these dates is what is used, so check them before you leave.')]),
        dict(id='last-salary', nav='Why last salary matters', h2='Why the Last Drawn Salary Matters', blocks=[
            ('p', 'Gratuity uses your last drawn salary, not an average over the years. A raise just before you leave lifts the whole gratuity, because it applies to every year of service. A rise from ₹50,000 to ₹55,000 for an employee with 10 years adds <b>' + inr(_up) + '</b> to the gratuity.'),
            ('p', 'Equally, a drop in basic salary or a switch of pay into allowances shrinks it. Because only basic salary and DA count, a pay package with a small basic and a large allowance gives a smaller gratuity than the same total pay with a larger basic.')]),
        dict(id='mistakes', nav='Points to know', h2='Common Mistakes When Estimating Gratuity', blocks=[
            ('ul', ['<b>Using the total pay.</b> Only the basic salary and DA count, not allowances or bonus.',
                    '<b>Using an old salary.</b> The last drawn salary counts, not the salary when you joined.',
                    '<b>Choosing the wrong divisor.</b> 26 for covered employees and 30 for the rest. The difference is ' + f'{(_ratio - 1) * 100:.1f}' + '% of the amount.',
                    '<b>Counting years you have not completed.</b> A part year is handled by the rounding rule above, not entered as a fraction.',
                    '<b>Assuming it is all tax-free.</b> Above the exempt amount, tax applies. Check the current rules.',
                    '<b>Assuming a payout after any short stay.</b> The usual rule needs five years, with the exceptions above. Check your policy.'])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Gratuity Calculator Leaves Out', blocks=[
            ('ul', ['<b>Eligibility.</b> The calculator works out an amount; it does not check that you qualify.',
                    '<b>Part years.</b> It takes completed years you enter; the part-year rule is for you to apply.',
                    '<b>A ceiling.</b> The law and your employer’s terms can cap the amount. The calculator does not.',
                    '<b>Tax.</b> It shows the gratuity before tax. Use the ' + lk('income-tax-calculator') + ' to see the wider tax picture.',
                    '<b>Your employer’s policy.</b> A more generous policy, or one that includes gratuity in your pay, changes the amount. Check the current rules and consult a professional.'])]),
    ],
    faqs=[
        ('What is the gratuity formula?', 'For an employee covered by the Payment of Gratuity Act, gratuity is last drawn basic salary plus DA × 15 ÷ 26 × completed years of service. If not covered, the divisor is 30 instead of 26. The calculator applies whichever you choose.'),
        ('How is gratuity calculated for 5 years of service?', 'On ₹50,000 of last drawn basic with DA, covered by the Act, it is ₹50,000 × 15 ÷ 26 × 5, which is ' + _g5 + '. Change the salary or the cover in the calculator to see your own figure.'),
        ('Who is eligible for gratuity?', 'The usual rule is five years of continuous service with the employer, for an employee covered by the Payment of Gratuity Act. Under the new labour codes, fixed-term employees can be eligible after one year. Check the current rules and your employer’s policy.'),
        ('Is gratuity paid for less than 5 years of service?', 'The usual exception is death or disablement, where gratuity can be paid even if five years are not complete. Fixed-term employees can be eligible after one year under the new labour codes. Check the current rules and your terms.'),
        ('Why is 26 used in the gratuity formula?', 'The Act takes a month as 26 working days, so a day’s pay is salary ÷ 26, and 15 days of that is salary × 15 ÷ 26. For employees not covered, a 30-day month is used, so the figure is smaller.'),
        ('Which salary is used for gratuity?', 'The last drawn basic salary plus dearness allowance, for a month. Allowances, bonus and incentives are usually left out, though your employer’s terms can differ. Check your payslip to see which of your components count.'),
        ('Is gratuity taxable?', 'In general, gratuity from a covered private employer is exempt up to the least of the amount received, the formula amount and the ceiling, with the rest taxed as salary. The rules differ by type of employer. Consult a tax professional.'),
        ('What is the maximum tax-free gratuity?', 'The long-standing tax-free ceiling is ₹20 lakh. The exempt amount is also limited by the formula and by what you actually receive. This is the usual rule only, so check the current rules.'),
        ('How are years rounded for gratuity?', 'Under the usual rule for covered employees, a part of a year of more than six months counts as a full year when working out the amount. The calculator takes whole years, so enter the rounded figure. Check the current rules and ask HR.'),
        ('What if my employer is not covered by the Payment of Gratuity Act?', 'Your employer may still pay gratuity under its own policy, and the usual way is 15 days of salary on a 30-day month for each year. Choose “Not covered” in the calculator. Check your policy for the terms.'),
        ('When is gratuity paid after leaving a job?', 'It becomes payable when you leave through retirement, resignation, superannuation, or death or disablement. The law sets a time limit for the employer to pay, and interest can apply after it. Check the current rules and ask HR for your date.'),
        ('Is gratuity part of CTC?', 'Often, yes: many employers include a gratuity provision in the cost to company, so it is not extra to the pay on the offer. Others pay it on top. Your offer letter or salary structure says which applies to you.'),
        ('Does a pay rise just before I leave increase my gratuity?', 'Yes, because gratuity uses the last drawn salary and applies it to all your years. A rise from ₹50,000 to ₹55,000 adds ' + inr(_up) + ' at 10 years of service. Check that the rise is in basic salary or DA.'),
    ])
