#!/usr/bin/env python3
"""The words of four calculator pages: simple interest, compound interest, inflation and goal planning.

Written for these pages (17 Dec 2026), in the same shape as the finished entries of calc_content.py. Every number in a table or an answer is worked out here
by src/calc_engine.py (or by a formula in this file) from the same inputs the calculator uses, so a table and the calculator cannot disagree. The rates in the
tables are assumptions to test, not the rate of any bank, scheme or fund, and the inflation rates are examples, not an official figure.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

SI, CI, IN, GP = 'simple-interest-calculator', 'compound-interest-calculator', 'inflation-calculator', 'goal-planning-calculator'


def run(slug, **o): return E.run(SPECS[slug], o)
def interest(slug, o): return inr(run(slug, **o)['parts'][1])
def up100(n): return math.ceil(n / 100) * 100
def sip_up(slug, o): return inr(up100(val(slug, **o)))
def signed(x): return '0.00%' if abs(x) < 0.005 else ('−' if x < 0 else '+') + f'{abs(x):.2f}%'
def yrs1(x): return f'{x:.1f} years'
def comp(P, r, n, m=1): return P * (1 + r / 100 / m) ** (m * n)         # P at r percent a year, compounded m times a year, for n years
def double_yrs(r): return math.log(2) / math.log(1 + r / 100)
def ear(r, m): return ((1 + r / 100 / m) ** m - 1) * 100                 # the effective yearly rate of a nominal r percent compounded m times a year


def flat_to_reducing(flat, yrs):
    """A loan quoted at a flat rate (interest on the whole principal for every year), repaid in equal monthly instalments: the yearly rate on the reducing balance that gives the same instalment."""
    N = yrs * 12; emi = (1 + flat / 100 * yrs) / N; lo, hi = 1e-9, 0.05
    for _ in range(80):
        mid = (lo + hi) / 2
        pv = emi * (1 - (1 + mid) ** -N) / mid
        if pv > 1: lo = mid
        else: hi = mid
    return mid * 12 * 100


def stepped_fv(P, step, rate, yrs):
    """Value at the end of a SIP of P a month that rises step percent a year (the step-up calculator's convention: invested at the start of each month, monthly rate that compounds to the yearly rate)."""
    i = (1 + rate / 100) ** (1 / 12) - 1; bal = inv = 0.0
    for m in range(1, yrs * 12 + 1):
        c = P * (1 + step / 100) ** ((m - 1) // 12); inv += c; bal = (bal + c) * (1 + i)
    return bal, inv


def words_n(t):
    import re
    return len(re.sub(r'<[^>]+>', '', t).split())


PAGES = {}

# ================================================================ Simple interest
_s = run(SI)                                            # 1,00,000 at 8% for 5 years
_s_int, _s_amt = _s['parts'][1], _s['head']
_mon = 60000 * 0.09 * 1.5                                # 18 months
_day = 200000 * 0.10 * 90 / 365
_find_r = 12000 / (50000 * 3) * 100
_two = run(CI, amt=10000, rate=10, yrs=2)['head'] - run(SI, amt=10000, rate=10, yrs=2)['head']
_fl = flat_to_reducing(8, 5)
PAGES[SI] = dict(
    title='Simple Interest Calculator: Interest and Amount | Indiabulls',
    desc='Free simple interest calculator: enter the principal, rate and years for the interest earned and total amount, with a year-wise table, chart and formula.',
    h1='Simple Interest Calculator', tail='Interest and Total Amount',
    lead='Use this simple interest calculator to find the interest on a sum and the amount you get back. Enter the principal, the yearly rate and the number of years.',
    family=['compound-interest-calculator', 'simple-interest-calculator', 'lumpsum-calculator', 'fd-calculator'],
    more=['compound-interest-calculator', 'emi-calculator', 'rd-calculator', 'ppf-calculator', 'cagr-calculator', 'inflation-calculator'],
    cta='Start investing',
    note='Estimates only. Simple interest does not compound, and the calculator counts whole years. Tax, and the way a lender counts days or rounds amounts, are not included. Check the terms of your own loan or deposit.',
    sections=[
        dict(id='what-is', nav='What is simple interest', h2='What Is Simple Interest?', blocks=[
            ('p', 'Simple interest is interest worked out only on the original sum, called the principal. Each year earns the same amount, because the interest already earned is never added to the sum that earns the next year’s interest. A simple interest calculator multiplies the principal by the rate and the time, then adds the interest to the principal to give the total amount.'),
            ('p', 'Put ₹1,00,000 at 8% a year for 5 years and the interest is <b>' + inr(_s_int) + '</b>, a steady ' + inr(_s_int / 5) + ' every year, so you get back <b>' + inr(_s_amt) + '</b>. The straight-line growth is what makes it easy to check by hand, and what separates it from compound interest.'),
            ('note', 'The rate is the one you enter. It is not the rate of any particular lender, bank or scheme.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Simple Interest Calculator', blocks=[
            ('steps', [('Enter the principal', 'The sum that is lent, borrowed or deposited, from ₹1,000 to ₹1 crore.'),
                       ('Set the yearly rate', 'The interest rate for one year, from 1% to 30%.'),
                       ('Choose the time', 'The number of whole years, from 1 to 40. For months or days, use the formulas below.'),
                       ('Read the result', 'The interest, the total amount, and a table that shows the same interest added in every year.')])]),
        dict(id='formula', nav='Formula', h2='Simple Interest Formula', blocks=[
            ('p', 'The interest is the principal times the yearly rate times the years:'),
            ('formula', 'SI = P × r × t &nbsp;&nbsp;&nbsp; A = P + SI'),
            ('ul', ['<b>SI</b> is the simple interest.', '<b>P</b> is the principal.', '<b>r</b> is the yearly rate as a decimal, 8% being 0.08.', '<b>t</b> is the time in years.', '<b>A</b> is the total amount.']),
            ('p', 'Worked out: ₹1,00,000 × 0.08 × 5 = <b>' + inr(_s_int) + '</b>, and the amount is ₹1,00,000 + ' + inr(_s_int) + ' = <b>' + inr(_s_amt) + '</b>.'),
            ('h3', 'For months and days'),
            ('p', 'Turn the time into years first. For months, divide by 12: ₹60,000 at 9% for 18 months is ₹60,000 × 0.09 × 1.5 = <b>' + inr(_mon) + '</b>. For days, divide by 365: ₹2,00,000 at 10% for 90 days is ₹2,00,000 × 0.10 × 90 ÷ 365 = <b>' + inr(_day) + '</b>. Lenders differ in how they count days, so use their figure for a real transaction.'),
            ('h3', 'To find the principal, the rate or the time'),
            ('ul', ['Principal: <b>P = SI ÷ (r × t)</b>', 'Rate: <b>r = SI ÷ (P × t)</b>', 'Time: <b>t = SI ÷ (P × r)</b>']),
            ('p', 'If ₹50,000 earns ₹12,000 over 3 years, the rate is ₹12,000 ÷ (₹50,000 × 3) = ' + f'{_find_r:.0f}' + '% a year.')]),
        dict(id='table', nav='Interest table', h2='Simple Interest on ₹1 Lakh at Different Rates and Periods', blocks=[
            ('p', 'The interest earned on ₹1,00,000 at some common rates. Because the interest is simple, doubling the years doubles the interest, and so does doubling the rate.'),
            ('matrix', matrix(SI, [(f'{r}% a year', {'rate': r, 'amt': 100000}) for r in (6, 8, 10, 12)], [(f'{y} years', {'yrs': y}) for y in (1, 3, 5, 10)], interest, 'Rate', 'Simple interest earned on one lakh rupees')),
            ('note', 'Read across a row and the interest rises in a straight line. Under compound interest the same row would curve upward; the next section shows by how much.')]),
        dict(id='vs-compound', nav='Simple vs compound', h2='Simple Interest vs Compound Interest', blocks=[
            ('p', 'Both start from the same principal and rate. The difference is whether each year’s interest joins the sum that earns interest next year. For ₹1,00,000 at 8% a year, compounded yearly:'),
            ('table', 'Simple and compound interest on one lakh rupees at 8 percent a year', ['Years', 'Simple interest amount', 'Compound interest amount', 'Extra from compounding'],
             [[f'{y} years', inr(val(SI, amt=100000, rate=8, yrs=y)), inr(val(CI, amt=100000, rate=8, yrs=y)), inr(val(CI, amt=100000, rate=8, yrs=y) - val(SI, amt=100000, rate=8, yrs=y))] for y in (5, 10, 20, 30)], False),
            ('p', 'The gap is small at first and large later. After 30 years the compound amount is ' + f'{val(CI, amt=100000, rate=8, yrs=30) / val(SI, amt=100000, rate=8, yrs=30):.1f}' + ' times the simple one. Try your own numbers in the ' + lk(CI) + '.'),
            ('h3', 'How long to double the money'),
            ('p', 'Under simple interest the principal doubles when the interest equals the principal, so the time is 100 ÷ the rate. Under yearly compounding the time is shorter, and the gap widens as the rate rises.'),
            ('table', 'Years for money to double under simple and compound interest', ['Yearly rate', 'Simple interest', 'Compound interest'],
             [[f'{r}%', yrs1(100 / r), yrs1(double_yrs(r))] for r in (6, 8, 10, 12)], False)]),
        dict(id='flat-rate', nav='Flat rate loans', h2='Flat Rate vs Reducing Balance: Why a Flat Rate Costs More Than It Looks', blocks=[
            ('p', 'Simple interest also shows up in how some loans are quoted. A flat rate charges interest on the full amount borrowed for the whole term, as in the formula above, even though you repay part of the principal every month. A reducing balance rate charges interest only on what you still owe.'),
            ('p', 'So a flat rate and a reducing balance rate with the same number are not the same price. The table shows the reducing balance rate that gives the same monthly instalment as a flat rate, for a loan repaid in equal monthly instalments.'),
            ('table', 'Reducing balance rate equal to a flat rate', ['Flat rate', '3-year loan', '5-year loan'],
             [[f'{f}% flat'] + [E.pct(round(flat_to_reducing(f, y), 2)) + ' a year' for y in (3, 5)] for f in (6, 8, 10)], False),
            ('note', 'Many bank loans, such as home loans, are priced on the reducing balance, and a flat rate is mostly seen in the quote for some vehicle and consumer loans. Ask your lender which one a rate is, and compare loans with the ' + lk('emi-calculator') + '.')]),
        dict(id='who-gains', nav='What it means for you', h2='What Simple Interest Means for a Lender and a Borrower', blocks=[
            ('features', [('check_circle', 'If you lend or save', 'Simple interest pays less over a long time than compound interest at the same rate. If a product offers a choice, ask whether interest is added to the sum or paid out.'),
                          ('info', 'If you borrow', 'Simple interest on the principal is the lower-cost way for the same rate, because interest does not pile on interest. Check that no charge or penalty compounds it.'),
                          ('calendar_month', 'Short periods', 'Over a few months the two kinds of interest differ very little, so simple interest is a fair shortcut for a short loan or a short deposit.'),
                          ('tune', 'Payouts', 'A deposit that pays its interest out each period, instead of adding it to the deposit, earns interest the simple way. Compare it with the cumulative option in the ' + lk('fd-calculator') + '.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Simple Interest Calculator Leaves Out', blocks=[
            ('ul', ['<b>Compounding.</b> By design: the interest never earns interest.',
                    '<b>Part years.</b> The calculator takes whole years. Use the formula above for months and days.',
                    '<b>Tax.</b> Interest is usually part of your income and taxed. The result is before tax; check the current rules.',
                    '<b>Fees and penalties.</b> Processing fees, late charges and prepayment charges are not included.',
                    '<b>Inflation.</b> The amount you get back buys less than the same amount does today. See the ' + lk(IN) + '.'])]),
    ],
    faqs=[
        ('What is the simple interest formula?', 'Simple interest is SI = P × r × t, where P is the principal, r the yearly rate as a decimal and t the time in years. The total amount is A = P + SI. At 8% for 5 years, ₹1,00,000 earns ' + inr(_s_int) + ', so the amount is ' + inr(_s_amt) + '.'),
        ('How do I calculate simple interest for months?', 'Divide the months by 12 to get years, then use SI = P × r × t. For ₹60,000 at 9% a year for 18 months, t is 1.5, so the interest is ₹60,000 × 0.09 × 1.5 = ' + inr(_mon) + '. This calculator takes whole years, so use the formula for part years.'),
        ('How do I calculate simple interest for days?', 'Divide the days by 365 to get years and use SI = P × r × t. For ₹2,00,000 at 10% a year for 90 days the interest is ₹2,00,000 × 0.10 × 90 ÷ 365 = ' + inr(_day) + '. Some lenders use 360 days or count differently, so check the terms.'),
        ('What is the simple interest on ₹1 lakh for 5 years?', 'It depends on the rate. On ₹1,00,000 for 5 years the interest is ' + inr(val(SI, amt=100000, rate=6, yrs=5) - 100000) + ' at 6%, ' + inr(_s_int) + ' at 8% and ' + inr(val(SI, amt=100000, rate=10, yrs=5) - 100000) + ' at 10%. Enter your own rate in the calculator above.'),
        ('How do I find the rate, principal or time from the interest?', 'Rearrange SI = P × r × t. The rate is SI ÷ (P × t), the principal is SI ÷ (r × t) and the time is SI ÷ (P × r). If ₹50,000 earns ₹12,000 in 3 years, the rate is ' + f'{_find_r:.0f}' + '% a year.'),
        ('What is the difference between simple and compound interest?', 'Simple interest is worked out on the original principal every year. Compound interest is worked out on the principal plus the interest already earned, so it grows faster. At 8% a year, ₹1,00,000 reaches ' + inr(val(SI, amt=100000, rate=8, yrs=10)) + ' in 10 years with simple interest and ' + inr(val(CI, amt=100000, rate=8, yrs=10)) + ' with compound.'),
        ('Which is better, simple or compound interest?', 'For a saver or lender, compound interest pays more at the same rate and period. For a borrower, simple interest costs less. The gap is small over a few months and large over many years, so the term matters as much as the label.'),
        ('What is the difference between simple and compound interest for 2 years?', 'For 2 years at yearly compounding the difference is P × (r ÷ 100)². On ₹10,000 at 10% a year, simple interest gives ' + inr(val(SI, amt=10000, rate=10, yrs=2)) + ' and compound gives ' + inr(val(CI, amt=10000, rate=10, yrs=2)) + ', a difference of ' + inr(_two) + '.'),
        ('Is the interest on a fixed deposit simple or compound?', 'It depends on the option. A cumulative deposit adds interest to the deposit, usually every quarter, so it compounds. A payout deposit pays the interest out, so it works like simple interest. Check your bank’s terms, and use the ' + lk('fd-calculator') + ' for the cumulative case.'),
        ('What is a flat interest rate on a loan?', 'A flat rate charges interest on the full amount borrowed for the whole term, although you repay part of it every month. It costs more than the same number on a reducing balance: a loan at 8% flat for 5 years is about ' + E.pct(round(_fl, 2)) + ' a year on the reducing balance.'),
        ('How long does money take to double at simple interest?', 'Divide 100 by the yearly rate. At 8% the money doubles in ' + yrs1(100 / 8) + ' and at 10% in ' + yrs1(100 / 10) + '. With yearly compounding it takes ' + yrs1(double_yrs(8)) + ' at 8%, so the gap grows as the rate rises.'),
        ('Can I use this calculator for a loan?', 'Yes, for a loan that charges simple interest on the principal. Most bank loans are repaid in equal monthly instalments on a reducing balance, which the ' + lk('emi-calculator') + ' handles. Use this one for a short loan, an interest-only loan or a deposit that pays interest out.'),
        ('What are the limits of this calculator?', 'You can enter a principal from ₹1,000 to ₹1 crore, a rate from 1% to 30% and a period of 1 to 40 whole years. For months or days, or for numbers outside these limits, use the formula SI = P × r × t.'),
        ('Is simple interest taxable?', 'Interest you earn is generally part of your income and taxed at your slab rate, and a bank may deduct tax at source above a limit. The calculator shows the amount before tax. Tax rules can change, so check the current rules.'),
    ])

# ================================================================ Compound interest
_c = run(CI)                                            # 1,00,000 at 8% for 10 years
_c_amt, _c_int = _c['head'], _c['parts'][1]
_freq = [('Yearly (what this calculator uses)', 1), ('Half-yearly', 2), ('Quarterly', 4), ('Monthly', 12), ('Daily (365 days)', 365)]
_d10 = comp(1e5, 8, 10, 365)
_t_dbl = math.log(2) / math.log(1.07)
_rate_need = ((2) ** (1 / 10) - 1) * 100
_c3 = run(CI, amt=10000, rate=10, yrs=3)['head']
PAGES[CI] = dict(
    title='Compound Interest Calculator: Yearly Compounding | Indiabulls',
    desc='Free compound interest calculator: see how a sum grows when interest earns interest. Enter principal, rate and years for the amount and a yearly chart.',
    h1='Compound Interest Calculator', tail='Interest on Interest',
    lead='Use this compound interest calculator to see how a sum grows when each year’s interest is added to it. Enter the principal, the yearly rate and the years.',
    family=['compound-interest-calculator', 'simple-interest-calculator', 'lumpsum-calculator', 'fd-calculator'],
    more=['rd-calculator', 'ppf-calculator', 'sip-calculator', 'cagr-calculator', 'inflation-calculator', 'goal-planning-calculator'],
    cta='Start investing',
    note='Estimates only. The calculator compounds once a year at the rate you enter. Banks and schemes may compound more often, and tax is not included. Check the terms of your own deposit or loan.',
    sections=[
        dict(id='what-is', nav='What is compound interest', h2='What Is Compound Interest?', blocks=[
            ('p', 'Compound interest is interest on the principal and on the interest it has already earned. After each period the interest is added to the sum, and the next period’s interest is worked out on that larger sum. That is why it is often called interest on interest.'),
            ('p', 'Put ₹1,00,000 at 8% a year, compounded yearly, and after 10 years it becomes <b>' + inr(_c_amt) + '</b>, of which <b>' + inr(_c_int) + '</b> is interest. With simple interest the same money would earn ' + inr(val(SI, amt=100000, rate=8, yrs=10) - 100000) + '. The difference grows every year, because each year’s interest has more to build on.'),
            ('note', 'The rate is the one you enter, not the rate of any bank, scheme or fund. A market-linked investment does not earn a steady rate, so for such an investment treat the result as an assumption.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Compound Interest Calculator', blocks=[
            ('steps', [('Enter the principal', 'The sum you put in once, from ₹1,000 to ₹1 crore.'),
                       ('Set the yearly rate', 'The interest rate for one year, from 1% to 30%. Test more than one.'),
                       ('Choose the years', 'How long the money stays in, from 1 to 40 years.'),
                       ('Read the result', 'The total amount, the interest earned, and a year-by-year table and chart that show the interest growing faster each year.')])]),
        dict(id='formula', nav='Formula', h2='Compound Interest Formula', blocks=[
            ('p', 'With interest added n times a year, the amount is:'),
            ('formula', 'A = P × (1 + r ÷ n)<sup>n × t</sup> &nbsp;&nbsp;&nbsp; CI = A − P'),
            ('ul', ['<b>A</b> is the amount at the end.', '<b>P</b> is the principal.', '<b>r</b> is the yearly rate as a decimal.', '<b>n</b> is how many times a year the interest is added.', '<b>t</b> is the time in years.']),
            ('p', 'This calculator compounds once a year, so n = 1 and the formula becomes A = P × (1 + r)<sup>t</sup>. Worked out: ₹1,00,000 × (1.08)<sup>10</sup> = <b>' + inr(_c_amt) + '</b>, and the compound interest is ' + inr(_c_amt) + ' − ₹1,00,000 = <b>' + inr(_c_int) + '</b>.'),
            ('h3', 'To find the time or the rate'),
            ('ul', ['Time: <b>t = ln(A ÷ P) ÷ ln(1 + r)</b>', 'Rate: <b>r = (A ÷ P)<sup>1 ÷ t</sup> − 1</b>']),
            ('p', 'For ₹1,00,000 to reach ₹2,00,000 at 7% a year, t = ln 2 ÷ ln 1.07 = ' + yrs1(_t_dbl) + '. To double in 10 years, the rate has to be about ' + E.pct(round(_rate_need, 2)) + ' a year.')]),
        dict(id='frequency', nav='Compounding frequency', h2='Yearly, Quarterly, Monthly or Daily: Does How Often Interest Is Added Matter?', blocks=[
            ('p', 'This calculator adds interest once a year. Some banks and schemes add it more often, such as every quarter or every month, and each extra time earns a little more, because the interest starts earning sooner. The more often interest is added, the higher the effective yearly rate. For ₹1,00,000 at 8% a year for 10 years:'),
            ('table', 'The effect of how often interest is added, on one lakh rupees at 8 percent for 10 years', ['Interest added', 'Amount after 10 years', 'Interest earned', 'Effective yearly rate'],
             [[n, inr(_c_amt if m == 1 else comp(1e5, 8, 10, m)), inr((_c_amt if m == 1 else comp(1e5, 8, 10, m)) - 1e5), E.pct(round(ear(8, m), 2))] for n, m in _freq], False),
            ('p', 'Daily compounding uses the same formula with n = 365: ₹1,00,000 × (1 + 0.08 ÷ 365)<sup>3650</sup> = ' + inr(_d10) + '. Going from yearly to daily adds ' + inr(_d10 - _c_amt) + ' over 10 years here, a small gain compared with what the rate and the time add.'),
            ('note', 'To work out a deposit that compounds every quarter, use the ' + lk('fd-calculator') + '. This calculator keeps to yearly compounding so that its result matches the lumpsum and CAGR calculators.')]),
        dict(id='time-rate', nav='Time and rate', h2='How Many Times Your Money Grows: Time and Rate', blocks=[
            ('p', 'Divide the amount at the end by the principal and you get a multiple that does not depend on how much you start with. At each yearly rate and period, a sum is multiplied by:'),
            ('table', 'The multiple a sum grows by under yearly compounding', ['Period'] + [f'{r}% a year' for r in (6, 8, 10, 12)],
             [[f'{y} years'] + [f'{(1 + r / 100) ** y:.2f} times' for r in (6, 8, 10, 12)] for y in (5, 10, 20, 30)], False),
            ('p', 'Look at the last row. At 12% the multiple after 30 years is ' + f'{1.12 ** 30:.1f}' + ' times, and after 10 years it is ' + f'{1.12 ** 10:.1f}' + ' times: the same rate, and the multiple is ' + f'{1.12 ** 20:.1f}' + ' times larger for the extra 20 years.')]),
        dict(id='rule-72', nav='Rule of 72', h2='The Rule of 72: A Quick Way to Estimate Doubling', blocks=[
            ('p', 'Divide 72 by the yearly rate to estimate the years a sum takes to double. At 8% that is 72 ÷ 8 = 9 years. The exact figure comes from the formula, and the shortcut is close across the usual range of rates:'),
            ('table', 'The rule of 72 against the exact years to double', ['Yearly rate', 'Rule of 72', 'Exact', 'Difference'],
             [[f'{r}%', yrs1(72 / r), yrs1(double_yrs(r)), f'{abs(72 / r - double_yrs(r)):.1f} years'] for r in (4, 6, 8, 10, 12, 18)], False),
            ('note', 'Use it for a quick check, not for a plan. Enter the real numbers in the calculator above for the exact amount.')]),
        dict(id='waiting', nav='Cost of waiting', h2='What Waiting Costs: Start Now or Start Later', blocks=[
            ('p', 'Suppose ₹1,00,000 has to be left alone until a date 30 years away, at 10% a year. The table shows the value if it goes in now, or only after some years of waiting:'),
            ('table', 'The value on the same date of one lakh rupees invested now or later at 10 percent', ['When it goes in', 'Years invested', 'Value at the end', 'Lost to waiting'],
             [[('Now' if d == 0 else f'After {d} years'), f'{30 - d} years', inr(val(CI, amt=100000, rate=10, yrs=30 - d)), ('None' if d == 0 else inr(val(CI, amt=100000, rate=10, yrs=30) - val(CI, amt=100000, rate=10, yrs=30 - d)))] for d in (0, 5, 10, 15)], False),
            ('p', 'Waiting 10 years leaves ' + f'{val(CI, amt=100000, rate=10, yrs=20) / val(CI, amt=100000, rate=10, yrs=30) * 100:.0f}' + '% of the value, since the last years of compounding are the biggest. For a monthly saving rather than a single sum, see the ' + lk('sip-calculator') + '.')]),
        dict(id='borrowers', nav='When it works against you', h2='When Compound Interest Works Against You', blocks=[
            ('p', 'The same arithmetic applies to money you owe. If interest on a due amount is added to it and the total keeps growing, the amount owed rises faster each year. The table shows ₹1,00,000 left unpaid at three example rates, compounded yearly:'),
            ('matrix', matrix(CI, [(f'{r}% a year', {'rate': r, 'amt': 100000}) for r in (12, 18, 24)], [(f'{y} year' + ('s' if y > 1 else ''), {'yrs': y}) for y in (1, 3, 5)], money, 'Example rate', 'The amount owed on one lakh rupees left unpaid')),
            ('note', 'These rates are examples, not what any lender charges. How a lender adds interest, and how often, is in the terms of the loan or card; read them before you borrow, and pay dues on time.')]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Compound Interest Calculator Leaves Out', blocks=[
            ('ul', ['<b>More frequent compounding.</b> The calculator adds interest once a year. The table above shows what a different frequency would add.',
                    '<b>Regular deposits.</b> It takes one sum. For a monthly deposit use the ' + lk('rd-calculator') + ' or the ' + lk('sip-calculator') + '.',
                    '<b>Tax.</b> Interest is usually taxed. The result is before tax; check the current rules.',
                    '<b>A steady rate.</b> A fixed rate for the whole period is an assumption. Market-linked returns change every year, and a scheme’s rate can be reset.',
                    '<b>Inflation.</b> The amount you get is in future rupees. See what it buys with the ' + lk(IN) + '.'])]),
    ],
    faqs=[
        ('What is the compound interest formula?', 'A = P × (1 + r ÷ n)^(n × t), where P is the principal, r the yearly rate as a decimal, n the number of times interest is added in a year and t the years. The compound interest is A − P. This calculator uses n = 1, so A = P × (1 + r)^t.'),
        ('How do I calculate compound interest on ₹10,000 for 3 years at 10%?', 'Multiply by 1.10 three times: ₹10,000 × 1.10³ = ' + inr(_c3) + ', so the compound interest is ' + inr(_c3 - 10000) + '. Simple interest would give ' + inr(val(SI, amt=10000, rate=10, yrs=3) - 10000) + '. Enter the numbers above to check.'),
        ('What is the compound interest on ₹1 lakh for 10 years?', 'At 8% a year compounded yearly, ₹1,00,000 grows to ' + inr(_c_amt) + ' in 10 years, an interest of ' + inr(_c_int) + '. At 6% it is ' + inr(val(CI, amt=100000, rate=6, yrs=10) - 100000) + ' and at 10% it is ' + inr(val(CI, amt=100000, rate=10, yrs=10) - 100000) + '. The rate is an assumption you choose.'),
        ('Is it better to compound yearly, quarterly or monthly?', 'More frequent compounding earns a little more at the same rate. On ₹1,00,000 at 8% for 10 years, yearly gives ' + inr(_c_amt) + ', quarterly ' + inr(comp(1e5, 8, 10, 4)) + ' and monthly ' + inr(comp(1e5, 8, 10, 12)) + '. Compare the stated rate and how often it compounds.'),
        ('How is daily compounding calculated?', 'Use n = 365 in the formula: A = P × (1 + r ÷ 365)^(365 × t). On ₹1,00,000 at 8% for 10 years that gives ' + inr(_d10) + ', against ' + inr(_c_amt) + ' with yearly compounding. This calculator compounds yearly, so the daily figure comes from the formula.'),
        ('What is the effective annual rate?', 'It is the yearly rate you really earn once compounding is counted. A nominal 8% compounded quarterly is ' + E.pct(round(ear(8, 4), 2)) + ' effective, and compounded monthly ' + E.pct(round(ear(8, 12), 2)) + '. Use it to compare products that compound at different frequencies.'),
        ('What is the rule of 72?', 'Divide 72 by the yearly rate to estimate the years a sum takes to double. At 8% it is 9 years; the exact figure under yearly compounding is ' + yrs1(double_yrs(8)) + '. It is a quick check and works best for rates between about 6% and 12%.'),
        ('How long will it take to double my money at 7%?', 'With yearly compounding, t = ln 2 ÷ ln 1.07, which is about ' + yrs1(_t_dbl) + '. The rule of 72 estimates ' + yrs1(72 / 7) + '. If the rate is not guaranteed, treat the answer as an assumption, not a promise.'),
        ('How do I find the rate needed to double in 10 years?', 'Use r = (A ÷ P)^(1 ÷ t) − 1 with A ÷ P = 2 and t = 10. That gives about ' + E.pct(round(_rate_need, 2)) + ' a year. For a rate between two known values, the ' + lk('cagr-calculator') + ' does the same sum.'),
        ('Does this calculator compound monthly or quarterly?', 'No. It adds the interest once a year, at the yearly rate you enter. For an FD that compounds every quarter, use the ' + lk('fd-calculator') + '. The table on this page shows what other frequencies would give on the same principal.'),
        ('What is the difference between compound interest and CAGR?', 'Compound interest is what a sum earns at a known rate. CAGR works backwards: it is the steady yearly rate that would take a start value to an end value. They use the same formula, solved for different things.'),
        ('How much does waiting 10 years cost?', 'A lot, because the last years of compounding are the biggest. At 10% a year, ₹1,00,000 invested for 30 years becomes ' + inr(val(CI, amt=100000, rate=10, yrs=30)) + ', but invested for 20 years it becomes ' + inr(val(CI, amt=100000, rate=10, yrs=20)) + '. These are estimates, not promises.'),
        ('Why does compound interest work against a borrower?', 'If the interest on a due amount is added to it and not paid, the next interest is charged on a bigger sum. At an example 18% a year, ₹1,00,000 grows to ' + inr(val(CI, amt=100000, rate=18, yrs=3)) + ' in 3 years. Check how your loan adds interest.'),
        ('Is the interest on my savings compound interest?', 'Many deposits and savings products credit interest into your balance at set intervals, so later interest is earned on it. How often, and at what rate, differs by product and can change, so check the terms of yours.'),
    ])

# ================================================================ Inflation
_i = run(IN)                                            # 1,00,000 at 6% for 10 years
_i_cost, _i_buy = _i['head'], _i['sum']
_two_p = ((400 / 250) ** (1 / 10) - 1) * 100
_real = ((1.08 / 1.06) - 1) * 100
_save3 = val(CI, amt=1e6, rate=3, yrs=10)
_save3_real = _save3 / 1.06 ** 10
PAGES[IN] = dict(
    title='Inflation Calculator: Future Cost of Money | Indiabulls',
    desc='Free inflation calculator: see what rising prices do to your money. Enter an amount, an inflation rate and years for the future cost and buying power.',
    h1='Inflation Calculator', tail='Future Cost and Value of Money',
    lead='Use this inflation calculator to see how much more the same things cost after some years, and what today’s money will buy then. Enter an amount, an inflation rate and the years.',
    family=['goal-planning-calculator', 'retirement-calculator', 'inflation-calculator', 'sip-calculator'],
    more=['goal-planning-calculator', 'retirement-calculator', 'swp-calculator', 'fd-calculator', 'ppf-calculator', 'cagr-calculator'],
    cta='Start investing',
    note='Estimates only. The calculator applies one steady inflation rate that you enter. Real prices rise unevenly and differ from person to person, and the rates on this page are examples, not an official figure.',
    sections=[
        dict(id='what-is', nav='What is inflation', h2='What Is Inflation, and What Does It Do to Your Money?', blocks=[
            ('p', 'Inflation is the general rise in prices over time. When prices rise, the same amount of money buys fewer things, so the value of money, its buying power, falls even though the number on a bank statement does not change.'),
            ('p', 'An inflation calculator works in both directions. It shows what something that costs ₹1,00,000 today could cost in the future, and what ₹1,00,000 in the future would be worth in today’s terms. At an example 6% a year, the same things cost <b>' + inr(_i_cost) + '</b> after 10 years, and ₹1,00,000 then buys only what <b>' + inr(_i_buy) + '</b> buys now.'),
            ('note', 'The 6% is an example, not a forecast or an official figure. Use a rate you can defend, and test a lower and a higher one.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Inflation Calculator', blocks=[
            ('steps', [('Enter an amount', 'What something costs today, or a sum you hold, from ₹1,000 to ₹10 crore.'),
                       ('Set the inflation rate', 'The yearly rate of price rise to test, from 1% to 15%.'),
                       ('Choose the years', 'How far ahead to look, from 1 to 50 years.'),
                       ('Read the result', 'The future cost, the extra you will need, what today’s amount buys then, and a table for every year.')])]),
        dict(id='formula', nav='Formula', h2='Inflation Formula: Future Cost and Buying Power', blocks=[
            ('p', 'Prices compound like interest does, so the future cost and the value of today’s money are:'),
            ('formula', 'Cost then = P × (1 + r)<sup>n</sup> &nbsp;&nbsp;&nbsp; Buys then = P ÷ (1 + r)<sup>n</sup>'),
            ('ul', ['<b>P</b> is the amount today.', '<b>r</b> is the yearly inflation rate as a decimal.', '<b>n</b> is the number of years.']),
            ('p', 'Worked out for ₹1,00,000 at 6% for 10 years: ₹1,00,000 × (1.06)<sup>10</sup> = <b>' + inr(_i_cost) + '</b>, and ₹1,00,000 ÷ (1.06)<sup>10</sup> = <b>' + inr(_i_buy) + '</b>. The two answers are not the same, because they ask different questions: how much more will I need, and how much will I have, in today’s terms.'),
            ('h3', 'Finding the inflation rate between two prices'),
            ('p', 'If you know a price then and now, the yearly rate is (new ÷ old)<sup>1 ÷ n</sup> − 1. Suppose an item that cost ₹250 now costs ₹400 after 10 years: (400 ÷ 250)<sup>0.1</sup> − 1 = <b>' + E.pct(round(_two_p, 2)) + '</b> a year.')]),
        dict(id='cost-table', nav='Cost in the future', h2='What ₹1 Lakh of Spending Costs in 10, 20 and 30 Years', blocks=[
            ('p', 'What costs ₹1,00,000 today would cost the amount below at three example inflation rates:'),
            ('matrix', matrix(IN, [(f'{r}% a year', {'rate': r, 'amt': 100000}) for r in (4, 6, 8)], [(f'After {y} years', {'yrs': y}) for y in (10, 20, 30)], money, 'Example rate', 'The future cost of what one lakh rupees buys today')),
            ('h3', 'What ₹1 lakh will buy then'),
            ('p', 'The other side: ₹1,00,000 saved today will not stretch as far. It will buy only what the amount below buys now:'),
            ('matrix', matrix(IN, [(f'{r}% a year', {'rate': r, 'amt': 100000}) for r in (4, 6, 8)], [(f'After {y} years', {'yrs': y}) for y in (10, 20, 30)], lambda s, o: inr(run(s, **o)['sum']), 'Example rate', 'What one lakh rupees will buy in future, in today’s rupees')),
            ('note', 'At 6% a year, ' + f'{(1 - 1 / 1.06 ** 30) * 100:.0f}' + '% of the buying power of a sum left untouched is gone after 30 years.')]),
        dict(id='real-return', nav='Real return', h2='Real Return vs Nominal Return', blocks=[
            ('p', 'The nominal return is the rate your money earns. The real return is what is left after inflation, the growth in what you can actually buy. It is not simply one rate minus the other; the exact form is (1 + nominal) ÷ (1 + inflation) − 1.'),
            ('p', 'A nominal 8% with 6% inflation gives a real return of (1.08 ÷ 1.06) − 1 = <b>' + E.pct(round(_real, 2)) + '</b>, a little less than the 2% that subtracting gives.'),
            ('table', 'Real return for different nominal returns and inflation rates', ['Nominal return'] + [f'Inflation {f}%' for f in (4, 6, 8)],
             [[f'{n}% a year'] + [signed(((1 + n / 100) / (1 + f / 100) - 1) * 100) for f in (4, 6, 8)] for n in (4, 6, 7, 8, 10, 12)], False),
            ('note', 'A minus sign means your money buys less each year even though the balance grows. The rates are examples to test, not what any product pays.')]),
        dict(id='beat', nav='Why savings must beat inflation', h2='Why Your Savings Need to Beat Inflation', blocks=[
            ('p', 'Money that earns less than inflation shrinks in buying power. Take ₹10,00,000 held for 10 years while prices rise at an example 6% a year, at four example returns:'),
            ('table', 'What ten lakh rupees is worth after 10 years at different returns, with 6 percent inflation', ['Return', 'Balance after 10 years', 'Worth in today’s rupees', 'Buying power'],
             [[f'{r}% a year', inr(val(CI, amt=1e6, rate=r, yrs=10)), inr(val(CI, amt=1e6, rate=r, yrs=10) / 1.06 ** 10),
               signed((val(CI, amt=1e6, rate=r, yrs=10) / 1.06 ** 10 / 1e6 - 1) * 100)] for r in (3, 5, 6, 8)], False),
            ('p', 'At 3% the balance grows to ' + inr(_save3) + ', yet that buys only what ' + inr(_save3_real) + ' buys today. Only a return above inflation adds to your buying power. Compare options with the ' + lk('fd-calculator') + ' and the ' + lk('lumpsum-calculator') + ', and remember that tax lowers the return you keep.'),
            ('note', 'A higher return usually comes with more risk. A calculator can show the gap; it cannot tell you which product to choose.')]),
        dict(id='doubling', nav='Prices doubling', h2='How Fast Do Prices Double? And What Raise Keeps Pace?', blocks=[
            ('p', 'Prices double when the total rise reaches 100%, which takes about 72 ÷ the rate years. The exact time at some example rates:'),
            ('table', 'Years for prices to double at different inflation rates', ['Inflation rate', 'Years for prices to double', 'A ₹10 lakh salary has to become'],
             [[f'{r}% a year', yrs1(double_yrs(r)), inr(val(IN, amt=1e6, rate=r, yrs=10)) + ' in 10 years'] for r in (3, 4, 6, 8)], False),
            ('p', 'The last column is the salary that buys the same things in 10 years, a rise of ' + f'{((1.06 ** 10) - 1) * 100:.0f}' + '% at 6% inflation. A raise smaller than inflation is a cut in what you can buy.')]),
        dict(id='uses', nav='Where it matters', h2='Where Inflation Matters Most in Your Plans', blocks=[
            ('features', [('star', 'Goals', 'A goal that costs ₹25 lakh today costs more on the day you pay for it. The ' + lk(GP) + ' adds inflation before it works out the monthly amount.'),
                          ('schedule', 'Retirement', 'Spending has to keep up for decades after you stop earning. The ' + lk('retirement-calculator') + ' sizes the corpus with inflation.'),
                          ('download', 'Withdrawals', 'A fixed monthly income buys less every year. Check yours with the ' + lk('swp-calculator') + '.'),
                          ('lock', 'Fixed returns', 'A deposit with a fixed rate is safe from market falls but not from inflation. Compare its rate with the real return table above.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Inflation Calculator Leaves Out', blocks=[
            ('ul', ['<b>One steady rate.</b> Real inflation moves up and down from year to year. The calculator applies the rate you enter to every year.',
                    '<b>Your own inflation.</b> Prices of education, healthcare, rent, fuel and food rise at different rates, and your basket differs from anyone else’s. Pick a rate that fits what you are planning for.',
                    '<b>Any official index.</b> The calculator does not use a published price index. If you want a recent figure, look up the latest published data.',
                    '<b>Your income.</b> Salaries and business income can rise with prices, which changes how much of a rise you actually feel.'])]),
    ],
    faqs=[
        ('What is inflation in simple words?', 'Inflation is the rise in prices over time, so the same money buys less. If a basket of goods costs ₹100 today and ₹106 a year later, inflation was 6% over that year. It is why saving is not enough on its own; the money also has to grow.'),
        ('How do I calculate the future cost of something?', 'Multiply today’s price by (1 + inflation rate) once for every year: Cost then = P × (1 + r)^n. At 6% a year, something that costs ₹1,00,000 today costs ' + inr(_i_cost) + ' after 10 years and ' + inr(val(IN, amt=100000, rate=6, yrs=20)) + ' after 20 years.'),
        ('What will ₹1 lakh be worth in 20 years?', 'It depends on inflation. At an example 6% a year, ₹1,00,000 in 20 years buys only what ' + inr(run(IN, amt=100000, rate=6, yrs=20)['sum']) + ' buys today. At 4% it is ' + inr(run(IN, amt=100000, rate=4, yrs=20)['sum']) + ' and at 8% it is ' + inr(run(IN, amt=100000, rate=8, yrs=20)['sum']) + '. These rates are examples, not forecasts.'),
        ('How do I calculate the inflation rate between two prices?', 'Use (new price ÷ old price)^(1 ÷ years) − 1. If something went from ₹250 to ₹400 in 10 years, the yearly rate is ' + E.pct(round(_two_p, 2)) + '. For the whole period, the rise is the new price ÷ old price − 1.'),
        ('What is the real rate of return?', 'The real return is the return after inflation: (1 + nominal) ÷ (1 + inflation) − 1. If an investment earns 8% while prices rise 6%, the real return is ' + E.pct(round(_real, 2)) + '. It shows how much your buying power grows.'),
        ('Does a savings account beat inflation?', 'Only if the interest it pays is higher than inflation after tax, which is for you to check against your own account’s rate and the latest published inflation. At an example 3% return and 6% inflation, ₹10 lakh grows to ' + inr(_save3) + ' in 10 years but buys what ' + inr(_save3_real) + ' buys today.'),
        ('What inflation rate should I use?', 'There is no single right rate. Many people test a lower, a middle and a higher rate, such as 4%, 6% and 8% as examples, and look at the latest published inflation data for guidance. For a goal such as education, use a rate that fits that cost.'),
        ('How much raise do I need to keep up with inflation?', 'Your pay has to grow by about the inflation rate every year just to buy the same things. At an example 6% a year, a salary of ₹10,00,000 has to reach ' + inr(val(IN, amt=1e6, rate=6, yrs=10)) + ' in 10 years. Anything less is a fall in buying power.'),
        ('How long does it take for prices to double?', 'About 72 divided by the inflation rate. At an example 6% a year, prices double in ' + yrs1(double_yrs(6)) + '. At 4% it takes ' + yrs1(double_yrs(4)) + ' and at 8% it takes ' + yrs1(double_yrs(8)) + '. The ' + lk(CI) + ' uses the same arithmetic for money that grows.'),
        ('What is purchasing power?', 'It is how much you can buy with a given amount of money. When prices rise, purchasing power falls. ₹1,00,000 today has the purchasing power of ₹1,00,000 only today; in 10 years at an example 6% inflation, it buys what ' + inr(_i_buy) + ' buys now.'),
        ('Does this calculator use the official inflation rate?', 'No. It uses the single rate you type and applies it to every year. It does not read any published price index, so enter a rate you have chosen or looked up yourself, and test a few.'),
        ('Is inflation the same for everyone?', 'No. Official figures average many prices, but your spending is your own. Education, healthcare, rent and food can rise faster or slower than the average, so a rate that fits your basket gives a better plan than a general one.'),
        ('How does inflation affect retirement planning?', 'Retirement can last decades, so spending that is ₹50,000 a month today has to grow with prices. The ' + lk('retirement-calculator') + ' applies inflation to your spending to size the corpus you need.'),
        ('How is inflation different from the interest rate?', 'Interest is what your money earns. Inflation is what rising prices take away from its buying power. When interest is higher than inflation the real return is positive, and when it is lower the real return is negative.'),
    ])

# ================================================================ Goal planning
_g = run(GP, amt=5000000, yrs=15, rate=12, infl=6)      # a goal of 50 lakh today, in 15 years
_g_cost, _g_sip, _g_inv, _g_ret = _g['sum'], _g['head'], _g['parts'][0], _g['parts'][1]
_goals = [('Child’s education (₹25 lakh today)', 2.5e6), ('House down payment (₹20 lakh today)', 2e6), ('Car (₹10 lakh today)', 1e6), ('Wedding (₹15 lakh today)', 1.5e6)]
_F20 = 5e6 * 1.06 ** 20
_lump = _g_cost / 1.12 ** 15
_crore = val(GP, amt=1e7, yrs=15, rate=12, infl=6)
_have = lambda s: C.sip_needed(max(_g_cost - s * 1.12 ** 15, 0), 12, 15)
_edu = val(GP, amt=2.5e6, yrs=10, rate=12, infl=6)
PAGES[GP] = dict(
    title='Goal Planning Calculator: Monthly SIP for a Goal | Indiabulls',
    desc='Free goal planning calculator: find the monthly SIP a goal needs, with inflation built in. Enter the cost today, years to go, inflation and return.',
    h1='Goal Planning Calculator', tail='Monthly SIP for Your Goal',
    lead='Use this goal planning calculator to find the monthly SIP a goal needs once inflation is counted. Enter what the goal costs today, the years to go and the return you expect.',
    family=['goal-planning-calculator', 'retirement-calculator', 'inflation-calculator', 'sip-calculator'],
    more=['retirement-calculator', 'step-up-sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'nps-calculator', 'sukanya-samriddhi-yojana-calculator'],
    cta='Start investing',
    note='Estimates only. Returns are not guaranteed and the return and inflation rates are your assumptions. Tax, exit loads and fund expenses are not included. Mutual fund investments are subject to market risks. Read all scheme related documents carefully.',
    sections=[
        dict(id='what-is', nav='What is goal planning', h2='What Is a Goal Planning Calculator?', blocks=[
            ('p', 'A goal planning calculator starts from the goal and works back to the monthly saving. You say what the goal costs in today’s prices and when you will need it, and it works out what the goal will cost by then and the SIP that builds that amount.'),
            ('p', 'Counting inflation is the point. A ₹50 lakh goal in 15 years, at an example 6% inflation, costs <b>' + inr(_g_cost) + '</b> on the day, not ₹50 lakh. At an example 12% a year, saving <b>' + inr(_g_sip) + '</b> a month gets there, with ' + inr(_g_inv) + ' put in and about ' + inr(_g_ret) + ' of growth.'),
            ('note', 'Rates are assumptions. Market-linked returns vary year to year and no fund can promise one. Use the answer to size a plan, then revisit it every year.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Goal Planning Calculator', blocks=[
            ('steps', [('Enter the goal’s cost today', 'What it would cost if you bought it now, from ₹1 lakh to ₹50 crore.'),
                       ('Set the inflation rate', 'How fast you expect the price of that goal to rise, from 0% to 12%. Education and healthcare may need a different rate from a car.'),
                       ('Add the return and the years', 'The yearly return you expect on your investment and the years until you need the money.'),
                       ('Read the result', 'The goal’s cost after inflation, the monthly SIP needed, and a year-by-year table of what you invest and the growth.')])]),
        dict(id='formula', nav='How it is worked out', h2='How the Monthly SIP for a Goal Is Calculated', blocks=[
            ('p', 'The calculator takes three steps, using the same SIP convention as the ' + lk('sip-calculator') + ':'),
            ('steps', [('Inflate the goal', 'Goal cost then = cost today × (1 + inflation)<sup>years</sup>.'),
                       ('Find the monthly rate', 'i = (1 + yearly return)<sup>1/12</sup> − 1, the monthly rate that compounds to your yearly return.'),
                       ('Solve for the SIP', 'SIP = goal cost then ÷ [ ((1 + i)<sup>n</sup> − 1) ÷ i × (1 + i) ], with n the number of months and each instalment invested at the start of its month.')]),
            ('p', 'For a goal of ₹50 lakh today, 15 years away, with 6% inflation and 12% a year return: the goal costs ₹50,00,000 × (1.06)<sup>15</sup> = <b>' + inr(_g_cost) + '</b>, and the SIP that reaches it is <b>' + inr(_g_sip) + '</b> a month.')]),
        dict(id='goal-table', nav='SIP for common goals', h2='Monthly SIP for Common Goals: Education, House, Car and Wedding', blocks=[
            ('p', 'The SIP each goal needs at 12% a year with 6% inflation, rounded up to the next ₹100 so the goal is met and not just approached. The costs are examples to show the size of the sum; replace them with your own in the calculator above.'),
            ('table', 'Monthly SIP needed for common goals at 12 percent a year with 6 percent inflation', ['Goal (cost today)'] + [f'In {y} years' for y in (5, 10, 15, 20)],
             [[g[0]] + [inr(up100(val(GP, amt=g[1], yrs=y, rate=12, infl=6))) for y in (5, 10, 15, 20)] for g in _goals], True),
            ('p', 'Several goals mean several SIPs. Work each out, add them up and check that the total fits your monthly budget. If it does not, move the later goals back or lower the cost.'),
            ('note', 'Costs of education, housing and weddings differ widely by place and choice. These numbers show the method, not the price of any course, home or event.')]),
        dict(id='inflation-effect', nav='Effect of inflation', h2='How Much Inflation Adds to a Goal', blocks=[
            ('p', 'Leaving inflation out is the commonest reason a plan falls short. For a goal that costs ₹25 lakh today and is 10 years away, at 12% a year return:'),
            ('table', 'The effect of inflation on a goal that costs 25 lakh rupees today, 10 years away', ['Inflation', 'Goal cost then', 'Monthly SIP needed', 'You invest in total'],
             [[('None' if f == 0 else f'{f}% a year'), inr(run(GP, amt=2.5e6, yrs=10, rate=12, infl=f)['sum']), inr(up100(val(GP, amt=2.5e6, yrs=10, rate=12, infl=f))), inr(run(GP, amt=2.5e6, yrs=10, rate=12, infl=f)['parts'][0])] for f in (0, 4, 6, 8)], False),
            ('p', 'At 6% inflation the SIP is ' + f'{val(GP, amt=2.5e6, yrs=10, rate=12, infl=6) / val(GP, amt=2.5e6, yrs=10, rate=12, infl=0):.2f}' + ' times what it would be with no inflation. To see what inflation does to any sum, use the ' + lk(IN) + '.')]),
        dict(id='returns-matrix', nav='Return and years', h2='How the Return and the Years Change the SIP', blocks=[
            ('p', 'The SIP for a goal of ₹50 lakh today, with 6% inflation, at four yearly returns and four time periods, rounded up to the next ₹100:'),
            ('matrix', matrix(GP, [(f'{r}% a year', {'rate': r, 'amt': 5000000, 'infl': 6}) for r in (8, 10, 12, 14)], [(f'{y} years', {'yrs': y}) for y in (10, 15, 20, 25)], sip_up, 'Return', 'Monthly SIP for a 50 lakh rupee goal at different returns and periods')),
            ('note', 'Time does more than the rate. Many people plan with a cautious return so that a weaker market still leaves the goal within reach.')]),
        dict(id='start-late', nav='Start early or late', h2='Start Early or Start Late: What the Same Goal Costs', blocks=[
            ('p', 'Take the same goal, ₹50 lakh in today’s prices, needed 20 years from now: it costs ' + inr(_F20) + ' then, at 6% inflation. The sum does not change if you start late; only the years of saving do. At 12% a year:'),
            ('table', 'The monthly SIP for a goal 20 years away, by when you start', ['You start', 'Years of SIP', 'Monthly SIP', 'You invest in total'],
             [[('Now' if d == 0 else f'After {d} years'), f'{20 - d} years', inr(up100(C.sip_needed(_F20, 12, 20 - d))), inr(up100(C.sip_needed(_F20, 12, 20 - d)) * 12 * (20 - d))] for d in (0, 2, 5, 10)], False),
            ('p', 'Starting 10 years late raises the monthly SIP to ' + f'{C.sip_needed(_F20, 12, 10) / C.sip_needed(_F20, 12, 20):.1f}' + ' times, and the total you invest rises as well. The early years carry the longest compounding.')]),
        dict(id='step-up', nav='Step-up SIP', h2='Reaching a Goal with a Step-Up SIP', blocks=[
            ('p', 'If your income grows, your SIP can too. A step-up SIP starts lower and rises by a set percentage each year, which makes the first years easier. For the ₹50 lakh goal, 15 years away, at 12% a year and 6% inflation (a cost then of ' + inr(_g_cost) + '):'),
            ('table', 'The starting SIP for a 50 lakh rupee goal 15 years away with a yearly step-up', ['Yearly step-up', 'Starting SIP', 'SIP in the last year', 'You invest in total'],
             [[('None' if s == 0 else f'{s}%'), inr(up100(_g_cost / stepped_fv(1, s, 12, 15)[0])), inr(up100(_g_cost / stepped_fv(1, s, 12, 15)[0]) * (1 + s / 100) ** 14),
               inr(up100(_g_cost / stepped_fv(1, s, 12, 15)[0]) * stepped_fv(1, s, 12, 15)[1])] for s in (0, 5, 10)], False),
            ('p', 'A 10% step-up cuts the starting SIP to about ' + f'{_g_cost / stepped_fv(1, 10, 12, 15)[0] / (_g_cost / stepped_fv(1, 0, 12, 15)[0]) * 100:.0f}' + '% of the flat one. Try your own numbers in the ' + lk('step-up-sip-calculator') + '.'),
            ('note', 'The step-up only works if your income rises to match it. Pick a rise you can sustain.')]),
        dict(id='have-savings', nav='If you already have savings', h2='If You Already Have Some Savings for the Goal', blocks=[
            ('p', 'Money you have set aside keeps growing too. Its future value reduces what the SIP has to build. For the ₹50 lakh goal, 15 years away, with money already put aside growing at 12% a year:'),
            ('table', 'The monthly SIP needed for a 50 lakh rupee goal 15 years away when part is already saved', ['Already saved', 'Grows to', 'Monthly SIP still needed'],
             [[('Nothing' if s == 0 else inr(s)), ('Not applicable' if s == 0 else inr(s * 1.12 ** 15)), inr(up100(_have(s)))] for s in (0, 200000, 500000, 1000000)], False),
            ('p', 'Putting the whole amount in a single go is another route. To reach the same goal with one sum today, ' + inr(_lump) + ' would do at 12% a year; the ' + lk('lumpsum-calculator') + ' lets you test it.')]),
        dict(id='horizon', nav='Match money to the goal', h2='Match the Investment to How Far Away the Goal Is', blocks=[
            ('features', [('calendar_month', 'Under 3 years', 'A short goal leaves little time to recover from a fall. Money needed soon is usually kept in lower-risk options, whose returns are also lower, so the SIP has to be larger.'),
                          ('schedule', '3 to 7 years', 'A medium goal can take some risk, but a fall close to the date can hurt. Many people move toward safer options as the date nears.'),
                          ('show_chart', 'Over 7 years', 'A long goal has time to ride out market ups and downs, and growth-oriented investments are often considered. The return is still not guaranteed.'),
                          ('shield', 'Review every year', 'Check the goal’s cost, your SIP and the return you assumed once a year, and adjust.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Goal Planning Calculator Leaves Out', blocks=[
            ('ul', ['<b>A guaranteed return.</b> The yearly return is your assumption, held steady for every year. Real returns vary.',
                    '<b>Tax and costs.</b> Tax on gains, exit loads and fund expenses reduce what you keep and are not included.',
                    '<b>One goal at a time.</b> To plan several goals, work each out and add the SIPs.',
                    '<b>Savings you already have.</b> Use the table above, or reduce the goal by the future value of what you hold.',
                    '<b>A change in the goal.</b> If the cost or the date moves, enter the new numbers. A goal such as retirement has its own calculator, the ' + lk('retirement-calculator') + '.'])]),
    ],
    faqs=[
        ('How do I calculate the monthly SIP I need for a goal?', 'First raise the goal’s cost for inflation: cost then = cost today × (1 + inflation)^years. Then divide by the SIP growth factor at your yearly return, with each instalment at the start of its month. The calculator above does both steps; the page shows the formula.'),
        ('How much SIP do I need for ₹1 crore in 15 years?', 'If ₹1 crore is the cost in today’s prices, with 6% inflation and a 12% yearly return, it takes about ' + inr(up100(_crore)) + ' a month. If ₹1 crore is the amount you want on the day, with no inflation added, set inflation to 0%. These are estimates, not promises.'),
        ('How much should I save for my child’s education?', 'Take what the course costs today, an inflation rate that fits education costs and the years to go. For ₹25 lakh today, 10 years away, at 12% return and 6% inflation, the SIP is about ' + inr(up100(_edu)) + ' a month. Use your own figures for the real cost.'),
        ('How do I plan the down payment for a house?', 'Set the down payment as the goal in today’s prices, then the years until you plan to buy and an inflation rate for property. For a ₹20 lakh down payment in 5 years at 12% return and 6% inflation, the SIP is about ' + inr(up100(val(GP, amt=2e6, yrs=5, rate=12, infl=6))) + ' a month.'),
        ('Should I include inflation when planning a goal?', 'Yes. Prices rise, so a goal that costs ₹50 lakh today costs more on the day. At an example 6% inflation, it costs ' + inr(_g_cost) + ' in 15 years. Leaving inflation out gives a SIP that is too small, so the goal is missed.'),
        ('What return should I assume for a goal?', 'There is no right number. Returns are not guaranteed and differ by investment, so test a cautious rate, a middle one and a hopeful one. The table above shows how much the SIP changes. Use a lower rate for goals that are close.'),
        ('What inflation rate should I use for a goal?', 'Use a rate that fits the goal. Education, healthcare and housing may rise faster or slower than prices in general, and the future is unknown. Try more than one rate, such as 4%, 6% and 8% as examples, and read recent published data for guidance.'),
        ('Is it better to start a SIP now or later for a goal?', 'Now, if you can. For a ₹50 lakh goal 20 years away, a SIP started now is about ' + inr(up100(C.sip_needed(_F20, 12, 20))) + ' a month at 12% and 6% inflation. Starting 10 years later it is about ' + inr(up100(C.sip_needed(_F20, 12, 10))) + '.'),
        ('Can a step-up SIP help me reach a goal?', 'Yes. A step-up SIP starts lower and rises every year with your income. For the ₹50 lakh goal 15 years away, a flat SIP of ' + inr(up100(_g_sip)) + ' can be replaced by a start of about ' + inr(up100(_g_cost / stepped_fv(1, 10, 12, 15)[0])) + ' with a 10% yearly step-up. Try the ' + lk('step-up-sip-calculator') + '.'),
        ('How do I plan for more than one goal?', 'Work out the SIP for each goal separately, then add them to see the total you need each month. If it is more than you can invest, move a later goal to a later date, lower its cost, or invest in the goal with the nearest date first.'),
        ('What if I already have some savings for the goal?', 'Let it grow and subtract its future value from the goal. For the ₹50 lakh goal 15 years away, ₹5,00,000 already saved grows to ' + inr(5e5 * 1.12 ** 15) + ' at 12%, which lowers the SIP from ' + inr(up100(_g_sip)) + ' to about ' + inr(up100(_have(500000))) + ' a month.'),
        ('Should I use a SIP or a lumpsum for a goal?', 'A SIP suits money from your monthly income, and a lumpsum suits money you hold now. To reach ' + inr(_g_cost) + ' in 15 years at 12% a year, a single sum of about ' + inr(_lump) + ' today would do. Many people use both; compare them with the ' + lk('lumpsum-calculator') + '.'),
        ('What if my goal is less than 3 years away?', 'A short time leaves little room to recover from a market fall, and a SIP in a market-linked fund can be worth less than you put in. Money needed soon is usually kept in lower-risk options, so use a lower return in the calculator.'),
        ('How is goal planning different from retirement planning?', 'Goal planning sizes a single cost, such as a car or a course. Retirement planning has to fund spending for many years after you stop earning, so it works out a corpus and the SIP that builds it. Use the ' + lk('retirement-calculator') + ' for that.'),
    ])
