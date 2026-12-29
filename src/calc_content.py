#!/usr/bin/env python3
"""The words of the calculator pages: the title, description and lead of each page, its sections, its FAQs.

Written for these pages (17 Dec 2026). The four reference pages (Groww, Bajaj Broking, Kotak Neo, SBI Securities) and Sipculator were read for what a visitor
expects to find and which questions the ranking pages answer; the structure here takes what worked in each (Groww's plain card and formula, Bajaj's worked example and
comparison tables, Sipculator's "what if" cards and its note on why calculators disagree, Kotak's returns-by-period table, SBI's goal-first use) and the words,
the examples and every figure are our own. Every number in a table or an answer is worked out by src/calc_engine.py from the same inputs the calculator uses,
so a table and the calculator cannot disagree. No page says what any fund, bank or scheme will return: rates are assumptions the visitor chooses.
"""
import logos as LG
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E

SPECS = E.SPECS
inr = E.inr

# ---------------------------------------------------------------- every calculator on the site (the live hub's 25) in the hub's groups: slug, name, one line
GROUPS = [('invest', 'Investing and planning', 'Estimate growth, plan withdrawals and size a goal.'),
          ('save', 'Savings and pensions', 'Fixed-return schemes, provident funds and pensions.'),
          ('loans', 'Loans', 'The monthly instalment and the interest on a loan.'),
          ('trade', 'Trading', 'Know the charges and margin before you trade.'),
          ('tax', 'Tax and salary', 'Income tax, rent allowance and GST.')]
REG = [('sip-calculator', 'SIP Calculator', 'Estimate what a monthly SIP could grow to.', 'invest'),
       ('step-up-sip-calculator', 'Step-Up SIP Calculator', 'See what raising your SIP every year adds.', 'invest'),
       ('lumpsum-calculator', 'Lumpsum Calculator', 'Estimate the value of a one-time investment.', 'invest'),
       ('swp-calculator', 'SWP Calculator', 'Plan monthly withdrawals and see how long the money lasts.', 'invest'),
       ('cagr-calculator', 'CAGR Calculator', 'Find the yearly growth rate between two values.', 'invest'),
       ('goal-planning-calculator', 'Goal Planning Calculator', 'Find the SIP or lumpsum a goal needs, adjusted for inflation.', 'invest'),
       ('retirement-calculator', 'Retirement Calculator', 'Estimate the corpus you need and the SIP that builds it.', 'invest'),
       ('inflation-calculator', 'Inflation Calculator', 'See what rising prices do to the value of money.', 'invest'),
       ('fd-calculator', 'FD Calculator', 'Work out the maturity value of a fixed deposit.', 'save'),
       ('rd-calculator', 'RD Calculator', 'Work out the maturity value of a recurring deposit.', 'save'),
       ('ppf-calculator', 'PPF Calculator', 'Estimate the maturity value of a Public Provident Fund account.', 'save'),
       ('simple-interest-calculator', 'Simple Interest Calculator', 'Work out the interest and total amount at a simple rate.', 'save'),
       ('compound-interest-calculator', 'Compound Interest Calculator', 'See how interest on interest grows a sum over the years.', 'save'),
       ('epf-calculator', 'EPF Calculator', 'Estimate your provident fund corpus from salary and contributions.', 'save'),
       ('nps-calculator', 'NPS Calculator', 'Estimate your NPS corpus, lumpsum and monthly pension.', 'save'),
       ('sukanya-samriddhi-yojana-calculator', 'Sukanya Samriddhi Yojana Calculator', 'Estimate the maturity value of a Sukanya Samriddhi account.', 'save'),
       ('flat-vs-reducing-rate-calculator', 'Flat vs Reducing Rate Calculator', 'Convert a flat interest rate into the reducing balance rate you really pay.', 'loans'),
       ('emi-calculator', 'EMI Calculator', 'Find the EMI, total interest and year-wise schedule of a loan.', 'loans'),
       ('home-loan-emi-calculator', 'Home Loan EMI Calculator', 'Work out the EMI and interest on a home loan.', 'loans'),
       ('car-loan-emi-calculator', 'Car Loan EMI Calculator', 'Work out the EMI and interest on a car loan.', 'loans'),
       ('personal-loan-emi-calculator', 'Personal Loan EMI Calculator', 'Work out the EMI and interest on a personal loan.', 'loans'),
       ('brokerage-calculator', 'Brokerage Calculator', 'See every charge on a trade, from STT to GST, before you place it.', 'trade'),
       ('margin-calculator', 'F&amp;O Margin Calculator', 'Estimate the SPAN and exposure margin for futures and options.', 'trade'),
       ('greeks-calculator', 'Greeks Calculator', 'Compute delta, gamma, theta, vega and rho for an option.', 'trade'),
       ('stock-average-calculator', 'Stock Average Calculator', 'Find your average buy price across several purchases.', 'trade'),
       ('gratuity-calculator', 'Gratuity Calculator', 'Work out the gratuity you could receive from your salary and years of service.', 'tax'),
       ('income-tax-calculator', 'Income Tax Calculator', 'Compare your tax under the old and new regimes.', 'tax'),
       ('hra-calculator', 'HRA Calculator', 'Find how much of your house rent allowance is tax-exempt.', 'tax'),
       ('gst-calculator', 'GST Calculator', 'Add or remove GST from an amount and see the split.', 'tax'),
       ('mutual-fund-returns-calculator', 'Mutual Fund Returns Calculator', 'Find the annualised return on a SIP or lumpsum from what you put in and what it is worth.', 'invest'),
       ('xirr-calculator', 'XIRR Calculator', 'Find the annualised return when you invest on different dates.', 'invest'),
       ('roi-calculator', 'ROI Calculator', 'Work out the return on an investment and its yearly rate.', 'invest'),
       ('irr-calculator', 'IRR Calculator', 'Find the internal rate of return of a series of cash flows.', 'invest'),
       ('future-value-calculator', 'Future Value Calculator', 'See what a sum and a monthly addition grow to at a given rate.', 'invest'),
       ('fire-calculator', 'FIRE Calculator', 'Estimate how long until you can live off your savings.', 'invest'),
       ('nsc-calculator', 'NSC Calculator', 'Estimate the maturity value of a National Savings Certificate.', 'save'),
       ('scss-calculator', 'SCSS Calculator', 'Work out the quarterly interest on a Senior Citizens Savings Scheme deposit.', 'save'),
       ('post-office-mis-calculator', 'Post Office MIS Calculator', 'Work out the monthly income from a Post Office Monthly Income Scheme deposit.', 'save'),
       ('mtf-calculator', 'MTF Calculator', 'See the interest and the profit or loss on a trade funded with the Margin Trading Facility.', 'trade'),
       ('option-value-calculator', 'Option Value Calculator', 'Price a call or a put and see its intrinsic value, its time value and its break-even.', 'trade'),
       ('position-size-calculator', 'Position Size Calculator', 'Work out how many units to buy or sell for the risk you can afford.', 'trade'),
       ('elss-calculator', 'ELSS Tax Saving Calculator', 'See the tax an ELSS investment saves and what it could grow to.', 'tax'),
       ('in-hand-salary-calculator', 'In-Hand Salary Calculator', 'Turn a yearly CTC into the monthly salary you take home.', 'tax'),
       ('tds-calculator', 'TDS Calculator', 'Work out the TDS on a payment and the amount that reaches the person paid.', 'tax')]
NAME = {r[0]: r[1] for r in REG}
ORDER = ['sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'step-up-sip-calculator', 'cagr-calculator', 'fd-calculator', 'rd-calculator', 'ppf-calculator', 'epf-calculator', 'nps-calculator', 'compound-interest-calculator', 'simple-interest-calculator', 'gratuity-calculator', 'flat-vs-reducing-rate-calculator',
         'sukanya-samriddhi-yojana-calculator', 'emi-calculator', 'income-tax-calculator', 'home-loan-emi-calculator', 'brokerage-calculator', 'hra-calculator', 'gst-calculator', 'goal-planning-calculator',
         'retirement-calculator', 'inflation-calculator', 'car-loan-emi-calculator', 'personal-loan-emi-calculator', 'margin-calculator', 'greeks-calculator', 'stock-average-calculator', 'mutual-fund-returns-calculator', 'xirr-calculator', 'roi-calculator', 'irr-calculator', 'future-value-calculator', 'fire-calculator', 'nsc-calculator', 'scss-calculator', 'post-office-mis-calculator', 'mtf-calculator', 'option-value-calculator', 'position-size-calculator', 'elss-calculator', 'in-hand-salary-calculator', 'tds-calculator']   # most used first: the side card "Popular Calculators"
FUNDS = [('hdfc-sip-calculator', 'HDFC SIP Calculator'), ('icici-sip-calculator', 'ICICI SIP Calculator'), ('sbi-sip-calculator', 'SBI SIP Calculator'), ('axis-sip-calculator', 'Axis SIP Calculator'),
         ('kotak-sip-calculator', 'Kotak SIP Calculator'), ('nippon-india-sip-calculator', 'Nippon India SIP Calculator'), ('tata-sip-calculator', 'Tata SIP Calculator'),
         ('uti-sip-calculator', 'UTI SIP Calculator'), ('mirae-asset-sip-calculator', 'Mirae Asset SIP Calculator'), ('aditya-birla-sip-calculator', 'Aditya Birla SIP Calculator')]   # the live site's fund house SIP calculators
SIDE = {'invest': 'Mutual Fund SIP Calculators', 'save': 'Savings and Pension Calculators', 'loans': 'Loan Calculators', 'trade': 'Trading Calculators', 'tax': 'Tax and Salary Calculators'}
ICON = {'sip-calculator': 'calendar_month', 'step-up-sip-calculator': 'arrow_upward', 'lumpsum-calculator': 'bar_chart', 'swp-calculator': 'download', 'cagr-calculator': 'show_chart',
        'goal-planning-calculator': 'star', 'retirement-calculator': 'schedule', 'inflation-calculator': 'monitoring', 'fd-calculator': 'lock', 'rd-calculator': 'event',
        'ppf-calculator': 'shield', 'simple-interest-calculator': 'bar_chart', 'compound-interest-calculator': 'show_chart', 'epf-calculator': 'account_balance_wallet', 'nps-calculator': 'pie_chart', 'sukanya-samriddhi-yojana-calculator': 'person',
        'emi-calculator': 'apartment', 'home-loan-emi-calculator': 'home', 'car-loan-emi-calculator': 'tune', 'personal-loan-emi-calculator': 'account_balance_wallet',
        'gratuity-calculator': 'person', 'flat-vs-reducing-rate-calculator': 'tune', 'brokerage-calculator': 'candlestick_chart', 'margin-calculator': 'tune', 'greeks-calculator': 'bar_chart', 'stock-average-calculator': 'show_chart',
        'income-tax-calculator': 'newspaper', 'hra-calculator': 'home', 'gst-calculator': 'newspaper',
        'mutual-fund-returns-calculator': 'pie_chart', 'xirr-calculator': 'event', 'roi-calculator': 'arrow_upward', 'irr-calculator': 'show_chart', 'future-value-calculator': 'schedule', 'fire-calculator': 'monitoring',
        'nsc-calculator': 'lock', 'scss-calculator': 'person', 'post-office-mis-calculator': 'calendar_month', 'mtf-calculator': 'tune', 'option-value-calculator': 'monitoring', 'position-size-calculator': 'shield', 'elss-calculator': 'check_circle', 'in-hand-salary-calculator': 'account_balance_wallet', 'tds-calculator': 'download'}   # one icon of the system's set for each calculator
BUILT = set(SPECS)   # calculators with a page in this build; the others keep their address on the live site


def val(slug, **over):
    return E.run(SPECS[slug], over)['head']


def lk(slug, text=None):
    return f'<a class="ds-link" href="/calculators/{slug}">{text or NAME[slug]}</a>'


def sip_needed(target, rate, yrs):
    """The monthly SIP that grows to target in yrs at rate (annual %), on the page's own convention."""
    i = (1 + rate / 100) ** (1 / 12) - 1; n = yrs * 12
    return target / (((1 + i) ** n - 1) / i * (1 + i))


def goal_table(rate, years, targets):
    """The monthly SIP that reaches each target in each number of years, rounded up to the next ₹100 (so the target is met, not just approached)."""
    head = ['Goal'] + [f'{y} years' for y in years]
    body = [[t[0]] + [inr(math.ceil(sip_needed(t[1], rate, y) / 100) * 100) for y in years] for t in targets]
    return f'Monthly SIP needed to reach a goal at {rate} percent a year', head, body


def matrix(slug, rows, cols, fn, corner, label):
    """rows: [(label, override dict)], cols: [(label, override dict)]; fn(slug, merged overrides) -> cell text."""
    head = [corner] + [c[0] for c in cols]
    body = [[r[0]] + [fn(slug, dict(r[1], **c[1])) for c in cols] for r in rows]
    return label, head, body


def money(slug, o): return inr(val(slug, **o))


L = lambda n: inr(n)

# ---------------------------------------------------------------- one entry for each page
PAGES = {}

# ================================================================ SIP
_i = (1 + .12) ** (1 / 12) - 1
_s = E.first('sip-calculator')[1]
_naive = 25000 * (((1 + .01) ** 120 - 1) / .01) * (1 + .01)
PAGES['sip-calculator'] = dict(
    title='SIP Calculator: Calculate Monthly SIP Returns | Indiabulls',
    desc='Free SIP calculator: enter your monthly amount, return and years to see your invested amount, estimated returns and total value, with a year-by-year chart.',
    h1='SIP Calculator', tail='for Monthly Investments',
    lead='Use this SIP return calculator to estimate what a monthly SIP could grow into. Move the sliders or type your own numbers; the answer, the chart and the table update as you go.',
    family=['sip-calculator', 'step-up-sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'cagr-calculator'],
    more=['step-up-sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'cagr-calculator', 'fd-calculator', 'goal-planning-calculator'],
    cta='Start your SIP',
    note='Estimates only. Mutual fund returns are not guaranteed and the return rate is your assumption. Taxes, exit loads and fund expenses are not included. Mutual fund investments are subject to market risks. Read all scheme related documents carefully.',
    ins=[dict(l='With a 10% step-up each year', v='{su}', n='{su_pct} more than the same SIP with no step-up'),
         dict(l='If you start {wd} later', v='{w_val}', n='{w_loss} less than starting today'),
         dict(l='Time to cross {ms}', v='{ms_t}', n='at the same SIP and return'),
         dict(l='In today\'s money', v='{real}', n='what {head} buys after {yrs} of 6% inflation')],
    ins_h2='What If You Changed Your SIP?', ins_intro='Four quick ways to see the same plan differently, worked out from the numbers in the calculator above.',
    sections=[
        dict(id='what-is', nav='What is a SIP calculator', h2='What Is a SIP Calculator?', blocks=[
            ('p', 'A SIP calculator estimates what a monthly mutual fund SIP could be worth after some years. You enter the amount you plan to invest each month, the return you expect each year and how long you will stay invested. It shows what you will have put in, the growth on top of it and the total value at the end.'),
            ('p', 'The growth comes from compounding: each month’s gains are invested along with your money, so the later years add far more than the early ones. A calculator makes that visible in seconds, so you can compare a ₹5,000 SIP with a ₹10,000 one, or 10 years with 15, before you commit.'),
            ('note', 'A calculator projects an assumption. Real fund returns go up and down, and no fund can promise a rate. Use the result to size a plan, not to forecast one.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the SIP Calculator', blocks=[
            ('steps', [('Set the monthly amount', 'Drag the first slider or type the amount you can invest every month.'),
                       ('Choose a return rate', 'Enter the yearly return you want to test. Try a few rates; the table below shows what each does.'),
                       ('Pick the time period', 'Set the number of years you will keep the SIP running.'),
                       ('Read the result', 'See the total value, the split between what you invested and what it earned, and the value for every year.')])]),
        dict(id='formula', nav='Formula', h2='SIP Formula: How to Calculate SIP Returns', blocks=[
            ('p', 'Each instalment is invested at the start of its month and grows until the end of the plan. The calculator adds them up with the standard future value formula:'),
            ('formula', 'FV = P × [ (1 + i)<sup>n</sup> − 1 ] ÷ i × (1 + i)'),
            ('ul', ['<b>FV</b> is the value at the end of the plan.', '<b>P</b> is the amount you invest each month.', '<b>i</b> is the monthly rate of return.', '<b>n</b> is the number of monthly instalments (years × 12).']),
            ('p', 'For <b>₹25,000 a month for 10 years at 12% a year</b>: n is 120 and the monthly rate is (1.12)<sup>1/12</sup> − 1 = <b>' + f'{_i * 100:.4f}' + '%</b>. That gives a future value of <b>' + inr(_s['head']) + '</b>, of which ' + inr(_s['parts'][0]) + ' is what you paid in and ' + inr(_s['parts'][1]) + ' is growth.'),
            ('h3', 'Why not divide the yearly rate by 12?'),
            ('p', 'A fund’s yearly return is a compounded figure. Twelve months at 1% compound to 12.68%, not 12%, so dividing 12% by 12 quietly assumes a higher return than the one you typed. The calculator converts the yearly rate into the monthly rate that compounds to exactly your yearly rate. Calculators that use the simpler division show a larger number for the same inputs:'),
            ('table', 'The same SIP worked out two ways', ['Method', 'Monthly rate', 'After 10 years'],
             [['Yearly rate ÷ 12', '1.0000%', inr(_naive)], ['Compounds to the yearly rate (used here)', f'{_i * 100:.4f}%', inr(_s['head'])]], False),
            ('note', 'Neither is wrong; they answer slightly different questions. The second is the fair one to compare with a fund’s reported yearly return.')]),
        dict(id='returns-table', nav='Returns table', h2='SIP Returns for 5, 10, 15, 20 and 25 Years', blocks=[
            ('p', 'What a monthly SIP could grow to at 12% a year. Use it to get a feel for the numbers, then put in your own above.'),
            ('matrix', matrix('sip-calculator', [(inr(a), {'amt': a}) for a in (1000, 5000, 10000, 25000)], [(f'{y} years', {'yrs': y}) for y in (5, 10, 15, 20, 25)], money, 'Monthly SIP', 'SIP value at 12 percent a year for common amounts and periods')),
            ('h3', 'The same SIP at different yearly returns'),
            ('p', 'Monthly SIP and years in each column heading; the value at the end of the period at each yearly return:'),
            ('matrix', matrix('sip-calculator', [(f'{r}% a year', {'rate': r}) for r in (6, 8, 10, 12, 15)], [('₹5,000, 15 yr', {'amt': 5000, 'yrs': 15}), ('₹10,000, 10 yr', {'amt': 10000, 'yrs': 10}), ('₹25,000, 10 yr', {'amt': 25000, 'yrs': 10})], money, 'Return rate', 'SIP value at different yearly returns')),
            ('note', 'These rates are assumptions to test, not predictions of any fund. Many investors plan with a few rates, a cautious one and a hopeful one, so a plan still works if returns come in lower.')]),
        dict(id='sip-goal', nav='SIP for a goal', h2='How Much SIP Do You Need for ₹1 Crore and Other Goals?', blocks=[
            ('p', 'Work backwards from the amount you want. This is the monthly SIP that reaches each goal at 12% a year, rounded up to the next ₹100. Pick a goal and the number of years you have, and read the SIP across.'),
            ('matrix', goal_table(12, (5, 10, 15, 20, 25), [('₹10 lakh', 1e6), ('₹25 lakh', 2.5e6), ('₹50 lakh', 5e6), ('₹1 crore', 1e7), ('₹2 crore', 2e7), ('₹5 crore', 5e7)])),
            ('p', 'Then put that SIP into the calculator above and lower the return rate to see how much room you have if markets disappoint. To size a goal in today’s prices, add the cost of inflation first: the ' + lk('goal-planning-calculator') + ' does that, and the ' + lk('step-up-sip-calculator') + ' shows how a rising SIP lowers the amount you must start with.'),
            ('note', 'The monthly amount is a result of the rate you assume. At a lower rate you need a higher SIP, and a goal in the far future is far more sensitive to the rate than one in five years.')]),
        dict(id='why-sip', nav='Benefits', h2='Why Invest Through a SIP', blocks=[
            ('features', [('show_chart', 'Rupee-cost averaging', 'A fixed amount buys more units when the price is low and fewer when it is high, so your average cost evens out.'),
                          ('bar_chart', 'Compounding', 'Returns are reinvested, so growth builds on earlier growth. The longer the plan, the larger the share of your final value that is growth.'),
                          ('calendar_month', 'A saving habit', 'The money moves on a set date, before it can be spent, so saving does not depend on remembering.'),
                          ('tune', 'Flexibility', 'You can start small, raise the amount as your income grows, and pause or stop, within the fund’s rules.')])]),
        dict(id='sip-vs-lumpsum', nav='SIP vs lumpsum', h2='SIP vs Lumpsum: How They Differ', blocks=[
            ('table', 'SIP compared with a lumpsum investment', ['', 'SIP', 'Lumpsum'], [
                ['How you invest', 'A fixed amount every month', 'The whole amount at once'],
                ['Timing the market', 'Spread over many months, so no single entry price matters', 'The entry price decides much of the result'],
                ['What you need', 'A regular income', 'A large sum ready to invest'],
                ['When it tends to suit', 'Building wealth from salary over years', 'Money that arrives at once, such as a bonus'],
                ['Ups and downs', 'Your average cost smooths them out', 'You feel them in full']], True),
            ('p', 'Try the same money both ways with the ' + lk('lumpsum-calculator') + ', or see what a rising SIP does with the ' + lk('step-up-sip-calculator') + '.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Five Mistakes to Avoid When You Use a SIP Calculator', blocks=[
            ('features', [(None, 'Treating the rate as a promise', 'A calculator multiplies the rate you give it. Equity returns vary year to year; test a lower rate too.'),
                          (None, 'Forgetting inflation', 'A crore in 20 years buys less than a crore today. Check the “today’s money” card above.'),
                          (None, 'Leaving out costs and tax', 'Fund expenses, exit loads and tax on gains reduce what you keep. They are not in the result.'),
                          (None, 'Never raising the SIP', 'Income grows, so a SIP that stays flat falls behind. A yearly step-up makes a large difference.'),
                          (None, 'Starting late and planning short', 'Most of the growth comes in the last years. Cutting the period short, or starting later, costs more than it looks.')])]),
    ],
    faqs=[
        ('How is the SIP return calculated?', 'The calculator treats each monthly instalment as invested at the start of its month and compounds it at the monthly rate that matches your yearly return. The total is the future value of all the instalments, using the formula FV = P × [(1 + i)^n − 1] ÷ i × (1 + i).'),
        ('Are SIP returns guaranteed?', 'No. Mutual fund SIPs are market-linked, so the value can be lower or higher than the estimate. The calculator shows what would happen if the fund earned the yearly return you entered, every year.'),
        ('What return rate should I enter?', 'There is no right number. Past returns do not guarantee future ones. Many people test a cautious rate, a middle rate and a hopeful one, and plan so that the cautious case still meets the goal.'),
        ('How much SIP do I need to build ₹1 crore?', 'At 12% a year it takes about ' + inr(sip_needed(1e7, 12, 10)) + ' a month for 10 years, ' + inr(sip_needed(1e7, 12, 15)) + ' for 15 years and ' + inr(sip_needed(1e7, 12, 20)) + ' for 20 years. Starting earlier lowers the monthly amount a lot.'),
        ('Can I raise my SIP amount every year?', 'Yes. A step-up SIP raises your monthly amount by a set percentage every year, usually in line with your income. Try it with the step-up SIP calculator; a 10% yearly step-up on a ₹25,000 SIP adds about ' + inr(val('step-up-sip-calculator') - val('sip-calculator')) + ' over 10 years at 12%.'),
        ('Why do different SIP calculators give different answers?', 'Mostly the monthly rate. Some divide the yearly rate by 12, which overstates growth; this calculator converts the yearly rate so twelve months compound to exactly that rate. Some also assume the instalment is invested at the end of the month instead of the start.'),
        ('Does the result include tax, exit load and fund charges?', 'No. It shows the growth at the rate you entered, before tax, exit load and the fund’s expense ratio. Your actual return will be lower by those costs.'),
        ('What is the minimum amount for a SIP?', 'It depends on the fund. Many mutual fund schemes accept a SIP from a few hundred rupees a month. Check the scheme’s details before you start.'),
        ('Can I stop or change my SIP?', 'Yes. You can usually pause, stop or change a SIP, subject to the fund’s rules. Stopping early means fewer instalments compounding, so the final value is lower than the plan shows.'),
        ('What is the SIP formula?', 'The future value of a SIP is FV = P × [((1 + i)^n − 1) ÷ i] × (1 + i), where P is the monthly amount, i the monthly rate and n the number of months. This calculator takes i = (1 + yearly return)^(1/12) − 1, so the yearly return you enter is the effective yearly return.'),
        ('What will a ₹10,000 SIP be worth in 10 years?', 'At 12% a year, a SIP of ₹10,000 a month for 10 years grows to about ' + inr(val('sip-calculator', amt=10000, yrs=10, rate=12)) + ' on ₹12,00,000 invested. For 5 years it is about ' + inr(val('sip-calculator', amt=10000, yrs=5, rate=12)) + ' on ₹6,00,000 invested.' + ' These are estimates, not promises: returns on market-linked investments vary.'),
        ('How does rupee-cost averaging work in a SIP?', 'A SIP buys a fixed rupee amount every month, so it buys more units when the price is low and fewer when it is high. Over time your average cost per unit evens out, and you do not have to decide when to invest.'),
        ('What is the difference between SIP return and XIRR?', 'A SIP puts money in at many dates, so a single yearly rate is hard to read from the totals. XIRR is the yearly rate that matches every instalment to its date, which is how fund factsheets and platforms usually show a SIP’s return. This calculator works the other way: you give the yearly rate and it shows the value.'),
        ('Does the SIP calculator adjust for inflation?', 'The answer is in future rupees. The “today’s money” card on this page shows the same value in today’s prices, at 6% inflation. To size a goal in today’s prices, use the ' + lk('inflation-calculator') + ' or the ' + lk('goal-planning-calculator') + '.'),
        ('Does this work for an ELSS SIP?', 'It works for the growth estimate. ELSS funds have a three-year lock-in for each instalment, and under the old tax regime the investment qualifies for a deduction under Section 80C up to ₹1.5 lakh a year. Tax rules can change, so check the current rules.'),
        ('Are a SIP and a mutual fund the same thing?', 'No. A SIP is a way of investing: a fixed amount goes into a scheme at regular intervals. A mutual fund is the product it goes into. You can invest in the same fund through a SIP or as a lumpsum.'),
        ('Does a SIP invest only in equity funds?', 'No. You can start a SIP in equity, debt or hybrid schemes. Equity funds can swing more but have more room to grow over many years; debt funds move less. Pick by how long you will stay invested and how much risk you can take.'),
        ('What are the types of SIP?', 'A regular SIP invests a fixed amount at fixed intervals. A step-up (top-up) SIP raises the amount every year. A flexible SIP lets you change the amount. A perpetual SIP has no end date. Some fund houses offer more, so check the scheme’s terms.'),
        ('Is there a maximum SIP amount or tenure?', 'The minimum is set by the scheme, and many allow a small start. Most schemes do not cap the amount you can invest, and a perpetual SIP has no end date. This calculator covers ₹500 to ₹1,00,000 a month and 1 to 40 years; for other numbers, check the scheme’s terms.'),
        ('Can I pause or renew a SIP?', 'Many fund houses let you pause a SIP for a few months and restart it, and you can usually extend or renew one when it ends. Rules differ by fund house, so check the terms of your scheme.'),
        ('Is this SIP calculator free to use?', 'Yes. It runs in your browser, needs no sign-in and does not send the numbers you enter anywhere.'),
    ])

# ================================================================ Step-up SIP
_su = E.first('step-up-sip-calculator')[1]
PAGES['step-up-sip-calculator'] = dict(
    title='Step-Up SIP Calculator: Returns on a Rising SIP | Indiabulls',
    desc='Free step-up SIP calculator: see what a SIP that rises every year (a top-up SIP) could grow to. Enter the starting amount, yearly step-up, return and years.',
    h1='Step-Up SIP Calculator', tail='with a Yearly Increase',
    lead='A step-up SIP raises your monthly amount by a set percentage each year. Enter the numbers to see what that does to the total.',
    family=['sip-calculator', 'step-up-sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'cagr-calculator'],
    more=['sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'cagr-calculator', 'retirement-calculator', 'goal-planning-calculator'],
    cta='Start your SIP',
    note='Estimates only. Mutual fund returns are not guaranteed and the return rate is your assumption. Taxes, exit loads and fund expenses are not included. Mutual fund investments are subject to market risks. Read all scheme related documents carefully.',
    sections=[
        dict(id='what-is', nav='What is a step-up SIP', h2='What Is a Step-Up SIP Calculator?', blocks=[
            ('p', 'A step-up SIP calculator estimates the value of a SIP whose monthly amount rises by a fixed percentage every year. A salary usually grows over the years, and so can your SIP; the calculator shows how much the extra contributions add.'),
            ('p', 'For example, a SIP that starts at ₹25,000 and rises 10% a year pays ₹27,500 a month in year two and ₹30,250 in year three. Over 10 years at 12% it grows to <b>' + inr(_su['head']) + '</b>, against <b>' + inr(val('sip-calculator')) + '</b> if it stayed at ₹25,000.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Step-Up SIP Calculator', blocks=[
            ('steps', [('Enter the starting amount', 'The monthly SIP for the first year.'),
                       ('Set the yearly step-up', 'The percentage the amount rises by at the start of each new year. Use 0% to see a flat SIP.'),
                       ('Add the return and period', 'The yearly return you want to test and the number of years.'),
                       ('Read the result', 'The invested amount, the estimated returns, and the year-by-year table, where the amount invested rises each year.')])]),
        dict(id='formula', nav='How it is worked out', h2='Step-Up SIP Formula: How It Is Calculated', blocks=[
            ('p', 'Month by month, the calculator adds the instalment for that year, then grows the balance by the monthly rate. The instalment in year <i>y</i> is:'),
            ('formula', 'P<sub>y</sub> = P × (1 + s)<sup>y − 1</sup>'),
            ('ul', ['<b>P</b> is the starting monthly amount.', '<b>s</b> is the yearly step-up.', '<b>y</b> is the year of the plan, counted from 1.']),
            ('p', 'The balance then compounds at the monthly rate that matches your yearly return, the same way as in the ' + lk('sip-calculator') + '. The amounts invested in each year are added up to give the total invested.')]),
        dict(id='returns-table', nav='Returns table', h2='Step-Up SIP vs Regular SIP: What a Yearly Increase Adds', blocks=[
            ('p', 'A ₹10,000 SIP for 15 years at 12% a year, with different yearly step-ups:'),
            ('table', 'A 10,000 rupee SIP for 15 years at 12 percent a year with different yearly step-ups', ['Yearly step-up', 'You invest', 'Estimated returns', 'Total value'],
             [[(f'{s}%' if s else 'None'),
               inr(E.run(SPECS['step-up-sip-calculator'], dict(amt=10000, yrs=15, step=s))['parts'][0]),
               inr(E.run(SPECS['step-up-sip-calculator'], dict(amt=10000, yrs=15, step=s))['parts'][1]),
               inr(val('step-up-sip-calculator', amt=10000, yrs=15, step=s))] for s in (0, 5, 10, 15)], False),
            ('note', 'You invest more, so you end with more; the table is the size of that trade. A step-up is worth it when your income rises by about as much.')]),
        dict(id='why', nav='Benefits', h2='Why a Step-Up Helps', blocks=[
            ('features', [('show_chart', 'It tracks your income', 'A raise gives room to invest more. A step-up makes that automatic instead of a decision you postpone.'),
                          ('schedule', 'It does more of the work early', 'Money added earlier has longer to compound, so a step-up in the first years counts most.'),
                          ('check_circle', 'It reaches goals sooner', 'A higher final value means you can reach a target in fewer years, or with a smaller starting SIP.'),
                          ('shield', 'It beats inflation', 'Prices rise every year. A SIP that rises with them keeps its real value.')])]),
    ],
    faqs=[
        ('What is a step-up SIP?', 'A SIP whose monthly amount rises by a set percentage at the start of each year. You can raise it by 5%, 10% or any rate that suits your income.'),
        ('How much step-up should I choose?', 'A common choice is a rate close to your expected yearly pay rise, often 5% to 10%. Pick one you can keep up, because stopping the step-up in a tight year is easy but raising it back is not.'),
        ('How is a step-up SIP different from a normal SIP?', 'A normal SIP stays the same every month. A step-up SIP rises each year, so you invest more in total and the final value is higher.'),
        ('Are the returns guaranteed?', 'No. The calculator assumes the return you enter every year. Real returns vary, and the value can be lower than shown.'),
        ('Can I change the step-up later?', 'Usually yes. Most fund houses let you change or stop a SIP, subject to their rules. Check the scheme’s terms.'),
        ('Does the calculator include tax and costs?', 'No. It shows growth at the rate you entered, before tax, exit load and expense ratio.'),
        ('What is a top-up SIP?', 'Top-up SIP is another name some fund houses use for a step-up SIP: the instalment rises by a set amount or percentage at set intervals. This calculator raises it by a percentage every year.'),
        ('How do I calculate a step-up SIP?', 'Each year the monthly amount is the previous year’s amount increased by the step-up percentage. Each instalment is invested at the start of its month and compounds at the monthly rate that matches the yearly return you enter. The calculator does this for every month and adds the results.'),
        ('Is a step-up SIP better than a regular SIP?', 'On the same numbers, ₹25,000 a month for 10 years at 12% grows to ' + inr(val('step-up-sip-calculator', step=0)) + '. With a 10% yearly step-up it grows to ' + inr(val('step-up-sip-calculator', step=10)) + ', because you invest more. It needs your income to rise too, so pick a step you can keep up.' + ' These are estimates, not promises: returns on market-linked investments vary.'),
        ('Can I change my SIP amount or tenure later?', 'Usually yes. Fund houses let you stop, change the amount or change the tenure, sometimes by registering a new SIP. Check your scheme’s rules, and enter the new numbers here to see the effect.'),
        ('What step-up gives the biggest gain?', 'A higher step-up always gives a higher value, because you invest more. The real question is how much you can afford each year; the table above shows the size of each trade.'),
    ])

# ================================================================ Lumpsum
_lu = E.first('lumpsum-calculator')[1]
PAGES['lumpsum-calculator'] = dict(
    title='Lumpsum Calculator: One-Time Investment Returns | Indiabulls',
    desc='Free lumpsum calculator: see what a one-time investment could grow to. Enter the amount, expected yearly return and years for the value and a yearly chart.',
    h1='Lumpsum Calculator', tail='for One-Time Investments',
    lead='Estimate what a one-time investment could be worth after some years. Change any number and the answer updates.',
    family=['sip-calculator', 'step-up-sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'cagr-calculator'],
    more=['sip-calculator', 'step-up-sip-calculator', 'cagr-calculator', 'fd-calculator', 'inflation-calculator', 'goal-planning-calculator'],
    cta='Start investing',
    note='Estimates only. Returns are not guaranteed and the rate is your assumption. Taxes and fund expenses are not included. Mutual fund investments are subject to market risks. Read all scheme related documents carefully.',
    sections=[
        dict(id='what-is', nav='What is a lumpsum calculator', h2='What Is a Lumpsum Calculator?', blocks=[
            ('p', 'A lumpsum investment puts the whole amount in at once, instead of in monthly instalments as a SIP does. A lumpsum calculator estimates what that amount could grow to after a number of years at a yearly return you choose.'),
            ('p', 'It is useful when a sum arrives together, such as a bonus, maturing deposit or sale proceeds, and you want to see how different return rates and time periods change the result. At 12% a year, ₹1 lakh becomes about <b>' + inr(_lu['head']) + '</b> in 10 years.'),
            ('note', 'The figure is a projection at a fixed rate. Market-linked returns change every year, so the actual value can be lower or higher.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Lumpsum Calculator', blocks=[
            ('steps', [('Enter the amount', 'The one-time sum you plan to invest.'), ('Set the yearly return', 'The rate you want to test. Try more than one.'),
                       ('Choose the period', 'The number of years you will stay invested.'), ('Read the result', 'The invested amount, the estimated returns, the total value and the value for each year.')])]),
        dict(id='formula', nav='Formula', h2='Lumpsum Formula: How to Calculate Returns', blocks=[
            ('p', 'A lumpsum compounds once a year on its growing balance:'),
            ('formula', 'A = P × (1 + r)<sup>t</sup>'),
            ('ul', ['<b>A</b> is the value at the end.', '<b>P</b> is the amount invested.', '<b>r</b> is the yearly return as a decimal, 12% being 0.12.', '<b>t</b> is the number of years.']),
            ('p', 'Worked out: ₹1,00,000 × (1.12)<sup>10</sup> = <b>' + inr(_lu['head']) + '</b>. The gain is ' + inr(_lu['parts'][1]) + ', more than twice the amount invested.')]),
        dict(id='returns-table', nav='Returns table', h2='What ₹1 Lakh Could Grow To', blocks=[
            ('p', 'The value of a one-time ₹1 lakh investment at different yearly returns and periods:'),
            ('matrix', matrix('lumpsum-calculator', [(f'{y} years', {'yrs': y}) for y in (5, 10, 15, 20, 30)], [(f'{r}% a year', {'rate': r}) for r in (8, 10, 12, 15)], money, 'Period', 'Lumpsum value of one lakh rupees at different returns and periods')),
            ('note', 'Time matters more than it looks. At 12%, the value after 30 years is about 9.6 times the value after 10, because every year compounds on a bigger balance.')]),
        dict(id='double', nav='Time to double', h2='How Long Does a Lumpsum Take to Double?', blocks=[
            ('p', 'The yearly return decides how quickly an amount multiplies. The years it takes for a one-time investment to double, triple and grow five times at some common rates:'),
            ('table', 'Years for a lumpsum to double, triple and grow five times at different yearly returns', ['Yearly return', 'To double', 'To triple', 'To grow 5 times'],
             [[f'{r}%'] + [f'{math.log(m) / math.log(1 + r / 100):.1f} years' for m in (2, 3, 5)] for r in (6, 8, 10, 12, 15)], False),
            ('note', 'A quick check: divide 72 by the yearly return to estimate the years to double. At 12%, 72 ÷ 12 = 6; the exact figure is 6.1.')]),
        dict(id='vs', nav='Lumpsum vs SIP', h2='Lumpsum vs SIP: Which Is Better?', blocks=[
            ('table', 'Lumpsum compared with a SIP', ['', 'Lumpsum', 'SIP'], [
                ['How you invest', 'The whole amount at once', 'A fixed amount every month'],
                ['Market risk', 'The entry price matters a great deal', 'Spread over many entry prices'],
                ['Best suited to', 'A large sum that is ready now', 'Regular income'],
                ['Time in the market', 'The full amount works from day one', 'Each instalment works from its own date']], True),
            ('p', 'Compare them on your own numbers with the ' + lk('sip-calculator') + '.')]),
    ],
    faqs=[
        ('What is a lumpsum investment?', 'Investing the whole amount at once, for example putting ₹1 lakh into a mutual fund in one go, instead of splitting it into monthly instalments.'),
        ('How is the lumpsum return calculated?', 'The amount is multiplied by (1 + yearly return) once for every year: A = P × (1 + r)^t. The calculator also shows the value at the end of each year.'),
        ('Is a lumpsum better than a SIP?', 'Neither always wins. A lumpsum puts all the money to work from day one, but the entry price matters a great deal. A SIP spreads the entry over many months. Which suits you depends on when the money is available.'),
        ('Are the returns guaranteed?', 'No. The calculator assumes the same return every year. Market-linked investments do not earn a steady rate.'),
        ('What return rate should I use?', 'Use a rate you can defend, and test a lower one as well. Past returns do not guarantee future ones.'),
        ('Does the result include tax and charges?', 'No. It is the growth before tax, exit load and the fund’s expenses.'),
        ('How do I calculate lumpsum returns?', 'Use A = P × (1 + r)^t, where P is the amount invested, r the yearly return as a decimal and t the years. ₹1,00,000 at 12% for 10 years is ₹1,00,000 × 1.12^10 = ' + inr(val('lumpsum-calculator')) + '.'),
        ('Is a lumpsum the same as compound interest?', 'A lumpsum calculator uses the same compounding as compound interest: each year’s gain is added to the amount, so the next year’s gain is on a larger base. The difference is that a fund’s return is not fixed, so the yearly return you enter is an assumption.'),
        ('When should I choose a lumpsum over a SIP?', 'A lumpsum fits when a sum arrives together, such as a bonus or sale proceeds, and you can invest it for many years. A SIP suits investing from your monthly income. Many investors use both. The ' + lk('sip-calculator') + ' shows the SIP side.'),
        ('What do I enter in a lumpsum calculator?', 'Three numbers: the amount you invest, the yearly return you expect and the number of years. The calculator shows the invested amount, the estimated gain and the total value, and a chart for each year.'),
        ('Is a lumpsum calculator accurate?', 'The arithmetic is exact for the numbers you enter. The result is only as good as the return you assume, and a real fund’s return changes every year. Try a cautious, a middle and a hopeful rate.'),
        ('Can I use a lumpsum calculator for goal planning?', 'Yes. Change the amount, return and years until the total value reaches your goal, then see what that needs. The ' + lk('goal-planning-calculator') + ' adds inflation to the goal.'),
        ('How long does a lumpsum take to double?', 'At 12% a year a one-time investment doubles in about 6.1 years, at 10% in about 7.3 years and at 8% in about 9 years. Divide 72 by the yearly return for a quick estimate. These are estimates, not promises: returns on market-linked investments vary.'),
        ('Can I invest a lumpsum and a SIP together?', 'Yes. Many investors start with a lumpsum and add a SIP. Work each out separately and add the two results.'),
    ])

# ================================================================ SWP
_sw = E.first('swp-calculator')[1]
PAGES['swp-calculator'] = dict(
    title='SWP Calculator: Plan Monthly Withdrawals | Indiabulls',
    desc='Free SWP calculator: see how long your money lasts. Enter your investment, monthly withdrawal and expected return for the balance left and a yearly chart.',
    h1='SWP Calculator', tail='for Monthly Withdrawals',
    lead='A systematic withdrawal plan pays you a fixed amount every month from an investment that keeps earning. See how much is left, and how long it lasts.',
    family=['sip-calculator', 'step-up-sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'cagr-calculator'],
    more=['sip-calculator', 'lumpsum-calculator', 'retirement-calculator', 'inflation-calculator', 'fd-calculator', 'cagr-calculator'],
    cta='Start investing',
    note='Estimates only. Returns are not guaranteed and the rate is your assumption. Tax on withdrawals, exit loads and fund expenses are not included. Mutual fund investments are subject to market risks. Read all scheme related documents carefully.',
    sections=[
        dict(id='what-is', nav='What is an SWP calculator', h2='What Is an SWP Calculator?', blocks=[
            ('p', 'A systematic withdrawal plan (SWP) lets you take a fixed amount out of a mutual fund every month while the rest stays invested. An SWP calculator estimates how much is left after the withdrawals and how long the money will last.'),
            ('p', 'It suits anyone who needs a regular income from savings, such as a retiree. With ₹10 lakh invested, a ₹8,000 monthly withdrawal and 8% a year, you receive <b>' + inr(_sw['parts'][0]) + '</b> over 10 years and still hold about <b>' + inr(_sw['head']) + '</b>.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the SWP Calculator', blocks=[
            ('steps', [('Enter the amount invested', 'The sum you start with.'), ('Set the monthly withdrawal', 'What you want to receive every month.'),
                       ('Add the return and period', 'The yearly return you expect on the money left in, and the number of years.'), ('Read the result', 'The balance left, the total withdrawn, and for each year the balance after your withdrawals. If the money runs out, it says when.')])]),
        dict(id='formula', nav='How it is worked out', h2='SWP Formula: How a Systematic Withdrawal Plan Is Calculated', blocks=[
            ('p', 'Each month the balance grows at the monthly rate, then your withdrawal comes out:'),
            ('formula', 'B<sub>m</sub> = B<sub>m−1</sub> × (1 + i) − W'),
            ('ul', ['<b>B</b> is the balance at the end of month <i>m</i>, starting from the amount invested.', '<b>i</b> is the monthly rate that compounds to your yearly return.', '<b>W</b> is the monthly withdrawal.']),
            ('p', 'If the withdrawal is larger than the monthly growth, the balance falls every month. If the balance reaches zero before the end, the calculator stops and shows how long the money lasted.')]),
        dict(id='returns-table', nav='How long it lasts', h2='What the Balance Looks Like', blocks=[
            ('p', 'The balance after 10 years at 8% a year for different amounts invested and monthly withdrawals. “Lasts” means the money runs out first.'),
            ('table', 'SWP balance after 10 years at 8 percent a year', ['Invested'] + [inr(w) + ' a month' for w in (5000, 10000, 20000)],
             [[inr(c)] + [(('Lasts ' + E.run(SPECS['swp-calculator'], dict(amt=c, w=w, yrs=10, rate=8))['x']['lasts']) if E.run(SPECS['swp-calculator'], dict(amt=c, w=w, yrs=10, rate=8))['x']['out'] else inr(val('swp-calculator', amt=c, w=w, yrs=10, rate=8))) for w in (5000, 10000, 20000)] for c in (1000000, 2500000, 5000000, 10000000)], False),
            ('note', 'A withdrawal near or below the monthly growth lets the balance last, or even grow. A larger one eats into the money invested.')]),
        dict(id='corpus', nav='How long a corpus lasts', h2='How Long Will a ₹1 Crore Corpus Last?', blocks=[
            ('p', 'A bigger monthly withdrawal or a lower return shortens the life of the money. This table follows a ₹1 crore investment over up to 30 years. A figure such as ₹2.82 cr is the balance left after 30 years. A time such as 18 yr means the money runs out after 18 years.'),
            ('table', 'How long a one crore rupee corpus lasts at different withdrawals and returns', ['Monthly withdrawal'] + [f'{r}% a year' for r in (6, 8, 10)],
             [[inr(w)] + [(_r['x']['lasts'].replace(' years', ' yr').replace(' year', ' yr').replace(' months', ' mo').replace(' month', ' mo')) if _r['x']['out'] else E.hint(_r['head']).replace('crore', 'cr') for _r in [E.run(SPECS['swp-calculator'], dict(amt=1e7, w=w, rate=r, yrs=30)) for r in (6, 8, 10)]] for w in (30000, 50000, 75000, 100000)], False),
            ('note', 'A common rule of thumb is to withdraw a small share of the corpus each year, so growth can replace what you take out. Test your own withdrawal above with a cautious return.')]),
        dict(id='tips', nav='Things to weigh', h2='Things to Weigh Before an SWP', blocks=[
            ('features', [('shield', 'A safe withdrawal rate', 'Taking out much more than the investment earns uses up the capital. Test lower withdrawals and lower returns.'),
                          ('monitoring', 'Bad years early do the most harm', 'Falls in the first years of an SWP hurt more than falls later, because you are selling while prices are down.'),
                          ('newspaper', 'Tax', 'Only the gain part of each withdrawal is taxed, under the rules for that kind of fund. The calculator shows the amount before tax.'),
                          ('show_chart', 'Inflation', 'A fixed withdrawal buys less every year. Some people raise it yearly; this calculator keeps it flat.')])]),
    ],
    faqs=[
        ('What is an SWP?', 'A systematic withdrawal plan: you ask the fund house to pay you a fixed amount every month from your mutual fund investment while the rest stays invested.'),
        ('How is the SWP balance calculated?', 'Each month the balance grows at the monthly rate and then the withdrawal is taken out. The calculator repeats this for every month of the period.'),
        ('How long will my money last?', 'It depends on the withdrawal, the return and the amount. If the calculator shows the money running out, it names how long it lasted. A lower withdrawal or a higher return makes it last longer.'),
        ('Is the SWP return guaranteed?', 'No. The calculator uses the same return every year. A fund’s real returns vary, and a fall can leave less than shown.'),
        ('Is SWP better than a fixed deposit for income?', 'They work differently. An FD pays a known rate on a deposit. An SWP withdraws from a market-linked investment, so the value can rise or fall. Compare with the ' + lk('fd-calculator') + '.'),
        ('Is tax included?', 'No. The result is before tax. Tax applies to the gain in each withdrawal, under the rules for the type of fund.'),
        ('How is an SWP taxed?', 'Each withdrawal is treated as a sale of units. Only the gain part is taxed, under the capital gains rules for the type of fund and how long you held the units. This calculator does not include tax, so check the current rules or ask a tax adviser.'),
        ('What is the difference between SWP and SIP?', 'A SIP puts a fixed amount into a fund every month to build a corpus. An SWP takes a fixed amount out every month from a corpus you already have. One builds the money, the other uses it.'),
        ('Can an SWP give a monthly income in retirement?', 'Many retirees use an SWP for a regular monthly income from a mutual fund. How long it lasts depends on the withdrawal, the returns and the market in the early years, so test lower returns in the calculator before you rely on it.'),
        ('What is the return of an SWP in 10 years?', 'It depends on the return and the withdrawal. With ₹10 lakh invested, ₹8,000 withdrawn a month and 8% a year, you receive ' + inr(E.run(SPECS['swp-calculator'], {})['parts'][0]) + ' over 10 years and still hold about ' + inr(val('swp-calculator')) + '.' + ' These are estimates, not promises: returns on market-linked investments vary.'),
        ('Are SWPs only for retirees?', 'No. Anyone who wants a regular amount from a lump of savings can use one, such as a person funding a child’s fees or a break in income. Retirees use it most, because they have a sum and need a monthly income.'),
        ('Can I stop or cancel an SWP at any time?', 'Usually yes. You can stop or change an SWP by giving the fund house or platform an instruction. Check the scheme’s rules, and note that a withdrawal is a sale of units, which can carry an exit load or tax.'),
        ('Can I trust the results of an SWP calculator?', 'The arithmetic is exact for the numbers you enter, but the return you assume is a guess. Use it to compare plans and to see how much a poor market could hurt, not as a promise of income.'),
        ('How much can I withdraw each month without running out?', 'There is no single safe figure. It depends on the return you assume, the years you need and how much you can bear a poor market. Try a cautious return in the calculator and see if the balance lasts; the table above shows a ₹1 crore corpus for a few withdrawals.'),
        ('Can I change the withdrawal later?', 'Usually yes, subject to the fund house’s rules.'),
    ])

# ================================================================ FD
_fd = E.first('fd-calculator')[1]
PAGES['fd-calculator'] = dict(
    title='FD Calculator: Fixed Deposit Maturity Amount | Indiabulls',
    desc='Free FD calculator: work out the maturity amount and interest on a fixed deposit. Enter the deposit, interest rate and years, compounded quarterly.',
    h1='FD Calculator', tail='Fixed Deposit Maturity Amount',
    lead='Work out what a fixed deposit pays at maturity. Enter the deposit, the interest rate and the number of years.',
    family=['fd-calculator', 'rd-calculator', 'compound-interest-calculator', 'simple-interest-calculator'],
    more=['rd-calculator', 'ppf-calculator', 'inflation-calculator', 'lumpsum-calculator', 'sip-calculator', 'nps-calculator'],
    cta='Start investing',
    note='Estimates only. Banks differ in how often interest is added and in their rates. Tax on interest is not included.',
    sections=[
        dict(id='what-is', nav='What is an FD calculator', h2='What Is an FD Calculator?', blocks=[
            ('p', 'A fixed deposit (FD) calculator works out what you get back when a deposit matures. You enter the amount, the interest rate and the term, and it shows the interest earned and the maturity amount.'),
            ('p', 'Most banks add the interest to the deposit every quarter, so you earn interest on interest. A ₹1 lakh deposit for 5 years at 7% matures at <b>' + inr(_fd['head']) + '</b>, an interest of ' + inr(_fd['parts'][1]) + '.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the FD Calculator', blocks=[
            ('steps', [('Enter the deposit', 'The amount you will put in once.'), ('Set the interest rate', 'The yearly rate your bank offers for that term.'),
                       ('Choose the term', 'The number of years, up to 10.'), ('Read the result', 'The interest earned, the maturity amount and the value at the end of each year.')])]),
        dict(id='formula', nav='Formula', h2='FD Interest Formula: How the Maturity Amount Is Calculated', blocks=[
            ('p', 'With interest added every quarter:'),
            ('formula', 'A = P × (1 + r ÷ 4)<sup>4t</sup>'),
            ('ul', ['<b>A</b> is the maturity amount.', '<b>P</b> is the deposit.', '<b>r</b> is the yearly interest rate as a decimal.', '<b>t</b> is the term in years.']),
            ('p', 'Worked out: ₹1,00,000 × (1 + 0.07 ÷ 4)<sup>20</sup> = <b>' + inr(_fd['head']) + '</b>. If the bank added interest only once a year, the same deposit would give ' + inr(1e5 * 1.07 ** 5) + ', so how often interest is added matters.')]),
        dict(id='returns-table', nav='Maturity table', h2='Maturity Amount at 7% a Year', blocks=[
            ('matrix', matrix('fd-calculator', [(inr(a), {'amt': a}) for a in (100000, 500000, 1000000)], [(f'{y} year' + ('s' if y > 1 else ''), {'yrs': y}) for y in (1, 3, 5, 10)], money, 'Deposit', 'Fixed deposit maturity amount at 7 percent a year')),
            ('note', 'Rates change with the bank, the term and your age. Put in the rate on your deposit receipt.')]),
        dict(id='payout', nav='Cumulative or payout', h2='Cumulative or Payout: Which FD Option?', blocks=[
            ('table', 'Cumulative fixed deposit compared with a payout fixed deposit', ['', 'Cumulative', 'Payout'], [
                ['Interest', 'Added to the deposit and paid at maturity', 'Paid out monthly, quarterly or yearly'],
                ['Compounding', 'Yes, interest earns interest', 'No, the principal stays the same'],
                ['Maturity amount', 'Higher', 'The principal only'],
                ['Suits', 'Growing a sum for a goal', 'A regular income']], True),
            ('note', 'This calculator shows the cumulative option, where interest compounds. A payout deposit pays you less in total because the interest you receive is not reinvested in the deposit.')]),
        dict(id='points', nav='Good to know', h2='Good to Know About Fixed Deposits', blocks=[
            ('features', [('lock', 'A fixed term', 'Breaking an FD early usually costs a part of the interest. Match the term to when you need the money.'),
                          ('newspaper', 'Tax on interest', 'Interest is added to your income and taxed at your rate. Banks may deduct tax at source above a limit.'),
                          ('tune', 'Rates differ', 'Banks and terms offer different rates, and many give senior citizens a little more.'),
                          ('show_chart', 'Inflation', 'If prices rise faster than your interest, your money buys less at maturity. Check with the ' + lk('inflation-calculator') + '.')])]),
    ],
    faqs=[
        ('How is FD interest calculated?', 'Most banks compound interest every quarter: A = P × (1 + r ÷ 4)^(4t). This calculator uses that method.'),
        ('Why does my bank show a different maturity amount?', 'Banks differ in how often they add interest (monthly, quarterly, yearly) and in how they count days. Use the bank’s own figure for the receipt; use this one to compare.'),
        ('Is the interest on an FD taxable?', 'Yes. It is added to your income and taxed at your slab rate. The result here is before tax.'),
        ('What happens if I break the FD early?', 'Banks usually pay a lower rate and may charge a penalty. Check your bank’s terms before you choose the term.'),
        ('Is an FD safer than a mutual fund?', 'An FD pays a known rate for a fixed term and a mutual fund’s value moves with markets, so they carry different risks. Deposits up to a limit are insured; check the current limit.'),
        ('What is the FD maturity formula?', 'For quarterly compounding, A = P × (1 + r ÷ 4)^(4t), where P is the deposit, r the yearly rate as a decimal and t the years. ₹1,00,000 at 7% for 5 years gives ' + inr(val('fd-calculator')) + '.'),
        ('Is TDS deducted on FD interest?', 'Banks deduct tax at source (TDS) when the interest on your deposits with them goes above a yearly limit set by the tax rules, and the limit is higher for senior citizens. A declaration can avoid it if your income is below the taxable limit. Rules change, so check with your bank.'),
        ('FD or RD: which is better?', 'An FD suits a sum you already have: you deposit once and the rate is fixed. An RD suits saving a fixed amount every month. Compare the maturity of each in the calculators with the rate your bank offers.'),
        ('Do senior citizens get a higher FD rate?', 'Many banks offer senior citizens an extra interest on fixed deposits. Enter the rate on your deposit receipt to get the exact figure.'),
        ('Can I get monthly interest on my FD?', 'Yes. Most banks offer a payout option that pays the interest monthly, quarterly or yearly instead of adding it to the deposit. The total you receive is lower than the cumulative option, which compounds.'),
        ('How is the penalty for breaking an FD early worked out?', 'Banks usually pay the rate for the period the money stayed in, less a penalty, and some do not allow a break at all. The penalty is in your bank’s terms, so check it before you open the deposit.'),
        ('Does the FD calculator show the return after tax?', 'No. It shows the interest and the maturity amount before tax. Interest is added to your income and taxed at your slab rate, so your return after tax is lower.'),
        ('Should I choose a cumulative or a payout FD?', 'Choose cumulative to let interest compound for a goal. Choose a payout option if you need the interest as regular income. The calculator shows the cumulative option, so a payout deposit returns less in total.'),
        ('What is the maximum term?', 'Most banks offer terms from a few days up to 10 years. This calculator covers 1 to 10 years.'),
    ])

# ================================================================ RD
_rd = E.first('rd-calculator')[1]
PAGES['rd-calculator'] = dict(
    title='RD Calculator: Recurring Deposit Maturity Amount | Indiabulls',
    desc='Free RD calculator: work out the maturity amount and interest on a recurring deposit. Enter the monthly deposit, interest rate and years, with a yearly chart.',
    h1='RD Calculator', tail='Recurring Deposit Maturity Amount',
    lead='A recurring deposit puts away a fixed amount every month at a fixed rate. See what it adds up to at maturity.',
    family=['fd-calculator', 'rd-calculator', 'compound-interest-calculator', 'simple-interest-calculator'],
    more=['fd-calculator', 'ppf-calculator', 'sip-calculator', 'inflation-calculator', 'goal-planning-calculator', 'sukanya-samriddhi-yojana-calculator'],
    cta='Start investing',
    note='Estimates only. Banks differ in their rates and in how they compound. Tax on interest is not included.',
    sections=[
        dict(id='what-is', nav='What is an RD calculator', h2='What Is an RD Calculator?', blocks=[
            ('p', 'A recurring deposit (RD) is a bank deposit where you put in a fixed amount every month for a fixed term at a fixed interest rate. An RD calculator shows what it comes to at maturity.'),
            ('p', 'Depositing ₹5,000 a month for 5 years at 7% gives <b>' + inr(_rd['head']) + '</b>: ' + inr(_rd['parts'][0]) + ' deposited and ' + inr(_rd['parts'][1]) + ' in interest.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the RD Calculator', blocks=[
            ('steps', [('Enter the monthly deposit', 'The amount you will put in each month.'), ('Set the interest rate', 'The yearly rate for the term.'),
                       ('Choose the term', 'The number of years, up to 10.'), ('Read the result', 'The total deposited, the interest, and the value at the end of each year.')])]),
        dict(id='formula', nav='How it is worked out', h2='RD Interest Formula: How the Maturity Amount Is Calculated', blocks=[
            ('p', 'Banks compound an RD every quarter. Each monthly deposit earns interest for the months it stays in, at the quarterly-compounded rate:'),
            ('formula', 'A = Σ D × (1 + r ÷ 4)<sup>(months remaining ÷ 3)</sup>'),
            ('ul', ['<b>D</b> is the monthly deposit.', '<b>r</b> is the yearly interest rate as a decimal.', '<b>Σ</b> adds the result for every monthly deposit.']),
            ('p', 'The first deposit earns for all 60 months of a 5-year RD and the last for one, so the earlier deposits earn the most.')]),
        dict(id='returns-table', nav='Maturity table', h2='Maturity Amount at 7% a Year', blocks=[
            ('matrix', matrix('rd-calculator', [(inr(a) + ' a month', {'amt': a}) for a in (1000, 5000, 10000, 25000)], [(f'{y} year' + ('s' if y > 1 else ''), {'yrs': y}) for y in (1, 3, 5, 10)], money, 'Deposit', 'Recurring deposit maturity amount at 7 percent a year')),
            ('note', 'Use the rate your bank gives for the term you pick.')]),
        dict(id='compare', nav='RD, FD or SIP', h2='RD vs FD vs SIP: What Fits You?', blocks=[
            ('cards3', [('calendar_month', 'Recurring deposit', 'Invest a fixed amount every month at a rate fixed when you start. Suits a short goal and a saving habit.'),
                        ('lock', 'Fixed deposit', 'Invest one amount, once, at a rate fixed when you start. Suits a sum you already have.'),
                        ('show_chart', 'Mutual fund SIP', 'Invest a fixed amount every month. The return is market-linked and not guaranteed. Suits a long goal and a higher risk appetite.')]),
            ('note', 'A recurring deposit builds the habit of saving a fixed amount. For a goal many years away, compare it with the ' + lk('sip-calculator') + ' to see what a market-linked plan could add, keeping in mind that it can also fall.')]),
        dict(id='points', nav='Good to know', h2='Good to Know About Recurring Deposits', blocks=[
            ('features', [('calendar_month', 'It builds a habit', 'The deposit leaves your account every month, like a SIP, so you save before you spend.'),
                          ('lock', 'Missing a deposit', 'Banks usually charge a small fee for a missed instalment, and several misses can close the RD.'),
                          ('newspaper', 'Tax on interest', 'The interest is added to your income and taxed at your rate.'),
                          ('check_circle', 'A fixed rate', 'The rate is fixed for the term, so the maturity amount is known when you start.')])]),
    ],
    faqs=[
        ('How is RD interest calculated?', 'Each monthly deposit earns interest for the months it stays in, compounded every quarter. The calculator adds up the result of every deposit.'),
        ('What is the difference between an RD and an FD?', 'An FD takes the whole amount once; an RD takes a fixed amount every month. An RD suits someone saving from income, an FD someone with a sum ready.'),
        ('Is RD interest taxable?', 'Yes. It is added to your income and taxed at your slab rate. The calculator’s result is before tax.'),
        ('What if I miss a monthly deposit?', 'Most banks charge a small penalty per missed deposit. Check your bank’s terms.'),
        ('Can I close an RD early (premature closure)?', 'Usually, with a lower rate and sometimes a penalty. Check before you start.'),
        ('What is the RD maturity formula?', 'Each monthly deposit earns interest for the months it stays in, compounded quarterly, and the maturity amount is all the deposits plus their interest. The calculator adds each deposit compounded at the quarterly rate. ₹5,000 a month for 5 years at 7% gives ' + inr(val('rd-calculator')) + '.'),
        ('Is TDS deducted on RD interest?', 'Banks deduct tax at source (TDS) when the interest on your deposits with them goes above a yearly limit set by the tax rules. The limit is higher for senior citizens. Check the current limit with your bank.'),
        ('What are the minimum and maximum tenures of an RD?', 'They depend on the bank. Many offer terms from a few months up to ten years, and the minimum monthly deposit is usually small. The calculator covers 1 to 10 years; check your bank’s terms.'),
        ('Is an RD better than a SIP?', 'They carry different risks. An RD has a fixed, known rate; a SIP’s value moves with markets and has no fixed rate. Compare on the ' + lk('sip-calculator') + '.'),
    ])

# ================================================================ PPF
_pp = E.first('ppf-calculator')[1]
PAGES['ppf-calculator'] = dict(
    title='PPF Calculator: Maturity Amount and Interest | Indiabulls',
    desc='Free PPF calculator: see the maturity amount and interest on a Public Provident Fund account from your yearly deposit, rate and years, with a yearly chart.',
    h1='PPF Calculator', tail='Maturity Amount and Interest',
    lead='A Public Provident Fund account is a 15-year, government-backed saving scheme. Enter your yearly deposit to see what it builds.',
    family=['ppf-calculator', 'epf-calculator', 'nps-calculator', 'sukanya-samriddhi-yojana-calculator'],
    more=['fd-calculator', 'rd-calculator', 'epf-calculator', 'nps-calculator', 'sukanya-samriddhi-yojana-calculator', 'retirement-calculator'],
    cta='Start investing',
    note='Estimates only. The PPF interest rate is set by the Government and can change every quarter. Check the current rate before you rely on this figure.',
    sections=[
        dict(id='what-is', nav='What is a PPF calculator', h2='What Is a PPF Calculator?', blocks=[
            ('p', 'The Public Provident Fund (PPF) is a long-term saving scheme run by the Government of India. A PPF calculator shows what your yearly deposits could grow to, with the interest added each year.'),
            ('p', 'Depositing the maximum ₹1.5 lakh a year for 15 years at 7.1% gives <b>' + inr(_pp['head']) + '</b>, of which ' + inr(_pp['parts'][0]) + ' is your deposits and ' + inr(_pp['parts'][1]) + ' is interest.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the PPF Calculator', blocks=[
            ('steps', [('Enter the yearly deposit', 'From ₹500 to ₹1.5 lakh a year.'), ('Check the interest rate', 'The calculator starts at 7.1%. Change it to the current rate.'),
                       ('Choose the period', 'The account runs for 15 years and can be extended in blocks of five.'), ('Read the result', 'The deposits, the interest, and the balance at the end of each year.')])]),
        dict(id='formula', nav='How it is worked out', h2='PPF Interest Formula: How the Maturity Amount Is Calculated', blocks=[
            ('p', 'The calculator assumes one deposit at the start of each year and interest added once a year:'),
            ('formula', 'B<sub>y</sub> = ( B<sub>y−1</sub> + D ) × (1 + r)'),
            ('ul', ['<b>B</b> is the balance at the end of year <i>y</i>, starting from zero.', '<b>D</b> is the yearly deposit.', '<b>r</b> is the yearly interest rate as a decimal.']),
            ('p', 'In practice, PPF interest is worked out monthly on the lowest balance between the 5th and the end of the month and credited at year end. A deposit made by the 5th of April earns for the whole year, which is what this calculator assumes.')]),
        dict(id='returns-table', nav='Maturity table', h2='PPF Maturity at 7.1% a Year', blocks=[
            ('matrix', matrix('ppf-calculator', [(inr(a) + ' a year', {'amt': a}) for a in (50000, 100000, 150000)], [(f'{y} years', {'yrs': y}) for y in (15, 20, 25, 30)], money, 'Deposit', 'PPF maturity amount at 7.1 percent a year')),
            ('note', 'The Government sets the rate and may change it. The table uses a constant 7.1% for illustration.')]),
        dict(id='rules', nav='PPF at a glance', h2='PPF Rules at a Glance', blocks=[
            ('table', 'Public Provident Fund rules at a glance', ['', 'Rule'], [
                ['Who can open one', 'A resident individual, in their own name'],
                ['Term', '15 years, which can be extended in blocks of five years'],
                ['Yearly deposit', '₹500 to ₹1.5 lakh in a financial year'],
                ['Interest', 'Set by the Government, compounded yearly and credited at the end of the financial year'],
                ['Part withdrawal', 'Allowed in part after the sixth year']], True),
            ('note', 'Rules and the interest rate are set by the Government and can change. Check the current rules before you invest.')]),
        dict(id='points', nav='Good to know', h2='Good to Know About PPF', blocks=[
            ('features', [('lock', 'A 15-year lock-in', 'You can withdraw in part after the sixth year, and the account matures in 15 years. It can be extended in blocks of five.'),
                          ('apartment', 'A government scheme', 'PPF is backed by the Government of India, so the interest is not market-linked.'),
                          ('newspaper', 'Tax treatment', 'Under current rules the deposit qualifies for a deduction in the old tax regime and the interest and maturity are exempt. Rules can change.'),
                          ('info', 'A limit', 'You can deposit from ₹500 up to ₹1.5 lakh in a financial year, across all your PPF accounts.')])]),
    ],
    faqs=[
        ('What is the PPF interest rate?', 'The Government notifies the rate, and it can change every quarter. The calculator starts at 7.1%; change it to the current rate.'),
        ('How long is the PPF lock-in?', 'The account matures after 15 years. You can extend it in blocks of five years, with or without further deposits.'),
        ('What is the maximum deposit in a year?', '₹1.5 lakh in a financial year, across all your PPF accounts. The minimum is ₹500.'),
        ('When should I deposit to earn the most interest?', 'By the 5th of April for the full year, or by the 5th of each month if you pay monthly, because interest is counted on the lowest balance between the 5th and month end.'),
        ('Is PPF interest taxable?', 'Under current rules the interest and the maturity amount are exempt from tax. Rules can change, so check.'),
        ('How is PPF interest calculated?', 'The Government sets the rate. Interest is worked out each month on the lowest balance between the 5th and the end of the month and credited at the end of the financial year. This calculator simplifies it: a deposit at the start of each year, compounded yearly.'),
        ('Can I extend my PPF account after 15 years?', 'Yes, in blocks of five years. You can keep depositing or leave the balance to earn interest. Check the current rules and forms with your bank or post office.'),
        ('Is PPF better than an FD?', 'PPF has a 15-year term and a rate set by the Government, with a yearly deposit limit. An FD has a shorter, fixed term and a rate set by the bank. PPF suits long-term saving, an FD a shorter goal. Compare the two in the calculators with current rates.'),
        ('Can I transfer my PPF account to another bank or post office?', 'Yes. You can ask to move the account between a bank and a post office, or between branches, and keep the original opening date. Ask your bank or post office for the form.'),
        ('How accurate is a PPF calculator?', 'It is exact for a fixed rate and a yearly deposit at the start of the year. The Government can change the rate every quarter, and a deposit made later in the year earns less, so the real figure can differ.'),
        ('Are the EPF and PPF calculators the same?', 'No. PPF is a scheme anyone can open with a yearly limit. EPF is tied to a salaried job, with the employee and the employer contributing a share of pay. The rates and rules differ.'),
        ('Can I withdraw before 15 years?', 'You can make a partial withdrawal from the seventh financial year, within the scheme’s limits, and close the account early only in specified cases. Check the scheme rules.'),
    ])

# ================================================================ EMI
_em = E.first('emi-calculator')[1]
PAGES['emi-calculator'] = dict(
    title='EMI Calculator: Loan EMI, Interest and Schedule | Indiabulls',
    desc='Free EMI calculator: find the monthly EMI, total interest and total payment on a loan, with a year-by-year schedule. Enter the amount, rate and tenure.',
    h1='EMI Calculator', tail='Monthly Loan Instalment',
    lead='Work out your monthly instalment, the interest you will pay and the total cost of a loan before you borrow.',
    family=['emi-calculator', 'home-loan-emi-calculator', 'car-loan-emi-calculator', 'personal-loan-emi-calculator'],
    more=['home-loan-emi-calculator', 'car-loan-emi-calculator', 'personal-loan-emi-calculator', 'sip-calculator', 'fd-calculator', 'income-tax-calculator'],
    cta='Start investing',
    note='Estimates only. Your lender’s EMI can differ because of fees, the day the loan starts and how it rounds. The rate is your assumption.',
    sections=[
        dict(id='what-is', nav='What is an EMI calculator', h2='What Is an EMI Calculator?', blocks=[
            ('p', 'An equated monthly instalment (EMI) is the fixed amount you pay your lender every month until a loan is repaid. An EMI calculator works it out from the loan amount, the interest rate and the tenure, and shows the interest you pay over the life of the loan.'),
            ('p', 'A ₹25 lakh loan over 20 years at 9% has an EMI of <b>' + inr(_em['head']) + '</b>. You repay ' + inr(_em['sum']) + ' in all, of which ' + inr(_em['parts'][1]) + ' is interest, more than the amount borrowed.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the EMI Calculator', blocks=[
            ('steps', [('Enter the loan amount', 'The principal you plan to borrow.'), ('Set the interest rate', 'The yearly rate the lender quotes.'),
                       ('Choose the tenure', 'The number of years you will take to repay it.'), ('Read the result', 'The monthly EMI, the interest, the total payment and, for each year, how much of your payments went to principal and interest.')])]),
        dict(id='formula', nav='Formula', h2='EMI Formula: How a Loan EMI Is Calculated', blocks=[
            ('p', 'Loans use a reducing balance: each month interest is charged only on what is still owed.'),
            ('formula', 'EMI = P × i × (1 + i)<sup>n</sup> ÷ [ (1 + i)<sup>n</sup> − 1 ]'),
            ('ul', ['<b>P</b> is the loan amount.', '<b>i</b> is the monthly interest rate: the yearly rate ÷ 12 ÷ 100.', '<b>n</b> is the number of monthly instalments.']),
            ('p', 'Worked out: P = ₹25,00,000, i = 0.75%, n = 240 gives an EMI of <b>' + inr(_em['head']) + '</b>. In the first years most of each EMI is interest; over time the share that repays principal grows.')]),
        dict(id='returns-table', nav='EMI table', h2='EMI for a 20-Year Loan', blocks=[
            ('matrix', matrix('emi-calculator', [(inr(a), {'amt': a}) for a in (1000000, 2500000, 5000000, 10000000)], [(f'{r}%', {'rate': r}) for r in (8, 9, 10, 11)], money, 'Loan amount', 'Monthly EMI on a 20 year loan at different interest rates')),
            ('note', 'A small difference in rate matters over a long tenure. Compare lenders on the total interest, not just the EMI.')]),
        dict(id='tenure', nav='Tenure and interest', h2='How the Tenure Changes the Total Interest', blocks=[
            ('p', 'For a ₹25 lakh loan at 9% a year, a longer tenure lowers the EMI but raises the interest you pay in all:'),
            ('table', 'EMI, total interest and total payment for a 25 lakh rupee loan at 9 percent for different tenures', ['Tenure', 'Monthly EMI', 'Total interest', 'Total payment'],
             [[f'{y} years'] + [inr(_r['head']), inr(_r['parts'][1]), inr(_r['sum'])] for y in (10, 15, 20, 25, 30) for _r in [E.run(SPECS['emi-calculator'], dict(amt=2500000, rate=9, yrs=y))]], False),
            ('note', 'Going from 20 to 30 years lowers the EMI a little but adds a large amount of interest. Choose the shortest tenure whose EMI you can pay comfortably.')]),
        dict(id='points', nav='Ways to lower the cost', h2='How to Reduce Your EMI and the Interest You Pay', blocks=[
            ('features', [('schedule', 'A shorter tenure', 'A shorter loan has a higher EMI but far less total interest. Move the tenure slider and watch the interest.'),
                          ('account_balance_wallet', 'A larger down payment', 'Borrowing less cuts the interest in proportion.'),
                          ('check_circle', 'Part-prepayment', 'Paying extra when you can cuts the principal early, so interest is charged on less for the rest of the loan.'),
                          ('tune', 'A lower rate', 'Compare offers, and ask whether a lower rate is available if your credit profile improves.')])]),
    ],
    faqs=[
        ('How is EMI calculated?', 'EMI = P × i × (1 + i)^n ÷ [(1 + i)^n − 1], where P is the loan, i is the monthly rate and n is the number of months.'),
        ('Why is most of my early EMI interest?', 'Interest is charged on the outstanding balance, which is largest at the start. As the balance falls, the interest share falls and the principal share rises.'),
        ('Does a longer tenure lower my cost?', 'It lowers the EMI but raises the total interest, often by a lot. A shorter tenure costs less in all if you can afford the EMI.'),
        ('Does the calculator include processing fees?', 'No. It covers only the principal and the interest. Add fees and charges from your loan offer.'),
        ('Can I use it for a home, car or personal loan?', 'Yes. The arithmetic is the same for any reducing-balance loan; enter that loan’s amount, rate and tenure.'),
        ('What is an amortisation schedule?', 'It is a table that shows, for each period, how much of your EMI repays the loan and how much is interest, and the balance left. The chart and the year-by-year table under the calculator show it for each year.'),
        ('How much is the EMI on a ₹50 lakh loan?', 'At 9% a year for 20 years, the EMI on ₹50 lakh is ' + inr(val('emi-calculator', amt=5000000, rate=9, yrs=20)) + ', and the interest over the loan is ' + inr(E.run(SPECS['emi-calculator'], dict(amt=5000000, rate=9, yrs=20))['parts'][1]) + '. Rates differ by lender, so enter yours.'),
        ('How do I calculate the EMI of a car loan or a personal loan?', 'The formula is the same: EMI = P × r × (1 + r)^n ÷ ((1 + r)^n − 1), where P is the loan, r the monthly rate and n the months. Enter the loan amount, the rate and the tenure above.'),
        ('What happens if I miss or delay an EMI?', 'The lender can charge a late fee and a penal interest, and a late payment can lower your credit score. Several misses can lead to action on the loan. Contact the lender early if you expect trouble.'),
        ('What hidden charges can come with a loan?', 'Look for the processing fee, a charge for repaying early or closing the loan, late payment charges, document and valuation charges, and any insurance added to the loan. The EMI calculator does not include them.'),
        ('Can the EMI change during the loan?', 'On a fixed-rate loan the EMI stays the same. On a floating-rate loan the lender changes the rate when its benchmark moves, and either your EMI or your tenure changes. Put the new rate into the calculator to see the effect.'),
        ('Is the interest on an EMI tax deductible?', 'Interest and principal on a home loan can qualify for deductions under the old tax regime, within limits. Other loans usually do not, unless used for a specific purpose. Check the current rules.'),
        ('How can I reduce my EMI?', 'Choose a longer tenure, borrow less, or ask your lender to lower the rate. A longer tenure lowers the EMI but raises the total interest, so check both in the calculator. Prepaying part of the loan cuts the interest, and you can then keep the EMI or shorten the tenure.'),
        ('What if my rate is floating?', 'The EMI or the tenure changes when the lender changes the rate. Try the calculator with a higher rate to see how much room you have.'),
    ])

# ================================================================ CAGR
_cg = E.first('cagr-calculator')[1]
PAGES['cagr-calculator'] = dict(
    title='CAGR Calculator: Compound Annual Growth Rate | Indiabulls',
    desc='Free CAGR calculator: find the compound annual growth rate of a stock, mutual fund or any investment from its initial value, final value and years.',
    h1='CAGR Calculator', tail='Compound Annual Growth Rate',
    lead='CAGR is the steady yearly rate at which an investment would have to grow to get from its starting value to its final value.',
    family=['sip-calculator', 'step-up-sip-calculator', 'lumpsum-calculator', 'swp-calculator', 'cagr-calculator'],
    more=['sip-calculator', 'lumpsum-calculator', 'inflation-calculator', 'fd-calculator', 'stock-average-calculator', 'goal-planning-calculator'],
    cta='Start investing',
    note='CAGR smooths growth into a single rate. The path between the two values can be very different from a straight line.',
    sections=[
        dict(id='what-is', nav='What is CAGR', h2='What Is a CAGR Calculator?', blocks=[
            ('p', 'The compound annual growth rate (CAGR) is the yearly rate that would take an investment from its starting value to its final value if it grew by the same percentage every year. It makes investments held for different lengths of time easy to compare.'),
            ('p', 'If ₹1,00,000 became ₹2,00,000 in 5 years, the CAGR is <b>' + f'{_cg["head"]:.2f}' + '%</b>, not 20% (which is the total gain of 100% divided by 5). Growth builds on growth, so the yearly rate is lower than the simple average.'),
            ('note', 'CAGR describes the past. It ignores the ups and downs along the way and does not predict what comes next.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the CAGR Calculator', blocks=[
            ('steps', [('Enter the initial value', 'What the investment was worth at the start.'), ('Enter the final value', 'What it is worth at the end.'),
                       ('Set the period', 'The number of years between the two.'), ('Read the result', 'The CAGR, the gain, and the value for each year if it grew at that steady rate.')])]),
        dict(id='formula', nav='Formula', h2='CAGR Formula: How to Calculate CAGR', blocks=[
            ('formula', 'CAGR = ( Final value ÷ Initial value )<sup>1 ÷ years</sup> − 1'),
            ('p', 'Worked out: (2,00,000 ÷ 1,00,000)<sup>1/5</sup> − 1 = 1.1487 − 1 = <b>' + f'{_cg["head"]:.2f}' + '%</b> a year.'),
            ('p', 'CAGR suits a single investment with no money added or taken out. If you invest regularly, as in a SIP, the money was invested for different lengths of time, and XIRR is the better measure.')]),
        dict(id='returns-table', nav='Doubling table', h2='How Fast Money Grows at Different Rates', blocks=[
            ('table', 'Time to double, and the value of ₹1 lakh after 10 years, at different CAGRs', ['CAGR', 'To double', 'After 10 years'],
             [[f'{c}%', f'{math.log(2) / math.log(1 + c / 100):.1f} years', inr(1e5 * (1 + c / 100) ** 10)] for c in (6, 8, 10, 12, 15, 20)], False),
            ('note', 'A quick rule of thumb: divide 72 by the rate to estimate the years to double. At 12%, 72 ÷ 12 = 6 years; the exact figure is 6.1.')]),
        dict(id='examples', nav='CAGR examples', h2='CAGR for Common Start and End Values', blocks=[
            ('p', 'The yearly growth rate when ₹1 lakh grows to each of these values over 3, 5 and 10 years:'),
            ('table', 'CAGR when one lakh rupees grows to different values over different periods', ['₹1 lakh grows to'] + [f'{y} years' for y in (3, 5, 10)],
             [[inr(f * 1e5)] + [E.pct(E.run(SPECS['cagr-calculator'], dict(amt=1e5, fin=f * 1e5, yrs=y))['head']) for y in (3, 5, 10)] for f in (1.5, 2, 3, 5, 10)], False),
            ('note', 'The same final value is a much lower yearly rate over a longer period. That is why a return should always be quoted with its period.')]),
        dict(id='compare', nav='CAGR vs other measures', h2='CAGR vs Absolute Return vs XIRR', blocks=[
            ('cards3', [('bar_chart', 'Absolute return', 'The total gain, with no sense of time. A quick look at how much an investment has gained.'),
                        ('show_chart', 'CAGR', 'The steady yearly rate between two values. Suits a one-time investment, a fund or an index over a period.'),
                        ('monitoring', 'XIRR', 'The yearly rate across several dated cash flows. Suits a SIP or any investment with several deposits and withdrawals.')])]),
    ],
    faqs=[
        ('What is CAGR?', 'The compound annual growth rate: the steady yearly rate that links a starting value to a final value over a number of years.'),
        ('How is CAGR different from absolute return?', 'Absolute return is the total gain as a percentage and ignores time. CAGR spreads that gain over the years, so you can compare investments held for different periods.'),
        ('What is a negative CAGR?', 'Yes. If the final value is lower than the initial value, the CAGR is negative: the steady yearly fall that would produce the loss.'),
        ('Can I use CAGR for a SIP?', 'Not accurately. A SIP adds money at different dates, so each instalment is invested for a different time. XIRR measures that.'),
        ('Does CAGR show the risk?', 'No. Two investments with the same CAGR can have very different ups and downs on the way.'),
        ('How do I calculate the CAGR of a mutual fund?', 'Take the fund’s value at the start and at the end of the period and use CAGR = (end ÷ start)^(1 ÷ years) − 1. It suits a one-time investment. For a SIP, which adds money at different dates, use XIRR.'),
        ('How do I calculate the CAGR of a stock?', 'Use the price at the start and the end and the number of years. The result ignores dividends unless you add them to the final value, so it can understate what you earned.'),
        ('How long will it take to double my money?', 'A quick check is the rule of 72: divide 72 by the yearly return. At 12% it is about 6 years. It is a quick check, not exact; the table above has the exact figures.'),
        ('What is the difference between CAGR and XIRR?', 'CAGR links two values over a period and suits a one-time investment. XIRR works with several dated cash flows, so it suits a SIP or an investment you add to or withdraw from.'),
        ('Can CAGR be worked out monthly or quarterly?', 'CAGR is a yearly rate, and this calculator takes whole years from 1 to 40. For a shorter period, use (end ÷ start)^(1 ÷ years) − 1 with the years as a fraction, such as 0.5 for six months. Over a short period the yearly figure can look very large, so read it with care.'),
        ('How can I use CAGR to set a financial goal?', 'Work backwards: enter the amount you have, the amount you want and the years you have, and the calculator shows the yearly rate you need. If it is higher than you can reasonably expect, raise the amount you invest or give it more time.'),
        ('What is a good CAGR?', 'It depends on the asset, the period and your goal. Compare with a suitable benchmark and with inflation rather than with a fixed number.'),
    ])


# ---------------------------------------------------------------- the second set of pages, one module for each group (each defines PAGES)
import importlib
for _m in ('calc_content_loans', 'calc_content_basics', 'calc_content_plans', 'calc_content_tax', 'calc_content_income', 'calc_content_trade', 'calc_content_returns', 'calc_content_growth', 'calc_content_schemes', 'calc_content_salary', 'calc_content_trading', 'calc_content_optval', 'calc_content_possize'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), _m + '.py')):
        PAGES.update(importlib.import_module(_m).PAGES)


def icon_name(slug):
    """A calculator's icon, the one its card on the hub shows; a bank's or fund house's page takes the icon of its kind."""
    kinds = (('sip-calculator', 'calendar_month'), ('fd-calculator', 'lock'), ('rd-calculator', 'event'), ('ppf-calculator', 'shield'))
    return ICON.get(slug) or next((v for end, v in kinds if slug.endswith(end)), 'bar_chart')


def list_name(slug, label):
    """The tile and name of a row in a side list of calculators: a bank's or a fund house's logo, else the calculator's icon."""
    if LG.symbol(label): return LG.named(label, label)
    icon = icon_name(slug).replace('_', '-')
    return (f'<span class="ds-table-name"><span class="ds-avatar ds-avatar--sm" aria-hidden="true"><i class="ds-icon ds-icon--sm ds-icon--{icon}"></i></span>'
            f'<span>{label}</span></span>')
