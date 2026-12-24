"""Mutual fund facts, transcribed from the Indiabulls app's fund screen (Reference/Mutual Funds). The NAV history is in src/mf_nav.json (AMFI, scheme 119732).
AS_OF is the app screen's NAV date. Returns and the day change are the app's own figures; the chart and the return calculator use the NAV history."""
AS_OF = '2025-08-01'

FUND = dict(
    slug='sbi-psu-direct-plan-growth', name='SBI PSU Direct Plan Growth', short='SBI PSU Fund', house='SBI Mutual Fund', mono='SBI',
    category='Equity', sub='Thematic', risk='Very high', plan='Direct', option='Growth', isin='INF200K01UY4',
    min_sip=500, rating=4, size_cr=5427, expense=0.85, benchmark='BSE PSU Total Return Index', holdings_count=27,
    # (company, symbol, sector, share of assets). The first four are the app's; the other six and every sector are stand-ins until the portfolio feed is connected
    holdings=[('IFCI', 'IFCI', 'Financials', 12.96), ('Garden Reach', 'GRSE', 'Industrials', 10.08), ('MMTC', 'MMTC', 'Materials', 9.05), ('Mazagon Dock Ship', 'MAZDOCK', 'Industrials', 8.36),
              ('Bharat Electronics', 'BEL', 'Industrials', 7.10), ('State Bank of India', 'SBIN', 'Financials', 6.85), ('NTPC', 'NTPC', 'Utilities', 5.90), ('Power Grid', 'POWERGRID', 'Utilities', 4.80),
              ('ONGC', 'ONGC', 'Energy', 3.95), ('Coal India', 'COALINDIA', 'Energy', 3.40)],
    # stand-ins until the portfolio and risk feeds are connected
    split=[('asset', 'Asset split', [('Equity', 97.8), ('Cash', 2.2)]),
           ('cap', 'Market cap', [('Large cap', 58.0), ('Mid cap', 24.0), ('Small cap', 18.0)]),
           ('sector', 'Sectors', [('Industrials', 30.0), ('Financials', 24.0), ('Energy', 17.0), ('Materials', 11.0), ('Utilities', 9.0), ('Technology', 5.0), ('Others', 4.0)])],
    ratios=[('P/E ratio', '12.4'), ('P/B ratio', '2.10'), ('Alpha', '3.20'), ('Beta', '0.94'), ('Sharpe', '1.28'), ('Sortino', '1.85')],
    min_first=5000, min_more=1000,
    vs_category=('Above average', 'High'), fd_rate=7.0, direct_since='1 Jan 2013',   # return and risk against the category (stand-ins until the research feed is connected); the bank deposit rate is an assumption shown on the page
    category_avg={1: -13.4, 3: 33.0, 5: 31.7, 10: None, 'all': None}, rank={1: 1, 3: 1, 5: 2, 10: None, 'all': None},
    exit_load='0.50% if units are redeemed within 30 days.', stamp_duty='0.005% on investment, from 1 July 2020.',
    tax=['Redeem within 1 year: gains are taxed at 20%.', 'Redeem after 1 year: gains above ₹1.25 lakh in a financial year are taxed at 12.5%.'],
    objective='The scheme seeks to provide opportunities for long-term growth through an active management of investments in a diversified basket of equity stocks '
              'of domestic Public Sector Undertakings and in debt and money market instruments issued by PSUs and others.',
    managers=[dict(   # one or more; each gets its own card
        name='Rohit Shimpi', since='Jun 2024', education='B.Com., PGDBM (Finance), CFA.',
                 experience='Before joining SBI Mutual Fund he worked with CNBC TV18, the offshore research centre of JP Morgan and HDFC Standard Life Insurance.',
                 also=['SBI ESG Exclusionary Strategy Fund', 'SBI Retirement Benefit Fund, Aggressive Plan', 'SBI Retirement Benefit Fund, Aggressive Hybrid Plan', 'SBI Retirement Benefit Fund, Conservative Plan'])],
    amc=dict(rank='#1 in India', aum_cr=1193297.31, since='29 Jun 1987',
             address='9th Floor, Crescenzo, C-38 & 39, G Block, Bandra Kurla Complex, Bandra (East), Mumbai 400051', phone='022-61793000 / 1800-425-5425', web='www.sbimf.com'),
    rta=dict(custodian='SBI-SG Global Securities Services Pvt. Ltd.', name='CAMS', address='7th Floor, Tower II, Rayala Towers, 158 Anna Salai, Chennai', email='enq_h@camsonline.com', web='www.camsonline.com'),
    other_plan='SBI PSU Direct Plan IDCW',
    # other PSU funds, Direct Growth, annualised 1, 3 and 5 years to AS_OF from their AMFI NAV histories
    peers=[   # name, logo symbol of the fund house, 1Y, 3Y, 5Y, size in ₹ Cr, expense ratio
        ('Invesco India PSU Equity Fund', None, -11.8, 33.1, 29.4, 1391, 0.91), ('Aditya Birla SL PSU Equity Fund', 'abslamc', -14.7, 30.8, 32.1, 5662, 0.58),
        ('ICICI Prudential PSU Equity Fund', 'iciciamc', -11.3, None, None, 2104, 0.62)],
    headline_3y=33.22, day_pct=1.30, returns={1: -9.1, 3: 33.22, 5: 31.3, 'all': 11.7},   # as the app shows them
    explore=[('Tata Gold ETF FoF Fund', 'Gold', 4, None, 'tatainvest'), ('Tata Small Cap Fund', 'Small cap equity', 4, 26.09, 'tatainvest'),
             ('Mirae Asset ELSS Tax Saver Fund', 'ELSS equity', 3, 18.29, None), ('Motilal Oswal Midcap Fund', 'Mid cap equity', 5, 36.75, 'motilalofs')],
)
