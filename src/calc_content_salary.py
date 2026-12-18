#!/usr/bin/env python3
"""The words of three calculator pages: the ELSS Tax Saving Calculator, the In-Hand Salary Calculator and the TDS Calculator.

Written for these pages (18 Dec 2026), in the same shape as the finished entries of calc_content.py and its sibling modules. Every figure in a table, a worked example or an
answer is worked out here by src/calc_engine.py (run, tax_new, tax_old) or by a formula in this file that is checked against the engine when the module loads, so a table and
the calculator cannot disagree. Rules that change (the new-regime slabs and rebate, the 80C-type deduction and its section number, TDS rates and thresholds, form names)
are stated as the usual rule with a pointer to check the current rules. Nothing here is tax advice or a promise of any return.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

ES, SL, TD = 'elss-calculator', 'in-hand-salary-calculator', 'tds-calculator'


def run(slug, **o): return E.run(SPECS[slug], o)
def tool(slug, i, **o): return run(slug, **o)['tool'][i][1]
def lakh(v): return f'₹{v / 1e7:g} crore' if v >= 1e7 else f'₹{v / 1e5:g} lakh'
def rs(v): return inr(v) if abs(v - round(v)) < 1e-9 else inr2(v)      # whole rupees where the amount is whole, paise where it is not


PAGES = {}

# ================================================================ ELSS
def _fac(r, n): return ((1 + r) ** n - 1) / r * (1 + r)


_e = run(ES, amt=150000, slab='30', rate=12, yrs=10)
_e_save, _e_saven, _e_put, _e_val = _e['tool'][2][1], _e['tool'][3][1], _e['tool'][4][1], _e['tool'][5][1]
_e_corpus = 150000 * _fac(.12, 10)
assert inr(_e_corpus) == _e_val and inr(150000 * .30 * 1.04) == _e_save
_s5, _s20, _s30 = (inr(val(ES, amt=150000, slab=s)) for s in ('5', '20', '30'))
_s50k = inr(val(ES, amt=50000, slab='20'))
_sip_m = val('sip-calculator', amt=12500, rate=12, yrs=10)
_lump_y = 150000 * _fac(.12, 10)
_over = run(ES, amt=300000, slab='30', rate=12, yrs=10)


def elss_value(s, o): return tool(s, 5, **o)


def slab_row(sl):
    save = val(ES, amt=150000, slab=sl)
    return [f'{sl}%', inr(save), inr(save * 10), inr(150000 * 10 - save * 10)]


def regime_row(inc):
    n, o0, o1 = E.tax_new(inc, True), E.tax_old(inc, 0, True), E.tax_old(inc, 150000, True)
    return [lakh(inc), inr(n), inr(o0), inr(o1)]


PAGES[ES] = dict(
    title='ELSS Calculator: Tax Saved and Returns | Indiabulls',
    desc='Free ELSS calculator: see the tax an ELSS investment saves under the old regime and what it could grow to, from your yearly amount, slab, return and years.',
    h1='ELSS Calculator', tail='Tax Saved and Possible Growth',
    lead='Use this ELSS calculator to see how much tax an ELSS investment could save you in a year, and what the money could grow to. Enter what you invest each year, your old-regime tax slab, a return you want to test and the years.',
    family=['elss-calculator', 'sip-calculator', 'ppf-calculator', 'nps-calculator', 'income-tax-calculator'],
    more=['lumpsum-calculator', 'step-up-sip-calculator', 'goal-planning-calculator', 'mutual-fund-returns-calculator', 'fd-calculator', 'epf-calculator'],
    cta='Start investing',
    note='Estimates only. The tax deduction is available in the old tax regime, not the new one, and the rules can change. The return is your assumption, not a promise, and ELSS funds invest mostly in equity, so the value can fall. Surcharge, other deductions and tax on gains are not included. Consult a tax professional.',
    sections=[
        dict(id='what-is', nav='What is an ELSS calculator', h2='What Is an ELSS Calculator?', blocks=[
            ('p', 'An equity linked savings scheme (ELSS) is a mutual fund that invests mostly in shares and carries a three-year lock-in. Under the old tax regime, money you put into it in a year can be deducted from your taxable income, up to ₹1.5 lakh. An ELSS calculator does two sums at once: the tax that deduction saves you, and what the invested money could grow to at a return you choose.'),
            ('p', 'Take ₹1.5 lakh invested every year at the 30% slab, with a return of 12% a year for 10 years. The tax saved is <b>' + _e_save + '</b> a year, or <b>' + _e_saven + '</b> over the 10 years, on <b>' + _e_put + '</b> invested. At that return the fund could be worth about <b>' + _e_val + '</b>.'),
            ('note', 'The tax saving is arithmetic: a deduction times your slab rate. The growth is an assumption. ELSS funds are market-linked, so the real value can be lower or higher than the figure shown.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the ELSS Calculator', blocks=[
            ('steps', [('Enter what you invest in a year', 'The amount you plan to put into ELSS funds each financial year, from ₹500 to ₹5 lakh.'),
                       ('Pick your tax slab', 'Choose 5%, 20% or 30%, the old-regime slab your top rupee of income falls in. The new regime has no such deduction.'),
                       ('Set a return and the years', 'Enter a yearly return to test and how many years you will keep investing. The minimum is 3, the length of the lock-in.'),
                       ('Read the result', 'See the tax saved in a year, the tax saved over all the years, the total you invested and the value after the last year.')])]),
        dict(id='formula', nav='Formula', h2='ELSS Tax Saving and Growth: How It Is Worked Out', blocks=[
            ('p', 'The deduction is the amount you invest, capped at ₹1.5 lakh a year. The tax it saves is that deduction at your slab rate, plus the 4% health and education cess that is charged on tax:'),
            ('formula', 'Tax saved = min( Amount invested, ₹1,50,000 ) × Slab ÷ 100 × 1.04'),
            ('p', 'For the growth, the calculator assumes the whole year’s amount goes in at the start of each year and grows at your yearly return:'),
            ('formula', 'Value = A × [ (1 + r)<sup>n</sup> − 1 ] ÷ r × (1 + r)'),
            ('ul', ['<b>A</b> is the amount invested each year.', '<b>r</b> is the yearly return as a decimal, 12% being 0.12.', '<b>n</b> is the number of years.']),
            ('p', 'Worked out for ₹1.5 lakh a year: the tax saved is ₹1,50,000 × 30% × 1.04 = <b>' + _e_save + '</b>. The growth factor for 10 years at 12% is ' + f'{_fac(.12, 10):.4f}' + ', so the value is ₹1,50,000 × ' + f'{_fac(.12, 10):.4f}' + ' = <b>' + _e_val + '</b>, of which ' + _e_put + ' is what you paid in.'),
            ('note', 'Invest more than ₹1.5 lakh and the extra grows but saves no more tax. At ' + inr(300000) + ' a year the tax saved is still ' + _e_save + ' a year, while the value after 10 years rises to ' + _over['tool'][5][1] + '.')]),
        dict(id='tax-table', nav='Tax saved table', h2='How Much Tax Does ELSS Save at Each Slab?', blocks=[
            ('p', 'The tax saved in one year for some common yearly amounts, at each old-regime slab. It includes the 4% cess.'),
            ('matrix', matrix(ES, [(inr(a), {'amt': a}) for a in (25000, 50000, 100000, 150000, 200000, 300000)], [(f'{s}% slab', {'slab': s}) for s in ('5', '20', '30')], money, 'Invested in a year', 'Tax saved in a year by an ELSS investment at each old regime slab')),
            ('p', 'The last two rows give the same saving: the deduction stops at ₹1.5 lakh. And the ₹1.5 lakh is shared with every other eligible investment and payment you claim in the same year, such as provident fund contributions and life insurance premiums, so ELSS may use only part of it.'),
            ('h3', 'What the saving adds up to over 10 years'),
            ('table', 'Tax saved, and what is left to pay out of pocket, on 1.5 lakh rupees a year for 10 years', ['Slab', 'Tax saved a year', 'Saved over 10 years', 'Paid in, less tax saved'],
             [slab_row(s) for s in ('5', '20', '30')], False),
            ('note', 'The last column is the amount you put in over 10 years (' + inr(1500000) + ') less the tax saved. It is not a return on the investment; the tax saved is a reduction in your tax bill, and it is only there if you stay in the old regime and have enough taxable income to use the deduction.')]),
        dict(id='value-table', nav='Value table', h2='What the Money Could Grow To', blocks=[
            ('p', 'The value of ₹1.5 lakh invested at the start of each year, after different numbers of years, at different yearly returns:'),
            ('matrix', matrix(ES, [(f'{y} years', {'yrs': y}) for y in (3, 5, 10, 15, 20)], [(f'{r}% a year', {'rate': r}) for r in (8, 10, 12, 15)], lambda s, o: elss_value(s, dict(o, amt=150000)), 'Period', 'Value of 1.5 lakh rupees invested each year at different returns and periods')),
            ('note', 'These returns are assumptions to test, not predictions for any fund. ELSS funds invest mostly in shares and can fall, including in the first three years. Many people test a low rate as well as a high one.'),
            ('h3', 'The same plan at different yearly amounts'),
            ('table', 'Value after 10 years at 12 percent a year for different yearly amounts, with the tax saved', ['Invested in a year', 'Value after 10 years', 'Tax saved in a year'],
             [[inr(a), tool(ES, 5, amt=a, slab='30', rate=12, yrs=10), tool(ES, 2, amt=a, slab='30', rate=12, yrs=10)] for a in (50000, 100000, 150000, 300000)], False),
            ('note', 'The tax saved is shown at the 30% slab. The value does not depend on your slab.')]),
        dict(id='yearly-or-monthly', nav='Yearly or monthly', h2='A Yearly Amount or a Monthly SIP?', blocks=[
            ('p', 'This calculator puts the whole year’s amount in at the start of each year. Most people instead invest a little every month through a SIP, which is slower to go in. The same ₹1.5 lakh a year, as a SIP of ₹12,500 a month, for 10 years at 12%:'),
            ('table', 'The same yearly amount invested at the start of each year and as a monthly SIP', ['How it goes in', 'Value after 10 years'],
             [['₹1,50,000 at the start of each year', inr(_lump_y)], ['₹12,500 a month as a SIP', inr(_sip_m)]], False),
            ('p', 'The SIP ends lower because each month’s money is invested later in the year. Both fit within the same ₹1.5 lakh deduction. Try your own SIP in the ' + lk('sip-calculator') + '. Each SIP instalment has its own three-year lock-in, counted from its own date.')]),
        dict(id='regime', nav='Old vs new regime', h2='ELSS and the Old and New Tax Regimes', blocks=[
            ('p', 'The ELSS deduction exists only in the old tax regime. If you choose the new regime, which has lower slabs and a higher rebate, an ELSS investment can still be a sensible investment, but it saves no tax. So the useful question is not what ELSS saves in isolation, but which regime leaves you with less tax after all your deductions.'),
            ('p', 'For salaried income, the tax at four income levels: under the new regime, under the old regime with no deductions other than the standard deduction, and under the old regime with a ₹1.5 lakh deduction.'),
            ('table', 'Income tax at four salaried incomes under the new regime and under the old regime with and without a 1.5 lakh rupee deduction', ['Income', 'New regime', 'Old, no deduction', 'Old, ₹1.5 lakh deduction'],
             [regime_row(i) for i in (1000000, 1500000, 2000000, 3000000)], False),
            ('p', 'Where the old regime with ₹1.5 lakh of deductions still costs more than the new regime, ELSS alone does not close the gap; a larger set of deductions, such as rent allowance and home loan interest, might. The ' + lk('income-tax-calculator') + ' compares the two regimes on your own figures.'),
            ('note', 'These figures use the slabs and standard deductions in the calculator for FY 2026-27 and include cess. Check the current rules and consult a tax professional before you choose a regime.')]),
        dict(id='compare', nav='ELSS and other options', h2='ELSS Compared With Other Tax-Saving Options', blocks=[
            ('table', 'ELSS compared with PPF, NPS and a tax-saving fixed deposit', ['', 'ELSS', 'PPF', 'NPS', 'Tax-saving FD'], [
                ['Lock-in', '3 years from each investment', '15 years, with part withdrawal after a few', 'Until retirement age, with limited exits', '5 years'],
                ['Return', 'Market-linked, not fixed', 'Set by the Government', 'Market-linked, not fixed', 'Fixed by the bank'],
                ['Where it goes', 'Mostly shares', 'A government scheme', 'A mix of equity and debt', 'A bank deposit'],
                ['Risk of loss', 'Yes', 'No market risk', 'Yes', 'Low, a bank deposit'],
                ['Calculator', lk('sip-calculator'), lk('ppf-calculator'), lk('nps-calculator'), lk('fd-calculator')]], True),
            ('p', 'The tax saved depends on the amount you claim and your slab, not on which product you pick. What differs is how long the money is locked and how the return behaves. Most of these also count toward the same ₹1.5 lakh yearly limit, and NPS may allow further deductions under its own rules. Check the current rules before you decide.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes When Planning Around ELSS', blocks=[
            ('features', [('info', 'Investing for the tax alone', 'A deduction is a reason to look at ELSS, not a reason to ignore what the fund invests in. It is a share-based fund that can fall.'),
                          ('lock', 'Forgetting the lock-in', 'Each investment is locked for three years. Money you may need before then does not belong here.'),
                          ('calendar_month', 'Leaving it to March', 'A lumpsum put in at the end of the year has less time than a monthly SIP spread across it. The same total can end in a different place.'),
                          ('shield', 'Counting the same ₹1.5 lakh twice', 'The limit is shared with PF, life insurance and other eligible items. Add them up before you invest more.'),
                          ('newspaper', 'Assuming it works in the new regime', 'The deduction is for the old regime only. Choose your regime first, then decide how much to invest.'),
                          ('show_chart', 'Treating the return as a promise', 'The growth figure multiplies the rate you enter. Real returns change every year.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the ELSS Calculator Leaves Out', blocks=[
            ('ul', ['<b>The new regime.</b> The tax saved is for the old regime only; the new regime has no such deduction.',
                    '<b>Surcharge.</b> It adds the 4% cess but not the surcharge that applies to very high incomes.',
                    '<b>The rebate.</b> If your taxable income after all deductions is already within the rebate limit, your tax may be nil, and the saving can be smaller than shown.',
                    '<b>Other deductions.</b> The ₹1.5 lakh limit is shared with other eligible investments and payments. The calculator does not know what you have already claimed.',
                    '<b>Tax on gains.</b> Gains on ELSS are taxed when you sell, under the rules for equity funds. Check the current rules.',
                    '<b>Fund costs and the timing of investments.</b> Enter a return you expect after the fund’s expenses. The calculator assumes one investment at the start of each year.',
                    '<b>Your advice.</b> Nothing here is tax or investment advice. Consult a tax professional.'])]),
    ],
    faqs=[
        ('How much tax can I save with ELSS?', 'The saving is the amount you claim, up to ₹1.5 lakh a year, times your slab rate, plus 4% cess. For ₹1.5 lakh it is ' + _s30 + ' at the 30% slab, ' + _s20 + ' at 20% and ' + _s5 + ' at 5%. It applies only in the old tax regime.'),
        ('Is ELSS tax saving available in the new tax regime?', 'No. The deduction for ELSS investments is available only in the old tax regime. If you choose the new regime you can still invest in ELSS, but the investment does not reduce your tax. Compare the regimes on the ' + lk('income-tax-calculator') + '.'),
        ('What is the lock-in period of an ELSS fund?', 'Three years, counted from the date of each investment. With a monthly SIP, every instalment has its own three-year lock-in, so the units bought first become free first. Within the lock-in you cannot redeem those units.'),
        ('What is the maximum I can invest in ELSS for tax saving?', 'You can invest any amount, but the deduction stops at ₹1.5 lakh a year, and that limit is shared with other eligible investments such as provident fund contributions and life insurance premiums. Check the current rules for the full list.'),
        ('How do I calculate the tax saved on ₹50,000 invested in ELSS?', 'Multiply the amount by your slab rate and by 1.04 for cess. At the 20% slab, ₹50,000 × 20% × 1.04 = ' + _s50k + '. Enter ₹50,000 and a 20% slab in the calculator to see it, along with the value it could grow to.'),
        ('Which section gives the ELSS tax deduction?', 'Older articles quote a section number for it. The Income-tax Act, 2025 renumbered the sections from 1 April 2026, so check the current section on the Income Tax Department’s website or with a tax professional rather than relying on an older number.'),
        ('Are ELSS returns guaranteed?', 'No. ELSS funds invest mostly in shares, so their value moves with the market and can fall below what you put in. The calculator shows what would happen if the fund earned the yearly return you type, every year, which is an assumption and not a promise.'),
        ('What return should I enter in an ELSS calculator?', 'There is no right number. Past returns do not guarantee future ones, and a fund’s return changes every year. Many people try a low rate, a middle rate and a high rate, so that a plan still holds up if returns come in lower.'),
        ('Is ELSS better as a SIP or a lumpsum?', 'Neither always wins. A lumpsum at the start of the year has more time to grow, as ' + inr(_lump_y) + ' against ' + inr(_sip_m) + ' for the same ₹1.5 lakh a year over 10 years at 12%. A SIP spreads the entry across months. It depends on when your money is available.'),
        ('How is the gain on an ELSS fund taxed?', 'The gain is taxed when you redeem, under the capital gains rules for equity funds, and the rate and any exemption can change. This calculator does not include that tax, so check the current rules or ask a tax professional before you rely on the value shown.'),
        ('Can I take money out of ELSS before three years?', 'Generally not. The units are locked for three years from the date of purchase, and the fund house will not redeem them earlier. Keep money you may need sooner in something else, and check the scheme’s terms for any exceptions.'),
        ('What happens to my ELSS investment after the lock-in?', 'The units stay invested until you redeem them, and you can keep them for as long as you like. After the lock-in ends, they behave like units of any equity fund. Redeeming them may have tax on the gain. The calculator shows the value at the end of the years you enter.'),
        ('Does the ELSS calculator include surcharge?', 'It includes the 4% cess but not the surcharge that applies to higher incomes, and it does not apply the rebate on lower ones. The tax saved is the deduction times your slab rate and cess. For your full tax, use the ' + lk('income-tax-calculator') + '.'),
    ])

# ================================================================ In-hand salary
PT = 2400


def calc(ctc, basic='50', reg='new', pf='full'):
    """The salary sums of the calculator, in rupees a year, checked against the engine below so a table and the tool cannot disagree."""
    bs = ctc * int(basic) / 100
    epf = .12 * (bs if pf == 'full' else min(bs, 180000))
    gross = ctc - epf
    tax = E.tax_new(gross, True) if reg == 'new' else E.tax_old(gross, min(epf, 150000) + PT, True, 'u60')
    return dict(ctc=ctc, epf=epf, gross=gross, tax=tax, net=gross - epf - PT - tax, bs=bs)


for _c, _b, _r, _p in ((500000, '50', 'new', 'full'), (1800000, '40', 'old', 'cap'), (3000000, '50', 'new', 'cap'), (5000000, '40', 'old', 'full')):
    assert abs(calc(_c, _b, _r, _p)['net'] / 12 - val(SL, ctc=_c, basic=_b, reg=_r, pf=_p)) < 1e-6


def mo(ctc, **o): return calc(ctc, **o)['net'] / 12


_w = calc(1800000)
_wr = run(SL, ctc=1800000, basic='50', reg='new', pf='full')


def nil_ctc(**o):
    """The highest CTC (to the nearest ₹1,000 down) at which the income tax under the calculator is nil."""
    lo, hi = 120000.0, 50000000.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if calc(mid, **o)['tax'] == 0: lo = mid
        else: hi = mid
    return math.floor(lo / 1000) * 1000


_nil = nil_ctc()
assert calc(_nil)['tax'] == 0 and calc(_nil + 10000)['tax'] > 0
_nil_old = nil_ctc(reg='old')


def sal_cell(c, **o): return inr(mo(c, **o))


def regime_better(c):
    n, o = mo(c, reg='new'), mo(c, reg='old')
    return 'New regime' if n > o else ('Old regime' if o > n else 'Same')


_ctcs = (500000, 600000, 800000, 1000000, 1200000, 1500000, 2000000, 2500000, 3000000, 4000000, 5000000)
_pf_rows = [[lakh(c), sal_cell(c, pf='full'), sal_cell(c, pf='cap'), inr(mo(c, pf='cap') - mo(c, pf='full'))] for c in (600000, 1000000, 1500000, 2500000, 4000000)]
_pfm_rows = [[lakh(c), inr(calc(c, pf='full')['epf'] / 12), inr(calc(c, pf='cap')['epf'] / 12)] for c in (600000, 1000000, 1500000, 2500000, 4000000)]
_bs_rows = [[lakh(c), sal_cell(c, basic='40'), sal_cell(c, basic='50'), inr(mo(c, basic='40') - mo(c, basic='50'))] for c in (800000, 1200000, 1800000, 2500000)]
_nvo_rows = [[lakh(c), sal_cell(c, reg='new'), sal_cell(c, reg='old'), regime_better(c)] for c in (800000, 1200000, 1500000, 2000000, 3000000, 5000000)]
_work = [['Annual CTC', inr(_w['ctc']), inr(_w['ctc'] / 12)], ['Less the employer’s PF', inr(_w['epf']), inr(_w['epf'] / 12)], ['Gross salary', inr(_w['gross']), inr(_w['gross'] / 12)],
         ['Less your PF', inr(_w['epf']), inr(_w['epf'] / 12)], ['Less professional tax', inr(PT), inr(PT / 12)], ['Less income tax', inr(_w['tax']), inr(_w['tax'] / 12)],
         ['<b>In hand</b>', '<b>' + inr(_w['net']) + '</b>', '<b>' + inr(_w['net'] / 12) + '</b>']]
assert inr(_w['net']) == _wr['tool'][5][1] and inr(_w['tax']) == _wr['tool'][4][1]


def inhand_faq(c): return inr(mo(c)), inr(mo(c, reg='old'))


PAGES[SL] = dict(
    title='In-Hand Salary Calculator: CTC to Take-Home | Indiabulls',
    desc='Free in-hand salary calculator: turn your yearly CTC into monthly take-home pay after PF, professional tax and income tax, under the new or old tax regime.',
    h1='In-Hand Salary Calculator', tail='From CTC to Take-Home Pay',
    lead='Use this in-hand salary calculator to turn your yearly CTC into the monthly salary that reaches your bank account. Enter your CTC and how your pay is split, choose a tax regime, and see every deduction.',
    family=['in-hand-salary-calculator', 'income-tax-calculator', 'hra-calculator', 'epf-calculator', 'gratuity-calculator'],
    more=['elss-calculator', 'tds-calculator', 'nps-calculator', 'sip-calculator', 'emi-calculator', 'ppf-calculator'],
    cta='Start investing',
    note='Estimates only. Your payslip decides your actual take-home. The calculator assumes a ₹2,400 yearly professional tax (it varies by state), no HRA or other deductions, no bonus or variable pay and no other income. Check the current rules and consult a tax professional.',
    sections=[
        dict(id='what-is', nav='What is an in-hand salary calculator', h2='What Is an In-Hand Salary Calculator?', blocks=[
            ('p', 'Your cost to company (CTC) is what an employer spends on you in a year. Your in-hand salary, also called take-home pay, is what reaches your bank account each month, after the provident fund, professional tax and income tax are taken out. The two are never the same. An in-hand salary calculator closes the gap: it starts from the yearly CTC and shows each deduction.'),
            ('p', 'On a CTC of ₹18 lakh, with 50% of it as basic salary, the new tax regime and PF on the full basic, the take-home pay is about <b>' + inr(_w['net'] / 12) + '</b> a month, or <b>' + inr(_w['net']) + '</b> a year. The other ' + inr(_w['ctc'] - _w['net']) + ' goes to PF (' + inr(2 * _w['epf']) + ' counting both your share and the employer’s), professional tax and ' + inr(_w['tax']) + ' of income tax.'),
            ('note', 'The result depends on how your company splits the CTC and what it deducts. The calculator shows a clear estimate on stated assumptions; your offer letter and payslip show the real figures.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the In-Hand Salary Calculator', blocks=[
            ('steps', [('Enter your annual CTC', 'The total package in your offer letter, from ₹1.2 lakh to ₹5 crore a year.'),
                       ('Choose the basic salary share', 'Pick 40% or 50% of the CTC. Basic salary is the base on which PF is worked out, so the share matters.'),
                       ('Pick the tax regime', 'Choose the new or the old regime. The calculator applies each regime’s slabs and standard deduction.'),
                       ('Choose how PF is counted', 'Pick “On full basic” for 12% of the whole basic salary, or “On the ₹15,000 ceiling” for 12% of ₹15,000 a month.'),
                       ('Read the take-home', 'See the monthly in-hand salary, the gross salary, your PF, the professional tax and the income tax for the year.')])]),
        dict(id='working', nav='How it is worked out', h2='From CTC to In-Hand: the Working in Words', blocks=[
            ('p', 'The calculator follows the usual order of a payslip. It assumes the employer’s PF contribution is part of the CTC and equals yours, so the gross salary is the CTC less that contribution:'),
            ('formula', 'Gross salary = CTC − Employer PF &nbsp;&nbsp;&nbsp; PF = 12% × Basic salary'),
            ('formula', 'In hand = Gross salary − Your PF − Professional tax − Income tax'),
            ('p', 'Basic salary is the chosen share of the CTC. Under the new regime, income tax is on the gross salary less the ₹75,000 standard deduction. Under the old regime it is on the gross salary less your PF (up to ₹1.5 lakh), the professional tax and the ₹50,000 standard deduction. The calculator uses the same slab tables, rebate and cess as the ' + lk('income-tax-calculator') + '.'),
            ('p', 'Here is the whole working for a CTC of ₹18 lakh, 50% basic, the new regime and PF on the full basic:'),
            ('table', 'From a CTC of 18 lakh rupees to the in-hand salary, a year and a month', ['Step', 'A year', 'A month'], _work, False),
            ('note', 'Professional tax is assumed at ₹2,400 a year. In practice it is set by each state, and a few states charge none, so your figure can differ a little.')]),
        dict(id='ctc-table', nav='Salary table', h2='In-Hand Salary for CTCs From ₹5 Lakh to ₹50 Lakh', blocks=[
            ('p', 'The monthly take-home pay for common CTCs under both tax regimes, with 50% of the CTC as basic salary and PF on the full basic:'),
            ('matrix', matrix(SL, [(lakh(c), {'ctc': c}) for c in _ctcs], [('New regime', {'reg': 'new'}), ('Old regime', {'reg': 'old'})], money, 'CTC', 'Monthly in-hand salary for different CTCs under the new and old tax regimes')),
            ('p', 'Under the new regime, income tax is nil for a CTC up to about <b>' + lakh(_nil) + '</b> with these settings, because the rebate makes the tax nil up to a taxable income of ₹12 lakh and the ₹75,000 standard deduction takes the gross salary to about ₹12.75 lakh. Above it, the tax starts, with marginal relief just over the limit. The old regime is nil to about ' + lakh(_nil_old) + ' on the same assumptions.'),
            ('note', 'The old-regime column assumes no deductions other than PF, professional tax and the standard deduction. With house rent allowance, home loan interest or other deductions, the old regime’s take-home can be higher.')]),
        dict(id='new-vs-old', nav='New vs old regime', h2='New Regime vs Old Regime: Which Leaves More In Hand?', blocks=[
            ('p', 'On the assumptions in this calculator, here is the monthly take-home under each regime, and which is higher:'),
            ('table', 'Monthly in-hand salary under the new and the old regime at six CTCs, with the higher one', ['CTC', 'New regime', 'Old regime', 'Higher in hand'], _nvo_rows, False),
            ('p', 'The new regime has lower slabs and a higher rebate and standard deduction; the old regime has higher slabs but lets you deduct more. This calculator gives the old regime only a PF, professional tax and standard deduction, so it understates what the old regime offers if you also claim rent allowance, a home loan or an ' + lk('elss-calculator') + ' investment. Try the ' + lk('hra-calculator') + ' to see one of those, then compare on the ' + lk('income-tax-calculator') + '.'),
            ('note', 'The new regime is the default for most salaried people unless you choose the old one. The rules and the slabs can change, so check the current rules.')]),
        dict(id='pf', nav='PF on the ceiling', h2='PF on the Full Basic or on the ₹15,000 Ceiling', blocks=[
            ('p', 'Your PF contribution is 12% of your basic salary. Many employers, though, count it on a wage ceiling of ₹15,000 a month instead of the whole basic salary, which caps the contribution at 12% of ₹15,000, or ₹1,800 a month. Which one applies depends on your company’s policy and, in some cases, on your choice. Your offer letter or HR can tell you. The calculator lets you try both, with 50% of the CTC as basic salary and the new regime:'),
            ('table', 'Monthly PF contribution on the full basic and on the 15,000 rupee ceiling', ['CTC', 'PF on full basic', 'PF on the ceiling'], _pfm_rows, False),
            ('table', 'Monthly in-hand salary with PF on the full basic and on the 15,000 rupee ceiling', ['CTC', 'On full basic', 'On the ceiling', 'Extra in hand'], _pf_rows, False),
            ('p', 'A lower PF means more in hand today, and less saved in your provident fund. The calculator also assumes the employer’s contribution is on the same base and inside the CTC. Use the ' + lk('epf-calculator') + ' to see what your PF could grow to.')]),
        dict(id='basic', nav='Basic salary share', h2='Why the Basic Salary Share Changes Your Take-Home', blocks=[
            ('p', 'Basic salary is the base for PF, gratuity and some allowances. A higher share of the CTC as basic means a higher PF, and so a lower in-hand salary, with the difference going into your own provident fund. With the new regime and PF on the full basic:'),
            ('table', 'Monthly in-hand salary with 40 percent and 50 percent of the CTC as basic salary', ['CTC', '40% basic', '50% basic', 'Extra at 40%'], _bs_rows, False),
            ('p', 'The difference is money moved into PF, not money lost. It is yours when you withdraw, within the provident fund’s rules, and it earns interest meanwhile. The ' + lk('gratuity-calculator') + ' shows another benefit that is worked out from basic salary.')]),
        dict(id='ctc-parts', nav='CTC, gross and net', h2='CTC, Gross Salary and In-Hand Salary: What Is What', blocks=[
            ('table', 'The parts of a salary package and what happens to each', ['Term', 'What it is', 'In your take-home?'], [
                ['CTC', 'The total yearly cost of employing you, including benefits that you may not see monthly', 'Only in part'],
                ['Gross salary', 'The pay before deductions, here the CTC less the employer’s PF', 'Before deductions'],
                ['Basic salary', 'The fixed core of the pay, and the base for PF', 'Yes, taxable'],
                ['Employer’s PF', 'Your employer’s contribution to your provident fund, counted inside the CTC', 'No, it is saved for you'],
                ['Your PF', 'Your own contribution, taken from your pay', 'No, it is saved for you'],
                ['Gratuity, bonus and variable pay', 'Benefits that depend on years of service or on performance; not split out here', 'Not worked out here'],
                ['Income tax and professional tax', 'Deducted every month by the employer', 'No']], True),
            ('p', 'The structure of a package differs between companies. If some of your CTC is paid as a variable amount, a joining bonus or a benefit that is not cash, your monthly take-home will be lower than a calculator that treats the whole CTC as salary.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes When Estimating Take-Home Pay', blocks=[
            ('features', [('info', 'Dividing the CTC by 12', 'That gives the CTC a month, not the pay you receive. The PF contributions and the tax come out before it reaches you.'),
                          ('account_balance_wallet', 'Forgetting the employer’s PF', 'It is usually inside the CTC. Pay that you never see in hand is still part of the package.'),
                          ('tune', 'Using the wrong regime', 'The two regimes can leave very different amounts in hand. Check which one your employer is deducting under.'),
                          ('schedule', 'Counting the variable pay as monthly', 'A bonus or incentive paid once a year or on performance is not in the monthly pay.'),
                          ('home', 'Ignoring rent allowance and other deductions', 'In the old regime, these can lower your tax. The calculator assumes none, so enter your own on the ' + lk('income-tax-calculator') + '.'),
                          ('newspaper', 'Treating the result as the payslip', 'The calculator is an estimate. Your payslip is the final word.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the In-Hand Salary Calculator Leaves Out', blocks=[
            ('ul', ['<b>HRA and other deductions.</b> No house rent allowance, home loan interest, insurance or other deduction is taken. Under the old regime these can raise your take-home.',
                    '<b>Bonus, variable pay and joining payments.</b> The whole CTC is treated as fixed salary.',
                    '<b>Gratuity and other benefits.</b> Gratuity and any benefit that is not paid in cash are not split out.',
                    '<b>Other income.</b> Interest, rent, capital gains and a second income are not added.',
                    '<b>The state’s professional tax.</b> It is set at ₹2,400 a year here. States differ.',
                    '<b>Other levies.</b> Surcharge and cess are included through the same tax tables as the ' + lk('income-tax-calculator') + '; nothing else is.',
                    '<b>Your advice.</b> Nothing here is tax advice. Check the current rules and consult a tax professional.'])]),
    ],
    faqs=[
        ('How do I calculate in-hand salary from CTC?', 'Take the CTC, subtract the employer’s PF to get the gross salary, then subtract your own PF, the professional tax and the income tax. Divide the remainder by 12. The calculator does these steps for you under the new or the old regime, and shows each one.'),
        ('What is the difference between CTC, gross salary and in-hand salary?', 'CTC is the total yearly cost to the company, including the employer’s PF. Gross salary is the pay before deductions. In-hand salary is what reaches your bank account after PF, professional tax and income tax. Each is lower than the one before it.'),
        ('What is the in-hand salary on a ₹6 lakh or ₹8 lakh CTC?', 'With 50% basic, the new regime and PF on the full basic, ₹6 lakh gives about ' + inhand_faq(600000)[0] + ' a month and ₹8 lakh about ' + inhand_faq(800000)[0] + '. Income tax is nil at these levels, so the gap from the CTC is the PF contributions and professional tax.'),
        ('What is the in-hand salary on a ₹10 lakh CTC?', 'With 50% basic, PF on the full basic and the new regime, about ' + inhand_faq(1000000)[0] + ' a month. Under the old regime with no deductions beyond PF and the standard deduction it is about ' + inhand_faq(1000000)[1] + '. Your payslip can differ with your structure and state.'),
        ('What is the in-hand salary on a ₹12 lakh CTC?', 'About ' + inhand_faq(1200000)[0] + ' a month under the new regime, and ' + inhand_faq(1200000)[1] + ' under the old regime with no deductions beyond PF and the standard deduction, with 50% basic and PF on the full basic. Under the new regime the income tax is nil at this level.'),
        ('What is the in-hand salary on a ₹15 lakh CTC?', 'With 50% basic and PF on the full basic, about ' + inhand_faq(1500000)[0] + ' a month under the new regime and ' + inhand_faq(1500000)[1] + ' under the old regime with no other deductions. Annual income tax under the new regime is ' + inr(calc(1500000)['tax']) + '.'),
        ('What is the in-hand salary on a ₹20 lakh CTC?', 'About ' + inhand_faq(2000000)[0] + ' a month under the new regime and ' + inhand_faq(2000000)[1] + ' under the old regime with no other deductions, with 50% basic and PF on the full basic. Income tax under the new regime is ' + inr(calc(2000000)['tax']) + ' a year.'),
        ('What is the in-hand salary on a ₹30 lakh CTC?', 'With 50% basic and PF on the full basic, about ' + inhand_faq(3000000)[0] + ' a month under the new regime and ' + inhand_faq(3000000)[1] + ' under the old regime with no other deductions. The annual income tax under the new regime is ' + inr(calc(3000000)['tax']) + '.'),
        ('Why is my in-hand salary less than my CTC?', 'Because part of the CTC never reaches you as cash. The employer’s PF, your own PF, professional tax and income tax come out first, and benefits such as gratuity or insurance sit in the CTC as well. The calculator shows each piece.'),
        ('Does the PF ceiling change my take-home salary?', 'Yes. With PF on the ₹15,000 monthly ceiling instead of the full basic, less goes into PF and more reaches you. At a ₹15 lakh CTC the difference is about ' + inr(mo(1500000, pf='cap') - mo(1500000, pf='full')) + ' a month. Check which one your employer uses.'),
        ('Which regime gives a higher in-hand salary?', 'On this calculator’s assumptions, the new regime gives more in hand at most CTCs, as the table shows, because the old regime is given only PF, professional tax and the standard deduction. With rent allowance, a home loan or other deductions the old regime can come out higher. Compare on your own figures.'),
        ('How much professional tax is deducted from salary?', 'It is a state tax, so the amount depends on the state and on your pay. The calculator assumes ₹2,400 a year, which is ₹200 a month, so your figure can differ. A few states charge no professional tax. Check your payslip.'),
        ('Does a bonus or variable pay change my in-hand salary?', 'Yes, but the calculator does not split it out; it treats the whole CTC as fixed salary. If a part of your CTC is variable pay, the fixed monthly take-home is lower than shown, and the variable amount is taxed when it is paid.'),
    ])

# ================================================================ TDS
_t = run(TD, amt=100000, rate=10, pan='yes')
_t_tds, _t_net = rs(_t['head']), rs(100000 - _t['head'])
_t_np = run(TD, amt=100000, rate=10, pan='no')
_np_tds, _np_net = rs(_t_np['head']), rs(100000 - _t_np['head'])
assert _t_np['tool'][2][1] == inr2(20000) and _t['tool'][3][1] == inr2(90000)
assert _t_np['x']['eff'] == '20%' and run(TD, amt=100000, rate=25, pan='no')['x']['eff'] == '25%'


def gross_up(net, r): return math.ceil(net / (1 - r / 100))


for _n in (50000, 100000, 500000):
    for _r in (2, 5, 10):
        _g = gross_up(_n, _r)
        assert _g - val(TD, amt=_g, rate=_r) >= _n - 1e-6 and (_g - 1) - val(TD, amt=_g - 1, rate=_r) < _n


def refund_row(inc):
    d = val(TD, amt=inc, rate=10)
    tx = E.tax_new(inc, False)
    return [lakh(inc), inr(d), inr(tx), ('Refund ' + inr(d - tx)) if d > tx else ('To pay ' + inr(tx - d)) if tx > d else 'Nil']


_ref = [refund_row(i) for i in (600000, 1200000, 2000000, 3000000)]
_np_rows = [[f'{r}%', rs(val(TD, amt=100000, rate=r)), rs(val(TD, amt=100000, rate=r, pan='no')), rs(100000 - val(TD, amt=100000, rate=r, pan='no'))] for r in (1, 2, 5, 10, 20, 30)]
_gu_rows = [[inr(n)] + [inr(gross_up(n, r)) for r in (2, 5, 10)] for n in (50000, 100000, 500000)]
_t_gu = inr(gross_up(90000, 10))
_t5 = rs(val(TD, amt=50000, rate=5))
_t_big = run(TD, amt=1000000, rate=2)


def tds_cell(s, o): return rs(val(s, **o))
def net_cell(s, o): return rs(o['amt'] - val(s, **o))


PAGES[TD] = dict(
    title='TDS Calculator: Tax Deducted at Source | Indiabulls',
    desc='Free TDS calculator: enter a payment and the TDS rate to see the tax to deduct and the amount the person paid receives, with the effect of having no PAN.',
    h1='TDS Calculator', tail='Tax Deducted at Source',
    lead='Use this TDS calculator to work out the tax deducted at source on a payment and the amount that reaches the person paid. Enter the payment and the rate that applies, and say whether the PAN was given.',
    family=['tds-calculator', 'income-tax-calculator', 'gst-calculator', 'in-hand-salary-calculator'],
    more=['hra-calculator', 'gratuity-calculator', 'fd-calculator', 'elss-calculator', 'epf-calculator', 'simple-interest-calculator'],
    cta='Start investing',
    note='Estimates only. You enter the rate: the right rate and the payment level above which TDS applies depend on the type of payment and change with the rules. Check the current rules, the payer’s TDS certificate or a tax professional. Surcharge, cess, GST and interest for delay are not included.',
    sections=[
        dict(id='what-is', nav='What is a TDS calculator', h2='What Is a TDS Calculator?', blocks=[
            ('p', 'Tax deducted at source (TDS) is income tax that the person making a payment holds back before paying you, and deposits with the Government in your name. Salary, bank interest, professional fees, rent and commission are some of the payments it can apply to. A TDS calculator works out the amount held back, and the amount you actually receive, from the payment and the rate.'),
            ('p', 'On a payment of ₹1,00,000 with TDS at 10%, the tax deducted is <b>' + _t_tds + '</b> and the person paid receives <b>' + _t_net + '</b>. If that person has given no PAN, the calculator applies a rate of at least 20% instead, and the same payment would leave <b>' + _np_net + '</b>.'),
            ('note', 'The calculator multiplies a rate you enter. It does not know which rate belongs to your payment. That depends on what the payment is for, and the rules change, so check the current rules or the TDS certificate you receive.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the TDS Calculator', blocks=[
            ('steps', [('Enter the payment', 'The amount before any tax is held back, from ₹1,000 to ₹10 crore.'),
                       ('Enter the TDS rate', 'The percentage that applies to your type of payment, from 0.1% to 30%. Take it from the current rules or the payer’s certificate.'),
                       ('Say whether a PAN was given', 'Choose “PAN given” or “No PAN”. With no PAN, the calculator applies a rate of at least 20%.'),
                       ('Read the result', 'See the TDS to deduct, the rate applied and the amount the person paid receives after TDS.')])]),
        dict(id='formula', nav='Formula', h2='TDS Formula: How to Calculate TDS', blocks=[
            ('p', 'TDS is a percentage of the payment, and what the person receives is what is left:'),
            ('formula', 'TDS = Payment × Rate ÷ 100 &nbsp;&nbsp;&nbsp; Amount received = Payment − TDS'),
            ('p', 'If no PAN is given, the rate used is the entered rate or 20%, whichever is higher:'),
            ('formula', 'Rate used = higher of ( Rate entered, 20% ), if there is no PAN'),
            ('p', 'Worked out: ₹1,00,000 × 10 ÷ 100 = <b>' + _t_tds + '</b>, so the amount received is ₹1,00,000 − ' + _t_tds + ' = <b>' + _t_net + '</b>. With no PAN, the rate used is 20%, so the TDS is <b>' + _np_tds + '</b> and the amount received is <b>' + _np_net + '</b>.'),
            ('h3', 'Working backwards: what to bill to receive a set amount'),
            ('p', 'If you want a set amount after TDS, divide it by one minus the rate. To receive ₹90,000 after TDS at 10%, the payment has to be ₹90,000 ÷ 0.9 = <b>' + _t_gu + '</b>. The payment needed for some round amounts, rounded up to the next rupee:'),
            ('table', 'The payment needed to receive a set amount after TDS at 2, 5 and 10 percent', ['You want to receive', 'TDS at 2%', 'TDS at 5%', 'TDS at 10%'], _gu_rows, False),
            ('note', 'Always check the base the payer uses. Whether TDS is worked out on the amount before or after other taxes shown on the invoice depends on the rules and on how the bill is drawn. Check the current rules.')]),
        dict(id='tds-table', nav='TDS table', h2='TDS and Amount Received on Common Payments', blocks=[
            ('p', 'The TDS held back from some round payments at the rates people enter most often, with a PAN given:'),
            ('matrix', matrix(TD, [(inr(a), {'amt': a}) for a in (10000, 25000, 50000, 100000, 500000, 1000000)], [(f'{r}%', {'rate': r}) for r in (1, 2, 5, 10)], tds_cell, 'Payment', 'TDS on common payments at different rates')),
            ('p', 'And the amount the person receives after the TDS in the table above:'),
            ('matrix', matrix(TD, [(inr(a), {'amt': a}) for a in (10000, 25000, 50000, 100000, 500000, 1000000)], [(f'{r}%', {'rate': r}) for r in (1, 2, 5, 10)], net_cell, 'Payment', 'Amount received after TDS at different rates')),
            ('note', 'These are rates to try, not a list of the rates that apply. TDS applies to a payment only when the rules say so, often above a limit, so a small payment may have no TDS at all. Check the current rules.')]),
        dict(id='no-pan', nav='No PAN', h2='What Happens to TDS When There Is No PAN', blocks=[
            ('p', 'The rules set a higher rate when the person paid has not given a PAN (the Permanent Account Number). The calculator applies a rate of at least 20% in that case: the entered rate if it is higher, otherwise 20%. For a payment of ₹1,00,000:'),
            ('table', 'TDS and the amount received on one lakh rupees, with a PAN and with no PAN, at different entered rates', ['Rate entered', 'TDS, PAN given', 'TDS, no PAN', 'Received, no PAN'], [[_r[0], _r[1], _r[2], _r[3]] for _r in _np_rows], False),
            ('p', 'At 1%, giving the PAN means ' + rs(val(TD, amt=100000, rate=1)) + ' is held back instead of ' + rs(val(TD, amt=100000, rate=1, pan='no')) + '. The tax is not lost: it is credited against your tax in your name, whether the rate is low or high, and you recover any excess when you file your return. But the extra amount is out of your hands, sometimes for months.'),
            ('note', 'The 20% minimum is the long-standing rule for a missing PAN. Exact rules, and exceptions, are set by the tax rules and change. Check the current rules.')]),
        dict(id='who-deducts', nav='How TDS works', h2='How TDS Works: Who Deducts It and What You Get', blocks=[
            ('steps', [('The payer deducts', 'A person or company that pays you an amount that the rules cover holds back the TDS before paying you the rest.'),
                       ('The payer deposits it', 'The payer pays the TDS to the Government and reports it in a TDS return, against the PAN of the person paid.'),
                       ('You get a certificate', 'The payer gives you a TDS certificate. For salary it is usually called Form 16; for other payments, Form 16A. Form names can change with the rules.'),
                       ('It shows in your tax statements', 'The tax appears in your Form 26AS, which is your annual tax statement, and in the Annual Information Statement (AIS), a wider list of what is reported against your PAN.'),
                       ('You claim it when you file', 'You report the TDS in your income tax return and set it against the tax you owe. If it is more, you claim a refund.')]),
            ('p', 'TDS is not an extra tax. It is an advance payment of your own income tax, collected earlier than your return is due. If the tax on your total income is less than the TDS, the difference comes back to you; if it is more, you pay the balance.')]),
        dict(id='refund', nav='Refund of excess TDS', h2='TDS Is Not Your Final Tax: When You Get a Refund', blocks=[
            ('p', 'The rate on a payment is fixed by the rules, but your tax depends on your total income. Suppose a person with no other income is paid a single amount for professional work, and 10% is held back from all of it. The table below sets the TDS against the tax on the same amount as income, under the new regime with no deductions:'),
            ('table', 'TDS at 10 percent on the whole income, against the tax on that income under the new regime', ['Income', 'TDS held back', 'Tax on the income', 'Refund or balance'], _ref, False),
            ('p', 'At lower incomes the TDS can exceed the whole tax, and you would claim the excess back as a refund by filing your return. At higher incomes the TDS can fall short, and you pay the balance. Compare your own case on the ' + lk('income-tax-calculator') + '.'),
            ('h3', 'How to claim a refund of excess TDS'),
            ('ul', ['Check Form 26AS and the AIS to see all the TDS reported against your PAN.',
                    'File your income tax return and include all the income and the TDS credit. The refund is worked out after your tax is computed.',
                    'Make sure your bank account is validated for the refund, as the Income Tax Department requires.',
                    'If TDS was deducted at too high a rate, the tax rules can allow you to ask for a lower deduction in advance. Check the current rules or ask a tax professional.']),
            ('note', 'The table is an illustration for one case. Your own refund depends on all your income, deductions and the regime you choose.')]),
        dict(id='compare', nav='TDS and other taxes', h2='TDS, TCS, Advance Tax and GST: How They Differ', blocks=[
            ('table', 'TDS compared with TCS, advance tax and GST', ['', 'Who pays', 'How it works'], [
                ['TDS', 'The payer holds it back from you', 'Held back from a payment to you and credited to your tax'],
                ['TCS', 'The seller collects it from you', 'Added to what you pay on certain sales and credited to your tax'],
                ['Advance tax', 'You pay it yourself', 'Paid in instalments during the year, when your tax is high enough'],
                ['GST', 'The buyer pays it with the price', 'A tax on supply, not on income. See the ' + lk('gst-calculator')]], True),
            ('p', 'On a salary, your employer deducts TDS each month on the estimate of your yearly tax. The ' + lk('in-hand-salary-calculator') + ' shows how that comes out of your pay. For interest on deposits, see the ' + lk('fd-calculator') + '; banks may deduct TDS on it above a limit.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes With TDS', blocks=[
            ('features', [('edit', 'Entering the wrong rate', 'The rate depends on the type of payment and can change. Take it from the current rules or the certificate, not from memory or an old article.'),
                          ('person', 'Not giving a PAN', 'With no PAN, a higher rate of at least 20% applies, and more of your money is held back.'),
                          ('check_circle', 'Treating TDS as the final tax', 'It is an advance against your tax. Your actual tax can be more or less, so file your return.'),
                          ('lock', 'Not checking Form 26AS', 'A payer may deduct TDS but not report it correctly. Look at your Form 26AS and AIS before you file, and ask the payer to correct a mistake.'),
                          ('info', 'Forgetting there is a limit', 'TDS often starts only above a level of payments in a year, so a small payment may carry none. Check the current rules.'),
                          ('calendar_month', 'Ignoring the date', 'TDS rates and limits change, and the one in force when the payment is made applies.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the TDS Calculator Leaves Out', blocks=[
            ('ul', ['<b>The right rate.</b> You enter it. The calculator does not list the rate for each type of payment, because the rate and the level above which TDS applies depend on the payment and change with the rules.',
                    '<b>Whether TDS applies at all.</b> It does not check any threshold or exemption.',
                    '<b>Surcharge, cess and GST.</b> They are not added. Whether the base includes the GST on a bill depends on the rules and on how the invoice is drawn.',
                    '<b>Payments to non-residents.</b> Different rates and rules can apply.',
                    '<b>Lower or nil deduction.</b> A certificate for a lower rate, or a declaration that no TDS is due, is not applied.',
                    '<b>Late deduction and deposit.</b> Interest and fees for deducting or depositing late are not included.',
                    '<b>Your advice.</b> Nothing here is tax advice. Check the current rules and consult a tax professional.'])]),
    ],
    faqs=[
        ('What is TDS?', 'Tax deducted at source is income tax that the person paying you holds back from a payment and deposits with the Government in your name. You see it as a credit in your Form 26AS and claim it against your tax when you file your return.'),
        ('How do I calculate TDS on a payment?', 'Multiply the payment by the TDS rate and divide by 100. On ₹1,00,000 at 10%, the TDS is ' + _t_tds + ' and you receive ' + _t_net + '. Enter the payment, the rate and whether a PAN was given in the calculator to see both, with paise.'),
        ('What is the TDS rate on my payment?', 'It depends on the type of payment, such as salary, interest, professional fees, rent or commission, and the rules were recently renumbered and changed. This calculator does not list rates, so enter the one from the current rules or from the payer’s TDS certificate.'),
        ('How much TDS is deducted on ₹50,000 at 5%?', 'TDS at 5% on ₹50,000 is ' + _t5 + ', and the person paid receives ' + rs(50000 - val(TD, amt=50000, rate=5)) + '. Whether TDS applies to a payment of that size depends on the type of payment and on limits that change, so check the current rules.'),
        ('What happens to TDS if I have no PAN?', 'A higher rate applies. The calculator uses at least 20%, so on ₹1,00,000 at 10% the TDS is ' + _np_tds + ' instead of ' + _t_tds + '. The tax is still credited to you, but less reaches you at the time. Give your PAN to the payer to avoid the higher rate.'),
        ('Who is responsible for deducting TDS?', 'The person or company making the payment, if the rules require it. They must deposit the tax with the Government, file a TDS return and give you a certificate. If they fail to deduct or deposit, they can face interest and penalties, so you may want to remind a payer who has missed it.'),
        ('How can I claim a refund of excess TDS?', 'File your income tax return with all your income and the TDS credit as in your Form 26AS. If the TDS is more than your tax, the extra is refunded to your validated bank account. If the rate is too high in advance, a lower deduction can sometimes be requested. Check the current rules.'),
        ('What are Form 16, Form 16A and Form 26AS?', 'Form 16 is a certificate of TDS on salary, and Form 16A is one for other payments. Form 26AS is your annual tax statement, listing the TDS reported against your PAN. The AIS is a wider statement. Names and numbers can change with the rules, so check the current ones.'),
        ('Can TDS be more than the tax I owe?', 'Yes. TDS is worked out on the payment at a set rate, not on your total income. At a ₹6 lakh income with 10% held back, the TDS is ' + inr(val(TD, amt=600000, rate=10)) + ' against a tax of ' + inr(E.tax_new(600000, False)) + ' under the new regime, so the whole amount is refundable.'),
        ('How do I work out the amount to bill so that I receive a set sum after TDS?', 'Divide the amount you want by one minus the rate. To receive ₹90,000 after 10% TDS, the payment must be ' + _t_gu + '. The table above shows more amounts and rates. Confirm what base the payer uses for the TDS before you quote.'),
        ('Is TDS deducted before or after GST on an invoice?', 'It depends on the rules and how the invoice is drawn, including whether the GST is shown separately. This calculator takes the payment amount you enter and does not add or remove GST. Check the current rules or ask your accountant, and see the ' + lk('gst-calculator') + ' for the GST itself.'),
        ('Does the TDS calculator work for salary?', 'Not exactly. On salary the employer deducts TDS every month on the estimate of your tax for the year, which depends on your regime and deductions, rather than at a single rate. The ' + lk('in-hand-salary-calculator') + ' and the ' + lk('income-tax-calculator') + ' are the better tools.'),
        ('What if the payer deducted TDS but I cannot find it in my Form 26AS?', 'The payer may not have deposited it or reported it against your PAN. Ask for the TDS certificate and have the payer file a correction. Do not claim a credit you cannot see in your tax statement, and check with a tax professional if the amount is large.'),
    ])
