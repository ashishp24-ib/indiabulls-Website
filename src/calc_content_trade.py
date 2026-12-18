#!/usr/bin/env python3
"""The words of three trading and loan pages: the stock average calculator, the Greeks calculator and the flat vs reducing rate calculator.

Written for these pages (17 Dec 2026), in the same shape as the finished entries of calc_content.py. Every number in a table or an answer is worked out here
by src/calc_engine.py (or by a formula in this file, checked against the engine) from the same inputs the calculator uses, so a table and the calculator cannot
disagree. The prices, rates and tenures in the tables are inputs to test, not a quote from any lender and not a view on any share, index or option.
The Greeks page is an educational page: it gives no trade ideas and says plainly that options trading carries a high risk of loss.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

PAGES = {}
SA, GK, FR = 'stock-average-calculator', 'greeks-calculator', 'flat-vs-reducing-rate-calculator'


def run(slug, **o): return E.run(SPECS[slug], o)
def tl(res): return dict(res['tool'])
def sgn(x): return '₹0' if round(x) == 0 else ('+' if x > 0 else '−') + inr(abs(x))
def a2(slug, o): return inr2(val(slug, **o))
def f4(x): return f'{x:.4f}'


# ================================================================ stock average
def need_price(q1, p1, q2, t):
    """The price at which q2 more shares bring the average from p1 down (or up) to t: (t (q1 + q2) - q1 p1) / q2."""
    return (t * (q1 + q2) - q1 * p1) / q2


def need_shares(q1, p1, p2, t):
    """The shares to buy at p2 to reach the average t, from t (q1 + q2) = q1 p1 + q2 p2: q2 = q1 (p1 - t) / (t - p2). None when t is not between p2 and p1."""
    if (t - p2) * (p1 - t) <= 0: return None
    return q1 * (p1 - t) / (t - p2)


_a = run(SA)                                               # 100 shares at 500, then 50 at 400
_at = tl(_a)
_avg0 = _a['head']
assert abs(_avg0 - (100 * 500 + 50 * 400) / 150) < 1e-9
_ex_sh = math.ceil(need_shares(100, 500, 420, 470))        # 60 shares at 420 take 500 to 470
assert abs(val(SA, q1=100, p1=500, q2=_ex_sh, p2=420) - 470) < 1e-9
_ex_p = need_price(100, 500, 100, 470)                     # 100 shares at 440 take 500 to 470
assert abs(val(SA, q1=100, p1=500, q2=100, p2=_ex_p) - 470) < 1e-9
_hold = lambda price, n, avg: n * (price - avg)            # gain or loss on n shares at a price, for a given average cost
_avg200 = val(SA, q1=100, p1=500, q2=100, p2=400)
_bonus_avg = 500 / 2


def _steps(lots):
    """Chain the calculator over several purchases: the running average and share count after each one."""
    q, p, out = 0, 0.0, []
    for i, (n, pr) in enumerate(lots):
        if i == 0: q, p = n, float(pr)
        else: p = val(SA, q1=q, p1=p, q2=n, p2=pr); q += n
        out.append([f'Purchase {i + 1}', f'{n}', inr(pr), f'{q}', inr2(p)])
    return out


_lots = [(100, 500), (50, 460), (50, 420)]
_lots_total = sum(n * p for n, p in _lots) / sum(n for n, _ in _lots)

_rows_price = []
for _p in (350, 400, 450, 500, 550, 600, 650):
    _r = run(SA, q1=100, p1=500, q2=100, p2=_p); _t = tl(_r)
    _rows_price.append([inr(_p), 'Averaging down' if _p < 500 else 'Same price' if _p == 500 else 'Averaging up', _t['Cost of this purchase'], inr2(_r['head']), _t['Change in your average price']])

_need_rows = [[f'₹{t}'] + [inr(need_price(100, 500, q, t)) for q in (50, 100, 200, 400)] for t in (490, 480, 470, 460)]


def _shares_cell(p2, t):
    q = need_shares(100, 500, p2, t)
    return 'Not possible' if q is None else f'{math.ceil(q - 1e-9)}'


_shares_rows = [[f'₹{p}'] + [_shares_cell(p, t) for t in (480, 460, 440)] for p in (450, 400, 350, 300)]
_fall = (300, 350, 400, 450, 500, 550)

PAGES[SA] = dict(
    title='Stock Average Calculator: Average Buy Price | Indiabulls',
    desc='Free stock average calculator: enter your shares and a new purchase to see the new average buy price, total cost and change, plus a target-price guide.',
    h1='Stock Average Calculator', tail='Find Your Average Buy Price',
    lead='Use this stock average calculator to find your new average buy price after you buy more shares of the same stock. Enter what you hold and what you are about to buy.',
    family=['stock-average-calculator', 'greeks-calculator', 'sip-calculator', 'lumpsum-calculator'],
    more=['greeks-calculator', 'brokerage-calculator', 'margin-calculator', 'sip-calculator', 'lumpsum-calculator', 'cagr-calculator'],
    cta='Start investing',
    note='Estimates only. The average price counts the price and the number of shares you enter. Brokerage, taxes and other charges are not included. This is a calculation tool and does not suggest buying or selling any share.',
    sections=[
        dict(id='what-is', nav='What is a stock average calculator', h2='What Is a Stock Average Calculator?', blocks=[
            ('p', 'A stock average calculator works out your average buy price when you buy the same share more than once, at different prices. It weights each purchase by the number of shares, so a large buy moves the average more than a small one. Many people use it before placing an order, to see what a second purchase would do to the price they have to get back to.'),
            ('p', 'Say you hold 100 shares bought at ₹500 and you buy 50 more at ₹400. You hold ' + _at['Total shares'] + ' shares that cost ' + _at['Total invested'] + ' in all, so the new average is <b>' + inr2(_avg0) + '</b>, which is ' + inr2(500 - _avg0) + ' lower than before.'),
            ('note', 'A lower average does not make a share a better buy. It only changes the price at which you break even. The calculator does not look at the market, and nothing on this page is a suggestion to buy or sell.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Stock Average Calculator', blocks=[
            ('steps', [('Enter what you hold', 'The number of shares you own and the average price you paid. If you bought once, this is just that price.'),
                       ('Enter the new purchase', 'The number of shares you plan to buy now and the price you expect to pay for them.'),
                       ('Read the new average', 'The calculator shows the total shares, the total invested and your new average price.'),
                       ('Check the change', 'It also shows how much the average moved, in rupees and as a percentage of your old average.')]),
            ('p', 'To add a third or fourth purchase, enter the new average and the total shares as the shares you hold, then add the next buy.')]),
        dict(id='formula', nav='Formula', h2='Average Price Formula: How to Calculate Average Cost of Shares', blocks=[
            ('p', 'The new average is the total money spent divided by the total shares held:'),
            ('formula', 'New average = (q<sub>1</sub> × p<sub>1</sub> + q<sub>2</sub> × p<sub>2</sub>) ÷ (q<sub>1</sub> + q<sub>2</sub>)'),
            ('ul', ['<b>q<sub>1</sub></b> and <b>p<sub>1</sub></b> are the shares you hold and your average price.', '<b>q<sub>2</sub></b> and <b>p<sub>2</sub></b> are the shares you buy now and their price.']),
            ('p', 'Worked out: (100 × ₹500 + 50 × ₹400) ÷ (100 + 50) = ' + _at['Total invested'] + ' ÷ ' + _at['Total shares'] + ' = <b>' + inr2(_avg0) + '</b>. The calculator uses the price and share count you enter; brokerage, taxes and other charges are not included.'),
            ('h3', 'More than two purchases'),
            ('p', 'The same formula works for any number of buys: add up every purchase’s cost and divide by every share. Done one buy at a time, the running average after each purchase is:'),
            ('table', 'Running average price over three purchases', ['Purchase', 'Shares bought', 'Price', 'Total shares', 'Average after'], _steps(_lots), False),
            ('p', 'The result, ' + inr2(_lots_total) + ', is the same whether you add the buys one at a time or all at once.')]),
        dict(id='down-up', nav='Averaging down and up', h2='Averaging Down vs Averaging Up', blocks=[
            ('p', '<b>Averaging down</b> means buying more of a share after its price has fallen below your average, which pulls your average cost down. <b>Averaging up</b> means buying more at a price above your average, which pushes it up. Either way the new average always lies between your old average and the new price, and closer to the price of the larger lot.'),
            ('p', 'Here is a holding of 100 shares at ₹500 with a second buy of another 100 shares at different prices:'),
            ('table', 'New average price after buying 100 more shares at different prices, starting from 100 shares at 500 rupees', ['Price of second buy', 'What it is', 'Cost of second buy', 'New average', 'Change in average'], _rows_price, False),
            ('note', 'When the second buy is the same size as the first, the new average is exactly halfway between the two prices.')]),
        dict(id='size-price', nav='Size and price of the buy', h2='How the Average Moves With the Size and Price of Your Second Buy', blocks=[
            ('p', 'Two things move the average: how many shares you add and the price you add them at. The table starts from 100 shares at ₹500 and shows the new average for different second buys.'),
            ('matrix', matrix(SA, [(f'{q} shares', {'q1': 100, 'p1': 500, 'q2': q}) for q in (25, 50, 100, 200, 400)], [(inr(p), {'p2': p}) for p in (400, 450, 550, 600)], a2, 'Second buy', 'New average price for different sizes and prices of a second buy')),
            ('p', 'Read along a row and the average moves further as the price gets further from ₹500. Read down a column and it moves further as you buy more shares. The same ₹40,000 can buy 100 shares at ₹400 or 80 at ₹500, so the size of the buy depends on the price too.'),
            ('note', 'Averaging down has a limit. Even a very large buy can only take the average close to the new price, never below it.')]),
        dict(id='target', nav='Reach a target average', h2='What Price or How Many Shares Do You Need to Reach a Target Average?', blocks=[
            ('p', 'You can also work backwards from the average you want. Two rearrangements of the formula answer the two usual questions. To find the <b>price</b> a second buy of q<sub>2</sub> shares must be at to reach a target average T:'),
            ('formula', 'p<sub>2</sub> = [ T × (q<sub>1</sub> + q<sub>2</sub>) − q<sub>1</sub> × p<sub>1</sub> ] ÷ q<sub>2</sub>'),
            ('p', 'To find the <b>number of shares</b> to buy at a price p<sub>2</sub> to reach T:'),
            ('formula', 'q<sub>2</sub> = q<sub>1</sub> × (p<sub>1</sub> − T) ÷ (T − p<sub>2</sub>)'),
            ('p', 'Worked out: holding 100 shares at ₹500 and wanting an average of ₹470, buying 100 shares needs a price of ₹' + f'{_ex_p:,.0f}' + ' (' + inr(470 * 200) + ' total less ' + inr(50000) + ' already spent, over 100 shares). If the price is ₹420 instead, you need 100 × (500 − 470) ÷ (470 − 420) = <b>' + str(_ex_sh) + ' shares</b>. Check: ' + inr(50000) + ' + ' + str(_ex_sh) + ' × ₹420 = ' + inr(50000 + _ex_sh * 420) + ', over ' + str(100 + _ex_sh) + ' shares, is ₹470.'),
            ('table', 'Price a second buy must be at to reach a target average, starting from 100 shares at 500 rupees', ['Target average', 'Buy 50 shares at', 'Buy 100 shares at', 'Buy 200 shares at', 'Buy 400 shares at'], _need_rows, False),
            ('table', 'Shares to buy to reach a target average, starting from 100 shares at 500 rupees', ['Price you buy at', 'For an average of ₹480', 'For an average of ₹460', 'For an average of ₹440'], _shares_rows, False),
            ('note', 'A target that is not between the price you buy at and your old average cannot be reached, because the new average always lies between the two. The share counts are rounded up to a whole share.')]),
        dict(id='risk', nav='The risk of averaging down', h2='The Risk of Averaging Down: A Neutral Look', blocks=[
            ('p', 'Averaging down lowers your break-even price, so the share has to rise less for you to get your money back. It also means you hold more shares of a stock that has fallen, which raises the amount you have at stake. Both things are true at once. The table shows the gain or loss on 100 shares bought at ₹500, against the same holding after a further 100 shares at ₹400 (average ' + inr2(_avg200) + ').'),
            ('table', 'Gain or loss at different later prices, before brokerage and taxes', ['Price later', 'Keep 100 shares (average ₹500)', 'Buy 100 more at ₹400 (average ' + inr2(_avg200) + ')'],
             [[inr(p), sgn(_hold(p, 100, 500)), sgn(_hold(p, 200, _avg200))] for p in _fall], False),
            ('ul', ['<b>If the price recovers</b>, the lower average means a smaller rise gets you back to even, and the extra shares add to the gain.',
                    '<b>If the price keeps falling</b>, the loss is larger than it would have been without the second buy, because you hold twice the shares.',
                    '<b>The average says nothing about direction.</b> A stock can keep falling for a long time, and a low average cost does not change what it is worth now.']),
            ('p', 'Some investors set a limit before they begin, such as the most they are willing to put into one stock, so that a second buy is a planned decision and not a reaction. The ' + lk('margin-calculator') + ' and ' + lk('brokerage-calculator') + ' help you see the cost of a position before you take it.'),
            ('note', 'Investing in shares carries a risk of loss, and you can lose part or all of what you invest. This page explains arithmetic. It does not advise you to buy, hold or sell.')]),
        dict(id='points', nav='Practical points', h2='Practical Points When You Average a Holding', blocks=[
            ('features', [('check_circle', 'Decide the amount first', 'Work out how much you are willing to hold in one stock before the first buy. It is easier to stay within a limit you set in advance.'),
                          ('account_balance_wallet', 'Count the charges', 'Every purchase carries brokerage, taxes and other charges, so your true cost per share is a little higher than the price. The ' + lk('brokerage-calculator') + ' shows them for a trade.'),
                          ('info', 'Compare with your statement', 'Your broker’s average price can differ from this result if it includes charges or adjusts for a split or bonus. Check the statement for the figure it uses.'),
                          ('calendar_month', 'Keep your purchase dates', 'The holding period of each purchase decides how its gain is taxed. Keep a record of every buy and check the current tax rules.'),
                          ('show_chart', 'Spread over time', 'Buying a fixed amount at regular intervals, as in a ' + lk('sip-calculator') + ', is a different idea from averaging down after a fall. It is planned in advance, not decided by the price.'),
                          ('edit', 'Allow for splits and bonuses', 'A split or bonus changes your share count and your average price. A one-for-one bonus on 100 shares bought at ₹500 gives 200 shares at an average of ' + inr(_bonus_avg) + '. Enter the adjusted figures.')])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Stock Average Calculator Leaves Out', blocks=[
            ('ul', ['<b>Brokerage, taxes and charges.</b> Only the price and share count you enter are used. Brokerage, STT, stamp duty, exchange charges and GST are not included. Check the current charges.',
                    '<b>Tax on gains.</b> The calculator does not work out tax. Check the current tax rules for the holding period of each purchase.',
                    '<b>Corporate actions.</b> Splits, bonus issues, rights issues and dividends are not applied. Enter figures already adjusted for them.',
                    '<b>Other prices.</b> It does not know the market price, so it does not show a profit or a loss on the holding.',
                    '<b>Selling.</b> It works for buys of the same share. It does not work out the profit on a partial sale.'])]),
    ],
    faqs=[
        ('How do I calculate the average price of shares?', 'Add up what you paid for every purchase and divide by the total number of shares: average = (q1 × p1 + q2 × p2) ÷ (q1 + q2). For 100 shares at ₹500 and 50 at ₹400 it is ' + _at['Total invested'] + ' ÷ ' + _at['Total shares'] + ' = ' + inr2(_avg0) + '.'),
        ('What is the formula for the average buy price of a stock?', 'New average = (shares held × average price + new shares × new price) ÷ (shares held + new shares). It is a weighted average, so a larger purchase counts for more. The calculator above uses this formula and does not include brokerage or taxes.'),
        ('What is averaging down in stocks?', 'Buying more of a share after its price has fallen below your average cost, which lowers your average. It also raises the amount invested in that stock, so it increases the loss if the price keeps falling. It is not a way to guarantee a return.'),
        ('What is averaging up?', 'Buying more of a share at a price above your average cost, which raises your average. For example, adding 100 shares at ₹600 to 100 shares at ₹500 gives an average of ' + inr2(val(SA, q1=100, p1=500, q2=100, p2=600)) + '. Your break-even price is then higher than before, so the share has to rise further for you to be ahead.'),
        ('How many shares do I need to buy to bring my average down to a target?', 'Use q2 = q1 × (p1 − T) ÷ (T − p2). To go from ₹500 to ₹470 on 100 shares when buying at ₹420 you need ' + str(_ex_sh) + ' shares. The target must lie between your old average and the new price, or it cannot be reached.'),
        ('At what price should I buy to get a target average?', 'For a second buy of q2 shares, use p2 = [T × (q1 + q2) − q1 × p1] ÷ q2. To bring 100 shares at ₹500 to an average of ₹470 with another 100 shares you need a price of ₹' + f'{_ex_p:,.0f}' + '. Whether that price is available is a matter for the market.'),
        ('Does the stock average calculator include brokerage and taxes?', 'No. It uses only the prices and share counts you enter. Brokerage, STT, stamp duty, exchange charges and GST add to your cost, so your true average is slightly higher. Check the current charges, or see the ' + lk('brokerage-calculator') + '.'),
        ('Does averaging down always reduce my loss?', 'No. It lowers the price you need to get back to for break-even, but you then hold more shares, so a further fall costs more. With 200 shares at an average of ' + inr2(_avg200) + ' a fall to ₹300 costs ' + inr(abs(_hold(300, 200, _avg200))) + ', against ' + inr(abs(_hold(300, 100, 500))) + ' on the original 100 shares.'),
        ('Can I average across more than two purchases?', 'Yes. Add up the cost of all purchases and divide by all the shares, or chain the calculator: use the new average and total shares as the holding, then enter the next buy. Three buys of 100 at ₹500, 50 at ₹460 and 50 at ₹420 average ' + inr2(_lots_total) + '.'),
        ('Is the average price in my demat account the same as this result?', 'It can differ. Brokers and platforms may include charges, use a different rounding, or adjust for corporate actions. If the number on your statement is different, check how your broker calculates it.'),
        ('How do splits and bonus shares change the average price?', 'They change the number of shares and the price per share together, so the total cost stays the same. A one-for-one bonus on 100 shares at ₹500 gives 200 shares at an average of ' + inr(_bonus_avg) + '. Enter the adjusted figures in the calculator.'),
        ('Is averaging the same as rupee-cost averaging in a SIP?', 'The arithmetic is the same, but the idea is different. A SIP buys a fixed amount at set dates whatever the price, while averaging down is a choice to buy more after a fall. See the ' + lk('sip-calculator') + ' for the first.'),
        ('Is the stock average calculator free to use?', 'Yes. It is free, needs no sign-in and runs in your browser, so the numbers you enter stay on your device. You can use it as often as you like, for any share, and try different buy sizes and prices.'),
    ])

# ================================================================ Greeks


def gk(opt, **o): return run(GK, opt=opt, **o)
def gt(opt, key, **o): return tl(gk(opt, **o))[key]


DELTA, GAMMA, THETA, VEGA, RHO = 'Delta', 'Gamma', 'Theta (a day)', 'Vega (per 1% in volatility)', 'Rho (per 1% in the rate)'
S0, K0, D0, V0, R0 = 24500, 24500, 30, 15, 6.5


def bs_parts(S, K, days, vol, rate):
    """d1, d2, the discount factor and the standard normal values, to show the working. The same arithmetic as the engine's _greeks."""
    T = days / 365; sg = vol / 100; r = rate / 100; rt = sg * math.sqrt(T)
    d1 = (math.log(S / K) + (r + sg * sg / 2) * T) / rt; d2 = d1 - rt
    return dict(T=T, d1=d1, d2=d2, disc=K * math.exp(-r * T), nd1=E._ncdf(d1), nd2=E._ncdf(d2), pdf=math.exp(-d1 * d1 / 2) / math.sqrt(2 * math.pi), rt=rt)


_bp = bs_parts(S0, K0, D0, V0, R0)
_call, _put = gk('call'), gk('put')
_cp, _pp = _call['head'], _put['head']
_ct, _pt = tl(_call), tl(_put)
assert abs((S0 * _bp['nd1'] - _bp['disc'] * _bp['nd2']) - _cp) < 1e-9
_parity_l = _cp - _pp
_parity_r = S0 - _bp['disc']
assert abs(_parity_l - _parity_r) < 1e-6                       # put-call parity: C - P = S - K e^(-rT)


def _moneyness(k):
    return 'at the money' if k == S0 else 'call in the money' if k < S0 else 'call out of the money'


_strike_rows = [[f'{inr(k)} ({_moneyness(k)})', gt('call', DELTA, strike=k), gt('put', DELTA, strike=k), gt('call', THETA, strike=k), gt('put', THETA, strike=k)] for k in (23500, 24000, 24500, 25000, 25500)]
_time_rows = [[f'{d} days' if d > 1 else '1 day'] + [inr2(gk('call', days=d)['head']), gt('call', DELTA, days=d), gt('call', THETA, days=d), gt('put', THETA, days=d), gt('call', GAMMA, days=d)] for d in (60, 30, 15, 7, 3, 1)]
_vol_rows = [[f'{v}%', inr2(gk('call', vol=v)['head']), inr2(gk('put', vol=v)['head']), gt('call', VEGA, vol=v), gt('call', THETA, vol=v), gt('call', DELTA, vol=v)] for v in (10, 15, 20, 25, 30)]
_rate_rows = [[f'{r}%', inr2(gk('call', rate=r)['head']), inr2(gk('put', rate=r)['head']), gt('call', RHO, rate=r), gt('put', RHO, rate=r)] for r in (4, 5.5, 6.5, 8)]
_th30, _th1 = tl(gk('call', days=30))[THETA], tl(gk('call', days=1))[THETA]
_gm_atm, _gm_far = tl(gk('call'))[GAMMA], tl(gk('call', strike=27500))[GAMMA]
_nd1 = _bp['nd1']
_move_rows = []
for _m in (-200, -100, 100, 200):
    _new = gk('call', spot=S0 + _m)['head']; _est = _cp + _nd1 * _m
    _move_rows.append([('+' if _m > 0 else '−') + f'₹{abs(_m)}', inr2(_new), inr2(_est), inr2(_new - _est) if _new - _est >= 0 else '−' + inr2(abs(_new - _est))])
_v10, _v30 = gk('call', vol=10)['head'], gk('call', vol=30)['head']
_far = gk('call', strike=27500)['head']
_prices_ok = []
for _d, _k, _v, _r in ((30, 24500, 15, 6.5), (60, 24000, 18, 7), (7, 25000, 12, 5)):
    _c, _p = gk('call', days=_d, strike=_k, vol=_v, rate=_r)['head'], gk('put', days=_d, strike=_k, vol=_v, rate=_r)['head']
    _prices_ok.append([f'{inr(_k)}, {_d} days, {_v}% volatility, {_r}% rate', inr2(_c), inr2(_p), inr2(_c - _p), inr2(S0 - _k * math.exp(-_r / 100 * _d / 365))])
    assert abs((_c - _p) - (S0 - _k * math.exp(-_r / 100 * _d / 365))) < 1e-6

PAGES[GK] = dict(
    title='Greeks Calculator: Delta, Gamma, Theta, Vega, Rho | Indiabulls',
    desc='Free Greeks calculator: enter spot, strike, days, volatility and rate to see an option’s price, delta, gamma, theta, vega and rho. An educational tool.',
    h1='Greeks Calculator', tail='Delta, Gamma, Theta, Vega and Rho',
    lead='Use this options Greeks calculator to see an option’s price and its delta, gamma, theta, vega and rho from the Black-Scholes model. Choose call or put and enter the five inputs.',
    family=['greeks-calculator', 'stock-average-calculator', 'sip-calculator', 'lumpsum-calculator'],
    more=['stock-average-calculator', 'margin-calculator', 'brokerage-calculator', 'sip-calculator', 'lumpsum-calculator', 'cagr-calculator'],
    cta='Start investing',
    note='For education only. The values come from the Black-Scholes model for a European option on an asset with no dividends and constant volatility, and will differ from market prices. Options trading carries a high risk of loss. Nothing here is a recommendation to trade.',
    sections=[
        dict(id='what-is', nav='What are the Greeks', h2='What Is a Greeks Calculator?', blocks=[
            ('p', 'The Greeks are numbers that describe how an option’s price responds to a change in one thing at a time: the price of the underlying, the passing of time, volatility and interest rates. A Greeks calculator works them out from five inputs, the spot price, the strike price, the days to expiry, the yearly volatility and the risk-free rate, using the Black-Scholes model. It also shows the model’s price for the option.'),
            ('p', 'With a spot of ₹24,500, a strike of ₹24,500, 30 days to expiry, 15% volatility and a 6.5% rate, the model prices a call at <b>' + inr2(_cp) + '</b> and a put at <b>' + inr2(_pp) + '</b>. The call’s delta is ' + _ct[DELTA] + ' and its theta is ' + _ct[THETA] + ' a day.'),
            ('note', 'This is an educational tool. The output is the result of a model, not a market price and not a forecast. Options trading carries a high risk of loss, and nothing here is a recommendation to buy or sell any option.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Greeks Calculator', blocks=[
            ('steps', [('Choose call or put', 'A call gains value when the underlying rises, a put when it falls.'),
                       ('Enter spot and strike', 'The current price of the underlying and the strike price of the option, in rupees.'),
                       ('Enter days, volatility and rate', 'The calendar days left to expiry, the yearly volatility in percent and the risk-free rate in percent.'),
                       ('Read the result', 'The option’s model price, then delta, gamma, theta, vega and rho, with the intrinsic value and the time value.')]),
            ('p', 'The numbers are for one unit of the underlying. A contract covers a lot, which is many units, so multiply by the lot size. Check the current lot size on the exchange.')]),
        dict(id='meaning', nav='What each Greek means', h2='What Each Greek Means in Plain Words', blocks=[
            ('features', [(None, 'Delta', 'How much the option’s price changes for a ₹1 change in the underlying. A call’s delta runs from 0 to 1 and a put’s from −1 to 0. Here the call’s delta is ' + _ct[DELTA] + ', so the price moves about ' + inr2(abs(_nd1)) + ' for a ₹1 move.'),
                          (None, 'Gamma', 'How fast delta itself changes when the underlying moves ₹1. It is the same for a call and a put. It is largest when the strike is close to the spot and falls away on either side.'),
                          (None, 'Theta', 'How much value the option loses with one more day, other things equal. It is usually negative for a buyer of an option because time value wears away. Here, ' + _ct[THETA] + ' a day for the call.'),
                          (None, 'Vega', 'How much the option’s price changes when volatility moves one percentage point. It is the same for a call and a put. Here the price moves ' + _ct[VEGA] + ' for each point.'),
                          (None, 'Rho', 'How much the option’s price changes when the risk-free rate moves one percentage point. It is usually small for short expiries. Here ' + _ct[RHO] + ' for the call and ' + _pt[RHO] + ' for the put.')]),
            ('h3', 'Signs at a glance'),
            ('table', 'The usual sign of each Greek for a bought call and a bought put', ['Greek', 'Call', 'Put', 'Measured per'],
             [['Delta', 'Positive, 0 to 1', 'Negative, −1 to 0', '₹1 move in the underlying'], ['Gamma', 'Positive', 'Positive', '₹1 move in the underlying'], ['Theta', 'Usually negative', 'Usually negative', 'One calendar day'],
              ['Vega', 'Positive', 'Positive', '1 percentage point of volatility'], ['Rho', 'Positive', 'Negative', '1 percentage point of the rate']], True),
            ('p', 'The signs flip for someone who has sold (written) the option. The calculator shows the values for one option as priced, not for a position.')]),
        dict(id='formula', nav='Formula', h2='Black-Scholes Formula Behind the Greeks', blocks=[
            ('p', 'The model prices a European option on an asset that pays no dividends. With S the spot, K the strike, T the time to expiry in years (days ÷ 365), σ the yearly volatility, r the risk-free rate and N the standard normal distribution:'),
            ('formula', 'd<sub>1</sub> = [ ln(S ÷ K) + (r + σ<sup>2</sup> ÷ 2) × T ] ÷ (σ × √T) &nbsp;&nbsp;&nbsp; d<sub>2</sub> = d<sub>1</sub> − σ × √T'),
            ('formula', 'Call = S × N(d<sub>1</sub>) − K × e<sup>−rT</sup> × N(d<sub>2</sub>) &nbsp;&nbsp;&nbsp; Put = K × e<sup>−rT</sup> × N(−d<sub>2</sub>) − S × N(−d<sub>1</sub>)'),
            ('p', 'Worked out for S = ₹24,500, K = ₹24,500, T = 30 ÷ 365 = ' + f'{_bp["T"]:.4f}' + ' years, σ = 15% and r = 6.5%: d<sub>1</sub> = <b>' + f4(_bp['d1']) + '</b>, d<sub>2</sub> = <b>' + f4(_bp['d2']) + '</b>, N(d<sub>1</sub>) = ' + f4(_bp['nd1']) + ' and N(d<sub>2</sub>) = ' + f4(_bp['nd2']) + '. The discounted strike is ' + inr2(_bp['disc']) + ', so the call is ₹24,500 × ' + f4(_bp['nd1']) + ' − ' + inr2(_bp['disc']) + ' × ' + f4(_bp['nd2']) + ' = <b>' + inr2(_cp) + '</b>.'),
            ('h3', 'The Greeks'),
            ('ul', ['<b>Delta</b> of a call is N(d<sub>1</sub>); of a put it is N(d<sub>1</sub>) − 1.',
                    '<b>Gamma</b> = φ(d<sub>1</sub>) ÷ (S × σ × √T), where φ is the normal density.',
                    '<b>Vega</b> = S × φ(d<sub>1</sub>) × √T, shown here for 1 percentage point of volatility (the formula’s value ÷ 100).',
                    '<b>Theta</b> is worked out per year and divided by 365 to show a calendar day.',
                    '<b>Rho</b> is shown for 1 percentage point of the rate (the formula’s value ÷ 100).'])]),
        dict(id='strikes', nav='Delta and theta by strike', h2='Delta and Theta Across Strikes', blocks=[
            ('p', 'The same underlying at ₹24,500, 30 days to expiry, 15% volatility and a 6.5% rate, for five strikes. Delta shows how much of a ₹1 move the option follows; theta shows the daily loss of value.'),
            ('table', 'Delta and theta of a call and a put across strikes', ['Strike', 'Call delta', 'Put delta', 'Call theta a day', 'Put theta a day'], _strike_rows, False),
            ('p', 'A call that is deep in the money has a delta close to 1 and behaves almost like the underlying. A call far out of the money has a small delta, and a put mirrors it: the call delta minus the put delta is always 1. Gamma is highest near the money: ' + _gm_atm + ' at the strike of ₹24,500, against ' + _gm_far + ' at ₹27,500.'),
            ('note', 'The strike labels refer to the call. A put is out of the money where the call is in the money, and the other way round.')]),
        dict(id='time', nav='How time changes the Greeks', h2='How the Greeks Change as Expiry Gets Closer', blocks=[
            ('p', 'Time is the one input that only moves one way. For the same option at the money, here is what the model gives as the days to expiry fall:'),
            ('table', 'An at-the-money option as the days to expiry fall', ['Days to expiry', 'Call price', 'Call delta', 'Call theta a day', 'Put theta a day', 'Gamma'], _time_rows, False),
            ('p', 'The daily loss of time value does not fall evenly. At the money, the call loses ' + _th30.replace('−', '') + ' a day with 30 days left and ' + _th1.replace('−', '') + ' a day with one day left, while the gamma grows, so delta swings more for the same move. This is why the final days of an option can be very sensitive.'),
            ('note', 'Out-of-the-money and in-the-money options behave differently: their time value is smaller and their theta wears off in other patterns. Change the strike in the calculator to see it.')]),
        dict(id='volatility', nav='How volatility and rate change them', h2='How Volatility and the Interest Rate Change the Price and Greeks', blocks=[
            ('p', 'Higher volatility means a wider range of prices is possible, so both the call and the put are worth more. The table keeps the spot, strike and days from the first example and changes only the volatility:'),
            ('table', 'Price and Greeks of an at-the-money option at different volatilities', ['Volatility', 'Call price', 'Put price', 'Vega', 'Call theta a day', 'Call delta'], _vol_rows, False),
            ('p', 'Going from 10% to 30% volatility moves the call from ' + inr2(_v10) + ' to ' + inr2(_v30) + '. Vega barely changes across the table: for an option at the money, each extra point of volatility adds almost the same amount to the price.'),
            ('h3', 'The interest rate'),
            ('p', 'The rate has a much smaller effect over a month. A higher rate raises a call and lowers a put slightly, because it lowers the present value of the strike:'),
            ('table', 'Price and rho of an at-the-money option at different risk-free rates', ['Risk-free rate', 'Call price', 'Put price', 'Call rho', 'Put rho'], _rate_rows, False)]),
        dict(id='delta-approx', nav='Delta as an estimate', h2='How Good Is Delta as an Estimate of a Price Change?', blocks=[
            ('p', 'Delta tells you the price change for a very small move. For a bigger move, delta itself changes, which is what gamma measures. The table compares the model’s new call price after a move in the spot with the price estimated from delta alone (' + inr2(_cp) + ' plus delta × the move):'),
            ('table', 'Call price after a move in the spot, against the estimate from delta alone', ['Move in spot', 'Model price', 'Delta estimate', 'Difference'], _move_rows, False),
            ('p', 'The difference is small for a small move and grows with the size of the move. It is similar on both sides and always positive, because gamma is positive and the price curve bends upward. Greeks are a snapshot: they change every time the spot, the days or the volatility change.')]),
        dict(id='parity', nav='Put-call parity', h2='Put-Call Parity: A Check on the Calculator', blocks=[
            ('p', 'In the model, a call and a put with the same strike and expiry are linked. The call minus the put equals the spot minus the discounted strike:'),
            ('formula', 'C − P = S − K × e<sup>−rT</sup>'),
            ('p', 'For the first example the call is ' + inr2(_cp) + ' and the put is ' + inr2(_pp) + ', so C − P = <b>' + inr2(_parity_l) + '</b>. The right side is ₹24,500 − ' + inr2(_bp['disc']) + ' = <b>' + inr2(_parity_r) + '</b>. They match. The same holds for other inputs:'),
            ('table', 'Put-call parity for three sets of inputs, with a spot of 24,500 rupees', ['Inputs', 'Call', 'Put', 'Call minus put', 'Spot minus discounted strike'], _prices_ok, False),
            ('note', 'Parity holds in the model by construction. In a real market it holds only approximately, because of costs, dividends and the way different options are priced.')]),
        dict(id='limits', nav='Limits of Black-Scholes', h2='Limits of the Black-Scholes Model', blocks=[
            ('p', 'Black-Scholes is a clean, widely used model, and its assumptions are simple. The prices it gives can differ from the market for the reasons below.'),
            ('features', [('info', 'European exercise', 'The model assumes the option can be exercised only at expiry. Check the contract details of the option you are looking at, as not every option follows this.'),
                          ('info', 'No dividends', 'It assumes the asset pays nothing before expiry. Shares pay dividends and an index carries the dividends of its constituents, which affects the price.'),
                          ('info', 'Constant volatility', 'The model uses one volatility for the whole life of the option. In practice volatility changes, and options at different strikes trade at different implied volatilities.'),
                          ('info', 'Smooth, continuous prices', 'It assumes prices move continuously with no jumps. A gap after a result or a news event is not in the model.'),
                          ('info', 'A single risk-free rate', 'It uses one constant rate. Which rate to use is a choice, and you can enter the one you prefer.'),
                          ('info', 'No costs', 'Brokerage, taxes, margin, and the gap between the buying and selling price are not included.')])]),
        dict(id='risk', nav='Educational use and risk', h2='This Is an Educational Tool: Options Carry a High Risk of Loss', blocks=[
            ('p', 'The calculator is built to help you understand how an option’s price relates to its inputs. It does not tell you what to trade, which strike to pick or when to buy or sell, and it is not investment advice.'),
            ('ul', ['<b>Options trading carries a high risk of loss.</b> An option can lose most or all of its value, and a seller of options can lose more than the premium received.',
                    '<b>Model values are not market prices.</b> The premium on the exchange is set by supply and demand, and it may be different from this calculator’s number.',
                    '<b>Greeks change.</b> They are a snapshot for the inputs you entered and move when anything changes.',
                    '<b>Read the rules.</b> Before you trade derivatives, read the exchange and regulator’s current rules on margin, lot size and risk disclosure.']),
            ('p', 'To see the margin and the charges on a futures or options position, use the ' + lk('margin-calculator') + ' and the ' + lk('brokerage-calculator') + '.')]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Greeks Calculator Leaves Out', blocks=[
            ('ul', ['<b>Market prices.</b> The price shown is the model’s. It does not read any live option chain.',
                    '<b>Implied volatility.</b> You enter a volatility. The calculator does not work out the volatility that matches a market price.',
                    '<b>Dividends and early exercise.</b> The model has neither.',
                    '<b>Lot size.</b> All values are for one unit of the underlying, not for a lot.',
                    '<b>Brokerage, taxes and margin.</b> None is included. Check the current charges and rules.',
                    '<b>Second-order Greeks.</b> Measures such as vanna and charm are not shown.'])]),
    ],
    faqs=[
        ('What are option Greeks?', 'Greeks are measures of how an option’s price reacts to a change in the underlying price (delta and gamma), time (theta), volatility (vega) and the interest rate (rho). They are named after letters of the Greek alphabet. This calculator shows all five for a call or a put.'),
        ('What is delta in options?', 'Delta is the change in an option’s price for a ₹1 change in the underlying. A call’s delta lies between 0 and 1 and a put’s between −1 and 0. In the example above the call’s delta is ' + _ct[DELTA] + ' and the put’s is ' + _pt[DELTA] + '. It is sometimes read as a rough chance of finishing in the money, but that is a model number, not a forecast.'),
        ('What is theta in options?', 'Theta is the value an option is expected to lose in one day, other things equal. The calculator shows it per calendar day. For the call in the example it is ' + _ct[THETA] + ' with 30 days to expiry and ' + _th1 + ' with one day left.'),
        ('What is gamma in options?', 'Gamma is the change in delta for a ₹1 move in the underlying. It is the same for calls and puts and is largest near the money. For the example it is ' + _ct[GAMMA] + ', against ' + _gm_far + ' for a strike of ₹27,500.'),
        ('What is vega in options?', 'Vega is the change in an option’s price when volatility moves by one percentage point. Here it is ' + _ct[VEGA] + ', which means a rise of one point in volatility adds about that much to either the call or the put.'),
        ('What is rho in options?', 'Rho is the change in an option’s price when the risk-free rate moves by one percentage point. It is positive for a call and negative for a put, and it is small for short expiries. In the example, the call’s rho is ' + _ct[RHO] + ' and the put’s is ' + _pt[RHO] + '.'),
        ('How are the Greeks calculated?', 'From the Black-Scholes formulas. The calculator first works out d1 and d2 from the spot, strike, time, volatility and rate, then gets the price and each Greek from the standard normal distribution. The page shows the full working for one example.'),
        ('What volatility should I enter?', 'The model needs a yearly figure. Some users take the implied volatility shown for that option in the option chain, others use a historical figure from past price moves. The two differ, and so will the answers. Try a few values to see how much they matter.'),
        ('What is put-call parity?', 'A relationship between a call and a put with the same strike and expiry: call − put = spot − strike × e^(−rT). In the first example both sides equal ' + inr2(_parity_l) + '. In real markets it holds only approximately.'),
        ('Is Black-Scholes accurate for Nifty and stock options?', 'It gives a useful reference, but it assumes European exercise, no dividends, constant volatility and smooth prices, and real markets differ. Check the contract specifications of the option you are studying and treat the output as an estimate.'),
        ('Why is theta higher close to expiry?', 'For an option near the money, the remaining time value is small and must wear away over fewer days, so each day takes a bigger share. In the example the call loses ' + _th30.replace('−', '') + ' a day at 30 days and ' + _th1.replace('−', '') + ' a day at one day.'),
        ('Is the option price shown the same as the market price?', 'No. It is the price the model gives for the inputs you entered. The market price depends on supply and demand and on the volatility the market is using for that option, so it can differ.'),
        ('Are the values per lot or per share?', 'Per one unit of the underlying. To estimate a position, multiply by the number of units in the lot, which you can find in the exchange’s current contract details, and by the number of lots.'),
        ('Can I use the Greeks to decide a trade?', 'This is an educational tool and not advice. It shows how a model prices an option, not whether a trade is wise. Options trading carries a high risk of loss, so read the current risk disclosures and the exchange’s rules before you trade.'),
    ])

# ================================================================ Flat vs reducing


def fl(amt=500000, rate=8, yrs=5): return run(FR, amt=amt, rate=rate, yrs=yrs)
def red(rate, yrs): return fl(rate=rate, yrs=yrs)['head']
def flat_emi(P, f, y): return P * (1 + f / 100 * y) / (12 * y)
def pv_rate(pv, emi, n):
    """The monthly rate at which n payments of emi are worth pv today (a reducing balance): bisection on emi (1 - (1 + i)^-n) / i = pv."""
    lo, hi = 1e-9, 0.2
    for _ in range(200):
        mid = (lo + hi) / 2
        if emi * (1 - (1 + mid) ** -n) / mid > pv: lo = mid
        else: hi = mid
    return mid


def flat_equiv_of(reducing, yrs, P=500000):
    """The flat rate that gives the same EMI as a reducing balance loan at the given yearly rate."""
    n = yrs * 12; emi = E._emi_of(P, reducing / 100 / 12, n)
    return (emi * n - P) / (P * yrs) * 100


def eff_rate(P, flat, yrs, fee_pct):
    """Yearly rate (monthly rate x 12) when the lender keeps a processing fee out of the amount paid out but the EMI stays that of the full loan."""
    return pv_rate(P * (1 - fee_pct / 100), flat_emi(P, flat, yrs), yrs * 12) * 12 * 100


def balance_after(P, i, n, k):
    """Principal left after k payments of an n-payment loan at monthly rate i."""
    emi = E._emi_of(P, i, n)
    return P * (1 + i) ** k - emi * ((1 + i) ** k - 1) / i


_f = fl()                                                   # 5,00,000 at 8% flat for 5 years
_ft = tl(_f)
_red0 = _f['head']
_i0 = _red0 / 1200
_emi0 = flat_emi(500000, 8, 5)
assert abs(E._emi_of(500000, _i0, 60) - _emi0) < 1e-4       # the equivalent rate really gives the flat loan's EMI
assert abs(pv_rate(500000, _emi0, 60) * 12 * 100 - _red0) < 1e-6
_int_flat = 500000 * 0.08 * 5
_int_same = E._emi_of(500000, 0.08 / 12, 60) * 60 - 500000
_emi_same = E._emi_of(500000, 0.08 / 12, 60)
_bal36 = balance_after(500000, _i0, 60, 36)
_ear = ((1 + _i0) ** 12 - 1) * 100
_YRS = (1, 2, 3, 4, 5, 6, 7); _FLAT = (6, 7, 8, 9, 10, 11, 12)
_ratios = [red(f, y) / f for f in _FLAT for y in _YRS]
_rmin, _rmax = min(_ratios), max(_ratios)
_r_avg = sum(_ratios) / len(_ratios)
_dec2 = lambda x: E.dec(x, 2)
_short = [red(f, y) / f for f in _FLAT for y in (1, 2, 3)]
_s3min, _s3max = min(_short), max(_short)


def _rate_cell(slug, o): return _dec2(E.run(SPECS[slug], dict(amt=500000, **o))['head']) + '%'
def _emi_cell(slug, o): return tl(E.run(SPECS[slug], dict(amt=500000, **o)))['Monthly EMI']


_ten_rows = []
for _y in _YRS:
    _r = fl(rate=8, yrs=_y); _t = tl(_r); _same = E._emi_of(500000, 0.08 / 12, _y * 12) * _y * 12 - 500000
    _ten_rows.append([f'{_y} year' + ('s' if _y > 1 else ''), _t['Monthly EMI'], _t['Total interest'], inr(_same), inr(500000 * 0.08 * _y - _same)])
_ratio_rows = [[f'{y} year' + ('s' if y > 1 else ''), '8%', _dec2(red(8, y)) + '%', f'{red(8, y) / 8:.2f}'] for y in _YRS]
_fee_rows = [[f'{p}%' if p else 'None', inr(500000 * p / 100), inr(500000 * (1 - p / 100)), _dec2(eff_rate(500000, 8, 5, p)) + '%'] for p in (0, 1, 2, 3)]
_cmp_rows = [['8% flat', inr(_emi0), inr(_int_flat), inr(500000 + _int_flat)],
             ['8% on a reducing balance', inr(_emi_same), inr(_int_same), inr(500000 + _int_same)],
             [_dec2(_red0) + '% on a reducing balance (equal to 8% flat)', inr(_emi0), inr(_int_flat), inr(500000 + _int_flat)]]
_back_10 = flat_equiv_of(10, 5)
_bk = [flat_equiv_of(r, y) / r for r in (8, 10, 12, 14) for y in (1, 3, 5, 7)]
_bmin, _bmax = min(_bk) * 100, max(_bk) * 100
_back_rows = [[f'{r}%'] + [_dec2(flat_equiv_of(r, y)) + '%' for y in (1, 3, 5, 7)] for r in (8, 10, 12, 14)]
_extra_fee_2 = eff_rate(500000, 8, 5, 2) - _red0
_ratio_8_5 = _red0 / 8

PAGES[FR] = dict(
    title='Flat vs Reducing Rate Calculator: True Loan Rate | Indiabulls',
    desc='Free flat vs reducing rate calculator: turn a flat interest rate into the reducing balance rate you really pay, with the EMI, interest and extra cost.',
    h1='Flat vs Reducing Rate Calculator', tail='Convert a Flat Rate to a Reducing Rate',
    lead='Use this flat vs reducing rate calculator to see the reducing balance rate that matches a flat rate quote, along with the EMI and the extra interest the flat rate costs.',
    family=['flat-vs-reducing-rate-calculator', 'emi-calculator', 'personal-loan-emi-calculator', 'simple-interest-calculator'],
    more=['emi-calculator', 'home-loan-emi-calculator', 'car-loan-emi-calculator', 'personal-loan-emi-calculator', 'simple-interest-calculator', 'compound-interest-calculator'],
    cta='Start investing',
    note='Estimates only. The reducing rate shown is a yearly nominal rate (the monthly rate times 12) that gives the same EMI as the flat quote. Processing fees, insurance and other charges are not included. Check your lender’s loan terms.',
    sections=[
        dict(id='what-is', nav='What is flat vs reducing', h2='What Is the Difference Between a Flat Rate and a Reducing Rate?', blocks=[
            ('p', 'A <b>flat rate</b> charges interest on the full amount you borrowed for the whole term, even though you pay part of it back every month. A <b>reducing balance rate</b> charges interest only on what you still owe, so the interest falls as the loan is repaid. A flat rate and a reducing rate with the same number are therefore not the same price: the flat rate costs more.'),
            ('p', 'A flat rate of 8% on ₹5,00,000 for 5 years means ' + inr(_int_flat) + ' of interest, an EMI of <b>' + _ft['Monthly EMI'] + '</b> and a total payment of ' + _ft['Total payment'] + '. The reducing rate that gives that same EMI is <b>' + _dec2(_red0) + '%</b>, not 8%. The same 8% on a reducing balance would cost only ' + inr(_int_same) + ' in interest.'),
            ('note', 'The reducing rate shown is the rate that matches your flat quote. It is not a rate any lender has offered you.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Flat vs Reducing Rate Calculator', blocks=[
            ('steps', [('Enter the loan amount', 'The amount you would borrow.'),
                       ('Enter the flat rate', 'The yearly flat interest rate the lender has quoted.'),
                       ('Choose the tenure', 'The number of years you will take to repay it.'),
                       ('Read the result', 'The equivalent reducing rate, the monthly EMI, the interest, the total payment and the extra you pay compared with the same rate on a reducing balance.')]),
            ('p', 'To compare two offers, run each through the calculator and compare the equivalent reducing rate, the EMI and the total payment.')]),
        dict(id='formula', nav='Formula', h2='Flat Rate Formula and the Equivalent Reducing Rate', blocks=[
            ('p', 'Start with the flat loan. The interest is charged on the full principal for every year, and it is added to the loan and split evenly over the months:'),
            ('formula', 'Interest = P × flat rate × years &nbsp;&nbsp;&nbsp; EMI = (P + Interest) ÷ months'),
            ('p', 'The equivalent reducing rate is the monthly rate i that gives the same EMI on a reducing balance loan:'),
            ('formula', 'EMI = P × i × (1 + i)<sup>n</sup> ÷ [ (1 + i)<sup>n</sup> − 1 ]'),
            ('p', 'There is no neat formula that gives i from the EMI, so the calculator solves it by trial, narrowing in until the EMI matches. The result is shown as a yearly rate, the monthly rate times 12.'),
            ('p', 'Worked out for ₹5,00,000 at 8% flat for 5 years: interest = ₹5,00,000 × 0.08 × 5 = <b>' + inr(_int_flat) + '</b>, so the EMI is (₹5,00,000 + ' + inr(_int_flat) + ') ÷ 60 = <b>' + inr(_emi0) + '</b>. The monthly rate that gives this EMI is ' + f'{_i0 * 100:.4f}' + '%, and times 12 that is <b>' + _dec2(_red0) + '%</b> a year.'),
            ('table', 'The same 5 lakh rupee loan for 5 years, quoted three ways', ['Rate', 'Monthly EMI', 'Total interest', 'Total payment'], _cmp_rows, False),
            ('p', 'The first and third rows are the same loan, in two kinds of quote. The second row shows what the number 8% would cost if it were a reducing rate.')]),
        dict(id='why', nav='Why a flat rate costs more', h2='Why a Flat Rate Costs More Than the Same Reducing Rate', blocks=[
            ('p', 'On a reducing balance, each EMI repays some principal, so next month’s interest is charged on less. On a flat rate loan the interest was set at the start on the whole amount, so repaying principal does not lower it. After 36 of the 60 EMIs on the loan above, you have repaid about ' + inr(500000 - _bal36) + ' of the principal and owe about ' + inr(_bal36) + ', yet interest is still being charged as if you owed ₹5,00,000.'),
            ('p', 'That is why the equivalent reducing rate is higher than the flat rate, and the gap between the two is what you pay for the lender counting interest on money you have already returned. The longer the tenure, the more principal you have repaid while the flat interest carries on, so the extra cost in rupees rises with the tenure:'),
            ('table', 'A 5 lakh rupee loan at 8 percent flat, by tenure', ['Tenure', 'Monthly EMI', 'Flat interest', 'Interest at 8% reducing', 'Extra paid on flat'], _ten_rows, False),
            ('note', 'The "extra paid" column compares the flat quote with the same number as a reducing rate. It is the cost of the flat basis, before any fees.')]),
        dict(id='table', nav='Flat to reducing table', h2='Flat Rate to Reducing Rate: Table for 6% to 12% and 1 to 7 Years', blocks=[
            ('p', 'The reducing balance rate (yearly, monthly rate times 12) that gives the same EMI as each flat rate, for tenures of 1 to 7 years:'),
            ('matrix', matrix(FR, [(f'{f}% flat', {'rate': f}) for f in _FLAT], [(f'{y} yr', {'yrs': y}) for y in _YRS], _rate_cell, 'Flat rate', 'Equivalent reducing balance rate for each flat rate and tenure')),
            ('p', 'And the EMI each combination gives on a ₹5,00,000 loan:'),
            ('matrix', matrix(FR, [(f'{f}% flat', {'rate': f}) for f in _FLAT], [(f'{y} yr', {'yrs': y}) for y in _YRS], _emi_cell, 'Flat rate', 'Monthly EMI on a 5 lakh rupee loan at each flat rate and tenure')),
            ('note', 'The EMI depends on the amount in proportion: on ₹10,00,000 it is double, and on ₹1,00,000 it is one fifth. The equivalent reducing rate does not depend on the amount.')]),
        dict(id='rule', nav='The 1.8 times rule of thumb', h2='The Rule of Thumb: Reducing Rate Is Roughly 1.8 Times the Flat Rate', blocks=[
            ('p', 'People often say that the reducing rate is about 1.8 times the flat rate. The idea is that interest on the flat loan is charged on the full amount although, on average, only about half of it is outstanding, and a little extra comes from the monthly compounding. Treat it as a rough guide only. Checking it against the table above, the ratio runs from <b>' + f'{_rmin:.2f}' + '</b> to <b>' + f'{_rmax:.2f}' + '</b> across the 49 combinations, and averages ' + f'{_r_avg:.2f}' + '. At 8% flat it moves with the tenure:'),
            ('table', 'The reducing rate as a multiple of the flat rate, at 8 percent flat', ['Tenure', 'Flat rate', 'Equivalent reducing rate', 'Times the flat rate'], _ratio_rows, False),
            ('p', 'So 1.8 is close for tenures of 1 to 3 years, where the ratio runs from ' + f'{_s3min:.2f}' + ' to ' + f'{_s3max:.2f}' + ', and it overstates the reducing rate for longer tenures and higher flat rates: at 12% flat over 7 years the ratio is ' + f'{red(12, 7) / 12:.2f}' + '. For a decision, use the calculator, not the multiple.')]),
        dict(id='back', nav='From reducing to flat', h2='Going the Other Way: The Flat Rate That Matches a Reducing Rate', blocks=[
            ('p', 'If a lender quotes a reducing rate and another quotes a flat rate, you can also convert the reducing rate to a flat one. The flat rate that gives the same EMI as a reducing loan at 10% for 5 years is about <b>' + _dec2(_back_10) + '%</b>. The table gives the flat rate that matches some common reducing rates:'),
            ('table', 'The flat rate that gives the same EMI as a reducing balance rate', ['Reducing rate', '1 year', '3 years', '5 years', '7 years'], _back_rows, False),
            ('p', 'The matching flat rate is a little over half of the reducing rate: between ' + f'{_bmin:.0f}' + '% and ' + f'{_bmax:.0f}' + '% of it in this table.')]),
        dict(id='compare', nav='How to compare offers', h2='How to Compare Loan Offers on the Same Footing', blocks=[
            ('steps', [('Ask what the rate is', 'Is the quoted rate flat or on a reducing balance? A number alone does not say.'),
                       ('Convert to one basis', 'Turn any flat rate into its reducing equivalent here, so every offer is on the reducing basis.'),
                       ('Compare the total payment', 'Multiply the EMI by the months and add any fee. The lowest total over the same tenure is the cheapest loan.'),
                       ('Add the fees', 'A processing fee that is paid out of the loan lowers what you receive but not your EMI, which raises your true rate.'),
                       ('Check the exit terms', 'Ask how a part payment or early closure is treated, since the saving on a flat rate loan can be different from that on a reducing loan.')])]),
        dict(id='effective', nav='Effective rate and fees', h2='Effective Rate and Processing Fees', blocks=[
            ('p', 'The <b>effective rate</b> is the true yearly cost of the loan once everything is counted. The calculator’s reducing rate is a nominal rate: the monthly rate times 12. Counted with monthly compounding, the same ' + _dec2(_red0) + '% nominal is a yearly rate of <b>' + _dec2(_ear) + '%</b>. Fees push it higher still.'),
            ('p', 'A processing fee is usually deducted from the amount paid out, so you receive less than you borrowed but still repay the full loan. The table takes the 8% flat, 5-year loan above and shows the rate when different fees are deducted. The fee percentages are inputs to test, not any lender’s charge:'),
            ('table', 'Effect of a processing fee on the rate of an 8 percent flat, 5 year loan of 5 lakh rupees', ['Processing fee', 'Fee in rupees', 'Amount you receive', 'Reducing rate including the fee'], _fee_rows, False),
            ('p', 'A 2% fee adds about ' + _dec2(_extra_fee_2) + ' percentage points to the rate on this loan. Ask the lender for the annualised cost of the loan including all fees, and check the current rules on what lenders must disclose.')]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Flat vs Reducing Rate Calculator Leaves Out', blocks=[
            ('ul', ['<b>Fees.</b> Processing fees, documentation charges, insurance and other charges are not included, except in the table above that adds a fee to show its effect.',
                    '<b>Prepayment and closure.</b> Charges and rebates for early repayment depend on the lender and the product.',
                    '<b>Part years and the first month.</b> The calculator assumes equal EMIs from the first month and whole years of tenure, from 1 to 10 years.',
                    '<b>Rounding by the lender.</b> The EMI on your loan document can differ by a few rupees.',
                    '<b>Tax.</b> Whether any interest qualifies for a deduction depends on the loan. Check the current rules.'])]),
    ],
    faqs=[
        ('What is the difference between a flat rate and a reducing balance rate?', 'A flat rate charges interest on the original loan for the whole term. A reducing balance rate charges interest only on the amount still owed, which falls with each EMI. At the same number, the flat rate costs more: 8% flat on ₹5 lakh for 5 years costs ' + inr(_int_flat) + ' against ' + inr(_int_same) + ' at 8% reducing.'),
        ('How do I convert a flat rate to a reducing rate?', 'Work out the EMI as (P + P × flat rate × years) ÷ months, then find the monthly rate at which a reducing loan has that EMI. The calculator does this by trial. ₹5 lakh at 8% flat for 5 years gives ' + _dec2(_red0) + '%.'),
        ('Is 8% flat the same as 8% reducing?', 'No. For a 5-year loan, 8% flat is the same as about ' + _dec2(_red0) + '% reducing. The EMI of ' + inr(_emi0) + ' is the same as a reducing loan at that rate, which is about ' + f'{_ratio_8_5:.2f}' + ' times the flat figure.'),
        ('Is the reducing rate roughly 1.8 times the flat rate?', 'As a rough guide, yes, but it is not exact. Across flat rates of 6% to 12% and tenures of 1 to 7 years, the ratio ranges from ' + f'{_rmin:.2f}' + ' to ' + f'{_rmax:.2f}' + '. It is closer to 1.8 for short loans and lower for long ones. Use the calculator for the exact figure.'),
        ('How is the EMI calculated on a flat rate loan?', 'Interest is P × flat rate × years, added to the principal, and the total is split into equal monthly instalments: EMI = (P + interest) ÷ months. For ₹5,00,000 at 8% flat for 5 years that is ' + inr(500000 + _int_flat) + ' ÷ 60 = ' + inr(_emi0) + '.'),
        ('Which is better, a flat rate or a reducing rate?', 'At the same quoted number a reducing rate costs less, because interest is charged on a falling balance. So compare loans after converting every offer to one basis. A flat rate can still be the cheaper loan if it is much lower than the other offer’s reducing rate.'),
        ('What is the flat rate equal to a 10% reducing rate?', 'It depends on the tenure. For a 5-year loan, a reducing rate of 10% has the same EMI as a flat rate of about ' + _dec2(_back_10) + '%. The table on this page gives the flat rates for some reducing rates and tenures.'),
        ('What is the effective interest rate on a loan?', 'The effective rate is the true yearly cost of a loan after counting compounding and fees. The calculator shows a nominal rate (monthly rate × 12). For the default loan, ' + _dec2(_red0) + '% nominal is ' + _dec2(_ear) + '% with monthly compounding, and fees push it up further.'),
        ('Do processing fees change the true interest rate?', 'Yes. A fee deducted from the amount paid out leaves you with less money but the same EMI, so the rate rises. On the default loan a 2% fee raises the reducing rate from ' + _dec2(_red0) + '% to ' + _dec2(eff_rate(500000, 8, 5, 2)) + '%.'),
        ('Are home loans on a flat or a reducing rate?', 'Home loans are generally priced on a reducing balance. A flat rate is more often quoted for some vehicle and consumer loans. Ask the lender which kind the quoted rate is, and check the loan terms for the exact method.'),
        ('Why does the calculator show a nominal rate?', 'Loan rates in India are usually quoted as a yearly rate that is the monthly rate times 12, which is what the calculator shows. Because the interest is applied every month, the effective yearly rate is slightly higher.'),
        ('Does a part payment save as much interest on a flat rate loan?', 'It can be different. On a reducing balance loan, a part payment lowers the balance and so all later interest. On a flat rate loan the saving depends on how the lender treats early payment, so read the foreclosure and part-payment terms before you sign.'),
        ('Is the flat vs reducing rate calculator free to use?', 'Yes. It is free, needs no sign-in and runs in your browser, so the numbers you enter stay on your device. You can compare as many quotes as you like by changing the amount, the flat rate and the tenure.'),
    ])
