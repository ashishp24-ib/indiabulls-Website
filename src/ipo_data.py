#!/usr/bin/env python3
"""The IPO issues shown on /ipo (src/ipo.py reads this file).

SOURCE OF THESE ROWS (read this before you launch): compiled on 21 Dec 2026 from the public IPO lists of seven broker and tracker pages (saved as screenshots
in Reference/IPO/), because no IPO feed is connected yet. A value is here only where the pages agree; where they disagreed (some lot sizes, issue sizes,
a few listing prices) it is left out and the table shows a dash. Overall subscription of the open issues is a SNAPSHOT of 21 Dec 2026 from one page (the only one that gave all five); the pages differed by the
minute they were captured, and the figure changes while bidding is open, so the page says so. Replace it with the IPO feed. Closed issues have none. Issue size (size_cr) is filled only where at least two of the pages give the same figure (rounded figures count as the same); the rest show a dash. Issues that are only "expected", with no announced dates, are left out. Status is worked out from the dates as at AS_OF.
These rows must be checked against the exchanges (NSE and BSE issue lists) and the offer documents, and replaced by the IPO API feed, before the page is
promoted or indexed. The page says "Updated" with the AS_OF date and "as announced by the issuers and the exchanges".

One dict per issue. Fields (dates as 'YYYY-MM-DD'; leave a field out when it is not announced or not agreed):
  name            the company, as on the offer document
  kind            'mainboard' or 'sme'
  status          'open' (bidding is on), 'upcoming' (bidding not started) or 'closed' (bidding over: allotment, listing or listed)
  open, close     bidding opens and closes
  allotment       date the basis of allotment is finalised
  refund          date refunds are started for applications that were not allotted; credit  date shares are credited to the Demat account
  listing         date the shares list on the exchange
  band            (floor, cap) in rupees, a tuple of two numbers; leave out for a fixed-price issue
  lot             shares in one lot
  min_lots        lots in the smallest bid, when it is not 1 (SME issues: two lots)
  subscription    overall times subscribed, as a number (2.41 means 2.41x)
  sub_retail, sub_nii, sub_qib   times subscribed by category, if the source gives them (a column appears only when some live row has it)
  size_cr         issue size in rupees crore (a column appears only when some row has it)
  issue_price     final issue price in rupees (closed issues; for a fixed-price issue, the price)
  listing_price   price at which the shares opened on listing day (listed issues only)
  doc_url         link to the RHP or the exchange's offer document
  about           one neutral line on what the company does (shown on its detail page)
  exchange        where it lists, when the issue page says (left out when it shows a dash)
  sub_total       final overall subscription of a closed issue, kept apart from 'subscription' so the list tables do not get a column that is empty for most rows; the detail page shows it with sub_retail, sub_nii and sub_qib
  anchor          date of the anchor-investor bidding, the working day before the issue opens
  face_value      face value of a share in rupees; last_price, prev_close  a listed share's price and the close before it, for the headline; to come from the price feed
  fresh_cr, ofs_cr  the fresh issue and the offer for sale in rupees crore (the money that goes to the company and to the selling shareholders)
  split           (QIB, NII, retail) shares of the net offer in percent, as the offer document sets them; emp_discount  the employee discount in rupees a share
  sub_emp         times subscribed in the employee quota; day_close  closing price on the listing day (listed issues)
  revenue, profit three yearly figures in rupees crore (consolidated), for the years in FIN_YEARS; shown as a chart on the detail page
Never add a row that does not come from the issuer's documents, the exchanges or the registrar.
"""
ISSUES = [
    dict(name='NDR InvIT Trust', kind='mainboard', status='open', open='2026-12-18', close='2026-12-22', listing='2026-12-31', band=(144, 145), lot=103, size_cr=750, subscription=0.07),
    dict(name='Anjali Labtech', kind='mainboard', status='open', anchor='2026-12-17', open='2026-12-18', close='2026-12-22', allotment='2026-12-23', refund='2026-12-24', credit='2026-12-24', listing='2026-12-28', band=(512, 539), lot=27, size_cr=1100,
         subscription=10.26, exchange='BSE and NSE', face_value=5, fresh_cr=925, ofs_cr=175, split=(50, 15, 35), revenue=(223.19, 472.50, 615.51), profit=(90.06, 146.79, 200.92),
         about='Makes MPCVD machines that grow lab-grown diamonds, grows and polishes its own diamonds and sells lab-grown diamond jewellery. Set up in 2021, it works from Surat, Gujarat.'),
    dict(name='Apar Advertisers', size_cr=18.74, kind='sme', status='open', open='2026-12-18', close='2026-12-22', listing='2026-12-28', band=(71, 75), lot=1600, min_lots=2, subscription=2.56),
    dict(name='Eco Fuel Systems (India)', kind='sme', status='open', open='2026-12-21', close='2026-12-23', allotment='2026-12-24', refund='2026-12-28', credit='2026-12-28', listing='2026-12-29', band=(102, 108), lot=1200, min_lots=2, size_cr=64.83,
         subscription=0.31, sub_retail=0.04, sub_nii=0.66, sub_qib=3.33,
         about='Distributes, retrofits and tests alternative-fuel systems (LPG, CNG and LNG conversion kits) for four-wheelers.'),
    dict(name='Neptune Holidays', kind='sme', status='open', open='2026-12-21', close='2026-12-23', allotment='2026-12-24', refund='2026-12-28', credit='2026-12-28', listing='2026-12-29', band=(68, 72), lot=1600, min_lots=2, size_cr=33.18,
         subscription=0.01, sub_retail=0.0112, sub_nii=0.0078, sub_qib=0, revenue=(101.95, 122.79, 117.85),
         about='A travel services company: domestic and international holiday packages and MICE (meetings, incentives, conferences and exhibitions).'),
    dict(name='Sagar Defence Engineering', kind='mainboard', status='upcoming', open='2026-12-22', close='2026-12-24', allotment='2026-12-28', refund='2026-12-29', credit='2026-12-29', listing='2026-12-30', band=(93, 98), lot=153, size_cr=3409.5,
         about='A deep-tech company that designs, makes and supports multi-domain unmanned platforms for maritime surface and sub-surface use.'),
    dict(name='Supreet Chemicals', kind='mainboard', status='upcoming', open='2026-12-22', close='2026-12-24', allotment='2026-12-28', refund='2026-12-29', credit='2026-12-29', listing='2026-12-30', band=(134, 142), lot=105, size_cr=400,
         about='A specialty chemical intermediates manufacturer handling more than 15 complex chemistries and up to 15 multi-step unit operations.'),
    dict(name='Krishna Buildspace', kind='mainboard', status='upcoming', open='2026-12-22', close='2026-12-24', allotment='2026-12-28', refund='2026-12-29', credit='2026-12-29', listing='2026-12-30', band=(129, 136), lot=110, size_cr=134.64,
         about='A construction company established in 1995 with in-house design and architecture, pre-construction planning and engineering.'),
    dict(name='Maharaja Polyfab', kind='sme', status='upcoming', open='2026-12-22', close='2026-12-24', allotment='2026-12-28', refund='2026-12-29', credit='2026-12-29', listing='2026-12-30', issue_price=84, lot=1600, min_lots=2, size_cr=47.07,
         about='Makes polypropylene (PP) woven packaging products: woven, printed, coloured and laminated bags and BOPP products.'),
    dict(name='Transline Technologies', kind='mainboard', status='upcoming', open='2026-12-28', close='2026-12-30', allotment='2026-12-31', refund='2027-01-01', credit='2027-01-01', listing='2027-01-04', band=(252, 265), size_cr=429.07,
         about='A technology-solutions provider that designs and deploys integrated security and surveillance systems and biometric authentication platforms.'),
    dict(name='Conceptia Technologies', kind='sme', status='upcoming', open='2026-12-28', close='2026-12-30', listing='2027-01-04', band=(77, 81)),
    dict(name='Mehta Hitech Industries', kind='mainboard', status='closed', open='2026-12-08', close='2026-12-10', listing='2026-12-15', band=(225, 240), issue_price=240),
    dict(name='Milestone Gears', kind='mainboard', status='closed', open='2026-12-08', close='2026-12-10', listing='2026-12-15', band=(211, 222)),
    dict(name='Mother Agri Food', kind='sme', status='closed', open='2026-12-08', close='2026-12-10', listing='2026-12-15', band=(40, 42), issue_price=42),
    dict(name='InCred Holdings', kind='mainboard', status='closed', open='2026-12-09', close='2026-12-11', listing='2026-12-16', band=(123, 130), issue_price=130, listing_price=129.8),
    dict(name='Veritas Finance', kind='mainboard', status='closed', open='2026-12-09', close='2026-12-11', listing='2026-12-16', band=(333, 351), issue_price=351, listing_price=325),
    dict(name='Aditya Creative Ornaments', kind='sme', status='closed', open='2026-12-09', close='2026-12-11', listing='2026-12-16', band=(101, 106), issue_price=106, listing_price=105.9),
    dict(name='SOBO Films Holding', kind='sme', status='closed', open='2026-12-09', close='2026-12-11', listing='2026-12-16', issue_price=81, listing_price=79),
    dict(name='Social Worth Technologies', kind='mainboard', status='closed', open='2026-12-10', close='2026-12-14', listing='2026-12-17', band=(170, 179), issue_price=179, listing_price=177.95),
    dict(name='Lalbaba Engineering', kind='mainboard', status='closed', open='2026-12-10', close='2026-12-14', listing='2026-12-17', band=(400, 422), issue_price=422, listing_price=530.05),
    dict(name='Atomberg Technologies', kind='mainboard', status='closed', anchor='2026-12-10', open='2026-12-11', close='2026-12-15', allotment='2026-12-16', refund='2026-12-17', credit='2026-12-17', listing='2026-12-18', band=(120, 127), lot=118, size_cr=1329.57,
         issue_price=127, listing_price=166, day_close=178.07, last_price=172.40, prev_close=170.90, exchange='BSE and NSE', face_value=10, fresh_cr=425, ofs_cr=904.36, split=(75, 15, 10), emp_discount=9,
         sub_total=132.55, sub_retail=82.16, sub_nii=146.41, sub_qib=143.61, sub_emp=22.68, revenue=(796.98, 959.51, 1293.77), profit=(-199.08, -117.41, -148.88),
         # the stock page's All financials, FY24 to FY26: restated consolidated figures from the RHP of 6 Dec 2026 (Reference/IPO/RHP Doc.pdf, pages 92 to 97), Rs crore.
         # Total income is our sum; tax is 0 (no income tax paid on losses); net worth is as the RHP defines it, so it can differ from capital plus other equity by 0.1.
         statements={'pl': [('Revenue from operations', (796.98, 959.51, 1293.77)), ('Other income', (28.95, 41.14, 30.27)), ('Total income', (825.93, 1000.65, 1324.04)),
                            ('Adjusted EBITDA', (-152.07, -51.35, -37.12)), ('Finance costs', (27.62, 47.63, 44.91)), ('Profit before exceptional items and tax', (-199.08, -117.41, -135.97)),
                            ('Exceptional items', (0, 0, -12.91)), ('Tax', (0, 0, 0)), ('Net profit', (-199.08, -117.41, -148.88)), ('Diluted EPS (₹)', (-5.07, -2.62, -3.09))],
                     'bs': [('Share capital and convertibles', (17.48, 17.46, 17.56)), ('Other equity', (183.89, 90.35, 204.37)), ('Net worth', (201.44, 107.91, 222.04)), ('Total debt', (159.60, 176.31, 257.53)),
                            ('Property, plant and equipment', (88.48, 140.63, 189.08)), ('Investments', (174.68, 68.62, 0)), ('Total current assets', (477.71, 594.28, 789.95)), ('Total assets', (844.97, 951.13, 1194.64))],
                     'cf': [('Operating activities', (-78.20, 12.53, -248.36)), ('Investing activities', (-243.08, 23.15, -20.81)), ('Financing activities', (240.05, -20.18, 294.29)),
                            ('Net change in cash', (-81.22, 15.51, 25.12)), ('Cash at end of year', (0.12, 15.63, 40.75))]},
         registrar='MUFG Intime India', logo='atomberg.png', short='Atomberg', rhp='atomberg-technologies-rhp.pdf',
         about='Makes energy-efficient BLDC fans and home appliances such as smart locks, mixer grinders and water purifiers. Founded in 2012 at IIT Bombay, it has factories in Chakan, Pune.',
         # company facts, use of the fresh issue, strengths and risks: our wording, checked against the RHP on 23 Dec 2026.
         company=[('Founded', '2012'), ('Managing director', 'Manoj Kumar Meena'), ('Chief executive', 'Sibabrata Das'), ('Headquarters', 'Mumbai')],
         uses=[('Brand and performance marketing', 130), ('Research and development', 100), ('Repaying working capital loans', 90), ('General corporate purposes and issue expenses', 105)],
         strength_titles=['Revenue is growing', 'Leads in premium fans', 'Invests in research', 'Wide sales network', 'Own manufacturing'],
         risk_titles=['Still loss-making', 'Large tax claims', 'Loan conditions breached', 'Depends on fans', 'Mostly an offer for sale'],
         strengths=['Revenue from operations grew from ₹796.98 crore in FY24 to ₹1,293.77 crore in FY26.',
                    'It held about 46% of India\'s premium fan segment by value in FY26, according to a Redseer report.',
                    'It spent ₹86.79 crore, 6.71% of revenue, on research and development in FY26.',
                    'It sells through 621 distributors and direct dealers and 51,378 retail counters (September 2026).',
                    'It runs two plants in Pune; the appliance plant at Chakan can make 66 lakh units a year.'],
         risks=['It made a loss in FY24, FY25 and FY26.',
                'Indirect tax claims of ₹393.81 crore are disputed and pending, more than its net worth of ₹271.48 crore (September 2026).',
                'It breached loan conditions with two banks in FY25 and FY26 and expects another breach in FY27 unless waived.',
                'Home appliances, mostly fans, gave 89% of revenue in FY26, and fan demand is seasonal.',
                'About 68% of the issue is an offer for sale, so that money goes to selling shareholders and not to the company.']),
    dict(name='Oravel Stays (OYO)', kind='mainboard', status='closed', open='2026-12-11', close='2026-12-15', allotment='2026-12-16', refund='2026-12-17', credit='2026-12-17', listing='2026-12-18', band=(12, 13), lot=1153, size_cr=3350, exchange='NSE and BSE',
         issue_price=13, listing_price=13.5, sub_total=1.74, sub_retail=2.6358, sub_nii=1.4624, sub_qib=1.5769, profit=(219.53, 246.73, 993.37),
         about='Operates a technology-driven hospitality platform whose patrons are the owners, lessors and operators of the storefronts available on it.'),
    dict(name='Govindah Nutrition', kind='sme', status='closed', open='2026-12-11', close='2026-12-15', listing='2026-12-18', band=(169, 178), issue_price=178, listing_price=142.4),
    dict(name='Alps Digital Devices', size_cr=56.75, sub_total=18.27, kind='sme', status='closed', open='2026-12-15', close='2026-12-17', listing='2026-12-22', band=(112, 118)),
    dict(name='Dasra Healthcare', kind='sme', status='closed', open='2026-12-15', close='2026-12-17', listing='2026-12-22', band=(184, 194)),
    dict(name='Meta Tech Ventures', kind='sme', status='closed', open='2026-12-15', close='2026-12-17', listing='2026-12-22', issue_price=77),
    dict(name='Paptech Corp', kind='sme', status='closed', open='2026-12-15', close='2026-12-17', listing='2026-12-22', band=(95, 100)),
    dict(name='Svatantra Microfin', kind='mainboard', status='closed', open='2026-12-16', close='2026-12-18', allotment='2026-12-21', refund='2026-12-22', credit='2026-12-22', listing='2026-12-23', band=(104, 110), lot=136, size_cr=2115,
         sub_total=2.31, sub_retail=1.0698, sub_nii=1.5928, sub_qib=5.0636, revenue=(2198.35, 3441.02, 4120.91),
         about='An inclusion-focused non-banking financial company that enables financial independence for households and supports grassroots entrepreneurs in the Indian economy.'),
    dict(name='Sillverton Industries', size_cr=425, sub_total=7.25, kind='mainboard', status='closed', open='2026-12-16', close='2026-12-18', listing='2026-12-23', band=(68, 72)),
    dict(name='Carlsberg India', size_cr=3672.8, sub_total=43.51, kind='mainboard', status='closed', open='2026-12-17', close='2026-12-21', allotment='2026-12-22', listing='2026-12-24', band=(404, 425), lot=35),
    dict(name='Ujin Pharma', size_cr=293.02, sub_total=6.57, kind='mainboard', status='closed', open='2026-12-17', close='2026-12-21', allotment='2026-12-22', listing='2026-12-24', band=(145, 153), lot=90),
    dict(name='Hotel Polo Towers', size_cr=418, sub_total=1.09, kind='mainboard', status='closed', open='2026-12-17', close='2026-12-21', allotment='2026-12-22', listing='2026-12-24', band=(255, 268), lot=55),
    dict(name='APPL Containers', kind='mainboard', status='closed', open='2026-12-17', close='2026-12-21', allotment='2026-12-22', refund='2026-12-23', credit='2026-12-23', listing='2026-12-24', band=(774, 819), lot=18, size_cr=306.72,
         sub_total=5.11, sub_retail=2.5283, sub_nii=3.6527, sub_qib=10.7101, revenue=(243.94, 325.82, 117.56),
         about='A manufacturing company that focuses on container manufacturing, at its facility in Bhavnagar, Gujarat.'),
    dict(name='Harit Industries', size_cr=70, sub_total=3.98, kind='sme', status='closed', open='2026-12-17', close='2026-12-21', allotment='2026-12-22', listing='2026-12-24', band=(114, 120), lot=1200),
]
AS_OF = '2026-12-21T18:00:00+05:30'     # of the last feed update; shown under the tables
APPLY_URL = 'https://login.indiabullssecurities.com'    # where the live site's Apply buttons go (the trading login). Replace with the app's IPO deep link when there is one
FIN_YEARS = (2024, 2025, 2026)    # the years of the revenue and profit figures, as the issue pages show them
LIST_YEAR = '2027'    # the year in the titles and headings; the lists run on from Dec 2026 into Jan 2027


# The page of each issue on the live site (/ipo/<slug>), as read from the live IPO page for the first eight (the last three are the pages in Reference/IPO, named as their titles read). A detail page is built for each of them. An issue not listed here gets its name in lower case, joined by hyphens, with -ltd
# (the pattern of the seven), and no -ltd for a trust: replace with the slug from the IPO feed.
SLUGS = {'Eco Fuel Systems (India)': 'eco-fuel-systems-india-ltd', 'Krishna Buildspace': 'krishna-buildspace-ltd', 'Maharaja Polyfab': 'maharaja-polyfab-ltd',
         'Neptune Holidays': 'neptune-holidays-ltd', 'Sagar Defence Engineering': 'sagar-defence-engineering-ltd', 'Supreet Chemicals': 'supreet-chemicals-ltd',
         'Transline Technologies': 'transline-technologies-ltd', 'Conceptia Technologies': 'conceptia-technologies-ltd',
         'APPL Containers': 'appl-containers-ltd', 'Svatantra Microfin': 'svatantra-microfin-ltd', 'Oravel Stays (OYO)': 'oravel-stays-ltd'}
