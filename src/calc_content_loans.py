#!/usr/bin/env python3
"""The words of the three loan calculator pages: home loan, car loan and personal loan EMI calculators.

Written for these pages (17 Dec 2026). Every page takes a different angle on the same reducing-balance EMI: the home loan page is about the long loan (tenure, prepayment, a
floating rate that moves, what an EMI can borrow); the car loan page is about the price split (down payment against loan, tenure of 3 to 7 years, what else a car costs);
the personal loan page is about an unsecured loan (the rate, the processing fee, flat rate against reducing rate, a short tenure). Every number in a table or an answer is
worked out here from the same formula the calculator uses (src/calc_engine.py), so a table and the calculator cannot disagree. Rates in the examples are assumptions the
visitor can change; no lender's rate, product or policy is stated, and rules that change (tax, charges) are left to 'check the current rules'.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

HL, CL, PL = 'home-loan-emi-calculator', 'car-loan-emi-calculator', 'personal-loan-emi-calculator'


# ---------------------------------------------------------------- helpers: all on the calculator's own convention (reducing balance, monthly rate = yearly rate / 12)
def run(slug, amt, rate, yrs): return E.run(SPECS[slug], dict(amt=amt, rate=rate, yrs=yrs))
def emi(slug, amt, rate, yrs): return run(slug, amt, rate, yrs)['head']
def intr(slug, amt, rate, yrs): return run(slug, amt, rate, yrs)['parts'][1]
def tot(slug, amt, rate, yrs): return run(slug, amt, rate, yrs)['sum']
def span(m): return E.span(m)
def pct(x): return E.pct(x)


def repay(P, rate, e, extra=0.0, yearly=0.0):
    """Months and interest to clear P at rate (yearly %) paying e a month, plus `extra` more each month and `yearly` more in every 12th month."""
    r = rate / 1200; bal = P; m = 0; it = 0.0
    while bal > 0.005 and m < 1200:
        m += 1; i = bal * r; it += i
        pay = min(bal + i, e + extra + (yearly if m % 12 == 0 else 0)); bal = bal + i - pay
    return m, it


def borrow(e, rate, yrs):
    """The loan that a monthly EMI of e repays over yrs at rate."""
    r = rate / 1200; n = yrs * 12
    return e * ((1 + r) ** n - 1) / (r * (1 + r) ** n)


def eff_rate(P, rate, yrs, fee):
    """The yearly rate (monthly rate x 12) you really pay when a fee (a fraction of the loan) is cut from what you receive but the EMI is worked out on the whole loan."""
    e = P * (rate / 1200) * (1 + rate / 1200) ** (yrs * 12) / ((1 + rate / 1200) ** (yrs * 12) - 1); n = yrs * 12; net = P * (1 - fee)
    lo, hi = 0.0, 0.1
    for _ in range(80):
        mid = (lo + hi) / 2; pv = e * (1 - (1 + mid) ** -n) / mid
        if pv > net: lo = mid
        else: hi = mid
    return mid * 1200


def flat_to_reducing(flat, yrs):
    """The reducing-balance yearly rate that matches a flat rate: interest = P x flat x years, repaid in equal monthly instalments."""
    n = yrs * 12; e = (1 + flat / 100 * yrs) / n
    lo, hi = 0.0, 0.1
    for _ in range(80):
        mid = (lo + hi) / 2; pv = e * (1 - (1 + mid) ** -n) / mid
        if pv > 1: lo = mid
        else: hi = mid
    return mid * 1200


def L(n): return inr(n)
def cr(n): return inr(n)


PAGES = {}

# ================================================================ HOME LOAN
_h = run(HL, 5000000, 8.5, 20)
_h1 = _h['rows'][0]                                   # year 1: principal paid, interest paid
_h_first = _h1[2] / (_h1[1] + _h1[2])
_h30 = run(HL, 3000000, 8.5, 20)
_h15 = run(HL, 5000000, 8.5, 15); _h25 = run(HL, 5000000, 8.5, 25); _h30y = run(HL, 5000000, 8.5, 30)
_hm0, _hi0 = repay(5000000, 8.5, _h['head'])
_hm1, _hi1 = repay(5000000, 8.5, _h['head'], extra=5000)
_hm2, _hi2 = repay(5000000, 8.5, _h['head'], yearly=_h['head'])
_hm3, _hi3 = repay(5000000, 8.5, _h['head'], extra=10000)
_hr = [(r, repay(5000000, r, _h['head'])) for r in (8.5, 9, 9.5, 10)]
_h40 = run(HL, 4000000, 8.5, 20)
_hb = borrow(40000, 8.5, 20)
PAGES[HL] = dict(
    title='Home Loan EMI Calculator: EMI and Interest | Indiabulls',
    desc='Free home loan EMI calculator: enter the loan amount, interest rate and tenure to see your monthly EMI, total interest and a year-by-year repayment schedule.',
    h1='Home Loan EMI Calculator', tail='EMI, Interest and Repayment Schedule',
    lead='Use this home loan EMI calculator to find your monthly instalment, the total interest and how your repayment splits into principal and interest year by year, before you commit to a long loan.',
    family=['emi-calculator', HL, CL, PL],
    more=['emi-calculator', 'car-loan-emi-calculator', 'personal-loan-emi-calculator', 'sip-calculator', 'fd-calculator', 'income-tax-calculator'],
    cta='Start investing',
    note='Estimates only. The EMI here covers principal and interest on a reducing balance. Processing fees, insurance, charges for changing the loan and later changes in a floating rate are not included, and your lender’s EMI can differ slightly. The rate is your assumption.',
    sections=[
        dict(id='what-is', nav='What is a home loan EMI calculator', h2='What Is a Home Loan EMI Calculator?', blocks=[
            ('p', 'A home loan EMI calculator tells you the fixed amount you will pay every month to repay a loan taken to buy or build a home. You enter the loan amount, the yearly interest rate and the number of years, and it works out the monthly instalment, the interest over the whole loan and the total you repay.'),
            ('p', 'A home loan is usually the biggest and longest loan a family takes, so small changes in the rate or the tenure add up to lakhs of rupees. A ₹50 lakh loan at 8.5% over 20 years has an EMI of <b>' + inr(_h['head']) + '</b> and costs <b>' + inr(_h['parts'][1]) + '</b> in interest, ' + pct(_h['parts'][1] / 5000000 * 100) + ' of the amount borrowed. Seeing that before you sign lets you pick a tenure and a loan size you are comfortable with.'),
            ('note', 'The 8.5% here is only an assumption so that you have a number to start with. Use the rate in your own offer.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Home Loan EMI Calculator', blocks=[
            ('steps', [('Enter the loan amount', 'The amount you plan to borrow, after your down payment. Drag the slider or type it in.'),
                       ('Set the interest rate', 'The yearly rate in your offer. If you are still comparing, try two or three rates and see how the EMI moves.'),
                       ('Choose the tenure', 'The number of years you want to take to repay. Try a shorter one to see how much interest it saves.'),
                       ('Read the result', 'See the monthly EMI, the total interest, the total payment and, for each year, how much of your payments went to principal and how much to interest.')])]),
        dict(id='formula', nav='Formula', h2='Home Loan EMI Formula: How the EMI Is Calculated', blocks=[
            ('p', 'Home loans use a reducing balance: each month the interest is charged only on the part of the loan you still owe. The EMI that clears the loan in exactly n months is:'),
            ('formula', 'EMI = P × i × (1 + i)<sup>n</sup> ÷ [ (1 + i)<sup>n</sup> − 1 ]'),
            ('ul', ['<b>P</b> is the loan amount.', '<b>i</b> is the monthly interest rate: the yearly rate ÷ 12 ÷ 100.', '<b>n</b> is the number of monthly instalments: the years × 12.']),
            ('p', 'For <b>₹50,00,000 at 8.5% for 20 years</b>: i = 8.5 ÷ 12 ÷ 100 = <b>' + f'{8.5 / 12:.4f}' + '%</b> and n = 240. The EMI is <b>' + inr(_h['head']) + '</b>, so you repay ' + inr(_h['sum']) + ' in all.'),
            ('h3', 'Why the first years are mostly interest'),
            ('p', 'In year 1 of this loan you pay ' + inr(_h1[1] + _h1[2]) + ', and ' + inr(_h1[2]) + ' of it (' + f'{_h_first * 100:.0f}' + '%) is interest; only ' + inr(_h1[1]) + ' reduces the loan. The balance is at its highest at the start, so the interest is too. Each year the principal share grows, which is why a prepayment made early saves much more than one made late.')]),
        dict(id='returns-table', nav='EMI table', h2='Home Loan EMI for Different Amounts and Rates', blocks=[
            ('p', 'The monthly EMI on a 20-year loan. Find your loan amount down the side and the rate across the top; the calculator above does the same for any figure in between.'),
            ('matrix', matrix(HL, [(inr(a), {'amt': a}) for a in (3000000, 5000000, 7500000, 10000000)], [(f'{r}%', {'rate': r}) for r in (8, 8.5, 9, 9.5)],
                              lambda s, o: inr(emi(HL, o['amt'], o['rate'], 20)), 'Loan amount', 'Monthly EMI on a 20 year home loan at different interest rates')),
            ('note', 'Half a percentage point on a ₹50 lakh loan changes the EMI by ' + inr(emi(HL, 5000000, 9, 20) - emi(HL, 5000000, 8.5, 20)) + ' a month, ' + inr((emi(HL, 5000000, 9, 20) - emi(HL, 5000000, 8.5, 20)) * 240) + ' over 20 years.')]),
        dict(id='tenure', nav='Tenure and interest', h2='How the Tenure Changes the Interest You Pay', blocks=[
            ('p', 'On a ₹50 lakh loan at 8.5%, a longer tenure gives a smaller EMI and a much bigger interest bill:'),
            ('table', 'EMI, total interest and total payment for a 50 lakh rupee home loan at 8.5 percent for different tenures', ['Tenure', 'Monthly EMI', 'Total interest', 'Total payment'],
             [[f'{y} years', inr(r['head']), inr(r['parts'][1]), inr(r['sum'])] for y in (10, 15, 20, 25, 30) for r in [run(HL, 5000000, 8.5, y)]], False),
            ('note', 'Moving from 20 to 30 years lowers the EMI by ' + inr(_h['head'] - _h30y['head']) + ' a month but adds ' + inr(_h30y['parts'][1] - _h['parts'][1]) + ' of interest. Pick the shortest tenure whose EMI fits your budget with room to spare.')]),
        dict(id='afford', nav='What an EMI can borrow', h2='How Much Home Loan Does Your EMI Support?', blocks=[
            ('p', 'Turn the question round: start with the EMI you can pay comfortably each month and see how large a loan it repays at 8.5%.'),
            ('matrix', matrix(HL, [(inr(e), {'e': e}) for e in (25000, 40000, 60000, 80000)], [(f'{y} years', {'y': y}) for y in (15, 20, 25, 30)],
                              lambda s, o: inr(borrow(o['e'], 8.5, o['y'])), 'Monthly EMI', 'Home loan that a monthly EMI repays at 8.5 percent')),
            ('p', 'An EMI of ₹40,000 repays a loan of about ' + inr(_hb) + ' over 20 years. Lenders decide how much they will lend after looking at your income, your other EMIs and your credit history, so treat this as a way to size your budget, not as the amount you will be offered.')]),
        dict(id='prepay', nav='Prepayment', h2='What Prepaying a Home Loan Can Save', blocks=[
            ('p', 'Paying extra towards the principal means interest is charged on a smaller balance from then on, so the loan ends sooner. For the ₹50 lakh, 8.5%, 20-year loan, keeping the EMI at ' + inr(_h['head']) + ' and adding:'),
            ('table', 'Time to repay and interest saved on a 50 lakh rupee home loan with extra payments', ['Extra payment', 'Time to repay', 'Total interest', 'Interest saved'],
             [['No extra payment', span(_hm0), inr(_hi0), inr(0)],
              ['₹5,000 every month', span(_hm1), inr(_hi1), inr(_hi0 - _hi1)],
              ['₹10,000 every month', span(_hm3), inr(_hi3), inr(_hi0 - _hi3)],
              ['One extra EMI every year', span(_hm2), inr(_hi2), inr(_hi0 - _hi2)]], True),
            ('note', 'These figures assume the extra amount goes straight to the principal and the rate does not change. Check with your lender how part-payments are applied and whether any charge applies.')]),
        dict(id='rate', nav='If the rate moves', h2='What Happens If Your Floating Rate Goes Up?', blocks=[
            ('p', 'On a floating-rate loan the lender can change the rate when its benchmark moves. It then raises your EMI, or keeps the EMI and stretches the tenure. For the same ₹50 lakh loan, here is each choice if the rate rises from 8.5%:'),
            ('table', 'What a higher rate does to the EMI or the tenure of a 50 lakh rupee, 20 year home loan', ['New rate', 'EMI if the tenure stays 20 years', 'Time to repay if the EMI stays'],
             [[f'{r}%', inr(emi(HL, 5000000, r, 20)), span(m)] for r, (m, i) in _hr], True),
            ('note', 'Plug your own numbers into the calculator and keep some room in your budget for a rise: a loan you can only just afford at today’s rate is a risk if the rate moves.')]),
        dict(id='points', nav='Ways to lower the cost', h2='How to Lower Your Home Loan EMI and Total Interest', blocks=[
            ('features', [('account_balance_wallet', 'A larger down payment', 'Borrowing ₹40 lakh instead of ₹50 lakh for the same home and the same terms cuts the interest from ' + inr(_h['parts'][1]) + ' to ' + inr(_h40['parts'][1]) + '.'),
                          ('schedule', 'A shorter tenure', 'The EMI is higher, but you pay far less interest in all. Choose the shortest tenure you can keep up without strain.'),
                          ('check_circle', 'Prepay when you can', 'A bonus or a maturing deposit put against the loan early saves the most, because early balances are the largest.'),
                          ('tune', 'Review the rate', 'Compare your rate with what is offered now and ask your lender what it takes to move to a lower one. Check any fee before you switch.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Calculator Does Not Include', blocks=[
            ('p', 'The EMI is only part of what a home costs. These sit outside the number above, so add them when you plan:'),
            ('ul', ['<b>Down payment.</b> The part of the price you pay from your own money; the loan covers the rest.',
                    '<b>Processing and other fees.</b> Lenders usually charge a fee on the loan, plus charges for legal checks and valuation. Ask for the full list in writing.',
                    '<b>Stamp duty and registration.</b> Paid when the property is registered, and different from state to state.',
                    '<b>Insurance.</b> Some loans come with a life or property cover whose premium may be added to the loan or paid separately.',
                    '<b>A change in the rate.</b> On a floating-rate loan your EMI or tenure moves with the lender’s rate.']),
            ('note', 'Tax rules for home loan interest and principal can change. Check the current rules or ask a tax adviser before you count on a deduction.')]),
    ],
    faqs=[
        ('How do I calculate the EMI of a home loan?', 'EMI = P × i × (1 + i)^n ÷ [(1 + i)^n − 1], where P is the loan, i is the monthly rate (yearly rate ÷ 12 ÷ 100) and n is the number of months. Or enter the amount, rate and tenure in the calculator above and read the EMI.'),
        ('What is the EMI on a ₹50 lakh home loan?', 'At an assumed 8.5% a year for 20 years, the EMI on ₹50 lakh is ' + inr(_h['head']) + ' and the total interest is ' + inr(_h['parts'][1]) + '. At 15 years the EMI is ' + inr(_h15['head']) + '. Change the rate to match your offer.'),
        ('What is the EMI on a ₹30 lakh home loan?', 'At an assumed 8.5% for 20 years, the EMI on ₹30 lakh is ' + inr(_h30['head']) + ', with ' + inr(_h30['parts'][1]) + ' in interest over the loan. The EMI rises or falls by roughly this much for every ₹1 lakh you borrow more or less: ' + inr(_h30['head'] / 30) + '.'),
        ('What decides how much home loan I can get?', 'Lenders look at your income and its stability, your existing EMIs, your credit history, your age, the value of the property and the tenure. They then decide the amount, the rate and the terms. The calculator shows the EMI of a loan; it cannot tell you whether it will be approved.'),
        ('Should I choose a fixed or a floating rate?', 'With a fixed rate the EMI stays the same for the period it applies, but the rate may be higher at the start. With a floating rate the EMI or tenure moves with the lender’s rate. Ask for both options in writing and test each in the calculator.'),
        ('What happens to my EMI if the interest rate rises?', 'Either the EMI goes up or the tenure gets longer, depending on how your lender applies the change. On the ₹50 lakh example, a rise from 8.5% to 9.5% at the same EMI stretches the loan to ' + span(_hr[2][1][0]) + ' from ' + span(_hm0) + '. Check your loan statement after a rate change.'),
        ('Does prepaying my home loan reduce the interest?', 'Yes. Part-payments cut the principal, so less interest is charged later. On the example loan, one extra EMI a year ends the loan in ' + span(_hm2) + ' and saves ' + inr(_hi0 - _hi2) + ' of interest. Early prepayments save the most.'),
        ('How much does a bigger down payment save?', 'Borrowing less cuts the EMI and the interest in proportion. On the example, a ₹40 lakh loan instead of ₹50 lakh lowers the EMI from ' + inr(_h['head']) + ' to ' + inr(_h40['head']) + ' and the total interest by ' + inr(_h['parts'][1] - _h40['parts'][1]) + '.'),
        ('Which tenure is best for a home loan?', 'The shortest one whose EMI fits your budget comfortably. On ₹50 lakh at 8.5%, 15 years costs ' + inr(_h15['parts'][1]) + ' in interest and 25 years costs ' + inr(_h25['parts'][1]) + '. A longer tenure lowers the EMI, but you pay for it in interest.'),
        ('How much home loan can I afford on a ₹40,000 EMI?', 'At an assumed 8.5% a year over 20 years, an EMI of ₹40,000 repays about ' + inr(_hb) + '. A longer tenure or a lower rate raises that; a higher rate lowers it. The table above shows other EMIs and tenures.'),
        ('Is there a tax benefit on a home loan?', 'Under the old tax regime, home loan interest and principal repayment can qualify for deductions within limits, and the new regime generally does not allow most of them. The limits and conditions change, so check the current rules or ask a tax adviser.'),
        ('What is the processing fee on a home loan?', 'It is a one-time charge for handling the application, set by the lender, usually as a share of the loan amount plus tax. It is not part of the EMI. Ask for the fee and all other charges in writing before you accept an offer.'),
        ('Can I change the tenure or the rate after the loan starts?', 'Many lenders allow a change of tenure or a switch to a different rate, sometimes with a fee. Terms differ by lender, so ask. Once you know the new rate or tenure, enter it in the calculator to see the new EMI and the interest.'),
    ])

# ================================================================ CAR LOAN
_c = run(CL, 1000000, 9.5, 5)
_c1 = _c['rows'][0]
_price = 1200000
_cd = {d: run(CL, _price * (100 - d) / 100, 9.5, 5) for d in (10, 20, 30)}
_c8 = {y: run(CL, 800000, 9.5, y) for y in (3, 4, 5, 6, 7)}
_c15 = run(CL, 1500000, 9.5, 7)
_c5l = run(CL, 500000, 9.5, 5)
_c3 = run(CL, 1000000, 9.5, 3); _c7 = run(CL, 1000000, 9.5, 7)
_cr = {r: run(CL, 1000000, r, 5) for r in (8.5, 9.5, 10.5, 11.5)}
PAGES[CL] = dict(
    title='Car Loan EMI Calculator: Monthly EMI and Interest | Indiabulls',
    desc='Free car loan EMI calculator: enter the loan amount, rate and tenure of 1 to 8 years to see your monthly EMI, total interest and the full cost of the car.',
    h1='Car Loan EMI Calculator', tail='Monthly EMI and Total Cost',
    lead='Use this car loan EMI calculator to see the monthly instalment and the interest on a car loan, and to find the down payment and tenure that keep the full cost of the car in check.',
    family=['emi-calculator', 'home-loan-emi-calculator', CL, PL],
    more=['emi-calculator', 'home-loan-emi-calculator', 'personal-loan-emi-calculator', 'sip-calculator', 'fd-calculator', 'income-tax-calculator'],
    cta='Start investing',
    note='Estimates only. The EMI covers principal and interest on a reducing balance. Processing and documentation fees, insurance, charges for closing the loan early and the running costs of the car are not included. The rate is your assumption.',
    sections=[
        dict(id='what-is', nav='What is a car loan EMI calculator', h2='What Is a Car Loan EMI Calculator?', blocks=[
            ('p', 'A car loan EMI calculator works out the fixed amount you pay each month to repay a loan taken to buy a car. You enter the loan amount, the yearly interest rate and the tenure, and it shows the EMI, the interest you will pay and the total you repay.'),
            ('p', 'Car loans are shorter than home loans, so the tenure you pick matters in a different way: a longer loan lowers the EMI but you pay interest on a car that loses value as the years pass. A ₹10 lakh loan at 9.5% over 5 years has an EMI of <b>' + inr(_c['head']) + '</b> and costs <b>' + inr(_c['parts'][1]) + '</b> in interest.'),
            ('note', 'The 9.5% is an assumption so that you have a figure to start from. Use the rate in your own offer.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Car Loan EMI Calculator', blocks=[
            ('steps', [('Work out the loan amount', 'Take the price of the car you want and subtract the down payment you will make. The result is what you will borrow.'),
                       ('Set the interest rate', 'The yearly rate in your offer, or a few rates to compare.'),
                       ('Choose the tenure', 'Pick from 1 to 8 years. Most buyers compare 3, 5 and 7 years; the table below shows what each costs.'),
                       ('Read the result', 'See the monthly EMI, the total interest, the total payment and the year-by-year split between principal and interest.')])]),
        dict(id='formula', nav='Formula', h2='Car Loan EMI Formula: How the EMI Is Calculated', blocks=[
            ('p', 'A car loan works on a reducing balance: interest each month is charged on what you still owe, so it falls as you repay.'),
            ('formula', 'EMI = P × i × (1 + i)<sup>n</sup> ÷ [ (1 + i)<sup>n</sup> − 1 ]'),
            ('ul', ['<b>P</b> is the loan amount.', '<b>i</b> is the monthly interest rate: the yearly rate ÷ 12 ÷ 100.', '<b>n</b> is the number of monthly instalments: the years × 12.']),
            ('p', 'For <b>₹10,00,000 at 9.5% for 5 years</b>: i = 9.5 ÷ 12 ÷ 100 = <b>' + f'{9.5 / 12:.4f}' + '%</b> and n = 60. The EMI is <b>' + inr(_c['head']) + '</b>, so you repay ' + inr(_c['sum']) + ' in all, of which ' + inr(_c['parts'][1]) + ' is interest. In the first year ' + inr(_c1[2]) + ' of your ' + inr(_c1[1] + _c1[2]) + ' in payments is interest.'),
            ('note', 'Some sellers quote a flat rate, where interest is charged on the full amount for the whole loan. It looks lower than a reducing rate but costs more. Ask which one you are being quoted; the personal loan page shows the difference.')]),
        dict(id='price-split', nav='Down payment', h2='Down Payment or Loan: What a Car Really Costs', blocks=[
            ('p', 'Say the on-road price of the car is ' + inr(_price) + ' and you borrow the rest at 9.5% for 5 years. The more you pay up front, the smaller the loan, the EMI and the interest:'),
            ('table', 'Loan, EMI, interest and total cost for a 12 lakh rupee car at different down payments', ['Down payment', 'Loan amount', 'Monthly EMI', 'Total interest', 'Total cost of the car'],
             [[f'{d}% (' + inr(_price * d / 100) + ')', inr(_price * (100 - d) / 100), inr(r['head']), inr(r['parts'][1]), inr(_price * d / 100 + r['sum'])] for d, r in _cd.items()], False),
            ('p', 'The total cost is the down payment plus everything you repay. Going from a 10% to a 30% down payment cuts the interest by ' + inr(_cd[10]['parts'][1] - _cd[30]['parts'][1]) + '. How much of the on-road price a lender will finance is its decision, so ask before you plan the down payment.')]),
        dict(id='returns-table', nav='EMI table', h2='Car Loan EMI for Different Amounts and Rates', blocks=[
            ('p', 'The monthly EMI on a 5-year car loan.'),
            ('matrix', matrix(CL, [(inr(a), {'amt': a}) for a in (500000, 800000, 1000000, 1500000)], [(f'{r}%', {'rate': r}) for r in (8.5, 9.5, 10.5, 11.5)],
                              lambda s, o: inr(emi(CL, o['amt'], o['rate'], 5)), 'Loan amount', 'Monthly EMI on a 5 year car loan at different interest rates')),
            ('note', 'On a ₹10 lakh loan, each extra percentage point adds about ' + inr((_cr[11.5]['head'] - _cr[8.5]['head']) / 3) + ' to the EMI and ' + inr((_cr[11.5]['parts'][1] - _cr[8.5]['parts'][1]) / 3) + ' to the interest.')]),
        dict(id='tenure', nav='3 to 7 years', h2='Car Loan Tenure: 3, 4, 5, 6 or 7 Years?', blocks=[
            ('p', 'For an ₹8 lakh loan at 9.5%, every extra year lowers the EMI and raises the interest:'),
            ('table', 'EMI, total interest and total payment for an 8 lakh rupee car loan at 9.5 percent for different tenures', ['Tenure', 'Monthly EMI', 'Total interest', 'Total payment'],
             [[f'{y} years', inr(r['head']), inr(r['parts'][1]), inr(r['sum'])] for y, r in _c8.items()], False),
            ('note', 'Moving from 3 to 7 years lowers the EMI by ' + inr(_c8[3]['head'] - _c8[7]['head']) + ' but adds ' + inr(_c8[7]['parts'][1] - _c8[3]['parts'][1]) + ' of interest. A car also loses value as it ages, so a long loan means you owe money for years on an asset worth less each year.')]),
        dict(id='running', nav='Beyond the EMI', h2='The EMI Is Not the Only Monthly Cost of a Car', blocks=[
            ('p', 'Before you settle on an EMI, add what the car costs to keep. None of these are in the calculator, and they come on top of the instalment:'),
            ('features', [('shield', 'Insurance', 'A car needs insurance every year, and the premium renews with it. It is not a one-time cost.'),
                          ('tune', 'Fuel and charging', 'Depends on how far you drive and on the car. Work it out from your own daily use.'),
                          ('calendar_month', 'Servicing and repairs', 'Regular service, tyres and wear items, and bigger repairs as the car ages.'),
                          ('apartment', 'Parking and tolls', 'Paid parking, society charges and highway tolls add up in many cities.')])]),
        dict(id='points', nav='Ways to lower the cost', h2='How to Lower the Cost of a Car Loan', blocks=[
            ('features', [('account_balance_wallet', 'Pay more up front', 'A bigger down payment means a smaller loan, a lower EMI and less interest.'),
                          ('schedule', 'Keep the tenure short', 'A 3-year loan on ₹10 lakh costs ' + inr(_c3['parts'][1]) + ' in interest; a 7-year loan costs ' + inr(_c7['parts'][1]) + '. Choose the shortest tenure you can pay easily.'),
                          ('tune', 'Compare the rate, not the EMI', 'Ask for the rate, the tenure and every fee, then test each offer here. A low EMI can hide a long tenure or a high rate.'),
                          ('check_circle', 'Prepay when you can', 'Paying extra reduces the principal early, so the interest falls. Check what your loan says about part-payment and closing early.')])]),
    ],
    faqs=[
        ('How is a car loan EMI calculated?', 'EMI = P × i × (1 + i)^n ÷ [(1 + i)^n − 1], where P is the loan, i is the monthly rate (yearly rate ÷ 12 ÷ 100) and n is the number of months. Enter the amount, rate and tenure above to see it worked out.'),
        ('What is the EMI on a ₹10 lakh car loan?', 'At an assumed 9.5% a year for 5 years, the EMI is ' + inr(_c['head']) + ' and the total interest is ' + inr(_c['parts'][1]) + '. For 3 years the EMI is ' + inr(_c3['head']) + ' and for 7 years it is ' + inr(_c7['head']) + '. Use your own rate.'),
        ('What is the EMI on a ₹5 lakh car loan?', 'At an assumed 9.5% for 5 years, the EMI on ₹5 lakh is ' + inr(_c5l['head']) + ' with ' + inr(_c5l['parts'][1]) + ' in interest. The EMI scales with the loan, so it is half the EMI on ₹10 lakh at the same rate and tenure.'),
        ('Is a car loan given on the ex-showroom or the on-road price?', 'It depends on the lender, the car and your profile. The on-road price adds registration, road tax and insurance to the showroom price. Ask the lender what share of the price it will finance, and plan your down payment around that.'),
        ('How much down payment should I make on a car?', 'There is no single right figure, but a larger one lowers the loan and the interest. On a ₹12 lakh car at 9.5% for 5 years, paying 30% instead of 10% cuts the interest by ' + inr(_cd[10]['parts'][1] - _cd[30]['parts'][1]) + '. Keep some savings back for insurance and running costs.'),
        ('What is the best tenure for a car loan?', 'The shortest one whose EMI fits your budget. On ₹8 lakh at 9.5%, 3 years costs ' + inr(_c8[3]['parts'][1]) + ' in interest and 7 years costs ' + inr(_c8[7]['parts'][1]) + '. A long tenure also means you owe money on a car that is losing value.'),
        ('Is the EMI different on a 7-year car loan?', 'Yes. On ₹15 lakh at an assumed 9.5%, a 7-year loan has an EMI of ' + inr(_c15['head']) + ' and costs ' + inr(_c15['parts'][1]) + ' in interest. Longer tenures lower the EMI and raise the total cost. Check which tenures your lender offers.'),
        ('Is a used car loan different from a new car loan?', 'Lenders often treat used cars differently, for example in the rate, the tenure and how much they finance, because the car is older. Terms vary, so ask for the offer in writing and test the rate and tenure in the calculator.'),
        ('What is hypothecation on a car loan?', 'The lender has a claim on the car until the loan is repaid, and this is noted on the registration certificate. You own and use the car, but cannot sell it freely. After the last EMI you ask the lender for a no-objection certificate and have the entry removed.'),
        ('Is the interest rate on a car loan fixed or floating?', 'Many car loans are offered at a fixed rate, so the EMI does not change. But terms differ by lender and loan, so confirm it in your offer. If a rate can change, try the calculator at a higher rate to see how much room you have.'),
        ('What charges come with a car loan besides the EMI?', 'Look for a processing fee, documentation and stamp charges, any charge for closing the loan early, late payment charges and the cost of insurance. The calculator does not include them, so add them to the cost of the car.'),
        ('Can I prepay or close my car loan early?', 'Usually yes, but terms differ. Some lenders charge a fee on part-payment or foreclosure and some allow it only after a number of EMIs. Check your loan agreement and the current rules. Paying early cuts the interest you pay.'),
    ])

# ================================================================ PERSONAL LOAN
_p = run(PL, 500000, 12, 5)
_p1 = _p['rows'][0]
_pr = {r: run(PL, 500000, r, 3) for r in (10, 12, 14, 18, 24)}
_p3 = {y: run(PL, 300000, 12, y) for y in (1, 2, 3, 5, 7)}
_p10 = run(PL, 1000000, 12, 5)
_pf = {f: eff_rate(500000, 12, 3, f / 100) for f in (0, 1, 2, 3)}
_pfl = {f: flat_to_reducing(f, 3) for f in (7, 8, 9, 10)}
_pf8 = 300000 * (1 + .08 * 3) / 36
_p5l3 = run(PL, 500000, 12, 3)
PAGES[PL] = dict(
    title='Personal Loan EMI Calculator: EMI and Interest | Indiabulls',
    desc='Free personal loan EMI calculator: enter the amount, rate and tenure to see your monthly EMI and total interest, and what a processing fee adds to the cost.',
    h1='Personal Loan EMI Calculator', tail='EMI, Interest and True Cost',
    lead='Use this personal loan EMI calculator to find the monthly instalment and the interest on an unsecured loan, and to see how the rate, the tenure and the processing fee change what you really pay.',
    family=['emi-calculator', 'home-loan-emi-calculator', 'car-loan-emi-calculator', PL],
    more=['emi-calculator', 'home-loan-emi-calculator', 'car-loan-emi-calculator', 'sip-calculator', 'fd-calculator', 'income-tax-calculator'],
    cta='Start investing',
    note='Estimates only. The EMI covers principal and interest on a reducing balance. Processing fees, taxes on the fee, insurance, late payment charges and charges for closing the loan early are not included. The rate is your assumption.',
    sections=[
        dict(id='what-is', nav='What is a personal loan EMI calculator', h2='What Is a Personal Loan EMI Calculator?', blocks=[
            ('p', 'A personal loan EMI calculator tells you the fixed amount you will pay each month on a personal loan. You enter the amount, the yearly interest rate and the tenure, and it shows the EMI, the interest and the total repayment.'),
            ('p', 'A personal loan is unsecured: you pledge no home, car or deposit against it. Lenders price that risk into the rate, so the rate is usually higher than on a loan secured against an asset, and the tenure is shorter. A ₹5 lakh loan at 12% over 5 years has an EMI of <b>' + inr(_p['head']) + '</b> and costs <b>' + inr(_p['parts'][1]) + '</b> in interest.'),
            ('note', 'The 12% is an assumption so that you have a figure to start from. Your rate depends on the lender and on your profile; use the rate in your offer.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Personal Loan EMI Calculator', blocks=[
            ('steps', [('Enter the loan amount', 'Borrow only what you need. A personal loan costs more than most other loans, so a smaller amount saves real money.'),
                       ('Set the interest rate', 'The yearly reducing-balance rate in your offer. If you were quoted a flat rate, convert it first; the table below does that.'),
                       ('Choose the tenure', 'Pick from 1 to 7 years. A shorter tenure raises the EMI but cuts the interest sharply.'),
                       ('Read the result', 'See the monthly EMI, the total interest, the total payment and the year-by-year split between principal and interest.')])]),
        dict(id='formula', nav='Formula', h2='Personal Loan EMI Formula: How the EMI Is Calculated', blocks=[
            ('p', 'Personal loans are repaid in equal monthly instalments, with interest charged each month on the balance you still owe.'),
            ('formula', 'EMI = P × i × (1 + i)<sup>n</sup> ÷ [ (1 + i)<sup>n</sup> − 1 ]'),
            ('ul', ['<b>P</b> is the loan amount.', '<b>i</b> is the monthly interest rate: the yearly rate ÷ 12 ÷ 100.', '<b>n</b> is the number of monthly instalments: the years × 12.']),
            ('p', 'For <b>₹5,00,000 at 12% for 5 years</b>: i = <b>1%</b> and n = 60. The EMI is <b>' + inr(_p['head']) + '</b>, so you repay ' + inr(_p['sum']) + ' in all. In year 1 you pay ' + inr(_p1[1] + _p1[2]) + ', and ' + inr(_p1[2]) + ' of it is interest.')]),
        dict(id='returns-table', nav='EMI table', h2='Personal Loan EMI for Different Amounts and Tenures', blocks=[
            ('p', 'The monthly EMI at an assumed 12% a year. Compare how a longer tenure shrinks the EMI.'),
            ('matrix', matrix(PL, [(inr(a), {'amt': a}) for a in (100000, 300000, 500000, 1000000)], [(f'{y} year' + ('s' if y > 1 else ''), {'yrs': y}) for y in (1, 2, 3, 5)],
                              lambda s, o: inr(emi(PL, o['amt'], 12, o['yrs'])), 'Loan amount', 'Monthly EMI on a personal loan at 12 percent for different tenures')),
            ('note', 'Doubling the loan doubles the EMI at the same rate and tenure. Check that the EMI you land on fits comfortably within your monthly income.')]),
        dict(id='rate', nav='Rate and interest', h2='How Much the Rate Changes What You Pay', blocks=[
            ('p', 'Because personal loan rates span a wide range, the rate matters more here than on a secured loan. For a ₹5 lakh loan over 3 years:'),
            ('table', 'EMI, total interest and total payment for a 5 lakh rupee personal loan over 3 years at different rates', ['Interest rate', 'Monthly EMI', 'Total interest', 'Total payment'],
             [[f'{r}%', inr(x['head']), inr(x['parts'][1]), inr(x['sum'])] for r, x in _pr.items()], False),
            ('note', 'Moving from ' + '10% to 18% adds ' + inr(_pr[18]['parts'][1] - _pr[10]['parts'][1]) + ' of interest on this loan. Ask lenders for their rate and fees, compare the total cost, and avoid borrowing from the first source you find.')]),
        dict(id='fee', nav='Processing fee', h2='How a Processing Fee Raises the Rate You Really Pay', blocks=[
            ('p', 'A processing fee is usually taken out of the amount you receive, but your EMI is worked out on the full loan. So you pay interest on money you never got. The effect for a ₹5 lakh loan at 12% over 3 years, if the fee were a given percentage of the loan:'),
            ('table', 'The yearly rate you really pay on a 5 lakh rupee, 3 year personal loan at 12 percent when a processing fee is deducted', ['Processing fee', 'Amount you receive', 'EMI', 'Rate you really pay'],
             [[f'{f}%' if f else 'No fee', inr(500000 * (1 - f / 100)), inr(_p5l3['head']), pct(_pf[f])] for f in (0, 1, 2, 3)], False),
            ('note', 'These fees are assumptions to show the effect; your lender sets its own and may add tax on top. Ask for the fee in writing and compare offers on the rate you really pay.')]),
        dict(id='flat', nav='Flat vs reducing rate', h2='Flat Rate vs Reducing Rate: Why a Flat Rate Costs More', blocks=[
            ('p', 'Some quotes use a flat rate: interest is worked out on the whole loan for the whole tenure, however much you have already repaid. A reducing rate charges interest only on what you still owe. A flat rate looks lower but costs more. For a ₹3 lakh loan over 3 years:'),
            ('table', 'The reducing balance rate that equals a flat rate on a 3 year personal loan', ['Flat rate', 'EMI on 3 lakh rupees', 'Same cost as a reducing rate of'],
             [[f'{f}%', inr(300000 * (1 + f / 100 * 3) / 36), pct(_pfl[f])] for f in (7, 8, 9, 10)], False),
            ('p', 'A flat rate of 8% gives an EMI of ' + inr(_pf8) + ' and costs the same as a reducing rate of about ' + pct(_pfl[8]) + '. This calculator takes the reducing rate, so enter that figure when you compare.')]),
        dict(id='tenure', nav='Short tenure', h2='Why a Short Tenure Pays Off on a Personal Loan', blocks=[
            ('p', 'Interest is high on this kind of loan, so a shorter tenure saves more than on a home loan. For ₹3 lakh at 12%:'),
            ('table', 'EMI, total interest and total payment for a 3 lakh rupee personal loan at 12 percent for different tenures', ['Tenure', 'Monthly EMI', 'Total interest', 'Total payment'],
             [[f'{y} year' + ('s' if y > 1 else ''), inr(x['head']), inr(x['parts'][1]), inr(x['sum'])] for y, x in _p3.items()], False),
            ('note', 'A 7-year loan costs ' + inr(_p3[7]['parts'][1]) + ' in interest against ' + inr(_p3[2]['parts'][1]) + ' for 2 years. Choose the shortest tenure whose EMI you can pay without cutting into your savings.')]),
        dict(id='points', nav='Ways to lower the cost', h2='How to Lower the Cost of a Personal Loan', blocks=[
            ('features', [('account_balance_wallet', 'Borrow only what you need', 'The interest is on every rupee you borrow. A lower loan is the surest way to pay less.'),
                          ('schedule', 'Keep the tenure short', 'On ₹3 lakh at 12%, 2 years costs ' + inr(_p3[2]['parts'][1]) + ' in interest and 5 years costs ' + inr(_p3[5]['parts'][1]) + '.'),
                          ('star', 'Look after your credit record', 'Lenders look at your repayment history when they set a rate. Paying every bill and EMI on time helps your credit score over time.'),
                          ('check_circle', 'Compare the total cost', 'Look at the rate, the processing fee and the charges for closing early together. Test each offer here.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Calculator Does Not Include', blocks=[
            ('ul', ['<b>Processing fee.</b> Usually a share of the loan amount plus tax, taken from what you receive. The fee table above shows its effect.',
                    '<b>Insurance.</b> Some lenders offer a cover on the loan; the premium is an added cost.',
                    '<b>Late payment charges.</b> A missed EMI can bring a late fee and penal interest, and it can lower your credit score.',
                    '<b>Closing early.</b> Part-payment or foreclosure may carry a charge, and the rules differ by lender and loan. Check your agreement and the current rules.']),
            ('note', 'Interest on a personal loan is generally not eligible for a tax deduction unless the money is used for a purpose the tax rules allow. Check the current rules.')]),
    ],
    faqs=[
        ('How do I calculate the EMI of a personal loan?', 'EMI = P × i × (1 + i)^n ÷ [(1 + i)^n − 1], where P is the loan, i is the monthly rate (yearly rate ÷ 12 ÷ 100) and n is the number of months. Enter your amount, rate and tenure above for the EMI, the interest and the total payment.'),
        ('What is the EMI on a ₹5 lakh personal loan?', 'At an assumed 12% a year for 5 years, the EMI is ' + inr(_p['head']) + ' and the total interest is ' + inr(_p['parts'][1]) + '. Over 3 years the EMI is ' + inr(_p5l3['head']) + '. Use the rate from your offer.'),
        ('What is the EMI on a ₹10 lakh personal loan?', 'At an assumed 12% for 5 years, the EMI on ₹10 lakh is ' + inr(_p10['head']) + ', with ' + inr(_p10['parts'][1]) + ' in interest. It is twice the EMI on ₹5 lakh at the same rate and tenure.'),
        ('Why is the interest rate on a personal loan higher than on a home loan?', 'A personal loan is unsecured, so the lender has no asset to claim if you stop paying. It prices that risk into the rate. Loans secured against a home, a car or a deposit are generally cheaper.'),
        ('Does a processing fee make a personal loan costlier?', 'Yes. The fee is usually taken from the amount you receive while the EMI stays based on the full loan. On the example, a 2% fee turns a 12% loan into one that really costs about ' + pct(_pf[2]) + '. Compare offers on fees as well as the rate.'),
        ('How does my credit score affect a personal loan?', 'Lenders check your credit history to judge how likely you are to repay. A better record can help you get a loan and a lower rate, and a weaker one can mean a higher rate or a refusal. Each lender has its own view.'),
        ('Is a shorter tenure better for a personal loan?', 'It costs less in interest, because you repay the balance faster. On ₹3 lakh at 12%, 2 years costs ' + inr(_p3[2]['parts'][1]) + ' in interest and 5 years costs ' + inr(_p3[5]['parts'][1]) + '. But the EMI is higher, so pick a tenure you can pay without strain.'),
        ('What is the difference between a flat rate and a reducing rate?', 'A flat rate charges interest on the full loan for the whole tenure; a reducing rate charges it only on the balance. On a 3-year loan, a flat rate of 8% is the same cost as a reducing rate of about ' + pct(_pfl[8]) + '. Enter the reducing rate here.'),
        ('Are there charges for prepaying or closing a personal loan?', 'Some lenders charge a fee on part-payment or on closing the loan early, and some allow it only after a number of EMIs. The rules differ by lender and loan, so check your agreement and the current rules before you prepay.'),
        ('How much personal loan can I get?', 'Lenders look at your income, your other EMIs, your credit history, your job or business and your age before they decide. There is no fixed multiple. Use the calculator to see which EMI you can carry, then ask the lender what it will offer.'),
        ('Is the interest on a personal loan tax deductible?', 'Generally not, as the interest on a personal loan is a personal expense. It can be allowed in some cases where the money is used for a purpose the tax rules recognise. Check the current rules or ask a tax adviser.'),
        ('What happens if I miss a personal loan EMI?', 'The lender can charge a late fee and a penal interest, and the missed payment is reported to the credit bureaus, which can lower your credit score. If you expect trouble paying, tell your lender early and ask what options you have.'),
    ])
