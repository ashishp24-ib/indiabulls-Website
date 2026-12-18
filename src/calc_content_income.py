#!/usr/bin/env python3
"""The words of one calculator page: the Income Tax Calculator (old and new regime, FY 2026-27), the advanced version.

Written for this page (18 Dec 2026), in the same shape as the finished entries of calc_content.py. Every figure in a table, a worked example or an answer is worked
out here by src/calc_engine.py (E.run on the calculator's own inputs, E.tax_new and E.tax_old for the simple tables) so a table and the calculator cannot disagree;
asserts at the foot of the helpers check the formulas written here against the engine for the worked example. The page says what the arithmetic assumes and what it leaves out,
names every deduction in words (the Income-tax Act, 2025 renumbers the sections from 1 April 2026, so no section number is quoted) and sends the reader to the
Income Tax Department and a tax professional. Nothing here is tax advice.
"""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

SLUG = 'income-tax-calculator'
SPEC = SPECS[SLUG]
N, O = E.tax_new, E.tax_old
NEW, OLD, SUR = E.NEW_SLABS, E.OLD_SLABS, E.SUR
STD_N, STD_O = 75000, 50000            # standard deductions applied to salary, new and old regime
REB_N, REB_O = 1200000, 500000         # taxable income up to which the rebate makes tax nil, new and old regime
REB_N_AMT, REB_O_AMT = 60000, 12500    # the largest rebate, new and old regime
LIM = dict(d80c=150000, nps1b=50000, hl=200000)                       # deduction limits the calculator applies (checked against the inputs below)
for _k, _v in LIM.items(): assert next(i for i in SPEC['inputs'] if i['k'] == _k)['max'] == _v
LIM_MED, LIM_MED_S, LIM_SAV, LIM_SAV_S = 25000, 50000, 10000, 50000   # health insurance and savings interest limits, below and from 60
CG_EX, CG_ST, CG_LT = 125000, .20, .125                               # the equity gains rules the calculator applies
BIG = 50000000                                                         # the income input's top: larger incomes are entered as income plus other income

# index of each row of the calculator's result table (res['tool'])
BETTER, SAVED, TI_N, DD_N, TX_N, SL_N, RB_N, CG_N, SU_N, CE_N, TOT_N, TI_O, DD_O, TX_O, SL_O, RB_O, CG_O, SU_O, CE_O, TOT_O, PAID, STILL, SHARE, MONTH = range(24)


def lakh(v):
    """₹12 lakh, ₹12.75 lakh, ₹1 crore, ₹2.5 crore: a round rupee amount in the words people use; under a lakh, in rupees."""
    if v >= 1e7: return f'₹{v / 1e7:g} crore'
    if v >= 1e5: return f'₹{v / 1e5:g} lakh'
    return inr(v)


def num(s): return int(s.replace('₹', '').replace(',', '').replace('−', '').replace('-', ''))


def run(**o): return E.run(SPEC, o)


def Z(**o):
    """The calculator with no deduction unless one is named (its own default is the ₹1.5 lakh savings deduction)."""
    o.setdefault('d80c', 0)
    t = o.pop('total', None)
    if t is not None: o['inc'] = min(t, BIG); o['oth'] = o.get('oth', 0) + max(t - BIG, 0)
    return E.run(SPEC, o)


def row(res, i): return res['tool'][i][1]
def ded(res): return num(res['x']['ded'])   # the old regime's deductions (savings, insurance, loan interest and the rest), as the sentence under the answer states them
def sc(res, a, b): return inr(amt(res, a) + amt(res, b))   # surcharge and cess together
def amt(res, i): return num(row(res, i))
def srate(t, cap):
    r = 0.0
    for lim, q in SUR:
        if t > lim and q <= cap: r = q
    return r
def ratio(v, inc): return f'{v / inc * 100:.1f}%'


def wc(s): return len(re.sub(r'<[^>]+>', ' ', s).split())


def breakdown(t, slabs):
    """Rows of a slab by slab working: slab, income in it, rate, tax. Only the slabs the taxable income reaches."""
    rows, lo, tot = [], 0.0, 0.0
    for hi, r in slabs:
        if t > lo:
            part = min(t, hi) - lo; tot += part * r
            rows.append([(f'{lakh(lo)} to {lakh(hi)}' if hi < 1e17 else f'Above {lakh(lo)}') if lo else f'Up to {lakh(hi)}', inr(part), f'{r * 100:g}%', inr(part * r)])
        lo = hi
    return rows, tot


def slab_rows(slabs):
    out, lo = [], 0
    for hi, r in slabs:
        lab = f'Up to {lakh(hi)}' if lo == 0 else (f'{lakh(lo)} to {lakh(hi)}' if hi < 1e17 else f'Above {lakh(lo)}')
        out.append((lab, 'Nil' if r == 0 else f'{r * 100:g}%')); lo = hi
    return out


def old_rows():
    """The old regime's slab bands for the three ages: every limit any age uses, and the rate each age pays inside the band."""
    lims = sorted({hi for sl in OLD.values() for hi, _ in sl if hi < 1e17})
    def rate(sl, x):
        for hi, r in sl:
            if x <= hi: return 'Nil' if r == 0 else f'{r * 100:g}%'
    rows, lo = [], 0
    for hi in lims + [1e18]:
        mid = lo + 1 if hi > 1e17 else (lo + hi) / 2
        lab = f'Up to {lakh(hi)}' if lo == 0 else (f'{lakh(lo)} to {lakh(hi)}' if hi < 1e17 else f'Above {lakh(lo)}')
        rows.append([lab] + [rate(OLD[k], mid) for k in ('u60', 's60', 's80')]); lo = hi
    return rows


def break_even(inc, **o):
    """The smallest deductions (rounded up to the next ₹1,000) at which the old regime tax is no more than the new regime tax, found by bisection with the calculator itself.
    The deductions go in the calculator's 'other deductions' and 'HRA' fields (₹10 lakh and ₹20 lakh at most, so up to ₹30 lakh in all); 0 if the old regime already costs no more."""
    tn = amt(Z(inc=inc, **o), TOT_N)
    def old(d): return amt(Z(inc=inc, ded=min(d, 1e6), hra=max(d - 1e6, 0), **o), TOT_O)
    if old(0) <= tn: return 0
    lo, hi = 0.0, 3e6
    if old(hi) > tn: return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if old(mid) <= tn: hi = mid
        else: lo = mid
    d = math.ceil(hi / 1000) * 1000
    while old(d) > tn: d += 1000
    assert old(d) <= tn < old(d - 1000) if d >= 1000 else True
    return d


# ---------------------------------------------------------------- the worked example: the calculator's first answer (₹15 lakh, salaried, below 60, ₹1.5 lakh of savings deduction)
_d = run()
_inc = _d['v']['inc']; _ded = ded(_d)
assert (_inc, _ded, _d['v']['who'], _d['v']['age']) == (1500000, LIM['d80c'], 'sal', 'u60')
_tn, _to = amt(_d, TOT_N), amt(_d, TOT_O)
_t_new, _t_old = _inc - STD_N, _inc - STD_O - _ded
_rows_n, _tot_n = breakdown(_t_new, NEW)
_rows_o, _tot_o = breakdown(_t_old, OLD['u60'])
assert inr(_t_new) == row(_d, TX_N) and inr(_t_old) == row(_d, TX_O)
assert inr(_tot_n) == row(_d, SL_N) and inr(_tot_o) == row(_d, SL_O)
assert round(_tot_n * 1.04) == _tn and round(_tot_o * 1.04) == _to == amt(_d, TOT_O)
assert _tn == round(N(_inc)) and _to == round(O(_inc, _ded))
_slab_12 = E._slab(REB_N, NEW)                                  # the tax on ₹12 lakh before the rebate: the rebate cancels it
assert _slab_12 == REB_N_AMT
_r15 = NEW[3][1]                                                # the rate of the slab just above ₹12 lakh
_relief_end = REB_N + _slab_12 / (1 - _r15)                     # taxable income up to which marginal relief still helps
_sal_nil = REB_N + STD_N                                        # salary that gives ₹12 lakh of taxable income
assert amt(Z(inc=_sal_nil), TOT_N) == 0 and amt(Z(inc=_sal_nil + 1000), TOT_N) > 0
assert abs(E._slab(_relief_end, NEW) - (_relief_end - REB_N)) < 1e-6
_common = Z(d80c=LIM['d80c'], nps1b=LIM['nps1b'], med=LIM_MED, par='s60', medp=LIM_MED_S, hl=LIM['hl'])   # every common limit together, no HRA
_common_ded = ded(_common)
_first_above = next(i for i in (800000, 1000000, 1200000, 1500000, 2000000, 2500000) if break_even(i) > _common_ded)   # the first income at which the common limits fall short of the break-even
assert _common_ded == 150000 + 50000 + 25000 + 50000 + 200000

_inc_levels = (500000, 750000, 1000000, 1275000, 1500000, 2000000, 2500000, 3000000, 5000000, 10000000)
_be_levels = (800000, 1000000, 1200000, 1500000, 2000000, 2500000, 5000000, 10000000)
_rebate_levels = (1200000, 1275000, 1280000, 1300000, 1325000, 1350000)
_sur_levels = (5000000, 5050000, 5100000, 5200000, 5500000)
_big_levels = (6000000, 12000000, 25000000, 60000000)
for _i in _inc_levels: assert amt(Z(inc=_i), TOT_N) == round(N(_i)) and amt(Z(inc=_i, d80c=150000), TOT_O) == round(O(_i, 150000))
for _i in _sur_levels: assert amt(Z(who='oth', inc=_i), TOT_N) == round(N(_i, False))
_sur_add = amt(Z(who='oth', inc=_sur_levels[1]), TOT_N) - amt(Z(who='oth', inc=_sur_levels[0]), TOT_N)
assert _sur_add == round(50000 * 1.04)


# ---------------------------------------------------------------- tables
def tax_matrix():
    head = ['Salaried income', 'New regime', 'Old, no deductions', 'Old, ₹1.5 lakh savings deduction', 'Old, ₹' + f'{_common_ded / 1e5:g}' + ' lakh of deductions']
    body = []
    for i in _inc_levels:
        body.append([inr(i), inr(amt(Z(inc=i), TOT_N)), inr(amt(Z(inc=i), TOT_O)), inr(amt(Z(inc=i, d80c=150000), TOT_O)),
                     inr(amt(Z(inc=i, d80c=LIM['d80c'], nps1b=LIM['nps1b'], med=LIM_MED, par='s60', medp=LIM_MED_S, hl=LIM['hl']), TOT_O))])
    return 'Income tax for a salaried person below 60 at different incomes, with cess, FY 2026-27', head, body


def rebate_table():
    body = []
    for g in _rebate_levels:
        r = Z(inc=g)
        body.append([inr(g), row(r, TX_N), row(r, SL_N), inr(amt(r, RB_N)), row(r, TOT_N)])
    return 'Tax around the 12 lakh rebate limit, new regime, salaried', ['Salary', 'Taxable income', 'Tax at slab rates', 'Rebate and marginal relief', 'Tax payable, with cess'], body


def old_rebate_table():
    body = []
    for g in (550000, 560000, 600000, 700000):
        r = Z(inc=g, d80c=0)
        body.append([inr(g), row(r, TX_O), row(r, SL_O), inr(amt(r, RB_O)), row(r, TOT_O)])
    return 'Tax around the 5 lakh rebate limit, old regime, salaried, no deductions', ['Salary', 'Taxable income', 'Tax at slab rates', 'Rebate', 'Tax payable, with cess'], body


def surcharge_table():
    base = amt(Z(who='oth', inc=_sur_levels[0]), TOT_N)
    body = []
    for i in _sur_levels:
        t = amt(Z(who='oth', inc=i), TOT_N)
        body.append([inr(i), inr(t), inr(i - _sur_levels[0]), inr(t - base)])
    return 'Tax just above 50 lakh, new regime, business or other income', ['Income', 'Tax, with cess', 'Income above ₹50 lakh', 'Tax above the ₹50 lakh figure'], body


def big_tables():
    nb, ob = [], []
    for g in _big_levels:
        n, o = Z(total=g), Z(total=g, d80c=150000)
        tn_, to_ = num(row(n, TX_N)), num(row(o, TX_O))
        nb.append([inr(g), inr(tn_), f'{srate(tn_, .25) * 100:g}%', row(n, SL_N), sc(n, SU_N, CE_N), row(n, TOT_N), ratio(amt(n, TOT_N), g)])
        ob.append([inr(g), inr(to_), f'{srate(to_, .37) * 100:g}%', row(o, SL_O), sc(o, SU_O, CE_O), row(o, TOT_O), ratio(amt(o, TOT_O), g)])
    head = ['Salaried income', 'Taxable income', 'Surcharge rate', 'Tax at slab rates', 'Surcharge and cess', 'Total tax', 'Share of income']
    return ('New regime tax at high incomes, salaried', head, nb), ('Old regime tax at high incomes, salaried, with the ₹1.5 lakh savings deduction', head, ob)


def senior_table():
    head = ['Salaried income', 'New regime (any age)', 'Old, below 60', 'Old, 60 to 79', 'Old, 80 and above']
    body = [[inr(i), inr(amt(Z(inc=i), TOT_N))] + [inr(amt(Z(inc=i, age=a), TOT_O)) for a in ('u60', 's60', 's80')] for i in (600000, 800000, 1000000, 1500000, 2500000)]
    return 'Tax by age at different incomes, with no old regime deductions, with cess', head, body


def be_table():
    body = []
    for i in _be_levels:
        a, b, c = break_even(i), break_even(i, who='oth'), break_even(i, age='s60')
        body.append([inr(i), inr(a), inr(b), inr(c), ratio(a, i)])
    return 'Deductions needed for the old regime to cost no more than the new regime, FY 2026-27', ['Yearly income', 'Salaried, below 60', 'Business or other, below 60', 'Salaried, 60 to 79', 'Salaried, below 60: share of income'], body


PROFILES = [
    ('Salaried, ₹10 lakh, the ₹1.5 lakh savings deduction only', dict(inc=1000000, d80c=150000)),
    ('Salaried, ₹15 lakh, savings deduction, own NPS and health insurance', dict(inc=1500000, d80c=150000, nps1b=50000, med=25000)),
    ('Salaried, ₹20 lakh, savings deduction, health insurance, home loan interest and HRA of ₹1.5 lakh', dict(inc=2000000, d80c=150000, med=25000, hl=200000, hra=150000)),
    ('Salaried, ₹30 lakh, every common limit and HRA of ₹3 lakh', dict(inc=3000000, d80c=150000, nps1b=50000, med=25000, par='s60', medp=50000, hl=200000, hra=300000)),
    ('Salaried, aged 62, ₹12 lakh, savings deduction, health insurance, ₹50,000 of savings account interest', dict(inc=1200000, age='s60', d80c=150000, med=50000, sav=50000)),
]


def profile_table():
    body = []
    for lab, o in PROFILES:
        r = Z(**o)
        body.append([lab, inr(ded(r)), row(r, TOT_N), row(r, TOT_O), row(r, BETTER), row(r, SAVED)])
    return 'The better regime for five different profiles, FY 2026-27', ['Profile', 'Old regime deductions', 'New regime tax', 'Old regime tax', 'Better regime', 'Tax saved'], body


def gains_table():
    base = Z(inc=3000000)
    b0 = amt(base, TOT_N)
    body = []
    for lt in (100000, CG_EX, 225000, 500000, 1000000):
        r = Z(inc=3000000, ltcg=lt)
        body.append([inr(lt), inr(max(lt - CG_EX, 0)), row(r, CG_N), inr(amt(r, TOT_N) - b0), row(r, TOT_N)])
    return 'Long-term gains on shares added to a salary of ₹30 lakh, new regime', ['Long-term gain', 'Gain above ₹1,25,000', 'Tax on the gain, before cess', 'Extra tax from the gain, with cess', 'Total tax, with cess'], body


def cliff_table():
    body = []
    for st in (0, 250000, 275000, 300000, 400000):
        r = Z(inc=1000000, stcg=st)
        body.append([inr(st), inr(amt(r, TX_N) - st), row(r, RB_N), row(r, CG_N), row(r, TOT_N)])
    return 'A salary of ₹10 lakh with short-term gains on shares, new regime', ['Short-term gain', 'Taxable income from salary', 'Rebate', 'Tax on the gain, before cess', 'Total tax, with cess'], body


def exempt_table():
    body = []
    for s in (300000, 400000, 475000, 575000):
        r = Z(inc=s, stcg=100000)
        body.append([inr(s), inr(amt(r, TX_N) - 100000), row(r, CG_N), row(r, TOT_N)])
    return 'Short-term gains of ₹1 lakh on shares added to a salary, new regime', ['Salary', 'Taxable income from salary', 'Tax on the gain, before cess', 'Total tax, with cess'], body


def gains_sur_table():
    body = []
    for tot in (3000000, 6000000, 12000000, 25000000):
        a, b = Z(total=tot), Z(total=tot, ltcg=2000000)
        extra = amt(b, TOT_N) - amt(a, TOT_N)
        body.append([inr(tot), inr(extra), f'{extra / (2000000 - CG_EX) * 100:.2f}%'])
    return 'The tax a ₹20 lakh long-term gain adds at different salaries, new regime', ['Salary', 'Extra tax from the gain, with cess', 'As a share of the taxable gain'], body


def paid_table():
    body = []
    tax = amt(Z(inc=1500000), TOT_N)
    for p in (60000, tax, 120000):
        r = Z(inc=1500000, paid=p)
        body.append([inr(p), row(r, TOT_N), row(r, STILL), 'Tax still to pay' if amt(r, TOT_N) - p > 0 else ('Settled, nothing to pay' if amt(r, TOT_N) - p == 0 else 'Refund due')])
    return 'Tax already paid against a ₹15 lakh salary, new regime', ['Tax already paid', 'Tax for the year', 'Balance', 'Result'], body


assert len({break_even(i) for i in (2500000, 3000000, 5000000, 10000000)}) == 1   # above the last slab limit the break-even stops growing
_g_nil = Z(inc=3000000, ltcg=CG_EX)
assert amt(_g_nil, TOT_N) == amt(Z(inc=3000000), TOT_N)                                 # gains up to ₹1,25,000 cost nothing
_g = Z(inc=3000000, ltcg=225000); assert amt(_g, CG_N) == round(100000 * CG_LT) and num(row(_g, CG_N)) == 12500
_cl = Z(inc=1000000, stcg=300000); _cl0 = Z(inc=1000000)
assert amt(_cl0, TOT_N) == 0 and amt(_cl, TOT_N) == round((E._slab(1000000 - STD_N, NEW) + 300000 * CG_ST) * 1.04)   # the rebate is lost, the gain taxed at 20%
_ex = Z(inc=300000, stcg=100000); assert amt(_ex, TOT_N) == 0                           # unused basic exemption covers the whole gain
_senior_ded = E.run(SPEC, dict(age='s60', sav=60000, d80c=0))
assert ded(_senior_ded) == LIM_SAV_S

# ---------------------------------------------------------------- the page
PAGES = {SLUG: dict(
    title='Income Tax Calculator FY 2026-27: Old vs New | Indiabulls',
    desc='Free income tax calculator for FY 2026-27: compare the old and new regimes with deductions, capital gains, rebate and TDS, and see your refund or balance.',
    h1='Income Tax Calculator', tail='Old vs New Regime, FY 2026-27',
    lead='Use this income tax calculator to compare the old and new regimes for FY 2026-27 on your own income, deductions, capital gains and tax already paid. It shows the tax under each regime, the one that costs less, and the refund or balance still to pay.',
    family=['income-tax-calculator', 'in-hand-salary-calculator', 'hra-calculator', 'tds-calculator', 'elss-calculator'],
    more=['nps-calculator', 'ppf-calculator', 'epf-calculator', 'home-loan-emi-calculator', 'gratuity-calculator', 'sip-calculator'],
    cta='Start investing',
    note='An estimate for a resident individual in FY 2026-27. It leaves out non-residents, capital gains other than on shares and equity funds, business losses, house property loss, agricultural income, alternative minimum tax, interest and penalties, and exemptions such as LTA, perquisites and ESOPs. Check the current rules on the Income Tax Department’s website or with a tax professional.',
    sections=[
        dict(id='what-is', nav='What is it', h2='What Is an Income Tax Calculator?', blocks=[
            ('p', 'An income tax calculator works out the tax an individual owes on a year’s income. India has two ways of doing it, the new regime and the old regime, and for a year you are taxed under one of them. This calculator runs both together on the same facts, so you see the two figures, the regime that costs less and the gap in rupees.'),
            ('p', 'It is built for more than a salary. You can add rent received, interest and dividends, savings account interest and gains on shares and equity funds. You can enter each old regime deduction on its own line, with the limit shown, and the tax you have already paid through TDS and advance tax. The result then tells you how much is still to pay, or how much refund to expect.'),
            ('p', 'On a salary of ' + inr(_inc) + ' with the ' + inr(_ded) + ' savings deduction, the new regime tax is <b>' + inr(_tn) + '</b> and the old regime tax is <b>' + inr(_to) + '</b>, so the ' + _d['x']['better'] + ' regime costs ' + _d['x']['diff'] + ' less. Change any figure and the answer, the table and the chart update.'),
            ('p', 'The calculator assumes a resident individual, financial year 2026-27 and the rates and limits set out on this page. The Income-tax Act, 2025 replaces the 1961 Act from 1 April 2026 and renumbers its sections, so this page names each deduction in words instead of by section number.'),
            ('note', 'This is an estimate, not a tax return or tax advice. Rules change, so check the current position on the Income Tax Department’s website and ask a tax professional about your own case.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Income Tax Calculator', blocks=[
            ('p', 'The inputs are in three groups. Fill in the first and the third as they apply to you, and the second only if you might choose the old regime.'),
            ('steps', [('Your income', 'Choose Salary or Business or other, and your age. Enter the year’s salary or business income before any deduction, then add rent, interest, dividends and any gains on shares if you have them. The calculator takes the standard deduction itself.'),
                       ('Deductions (old regime)', 'Enter each deduction on its own line: the savings deduction, your own and your employer’s NPS contribution, health insurance for you and your parents, home loan interest, education loan interest, HRA and other exempt allowances, and anything else. Each line stops at its limit.'),
                       ('Tax already paid', 'Enter the TDS and advance tax paid so far in the year. This is what turns the tax for the year into a balance to pay or a refund.'),
                       ('Read both regimes', 'The result shows the tax under each regime, the better one and what it saves, and the share of your income that goes in tax. Two cards set the new and the old regime side by side, with the tax of each and what the better one saves. Tap a card to see its workings: how the total income narrows to the taxable income, then the slab tax, rebate, tax on gains, surcharge and cess. It opens on the better one.')]),
            ('table', 'What to enter in each field', ['Field', 'What to enter', 'Counts in'], [
                ['Income type and age', 'Salary or business or other; below 60, 60 to 79, or 80 and above', 'Both regimes: the standard deduction is for salary, age changes the old regime slabs'],
                ['Salary or business income', 'The year’s income before any deduction', 'Both regimes'],
                ['Basic + DA', 'Your yearly basic plus dearness allowance. Used only to cap the employer NPS deduction', 'Both regimes'],
                ['Rent received', 'The year’s rent from a property you let out. The calculator takes a 30% standard deduction on it', 'Both regimes'],
                ['Home loan interest, let-out house', 'The year’s interest on a loan for a house you let out. It reduces the rent you are taxed on', 'Both regimes; a loss is set off in the old regime only, up to ₹2 lakh with the self-occupied interest'],
                ['Interest and other income', 'Fixed deposit interest, dividends and similar income', 'Both regimes'],
                ['Savings account interest', 'Interest earned on savings accounts', 'Both regimes as income; a limited deduction in the old regime'],
                ['Short-term and long-term equity gains', 'The year’s net gains on listed shares and equity mutual funds', 'Both regimes, at their own rates'],
                ['Crypto and digital asset income', 'The year’s taxable income from digital assets. It is taxed at a flat 30%, with no deduction, rebate or set-off', 'Both regimes, at its own rate'],
                ['Old regime deductions', 'The amount you can claim on each line, up to its limit', 'Old regime only, except employer NPS'],
                ['TDS and advance tax already paid', 'The total tax paid for the year so far', 'The balance or refund']], True),
            ('p', 'To work out the HRA exemption for the deductions group, use the ' + lk('hra-calculator') + '. To see what a salary leaves in hand every month, try the ' + lk('in-hand-salary-calculator') + '.')]),
        dict(id='regimes', nav='Old vs new regime', h2='The New Regime and the Old Regime Explained', blocks=[
            ('p', 'Both regimes tax the same income, but they trade lower rates against deductions. The new regime has lower rates and few deductions. The old regime has higher rates but lets you subtract many deductions and exemptions first. Your income is the same in both; the difference is what you can take off it and the rate the rest pays.'),
            ('table', 'The new regime compared with the old regime, FY 2026-27, as this calculator works them out', ['', 'New regime', 'Old regime'], [
                ['Standard deduction (salaried)', inr(STD_N), inr(STD_O)],
                ['Deductions for savings, insurance, loans and rent', 'Not allowed', 'Allowed, each up to its limit'],
                ['Employer NPS contribution', 'Allowed up to 14% of basic + DA', 'Allowed up to 10% of basic + DA'],
                ['Slabs', f'{len(NEW)} slabs, from nil to {NEW[-1][1] * 100:g}%', f'Four slabs by age, nil to {OLD["u60"][-1][1] * 100:g}% (three from age 80)'],
                ['Does age change the slabs?', 'No', 'Yes: the basic exemption is higher from 60 and again from 80'],
                ['Rebate', f'Tax nil up to {lakh(REB_N)} of taxable income, with marginal relief just above', f'Up to {inr(REB_O_AMT)}, so tax nil up to {lakh(REB_O)} of taxable income'],
                ['Top surcharge', f'{SUR[2][1] * 100:g}%', f'{SUR[3][1] * 100:g}%'],
                ['Cess', '4%', '4%']], True),
            ('p', 'Neither regime is better for everyone. The new regime tends to win when your deductions are small and the old one when they are large. The break-even table further down shows how large. A salaried taxpayer can generally choose a regime each year; people with business income have tighter rules on switching, so check yours.')]),
        dict(id='formula', nav='How it is worked out', h2='How Income Tax Is Calculated, Step by Step', blocks=[
            ('p', 'The calculator follows the same order for each regime. Only the deductions and the slabs differ.'),
            ('steps', [('Add up your income', 'Salary or business income, plus rent after its 30% deduction, plus interest, dividends and savings account interest. Gains on shares are kept apart because they have their own rates.'),
                       ('Take off the deductions', 'The standard deduction for a salary, employer NPS, and in the old regime each deduction up to its limit. What is left is your taxable income.'),
                       ('Apply the slabs', 'Each slab’s rate applies to the part of your taxable income that falls inside it.'),
                       ('Subtract the rebate', 'If taxable income is within the limit, the rebate cancels the slab tax, up to its maximum. Just above the new regime limit, marginal relief keeps the tax from jumping.'),
                       ('Add tax on gains', 'Short-term gains on shares at ' + f'{CG_ST * 100:g}' + '% and long-term gains above ' + inr(CG_EX) + ' at ' + f'{CG_LT * 100:g}' + '%.'),
                       ('Add surcharge and cess', 'Surcharge at high incomes, then 4% health and education cess on the tax and surcharge.'),
                       ('Subtract tax already paid', 'The tax for the year less TDS and advance tax is what you still owe, or the refund due.')]),
            ('formula', '<b>Tax for the year</b> = ( slab tax − rebate + tax on gains + surcharge ) × 1.04<br><b>Balance</b> = Tax for the year − TDS and advance tax already paid')]),
        dict(id='slabs-new', nav='New regime slabs', h2='New Tax Regime Slabs for FY 2026-27', blocks=[
            ('p', 'In the new regime tax is charged slab by slab: each rate applies only to the part of your taxable income inside that slab. A salaried person gets a ' + inr(STD_N) + ' standard deduction before the slabs are applied.'),
            ('table', 'New tax regime slabs, FY 2026-27', ['Taxable income', 'Tax rate'], [[a, b] for a, b in slab_rows(NEW)], True),
            ('note', 'On top of the slab tax come the rebate (which makes the tax nil up to ' + lakh(REB_N) + ' of taxable income), any surcharge, and 4% health and education cess. The sections below explain each.')]),
        dict(id='slabs-old', nav='Old regime slabs', h2='Old Tax Regime Slabs for FY 2026-27', blocks=[
            ('p', 'The old regime’s slabs depend on age. A salaried person gets a ' + inr(STD_O) + ' standard deduction, and then you subtract the deductions you can claim to reach taxable income.'),
            ('table', 'Old tax regime slabs by age, FY 2026-27', ['Taxable income', 'Below 60', '60 to 79', '80 and above'], old_rows(), True),
            ('note', 'The rebate takes tax to nil when taxable income is up to ' + lakh(REB_O) + ', for every age. Surcharge and 4% cess are added after the slabs.')]),
        dict(id='example', nav='Worked example', h2='Worked Example: Tax on ' + lakh(_inc) + ' Under Both Regimes', blocks=[
            ('p', 'A salaried person below 60 earns ' + inr(_inc) + ' a year and can claim the ' + inr(_ded) + ' savings deduction in the old regime. Here is how the calculator gets to each answer.'),
            ('h3', 'New regime'),
            ('p', 'Taxable income is ' + inr(_inc) + ' less the ' + inr(STD_N) + ' standard deduction, which is <b>' + inr(_t_new) + '</b>. The slabs give:'),
            ('table', 'New regime tax on ' + inr(_inc) + ', slab by slab', ['Slab', 'Income in the slab', 'Rate', 'Tax'], _rows_n + [['Total on the slabs', inr(_t_new), '', inr(_tot_n)]], False),
            ('p', 'There is no rebate (taxable income is above ' + lakh(REB_N) + ') and no surcharge. Add 4% cess: ' + inr(_tot_n) + ' × 1.04 = <b>' + inr(_tn) + '</b>.'),
            ('h3', 'Old regime'),
            ('p', 'Taxable income is ' + inr(_inc) + ' less ' + inr(STD_O) + ' standard deduction less ' + inr(_ded) + ' of deductions, which is <b>' + inr(_t_old) + '</b>.'),
            ('table', 'Old regime tax on ' + inr(_inc) + ' with ' + inr(_ded) + ' of deductions, slab by slab', ['Slab', 'Income in the slab', 'Rate', 'Tax'], _rows_o + [['Total on the slabs', inr(_t_old), '', inr(_tot_o)]], False),
            ('p', 'Adding 4% cess gives ' + inr(_tot_o) + ' × 1.04 = <b>' + inr(_to) + '</b>.'),
            ('p', 'The new regime is lower by <b>' + inr(_to - _tn) + '</b> here, because ' + inr(_ded) + ' of deductions is not enough to make up for the old regime’s higher rates. Add more deductions in the calculator to see where that flips.')]),
        dict(id='tax-by-income', nav='Tax by income', h2='Income Tax on ₹5 Lakh to ₹1 Crore: New vs Old Regime', blocks=[
            ('p', 'The tax for a salaried person below 60 at common incomes, in FY 2026-27. The old regime is shown with no deductions and with two levels of deductions, on top of the standard deduction, so you can see how much they move the answer. The last column uses every common limit together: the savings deduction, own NPS, health insurance for you and for parents aged 60 or more, and home loan interest.'),
            ('matrix', tax_matrix()),
            ('p', 'Up to ' + inr(_sal_nil) + ' of salary the new regime tax is nil, because taxable income stays within ' + lakh(REB_N) + '. In the old regime the rebate covers taxable income only up to ' + lakh(REB_O) + ', so the same salary is taxed unless deductions bring it down. At ' + inr(2500000) + ' the new regime costs ' + inr(amt(Z(inc=2500000), TOT_N)) + ' against ' + inr(amt(Z(inc=2500000, d80c=150000), TOT_O)) + ' in the old regime with the ' + inr(150000) + ' savings deduction.'),
            ('note', 'All figures include 4% cess and assume salary only, taxed at the normal slab rates. For the figure at your own income and deductions, use the calculator above.')]),
        dict(id='deductions', nav='Deductions and limits', h2='Old Regime Deductions and Their Limits', blocks=[
            ('p', 'In the old regime you subtract these from your income before the slabs apply. The calculator takes each line only up to the limit in the table, so a larger entry counts for no more than the limit. The new regime allows none of them, except the standard deduction and the employer NPS contribution.'),
            ('table', 'Deductions the calculator allows and the limit on each, FY 2026-27', ['Deduction', 'Limit the calculator applies', 'Counts in'], [
                ['Standard deduction on salary', inr(STD_N) + ' new regime, ' + inr(STD_O) + ' old regime', 'Both regimes'],
                ['Savings and investments: PPF, ELSS, EPF, life insurance premium and similar', inr(LIM['d80c']) + ' in all', 'Old regime'],
                ['Your own NPS contribution, over and above the line above', inr(LIM['nps1b']), 'Old regime'],
                ['Employer’s NPS contribution', '14% of basic + DA in the new regime, 10% in the old', 'Both regimes'],
                ['Health insurance for you and your family', inr(LIM_MED) + ', or ' + inr(LIM_MED_S) + ' if you are 60 or above', 'Old regime'],
                ['Health insurance for your parents', inr(LIM_MED) + ', or ' + inr(LIM_MED_S) + ' if they are 60 or above', 'Old regime'],
                ['Interest on a home loan, self-occupied house', inr(LIM['hl']), 'Old regime'],
                ['Interest on an education loan', 'The interest you enter, no limit in the calculator', 'Old regime'],
                ['Savings account interest', inr(LIM_SAV) + ', or ' + inr(LIM_SAV_S) + ' if you are 60 or above', 'Old regime'],
                ['House rent allowance exemption', 'The amount you enter from the HRA calculator', 'Old regime'],
                ['Other deductions: donations, disability and similar', 'The amount you enter, up to ' + lakh(next(i for i in SPEC['inputs'] if i['k'] == 'ded')['max']), 'Old regime']], True),
            ('p', 'All the common limits together, without HRA, come to <b>' + inr(_common_ded) + '</b> for a taxpayer with parents aged 60 or more. That is the figure to hold against the break-even table below: from a salary of about ' + lakh(_first_above) + ' upward the old regime needs more than this, so HRA or other large deductions have to make up the rest.'),
            ('ul', ['<b>Savings deduction.</b> PPF, ELSS, the employee’s PF contribution, life insurance premiums and some similar items share the one ' + inr(LIM['d80c']) + ' limit. See the ' + lk('elss-calculator') + ', ' + lk('ppf-calculator') + ' and ' + lk('epf-calculator') + '.',
            '<b>NPS.</b> Your own extra contribution has its own ' + inr(LIM['nps1b']) + ' limit. The employer’s contribution counts in both regimes, with a lower cap in the old. See the ' + lk('nps-calculator') + '.',
                    '<b>Health insurance.</b> The limits are separate for you and for your parents, and each is higher for a senior citizen.',
                    '<b>Home loan interest.</b> The calculator takes only the interest on a self-occupied home, to ' + inr(LIM['hl']) + '. The ' + lk('home-loan-emi-calculator') + ' shows how much interest a loan carries.',
                    '<b>HRA.</b> Only if you are salaried and pay rent. Work out the exempt amount with the ' + lk('hra-calculator') + '.']),
            ('note', 'Limits and conditions change, and each deduction has eligibility rules and proof requirements. Check the current rules and ask a tax professional before you rely on a deduction.')]),
        dict(id='break-even', nav='When old regime wins', h2='How Much Deduction Makes the Old Regime Win?', blocks=[
            ('p', 'Because the old regime has higher rates, it only wins if your deductions are large enough. This table finds, for each income, the smallest deductions at which the old regime tax is no more than the new regime tax. The calculator itself finds it: it keeps trying different deduction amounts until the two taxes meet. Deductions here are on top of the standard deduction.'),
            ('table', be_table()[0], *be_table()[1:], False),
            ('p', 'At ' + lakh(1200000) + ' the new regime tax is nil, so the old regime has to reach nil too, which takes ' + inr(break_even(1200000)) + ' of deductions. At ' + lakh(1500000) + ' it takes ' + inr(break_even(1500000)) + '. From about ' + lakh(2500000) + ' upward the figure stops growing and stays at ' + inr(break_even(2500000)) + ' for a salaried person, because both regimes tax the top slice at ' + f'{NEW[-1][1] * 100:g}' + '%, so the gap between them stops widening.'),
            ('p', 'Hold these figures against what you can actually claim. The common limits add up to ' + inr(_common_ded) + ', so at the higher incomes it takes HRA or other large deductions to reach the break-even, and up to a salary of ' + inr(_sal_nil) + ' the new regime already costs nothing.'),
            ('note', 'The break-even moves with your age, with capital gains and with the limit on each deduction. Check each deduction’s limit and your eligibility before you count on it.')]),
        dict(id='choose', nav='Choosing a regime', h2='Which Regime Suits You? Five Profiles Compared', blocks=[
            ('p', 'There is no single answer, and this is not advice. These five profiles show how the result moves with income, age and the deductions a person can claim. Each is worked out by the calculator.'),
            ('table', profile_table()[0], *profile_table()[1:], True),
            ('p', 'Read across a row: the deductions column is what the old regime allows, and the two tax columns are the answer under each regime. Your own mix will differ, which is why the calculator takes each deduction on its own line.'),
            ('features', [('tune', 'What do my deductions add up to?', 'Add up the savings deduction, NPS, health insurance, home loan interest, HRA and the rest that you can actually claim. Compare that with the break-even table.'),
                          ('bar_chart', 'What is the gap in rupees?', 'Read the difference. A small gap may not be worth the effort of keeping proofs; a large one may.'),
                          ('home', 'Do I pay rent or a home loan?', 'These carry some of the largest old regime deductions. Work out the HRA part with the ' + lk('hra-calculator') + '.'),
                          ('calendar_month', 'Will it change next year?', 'Income, rent, a loan or a new investment can change the answer. Run the numbers again each year.'),
                          ('person', 'Does my age matter?', 'Only in the old regime, where the basic exemption and some limits rise at 60 and 80. The new regime’s slabs do not depend on age.'),
                          ('info', 'Is my income all salary?', 'Salary and business income can have different rules for choosing and switching regimes. Confirm yours with a tax professional.')])]),
        dict(id='rebate', nav='₹12 lakh rebate', h2='Is Income up to ₹12 Lakh Tax Free? The Rebate and Marginal Relief', blocks=[
            ('p', 'In the new regime a resident individual pays no tax if taxable income is up to ' + lakh(REB_N) + '. The rebate equals the tax on the slabs at that level, which is ' + inr(_slab_12) + ', so the tax becomes nil. For a salaried person, taxable income is income less the ' + inr(STD_N) + ' standard deduction, so the tax is nil up to <b>' + inr(_sal_nil) + '</b> of salary. For business or other income it is nil up to ' + lakh(REB_N) + '.'),
            ('p', 'The rebate would be a cliff if nothing softened it: ₹1 above the limit would cost ' + inr(_slab_12) + ' of tax. Marginal relief removes the cliff. Just above ' + lakh(REB_N) + ', the tax before cess cannot be more than the income above ' + lakh(REB_N) + '.'),
            ('table', rebate_table()[0], *rebate_table()[1:], False),
            ('p', 'A salary of ' + inr(_sal_nil + 50000) + ' gives taxable income of ' + inr(REB_N + 50000) + ', which is ' + inr(50000) + ' above the limit. The tax before cess is capped at ' + inr(50000) + ' instead of the ' + inr(E._slab(REB_N + 50000, NEW)) + ' the slabs give, and the tax with cess is ' + inr(amt(Z(inc=_sal_nil + 50000), TOT_N)) + '. The relief stops helping once taxable income reaches about ' + inr(_relief_end) + ' (a salary of about ' + inr(_relief_end + STD_N) + '), where the slab tax is lower than the cap anyway.'),
            ('h3', 'And in the old regime?'),
            ('p', 'The old regime’s rebate is smaller: up to ' + inr(REB_O_AMT) + ', which makes tax nil when taxable income is up to ' + lakh(REB_O) + '. The calculator applies no marginal relief at that limit, so slab tax applies in full above it.'),
            ('table', old_rebate_table()[0], *old_rebate_table()[1:], False),
            ('note', 'The rebate does not apply to tax on capital gains taxed at special rates. The section on capital gains below shows what that does to the tax.')]),
        dict(id='gains', nav='Capital gains', h2='Capital Gains on Shares and Equity Funds', blocks=[
            ('p', 'Gains on listed shares and equity mutual funds are not taxed on the slabs. The calculator assumes <b>short-term gains at ' + f'{CG_ST * 100:g}' + '%</b> and <b>long-term gains at ' + f'{CG_LT * 100:g}' + '% on the part above ' + inr(CG_EX) + '</b> in the year. The tax is added to the slab tax, with surcharge and 4% cess, and the rates are the same in both regimes. Enter the net gains for the year in the two gains fields.'),
            ('h3', 'The exemption on long-term gains'),
            ('p', 'The first ' + inr(CG_EX) + ' of long-term gains in a year is not taxed. Only the part above it is taxed, at ' + f'{CG_LT * 100:g}' + '%.'),
            ('table', gains_table()[0], *gains_table()[1:], False),
            ('p', 'A gain of ' + inr(CG_EX) + ' adds no tax. A gain of ' + inr(225000) + ' has ' + inr(225000 - CG_EX) + ' above the exemption, so ' + row(_g, CG_N) + ' is the tax before cess.'),
            ('h3', 'Unused basic exemption'),
            ('p', 'If your other income does not use up the basic exemption, the calculator sets the unused part against the gains, short-term first, before taxing them. A low salary with a gain of ' + inr(100000) + ':'),
            ('table', exempt_table()[0], *exempt_table()[1:], False),
            ('p', 'At a salary of ' + inr(300000) + ' the whole gain fits inside the unused exemption, so no tax is due on it. As salary rises there is less unused exemption, and from ' + inr(4 * 100000 + STD_N) + ' of salary, where taxable income reaches ' + inr(NEW[0][0]) + ', the gain is taxed in full.'),
            ('h3', 'The rebate does not cover gains'),
            ('p', 'The rebate cancels slab tax only. It never cancels the tax on capital gains, and the calculator gives the rebate only while your total income, gains included, is within the limit. A salary of ' + inr(1000000) + ' in the new regime pays nothing until short-term gains push the total over ' + lakh(REB_N) + ':'),
            ('table', cliff_table()[0], *cliff_table()[1:], False),
            ('p', 'Up to a gain of ' + inr(REB_N - (1000000 - STD_N)) + ' the rebate still cancels the slab tax and only the gain is taxed. A little above it, the slab tax comes back as well. The calculator does not model marginal relief when gains are present, so check the current rules for a total close to the limit.'),
            ('h3', 'Surcharge on gains'),
            ('p', 'At high incomes the surcharge on the tax on these gains is capped at 15%, even when the surcharge on other income is higher. The table shows the tax a long-term gain of ' + lakh(2000000) + ' adds at different salaries, as a share of the gain above the exemption:'),
            ('table', gains_sur_table()[0], *gains_sur_table()[1:], False),
            ('note', 'Only gains on listed shares and equity funds are modelled. Gains on property, debt funds, gold and unlisted shares follow other rules and are not included. Income from crypto and other digital assets has its own field and is taxed at a flat 30%. For your trades, the ' + lk('stock-average-calculator') + ' helps with your average cost. Rates and limits change, so check the current rules.')]),
        dict(id='surcharge-cess', nav='Surcharge and cess', h2='Surcharge and Cess on Income Tax', blocks=[
            ('p', 'Two charges are added to the tax. <b>Surcharge</b> applies when income is high: ' + f'{SUR[0][1] * 100:g}% above {lakh(SUR[0][0])}, {SUR[1][1] * 100:g}% above {lakh(SUR[1][0])}, {SUR[2][1] * 100:g}% above {lakh(SUR[2][0])}' + '. The old regime adds a fourth step, ' + f'{SUR[3][1] * 100:g}% above {lakh(SUR[3][0])}' + '; the new regime stops at ' + f'{SUR[2][1] * 100:g}' + '%. <b>Cess</b> is 4% of the tax plus surcharge, for health and education, on every taxpayer who owes tax.'),
            ('p', 'A surcharge also has marginal relief, so crossing a limit never adds more tax (before cess) than the income above it. The table shows incomes just above ' + lakh(SUR[0][0]) + ' under the new regime, as business or other income so that taxable income equals income:'),
            ('table', surcharge_table()[0], *surcharge_table()[1:], False),
            ('p', 'For the first part above ' + lakh(SUR[0][0]) + ' the tax before cess rises by exactly the extra income: ' + inr(50000) + ' more income adds ' + inr(_sur_add) + ', which is ' + inr(50000) + ' plus 4% cess. Further up the relief ends and each extra rupee settles at the slab rate plus surcharge, plus cess.'),
            ('p', 'At higher incomes the surcharge matters more, and the two regimes diverge because the old regime’s top surcharge rate is higher. These are salaried incomes at four levels:'),
            ('table', big_tables()[0][0], *big_tables()[0][1:], False),
            ('table', big_tables()[1][0], *big_tables()[1][1:], False),
            ('note', 'The surcharge rate shown is the one for that level of taxable income. Incomes above ' + lakh(BIG) + ' are entered as income plus other income. Check the current rules for the rates and limits.')]),
        dict(id='seniors', nav='Senior citizens', h2='Income Tax for Senior Citizens', blocks=[
            ('p', 'In the old regime the basic exemption is higher for senior citizens: ' + lakh(OLD['s60'][0][0]) + ' from age 60 and ' + lakh(OLD['s80'][0][0]) + ' from age 80, against ' + lakh(OLD['u60'][0][0]) + ' below 60. The new regime does not change its slabs with age, so a senior citizen’s new regime tax is the same as anyone else’s. Choose your age in the calculator to see both regimes for you.'),
            ('table', *senior_table(), False),
            ('p', 'Age also raises some old regime limits in the calculator: health insurance for yourself goes from ' + inr(LIM_MED) + ' to ' + inr(LIM_MED_S) + ', and the deduction on savings account interest from ' + inr(LIM_SAV) + ' to ' + inr(LIM_SAV_S) + '. If your parents are 60 or above, choose that for the parents’ health insurance line. A pension is generally taxed as salary, so a pensioner can enter it as salary to get the standard deduction; check the current rules.'),
            ('note', 'The table assumes no old regime deductions beyond the standard deduction. A senior citizen with deductions can see the old regime come out lower, so enter yours above. Senior citizens’ rules can differ from these assumptions, for example on deposit interest and advance tax, so check the current rules.')]),
        dict(id='tax-paid', nav='TDS and refund', h2='Tax Already Paid: TDS, Advance Tax, Refund or Balance', blocks=[
            ('p', 'The tax for the year is not always what you pay in one go. Much of it may already have been paid through the year. <b>TDS</b> is tax deducted at source: your employer deducts it from salary, and a bank deducts it on interest, for example. <b>Advance tax</b> is tax you pay yourself in instalments during the year, usually on income with no TDS, such as gains, rent or business income. Enter the total of both in the last field and the calculator subtracts it from the tax for the year.'),
            ('table', paid_table()[0], *paid_table()[1:], False),
            ('p', 'If the tax already paid is more than the tax for the year, the result shows a refund due, which you claim by filing your return. If it is less, the result shows the balance still to pay. The balance may be payable before you file, and delay can carry interest, which the calculator does not include.'),
            ('h3', 'Where to check what has been paid'),
            ('ul', ['<b>Form 16.</b> The certificate from your employer that shows the salary paid and the TDS deducted for the year.',
                    '<b>Form 26AS.</b> The tax credit statement on the Income Tax Department’s website, listing the TDS and tax deposited against your PAN.',
                    '<b>Annual Information Statement (AIS).</b> A wider statement from the same site that lists interest, dividends, share transactions and other items reported about you.']),
            ('p', 'Compare the three before you file, and enter the TDS and advance tax you find there. For how each kind of TDS works, see the ' + lk('tds-calculator') + '.'),
            ('note', 'Due dates for advance tax and for filing a return, and the situations in which advance tax applies, can change. Check the current rules on the Income Tax Department’s website.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Mistakes to Avoid When You Use the Calculator', blocks=[
            ('features', [('edit', 'Subtracting the standard deduction yourself', 'Enter your income before deductions. The calculator applies the ' + inr(STD_N) + ' (new) and ' + inr(STD_O) + ' (old) standard deduction to a salary.'),
                          ('check_circle', 'Counting deductions you cannot claim', 'Each deduction has its own limit and conditions. Enter only what you can prove, or the old regime will look better than it is.'),
                          ('lock', 'Expecting deductions in the new regime', 'Most deductions are not available in the new regime. Only the standard deduction and the employer NPS contribution count there.'),
                          ('account_balance_wallet', 'Forgetting income from other sources', 'Interest, dividends, rent and gains on shares are part of your total income. Add them in their own fields.'),
                          ('calendar_month', 'Entering a month’s figure', 'Every amount is for the whole year. Multiply a monthly salary, rent or premium by twelve.'),
                          ('newspaper', 'Treating the result as the tax to pay now', 'It is the tax for the year. Enter your TDS and advance tax to see what is left to pay, and confirm with your Form 16, Form 26AS and AIS.')])]),
        dict(id='left-out', nav='What it leaves out', h2='What This Calculator Does Not Include', blocks=[
            ('p', 'A calculator has to make choices. This one models a resident individual for FY 2026-27 and compares the two regimes on the rules set out above. Here is what it does not model, so you know when to look further:'),
            ('ul', ['<b>Non-residents.</b> The calculator is for a resident individual.',
                    '<b>Other capital gains.</b> Gains on property, debt funds, gold and unlisted shares are not included, only gains on listed shares and equity funds.',
                    '<b>Losses.</b> Business losses and their carry-forward, and losses on digital assets, are not modelled. A loss on a rented-out house is set off in the old regime only, up to ₹2 lakh together with the self-occupied interest, and nothing is carried forward.',
                    '<b>Agricultural income</b> and <b>the income of a minor</b> are not part of the calculation.',
                    '<b>Alternative minimum tax.</b> It is not worked out.',
                    '<b>Interest and penalties.</b> Interest on late or short advance tax, late filing and similar charges are not included.',
                    '<b>Exemptions and perquisites.</b> Leave travel allowance, perquisites, ESOP tax and similar items are not modelled. Enter only the taxable figure.',
                    '<b>Deposit interest for senior citizens.</b> The higher interest deduction is applied only to the savings account interest you enter.',
                    '<b>Changes in the rules.</b> The Income-tax Act, 2025 renumbers the sections from 1 April 2026, and slabs and limits can change.']),
            ('p', 'For a view that covers these, see a tax professional. Your employer’s payroll or the Income Tax Department’s website will give the position for the current year.')]),
        dict(id='nearby', nav='Nearby calculators', h2='Calculators That Go With Your Tax Planning', blocks=[
            ('ul', ['The ' + lk('hra-calculator') + ' finds the HRA exemption to enter under deductions.',
                    'The ' + lk('in-hand-salary-calculator') + ' turns a yearly CTC into the monthly salary you take home.',
                    'The ' + lk('tds-calculator') + ' works out the TDS on a payment.',
                    'The ' + lk('elss-calculator') + ', ' + lk('ppf-calculator') + ' and ' + lk('nps-calculator') + ' show the growth of the investments behind the savings deductions.',
                    'The ' + lk('home-loan-emi-calculator') + ' shows the interest on a home loan.',
                    'The ' + lk('gratuity-calculator') + ' and ' + lk('epf-calculator') + ' cover two parts of a salaried person’s retirement benefits.'])]),
    ],
    faqs=[
        ('How is income tax calculated for FY 2026-27?', 'Add your income, take off the standard deduction and, in the old regime, your deductions, and you have taxable income. Slab rates apply to it, the rebate comes off if you qualify, surcharge is added at high incomes and 4% cess goes on top. Then subtract the TDS and advance tax already paid. The calculator does this for both regimes at once.'),
        ('Which is better, the old or the new tax regime?', 'Neither wins for everyone. The new regime has lower rates and few deductions; the old regime has higher rates but lets you claim many deductions. On a salary of ' + inr(1500000) + ' the old regime needs about ' + inr(break_even(1500000)) + ' of deductions to match the new regime’s tax. Enter yours in the calculator and ask a tax professional.'),
        ('Is income up to ₹12 lakh tax free?', 'In the new regime, yes, for income taxed at slab rates: a rebate makes the tax nil when taxable income is up to ' + lakh(REB_N) + '. For a salaried person that is a salary of up to ' + inr(_sal_nil) + ', after the ' + inr(STD_N) + ' standard deduction. It does not cover tax on capital gains taxed at special rates.'),
        ('What is marginal relief on the ₹12 lakh limit?', 'It stops the tax jumping just above ' + lakh(REB_N) + '. The tax before cess cannot exceed the income above that limit. A salary of ' + inr(_sal_nil + 50000) + ', which is ' + inr(50000) + ' above the limit, pays ' + inr(amt(Z(inc=_sal_nil + 50000), TOT_N)) + ' with cess instead of the much larger figure the slabs alone give.'),
        ('What is the standard deduction in the old and new regime?', 'A salaried individual gets ' + inr(STD_N) + ' in the new regime and ' + inr(STD_O) + ' in the old regime, taken off salary before the slabs apply. The calculator applies it for you when you choose Salary. It is not given on business income, so pick Business or other for that.'),
        ('How much deduction do I need for the old regime to beat the new one?', 'It depends on income. For a salary of ' + inr(2500000) + ' the old regime costs no more once deductions reach about ' + inr(break_even(2500000)) + ' on top of the standard deduction; for ' + inr(1000000) + ' it is ' + inr(break_even(1000000)) + '. The break-even table on this page has more incomes.'),
        ('What is the ₹1.5 lakh deduction limit for PPF, ELSS and insurance?', 'In the old regime you can deduct up to ' + inr(LIM['d80c']) + ' a year for PPF, ELSS, your PF contribution, life insurance premiums and some similar items, taken together. The new regime does not allow it. The calculator stops this line at ' + inr(LIM['d80c']) + '. Check the current rules for what qualifies.'),
        ('How much health insurance premium can I deduct?', 'In the old regime, up to ' + inr(LIM_MED) + ' for you and your family, or ' + inr(LIM_MED_S) + ' if you are 60 or above, plus up to ' + inr(LIM_MED) + ' for your parents, or ' + inr(LIM_MED_S) + ' if they are 60 or above. The new regime allows none. Premiums must be paid as the rules require, so check the current rules.'),
        ('How is the NPS deduction treated in the two regimes?', 'Your own extra contribution to NPS is deductible up to ' + inr(LIM['nps1b']) + ' in the old regime only. Your employer’s contribution counts in both regimes, up to 14% of basic plus DA in the new regime and 10% in the old. Enter your basic salary in the calculator so it can apply the cap.'),
        ('How much home loan interest can I claim?', 'For a self-occupied house the calculator allows up to ' + inr(LIM['hl']) + ' of interest a year, in the old regime only. The new regime does not allow it. Interest on a loan for a let-out house has its own field and reduces the rent you are taxed on; a loss from it is set off in the old regime only, up to the same ₹2 lakh in all. See the ' + lk('home-loan-emi-calculator') + ' for the interest on a loan and check the current rules.'),
        ('How is HRA treated in the old and new regime?', 'The HRA exemption is for salaried people who pay rent and it counts in the old regime only. Work out the exempt amount with the ' + lk('hra-calculator') + ' and enter it in the HRA field of the deductions group. Keep your rent receipts; the new regime gives no HRA exemption.'),
        ('How are capital gains on shares taxed in the calculator?', 'It assumes short-term gains on listed shares and equity funds are taxed at ' + f'{CG_ST * 100:g}' + '%, and long-term gains at ' + f'{CG_LT * 100:g}' + '% on the part above ' + inr(CG_EX) + ' in a year, plus surcharge and cess. The rebate does not cover this tax. Check the current rules for the rates and limits.'),
        ('What are surcharge and health and education cess?', 'Surcharge is an extra charge on the tax at high incomes: ' + f'{SUR[0][1] * 100:g}% above {lakh(SUR[0][0])}, {SUR[1][1] * 100:g}% above {lakh(SUR[1][0])}, {SUR[2][1] * 100:g}% above {lakh(SUR[2][0])}' + ', and in the old regime ' + f'{SUR[3][1] * 100:g}% above {lakh(SUR[3][0])}' + '. Cess is 4% of tax plus surcharge, on every taxpayer who owes tax.'),
        ('What is the difference between TDS and advance tax?', 'TDS is tax deducted before you get the money, by your employer or a bank for example. Advance tax is tax you pay yourself during the year, in instalments, on income with no TDS. Both count as tax already paid, and the calculator subtracts them from the tax for the year to show the balance or refund.'),
        ('How do I find my refund, and what are Form 16, Form 26AS and AIS?', 'If tax already paid is more than the tax for the year, you are due a refund, claimed by filing your return. Form 16 is your employer’s certificate of salary and TDS. Form 26AS and the Annual Information Statement, on the Income Tax Department’s website, list tax deposited and income reported against your PAN.'),
        ('How is income tax different for senior citizens?', 'In the old regime the basic exemption is ' + lakh(OLD['s60'][0][0]) + ' from age 60 and ' + lakh(OLD['s80'][0][0]) + ' from age 80, and some limits are higher, such as ' + inr(LIM_MED_S) + ' for health insurance and ' + inr(LIM_SAV_S) + ' for savings account interest. The new regime’s slabs are the same for all ages. Pick your age in the calculator.'),
    ])}

if __name__ == '__main__':
    pg = PAGES[SLUG]
    print(len(pg['title']), len(pg['desc']), len(pg['faqs']))
    for q, a in pg['faqs']: print(wc(a), q)
