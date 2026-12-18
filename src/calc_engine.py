#!/usr/bin/env python3
"""The arithmetic of the calculators, in one place, and the specs that describe each calculator's inputs and wording.

The page prints a first answer from these functions, so it reads with no script. The shared script (foundations/ds.js, initCalculator) repeats the same
arithmetic in the browser; tools/calcverify.py drives both with the same inputs and compares what they print. Change a formula here and in the script together.

Conventions (stated on every page, in its "how it is worked out" section):
  SIP, step-up SIP, SWP   annual return r is converted to a monthly rate i = (1 + r)^(1/12) - 1, so twelve months compound to exactly r. Each instalment is
                          invested at the start of its month; a withdrawal is taken at the end of its month, after that month's growth.
  Lumpsum, CAGR           yearly compounding.
  FD                      quarterly compounding (the usual bank convention): P (1 + r/4)^(4 t).
  RD                      each monthly deposit earns the quarterly-compounded rate for the months it stays in.
  PPF                     one deposit a year at the start of the year, interest compounded yearly.
  EMI                     reducing balance, i = r / 12, equal monthly instalments.
Money is rounded to the rupee for display only.
"""
import math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import render as R


def rnd(v): return math.floor(v + 0.5)
def inr(v): return '₹' + R.indian(rnd(v), 0)
from decimal import Decimal, ROUND_HALF_UP
def fx(x, d):
    """x to d decimals the way the script's toFixed does: an exact tie rounds up (Python's % rounds a tie to even)."""
    return str(Decimal(x).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
def pct(v): return fx(v, 2).rstrip('0').rstrip('.') + '%'
def yr(v): return '1 year' if v == 1 else f'{int(v)} years'
def age(v): return str(int(v))
def num(v): return R.indian(rnd(v), 0)
def days(v): return '1 day' if v == 1 else f'{int(v)} days'
def inr2(v):
    """₹ with paise, Indian grouping: ₹1,234.50 (a negative gets a minus sign, as the script's rupee2 does)."""
    a, b = fx(abs(v), 2).split('.')
    return ('−' if v < 0 and (int(a) or int(b)) else '') + '₹' + R.indian(int(a), 0) + '.' + b
def dec(v, d): return ('−' if v < 0 and float(fx(abs(v), d)) != 0 else '') + fx(abs(v), d)
def sinr(v):
    """Whole rupees with a minus sign for a loss: −₹1,234."""
    a = rnd(abs(v))
    return ('−' if v < 0 and a else '') + inr(abs(v))
def spct(v): return dec(v, 2) + '%'
def ym(m): return '60+ years' if m >= 720 else span(m)
FMT = {'inr': inr, 'pct': pct, 'yr': yr, 'age': age, 'num': num, 'days': days, 'inr2': inr2, 'sinr': sinr, 'spct': spct, 'ym': ym}


def _t(x): return fx(x, 2).rstrip('0').rstrip('.')


def _cr(v):
    """Crores for a big value: 4.26Cr, 16,700Cr, 1.67L Cr (a lakh crore), so a 40-year SIP at a high rate still fits the axis and a phone's table."""
    c = v / 1e7
    return _t(c / 1e5) + 'L Cr' if c >= 1e5 else '{:,}Cr'.format(int(round(c))) if c >= 1000 else _t(c) + 'Cr'


def compact(v):
    """₹56.01L, ₹4.26Cr, ₹25K: the chart's key values (the financials chart's L and Cr). The script's compact() does the same."""
    v = rnd(v)
    return '₹' + (_cr(v) if v >= 1e7 else _t(v / 1e5) + 'L' if v >= 1e5 else _t(v / 1e3) + 'K' if v >= 1e3 else str(v))


def axis(v):
    """A value on the chart's right-hand axis: 0, 25K, 2.5L, 1Cr."""
    return '0' if v == 0 else _cr(v) if v >= 1e7 else _t(v / 1e5) + 'L' if v >= 1e5 else _t(v / 1e3) + 'K' if v >= 1e3 else _t(v)


def nice(mx):
    """The financials chart's axis step: a quarter of the top, as 1, 2, 2.5 or 5 times a power of ten."""
    raw = (mx if mx > 0 else 1) / 4; p = 10 ** math.floor(math.log10(raw)); f = raw / p
    return (1 if f <= 1 else 2 if f <= 2 else 2.5 if f <= 2.5 else 5 if f <= 5 else 10) * p


def chart_idx(n):
    """Which years the chart draws: every year up to 8, then every 2nd, 3rd... so there are never more than eight columns (the bar chart's rule). The last year is always drawn."""
    step = -(-n // 8)
    return [k for k in range(n) if (k + 1) % step == 0 or k == n - 1]


def hint(v):
    """An amount in words under its box: ₹25 thousand, ₹1.5 lakh, ₹2 crore (nothing under a thousand). The script's hint() does the same."""
    if v >= 1e7: x, u = v / 1e7, 'crore'
    elif v >= 1e5: x, u = v / 1e5, 'lakh'
    elif v >= 1e3: x, u = v / 1e3, 'thousand'
    else: return ''
    return '₹' + fx(x, 2).rstrip('0').rstrip('.') + ' ' + u


def span(months):
    y, m = divmod(int(months), 12)
    return ' '.join(p for p in (f'{y} year' + ('s' if y != 1 else '') if y else '', f'{m} month' + ('s' if m != 1 else '') if m else '') if p) or 'under a month'


# ---------------------------------------------------------------- the formulas. Each returns head, parts (a, b), sum, rows (year, c1, c2, c3), bars (a, b) per year, x (extras for the wording)
def _grow(v):                                           # SIP and step-up SIP
    P, s, r, n = v['amt'], v.get('step', 0) / 100, v['rate'] / 100, int(v['yrs'])
    i = (1 + r) ** (1 / 12) - 1
    bal = inv = 0.0; rows = []
    for m in range(1, n * 12 + 1):
        c = P * (1 + s) ** ((m - 1) // 12)
        inv += c; bal = (bal + c) * (1 + i)
        if m % 12 == 0: rows.append((m // 12, inv, bal - inv, bal, inv, bal - inv))
    return dict(head=bal, parts=(inv, bal - inv), sum=None, rows=rows, x={})


def _lumpsum(v):
    P, r, n = v['amt'], v['rate'] / 100, int(v['yrs'])
    rows = [(y, P, P * (1 + r) ** y - P, P * (1 + r) ** y, P, P * (1 + r) ** y - P) for y in range(1, n + 1)]
    t = rows[-1][3]
    return dict(head=t, parts=(P, t - P), sum=None, rows=rows, x={})


def _fd(v):
    P, r, n = v['amt'], v['rate'] / 100, int(v['yrs'])
    val = lambda y: P * (1 + r / 4) ** (4 * y)
    rows = [(y, P, val(y) - P, val(y), P, val(y) - P) for y in range(1, n + 1)]
    return dict(head=val(n), parts=(P, val(n) - P), sum=None, rows=rows, x={})


def _rd(v):
    D, r, n = v['amt'], v['rate'] / 100, int(v['yrs'])
    g = (1 + r / 4) ** (1 / 3)
    bal = inv = 0.0; rows = []
    for m in range(1, n * 12 + 1):
        inv += D; bal = (bal + D) * g
        if m % 12 == 0: rows.append((m // 12, inv, bal - inv, bal, inv, bal - inv))
    return dict(head=bal, parts=(inv, bal - inv), sum=None, rows=rows, x={})


def _ppf(v):
    D, r, n = v['amt'], v['rate'] / 100, int(v['yrs'])
    bal = inv = 0.0; rows = []
    for y in range(1, n + 1):
        inv += D; bal = (bal + D) * (1 + r)
        rows.append((y, inv, bal - inv, bal, inv, bal - inv))
    return dict(head=bal, parts=(inv, bal - inv), sum=None, rows=rows, x={})


def _swp(v):
    C, W, r, n = v['amt'], v['w'], v['rate'] / 100, int(v['yrs'])
    i = (1 + r) ** (1 / 12) - 1
    bal, wd, out = C, 0.0, 0; rows = []
    for m in range(1, n * 12 + 1):
        bal *= 1 + i
        w = min(W, bal); bal -= w; wd += w
        if bal < 0.005 and not out: out = m
        if m % 12 == 0: rows.append((m // 12, wd, bal + wd - C, bal, wd, bal))
    return dict(head=bal, parts=(wd, bal), sum=C, rows=rows, x={'lasts': span(out), 'out': bool(out)})


def _emi(v):
    P, r, n = v['amt'], v['rate'] / 1200, int(v['yrs'])
    N = n * 12
    e = P / N if r == 0 else P * r * (1 + r) ** N / ((1 + r) ** N - 1)
    bal = P; rows = []; ps = ins = 0.0
    for m in range(1, N + 1):
        it = bal * r; pr = e - it; bal -= pr; ps += pr; ins += it
        if m % 12 == 0:
            rows.append((m // 12, ps, ins, max(bal, 0.0), ps, ins)); ps = ins = 0.0
    tot_i = e * N - P
    return dict(head=e, parts=(P, tot_i), sum=e * N, rows=rows, x={})


def _cagr(v):
    I, F, n = v['amt'], v['fin'], int(v['yrs'])
    c = (F / I) ** (1 / n) - 1
    rows = []
    for y in range(1, n + 1):
        val = I * (1 + c) ** y
        rows.append((y, I, abs(val - I), val, min(I, val), abs(val - I)))   # a loss is shown as a positive amount, in its own colour
    return dict(head=c * 100, parts=(min(I, F), abs(F - I)), sum=F, rows=rows, x={'gain': F - I, 'out': F < I, 'loss': F < I})


def _simple(v):
    P, r, n = v['amt'], v['rate'] / 100, int(v['yrs'])
    rows = [(y, P, P * r * y, P + P * r * y, P, P * r * y) for y in range(1, n + 1)]
    return dict(head=rows[-1][3], parts=(P, rows[-1][2]), sum=None, rows=rows, x={})


def _accum(sip, i, n):
    """A SIP of sip at the start of each month for n years at monthly rate i: the rows of the year table."""
    bal = inv = 0.0; rows = []
    for m in range(1, n * 12 + 1):
        inv += sip; bal = (bal + sip) * (1 + i)
        if m % 12 == 0: rows.append((m // 12, inv, bal - inv, bal, inv, bal - inv))
    return rows


def _goal(v):
    G, n, f, r = v['amt'], int(v['yrs']), v['infl'] / 100, v['rate'] / 100
    F = G * (1 + f) ** n; i = (1 + r) ** (1 / 12) - 1
    sip = F / (((1 + i) ** (n * 12) - 1) / i * (1 + i))
    rows = _accum(sip, i, n)
    return dict(head=sip, parts=(rows[-1][1], rows[-1][2]), sum=F, rows=rows, x={})


LIFE, POST = 85, 7   # the retirement calculator's stated assumptions: the plan runs to age 85 and the corpus earns 7% after retirement


def _retire(v):
    a, R_, E, f, r = int(v['age']), int(v['ret']), v['amt'], v['infl'] / 100, v['rate'] / 100
    n = max(R_ - a, 1); N = max(LIFE - R_, 1)
    e = E * (1 + f) ** n * 12                      # a year's spending, in the money of the year you retire
    g = (1 + POST / 100) / (1 + f) - 1             # what the corpus earns after prices rise
    corpus = e * N if abs(g) < 1e-9 else e * (1 - (1 + g) ** -N) / g * (1 + g)   # a spending that rises with prices, paid at the start of each year
    i = (1 + r) ** (1 / 12) - 1
    sip = corpus / (((1 + i) ** (n * 12) - 1) / i * (1 + i))
    rows = _accum(sip, i, n)
    return dict(head=corpus, parts=(rows[-1][1], rows[-1][2]), sum=sip, rows=rows, x={'mexp': inr(e / 12), 'span': str(N)})


def _infl(v):
    P, r, n = v['amt'], v['rate'] / 100, int(v['yrs'])
    rows = [(y, P, P * (1 + r) ** y - P, P * (1 + r) ** y, P, P * (1 + r) ** y - P) for y in range(1, n + 1)]
    return dict(head=rows[-1][3], parts=(P, rows[-1][2]), sum=P / (1 + r) ** n, rows=rows, x={})


EPS_CAP, EPS_SHARE = 15000, 0.0833   # the employer's 12% is split: 8.33% of a wage up to ₹15,000 goes to the pension scheme, the rest to the provident fund


def _epf(v):
    S, a, R_, inc, r = v['sal'], int(v['age']), int(v['ret']), v['inc'] / 100, v['rate'] / 100
    n = max(R_ - a, 1); bal = inv = 0.0; rows = []
    for y in range(n):
        sal = S * (1 + inc) ** y
        c = 0.12 * sal + (0.12 * sal - EPS_SHARE * min(sal, EPS_CAP)); run = bal; it = 0.0
        for m in range(12):
            run += c; it += run * r / 12            # interest on each month's closing balance, added at the year end
        inv += c * 12; bal = run + it
        rows.append((y + 1, inv, bal - inv, bal, inv, bal - inv))
    return dict(head=bal, parts=(inv, bal - inv), sum=None, rows=rows, x={})


NPS_AGE = 60   # the NPS calculator's stated assumption: contributions run to age 60


def _nps(v):
    P, a, r, p, q = v['amt'], int(v['age']), v['rate'] / 100, v['ann'] / 100, v['arate'] / 100
    n = max(NPS_AGE - a, 1); i = (1 + r) ** (1 / 12) - 1
    rows = _accum(P, i, n); corpus = rows[-1][3]
    return dict(head=corpus, parts=(rows[-1][1], rows[-1][2]), sum=corpus * p * q / 12, rows=rows, x={'lump': inr(corpus * (1 - p)), 'annc': inr(corpus * p)})


def _ssy(v):
    D, r, a = v['amt'], v['rate'] / 100, int(v['age'])
    bal = inv = 0.0; rows = []
    for y in range(1, 22):
        if y <= 15: inv += D; bal += D
        bal *= 1 + r
        rows.append((y, inv, bal - inv, bal, inv, bal - inv))
    return dict(head=bal, parts=(inv, bal - inv), sum=None, rows=rows, x={'mat': str(a + 21)})


# ---------------------------------------------------------------- the calculators that show a breakdown, not a donut and a chart. Each returns head, tool (label, value) rows, x (the wording's extras, already formatted)
def _erfcc(x):
    """Complementary error function, Numerical Recipes (relative error under 1.2e-7); the script has the same lines."""
    z = abs(x); t = 1 / (1 + 0.5 * z)
    r = t * math.exp(-z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))))
    return r if x >= 0 else 2 - r


def _ncdf(x): return 0.5 * _erfcc(-x / math.sqrt(2))


def _sp(la, a, lb, b, f=inr):
    """The two parts of a whole, for the card's composition bar: (label, amount as text, amount) for each. None when a part is below zero or both are nothing. The script (ds.js spl) does the same."""
    if a < 0 or b < 0 or a + b <= 0: return None
    return ((la, f(a), a), (lb, f(b), b))


def _gst(v):
    A, r, add = v['amt'], v['rate'] / 100, v['mode'] == 'add'
    net, tot = (A, A * (1 + r)) if add else (A / (1 + r), A)
    g = tot - net
    return dict(head=tot if add else net, parts=None, sum=None, rows=None, x=dict(hl='Amount including GST' if add else 'Amount before GST', out=not add, gst=inr2(g), half=inr2(g / 2), net=inr2(net), tot=inr2(tot)),
                split=_sp('Price before GST', net, 'GST', g, inr2), tool=[('Amount before GST', inr2(net)), ('CGST (central)', inr2(g / 2)), ('SGST or UTGST (state or territory)', inr2(g / 2)), ('Total GST', inr2(g)), ('Amount including GST', inr2(tot))])


def _hra(v):
    S, H, Rn, p = v['sal'] * 12, v['hra'] * 12, v['rent'] * 12, 0.5 if v['city'] == 'metro' else 0.4
    a, b, c = H, max(Rn - 0.1 * S, 0), p * S
    ex = min(a, b, c)
    return dict(head=ex, parts=None, sum=None, rows=None, x=dict(hl='Tax-exempt HRA in a year', mex=inr(ex / 12), taxable=inr(H - ex), pct='50%' if p == 0.5 else '40%'),
                split=_sp('Exempt HRA', ex, 'Taxable HRA', H - ex), tool=[('HRA you receive', inr(a)), ('Rent paid minus 10% of salary', inr(b)), ('50% of salary' if p == 0.5 else '40% of salary', inr(c)), ('Exempt HRA (the least of the three)', inr(ex)), ('Taxable HRA', inr(H - ex))])


def _avg(v):
    q1, p1, q2, p2 = v['q1'], v['p1'], v['q2'], v['p2']
    tq = q1 + q2; inv = q1 * p1 + q2 * p2; avg = inv / tq; ch = avg - p1
    return dict(head=avg, parts=None, sum=None, rows=None, x=dict(hl='New average price', chg=inr2(abs(ch)), dir='lower' if ch < 0 else 'higher' if ch > 0 else 'the same'),
                tool=[('Shares you hold now', num(q1)), ('Invested so far', inr(q1 * p1)), ('Cost of this purchase', inr(q2 * p2)), ('Total shares', num(tq)), ('Total invested', inr(inv)),
                      ('Change in your average price', ('−' if ch < 0 else '') + inr2(abs(ch)) + ' (' + dec(ch / p1 * 100, 2) + '%)')])


def _greeks(v):
    S, K, T, sg, r, call = v['spot'], v['strike'], v['days'] / 365, v['vol'] / 100, v['rate'] / 100, v['opt'] == 'call'
    rt = sg * math.sqrt(T); d1 = (math.log(S / K) + (r + sg * sg / 2) * T) / rt; d2 = d1 - rt
    pdf = math.exp(-d1 * d1 / 2) / math.sqrt(2 * math.pi); disc = K * math.exp(-r * T)
    if call:
        price = S * _ncdf(d1) - disc * _ncdf(d2); delta = _ncdf(d1); theta = (-S * pdf * sg / (2 * math.sqrt(T)) - r * disc * _ncdf(d2)) / 365; rho = T * disc * _ncdf(d2) / 100; intr = max(S - K, 0)
    else:
        price = disc * _ncdf(-d2) - S * _ncdf(-d1); delta = _ncdf(d1) - 1; theta = (-S * pdf * sg / (2 * math.sqrt(T)) + r * disc * _ncdf(-d2)) / 365; rho = -T * disc * _ncdf(-d2) / 100; intr = max(K - S, 0)
    gamma = pdf / (S * rt); vega = S * pdf * math.sqrt(T) / 100
    return dict(head=price, parts=None, sum=None, rows=None, x=dict(hl='Option price (premium)', side='call' if call else 'put', delta=dec(delta, 4), move=inr2(abs(delta))),
                split=_sp('Intrinsic value', intr, 'Time value', price - intr, inr2), tool=[('Delta', dec(delta, 4)), ('Gamma', dec(gamma, 6)), ('Theta (a day)', inr2(theta)), ('Vega (per 1% in volatility)', inr2(vega)), ('Rho (per 1% in the rate)', inr2(rho)),
                      ('Intrinsic value', inr2(intr)), ('Time value', inr2(price - intr))])


def _gratuity(v):
    S, n, d = v['sal'], int(v['yrs']), 26 if v['cov'] == 'act' else 30
    per = S * 15 / d; tot = per * n
    return dict(head=tot, parts=None, sum=None, rows=None, x=dict(hl='Gratuity you could receive', per=inr(per), days=str(d)),
                tool=[('Last drawn salary (basic + DA)', inr(S)), ('Years of service counted', str(n)), ('Gratuity for each year', inr(per)), ('Total gratuity', inr(tot))])


def _emi_of(P, i, n):
    return P / n if i == 0 else P * i * (1 + i) ** n / ((1 + i) ** n - 1)


def _flat(v):
    P, f, yrs = v['amt'], v['rate'] / 100, int(v['yrs'])
    n = yrs * 12; ti = P * f * yrs; emi = (P + ti) / n
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if _emi_of(P, mid, n) < emi: lo = mid
        else: hi = mid
    red = (lo + hi) / 2 * 12 * 100
    same = _emi_of(P, f / 12, n) * n - P
    return dict(head=red, parts=None, sum=None, rows=None, x=dict(hl='Equivalent reducing rate', emi=inr(emi), int=inr(ti), extra=inr(ti - same)),
                tool=[('Flat rate you were quoted', pct(f * 100)), ('Monthly EMI', inr(emi)), ('Total interest', inr(ti)), ('Total payment', inr(P + ti)), ('Interest at the same rate on a reducing balance', inr(same))])


def _slab(t, sl):
    tax = lo = 0.0
    for hi, r in sl:
        if t > lo: tax += (min(t, hi) - lo) * r
        lo = hi
    return tax


NEW_SLABS = [(400000, 0), (800000, .05), (1200000, .10), (1600000, .15), (2000000, .20), (2400000, .25), (1e18, .30)]
OLD_SLABS = {'u60': [(250000, 0), (500000, .05), (1000000, .20), (1e18, .30)], 's60': [(300000, 0), (500000, .05), (1000000, .20), (1e18, .30)], 's80': [(500000, 0), (1000000, .20), (1e18, .30)]}
SUR = [(5e6, .10), (1e7, .15), (2e7, .25), (5e7, .37)]   # surcharge on the tax once taxable income is above each limit (the new regime stops at 25%)


def _total_tax(t, sl, rebate_to, rebate, cap):
    """Tax with the rebate, the surcharge and its marginal relief, and 4% cess."""
    tax = _slab(t, sl)
    if t <= rebate_to: tax = max(tax - rebate, 0)
    elif rebate_to == 1200000: tax = min(tax, t - rebate_to)   # marginal relief just above the rebate limit
    def rate(x):
        r = 0.0
        for lim, q in SUR:
            if x > lim and q <= cap: r = q
        return r
    sur = tax * rate(t)
    for lim, q in SUR:
        if t > lim and q <= cap:
            at = _slab(lim, sl); at += at * rate(lim)
            if tax + sur > at + (t - lim): sur = max(at + (t - lim) - tax, 0)
    return (tax + sur) * 1.04


def tax_new(inc, salaried=True):
    """Total tax (with surcharge and 4% cess) under the new regime, FY 2026-27, for a resident individual. The page's content uses it for its tables."""
    return _total_tax(max(inc - (75000 if salaried else 0), 0), NEW_SLABS, 1200000, 60000, .25)


def tax_old(inc, ded=0, salaried=True, age='u60'):
    """The same under the old regime with ded of deductions; age is 'u60', 's60' (60 to 79) or 's80'."""
    return _total_tax(max(inc - (50000 if salaried else 0) - ded, 0), OLD_SLABS[age], 500000, 12500, .37)


def _surch(net, spec, total, spec_inc, sl, cap, vt=0):
    """The surcharge on the tax on ordinary income (net), on the capital gains taxed at special rates (spec, whose surcharge stops at 15%) and on digital assets income (vt, full rate), with marginal relief at each limit."""
    def rate(x):
        r = 0.0
        for lim, q in SUR:
            if x > lim and q <= cap: r = q
        return r
    r = rate(total); sur = (net + vt) * r + spec * min(r, .15)
    for lim, q in SUR:
        if total > lim and q <= cap:
            rl = rate(lim); at = _slab(max(lim - spec_inc, 0), sl) * (1 + rl) + vt * (1 + rl) + spec * (1 + min(rl, .15))
            if net + vt + spec + sur > at + (total - lim): sur = max(at + (total - lim) - net - vt - spec, 0)
    return sur


def _regime(t, st, lt, vda, sl, ex, r_to, r_amt, cap):
    """One regime's tax. t: taxable ordinary income; st and lt: short-term and long-term gains on shares and equity funds (taxed at 20% and at 12.5% above 1,25,000, not eligible for the rebate); vda: income from digital assets (a flat 30%, no deduction, no rebate); ex: the basic exemption (unused exemption is set against the gains)."""
    ltx = max(lt - 125000, 0); gtot = st + ltx
    short = max(ex - t, 0); a = min(st, short); st_t = st - a; lt_t = max(ltx - (short - a), 0)
    stax = _slab(t, sl); spec = st_t * .20 + lt_t * .125; vt = vda * .30; total = t + gtot + vda
    reb = 0.0
    if total <= r_to: reb = min(stax, r_amt)
    elif r_to == 1200000 and gtot == 0 and vda == 0: reb = max(stax - (total - r_to), 0)   # marginal relief just above the new regime's rebate limit
    net = stax - reb
    sur = _surch(net, spec, total, gtot + vda, sl, cap, vt)
    cess = (net + vt + spec + sur) * .04
    return dict(t=t, tt=total, stax=stax, reb=reb, gx=spec + vt, spec=spec, sur=sur, cess=cess, tot=net + vt + spec + sur + cess)


def _tax(v):
    """The advanced income tax calculator: a resident individual, both regimes side by side. Ordinary income is salary or business income, rent (after the 30% deduction and the loan interest) and other income; equity gains and digital assets income are taxed at their own rates."""
    sal = v['who'] == 'sal'; ag = v['age']; senior = ag != 'u60'; inc = v['inc']; bas = v['basic']
    hp = v['rent'] * 0.7 - v['hlo']                                  # rented-out property: rent less the 30% deduction less the loan interest
    extra = min(max(-hp, 0), 200000 - min(v['hl'], 200000))          # old regime only: a loss sets off against other income, with the self-occupied interest within one limit of ₹2 lakh
    base = inc + v['oth'] + v['sav']; gross_n = base + max(hp, 0); gross_o = base + max(hp, 0) - extra
    d = (min(v['d80c'], 150000) + min(v['nps1b'], 50000) + min(v['med'], 50000 if senior else 25000) + min(v['medp'], 50000 if v['par'] == 's60' else 25000)
         + min(v['hl'], 200000) + v['edu'] + v['hra'] + v['ded'] + min(v['sav'], 50000 if senior else 10000))
    sdn = min(75000, inc) if sal else 0; sdo = min(50000, inc) if sal else 0
    n = _regime(max(gross_n - sdn - min(v['empnps'], 0.14 * bas), 0), v['stcg'], v['ltcg'], v['vda'], NEW_SLABS, 400000, 1200000, 60000, .25)
    o = _regime(max(gross_o - sdo - min(v['empnps'], 0.10 * bas) - d, 0), v['stcg'], v['ltcg'], v['vda'], OLD_SLABS[ag], {'u60': 250000, 's60': 300000, 's80': 500000}[ag], 500000, 12500, .37)
    new_better = n['tot'] <= o['tot']; best = min(n['tot'], o['tot']); diff = abs(n['tot'] - o['tot'])
    ti_n = gross_n + v['stcg'] + v['ltcg'] + v['vda']; ti_o = gross_o + v['stcg'] + v['ltcg'] + v['vda']; allinc = ti_n if new_better else ti_o
    paid = v['paid']; bal = best - paid
    ptxt = ('' if paid <= 0 else ' The ' + inr(paid) + ' already paid covers it.' if bal == 0 else ' After the ' + inr(paid) + ' already paid you still owe ' + inr(bal) + '.' if bal > 0
            else ' After the ' + inr(paid) + ' already paid you are due a refund of ' + inr(-bal) + '.')
    def blk(ti, r): return [('Total income', inr(ti)), ('Deductions and exemptions', inr(ti - r['tt'])), ('Taxable income', inr(r['tt'])), ('Tax at slab rates', inr(r['stax'])), ('Rebate', sinr(-r['reb'])),
                            ('Tax on gains and digital assets', inr(r['gx'])), ('Surcharge', inr(r['sur'])), ('Health and education cess', inr(r['cess'])), ('Total tax', inr(r['tot']))]
    mx = max(n['tot'], o['tot']); same = inr(n['tot']) == inr(o['tot'])
    cap = lambda mine, other: 'Same tax' if same else 'Saves ' + inr(diff) if mine < other else inr(diff) + ' more'
    bars = lambda ti, r: [100.0, (ti - r['tt']) / ti * 100, r['tt'] / ti * 100]   # total income, deductions and exemptions, taxable income: each as a share of the total income
    viz = dict(cmp=[(inr(n['tot']), cap(n['tot'], o['tot']), n['tot'] / mx * 100 if mx else 0.0), (inr(o['tot']), cap(o['tot'], n['tot']), o['tot'] / mx * 100 if mx else 0.0)], bars=[bars(ti_n, n), bars(ti_o, o)])
    return dict(head=best, parts=None, sum=None, rows=None, pane=0 if new_better else 1, viz=viz,
                x=dict(hl='Your tax under the ' + ('new' if new_better else 'old') + ' regime', tn=inr(n['tot']), to=inr(o['tot']), better='new' if new_better else 'old', diff=inr(diff), ptxt=ptxt, ded=inr(d)),
                split=None,
                tool=[('Better regime', 'New regime' if new_better else 'Old regime'), ('Tax saved by the better regime', inr(diff))] + blk(ti_n, n) + blk(ti_o, o)
                     + [('Tax already paid (TDS and advance tax)', inr(paid)), ('Tax still to pay' if bal >= 0 else 'Refund due', inr(abs(bal))), ('Share of your income paid as tax', dec(best / allinc * 100, 2) + '%'), ('Tax a month, better regime', inr(best / 12))])


# ---------------------------------------------------------------- more breakdown calculators (investing, savings, tax, trading). The script repeats each in foundations/ds.js (T).
def _solve(f, lo, hi, n=200):
    """The x between lo and hi where the rising function f crosses zero: bisection, 200 halvings (the script does the same)."""
    for _ in range(n):
        mid = (lo + hi) / 2
        if f(mid) < 0: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def _fvsip(A, i, n):
    """Value of n monthly instalments of A paid at the start of each month at monthly rate i."""
    return A * n if abs(i) < 1e-12 else A * ((1 + i) ** n - 1) / i * (1 + i)


def _roi(v):
    I, F, n = v['amt'], v['fin'], int(v['yrs'])
    roi = (F - I) / I * 100; cagr = ((F / I) ** (1 / n) - 1) * 100
    return dict(head=roi, parts=None, sum=None, rows=None,
                x=dict(hl='Return on investment', gl='gain' if F >= I else 'loss', pabs=inr(abs(F - I)), cagr=spct(cagr)),
                split=(_sp('Amount invested', I, 'Gain', F - I) if F >= I else _sp('Value left', F, 'Loss', I - F)), loss=F < I, tool=[('Amount invested', inr(I)), ('Final value', inr(F)), ('Profit or loss', sinr(F - I)), ('Return on investment (ROI)', spct(roi)), ('Annualised return (CAGR)', spct(cagr))])


def _mfret(v):
    A, n, V = v['amt'], int(v['yrs']), v['val']
    if v['mode'] == 'sip':
        inv = A * 12 * n; N = 12 * n
        i = _solve(lambda x: _fvsip(A, x, N) - V, -0.5, 1)
        ann = ((1 + i) ** 12 - 1) * 100; hl = 'Annualised return (XIRR)'; what = 'a monthly SIP of'
    else:
        inv = A; ann = ((V / A) ** (1 / n) - 1) * 100; hl = 'Annualised return (CAGR)'; what = 'a one-time investment of'
    ab = (V - inv) / inv * 100
    return dict(head=ann, parts=None, sum=None, rows=None, x=dict(hl=hl, what=what, inv=inr(inv), gain=sinr(V - inv), ab=spct(ab)),
                split=(_sp('Amount invested', inv, 'Gain', V - inv) if V >= inv else _sp('Value left', V, 'Loss', inv - V)), loss=V < inv, tool=[('Amount invested', inr(inv)), ('Current value', inr(V)), ('Gain or loss', sinr(V - inv)), ('Absolute return', spct(ab)), (hl, spct(ann))])


def _xirr(v):
    A1, A2, T, V = v['a1'], v['a2'], int(v['days']), v['val']
    d2 = min(int(v['d2']), T - 1)
    r = _solve(lambda x: A1 * (1 + x) ** (T / 365) + A2 * (1 + x) ** ((T - d2) / 365) - V, -0.999, 50)
    inv = A1 + A2; ab = (V - inv) / inv * 100
    return dict(head=r * 100, parts=None, sum=None, rows=None, x=dict(hl='Annualised return (XIRR)', d2=days(d2), inv=inr(inv), gain=sinr(V - inv), ab=spct(ab)),
                split=(_sp('Total invested', inv, 'Gain', V - inv) if V >= inv else _sp('Value left', V, 'Loss', inv - V)), loss=V < inv, tool=[('Total invested', inr(inv)), ('Value at the end', inr(V)), ('Gain or loss', sinr(V - inv)), ('Absolute return', spct(ab)), ('Annualised return (XIRR)', spct(r * 100)), ('Period', days(T))])


def _irr(v):
    O, C, n, S, h = v['out'], v['cf'], int(v['yrs']), v['exit'], v['hur'] / 100
    def pv(r): return (C * n if abs(r) < 1e-12 else C * (1 - (1 + r) ** -n) / r) + S / (1 + r) ** n
    r = _solve(lambda x: O - pv(x), -0.99, 10)
    npv = pv(h) - O
    pay = dec(O / C, 1) + ' years' if C > 0 and C * n >= O else 'Not within the period'
    return dict(head=r * 100, parts=None, sum=None, rows=None, x=dict(hl='Internal rate of return (IRR)', back=inr(C * n + S), npv=sinr(npv), pay=pay),
                split=(_sp('Money you put in', O, 'Gain', C * n + S - O) if C * n + S >= O else _sp('Cash back', C * n + S, 'Shortfall', O - C * n - S)), loss=C * n + S < O, tool=[('Money you put in', inr(O)), ('Cash you get each year', inr(C)), ('Value at the end', inr(S)), ('Total cash back', inr(C * n + S)), ('Internal rate of return (IRR)', spct(r * 100)),
                      ('Net present value at ' + pct(h * 100), sinr(npv)), ('Payback period', pay)])


def _fv(v):
    P, M, r, n, m = v['pv'], v['add'], v['rate'] / 100, int(v['yrs']), int(v['comp'])
    g = (1 + r / m) ** (m * n); im = (1 + r / m) ** (m / 12) - 1
    fv = P * g + (M * 12 * n if abs(im) < 1e-12 else M * ((1 + im) ** (12 * n) - 1) / im)
    put = P + M * 12 * n
    return dict(head=fv, parts=None, sum=None, rows=None, x=dict(hl='Future value', put=inr(put), growth=inr(fv - put), cn={1: 'yearly', 4: 'quarterly', 12: 'monthly'}[m]),
                split=_sp('Total you put in', put, 'Growth', fv - put), tool=[('Starting amount', inr(P)), ('Added every month', inr(M)), ('Total you put in', inr(put)), ('Growth', inr(fv - put)), ('Future value', inr(fv))])


def _elss(v):
    A, sl, r, n = v['amt'], int(v['slab']), v['rate'] / 100, int(v['yrs'])
    claim = min(A, 150000); save = claim * sl / 100 * 1.04
    corpus = A * ((1 + r) ** n - 1) / r * (1 + r); put = A * n
    return dict(head=save, parts=None, sum=None, rows=None, x=dict(hl='Tax saved in a year', corpus=inr(corpus), saved=inr(save * n), claim=inr(claim), sl=str(sl) + '%'),
                split=_sp('Total invested', put, 'Growth', corpus - put), tool=[('You invest in a year', inr(A)), ('Deduction you can claim', inr(claim)), ('Tax saved in a year (with cess)', inr(save)), ('Tax saved over ' + yr(n), inr(save * n)),
                      ('Total invested', inr(put)), ('Value after ' + yr(n), inr(corpus))])


def _salary(v):
    C, b, new, pf = v['ctc'], int(v['basic']) / 100, v['reg'] == 'new', v['pf']
    basic = C * b
    epf = 0.12 * (basic if pf == 'full' else min(basic, 180000))
    gross = C - epf; PT = 2400
    tax = tax_new(gross, True) if new else tax_old(gross, min(epf, 150000) + PT, True, 'u60')
    net = gross - epf - PT - tax
    return dict(head=net / 12, parts=None, sum=None, rows=None, x=dict(hl='Monthly in-hand salary', yr=inr(net), tax=inr(tax), mtax=inr(tax / 12), rg='new' if new else 'old'),
                split=_sp('In hand', net, 'PF, tax and deductions', C - net), tool=[('Annual CTC', inr(C)), ('Gross salary (CTC less employer PF)', inr(gross)), ('Your PF contribution', inr(epf)), ('Professional tax (assumed)', inr(PT)),
                      ('Income tax (with cess)', inr(tax)), ('In hand in a year', inr(net))])


def _tds(v):
    A, rt = v['amt'], v['rate']
    eff = rt if v['pan'] == 'yes' else max(rt, 20)
    t = A * eff / 100
    return dict(head=t, parts=None, sum=None, rows=None, x=dict(hl='TDS to deduct', eff=pct(eff), net=inr2(A - t), pan='' if v['pan'] == 'yes' else ' With no PAN the higher rate of 20% applies.'),
                split=_sp('You receive', A - t, 'TDS', t, inr2), tool=[('Payment', inr2(A)), ('TDS rate applied', pct(eff)), ('TDS to deduct', inr2(t)), ('Amount received after TDS', inr2(A - t))])


def _mtf(v):
    own, lev, r, d, mv = v['own'], int(v['lev']), v['rate'] / 100, int(v['days']), v['move'] / 100
    pos = own * lev; fund = pos - own; intr = fund * r * d / 365; gross = pos * mv; net = gross - intr
    return dict(head=net, parts=None, sum=None, rows=None, x=dict(hl='Profit or loss after interest', pos=inr(pos), intr=inr(intr), ret=spct(net / own * 100)),
                split=_sp('Your own funds', own, 'Funded by the broker', fund), loss=net < 0, tool=[('Your own funds', inr(own)), ('Position you can take', inr(pos)), ('Funded by the broker', inr(fund)), ('Interest for ' + days(d), inr(intr)),
                      ('Rise needed just to cover interest', spct(intr / pos * 100)), ('Profit or loss before charges', sinr(gross)), ('Profit or loss after interest', sinr(net)),
                      ('Return on your own funds', spct(net / own * 100)), ('A fall of about this much uses up your funds', pct(100 / lev))])


def _fire(v):
    a, ex, c0, ms, ret, inf, wr = int(v['age']), v['exp'], v['bal'], v['sav'], v['ret'] / 100, v['infl'] / 100, v['wr'] / 100
    im = (1 + ret) ** (1 / 12) - 1
    tgt = lambda k: ex * 12 * (1 + inf) ** (k / 12) / wr
    c = c0; hit = None
    if c >= tgt(0): hit = 0
    else:
        for k in range(1, 721):
            c = (c + ms) * (1 + im)
            if c >= tgt(k): hit = k; break
    mo = hit if hit is not None else 720
    when = '60+ years' if hit is None else span(mo)
    return dict(head=mo, parts=None, sum=None, rows=None, x=dict(hl='Time to financial independence', out=hit is None, when=when, now=inr(ex * 12 / wr), then=inr(tgt(mo)), agetxt=' (age ' + str(a + mo // 12) + ')' if hit is not None else ''),
                tool=[('Your target in today’s money', inr(ex * 12 / wr)), ('The target when you get there', inr(tgt(mo)) if hit is not None else 'Not within 60 years'), ('Time to get there', when),
                      ('Your age then', str(a + mo // 12) if hit is not None else 'Not within 60 years'), ('Savings today', inr(c0)), ('You save every month', inr(ms))])


def _scss(v):
    P, r, yrs = v['amt'], v['rate'] / 100, int(v['term'])
    q = P * r / 4; tot = q * 4 * yrs
    return dict(head=q, parts=None, sum=None, rows=None, x=dict(hl='Interest paid every quarter', year=inr(q * 4), tot=inr(tot), yrs=yr(yrs)),
                split=_sp('Your deposit', P, 'Interest over ' + yr(yrs), tot), tool=[('Your deposit', inr(P)), ('Interest paid every quarter', inr(q)), ('Interest in a year', inr(q * 4)), ('Interest over ' + yr(yrs), inr(tot)), ('Deposit back plus interest', inr(P + tot))])


def _mis(v):
    P, r = v['amt'], v['rate'] / 100
    m = P * r / 12
    return dict(head=m, parts=None, sum=None, rows=None, x=dict(hl='Monthly income', year=inr(m * 12), tot=inr(m * 60)),
                split=_sp('Your deposit', P, 'Income over 5 years', m * 60), tool=[('Your deposit', inr(P)), ('Income every month', inr(m)), ('Income in a year', inr(m * 12)), ('Income over 5 years', inr(m * 60)), ('Deposit back plus income', inr(P + m * 60))])


_BR = {'eqd': (0.1, 0.1, 0.00307, 0.015, 10), 'eqi': (0, 0.025, 0.00307, 0.003, 10), 'fut': (0, 0.05, 0.00183, 0.002, 10), 'opt': (0, 0.15, 0.03553, 0.003, 10),
       'cfut': (0, 0, 0.0004, 0.0001, 10), 'copt': (0, 0, 0.0331, 0.0001, 10), 'mfut': (0, 0.01, 0.0021, 0.002, 5), 'mopt': (0, 0.05, 0.0418, 0.003, 5)}   # STT or CTT on buy and on sell, exchange charge, stamp duty (per cent of the value) and SEBI charge (rupees per crore): the figures on /pricing
_SEGN = {'eqd': 'equity delivery', 'eqi': 'equity intraday', 'fut': 'futures', 'opt': 'options', 'cfut': 'currency futures', 'copt': 'currency options', 'mfut': 'commodity futures', 'mopt': 'commodity options'}


def _brokerage(v):
    q, pb, ps, sg = int(v['qty']), v['buy'], v['sell'], v['seg']
    sb, ss, tx, st, se = _BR[sg]
    bv, sv = q * pb, q * ps; t = bv + sv
    brok = min(11, 0.025 * bv) + min(11, 0.025 * sv)
    stt = bv * sb / 100 + sv * ss / 100
    txn = t * tx / 100; sebi = t * se / 1e7
    gst = 0.18 * (brok + txn + sebi); stamp = bv * st / 100
    dp = 20 * 1.18 if sg == 'eqd' else 0
    total = brok + stt + txn + sebi + gst + stamp + dp
    gross = sv - bv; net = gross - total
    return dict(head=net, parts=None, sum=None, rows=None, x=dict(hl='Profit or loss after all charges', sn=_SEGN[sg], q=num(q), total=inr2(total), gross=inr2(gross)),
                split=(_sp('Profit kept', net, 'Charges', total, inr2) if gross > 0 and net > 0 else None), loss=net < 0, tool=[('Turnover (buy plus sell)', inr2(t)), ('Brokerage', inr2(brok)), ('STT / CTT', inr2(stt)), ('Exchange transaction charges', inr2(txn)), ('GST', inr2(gst)),
                      ('SEBI charges', inr2(sebi)), ('Stamp duty', inr2(stamp)), ('DP charge on the sale', inr2(dp)), ('Total charges', inr2(total)),
                      ('Profit or loss before charges', inr2(gross)), ('Break-even move for each unit', inr2(total / q))])


def _margin(v):
    mode, p, lot, lots, m = v['mode'], v['price'], int(v['lot']), int(v['lots']), v['mp']
    q = lot * lots; cv = p * q
    buy = mode == 'buy'
    mg = cv if buy else cv * m / 100
    lev = cv / mg
    return dict(head=mg, parts=None, sum=None, rows=None,
                x=dict(hl='Premium to pay' if buy else 'Margin required', q=num(q), cv=inr2(cv), lev=dec(lev, 2) + 'x', one=inr2(cv * 0.01),
                       line=('Buying an option costs the full premium and nothing more up front: ' if buy else 'The margin for this position is about ')),
                split=_sp('Your margin', mg, 'Rest of the contract value', cv - mg, inr2), tool=[('Quantity', num(q)), ('Contract value' if not buy else 'Premium value', inr2(cv)), ('Premium to pay' if buy else 'Margin required', inr2(mg)),
                      ('Leverage', dec(lev, 2) + 'x'), ('Gain or loss on a 1% move', inr2(cv * 0.01)), ('Margin as a share of the value', pct(mg / cv * 100))])


def _optval(v):
    """An option's price by Black-Scholes (the Greeks calculator's price), split into intrinsic and time value, with the break-even at expiry and the model's chance of finishing in the money."""
    S, K, T, sg, r, call = v['spot'], v['strike'], v['days'] / 365, v['vol'] / 100, v['rate'] / 100, v['opt'] == 'call'
    rt = sg * math.sqrt(T); d1 = (math.log(S / K) + (r + sg * sg / 2) * T) / rt; d2 = d1 - rt; disc = K * math.exp(-r * T)
    if call: price = S * _ncdf(d1) - disc * _ncdf(d2); intr = max(S - K, 0); itm = _ncdf(d2); be = K + price
    else: price = disc * _ncdf(-d2) - S * _ncdf(-d1); intr = max(K - S, 0); itm = _ncdf(-d2); be = K - price
    tv = price - intr
    mny = 'In the money' if intr > 0 else 'At the money' if S == K else 'Out of the money'
    return dict(head=price, parts=None, sum=None, rows=None, x=dict(hl='Option price (premium)', side='call' if call else 'put', intr=inr2(intr), tv=inr2(tv), be=inr2(be), prob=pct(itm * 100), mny=mny),
                split=_sp('Intrinsic value', intr, 'Time value', tv, inr2),
                tool=[('Option price (premium)', inr2(price)), ('Intrinsic value', inr2(intr)), ('Time value', inr2(tv)), ('Break-even at expiry', inr2(be)),
                      ('Model chance of finishing in the money', pct(itm * 100)), ('Moneyness', mny), ('Premium as a share of the spot price', pct(price / S * 100))])


def _possize(v):
    """How many units to take so that the stop-loss costs the risk chosen: money at risk / risk per unit, rounded down."""
    cap, rk, en, st, rr, long = v['cap'], v['risk'], v['entry'], v['stop'], v['rr'], v['dir'] == 'long'
    rm = cap * rk / 100; dist = max(abs(en - st), 0.05)
    q = math.floor(rm / dist + 1e-9)
    pos = q * en; loss = q * dist
    tgt = max(en + rr * dist if long else en - rr * dist, 0); rew = q * abs(tgt - en)
    ok = st < en if long else st > en
    return dict(head=q, parts=None, sum=None, rows=None,
                x=dict(hl='Units you can take', out=not ok, rm=inr2(rm), dist=inr2(dist), pos=inr2(pos), loss=inr2(loss), rew=inr2(rew), tgt=inr2(tgt), dirw='buy' if long else 'sell', wd='below' if long else 'above',
                       over=' That is more than your capital, so it needs margin or a smaller risk.' if pos > cap else ''),
                split=_sp('Loss at the stop', loss, 'Profit at the target', rew, inr2),
                tool=[('Money at risk', inr2(rm)), ('Risk per unit (entry to stop)', inr2(dist)), ('Units you can take', num(q)), ('Position value', inr2(pos)), ('Position as a share of your capital', pct(pos / cap * 100)),
                      ('Target price', inr2(tgt)), ('Loss if the stop is hit', inr2(loss)), ('Profit at the target', inr2(rew))])


COST = {'optval', 'emi', 'infl', 'gst', 'hra', 'tax', 'salary', 'tds', 'mtf', 'margin', 'brokerage', 'greeks'}   # the second part is a cost: orange
PL = {'cagr', 'roi', 'mfret', 'xirr', 'irr', 'mtf', 'brokerage'}   # the answer is a profit or a loss: green, or orange when below zero
TOOLS = {'gst': _gst, 'hra': _hra, 'avg': _avg, 'greeks': _greeks, 'gratuity': _gratuity, 'flat': _flat, 'tax': _tax, 'roi': _roi, 'mfret': _mfret, 'xirr': _xirr, 'irr': _irr, 'fv': _fv,
         'elss': _elss, 'salary': _salary, 'tds': _tds, 'mtf': _mtf, 'fire': _fire, 'scss': _scss, 'mis': _mis, 'brokerage': _brokerage, 'margin': _margin, 'optval': _optval, 'possize': _possize}


KINDS = {**TOOLS, 'simple': _simple, 'goal': _goal, 'retire': _retire, 'infl': _infl, 'epf': _epf, 'nps': _nps, 'ssy': _ssy, 'grow': _grow, 'lumpsum': _lumpsum, 'fd': _fd, 'rd': _rd, 'ppf': _ppf, 'swp': _swp, 'emi': _emi, 'cagr': _cagr}


def run(spec, vals):
    """vals: {input key: number}. Values are clamped to the input's range, as the script does."""
    v = {}
    for i in spec['inputs']:
        x = vals.get(i['k'], i['val'])
        if i.get('t') == 'seg': v[i['k']] = x if x in [o[0] for o in i['opts']] else i['val']   # a choice, not a number
        else: v[i['k']] = min(i['max'], max(i['min'], x))
    res = KINDS[spec['kind']](v)
    res['v'] = v
    return res


def words(spec, res):
    """The variables of the wording templates, formatted. The same names and formats are used by the script."""
    v = res['v']; a, b = res['parts'] if res['parts'] else (0, 0)
    w = {i['k']: FMT[i['f']](v[i['k']]) for i in spec['inputs'] if i.get('t') != 'seg'}
    w.update(head=FMT[spec['hf']](res['head']), a=inr(a), b=inr(b), tot=inr(a + b), sum=inr(res['sum']) if res['sum'] is not None else '')
    w.update(res['x'])
    return w


def fill(t, w): return re.sub(r'\{(\w+)\}', lambda m: str(w.get(m.group(1), '')), t)


def share(res):
    a, b = res['parts']
    return b / (a + b) * 100 if a + b else 0.0


# ---------------------------------------------------------------- the specs
def _g(grp, i):
    """Puts an input in a group (a fold in the card's inputs). Only the main amount keeps a slider: the others are typed (a number box, no track), as a rent or a deduction is."""
    i['grp'] = grp
    if i.get('t') != 'seg' and i['k'] != 'inc': i['box'] = True
    return i


def _in(k, label, lo, hi, step, val, f, pre=None, suf=None, ends=None):
    return dict(k=k, label=label, min=lo, max=hi, step=step, val=val, f=f, pre=pre, suf=suf, ends=ends)


AMT = lambda label, lo, hi, step, val: _in('amt', label, lo, hi, step, val, 'inr', pre='₹')
RATE = lambda lo, hi, val, step=0.5, label='Expected return rate (p.a.)': _in('rate', label, lo, hi, step, val, 'pct', suf='%')
SEG = lambda k, label, opts, val: dict(k=k, label=label, t='seg', opts=opts, val=val)
YRS = lambda lo, hi, val, label='Time period': _in('yrs', label, lo, hi, 1, val, 'yr', suf='Yr')

SPECS = {
    'sip-calculator': dict(
        kind='grow', name='SIP Calculator', yrs_label='years',
        inputs=[AMT('Monthly investment', 500, 100000, 500, 25000), RATE(1, 30, 12), YRS(1, 40, 10)],
        head='Total value after {yrs}', hf='inr', names=('Invested amount', 'Est. returns'), dn='est. returns', sum=None,
        sentence='A SIP of {amt} a month for {yrs} at {rate} a year grows to about {head}. You invest {a} and earn about {b}.',
        cols=('Year', 'Invested', 'Est. returns', 'Value'), bars='Invested and estimated returns by year'),
    'step-up-sip-calculator': dict(
        kind='grow', name='Step-Up SIP Calculator',
        inputs=[AMT('Starting monthly investment', 500, 100000, 500, 25000), _in('step', 'Yearly step-up', 0, 50, 1, 10, 'pct', suf='%'), RATE(1, 30, 12), YRS(1, 40, 10)],
        head='Total value after {yrs}', hf='inr', names=('Invested amount', 'Est. returns'), dn='est. returns', sum=None,
        sentence='A SIP that starts at {amt} a month and rises {step} every year grows to about {head} in {yrs} at {rate} a year. You invest {a} and earn about {b}.',
        cols=('Year', 'Invested', 'Est. returns', 'Value'), bars='Invested and estimated returns by year'),
    'lumpsum-calculator': dict(
        kind='lumpsum', name='Lumpsum Calculator',
        inputs=[AMT('Total investment', 5000, 10000000, 5000, 100000), RATE(1, 30, 12), YRS(1, 40, 10)],
        head='Total value after {yrs}', hf='inr', names=('Invested amount', 'Est. returns'), dn='est. returns', sum=None,
        sentence='A one-time investment of {amt} for {yrs} at {rate} a year grows to about {head}, a gain of {b}.',
        cols=('Year', 'Invested', 'Est. returns', 'Value'), bars='Invested and estimated returns by year'),
    'swp-calculator': dict(
        kind='swp', name='SWP Calculator',
        inputs=[AMT('Total investment', 100000, 50000000, 50000, 1000000), _in('w', 'Withdrawal per month', 500, 200000, 500, 8000, 'inr', pre='₹'), RATE(1, 20, 8), YRS(1, 30, 10, 'Withdrawal period')],
        head='Balance left after {yrs}', hf='inr', names=('Total withdrawn', 'Balance left'), dn='balance left', sum='Amount invested',
        sentence='Withdrawing {w} a month from {amt} for {yrs} at {rate} a year pays you {a} and leaves about {head}.',
        alt='Withdrawing {w} a month from {amt} at {rate} a year, the money lasts about {lasts}. You receive {a} before it runs out.',
        cols=('Year', 'Withdrawn', 'Interest earned', 'Balance'), bars='Total withdrawn and balance left by year'),
    'fd-calculator': dict(
        kind='fd', name='FD Calculator',
        inputs=[AMT('Total investment', 10000, 10000000, 10000, 100000), RATE(1, 15, 7, 0.1, 'Interest rate (p.a.)'), YRS(1, 10, 5)],
        head='Maturity value after {yrs}', hf='inr', names=('Invested amount', 'Interest earned'), dn='interest', sum=None,
        sentence='A fixed deposit of {amt} for {yrs} at {rate} a year, compounded every quarter, matures at about {head}. The interest is {b}.',
        cols=('Year', 'Deposit', 'Interest', 'Value'), bars='Deposit and interest by year'),
    'rd-calculator': dict(
        kind='rd', name='RD Calculator',
        inputs=[AMT('Monthly deposit', 500, 100000, 500, 5000), RATE(1, 15, 7, 0.1, 'Interest rate (p.a.)'), YRS(1, 10, 5)],
        head='Maturity value after {yrs}', hf='inr', names=('Total deposited', 'Interest earned'), dn='interest', sum=None,
        sentence='A recurring deposit of {amt} a month for {yrs} at {rate} a year matures at about {head}. You deposit {a} and earn {b} in interest.',
        cols=('Year', 'Deposited', 'Interest', 'Value'), bars='Deposits and interest by year'),
    'ppf-calculator': dict(
        kind='ppf', name='PPF Calculator',
        inputs=[AMT('Yearly investment', 500, 150000, 500, 150000), RATE(5, 10, 7.1, 0.1, 'Interest rate (p.a.)'), YRS(15, 50, 15, 'Time period')],
        head='Maturity value after {yrs}', hf='inr', names=('Total deposited', 'Interest earned'), dn='interest', sum=None,
        sentence='Depositing {amt} a year in a PPF account for {yrs} at {rate} a year builds about {head}. You deposit {a} and earn {b} in interest.',
        cols=('Year', 'Deposited', 'Interest', 'Balance'), bars='Deposits and interest by year'),
    'emi-calculator': dict(
        kind='emi', name='EMI Calculator',
        inputs=[AMT('Loan amount', 100000, 50000000, 50000, 2500000), RATE(5, 20, 9, 0.1, 'Interest rate (p.a.)'), YRS(1, 30, 20, 'Loan tenure')],
        head='Monthly EMI', hf='inr', names=('Principal amount', 'Total interest'), dn='interest', sum='Total payment',
        sentence='An EMI of {head} a month repays a loan of {amt} over {yrs} at {rate} a year. You pay {b} in interest, {sum} in all.',
        cols=('Year', 'Principal paid', 'Interest paid', 'Balance'), bars='Principal and interest paid by year'),
    'cagr-calculator': dict(
        kind='cagr', name='CAGR Calculator',
        inputs=[AMT('Initial value', 1000, 10000000, 1000, 100000), _in('fin', 'Final value', 1000, 100000000, 1000, 200000, 'inr', pre='₹'), YRS(1, 40, 5, 'Time period')],
        head='CAGR', hf='pct', names=('Initial value', 'Gain'), dn='gain', sum='Final value',
        sentence='{amt} growing to {fin} in {yrs} is a compound annual growth rate of {head}, a total gain of {b}.',
        cols=('Year', 'Initial value', 'Gain', 'Value'), bars='Initial value and gain by year',
        alt='{amt} falling to {fin} in {yrs} is a compound annual rate of {head}, a total loss of {b}.',
        lo=dict(names=('Value left', 'Loss'), dn='loss', cols=('Year', 'Initial value', 'Loss', 'Value'), kn=('Value', 'Loss'))),   # a final value below the initial one: the second part is a loss
}


# ---------------------------------------------------------------- the second set of calculators
SPECS.update({
    'home-loan-emi-calculator': dict(
        kind='emi', name='Home Loan EMI Calculator',
        inputs=[AMT('Loan amount', 100000, 100000000, 100000, 5000000), RATE(6, 15, 8.5, 0.1, 'Interest rate (p.a.)'), YRS(1, 30, 20, 'Loan tenure')],
        head='Monthly EMI', hf='inr', names=('Principal amount', 'Total interest'), dn='interest', sum='Total payment',
        sentence='An EMI of {head} a month repays a home loan of {amt} over {yrs} at {rate} a year. You pay {b} in interest, {sum} in all.',
        cols=('Year', 'Principal paid', 'Interest paid', 'Balance'), bars='Principal and interest paid by year'),
    'car-loan-emi-calculator': dict(
        kind='emi', name='Car Loan EMI Calculator',
        inputs=[AMT('Loan amount', 100000, 10000000, 50000, 1000000), RATE(6, 20, 9.5, 0.1, 'Interest rate (p.a.)'), YRS(1, 8, 5, 'Loan tenure')],
        head='Monthly EMI', hf='inr', names=('Principal amount', 'Total interest'), dn='interest', sum='Total payment',
        sentence='An EMI of {head} a month repays a car loan of {amt} over {yrs} at {rate} a year. You pay {b} in interest, {sum} in all.',
        cols=('Year', 'Principal paid', 'Interest paid', 'Balance'), bars='Principal and interest paid by year'),
    'personal-loan-emi-calculator': dict(
        kind='emi', name='Personal Loan EMI Calculator',
        inputs=[AMT('Loan amount', 50000, 5000000, 10000, 500000), RATE(8, 30, 12, 0.1, 'Interest rate (p.a.)'), YRS(1, 7, 5, 'Loan tenure')],
        head='Monthly EMI', hf='inr', names=('Principal amount', 'Total interest'), dn='interest', sum='Total payment',
        sentence='An EMI of {head} a month repays a personal loan of {amt} over {yrs} at {rate} a year. You pay {b} in interest, {sum} in all.',
        cols=('Year', 'Principal paid', 'Interest paid', 'Balance'), bars='Principal and interest paid by year'),
    'simple-interest-calculator': dict(
        kind='simple', name='Simple Interest Calculator',
        inputs=[AMT('Principal amount', 1000, 10000000, 1000, 100000), RATE(1, 30, 8, 0.5, 'Interest rate (p.a.)'), YRS(1, 40, 5)],
        head='Total amount after {yrs}', hf='inr', names=('Principal amount', 'Interest earned'), dn='interest', sum=None,
        sentence='{amt} at {rate} a year simple interest for {yrs} earns {b} in interest, so you get back {head}.',
        cols=('Year', 'Principal', 'Interest', 'Amount'), bars='Principal and interest by year'),
    'compound-interest-calculator': dict(
        kind='lumpsum', name='Compound Interest Calculator',
        inputs=[AMT('Principal amount', 1000, 10000000, 1000, 100000), RATE(1, 30, 8, 0.5, 'Interest rate (p.a.)'), YRS(1, 40, 10)],
        head='Total amount after {yrs}', hf='inr', names=('Principal amount', 'Interest earned'), dn='interest', sum=None,
        sentence='{amt} at {rate} a year, compounded every year, grows to about {head} in {yrs}. The interest is {b}.',
        cols=('Year', 'Principal', 'Interest', 'Amount'), bars='Principal and interest by year'),
    'goal-planning-calculator': dict(
        kind='goal', name='Goal Planning Calculator',
        inputs=[AMT('Goal amount (cost today)', 100000, 500000000, 100000, 10000000), _in('infl', 'Expected inflation (p.a.)', 0, 12, 0.5, 6, 'pct', suf='%'), RATE(1, 30, 12), YRS(1, 40, 15, 'Years to goal')],
        head='Monthly SIP needed', hf='inr', names=('Invested amount', 'Est. returns'), dn='est. returns', sum='Goal cost after inflation',
        sentence='A goal that costs {amt} today will cost about {sum} in {yrs} at {infl} inflation. To reach it at {rate} a year, save {head} a month: you invest {a} and earn about {b}.',
        cols=('Year', 'Invested', 'Est. returns', 'Value'), bars='Invested and estimated returns by year'),
    'retirement-calculator': dict(
        kind='retire', name='Retirement Calculator',
        inputs=[_in('age', 'Your age', 18, 60, 1, 30, 'age', suf='Yr'), _in('ret', 'Retirement age', 40, 70, 1, 60, 'age', suf='Yr'), AMT('Monthly expenses today', 5000, 500000, 5000, 50000),
                _in('infl', 'Expected inflation (p.a.)', 3, 10, 0.5, 6, 'pct', suf='%'), RATE(4, 20, 10, 0.5, 'Return before retirement (p.a.)')],
        head='Corpus needed at age {ret}', hf='inr', names=('Invested amount', 'Est. returns'), dn='est. returns', sum='Monthly SIP needed',
        sentence='To keep spending {amt} a month in today\'s money after you retire at {ret}, you need about {head}. Your spending will be {mexp} a month by then, and the corpus lasts to age 85. A SIP of {sum} a month builds it: you invest {a} and earn about {b}.',
        cols=('Year', 'Invested', 'Est. returns', 'Value'), bars='Invested and estimated returns by year'),
    'inflation-calculator': dict(
        kind='infl', name='Inflation Calculator',
        inputs=[AMT('Amount today', 1000, 100000000, 1000, 100000), RATE(1, 15, 6, 0.5, 'Inflation rate (p.a.)'), YRS(1, 50, 10)],
        head='Cost of the same things after {yrs}', hf='inr', names=('Amount today', 'Extra needed'), dn='more', sum='What today\'s amount buys then',
        sentence='At {rate} a year, what costs {amt} today costs about {head} in {yrs}. Put another way, {amt} would then buy only what {sum} buys now.',
        cols=('Year', 'Today', 'Extra needed', 'Cost then'), bars='Amount today and extra needed by year'),
    'epf-calculator': dict(
        kind='epf', name='EPF Calculator',
        inputs=[_in('sal', 'Monthly basic salary + DA', 5000, 500000, 1000, 30000, 'inr', pre='₹'), _in('age', 'Your age', 18, 57, 1, 30, 'age', suf='Yr'), _in('ret', 'Retirement age', 40, 60, 1, 58, 'age', suf='Yr'),
                _in('inc', 'Yearly salary rise', 0, 15, 1, 5, 'pct', suf='%'), RATE(5, 12, 8.25, 0.05, 'Interest rate (p.a.)')],
        head='EPF corpus at age {ret}', hf='inr', names=('Total contribution', 'Interest earned'), dn='interest', sum=None,
        sentence='With a basic salary of {sal} a month that rises {inc} a year, you and your employer put in {a} between age {age} and {ret}. At {rate} a year the provident fund grows to about {head}, including {b} of interest.',
        cols=('Year', 'Contribution', 'Interest', 'Balance'), bars='Contributions and interest by year'),
    'nps-calculator': dict(
        kind='nps', name='NPS Calculator',
        inputs=[AMT('Monthly contribution', 500, 100000, 500, 5000), _in('age', 'Your age', 18, 59, 1, 30, 'age', suf='Yr'), RATE(4, 15, 10, 0.5, 'Expected return (p.a.)'),
                _in('ann', 'Share used to buy an annuity', 40, 100, 5, 40, 'pct', suf='%'), _in('arate', 'Annuity rate (p.a.)', 4, 10, 0.5, 6, 'pct', suf='%')],
        head='NPS corpus at age 60', hf='inr', names=('Invested amount', 'Est. returns'), dn='est. returns', sum='Monthly pension',
        sentence='Investing {amt} a month from age {age} to 60 at {rate} a year builds about {head}. Putting {ann} of it into an annuity at {arate} pays about {sum} a month, and you take {lump} as a lump sum.',
        cols=('Year', 'Invested', 'Est. returns', 'Value'), bars='Invested and estimated returns by year'),
    'sukanya-samriddhi-yojana-calculator': dict(
        kind='ssy', name='Sukanya Samriddhi Yojana Calculator',
        inputs=[AMT('Yearly deposit', 250, 150000, 250, 150000), RATE(6, 10, 8.2, 0.1, 'Interest rate (p.a.)'), _in('age', 'Girl\'s age today', 0, 10, 1, 1, 'age', suf='Yr')],
        head='Maturity value after 21 years', hf='inr', names=('Total deposited', 'Interest earned'), dn='interest', sum=None,
        sentence='Depositing {amt} a year for 15 years at {rate} a year builds about {head} when the account matures after 21 years, at age {mat}. You deposit {a} and earn {b} in interest.',
        cols=('Year', 'Deposited', 'Interest', 'Balance'), bars='Deposits and interest by year'),
})


# ---------------------------------------------------------------- the third set: calculators with a breakdown
SPECS.update({
    'gst-calculator': dict(
        kind='gst', name='GST Calculator',
        inputs=[SEG('mode', 'What you enter', [('add', 'Price before GST'), ('remove', 'Price with GST')], 'add'), _in('amt', 'Amount', 100, 10000000, 100, 10000, 'inr', pre='₹'), _in('rate', 'GST rate', 0, 40, 0.5, 18, 'pct', suf='%')],
        head='{hl}', hf='inr2', sum=None,
        sentence='{amt} plus GST at {rate} comes to {tot}. The GST is {gst}: {half} central (CGST) and {half} state or union territory (SGST or UTGST), or {gst} as IGST on a sale between states.',
        alt='{amt} includes GST at {rate}. The price before GST is {net} and the GST in it is {gst}: {half} CGST and {half} SGST or UTGST, or {gst} as IGST on a sale between states.', bars='GST breakdown'),
    'hra-calculator': dict(
        kind='hra', name='HRA Calculator',
        inputs=[_in('sal', 'Basic salary + DA (a month)', 5000, 500000, 1000, 50000, 'inr', pre='₹'), _in('hra', 'HRA you receive (a month)', 0, 300000, 500, 20000, 'inr', pre='₹'),
                _in('rent', 'Rent you pay (a month)', 0, 300000, 500, 18000, 'inr', pre='₹'), SEG('city', 'Where you live', [('metro', 'Metro city'), ('other', 'Other city')], 'metro')],
        head='{hl}', hf='inr', sum=None,
        sentence='On a salary of {sal} a month, HRA of {hra} and rent of {rent}, the least of the three limits is {head} a year ({mex} a month). The other {taxable} of your HRA is taxable.', bars='HRA exemption'),
    'stock-average-calculator': dict(
        kind='avg', name='Stock Average Calculator',
        inputs=[_in('q1', 'Shares you hold', 1, 1000000, 1, 100, 'num', suf='Qty'), _in('p1', 'Your average buy price', 1, 100000, 1, 500, 'inr', pre='₹'),
                _in('q2', 'Shares you buy now', 1, 1000000, 1, 50, 'num', suf='Qty'), _in('p2', 'Price you buy at', 1, 100000, 1, 400, 'inr', pre='₹')],
        head='{hl}', hf='inr2', sum=None,
        sentence='Buying {q2} more shares at {p2} on top of {q1} bought at {p1} brings your average price to {head}, {chg} {dir} than before.', bars='Average price'),
    'greeks-calculator': dict(
        kind='greeks', name='Greeks Calculator',
        inputs=[SEG('opt', 'Option type', [('call', 'Call'), ('put', 'Put')], 'call'), _in('spot', 'Spot price', 100, 100000, 50, 24500, 'inr', pre='₹'), _in('strike', 'Strike price', 100, 100000, 50, 24500, 'inr', pre='₹'),
                _in('days', 'Days to expiry', 1, 365, 1, 30, 'days', suf='Days'), _in('vol', 'Volatility (p.a.)', 1, 200, 0.5, 15, 'pct', suf='%'), _in('rate', 'Risk-free rate (p.a.)', 0, 15, 0.1, 6.5, 'pct', suf='%')],
        head='{hl}', hf='inr2', sum=None,
        sentence='A {side} option with a spot of {spot}, a strike of {strike}, {days} to expiry and {vol} volatility is worth about {head}. Its delta is {delta}: the price moves about {move} for a ₹1 move in the underlying.', bars='Option greeks'),
    'option-value-calculator': dict(
        kind='optval', name='Option Value Calculator',
        inputs=[SEG('opt', 'Option type', [('call', 'Call'), ('put', 'Put')], 'call'), _in('spot', 'Spot price', 100, 100000, 50, 24500, 'inr', pre='₹'), _in('strike', 'Strike price', 100, 100000, 50, 24500, 'inr', pre='₹'),
                _in('days', 'Days to expiry', 1, 365, 1, 30, 'days', suf='Days'), _in('vol', 'Volatility (p.a.)', 1, 200, 0.5, 15, 'pct', suf='%'), _in('rate', 'Risk-free rate (p.a.)', 0, 15, 0.1, 6.5, 'pct', suf='%')],
        head='{hl}', hf='inr2', sum=None,
        sentence='A {side} option with a spot of {spot}, a strike of {strike}, {days} to expiry and {vol} volatility is worth about {head}: {intr} of intrinsic value and {tv} of time value. It breaks even at expiry at {be}, and the model puts the chance of finishing in the money at {prob}.', bars='Option value'),
    'position-size-calculator': dict(
        kind='possize', name='Position Size Calculator',
        inputs=[SEG('dir', 'Direction', [('long', 'Buy (long)'), ('short', 'Sell (short)')], 'long'), _in('cap', 'Trading capital', 10000, 100000000, 1000, 500000, 'inr', pre='₹'), _in('risk', 'Risk on this trade', 0.1, 10, 0.1, 1, 'pct', suf='%'),
                _in('entry', 'Entry price', 1, 100000, 0.05, 500, 'inr2', pre='₹'), _in('stop', 'Stop-loss price', 1, 100000, 0.05, 480, 'inr2', pre='₹'), _in('rr', 'Reward to risk', 1, 10, 0.5, 2, 'num', suf='x')],
        head='{hl}', hf='num', sum=None,
        sentence='With {cap} of capital and {risk} of it at risk ({rm}), a {dirw} at {entry} with a stop-loss at {stop} (a risk of {dist} a unit) allows {head} units: a position of {pos}. You lose about {loss} if the stop is hit and make about {rew} at a target of {tgt}.{over}',
        alt='A stop-loss for a {dirw} should sit {wd} the entry price. This uses the distance between the two prices, {dist} a unit, and allows {head} units: a position of {pos}.{over}', bars='Position size'),
    'gratuity-calculator': dict(
        kind='gratuity', name='Gratuity Calculator',
        inputs=[SEG('cov', 'Covered by the Payment of Gratuity Act', [('act', 'Covered'), ('no', 'Not covered')], 'act'), _in('sal', 'Last drawn basic + DA (a month)', 5000, 1000000, 1000, 50000, 'inr', pre='₹'), _in('yrs', 'Years of service', 1, 50, 1, 10, 'yr', suf='Yr')],
        head='{hl}', hf='inr', sum=None,
        sentence='A last drawn salary of {sal} a month and {yrs} of service give a gratuity of {head}: {per} for each year, worked out on {days} days a month.', bars='Gratuity'),
    'flat-vs-reducing-rate-calculator': dict(
        kind='flat', name='Flat vs Reducing Rate Calculator',
        inputs=[_in('amt', 'Loan amount', 10000, 100000000, 10000, 500000, 'inr', pre='₹'), _in('rate', 'Flat interest rate (p.a.)', 1, 30, 0.1, 8, 'pct', suf='%'), _in('yrs', 'Loan tenure', 1, 10, 1, 5, 'yr', suf='Yr')],
        head='{hl}', hf='pct', sum=None,
        sentence='A flat rate of {rate} on {amt} for {yrs} means an EMI of {emi} and {int} of interest. The same payments work out to a reducing balance rate of {head}, and the flat rate costs {extra} more than the same rate on a reducing balance.', bars='Flat and reducing rate'),
    'income-tax-calculator': dict(
        kind='tax', name='Income Tax Calculator',
        layout='tax', panes=[('New regime', 2, 11), ('Old regime', 11, 20)],   # the rows of res['tool'] that belong to each regime's tab; the rows before the first are the verdict, those after the last the tax paid
        groups=[('inc', 'Your income', True), ('ded', 'Deductions (old regime)', False), ('paid', 'Tax already paid', False)],
        inputs=[SEG('who', 'Income type', [('sal', 'Salary'), ('oth', 'Business or other')], 'sal'), SEG('age', 'Your age', [('u60', 'Below 60'), ('s60', '60 to 79'), ('s80', '80 or above')], 'u60'),
                _g('inc', _in('inc', 'Salary or business income (a year)', 100000, 50000000, 50000, 1500000, 'inr', pre='₹')),
                _g('inc', _in('rent', 'Rent received (a year)', 0, 10000000, 10000, 0, 'inr', pre='₹')), _g('inc', _in('hlo', 'Home loan interest, let-out house', 0, 5000000, 10000, 0, 'inr', pre='₹')), _g('inc', _in('oth', 'Interest and other income', 0, 50000000, 10000, 0, 'inr', pre='₹')),
                _g('inc', _in('sav', 'Savings account interest', 0, 500000, 1000, 0, 'inr', pre='₹')), _g('inc', _in('stcg', 'Short-term equity gains', 0, 100000000, 10000, 0, 'inr', pre='₹')),
                _g('inc', _in('ltcg', 'Long-term equity gains', 0, 100000000, 10000, 0, 'inr', pre='₹')),
                _g('inc', _in('vda', 'Crypto and digital asset income', 0, 100000000, 10000, 0, 'inr', pre='₹')),
                _g('ded', _in('d80c', 'PPF, ELSS, EPF, insurance (up to ₹1.5 lakh)', 0, 150000, 5000, 150000, 'inr', pre='₹')), _g('ded', _in('nps1b', 'Your own NPS, extra (up to ₹50,000)', 0, 50000, 5000, 0, 'inr', pre='₹')),
                _g('ded', _in('basic', 'Basic + DA (a year), for the NPS limit', 0, 20000000, 10000, 600000, 'inr', pre='₹')),
                _g('ded', _in('empnps', 'Employer NPS (also in the new regime)', 0, 1000000, 5000, 0, 'inr', pre='₹')),
                _g('ded', _in('med', 'Health insurance, you and family', 0, 50000, 1000, 0, 'inr', pre='₹')), _g('ded', SEG('par', 'Your parents’ age', [('u60', 'Below 60'), ('s60', '60 or above')], 'u60')),
                _g('ded', _in('medp', 'Health insurance, your parents', 0, 50000, 1000, 0, 'inr', pre='₹')), _g('ded', _in('hl', 'Home loan interest, own house (up to ₹2 lakh)', 0, 200000, 5000, 0, 'inr', pre='₹')),
                _g('ded', _in('edu', 'Education loan interest', 0, 2000000, 5000, 0, 'inr', pre='₹')), _g('ded', _in('hra', 'HRA and other exempt allowances (a year)', 0, 2000000, 5000, 0, 'inr', pre='₹')),
                _g('ded', _in('ded', 'Other deductions (donations and more)', 0, 1000000, 5000, 0, 'inr', pre='₹')),
                _g('paid', _in('paid', 'TDS and advance tax paid so far', 0, 100000000, 5000, 0, 'inr', pre='₹'))],
        head='{hl}', hf='inr', sum=None,
        sentence='On a yearly income of {inc}, the new regime tax is {tn} and the old regime tax, with {ded} of deductions, is {to}. The {better} regime costs you {diff} less.{ptxt}', bars='Income tax'),
})


def first(slug):
    spec = SPECS[slug]; res = run(spec, {}); return spec, res


if __name__ == '__main__':
    s, r = first('sip-calculator')
    print(inr(r['head']), inr(r['parts'][0]), inr(r['parts'][1]))   # 25,000 a month, 10 years, 12%: the figures every CAGR-consistent SIP calculator gives
    for k in SPECS:
        sp, rs = first(k); print(f'{k:24s}', fill(sp['sentence'], words(sp, rs)))



SPECS.update({
    'roi-calculator': dict(
        kind='roi', name='ROI Calculator',
        inputs=[AMT('Amount invested', 1000, 100000000, 1000, 100000), _in('fin', 'Final value', 1000, 200000000, 1000, 150000, 'inr', pre='₹'), YRS(1, 50, 3, 'Holding period')],
        head='{hl}', hf='spct', sum=None,
        sentence='An investment of {amt} that became {fin} after {yrs} is a {gl} of {pabs}. That is a return on investment of {head}, or {cagr} a year.', bars='Return on investment'),
    'mutual-fund-returns-calculator': dict(
        kind='mfret', name='Mutual Fund Returns Calculator',
        inputs=[SEG('mode', 'Investment type', [('sip', 'Monthly SIP'), ('lump', 'One-time')], 'sip'), AMT('Amount invested (a month for a SIP)', 500, 10000000, 500, 10000), YRS(1, 40, 5, 'Time invested'),
                _in('val', 'Current value', 1000, 1000000000, 1000, 750000, 'inr', pre='₹')],
        head='{hl}', hf='spct', sum=None,
        sentence='With {what} {amt} for {yrs}, you put in {inv} and it is now worth {val}. That is a gain or loss of {gain} ({ab} in all) and an annualised return of {head}.', bars='Mutual fund returns'),
    'xirr-calculator': dict(
        kind='xirr', name='XIRR Calculator',
        inputs=[_in('a1', 'First investment', 1000, 100000000, 1000, 100000, 'inr', pre='₹'), _in('a2', 'Second investment', 1000, 100000000, 1000, 50000, 'inr', pre='₹'),
                _in('d2', 'Second investment made after', 1, 3650, 1, 180, 'days', suf='Days'), _in('days', 'Value taken after', 30, 3650, 1, 365, 'days', suf='Days'),
                _in('val', 'Value at the end', 1000, 200000000, 1000, 190000, 'inr', pre='₹')],
        head='{hl}', hf='spct', sum=None,
        sentence='You put in {a1} and then {a2} after {d2}. After {days} it is worth {val}. That is {gain} on {inv} put in, an annualised return (XIRR) of {head}.', bars='XIRR'),
    'irr-calculator': dict(
        kind='irr', name='IRR Calculator',
        inputs=[_in('out', 'Money you put in', 10000, 1000000000, 10000, 1000000, 'inr', pre='₹'), _in('cf', 'Cash you get each year', 0, 100000000, 5000, 250000, 'inr', pre='₹'), YRS(1, 30, 5, 'Number of years'),
                _in('exit', 'Value at the end', 0, 100000000, 10000, 500000, 'inr', pre='₹'), _in('hur', 'Discount rate (hurdle rate)', 0, 30, 0.5, 10, 'pct', suf='%')],
        head='{hl}', hf='spct', sum=None,
        sentence='Putting in {out} and getting {cf} a year for {yrs}, plus {exit} at the end, gives an internal rate of return of {head}. In all you get back {back}; the net present value at {hur} is {npv}.', bars='IRR'),
    'future-value-calculator': dict(
        kind='fv', name='Future Value Calculator',
        inputs=[_in('pv', 'Starting amount', 0, 100000000, 1000, 100000, 'inr', pre='₹'), _in('add', 'Added every month', 0, 1000000, 500, 5000, 'inr', pre='₹'), RATE(1, 30, 8, 0.5, 'Interest rate (p.a.)'),
                YRS(1, 50, 10), SEG('comp', 'Compounded', [('1', 'Yearly'), ('4', 'Quarterly'), ('12', 'Monthly')], '12')],
        head='{hl}', hf='inr', sum=None,
        sentence='Starting with {pv} and adding {add} every month for {yrs} at {rate} a year, compounded {cn}, grows to {head}. You put in {put} and the growth is {growth}.', bars='Future value'),
    'elss-calculator': dict(
        kind='elss', name='ELSS Tax Saving Calculator',
        inputs=[_in('amt', 'Invest in a year', 500, 500000, 500, 150000, 'inr', pre='₹'), SEG('slab', 'Your tax slab (old regime)', [('5', '5%'), ('20', '20%'), ('30', '30%')], '30'),
                RATE(1, 30, 12, 0.5, 'Expected return rate (p.a.)'), YRS(3, 40, 10)],
        head='{hl}', hf='inr', sum=None,
        sentence='Investing {amt} a year in an ELSS fund at a {sl} slab saves about {head} in tax a year, {saved} over {yrs}. At {rate} a year the fund could be worth about {corpus} by then.', bars='ELSS tax saving'),
    'in-hand-salary-calculator': dict(
        kind='salary', name='In-Hand Salary Calculator',
        inputs=[_in('ctc', 'Annual CTC', 120000, 50000000, 10000, 1200000, 'inr', pre='₹'), SEG('basic', 'Basic salary share of CTC', [('40', '40%'), ('50', '50%')], '50'),
                SEG('reg', 'Tax regime', [('new', 'New regime'), ('old', 'Old regime')], 'new'), SEG('pf', 'Provident fund', [('full', 'On full basic'), ('cap', 'On the ₹15,000 ceiling')], 'full')],
        head='{hl}', hf='inr', sum=None,
        sentence='On a CTC of {ctc} a year you could take home about {head} a month ({yr} a year) under the {rg} regime, after your PF, professional tax and {tax} of income tax.', bars='In-hand salary'),
    'tds-calculator': dict(
        kind='tds', name='TDS Calculator',
        inputs=[_in('amt', 'Payment', 1000, 100000000, 1000, 100000, 'inr', pre='₹'), _in('rate', 'TDS rate', 0.1, 30, 0.1, 10, 'pct', suf='%'), SEG('pan', 'PAN of the person paid', [('yes', 'PAN given'), ('no', 'No PAN')], 'yes')],
        head='{hl}', hf='inr2', sum=None,
        sentence='TDS at {eff} on a payment of {amt} is {head}, so the person paid receives {net}.{pan}', bars='TDS'),
    'mtf-calculator': dict(
        kind='mtf', name='MTF Calculator',
        inputs=[_in('own', 'Your own funds', 5000, 100000000, 1000, 100000, 'inr', pre='₹'), SEG('lev', 'Position size', [('2', '2x'), ('3', '3x'), ('4', '4x')], '2'),
                _in('rate', 'Interest rate (p.a.)', 5, 30, 0.1, 15, 'pct', suf='%'), _in('days', 'Days held', 1, 365, 1, 30, 'days', suf='Days'), _in('move', 'Price move', -30, 30, 0.5, 5, 'pct', suf='%')],
        head='{hl}', hf='sinr', sum=None,
        sentence='With {own} of your own funds you can take a position of {pos}. A {move} move over {days} leaves you with {head} after {intr} of interest, a return of {ret} on your own funds.', bars='MTF'),
    'fire-calculator': dict(
        kind='fire', name='FIRE Calculator',
        inputs=[_in('age', 'Your age', 18, 60, 1, 30, 'age', suf='Yr'), _in('exp', 'Monthly expenses today', 5000, 1000000, 1000, 50000, 'inr', pre='₹'),
                _in('bal', 'Savings today', 0, 1000000000, 10000, 500000, 'inr', pre='₹'), _in('sav', 'You save every month', 0, 5000000, 1000, 40000, 'inr', pre='₹'),
                _in('ret', 'Return on savings (p.a.)', 1, 20, 0.5, 10, 'pct', suf='%'), _in('infl', 'Inflation (p.a.)', 0, 12, 0.5, 6, 'pct', suf='%'), _in('wr', 'Withdrawal rate', 2, 10, 0.1, 4, 'pct', suf='%')],
        head='{hl}', hf='ym', sum=None,
        sentence='Spending {exp} a month, saving {sav} a month and earning {ret} a year, you could reach financial independence in {when}{agetxt}, with a corpus of {then} ({now} in today’s money).',
        alt='At this pace you would not reach financial independence within 60 years. Your target is {now} in today’s money; saving more or spending less brings it closer.', bars='FIRE'),
    'scss-calculator': dict(
        kind='scss', name='SCSS Calculator',
        inputs=[_in('amt', 'Deposit', 1000, 3000000, 1000, 1000000, 'inr', pre='₹'), RATE(5, 10, 8.2, 0.1, 'Interest rate (p.a.)'), SEG('term', 'Tenure', [('5', '5 years'), ('8', '8 years (with the extension)')], '5')],
        head='{hl}', hf='inr', sum=None,
        sentence='A deposit of {amt} at {rate} earns {head} every quarter, {year} a year and {tot} over {yrs}. Your deposit comes back at the end.', bars='SCSS'),
    'post-office-mis-calculator': dict(
        kind='mis', name='Post Office MIS Calculator',
        inputs=[_in('amt', 'Deposit', 1000, 900000, 1000, 500000, 'inr', pre='₹'), RATE(5, 10, 7.4, 0.1, 'Interest rate (p.a.)')],
        head='{hl}', hf='inr', sum=None,
        sentence='A deposit of {amt} at {rate} pays {head} every month, {year} a year and {tot} over 5 years. Your deposit comes back at the end.', bars='Post Office MIS'),
    'nsc-calculator': dict(
        kind='lumpsum', name='NSC Calculator',
        inputs=[AMT('Investment', 1000, 10000000, 1000, 100000), RATE(5, 10, 7.7, 0.1, 'Interest rate (p.a.)'), YRS(1, 5, 5)],
        head='Value after {yrs}', hf='inr', names=('Invested amount', 'Interest earned'), dn='interest', sum=None,
        sentence='An NSC of {amt} at {rate} a year, compounded yearly, grows to about {head} after {yrs}, an interest of {b}.',
        cols=('Year', 'Invested', 'Interest', 'Value'), bars='Invested amount and interest by year'),
    'brokerage-calculator': dict(
        kind='brokerage', name='Brokerage Calculator',
        inputs=[SEG('seg', 'Segment', [('eqd', 'Equity delivery'), ('eqi', 'Equity intraday'), ('fut', 'Futures'), ('opt', 'Options'), ('cfut', 'Currency futures'), ('copt', 'Currency options'),
                                       ('mfut', 'Commodity futures'), ('mopt', 'Commodity options')], 'eqd'),
                _in('qty', 'Quantity', 1, 1000000, 1, 100, 'num'), _in('buy', 'Buy price', 0.05, 100000, 0.05, 1000, 'inr2', pre='₹'), _in('sell', 'Sell price', 0.05, 100000, 0.05, 1050, 'inr2', pre='₹')],
        head='{hl}', hf='inr2', sum=None,
        sentence='Buying {q} units of {sn} at {buy} and selling at {sell} gives {gross} before charges. Charges come to {total}, so you are left with {head}.', bars='Brokerage and charges'),
    'margin-calculator': dict(
        kind='margin', name='F&O Margin Calculator',
        inputs=[SEG('mode', 'Position', [('fut', 'Futures or sold option'), ('buy', 'Buy an option')], 'fut'), _in('price', 'Price', 1, 1000000, 0.05, 24500, 'inr2', pre='₹'),
                _in('lot', 'Lot size', 1, 100000, 1, 75, 'num'), _in('lots', 'Number of lots', 1, 1000, 1, 1, 'num'), _in('mp', 'Margin rate', 2, 50, 0.5, 12, 'pct', suf='%')],
        head='{hl}', hf='inr', sum=None,
        sentence='{line}{head} for {q} units (a value of {cv}): {lev} leverage. A 1% move in the price changes your profit or loss by {one}.', bars='F&O margin'),
})

# the third key above the chart: its label and which column of the year table it reads
K3 = {'nsc-calculator': ('Maturity', 3), 'sip-calculator': ('Total value', 3), 'step-up-sip-calculator': ('Total value', 3), 'lumpsum-calculator': ('Total value', 3), 'swp-calculator': ('Interest', 2),
      'fd-calculator': ('Maturity', 3), 'rd-calculator': ('Maturity', 3), 'ppf-calculator': ('Balance', 3), 'emi-calculator': ('Balance', 3), 'cagr-calculator': ('Final value', 3),
      'home-loan-emi-calculator': ('Balance', 3), 'car-loan-emi-calculator': ('Balance', 3), 'personal-loan-emi-calculator': ('Balance', 3), 'simple-interest-calculator': ('Amount', 3),
      'compound-interest-calculator': ('Amount', 3), 'goal-planning-calculator': ('Total value', 3), 'retirement-calculator': ('Balance', 3), 'inflation-calculator': ('Cost then', 3),
      'epf-calculator': ('Balance', 3), 'nps-calculator': ('Balance', 3), 'sukanya-samriddhi-yojana-calculator': ('Balance', 3)}
# the first two keys' short names (the donut's legend keeps the long ones): short enough to stay on one line on a phone
KN = {'grow': ('Invested', 'Returns'), 'lumpsum': ('Invested', 'Returns'), 'fd': ('Deposit', 'Interest'), 'rd': ('Deposited', 'Interest'), 'ppf': ('Deposited', 'Interest'),
      'swp': ('Withdrawn', 'Balance'), 'emi': ('Principal', 'Interest'), 'cagr': ('Initial', 'Gain'),
      'simple': ('Principal', 'Interest'), 'goal': ('Invested', 'Returns'), 'retire': ('Invested', 'Returns'), 'infl': ('Today', 'Extra cost'), 'epf': ('Contribution', 'Interest'), 'nps': ('Invested', 'Returns'), 'ssy': ('Deposited', 'Interest')}
for _s, _k in K3.items(): SPECS[_s]['k3'] = _k
