"""Silver rate data for the silver pages. One figure is the owner's own: 999 silver at 165 rupees a gram in Mumbai on 16 Dec 2026 (the gold draft's silver tile, gold_data.SILVER_G).
Everything else is derived, so the pages read as a whole until a silver rate feed is connected. Replace this module with the feed; the pages read only these names.

How the numbers are worked out (all of it is deterministic: the same page every build):
- History: Mumbai's gold history (gold_data) divided by a gold-to-silver ratio that drifts a little around today's. So silver moves with gold, with its own wobble.
- Purity: 925 and 800 are the share of pure silver in 999 (92.5% and 80%), before making charges.
- A city or state differs from Mumbai by half of its gold difference, in percent. Silver rates barely differ between cities.
Never present these as quotes: they are for building the pages.
"""
import datetime as _d, math as _m
import gold_data as G

ASOF, ASOF_ISO, PREV_DATE, SLUG = G.ASOF, G.ASOF_ISO, G.PREV_DATE, G.SLUG
KEYS = ('999', '925', '800')
FACTOR = {'999': 1.0, '925': .925, '800': .8}
NAMES = {'999': '999 · fine silver', '925': '925 · sterling silver', '800': '800 · 80% silver'}
WORDS = {'999': 'fine silver', '925': 'sterling', '800': '80% silver'}
WEIGHTS = [(1, '1 gram'), (10, '10 grams'), (100, '100 grams'), (500, '500 grams'), (1000, '1 kg')]
PER = {1: 'per gram', 10: 'per 10 grams', 100: 'per 100 grams', 500: 'per 500 grams', 1000: 'per kg'}
QUOTE = [(1, '1 g'), (10, '10 g'), (100, '100 g'), (1000, '1 kg')]      # the weight chips and the phone's weight list
GST = 0.03
ETF_FEE = 0.001
MAKING = 12          # default making and wastage on silver jewellery, percent; the calculator lets the reader change it
DEFAULT_G = 1000     # the price block and the chart start at 1 kg, the way silver is quoted

_B = G._BASE
_T0 = _d.date(2026, 12, 16).toordinal()
_R0 = _B['TODAY'][24] / G.SILVER_G
_ph = lambda o: _m.sin(.37 * o + .6)


def ratio(iso):
    """Gold to silver, for a date: about 77 today, drifting a few percent either way."""
    o = _d.date.fromisoformat(iso).toordinal()
    return _R0 * (1 + .035 * (_ph(o) - _ph(_T0)))


def _s(iso, gold):
    return gold / ratio(iso)


_SERIES = {k: [(iso, round(_s(iso, g), 2)) for iso, g in v] for k, v in _B['SERIES'].items()}      # Mumbai, 999, rupees per gram
for _k in ('6M', '1Y', '3Y', '5Y'):
    if _k not in _SERIES: _SERIES[_k] = [(iso, round(_s(iso, g), 2)) for iso, g in G.SERIES[_k]]
_TEN = _SERIES['10D']                                  # oldest first, 07 to 16 Dec
_LABEL = {f'2026-12-{d[:2]}': d for d, *_ in G.TEN_DAY}

# today and yesterday in Mumbai; the 10-day moves are worked out from the series, not taken from gold
_M_T = _TEN[-1][1]; _M_Y = _TEN[-2][1]
assert abs(_M_T - G.SILVER_G) < .01, _M_T

RETURN_FROM = G.RETURN_FROM


def factor(name):
    """A place's silver rate against Mumbai's: half its gold difference."""
    a = G.ROW(name)[3]
    return 1 + .5 * (a / _B['TODAY'][24] - 1)


def purities(v999):
    return {k: round(v999 * FACTOR[k], 2) for k in KEYS}


def row(name):
    """(name, state, region, 999, 925, 800) for any place, per gram, today."""
    r = G.ROW(name); f = factor(name); b = _M_T * f
    return (name, r[1], r[2], *[round(b * FACTOR[k], 2) for k in KEYS])


def place(name):
    """Everything a page needs for one place. Priced cities, states and the India page all use this."""
    G.use(name); pl = dict(G.PLACE); G.use(G.BENCH)
    f = factor(name)
    ser = {k: [(iso, round(v * f, 2)) for iso, v in pts] for k, pts in _SERIES.items()}
    ten = []
    for i in range(len(_TEN) - 1, -1, -1):
        iso, v = ser['10D'][i]
        prev = ser['10D'][i - 1][1] if i else None
        ten.append((_LABEL[iso], purities(v), (v / prev - 1) * 100 if prev else 0.0))
    T = purities(ser['10D'][-1][1]); Y = purities(ser['10D'][-2][1])
    D1 = {k: T[k] - Y[k] for k in KEYS}; P1 = {k: D1[k] / Y[k] * 100 for k in KEYS}
    return dict(name=name, slug=pl['slug'], state=pl['state'], has_state=pl['has_state'], nearby=pl['nearby'], kind=pl['kind'], anchor=pl['anchor'], f=f,
                T=T, Y=Y, D1=D1, P1=P1, ten=ten, series=ser, gold24=G.ROW(name)[3], bench=name == G.BENCH)


def price_at(p, iso):
    """The 999 rate per gram on a date, by straight lines between the series points (the longest series that covers it)."""
    pts = None
    for k in ('5Y', '3Y', '1Y', '6M', '3M', '1M', '10D'):
        s = p['series'][k]
        if s[0][0] <= iso <= s[-1][0]: pts = s; break
    if pts is None: pts = p['series']['5Y']
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        if d0 <= iso <= d1:
            a, b = _d.date.fromisoformat(d0).toordinal(), _d.date.fromisoformat(d1).toordinal(); o = _d.date.fromisoformat(iso).toordinal()
            return v0 + (v1 - v0) * (o - a) / (b - a) if b > a else v1
    return pts[0][1] if iso < pts[0][0] else pts[-1][1]


# the cities that have a silver page of their own: the 15 priced cities
CITIES = [c for c in G.CITIES]
MAJOR = [c[0] for c in G.CITIES]
STATES = list(G.STATES)
STATE_NAME = G.STATE_NAME

# the side column's lists, as on the gold page. Returns from each scheme's NAV (AMFI data, read through api.mfapi.in on 28 Dec 2026), 1 year and 3 years annualised, to NAV_DATE;
# funds are the Direct plan, growth option. Kotak Silver ETF split its units about 1 to 10 on 27 Feb 2026, so its earlier NAVs are divided by 10.
# Scheme codes, to refresh: ETFs 149758, 149464, 150556, 150948, 149779; funds 149760, 149775, 150737, 151603, 150615, 149780
NAV_DATE = '15 Dec 2026'
ETFS = [('Nippon India Silver ETF', 'SILVERBEES'), ('ICICI Prudential Silver ETF', 'SILVERIETF'), ('HDFC Silver ETF', 'HDFCSILVER'), ('Kotak Silver ETF', 'SILVER1'),
        ('Aditya Birla SL Silver ETF', 'SILVER')]
FUNDS = ['Nippon India Silver ETF FOF', 'ICICI Prudential Silver ETF FOF', 'HDFC Silver ETF FOF', 'Kotak Silver ETF FOF', 'Axis Silver FOF', 'Aditya Birla SL Silver ETF FOF']
RETURNS = {
    'Nippon India Silver ETF': (-23.27, 24.58), 'ICICI Prudential Silver ETF': (-23.31, 24.83), 'HDFC Silver ETF': (-23.29, 24.97), 'Kotak Silver ETF': (-23.17, 24.82),
    'Aditya Birla SL Silver ETF': (-23.12, 24.92),
    'Nippon India Silver ETF FOF': (-24.56, 23.84), 'ICICI Prudential Silver ETF FOF': (-24.25, 24.04), 'HDFC Silver ETF FOF': (-24.13, 24.16), 'Kotak Silver ETF FOF': (-23.72, 24.32),
    'Axis Silver FOF': (-23.12, 24.4), 'Aditya Birla SL Silver ETF FOF': (-24.35, 23.92),
}
