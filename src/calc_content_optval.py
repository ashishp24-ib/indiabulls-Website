#!/usr/bin/env python3
"""The words of the Option Value Calculator page.

Written for this page (18 Dec 2026), in the same shape as the finished entries of calc_content.py and calc_content_trade.py. Every number in a table, a worked example or an answer
is worked out here by src/calc_engine.py (or by a formula in this file that is checked against the engine) from the same inputs the calculator uses, so a table and the
calculator cannot disagree. The spot, strikes, volatilities and rates are inputs to test, not a level or a view on any index, share or option.
The page is educational: it says what an option is worth in the Black-Scholes model and why, gives no trade ideas, and says plainly that options trading carries a risk of loss.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

PAGES = {}
OV = 'option-value-calculator'
PRICE, INTR, TV, BE, CH = 'Option price (premium)', 'Intrinsic value', 'Time value', 'Break-even at expiry', 'Model chance of finishing in the money'
S0, K0, D0, V0, R0 = 24500, 24500, 30, 15, 6.5


def R(opt='call', **o): return E.run(SPECS[OV], dict(opt=opt, **o))
def T(opt='call', **o): return dict(R(opt, **o)['tool'])
def P(opt='call', **o): return R(opt, **o)['head']
def pc(x): return E.dec(x, 2) + '%'
def f4(x): return f'{x:.4f}'
def neg(x): return inr2(x) if x >= 0 else '−' + inr2(abs(x))
def cell2(slug, o): return inr2(val(slug, **o))
def days_txt(d): return '1 day' if d == 1 else f'{d} days'
def intr_of(opt, S, K): return max(S - K, 0) if opt == 'call' else max(K - S, 0)


def parts(S, K, days, vol, rate):
    """d1, d2, the discount factor and the normal values: the working of the model. The same arithmetic as the engine's _optval."""
    t = days / 365; sg = vol / 100; r = rate / 100; rt = sg * math.sqrt(t)
    d1 = (math.log(S / K) + (r + sg * sg / 2) * t) / rt; d2 = d1 - rt
    return dict(T=t, d1=d1, d2=d2, rt=rt, disc=K * math.exp(-r * t), nd1=E._ncdf(d1), nd2=E._ncdf(d2), nm1=E._ncdf(-d1), nm2=E._ncdf(-d2))


def p_beyond(opt, level, S=S0, days=D0, vol=V0, rate=R0):
    """The model's chance that the underlying finishes above (call) or below (put) a level: N(d2) with the level in place of the strike."""
    t = days / 365; sg = vol / 100; r = rate / 100
    d2 = (math.log(S / level) + (r - sg * sg / 2) * t) / (sg * math.sqrt(t))
    return E._ncdf(d2) if opt == 'call' else E._ncdf(-d2)


def implied_vol(opt, price, **o):
    """The volatility (a percent a year) at which the model gives this price, by bisection on the engine's price. It rises with volatility."""
    lo, hi = 1.0, 200.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if P(opt, vol=mid, **o) < price: lo = mid
        else: hi = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- the two worked examples
_c, _p = R('call'), R('put')
_cp, _pp = _c['head'], _p['head']
_ct, _pt = dict(_c['tool']), dict(_p['tool'])
_bp = parts(S0, K0, D0, V0, R0)
assert abs((S0 * _bp['nd1'] - _bp['disc'] * _bp['nd2']) - _cp) < 1e-9
assert abs((_bp['disc'] * _bp['nm2'] - S0 * _bp['nm1']) - _pp) < 1e-9
assert abs(_bp['nd2'] * 100 - float(_ct[CH].rstrip('%'))) < 0.006
assert abs(_cp - _pp - (S0 - _bp['disc'])) < 1e-6                       # put-call parity
_c_be, _p_be = K0 + _cp, K0 - _pp
assert inr2(_c_be) == _ct[BE] and inr2(_p_be) == _pt[BE]
_c_move, _p_move = (_c_be - S0) / S0 * 100, (S0 - _p_be) / S0 * 100

# an in-the-money put and call, to show intrinsic value and time value
_K_itm = 25000
_itm_c = R('call', strike=24000); _itm_p = R('put', strike=_K_itm)
_itm_c_t, _itm_p_t = dict(_itm_c['tool']), dict(_itm_p['tool'])

# ---------------------------------------------------------------- tables
_KS = (23500, 24000, 24500, 25000, 25500)


def _mny(opt, k):
    if k == S0: return 'at the money'
    return ('in the money' if k < S0 else 'out of the money') if opt == 'call' else ('in the money' if k > S0 else 'out of the money')


_call_rows = [[f'{inr(k)} ({_mny("call", k)})', T('call', strike=k)[PRICE], T('call', strike=k)[INTR], T('call', strike=k)[TV]] for k in _KS]
_put_rows = [[f'{inr(k)} ({_mny("put", k)})', T('put', strike=k)[PRICE], T('put', strike=k)[INTR], T('put', strike=k)[TV]] for k in _KS]
_DAYS = (7, 15, 30, 45, 60)
_KS_M = (23500, 24000, 24500, 25000, 25500)
_call_mx = matrix(OV, [(inr(k), {'opt': 'call', 'strike': k}) for k in _KS_M], [(f'{d} days', {'days': d}) for d in _DAYS], cell2, 'Strike', 'Call option price by strike and days to expiry, at 15 percent volatility and a 6.5 percent rate')
_put_mx = matrix(OV, [(inr(k), {'opt': 'put', 'strike': k}) for k in _KS_M], [(f'{d} days', {'days': d}) for d in _DAYS], cell2, 'Strike', 'Put option price by strike and days to expiry, at 15 percent volatility and a 6.5 percent rate')

_decay_days = (60, 45, 30, 21, 14, 7, 3, 1)
_c30 = P('call', days=30)
_decay_rows = []
_prev = None
for _d in _decay_days:
    _pr = P('call', days=_d)
    _decay_rows.append([days_txt(_d), inr2(_pr), inr2(P('put', days=_d)), '' if _prev is None else inr2(_prev - _pr), pc(_pr / _c30 * 100), pc(math.sqrt(_d / 30) * 100)])
    _prev = _pr
_decay_rows[0][3] = 'Starting point'
_c7, _c1, _c14 = P('call', days=7), P('call', days=1), P('call', days=14)
_lose_30_to_14 = _c30 - _c14
_lose_14_to_0 = _c14

_VOLS = (10, 15, 20, 25, 30, 40)
_vol_rows = [[f'{v}%', inr2(P('call', vol=v)), inr2(P('put', vol=v)), T('call', vol=v)[BE], pc(P('call', vol=v) / S0 * 100)] for v in _VOLS]
_cv10, _cv30 = P('call', vol=10), P('call', vol=30)

_MOVES = (-1000, -500, 0, 500, 1000)
_spot_rows = []
for _m in _MOVES:
    _s = S0 + _m
    _spot_rows.append([inr(_s) + ('' if _m == 0 else (' (+' if _m > 0 else ' (−') + inr(abs(_m)) + ')'), inr2(P('call', spot=_s)), inr2(intr_of('call', _s, K0)), inr2(P('put', spot=_s)), inr2(intr_of('put', _s, K0))])
_cs_up, _cs_dn = P('call', spot=S0 + 500), P('call', spot=S0 - 500)
_ps_up, _ps_dn = P('put', spot=S0 + 500), P('put', spot=S0 - 500)

_RATES = (0, 4, 6.5, 8, 10)
_rate_rows = [[f'{r}%', inr2(P('call', rate=r)), inr2(P('put', rate=r)), inr2(P('call', rate=r, days=365)), inr2(P('put', rate=r, days=365))] for r in _RATES]

# break-even and the model's chances
_be_rows = {}
for _opt in ('call', 'put'):
    _be_rows[_opt] = []
    for _k in _KS:
        _t = T(_opt, strike=_k)
        _price = P(_opt, strike=_k)
        _be = _k + _price if _opt == 'call' else _k - _price
        _mv = (_be - S0) / S0 * 100 if _opt == 'call' else (S0 - _be) / S0 * 100
        _itm = float(_t[CH].rstrip('%')); _bey = p_beyond(_opt, _be) * 100
        assert abs(p_beyond(_opt, _k) * 100 - _itm) < 0.006
        _be_rows[_opt].append([f'{inr(_k)} ({_mny(_opt, _k)})', _t[BE], (E.dec(_mv, 2) + '%') if _mv > 0 else 'None: already beyond it', pc(_itm), pc(_bey)])
_neg_row_tv = T('put', strike=25500)[TV]
_vstep = P('call', vol=20) - P('call', vol=15)
_atm_itm = p_beyond('call', K0) * 100; _atm_bey = p_beyond('call', _c_be) * 100
assert _atm_bey < _atm_itm
_call_pitm, _put_pitm = _ct[CH], _pt[CH]
assert abs(float(_call_pitm.rstrip('%')) + float(_put_pitm.rstrip('%')) - 100) < 0.011

# implied volatility, read backwards from a price
_iv_prices = (300, 400, round(_cp, 2), 600, 700)
_iv_rows = []
for _pr in _iv_prices:
    _v = implied_vol('call', _pr)
    assert abs(P('call', vol=_v) - _pr) < 1e-6
    _iv_rows.append([inr2(_pr) + (' (the price above)' if _pr == round(_cp, 2) else ''), pc(_v)])
_iv_check = implied_vol('call', round(_cp, 2))
assert abs(_iv_check - V0) < 0.01

# a deep in the money put with a little time left: the model value is below its intrinsic value
_neg_k, _neg_d = 26000, 7
_neg = R('put', strike=_neg_k, days=_neg_d); _neg_t = dict(_neg['tool'])
_neg_tv = _neg['head'] - intr_of('put', S0, _neg_k)
assert _neg_tv < 0

# put-call parity for the call and put in the page
_parity_l = _cp - _pp; _parity_r = S0 - _bp['disc']

# a few answers
_far_otm = R('call', strike=27500)
_far_t = dict(_far_otm['tool'])
_p_far_itm = R('put', strike=27500); _p_far_t = dict(_p_far_itm['tool'])
_c_7_7 = P('call', days=7)
_prem_pct = _ct['Premium as a share of the spot price']

PAGES[OV] = dict(
    title='Option Value Calculator: Call and Put Price | Indiabulls',
    desc='Free option value calculator: enter spot, strike, days, volatility and rate to see a call or put price, intrinsic and time value and break-even. For learning.',
    h1='Option Value Calculator', tail='Call and Put Price, Intrinsic and Time Value',
    lead='Use this option value calculator to see what a call or a put is worth in the Black-Scholes model: its price, how much of it is intrinsic value and how much is time value, and where it breaks even at expiry.',
    family=['option-value-calculator', 'greeks-calculator', 'margin-calculator', 'brokerage-calculator', 'position-size-calculator'],
    more=['greeks-calculator', 'margin-calculator', 'brokerage-calculator', 'position-size-calculator', 'stock-average-calculator', 'mtf-calculator'],
    cta='Open a Demat account',
    note='For education only. The value is a model price from Black-Scholes for a European option on an asset with no dividends and constant volatility. It is not the market price, which depends on supply and demand, the bid-ask spread, dividends and the volatility the market uses. It leaves out brokerage, taxes and margin. Options trading carries a risk of loss. Nothing here is a recommendation to trade.',
    sections=[
        dict(id='what-is', nav='What is an option value calculator', h2='What Is an Option Value Calculator?', blocks=[
            ('p', 'An option gives its buyer the right, but not the duty, to buy (a call) or sell (a put) an underlying at a fixed strike price on or before a set expiry date. The buyer pays a price for that right, called the premium. An option value calculator works out what that premium should be in a standard model, from five inputs: the spot price of the underlying, the strike, the days left to expiry, the yearly volatility and the risk-free interest rate.'),
            ('p', 'It also answers the questions that come next. How much of the price is real value today (the intrinsic value) and how much is the price of the time still left (the time value)? Where must the underlying finish at expiry for the buyer to get back the premium (the break-even)? And what does the model say about the chance of finishing in the money?'),
            ('p', 'With a spot of ' + inr(S0) + ', a strike of ' + inr(K0) + ', ' + str(D0) + ' days to expiry, ' + E.pct(V0) + ' volatility and a ' + E.pct(R0) + ' rate, the model values a call at <b>' + inr2(_cp) + '</b> and a put at <b>' + inr2(_pp) + '</b>. Both are at the money, so all of that is time value. The call breaks even at expiry at ' + _ct[BE] + ' and the put at ' + _pt[BE] + '.'),
            ('note', 'This is an educational tool. The output is a model value, not a market price and not a forecast. Options trading carries a risk of loss, and nothing here is a recommendation to buy or sell any option.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Option Value Calculator', blocks=[
            ('steps', [('Choose call or put', 'A call gains value when the underlying rises. A put gains value when it falls.'),
                       ('Enter the spot and the strike', 'The current price of the underlying and the strike price of the option, in rupees.'),
                       ('Enter days to expiry', 'The calendar days left until the option expires. The model counts a year as 365 days.'),
                       ('Enter volatility and the rate', 'The yearly volatility in percent, and the risk-free rate in percent. If you have an option’s market price in mind, try volatilities until the model matches it.'),
                       ('Read the result', 'The price, then the intrinsic value, the time value, the break-even at expiry, the model chance of finishing in the money, the moneyness and the premium as a share of the spot.')]),
            ('p', 'All values are for one unit of the underlying. A contract covers a lot of many units, so multiply by the lot size to get the amount for one lot. Check the current lot size on the exchange, as it changes from time to time.')]),
        dict(id='result', nav='What the result means', h2='What Each Line of the Result Means', blocks=[
            ('features', [('monitoring', 'Option price (premium)', 'The model value of one option: what the right is worth today. Here, ' + _ct[PRICE] + ' for the call and ' + _pt[PRICE] + ' for the put at the money.'),
                          ('check_circle', 'Intrinsic value', 'What the option would be worth if it expired right now: the spot minus the strike for a call, the strike minus the spot for a put, and never below zero.'),
                          ('schedule', 'Time value', 'The rest of the price: what buyers pay for the chance that the underlying moves further before expiry. It shrinks to nothing at expiry.'),
                          ('show_chart', 'Break-even at expiry', 'The level where a buyer who holds to expiry gets back exactly the premium paid: the strike plus the premium for a call, the strike minus the premium for a put.'),
                          ('info', 'Model chance of finishing in the money', 'How likely the model says it is that the underlying ends beyond the strike. It is a model number, not a forecast and not the chance of making a profit.'),
                          ('tune', 'Moneyness', 'Whether the option is in the money (it has intrinsic value), at the money (the strike equals the spot) or out of the money (it has none).')])]),
        dict(id='intrinsic-time', nav='Intrinsic value and time value', h2='Intrinsic Value and Time Value: Why an Option Is Worth What It Is', blocks=[
            ('p', 'Every option price splits into two parts: <b>premium = intrinsic value + time value</b>. Intrinsic value is what you could take today. Time value is the extra people pay because the underlying can still move before expiry, and an option’s buyer gains from a favourable move while the loss is capped at the premium.'),
            ('p', 'The tables use the inputs from the first example (a spot of ' + inr(S0) + ', ' + str(D0) + ' days, ' + E.pct(V0) + ' volatility, a ' + E.pct(R0) + ' rate) and change only the strike. A call is in the money when the strike is below the spot; a put is in the money when the strike is above it.'),
            ('table', 'A call option’s price split into intrinsic value and time value, by strike', ['Strike', 'Call price', 'Intrinsic value', 'Time value'], _call_rows, False),
            ('table', 'A put option’s price split into intrinsic value and time value, by strike', ['Strike', 'Put price', 'Intrinsic value', 'Time value'], _put_rows, False),
            ('p', 'Time value is largest at the money, where the outcome is least certain, and falls away on both sides. In the put table, the last row has a small negative time value of ' + _neg_row_tv + ', which is explained below. A deep in-the-money option is worth mostly its intrinsic value; a far out-of-the-money option has no intrinsic value and costs little, because it needs a large move to be worth anything. For instance, a call struck at ₹27,500 is worth only ' + _far_t[PRICE] + ' with ' + str(D0) + ' days to go.'),
            ('h3', 'Can time value be negative?'),
            ('p', 'In this model, yes, for a European put that is deep in the money. With a spot of ' + inr(S0) + ', a strike of ' + inr(_neg_k) + ' and ' + str(_neg_d) + ' days to expiry, the put’s intrinsic value is ' + _neg_t[INTR] + ' but the model price is ' + _neg_t[PRICE] + ', so the time value is <b>' + _neg_t[TV] + '</b>. The reason is the interest rate: money received at expiry is worth less today, so an option that can be exercised only at expiry is worth a little less than its intrinsic value. Options that can be exercised early do not show this. Real option prices on the exchange also carry a bid-ask spread, so treat a figure like this as a feature of the model.')]),
        dict(id='formula', nav='Formula', h2='Black-Scholes Formula for the Value of a Call and a Put', blocks=[
            ('p', 'The model prices a European option on an asset that pays no dividends. With S the spot, K the strike, T the time to expiry in years (days ÷ 365), σ the yearly volatility, r the risk-free rate and N the standard normal distribution function:'),
            ('formula', 'd<sub>1</sub> = [ ln(S ÷ K) + (r + σ<sup>2</sup> ÷ 2) × T ] ÷ (σ × √T) &nbsp;&nbsp;&nbsp; d<sub>2</sub> = d<sub>1</sub> − σ × √T'),
            ('formula', 'Call = S × N(d<sub>1</sub>) − K × e<sup>−rT</sup> × N(d<sub>2</sub>)'),
            ('formula', 'Put = K × e<sup>−rT</sup> × N(−d<sub>2</sub>) − S × N(−d<sub>1</sub>)'),
            ('p', 'Then, for either option: <b>intrinsic value</b> = the greater of (S − K) and 0 for a call, or of (K − S) and 0 for a put; <b>time value</b> = price − intrinsic value; <b>break-even at expiry</b> = K + price for a call, K − price for a put; and the model’s <b>chance of finishing in the money</b> is N(d<sub>2</sub>) for a call and N(−d<sub>2</sub>) for a put.'),
            ('h3', 'Worked example: the at-the-money call and put'),
            ('p', 'For S = ' + inr(S0) + ', K = ' + inr(K0) + ', T = ' + str(D0) + ' ÷ 365 = ' + f'{_bp["T"]:.4f}' + ' years, σ = ' + E.pct(V0) + ' and r = ' + E.pct(R0) + ':'),
            ('ul', ['σ × √T = ' + f4(_bp['rt']) + ', so <b>d<sub>1</sub> = ' + f4(_bp['d1']) + '</b> and <b>d<sub>2</sub> = ' + f4(_bp['d2']) + '</b>.',
                    'N(d<sub>1</sub>) = ' + f4(_bp['nd1']) + ' and N(d<sub>2</sub>) = ' + f4(_bp['nd2']) + '. For the put, N(−d<sub>1</sub>) = ' + f4(_bp['nm1']) + ' and N(−d<sub>2</sub>) = ' + f4(_bp['nm2']) + '.',
                    'The strike discounted to today is ' + inr(K0) + ' × e<sup>−' + E.pct(R0).rstrip('%') + '% × ' + f'{_bp["T"]:.4f}' + '</sup> = ' + inr2(_bp['disc']) + '.',
                    '<b>Call</b> = ' + inr(S0) + ' × ' + f4(_bp['nd1']) + ' − ' + inr2(_bp['disc']) + ' × ' + f4(_bp['nd2']) + ' = <b>' + inr2(_cp) + '</b>.',
                    '<b>Put</b> = ' + inr2(_bp['disc']) + ' × ' + f4(_bp['nm2']) + ' − ' + inr(S0) + ' × ' + f4(_bp['nm1']) + ' = <b>' + inr2(_pp) + '</b>.',
                    'Both are at the money, so the intrinsic value is ₹0.00 and the whole price is time value. Break-even at expiry: ' + inr(K0) + ' + ' + inr2(_cp) + ' = <b>' + _ct[BE] + '</b> for the call, and ' + inr(K0) + ' − ' + inr2(_pp) + ' = <b>' + _pt[BE] + '</b> for the put.']),
            ('p', 'The values are rounded for display only, so a hand calculation with four decimal places can differ from the page by a few paise.'),
            ('h3', 'Worked example: an in-the-money option'),
            ('p', 'Take the call with a strike of ₹24,000 (spot ' + inr(S0) + ', the same days, volatility and rate). Its intrinsic value is ' + inr(S0) + ' − ₹24,000 = ' + _itm_c_t[INTR] + ', the model price is <b>' + _itm_c_t[PRICE] + '</b>, so the time value is ' + _itm_c_t[TV] + '. Its break-even at expiry is ₹24,000 + ' + _itm_c_t[PRICE] + ' = ' + _itm_c_t[BE] + ', which is above the spot, so the underlying must still rise ' + pc((float(_itm_c['x']['be'].replace('₹', '').replace(',', '')) - S0) / S0 * 100) + ' for a buyer who holds to expiry to break even, even though the call is in the money today.')]),
        dict(id='strike-days', nav='Price by strike and days', h2='Option Price by Strike and Days to Expiry', blocks=[
            ('p', 'The price of a call and a put at different strikes and expiries, keeping the spot at ' + inr(S0) + ', the volatility at ' + E.pct(V0) + ' and the rate at ' + E.pct(R0) + '. Read across a row to see what time does to the price; read down a column to see what the strike does.'),
            ('matrix', _call_mx),
            ('matrix', _put_mx),
            ('p', 'Read down the call table and the price falls as the strike rises, because the right to buy at a higher price is worth less. The put table is the mirror image: its price rises as the strike rises. Along each row, more days always cost more, because there is more time for the underlying to move.'),
            ('note', 'These prices are from the model. The price you see for a real option on the exchange will differ, as it is set by buyers and sellers.')]),
        dict(id='time-decay', nav='Time decay', h2='How the Price Falls as Expiry Gets Closer', blocks=[
            ('p', 'Time is the one input that only moves one way. Here is the at-the-money option (strike ' + inr(K0) + ', spot ' + inr(S0) + ') as the days to expiry fall, with everything else unchanged:'),
            ('table', 'An at-the-money call and put as the days to expiry fall, with the call as a share of its 30-day price', ['Days to expiry', 'Call price', 'Put price', 'Call price lost since the row above', 'Call as a share of its 30-day price', 'Square root of days ÷ 30'], _decay_rows, False),
            ('p', 'The call falls from ' + inr2(_c30) + ' at 30 days to ' + inr2(_c14) + ' at 14 days, a loss of ' + inr2(_lose_30_to_14) + ' over 16 days, and then from ' + inr2(_c14) + ' to nothing over the last 14 days, if the spot ends exactly at the strike. At the money, the price falls roughly with the square root of the days left, which is why the last days are the steepest per day. This wearing away of time value is what traders call time decay.'),
            ('p', 'It hurts the buyer and helps the seller, other things equal. The underlying has to move enough, and soon enough, to outrun it. The ' + lk('greeks-calculator') + ' shows the daily rate of decay (theta) for any option.')]),
        dict(id='volatility', nav='Volatility', h2='How Volatility Changes What an Option Is Worth', blocks=[
            ('p', 'Volatility is the model’s measure of how widely the underlying’s price is expected to swing over a year. A wider range of outcomes helps the buyer, whose loss is capped, so both a call and a put become worth more. Spot, strike, days and rate are from the first example; only the volatility changes:'),
            ('table', 'At-the-money call and put prices at different volatilities', ['Volatility', 'Call price', 'Put price', 'Call break-even at expiry', 'Call premium as a share of spot'], _vol_rows, False),
            ('p', 'Going from 10% to 30% moves the call from ' + inr2(_cv10) + ' to ' + inr2(_cv30) + '. For an option at the money the price climbs almost steadily: each extra 5 points of volatility adds roughly ' + inr(_vstep) + ' to the call. A higher premium is not a better deal for the buyer: it is the market saying a bigger move is already expected, so the break-even sits further away.'),
            ('h3', 'Implied volatility: reading volatility back from a price'),
            ('p', 'On the exchange the premium is set by buyers and sellers, not by a formula. If you know a market price, you can run the model backwards and ask which volatility would give exactly that price. That figure is the <b>implied volatility</b>. It tells you how much movement the market’s price is assuming. This calculator does not solve for it: you enter a volatility and it gives a price. But you can find it by trial, adjusting the volatility until the price matches. For the at-the-money call above (' + inr(K0) + ' strike, ' + str(D0) + ' days, a ' + E.pct(R0) + ' rate), the model gives these:'),
            ('table', 'The volatility that gives each call price, at the money with 30 days to expiry', ['Call price observed', 'Volatility that gives it'], _iv_rows, False),
            ('note', 'Implied volatility is not a forecast either. It is the volatility that makes the model match a price, and it differs from strike to strike, which is a known limit of the model’s single-volatility assumption.')]),
        dict(id='spot-rate', nav='Spot and interest rate', h2='How the Spot Price and the Interest Rate Move the Value', blocks=[
            ('p', 'A call gains when the underlying rises and a put when it falls. The table keeps the strike at ' + inr(K0) + ' and moves the spot; intrinsic value appears only on the side where the option is in the money. At a spot of ₹23,500 the put is worth less than its intrinsic value, the same model effect as the negative time value explained earlier.'),
            ('table', 'Call and put prices and intrinsic values as the spot moves, with a strike of 24,500 rupees', ['Spot', 'Call price', 'Call intrinsic value', 'Put price', 'Put intrinsic value'], _spot_rows, False),
            ('p', 'A rise of ₹500 lifts the call from ' + inr2(_cp) + ' to ' + inr2(_cs_up) + ' and cuts the put from ' + inr2(_pp) + ' to ' + inr2(_ps_up) + '. A fall of the same size does the opposite, but not by the same amount in each direction: here the price changes by less than the move, and by different amounts up and down, because an option’s price is not a straight line in the spot. The ' + lk('greeks-calculator') + ' measures this slope (delta) and how it changes (gamma).'),
            ('h3', 'The interest rate'),
            ('p', 'A higher rate lowers the present value of the strike you pay (call) or receive (put). That makes calls a little more valuable and puts a little less. Over 30 days the effect is small; over a year it is larger:'),
            ('table', 'At-the-money call and put prices at different risk-free rates, at 30 days and at 365 days', ['Risk-free rate', 'Call, 30 days', 'Put, 30 days', 'Call, 365 days', 'Put, 365 days'], _rate_rows, False),
            ('p', 'Which rate to use is a choice. Many users take a short-term government rate, and you can change it to see how little a small change matters for a near expiry.')]),
        dict(id='break-even', nav='Break-even and the model chance', h2='Break-Even at Expiry and the Model’s Chance of Finishing in the Money', blocks=[
            ('p', 'A buyer who holds to expiry gets back the premium only if the underlying finishes beyond the strike by at least the premium. That level is the break-even: strike + premium for a call, strike − premium for a put. For the at-the-money call it is ' + _ct[BE] + ', which is ' + pc(_c_move) + ' above the spot. For the put it is ' + _pt[BE] + ', which is ' + pc(_p_move) + ' below it.'),
            ('table', 'Call break-even at expiry for different strikes, and the model’s two chances', ['Strike', 'Break-even at expiry', 'Move from spot needed to reach it', 'Model chance of finishing in the money', 'Model chance of finishing beyond break-even'], _be_rows['call'], False),
            ('table', 'Put break-even at expiry for different strikes, and the model’s two chances', ['Strike', 'Break-even at expiry', 'Move from spot needed to reach it', 'Model chance of finishing in the money', 'Model chance of finishing beyond break-even'], _be_rows['put'], False),
            ('p', 'The “model chance of finishing in the money” is N(d<sub>2</sub>) for a call and N(−d<sub>2</sub>) for a put. For the at-the-money call it is ' + _call_pitm + ' and for the put ' + _put_pitm + '; they add up to 100%. A few things to keep in mind:'),
            ('ul', ['<b>It is a risk-neutral model number, not a forecast.</b> It is worked out as if the underlying grew at the risk-free rate, which is a pricing device. It is not a prediction of where the price will go.',
                    '<b>It is not the chance of making a profit.</b> Finishing in the money is not enough: the underlying must pass the break-even. For the at-the-money call, the model chance of finishing in the money is ' + _call_pitm + ' but of finishing beyond the break-even only ' + pc(_atm_bey) + '. The last column of each table shows this gap.',
                    '<b>It ignores what you do before expiry.</b> Many buyers sell before expiry, so they do not need the break-even at expiry. Their result depends on the price they can sell at, which also depends on the time left and the volatility then.'])]),
        dict(id='call-vs-put', nav='Calls versus puts', h2='Calls and Puts Compared', blocks=[
            ('table', 'A call option compared with a put option', ['', 'Call', 'Put'], [
                ['The buyer gets the right to', 'Buy the underlying at the strike', 'Sell the underlying at the strike'],
                ['It gains value when the underlying', 'Rises', 'Falls'],
                ['In the money when', 'Strike is below the spot', 'Strike is above the spot'],
                ['Intrinsic value', 'Spot − strike, not below 0', 'Strike − spot, not below 0'],
                ['Break-even at expiry', 'Strike + premium', 'Strike − premium'],
                ['Highest loss for the buyer', 'The premium paid', 'The premium paid'],
                ['Effect of a higher interest rate', 'Slightly higher price', 'Slightly lower price'],
                ['Effect of higher volatility', 'Higher price', 'Higher price']], True),
            ('p', 'In the model, a call and a put with the same strike and expiry are tied together: the call minus the put equals the spot minus the discounted strike. For the first example that is ' + inr2(_cp) + ' − ' + inr2(_pp) + ' = <b>' + inr2(_parity_l) + '</b>, and ' + inr(S0) + ' − ' + inr2(_bp['disc']) + ' = <b>' + inr2(_parity_r) + '</b>. This is called put-call parity, and it is how the calculator’s put and call can be checked against each other.'),
            ('note', 'The buyer’s loss is limited to the premium. A seller (writer) of an option can lose far more than the premium received. Options trading carries a risk of loss.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Mistakes to Avoid When You Use an Option Value Calculator', blocks=[
            ('features', [('info', 'Taking the model price as the market price', 'The exchange price comes from buyers and sellers and includes a bid-ask spread. The model value is a reference point, not a quote.'),
                          ('schedule', 'Ignoring time decay', 'An option can lose value even if the underlying does not move, because time value falls away every day, and faster near expiry.'),
                          ('tune', 'Entering any volatility', 'The price is very sensitive to the volatility you type. Test several values, and remember an implied volatility from the market differs by strike.'),
                          ('show_chart', 'Reading the chance as a forecast', 'The model chance of finishing in the money is a pricing number. It is not the chance of making a profit, and the market gives no such promise.'),
                          ('bar_chart', 'Forgetting the lot size', 'The calculator shows one unit of the underlying. A lot has many units, so the amount you pay or risk is the price times the lot size. Check the current lot size.'),
                          ('account_balance_wallet', 'Leaving out costs', 'Brokerage, STT, exchange charges, stamp duty and GST are not in the value, and they reduce what you keep. See the ' + lk('brokerage-calculator') + '.')])]),
        dict(id='limits', nav='Limits of the model', h2='Why the Model Value Can Differ From the Market Price', blocks=[
            ('p', 'Black-Scholes is a clean, widely used model, and its assumptions are simple. Real prices can differ for the reasons below.'),
            ('features', [('info', 'European exercise', 'Indian index options are European style, which fits the model. Single-stock options and the exact settlement rules differ, so check the contract details of the option you are looking at.'),
                          ('info', 'No dividends', 'The model assumes the underlying pays nothing before expiry. Shares pay dividends and an index carries its shares’ dividends, which lowers calls and raises puts.'),
                          ('info', 'One volatility', 'The model uses a single constant volatility. In the market, options at different strikes and expiries trade at different implied volatilities, a pattern called the volatility skew.'),
                          ('info', 'Interest-rate conventions', 'The model uses one constant rate. The rate and the day-count the exchange or a vendor uses can differ from the one you enter.'),
                          ('info', 'Smooth prices', 'The model assumes prices move continuously. A sudden gap after a result or a news event is not in it.'),
                          ('info', 'The bid-ask spread', 'You buy at the ask and sell at the bid. The model gives one price in the middle, so a trade’s cost is higher than the model value suggests.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Option Value Calculator Leaves Out', blocks=[
            ('ul', ['<b>Market prices.</b> The price shown is the model’s. The calculator does not read any live option chain.',
                    '<b>Solving for implied volatility.</b> You enter a volatility; the calculator does not work backwards from a market price.',
                    '<b>Dividends and early exercise.</b> The model has neither.',
                    '<b>Lot size.</b> All values are for one unit of the underlying, not for a lot.',
                    '<b>The Greeks.</b> Delta, gamma, theta, vega and rho are not shown here. Use the ' + lk('greeks-calculator') + '.',
                    '<b>Margin, brokerage and taxes.</b> None is included. Check the current charges and rules.',
                    '<b>Strategies.</b> The value is for a single option, not for a spread or a combination.'])]),
        dict(id='nearby', nav='Related calculators', h2='Calculators to Use Alongside the Option Value Calculator', blocks=[
            ('cards3', [('bar_chart', 'Greeks', 'See how the price moves with the underlying, with time, with volatility and with the rate, using the ' + lk('greeks-calculator') + '.'),
                        ('tune', 'Margin', 'A seller of options has to keep margin. Estimate it with the ' + lk('margin-calculator') + ' before you trade.'),
                        ('candlestick_chart', 'Trading costs', 'Add brokerage, STT, exchange charges and GST to a trade with the ' + lk('brokerage-calculator') + '.')]),
            ('p', 'To decide how much of your capital one trade should put at risk, use the ' + lk('position-size-calculator') + '. To see how the same stock position would look with borrowed money, use the ' + lk('mtf-calculator') + '.')]),
    ],
    faqs=[
        ('How do I calculate the value of an option?', 'Use the Black-Scholes formulas: work out d1 and d2 from the spot, strike, time, volatility and rate, then call = S × N(d1) − K × e^(−rT) × N(d2) and put = K × e^(−rT) × N(−d2) − S × N(−d1). For the first example the call is ' + inr2(_cp) + ' and the put is ' + inr2(_pp) + '.'),
        ('What is the intrinsic value of an option?', 'What the option would be worth if it expired now: the spot minus the strike for a call, the strike minus the spot for a put, never below zero. A call with a strike of ₹24,000 and a spot of ' + inr(S0) + ' has an intrinsic value of ' + _itm_c_t[INTR] + '; an option that is out of the money has none.'),
        ('What is the time value of an option?', 'The part of the premium above the intrinsic value. It is what buyers pay for the chance that the underlying moves further before expiry. It is largest at the money and shrinks to zero at expiry. For the at-the-money call in the example it is ' + _ct[TV] + ', all of the price.'),
        ('What is an option premium?', 'The price the buyer pays the seller for an option, quoted per unit of the underlying. To get the amount for one lot, multiply by the lot size. In the model it is the sum of the intrinsic value and the time value, and the buyer’s highest loss is the premium paid.'),
        ('How do I calculate the break-even of an option?', 'For a call, break-even at expiry is the strike plus the premium; for a put it is the strike minus the premium. The at-the-money call in the example breaks even at ' + _ct[BE] + ' and the put at ' + _pt[BE] + '. It ignores brokerage and taxes, so the true break-even is slightly further away.'),
        ('Why does an option lose value as expiry gets closer?', 'Its time value wears away, because there is less time for the underlying to move. The at-the-money call in the example is worth ' + inr2(_c30) + ' with 30 days left, ' + inr2(_c7) + ' with 7 days left and ' + inr2(_c1) + ' with one day left, if nothing else changes.'),
        ('What volatility should I enter?', 'The model needs a yearly percentage. Some users take the implied volatility shown for that option in the option chain; others use a figure worked out from past price moves. The two differ and so do the answers. Try a few values, because the price is sensitive to this input.'),
        ('What is implied volatility?', 'The volatility that, put into the model, gives exactly the option’s market price. It shows how much movement the market’s price assumes. This calculator does not solve for it, but you can find it by trying volatilities until the price matches. In the example, a call priced at ' + inr2(_cp) + ' implies ' + E.pct(round(_iv_check, 2)) + '.'),
        ('Why is the market price different from the calculator’s value?', 'The market price comes from buyers and sellers and includes a bid-ask spread. The model assumes no dividends, one constant volatility and a single rate, and the market prices each strike at its own implied volatility. Treat the calculator’s figure as a reference, not a quote.'),
        ('Can the time value of an option be negative?', 'In this model it can, for a deep in-the-money European put. With a spot of ' + inr(S0) + ', a strike of ' + inr(_neg_k) + ' and ' + str(_neg_d) + ' days left, the model price is ' + _neg_t[PRICE] + ' against an intrinsic value of ' + _neg_t[INTR] + ', a time value of ' + _neg_t[TV] + '. It comes from discounting the strike at the interest rate.'),
        ('What does the model chance of finishing in the money mean?', 'It is N(d2) for a call and N(−d2) for a put: the chance, in a risk-neutral model, that the underlying ends beyond the strike. It is a pricing number, not a forecast, and not the chance of a profit. For the at-the-money call it is ' + _call_pitm + ', against ' + pc(_atm_bey) + ' for finishing beyond the break-even.'),
        ('Does this calculator work for Nifty options and stock options?', 'It gives a model reference for both, but the model assumes a European option and no dividends. Indian index options are European style; single-stock options and the exchange’s own pricing differ in details such as dividends, rate conventions and settlement. Check the current contract specifications.'),
        ('Is the value for one lot or one share?', 'One unit of the underlying. A contract covers a lot, which is a set number of units, so multiply the price by the lot size and by the number of lots to get the amount for a position. Lot sizes are set by the exchange and change, so check the current ones.'),
        ('Does the calculator include brokerage, taxes and the bid-ask spread?', 'No. It shows the model value only. Brokerage, STT, exchange charges, stamp duty, GST and the bid-ask spread all add to the cost of a trade. Use the ' + lk('brokerage-calculator') + ' for the charges, and check the current rules.'),
    ])
