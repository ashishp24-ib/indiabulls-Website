#!/usr/bin/env python3
"""IPO page (/ipo) on the v2 system: the Pricing page's centred hero, the Open Demat Account page's rhythm, one list of issues, then the guide.

Structure: the owner's layout draft (Reference/IPO/Indiabulls Securities - IPO Page Layout (1).html). The app screens in Reference/IPO (Open IPO, IPO Details, Place Easy IPO Order, Pay Via UPI, Check and Track Applied IPO Status) drive the hero pictures and the how-to-apply steps.
The draft's companies, prices and counts were layout fillers; none of them is used. The three issue tables read src/ipo_data.py and show an empty line
until a real feed fills it, so the page never claims an IPO that is not in the data. The words about how an IPO works are the draft's, checked
against SEBI's rules as they stand (retail limit ₹2 lakh, UPI up to ₹5 lakh, listing on T+3, 35 / 15 / 50 reservation for profitable companies).
"""
import math, datetime, html, itertools, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shell as S
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import render as R
import demat as D
import ipo_data as DATA

E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = S.DOMAIN + '/ipo'
UPDATED_ISO = DATA.AS_OF or '2026-12-21T18:00:00+05:30'
BASE = '../../'
ONB = S.ONB

YEAR = getattr(DATA, 'LIST_YEAR', None) or UPDATED_ISO[:4]   # the year in the titles and headings (2027: the lists run on from Dec 2026 into Jan 2027)
TITLE = f'Upcoming IPO List {YEAR}: Current IPOs, Dates | Indiabulls'
DESC = 'See the upcoming IPO list: current and listed IPOs with dates, price band and lot size. Apply online with UPI, check allotment status. Free Demat account.'
H1 = f'Upcoming and Current IPOs {YEAR}: <span>Apply Online</span>'
LEAD = 'The IPO list: current, upcoming and listed IPOs with dates, price band, lot size and allotment status. Apply online with UPI.'
SHOTS = [('ipo-open', 'Browse current IPOs with price range and minimum investment'),
         ('ipo-order', 'Choose your lots and bid at a price or at the cut-off'), ('ipo-upi', 'Enter your UPI ID and confirm the bid'),
         ('ipo-track', 'Track every application from ordered to allotted')]

SECTIONS = [('ipo-list', 'IPO list'), ('ipo-calendar', 'IPO calendar'), ('how-to-apply', 'How to apply'), ('documents', 'Documents'), ('who-can-invest', 'Who can apply'),
            ('price-band-lot', 'Price band and lot'), ('allotment', 'Allotment status'), ('application-status', 'Application status'), ('what-is-ipo', 'What is an IPO'), ('types', 'Types of IPO'),
            ('evaluate', 'Analyse and risks'), ('subscription-gmp', 'Subscription and GMP'), ('glossary', 'Glossary'), ('guides', 'Blogs'), ('faq', 'FAQs')]


WHY_US = [('smartphone', 'Apply with UPI in a few taps'), ('event', 'Every issue in one list'), ('notifications', 'Track each application'), ('call', 'Relationship manager on request')]

def sections():
    """The section bar lists the calendar only when there is a date to show."""
    today = (DATA.AS_OF or '')[:10]
    has_dates = any(i.get(k) and i[k] >= today for i in DATA.ISSUES for k in ('open', 'close', 'allotment', 'listing'))
    return [x for x in SECTIONS if x[0] != 'ipo-calendar' or has_dates]


BAND = [('Price band', 'The range you can bid in, from the floor price to the cap price, announced before the issue opens.', 'Bid inside it. The final issue price is set within it from the demand.'),
        ('Lot size', 'The fixed number of shares in one application unit.', 'You bid in whole lots: 1 lot, 2 lots and so on.'),
        ('Smallest bid', 'One lot at the cap price: lot size multiplied by the top of the band.', 'Keep at least this amount in your account.'),
        ('Cut-off price', 'An option for retail investors to accept whatever final price is set.', 'Your bid then stays valid across the whole band.'),
        ('Price options', 'You can bid at up to three prices in one application.', 'Only one application per PAN is allowed.')]

ELIGIBLE = [('Retail individual investor (RII)', 'Resident individuals and NRIs applying in their own name', 'Up to ₹2,00,000 per PAN', 'At least 35%'),
            ('Non-institutional investor (NII or HNI)', 'Individuals, HUFs, trusts and companies applying above the retail limit', 'Above ₹2,00,000, no upper cap', 'At least 15%'),
            ('Qualified institutional buyer (QIB)', 'Mutual funds, insurers, banks, pension funds and registered foreign investors', 'No fixed limit', 'Up to 50%'),
            ('Anchor investor', 'A QIB that commits a day before the issue opens, at a price set separately', 'At least ₹10 crore', 'Taken out of the QIB share'),
            ('Employees', 'Staff of the issuing company, where the issue has an employee quota', 'As the offer document says, often at a discount', 'As disclosed for each issue')]

TYPES = [('Company', 'Established companies with a larger capital base', 'Smaller, growing companies'),
         ('Post-issue paid-up capital', '₹10 crore or more, with stricter eligibility', 'Up to ₹25 crore'),
         ('Smallest application', 'One lot, between ₹14,000 and ₹15,000', 'Usually two lots, above ₹2 lakh'),
         ('Who mostly applies', 'All categories, including retail', 'HNIs and institutions; retail share is small'),
         ('Where it lists', 'The main boards of NSE and BSE', 'NSE Emerge or BSE SME')]

EVALUATE = [('home', 'Company and business', 'A clear business in a growing industry, with a way to keep earning.'),
            ('bar_chart', 'Financial performance', 'Revenue and profit over the last three years, cash flow and how much debt there is.'),
            ('account_balance_wallet', 'Use of the money', 'Growth spending and debt repayment are healthier than a large offer for sale, where the money goes to sellers, not the company.'),
            ('candlestick_chart', 'Valuation', 'Compare the price band\'s P/E and other ratios with listed companies in the same line of business.'),
            ('person', 'Promoters and management', 'Their background, track record and how the company is governed.'),
            ('info', 'Risk factors', 'The offer document lists competition, rules, court cases and dependence on a few customers.'),
            ('monitoring', 'Industry outlook', 'How the sector is expected to grow and where the company stands in it.'),
            ('lock', 'Promoter holding and lock-in', 'How much the promoters keep after the issue and for how long their shares are locked in.'),
            ('show_chart', 'Subscription and demand', 'Look at demand category by category. Strong institutional demand is a good sign, but heavy oversubscription lowers your odds of allotment.')]

APPLY = [('Log in and open IPO', 'Log in to the Indiabulls Securities app and open IPO. The tabs are Applied, Open, Closed and Upcoming.'),
         ('Pick an IPO and check it', 'Each open issue shows its price range, minimum investment and closing date. Open one for its bidding dates, lot size, issue size and offer document.'),
         ('Choose your lots and price', 'Select your Demat account and investor type, set the number of lots and bid at a price or at the cut-off. Check the total amount, then continue.'),
         ('Pay with your UPI ID', 'Enter your UPI ID, wait for the tick that confirms it, accept the terms and confirm. Approve the request in your UPI app: the bid is not placed until you do.'),
         ('Track your application', 'The Applied tab shows each bid from ordered to allotted. While the issue is open you can edit or cancel it, or apply again.')]

# the detail pages' steps: one line each, as the stock page's how to buy (the hub keeps the full APPLY and CHECK)
APPLY_SHORT = [('Log in and open IPO', 'Open IPO in the Indiabulls Securities app.'), ('Pick this IPO', 'Check its dates, lot size and offer document.'),
               ('Choose your lots', 'Pick your investor type, lots and price, or the cut-off.'), ('Pay with UPI', 'Enter your UPI ID and approve the request in your UPI app.'),
               ('Track your bid', 'See it under Applied, from ordered to allotted.')]
CHECK_SHORT = [('In the app', 'Open IPO and go to the Applied tab.'), ('On the registrar\'s site', 'Enter your PAN or application number.'),
               ('On the BSE site', 'Choose the issue, then enter your application number and PAN.'), ('In your accounts', 'Allotted shares reach your Demat account; otherwise the blocked amount is released.')]

ARTS = ['ipo-login', 'ipo-find', 'ipo-lots', 'ipo-upi', 'ipo-allot']
FILING = [('File', 'The company files a draft offer document (DRHP) with SEBI.'), ('Announce', 'It sets a price band and a lot size and publishes the red herring prospectus (RHP).'), ('Bid', 'Investors bid for about three working days.'), ('List', 'Shares go to the successful applicants and start trading on NSE and BSE.')]

CHECK = [('Check in the app', 'Open IPO and go to the Applied tab. Your application shows as allotted or not allotted once the registrar has finalised the allotment.'),
         ('Check on the registrar\'s website', 'The offer document names the registrar of each issue. MUFG Intime India (formerly Link Intime), KFin Technologies (KFintech) and Bigshare Services are among the common ones. Choose the issue and enter your PAN, application number or Demat details.'),
         ('Check on the BSE website', 'BSE has a page for the status of issue applications. Choose the issue and enter your application number and PAN.'),
         ('Check your Demat and bank account', 'Allotted shares appear in your Demat account and the amount is debited. If you were not allotted, the blocked amount is released.')]

STATUS = [('Ordered', 'You have placed the bid. If you have not yet approved the request in your UPI app, do it before the issue closes.'),
          ('Approved', 'Your bid has been accepted and the amount is blocked in your bank account. It is blocked, not debited.'),
          ('Allotted', 'You got shares. The app shows how many, for example 600 shares as 3 lots at ₹66. They are credited to your Demat account.'),
          ('Not allotted', 'The issue closed and you did not get shares. The blocked amount is released.'),
          ('Failed', 'The bid did not go through. If the issue is still open, apply again.'),
          ('Cancelled', 'You cancelled the bid. The blocked amount is released.')]
TONE = {'Allotted': 'up', 'Failed': 'down'}
STATUS_ROWS = [(f'<span class="ds-change ds-change--plain ds-change--{TONE.get(n, "flat")}">{n}</span>', t) for n, t in STATUS]

NEED = [('Identity', 'PAN with KYC'), ('Accounts', 'Demat and trading'), ('Payment', 'UPI ID, up to ₹5 lakh'), ('Funds', 'Bid amount in your bank')]
EXAMPLE = [('Price band', '₹270 to ₹290'), ('Lot size', '50 shares'), ('Smallest bid', '₹14,500')]
RESERVE = ('<div class="ds-card ds-legend-card"><div class="ds-donut ds-donut--lg" role="img" aria-label="Share of the issue for a company that meets SEBI\'s profit rules: retail at least 35%, NII at least 15%, QIB up to 50%">'
           '<svg viewBox="0 0 36 36" aria-hidden="true"><circle class="ds-donut-track" cx="18" cy="18" r="15.9155" pathLength="100"/>'
           '<circle class="ds-donut-slice" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:35;--o:0"/>'
           '<circle class="ds-donut-slice ds-donut-slice--2" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:15;--o:35"/>'
           '<circle class="ds-donut-slice ds-donut-slice--3" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:50;--o:50"/></svg>'
           '<div class="ds-donut-label"><b>35%</b><span>Retail</span></div></div><ul class="ds-legend">'
           '<li class="ds-legend--1"><span class="ds-legend-name">Retail (at least)</span><b class="ds-legend-value">35%</b><span class="ds-bar" aria-hidden="true" style="--v:35%"><i></i></span></li>'
           '<li class="ds-legend--2"><span class="ds-legend-name">NII or HNI (at least)</span><b class="ds-legend-value">15%</b><span class="ds-bar" aria-hidden="true" style="--v:15%"><i></i></span></li>'
           '<li class="ds-legend--3"><span class="ds-legend-name">QIB (up to)</span><b class="ds-legend-value">50%</b><span class="ds-bar" aria-hidden="true" style="--v:50%"><i></i></span></li></ul></div>')

POST = [('T', 'Issue closes', 'Bidding ends at the cut-off time on the closing day. Your bank blocks the amount through UPI; nothing is debited yet.'),
        ('T+1', 'Basis of allotment', 'The registrar finalises the allotment. If the retail part is oversubscribed, a lottery gives one lot to as many applicants as possible.'),
        ('T+2', 'Shares credited or money released', 'Allotted shares are credited to your Demat account and the amount is debited. If you got nothing, the blocked amount is released.'),
        ('T+3', 'Listing day', 'The shares start trading on NSE and BSE. You can sell on the first day or hold for longer.')]

METHODS = [('How the price is set', 'The company fixes one price before the issue opens.', 'Investors bid within a price band. The final price is set from the demand.'),
           ('What you bid', 'One price. Every applicant pays it.', 'Any price in the band, or the cut-off price. Everyone allotted pays the final price.'),
           ('Where you see the price', 'In the offer document and on the issue page.', 'As a floor and a cap in the offer document. The final price is announced after the issue closes.'),
           ('How common it is', 'Less common. Some SME issues use it.', 'The usual way for Mainboard issues.')]

GUIDES = [('/blog/what-is-an-ipo-guide-for-beginners', 'What is an IPO? Meaning, full form, types and how an IPO works', 'The basics for a first-time applicant.', 'IPO basics'),
          ('/blog/what-is-ipo-prospectus', 'What is an IPO prospectus and how to read it', 'The sections that matter and what to look for in each.', 'Prospectus'),
          ('/blog/difference-between-ipo-and-fpo', 'IPO vs FPO: which comes first for a new investor', 'What each one is and how they differ.', 'IPO and FPO'),
          ('/blog/offer-for-sale-ofs', 'What is an offer for sale (OFS)', 'Who can take part and what to check before you do.', 'Offer for sale'),
          ('/blog/how-to-check-ipo-allotment-status-online', 'How to check IPO allotment status online', 'Where to look and what the result means.', 'Allotment'),
          ('/blog/post-ipo-trading-strategies', 'Post-IPO performance: what to look for after listing', 'What to track once the shares start trading.', 'After listing'),
          ('/blog/hd-fire-protect-ipo', 'HD Fire Protect IPO: five things in the prospectus that the IPO pages leave out', 'A worked example of reading an offer document.', 'Prospectus example')]

GLOSSARY = [('Anchor investor', 'A large institution that commits to the issue a day before it opens, at a price set separately from the main book.'),
            ('ASBA', 'Application Supported by Blocked Amount. Your bank blocks the money instead of debiting it, and releases it if you are not allotted shares.'),
            ('Basis of allotment', 'The document the registrar publishes after the issue closes, showing how shares were given out in each category.'),
            ('Book building', 'A way to discover the price: investors bid within a published band and the final price is set from the demand.'),
            ('DRHP and RHP', 'The draft and the red herring prospectus. They describe the business, the financials and the risks.'),
            ('Listing gain', 'The difference between the issue price and the price at which the shares open on the listing day.'),
            ('Oversubscription', 'When the bids received are more than the shares on offer, shown as a multiple such as 4x. In retail it decides whether allotment is by lottery.'),
            ('Offer for sale (OFS)', 'The part of an issue in which existing shareholders sell their shares. That money goes to them, not to the company.'),
            ('UPI mandate', 'The approval request your bank sends to your UPI app to block the bid amount. A bid you have not approved is not a valid application.')]


RISKS = [('show_chart', 'Prices can swing', 'Shares can fall below the issue price after they list.'),
         ('candlestick_chart', 'Pricing can run ahead', 'Hype can lift a price band above what the business earns.'),
         ('schedule', 'Little history', 'A new listing may have few years of public results to judge.'),
         ('info', 'No allotment', 'When demand is high, many applicants get no shares.')]

FAQS = [('What is an IPO?', 'An IPO, or initial public offering, is when a private company sells its shares to the public for the first time and lists on a stock exchange such as NSE or BSE. The company raises money, and investors can buy a share of it through a Demat account and later trade the shares on the exchange.'),
        ('Where can I find the list of current and upcoming IPOs?', 'In the IPO list at the top of this page. The Current IPOs block shows every IPO open for bidding today, the Upcoming IPOs block shows the issues that open next, and each row gives the dates, price band, lot size and whether it is Mainboard or SME. Filter by type to narrow it down.'),
        ('What is the difference between current, upcoming, closed and listed IPOs?', 'A current IPO is open for bidding today. An upcoming IPO has been announced but has not opened. A closed IPO has stopped taking bids and is waiting for allotment and listing. A listed IPO already trades on the stock exchange.'),
        ('What is an SME IPO?', 'An SME IPO is the public issue of a smaller company that lists on NSE Emerge or BSE SME. The smallest application is usually two lots, above ₹2 lakh, and trading in the shares can be thinner than on the main board, so the risk is higher for most investors.'),
        ('What are sNII and bNII in an IPO?', 'They are the two parts of the non-institutional investor category. Small NII (sNII) covers bids above ₹2 lakh and up to ₹10 lakh, and big NII (bNII) covers bids above ₹10 lakh.'),
        ('What is the full form of IPO?', 'IPO stands for initial public offering: the first time a private company sells its shares to the public and lists them on a stock exchange such as NSE or BSE.'),
        ('Why did I not get the UPI mandate request for my IPO bid?', 'Check that the UPI ID shows a tick in the app, that it is linked to the bank account that holds the money, and that your UPI app can send you notifications. Look in the pending or collect requests of the UPI app, because some apps do not alert you. The bid is not placed until you approve the request, and the request expires after a short time, so place the bid again while the issue is still open.'),
        ('How do I apply for an IPO online with Indiabulls Securities?', 'Log in to the Indiabulls Securities app, open the IPO section, choose an issue, select your lots and enter your UPI ID, then approve the request in your UPI app. The bid is placed only after you approve it. You need a Demat and trading account first.'),
        ('What documents do I need to apply for an IPO?', 'A PAN and completed KYC, a Demat and trading account, and a bank account linked to a UPI ID for bids up to ₹5 lakh (or ASBA through net banking). No paper forms are needed when you apply online.'),
        ('Can I apply for an IPO without UPI?', 'Yes. Instead of UPI you can use ASBA through your bank\'s net banking, where the bid amount is blocked in your account. UPI is the usual route for bids up to ₹5 lakh. The Indiabulls Securities app uses your UPI ID, so keep one linked to your bank account.'),
        ('Do I need a Demat account to apply for an IPO?', 'Yes. Allotted shares are credited to your Demat account in electronic form. You can open a free Demat and trading account with Indiabulls Securities with paperless KYC in about 10 minutes.'),
        ('What is the minimum amount to apply for an IPO?', 'It is the value of one lot at the top of the price band. For Mainboard IPOs SEBI keeps the smallest application between ₹14,000 and ₹15,000. SME IPOs have much bigger lots, so the smallest application is usually more than ₹2 lakh.'),
        ('What is GMP in an IPO?', 'GMP, or grey market premium, is an unofficial price for IPO shares before they list. It reflects mood in an unregulated market. It cannot be checked, has no regulatory protection and is not a forecast of the listing price. Decide on the company\'s fundamentals instead.'),
        ('How do I read an IPO prospectus?', 'Start with the summary of the red herring prospectus (RHP), then read the objects of the issue, the financial information, the risk factors, the promoters and management, and the basis for the issue price.'),
        ('What is the cut-off price in an IPO?', 'The cut-off price is the final issue price, set inside the price band after the bidding closes. A bid at the cut-off price means you accept whatever price is fixed, so you pay the final price and your bid stays valid across the whole band. Only retail investors, eligible employees and some SME applicants can bid at the cut-off price.'),
        ('How long does an IPO stay open for bidding?', 'Usually three working days. The bidding window is announced with the price band, and it can be extended in some cases. Bids can be changed or cancelled until the cut-off time on the closing day.'),
        ('Can I apply for the same IPO more than once?', 'No. Only one application per PAN is allowed. Several applications on one PAN, even through different accounts or brokers, are treated as duplicates and can all be rejected. Within one application you can bid at up to three price options.'),
        ('Can NRIs apply for IPOs?', "Yes. An NRI can bid in their own name through an NRE or NRO account where the issue allows it. The payment route and the steps can differ from a resident's, so check the offer document and ask our support team before you bid."),
        ('Can I change or cancel my IPO bid?', 'Yes, while the issue is open and until the cut-off time on the closing day. You can change the quantity or price, or cancel. After the issue closes the bid cannot be changed. If you cancel, the blocked amount is released.'),
        ('How is IPO allotment decided?', 'The registrar finalises it after the issue closes, with the exchange. If the retail part is oversubscribed, a computer lottery gives one lot to as many applicants as possible; other categories are allotted in proportion. The result is published as the basis of allotment.'),
        ('What is IPO subscription status and how do I read it?', 'Subscription tells you how many times the shares on offer have been bid for. A figure of 10x means bids for ten times the shares on offer. It is reported overall and for each category: retail, NII and QIB. Heavy subscription means strong demand and a lower chance of allotment in that category. It does not guarantee a listing gain.'),
        ('How do I check IPO allotment status?', 'Open the registrar\'s website for that issue (it is named in the offer document) and enter your PAN or application number, or use the allotment page on BSE or NSE. Your Indiabulls Securities app also shows the status of your application.'),
        ('What happens if I do not get an allotment? When is the money released?', 'The amount blocked in your bank account through UPI or ASBA is released, usually by the day after the allotment is finalised (T+2). Nothing is debited, so there is no refund to wait for. If it still shows as blocked after that, check the application status in the app, then ask your bank or our support team.'),
        ('When do IPO shares list after the issue closes?', 'On the third working day after closing (T+3). The allotment is finalised by T+1, shares are credited and unused money released by T+2, and trading starts on T+3 on NSE and BSE.'),
        ('Can I sell IPO shares on the listing day?', 'Yes. Once the shares are in your Demat account you can sell them as soon as trading starts. Gains on shares sold within 12 months are taxed as short-term capital gains. You can also hold them for the long term.'),
        ('What is the lock-in period in an IPO?', "A lock-in is a period in which certain holders cannot sell their shares. Under SEBI's rules the promoters' minimum holding is locked in for a long period (18 months for the main part), other pre-issue shareholders usually for six months, and anchor investors for 30 and 90 days. Shares you are allotted as a retail applicant have no lock-in. The exact terms are in each offer document."),
        ('Are IPOs a good investment?', 'It depends on the company and the price. Some issues list above their issue price and some below, and even a good company can be priced too high. An IPO is not safer or riskier than other shares by itself: judge the business, the valuation and your own goals, and read the offer document first.'),
        ('Are IPO gains taxed?', 'Yes. Gains on IPO shares are taxed as capital gains. Shares sold within 12 months of allotment give short-term gains and shares held longer give long-term gains. The rates and exemptions are set by the Income Tax Act and can change, so check the current rules or ask a tax adviser.')]

TOPICS = [('basics', 'Basics', ['What is an IPO?', 'What is the full form of IPO?', 'What is the difference between current, upcoming, closed and listed IPOs?', 'What is an SME IPO?', 'What are sNII and bNII in an IPO?', 'What is GMP in an IPO?', 'What is IPO subscription status and how do I read it?']),
          ('apply', 'Applying', ['Where can I find the list of current and upcoming IPOs?', 'How do I apply for an IPO online with Indiabulls Securities?', 'Do I need a Demat account to apply for an IPO?', 'What documents do I need to apply for an IPO?',
                                 'What is the minimum amount to apply for an IPO?', 'What is the cut-off price in an IPO?', 'How long does an IPO stay open for bidding?', 'Can I apply for the same IPO more than once?', 'Can NRIs apply for IPOs?',
                                 'Can I change or cancel my IPO bid?', 'Can I apply for an IPO without UPI?', 'Why did I not get the UPI mandate request for my IPO bid?', 'How do I read an IPO prospectus?']),
          ('allotment', 'Allotment and listing', ['How is IPO allotment decided?', 'How do I check IPO allotment status?', 'What happens if I do not get an allotment? When is the money released?',
                                                  'When do IPO shares list after the issue closes?', 'Can I sell IPO shares on the listing day?', 'What is the lock-in period in an IPO?']),
          ('risks', 'Risks and returns', ['Are IPOs a good investment?', 'Are IPO gains taxed?'])]
_ASKED = dict(FAQS)
assert sorted(q for _, _, qs in TOPICS for q in qs) == sorted(_ASKED), 'every FAQ belongs to one topic'
FAQS = [(q, _ASKED[q]) for _, _, qs in TOPICS for q in qs]   # the order of the page, so the markup and the JSON-LD agree


ALSO = [('/open-demat-account', 'Open Demat account'), ('/pricing', 'Pricing and charges'), ('/calculators/brokerage-calculator', 'Brokerage calculator'),
        ('/stock', 'Stocks A to Z'), ('/indices', 'All indices'), ('/calculators', 'All calculators')]

MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
KIND = {'mainboard': 'Mainboard', 'sme': 'SME'}


def day(iso):
    """'2026-11-20' -> '20 Nov 2026'; a missing date reads 'To be announced'."""
    if not iso: return 'To be announced'
    y, m, d = iso[:10].split('-'); return f'{int(d)} {MON[int(m) - 1]} {y}'


def rs(v):
    """₹ with Indian grouping and no needless decimals; a negative gets a true minus in front (−₹148.88)."""
    if v < 0: return '−' + rs(-v)
    s = f'{v:.2f}'
    if s.endswith('.00'): s = s[:-3]
    whole, _, frac = s.partition('.')
    head, tail = whole[:-3], whole[-3:]
    if head: head = re.sub(r'(\d)(?=(\d\d)+$)', r'\1,', head) + ','
    return '₹' + head + tail + ('.' + frac if frac else '')


def band(i):
    b = i.get('band')
    if b: return f'{rs(b[0])} to {rs(b[1])}'
    return f'{rs(i["issue_price"])} <small>fixed price</small>' if i.get('issue_price') else 'To be announced'


def gain(i):
    """Listing gain: the listing price against the issue price, as a signed percentage with the change colour; a closed issue not yet listed says when it lists."""
    if i.get('listing_price') and i.get('issue_price'):
        g = (i['listing_price'] / i['issue_price'] - 1) * 100
        return S.chg(g, f'{"+" if g >= 0 else "−"}{abs(g):.2f}%')
    if not i.get('listing'): return '—'
    return f'Lists {day(i["listing"])}' if i['listing'] > (DATA.AS_OF or '')[:10] else '—'


def short(iso):
    """'2026-12-22' -> '22 Dec' (the year only when it is not the list's year)."""
    y, m, d = iso[:10].split('-')
    return f'{int(d)} {MON[int(m) - 1]}' + ('' if y == (DATA.AS_OF or '')[:4] else f' {y}')


def span(i):
    """Bidding dates in one cell: '18 to 22 Dec', '30 Dec to 2 Jan 2027'."""
    a, b = i.get('open'), i.get('close')
    if a and b:
        if a[:7] == b[:7]: return f'{int(a[8:10])} to {short(b)}'
        return f'{short(a)} to {short(b)}'
    return short(b or a) if (b or a) else 'To be announced'


def text_table(*a, **k):
    """The Demat page's text table with the row label in medium weight (ds-table--label), so the first column scans as the labels."""
    return D.table(*a, **k).replace('ds-table ds-table--text', 'ds-table ds-table--text ds-table--label', 1)


def company(i, meta=''):
    """Logo, name and type tag (web). A phone card has the tag on the line under the name, with one short fact (subscription or listing day) on the right."""
    n = i['name']; ini = re.sub(r'[^A-Za-z0-9]', '', n)[:1].upper() or 'I'
    nm = f'<a href="{href(i)}">{E(n)}</a>'   # plain text, not link-styled: the table's rows are the links (data-ds-rowlink), the name stays a real link for keyboards, screen readers and crawlers
    return (f'<span class="ds-table-name"><span class="ds-avatar ds-avatar--sm" aria-hidden="true">{E(ini)}</span>{nm}<span class="ds-web-only">{kind_tag(i)}</span></span>'
            f'<small class="ds-phone-only">{kind_tag(i)}{f"<span>{meta}</span>" if meta else ""}</small>')


def cols(head):
    return ''.join(f'<th scope="col">{h}</th>' for h in head)


def issue_table(label, head, rows, foot='', cards=True):
    """head: [(heading, on a phone?)]; rows: [(kind, [cells])], the first cell is the company. A column that is not on a phone is ds-web-only. Each row carries its kind for the chip filter."""
    stk = ' ds-table--stack ds-table--cards ds-table--cards-3' if cards else ''   # cards False: the stock page's peers table, a table on a phone too
    web = lambda k: '' if head[k][1] else ' class="ds-web-only"'   # a column that is not on a phone card (the type and the subscription sit in the line under the name)
    lab = lambda k: f' data-label="{head[k][0]}"' if head[k][0] else ''
    th = ''.join(f'<th scope="col"{web(k)}>{h or "<span class=ds-sr-only>Apply</span>"}</th>' for k, (h, _) in enumerate(head))
    body = ''.join(f'<tr data-filter="{kind}"><th scope="row">{c[0]}</th>' + ''.join(f'<td{web(k + 1)}{lab(k + 1)}>{x}</td>' for k, x in enumerate(c[1:])) + '</tr>' for kind, c in rows)
    return (f'<div class="ds-card ds-card--flush"><div class="ds-table{stk}" role="region" aria-label="{label}" tabindex="0"><table data-ds-rowlink><caption class="ds-sr-only">{label}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>{foot}</div>')


def kind_tag(i):
    return f'<span class="ds-table-tag ds-table-tag--{"info" if i["kind"] == "mainboard" else "warning"}">{KIND[i["kind"]]}</span>'


def apply_btn(i):
    return f'<a class="ds-button ds-button--primary ds-button--sm" href="{DATA.APPLY_URL}">Apply<span class="ds-sr-only"> for {E(i["name"])}</span></a>'


def doc(i):
    return f'<a class="ds-link" href="{E(i["doc_url"])}" rel="noopener">Offer document</a>' if i.get('doc_url') else 'Not available yet'


def has(rows, key):
    return any(r.get(key) is not None for r in rows)


def times(v):
    return f'{v:.2f}x' if v is not None else '—'


def sub_c(v):
    """Times subscribed, green from 1x (the shares on offer are covered) and red below it."""
    if v is None: return '—'
    return f'<span class="ds-change ds-change--plain ds-change--{"up" if v >= 1 else "down"}">{times(v)}</span>'


HUB_ROWS = 4   # the hub shows the latest closed and listed issues; the full lists are on their own pages (View all)


def buckets(it):
    """The issues as (open, upcoming, closed and waiting to list, listed) at AS_OF, in the order the tables use."""
    pick = lambda st, key: sorted([i for i in it if i['status'] == st], key=lambda i: i.get(key) or '9999')
    asof = (DATA.AS_OF or '')[:10]
    closed = [i for i in it if i['status'] == 'closed']
    listed_ = lambda i: bool(i.get('listing')) and i['listing'] <= asof
    wait = sorted([i for i in closed if not listed_(i)], key=lambda i: (i.get('listing') or '9999', i['name']))
    done = sorted([i for i in closed if listed_(i)], key=lambda i: (i.get('listing') or '', i['name']), reverse=True)
    return pick('open', 'close'), pick('upcoming', 'open'), wait, done


def lists(only=None, kind=None, full=False):
    """The issue tables from src/ipo_data.py, or one honest line when there is no issue at all. A column appears only when some row has the value.
    only: one list's table alone (a list page has its own heading); kind: only 'mainboard' or 'sme' issues; full: every row of every list with its heading, no View all (a type page)."""
    it = [i for i in DATA.ISSUES if not kind or i['kind'] == kind]
    if not it:
        return '<div class="ds-card"><p class="ds-prose">No IPO is open or announced right now. Issues appear here as soon as the company announces its dates and price band.</p></div>', (0, 0, 0, 0)
    live, soon, wait, done = buckets(it)
    lot = lambda i: f'{i["lot"]:,}' if i.get('lot') else '—'
    smallest = lambda i: rs(smallest_bid(i)) if smallest_bid(i) else '—'
    size = lambda i: '₹' + f'{i["size_cr"]:,.2f}'.rstrip('0').rstrip('.') + ' Cr' if i.get('size_cr') else '—'
    # (heading, cell function, include (1, or a key some shown row must have), on a phone?); the company cell is always first
    pr = lambda v: rs(v) if v else '—'
    subd = lambda word: lambda i: company(i, f'{word} {sub_c(i["subscription"])}' if i.get('subscription') else '')
    live_c = [('Company', subd('Subscription'), 1, 1), ('Bidding dates', span, 1, 1), ('Price band', band, 1, 1), ('Lot size', lot, 1, 1), ('Smallest bid', smallest, 1, 0),
              ('Issue size', size, 'size_cr', 0), ('Subscription', lambda i: sub_c(i.get('subscription')), 'subscription', 0), ('', apply_btn, 1, 1)]
    soon_c = [('Company', company, 1, 1), ('Bidding dates', span, 1, 1), ('Price band', band, 1, 1), ('Lot size', lot, 'lot', 1),
              ('Smallest bid', smallest, 'lot', 0), ('Issue size', size, 'size_cr', 0), ('Offer document', doc, 'doc_url', 0)]
    wait_c = [('Company', subd('Subscribed'), 1, 1), ('Close date', lambda i: short(i['close']) if i.get('close') else '—', 1, 0),
              ('Allotment', lambda i: short(i['allotment']) if i.get('allotment') else 'To be announced', 'allotment', 0),
              ('Listing', lambda i: short(i['listing']) if i.get('listing') else 'To be announced', 1, 1), ('Price band', band, 1, 1), ('Lot size', lot, 'lot', 1),
              ('Subscribed', lambda i: sub_c(i.get('subscription')), 'subscription', 0)]
    done_c = [('Company', lambda i: company(i, f'Listed {short(i["listing"])}'), 1, 1), ('Close date', lambda i: short(i['close']) if i.get('close') else '—', 1, 0), ('Listed on', lambda i: short(i['listing']), 1, 0),
              ('Issue price', lambda i: pr(i.get('issue_price')), 1, 1), ('Listing price', lambda i: pr(i.get('listing_price')), 1, 1),
              ('Subscribed', lambda i: sub_c(i.get('subscription')), 'subscription', 0), ('Listing gain', gain, 1, 1)]
    asof = DATA.AS_OF
    groups = (('open', 'Current IPOs Open for Bidding', 'Current IPOs open for bidding, with dates, price band, lot size and smallest bid', live, live_c),
              ('upcoming', 'Upcoming IPO List: Dates and Price Band', 'Upcoming IPOs with bidding dates, price band and lot size', soon, soon_c),
              ('closed', 'Closed IPOs: Allotment and Listing Dates', 'Closed IPOs with allotment date, listing date and price band', wait, wait_c),
              ('listed', 'Listed IPOs: Listing Price and Gain', 'Listed IPOs with issue price, listing price and listing gain', done, done_c))
    blocks = ''
    for key, label, cap, rows, spec in groups:
        slug, name = {'open': ('current', 'Current'), 'upcoming': ('upcoming', 'Upcoming'), 'closed': ('closed', 'Closed'), 'listed': ('listed', 'Listed')}[key]
        if not rows or (only and key != only): continue   # a heading over nothing says less than no heading
        shown = rows if (only or full or key in ('open', 'upcoming')) else rows[:HUB_ROWS]
        use = [c for c in spec if c[2] == 1 or has(shown, c[2])]   # no column of dashes: it is judged on the rows on screen
        heads = [(c[0], c[3]) for c in use]
        if only:   # a list page: the table alone (the page has the heading), no View all
            blocks += f'<div id="{key}-ipos" data-ds-filter-group>' + issue_table(cap, heads, [(i['kind'], [c[1](i) for c in use]) for i in rows]) + '</div>'
            continue
        view = '' if full else f'<a class="ds-card-foot" href="/ipo/{slug}-ipos">View all {name} IPOs</a>'
        blocks += (f'<div class="ds-group" id="{key}-ipos" data-ds-filter-group><h2>{label}<small>({len(rows)})</small></h2>'
                   + issue_table(cap, heads, [(i['kind'], [c[1](i) for c in use]) for i in shown], view) + '</div>')
    return blocks, (len(live), len(soon), len(wait), len(done))


def more(card, n):
    """A card with a table: the first n rows, and a See more button for the rest (the design system's See more pattern)."""
    return card.replace('<div class="ds-card ds-card--flush">', f'<div class="ds-card ds-card--flush" data-ds-more="{n}">', 1)[:-6] + '<button class="ds-card-foot" type="button" data-ds-more-btn>See more</button></div>'


def slug_of(i):
    """The issue's address under /ipo: the live site's slug where it was checked (src/ipo_data.py SLUGS), else the name as the live site writes it (lower case, hyphens, -ltd; no -ltd for a trust)."""
    n = i['name']
    return DATA.SLUGS.get(n) or re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-') + ('' if n.endswith('Trust') else '-ltd')


def href(i):
    return '/ipo/' + slug_of(i)


def linked(i):
    """The company name as a link to the issue's page."""
    return f'<a class="ds-link" href="{href(i)}">{E(i["name"])}</a>'


def smallest_bid(i):
    """The smallest bid in rupees: 1 lot for Mainboard, the lots as given (two for SME) otherwise; None when it is not known (no guess)."""
    n = i.get('min_lots') or (1 if i['kind'] == 'mainboard' else None)
    top = i['band'][1] if i.get('band') else i.get('issue_price')
    return n * i['lot'] * top if n and i.get('lot') and top else None


def band_txt(i):
    b = i.get('band')
    if b: return f'{rs(b[0])} to {rs(b[1])}'
    return f'{rs(i["issue_price"])} (fixed price)' if i.get('issue_price') else None


def calendar():
    """The dates still ahead, from src/ipo_data.py, as one compact table row per date: what opens, closes, is allotted and lists that day. Hidden when nothing is ahead."""
    today = (DATA.AS_OF or '')[:10]
    days = {}
    for i in DATA.ISSUES:
        for key, k in (('open', 0), ('close', 1), ('allotment', 2), ('listing', 3)):
            if i.get(key) and i[key] >= today: days.setdefault(i[key], [[], [], [], []])[k].append(linked(i))
    if not days: return ''
    kinds = [('Bidding opens', 'info', 'open', 'open'), ('Bidding closes', 'warning', 'close', 'close'), ('Allotment', '', 'allot', 'allotment'), ('Listing', 'success', 'list', 'listing')]
    full = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    monf = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    first = datetime.date.fromisoformat(min(days)); last = datetime.date.fromisoformat(max(days))
    start = first - datetime.timedelta(days=first.weekday())
    weeks = ((last - start).days // 7) + 1
    first_on = min(days)
    rows = ''
    for w in range(weeks):
        cells = ''
        for k in range(7):
            dt = start + datetime.timedelta(days=w * 7 + k); d = dt.isoformat()
            tail = f'<small>{MON[dt.month - 1]}</small>' if dt.day == 1 or (w == 0 and k == 0) else ''
            if d in days:
                c = days[d]
                marks = ''.join(f'<i class="ds-cal-mark ds-cal-{cls}">{len(c[j])}</i>' for j, (_, _, cls, _) in enumerate(kinds) if c[j])
                said = ', '.join(f'{len(c[j])} {word}' for j, (_, _, _, word) in enumerate(kinds) if c[j])
                on = d == first_on
                cur = ' aria-current="date"' if on else ''
                cells += (f'<td><a class="ds-cal-day{" is-on" if on else ""}" href="#cal-{d}" data-ds-cal-day="{d}"{cur}><small class="ds-phone-only">{full[dt.weekday()][:3]}</small><b>{dt.day}{tail}</b>'
                          f'<span class="ds-cal-marks" aria-hidden="true">{marks}</span><span class="ds-sr-only">{dt.day} {monf[dt.month - 1]}: {said}</span></a></td>')
            else:
                cells += f'<td><span class="ds-cal-day"><b>{dt.day}{tail}</b></span></td>'
        rows += f'<tr>{cells}</tr>'
    head = ''.join(f'<th scope="col">{x}</th>' for x in ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'))
    key = '<ul class="ds-cal-key">' + ''.join(f'<li class="ds-cal-{cls}">{h}</li>' for h, _, cls, _ in kinds) + '</ul>'
    grid = f'<div>{key}<table class="ds-cal-table"><caption class="ds-sr-only">IPO calendar: days with a bidding, allotment or listing date</caption><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
    items = ''
    for d, cols_ in sorted(days.items()):
        dt = datetime.date.fromisoformat(d)
        lines = ''.join(f'<p><span class="ds-table-tag{" ds-table-tag--" + tone if tone else ""}">{h}</span> <span>{", ".join(c)}</span></p>' for (h, tone, _, _), c in zip(kinds, cols_) if c)
        items += (f'<li class="ds-event{" is-on" if d == first_on else ""}" id="cal-{d}" data-day="{d}"><div class="ds-event-date"><b>{dt.day}</b><small>{MON[dt.month - 1]}</small></div>'
                  f'<div class="ds-event-main"><b><time datetime="{d}">{full[dt.weekday()]}</time></b>{lines}</div></li>')
    panel = f'<div class="ds-card ds-card--flush ds-cal-days" tabindex="0" role="region" aria-label="IPOs by date, scrollable"><ul class="ds-events">{items}</ul></div>'
    card = f'<div class="ds-cal" data-ds-cal>{grid}{panel}</div>'
    sec = D.section('ipo-calendar', f'IPO Calendar {YEAR}: Bidding, Allotment and Listing Dates', card +
                     '<p class="ds-asof">Past dates are in the IPO list above.</p>',
                     'Pick a date to see which IPOs open for bidding, close, are allotted or list that day. Select an IPO name for its details.', band=True)
    return sec


def dash_stats(counts, issues=None):
    """The IPO dashboard tiles (the hub and every list page): how many are open, upcoming and closed, and how many listed in gain or loss."""
    n_open, n_soon, n_wait, n_done = counts
    asof_d = (DATA.AS_OF or '')[:10]
    pr_ = [i for i in (DATA.ISSUES if issues is None else issues) if i['status'] == 'closed' and i.get('listing') and i['listing'] <= asof_d and i.get('listing_price') and i.get('issue_price')]
    up_, down_ = sum(1 for i in pr_ if i['listing_price'] >= i['issue_price']), sum(1 for i in pr_ if i['listing_price'] < i['issue_price'])
    tone = lambda n, k: f'<span class="ds-change ds-change--plain ds-change--{k}">{n}</span>'
    return ('<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--scroll ds-stats--web-5" aria-label="IPO count by status">' + S.stat('Current IPOs', n_open) + S.stat('Upcoming IPOs', n_soon) + S.stat('Closed IPOs', n_wait)
            + S.stat('Listed in gains', tone(up_, 'up')) + S.stat('Listed in loss', tone(down_, 'down')) + '</dl>')


def ipo_list():
    panels, counts = lists()
    have = bool(DATA.ISSUES)
    n_open, n_soon, n_wait, n_done = counts
    chips = ('<div class="ds-chips" data-ds-chipfilter="#ipo-rows" role="group" aria-label="Filter IPOs by type"><button type="button" aria-pressed="true" data-value="all">All</button>'
             '<button type="button" aria-pressed="false" data-value="mainboard">Mainboard</button><button type="button" aria-pressed="false" data-value="sme">SME</button></div>') if have else ''
    stats = dash_stats(counts) if have else ''
    have_ids = {x[0] for x in sections()}
    nav = (('open-ipos', 'Current', n_open), ('upcoming-ipos', 'Upcoming', n_soon), ('closed-ipos', 'Closed', n_wait), ('listed-ipos', 'Listed', n_done),
           ('ipo-calendar', 'Calendar', None), ('allotment', 'Allotment status', None), ('subscription-gmp', 'Subscription', None))
    bar = ('<nav class="ds-link-list ds-link-list--pills ds-link-list--scroll" aria-label="Jump to a section">' + ''.join(f'<a class="ds-link" href="#{h}">{t}{f" ({n})" if n else ""}</a>' for h, t, n in nav
           if (n is None and h in have_ids) or n) + '</nav>') if have else ''
    row = f'<div class="ds-section-head">{bar}{chips}</div>' if have else ''
    return (f'<section class="ds-section" id="ipo-list"><h2>IPO Dashboard {YEAR}: Current, Upcoming and Listed IPOs</h2>{stats}{row}'
            f'<div id="ipo-rows">{panels}</div><p class="ds-asof" data-ds-empty hidden>No IPOs of this type right now.</p></section>\n'), counts


def steps(items):
    return '<ol class="ds-steps">' + ''.join(f'<li><div><b>{E(n)}</b><p>{t}</p></div></li>' for n, t in items) + '</ol>'


def timeline(items):
    """items: (title, text) or (day, title, text); the day goes in front of the title."""
    rows = ''.join(f'<li><div><b>{E(it[0] + ": " + it[1]) if len(it) == 3 else E(it[0])}</b><p>{it[-1]}</p></div></li>' for it in items)
    return f'<ol class="ds-steps ds-steps--stack">{rows}</ol>'


def item(n, i):
    """One ItemList entry: the issue, with the address of its page when it has one."""
    d = {'@type': 'ListItem', 'position': n + 1, 'name': i['name']}
    d['url'] = S.DOMAIN + href(i)
    return d


def ld():
    org = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO,
           'identifier': {'@type': 'PropertyValue', 'propertyID': 'SEBI registration (stock broker)', 'value': 'INZ000036136'}}
    page = {'@type': 'WebPage', '@id': URL + '#page', 'url': URL, 'name': TITLE, 'description': DESC, 'inLanguage': 'en-IN',
            'dateModified': UPDATED_ISO, 'publisher': {'@id': S.DOMAIN + '/#org'}, 'breadcrumb': {'@id': URL + '#crumbs'}}
    crumbs = {'@type': 'BreadcrumbList', '@id': URL + '#crumbs', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': S.DOMAIN + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'IPOs', 'item': URL}]}
    howto = {'@type': 'HowTo', 'name': 'How to apply for an IPO with Indiabulls Securities', 'step': [
        {'@type': 'HowToStep', 'position': i + 1, 'name': n, 'text': html.unescape(re.sub(r'<[^>]+>', '', t)), 'url': URL + '#how-to-apply'} for i, (n, t) in enumerate(APPLY)]}
    faq = {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQS]}
    graph = [org, page, crumbs, howto, faq]
    live = [i for i in DATA.ISSUES if i['status'] in ('open', 'upcoming')]
    if live:   # the list is real data: say so in the markup too
        graph.append({'@type': 'ItemList', '@id': URL + '#issues', 'name': 'Live and upcoming IPOs', 'numberOfItems': len(live),
                      'itemListElement': [item(n, i) for n, i in enumerate(live)]})
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)


def top_html(h1=None, lead=None, facts=None, name='IPO', secs=None, watch='#ipo-list', depth=0):
    facts = facts or [('Retail limit', '₹2 lakh'), ('Listing after close', 'T+3'), ('Pay with', 'UPI'), ('Account needed', 'Demat')]
    fx = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in facts)
    hero = f'''<section class="ds-hero ds-dots-host ds-dots-host--page" id="top" aria-labelledby="h1">
  <canvas class="ds-dots" data-ds-dots aria-hidden="true"></canvas>
  <div class="ds-hero-copy">
    <h1 class="ds-hero-title" id="h1">{h1 or H1}</h1>
    <p class="ds-hero-lead">{lead or LEAD}</p>
    <form class="ds-hero-form" action="{ONB}" method="post">
      <div class="ds-field"><label for="hero-mobile">Mobile number</label><div class="ds-field-control"><span class="ds-field-prefix" id="hero-mobile-cc">+91</span><input id="hero-mobile" name="mobile" type="tel" inputmode="numeric" autocomplete="tel-national" pattern="[6-9][0-9]{{9}}" maxlength="10" placeholder="10-digit mobile number" title="A 10-digit Indian mobile number" required aria-describedby="hero-mobile-cc"></div></div>
      <button class="ds-button ds-button--primary" type="submit">Open free Demat account</button>
    </form>
  </div>
  {D.hero_art(SHOTS)}
  <dl class="ds-hero-facts">{fx}</dl>
</section>
'''
    hero = hero.replace('src="img/', 'src="' + '../' * depth + 'img/')   # a list page sits one folder down
    return hero + S.secbar_plain(name, secs or sections(), watch)


def main_html():
    flip = itertools.cycle([True, False])   # sections alternate plain and banded in the order they appear
    sec = lambda *a, **k: D.section(*a, **{**k, 'band': next(flip)})
    bnd = lambda: ' ds-section--band' if next(flip) else ''
    listing, _ = ipo_list()
    cal = calendar(); next(flip)
    why_us = '<ul class="ds-features ds-features--compact">' + ''.join(f'<li>{D.icon(i)}<span>{t}</span></li>' for i, t in WHY_US) + '</ul>'
    how = sec('how-to-apply', 'How to Apply for an IPO Online with UPI in 5 Steps', D.steps(APPLY, ARTS) + why_us +
              '<p class="ds-asof">No Demat account yet? <a class="ds-link" href="/open-demat-account">Open one free</a> with paperless KYC in about 10 minutes, then come back to apply.</p>',
              'You can apply for an IPO online in five steps in the Indiabulls Securities app. You need a Demat account, a PAN and a UPI ID. Bids can be changed or cancelled until the issue closes.')
    docs = sec('documents', 'Documents Required to Apply for an IPO',
               '<dl class="ds-stats ds-stats--tiles ds-stats--web-4">' + ''.join(S.stat(k, v) for k, v in NEED) + '</dl>' +
               '<p class="ds-asof">Only one application per PAN is allowed in an issue. Allotted shares are credited to your Demat account. For bids above ₹5 lakh, or without UPI, use ASBA through net banking. The amount is blocked, not debited, until the shares are allotted.</p>',
               'Four things, all online. There are no forms to print.')
    who = sec('who-can-invest', 'IPO Eligibility: Who Can Apply (Retail, NII, QIB)', RESERVE +
              text_table('IPO investor categories: retail, NII, QIB, anchor and employee', ['Category', 'Who it is', 'Application size', 'Share of the issue'], ELIGIBLE, fold=True, stack=True) +
              '<p class="ds-asof">The 35 / 15 / 50 split applies to companies that meet SEBI\'s profit rules; the offer document gives the exact split. '
              'As a retail investor you need a PAN, a <a class="ds-link" href="/open-demat-account">Demat account</a> and a UPI-linked bank account.</p>',
              'Any resident individual, NRI, HUF, company or institution with a PAN and a Demat account can apply. The category you apply in depends on who you are and how much you bid.')
    price = sec('price-band-lot', 'IPO Price Band, Lot Size and Minimum Investment',
                '<div class="ds-group"><h3>Worked example: a ₹270 to ₹290 band and a 50-share lot</h3><dl class="ds-stats ds-stats--tiles ds-stats--scroll ds-stats--web-3">' + ''.join(S.stat(k, v) for k, v in EXAMPLE) + '</dl></div>'
                '<div class="ds-group"><h3>IPO price band terms</h3>' + text_table('IPO price band, lot size, smallest bid and cut-off price explained', ['Term', 'What it is', 'What it means for you'], BAND, fold=True) + '</div>' +
                '<p class="ds-asof">Applying for more lots does not improve your chance of allotment in the retail category.</p>',
                'The minimum investment in an IPO is one lot at the top of the price band. Three numbers decide it: the price band, the lot size and the smallest bid that follows from them.')
    ways = [(ic, t, x) for ic, (t, x) in zip(('smartphone', 'link', 'apartment', 'account-balance-wallet'), CHECK)]
    allot = sec('allotment', 'IPO Allotment Status: How to Check Result Online',
                '<div class="ds-group"><h3>What happens after an IPO closes</h3>' + steps([(f'{d}: {t}', x) for d, t, x in POST]) + '</div>'
                '<div class="ds-group"><h3>Four ways to check your IPO allotment status</h3>' + D.features(ways, 2) + '</div>'
                '<p class="ds-asof">T is the day the issue closes. T+1, T+2 and T+3 count working days. The registrar publishes the allotment on T+1.</p>',
                'Since SEBI\'s T+3 rule, an issue lists three working days after it closes. This is what happens to your shares and your money on each day, and where to see the result. More in our guide to <a class="ds-link" href="/blog/how-to-check-ipo-allotment-status-online">checking IPO allotment status online</a>.')
    status = sec('application-status', 'IPO Application Status Meaning: Ordered, Allotted, Failed', text_table('IPO application status meanings: Ordered, Approved, Allotted, Not allotted, Failed and Cancelled', ['Status', 'What it means'], STATUS_ROWS, stack=True) +
                 '<p class="ds-asof">Statuses are those of the Applied tab in the Indiabulls Securities app. After the issue closes, allotment is finalised on T+1.</p>',
                 'The Applied tab in the app shows where each of your bids stands.')
    what = (f'<section class="ds-section{bnd()} ds-split" id="what-is-ipo"><div class="ds-split-intro"><h2>What Is an IPO? Full Form, Meaning and How It Works</h2>'
            '<p class="ds-prose">An initial public offering (IPO) is when a private company offers its shares to the public for the first time and becomes a listed company.</p>'
            '<p class="ds-prose">The company files an offer document with SEBI, announces a price band and a lot size, and takes bids, usually for three working days. After the issue closes, '
            'shares go to the successful applicants and are listed on the stock exchange, where anyone can buy and sell them.</p></div>'
            f'<div>{D.art("ipo-listing", "wide")}<h3>From filing to listing</h3>{timeline(FILING)}</div></section>\n')
    def tab(k, t, on):
        extra = '' if on else ' tabindex="-1"'
        return f'<button type="button" role="tab" id="tab-{k}" aria-controls="p-{k}" aria-selected="{"true" if on else "false"}"{extra} data-value="{k}">{t}</button>'
    types = sec('types', 'Types of IPO: Mainboard vs SME, Fixed Price vs Book Building',
                '<div class="ds-tabs" role="tablist" aria-label="Types of IPOs">' + tab('mainboard-vs-sme', 'Mainboard vs SME', True) + tab('fixed-vs-book-building', 'Fixed price vs book building', False) + '</div>'
                '<div role="tabpanel" id="p-mainboard-vs-sme" aria-labelledby="tab-mainboard-vs-sme" data-hash="mainboard-vs-sme">'
                '<p class="ds-prose">The two kinds differ in the size of the company, what it must meet to list and who usually applies.</p>' +
                text_table('Mainboard IPO vs SME IPO: company size, capital, smallest application and listing', ['', 'Mainboard IPO', 'SME IPO'], TYPES, stack=True) +
                '<p class="ds-asof">SME issues carry more risk for most investors: smaller companies, thinner trading and larger lots.</p></div>'
                '<div role="tabpanel" id="p-fixed-vs-book-building" aria-labelledby="tab-fixed-vs-book-building" data-hash="fixed-vs-book-building">'
                '<p class="ds-prose">The two ways a company can set the price of its shares in an IPO.</p>' +
                text_table('Fixed price IPO vs book building IPO: how the price is set and what it means for you', ['', 'Fixed price IPO', 'Book building IPO'], METHODS, stack=True) +
                '<p class="ds-asof">The offer document of each issue says which method it uses.</p></div>')
    evaluate = sec('evaluate', 'How to Analyse an IPO: 9 Checks Before You Apply',
                   '<div class="ds-group"><h3>9 checks before you apply</h3>' + D.features(EVALUATE, 3) + '</div>'
                   '<div class="ds-group"><h3>Risks of investing in IPOs</h3>' + D.features(RISKS, 4, plain=True) +
                   '<p class="ds-asof">Investments in securities are subject to market risks. Read all offer documents carefully before you invest.</p></div>',
                   'Not every new IPO is a good investment. Read the red herring prospectus and weigh these nine checks before you apply. After the shares list, see <a class="ds-link" href="/blog/post-ipo-trading-strategies">what to look for after listing</a>.')
    subs = sec('subscription-gmp', 'IPO Subscription Status and GMP Explained',
               '<ul class="ds-features ds-features--web-2"><li><span class="ds-features-icon" aria-hidden="true"><i class="ds-icon ds-icon--bar-chart"></i></span><div><h3>IPO subscription status</h3><p>Shows how many times the shares on offer have been bid for, overall and by category (retail, NII and QIB). It updates while the issue is open. Heavy demand does not guarantee a listing gain, and it lowers your chance of allotment.</p></div></li>'
               '<li><span class="ds-features-icon" aria-hidden="true"><i class="ds-icon ds-icon--info"></i></span><div><h3>IPO GMP (grey market premium)</h3><p>An unofficial price quoted in an unregulated market before the shares list. It cannot be verified, has no regulatory protection and is not a forecast of the listing price.</p></div></li></ul>',
               'Two numbers that people look for during every issue, and what each one does and does not tell you.')
    gloss = sec('glossary', 'IPO Glossary: ASBA, RHP, Anchor Investor and More', more(text_table('IPO glossary: terms and what they mean', ['Term', 'What it means'], GLOSSARY, stack=True), 5),
                'In alphabetical order, as you will see them in an offer document or on an application screen.')
    pics = {'/blog/offer-for-sale-ofs': ('offer-for-sale-in-ipo.jpg', 720, 368, 'Share certificates passing through a bell marked OFS to a group of investors'),
            '/blog/what-is-ipo-prospectus': ('ipo-prospectus-explained.jpg', 358, 187, 'An IPO prospectus with a magnifying glass and a rising chart'),
            '/blog/post-ipo-trading-strategies': ('post-ipo-trading-guide.jpg', 358, 187, 'The word IPO in a ring above an open hand and a rising arrow')}
    byhref = {g[0]: g for g in GUIDES}
    more_ = lambda href, t: f'<p class="ds-link-list"><a class="ds-link ds-link--arrow" href="{href}" aria-label="Read more: {E(t)}">Read more</a></p>'
    cards = ''.join(f'<li><img src="img/blog/{f}" width="{w}" height="{h}" alt="{E(al)}" loading="lazy"><div><h3>{E(byhref[href][1])}</h3><p>{E(byhref[href][2])}</p>{more_(href, byhref[href][1])}</div></li>'
                    for href, (f, w, h, al) in pics.items())
    guides = sec('guides', 'IPO Guides: Prospectus, Allotment and Listing',
                 f'<ul class="ds-features ds-features--media ds-features--web-3">{cards}</ul>'
                 '<p class="ds-link-list"><a class="ds-link ds-link--arrow" href="/blog">View all blogs</a></p>',
                 'Longer reads from our blog on the topics people ask about most.')
    acc = ''.join(f'<details class="ds-accordion" name="faq" data-filter="{k}"><summary>{E(q)}</summary><div class="ds-accordion-body"><p>{E(_ASKED[q])}</p></div></details>' for k, _, qs in TOPICS for q in qs)
    fchips = ('<div class="ds-chips" data-ds-chipfilter="#faq-list" role="group" aria-label="Filter FAQs by topic"><button type="button" aria-pressed="true" data-value="all">All</button>'
              + ''.join(f'<button type="button" aria-pressed="false" data-value="{k}">{t}</button>' for k, t, _ in TOPICS) + '</div>')
    faq = (f'<section class="ds-section{bnd()} ds-split" id="faq"><div class="ds-split-intro"><h2>IPO FAQs: Apply, Allotment, Listing and Risks</h2>'
           '<p class="ds-prose">Quick answers to what people ask before they apply, while the issue is open and after it closes. Still unsure? Call us on 022-61446300 or visit '
           f'<a class="ds-link" href="/support">Help and Support</a>.</p></div><div>{fchips}<div id="faq-list">' + acc + '</div></div></section>\n')
    expert = sec('expert-guidance', 'Expert Guidance for Confident IPO Investing',
                 D.features([('newspaper', 'Expert advice', 'Access to market updates and insights.'), ('call', 'Dedicated support', 'Guidance aligned to your investment goals.'),
                             ('monitoring', 'In-depth research', 'Access to comprehensive fund analysis and market reports.')], 3, plain=True),
                 'Need support with your investments? Our Assisted Brokerage Model pairs you with a Relationship Manager for personalised guidance.')
    band_ = (f'<aside class="ds-cta ds-cta--inline ds-cta--band" aria-label="Open a demat account"><div><h2>Open a Demat Account and Apply for IPOs in Minutes</h2>'
             f'<p>Open a free Demat account with paperless KYC, then bid with your UPI ID.</p></div>'
             f'<a class="ds-button ds-button--primary" href="{ONB}" rel="noopener">Open free Demat account</a></aside>\n')
    also = '<p class="ds-link-list"><span>Also see:</span>' + ''.join(f'<a class="ds-link" href="{h}">{t}</a>' for h, t in ALSO) + '</p>\n'
    return listing + cal + how + docs + who + price + allot + status + what + types + evaluate + subs + gloss + guides + faq + expert + band_ + also


LISTS = {
    'open': dict(slug='current-ipos', name='Current IPOs', title=f'Current IPOs {YEAR}: Open IPOs Today, Price Band | Indiabulls',
                 desc='IPOs open today, Mainboard and SME, with bidding dates, price band, lot size, minimum investment and subscription status. Apply for an IPO online with UPI.',
                 h1=f'Current IPOs {YEAR}: <span>Open for Bidding</span>', lead='Every IPO open for bidding now, with dates, price band, lot size and smallest bid. Apply online with UPI.',
                 h2='Current IPOs Open for Bidding', about='How to Apply for a Current IPO',
                 intro='Apply while the issue is open. You can change or cancel a bid until it closes.',
                 text=['A current IPO is an issue that is open for bidding. Pick one from the list, choose your lots and price in the Indiabulls Securities app, and approve the UPI mandate. The amount is blocked, not debited, until shares are allotted.',
                       'Check the offer document, the price band and the subscription before you bid. Subscription shows how many times the shares on offer have been bid for. See <a class="ds-link" href="/ipo#how-to-apply">how to apply for an IPO online</a> and <a class="ds-link" href="/ipo#subscription-gmp">what IPO subscription status means</a>.']),
    'upcoming': dict(slug='upcoming-ipos', name='Upcoming IPOs', title=f'Upcoming IPO List {YEAR}: Dates and Price Band | Indiabulls',
                 desc='Upcoming IPO list of Mainboard and SME issues with open and close dates, price band, lot size and issue size. Plan your bid and apply online with UPI.',
                 h1=f'Upcoming IPO List {YEAR}: <span>Dates and Price Band</span>', lead='Upcoming IPOs with bidding dates, price band and lot size. Plan your bid, then apply online with UPI.',
                 h2='Upcoming IPO List: Dates and Price Band', about='What an Upcoming IPO Means',
                 intro='Announced, but bidding has not opened yet.',
                 text=['An upcoming IPO has been announced but is not open for bidding yet. The company files its offer document with SEBI and announces the price band and lot size shortly before the issue opens.',
                       'Keep a Demat account and a UPI ID ready. The <a class="ds-link" href="/ipo#ipo-calendar">IPO calendar</a> shows when each issue opens, closes, is allotted and lists. No Demat account yet? <a class="ds-link" href="/open-demat-account">Open one free</a>.']),
    'closed': dict(slug='closed-ipos', name='Closed IPOs', title=f'Closed IPOs {YEAR}: Allotment Status and Listing Date | Indiabulls',
                 desc='IPOs that have closed for bidding, with allotment and listing dates and price band. See how allotment works and check your IPO allotment status online.',
                 h1=f'Closed IPOs {YEAR}: <span>Allotment and Listing Dates</span>', lead='IPOs that have closed for bidding, with allotment and listing dates. Check your allotment status online.',
                 h2='Closed IPOs: Allotment and Listing Dates', about='After an IPO Closes: Allotment and Listing',
                 intro='Bidding is over. These issues are waiting for allotment and listing.',
                 text=['Once bidding closes, the registrar finalises the allotment. Allotted shares are credited to your Demat account and, if you were not allotted, the blocked amount is released. Since SEBI\'s T+3 rule, the shares list three working days after the issue closes.',
                       'See <a class="ds-link" href="/ipo#allotment">how to check IPO allotment status online</a> and <a class="ds-link" href="/ipo#application-status">what each application status means</a>.']),
    'listed': dict(slug='listed-ipos', name='Listed IPOs', title=f'Listed IPOs {YEAR}: Listing Price, Gain and Loss | Indiabulls',
                 desc='The latest IPOs listed on NSE and BSE, with issue price, listing price and listing gain or loss. See how each new issue opened on its listing day.',
                 h1=f'Listed IPOs {YEAR}: <span>Listing Price and Gain</span>', lead='IPOs that have listed, with issue price, listing price and listing gain. See how each issue opened.',
                 h2='Listed IPOs: Listing Price and Gain', about='Reading Listing Price and Listing Gain',
                 intro='A record of how each issue opened, not a forecast.',
                 text=['Listing gain compares the price at which the shares opened on the listing day with the issue price. A positive gain means the shares opened above the issue price; a negative one means they opened below it.',
                       'A listing gain says how an issue opened, not how it will trade later. Weigh the business, the price and the risks before you apply: see <a class="ds-link" href="/ipo#evaluate">how to analyse an IPO</a>.']),

}


def names(rows, n=6):
    return ', '.join(i['name'] for i in rows[:n]) + (f' and {len(rows) - n} more' if len(rows) > n else '')


def faq_open(b):
    live = b[0]
    q1 = ('Which IPOs are open for bidding now?', (f'As of {day(DATA.AS_OF)} these IPOs are open: {names(live)}. Each one closes on its own date, shown in the list above.' if live else f'As of {day(DATA.AS_OF)} no IPO is open for bidding. See the upcoming list for the issues that open next.'))
    return [q1, ('Does a high subscription figure mean I will get shares?', 'No. Subscription shows how many times the shares on offer have been bid for, so a figure above 1x means there are more bids than shares. In the retail part an oversubscribed issue is allotted by lottery, so a high figure lowers your chance of allotment.'),
            ('Should I wait for the last day to apply?', 'You can bid on any day the issue is open and change or cancel until the cut-off time on the closing day. Bidding early leaves time to approve the UPI request, which expires after a short time. In a book-built issue the final price is set from the demand across the whole window, so the day you bid does not change what you pay.')]


def faq_upcoming(b):
    soon = b[1]
    q1 = ('Which IPOs open next?', (f'As of {day(DATA.AS_OF)} the next IPOs to open are: ' + '; '.join(f'{i["name"]} on {day(i["open"])}' for i in soon[:4]) + '. The full list with price bands is above.' if soon else 'No IPO with announced dates is waiting to open right now. New issues appear here as soon as the company announces its dates.'))
    return [q1, ('Why can the dates or price band of an upcoming IPO change?', 'The company and its bankers fix the dates and the price band shortly before the issue opens, and an issue can be moved or withdrawn. Until the red herring prospectus is filed the figures are expected, not final, so check the offer document and this list again before you apply.'),
            ('Can I apply for an upcoming IPO before it opens?', 'No. Bids are accepted only while the issue is open for bidding. Until then, keep your Demat account, PAN and UPI ID ready so you can bid as soon as it opens.')]


def faq_closed(b):
    wait = b[2]
    q1 = ('Which IPOs are waiting for allotment or listing?', (f'As of {day(DATA.AS_OF)}: {names(wait)}. The table shows each issue\'s allotment and listing date.' if wait else f'As of {day(DATA.AS_OF)} every closed IPO has listed. See the listed IPOs for how each one opened.'))
    return [q1, ('Why is my allotment status not showing yet?', 'The registrar publishes the basis of allotment after the issue closes, usually on the next working day (T+1). Until then the status shows as pending. Check the registrar\'s website or the Applied tab in the app again after the allotment date.'),
            ('Does a high subscription mean the shares will list higher?', 'No. Subscription measures demand while bidding is open. The listing price is set by trading on the first day, and it can open above or below the issue price whatever the subscription was.')]


def faq_listed(b):
    return [('How is listing gain calculated?', 'Listing gain is the listing price divided by the issue price, minus one, shown as a percentage. Shares issued at ₹100 that open at ₹112 on the listing day show a gain of 12%. A listing price below the issue price is a listing loss.'),
            ('Does listing gain show how much I earned?', 'No. It compares only the opening price on the first day with the issue price. What you earn depends on the price you sell at, the number of shares you were allotted, the charges and the tax, and share prices keep changing after listing.'),
            ('Why do some listed IPOs show a dash for the listing price?', 'A dash means we do not hold a confirmed figure for that issue yet. The listing-day price is on the NSE and BSE websites.')]


def mix(rows):
    m = sum(1 for i in rows if i['kind'] == 'mainboard')
    return f'{m} Mainboard and {len(rows) - m} SME'


def today(key, b):
    """One paragraph from the data itself, so each list page says something of its own that changes with the list. Nothing when the list is empty."""
    rows = {'open': b[0], 'upcoming': b[1], 'closed': b[2], 'listed': b[3]}[key]
    if not rows: return ''
    link = lambda i: f'<a class="ds-link" href="{href(i)}">{E(i["name"])}</a>'
    n = len(rows); one = n == 1
    lead = f'As of {day(DATA.AS_OF)}, '
    if key == 'open':
        first = min(rows, key=lambda i: i.get('close') or '9999')
        out = lead + f'{n} IPO{" is" if one else "s are"} open for bidding: {mix(rows)}.'
        if first.get('close'): out += f' The next to close is {link(first)}, on {day(first["close"])}.'
        bid = [i for i in rows if i.get('subscription') is not None]
        if bid:
            top = max(bid, key=lambda i: i['subscription'])
            out += f' The most subscribed so far is {link(top)}, at {times(top["subscription"])}.'
    elif key == 'upcoming':
        out = lead + f'{n} IPO{" is" if one else "s are"} announced and not yet open: {mix(rows)}.'
        dated = [i for i in rows if i.get('open')]
        if dated:
            first = min(dated, key=lambda i: i['open'])
            out += f' The first to open is {link(first)}, on {day(first["open"])}.'
    elif key == 'closed':
        out = lead + f'{n} IPO{" has" if one else "s have"} closed and {"is" if one else "are"} waiting to list: {mix(rows)}.'
        dated = [i for i in rows if i.get('listing')]
        if dated:
            first = min(dated, key=lambda i: i['listing'])
            out += f' The next listing date is {day(first["listing"])}.'
    else:
        out = lead + f'this list has {n} listed IPO{"" if one else "s"}: {mix(rows)}.'
        priced = [i for i in rows if i.get('listing_price') and i.get('issue_price')]
        if priced:
            move = lambda i: i['listing_price'] / i['issue_price'] - 1
            up = sum(1 for i in priced if move(i) >= 0)
            hi, lo = max(priced, key=move), min(priced, key=move)
            out += f' Of the {len(priced)} with a listing price, {up} opened at or above the issue price and {len(priced) - up} below it.'
            if move(hi) > 0: out += f' The biggest listing gain is {link(hi)}, {gain(hi)}.'
            if move(lo) < 0: out += f' The biggest listing loss is {link(lo)}, {gain(lo)}.'
    return f'<p class="ds-prose">{out}</p>'


COLUMNS = {
    'open': ('How to read the current IPO list', [('Bidding dates', 'The days on which you can place, change or cancel a bid.'),
             ('Price band', 'The lowest and highest price per share you can bid.'), ('Lot size', 'The number of shares in one lot. You bid in whole lots.'),
             ('Smallest bid', 'The least money you need: at the top of the band, one lot for Mainboard and usually two for SME.'),
             ('Subscription', 'How many times the shares on offer have been bid for. Above 1x means more bids than shares.')]),
    'upcoming': ('How to read the upcoming IPO list', [('Bidding dates', 'The announced opening and closing days of the issue.'),
             ('Price band', 'The range you will be able to bid in once the issue opens.'), ('Lot size', 'The number of shares in one lot, when the company has announced it.'),
             ('Issue size', 'The total value of the shares on offer.'), ('Offer document', 'The prospectus, with the business, financials, risks and use of the money.')]),
    'closed': ('What the closed IPO dates mean', [('Close date', 'The last day of bidding.'),
             ('Allotment', 'The day the registrar finalises who gets shares.'), ('Listing', 'The day the shares start trading on the stock exchange.'),
             ('Subscribed', 'The final number of times the shares on offer were bid for.')]),
    'listed': ('How to read listed IPO performance', [('Issue price', 'The price at which shares were allotted to applicants.'),
             ('Listing price', 'The price at which the shares opened on the listing day.'), ('Listing gain', 'The change from issue price to listing price. A minus figure is a listing loss.'),
             ('Listed on', 'The first day of trading.')]),
}


def columns(key):
    h3, rows = COLUMNS[key]
    return f'<div class="ds-group"><h3>{h3}</h3>' + text_table(h3, ['Term', 'What it means'], rows, stack=True) + '</div>'


MORE_FAQS = {
    'open': [('How much money do I need to apply for an IPO?', 'For a Mainboard IPO it is one lot at the top of the price band, which SEBI keeps between ₹14,000 and ₹15,000. SME IPOs usually need two lots, above ₹2 lakh. The exact figure depends on the lot size and price of each issue.'),
             ('Is the money debited when I apply for an IPO?', 'No. The bid amount is blocked in your bank account through UPI or ASBA. It is debited only if shares are allotted to you, and released if they are not.'),
             ('Can I change or cancel an IPO bid?', 'Yes, while the issue is open and until the cut-off time on the closing day. After the issue closes the bid cannot be changed.')],
    'upcoming': [('Can I apply for an IPO before it opens?', 'Bidding runs between the opening and closing dates of the issue. Before then, keep your Demat account and UPI ID ready and read the offer document.'),
             ('What is the difference between a DRHP and an RHP?', 'The draft red herring prospectus (DRHP) is the offer document the company first files with SEBI. The red herring prospectus (RHP) is published with the price band and dates, shortly before the issue opens.'),
             ('Why do some upcoming IPOs show no price band or lot size?', 'The company has not announced them yet. They are published shortly before bidding opens.')],
    'closed': [('How do I check IPO allotment status?', 'Open the website of the registrar named in the offer document and enter your PAN or application number, or use the BSE or NSE allotment page. In the Indiabulls Securities app, see the Applied tab.'),
             ('When is the blocked money released if I am not allotted?', 'The amount blocked through UPI or ASBA is released once the allotment is finalised, usually by the second working day after the issue closes (T+2).'),
             ('When do closed IPOs list on the stock exchange?', 'On the third working day after the issue closes (T+3). The listing date of each issue is in the list above.')],
    'listed': [('Can I sell IPO shares on the listing day?', 'Yes. Once the allotted shares are in your Demat account you can sell them as soon as trading starts.'),
             ('Are IPO listing gains taxed?', 'Yes. Profit on shares sold within 12 months of allotment is a short-term capital gain, and on shares held longer it is a long-term capital gain.'),
             ('Does a listing loss mean the company is weak?', 'Not by itself. The listing price reflects the price of the issue, demand and the market on that day. Read the business, financials and risks before you decide.')],
}

LIST_FAQS = {k: (lambda b, f=f, k=k: f(b) + MORE_FAQS[k]) for k, f in (('open', faq_open), ('upcoming', faq_upcoming), ('closed', faq_closed), ('listed', faq_listed))}

RELATED = {'open': [('price-band-lot', 'Price band, lot size and minimum investment'), ('documents', 'Documents required to apply'), ('evaluate', 'How to analyse an IPO'), ('ipo-calendar', 'IPO calendar')],
           'upcoming': [('how-to-apply', 'How to apply for an IPO online'), ('documents', 'Documents required to apply'), ('evaluate', 'How to analyse an IPO'), ('types', 'Mainboard vs SME IPO')],
           'closed': [('ipo-calendar', 'IPO calendar'), ('subscription-gmp', 'IPO subscription status and GMP'), ('types', 'Mainboard vs SME IPO'), ('glossary', 'IPO glossary')],
           'listed': [('allotment', 'IPO allotment and listing timeline'), ('subscription-gmp', 'IPO subscription status and GMP'), ('ipo-calendar', 'IPO calendar'), ('glossary', 'IPO glossary')]}   # hub guides not already linked in the page's text

CTA = (f'<aside class="ds-cta ds-cta--inline ds-cta--band" aria-label="Open a demat account"><div><h2>Open a Demat Account and Apply for IPOs in Minutes</h2>'
       f'<p>Open a free Demat account with paperless KYC, then bid with your UPI ID.</p></div>'
       f'<a class="ds-button ds-button--primary" href="{ONB}" rel="noopener">Open free Demat account</a></aside>\n')
ORG = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO,
       'identifier': {'@type': 'PropertyValue', 'propertyID': 'SEBI registration (stock broker)', 'value': 'INZ000036136'}}


def faq_block(items, name):
    acc = ''.join(f'<details class="ds-accordion" name="faq"><summary>{E(q)}</summary><div class="ds-accordion-body"><p>{E(a)}</p></div></details>' for q, a in items)
    return (f'<section class="ds-section ds-split" id="faq"><div class="ds-split-intro"><h2>{E(name)}: FAQs</h2><p class="ds-prose">Quick answers before you apply. All the questions are in the <a class="ds-link" href="/ipo#faq">IPO FAQs</a>.</p></div>'
            f'<div id="faq-list">{acc}</div></section>\n')


def page_ld(url, title, desc, crumbs, items, extra=None):
    """The graph of a page under /ipo: organisation, page, breadcrumb, its own FAQs and (when given) its list of issues."""
    graph = [ORG, {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'en-IN', 'dateModified': UPDATED_ISO,
                   'publisher': {'@id': S.DOMAIN + '/#org'}, 'breadcrumb': {'@id': url + '#crumbs'}},
             {'@type': 'BreadcrumbList', '@id': url + '#crumbs', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': n, 'item': u} for k, (n, u) in enumerate(crumbs)]},
             {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}]
    if extra: graph.append(extra)
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)


def about_split(sid, h2, intro_html, body_html, guides):
    g = ''.join(f'<a class="ds-link ds-link--arrow" href="{h if h.startswith("/") else "/ipo#" + h}">{t}</a>' for h, t in guides)
    return (f'<section class="ds-section ds-section--band ds-split" id="{sid}"><div class="ds-split-intro"><h2>{h2}</h2>{intro_html}</div>'
            f'<div>{body_html}<div class="ds-group"><h3>Related guides</h3><p class="ds-link-list">{g}</p></div></div></section>\n')


def list_page(key):
    """One full list (current, upcoming, closed or listed) as a page of its own, laid out like the hub's dashboard: its heading and count, the tiles, the lists as pills, the chips and the table; then a short explainer and its own FAQs."""
    c = LISTS[key]; url = URL + '/' + c['slug']
    b = buckets(DATA.ISSUES)
    n = dict(zip(('open', 'upcoming', 'closed', 'listed'), (len(x) for x in b)))
    secs = [('ipo-list', c['name']), ('about', 'About'), ('faq', 'FAQs')]
    top = (f'<section id="top" aria-label="{c["name"]}"><div class="ds-price-block"><h1 class="ds-price-block-title">{re.sub("</?span>", "", c["h1"])} <span>({n[key]})</span></h1>'
           f'<p class="ds-price-block-lead">{c["lead"]}</p></div></section>\n' + S.secbar_plain(c['name'], secs, '#ipo-list'))   # the page starts where the hub's list does: its heading and count, then the dashboard
    blocks, counts = lists(only=key)
    chips = ('<div class="ds-chips" data-ds-chipfilter="#ipo-rows" role="group" aria-label="Filter IPOs by type"><button type="button" aria-pressed="true" data-value="all">All</button>'
             '<button type="button" aria-pressed="false" data-value="mainboard">Mainboard</button><button type="button" aria-pressed="false" data-value="sme">SME</button></div>')
    others = [('open', 'Current'), ('upcoming', 'Upcoming'), ('closed', 'Closed'), ('listed', 'Listed')]
    cur = lambda k: ' aria-current="page"' if k == key else ''   # this page's pill is marked
    nav = ('<nav class="ds-link-list ds-link-list--pills ds-link-list--scroll" aria-label="IPO lists">' + ''.join(f'<a class="ds-link" href="/ipo/{LISTS[k]["slug"]}"{cur(k)}>{t} ({n[k]})</a>' for k, t in others if n[k] or k == key)
           + '<a class="ds-link" href="/ipo">All IPOs</a></nav>')   # the lists as the pills of the main IPO page
    if blocks:
        body = f'{dash_stats(counts)}<div class="ds-section-head">{nav}{chips}</div><div id="ipo-rows">{blocks}</div><p class="ds-asof" data-ds-empty hidden>No IPOs of this type right now.</p>'
    else:
        body = f'{nav}<p class="ds-prose">No {c["name"][:-5].lower()} IPO right now. Issues appear here as soon as the company announces its dates and price band.</p>'
    listing = f'<section class="ds-section" id="ipo-list"><h2 class="ds-sr-only">{c["h2"]} ({n[key]})</h2>{body}</section>\n'
    paras = ''.join(f'<p class="ds-prose">{t}</p>' for t in c['text'])
    about = about_split('about', c['about'], f'<p class="ds-prose">{c["intro"]}</p>', today(key, b) + paras + columns(key), RELATED[key])
    faqs = LIST_FAQS[key](b)
    rows = {'open': b[0], 'upcoming': b[1], 'closed': b[2], 'listed': b[3]}[key]
    extra = {'@type': 'ItemList', '@id': url + '#issues', 'name': c['name'], 'numberOfItems': len(rows), 'itemListElement': [item(k, i) for k, i in enumerate(rows)]} if rows else None
    crumbs = [('Home', S.DOMAIN + '/'), ('IPOs', URL), (c['name'], url)]
    return dict(title=c['title'], desc=c['desc'], url=url, ld=page_ld(url, c['title'], c['desc'], crumbs, faqs, extra), base='../../../',
                top=top, main=listing + about + faq_block(faqs, c['name']) + CTA, crumbs=[('Home', '/'), ('IPOs', '/ipo'), (c['name'], None)])


def invest_rows(i):
    """Minimum and maximum investment of a Mainboard issue at the top of the band: retail up to ₹2 lakh, small NII up to ₹10 lakh, big NII above. Our arithmetic from the lot and the price."""
    top = i['band'][1] if i.get('band') else i.get('issue_price'); lot = i.get('lot')
    if i['kind'] != 'mainboard' or not (top and lot): return []
    v = lot * top; rmax = int(200000 // v); smax = int(1000000 // v)
    return [(c, n, n * lot, n * v) for c, n in (('Retail (min)', 1), ('Retail (max)', rmax), ('Small NII (min)', rmax + 1), ('Small NII (max)', smax), ('Big NII (min)', smax + 1)) if n >= 1]


def legend(rows):
    """Bars with a name and a value (the stock page's shareholding legend): rows of (name, value text, share 0 to 100)."""
    return '<ul class="ds-legend">' + ''.join(f'<li class="ds-legend--{k % 4 + 1}"><span class="ds-legend-name">{nm}</span><b class="ds-legend-value">{vt}</b><span class="ds-bar" aria-hidden="true" style="--v:{p:.0f}%"><i></i></span></li>'
                                          for k, (nm, vt, p) in enumerate(rows)) + '</ul>'


def tiles(rows, label=''):
    """A row of tiles, as the stock page's Returns: 3 to a row on a phone when that fills the rows (3, 5, 6), else 2; on the web one row."""
    n = len(rows); web = {3: 3, 4: 4, 5: 5, 6: 3, 7: 7}.get(n, 4)
    aria = f' aria-label="{label}"' if label else ''
    return (f'<dl class="ds-stats ds-stats--tiles{" ds-stats--phone-3" if n in (3, 5, 6) else ""} ds-stats--web-{web}"{aria}>' + ''.join(S.stat(k, v) for k, v in rows) + '</dl>')


def fin_card(i, fy):
    """The stock page's financials chart (bar-chart) for an issue: revenue, profit and total assets by year. Prints what the shared script redraws."""
    yrs = DATA.FIN_YEARS; labels = [fy(y) for y in yrs]; rev, pro = list(i['revenue']), list(i['profit'])
    ast = dict(i.get('statements', {}).get('bs', [])).get('Total assets'); ast = list(ast) if ast else None
    mx = max([0] + rev + pro + (ast or [])); mn = min([0] + pro)
    raw = (mx or -mn) / 4; p10 = 10 ** math.floor(math.log10(raw)); f = raw / p10
    st = (1 if f <= 1 else 2 if f <= 2 else 2.5 if f <= 2.5 else 5 if f <= 5 else 10) * p10
    dn = 0 if mn >= 0 else 0.5 if -mn <= st / 2 else math.ceil(-mn / st)   # a small loss takes half a step below zero, not a whole one
    up = math.ceil(mx / st) if mn < 0 else 4; total = up + dn; z = dn / total; span_ = total * st
    ticks = [-0.5, *range(up + 1)] if dn == 0.5 else range(-int(dn), up + 1)
    money = lambda v: ('−' if v < 0 else '') + f'₹{abs(v):,.0f} Cr'
    axis = lambda v: '0' if v == 0 else f'{v:g}' if v < 1000 else f'{v / 1000:g}k'
    def pill(a, hook):
        if a[-2] <= 0 or a[-1] <= 0: return ''
        g_ = (a[-1] / a[-2] - 1) * 100
        return f'<em class="ds-change ds-change--{"up" if g_ >= 0 else "down"}" data-fin="{hook}">{"+" if g_ >= 0 else "−"}{abs(g_):.2f}%</em>'
    series = [('rev', 'Revenue', rev), ('pro', 'Profit', pro)] + ([('ast', 'Total assets', ast)] if ast else [])
    keys = ''.join(f'<button type="button" class="ds-bar-chart-key ds-bar-chart-key--{k}" data-series="{k}" aria-pressed="true"><span>{lab}</span><div><b data-fin="{k}">{money(v[-1])}</b>{pill(v, k + "g")}</div></button>' for k, lab, v in series)
    grid = ''.join(f'<span style="--i:{(k + dn) * 4 / total:g}"' + (' class="is-zero"' if k == 0 and dn else '') + f'>{"−" if k < 0 else ""}{axis(abs(k) * st)}</span>' for k in ticks)
    cols = ''
    for q, y in enumerate(labels):
        h = abs(pro[q]) / span_; neg = f' is-neg" style="--b:{z - h:.4f}' if pro[q] < 0 else ''
        cols += (f'<button type="button" aria-pressed="{"true" if q == len(labels) - 1 else "false"}" style="--r:{rev[q] / span_:.4f};--p:{h:.4f}' + (f';--a:{ast[q] / span_:.4f}' if ast else '') + '" '
                 f'aria-label="{y}: revenue {rev[q]:,.0f} crore, profit {pro[q]:,.0f} crore' + (f', total assets {ast[q]:,.0f} crore' if ast else '') + f'"><i></i><i class="ds-bar-chart-pro{neg}"></i>'
                 + ('<i class="ds-bar-chart-ast"></i>' if ast else '') + f'<span>{y}</span></button>')
    m = pro[-1] / rev[-1] * 100; mp = m - pro[-2] / rev[-2] * 100
    data = {'y': dict({'l': labels, 'rev': rev, 'profit': pro}, **({'assets': ast} if ast else {}))}
    cagr = lambda v: ((v[-1] / v[0]) ** (1 / (len(v) - 1)) - 1) * 100
    growth = ''.join(f'<span>{lab} {S.chg(c, ("+" if c >= 0 else "−") + f"{abs(c):.1f}%")}</span>' for lab, c in (('Revenue', cagr(rev)),) + ((('Total assets', cagr(ast)),) if ast else ()))
    return (f'<div class="ds-bar-chart{" is-loss" if min(pro) < 0 else ""}" data-ds-fin id="fin"><div class="ds-bar-chart-top"><p class="ds-bar-chart-cap" data-fin="cap"><b>{labels[-1]}</b> · Consolidated · ₹ Cr</p></div>'
            f'<div class="ds-bar-chart-keys">{keys}</div><div class="ds-bar-chart-plot" role="group" aria-label="Revenue, profit and total assets by financial year"><div class="ds-bar-chart-grid" aria-hidden="true">{grid}</div>'
            f'<div class="ds-bar-chart-cols" style="--z:{z:.4f}">{cols}</div></div>'
            f'<p class="ds-bar-chart-margin"><span>Net margin</span><span><b data-fin="margin">{"−" if m < 0 else ""}{abs(m):.1f}%</b><em class="ds-change ds-change--{"up" if mp >= 0 else "down"}" data-fin="marg">{"+" if mp >= 0 else "−"}{abs(mp):.1f} pts</em></span></p>'
            f'<script type="application/json" data-fin-data>{json.dumps(data)}</script></div>\n'
            f'<p class="ds-card-part ds-bar-chart-foot">{len(yrs) - 1}-year CAGR, {labels[0]} to {labels[-1]}{growth}</p>')


def open_list(i, shown=5):
    """A side card of the other IPOs open for bidding, soonest to close first: company, closing date, times subscribed. Nothing when no other is open."""
    rows = [x for x in buckets(DATA.ISSUES)[0] if x['name'] != i['name']][:shown]
    if not rows: return ''
    name = lambda x: (f'<span class="ds-table-name"><span class="ds-avatar ds-avatar--sm" aria-hidden="true">{E(x["name"][0])}</span>'
                      f'<a href="{href(x)}">{E(x["name"])}</a></span>')
    body = ''.join(f'<tr><th scope="row">{name(x)}</th><td>{short(x["close"]) if x.get("close") else "—"}</td><td>{sub_c(x.get("subscription"))}</td></tr>' for x in rows)
    return ('<div class="ds-card ds-card--flush"><div class="ds-card-head"><h3>Other open IPOs</h3></div><div class="ds-table" role="region" aria-label="Other open IPOs" tabindex="0">'
            f'<table data-ds-rowlink><caption class="ds-sr-only">Other IPOs open for bidding</caption><thead><tr><th scope="col">Company</th><th scope="col">Closes</th><th scope="col">Subscribed</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div><a class="ds-card-foot" href="/ipo/{LISTS["open"]["slug"]}">See more<span class="ds-sr-only"> current IPOs</span></a></div>')


def detail_page(i):
    """The page of one issue (/ipo/<slug>): one layout for an upcoming, open, closed and listed issue (owner, 23 Dec 2026, approved on the listed page).
    The price block with four stage tiles, IPO details, subscription, schedule, about, financials, strengths and risks, application details,
    similar IPOs, key takeaways, how to (apply, check the allotment, or buy the shares), FAQs, with the account card at the side. No small grey notes."""
    n = i['name']; short_name = i.get('short') or n; kind = KIND[i['kind']]; url = f'{URL}/{i.get("_slug") or slug_of(i)}'
    asof = (DATA.AS_OF or '')[:10]
    st = i['status']; listed = st == 'closed' and bool(i.get('listing')) and i['listing'] <= asof
    phase = 'open' if st == 'open' else 'upcoming' if st == 'upcoming' else 'listed' if listed else 'closed'
    live = phase in ('open', 'upcoming'); past = not live
    bt, sb = band_txt(i), smallest_bid(i)
    lot = f'{i["lot"]:,}' if i.get('lot') else None
    cr = lambda v: '₹' + f'{v:,.2f}'.rstrip('0').rstrip('.') + ' crore'
    fy = lambda y: f'FY{str(y)[2:]}'
    size = cr(i['size_cr']) if i.get('size_cr') else None
    ip, lp = i.get('issue_price'), i.get('listing_price')
    g = (lp / ip - 1) * 100 if ip and lp else None
    gw = lambda: 'gain' if g >= 0 else 'loss'
    has_listing = phase == 'listed' and g is not None
    tot = i.get('subscription', i.get('sub_total'))
    has_sub = i.get('sub_retail') is not None
    fin = [(k, lab, i[k]) for k, lab in (('revenue', 'Revenue'), ('profit', 'Profit')) if i.get(k)]
    inv = invest_rows(i)
    split_money = bool(i.get('fresh_cr') and i.get('ofs_cr'))
    how_name = {'open': 'How to apply', 'upcoming': 'How to apply', 'closed': 'Allotment', 'listed': 'How to buy'}[phase]
    done = lambda k: bool(i.get(k)) and i[k] <= asof

    # ---------------- title and description: the short name people search, the answer first
    title = f'{short_name} IPO: ' + {'open': 'Price Band, Lot Size, Subscription', 'upcoming': 'Date, Price Band, Lot Size', 'closed': 'Allotment Status, Listing Date',
                                      'listed': (f'Listing Price {rs(lp)}, Gain, Allotment' if has_listing else 'Listing Price, Gain, Allotment')}[phase] + ' | Indiabulls'
    if has_listing:
        desc = f'{n} IPO listed on {day(i["listing"])} at {rs(lp)}, {abs(g):.2f}% {"above" if g >= 0 else "below"} the {rs(ip)} issue price. Check allotment, subscription, financials and risks.'
    elif phase == 'closed':
        desc = f'{n} IPO closed on {day(i["close"])}.' + (f' Allotment {day(i["allotment"])}, listing {day(i["listing"])}.' if i.get('allotment') and i.get('listing') else '') + ' Check allotment status, subscription and financials.'
    else:
        desc = f'{n} IPO {"is open" if phase == "open" else "opens"} {day(i["open"])} to {day(i["close"])}' + (f', price band {bt}' if bt else '') + (f', lot size {lot}' if lot else '') + '. See schedule, financials and how to apply.'

    # ---------------- head: logo and share, name, type and status, the price, four tiles for the stage
    tag = {'open': '<span class="ds-table-tag ds-table-tag--success">Open for bidding</span>', 'upcoming': '<span class="ds-table-tag ds-table-tag--info">Upcoming</span>',
           'closed': '<span class="ds-table-tag ds-table-tag--warning">Closed</span>', 'listed': '<span class="ds-table-tag ds-table-tag--success">Listed</span>'}[phase]
    when = {'open': f'Closes on {day(i["close"])}' if i.get('close') else '', 'upcoming': f'Opens on {day(i["open"])}' if i.get('open') else '',
            'closed': f'Listing on {day(i["listing"])}' if i.get('listing') else '', 'listed': f'As on {day(i["listing"])}' if i.get('listing') else ''}[phase]
    ltp, chg_, per = (bt or 'To be announced'), '', ('price band' if i.get('band') else 'fixed price' if ip else '')
    bar_text = None
    if phase == 'listed':
        if i.get('last_price') and i.get('prev_close'):   # once listed, the headline is the share price and its day change, as on the stock page
            diff = i['last_price'] - i['prev_close']
            ltp, per = f'₹{i["last_price"]:,.2f}', '1D'
            chg_ = f'<span class="ds-change ds-change--{"down" if diff < 0 else "up"} ds-change--plain">{"−" if diff < 0 else "+"}{abs(diff):,.2f} ({abs(diff) / i["prev_close"] * 100:.2f}%)</span>'
            bar_text = ltp
        elif has_listing: ltp, chg_, per, bar_text = rs(lp), gain(i), 'listing price vs issue price', f'Listed at {rs(lp)}'
    pct = lambda v: f'<span class="ds-change ds-change--plain ds-change--{"down" if v < 0 else "up"}">{"−" if v < 0 else "+"}{abs(v):.2f}%</span>'
    when_of = lambda k: day(i[k]) if i.get(k) else 'To be announced'
    if has_listing:
        four = [('Issue price', rs(ip)), ('Listing price', rs(lp)), ('Listing gain', gain(i))] + ([('Return since issue', pct((i['last_price'] / ip - 1) * 100))] if i.get('last_price') else [('Day close', rs(i['day_close']))] if i.get('day_close') else [])
    elif phase in ('open', 'closed') and has_sub:
        four = [('Subscribed so far' if phase == 'open' else 'Subscribed', f'{tot:.2f}x'), ('Retail', f'{i["sub_retail"]:.2f}x')] + ([('Closes on', when_of('close')), ('Listing', when_of('listing'))] if phase == 'open' else [('Allotment', when_of('allotment')), ('Listing', when_of('listing'))])
    else:
        four = [('Opens', when_of('open')), ('Closes', when_of('close')), ('Allotment', when_of('allotment')), ('Listing', when_of('listing'))]
    mark = (f'<span class="ds-avatar ds-avatar--lg ds-avatar--logo"><img src="../../../dist/images/{i["logo"]}" alt="{E(n)} logo" width="44" height="44" fetchpriority="high"></span>'
            if i.get('logo') else f'<span class="ds-avatar ds-avatar--lg" aria-hidden="true">{E(re.sub(r"[^A-Za-z0-9]", "", n)[:1].upper() or "I")}</span>')
    has_case = bool(i.get('strengths') and i.get('risks'))
    secs = ([('overview', 'IPO details'), ('subscription', 'Subscription'), ('schedule', 'Schedule'), ('about', 'About')]
            + ([('financials', 'Financials')] if fin else []) + ([('strengths', 'Strengths and risks')] if has_case else [])
            + [('lots', 'Application'), ('similar', 'Similar IPOs'), ('how', how_name), ('faq', 'FAQs')])
    top = (f'<section id="top" aria-label="{E(n)} IPO">\n<div class="ds-price-block">\n  <div class="ds-price-block-top">{mark}'
           f'<div class="ds-price-block-actions"><button class="ds-icon-button ds-icon-button--outline" type="button" aria-label="Share this page" data-ds-copy="{url}" data-ds-share><i class="ds-icon ds-icon--share" aria-hidden="true"></i></button></div></div>\n'
           f'  <h1 class="ds-price-block-title">{E(n)} <span>IPO</span></h1>\n'
           f'  <div class="ds-price-block-meta"><span class="ds-table-tag ds-table-tag--{"warning" if i["kind"] == "sme" else "info"}">{E(kind)}</span>{tag}<span class="ds-price-block-per">{when}</span></div>\n'
           f'  <div class="ds-price-block-price"><b class="ds-price-block-ltp">{ltp}</b>{chg_}<span class="ds-price-block-per">{per}</span></div>\n'
           + tiles(four, f'{E(n)} IPO at a glance') + '</div>\n</section>\n' + S.secbar_plain(E(n), secs, '#' + secs[0][0]))

    # ---------------- shared pieces
    stats = lambda rows: '<dl class="ds-stats ds-stats--web-4">' + ''.join(S.stat(k, v) for k, v in rows) + '</dl>'
    box = lambda html: f'<div class="ds-card">{html}</div>'
    def table(label, head, rows):
        th = ''.join(f'<th scope="col">{h}</th>' for h in head)
        tr = ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(f'<td>{v}</td>' for v in r[1:]) + '</tr>' for r in rows)
        return (f'<div class="ds-table" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}</caption>'
                f'<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')
    flush = lambda t: f'<div class="ds-card ds-card--flush">{t}</div>'
    section = lambda sid, h2, body: f'<section class="ds-section" id="{sid}"><h2>{h2}</h2>{body}</section>\n'

    # ---------------- IPO details: Groww's set and order, as the owner listed it, the last one the offer document itself
    doc_ = (f'<a class="ds-link" href="../../../dist/files/{i["rhp"]}" target="_blank" rel="noopener" aria-label="{E(n)} red herring prospectus, PDF, 10 MB">RHP PDF <i class="ds-icon ds-icon--open-in-new" aria-hidden="true"></i></a>') if i.get('rhp') else '—'
    facts = [('Minimum investment', rs(sb) if sb else '—', 'One lot at the top of the price band.'),
             ('Issue date', f'{short(i["open"])} to {short(i["close"])} {i["close"][:4]}' if i.get('open') and i.get('close') else '—', 'The days the issue is open for applications.'),
             ('Price band' if i.get('band') else 'Issue price', band(i), 'The range you can bid in. The final price is set from demand.'),
             ('Lot size', f'{lot} shares' if lot else '—', 'The smallest number of shares you can bid for.'),
             ('Issue size', size or '—', 'The total value of shares on offer.'),
             ('Listing exchange', ', '.join(sorted(i['exchange'].split(' and '), reverse=True)) if i.get('exchange') else '—', 'Where the shares trade after listing.'),
             ('Face value', f'{rs(i["face_value"])} a share' if i.get('face_value') else '—', 'The nominal value of one share in the company\'s accounts.'),
             ('IPO document', doc_, 'The red herring prospectus (RHP) filed for the issue.')]
    overview = section('overview', f'{E(n)} IPO details', '<dl class="ds-stats ds-stats--web-4">' + ''.join(S.stat(k + ' ' + S.info(t, f'What is {k.lower()}?'), v) for k, v, t in facts) + '</dl>')

    # ---------------- subscription: the total first, the categories under a hairline
    if has_sub:
        cats = [('QIB', i.get('sub_qib')), ('NII', i.get('sub_nii')), ('Retail', i.get('sub_retail'))] + ([('Employees', i['sub_emp'])] if i.get('sub_emp') is not None else [])
        most = max(v for _, v in cats)
        full = {'QIB': 'Institutions (QIB)', 'NII': 'Non-institutions (NII)'}
        rows_ = legend([(full.get(k, k), f'{v:.2f}x', v / most * 100) for k, v in cats])
        sbody = f'<div class="ds-card"><dl class="ds-stats">{S.stat("Total subscription so far" if phase == "open" else "Total subscription", f"{tot:.2f}x")}</dl><div class="ds-card-part">{rows_}</div></div>'
    else:
        sbody = box('<p class="ds-prose">' + (f'Subscription figures show here once bidding opens on {day(i["open"])}.' if phase == 'upcoming' and i.get('open') else 'Subscription figures are not available yet.') + '</p>')
    subs = section('subscription', f'{E(n)} IPO subscription status', sbody)

    # ---------------- schedule: five steps, ticked as they pass
    ev = [(lab, i.get(k)) for lab, k in (('IPO open date', 'open'), ('IPO close date', 'close'), ('Allotment date', 'allotment'), ('Refund or debit', 'refund'), ('Listing date', 'listing'))]
    done_cls = ' class="is-done"'
    track = ''.join(f'<li{done_cls if v <= asof else ""}><span class="ds-steps-icon" aria-hidden="true"></span><div><p><time datetime="{v}">{day(v)}</time></p><b>{k}</b></div></li>' for k, v in ev if v)
    schedule = section('schedule', f'{E(n)} IPO schedule', box(f'<ol class="ds-steps ds-steps--icon ds-steps--track">{track}</ol>' if track else '<p class="ds-prose">The dates are not announced yet.</p>'))

    # ---------------- the company
    afacts = i.get('company') or []
    no_about = "The company's business is described in its offer document."
    about = section('about', f'About {E(n)}', f'\n<div class="ds-clamp"><p>{E(i.get("about") or no_about)}</p><button type="button" class="ds-link" aria-expanded="false">Read more</button></div>' + (stats(afacts) if afacts else ''))

    # ---------------- financials: the stock page's chart with total assets and losses, else one series as columns; all statements fold away
    financials = ''
    if fin:
        yrs = DATA.FIN_YEARS
        if len(fin) == 2:
            card = fin_card(i, fy)
        else:
            _, lab, vals = fin[0]; top_ = max(abs(v) for v in vals) or 1
            cols = ''.join(f'<li class="ds-column"><b>{rs(v)}</b><span class="ds-column-bar" style="--r:{abs(v) / top_:.3f}"></span><em>{fy(y)}</em></li>' for v, y in zip(vals, yrs))
            card = f'<p class="ds-column-head"><b>{lab}</b><span>{fy(yrs[-1])} · Consolidated · ₹ crore</span></p><ul class="ds-columns ds-columns--few ds-columns--latest">{cols}</ul>'
        allfin = ''
        if i.get('statements'):   # profit and loss, balance sheet, cash flow, latest year first
            yrs_d = list(reversed(yrs))
            num = lambda v: R.minus_text(f'{v:,.2f}')
            def tbl(title_, rows):
                head = ''.join(f'<th scope="col">{fy(y)}</th>' for y in yrs_d)
                body = ''.join(f'<tr><td>{E(lab)}</td>' + ''.join(f'<td>{num(v)}</td>' for v in reversed(vals)) + '</tr>' for lab, vals in rows)
                return flush(f'<div class="ds-table" role="region" aria-label="{title_}" tabindex="0"><table><caption class="ds-sr-only">{title_}, consolidated, rupees crore</caption>'
                             f'<thead><tr><th scope="col">₹ Cr</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            panels = [('pl', 'Profit and loss'), ('bs', 'Balance sheet'), ('cf', 'Cash flow')]; ti = ' tabindex="-1"'
            tabs = '<div class="ds-tabs" role="tablist" aria-label="Financial statement">' + ''.join(
                f'<button role="tab" id="fin-t-{k}" aria-selected="{"true" if q == 0 else "false"}" aria-controls="fin-p-{k}"{"" if q == 0 else ti} data-value="{k}">{t}</button>' for q, (k, t) in enumerate(panels)) + '</div>'
            pan = ''.join(f'<div role="tabpanel" id="fin-p-{k}" aria-labelledby="fin-t-{k}" tabindex="0">{tbl(t, i["statements"][k])}</div>' for k, t in panels)
            allfin = f'<details class="ds-accordion ds-accordion--card"><summary><span>All financials<small>Profit and loss, balance sheet, cash flow</small></span></summary><div class="ds-accordion-body">{tabs}{pan}</div></details>'
        financials = section('financials', f'{E(n)} financial performance', f'<div class="ds-card" data-reveal>{card}</div>{allfin}')

    # ---------------- strengths and risks: a headline to scan, then the fact; one list at a time behind chips, so uneven lists leave no gap
    case = ''
    if has_case:
        def points(kind_, heads, texts):
            rows = ''.join(f'<li><b>{E(h)}</b><p>{E(x)}</p></li>' for h, x in zip(heads, texts))
            return f'<div class="ds-card ds-card--flush ds-points ds-points--{kind_}"><ul>{rows}</ul></div>'
        chips_ = ('<div class="ds-chips" data-ds-switch role="group" aria-label="Strengths or risks">'
                  f'<button type="button" aria-pressed="true" aria-controls="case-s" data-value="s">Strengths ({len(i["strengths"])})</button>'
                  f'<button type="button" aria-pressed="false" aria-controls="case-r" data-value="r">Risks ({len(i["risks"])})</button></div>')
        case = section('strengths', f'{E(n)} strengths and risks', f'{chips_}<div id="case-s">{points("up", i["strength_titles"], i["strengths"])}</div><div id="case-r" hidden>{points("risk", i["risk_titles"], i["risks"])}</div>')

    # ---------------- application details: tiles for who can apply, then the detail behind one switch
    first = ''; views = []
    if i.get('band') and lot and i['kind'] == 'mainboard':
        lo, hi = i['band']; d = i.get('emp_discount')
        who = [('Retail', f'{rs(lo)} to {rs(hi)}', 'Up to ₹2 lakh')] + ([('Employee', f'{rs(lo - d)} to {rs(hi - d)}', 'Up to ₹5 lakh')] if d else []) + [('High net worth', f'{rs(lo)} to {rs(hi)}', 'Above ₹2 lakh')]
        first = '<dl class="ds-stats ds-stats--tiles ds-stats--phone-1 ds-stats--web-3" aria-label="Who can apply">' + ''.join(S.stat(a, f'{b}<small>{c}</small>') for a, b, c in who) + '</dl>'
    if inv:
        views.append(('inv', 'Investment', flush(table(f'{E(n)} IPO investment by category', ['Category', 'Lots', 'Amount'], [(c, f'{k:,}', rs(amt)) for c, k, _, amt in inv]))))
    elif sb:
        ml = i.get('min_lots') or 1
        views.append(('inv', 'Investment', flush(table(f'{E(n)} IPO minimum investment', ['Application', 'Lots', 'Amount'], [('Smallest bid', f'{ml:,}', rs(sb))]))))
    if split_money:
        t = i['fresh_cr'] + i['ofs_cr']
        html_ = flush(table(f'{E(n)} issue by type', ['Part', 'Amount', 'Share'], [('Fresh issue, to the company', cr(i['fresh_cr']), f'{i["fresh_cr"] / t * 100:.0f}%'), ('Offer for sale, to sellers', cr(i['ofs_cr']), f'{i["ofs_cr"] / t * 100:.0f}%')]))
        if i.get('uses'):
            html_ += '<h3>Use of the fresh issue</h3>' + flush(table(f'{E(n)} use of the fresh issue', ['Object', '₹ Cr'], [(E(a), f'{v:,.2f}') for a, v in i['uses']]))
        views.append(('money', 'Money use', html_))
    if i.get('split'):
        views.append(('quota', 'Investor quota', box(legend([(c, f'{v}%', v) for c, v in zip(('QIB', 'NII', 'Retail'), i['split'])]))))
    chips = ('<div class="ds-chips" data-ds-switch role="group" aria-label="Application detail">' + ''.join(
        f'<button type="button" aria-pressed="{"true" if q == 0 else "false"}" aria-controls="app-{k}" data-value="{k}">{t_}</button>' for q, (k, t_, _) in enumerate(views)) + '</div>') if len(views) > 1 else ''
    extra = first + chips + ''.join(f'<div id="app-{k}"{"" if q == 0 else " hidden"}>{h_}</div>' for q, (k, _, h_) in enumerate(views))
    price = section('lots', f'{E(n)} IPO application details', extra or box('<p class="ds-prose">The price band and lot size are not announced yet. They are set a few days before bidding opens.</p>'))

    # ---------------- similar IPOs of the same stage; on a phone the second column goes, so it fits without scrolling
    grp = buckets(DATA.ISSUES)[('open', 'upcoming', 'closed', 'listed').index(phase)]
    same = [x for x in grp if x['name'] != n][:5]   # by name: a stage page's issue is a copy
    pg = LISTS[phase]
    def peer(x):
        ini_ = re.sub(r'[^A-Za-z0-9]', '', x['name'])[:1].upper() or 'I'
        return (f'<span class="ds-table-name"><span class="ds-avatar ds-avatar--sm" aria-hidden="true">{E(ini_)}</span>'
                f'<span><a class="ds-link" href="{href(x)}">{E(x["name"])}</a><small>{KIND[x["kind"]]} IPO</small></span></span>')
    if phase == 'listed':
        heads = ['Company', 'Listed on', 'Issue price', 'Listing gain']
        cells = lambda x: [peer(x), short(x['listing']), rs(x['issue_price']) if x.get('issue_price') else '—', gain(x)]
    elif phase == 'closed':
        heads = ['Company', 'Closed on', 'Listing', 'Price band']
        cells = lambda x: [peer(x), short(x['close']), short(x['listing']) if x.get('listing') else 'To be announced', band(x)]
    else:
        heads = ['Company', 'Bidding', 'Price band', 'Lot size']
        cells = lambda x: [peer(x), span(x), band(x), f'{x["lot"]:,}' if x.get('lot') else '—']
    word = pg['name'].lower()[:-5]
    if same:
        web = ' class="ds-web-only"'   # the second column
        th = ''.join(f'<th scope="col"{web if k == 1 else ""}>{h}</th>' for k, h in enumerate(heads))
        rows = ''.join('<tr>' + ''.join(f'<td{web if k == 1 else ""}>{c}</td>' for k, c in enumerate(cells(x))) + '</tr>' for x in same)
        sim = (f'<div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="{E(n)} similar IPOs" tabindex="0"><table><caption class="ds-sr-only">{E(pg["name"])} like {E(n)}</caption>'
               f'<thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div><a class="ds-card-foot" href="/ipo/{pg["slug"]}">View all {pg["name"]}</a></div>')
    else:
        sim = f'<p class="ds-prose">There are no other {word} IPOs right now. <a class="ds-link" href="/ipo">See all IPOs</a>.</p>'
    similar = section('similar', f'IPOs similar to {E(n)}', sim)

    # ---------------- key takeaways: three lines, answer first. The fresh issue and offer for sale are left out: they do not add up to the issue size.
    sum_ = []
    if size: sum_.append(f'{kind} IPO of {size}' + (f', {"price band" if i.get("band") else "issue price"} {bt}' if bt else '') + (f', subscribed {tot:.2f} times' + (' so far' if phase == 'open' else '') if has_sub else '') + '.')
    if has_listing:
        sum_.append(f'Listed on {day(i["listing"])} at {rs(lp)} against an issue price of {rs(ip)}: a listing {gw()} of {abs(g):.2f}%.')
    elif phase == 'closed' and i.get('allotment') and i.get('listing'):
        sum_.append(f'Bidding closed on {day(i["close"])}. Allotment {"was" if done("allotment") else "is due"} on {day(i["allotment"])} and listing on {day(i["listing"])}.')
    elif live and i.get('open') and i.get('close'):
        sum_.append(f'Bidding {"runs" if phase == "open" else "is due to run"} from {day(i["open"])} to {day(i["close"])}' + (f'; one lot is {lot} shares, {rs(sb)}.' if lot and sb else '.'))
    if len(fin) == 2:
        _, lab, vals = fin[0]; pv = fin[1][2][-1]
        sum_.append(f'{lab} of {rs(vals[-1])} crore and a {"profit" if pv >= 0 else "loss"} of {rs(abs(pv))} crore in {fy(DATA.FIN_YEARS[-1])}.')
    takeaways = section('takeaways', f'{E(n)} IPO: key takeaways', '<div class="ds-prose"><ul>' + ''.join(f'<li>{E(t)}</li>' for t in sum_) + '</ul></div>') if sum_ else ''

    # ---------------- how to apply, check the allotment, or buy the shares: the stock page's steps and foot
    def how_to(h2, items, head_, line, links):
        foot_ = f'<aside class="ds-cta ds-cta--inline" aria-label="Open a demat account"><div><h3>{head_}</h3><p>{line}</p></div><a class="ds-button ds-button--primary" href="{ONB}" rel="noopener">Open a Demat account</a></aside>'
        return f'<section class="ds-section" id="how"><h2>{h2}</h2><div class="ds-card">{steps(items)}{foot_}</div>' + S.links('Learn more:', links) + '</section>\n'
    if live:
        how = how_to(f'How to apply for {E(n)} IPO', APPLY_SHORT, 'No Demat account yet?', 'Open one free with paperless KYC.', [('/ipo#documents', 'Documents required'), ('/ipo#price-band-lot', 'Price band and lot size'), ('/ipo#evaluate', 'How to analyse an IPO')])
    elif phase == 'closed':
        how = how_to(f'How to check {E(n)} IPO allotment status', CHECK_SHORT, 'No Demat account yet?', 'Open one free with paperless KYC.', [('/ipo#allotment', 'What happens after an IPO closes'), ('/ipo#application-status', 'Application status meanings')])
    else:
        buy = [('Open an account', 'Free Demat and trading account.'), ('Complete KYC', 'Verify with PAN and Aadhaar.'), ('Add funds', 'Move money to your account.'),
               (f'Search {short_name}', 'In the app or on the web.'), ('Place your order', 'Delivery or intraday.')]
        how = how_to(f'How to buy {E(n)} shares', buy, 'Flat ₹11 brokerage', 'per executed order · statutory charges apply', [('/calculators/brokerage-calculator', 'Brokerage calculator'), ('/ipo#allotment', 'What happens after an IPO closes')])

    # ---------------- FAQs, worked out from the same data; a date that has passed is told in the past tense
    faqs = [(f'When did the {n} IPO open and close?' if past else f'When does the {n} IPO open and close?', f'Bidding {"opened" if done("open") else "opens"} on {day(i["open"])} and {"closed" if past else "closes"} on {day(i["close"])}.' + (f' The shares {"listed" if listed else "are expected to list"} on {day(i["listing"])}.' if i.get('listing') else ''))]
    if bt: faqs.append((f'What is the {"price band" if i.get("band") else "issue price"} of the {n} IPO?', f'{"The price band is" if i.get("band") else "The fixed issue price is"} {bt}.' + (f' One lot is {lot} shares.' if lot else '')))
    if sb: faqs.append((f'What is the minimum investment in the {n} IPO?', f'{rs(sb)}: the smallest bid of {i.get("min_lots") or 1} lot{"s" if (i.get("min_lots") or 1) > 1 else ""} of {lot} shares at the top of the price band.' + (f' A retail investor can bid up to {inv[1][1]} lots, {rs(inv[1][3])}.' if len(inv) > 1 else '')))
    if size: faqs.append((f'What is the issue size of the {n} IPO?', f'{size}' + (f': a fresh issue of {cr(i["fresh_cr"])} and an offer for sale of {cr(i["ofs_cr"])}' if split_money and abs(i["fresh_cr"] + i["ofs_cr"] - i["size_cr"]) < 0.01 else '') + '.'))   # a split that does not add up to the size is left out
    if i.get('exchange'): faqs.append((f'Where {"are" if listed else "will"} the {n} shares {"listed" if listed else "be listed"}?', f'On {i["exchange"]}.'))
    if i.get('split'): faqs.append((f'How much of the {n} IPO is kept for retail investors?', f'{i["split"][2]}% of the net offer is for retail investors, {i["split"][1]}% for NIIs and {i["split"][0]}% for QIBs, as the offer document sets it.'))
    if i.get('allotment') or i.get('listing'):
        parts = [f'Allotment {"was" if done("allotment") else "is due to be"} finalised on {day(i["allotment"])}.' if i.get('allotment') else '',
                 f'Refunds {"started" if done("refund") else "start"} on {day(i["refund"])}.' if i.get('refund') else '',
                 f'Shares {"were" if done("credit") else "are"} credited to Demat accounts on {day(i["credit"])}.' if i.get('credit') else '',
                 f'The shares {"listed" if done("listing") else "are due to list"} on {day(i["listing"])}.' if i.get('listing') else '']
        faqs.append((f'What are the allotment and listing dates of the {n} IPO?', ' '.join(x for x in parts if x)))
    if has_sub: faqs.append((f'What is the subscription status of the {n} IPO?', f'{"It was" if past else "So far it is"} subscribed {tot:.2f} times overall: {i["sub_retail"]:.2f} times in the retail category, {i["sub_nii"]:.2f} times in the NII category and {i["sub_qib"]:.2f} times in the QIB category.'))
    if fin:   # a run of losses is called losses, never a negative profit
        said = lambda lab, vals: ('losses of ' + ', '.join(rs(-v) for v in vals)) if max(vals) < 0 else f'{lab.lower()} of ' + ', '.join(rs(v) for v in vals)
        faqs.append((f'What are the financials of {n}?', 'The offer document shows ' + ' and '.join(said(lab, vals) + f' crore for {fy(DATA.FIN_YEARS[0])} to {fy(DATA.FIN_YEARS[-1])}' for _, lab, vals in fin) + ' (consolidated).'))
    if live: faqs.append((f'How do I apply for the {n} IPO?', 'Log in to the Indiabulls Securities app, open IPO, choose the issue, select your lots and enter your UPI ID, then approve the request in your UPI app by 5 pm on the closing day. You need a Demat and trading account first.'))
    if phase in ('closed', 'listed'):
        faqs.append((f'How do I check the {n} IPO allotment status?', 'Open IPO in the Indiabulls Securities app and go to the Applied tab, or enter your PAN or application number on the website of the registrar' + (f', {i["registrar"]}.' if i.get('registrar') else ' named in the offer document.')))
    if has_listing: faqs.append((f'What was the listing price of the {n} IPO?', f'The shares opened at {rs(lp)} on {day(i["listing"])}, against an issue price of {rs(ip)}: a listing {gw()} of {abs(g):.2f}%.'))
    if phase == 'listed': faqs.append((f'How do I buy {n} shares now?', 'Open a Demat and trading account, add funds, search for the company in the Indiabulls Securities app and place a delivery or intraday order. Brokerage is a flat ₹11 per executed order.'))
    faq = section('faq', f'{E(n)} IPO FAQs', '<div>' + ''.join(f'<details class="ds-accordion" name="faq"{" open" if k == 0 else ""}><summary>{E(q)}</summary><div class="ds-accordion-body"><p>{E(a)}</p></div></details>' for k, (q, a) in enumerate(faqs)) + '</div>')
    also = S.links('Also see:', [(f'/ipo/{pg["slug"]}', pg['name']), ('/ipo#ipo-calendar', 'IPO calendar'), ('/ipo#glossary', 'IPO glossary'), ('/ipo', 'All IPOs')]) + '\n'

    rt, rb = {'open': ('Want to apply for this IPO?', 'Apply now'), 'upcoming': ('Want to apply for this IPO?', 'Open a Demat account'),
              'closed': ('Want to apply for the next IPO?', 'Open a Demat account'), 'listed': ('Want to invest in this stock?', 'Buy now')}[phase]
    rail = S.rail(rt, 'Open a demat account', rb, 'Open a free Demat account in minutes.',
                  ['Flat ₹11 per executed order' if phase == 'listed' else 'Bid with your UPI ID', '100% digital, paperless onboarding', 'SEBI registered stock broker'], ('/ipo', 'See all IPOs'),
                  extra=open_list(i).replace('ds-card--flush', 'ds-card--flush ds-calculator-side', 1))
    crumbs = [('Home', S.DOMAIN + '/'), ('IPOs', URL), (f'{n} IPO', url)]
    main = overview + subs + schedule + about + financials + case + price + similar + takeaways + how + faq + also
    if open_list(i): main += f'<div class="ds-calculator-more">{open_list(i)}</div>\n'
    # the phone's bottom bar says the same figure as the headline
    bar = {'listed': (E(n), bar_text, 'Buy now') if bar_text else None, 'open': (E(n), f'Closes {short(i["close"])}', 'Apply now') if i.get('close') else None,
           'upcoming': (E(n), f'Opens {short(i["open"])}', 'Open account') if i.get('open') else None, 'closed': (E(n), f'Lists {short(i["listing"])}', 'Open account') if i.get('listing') else None}[phase]
    return dict(**({'bar': bar} if bar else {}), title=title, desc=desc, url=url, ld=page_ld(url, title, desc, crumbs, faqs), base='../../../', rail=rail, top=top, main=main, crumbs=[('Home', '/'), ('IPOs', '/ipo'), (f'{n} IPO', None)])


def build(key=None, issue=None):
    S.reset()
    stock = open(os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    popular = [('/ipo', 'Upcoming IPOs'), ('/open-demat-account', 'Open Demat Account'), ('/stock', 'Stocks A to Z'), ('/indices', 'All indices'), ('/pricing', 'Pricing'), ('/calculators', 'Calculators')]
    hdr = S.header([('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE'), ('/indices/nifty-50', 'N', 'Nifty 50', 'NIFTY · NSE · INDEX')])
    if issue:
        m = detail_page(issue)
    elif key:
        m = list_page(key)
    else:
        m = dict(title=TITLE, desc=DESC, url=URL, ld=ld(), base=BASE, top=top_html(), main=main_html(), crumbs=[('Home', '/'), ('IPOs', None)])
    cr = lambda: S.crumbs(m['crumbs'])
    return (S.head(m['title'], m['desc'], m['url'], m['ld'], m['base'], None, '', UPDATED_ISO, m['title'] + ' Securities')
            + S.body(m['base'], hdr, cr(), m['top'], m['main'], m.get('rail'),
                     S.footer(cr(), 'Popular', popular, tab('ft-2'), tab('ft-3'), None, ''),
                     S.bottom_bar(*m.get('bar', ('Apply for IPOs', 'Free Demat account', 'Open account')), mirror=False), spacious=False))


# ---------------------------------------------------------------- the IPO detail page, one per stage (owner, 22 Dec 2026)
# One reference page per stage, like the stock page's single Reliance page: the listed page is built first from the real Atomberg Technologies
# data, then the same template renders the closed, current and upcoming stages. Those three move Atomberg's dates (days below) so the issue
# sits in that stage on DATA.AS_OF, and drop what a stage cannot have yet. Their dates are moved, not real, so they are noindex.
REF = 'Atomberg Technologies'
STAGES = [('listed', '', 0), ('closed', '-closed', 4), ('current', '-current', 8), ('upcoming', '-upcoming', 12)]   # the listed page first; (stage, address suffix, days the dates move)
DATES = ('anchor', 'open', 'close', 'allotment', 'refund', 'credit', 'listing')


def stage_issue(stage, suffix, shift):
    """The reference issue at one stage: the listed issue's data, the dates moved by shift days, the facts of later stages left out."""
    base = next(x for x in DATA.ISSUES if x['name'] == REF); i = dict(base)
    if not shift: return i
    mv = lambda d: (datetime.date.fromisoformat(d) + datetime.timedelta(days=shift)).isoformat()
    for k in DATES:
        if i.get(k): i[k] = mv(i[k])
    for k in ('listing_price', 'day_close', 'last_price', 'prev_close'): i.pop(k, None)
    i['status'] = {'closed': 'closed', 'current': 'open', 'upcoming': 'upcoming'}[stage]
    if stage == 'upcoming':
        for k in [k for k in i if k.startswith('sub')]: i.pop(k)
    i['_slug'] = slug_of(base) + suffix
    return i


def write():
    p = os.path.join(ROOT, 'pages', 'ipo', 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = build(); open(p, 'w').write(s); total, names = len(s), ['ipo/index']
    slugs = [slug_of(i) for i in DATA.ISSUES]
    assert len(set(slugs)) == len(slugs) and not set(slugs) & {LISTS[k]['slug'] for k in LISTS}, 'every issue needs its own address'
    pages = [(LISTS[k]['slug'], build(k)) for k in LISTS]
    for stage, suffix, shift in STAGES:
        i = stage_issue(stage, suffix, shift); t = build(issue=i)
        if shift:
            t = t.replace('content="index, follow, max-image-preview:large, max-snippet:-1"', 'content="noindex, follow"', 1).replace('<body', f'<!-- IPO detail page, {stage} stage: {REF} with its dates moved {shift} days so it is in this stage. A development reference; the dates are not real. -->\n<body', 1)
        pages.append((i.get('_slug') or slug_of(i), t))
    for slug, t in pages:
        q = os.path.join(ROOT, 'pages', 'ipo', slug, 'index.html'); os.makedirs(os.path.dirname(q), exist_ok=True)
        open(q, 'w').write(t); total += len(t); names.append('ipo/' + slug + '/index')
    return total, names


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {", ".join(names)} ({n:,} bytes)')
