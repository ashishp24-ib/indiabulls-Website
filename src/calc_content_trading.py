#!/usr/bin/env python3
"""The words of three trading pages: the MTF calculator, the brokerage calculator and the F&O margin calculator.

Written for these pages (18 Dec 2026), in the same shape as the finished entries of calc_content.py, calc_content_trade.py and calc_content_income.py. Every number in a
table, a worked example or an answer is worked out here by src/calc_engine.py (or by a formula in this file that is checked against the engine with an assert) from
the same inputs the calculator uses, so a table and the calculator cannot disagree.
Brokerage: the rates are the ones on our pricing page (src/pricing.py), held in calc_engine._BR; the page says that statutory charges can change.
Margin: the calculator does not know any exchange margin. The visitor enters the rate the exchange or the broker's margin tool shows. No margin rate, lot size or index
level is quoted here as a current fact; the contract in the examples is a round-number input chosen to show the arithmetic.
MTF: the interest rate is the visitor's input (the default is only a starting value). No broker's MTF rate, funding share or approved list is stated.
No page recommends a trade, and each says plainly that trading carries a risk of loss.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calc_engine as E
import calc_content as C
SPECS = E.SPECS; inr = E.inr; inr2 = E.inr2; val = C.val; lk = C.lk; matrix = C.matrix; money = C.money

PAGES = {}
BR, MG, MT = 'brokerage-calculator', 'margin-calculator', 'mtf-calculator'
PR = '<a class="ds-link" href="/pricing">pricing page</a>'


def run(slug, **o): return E.run(SPECS[slug], o)
def tl(res): return dict(res['tool'])
def mv(m): return ('+' if m > 0 else '−' if m < 0 else '') + f'{abs(m):g}%'          # a price move as a label: +5%, −10%, 0%
def rp(x): return 'None' if x == 0 else '{:.5f}'.format(x).rstrip('0').rstrip('.') + '%'   # a rate from the pricing page's table


# ================================================================ brokerage: the charges, worked out on the page's own rates and checked against the engine
def chg(sg, q, pb, ps):
    """Every charge on one buy order and one sell order, as the calculator works them out (rates: calc_engine._BR, the figures on /pricing). Checked against the engine."""
    sb, ss, tx, st, se = E._BR[sg]
    bv, sv = q * pb, q * ps; t = bv + sv
    brok = min(11, 0.025 * bv) + min(11, 0.025 * sv)
    stt = bv * sb / 100 + sv * ss / 100
    txn = t * tx / 100; sebi = t * se / 1e7
    gst = 0.18 * (brok + txn + sebi); stamp = bv * st / 100
    dp = 20 * 1.18 if sg == 'eqd' else 0
    total = brok + stt + txn + sebi + gst + stamp + dp
    r = run(BR, seg=sg, qty=q, buy=pb, sell=ps)
    assert abs((sv - bv - total) - r['head']) < 1e-6
    return dict(bv=bv, sv=sv, t=t, brok=brok, stt=stt, txn=txn, sebi=sebi, gst=gst, stamp=stamp, dp=dp, total=total, gross=sv - bv, net=sv - bv - total, tool=tl(r))


SEGS = [('eqd', 'Equity delivery'), ('eqi', 'Equity intraday'), ('fut', 'Futures'), ('opt', 'Options'), ('cfut', 'Currency futures'), ('copt', 'Currency options'),
        ('mfut', 'Commodity futures'), ('mopt', 'Commodity options')]
Q, PB, PS = 500, 250, 252
_c = chg('eqi', Q, PB, PS); _ct = _c['tool']
assert inr2(_c['brok']) == _ct['Brokerage'] and inr2(_c['stt']) == _ct['STT / CTT'] and inr2(_c['txn']) == _ct['Exchange transaction charges'] and inr2(_c['gst']) == _ct['GST']
assert inr2(_c['sebi']) == _ct['SEBI charges'] and inr2(_c['stamp']) == _ct['Stamp duty'] and inr2(_c['total']) == _ct['Total charges']
_sb, _ss, _tx, _st, _se = E._BR['eqi']
_parts = round(sum(round(x, 2) for x in (_c['brok'], _c['stt'], _c['txn'], _c['sebi'], _c['gst'], _c['stamp'])), 2)
assert abs(_parts - round(_c['total'], 2)) < 0.011       # the rows as printed add up to the total as printed
_be = _c['total'] / Q
_be_pct = _be / PB * 100
_cd = chg('eqd', Q, PB, PS)                                # the same trade held as delivery
_worked = [['Brokerage', 'Buy order: the lower of ₹11 and 2.5% of ' + inr(_c['bv']) + ' (' + inr(0.025 * _c['bv']) + '), so ₹11. Sell order: the lower of ₹11 and 2.5% of ' + inr(_c['sv']) + ', so ₹11', inr2(_c['brok'])],
           ['STT', rp(_ss) + ' of the sell value, ' + inr(_c['sv']), inr2(_c['stt'])],
           ['Exchange transaction charges', rp(_tx) + ' of the turnover, ' + inr(_c['t']), inr2(_c['txn'])],
           ['SEBI charges', '₹10 per crore of the turnover, ' + inr(_c['t']), inr2(_c['sebi'])],
           ['GST', '18% of the brokerage, SEBI and exchange charges, ' + inr2(_c['brok'] + _c['sebi'] + _c['txn']), inr2(_c['gst'])],
           ['Stamp duty', rp(_st) + ' of the buy value, ' + inr(_c['bv']), inr2(_c['stamp'])],
           ['<b>Total charges</b>', 'The six charges added', '<b>' + inr2(_c['total']) + '</b>'],
           ['Profit before charges', '(' + inr(PS) + ' − ' + inr(PB) + ') × ' + str(Q) + ' shares', inr2(_c['gross'])],
           ['<b>Profit after charges</b>', inr2(_c['gross']) + ' − ' + inr2(_c['total']), '<b>' + inr2(_c['net']) + '</b>']]

# the rates the calculator applies: the pricing page's figures, by segment
_rate_rows = []
for _s, _n in SEGS:
    _b, _sl, _t, _sd, _sbi = E._BR[_s]
    _rate_rows.append([_n, rp(_b), rp(_sl), rp(_t), rp(_sd), '₹' + str(_sbi) + ' per crore'])

# the same trade in every segment: 100 units bought at 500 and sold at 505
_seg_rows = []
for _s, _n in SEGS:
    _x = chg(_s, 100, 500, 505)
    _seg_rows.append([_n, inr2(_x['total']), inr2(_x['brok']), inr2(_x['stt']), inr2(_x['txn']), inr2(_x['gst']), inr2(_x['sebi'] + _x['stamp'] + _x['dp'])])
_x_eqd, _x_eqi, _x_opt, _x_cfut = chg('eqd', 100, 500, 505), chg('eqi', 100, 500, 505), chg('opt', 100, 500, 505), chg('cfut', 100, 500, 505)
_x_mx = max(chg(_s, 100, 500, 505)['total'] for _s, _ in SEGS)

# the cap: ₹11 against 2.5% of the order value
_cap_rows = []
for _v in (100, 200, 440, 500, 1000, 5000, 50000):
    _bk = min(11, 0.025 * _v)
    assert tl(run(BR, seg='eqi', qty=1, buy=_v, sell=_v))['Brokerage'] == inr2(2 * _bk)
    _cap_rows.append([inr(_v), inr2(0.025 * _v), '₹11.00', '<b>' + inr2(_bk) + '</b>', E.pct(_bk / _v * 100)])
_cross = 11 / 0.025
assert _cross == 440

# small and large orders: the same 0.5% rise on an intraday equity order
_size_rows = []
_size = {}
for _v in (400, 1000, 5000, 20000, 100000, 1000000, 10000000):
    _q = _v // 100
    _x = chg('eqi', _q, 100, 100.5); _size[_v] = _x
    _size_rows.append([inr(_v), inr2(_x['brok']), inr2(_x['total']), E.dec(_x['total'] / _v * 100, 3) + '%', inr2(_x['net'])])

# the move needed to cover every charge, as a share of the buy price (sell price = buy price, so the loss is the charges)
_be_vals = (10000, 100000, 1000000)
_be_rows = []
for _s, _n in SEGS:
    _row = [_n]
    for _v in _be_vals:
        _x = chg(_s, _v // 100, 100, 100)
        _row.append(E.dec(_x['total'] / _v * 100, 3) + '%')
    _be_rows.append(_row)

# charges add up: the worked trade repeated
_rep_rows = []
for _n in (1, 5, 20, 50):
    _g = _c['gross'] * _n; _t = _c['total'] * _n
    _rep_rows.append([str(_n), inr2(_t), inr(_g), inr2(_g - _t), E.pct(_t / _g * 100)])
_big = _size[100000]; _small = _size[1000]; _tiny = _size[400]


# ================================================================ brokerage page
PAGES[BR] = dict(
    title='Brokerage Calculator: Intraday, Delivery, F&O | Indiabulls',
    desc='Free brokerage calculator: see brokerage, STT, exchange charges, GST, SEBI charges and stamp duty on a trade, with the net profit and break-even move.',
    h1='Brokerage Calculator', tail='Every Charge on Your Trade',
    lead='Use this brokerage calculator to see what a trade costs before you place it: the brokerage, STT, exchange charges, GST, SEBI charges and stamp duty, and the profit or loss left after all of them.',
    family=['brokerage-calculator', 'margin-calculator', 'mtf-calculator', 'stock-average-calculator', 'greeks-calculator'],
    more=['margin-calculator', 'mtf-calculator', 'stock-average-calculator', 'greeks-calculator', 'gst-calculator', 'cagr-calculator'],
    cta='Open a Demat account',
    note='Estimates only. The calculator uses the rates on our pricing page for one buy order and one sell order on NSE, and statutory charges can change, so check the current rates. It does not include account fees, pledge charges or tax on your profit. Trading carries a risk of loss.',
    sections=[
        dict(id='what-is', nav='What is a brokerage calculator', h2='What Is a Brokerage Calculator?', blocks=[
            ('p', 'A brokerage calculator adds up every charge on a trade and shows what is left of your profit. You pick the segment, enter the quantity and your buy and sell prices, and it lists the brokerage, STT or CTT, the exchange transaction charges, GST, SEBI charges and stamp duty, and on a delivery sale the DP charge. Only the last line, the profit or loss after all of them, tells you whether a trade paid.'),
            ('p', 'Take ' + str(Q) + ' shares bought at ' + inr(PB) + ' and sold at ' + inr(PS) + ' on the same day. The price gain is <b>' + inr2(_c['gross']) + '</b>, but the charges come to <b>' + inr2(_c['total']) + '</b>, so you keep <b>' + inr2(_c['net']) + '</b>. Held as a delivery trade instead, the same prices cost ' + inr2(_cd['total']) + ' in charges, because delivery carries a higher STT and a DP charge.'),
            ('note', 'The figures use the rates on our ' + PR + '. Statutory charges such as STT, stamp duty and GST are set by others and can change, so check the current rates. This is a calculation tool and does not suggest any trade.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the Brokerage Calculator', blocks=[
            ('steps', [('Choose the segment', 'Equity delivery, equity intraday, futures, options, currency futures or options, or commodity futures or options. Each has its own STT or CTT, exchange and stamp duty rates.'),
                       ('Enter the quantity', 'The number of shares, or the number of units in the contract (lot size × lots for a derivative).'),
                       ('Enter the buy and sell prices', 'For an option, enter the premium. The calculator assumes one buy order and one sell order.'),
                       ('Read the charges', 'The turnover, each charge, the total, the profit or loss before and after charges, and the move each unit needs just to break even.')]),
            ('p', 'To compare two trades, change one input at a time. The same trade in a different segment, or the same segment at a different size, shows where the cost comes from.')]),
        dict(id='charges', nav='What each charge is', h2='What Each Charge on a Trade Is', blocks=[
            ('p', 'A contract note lists several lines. Only one of them, the brokerage, is set by your broker. The rest are set by the government, the exchanges and the regulator, and the same rates apply whichever broker you use.'),
            ('features', [('account_balance_wallet', 'Brokerage', 'What we charge for each executed order: ₹11, or 2.5% of the order value if that is lower. A buy and a sell are two orders.'),
                          ('newspaper', 'STT and CTT', 'The Securities Transaction Tax, and the Commodities Transaction Tax on commodity trades. It differs by segment and by buy or sell, and the government can change it.'),
                          ('candlestick_chart', 'Exchange transaction charges', 'A fee on your turnover that the exchange collects for matching the trade. The calculator uses the NSE rate for each segment.'),
                          ('shield', 'SEBI charges', 'A turnover fee for the market regulator: ₹10 per crore, and ₹5 per crore on commodity trades.'),
                          ('edit', 'Stamp duty', 'A levy on the buy side only, as a share of the value bought. Intraday, futures and options carry a far lower rate than delivery.'),
                          ('info', 'GST', 'Charged at 18% on the brokerage, the SEBI charges and the exchange transaction charges added together. It is not charged on STT or stamp duty.')]),
            ('p', 'On a delivery sale there is one more line: the DP charge of ₹20 + GST, which is ' + inr2(20 * 1.18) + ' with GST, for debiting the shares from your Demat account.')]),
        dict(id='rates', nav='Rates used', h2='The Rates the Calculator Uses', blocks=[
            ('p', 'These are the figures on our ' + PR + ', which the calculator applies. STT or CTT is shown on the buy side and the sell side, and the exchange charge is the NSE rate. Brokerage is ₹11 per executed order or 2.5% if lower, in every segment, and GST is 18% as described above.'),
            ('table', 'Rates used by the brokerage calculator, by segment', ['Segment', 'STT / CTT on buy', 'STT / CTT on sell', 'Exchange charge', 'Stamp duty on buy', 'SEBI charge'], _rate_rows, False),
            ('note', 'Options carry their exchange charge and STT on the premium. Statutory charges can change, so check the current rates on the ' + PR + ' and on the exchange and government websites.')]),
        dict(id='formula', nav='Formula and worked example', h2='Brokerage Formula and a Worked Example', blocks=[
            ('p', 'Each charge is worked out from the buy value, the sell value or the turnover (buy plus sell), and then added:'),
            ('formula', 'Brokerage = lower of ₹11 and 2.5% of the order value, on each order'),
            ('formula', 'Total charges = brokerage + STT or CTT + exchange charges + SEBI charges + stamp duty + GST (+ DP charge on a delivery sale)'),
            ('formula', 'Profit after charges = (sell value − buy value) − total charges'),
            ('p', 'Worked out for ' + str(Q) + ' shares bought at ' + inr(PB) + ' and sold at ' + inr(PS) + ' as an intraday trade on NSE, so the buy value is ' + inr(_c['bv']) + ', the sell value ' + inr(_c['sv']) + ' and the turnover ' + inr(_c['t']) + ':'),
            ('table', 'Charges on an intraday trade of 500 shares, bought at 250 rupees and sold at 252 rupees', ['Charge', 'How it is worked out', 'Amount'], _worked, True),
            ('p', 'The charges take ' + E.pct(_c['total'] / _c['gross'] * 100) + ' of the price gain. The same trade as delivery has charges of ' + inr2(_cd['total']) + ' and leaves ' + inr2(_cd['net']) + '.')]),
        dict(id='segments', nav='Segment by segment', h2='The Same Trade in Every Segment', blocks=[
            ('p', 'To compare the segments fairly, the table puts the same trade through each: 100 units bought at ₹500 and sold at ₹505, a buy value of ' + inr(50000) + ' and a turnover of ' + inr(100 * 500 + 100 * 505) + '. The prices are inputs for the comparison, not a real contract in each segment.'),
            ('table', 'Charges on 100 units bought at 500 rupees and sold at 505 rupees, by segment', ['Segment', 'Total charges', 'Brokerage', 'STT / CTT', 'Exchange charges', 'GST', 'SEBI, stamp duty and DP'], _seg_rows, False),
            ('p', 'Brokerage is the same ₹22.00 in every row. What moves the total is STT or CTT and the exchange charge. Equity delivery pays STT on both sides plus the DP charge, so it costs ' + inr2(_x_eqd['total']) + ' against ' + inr2(_x_eqi['total']) + ' for intraday. Options are charged on the premium, which is why the exchange charge is high next to futures. Currency futures, with no STT, cost ' + inr2(_x_cfut['total']) + '.'),
            ('note', 'A segment with a low cost per trade is not a better or worse choice by that alone. The trade you take should depend on your plan and your risk, not on the charge.')]),
        dict(id='cap', nav='The ₹11 cap vs 2.5%', h2='The ₹11 Cap vs 2.5%: How Brokerage Is Chosen', blocks=[
            ('p', 'Brokerage on an order is the lower of two numbers: ₹11, or 2.5% of the order value. Below ' + inr(_cross) + ', 2.5% is less than ₹11, so a very small order pays a percentage. From ' + inr(_cross) + ' upward, the flat ₹11 is lower, so the brokerage stops growing however large the order is.'),
            ('table', 'Brokerage per order for different order values', ['Order value', '2.5% of the value', 'Flat ₹11', 'Brokerage charged', 'Brokerage as % of the value'], _cap_rows, False),
            ('formula', 'Crossover = ₹11 ÷ 2.5% = ' + inr(_cross)),
            ('p', 'Because the brokerage is capped, a large order pays a smaller share of its value than a small one. The next section shows what that does to the total.')]),
        dict(id='size', nav='Small vs large orders', h2='What Charges Look Like on Small and Large Orders', blocks=[
            ('p', 'Most charges are a percentage of the value, but the brokerage is a flat ₹22 or less on a round trip. So the share of your trade that goes in charges is higher on a small order than on a large one. The table puts the same 0.5% rise through intraday equity orders of different sizes.'),
            ('table', 'Charges on intraday orders of different sizes when the price rises 0.5 per cent', ['Order value', 'Brokerage (both orders)', 'Total charges', 'Charges as % of the order value', 'Profit after charges'], _size_rows, False),
            ('p', 'On a ' + inr(1000) + ' order the charges are ' + inr2(_small['total']) + ', which is ' + E.dec(_small['total'] / 1000 * 100, 3) + '% of the order, and the ' + inr2(_small['gross']) + ' gain is ' + ('left at ' + inr2(_small['net']) if _small['net'] > 0 else 'more than used up: the trade ends at ' + inr2(_small['net'])) + '. On ' + inr(100000) + ' they are ' + inr2(_big['total']) + ', or ' + E.dec(_big['total'] / 100000 * 100, 3) + '%, and the gain of ' + inr2(_big['gross']) + ' leaves ' + inr2(_big['net']) + '.'),
            ('note', 'Even a cap does not make a very small order cheap: at ' + inr(400) + ' the 2.5% rate still applies and total charges are ' + inr2(_tiny['total']) + '. Check the charges for the size you actually trade.')]),
        dict(id='break-even', nav='Break-even move', h2='The Break-Even Move: How Far the Price Must Go to Cover Charges', blocks=[
            ('p', 'Charges are paid whether a trade wins or loses, so a trade only makes money once the price has moved by more than they cost. The break-even move per unit is the total charges divided by the quantity:'),
            ('formula', 'Break-even move = total charges ÷ quantity'),
            ('p', 'For the worked trade, ' + inr2(_c['total']) + ' ÷ ' + str(Q) + ' = <b>' + inr2(_be) + '</b> a share, which is ' + E.dec(_be_pct, 3) + '% of the buy price. The price has to rise that much just to leave you level. The table shows the move needed, as a share of the buy price, for each segment and order size when the sell price equals the buy price.'),
            ('table', 'Break-even move as a share of the buy price, by segment and order value', ['Segment', 'On ₹10,000', 'On ₹1,00,000', 'On ₹10,00,000'], _be_rows, False),
            ('p', 'Read across a row and the figure falls as the order grows, because the flat brokerage matters less. Read down a column and the segments with a higher STT or exchange charge need a bigger move.')]),
        dict(id='add-up', nav='Charges over many trades', h2='How Charges Add Up Over Many Trades', blocks=[
            ('p', 'A cost that looks small on one trade becomes larger over a month. If every round trip looked like the worked trade, with a gross gain of ' + inr(_c['gross']) + ' and charges of ' + inr2(_c['total']) + ', the table shows what charges take.'),
            ('table', 'Charges across repeated round trips of the worked trade', ['Round trips', 'Total charges', 'Gross gain', 'Net after charges', 'Charges as % of the gross gain'], _rep_rows, False),
            ('p', 'Charges are the same in a month of losing trades, and then they add to the loss. The more often you trade, the more of your result is decided by the cost of trading, so it is worth knowing before you start.'),
            ('note', 'Trading carries a risk of loss, and charges add to it. Nothing here suggests how often you should trade.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes When You Estimate Trading Costs', blocks=[
            ('ul', ['<b>Counting only the brokerage.</b> At a flat ₹11 an order, brokerage is the smallest line on many trades. STT, exchange charges and GST can be more.',
                    '<b>Forgetting the sell side.</b> A trade has two orders, and most charges apply to both. Work out the whole round trip, not the buy alone.',
                    '<b>Using the wrong segment.</b> Delivery and intraday on the same share have different STT and stamp duty. Pick the segment you will actually trade in.',
                    '<b>Entering the contract value for an option.</b> Options are priced by the premium, so enter the premium, not the strike or the underlying.',
                    '<b>Ignoring small orders.</b> The percentage cost of a very small order is higher. A gain that looks fine before charges can disappear after them.',
                    '<b>Treating the result as final.</b> The calculator is an estimate. Your contract note, with the actual executions, is the record.'])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the Brokerage Calculator Leaves Out', blocks=[
            ('ul', ['<b>One buy order and one sell order.</b> If you place several orders, or one order fills in parts, work out each executed order, and see your contract note.',
                    '<b>BSE rates.</b> The exchange charge used is the NSE rate. Some BSE rates differ, and they are listed on the ' + PR + '.',
                    '<b>Account and other fees.</b> The annual maintenance charge, pledge charges, Call and Trade and other services are not part of a trade’s cost here.',
                    '<b>Tax on your profit.</b> Income tax or capital gains tax is not worked out. Check the current rules.',
                    '<b>Rate changes.</b> STT, stamp duty, exchange charges and GST can change. Check the current rates before you rely on a figure.',
                    '<b>Rounding.</b> Contract notes can round each line differently, so the total may differ by a few paise.'])]),
        dict(id='next', nav='Related calculators', h2='Calculators to Use With This One', blocks=[
            ('cards3', [('tune', 'Margin', 'See how much margin a futures or option position needs, and the leverage it brings, with the ' + lk('margin-calculator') + '.'),
                        ('account_balance_wallet', 'Funded trades', 'If part of your purchase is funded by the broker, the ' + lk('mtf-calculator') + ' adds the interest to the cost.'),
                        ('show_chart', 'Average cost', 'Buying the same share more than once? The ' + lk('stock-average-calculator') + ' gives your average buy price.')])]),
    ],
    faqs=[
        ('How is brokerage calculated on a trade?', 'On each executed order it is the lower of ₹11 and 2.5% of the order value. A buy and a sell are two orders, so a round trip costs at most ₹22 in brokerage. STT, exchange charges, SEBI charges, stamp duty and GST are added to it. See the ' + PR + '.'),
        ('How do I calculate intraday brokerage charges?', 'Add the brokerage (₹11 or 2.5%, whichever is lower, on each order), STT on the sell side, exchange charges on the turnover, SEBI charges, stamp duty on the buy side and GST. For ' + str(Q) + ' shares bought at ' + inr(PB) + ' and sold at ' + inr(PS) + ', the total is ' + inr2(_c['total']) + '.'),
        ('What is the brokerage for delivery trades?', 'The brokerage is the same ₹11 per executed order, or 2.5% if lower. What differs is STT, charged on both buy and sell, and the DP charge of ₹20 + GST on a sale. The worked trade costs ' + inr2(_cd['total']) + ' as delivery and ' + inr2(_c['total']) + ' as intraday.'),
        ('What are the charges on options trading?', 'Brokerage of ₹11 or 2.5% if lower, STT on the sell premium, an exchange charge on the premium, SEBI charges, stamp duty on the buy premium and GST. On 100 units bought at ₹500 and sold at ₹505, the total is ' + inr2(_x_opt['total']) + '. Enter the premium, not the strike.'),
        ('Is GST charged on STT or stamp duty?', 'No. GST at 18% applies to the brokerage, the SEBI charges and the exchange transaction charges added together. STT, CTT and stamp duty are taxes in their own right and carry no GST on top. The calculator follows the same rule.'),
        ('What is STT and who receives it?', 'The Securities Transaction Tax is collected by the exchange on the government’s behalf when you trade. Its rate depends on the segment and on whether you buy or sell, and the government can change it. Check the current rate on the ' + PR + '.'),
        ('What is the break-even move on a trade?', 'It is the price move per unit that covers your total charges: total charges ÷ quantity. On the worked trade it is ' + inr2(_be) + ' a share, or ' + E.dec(_be_pct, 3) + '% of the buy price. The price must move more than that for you to make money.'),
        ('Why is the brokerage on a small order a higher share of the order?', 'Brokerage is capped at ₹11, but for orders under ' + inr(_cross) + ' it is 2.5% of the value, so a ₹200 order pays ₹5. Other charges are percentages, so a small order pays a higher share overall. Check the table above for your size.'),
        ('How much are the charges on a ₹1 lakh intraday trade?', 'With a buy value of ₹1 lakh and the price up 0.5%, the intraday charges are ' + inr2(_big['total']) + ', which is ' + E.dec(_big['total'] / 100000 * 100, 3) + '% of the order value. The ₹22 brokerage is a small part of it, and STT and the exchange charge are the rest.'),
        ('Does the calculator use NSE or BSE rates?', 'It uses the NSE exchange transaction charge for each segment, and MCX rates for commodities. BSE rates differ for some segments, so a BSE trade can cost slightly more or less. The BSE rates are listed on the ' + PR + '.'),
        ('What is the DP charge and when does it apply?', 'The depository participant charge is ₹20 + GST, which is ' + inr2(20 * 1.18) + ', per transaction when shares are debited from your Demat account, such as on a delivery sale. The calculator adds it to equity delivery trades only.'),
        ('Are STT, stamp duty and exchange charges the same at every broker?', 'Yes. The government, the exchanges and the regulator set them, and every broker passes them on. Only the brokerage is set by the broker, so brokers differ in that one line and in account fees.'),
        ('Why does my contract note differ from the calculator?', 'The calculator assumes one buy and one sell order, NSE rates and the current figures on our pricing page. A contract note shows your actual executions, any partial fills, the exchange used and rounding on each line. The contract note is the record.'),
        ('Does the brokerage calculator include the Demat account fee?', 'No. The annual maintenance charge, pledge charges and other account fees are separate from the cost of a trade. They are listed on the ' + PR + ', along with the brokerage and the charges for each segment.'),
    ])


# ================================================================ margin: a position of round-number inputs, worked out by the engine
G_PRICE, G_LOT, G_LOTS, G_RATE = 20000, 50, 1, 15
_g = run(MG, mode='fut', price=G_PRICE, lot=G_LOT, lots=G_LOTS, mp=G_RATE); _gt = tl(_g)
_cv = G_PRICE * G_LOT * G_LOTS
_mg = _g['head']
assert abs(_mg - _cv * G_RATE / 100) < 1e-9 and _gt['Contract value'] == inr2(_cv) and _gt['Margin required'] == inr2(_mg)
_lev = _cv / _mg
assert _gt['Leverage'] == E.dec(_lev, 2) + 'x'
_one = _cv * 0.01
_pre = 300                                                   # an option premium, as an input to test
_sq = _g                                                      # a sold option takes the same margin rate as a future in this estimator
_bq = run(MG, mode='buy', price=_pre, lot=G_LOT, lots=G_LOTS, mp=G_RATE)
_prem = _pre * G_LOT * G_LOTS
assert _bq['head'] == _prem and tl(_bq)['Leverage'] == '1.00x'

_rate_tbl = []
for _m in (5, 10, 15, 20, 30, 50):
    _r = run(MG, mode='fut', price=G_PRICE, lot=G_LOT, lots=G_LOTS, mp=_m); _x = _r['head']
    _rate_tbl.append([E.pct(_m), inr(_x), E.dec(_cv / _x, 2) + 'x', E.pct(_one / _x * 100), E.pct(_one * 5 / _x * 100)])
_lot_rows = [(f'{n} lot' + ('s' if n > 1 else '') + ' (' + inr(G_PRICE * G_LOT * n) + ')', dict(mode='fut', price=G_PRICE, lot=G_LOT, lots=n)) for n in (1, 2, 5, 10)]
_rate_cols = [(E.pct(m), dict(mp=m)) for m in (10, 15, 20)]
_val_rows = [(inr(p * G_LOT), dict(mode='fut', price=p, lot=G_LOT, lots=1)) for p in (10000, 20000, 50000, 100000)]
_move_rows = []
for _p in (-20, -15, -10, -5, -2, -1, 1, 2, 5, 10):
    _pl = _cv * _p / 100
    _move_rows.append([mv(_p), E.sinr(_pl), E.spct(_pl / _mg * 100), 'Yes' if -_pl > _mg else ('Equals the margin' if -_pl == _mg else 'No')])
_wipe = _mg / _cv * 100                                      # the fall that uses up the margin: the margin rate itself
assert abs(_wipe - G_RATE) < 1e-9
_loss5 = _cv * 0.05
# a margin shortfall, day by day: the account funds, the profit or loss so far, the margin held
_funds0 = 160000
_walk = []
for _d, _px in enumerate((20000, 19900, 19800, 19700)):
    _mtm = (_px - G_PRICE) * G_LOT * G_LOTS
    _bal = _funds0 + _mtm; _gap = _bal - _mg
    _walk.append([('Entry' if _d == 0 else f'Day {_d}'), inr(_px), E.sinr(_mtm), inr(_bal), inr(_mg), (f'Spare {inr(_gap)}' if _gap > 0 else 'Exactly enough' if _gap == 0 else f'Short by {inr(-_gap)}')])
_short = _walk[-1]
_seller_up = _prem                                           # the premium a seller receives, for the same lot
_lev_for = lambda m: 100 / m

PAGES[MG] = dict(
    title='F&O Margin Calculator: Futures and Options Margin | Indiabulls',
    desc='Free F&O margin calculator: enter price, lot size, lots and the margin rate to see the margin for futures or a sold option, the leverage and a 1% move.',
    h1='F&O Margin Calculator', tail='Margin and Leverage for Futures and Options',
    lead='Use this F&O margin calculator to estimate the margin a futures or option-selling position ties up, the leverage it gives you and what a 1% move does to it. Enter the margin rate your broker or the exchange shows.',
    family=['margin-calculator', 'brokerage-calculator', 'mtf-calculator', 'greeks-calculator'],
    more=['brokerage-calculator', 'mtf-calculator', 'greeks-calculator', 'stock-average-calculator', 'gst-calculator', 'roi-calculator'],
    cta='Open a Demat account',
    note='Estimates only. The calculator multiplies the contract value by the margin rate you enter. It does not know the exchange’s SPAN and exposure margins, which differ by contract and change during the day. Check the margin on your broker’s margin tool before you trade. Trading carries a risk of loss.',
    sections=[
        dict(id='what-is', nav='What is an F&O margin calculator', h2='What Is an F&O Margin Calculator?', blocks=[
            ('p', 'An F&O margin calculator estimates the money you must keep with your broker to hold a futures position or to sell an option. You enter the price, the lot size, the number of lots and the margin rate, and it shows the contract value, the margin and the leverage that margin gives you.'),
            ('p', 'This one is a simple estimator, and it is honest about that. Real margins are set by the exchanges and clearing corporations, differ for every contract and change with volatility, so the calculator does not know them. You supply the margin rate from the exchange or your broker’s margin tool, and it works out the rest.'),
            ('p', 'For example, a futures contract priced at ' + inr(G_PRICE) + ' with a lot of ' + str(G_LOT) + ' has a value of <b>' + inr(_cv) + '</b>. At a margin rate of ' + E.pct(G_RATE) + ' that is <b>' + inr(_mg) + '</b>, a leverage of ' + _gt['Leverage'] + '. These are round numbers to show the arithmetic, not the margin, lot size or price of any contract today.'),
            ('note', 'Do not use this page to decide how much margin you need. Use the margin shown by your broker for the exact contract, and keep a buffer above it. Trading futures and options carries a high risk of loss.')]),
        dict(id='how-to', nav='How to use it', h2='How to Use the F&O Margin Calculator', blocks=[
            ('steps', [('Choose the position', 'Futures or a sold option (both need margin), or buying an option. Buying an option needs the full premium and no margin, so it shows the premium instead.'),
                       ('Enter the price', 'For futures or a sold option, the price of the contract or the underlying, from your trading screen. For a bought option, the premium.'),
                       ('Enter the lot size and the lots', 'The lot size is set by the exchange for each contract and is revised from time to time. Check the current figure.'),
                       ('Enter the margin rate', 'The percentage of the contract value that the exchange or your broker’s margin tool shows for this contract. The calculator cannot know it.')]),
            ('p', 'The result is the margin, the leverage and the gain or loss on a 1% move. Change the margin rate to see how the same position needs less or more capital.')]),
        dict(id='formula', nav='Formula and worked example', h2='Margin Formula and a Worked Example', blocks=[
            ('p', 'The calculator uses three lines of arithmetic:'),
            ('formula', 'Contract value = price × lot size × number of lots'),
            ('formula', 'Margin = contract value × margin rate &nbsp;&nbsp;&nbsp; Leverage = contract value ÷ margin = 100 ÷ margin rate'),
            ('p', 'Worked out for a price of ' + inr(G_PRICE) + ', a lot of ' + str(G_LOT) + ', ' + str(G_LOTS) + ' lot and a margin rate of ' + E.pct(G_RATE) + ': the contract value is ' + inr(G_PRICE) + ' × ' + str(G_LOT) + ' × ' + str(G_LOTS) + ' = <b>' + inr(_cv) + '</b>, the margin is ' + inr(_cv) + ' × ' + E.pct(G_RATE) + ' = <b>' + inr(_mg) + '</b>, and the leverage is 100 ÷ ' + str(G_RATE) + ' = <b>' + E.dec(_lev, 2) + 'x</b>.'),
            ('table', 'The worked futures position, line by line', ['Line', 'Value'], [[a, b] for a, b in _g['tool']], False),
            ('p', 'A 1% move in the contract is ' + inr(_one) + ' on the position, which is ' + E.pct(_one / _mg * 100) + ' of the margin put up. That gap, a small move on the contract being a large move on your capital, is leverage.')]),
        dict(id='terms', nav='SPAN, exposure and MTM', h2='SPAN Margin, Exposure Margin, ELM and MTM Explained', blocks=[
            ('p', 'Real F&O margin has several parts. The calculator folds them into one rate, so it helps to know what is inside it.'),
            ('features', [('shield', 'SPAN margin', 'The main part. It is a risk-based amount that the exchange’s system works out by testing the position against a range of price and volatility moves and taking the worst result.'),
                          ('lock', 'Exposure margin', 'An extra amount on top of SPAN, kept as a cushion against moves bigger than the SPAN scenarios cover. The exchanges use the name extreme loss margin (ELM) for a similar cushion in some segments.'),
                          ('monitoring', 'Premium', 'Buying an option has no margin: you pay the full premium up front. A seller receives the premium but must also keep SPAN and exposure margin.'),
                          ('calendar_month', 'MTM, mark to market', 'Your position is revalued every day at the settlement price, and the profit or loss is added to or taken from your account. A loss reduces the money you have to cover the margin.'),
                          ('info', 'Margin shortfall', 'When the money in your account falls below the margin required, the broker can ask for more funds, and the exchange’s rules can attract a penalty for a shortfall. Check the current rules.'),
                          ('tune', 'Hedged positions', 'A position that is offset by another, such as a bought option against a sold one, usually needs less margin, because the loss on one side is limited by the other.')])]),
        dict(id='tables', nav='Margin by size and rate', h2='Margin at Different Margin Rates and Contract Values', blocks=[
            ('p', 'The margin rate has a large effect on the capital you need, and so on the leverage. For the worked contract, with a value of ' + inr(_cv) + ', these are the margin and leverage at different rates. The rates are inputs to try, not the rate for any contract.'),
            ('table', 'Margin and leverage on a one-lot futures position of 10 lakh rupees, at different margin rates', ['Margin rate', 'Margin required', 'Leverage', 'A 1% move as % of margin', 'A 5% move as % of margin'], _rate_tbl, False),
            ('p', 'The lower the rate, the less capital you put up and the more a given move matters to it. Doubling the rate halves the leverage. Neither is better or worse; they are different amounts of risk for the same position.'),
            ('h3', 'More lots, higher margin'),
            ('p', 'Margin grows in line with the number of lots. The table shows the margin for a price of ' + inr(G_PRICE) + ' and a lot of ' + str(G_LOT) + '.'),
            ('matrix', matrix(MG, _lot_rows, _rate_cols, money, 'Position size', 'Margin required for different numbers of lots and margin rates')),
            ('h3', 'Higher price, higher margin'),
            ('p', 'A higher-priced contract has a larger value and so needs more margin at the same rate. The table fixes the lot at ' + str(G_LOT) + ' and one lot.'),
            ('matrix', matrix(MG, _val_rows, _rate_cols, money, 'Contract value', 'Margin required for different contract values and margin rates'))]),
        dict(id='move', nav='What a price move does', h2='What a 1% or 5% Move Does to a Margined Position', blocks=[
            ('p', 'Your profit or loss is based on the whole contract value, but your capital is only the margin. So the same price move is a much bigger move on your money. The table shows a long futures position of ' + inr(_cv) + ' with a margin of ' + inr(_mg) + ' (a margin rate of ' + E.pct(G_RATE) + ').'),
            ('table', 'Profit or loss on a long futures position of 10 lakh rupees for different price moves, before charges', ['Price move', 'Profit or loss', 'As % of the margin', 'Loss larger than the margin?'], _move_rows, False),
            ('p', 'The two largest falls are shown only to mark where the margin runs out. A 1% move is ' + inr(_one) + ' either way and a 5% fall is a loss of ' + inr(_loss5) + ', which is ' + E.pct(_loss5 / _mg * 100) + ' of the margin. At a margin rate of ' + E.pct(G_RATE) + ', a fall of about ' + E.pct(_wipe) + ' in the contract uses up the whole margin, and a bigger fall can lose more than you put up.'),
            ('note', 'Losses on a futures position are not limited to the margin. Daily mark to market takes the loss from your account as it happens, and your broker can reduce or close the position if the money falls short. Trading carries a risk of loss.')]),
        dict(id='compare', nav='Futures, selling and buying', h2='Futures vs Selling an Option vs Buying an Option', blocks=[
            ('p', 'The three positions tie up capital in very different ways. Buying an option costs only the premium, and the premium is the most you can lose on it. Futures and sold options need margin, and the loss can be larger than that margin.'),
            ('table', 'Capital and risk of the three positions on one lot of 50 units, with the same margin rate for the futures and the sold option', ['Position', 'What you enter', 'Capital up front', 'Largest loss', 'Largest gain'],
             [['Futures', 'The contract price and the margin rate', inr(_mg) + ' margin', 'Not limited to the margin', 'No fixed cap'],
              ['Selling an option', 'The underlying price and the margin rate', inr(_sq['head']) + ' margin', 'Can be many times the premium received', 'The premium received, ' + inr(_seller_up)],
              ['Buying an option', 'The premium', inr(_bq['head']) + ' premium', 'The premium paid, ' + inr(_prem), 'No fixed cap']], True),
            ('p', 'The sold option’s margin is shown at the same rate as the futures only to compare the structure. In practice a sold option’s margin can differ from a future’s, so enter the rate your broker’s margin tool shows for that option.'),
            ('h3', 'Why a seller needs margin and a buyer does not'),
            ('p', 'A buyer pays the premium and has no further obligation, so the loss cannot exceed it. A seller has taken on an obligation: if the market moves against them the loss can be many times the premium received, and for a sold call it has no upper limit in principle. Margin is the money kept aside to meet that obligation if it falls due.')]),
        dict(id='shortfall', nav='Margin shortfall', h2='A Margin Shortfall, Day by Day', blocks=[
            ('p', 'Margin is not a one-time payment. Each day the position is marked to market, and a loss comes out of your account balance. Take the worked position, with ' + inr(_funds0) + ' in the account against a margin of ' + inr(_mg) + ', and a contract that falls ' + inr(100) + ' a day. For clarity the table holds the margin fixed; in practice it can move.'),
            ('table', 'Account funds against the margin required as a position loses money each day', ['When', 'Contract price', 'Profit or loss so far', 'Funds in the account', 'Margin required', 'Position'], _walk, False),
            ('p', 'By day 3 the account is ' + _short[5].replace('Short by ', '') + ' short. The broker can ask for more money, and if none comes it can close part or all of the position. The loss would then be fixed at that point, which is the reason to keep funds above the minimum margin.'),
            ('note', 'A shortfall can also arise with no loss at all, if the margin requirement itself rises. Check the current margin and shortfall rules, and the penalties that apply.')]),
        dict(id='changes', nav='Margins change', h2='Why Margin Requirements Change', blocks=[
            ('p', 'A margin figure is not fixed for the life of a contract. The exchanges and clearing corporations review it often, and several things move it:'),
            ('ul', ['<b>Volatility.</b> When prices swing more, the worst-case loss the system tests is larger, so the margin rises. When markets are calm, it can fall.',
                    '<b>Price.</b> A rise in the underlying raises the contract value and so the margin; a fall lowers it.',
                    '<b>Time and events.</b> Margins can change near expiry and ahead of major events, and positions held overnight can be treated differently from those closed the same day.',
                    '<b>The lot size and the contract.</b> The exchange can revise a lot size or change a contract’s margin rules.',
                    '<b>Your mix of positions.</b> Offsetting positions can reduce the total margin, and removing one leg can raise it.']),
            ('p', 'Because of this, a margin you see today may not be the margin tomorrow. Keep funds above the minimum, and recheck the requirement before you place an order and while a position is open.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes with Margin and Leverage', blocks=[
            ('ul', ['<b>Treating the estimate as the requirement.</b> This calculator uses one flat rate. The exact margin comes from your broker’s margin tool for the exact contract.',
                    '<b>Using all the available margin.</b> Putting up the full margin leaves no buffer, so a small adverse move can cause a shortfall. How much buffer to keep is your decision.',
                    '<b>Thinking the margin is the most you can lose.</b> For futures and sold options the loss can be larger.',
                    '<b>Forgetting that leverage works both ways.</b> The same leverage that magnifies a gain magnifies a loss by the same factor.',
                    '<b>Entering the strike for a bought option.</b> A buyer pays the premium, so enter the premium.',
                    '<b>Ignoring charges.</b> Brokerage, STT, exchange charges and GST add to your cost. The ' + lk('brokerage-calculator') + ' works them out.'])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the F&O Margin Calculator Leaves Out', blocks=[
            ('ul', ['<b>The exchange’s margins.</b> SPAN, exposure margin and any extra margins are not calculated. You enter one rate.',
                    '<b>Margin changes.</b> The requirement changes during the day and with volatility; the result is for the rate you enter.',
                    '<b>Hedges and spreads.</b> A position offset by another needs less margin. The calculator treats each position on its own.',
                    '<b>Daily mark to market.</b> It shows margin and the effect of a 1% move, not the day-by-day change in your account.',
                    '<b>Charges and tax.</b> Brokerage, STT, exchange charges, GST and tax on profit are not included.',
                    '<b>Whether a position suits you.</b> It is a calculation, not an opinion on any trade.'])]),
        dict(id='next', nav='Related calculators', h2='Calculators to Use With This One', blocks=[
            ('cards3', [('candlestick_chart', 'Trading costs', 'Add brokerage, STT, exchange charges and GST to a trade with the ' + lk('brokerage-calculator') + '.'),
                        ('account_balance_wallet', 'Funded positions', 'If you fund a share purchase with the broker’s money, the ' + lk('mtf-calculator') + ' shows the interest and the risk.'),
                        ('monitoring', 'Option behaviour', 'See how an option’s price responds to the market with the ' + lk('greeks-calculator') + '.')])]),
    ],
    faqs=[
        ('What is margin in futures and options trading?', 'Margin is the money you must keep with your broker to hold a futures position or to sell an option. It is a deposit against possible losses, not a fee, and it is part of your own funds that stays tied up while the position is open.'),
        ('How is F&O margin calculated?', 'The exchange’s system works out SPAN margin from a set of price and volatility scenarios and adds exposure margin. This calculator estimates instead: contract value (price × lot size × lots) × the margin rate you enter. For ' + inr(_cv) + ' at ' + E.pct(G_RATE) + ' that is ' + inr(_mg) + '.'),
        ('What is SPAN margin?', 'SPAN is the risk-based margin the exchange’s clearing system works out by testing your position against a range of price and volatility moves and taking the worst loss. It is the main part of the margin on futures and sold options.'),
        ('What are exposure margin and ELM?', 'Exposure margin is an extra amount added to SPAN as a cushion against larger moves. Extreme loss margin (ELM) is the term for a similar cushion in other segments. Both are set by the exchanges and can change, so check the current figures.'),
        ('Where do I find the margin rate to enter?', 'Use the exchange’s margin calculator, or your broker’s margin tool or order window, which shows the margin for the exact contract. Divide the margin by the contract value to get the rate. This page cannot know it.'),
        ('Why does an option seller need margin but a buyer does not?', 'A buyer pays the full premium, which is the most they can lose, so nothing more is needed. A seller receives the premium but can lose many times that if the market moves against them, so margin is kept as security.'),
        ('How do I calculate leverage from margin?', 'Divide the contract value by the margin, which is the same as 100 divided by the margin rate. At ' + E.pct(G_RATE) + ' the leverage is ' + E.dec(_lev, 2) + 'x, so a 1% move in the contract is about ' + E.pct(_one / _mg * 100) + ' of your margin.'),
        ('Can I lose more than my margin in futures?', 'Yes. Margin is a deposit, not a limit on loss. If the price moves against you by more than the margin covers, the loss is larger, and you owe the difference. A fall of about ' + E.pct(_wipe) + ' at this margin rate uses up the whole margin.'),
        ('What is MTM in futures trading?', 'Mark to market (MTM) revalues your position every day at the settlement price. The day’s profit is added to your account and the loss is taken from it, so your balance, and your margin cover, change daily even if you do not trade.'),
        ('What is a margin shortfall and what happens if I have one?', 'It is when the money in your account is less than the margin required. The broker can ask you to add funds or reduce the position, and exchange rules can attract a penalty. Check the current rules on shortfall penalties.'),
        ('Does the margin requirement change during the day?', 'Yes. Exchanges and brokers can revise margins with volatility, near expiry and around events, and the contract value itself moves with the price. Recheck the margin before you place an order and while the position is open.'),
        ('Is margin the same as the option premium?', 'No. The premium is the price of the option. A buyer pays it in full. A seller receives it and also has to keep margin. For the worked contract the premium for one lot is ' + inr(_prem) + ' while the margin on a sold option is the amount the broker requires.'),
        ('Does a hedged position need less margin?', 'Usually, yes, because the loss on one leg is offset or limited by the other. How much less depends on the positions and on the exchange’s rules. This calculator treats each position on its own, so use your broker’s margin tool for the hedge.'),
        ('Does the margin calculator include brokerage and other charges?', 'No. It shows the margin and the leverage only. Brokerage, STT, exchange charges, GST and stamp duty are separate costs, which the ' + lk('brokerage-calculator') + ' works out for a trade.'),
    ])


# ================================================================ MTF
def mtfn(own, lev, rate, days, move):
    """The MTF arithmetic, checked against the engine: position, funded amount, interest, profit or loss before and after interest."""
    pos = own * lev; fund = pos - own; intr = fund * rate / 100 * days / 365; gross = pos * move / 100; net = gross - intr
    r = run(MT, own=own, lev=str(lev), rate=rate, days=days, move=move)
    assert abs(r['head'] - net) < 1e-6
    return dict(pos=pos, fund=fund, intr=intr, gross=gross, net=net, rise=intr / pos * 100, ret=net / own * 100, fall=100 / lev, tool=r['tool'])


M_OWN, M_LEV, M_RATE, M_DAYS, M_MOVE = 100000, 2, 15, 30, 5
_m = mtfn(M_OWN, M_LEV, M_RATE, M_DAYS, M_MOVE)
_mt = dict(_m['tool'])
assert _mt['Interest for 30 days'] == inr(_m['intr']) and _mt['Position you can take'] == inr(_m['pos']) and _mt['Funded by the broker'] == inr(_m['fund'])
_flat = mtfn(M_OWN, M_LEV, M_RATE, M_DAYS, 0)
_year = mtfn(M_OWN, M_LEV, M_RATE, 365, 0)
_up3 = {l: mtfn(M_OWN, l, M_RATE, M_DAYS, M_MOVE) for l in (2, 3, 4)}

_hold_rows = [(f'{d} days' if d > 1 else '1 day', dict(own=M_OWN, lev='2', days=d)) for d in (7, 30, 60, 90, 180, 365)]
_rate_cols_m = [(E.pct(r), dict(rate=r)) for r in (10, 12, 15, 18)]
fn_int = lambda s, o: E.run(SPECS[s], o)['tool'][3][1]
fn_rise = lambda s, o: E.run(SPECS[s], o)['tool'][4][1]
fn_pos = lambda s, o: E.run(SPECS[s], o)['tool'][1][1]
_lev_rows = [(f'{l}x', dict(own=M_OWN, lev=str(l), rate=M_RATE)) for l in (2, 3, 4)]
_day_cols = [(f'{d} days', dict(days=d)) for d in (7, 30, 90, 365)]
_own_rows = [(inr(o), dict(own=o)) for o in (25000, 50000, 100000, 500000)]
_lev_cols = [(f'{l}x', dict(lev=str(l))) for l in (2, 3, 4)]

_moves = (-10, -5, -2, 0, 2, 5, 10)
_pl_rows = []; _ret_rows = []
for _p in _moves:
    _a = [mtfn(M_OWN, l, M_RATE, M_DAYS, _p) for l in (2, 3, 4)]
    _pl_rows.append([mv(_p), E.sinr(M_OWN * _p / 100)] + [E.sinr(x['net']) for x in _a])
    _ret_rows.append([mv(_p), E.spct(_p)] + [E.spct(x['ret']) for x in _a])
_fall_rows = []
for _l in (2, 3, 4):
    _x = mtfn(M_OWN, _l, M_RATE, M_DAYS, -10)
    _fall_rows.append([f'{_l}x', inr(_x['pos']), inr(_x['fund']), E.sinr(_x['net']), E.spct(_x['ret']), E.pct(_x['fall'])])
_days_rows = []
for _r in (1, 2, 5, 10):
    _row = [mv(_r)[1:]]
    for _l in (2, 3, 4):
        _d = math.floor(_r * 365 * _l / ((_l - 1) * M_RATE))
        _d = min(_d, 365)
        assert mtfn(M_OWN, _l, M_RATE, _d, 0)['rise'] <= _r + 1e-9
        _row.append(f'{_d} days' if _d < 365 else '365 days or more')
    _days_rows.append(_row)
_d_1pct_2x = math.floor(1 * 365 * 2 / ((2 - 1) * M_RATE))

PAGES[MT] = dict(
    title='MTF Calculator: Interest, Break-Even and P&L | Indiabulls',
    desc='Free MTF calculator: enter your own funds, 2x to 4x position size, interest rate and days to see the interest, the break-even rise and profit or loss.',
    h1='MTF Calculator', tail='Interest and Profit on Margin Trading',
    lead='Use this MTF calculator to see what a Margin Trading Facility trade could cost and earn: the position you can take, the interest on the funded part, the rise needed to cover it and your profit or loss after interest.',
    family=['mtf-calculator', 'brokerage-calculator', 'margin-calculator', 'stock-average-calculator'],
    more=['brokerage-calculator', 'margin-calculator', 'stock-average-calculator', 'simple-interest-calculator', 'compound-interest-calculator', 'cagr-calculator'],
    cta='Open a Demat account',
    note='Estimates only. Enter the interest rate your broker charges; the default is a starting value, not a quote. The result leaves out brokerage and other charges, the margin call that can come before the fall shown, and tax. MTF magnifies losses as well as gains. Trading carries a risk of loss.',
    sections=[
        dict(id='what-is', nav='What is an MTF calculator', h2='What Is an MTF Calculator?', blocks=[
            ('p', 'The Margin Trading Facility (MTF) lets you buy approved shares with part of the money lent by your broker, so you can take a bigger position than your own funds alone would allow. The broker charges interest on the amount it funds. An MTF calculator puts that into numbers: the size of the position, the interest for the days you hold it, and what a price move leaves you with after the interest.'),
            ('p', 'For example, with ' + inr(M_OWN) + ' of your own funds at ' + str(M_LEV) + 'x, you can take a position of ' + inr(_m['pos']) + '. The broker funds ' + inr(_m['fund']) + '. At a ' + E.pct(M_RATE) + ' a year interest rate over ' + str(M_DAYS) + ' days, the interest is <b>' + inr(_m['intr']) + '</b>. If the price rises ' + E.pct(M_MOVE) + ', the gain on the position is ' + inr(_m['gross']) + ' and <b>' + inr(_m['net']) + '</b> is left after interest, which is ' + E.spct(_m['ret']) + ' on your own money.'),
            ('p', 'If the price falls ' + E.pct(M_MOVE) + ' instead, the loss on the same position is ' + inr(_m['pos'] * M_MOVE / 100) + ' before interest, and ' + inr(_m['pos'] * M_MOVE / 100 + _m['intr']) + ' with it. The same leverage that makes the gain larger makes the loss larger.'),
            ('note', 'The ' + E.pct(M_RATE) + ' interest rate is a starting value to show the arithmetic. It is not a quote, and it is not any broker’s rate. Enter the rate your broker charges. This page does not suggest using MTF.')]),
        dict(id='how-mtf-works', nav='How MTF works', h2='How the Margin Trading Facility Works', blocks=[
            ('p', 'The details are set by the exchanges, the regulator and each broker, and they change, so check the current terms with your broker. In general:'),
            ('features', [('account_balance_wallet', 'You put in part of the money', 'You pay an upfront margin from your own funds. The broker funds the rest of the purchase, so your position is larger than your funds.'),
                          ('lock', 'The shares are held as security', 'The shares you buy are pledged to the broker until you repay the funded amount. You own the exposure, but you cannot freely sell or move them before settling.'),
                          ('calendar_month', 'Interest runs every day', 'Interest is charged on the funded amount for as long as the position stays open, whether the price is up or down. The longer you hold, the more it costs.'),
                          ('shield', 'Only approved securities', 'MTF is available for a list of approved shares, not for every stock. The list, and how much the broker will fund for each, are set by the broker and can change.'),
                          ('info', 'Margin calls and forced sales', 'If the price falls and your own money no longer covers the required margin, the broker can ask for more funds or sell the shares, sometimes at a loss.'),
                          ('schedule', 'Charges are extra', 'Brokerage, STT, exchange charges, stamp duty, GST, the DP charge on a sale and pledge charges are separate from the interest. The ' + lk('brokerage-calculator') + ' covers the trade charges.')])]),
        dict(id='how-to', nav='How to use it', h2='How to Use the MTF Calculator', blocks=[
            ('steps', [('Enter your own funds', 'The money you will put in yourself. This is the amount you stand to lose.'),
                       ('Choose the position size', '2x, 3x or 4x your own funds. A 3x position means your funds plus twice as much funded by the broker. The multiple your broker allows is its decision.'),
                       ('Enter the interest rate and the days', 'Use the yearly rate your broker charges and the number of days you expect to hold. The default 15% is only a starting value.'),
                       ('Try a price move', 'Enter a rise or a fall as a percentage and read the profit or loss after interest. Try both a gain and a loss.')]),
            ('p', 'The result shows the position, the funded amount, the interest, the rise needed just to cover the interest, the profit or loss before and after interest, and the return on your own funds.')]),
        dict(id='formula', nav='Formula and worked example', h2='MTF Formula and a Worked Example', blocks=[
            ('p', 'The interest is on the funded amount only, for the number of days held, on a 365-day year. Everything else follows from the position size:'),
            ('formula', 'Position = own funds × position size &nbsp;&nbsp;&nbsp; Funded amount = position − own funds'),
            ('formula', 'Interest = funded amount × yearly rate × days ÷ 365'),
            ('formula', 'Profit or loss after interest = position × price move − interest'),
            ('p', 'Worked out for ' + inr(M_OWN) + ' at ' + str(M_LEV) + 'x, ' + E.pct(M_RATE) + ' a year, ' + str(M_DAYS) + ' days and a ' + E.pct(M_MOVE) + ' rise:'),
            ('table', 'The MTF example, line by line', ['Line', 'Value'], [[a, b] for a, b in _m['tool']], False),
            ('p', 'The interest of ' + inr(_m['intr']) + ' is ' + inr(_m['fund']) + ' × ' + E.pct(M_RATE) + ' × ' + str(M_DAYS) + ' ÷ 365. Even if the price did not move at all, you would be down by that interest, so the position must rise ' + E.dec(_flat['rise'], 2) + '% just to cover it.'),
            ('note', 'The calculator counts every calendar day. Your broker may count days, charge a minimum or round differently, so check how interest is worked out on your statement.')]),
        dict(id='interest', nav='Interest by period and rate', h2='MTF Interest for Different Holding Periods and Rates', blocks=[
            ('p', 'Interest depends on how long you hold and the rate you are charged. The first table shows the interest on a funded amount of ' + inr(M_OWN) + ', which is ' + inr(M_OWN) + ' of your own funds at 2x. The rates are inputs to try; use the rate your broker charges.'),
            ('matrix', matrix(MT, _hold_rows, _rate_cols_m, fn_int, 'Days held', 'MTF interest on a funded amount of one lakh rupees, by days held and yearly rate')),
            ('p', 'Interest grows in a straight line with the days. A year costs ' + inr(_year['intr']) + ' on a funded ' + inr(_year['fund']) + ' at ' + E.pct(M_RATE) + ', which is the rate itself. A few days is cheap, but an MTF position held for months can pay a large part of the gain in interest.'),
            ('h3', 'The rise needed to cover the interest'),
            ('p', 'The interest is paid on the funded amount but the gain is earned on the whole position, so the rise needed is smaller than the rate. It is the interest divided by the position, and it depends on the position size:'),
            ('formula', 'Rise needed = (position size − 1) ÷ position size × yearly rate × days ÷ 365'),
            ('matrix', matrix(MT, _lev_rows, _day_cols, fn_rise, 'Position size', 'Rise needed just to cover the interest, at ' + E.pct(M_RATE) + ' a year, by position size and days held')),
            ('p', 'A larger position needs a larger rise, because more of it is funded. At 4x and ' + str(M_DAYS) + ' days the figure is ' + dict(mtfn(M_OWN, 4, M_RATE, M_DAYS, 0)['tool'])['Rise needed just to cover interest'] + '.')]),
        dict(id='hurdle', nav='How long you can hold', h2='How Long Before Interest Eats the Gain?', blocks=[
            ('p', 'If you expect a certain rise, interest sets a limit on how long the position can run before it has taken the whole gain. Solving the rise-needed formula for the days gives:'),
            ('formula', 'Days = rise × 365 × position size ÷ ( (position size − 1) × yearly rate )'),
            ('table', 'Days of MTF interest that use up a price rise, at ' + E.pct(M_RATE) + ' a year', ['Price rise', 'At 2x', 'At 3x', 'At 4x'], _days_rows, False),
            ('p', 'At ' + E.pct(M_RATE) + ' and 2x, a rise of 1% is used up by interest in about ' + str(_d_1pct_2x) + ' days. The days are whole days, rounded down. The table measures the cost of waiting, not a plan.'),
            ('note', 'A rise that arrives gradually pays interest while it builds. The longer a position is open, the more the interest matters.')]),
        dict(id='scenarios', nav='With and without MTF', h2='Profit and Loss With and Without MTF', blocks=[
            ('p', 'To see what leverage does, the table puts the same ' + inr(M_OWN) + ' of your own funds through different price moves: held in full with no MTF, and at 2x, 3x and 4x with ' + str(M_DAYS) + ' days of interest at ' + E.pct(M_RATE) + '. Both gains and losses are shown, before brokerage and other charges.'),
            ('table', 'Profit or loss on one lakh rupees of own funds, with and without MTF, for different price moves', ['Price move', 'No MTF', '2x MTF', '3x MTF', '4x MTF'], _pl_rows, False),
            ('p', 'The same results as a return on your own money:'),
            ('table', 'Return on own funds, with and without MTF, for different price moves', ['Price move', 'No MTF', '2x MTF', '3x MTF', '4x MTF'], _ret_rows, False),
            ('p', 'On a ' + E.pct(M_MOVE) + ' rise, 2x gives ' + E.sinr(_up3[2]['net']) + ' against ' + E.sinr(M_OWN * M_MOVE / 100) + ' with no MTF, and 4x gives ' + E.sinr(_up3[4]['net']) + '. On a 5% fall the same positions lose more by the same factor, and the interest is paid either way.'),
            ('note', 'Nobody knows which way the price will go. The table is arithmetic on assumed moves, not a forecast, and it does not say that MTF is better or worse than paying in full.')]),
        dict(id='risk', nav='The risks', h2='The Risks of MTF, Plainly', blocks=[
            ('p', 'Leverage multiplies a loss by the same amount it multiplies a gain. The table shows a 10% fall, with ' + str(M_DAYS) + ' days of interest at ' + E.pct(M_RATE) + ', and the fall that would use up your own funds.'),
            ('table', 'Loss on a 10 per cent fall and the fall that uses up your own funds, by position size', ['Position size', 'Position', 'Funded by the broker', 'Profit or loss after interest', 'Return on own funds', 'Fall that uses up your funds'], _fall_rows, False),
            ('p', 'The last column is 100 ÷ the position size. At 2x, a 50% fall uses up your funds; at 4x, a 25% fall does. It ignores interest and charges, and the margin call or forced sale usually comes well before it, at a smaller fall that your broker’s rules set.'),
            ('ul', ['<b>You can lose all your own funds.</b> A large enough fall, or a gap down overnight, can wipe out the money you put in.',
                    '<b>Interest is paid whatever the price does.</b> It is a cost on every day the position is open, including days when the price is falling.',
                    '<b>A margin call can force a sale at a loss.</b> If the price falls, you may be asked to add funds at short notice or the shares may be sold, and a later recovery does not return that loss.',
                    '<b>Approved lists and terms can change.</b> The shares allowed, the funding and the margin can be changed by the broker or the exchange, which can change your position.',
                    '<b>Nothing here promises a return.</b> No price move, and no return from MTF, is certain.']),
            ('note', 'MTF suits people who understand the risks and can afford to lose the money they put in. This page is arithmetic and gives no advice on whether to use it.')]),
        dict(id='size', nav='Position size by funds', h2='How Large a Position Your Funds Allow', blocks=[
            ('p', 'The position grows with your own funds and the multiple. The table shows the position size for different own funds. The multiple your broker will actually allow depends on the share and its margin rules.'),
            ('matrix', matrix(MT, _own_rows, _lev_cols, fn_pos, 'Your own funds', 'Position size for different own funds and position multiples')),
            ('p', 'A larger position is not a safer one. It means more money at risk for the same price move and more interest to pay.')]),
        dict(id='compare', nav='MTF vs paying in full', h2='MTF vs Paying in Full', blocks=[
            ('table', 'How an MTF purchase differs from paying in full for delivery', ['Point of difference', 'Paying in full', 'With MTF'],
             [['Money you put in', 'The whole cost of the shares', 'Part of the cost, as margin'],
              ['Interest', 'None', 'On the funded amount, every day'],
              ['Size of position for your funds', 'Your funds buy that much', 'A multiple of your funds'],
              ['Effect of a price fall', 'You lose what the shares lose', 'The loss is larger as a share of your funds'],
              ['If the price falls a lot', 'You can hold the shares', 'A margin call can force a sale'],
              ['Which shares', 'Any you can trade in delivery', 'Only the approved list'],
              ['Shares', 'Yours, free to sell or move', 'Pledged to the broker until you repay']], True),
            ('p', 'The brokerage and statutory charges apply in both cases. With MTF you also pay the interest and, on a sale, any pledge charges. Use the ' + lk('brokerage-calculator') + ' for the trade charges.')]),
        dict(id='mistakes', nav='Mistakes to avoid', h2='Common Mistakes When You Use an MTF Calculator', blocks=[
            ('ul', ['<b>Using the default rate.</b> The 15% is a starting value, not a quote. Enter what your broker charges.',
                    '<b>Looking at the gain only.</b> Always try a fall as well. The loss is magnified in the same way.',
                    '<b>Ignoring the holding period.</b> Interest grows every day. A gain that covers interest over a week may not over three months.',
                    '<b>Treating the 50%, 33% or 25% fall as the danger point.</b> A margin call usually comes sooner. Check your broker’s margin rules.',
                    '<b>Leaving out charges.</b> Brokerage, taxes and other charges come on top of the interest.',
                    '<b>Assuming any share qualifies.</b> Only approved shares can be bought with MTF.'])]),
        dict(id='leaves-out', nav='What it leaves out', h2='What the MTF Calculator Leaves Out', blocks=[
            ('ul', ['<b>Brokerage and other charges.</b> STT, exchange charges, stamp duty, GST, the DP charge and pledge charges are not included.',
                    '<b>The margin call.</b> The fall that uses up your funds is shown with no margin call. In practice a shortfall can force a sale at a smaller fall.',
                    '<b>Your broker’s terms.</b> The rate, the multiple, the approved shares, the minimum margin and how interest is counted are set by your broker.',
                    '<b>Tax.</b> Tax on the gain, and the treatment of the interest, are not worked out. Check the current rules.',
                    '<b>Price paths.</b> It applies one price move over the whole period. A real price rises and falls on the way.',
                    '<b>Dividends and corporate actions.</b> These are not included.'])]),
        dict(id='next', nav='Related calculators', h2='Calculators to Use With This One', blocks=[
            ('cards3', [('candlestick_chart', 'Trading costs', 'Work out the brokerage, STT and other charges on the trade with the ' + lk('brokerage-calculator') + '.'),
                        ('tune', 'Margin', 'For futures and sold options, see the margin and leverage with the ' + lk('margin-calculator') + '.'),
                        ('show_chart', 'Average cost', 'If you buy the same share more than once, the ' + lk('stock-average-calculator') + ' gives your average price.')])]),
    ],
    faqs=[
        ('What is MTF in the stock market?', 'The Margin Trading Facility lets you buy approved shares by paying part of the cost yourself while the broker funds the rest. The shares are pledged until you repay, and you pay interest on the funded amount for each day it is outstanding.'),
        ('How is MTF interest calculated?', 'Interest = funded amount × yearly rate × days ÷ 365. For ' + inr(M_OWN) + ' of your own funds at ' + str(M_LEV) + 'x, the funded amount is ' + inr(_m['fund']) + ', and at ' + E.pct(M_RATE) + ' for ' + str(M_DAYS) + ' days the interest is ' + inr(_m['intr']) + '. Your broker may count days differently.'),
        ('What do 2x, 3x and 4x position size mean?', 'The position is your own funds multiplied by the number. With ' + inr(M_OWN) + ', 2x is a ' + inr(M_OWN * 2) + ' position, 3x is ' + inr(M_OWN * 3) + ' and 4x is ' + inr(M_OWN * 4) + '. The multiple your broker allows depends on the share and the broker’s rules.'),
        ('How much must the price rise to cover MTF interest?', 'The interest divided by the position. For ' + str(M_LEV) + 'x at ' + E.pct(M_RATE) + ' for ' + str(M_DAYS) + ' days it is ' + E.dec(_flat['rise'], 2) + '% of the position. A longer hold or a higher position size raises it, and brokerage and other charges come on top.'),
        ('What happens if the price of an MTF share falls?', 'Your loss is on the whole position, not only your own part. If your own money no longer covers the required margin, the broker can ask for more funds or sell the shares, and a loss from that sale cannot be recovered when the price rises later.'),
        ('Can I lose more than my own funds in MTF?', 'It is possible. If the price falls fast, or opens sharply lower, and the shares are sold for less than you owe the broker, you must pay the difference. That is why the fall that uses up your funds is only a rough guide.'),
        ('At what fall are my own funds used up in MTF?', 'About 100 ÷ the position size, ignoring interest and charges: ' + E.pct(100 / 2) + ' at 2x, ' + E.pct(100 / 3) + ' at 3x and ' + E.pct(100 / 4) + ' at 4x. A margin call normally comes at a smaller fall, so the real point can be much nearer.'),
        ('Is MTF the same as intraday margin?', 'No. Intraday margin is for positions closed the same day. MTF funds a delivery purchase that you can hold for days or months, and it carries daily interest. The rules, the charges and the risks are different, so do not treat them alike.'),
        ('Which shares are available for MTF?', 'Only an approved list, which the exchanges and the broker decide and can change. Check the list and the funding allowed for each share on your broker’s platform. This calculator does not know them, so it works for any inputs.'),
        ('What interest rate should I enter in the MTF calculator?', 'The yearly rate your broker charges on MTF, found on its pricing or MTF page. The ' + E.pct(M_RATE) + ' that the calculator starts with is only a starting value to show the arithmetic, not a quote from any broker.'),
        ('Does the MTF calculator include brokerage and taxes?', 'No. It shows the interest and the profit or loss from the price move only. Brokerage, STT, exchange charges, stamp duty, GST, the DP charge and tax are extra. The ' + lk('brokerage-calculator') + ' works out the trade charges.'),
        ('How much does an MTF position cost if I hold it for a year?', 'On a funded amount of ' + inr(_year['fund']) + ' at ' + E.pct(M_RATE) + ', a year of interest is ' + inr(_year['intr']) + ', before any gain or loss and charges. Interest runs every day the position is open, so a long hold costs a lot more than a short one.'),
        ('Is MTF the same as a loan against shares?', 'No. In MTF the broker funds the purchase of the shares, which are pledged as security. In a loan against shares you pledge shares you already own to borrow money. The purpose, the rules and the costs differ, so check each product’s terms.'),
        ('Is MTF suitable for everyone?', 'No. It increases the amount of money at risk, adds daily interest and can force a sale if the price falls. People who use it should understand these risks and be able to bear a loss of the money they put in. This page gives no advice.'),
    ])
