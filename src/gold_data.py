"""Gold rate data for the Mumbai page: the owner's own figures from the draft (Gold Price page.html, rates dated 16 Dec 2026).
Nothing here comes from a competitor. When a live feed exists, this module is the one place to replace: the page reads only these names.
Prices are rupees per gram for 24K, 22K and 18K unless a name says otherwise."""

ASOF = '16 Dec 2026'
ASOF_ISO = '2026-12-16T10:00:00+05:30'
PREV_DATE = '15 Dec 2026'

# city: (state, region, 24K, 22K, 18K)  region is used by the directory's filter chips
CITIES = [('Mumbai', 'Maharashtra', 'west', 12775, 11710, 9581),
          ('Navi Mumbai', 'Maharashtra', 'west', 12775, 11710, 9581),
          ('Thane', 'Maharashtra', 'west', 12775, 11710, 9581),
          ('Pune', 'Maharashtra', 'west', 12775, 11710, 9581),
          ('Nashik', 'Maharashtra', 'west', 12778, 11713, 9584),
          ('Nagpur', 'Maharashtra', 'west', 12775, 11710, 9581),
          ('Ahmedabad', 'Gujarat', 'west', 12780, 11715, 9585),
          ('Surat', 'Gujarat', 'west', 12780, 11715, 9585),
          ('New Delhi', 'Delhi NCR', 'north', 12790, 11725, 9595),
          ('Jaipur', 'Rajasthan', 'north', 12790, 11725, 9595),
          ('Chennai', 'Tamil Nadu', 'south', 12845, 11775, 9640),
          ('Bengaluru', 'Karnataka', 'south', 12775, 11710, 9581),
          ('Hyderabad', 'Telangana', 'south', 12775, 11710, 9581),
          ('Kochi', 'Kerala', 'south', 12775, 11710, 9581),
          ('Kolkata', 'West Bengal', 'east', 12775, 11710, 9581)]
SLUG = lambda c: c.lower().replace(' ', '-')

TODAY = {24: 12775, 22: 11710, 18: 9581}       # Mumbai, per gram
YESTERDAY = {24: 12791, 22: 11725, 18: 9593}   # 15 Dec 2026
PCT = -0.13                                    # the day's move, as published in the draft (rounded)

# last ten days, per 10 grams: (date, 24K, 22K, 18K, move on the day in percent)
TEN_DAY = [('16 Dec 2026', 127750, 117100, 95810, -0.13), ('15 Dec 2026', 127910, 117250, 95930, -0.43),
           ('14 Dec 2026', 128460, 117760, 96350, -0.71), ('13 Dec 2026', 129380, 118600, 97040, 0.00),
           ('12 Dec 2026', 129380, 118600, 97040, 0.68), ('11 Dec 2026', 128510, 117800, 96380, -2.04),
           ('10 Dec 2026', 131180, 120250, 98390, 0.12), ('09 Dec 2026', 131020, 120100, 98270, 0.00),
           ('08 Dec 2026', 131020, 120100, 98270, 0.12), ('07 Dec 2026', 130860, 119960, 98150, -0.86)]

# the chart: 24K per gram in Mumbai, dated points only (the draft's 6M and 1Y series carry a month with no day, so they are left out)
SERIES = {'10D': [(f'2026-12-{d[:2]}', k24 / 10) for d, k24, *_ in reversed(TEN_DAY)],
          '1M': [('2026-11-16', 13150), ('2026-11-25', 12328), ('2026-11-30', 12704), ('2026-12-06', 13200), ('2026-12-11', 12851), ('2026-12-16', 12775)],
          '3M': [('2026-09-16', 15120), ('2026-10-11', 15142), ('2026-10-31', 13888), ('2026-11-25', 12328), ('2026-12-06', 13200), ('2026-12-16', 12775)]}

# 24K per gram. None: the draft gives no figure (shown as "Not available")
MONTHS = [('December 2026 (to 16 Dec)', 12600, 12775, 13200, 12600, 1.39),
          ('November 2026', 13888, 12704, 14602, 12328, -8.53),
          ('October 2026', 14924, 13888, 15142, 13888, -6.94),
          ('September 2026', None, 14957, None, 14880, -2.93),
          ('August 2026', None, None, None, None, 8.70)]

# 24K per 10 grams at each year end: (year, price, move in percent, main driver)
# what moved gold each year (the yearly table; the figures come from SINCE_1964, so both history tables agree)
YEAR_DRIVERS = {2026: 'Central bank reserves, rate policy and the rupee', 2025: 'Safe-haven demand and sovereign reserve buying',
                2024: 'A cut in customs duty and a global easing cycle', 2023: 'Global rate volatility and festive demand',
                2022: 'A stronger dollar and rising interest rates', 2021: 'Steady after the 2020 high',
                2020: 'Global liquidity and low sovereign yields', 2019: 'Rate cuts and trade tensions', 2018: 'Currency swings and shifts in global trade'}

SILVER_G = 165   # 999 silver, per gram, Mumbai

ETFS = [('Nippon India ETF Gold BeES', 'GOLDBEES'), ('HDFC Gold ETF', 'HDFCGOLD'), ('SBI Gold ETF', 'SETFGOLD'), ('ICICI Prudential Gold ETF', 'GOLDIETF'),
        ('Kotak Gold ETF', 'GOLD1'), ('Axis Gold ETF', 'AXISGOLD'), ('UTI Gold ETF', 'GOLDSHARE'), ('Tata Gold ETF', 'TATAGOLD')]
# gold mutual funds (fund of funds): name, the Gold ETF it invests in
GOLD_FUNDS = [('SBI Gold Fund', 'SBI Gold ETF'), ('HDFC Gold ETF Fund of Fund', 'HDFC Gold ETF'), ('Axis Gold Fund', 'Axis Gold ETF'),
              ('Kotak Gold Fund', 'Kotak Gold ETF'), ('Nippon India Gold Savings Fund', 'Nippon India ETF Gold BeES'), ('ICICI Prudential Gold ETF FOF', 'ICICI Prudential Gold ETF')]

# returns from each scheme's NAV (AMFI data, read through api.mfapi.in on 16 Dec 2026): 1 year, and 3 years annualised; None: under 3 years old
# funds are the Direct plan, growth option. Scheme codes, to refresh: {'Nippon India ETF Gold BeES': 140088, 'HDFC Gold ETF': 113049, 'SBI Gold ETF': 111954, 'ICICI Prudential Gold ETF': 113076, 'Kotak Gold ETF': 106193, 'Axis Gold ETF': 113434, 'UTI Gold ETF': 105463, 'Tata Gold ETF': 152284, 'SBI Gold Fund': 119788, 'HDFC Gold ETF Fund of Fund': 119132, 'Axis Gold Fund': 120473, 'Kotak Gold Fund': 119781, 'Nippon India Gold Savings Fund': 118663, 'ICICI Prudential Gold ETF FOF': 120685}
NAV_DATE = '15 Dec 2026'
RETURNS = {
           'Nippon India ETF Gold BeES': (-6.13, 24.99),
           'HDFC Gold ETF': (-5.95, 25.05),
           'SBI Gold ETF': (-5.97, 25.12),
           'ICICI Prudential Gold ETF': (-5.82, 25.33),
           'Kotak Gold ETF': (-5.89, 25.22),
           'Axis Gold ETF': (-6.03, 24.86),
           'UTI Gold ETF': (-6.09, 25.21),
           'Tata Gold ETF': (-6.55, None),
           'SBI Gold Fund': (-6.83, 25.08),
           'HDFC Gold ETF Fund of Fund': (-6.9, 24.99),
           'Axis Gold Fund': (-6.83, 24.83),
           'Kotak Gold Fund': (-6.89, 25.07),
           'Nippon India Gold Savings Fund': (-6.92, 24.93),
           'ICICI Prudential Gold ETF FOF': (-6.56, 25.28)}

# India since 1964: yearly average, 24K per 10 grams (indicative: widely published figures, to be checked against the RBI series before launch)
SINCE_1964 = [(1964, 63.25), (1965, 71.75), (1966, 83.75), (1967, 102.5), (1968, 162), (1969, 176), (1970, 184), (1971, 193), (1972, 202), (1973, 278.5),
              (1974, 506), (1975, 540), (1976, 432), (1977, 486), (1978, 685), (1979, 937), (1980, 1330), (1981, 1670), (1982, 1645), (1983, 1800),
              (1984, 1970), (1985, 2130), (1986, 2140), (1987, 2570), (1988, 3130), (1989, 3140), (1990, 3200), (1991, 3466), (1992, 4334), (1993, 4140),
              (1994, 4598), (1995, 4680), (1996, 5160), (1997, 4725), (1998, 4045), (1999, 4234), (2000, 4400), (2001, 4300), (2002, 4990), (2003, 5600),
              (2004, 5850), (2005, 7000), (2006, 8400), (2007, 10800), (2008, 12500), (2009, 14500), (2010, 18500), (2011, 26400), (2012, 31050), (2013, 29600),
              (2014, 28006.5), (2015, 26343.5), (2016, 28623.5), (2017, 29667.5), (2018, 31438), (2019, 35220), (2020, 48651),
              (2021, 48720), (2022, 46360), (2023, 53270), (2024, 63820), (2025, 79200)]

GST = 0.03          # on the bill
HALLMARK = 45       # hallmarking fee for one piece, rupees (the draft's figure)
ETF_FEE = 0.001     # brokerage and exchange charges on an ETF buy, assumed at 0.1% (the draft's figure); the fund's yearly expense ratio is extra

WEIGHTS = [(1, '1 gram'), (8, '8 grams (1 sovereign)'), (10, '10 grams'), (12, '12 grams (1 tola)'), (100, '100 grams')]
PER = {1: 'per gram', 8: 'per 8 grams (1 sovereign)', 10: 'per 10 grams', 12: 'per 12 grams (1 tola)', 100: 'per 100 grams'}
NAMES = {24: '24K · 99.9% pure', 22: '22K · 91.6% hallmark', 18: '18K · 75% pure'}


# ---------------------------------------------------------------- longer chart ranges (indicative)
# The 6M, 1Y, 3Y and 5Y chart ranges use indicative figures until a published rate history is connected.
# Real inputs: the draft's own month-end points for Jan to Dec 2026 and the yearly rates in SINCE_1964. Everything between two of those
# points is a smooth path with a small, fixed wobble (no randomness: the same page every build). 2021 is the series' 48,720 per 10 g.
# Known gap in the draft itself: its 2025 year-end (79,200 per 10 g) sits far below its January 2026 point (11,850 per gram), so the 3Y and 5Y paths step up there.
import calendar as _cal, math as _m

_YEAR_END = {2021: 4872, 2022: 4636, 2023: 5327, 2024: 6382, 2025: 7920}                     # 24K per gram at 31 Dec
_2026 = {1: 11850, 3: 12490, 5: 13640, 6: 14078, 7: 14460, 8: 15677, 9: 14957, 10: 13888, 11: 12704}   # month ends; June is July's close less the draft's +2.71%


def _months():
    ms = [(2021, 12)] + [(y, m) for y in range(2022, 2027) for m in range(1, 13)]
    known = {(y, 12): v for y, v in _YEAR_END.items()}
    known.update({(2026, m): v for m, v in _2026.items()})
    known[(2026, 12)] = TODAY[24]
    out = {}
    keys = [k for k in ms if k in known]
    for i, k in enumerate(ms):
        if k in known: out[k] = known[k]; continue
        a = max(x for x in keys if x < k); b = min(x for x in keys if x > k)
        ia, ib, ik = ms.index(a), ms.index(b), i
        f = (ik - ia) / (ib - ia); base = known[a] + (known[b] - known[a]) * f
        out[k] = round(base)
    return ms, out


def _walk(lo, hi):
    ms, v = _months()
    pts = []
    for i, (y, m) in enumerate(ms):
        if not (lo <= (y, m) <= hi): continue
        val = v[(y, m)]
        known = (y, m) in {(yy, 12) for yy in _YEAR_END} or (y == 2026 and (m in _2026 or m == 12))
        if not known: val = round(val * (1 + .012 * _m.sin(i * 1.9 + 1)))
        d = 16 if (y, m) == (2026, 12) else _cal.monthrange(y, m)[1]
        pts.append((f'{y}-{m:02d}-{d:02d}', val))
    return pts


SERIES['6M'] = _walk((2026, 6), (2026, 12))
SERIES['1Y'] = _walk((2026, 1), (2026, 12))
SERIES['3Y'] = _walk((2023, 12), (2026, 12))
SERIES['5Y'] = _walk((2021, 12), (2026, 12))


# ---------------------------------------------------------------- one record per place
# The page is written once and printed for each city in CITIES. Mumbai is the benchmark city: the series above are its own. A city's rates are
# the benchmark plus its own difference per gram in each purity (CITIES holds today's rates; the difference is carried through the 10 days, the
# months and the chart ranges). Dummy until a per-city rate feed is connected: replace use() with the feed and nothing else changes.
NEARBY = {'Mumbai': ['Navi Mumbai', 'Thane', 'Pune', 'Nashik', 'Surat'], 'Navi Mumbai': ['Mumbai', 'Thane', 'Pune', 'Nashik', 'Surat'],
          'Thane': ['Mumbai', 'Navi Mumbai', 'Pune', 'Nashik', 'Surat'], 'Pune': ['Mumbai', 'Navi Mumbai', 'Thane', 'Nashik', 'Nagpur'],
          'Nashik': ['Mumbai', 'Thane', 'Pune', 'Navi Mumbai', 'Surat'], 'Nagpur': ['Hyderabad', 'Nashik', 'Pune', 'Mumbai', 'Kolkata'],
          'Ahmedabad': ['Surat', 'Mumbai', 'Jaipur', 'Nashik', 'New Delhi'], 'Surat': ['Ahmedabad', 'Mumbai', 'Navi Mumbai', 'Thane', 'Nashik'],
          'New Delhi': ['Jaipur', 'Ahmedabad', 'Mumbai', 'Kolkata', 'Nagpur'], 'Jaipur': ['New Delhi', 'Ahmedabad', 'Surat', 'Mumbai', 'Pune'],
          'Chennai': ['Bengaluru', 'Hyderabad', 'Kochi', 'Pune', 'Mumbai'], 'Bengaluru': ['Chennai', 'Hyderabad', 'Kochi', 'Pune', 'Mumbai'],
          'Hyderabad': ['Bengaluru', 'Chennai', 'Nagpur', 'Pune', 'Kochi'], 'Kochi': ['Bengaluru', 'Chennai', 'Hyderabad', 'Mumbai', 'Pune'],
          'Kolkata': ['Nagpur', 'Hyderabad', 'New Delhi', 'Chennai', 'Mumbai']}
BENCH = 'Mumbai'
STATE_NAME = {'Delhi NCR': 'Delhi'}      # CITIES carries a region label for Delhi; the state pages use the state's name
import gold_places as _P
_BASE = dict(TODAY=dict(TODAY), YESTERDAY=dict(YESTERDAY), TEN_DAY=list(TEN_DAY), SERIES={k: list(v) for k, v in SERIES.items()}, MONTHS=list(MONTHS))   # Mumbai's own series
PLACE = {}

# every place: the 15 priced cities, the derived cities and the state-level places (gold_places.py says how a derived rate is worked out)
_priced = {c[0]: (c[3], c[4], c[5]) for c in CITIES}
MORE = []; ANCHOR = {}; KIND = {c[0]: 'city' for c in CITIES}
STATE_PLACES = {}                         # state -> every city page under it, priced cities first, then the derived ones
for _c in CITIES: STATE_PLACES.setdefault(STATE_NAME.get(_c[1], _c[1]), []).append(_c[0])
for _s, _cs in _P.STATE_CITIES.items():
    for _c in _cs:
        _a = _P.CITY_ANCHOR.get(_c, _P.STATE_ANCHOR[_s]); ANCHOR[_c] = _a; KIND[_c] = 'city'
        MORE.append((_c, _s, next(r[2] for r in CITIES if r[0] == _a), *_P.derive(_c, _priced, _a)))
        STATE_PLACES.setdefault(_s, []).append(_c)
STATE_MAIN = {}                           # state -> the place whose rate heads the state page
for _s in STATE_PLACES:
    if _s == 'Chandigarh': continue       # a union territory with one city: its city page is the page
    STATE_MAIN[_s] = STATE_PLACES[_s][0] if STATE_PLACES[_s][0] in _priced else _s
for _s in list(STATE_MAIN) + _P.STATE_ONLY:     # a state with no priced city, or no city at all, is priced as a place of its own
    if _s in _priced or (_s in STATE_MAIN and STATE_MAIN[_s] != _s): continue
    _a = _P.STATE_ANCHOR[_s]; ANCHOR[_s] = _a; KIND[_s] = 'state'
    MORE.append((_s, _s, next(r[2] for r in CITIES if r[0] == _a), *_P.derive(_s, _priced, _a)))
    STATE_MAIN[_s] = _s; STATE_PLACES.setdefault(_s, [])
ROWS = {r[0]: r for r in list(CITIES) + MORE}
ROW = lambda name: ROWS[name]
MAJOR = [c[0] for c in CITIES]            # the cities with their own five-tab pages
_first = _P.MAJOR_STATES
STATES = _first + sorted(s for s in STATE_MAIN if s not in _first)      # every state page, the busiest first


def _nearby(name, state):
    sib = [c for c in STATE_PLACES.get(state, []) if c != name]
    if name in NEARBY: return NEARBY[name]
    k = sib.index(name) if name in sib else 0
    near = [ANCHOR[name]] if ANCHOR.get(name) and ANCHOR[name] not in sib else []
    return near + sib[:5]


def use(name):
    """Point the module's rates at one place (the page generator reads TODAY, YESTERDAY, TEN_DAY, SERIES, MONTHS and PLACE)."""
    row = ROWS[name]
    d = {24: row[3] - _BASE['TODAY'][24], 22: row[4] - _BASE['TODAY'][22], 18: row[5] - _BASE['TODAY'][18]}
    g = globals()
    g['TODAY'] = {k: v + d[k] for k, v in _BASE['TODAY'].items()}
    g['YESTERDAY'] = {k: v + d[k] for k, v in _BASE['YESTERDAY'].items()}
    g['TEN_DAY'] = [(t, a + d[24] * 10, b + d[22] * 10, c + d[18] * 10, p) for t, a, b, c, p in _BASE['TEN_DAY']]
    g['SERIES'] = {k: [(t, v + d[24]) for t, v in rows] for k, rows in _BASE['SERIES'].items()}
    g['MONTHS'] = [(n, *(None if x is None else x + d[24] for x in vals[:4]), vals[4]) for n, *vals in _BASE['MONTHS']]
    state = STATE_NAME.get(row[1], row[1])
    PLACE.clear()
    PLACE.update(name=name, slug=SLUG(name), state=state, region=row[2], nearby=_nearby(name, state), d=d, bench=(name == BENCH), kind=KIND[name], anchor=ANCHOR.get(name),
                 has_state=state in STATE_MAIN)
    return PLACE


use(BENCH)


def price_at(iso):
    """24K per gram on a date: the dated points of every chart range (this place's), joined by straight lines; before the first point, the first."""
    import datetime as _dt
    pts = sorted({d: v for rows in SERIES.values() for d, v in rows}.items())
    if iso <= pts[0][0]: return pts[0][1]
    day = lambda x: _dt.date.fromisoformat(x).toordinal()
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        if d0 <= iso <= d1: return v0 + (v1 - v0) * (day(iso) - day(d0)) / (day(d1) - day(d0))
    return pts[-1][1]


# how far back each return looks (the stock page's seven periods), as dates from ASOF_ISO
RETURN_FROM = [('1W', '2026-12-09'), ('1M', '2026-11-16'), ('3M', '2026-09-16'), ('6M', '2026-06-16'), ('1Y', '2025-12-16'), ('3Y', '2023-12-16'), ('5Y', '2021-12-16')]
