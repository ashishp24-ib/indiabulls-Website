#!/usr/bin/env python3
"""The words of the position size calculator page.

Written for this page (18 Dec 2026), in the same shape as the finished entries of calc_content.py, calc_content_trade.py and calc_content_trading.py.
Every number in a table or an answer is worked out here by src/calc_engine.py (or by a formula in this file, checked against the engine) from the same inputs
the calculator uses, so a table and the calculator cannot disagree. The prices, capital, lot sizes and win rates in the tables are inputs to try, not a quote,
not a view on any share, index or contract, and not a rule for how much anyone should risk. The page is arithmetic on assumed numbers; it gives no trade ideas.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

PAGES = {}
PS = 'position-size-calculator'


def run(**o): return E.run(SPECS[PS], o)
def tl(res): return dict(res['tool'])
def units(**o): return val(PS, **o)


# ================================================================ the page's own example: 5 lakh of capital, 1% at risk, buy at 500 with a stop-loss at 480, target at 2 times the risk
CAP, RISK, ENTRY, STOP, RR = 500000, 1, 500, 480, 2
_r = run()
_t = tl(_r)
RM = CAP * RISK / 100
DIST = ENTRY - STOP
Q = _r['head']
assert Q == math.floor(RM / DIST) and _r['v']['cap'] == CAP and _r['v']['entry'] == ENTRY and _r['v']['stop'] == STOP and _r['v']['rr'] == RR
POS = Q * ENTRY
LOSS = Q * DIST
TGT = ENTRY + RR * DIST
REW = Q * RR * DIST
assert _t['Position value'] == inr2(POS) and _t['Loss if the stop is hit'] == inr2(LOSS) and _t['Profit at the target'] == inr2(REW) and _t['Target price'] == inr2(TGT)
assert _t['Money at risk'] == inr2(RM) and _t['Risk per unit (entry to stop)'] == inr2(DIST)
POSPCT = POS / CAP * 100


# ---------------------------------------------------------------- risk percent and money at risk
def at_risk(r): return CAP * r / 100


_risk_rows = []
for _p in (0.5, 1, 2, 3, 5):
    _x = run(risk=_p); _xt = tl(_x)
    _risk_rows.append([E.pct(_p), _xt['Money at risk'], E.num(_x['head']), _xt['Position value'], _xt['Position as a share of your capital'], _xt['Profit at the target']])

# ---------------------------------------------------------------- units by risk percent and stop distance (long at 500)
_risk_r = [(E.pct(p) + ' of capital', dict(risk=p)) for p in (0.5, 1, 2, 3)]
_dist_c = [(inr(d) + ' away', dict(stop=ENTRY - d)) for d in (5, 10, 20, 40, 50)]
def fn_units(slug, o): return E.num(val(slug, **o))

# ---------------------------------------------------------------- units by capital and risk
_cap_r = [(inr(c), dict(cap=c)) for c in (100000, 250000, 500000, 1000000, 2500000)]
_risk_c = [(E.pct(p) + ' at risk', dict(risk=p)) for p in (0.5, 1, 2)]

# ---------------------------------------------------------------- the stop-loss distance at a fixed 1% risk
_stop_rows = []
for _s in (498, 495, 490, 480, 460, 400):
    _x = run(stop=_s); _xt = tl(_x)
    _stop_rows.append([inr(_s), inr2(ENTRY - _s), E.num(_x['head']), _xt['Position value'], _xt['Position as a share of your capital'],
                       'Yes' if _x['head'] * ENTRY <= CAP else 'Needs margin or a smaller risk', _xt['Profit at the target']])
_tight = run(stop=498); _tight_t = tl(_tight)
assert _tight['head'] * ENTRY > CAP
_wide = run(stop=400); _wide_t = tl(_wide)

# ---------------------------------------------------------------- lot sizes: round the units down to whole lots
_lot_rows = []
for _lot in (25, 50, 75, 100, 200, 400):
    _n = Q // _lot; _used = _n * _lot
    _one = _lot * DIST
    if _n == 0:
        _lot_rows.append([E.num(_lot), '0', '0', '₹0', '0%', 'One lot loses ' + inr(_one) + ' at the stop, more than the ' + inr(RM) + ' at risk'])
    else:
        _lot_rows.append([E.num(_lot), E.num(_n), E.num(_used), inr(_used * DIST), E.pct(_used * DIST / RM * 100), inr(_used * ENTRY) + ' position'])
_LOT = 75
_lots = Q // _LOT
_lots_u = _lots * _LOT
_lot_big = 400
_stop_max_big = RM / _lot_big
_stop_max_75 = RM / _LOT

# ---------------------------------------------------------------- reward to risk
_rr_rows = []
for _k in (1, 1.5, 2, 3, 4):
    _x = run(rr=_k); _xt = tl(_x)
    _rr_rows.append([str(_k).rstrip('0').rstrip('.') + ' to 1', _xt['Target price'], _xt['Loss if the stop is hit'], _xt['Profit at the target']])


def be_win(rr): return 100 / (1 + rr)
_be_rows = []
for _k in (0.5, 1, 1.5, 2, 3, 4):
    _be_rows.append([str(_k).rstrip('0').rstrip('.') + ' to 1', E.pct(be_win(_k)), E.pct(100 - be_win(_k))])
assert abs(be_win(2) - 100 / 3) < 1e-9 and abs(be_win(1) - 50) < 1e-9


def exp_money(w, rr):
    """The average result of one trade, in rupees, for a win rate w (a fraction) and a reward to risk ratio rr, using the calculator's loss at the stop and profit at the target."""
    x = run(rr=rr); loss, prof = x['split'][0][2], x['split'][1][2]
    return w * prof - (1 - w) * loss


_exp_cols = (1, 1.5, 2, 3)
_exp_rows = [[E.pct(w * 100)] + [E.sinr(exp_money(w, k)) for k in _exp_cols] for w in (0.3, 0.4, 0.5, 0.6)]
_exp_40_2 = exp_money(0.4, 2)
assert abs(_exp_40_2 - (4 * REW - 6 * LOSS) / 10) < 1e-6
_ten = 4 * REW - 6 * LOSS
_exp_R = lambda w, k: w * k - (1 - w)
assert abs(_exp_40_2 - _exp_R(0.4, 2) * LOSS) < 1e-6

# ---------------------------------------------------------------- a string of losses, and the gain needed to recover
def left(r, n): return CAP * (1 - r / 100) ** n
_streak_rows = [[E.pct(p) + ' of capital'] + [inr(left(p, n)) for n in (5, 10, 20)] for p in (0.5, 1, 2, 5)]
def recover(d): return d / (100 - d) * 100
_rec_rows = [[E.pct(d), E.pct(recover(d))] for d in (5, 10, 20, 30, 50)]

# ---------------------------------------------------------------- charges and slippage
def eff_rr(rr, d, c): return (rr * d - c) / (d + c)
_cost_r = [(inr(d) + ' stop distance', dict(d=d)) for d in (5, 10, 20, 40)]
_cost_c = [('No cost', dict(c=0)), (inr2(0.5) + ' a unit', dict(c=0.5)), (inr2(1) + ' a unit', dict(c=1)), (inr2(2) + ' a unit', dict(c=2))]
def fn_eff(slug, o): return E.dec(eff_rr(RR, o['d'], o['c']), 2) + ' to 1'
assert eff_rr(RR, 20, 0) == RR
_eff20_1 = eff_rr(RR, 20, 1)
_eff5_1 = eff_rr(RR, 5, 1)

# ---------------------------------------------------------------- a stop that fills at a worse price
_slip_rows = []
for _f in (480, 478, 475, 470, 460):
    _l = Q * (ENTRY - _f)
    _slip_rows.append([inr(_f), inr(ENTRY - _f) + ' a unit', inr(_l), E.dec(_l / LOSS, 2) + ' times', E.pct(_l / CAP * 100)])
_gap_470 = Q * (ENTRY - 470)

# ---------------------------------------------------------------- long and short
_sh = run(dir='short', stop=520); _sht = tl(_sh)
assert _sh['head'] == Q
_wrong = run(stop=520)
assert _wrong['x']['out'] and _wrong['head'] == Q
_both_rows = [[a, b, dict(_sh['tool'])[a]] for a, b in _r['tool']]

# ---------------------------------------------------------------- averaging down: a second purchase without a new stop
_add_q, _add_p = Q, 490
_avg_risk = Q * (ENTRY - STOP) + _add_q * (_add_p - STOP)
_avg_px = (Q * ENTRY + _add_q * _add_p) / (Q + _add_q)

PAGES[PS] = dict(
    title='Position Size Calculator: Units for Your Risk | Indiabulls',
    desc='Free position size calculator: enter capital, risk percent, entry and stop-loss to see the units to buy or sell, the loss at the stop and profit at target.',
    h1='Position Size Calculator', tail='Units for the Risk You Choose',
    lead='Use this position size calculator to turn the loss you are willing to take on a trade into a number of units: enter your capital, the percent you risk, the entry price and the stop-loss, and read the position size, the loss at the stop and the profit at your target.',
    family=['position-size-calculator', 'brokerage-calculator', 'margin-calculator', 'stock-average-calculator', 'option-value-calculator'],
    more=['brokerage-calculator', 'margin-calculator', 'stock-average-calculator', 'option-value-calculator', 'mtf-calculator', 'greeks-calculator'],
    cta='Open a Demat account',
    note='Estimates only. The result works on the prices you enter and leaves out brokerage and other charges, slippage, lot sizes, margin rules and tax. It does not choose your stop-loss or say whether to take a trade. Risking a fixed percent is a risk-management idea, not a guarantee against loss. Trading carries a risk of loss.',
    sections=[
        dict(id='what-is', nav='What is a position size calculator', h2='What Is a Position Size Calculator?', blocks=[
            ('p', 'A position size calculator answers one question before you place a trade: how many units can I buy or sell if I lose no more than a set amount when my stop-loss is hit? It starts from the loss, not from the price. You decide the part of your capital you are prepared to lose on the trade, the calculator measures the gap between your entry and your stop-loss, and the number of units follows.'),
            ('p', 'For example, with ' + inr(CAP) + ' of trading capital and ' + E.pct(RISK) + ' at risk, the money at risk is <b>' + inr(RM) + '</b>. A buy at ' + inr(ENTRY) + ' with a stop-loss at ' + inr(STOP) + ' risks ' + inr(DIST) + ' on each unit, so the position is <b>' + E.num(Q) + ' units</b> (' + inr(RM) + ' ÷ ' + inr(DIST) + '), a value of ' + inr(POS) + '. If the stop-loss is hit you lose about ' + inr(LOSS) + '. If the price reaches a target at ' + str(RR) + ' times the risk, ' + inr(TGT) + ', you make about ' + inr(REW) + '.'),
            ('p', 'The same ' + E.num(Q) + ' units would be a very different risk with a stop-loss ' + inr(DIST * 4) + ' away: the loss would be ' + inr(Q * DIST * 4) + '. The stop-loss distance is what ties the number of units to the loss, which is why the calculator asks for it.'),
            ('note', 'The ' + inr(CAP) + ', the ' + E.pct(RISK) + ', the ' + inr(ENTRY) + ' and the ' + inr(STOP) + ' are inputs to show the arithmetic. They are not a recommendation, not the price of any share and not a rule for how much to risk. Enter your own numbers.')]),
        dict(id='risk-first', nav='Risk first', h2='Start From the Loss You Can Afford', blocks=[
            ('p', 'Most beginners start from the other end: they pick a share, pick a quantity and only then ask what a fall would cost. Position sizing reverses the order. The calculator works in four steps, and the loss is fixed in the first:'),
            ('features', [('shield', 'Money at risk', 'Your capital × the percent you choose. This is the most the trade should cost you if the stop-loss works as planned. With ' + inr(CAP) + ' and ' + E.pct(RISK) + ' it is ' + inr(RM) + '.'),
                          ('tune', 'Risk per unit', 'The gap between your entry price and your stop-loss price. A buy at ' + inr(ENTRY) + ' with a stop-loss at ' + inr(STOP) + ' risks ' + inr(DIST) + ' on every unit.'),
                          ('candlestick_chart', 'Units', 'Money at risk ÷ risk per unit, rounded down to a whole unit. Here ' + E.num(Q) + ' units. A wider stop-loss gives fewer units, a tighter one gives more.'),
                          ('show_chart', 'Target and reward', 'Entry plus the reward to risk ratio × the risk per unit gives the target. At ' + str(RR) + ' to 1 the target is ' + inr(TGT) + ' and the profit there is ' + inr(REW) + '.')]),
            ('p', 'Notice what the calculator does not ask: whether the trade is a good one. The entry, the stop-loss and the target come from your own analysis. The calculator only keeps the size of the loss in line with the figure you chose.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Position Size Calculator', blocks=[
            ('steps', [('Choose buy or sell', 'Buy (long) if you gain when the price rises, sell (short) if you gain when it falls. This decides on which side of the entry the stop-loss and the target sit.'),
                       ('Enter your trading capital', 'The money you treat as the base for risk. It can be the funds in your trading account or a part of them. The percent below is worked out on this number.'),
                       ('Enter the percent you risk on this trade', 'The part of that capital you accept losing if the stop-loss is hit. The calculator does not suggest a figure; the table below shows how the units change with it.'),
                       ('Enter the entry price and the stop-loss price', 'For a buy, the stop-loss sits below the entry; for a sell, above it. The calculator uses the distance between the two prices.'),
                       ('Enter the reward to risk ratio', 'How far the target is from the entry, in multiples of the risk per unit. At 2, the target is twice as far as the stop-loss.'),
                       ('Read the result', 'Units, position value, the position as a share of your capital, the target price, the loss at the stop-loss and the profit at the target. If the position value is above your capital, the calculator says it needs margin or a smaller risk.')]),
            ('p', 'If you place the stop-loss on the wrong side of the entry (above it for a buy, below it for a sell), the calculator still works on the distance between the two prices and tells you where the stop-loss should sit. That is a prompt to check your inputs, not a sign that the trade works.')]),
        dict(id='formula', nav='Formula and worked example', h2='Position Size Formula and a Worked Example', blocks=[
            ('p', 'Everything comes from the money at risk and the distance to the stop-loss. The result is rounded down, so the loss at the stop-loss never goes above the money at risk:'),
            ('formula', 'Money at risk = capital × risk percent ÷ 100 &nbsp;&nbsp;&nbsp; Risk per unit = | entry − stop-loss |'),
            ('formula', 'Units = money at risk ÷ risk per unit, rounded down &nbsp;&nbsp;&nbsp; Position value = units × entry'),
            ('formula', 'Target = entry ± reward to risk × risk per unit &nbsp;&nbsp;&nbsp; Loss at the stop = units × risk per unit'),
            ('p', 'Worked out for ' + inr(CAP) + ' of capital, ' + E.pct(RISK) + ' at risk, a buy at ' + inr(ENTRY) + ', a stop-loss at ' + inr(STOP) + ' and a reward to risk ratio of ' + str(RR) + ':'),
            ('table', 'The position size example, line by line', ['Line', 'Value'], [[a, b] for a, b in _r['tool']], False),
            ('p', 'The money at risk is ' + inr(CAP) + ' × ' + E.pct(RISK) + ' = ' + inr(RM) + '. Dividing by ' + inr(DIST) + ' gives exactly ' + E.num(Q) + ' units here. When the division does not come out even, the calculator rounds down, so you are never asked to risk more than you chose. The target is ' + inr(ENTRY) + ' + ' + str(RR) + ' × ' + inr(DIST) + ' = ' + inr(TGT) + ', and the profit there is ' + E.num(Q) + ' × ' + inr(RR * DIST) + ' = ' + inr(REW) + '.'),
            ('p', 'The position is ' + E.pct(POSPCT) + ' of the capital, though only ' + E.pct(RISK) + ' of it is at risk. The two are different things: the position value is what you buy, the money at risk is what you lose if the stop-loss works.'),
            ('note', 'For a sell, the stop-loss sits above the entry and the target below it. The target is never shown below zero.')]),
        dict(id='risk-percent', nav='Units by risk percent', h2='How the Units Change With the Percent You Risk', blocks=[
            ('p', 'The table shows what different percents at risk do to the same trade: a buy at ' + inr(ENTRY) + ' with a stop-loss at ' + inr(STOP) + ' and a ' + str(RR) + ' to 1 target, on ' + inr(CAP) + ' of capital. Double the percent and the units double with it. Some traders choose a small fraction of their capital for each trade, so that one loss is a small dent; the table only shows the arithmetic and does not say what any trader should choose.'),
            ('table', 'Money at risk, units, position and profit at the target, by percent of capital at risk', ['Risk on the trade', 'Money at risk', 'Units', 'Position value', 'Position as a share of capital', 'Profit at the target'], _risk_rows, False),
            ('p', 'At ' + E.pct(5) + ' the position is ' + E.pct(units(risk=5) * ENTRY / CAP * 100) + ' of the capital: more than the capital itself, so it would need margin. The calculator says so in its sentence when that happens.'),
            ('h3', 'Units by risk percent and stop-loss distance'),
            ('p', 'A tighter stop-loss gives more units for the same risk, a wider one gives fewer. The table keeps the entry at ' + inr(ENTRY) + ' for a buy and moves the stop-loss below it.'),
            ('matrix', matrix(PS, _risk_r, _dist_c, fn_units, 'Risk on the trade', 'Units by percent of capital at risk and stop-loss distance, for ' + inr(CAP) + ' of capital and an entry of ' + inr(ENTRY))),
            ('note', 'Risking a fixed percent of capital is a common risk-management idea. It limits the loss on one trade if the stop-loss works. It does not stop losses, and it does not make a losing approach profitable.')]),
        dict(id='capital', nav='Units by capital', h2='How the Units Change With Your Capital', blocks=[
            ('p', 'Capital sets the money at risk, so a larger account allows more units for the same percent and the same stop-loss. The table keeps the trade the same (a buy at ' + inr(ENTRY) + ', stop-loss ' + inr(STOP) + ') and changes only the capital and the percent at risk.'),
            ('matrix', matrix(PS, _cap_r, _risk_c, fn_units, 'Trading capital', 'Units by trading capital and percent at risk, for an entry of ' + inr(ENTRY) + ' and a stop-loss of ' + inr(STOP))),
            ('p', 'On ' + inr(100000) + ' at ' + E.pct(0.5) + ' the money at risk is ' + inr(100000 * 0.5 / 100) + ', which at ' + inr(DIST) + ' a unit allows only ' + E.num(units(cap=100000, risk=0.5)) + ' units. A small account has little room for a wide stop-loss, and the rounding down matters more.')]),
        dict(id='stop-distance', nav='Effect of the stop-loss distance', h2='The Stop-Loss Distance Sets the Position', blocks=[
            ('p', 'With the money at risk fixed at ' + inr(RM) + ', moving the stop-loss changes the number of units, the position value and the profit at the target. The table keeps the entry at ' + inr(ENTRY) + ', the risk at ' + E.pct(RISK) + ' and the target at ' + str(RR) + ' to 1.'),
            ('table', 'Units, position and profit at the target for different stop-loss prices (a buy at ' + inr(ENTRY) + ')', ['Stop-loss price', 'Risk per unit', 'Units', 'Position value', 'Position as a share of capital', 'Fits in your capital?', 'Profit at the target'], _stop_rows, False),
            ('ul', ['<b>A tight stop-loss gives a large position.</b> At ' + inr(498) + ' the risk is ' + inr(ENTRY - 498) + ' a unit, so ' + E.num(_tight['head']) + ' units are allowed, a position of ' + inr(_tight['head'] * ENTRY) + ' which is ' + E.pct(_tight['head'] * ENTRY / CAP * 100) + ' of the capital. That needs margin, and a stop-loss that close is easily hit by ordinary price movement.',
                    '<b>A wide stop-loss gives a small position.</b> At ' + inr(400) + ' the risk is ' + inr(ENTRY - 400) + ' a unit and only ' + E.num(_wide['head']) + ' units are allowed, a position of ' + inr(_wide['head'] * ENTRY) + '. The loss is still ' + inr(_wide['head'] * (ENTRY - 400)) + ' if the stop-loss is hit.',
                    '<b>The loss at the stop-loss stays near the money at risk.</b> Only the units change. The profit at the target changes with the units, since the target is a multiple of the risk per unit.']),
            ('p', 'Where to put the stop-loss is a decision for your own analysis of the price and the risk. This calculator takes the stop-loss as given and does not suggest one.')]),
        dict(id='lots', nav='Lot sizes in futures and options', h2='Futures and Options: Round Down to Whole Lots', blocks=[
            ('p', 'Shares trade in single units, but futures and options trade in lots, a fixed number of units that the exchange sets and can change. The calculator gives units, not lots, so you round the result down to a whole number of lots yourself. Check the current lot size of the contract on the exchange before you do.'),
            ('p', 'Take the ' + E.num(Q) + ' units from the example and a lot size of ' + str(_LOT) + ' (an input here, not a contract quote). ' + E.num(Q) + ' ÷ ' + str(_LOT) + ' is ' + E.dec(Q / _LOT, 2) + ', so you round down to <b>' + str(_lots) + ' lots</b>, which is ' + E.num(_lots_u) + ' units. The loss at the stop-loss is then ' + E.num(_lots_u) + ' × ' + inr(DIST) + ' = ' + inr(_lots_u * DIST) + ', which is ' + E.pct(_lots_u * DIST / RM * 100) + ' of the ' + inr(RM) + ' at risk. The rest of the allowance goes unused, because a part lot cannot be traded.'),
            ('table', 'The ' + E.num(Q) + ' units from the example rounded down to whole lots, for different lot sizes', ['Lot size (units)', 'Whole lots', 'Units', 'Loss at the stop', 'Share of money at risk used', 'Note'], _lot_rows, False),
            ('p', 'When one lot is already more than you chose to risk, the answer is zero lots, not one. With a lot of ' + str(_lot_big) + ' units, the stop-loss would have to be within ' + inr2(_stop_max_big) + ' of the entry for one lot to fit in ' + inr(RM) + ' (money at risk ÷ lot size). With a lot of ' + str(_LOT) + ' units the limit is ' + inr2(_stop_max_75) + '. Otherwise the choices are a larger capital, a larger percent at risk or a smaller contract, and each of those is your decision.'),
            ('formula', 'Lots = units ÷ lot size, rounded down &nbsp;&nbsp;&nbsp; Widest stop-loss for one lot = money at risk ÷ lot size'),
            ('note', 'For options, the entry and the stop-loss are premiums, and a premium can move much faster than the price of the underlying. Buying an option risks the premium paid; selling needs margin and the loss can be large. Use the ' + lk('option-value-calculator') + ' to see how a premium is built, and the ' + lk('margin-calculator') + ' for margin. Options trading carries a high risk of loss.')]),
        dict(id='reward-risk', nav='Reward to risk', h2='The Reward to Risk Ratio and Your Target', blocks=[
            ('p', 'The reward to risk ratio compares what you stand to make at the target with what you stand to lose at the stop-loss. At 2 to 1 the target is twice as far from the entry as the stop-loss, so the profit at the target is twice the loss at the stop-loss. The calculator turns the ratio into a price and a profit:'),
            ('table', 'Target price and profit at the target for different reward to risk ratios (a buy at ' + inr(ENTRY) + ', stop-loss ' + inr(STOP) + ', ' + E.num(Q) + ' units)', ['Reward to risk', 'Target price', 'Loss if the stop is hit', 'Profit at the target'], _rr_rows, False),
            ('p', 'A higher ratio means a target further away, and a target further away is reached less often. The ratio says nothing about how likely the target is. That is the next question.')]),
        dict(id='win-rate', nav='Break-even win rate', h2='Break-Even Win Rate and Expectancy', blocks=[
            ('p', 'If every winning trade makes rr times what every losing trade costs, you need to win a certain share of your trades just to come out even, before charges. Call the win rate w. Over many trades you break even when:'),
            ('formula', 'w × rr = (1 − w) × 1 &nbsp;&nbsp;&nbsp; so &nbsp;&nbsp;&nbsp; break-even win rate = 1 ÷ (1 + rr)'),
            ('table', 'The win rate at which a trader breaks even, for different reward to risk ratios (before charges)', ['Reward to risk', 'Break-even win rate', 'Share of trades that can lose'], _be_rows, False),
            ('p', 'At ' + str(RR) + ' to 1, the break-even win rate is ' + E.pct(be_win(RR)) + ': you can lose about two trades in three and still break even before charges. At 1 to 1 it is ' + E.pct(be_win(1)) + '. At 0.5 to 1 it is ' + E.pct(be_win(0.5)) + '. Charges and slippage push the true figure higher.'),
            ('h3', 'Expectancy: the average result of a trade'),
            ('p', 'Expectancy is the average profit or loss per trade if a given win rate and ratio held over many trades. It is the win rate × the profit at the target, minus the loss rate × the loss at the stop-loss. The table uses the ' + inr(LOSS) + ' loss and the profit at the target of the example, so it is in rupees for this trade:'),
            ('table', 'Average result of one trade for different win rates and reward to risk ratios, with ' + inr(RM) + ' at risk (arithmetic, before charges)', ['Win rate'] + [str(k) + ' to 1' for k in _exp_cols], _exp_rows, False),
            ('p', 'For instance, at a ' + E.pct(40) + ' win rate and ' + str(RR) + ' to 1, ten trades with four wins and six losses give 4 × ' + inr(REW) + ' − 6 × ' + inr(LOSS) + ' = ' + E.sinr(_ten) + ', or ' + E.sinr(_exp_40_2) + ' a trade. In terms of the money at risk, that is ' + E.dec(_exp_R(0.4, 2), 2) + ' times ' + inr(RM) + ' on each trade.'),
            ('note', 'This table is arithmetic on assumed win rates, not a forecast. Nobody knows their win rate in advance, a past win rate may not repeat, and real trades do not arrive in neat sequences. A positive number here does not mean a strategy will earn money.')]),
        dict(id='losing-streak', nav='Losses in a row', h2='Why Many Traders Keep the Risk Small', blocks=[
            ('p', 'A fixed percent of your capital shrinks as the capital shrinks, which is one reason some traders pick a small percent. The table shows what is left of ' + inr(CAP) + ' after a number of losses in a row, if each loss is the whole money at risk and the next trade risks the same percent of what remains. It is arithmetic, not a prediction of how many losses will come.'),
            ('table', 'Capital left after losses in a row, by percent risked on each trade', ['Risk on each trade', 'After 5 losses', 'After 10 losses', 'After 20 losses'], _streak_rows, False),
            ('p', 'A loss is also harder to recover than it looks, because the gain is on a smaller base. The gain needed to get back to where you started is the loss ÷ (100 − loss):'),
            ('table', 'The gain needed to recover a fall in capital', ['Fall in capital', 'Gain needed to recover'], _rec_rows, False),
            ('p', 'A ' + E.pct(50) + ' fall needs a ' + E.pct(recover(50)) + ' gain. Keeping each trade small gives you more trades to learn from before a run of losses becomes serious. What counts as small is your decision.')]),
        dict(id='long-short', nav='Long versus short', h2='Buy (Long) Versus Sell (Short)', blocks=[
            ('p', 'The arithmetic is the same either way; the sides flip. For a buy, the stop-loss is below the entry and the target above. For a sell, the stop-loss is above the entry and the target below. The table sets the example beside a sell at the same entry, with the stop-loss ' + inr(DIST) + ' above it:'),
            ('table', 'A buy at ' + inr(ENTRY) + ' with a stop-loss at ' + inr(STOP) + ', and a sell at ' + inr(ENTRY) + ' with a stop-loss at ' + inr(520), ['Line', 'Buy (long)', 'Sell (short)'], _both_rows, False),
            ('p', 'The units, the loss at the stop-loss and the profit at the target are the same: the target for the sell is ' + inr(ENTRY) + ' − ' + str(RR) + ' × ' + inr(DIST) + ' = ' + inr(ENTRY - RR * DIST) + ' (never below zero).'),
            ('ul', ['<b>A stop-loss on the wrong side.</b> If you enter a stop-loss at ' + inr(520) + ' for a buy at ' + inr(ENTRY) + ', the calculator still works on the ' + inr(DIST) + ' between the two prices and gives ' + E.num(_wrong['head']) + ' units, but it says a stop-loss for a buy should sit below the entry. A stop-loss above the entry for a buy would not limit a loss.',
                    '<b>The two sides do not carry the same risk.</b> A price can fall only to zero, but it can rise without a fixed limit, so a short position can lose more than the capital behind it if a stop-loss fails.',
                    '<b>The rules differ.</b> Whether, how and until when you can sell first depends on the segment (cash, futures or options) and on exchange and broker rules, and margin applies. Check the current rules.']),
            ('note', 'The calculator does not check whether you may take a position in a given segment. It only does the arithmetic on the prices you enter.')]),
        dict(id='slippage', nav='Gaps and slippage', h2='When the Stop-Loss Fills at a Worse Price', blocks=[
            ('p', 'A stop-loss is an instruction to sell once the price reaches a level; it is not a promise to sell at that price. In a fast market, or when the price opens well below the previous close, the order can fill lower, and the loss is larger than the one you sized the trade for. The table uses the ' + E.num(Q) + ' units from the example and a stop-loss at ' + inr(STOP) + ' that fills at different prices:'),
            ('table', 'The loss when a stop-loss at ' + inr(STOP) + ' fills at a worse price (' + E.num(Q) + ' units, entry ' + inr(ENTRY) + ')', ['Fill price', 'Loss per unit', 'Loss', 'Against the loss you planned', 'Share of capital'], _slip_rows, False),
            ('p', 'A fill at ' + inr(470) + ' costs ' + inr(_gap_470) + ' against the ' + inr(LOSS) + ' planned, which is ' + E.pct(_gap_470 / CAP * 100) + ' of the capital instead of ' + E.pct(RISK) + '. Position sizing keeps the planned loss in line with your figure; it cannot control the price a stop-loss order fills at.')]),
        dict(id='costs', nav='Effect of charges', h2='Charges Reduce Your Reward to Risk Ratio', blocks=[
            ('p', 'The calculator works on prices only. In practice, brokerage, STT, exchange charges, stamp duty, GST and slippage take a little off every trade, a gain or a loss. Spread over the units, that is a cost per unit, and it matters most when the stop-loss is close. Let the cost per unit be c and the risk per unit d. A trade that is ' + str(RR) + ' to 1 on paper then works out at:'),
            ('formula', 'Reward to risk after costs = (rr × d − c) ÷ (d + c)'),
            ('matrix', matrix(PS, _cost_r, _cost_c, fn_eff, 'Risk per unit', 'Reward to risk after costs for a ' + str(RR) + ' to 1 trade, by risk per unit and cost per unit')),
            ('p', 'A cost of ' + inr2(1) + ' a unit takes a ' + str(RR) + ' to 1 trade with a ' + inr(20) + ' stop-loss to ' + E.dec(_eff20_1, 2) + ' to 1, and the same cost takes one with a ' + inr(5) + ' stop-loss to ' + E.dec(_eff5_1, 2) + ' to 1. The costs per unit are inputs to try. Use the ' + lk('brokerage-calculator') + ' to find what a trade costs you, and divide by the units.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes With Position Sizing', blocks=[
            ('ul', ['<b>Trading with no stop-loss.</b> Without one there is no risk per unit to divide by, so the calculator has nothing to work on, and nothing limits the loss on the trade.',
                    '<b>A stop-loss that is too tight.</b> A tight stop-loss gives a large position, as the table shows, but ordinary price movement can hit it. You then take many small losses, each with its own charges.',
                    '<b>Moving the stop-loss further away after entering.</b> This raises the loss per unit and breaks the sizing. The loss is then larger than the figure you chose.',
                    '<b>Ignoring charges, slippage and gaps.</b> The loss at the stop-loss in the result is the best case. Charges and a worse fill make the real loss larger, and a gap can make it much larger.',
                    '<b>Averaging down without resizing.</b> Say you buy ' + E.num(Q) + ' units at ' + inr(ENTRY) + ' with a stop-loss at ' + inr(STOP) + ' and add ' + E.num(_add_q) + ' units at ' + inr(_add_p) + ' without moving the stop-loss. The loss at ' + inr(STOP) + ' is then ' + inr(_avg_risk) + ', which is ' + E.dec(_avg_risk / RM, 2) + ' times the ' + inr(RM) + ' you chose, on an average price of ' + inr2(_avg_px) + '. The ' + lk('stock-average-calculator') + ' gives the new average price.',
                    '<b>Forgetting lots.</b> In futures and options, units must be whole lots. Rounding up instead of down takes more risk than you chose.',
                    '<b>Treating the target as certain.</b> A target is a hope, not a price the market owes you. Sizing keeps the loss in line, not the profit.',
                    '<b>Reading the percent at risk as the position size.</b> A position of ' + E.pct(POSPCT) + ' of capital here risks ' + E.pct(RISK) + '. They are different numbers.'])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Position Size Calculator Leaves Out', blocks=[
            ('ul', ['<b>Brokerage and other charges.</b> They are not in the result. The ' + lk('brokerage-calculator') + ' works them out.',
                    '<b>Slippage and gaps.</b> The loss at the stop-loss assumes the order fills at the price you entered. A fast market or a gap can fill it at a worse price.',
                    '<b>Lot sizes.</b> The result is in units. For futures and options you round down to whole lots yourself, as the table above shows.',
                    '<b>Margin rules.</b> The calculator says when the position is above your capital but does not work out margin. See the ' + lk('margin-calculator') + ' and check your broker’s rules.',
                    '<b>Where to put the stop-loss.</b> It takes your stop-loss as given and gives no view on whether it is a sensible level.',
                    '<b>Whether to take the trade.</b> It does not rate a trade, say how likely a target is or suggest an entry.',
                    '<b>How much to risk.</b> The percent is your choice. The tables show the arithmetic of different percents, not a rule.',
                    '<b>Several trades at once.</b> It sizes one trade. Open positions can move together, and the total risk can be larger than each one suggests.',
                    '<b>Tax.</b> Tax on a gain or a loss is not worked out. Check the current rules.']),
            ('note', 'Risking a fixed percent of capital is a risk-management idea, not a guarantee against loss. Trading carries a risk of loss, and you can lose all the money you put in a trade.')]),
        dict(id='next', nav='Related calculators', h2='Calculators to Use With This One', blocks=[
            ('cards3', [('candlestick_chart', 'Trading costs', 'Work out the brokerage, STT and other charges on the trade with the ' + lk('brokerage-calculator') + '.'),
                        ('tune', 'Margin', 'For futures and sold options, see the margin you would need with the ' + lk('margin-calculator') + '.'),
                        ('show_chart', 'Average price', 'If you add to a position, the ' + lk('stock-average-calculator') + ' gives your new average price and shows what it does to your risk.')])]),
    ],
    faqs=[
        ('What is a position size calculator?', 'It works out how many units to buy or sell so that the loss at your stop-loss stays within an amount you set. You enter capital, the percent you risk, the entry price and the stop-loss, and it gives the units, the position value and the loss and profit at the stop and the target.'),
        ('How do I calculate position size for a stock?', 'Money at risk = capital × risk percent. Risk per unit = entry price − stop-loss price. Units = money at risk ÷ risk per unit, rounded down. With ' + inr(CAP) + ', ' + E.pct(RISK) + ', an entry of ' + inr(ENTRY) + ' and a stop-loss at ' + inr(STOP) + ', that is ' + inr(RM) + ' ÷ ' + inr(DIST) + ' = ' + E.num(Q) + ' units.'),
        ('How many shares can I buy with ₹5 lakh and 1% risk?', 'It depends on the stop-loss. The money at risk is ' + inr(RM) + '. With a stop-loss ' + inr(10) + ' below the entry you can take ' + E.num(units(stop=ENTRY - 10)) + ' shares, at ' + inr(20) + ' below ' + E.num(units(stop=ENTRY - 20)) + ', and at ' + inr(40) + ' below ' + E.num(units(stop=ENTRY - 40)) + '. A wider stop-loss means fewer shares.'),
        ('What is the position sizing formula?', 'Units = (capital × risk percent ÷ 100) ÷ |entry price − stop-loss price|, rounded down to a whole unit. The loss at the stop-loss is then units × the risk per unit, which is at or just below the money at risk. Position value is units × the entry price.'),
        ('How much of my capital should I risk on one trade?', 'No figure suits everyone, and this calculator does not give one. It shows how the units change with the percent: ' + E.num(units(risk=0.5)) + ' units at ' + E.pct(0.5) + ', ' + E.num(units(risk=1)) + ' at ' + E.pct(1) + ' and ' + E.num(units(risk=2)) + ' at ' + E.pct(2) + ' in the example. Some traders choose a small fraction of capital per trade; the choice is yours.'),
        ('How do I work out position size for futures and options?', 'Work out the units as usual, then divide by the lot size and round down to whole lots. For ' + E.num(Q) + ' units and a lot of ' + str(_LOT) + ', that is ' + str(_lots) + ' lots, or ' + E.num(_lots_u) + ' units. If one lot already risks more than you chose, the answer is zero lots. Check the current lot size first.'),
        ('What reward to risk ratio should I use?', 'There is no right ratio. A higher ratio puts the target further away and lowers the win rate you need to break even, but a distant target is reached less often. The ratio sets the price of the target; your own analysis decides whether the target is realistic.'),
        ('What win rate do I need to break even at 2 to 1?', 'At a reward to risk of 2 to 1, you break even at 1 ÷ (1 + 2) = ' + E.pct(be_win(2)) + ' wins, before charges. At 1 to 1 it is ' + E.pct(be_win(1)) + ', and at 3 to 1 it is ' + E.pct(be_win(3)) + '. Charges and slippage raise these figures a little, and this is arithmetic, not a forecast.'),
        ('How do I calculate position size for a short sale?', 'The same way, with the sides flipped: the stop-loss sits above the entry, and the target below. The risk per unit is the stop-loss minus the entry. With a sell at ' + inr(ENTRY) + ' and a stop-loss at ' + inr(520) + ' the risk is ' + inr(DIST) + ' a unit and the units are ' + E.num(_sh['head']) + '. Check the current rules for short positions.'),
        ('What if the position value is more than my capital?', 'It means the stop-loss is close enough that the units cost more than you have. At a stop-loss of ' + inr(498) + ' the example allows ' + E.num(_tight['head']) + ' units worth ' + inr(_tight['head'] * ENTRY) + ', more than ' + inr(CAP) + '. You would need margin or a smaller risk, and the margin rules are your broker’s.'),
        ('Does the position size calculator include brokerage?', 'No. It works on the prices you enter and does not subtract brokerage, STT, exchange charges, stamp duty, GST or slippage. These make the real loss larger and the real profit smaller. The ' + lk('brokerage-calculator') + ' works out the charges for a trade.'),
        ('Can I lose more than the money at risk?', 'Yes. A stop-loss may fill at a worse price in a fast market or after a gap. A stop-loss at ' + inr(STOP) + ' that fills at ' + inr(470) + ' costs ' + inr(_gap_470) + ' on ' + E.num(Q) + ' units, not ' + inr(LOSS) + '. Charges add to it. Sizing cannot control the fill price.'),
        ('What if my stop-loss is above the entry price for a buy?', 'The calculator still uses the distance between the two prices, but it tells you that for a buy the stop-loss should sit below the entry, and for a sell above it. A stop-loss on the wrong side would not limit a loss, so check your inputs first.'),
        ('Does a tighter stop-loss let me buy more units?', 'Yes, because the risk per unit is smaller: ' + inr(5) + ' a unit allows ' + E.num(units(stop=ENTRY - 5)) + ' units, against ' + E.num(Q) + ' at ' + inr(20) + '. But a tight stop-loss is hit more easily, and each hit adds charges. The money at risk stays the same; only the units change.'),
    ])
