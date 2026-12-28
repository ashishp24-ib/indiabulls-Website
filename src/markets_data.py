"""The figures and words of the market list pages (src/markets.py). No price feed is connected yet: the prices, changes and volumes here are stand-ins,
and the pages are noindex until a feed replaces them.

Each list is one entry of LISTS: its address, words, columns and rows. A new list of stocks is a new entry; the template does not change.
A row: (company, symbol, index group, price in rupees, change on the day in %, shares traded). The lists share these rows, so a company shows the same figures on every tab."""

import random

ASOF = '28 Dec 2026'
ASOF_ISO = '2026-12-28'

# the chips above the table: (value on the row, label)
GROUPS = [('n50', 'Nifty 50'), ('next50', 'Next 50'), ('mid', 'Midcap 150'), ('small', 'Smallcap 250')]

# companies with a page of their own
STOCK_PAGES = {'RELIANCE': '/stock/reliance-industries-ltd'}

RISEN = [
    ('JSW Steel', 'JSWSTEEL', 'n50', 1048.70, 2.14, 3845210), ('Bharat Electronics', 'BEL', 'n50', 402.35, 3.62, 18452300), ('Hindalco Industries', 'HINDALCO', 'n50', 688.90, 3.05, 6235410),
    ('Adani Ports', 'ADANIPORTS', 'n50', 1455.20, 2.78, 3210875), ('Trent', 'TRENT', 'n50', 5214.00, 1.96, 845120),
    ('Hindustan Aeronautics', 'HAL', 'next50', 4488.75, 4.41, 2145630), ('DLF', 'DLF', 'next50', 812.40, 3.18, 3854120), ('Vedanta', 'VEDL', 'next50', 471.55, 2.67, 12458700),
    ('Siemens', 'SIEMENS', 'next50', 6890.30, 1.84, 254310), ('Indian Oil', 'IOC', 'next50', 168.22, 1.52, 9874500),
    ('Suzlon Energy', 'SUZLON', 'mid', 62.48, 5.29, 97101892), ('Yes Bank', 'YESBANK', 'mid', 21.06, 6.96, 54833327), ('Dixon Technologies', 'DIXON', 'mid', 15240.00, 4.02, 412560),
    ('Voltas', 'VOLTAS', 'mid', 1388.65, 2.91, 1025400), ('BSE', 'BSE', 'mid', 2642.10, 2.35, 3652140),
    ('Inox Wind', 'INOXWIND', 'small', 155.30, 4.68, 7845372), ('Olectra Greentech', 'OLECTRA', 'small', 1212.00, 4.40, 1023930), ('CSB Bank', 'CSBBANK', 'small', 388.20, 2.87, 376854),
    ('CESC', 'CESC', 'small', 172.85, 3.47, 2894510), ('KEC International', 'KEC', 'small', 926.40, 7.12, 2148900),
]

FALLEN = [
    ('Infosys', 'INFY', 'n50', 1512.30, -2.46, 8452100), ('Tata Consultancy Services', 'TCS', 'n50', 3185.40, -1.92, 2548760), ('Asian Paints', 'ASIANPAINT', 'n50', 2410.85, -1.74, 1125400),
    ('Maruti Suzuki', 'MARUTI', 'n50', 12480.00, -1.38, 452180), ('Wipro', 'WIPRO', 'n50', 248.60, -2.95, 14250300),
    ('Avenue Supermarts', 'DMART', 'next50', 3862.15, -2.21, 684250), ('Pidilite Industries', 'PIDILITIND', 'next50', 1486.70, -1.45, 521430), ('Havells India', 'HAVELLS', 'next50', 1524.25, -1.88, 785640),
    ('Zydus Lifesciences', 'ZYDUSLIFE', 'next50', 948.10, -2.64, 1254870), ('Info Edge', 'NAUKRI', 'next50', 1322.55, -3.12, 965210),
    ('Page Industries', 'PAGEIND', 'mid', 40215.00, -1.66, 28450), ('Coforge', 'COFORGE', 'mid', 1684.90, -4.05, 2451800), ('Mphasis', 'MPHASIS', 'mid', 2745.35, -3.28, 741250),
    ('Jubilant FoodWorks', 'JUBLFOOD', 'mid', 612.40, -2.83, 2365410), ('Astral', 'ASTRAL', 'mid', 1418.75, -2.07, 654120),
    ('Tanla Platforms', 'TANLA', 'small', 604.20, -5.14, 1542360), ('Cyient', 'CYIENT', 'small', 1145.60, -3.76, 452870), ('Route Mobile', 'ROUTE', 'small', 812.95, -4.32, 325640),
    ('Sonata Software', 'SONATSOFTW', 'small', 356.15, -3.41, 1874200), ('Birlasoft', 'BSOFT', 'small', 388.70, -2.58, 1965300),
]

# heavily traded, with a small move
STEADY = [
    ('Reliance Industries', 'RELIANCE', 'n50', 1334.70, -0.07, 11845210), ('HDFC Bank', 'HDFCBANK', 'n50', 996.45, 0.31, 21458700),
    ('ICICI Bank', 'ICICIBANK', 'n50', 1372.10, -0.42, 12845300), ('State Bank of India', 'SBIN', 'n50', 968.25, 0.56, 14520860),
]
EVERY = RISEN + FALLEN + STEADY

# volume on the day as a multiple of the past week's average
SURGE = {'KEC': 8.4, 'OLECTRA': 6.1, 'INOXWIND': 5.7, 'TANLA': 5.2, 'YESBANK': 4.8, 'HAL': 4.3, 'COFORGE': 3.9, 'SUZLON': 3.6, 'DIXON': 3.4, 'BEL': 3.1,
         'ROUTE': 2.9, 'NAUKRI': 2.7, 'CESC': 2.5, 'DLF': 2.3, 'CYIENT': 2.2}

# shares in the news today
IN_NEWS = {'YESBANK', 'INOXWIND', 'OLECTRA', 'TCS'}

# 52-week (high, low) of every share: Reliance's from its stock page, the rest stand-ins. Every other riser is at its high today and every other faller at its low: the two 52W lists
AT_HIGH = {r[1] for r in RISEN[::2]}
AT_LOW = {r[1] for r in FALLEN[::2]}


def _range(r):
    rnd = random.Random(r[1] + '52w')
    high, low = r[3] * (1 + rnd.uniform(0.06, 0.35)), r[3] * (1 - rnd.uniform(0.12, 0.4))
    return (round(r[3] * 1.004 if r[1] in AT_HIGH else high, 2), round(r[3] * 0.996 if r[1] in AT_LOW else low, 2))


RANGE_52W = {r[1]: _range(r) for r in EVERY}
RANGE_52W['RELIANCE'] = (1611.80, 1152.20)

LISTS = [
    dict(slug='top-gainers', name='Top gainers', by='chg', down_first=True, cols=['range52', 'vol'],
         title='Top Gainers Today on NSE: Share Price and Volume | Indiabulls',
         desc='NSE top gainers today with share price, one-day change, 52-week range and volume. Filter by Nifty 50, Next 50, Midcap 150 or Smallcap 250.',
         h1='Top Gainers Today on NSE',
         lead='Shares that rose the most today, ranked by percentage change.',
         sections=[
             ('What is a top gainer?', 'A top gainer is a share whose price has risen the most, in percent, since the previous close. Ranking by percentage puts a ₹50 share and a ₹5,000 share on equal terms.'),
             ('Why do shares rise sharply?', 'Common reasons are quarterly results, a large order, a policy change, a broker upgrade, a corporate action or a rally across the whole sector. Check the company\'s exchange filings to see which applies.'),
             ('What to check before you buy', 'Look at volume, the 52-week range and the company\'s valuation. A rise on heavy volume has more trades behind it than one on a few. A share near its 52-week high has already moved a long way.')],
         faqs=[('How is the list of top gainers ranked?', 'By the percentage change in price from the previous close, biggest rise first. You can also sort by company, 52-week range or volume.'),
               ('Are today\'s top gainers good stocks to buy?', 'Not on that basis alone. The list shows one day\'s price move, not whether the business is sound or fairly priced.'),
               ('Is there a limit to how much a share can rise in a day?', 'Many NSE shares have a daily price band, such as 5%, 10% or 20%. Shares that also trade in futures and options have no fixed band, but orders are checked against a moving price range.'),
               ('What is the difference between top gainers and volume shockers?', 'Top gainers are ranked by price rise. Volume shockers are ranked by how far today\'s volume is above its usual level, whichever way the price moved.'),
               ('Can I buy a top gainer on the same day?', 'Yes, during market hours if there are sellers. A share locked at its upper price band may have buyers only, so an order can stay unfilled.')],
         rows=RISEN),
    dict(slug='top-losers', name='Top losers', by='chg', down_first=False, cols=['range52', 'vol'],
         title='Top Losers Today on NSE: Share Price and Volume | Indiabulls',
         desc='NSE top losers today with share price, one-day fall, 52-week range and volume. Filter by Nifty 50, Next 50, Midcap 150 or Smallcap 250.',
         h1='Top Losers Today on NSE',
         lead='Shares that fell the most today, ranked by percentage change.',
         sections=[
             ('What is a top loser?', 'A top loser is a share whose price has fallen the most, in percent, since the previous close.'),
             ('Why do shares fall sharply?', 'Common reasons are weak results, a downgrade, a regulatory action, a large holder selling, or a fall across the sector or the whole market. A share can also adjust down on its ex-dividend, split or bonus date.'),
             ('What to check before you act', 'Find out whether the news changes what the company can earn. Then look at its debt, the volume behind the fall and where the price sits in its 52-week range.')],
         faqs=[('How is the list of top losers ranked?', 'By the percentage change in price from the previous close, biggest fall first.'),
               ('Should I buy a share because it fell today?', 'A lower price alone does not make a share cheap. Understand why it fell and how much more you could bear to lose.'),
               ('Can a share keep falling after a big drop?', 'Yes. Some recover and some keep falling; one day does not tell you which.'),
               ('What is a lower circuit?', 'It is the lowest price allowed for the day for a share with a price band. At that level there may be only sellers, so you may not be able to sell.'),
               ('Does a fall after a split mean the share is a loser?', 'No. After a split or bonus the price is reset for the larger number of shares. Your holding\'s value does not fall for that reason.')],
         rows=FALLEN),
    dict(slug='volume-shockers', name='Volume shockers', by='xavg', down_first=True, cols=['xavg', 'range52', 'vol'],
         title='Volume Shockers Today: NSE Stocks With High Volume | Indiabulls',
         desc='NSE volume shockers today: shares trading far above their weekly average volume, with price, one-day change and 52-week range.',
         h1='Volume Shockers Today on NSE',
         lead='Shares trading far more than their average of the past week.',
         sections=[
             ('What is a volume shocker?', 'A volume shocker is a share that has traded several times its usual number of shares. "5×" means five times the average daily volume of the past week.'),
             ('What can cause a volume spike?', 'Results, news, a block deal, a change in an index, or heavy short-term trading can all bring in far more orders than usual.'),
             ('How to read it with price', 'High volume with a rising price shows many trades at higher prices; with a falling price it shows heavy selling into demand. Volume alone does not show direction.')],
         faqs=[('How are volume shockers ranked?', 'By today\'s volume divided by the average daily volume of the past week, highest first.'),
               ('Is high volume a buy signal?', 'No. It shows that interest has jumped, not where the price will go.'),
               ('What is delivery volume?', 'It is the part of the traded shares that move into buyers\' demat accounts, not squared off the same day. NSE publishes it after the market closes.'),
               ('Why can a small company show a very high multiple?', 'Its usual volume is low, so a modest number of extra trades is a large multiple. Such shares can be hard to sell later.'),
               ('Where can I find the reason for a spike?', 'Look at the company\'s announcements on NSE and BSE, and at bulk and block deal data for the day.')],
         rows=[r for r in EVERY if r[1] in SURGE]),
    dict(slug='most-traded', name='Most traded', by='vol', down_first=True, cols=['range52', 'vol'],
         title='Most Traded Stocks Today on NSE by Volume | Indiabulls',
         desc='Most traded NSE stocks today by volume, with share price, one-day change and 52-week range. Filter by Nifty 50, Next 50, midcap or smallcap.',
         h1='Most Traded Stocks Today on NSE',
         lead='Shares with the highest number of shares traded today.',
         sections=[
             ('What does most traded mean?', 'These shares changed hands the most today, counted in number of shares. This is volume, not the rupee value traded.'),
             ('Why does liquidity matter?', 'A heavily traded share usually has many buyers and sellers close to the last price, so you can enter and exit with less price slippage.'),
             ('Why low-priced shares appear often', 'The same money buys many more units of a ₹20 share than of a ₹2,000 share. Compare traded value too before you judge interest.')],
         faqs=[('What is trading volume?', 'The number of shares that changed hands during the day. Each trade is counted once.'),
               ('Is volume the same as traded value?', 'No. Traded value is the number of shares multiplied by the price of each trade.'),
               ('Are the most traded stocks safer?', 'They are usually easier to buy and sell, but their prices can still move sharply.'),
               ('When is trading volume highest?', 'It is often high soon after the market opens at 9:15 am and again towards the 3:30 pm close.'),
               ('How is this different from volume shockers?', 'This list ranks by the number of shares. Volume shockers ranks by how unusual today\'s volume is for that share.')],
         rows=sorted(EVERY, key=lambda r: -r[5])[:20]),
    dict(slug='52-week-high', name='52W high', by='chg', down_first=True, cols=['high52', 'vol'],
         title='52 Week High Stocks Today on NSE | Indiabulls',
         desc='NSE stocks at or near their 52-week high today, with share price, one-day change, the 52-week high and volume.',
         h1='52 Week High Stocks on NSE',
         lead='Shares at or near their highest price of the past year.',
         sections=[
             ('What is a 52-week high?', 'It is the highest price at which a share has traded in the past 52 weeks. The level moves as older days drop out of the window.'),
             ('Is a new high a good sign?', 'It shows buyers have paid more than at any time in a year. It does not show whether earnings support that price.'),
             ('What to check', 'Compare the price with earnings and with similar companies, and see whether volume rose with the price. Decide in advance how much loss you would accept.')],
         faqs=[('How often does the 52-week high change?', 'It changes when the price goes above it, or when the day that set it falls out of the 52-week window.'),
               ('Is a share at its 52-week high expensive?', 'Not always. Its earnings may have grown as fast as its price. Check the valuation.'),
               ('What is the difference between a 52-week high and an all-time high?', 'A 52-week high covers the past year. An all-time high is the highest price since the share was listed.'),
               ('Are 52-week highs adjusted for splits and bonuses?', 'Exchanges and most data services adjust past prices for splits and bonuses, so the levels stay comparable.'),
               ('Can a share at a high fall quickly?', 'Yes. Any share can fall, and some turn back soon after setting a high.')],
         rows=[r for r in RISEN if r[1] in AT_HIGH]),
    dict(slug='52-week-low', name='52W low', by='chg', down_first=False, cols=['low52', 'vol'],
         title='52 Week Low Stocks Today on NSE | Indiabulls',
         desc='NSE stocks at or near their 52-week low today, with share price, one-day change, the 52-week low and volume.',
         h1='52 Week Low Stocks on NSE',
         lead='Shares at or near their lowest price of the past year.',
         sections=[
             ('What is a 52-week low?', 'It is the lowest price at which a share has traded in the past 52 weeks.'),
             ('Is a 52-week low a buying chance?', 'Sometimes a sound company is marked down with its sector. Often a low reflects real trouble, such as falling profits or high debt.'),
             ('What to check', 'Read the last few results, look at debt and cash flow, and see whether the whole sector is falling or only this company.')],
         faqs=[('Can a share fall below its 52-week low?', 'Yes. A new low can be followed by more.'),
               ('What is a value trap?', 'A share that looks cheap because the price fell, but stays cheap or falls further because the business is weakening.'),
               ('Should I average down on a share at its low?', 'Only if your reason for owning it still holds. Buying more adds to your risk in one company.'),
               ('Why do many shares hit lows together?', 'A fall in the whole market or in one sector can pull many shares to their lows at the same time.'),
               ('How is the 52-week range shown on other lists?', 'As a bar from L (the low) to H (the high), with a dot at today\'s price.')],
         rows=[r for r in FALLEN if r[1] in AT_LOW]),
]
