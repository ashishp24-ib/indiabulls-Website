"""The collection pages: lists chosen by a stated rule from mf_all.json, built from the same blocks as the category pages.
Run: python3 src/mf_category.py"""
import json, os, re

import mf_category as C
import mf_content as T
import mf_extra as X
import mf_faqs as Q
import mf_pages as P
from mf_category import MF, S, YEAR, features, points, section, text_table

SIP_FILE = os.path.join(C.ROOT, 'src', 'mf_sip.json')     # {code: smallest monthly SIP in rupees}
SIP_MIN = {int(k): v for k, v in json.load(open(SIP_FILE)).items()} if os.path.exists(SIP_FILE) else {}
BIG = 1000      # ₹ crore: a list of "best" funds leaves out very small schemes
BASE = '/mutual-funds/'


def pool(*slugs):
    """The schemes of some category pages, each once."""
    pages = {p['slug']: p for p in T.PAGES}
    out = {}
    for s in slugs:
        for f in P.schemes(pages[s]):
            if 'ETF' not in f['cat']:
                out[f['code']] = f
    return list(out.values())


DIVERSIFIED = ['flexi-cap-funds', 'large-cap-funds', 'mid-cap-funds', 'small-cap-funds', 'large-and-midcap-funds', 'multi-cap-funds', 'elss-funds']
BROAD = DIVERSIFIED + ['value-funds', 'focused-funds', 'aggressive-funds', 'dynamic-asset-allocation-funds', 'multi-asset-allocation-funds']


def index_funds():
    """Share index funds (the index page is written by hand, so it has no entry in mf_content)."""
    return [f for f in P.ALL if 'Index Fund' in f['cat'] and not re.search(r'debt|hybrid|income|gilt|sdl|bond|g-sec|nasdaq|s&p 500|hang seng|overseas|global|world', f['cat'] + ' ' + f['name'], re.I)]


def big(rows):
    return [f for f in rows if f['size'] is not None and f['size'] >= BIG]


def top(rows, key, n=P.SHOWN):
    return sorted((f for f in rows if f[key] is not None), key=lambda f: -f[key])[:n]


def by_risk(levels):
    return top(big([f for f in P.ALL if f['risk'] in levels and 'ETF' not in f['cat']]), 'r3')


def nifty50():
    rows = [f for f in P.ALL if re.search(r'nifty (50 )?index|nifty 50 (plan|index)|index fund - nifty 50', f['name'], re.I)
            and not re.search(r'next|equal|value|etf|\b500\b|bank|midcap|smallcap', f['name'], re.I)]
    return sorted(rows, key=lambda f: (f['expense'] is None, f['expense'] or 0))[:P.SHOWN]


def beginners():
    out = []
    groups = [pool('large-cap-funds'), nifty50(), pool('flexi-cap-funds'), pool('aggressive-funds'), pool('dynamic-asset-allocation-funds'),
              [f for f in P.ALL if 'Liquid Fund' in f['cat']]]
    for g in groups:
        out += sorted((f for f in g if f['size'] is not None), key=lambda f: -f['size'])[:4]
    return out


def small_sip():
    rows = [f for f in big(pool(*DIVERSIFIED, 'aggressive-funds', 'dynamic-asset-allocation-funds') + index_funds()) if SIP_MIN.get(f['code']) is not None and SIP_MIN[f['code']] <= 500]
    return top(rows, 'r3', 40)


def momentum():
    return sorted((f for f in P.ALL if 'momentum' in f['name'].lower() and 'ETF' not in f['cat']), key=lambda f: (-(f['size'] or 0), f['name']))[:P.SHOWN]


PAGES = []


def add(path, name, h1, title, lead, rule, rows, what, who, choose, risks, faq, tax='mixed', kind=None, mixed=False):
    PAGES.append(dict(path=BASE + path, name=name, h1=h1, title=title, lead=lead, rule=rule, rows=rows, what=what, who=who, choose=choose, risks=risks, faq=faq, tax=tax, kind=kind, mixed=mixed))


add('best-mutual-funds', 'Best mutual funds', 'Best Mutual Funds to Invest', f'Best Mutual Funds to Invest in India {YEAR} | Indiabulls',
    'Diversified equity and hybrid funds with the highest 3 year returns.',
    f'Direct plan schemes from diversified equity and hybrid categories with at least ₹{BIG:,} crore, ranked by 3 year return. Sector, theme and very small funds are left out.',
    lambda: top(big(pool(*BROAD)), 'r3'),
    'There is no single best mutual fund for everyone. The right one depends on your goal, the years you have and the fall you can sit through. This list is a starting point: large, diversified funds that have done well over 3 years.',
    [('Goals 5 years or more', 'Equity and hybrid funds need time to recover from falls.'), ('Building a core portfolio', 'Two or three funds from different categories are usually enough.'), ('Monthly investors', 'A SIP spreads purchases across high and low prices.')],
    [('Category first', 'Compare a fund with others in its own category.'), ('More than one period', 'Look at 1, 3 and 5 years together.'), ('Cost', 'A lower expense ratio leaves more of the return with you.')],
    [('Past returns', 'today’s leader can trail for years.'), ('Market risk', 'equity funds can fall sharply in a short time.'), ('Overlap', 'similar funds often hold the same shares.')],
    [('How many mutual funds should I hold?', 'Three to five funds with different styles are enough for most investors. More funds often repeat the same holdings.'),
     ('Which mutual fund is best for long term?', 'For ten years or more, diversified equity funds such as flexi cap, large and mid cap or index funds are common choices. Returns are not assured.')])

add('best-sip-funds', 'Best SIP funds', 'Best SIP Mutual Funds', f'Best SIP Plans to Invest in India {YEAR} | Indiabulls',
    'Large diversified equity funds for a monthly SIP, chosen by 5 year return.',
    f'Direct plan schemes from diversified equity and index categories with at least ₹{BIG:,} crore, chosen by 5 year return. The returns shown are for a one-time investment, not a SIP.',
    lambda: top(big(pool(*DIVERSIFIED) + index_funds()), 'r5'),
    'A SIP is a way of investing a fixed amount every month; it is not a kind of fund. Funds suited to a long SIP are diversified equity funds that you can hold through more than one market fall.',
    [('Salaried investors', 'The amount leaves your account on a set day each month.'), ('Long goals', 'Seven years or more gives a SIP time to work.'), ('Those who dislike timing', 'You buy at many prices instead of guessing the low.')],
    [('A period you can keep', 'Choose an amount you can continue in a bad year.'), ('Steadiness', 'Check how the fund did when the market fell.'), ('Exit load and lock-in', 'Each instalment has its own holding period.')],
    [('No assured return', 'a SIP does not protect against loss.'), ('Stopping in a fall', 'pausing when prices are low undoes much of the benefit.')],
    [('What is the minimum SIP amount?', 'It differs by scheme. Many accept ₹500 a month and some ₹100.'),
     ('Can I stop a SIP at any time?', 'Yes, you can pause or cancel a SIP. Units already bought stay invested; ELSS units remain locked for 3 years each.')])

add('index-funds/nifty-50-index-funds', 'Nifty 50 index funds', 'Best Nifty 50 Index Funds', f'Best Nifty 50 Index Funds in India {YEAR} | Indiabulls',
    'Funds that hold the 50 companies of the Nifty 50, listed from the lowest cost.',
    'Direct plan index funds that track the Nifty 50, listed from the lowest expense ratio. Funds on the same index earn nearly the same return, so cost matters most.',
    nifty50,
    'A Nifty 50 index fund holds the 50 companies of the index in the same weights. It does not try to beat the market; it aims to match it at a low cost.',
    [('First-time equity investors', 'One fund gives you 50 large companies.'), ('Long-term savers', 'Five years or more.'), ('Cost-conscious investors', 'Index funds usually charge far less than active funds.')],
    [('Expense ratio', 'The gap between funds on one index is mostly cost.'), ('Tracking error', 'A lower figure means the fund follows the index more closely.'), ('Fund size', 'A larger fund can manage inflows and outflows with less drift.')],
    [('Market falls', 'the fund falls whenever the Nifty 50 does.'), ('Concentration', 'a few large companies carry much of the index.')],
    [('Which Nifty 50 index fund is best?', 'They hold the same shares, so compare expense ratio and tracking error rather than past return.'),
     ('Is a Nifty 50 index fund better than a Nifty 50 ETF?', 'An index fund is bought at the day’s NAV without a Demat account. An ETF trades on the exchange and needs one.')], tax='equity')

add('sip-from-500', 'Small SIP funds', 'Best SIP Plans from ₹500', f'Best SIP Plans from ₹500 a Month {YEAR} | Indiabulls',
    'Large funds you can start with a monthly SIP of ₹500 or less.',
    f'Direct plan equity, index and hybrid schemes with at least ₹{BIG:,} crore that accept a monthly SIP of ₹500 or less, chosen by 3 year return.',
    small_sip,
    'Many schemes let you start a SIP with ₹500 a month, and some with ₹100. A small start builds the habit; you can raise the amount as your income grows.',
    [('Students and first jobs', 'Begin with what you can spare.'), ('Testing the water', 'See how a fund moves before adding more.'), ('Several small goals', 'A separate SIP for each goal keeps them clear.')],
    [('Minimum amount', 'It is set by the scheme and can change.'), ('Step-up SIP', 'Raising the amount each year grows the total far faster.'), ('Category', 'The low minimum does not make a fund low risk.')],
    [('Small amounts grow slowly', '₹500 a month will not meet a large goal by itself.'), ('Market risk', 'the value can be below what you put in.')],
    [('Can I start a SIP with ₹100?', 'Some schemes allow it. Use the filter above the list to see them.'),
     ('Which is the best SIP plan for ₹500 per month?', 'Choose by category and time horizon first. A diversified equity or index fund suits a goal five years or more away.')])

add('mutual-funds-for-beginners', 'Mutual funds for beginners', 'Best Mutual Funds for Beginners', f'Best Mutual Funds for Beginners {YEAR} | Indiabulls',
    'Large funds from six simple categories that suit a first investment.',
    'The four largest direct plan schemes in each of six categories: large cap, Nifty 50 index, flexi cap, aggressive hybrid, dynamic asset allocation and liquid.',
    beginners,
    'A first fund should be easy to understand and easy to stay with. Start by deciding when you will need the money, then pick a category, then a fund.',
    [('Money needed within a year', 'A liquid fund.'), ('Three to five years', 'A dynamic asset allocation or aggressive hybrid fund.'), ('Five years or more', 'A large cap, index or flexi cap fund.')],
    [('One fund to begin', 'Add more only when you know why.'), ('Direct plan', 'It costs less than the regular plan of the same scheme.'), ('Emergency money first', 'Keep a few months of expenses aside before investing.')],
    [('Falls are normal', 'equity funds can lose value for a year or more.'), ('Chasing returns', 'last year’s top fund is often not this year’s.')],
    [('How do I start investing in mutual funds?', 'Open an account, complete KYC with PAN and Aadhaar, choose a fund and invest once or by SIP.'),
     ('How much should a beginner invest?', 'Any amount you can continue. Many start with ₹500 or ₹1,000 a month.')], mixed=True)

for path, word, levels, lead, years, fall, kinds in [
        ('low-risk-funds', 'Low Risk', ('Low Risk', 'Low to Moderate Risk'), 'Funds rated low or low to moderate risk, for money you may need soon.', 'a few days to two years', 'small but possible', 'overnight, liquid, money market and short-term debt funds'),
        ('moderate-risk-funds', 'Moderate Risk', ('Moderate Risk', 'Moderately High Risk'), 'Funds rated moderate or moderately high risk, between debt and equity.', 'two to five years', 'moderate', 'debt, hybrid and gold funds'),
        ('high-risk-funds', 'High Risk', ('High Risk', 'Very High Risk'), 'Funds rated high or very high risk, for long goals.', 'five years or more', 'large', 'equity funds')]:
    low = word.lower()
    add(path, f'{word.capitalize()} funds', 'High Risk, High Return Mutual Funds' if word == 'High Risk' else f'Best {word} Mutual Funds',
        f'High Risk High Return Mutual Funds {YEAR} | Indiabulls' if word == 'High Risk' else f'Best {word} Mutual Funds in India {YEAR} | Indiabulls',
        lead, f'Direct plan schemes rated {" or ".join(x.replace(" Risk", "").lower() for x in levels)} risk with at least ₹{BIG:,} crore, ranked by 3 year return.',
        lambda levels=levels: by_risk(levels),
        f'Every scheme carries a risk rating. The {low} list holds mostly {kinds}. The rating describes how much the value can move; it does not assure a return or prevent a loss.',
        [('Time you have', f'Usually {years}.'), ('Falls you can accept', f'The likely swings are {fall}.'), ('Your goal', 'Match the rating to what the money is for.')],
        [('What it holds', 'Two funds with one rating can hold very different things.'), ('Return against risk', 'Compare within one category.'), ('Cost', 'It matters most where returns are low.')],
        [('Ratings change', 'a scheme can be re-rated as its holdings change.'), ('Loss is possible', 'no mutual fund guarantees your capital.')],
        [(f'Are {low} mutual funds safe?' if word != 'High Risk' else 'Do high risk funds give high returns?',
          'They usually move less than funds with a higher rating, but they can still lose value.' if word == 'Low Risk' else
          'They can still fall noticeably, especially over short periods.' if word == 'Moderate Risk' else
          'Not necessarily. Higher risk brings a chance of higher returns over long periods and of deeper losses along the way.'),
         ('What is the riskometer?', 'A six-level scale from low to very high that every scheme shows, reviewed by the fund house every month.')], kind='risk')

add('momentum-funds', 'Momentum funds', 'Best Momentum Mutual Funds', f'Best Momentum Mutual Funds in India {YEAR} | Indiabulls',
    'Funds that buy shares whose prices have been rising.',
    'Every open direct plan scheme with momentum in its name, largest first. ETFs are on the ETF page.',
    momentum,
    'A momentum fund buys shares that have recently risen more than others and drops those that lose pace. Index momentum funds follow a fixed rule; active ones leave the choice to the manager.',
    [('Experienced investors', 'The style can swing more than the market.'), ('Long horizon', 'Five years or more.'), ('A small slice', 'It works beside a core fund, not in place of it.')],
    [('The index or rule', 'Momentum indices differ in how often they change shares.'), ('Turnover and cost', 'Frequent trading adds to costs.'), ('Record across falls', 'Momentum can reverse quickly.')],
    [('Sharp reversals', 'leaders can fall fastest when the market turns.'), ('Short history', 'many momentum funds are new.')],
    [('What is momentum investing?', 'Buying what has been rising, on the view that the trend may continue for some time.'),
     ('Are momentum funds risky?', 'Yes. They are equity funds with a style that can reverse sharply.')], tax='equity')


def small_sip_100():
    rows = [f for f in big(pool(*DIVERSIFIED, 'aggressive-funds', 'dynamic-asset-allocation-funds') + index_funds()) if SIP_MIN.get(f['code'], 999) <= 100]
    return top(rows, 'r3', 40)


def liquid():
    return [f for f in P.ALL if 'Liquid Fund' in f['cat']]


add('sip-from-100', '₹100 SIP funds', 'Best SIP Plans from ₹100', f'Best SIP Plans from ₹100 a Month {YEAR} | Indiabulls',
    'Large funds you can start with a monthly SIP of ₹100.',
    f'Direct plan equity, index and hybrid schemes with at least ₹{BIG:,} crore that accept a monthly SIP of ₹100 or less, chosen by 3 year return.',
    small_sip_100,
    'A ₹100 SIP is the same scheme as any other, with a lower smallest instalment. It lets you start before your budget is settled and raise the amount later.',
    [('Students', 'Learn how funds move with a small sum.'), ('First salary', 'Start the habit in the first month.'), ('Trying a fund', 'Watch it for a while before putting in more.')],
    [('Category first', 'Choose it by your time horizon, not by the minimum.'), ('Step-up', 'Raise the amount when your income rises.'), ('Cost', 'Compare the expense ratio within a category.')],
    [('Small sums stay small', '₹100 a month will not meet a large goal.'), ('Market risk', 'the value can be below what you put in.')],
    [('Which fund can I start with ₹100?', 'The schemes in this list accept a monthly SIP of ₹100 or less. Fund houses can change the minimum.'),
     ('Is a ₹100 SIP worth it?', 'It builds the habit. The amount you save matters far more than the fund once a goal is large.')])

add('global-brand-funds', 'Global funds', 'Invest in the World’s Best Brands', f'Mutual Funds to Invest in Global Brands {YEAR} | Indiabulls',
    'Funds that invest in companies listed outside India.',
    'Direct plan international schemes, ranked by 3 year return. What each one holds differs: check its portfolio before you invest.',
    lambda: top(pool('international-funds'), 'r3'),
    'International funds buy shares of companies listed abroad, either directly or through an overseas fund. Some follow one country or index, such as the US market; others pick companies across the world.',
    [('Diversifiers', 'Part of your money moves apart from Indian shares.'), ('Long horizon', 'Five years or more.'), ('A small slice', 'It works beside Indian funds, not in place of them.')],
    [('Country and theme', 'A single-country or single-theme fund is more concentrated.'), ('What it holds', 'Read the portfolio to see which companies you own.'), ('Open for investment', 'Some schemes pause new money when overseas limits are reached.')],
    [('Currency', 'the rupee’s value changes your return.'), ('Overseas markets', 'they can fall when Indian shares do not.')],
    [('Can I invest in global companies from India?', 'Yes. An international mutual fund does it in rupees, without an overseas account.'),
     ('Are international funds taxed like equity funds?', 'No. Most are taxed as non-equity units; see the tax table on this page.')], tax='other')

add('buy-low-sell-high-funds', 'Buy low funds', 'Buy Low, Sell High Mutual Funds', f'Buy Low Sell High Mutual Funds {YEAR} | Indiabulls',
    'Value, contra and dynamic asset allocation funds, which lean against the market.',
    f'Direct plan value, contra and dynamic asset allocation schemes with at least ₹{BIG:,} crore, ranked by 3 year return.',
    lambda: top(big(pool('value-funds', 'contra-funds', 'dynamic-asset-allocation-funds')), 'r3'),
    'Value and contra funds buy shares that are cheap or out of favour. Dynamic asset allocation funds cut shares when the market looks costly and add when it looks cheap. No fund times the market perfectly.',
    [('Patient investors', 'Cheap shares can stay cheap for years.'), ('Those who dislike timing', 'The fund does the switching for you.'), ('Five years or more', 'The style needs a full market cycle.')],
    [('The method', 'Read how the fund decides what is cheap.'), ('Share held in equity', 'It differs widely between these funds.'), ('More than one period', 'Look at 1, 3 and 5 years together.')],
    [('Lagging a rising market', 'these styles can trail when prices run up.'), ('Value traps', 'some cheap shares are cheap for good reason.')],
    [('What does buy low, sell high mean?', 'Buying when prices are low against worth and selling when they are high.'),
     ('Which funds do this?', 'Value and contra funds by choosing shares, and dynamic asset allocation funds by moving between shares and debt.')])

add('top-indian-company-funds', 'Top company funds', 'Mutual Funds in India’s Top Companies', f'Mutual Funds in India’s Top Companies {YEAR} | Indiabulls',
    'Large cap and Nifty 50 index funds, which hold the biggest listed companies.',
    f'Direct plan large cap and Nifty 50 index schemes with at least ₹{BIG:,} crore, ranked by 3 year return.',
    lambda: top(big(pool('large-cap-funds') + [f for f in nifty50() if f['code'] not in {x['code'] for x in pool('large-cap-funds')}]), 'r3'),
    'India’s largest listed companies make up the large cap segment: the top 100 by market value. A large cap fund keeps at least 80% in them; a Nifty 50 index fund holds 50 of them.',
    [('First-time equity investors', 'Large companies are widely known.'), ('Steadier equity', 'They usually fall less than small ones.'), ('Five years or more', 'Shares need time.')],
    [('Active or index', 'An index fund costs less; an active one may do better or worse.'), ('Expense ratio', 'It matters when funds hold similar shares.'), ('Overlap', 'Two large cap funds are often alike.')],
    [('Market falls', 'large companies fall with the market too.'), ('Concentration', 'a few names carry much of the weight.')],
    [('Which funds invest in the top companies?', 'Large cap funds and Nifty 50 index funds.'),
     ('Are large cap funds safe?', 'No equity fund is. They have tended to swing less than mid and small cap funds.')], tax='equity')

add('mutual-funds-better-than-fd', 'Funds vs FD', 'Mutual Funds Better Than FD?', f'Mutual Funds Better Than FD? Compared {YEAR} | Indiabulls',
    'Short-term debt funds that people compare with fixed deposits. They may earn more or less.',
    f'Direct plan corporate bond, banking and PSU, short duration and money market schemes with at least ₹{BIG:,} crore, ranked by 3 year return.',
    lambda: top(big(pool('corporate-bond-funds', 'banking-and-psu-funds', 'short-duration-funds', 'money-market-funds')), 'r3'),
    'These funds lend to companies, banks and government bodies for short periods. Unlike a fixed deposit, the return is not fixed and there is no deposit insurance, but you can usually take money out without breaking a deposit.',
    [('One to three years', 'The usual horizon for these funds.'), ('Need for access', 'Money comes back in a few working days.'), ('Small ups and downs are fine', 'The value can dip for a while.')],
    [('Credit quality', 'Look at who the fund lends to.'), ('Duration', 'Longer loans react more to interest rates.'), ('Tax', 'Gains are taxed at your slab rate, much like FD interest.')],
    [('No assured return', 'it can be lower than an FD rate.'), ('No insurance', 'bank deposits are insured up to a limit; fund units are not.')],
    [('Are debt funds better than FD?', 'Not always. They offer easier access and market-linked returns; an FD offers a fixed rate and deposit insurance.'),
     ('Can I lose money in these funds?', 'Yes, if rates rise sharply or a borrower fails to pay.')], tax='debt')

add('warren-buffett-style-funds', 'Buffett style', 'Invest Like Warren Buffett', f'Invest Like Warren Buffett in India {YEAR} | Indiabulls',
    'Low-cost index, value and focused funds, in line with ideas Buffett is known for.',
    f'Direct plan value, focused and Nifty 50 index schemes with at least ₹{BIG:,} crore, ranked by 5 year return. Warren Buffett has no link with these funds or this list.',
    lambda: top(big(pool('value-funds', 'focused-funds') + nifty50()), 'r5'),
    'Buffett is known for buying good businesses at fair prices, holding them for many years, and suggesting low-cost index funds to most people. These three kinds of fund follow one or more of those ideas.',
    [('Long-term holders', 'Ten years suits the idea best.'), ('Few changes', 'For people who do not want to switch often.'), ('Equity risk is fine', 'These are share funds.')],
    [('Cost', 'He has stressed low costs; compare expense ratios.'), ('What it holds', 'A focused fund has no more than 30 shares.'), ('Patience', 'Judge over a full market cycle.')],
    [('Market falls', 'share funds can lose a lot in a bad year.'), ('Style risk', 'value can lag for long stretches.')],
    [('How can I invest like Warren Buffett?', 'Buy what you understand or a low-cost index fund, hold for years and avoid frequent trading.'),
     ('Does Warren Buffett run a fund in India?', 'No. This list is ours, chosen by the rule above.')], tax='equity')

add('earn-more-than-savings-account', 'Savings plus', 'Earn More than a Savings Account', f'Mutual Funds vs Savings Account: Earn More {YEAR} | Indiabulls',
    'Overnight, liquid and ultra short term funds for spare cash. Returns are not fixed.',
    f'Direct plan overnight, liquid and ultra short term schemes with at least ₹{BIG:,} crore, ranked by 3 year return.',
    lambda: top(big(pool('overnight-funds', 'ultra-short-term-funds') + liquid()), 'r3'),
    'These funds lend for very short periods, from one day to a few months. They have often earned more than a savings account, but the rate moves and nothing is insured.',
    [('Emergency money', 'Keep part in the bank for instant needs.'), ('Money parked for weeks', 'Such as cash waiting for a payment.'), ('Low appetite for swings', 'These move the least among debt funds.')],
    [('Exit load', 'Liquid funds charge a small load for the first few days.'), ('Time to get money', 'Usually the next working day.'), ('Credit quality', 'Check who the fund lends to.')],
    [('No assured return', 'the rate falls when short-term rates fall.'), ('No insurance', 'fund units are not bank deposits.')],
    [('Which fund is better than a savings account?', 'Liquid and overnight funds are the usual choices for spare cash. Compare them after tax.'),
     ('How fast can I withdraw from a liquid fund?', 'Normally by the next working day.')], tax='debt')


# the words each page's headings use: (its funds, one of them) and any heading worded its own way; tail is the grey end of the h1
WORDS = {
    'best-mutual-funds': dict(n='mutual funds', faqs='Best mutual funds', about='What are the best mutual funds?', choose='How to choose the best mutual fund'),
    'best-sip-funds': dict(n='SIP mutual funds', about='What is a SIP in mutual funds?', choose='How to choose the best SIP plan', risks='Risks of investing through SIP', tax='How SIP returns are taxed', calc='SIP return calculator', how='How to start a SIP online'),
    'nifty-50-index-funds': dict(n='Nifty 50 index funds', about='What is a Nifty 50 index fund?'),
    'sip-from-500': dict(n='₹500 SIP funds', about='What is a ₹500 SIP?', who='Who should start a ₹500 SIP?', choose='How to choose a ₹500 SIP plan', calc='₹500 SIP return calculator', how='How to start a ₹500 SIP online'),
    'sip-from-100': dict(n='₹100 SIP funds', about='What is a ₹100 SIP?', who='Who should start a ₹100 SIP?', choose='How to choose a ₹100 SIP plan', calc='₹100 SIP return calculator', how='How to start a ₹100 SIP online'),
    'mutual-funds-for-beginners': dict(n='mutual funds for beginners', about='Which mutual fund should a beginner start with?', who='Which fund suits your time horizon?', choose='How beginners can choose a mutual fund',
                                       risks='Mutual fund risks beginners should know', tax='Taxation of mutual funds', how='How to start investing in mutual funds online'),
    'low-risk-funds': dict(n='low risk mutual funds'), 'moderate-risk-funds': dict(n='moderate risk mutual funds'), 'high-risk-funds': dict(n='high risk mutual funds'),
    'momentum-funds': dict(n='momentum funds', about='What are momentum mutual funds?'),
    'global-brand-funds': dict(n='global mutual funds', about='How to invest in global brands from India', tail=f'through mutual funds {YEAR}'),
    'buy-low-sell-high-funds': dict(n='value, contra and dynamic funds', about='How do buy low, sell high funds work?'),
    'top-indian-company-funds': dict(n='top company funds', about='How to invest in India’s top companies', tail=str(YEAR)),
    'mutual-funds-better-than-fd': dict(n='FD alternative funds', faqs='Mutual funds vs FD', about='Mutual funds vs FD: what is the difference?', who='Who should choose these funds over FD?', choose='How to choose a mutual fund instead of FD',
                                        risks='Risks of mutual funds compared with FD', tax='Tax on debt funds and FD', how='How to invest in these funds online', tail=f'Returns compared {YEAR}'),
    'warren-buffett-style-funds': dict(n='value and index funds', faqs='Warren Buffett style investing', about='What is Warren Buffett’s way of investing?', who='Who should invest like Warren Buffett?', choose='How to choose funds the Buffett way'),
    'earn-more-than-savings-account': dict(n='overnight, liquid and ultra short funds', about='Mutual funds vs savings account: what is the difference?', who='Who should use these funds?', how='How to invest your spare cash online', tail=f'with mutual funds {YEAR}'),
}


def links(here=None):
    """Every other collection, as tiles."""
    art = {BASE + a: i for a, _, i in C.POPULAR}
    return X.tiles([(p['path'], p['h1'], art.get(p['path'], 'Large Cap'), '') for p in PAGES if p['path'] != here])


def describe(lead):
    """The search description: the lead, then as much of what the page offers as fits in 160 characters."""
    for end in (f' Compare {YEAR} returns, expense ratio, fund size and risk, with SIP calculator and FAQs.', f' Compare returns, expense ratio, fund size and risk for {YEAR}.', f' Compare returns, cost and risk for {YEAR}.'):
        if len(lead + end) <= 160: return lead + end
    return lead


def build(p):
    S.reset()
    rows = [dict(f) for f in p['rows']()]
    slug = p['path'].rsplit('/', 1)[-1]
    w = WORDS[slug]; noun = w['n']; tail = w.get('tail', f'in India {YEAR}')
    for f in rows:
        f['type'] = ('SIP from ₹100' if SIP_MIN.get(f['code'], 999) <= 100 else 'SIP from ₹500') if p['path'].endswith('sip-from-500') else P.short(f['cat'])
    kinds = sorted({f['type'] for f in rows})
    c = dict(faq_name=w.get('faqs') or X.cap(noun), slug=p['path'].rsplit('/', 1)[-1], name=p['name'], noun=noun, title=p['title'], desc=describe(p['lead']),
             kinds={k: k for k in kinds}, groups=[(re.sub(r'\W+', '-', k.lower()), k, (k,)) for k in kinds], list_heading=f'{X.cap(noun)} list {YEAR}')
    lock = 'ELSS: 3 years' if any('ELSS' in f['cat'] for f in rows) else 'None'
    if p['mixed']:      # say what is in the list instead of averaging unlike funds
        tiles = MF.stats([('Schemes', str(len(rows))), ('Categories', str(len(kinds))), ('Lock-in', lock)], 3, ' ds-stats--tiles ds-stats--read')
        head_block = (f'<section id="top" aria-label="{C.E(p["h1"])}"><div class="ds-price-block"><h1 class="ds-price-block-title">{p["h1"]} <span>{tail}</span></h1>'
                      f'<p class="ds-price-block-lead">{p["lead"]}</p>{tiles}</div><p class="ds-asof">AMFI NAVs to {C.day(P.AS_OF)}.</p></section>\n')
        avgs = (None, None, None)
    else:
        head_block, avgs = P.head_tiles(p['h1'], tail, p['lead'], rows, 'funds', lock)
    best = None if p['mixed'] else max((f for f in rows if f['r3'] is not None), key=lambda f: f['r3'], default=None)
    line = p['rule'] + (f' Among them, <b>{C.E(best["name"])}</b> has the highest 3 year return, {best["r3"]:.2f}% a year.' if best else '')
    c['summary'] = C.prose(f'<p>{line} This is a list by rule, not a recommendation.</p>')
    c['note'] = f'{len(rows)} schemes.'
    secs = [('funds', 'Funds')]
    main = C.fund_list(c, rows, P.AS_OF, P.meta(rows))
    top5 = '' if p['mixed'] else X.top_block(noun, rows)
    if top5:
        main += top5; secs.append(('top-funds', 'Top 5'))
    if None not in avgs:
        a1, a3, a5 = avgs
        main += section('calculator', w.get('calc', f'{X.cap(X.one_of(noun))} SIP and return calculator' if len(noun) < 28 else 'Short-term fund return calculator' if 'liquid' in noun else 'SIP and return calculator for these funds'), C.calculator(p['name'], rows, P.AS_OF, {1: a1, 3: a3, 5: a5}, own='Group avg.')); secs.append(('calculator', 'Calculator'))
    main += (section('about', w.get('about', f'What are {noun}?'), C.prose(f'<p>{p["what"]}</p>') + C.ALL_LINK)
             + section('who', w.get('who', f'Who should invest in {noun}?'), C.cards(p['who']))
             + section('choose', w.get('choose', f'How to choose {noun}'), C.cards(p['choose']))
             + section('risks', w.get('risks', f'Risks of {noun}'), points('risk', [f'<b>{a}:</b> {b}' for a, b in p['risks']]))
             + section('tax', w.get('tax', f'Taxation of {noun}'), text_table('Tax on gains', P.TAX_HEAD, P.TAX[p['tax']]) + '<p class="ds-asof">Rules as of December 2026, for resident individuals, before surcharge and cess.</p>')
             + section('how', w.get('how', f'How to invest in {noun} online'), C.steps_block())
             + section('lists', 'Popular mutual fund lists to compare', links(p['path'])))
    secs += [('about', 'About'), ('tax', 'Tax'), ('how', 'How to invest'), ('faq', 'FAQs')]
    cheap = min((f for f in rows if f['expense'] is not None), key=lambda f: f['expense'], default=None)
    qa = list(p['faq']) + ([(f'Which ' + X.one_of(noun) + ' has the lowest expense ratio?', f'{cheap["name"]}, with an expense ratio of {cheap["expense"]:.2f}% on the direct plan.')] if cheap else [])
    qa += ([] if p['mixed'] else X.more_faqs(noun, rows)) + Q.Q[slug]
    qa.append(('How is this list chosen?', p['rule']))
    qa = P.once(qa)
    crumbs = [('Home', '/'), ('Mutual Funds', '/mutual-funds')] + ([('Index Funds', BASE + 'index-funds')] if 'index-funds/' in p['path'] else []) + [({'Mutual funds for beginners': 'Beginners', 'Nifty 50 index funds': 'Nifty 50'}.get(p['name'], p['name']), None)]
    return P.page(c, p['path'], rows, qa, head_block, secs, main, avgs, crumbs)


def write():
    size, names = 0, []
    for p in PAGES:
        if not p['rows']():
            print('no schemes yet, not written:', p['path']); continue
        out = os.path.join(C.ROOT, 'pages', *p['path'].strip('/').split('/'), 'index.html'); os.makedirs(os.path.dirname(out), exist_ok=True)
        s = build(p); open(out, 'w', encoding='utf-8').write(s)
        size += len(s); names.append(p['path'].strip('/') + '/index')
    return size, names
