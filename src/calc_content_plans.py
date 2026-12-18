#!/usr/bin/env python3
"""The words of four planning calculator pages: retirement, EPF, NPS and Sukanya Samriddhi Yojana (17 Dec 2026).

Same rules as src/calc_content.py. Every figure that comes from the calculator maths in a table or an answer is worked out by src/calc_engine.py from the same
inputs the calculator uses, so a table and the calculator cannot disagree. Government rates (EPF, the annuity rate, Sukanya Samriddhi) and tax rules change:
the pages call the starting rate the calculator's own assumption and never state a current official rate or a tax rule as fact. No page says what any scheme,
fund or insurer will pay.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

PAGES = {}


def run(slug, **o): return E.run(SPECS[slug], o)
def pct(x, d=0): return f'{x:.{d}f}%'
def mult(x): return f'{x:.1f} times'
def inrL(v):   # a short form for prose: 12.5 lakh or 1.31 crore
    v = E.rnd(v)
    if v >= 1e7: return '₹' + f'{v / 1e7:.2f}'.rstrip('0').rstrip('.') + ' crore'
    if v >= 1e5: return '₹' + f'{v / 1e5:.1f}'.rstrip('0').rstrip('.') + ' lakh'
    return inr(v)


def vs(a, b):
    """How much a differs from b, in words: 12% lower, 8% higher."""
    d = (a / b - 1) * 100
    return 'the same' if abs(d) < 0.5 else (f'{abs(d):.0f}% higher' if d > 0 else f'{abs(d):.0f}% lower')


# ================================================================ Retirement
def corp(slug, o): return inr(run(slug, **o)['head'])
def rsip(slug, o): return inr(run(slug, **o)['sum'])


_rb = run('retirement-calculator'); _rv = _rb['v']
_rn = _rv['ret'] - _rv['age']; _rN = E.LIFE - _rv['ret']; _rf = _rv['infl'] / 100
_re = _rv['amt'] * (1 + _rf) ** _rn * 12                                  # a year's spending in the year of retirement
_rg = (1 + E.POST / 100) / (1 + _rf) - 1
_rc = _re * (1 - (1 + _rg) ** -_rN) / _rg * (1 + _rg)
assert abs(_rc - _rb['head']) < 1, 'the worked example must match the calculator'
_ri = (1 + _rv['rate'] / 100) ** (1 / 12) - 1


def re_of(o):
    r = run('retirement-calculator', **o); v = r['v']
    return v['amt'] * (1 + v['infl'] / 100) ** (v['ret'] - v['age']) * 12


_r_levers = [('The plan above', {}), ('Retire 5 years later (age 65)', {'ret': 65}), ('Retire 5 years earlier (age 55)', {'ret': 55}), ('Spend ₹10,000 a month less', {'amt': 40000}),
             ('Inflation 1 point lower (5%)', {'infl': 5}), ('Inflation 1 point higher (7%)', {'infl': 7}), ('Earn 2 points more before retiring (12%)', {'rate': 12}),
             ('Earn 2 points less before retiring (8%)', {'rate': 8}), ('Start 5 years earlier (age 25)', {'age': 25}), ('Start 5 years later (age 35)', {'age': 35})]
_lever_rows = []
for _l, _o in _r_levers:
    _x = run('retirement-calculator', **_o)
    _lever_rows.append([_l, inr(_x['head']), inr(_x['sum']), '' if not _o else vs(_x['sum'], _rb['sum'])])
_lever_rows[0][3] = 'the base case'

_start_rows = []
for _a in (25, 30, 35, 40, 45, 50):
    _x = run('retirement-calculator', age=_a)
    _start_rows.append([str(_a), f'{60 - _a} years', inr(_x['sum']), inr(_x['parts'][0]), pct(_x['parts'][1] / _x['head'] * 100)])

_rule_rows = []
for _ra in (45, 50, 55, 60, 65):
    _x = run('retirement-calculator', ret=_ra); _e = re_of({'ret': _ra})
    _rule_rows.append([str(_ra), f'{E.LIFE - _ra} years', inr(_e), inr(_x['head']), mult(_x['head'] / _e)])
_rb_mult = _rb['head'] / _re

_spend_rows = []
for _f in (4, 6, 8):
    _spend_rows.append([f'{_f}% a year'] + [inr(_rv['amt'] * (1 + _f / 100) ** _y) for _y in (10, 20, 30)])

_cr1 = 1e7 / (1.06 ** 30)
_sip_goal = lambda target, rate, yrs: math.ceil(C.sip_needed(target, rate, yrs) / 100) * 100

PAGES['retirement-calculator'] = dict(
    title='Retirement Calculator: How Much Will You Need? | Indiabulls',
    desc='Free retirement calculator: enter your age, retirement age and monthly spending to see the corpus you need and the monthly SIP that builds it, with inflation.',
    h1='Retirement Calculator', tail='Corpus and Monthly SIP',
    lead='This retirement calculator turns today’s monthly spending into the corpus you need on the day you stop working, and the monthly SIP that builds it, with inflation counted.',
    family=['retirement-calculator', 'goal-planning-calculator', 'inflation-calculator', 'nps-calculator'],
    more=['goal-planning-calculator', 'inflation-calculator', 'sip-calculator', 'step-up-sip-calculator', 'swp-calculator', 'nps-calculator'],
    cta='Start investing',
    note='Estimates only, not guaranteed. The plan assumes spending that rises with inflation, a corpus that earns 7% a year after retirement and a life that runs to age 85. Tax, pension, EPF, NPS and other income, one-time costs and changes in inflation are not included. Market-linked returns can be lower than you assume.',
    sections=[
        dict(id='what-is', nav='What is a retirement calculator', h2='What Is a Retirement Calculator?', blocks=[
            ('p', 'A retirement calculator answers one plain question: how much money should you have on the day you stop earning, so that your spending carries on for the rest of your life? You give it your age, the age you want to retire, what you spend in a month today and the inflation and return you expect. It returns the corpus you need on that day and the monthly SIP that could build it.'),
            ('p', 'The part people miss is that the corpus is not what you spend today multiplied by the years left. Prices rise every year, so the month you retire costs far more than this month does. At the starting inputs, a lifestyle that costs <b>₹50,000</b> a month today costs about <b>' + _rb['x']['mexp'] + '</b> a month by age 60, and the plan needs <b>' + inr(_rb['head']) + '</b> to carry it from 60 to 85. A monthly SIP of <b>' + inr(_rb['sum']) + '</b> is what builds that corpus at 10% a year.'),
            ('note', 'These numbers are estimates and are not guaranteed. They are the result of the assumptions you enter, and real inflation and returns will move around them.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Retirement Calculator', blocks=[
            ('steps', [('Enter your age and the age you want to retire', 'The gap is the number of years you have to save. The plan runs from retirement to age 85.'),
                       ('Enter the monthly spending you want to keep', 'Use what you spend each month today and expect to keep spending: food, bills, travel, health cover. Leave out a home loan EMI that will be paid off before you retire.'),
                       ('Set the inflation you expect', 'This is how fast your spending grows each year. The calculator starts at 6%. Try a point or two either side.'),
                       ('Set the return before retirement', 'This is the yearly return you assume on your SIP while you are saving. After retirement the corpus is assumed to earn 7% a year.'),
                       ('Read the corpus and the SIP', 'You see the corpus you need at your retirement age, the SIP that builds it, and a year-by-year chart of what you invest and what it earns.')])]),
        dict(id='formula', nav='How it is worked out', h2='How the Retirement Corpus Is Calculated', blocks=[
            ('p', 'The calculator works in three steps. First it grows today’s spending to the year you retire. Then it finds the corpus that can pay a spending that keeps rising with prices until age 85. Last it finds the SIP that grows to that corpus.'),
            ('h3', 'Step 1: your spending in the year you retire'),
            ('formula', 'A = M × 12 × (1 + f)<sup>n</sup>'),
            ('p', '<b>M</b> is your monthly spending today, <b>f</b> is yearly inflation and <b>n</b> is the years until you retire. Here that is ₹50,000 × 12 × (1.06)<sup>' + str(_rn) + '</sup> = <b>' + inr(_re) + '</b> for the first year of retirement, or ' + _rb['x']['mexp'] + ' a month.'),
            ('h3', 'Step 2: the corpus on the day you retire'),
            ('formula', 'Corpus = A × [ 1 − (1 + g)<sup>−N</sup> ] ÷ g × (1 + g)'),
            ('p', '<b>N</b> is the years from retirement to age 85 and <b>g</b> is what the corpus earns after prices rise: (1 + 7%) ÷ (1 + 6%) − 1 = <b>' + f'{_rg * 100:.3f}' + '%</b>. Each year’s spending is paid at the start of the year and rises with inflation, so the formula works in these “real” terms. For N = ' + str(_rN) + ' it gives <b>' + inr(_rc) + '</b>.'),
            ('h3', 'Step 3: the monthly SIP that builds it'),
            ('formula', 'SIP = Corpus ÷ { [ (1 + i)<sup>m</sup> − 1 ] ÷ i × (1 + i) }'),
            ('p', 'Each SIP instalment is paid at the start of its month. <b>i</b> is the monthly rate that compounds to your yearly return: (1.10)<sup>1/12</sup> − 1 = <b>' + f'{_ri * 100:.4f}' + '%</b>, and <b>m</b> is the number of months (' + str(_rn * 12) + '). The SIP comes to <b>' + inr(_rb['sum']) + '</b> a month.'),
            ('h3', 'What the calculator assumes'),
            ('ul', ['Your spending rises with inflation every year of retirement, not only until you retire.', 'The plan runs to <b>age 85</b>. If you live longer, the corpus has to stretch further.', 'After retirement the corpus earns <b>7%</b> a year, which is a calmer rate than the one you assume while saving.',
                    'The SIP is paid at the <b>start of each month</b> and grows at a monthly rate that compounds to your yearly return, not the yearly rate divided by 12.', 'Nothing is left behind for heirs: the corpus is assumed to reach zero at 85.'])]),
        dict(id='corpus-table', nav='Corpus table', h2='Retirement Corpus Needed for Different Monthly Expenses', blocks=[
            ('p', 'The corpus needed on the day you retire, for a 30-year-old, at 6% inflation, with the plan running to age 85. Read down for the spending you want to keep and across for the age you stop working.'),
            ('matrix', matrix('retirement-calculator', [(inr(a), {'amt': a}) for a in (25000, 50000, 75000, 100000, 150000)], [(f'Retire at {a}', {'ret': a}) for a in (50, 55, 60, 65)], corp, 'Monthly spending today', 'Corpus needed by monthly spending and retirement age')),
            ('h3', 'The monthly SIP that builds it'),
            ('p', 'The SIP, started at 30 and invested at 10% a year, for the same plans:'),
            ('matrix', matrix('retirement-calculator', [(inr(a), {'amt': a}) for a in (25000, 50000, 75000, 100000, 150000)], [(f'Retire at {a}', {'ret': a}) for a in (50, 55, 60, 65)], rsip, 'Monthly spending today', 'Monthly SIP needed by monthly spending and retirement age')),
            ('note', 'Retiring later shortens the years you have to fund and lengthens the years you save, so the SIP falls faster than the corpus rises. These are estimates from the assumptions shown, not forecasts.')]),
        dict(id='inflation', nav='Inflation', h2='How Inflation Changes What You Need', blocks=[
            ('p', 'Inflation is the reason a retirement number looks so large. A rupee buys less every year, so the spending that costs ₹50,000 a month today costs far more by the time you need it:'),
            ('table', 'What ₹50,000 of monthly spending today costs later', ['Inflation', 'After 10 years', 'After 20 years', 'After 30 years'], _spend_rows, False),
            ('p', 'Inflation also keeps working after you retire: spending that rises 6% a year doubles in about 12 years. That is why the plan raises your spending every year of retirement and why the corpus is larger than a flat multiple of today’s costs. The same plan at different inflation rates, retiring at 55, 60 or 65:'),
            ('matrix', matrix('retirement-calculator', [(f'{f}% inflation', {'infl': f}) for f in (4, 5, 6, 7, 8)], [(f'Retire at {a}', {'ret': a}) for a in (55, 60, 65)], corp, 'Inflation', 'Corpus needed at different inflation rates')),
            ('p', 'To see inflation on any amount, use the ' + lk('inflation-calculator') + '. To size a single goal such as a child’s education in future prices, use the ' + lk('goal-planning-calculator') + '.')]),
        dict(id='levers', nav='What moves the answer', h2='What Moves the Answer Most', blocks=[
            ('p', 'Change one input at a time and see what it does to the corpus and the SIP. The plan above is a 30-year-old spending ₹50,000 a month today, retiring at 60, at 6% inflation and a 10% yearly return while saving.'),
            ('table', 'The effect of changing one input at a time', ['Change', 'Corpus needed', 'Monthly SIP', 'SIP compared with the plan'], _lever_rows, False),
            ('p', 'Two things in the table are worth a second look. The return you assume before retiring changes the SIP but not the corpus, because the corpus depends only on spending, inflation and the years you live in retirement. And starting earlier or retiring later raises the corpus (spending has more years to inflate) while it lowers the SIP. Spending, retirement age and the return you assume all matter a great deal. A cautious rate is the safer way to plan: if returns come in higher, you finish early; if they come in lower, you still have a margin.')]),
        dict(id='start-early', nav='Starting early', h2='Why Starting Early Matters', blocks=[
            ('p', 'A longer plan does two things: more instalments go in, and each of them has longer to grow. The monthly SIP needed to retire at 60 on the same spending, by the age you start:'),
            ('table', 'Monthly SIP needed by starting age', ['Start at age', 'Years to save', 'Monthly SIP', 'Total you invest', 'Share of the corpus that is growth'], _start_rows, False),
            ('p', 'The later you start, the more each month has to carry. Starting at 40 instead of 30 raises the SIP by ' + vs(run('retirement-calculator', age=40)['sum'], _rb['sum']).replace(' higher', '') + ', and starting at 50 instead of 40 raises it by ' + vs(run('retirement-calculator', age=50)['sum'], run('retirement-calculator', age=40)['sum']).replace(' higher', '') + ', because the early instalments were the ones with the longest to grow. If a full SIP is out of reach today, start with what you can and raise it every year with the ' + lk('step-up-sip-calculator') + '.')]),
        dict(id='rule-of-thumb', nav='Rule of thumb', h2='The 4 Percent Rule of Thumb and Your Plan', blocks=[
            ('p', 'A common rule of thumb says a retirement corpus should be about 25 times your first year’s spending, so that withdrawing 4% a year in the first year, and raising it with prices after that, lasts for roughly 30 years. It is a shortcut that comes from studies of long-term US markets, not a rule that fits every country or every person.'),
            ('p', 'Our plan does not use it. It works out the corpus from your own inflation, your years in retirement and a 7% return after retirement, so the multiple changes with your retirement age:'),
            ('table', 'The corpus as a multiple of the first year’s spending', ['Retirement age', 'Years the plan covers', 'Spending in the first year', 'Corpus needed', 'Corpus as a multiple'], _rule_rows, False),
            ('note', 'Treat the 4 percent rule as a rough check only. At age 60 the plan above needs ' + mult(_rb_mult) + ' the first year’s spending; someone who retires at 45 has far more years to fund and needs a much larger multiple.')]),
        dict(id='sources', nav='Where the money can come from', h2='Where Retirement Money Can Come From', blocks=[
            ('p', 'The calculator gives you the whole corpus. Your own corpus may be built from several places, so subtract what you will already have and plan the rest with a SIP:'),
            ('features', [('account_balance_wallet', 'Provident fund', 'If you are salaried, your EPF balance is already building. Estimate it with the ' + lk('epf-calculator') + ' and deduct it.'),
                          ('pie_chart', 'NPS', 'A pension account with a part of the corpus taken as a lump sum and a part as a pension. See the ' + lk('nps-calculator') + '.'),
                          ('shield', 'PPF', 'A government-backed scheme with a long lock-in, useful for the part of your plan that you want to be steady. Try the ' + lk('ppf-calculator') + '.'),
                          ('show_chart', 'Mutual fund SIPs', 'Market-linked, so returns are not fixed, but the usual way to build a large corpus over many years. Test one with the ' + lk('sip-calculator') + '.')]),
            ('p', 'Once you retire, the ' + lk('swp-calculator') + ' shows how long a corpus lasts when you withdraw a fixed amount each month.')]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Retirement Calculator Leaves Out', blocks=[
            ('features', [(None, 'Other income', 'Pension, rent, EPF, NPS and any other income are not subtracted. Deduct what you expect from them to find what the SIP has to cover.'),
                          (None, 'Tax', 'Tax on withdrawals, interest and gains is not included. Check the current rules.'),
                          (None, 'Health and one-time costs', 'Medical costs often rise faster than general prices. A child’s wedding, a home repair or a long illness is not in a steady monthly figure.'),
                          (None, 'A different inflation', 'The plan uses one inflation rate for the whole period. In practice it changes year to year.'),
                          (None, 'A longer life', 'The plan ends at 85. If you may live longer, plan for a longer retirement or keep a margin.'),
                          (None, 'Uneven returns', 'The same average return gives different results when the bad years come early. The calculator uses a smooth rate every year.')])]),
    ],
    faqs=[
        ('How much money do I need to retire?', 'It depends on what you spend, how long you live and how fast prices rise. For a 30-year-old who spends ₹50,000 a month today and retires at 60, the plan needs about ' + inrL(_rb['head']) + ' at 6% inflation, with the corpus earning 7% after retirement. Enter your own numbers above.'),
        ('How is the retirement corpus calculated?', 'The calculator grows your spending to the year you retire at your inflation rate. It then finds the corpus that can pay a spending that keeps rising with prices until age 85, with the corpus earning 7% a year after you retire. The SIP is the monthly amount that grows to that corpus.'),
        ('What is the 4 percent rule for retirement?', 'It is a rule of thumb: withdraw 4% of your corpus in the first year, raise it with inflation, and the money should last about 30 years. It comes from US market studies. This calculator does not use it, because it works out the corpus from your own inflation and years in retirement.'),
        ('How much SIP do I need for a ₹5 crore retirement corpus?', 'At 10% a year, a monthly SIP of about ' + inr(_sip_goal(5e7, 10, 25)) + ' reaches ₹5 crore in 25 years, ' + inr(_sip_goal(5e7, 10, 30)) + ' in 30 years and ' + inr(_sip_goal(5e7, 10, 20)) + ' in 20 years. The amount falls steeply the earlier you start. These are estimates, and returns are not guaranteed.'),
        ('Is ₹1 crore enough to retire?', 'It depends on when. At 6% inflation, ₹1 crore received in 30 years buys what about ' + inrL(_cr1) + ' buys today. So ₹1 crore at 60 may cover far less spending than it sounds like now. Work out your own number above rather than relying on a round figure.'),
        ('What monthly expense should I enter?', 'Enter what you spend in a month today and expect to keep spending after you retire: food, utilities, travel, insurance and health costs. Leave out costs that will end by then, such as a home loan EMI or school fees, and add costs that will start, such as higher medical spending.'),
        ('What inflation rate should I use for retirement planning?', 'There is no certain number. The calculator starts at 6%, and many people test a range of 5% to 8%. Medical costs may rise faster than the general rate. A slightly higher assumption gives a larger corpus and a safer plan.'),
        ('Why does the plan run to age 85?', 'It is a planning age that gives a retirement of several decades, so the money does not run out early. You may live shorter or longer. If your family tends to live long, choose a larger corpus, and review your plan every few years.'),
        ('How much does starting early help?', 'A great deal. For the same retirement at 60 and the same spending, the monthly SIP needed rises from about ' + inr(run('retirement-calculator', age=25)['sum']) + ' if you start at 25 to about ' + inr(run('retirement-calculator', age=35)['sum']) + ' at 35 and ' + inr(run('retirement-calculator', age=45)['sum']) + ' at 45, on the starting inputs.'),
        ('Should I retire at 50 or at 60?', 'Retiring at 50 means fewer years to save and about ' + str(E.LIFE - 50) + ' years of spending to fund, so the corpus and the SIP are much larger. At the starting inputs the plan for 50 needs ' + inrL(run('retirement-calculator', ret=50)['head']) + ' and a SIP of ' + inr(run('retirement-calculator', ret=50)['sum']) + ' a month, against ' + inrL(_rb['head']) + ' and ' + inr(_rb['sum']) + ' at 60.'),
        ('Does the calculator include my EPF, NPS or pension?', 'No. It shows the full corpus your spending needs. If you will have an EPF balance, an NPS pension or rent, estimate each, and deduct it from the corpus before you plan the SIP. The ' + lk('epf-calculator') + ' and ' + lk('nps-calculator') + ' help with the first two.'),
        ('What return does the corpus earn after retirement?', 'The plan assumes 7% a year after you retire. That is lower than the return you may assume while saving, because after you stop earning you would usually hold more in steadier investments. Returns in any case are not guaranteed.'),
        ('Why is the corpus so large compared with my savings today?', 'Because of inflation and time. Your spending grows every year until you retire and every year after. The corpus is the cost of a lifestyle in future money, not today’s. That is also why a SIP started early and raised every year is the usual way to reach it.'),
        ('How accurate is a retirement calculator?', 'It is exact for its assumptions: a steady inflation, a steady return and a life to 85. Real life varies. Use it to size a plan, then revisit the inputs once a year, especially after a pay rise or a change in expenses.'),
    ])

# ================================================================ EPF
_eb = run('epf-calculator'); _ev = _eb['v']


def split(sal):
    emp = 0.12 * sal; eps = E.EPS_SHARE * min(sal, E.EPS_CAP); er = 0.12 * sal - eps
    return emp, 0.12 * sal, eps, er, emp + er


_e_split = []
for _s in (15000, 25000, 30000, 50000, 100000):
    _a, _b, _c, _d, _t = split(_s)
    _e_split.append([inr(_s), inr(_a), inr(_b), inr(_c), inr(_t)])

_ec = split(_ev['sal'])[4]
_ey1 = 0.0; _ebal = 0.0; _erun = 0.0
for _m in range(12):
    _erun += _ec; _ey1 += _erun * _ev['rate'] / 100 / 12
_ey1b = _erun + _ey1
assert abs(_ey1b - _eb['rows'][0][3]) < 1, 'the EPF worked example must match the calculator'

_e_raise = []
for _g in (0, 3, 5, 8, 10):
    _x = run('epf-calculator', inc=_g)
    _e_raise.append([f'{_g}% a year', inr(_x['parts'][0]), inr(_x['parts'][1]), inr(_x['head']), pct(_x['parts'][1] / _x['head'] * 100)])
_e_start = []
for _a in (22, 25, 30, 35, 40, 45):
    _x = run('epf-calculator', age=_a)
    _e_start.append([str(_a), f'{58 - _a} years', inr(_x['parts'][0]), inr(_x['parts'][1]), inr(_x['head'])])
_e_real = _eb['head'] / 1.06 ** (_ev['ret'] - _ev['age'])


def ecorp(slug, o): return inr(run(slug, **o)['head'])


PAGES['epf-calculator'] = dict(
    title='EPF Calculator: PF Balance at Retirement | Indiabulls',
    desc='Free EPF calculator: see your provident fund balance at retirement from your basic salary, age, yearly raise and interest rate, with the pension split out.',
    h1='EPF Calculator', tail='Provident Fund Corpus',
    lead='Use this EPF calculator to see how the 12% taken from your basic pay, with your employer’s share, grows into a provident fund balance by the day you retire.',
    family=['epf-calculator', 'nps-calculator', 'sukanya-samriddhi-yojana-calculator', 'ppf-calculator'],
    more=['ppf-calculator', 'nps-calculator', 'retirement-calculator', 'sip-calculator', 'inflation-calculator', 'income-tax-calculator'],
    cta='Start investing',
    note='Estimates only. The EPF interest rate is set by the government and revised, so the starting rate is this calculator’s own assumption: check the current rate. The calculator covers the provident fund balance only, not the monthly pension from the pension scheme, and it leaves out voluntary contributions, withdrawals and tax. Check the current rules.',
    sections=[
        dict(id='what-is', nav='What is an EPF calculator', h2='What Is an EPF Calculator?', blocks=[
            ('p', 'The Employees’ Provident Fund (EPF) is a retirement saving scheme for salaried people. Every month a part of your basic pay goes into your provident fund account, your employer adds to it, and the balance earns interest. An EPF calculator estimates how large that balance will be when you retire.'),
            ('p', 'Most people see the 12% deduction on a payslip but never see where it leads. At the starting inputs, a 30-year-old on a basic salary and DA of ₹30,000 a month, whose pay rises 5% a year, puts in about <b>' + inr(_eb['parts'][0]) + '</b> between 30 and 58 and ends with about <b>' + inr(_eb['head']) + '</b>, of which <b>' + inr(_eb['parts'][1]) + '</b> is interest.'),
            ('note', 'The interest rate is declared by the government and can change every year, so this is an estimate. The calculator starts at its own assumed rate: change it to the current one.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the EPF Calculator', blocks=[
            ('steps', [('Enter your monthly basic salary plus DA', 'The 12% is worked out on your basic pay and dearness allowance, not your gross salary. You will find both on your payslip.'),
                       ('Enter your age and your retirement age', 'The calculator adds contributions every month between the two ages.'),
                       ('Enter the yearly salary rise', 'Your contributions grow when your pay does. Try a cautious rise as well as a hopeful one.'),
                       ('Check the interest rate', 'The calculator starts at its own assumed rate. The government sets the real one and revises it, so check the current rate and change it.'),
                       ('Read the balance', 'You see the total contribution, the interest it earns and the balance at the end of every year.')])]),
        dict(id='split', nav='Contribution split', h2='Where Your 12% Goes: Employee and Employer Share', blocks=[
            ('p', 'You pay 12% of your basic pay and dearness allowance. Your employer also pays 12%, but that is split. A part of it, 8.33% of a wage up to ₹15,000, goes to the Employees’ Pension Scheme (EPS) and the rest goes into your provident fund. So the balance builds from your 12% plus the part of your employer’s 12% that is left.'),
            ('table', 'What goes into the provident fund each month', ['Monthly basic + DA', 'You pay (12%)', 'Employer pays (12%)', 'Of which to the pension scheme', 'Added to your provident fund'], _e_split, False),
            ('p', 'The pension scheme share is capped because it is worked out on a wage of up to ₹15,000, so on a higher salary a larger part of the employer’s 12% reaches your provident fund. The pension share does not appear in the balance below: it builds a separate pension that is paid by a formula based on pensionable salary and years of service. Check the current rules.'),
            ('note', 'The calculator applies the 12% to the full salary you enter. If your employer contributes on a lower wage, your own balance will be smaller.')]),
        dict(id='formula', nav='How it is worked out', h2='How EPF Interest Is Calculated', blocks=[
            ('p', 'Each month the calculator adds that month’s contribution to your balance. It counts the interest on each month’s closing balance, at one-twelfth of the yearly rate, and adds the total interest to the balance once, at the end of the year. Then your salary rises, the contribution rises, and the next year begins.'),
            ('formula', 'Interest for the year = Σ [ closing balance of the month × r ÷ 12 ] &nbsp;&nbsp;|&nbsp;&nbsp; Year-end balance = closing balance + interest'),
            ('ul', ['<b>Monthly contribution</b> = 12% of your salary + the part of your employer’s 12% that is not sent to the pension scheme.', '<b>r</b> is the yearly interest rate.', 'Interest is not added during the year, so it does not earn interest until the year turns over.']),
            ('p', 'For the starting inputs, the monthly contribution is ' + inr(split(_ev['sal'])[0]) + ' from you plus ' + inr(split(_ev['sal'])[3]) + ' from your employer, a total of <b>' + inr(_ec) + '</b>. In the first year that is <b>' + inr(_ec * 12) + '</b> in contributions, and the interest is <b>' + inr(_ey1) + '</b>, so the balance at the end of the first year is <b>' + inr(_ey1b) + '</b>. Repeating this for ' + str(_ev['ret'] - _ev['age']) + ' years, with the salary rising 5% each year, gives <b>' + inr(_eb['head']) + '</b>.'),
            ('note', 'The scheme declares the interest rate every year. A rate that changes will change the balance, in either direction.')]),
        dict(id='corpus-table', nav='Corpus table', h2='EPF Corpus for Different Salaries and Retirement Ages', blocks=[
            ('p', 'The balance for a 30-year-old whose pay rises 5% a year, at the calculator’s starting rate:'),
            ('matrix', matrix('epf-calculator', [(inr(s), {'sal': s}) for s in (15000, 30000, 50000, 75000, 100000)], [(f'Retire at {a}', {'ret': a}) for a in (55, 58, 60)], ecorp, 'Monthly basic + DA', 'EPF corpus by salary and retirement age')),
            ('h3', 'The same plan at different interest rates'),
            ('p', 'A small change in the rate has a large effect over three decades. The balance at 58 for the same 30-year-old:'),
            ('matrix', matrix('epf-calculator', [(inr(s), {'sal': s}) for s in (15000, 30000, 50000, 75000, 100000)], [(f'{r}%', {'rate': r}) for r in (7, 7.5, 8, 8.25, 8.5)], ecorp, 'Monthly basic + DA', 'EPF corpus at different interest rates')),
            ('note', 'These rates are what-ifs to compare, not a forecast of what the scheme will declare.')]),
        dict(id='raise', nav='Salary rise and start age', h2='How Salary Growth and Starting Age Change the Balance', blocks=[
            ('p', 'Your contribution is a share of your pay, so a rising salary lifts every later year. For a basic salary and DA of ₹30,000 at age 30, retiring at 58:'),
            ('table', 'The EPF balance for different yearly salary rises', ['Yearly salary rise', 'Total contribution', 'Interest earned', 'Balance at 58', 'Share that is interest'], _e_raise, False),
            ('p', 'The age you start matters too. The same ₹30,000 basic salary and DA, a 5% yearly rise and retirement at 58:'),
            ('table', 'The EPF balance by the age you start', ['Starting age', 'Years of contributions', 'Total contribution', 'Interest earned', 'Balance at 58'], _e_start, False),
            ('p', 'In today’s money the starting-inputs balance is smaller than it looks: at 6% inflation, ' + inr(_eb['head']) + ' in ' + str(_ev['ret'] - _ev['age']) + ' years buys about ' + inrL(_e_real) + ' of today’s goods. For a bigger picture of what you will need, use the ' + lk('retirement-calculator') + '.')]),
        dict(id='withdrawal', nav='Withdrawal basics', h2='EPF Interest and Withdrawal in Plain Terms', blocks=[
            ('features', [('calendar_month', 'Interest declared every year', 'The government announces a rate for each financial year. The balance is credited with interest once a year, on the closing balance of each month.'),
                          ('lock', 'Meant for retirement', 'The money is built to be there at retirement. The full balance is usually paid when you retire or after you leave a job and stay out of work for a period.'),
                          ('edit', 'Part withdrawals', 'Under certain conditions you can take part of the balance for needs such as medical treatment, a home, education or a wedding. The conditions and limits differ for each reason.'),
                          ('info', 'Moving jobs', 'Keep the same universal account number and transfer your balance to the new employer’s account, so your service stays continuous and the balance keeps growing.')]),
            ('note', 'Rules on withdrawal, the pension scheme and tax change from time to time. Check the current rules before you decide.')]),
        dict(id='compare', nav='EPF vs PPF vs NPS', h2='EPF vs PPF vs NPS: How They Differ', blocks=[
            ('table', 'EPF, PPF and NPS compared', ['', 'EPF', 'PPF', 'NPS'], [
                ['Who can join', 'Salaried people in covered workplaces', 'Any resident individual', 'Most adult citizens'],
                ['How you pay', 'A share of your pay each month, with your employer', 'A deposit up to a yearly limit that you choose', 'A contribution you choose, monthly or yearly'],
                ['How it grows', 'Interest set by the government each year', 'Interest set by the government, revised each quarter', 'Market-linked; returns vary'],
                ['Your choice', 'Little: the share is set', 'The amount, up to the limit', 'The amount and the mix of investments'],
                ['Lock-in', 'Until retirement, with limited part withdrawals', '15 years, with part withdrawals after some years', 'Until 60, with limited part withdrawals'],
                ['What you get at the end', 'The balance, plus a pension from the pension scheme', 'The balance', 'A lump sum and a pension from an annuity'],
                ['Tax', 'Check the current rules', 'Check the current rules', 'Check the current rules']], True),
            ('p', 'They are not rivals. Many people have an EPF account through a job and add a PPF account or an NPS account on top. Estimate each with the ' + lk('ppf-calculator') + ' and ' + lk('nps-calculator') + ' and add them up in the ' + lk('retirement-calculator') + '.'),
            ('note', 'Rates, limits and tax treatment are set by the government or the regulator and can change. Check the current rules.')]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the EPF Calculator Leaves Out', blocks=[
            ('features', [(None, 'The pension scheme', 'The monthly pension that the pension scheme share builds is paid by a separate formula and is not part of this balance.'),
                          (None, 'Voluntary contributions', 'You can usually contribute more than 12% voluntarily. That extra money is not in the estimate.'),
                          (None, 'Withdrawals', 'Any part withdrawal or break in service lowers the balance. The estimate assumes an unbroken run to your retirement age.'),
                          (None, 'A changing rate', 'The estimate uses one rate every year. The real rate is declared each year and will move.'),
                          (None, 'Tax', 'Tax on interest or on withdrawals is not included. Check the current rules.')])]),
    ],
    faqs=[
        ('How is EPF calculated?', 'Each month 12% of your basic pay and DA goes in from you, and your employer adds 12%, less the part sent to the pension scheme. The balance earns interest on each month’s closing balance, and the interest is added once at the end of the year. This calculator repeats that for every year until you retire.'),
        ('What is the EPF interest rate?', 'The government declares it for each financial year, and it can change. The calculator starts at its own assumed rate of 8.25% so you have a figure to work with: change it to the current rate before you rely on the result, and test a lower rate too.'),
        ('How much does the employer pay into EPF?', 'The employer pays 12% of your basic pay and DA, the same as you. Of that, 8.33% of a wage up to ₹15,000 goes to the pension scheme and the rest to your provident fund. The calculator shows only the part that reaches your provident fund.'),
        ('Why does the whole employer share not reach my PF balance?', 'Because part of it is sent to the Employees’ Pension Scheme, which pays a monthly pension on a formula based on your pensionable salary and years of service. That money builds a pension, not a balance you can see in your provident fund. Check the current rules.'),
        ('Is EPF interest calculated monthly or yearly?', 'Both. It is worked out on each month’s closing balance and added to your balance once, at the end of the year. Interest earned during the year does not earn interest until it is added at year end, which is how this calculator treats it.'),
        ('How much EPF corpus will I have after 30 years?', 'With a basic salary and DA of ₹30,000, a 5% yearly rise and the calculator’s starting rate, about ' + inrL(val('epf-calculator', age=28, ret=58)) + ' after 30 years from age 28. Your figure depends on your pay, your raises and the rate. Enter your own numbers above.'),
        ('How much does a salary rise change the corpus?', 'Quite a lot. For a 30-year-old on ₹30,000 retiring at 58, a flat salary gives about ' + inrL(val('epf-calculator', inc=0)) + ', a 5% yearly rise gives ' + inrL(_eb['head']) + ' and a 10% rise gives ' + inrL(val('epf-calculator', inc=10)) + ', at the same interest rate.'),
        ('Is EPF calculated on basic salary or gross salary?', 'On your basic pay plus dearness allowance, not your gross salary. Many employers contribute on a lower amount, so check your payslip and your employer’s contribution. Enter the salary your PF is worked out on.'),
        ('Can I withdraw EPF before retirement?', 'In general, part of the balance can be taken for specified needs such as medical treatment, a home, education or a wedding, and the full balance can be claimed after you leave work and remain unemployed for a period. The conditions change, so check the current rules.'),
        ('Is EPF interest taxable?', 'Tax treatment of EPF interest and withdrawals depends on the amount you contribute and how long the account has run, and the rules are revised from time to time. Check the current rules or ask a tax adviser. This calculator does not include tax.'),
        ('What happens to my EPF if I change jobs?', 'Your balance stays with you. Keep the same universal account number and transfer the old balance to the new employer’s account, so the service stays continuous. If you leave a balance untouched, check the rules on interest for inactive accounts.'),
        ('Can I contribute more than 12% to EPF?', 'Yes. Many employers let you contribute more through the Voluntary Provident Fund, and the extra money is credited to your account. This calculator assumes only the standard 12% from you and the employer’s share.'),
        ('Which is better, EPF or PPF?', 'They suit different people. EPF is for the salaried, is deducted from your pay and has an employer’s share. PPF is open to any resident, with a yearly deposit up to a limit and a 15-year term. Many people hold both. Compare them with the ' + lk('ppf-calculator') + '.'),
        ('How accurate is the EPF calculator against my passbook?', 'It follows the usual method but is an estimate. Your passbook may differ because of the actual interest rate, the wage your employer contributes on, the pension share and breaks in service. Use it to plan, and check your passbook for the real balance.'),
    ])

# ================================================================ NPS
_nb = run('nps-calculator'); _nv = _nb['v']
_nn = E.NPS_AGE - _nv['age']
_ni = (1 + _nv['rate'] / 100) ** (1 / 12) - 1
_n_share = []
for _sh in (40, 50, 60, 80, 100):
    _x = run('nps-calculator', amt=10000, ann=_sh)
    _n_share.append([f'{_sh}%', _x['x']['lump'], _x['x']['annc'], inr(_x['sum'])])
_n_arate = []
for _ar in (4, 5, 6, 7, 8):
    _x = run('nps-calculator', amt=10000, arate=_ar)
    _n_arate.append([f'{_ar}% a year', inr(_x['sum']), _x['x']['lump']])
_n_ret = []
for _rr_ in (6, 8, 10, 12):
    _x = run('nps-calculator', amt=10000, rate=_rr_)
    _n_ret.append([f'{_rr_}% a year', inr(_x['parts'][0]), inr(_x['head']), _x['x']['lump'], inr(_x['sum'])])
_n_real = _nb['sum'] / 1.06 ** _nn


def nsum(slug, o): return inr(run(slug, **o)['sum'])


PAGES['nps-calculator'] = dict(
    title='NPS Calculator: Corpus, Lump Sum and Pension | Indiabulls',
    desc='Free NPS calculator: enter your monthly contribution, age, return and annuity share to see your NPS corpus at 60, the lump sum and the monthly pension.',
    h1='NPS Calculator', tail='Corpus, Lump Sum and Pension',
    lead='This NPS calculator estimates the corpus a National Pension System account could build by age 60, how it splits into a lump sum and an annuity, and the monthly pension the annuity could pay.',
    family=['epf-calculator', 'nps-calculator', 'sukanya-samriddhi-yojana-calculator', 'ppf-calculator'],
    more=['epf-calculator', 'ppf-calculator', 'retirement-calculator', 'sip-calculator', 'step-up-sip-calculator', 'income-tax-calculator'],
    cta='Start investing',
    note='Estimates only, not guaranteed. NPS returns are market-linked and the annuity rate depends on the insurer and the plan you choose, so both are your assumptions. Fund charges, annuity charges, tax and changes in the rules on how much must go into an annuity are not included. Check the current rules.',
    sections=[
        dict(id='what-is', nav='What is an NPS calculator', h2='What Is an NPS Calculator?', blocks=[
            ('p', 'The National Pension System (NPS) is a voluntary pension scheme regulated by the Pension Fund Regulatory and Development Authority (PFRDA). You contribute during your working years, the money is invested by a pension fund, and at retirement it is split: a part buys an annuity that pays a pension, and the rest can be taken as a lump sum.'),
            ('p', 'An NPS calculator follows that path in three numbers: the corpus at 60, the lump sum, and the monthly pension. At the starting inputs, <b>' + inr(_nv['amt']) + '</b> a month from age 30 at 10% a year builds about <b>' + inr(_nb['head']) + '</b>. Putting 40% into an annuity at 6% pays about <b>' + inr(_nb['sum']) + '</b> a month and leaves <b>' + _nb['x']['lump'] + '</b> as a lump sum.'),
            ('note', 'None of this is guaranteed. NPS is market-linked and the pension depends on the annuity you buy on the day you retire.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the NPS Calculator', blocks=[
            ('steps', [('Enter your monthly contribution', 'The amount you will put into NPS every month until 60.'),
                       ('Enter your age today', 'The calculator runs contributions from your age to 60.'),
                       ('Set the return you expect', 'Your assumption for the yearly return on the investments. It depends on the mix you choose and is not fixed.'),
                       ('Set the share that buys an annuity', 'The calculator starts at 40%, the minimum it takes. A higher share gives a larger pension and a smaller lump sum.'),
                       ('Set the annuity rate', 'The yearly rate the annuity pays on its purchase price. Check current quotes from annuity providers.')])]),
        dict(id='formula', nav='How it is worked out', h2='How the NPS Corpus and Pension Are Calculated', blocks=[
            ('p', 'There are two steps: the SIP-style growth to age 60, then the split.'),
            ('h3', 'Step 1: the corpus at 60'),
            ('p', 'Each contribution is made at the start of the month and grows to age 60 at a monthly rate that compounds to your yearly return:'),
            ('formula', 'Corpus = P × [ (1 + i)<sup>n</sup> − 1 ] ÷ i × (1 + i)'),
            ('p', '<b>P</b> is the monthly contribution, <b>n</b> is the number of months to 60 and <b>i</b> is (1 + yearly return)<sup>1/12</sup> − 1. For ' + inr(_nv['amt']) + ' a month over ' + str(_nn) + ' years at 10%, i = <b>' + f'{_ni * 100:.4f}' + '%</b> and n = ' + str(_nn * 12) + ', so the corpus is <b>' + inr(_nb['head']) + '</b>, of which ' + inr(_nb['parts'][0]) + ' is what you put in.'),
            ('h3', 'Step 2: the lump sum and the pension'),
            ('formula', 'Annuity = Corpus × share &nbsp;&nbsp;|&nbsp;&nbsp; Lump sum = Corpus − Annuity &nbsp;&nbsp;|&nbsp;&nbsp; Monthly pension = Annuity × annuity rate ÷ 12'),
            ('p', 'With a 40% share, the annuity is <b>' + _nb['x']['annc'] + '</b> and the lump sum is <b>' + _nb['x']['lump'] + '</b>. An annuity rate of 6% a year on ' + _nb['x']['annc'] + ' pays <b>' + inr(_nb['sum']) + '</b> a month.'),
            ('note', 'The pension is a simple estimate: the annuity amount times the rate, divided by 12. A real annuity depends on the plan: some pay more, some return the purchase price to your family, and the rate can differ with your age.')]),
        dict(id='corpus-table', nav='Corpus and pension table', h2='NPS Corpus and Monthly Pension for Different Contributions', blocks=[
            ('p', 'The corpus at 60 for each monthly contribution and starting age, at 10% a year:'),
            ('matrix', matrix('nps-calculator', [(inr(a), {'amt': a}) for a in (2000, 5000, 10000, 25000, 50000)], [(f'Start at {a}', {'age': a}) for a in (25, 30, 35, 40, 45, 50)], money, 'Monthly contribution', 'NPS corpus at 60 by monthly contribution and starting age')),
            ('h3', 'The monthly pension from the annuity'),
            ('p', 'With 40% of the corpus in an annuity at 6% a year, the monthly pension from the same plans:'),
            ('matrix', matrix('nps-calculator', [(inr(a), {'amt': a}) for a in (2000, 5000, 10000, 25000, 50000)], [(f'Start at {a}', {'age': a}) for a in (25, 30, 35, 40, 45, 50)], nsum, 'Monthly contribution', 'NPS monthly pension by monthly contribution and starting age')),
            ('note', 'Starting five years earlier adds far more than five years of contributions, because the early money has the longest to grow. These are estimates from the assumptions shown.')]),
        dict(id='annuity', nav='Annuity and lump sum', h2='Annuity, Lump Sum and Pension: What the Split Does', blocks=[
            ('p', 'At 60 you do not receive the whole corpus as cash. A minimum share must go into an annuity, which converts it into a regular pension. The rest can be taken as a lump sum. The calculator starts at the long-standing minimum of 40% and lets you raise it. For ₹10,000 a month from age 30 at 10%:'),
            ('table', 'The effect of the annuity share', ['Share in annuity', 'Lump sum', 'Annuity purchase', 'Monthly pension'], _n_share, False),
            ('p', 'A bigger share means a bigger pension and a smaller lump sum. The annuity rate matters as much, because it is what turns the corpus into a pension. With a 40% share, for the same plan:'),
            ('table', 'The effect of the annuity rate', ['Annuity rate', 'Monthly pension', 'Lump sum'], _n_arate, False),
            ('note', 'Rules about how much must go into an annuity differ between kinds of subscriber and have been revised. The calculator takes a share between 40% and 100%. Check the current rules for your case.')]),
        dict(id='returns', nav='Effect of the return', h2='How the Return You Assume Changes the Corpus', blocks=[
            ('p', 'NPS invests in a mix of equity, corporate bonds and government securities, and the return depends on the mix and on markets. A cautious rate and a hopeful one give very different corpus values for the same contribution. For ₹10,000 a month from age 30:'),
            ('table', 'The effect of the yearly return', ['Return', 'You invest', 'Corpus at 60', 'Lump sum (60%)', 'Monthly pension (40% at 6%)'], _n_ret, False),
            ('p', 'In today’s money the starting-inputs pension is smaller than it looks: a pension of ' + inr(_nb['sum']) + ' a month in ' + str(_nn) + ' years buys about <b>' + inr(_n_real) + '</b> of today’s goods, at 6% inflation. A level annuity does not rise with prices. Check how much you need in the ' + lk('retirement-calculator') + '.'),
            ('note', 'The return you assume is not a promise. Test a lower rate before you rely on the pension.')]),
        dict(id='tiers', nav='NPS at a glance', h2='NPS in Brief: Tiers, Choices and Tax', blocks=[
            ('features', [('lock', 'Tier I', 'The pension account. Money stays until retirement, with limited part withdrawals for specified needs. This is the account the calculator is about.'),
                          ('tune', 'Tier II', 'An optional account with no lock-in. It is a flexible savings account on the same platform and has no pension purpose.'),
                          ('pie_chart', 'Your investment mix', 'You choose how much goes to equity, corporate bonds and government securities within the rules, or leave it to an automatic mix that moves toward safer assets as you age.'),
                          ('newspaper', 'Tax', 'NPS contributions can carry a tax benefit, and the treatment of the lump sum and the pension is set by the tax rules. They change, so check the current rules.')]),
            ('p', 'See how NPS fits next to your provident fund and PPF in the ' + lk('epf-calculator') + ' and ' + lk('ppf-calculator') + '.')]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the NPS Calculator Leaves Out', blocks=[
            ('features', [(None, 'Changing returns', 'The estimate uses one return for every year. Real returns vary, and a bad stretch near 60 matters most.'),
                          (None, 'Charges', 'Fund management and account charges, and the annuity provider’s charges, are not included.'),
                          (None, 'Your actual annuity', 'The pension depends on the annuity plan you choose and the rate on the day you buy it. The calculator uses one rate.'),
                          (None, 'Tax', 'Tax on the lump sum, the pension and the contributions is not included. Check the current rules.'),
                          (None, 'Early exit or a late start', 'The calculator runs to age 60. Leaving earlier has different rules on how much must be put into an annuity.')])]),
    ],
    faqs=[
        ('How does the NPS calculator work?', 'It grows your monthly contribution to age 60 at the yearly return you enter, paying each contribution at the start of the month and compounding at a monthly rate. It then puts your chosen share of the corpus into an annuity at your annuity rate and shows the rest as a lump sum.'),
        ('How is the NPS pension calculated?', 'Monthly pension = corpus × share used for the annuity × annuity rate ÷ 12. At the starting inputs that is ' + inr(_nb['head']) + ' × 40% × 6% ÷ 12 = ' + inr(_nb['sum']) + ' a month. A real annuity depends on the plan, the provider and the rate when you buy it.'),
        ('How much pension will I get from NPS if I invest ₹5,000 a month?', 'Starting at 30, ₹5,000 a month at 10% a year builds about ' + inrL(_nb['head']) + ' by 60, and a 40% annuity at 6% pays about ' + inr(_nb['sum']) + ' a month. ₹10,000 a month would pay about ' + inr(run('nps-calculator', amt=10000)['sum']) + '. These are estimates, not promises.'),
        ('Do I have to buy an annuity with NPS?', 'In general, yes: a part of the corpus must buy an annuity when you exit. The calculator uses 40% as its minimum, the long-standing share. The rules for how much must go into an annuity differ by type of subscriber and have been revised, so check the current rules.'),
        ('What return should I assume for NPS?', 'There is no fixed figure, because NPS is market-linked and depends on your mix of equity, bonds and government securities. The calculator starts at 10%. Many people test a lower rate as well. Past returns do not guarantee future returns.'),
        ('Is the NPS pension guaranteed?', 'No. The corpus depends on market returns, and the pension depends on the annuity you buy at retirement. The calculator shows the result of the rates you enter. Treat it as a planning aid.'),
        ('Is the NPS lump sum taxable?', 'Tax on the lump sum and the pension depends on the rules in force when you exit, and those are revised from time to time. The calculator does not include tax. Check the current rules or ask a tax adviser.'),
        ('What is the difference between NPS Tier I and Tier II?', 'Tier I is the pension account, with a lock-in to retirement and limited part withdrawals for specified needs. Tier II is optional and has no lock-in, so you can withdraw when you want. This calculator is for the Tier I pension path.'),
        ('Is NPS better than a mutual fund SIP?', 'They do different jobs. NPS is a pension product with a lock-in, a mandatory annuity share and lower charges. A mutual fund SIP is more flexible, with no annuity requirement. Compare the growth with the ' + lk('sip-calculator') + ', and decide on flexibility as well as returns.'),
        ('How much does starting NPS late cost me?', 'A lot. At ₹10,000 a month and 10% a year, starting at 30 builds about ' + inrL(run('nps-calculator', amt=10000, age=30)['head']) + ' by 60, starting at 40 builds ' + inrL(run('nps-calculator', amt=10000, age=40)['head']) + ' and starting at 50 builds ' + inrL(run('nps-calculator', amt=10000, age=50)['head']) + '. Time does most of the work.'),
        ('Does the NPS pension rise with inflation?', 'Most plain annuities pay a fixed monthly amount that does not rise. The pension you start with buys less each year. At 6% inflation the starting-inputs pension of ' + inr(_nb['sum']) + ' buys about ' + inr(_n_real) + ' of today’s goods when it begins.'),
        ('Can I withdraw from NPS before 60?', 'In general, Tier I allows limited part withdrawals for specified needs after some years, and an early exit has stricter rules on how much must go into an annuity. The rules change, so check the current ones. This calculator assumes contributions run to 60.'),
        ('What annuity rate should I use?', 'Use a cautious rate and check current quotes from annuity providers, because the rate depends on the provider, the plan and your age. The calculator starts at 6% and takes 4% to 10%. A higher rate raises the pension but is only worth using if a provider offers it.'),
        ('How can I increase my NPS pension?', 'Three ways: contribute more, start earlier, or put a larger share into the annuity. For ₹10,000 a month from age 30, a 60% share pays about ' + inr(run('nps-calculator', amt=10000, ann=60)['sum']) + ' a month, against ' + inr(run('nps-calculator', amt=10000, ann=40)['sum']) + ' with 40%, but leaves a smaller lump sum.'),
    ])

# ================================================================ Sukanya Samriddhi Yojana
_sb = run('sukanya-samriddhi-yojana-calculator'); _sv = _sb['v']
_s_rows = _sb['rows']
_s_time = []
for _y in (1, 5, 10, 15, 18, 21):
    _r = _s_rows[_y - 1]
    _s_time.append([f'Year {_y}', inr(_r[1]), inr(_r[2]), inr(_r[3]), 'You deposit every year' if _y <= 15 else 'No deposits; interest only'])
_s_monthly = []
for _mo in (1000, 2000, 5000, 10000, 12500):
    _x = run('sukanya-samriddhi-yojana-calculator', amt=_mo * 12)
    _s_monthly.append([inr(_mo), inr(_mo * 12), inr(_x['parts'][0]), inr(_x['parts'][1]), inr(_x['head'])])
_s_age = [[str(a), str(a + 21), str(a + 15)] for a in (0, 3, 5, 8, 10)]
_s_edu = run('goal-planning-calculator', amt=2500000, yrs=21, infl=6)['sum']
_s_after = _s_rows[14][3]; _s_last = _sb['head']


def ssy(slug, o): return inr(run(slug, **o)['head'])


PAGES['sukanya-samriddhi-yojana-calculator'] = dict(
    title='Sukanya Samriddhi Yojana Calculator: Maturity | Indiabulls',
    desc='Free Sukanya Samriddhi Yojana calculator: enter your yearly deposit, interest rate and your daughter’s age to see the maturity value after 21 years.',
    h1='Sukanya Samriddhi Yojana Calculator', tail='Maturity Value After 21 Years',
    lead='This Sukanya Samriddhi Yojana calculator shows what yearly deposits for a girl child could grow to by the time the account matures, 21 years after it is opened.',
    family=['epf-calculator', 'nps-calculator', 'sukanya-samriddhi-yojana-calculator', 'ppf-calculator'],
    more=['ppf-calculator', 'goal-planning-calculator', 'sip-calculator', 'fd-calculator', 'rd-calculator', 'inflation-calculator'],
    cta='Start investing',
    note='Estimates only. The Sukanya Samriddhi interest rate is set by the government and revised, so the starting rate is this calculator’s own assumption: check the current rate. The calculator assumes a deposit at the start of each year, interest compounded yearly and no withdrawals; the real account works interest out monthly. Check the current rules.',
    sections=[
        dict(id='what-is', nav='What is the SSY calculator', h2='What Is a Sukanya Samriddhi Yojana Calculator?', blocks=[
            ('p', 'Sukanya Samriddhi Yojana (SSY) is a government-backed saving scheme for the girl child. A parent or guardian opens an account in her name, deposits money for 15 years, and the account matures 21 years after it opened. A calculator shows what those deposits could be worth on that day.'),
            ('p', 'The scheme is built for a long wait, and the calculator shows why. Depositing ₹1.5 lakh a year for 15 years at the starting rate puts in <b>' + inr(_sb['parts'][0]) + '</b> and grows to about <b>' + inr(_sb['head']) + '</b>, of which <b>' + inr(_sb['parts'][1]) + '</b> is interest. The last six years need no deposits, yet the balance still grows from <b>' + inr(_s_after) + '</b> after year 15 to <b>' + inr(_s_last) + '</b> at maturity.'),
            ('note', 'The interest rate is set by the government and can change, so the result is an estimate. The calculator starts at its own assumed rate; change it to the current one.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Sukanya Samriddhi Yojana Calculator', blocks=[
            ('steps', [('Enter the yearly deposit', 'From ₹250 to ₹1.5 lakh a year. If you save by the month, multiply it by 12.'),
                       ('Check the interest rate', 'The calculator starts at its own assumed rate. The government sets the real one and revises it, so check the current rate and change it.'),
                       ('Enter your daughter’s age today', 'This sets the age at which the account matures. The maturity value does not depend on it, because the account always runs for 21 years.'),
                       ('Read the maturity value', 'You see your total deposits, the interest, the maturity value and the balance at the end of each of the 21 years.')])]),
        dict(id='formula', nav='How it is worked out', h2='How the Maturity Value Is Calculated', blocks=[
            ('p', 'The calculator assumes one deposit at the start of each of the first 15 years, with interest compounded once a year. After year 15 nothing more goes in, but the balance keeps earning interest until year 21.'),
            ('formula', 'Years 1 to 15: B<sub>y</sub> = ( B<sub>y−1</sub> + D ) × (1 + r) &nbsp;&nbsp;|&nbsp;&nbsp; Years 16 to 21: B<sub>y</sub> = B<sub>y−1</sub> × (1 + r)'),
            ('ul', ['<b>B</b> is the balance at the end of year <i>y</i>, starting from zero.', '<b>D</b> is the yearly deposit.', '<b>r</b> is the yearly interest rate as a decimal.']),
            ('p', 'Here is how the starting plan builds, with ₹1.5 lakh a year at ' + f'{_sv["rate"]:g}' + '%:'),
            ('table', 'The balance at key points', ['Year', 'Deposited so far', 'Interest so far', 'Balance', 'Phase'], _s_time, False),
            ('note', 'In practice, interest is worked out each month on the lowest balance between the 5th and the end of the month and credited at year end. A deposit made by the 5th of April earns for the whole year, which is what this calculator assumes. A monthly saver earns a little less than shown.')]),
        dict(id='maturity-table', nav='Maturity table', h2='Sukanya Samriddhi Maturity for Different Deposits and Rates', blocks=[
            ('p', 'The maturity value after 21 years for each yearly deposit at some interest rates:'),
            ('matrix', matrix('sukanya-samriddhi-yojana-calculator', [(inr(d), {'amt': d}) for d in (12000, 24000, 50000, 100000, 150000)], [(f'{r}%', {'rate': r}) for r in (6, 7, 8, 9)], ssy, 'Yearly deposit', 'Sukanya Samriddhi maturity value by yearly deposit and interest rate')),
            ('note', 'The rate is set by the government and revised. These rates are what-ifs to compare, not a forecast.'),
            ('h3', 'If you save by the month'),
            ('p', 'Treat a monthly saving as a yearly deposit of twelve times the amount. At the calculator’s starting rate:'),
            ('table', 'Monthly saving turned into a yearly deposit', ['Monthly saving', 'Yearly deposit', 'You deposit in 15 years', 'Interest earned', 'Maturity value'], _s_monthly, False),
            ('note', 'A monthly saver earns a little less than the table shows, because the real account works interest out monthly. Treat the table as a guide to the size of the result.')]),
        dict(id='eligibility', nav='Eligibility and rules', h2='Sukanya Samriddhi Yojana: Eligibility and Rules in Plain Terms', blocks=[
            ('table', 'Sukanya Samriddhi Yojana at a glance', ['', 'Rule'], [
                ['Who the account is for', 'A girl child. A parent or legal guardian opens it in her name'],
                ['When it can be opened', 'Before she turns 10'],
                ['How many accounts', 'One account for each girl, and usually two for a family. There is an exception for twins or triplets. Check the current rules'],
                ['Yearly deposit', 'At least ₹250 and at most ₹1.5 lakh in a financial year'],
                ['Deposit period', '15 years from opening'],
                ['Maturity', '21 years from opening'],
                ['Interest', 'Set by the government, revised, and compounded yearly'],
                ['Part withdrawal', 'For her education, after she turns 18 or passes Class 10, within a limit']], True),
            ('p', 'The table is a summary. The age limit for opening the account, the number of accounts, the withdrawal limits and the tax treatment are set by the government and can change. Check the current rules with your bank or post office before you open one.'),
            ('table', 'The account matures 21 years after opening, so her age at opening sets her age at maturity', ['Girl’s age when the account opens', 'Her age at maturity', 'Her age when deposits stop'], _s_age, False)]),
        dict(id='goal', nav='Planning for education', h2='Planning for Her Education and Other Goals', blocks=[
            ('p', 'Most families open an account for higher education or a wedding. The money arrives 21 years after you start, so judge it against what that goal will cost then. An education that costs ₹25 lakh today would cost about <b>' + inr(_s_edu) + '</b> in 21 years if prices rise 6% a year: that is an assumption, not a forecast.'),
            ('p', 'Use the ' + lk('goal-planning-calculator') + ' to size a goal in future prices and the SIP or lumpsum that reaches it, and compare the result with the maturity value above. If the gap is large, you can add a market-linked SIP, which can earn more or less than a fixed rate. Try the ' + lk('sip-calculator') + '.'),
            ('p', 'Partial withdrawal for her education is allowed once she turns 18 or passes Class 10, within the scheme’s limit, so you do not have to wait for maturity. Check the current limit.')]),
        dict(id='features', nav='Features', h2='Sukanya Samriddhi Yojana at a Glance: Why Parents Use It', blocks=[
            ('features', [('shield', 'Government-backed', 'The scheme is run by the Government of India, and the interest is not linked to the market.'),
                          ('lock', 'A long, steady plan', 'You save for 15 years and the money keeps earning until year 21, so it works best when you leave it alone.'),
                          ('calendar_month', 'Small and flexible deposits', 'You can start with ₹250 a year and deposit any amount up to ₹1.5 lakh, in one go or in instalments.'),
                          ('newspaper', 'Tax', 'The scheme has carried tax benefits on the deposit, the interest and the maturity. The tax rules change, so check the current rules.')])]),
        dict(id='compare', nav='SSY vs PPF', h2='Sukanya Samriddhi Yojana vs PPF', blocks=[
            ('table', 'Sukanya Samriddhi Yojana and PPF compared', ['', 'Sukanya Samriddhi Yojana', 'PPF'], [
                ['Who can open it', 'A parent or guardian, for a girl child', 'Any resident individual, in their own name'],
                ['Yearly deposit', '₹250 to ₹1.5 lakh', '₹500 to ₹1.5 lakh'],
                ['You deposit for', '15 years', '15 years, and it can be extended in blocks of five'],
                ['Maturity', '21 years from opening', '15 years, then optional extensions'],
                ['Interest', 'Set by the government and revised', 'Set by the government and revised'],
                ['Best for', 'A long goal for a daughter', 'General long-term saving']], True),
            ('p', 'Both are government schemes with a yearly limit of ₹1.5 lakh, and each has its own limit. Work out the PPF side with the ' + lk('ppf-calculator') + '.'),
            ('note', 'Limits, rates and tax treatment are set by the government and can change. Check the current rules.')]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Sukanya Samriddhi Calculator Leaves Out', blocks=[
            ('features', [(None, 'A changing rate', 'The estimate uses one rate for 21 years. The government revises the rate, so the real result can be higher or lower.'),
                          (None, 'Monthly deposits', 'The calculator deposits once a year, at the start. A monthly saver earns slightly less, because interest is worked out monthly.'),
                          (None, 'Withdrawals', 'A part withdrawal for education lowers the balance and the interest that follows. The estimate assumes none.'),
                          (None, 'Missed deposits', 'A year with no deposit leaves the account in default until it is revived. The calculator assumes every deposit is made.'),
                          (None, 'Tax and inflation', 'Neither is included. Check the current tax rules, and compare the result with the cost of the goal in future prices.')])]),
    ],
    faqs=[
        ('What is the Sukanya Samriddhi Yojana interest rate?', 'The government sets it and revises it, so it can change. The calculator starts at its own assumed rate of 8.2%, which is a starting value to work with: check the current rate and change it before you rely on the result.'),
        ('What will ₹1.5 lakh a year in Sukanya Samriddhi grow to?', 'At the calculator’s starting rate, ₹1.5 lakh a year for 15 years puts in ' + inr(_sb['parts'][0]) + ' and grows to about ' + inr(_sb['head']) + ' after 21 years. At 7% it would be ' + inr(val('sukanya-samriddhi-yojana-calculator', rate=7)) + ', and at 9% ' + inr(val('sukanya-samriddhi-yojana-calculator', rate=9)) + '.'),
        ('How much will I get if I deposit ₹5,000 a month?', '₹5,000 a month is ₹60,000 a year. At the calculator’s starting rate that grows to about ' + inr(val('sukanya-samriddhi-yojana-calculator', amt=60000)) + ' after 21 years on ' + inr(900000) + ' deposited. A monthly deposit earns slightly less than a deposit at the start of the year.'),
        ('What is the minimum and maximum deposit in Sukanya Samriddhi?', 'The minimum is ₹250 a year and the maximum is ₹1.5 lakh in a financial year. You can deposit in one amount or in instalments. Check the current rules before you plan, because limits can change.'),
        ('For how many years do I have to deposit?', 'For 15 years from the date the account opens. After that you make no deposits, but the balance keeps earning interest until the account matures 21 years after it opened.'),
        ('Who can open a Sukanya Samriddhi account?', 'A parent or legal guardian can open one in the name of a girl child, usually before she turns 10. There is a limit on the number of accounts for each family, with an exception for twins or triplets. Check the current rules with your bank or post office.'),
        ('When does the Sukanya Samriddhi account mature?', 'Twenty-one years after it was opened. If the account opens when she is 3, it matures when she is 24. In this calculator the maturity age is her age today plus 21. The maturity value itself does not depend on her age.'),
        ('Can I withdraw from Sukanya Samriddhi before maturity?', 'In general, a part withdrawal is allowed for her education once she turns 18 or passes Class 10, up to a limit on the balance. The account can be closed early in specified cases such as her marriage after 18. Check the current rules.'),
        ('What happens if I miss a yearly deposit?', 'The account is treated as in default. You can usually revive it by depositing the minimum for each missed year, with a small penalty, within the deposit period. Check the current rules with your bank or post office.'),
        ('Is Sukanya Samriddhi interest compounded yearly?', 'Yes. Interest is worked out each month on the lowest balance between the 5th and the end of the month and added to the account once a year. This calculator simplifies that to a deposit at the start of the year, with interest compounded yearly.'),
        ('Is Sukanya Samriddhi better than PPF?', 'They are different. Sukanya Samriddhi is for a girl child and matures after 21 years. PPF is for any resident and runs 15 years, with extensions. Both carry a government-set rate and a limit of ₹1.5 lakh a year. Compare them with the ' + lk('ppf-calculator') + '.'),
        ('Do I need to deposit for all 21 years?', 'No. You deposit for the first 15 years only. In years 16 to 21 the balance earns interest without further deposits. In the starting plan that is the difference between ' + inr(_s_after) + ' at year 15 and ' + inr(_s_last) + ' at maturity.'),
        ('Is the Sukanya Samriddhi maturity amount taxable?', 'Tax treatment of the deposit, the interest and the maturity depends on the rules in force and can change. The calculator does not include tax. Check the current rules or ask a tax adviser.'),
        ('Can I open Sukanya Samriddhi accounts for two daughters?', 'In general, one account is allowed for each girl child and usually two for a family. For twins or triplets there is an exception. Rules change, so check the current ones with your bank or post office.'),
    ])
