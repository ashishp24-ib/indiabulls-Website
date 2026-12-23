#!/usr/bin/env python3
"""Server-side markup for design-system pieces that are built from data (used by the demos and by src/build.py).
Every function prints exactly the structure the shared script (foundations/ds.js) redraws, so the first paint and the enhanced view match."""
import html, json, math

MINUS = '−'


def indian(n, dec=0):
    """1234567.8 -> 12,34,568 (Indian digit grouping)."""
    neg = n < 0; n = abs(n)
    s = f'{n:.{dec}f}'; whole, _, frac = s.partition('.')
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        whole = ','.join(parts) + ',' + tail
    return (MINUS if neg and float(s) else '') + whole + ('.' + frac if frac else '')   # a true minus, never a hyphen


def minus_text(t):
    """Running text from the data step writes negatives with a hyphen ("-8.19"); print a true minus. Dates, ranges and words keep their hyphens."""
    import re
    return re.sub(r'(?<![\w\-/.#=&])-(?=\d)', MINUS, t)


def crore(v):
    """Rupee crore with the lakh form for large values: 997795 -> ₹9.98L Cr, 80787 -> ₹80,787 Cr."""
    if v < 0: return MINUS + crore(-v)   # a loss: −₹149 Cr
    return f'₹{v / 1e5:.2f}L Cr' if v >= 1e5 else f'₹{indian(v)} Cr'


def nice_step(mx):
    raw = mx / 4; p = 10 ** math.floor(math.log10(raw)); f = raw / p
    return (1 if f <= 1 else 2 if f <= 2 else 2.5 if f <= 2.5 else 5 if f <= 5 else 10) * p


def axis_label(v):
    if v == 0: return '0'
    if v < 1e3: return f'{v:g}'   # a small company's crore: 800, not 0.8k
    t = (v / 1e5, 'L') if v >= 1e5 else (v / 1e3, 'k')
    return (f'{t[0]:g}') + t[1]


def growth(a, k, lag):
    return (a[k] / a[k - lag] - 1) * 100 if k >= lag and a[k - lag] > 0 and a[k] > 0 else None   # no growth figure across a loss: the sign would mislead


def pill(g):
    if g is None: return ''
    up = g >= 0
    return f'<em class="ds-change ds-change--{"up" if up else "down"}" data-fin="{{}}">{"+" if up else MINUS}{abs(g):.2f}%</em>'


def fin_chart(fin, uid='fin', cap_name='Revenue and profit by financial year'):
    """fin = {"y": {"l": [...], "rev": [...], "profit": [...]}, "q": {...} or None}. Annual is printed; the script switches to quarterly."""
    d = fin['y']; k = len(d['l']) - 1
    loss = min(d['profit']) < 0   # a loss year: profit shows in its key and the tables, with no bars (the chart does not go below zero)
    top = nice_step(max(d['rev'] + ([] if loss else d['profit']))) * 4; st = top / 4
    esc = html.escape
    grid = ''.join(f'<span style="--i:{i}">{axis_label(i * st)}</span>' for i in range(5))
    cols = ''.join(
        f'<button type="button" aria-pressed="{"true" if i == k else "false"}" aria-label="{esc(l)}: revenue {indian(d["rev"][i])} crore, profit {indian(d["profit"][i])} crore" style="--r:{d["rev"][i] / top:.4f};--p:{max(0, d["profit"][i]) / top:.4f}"><i></i><i class="ds-bar-chart-pro"></i><span>{esc(l)}</span></button>'
        for i, l in enumerate(d['l']))
    gr, gp = growth(d['rev'], k, 1), growth(d['profit'], k, 1)

    def g(v, name):
        if v is None: return ''
        up = v >= 0
        return f'<em class="ds-change ds-change--{"up" if up else "down"}" data-fin="{name}">{"+" if up else MINUS}{abs(v):.2f}%</em>'
    m = d['profit'][k] / d['rev'][k] * 100
    mp = '' if k < 1 else (lambda x: f'<em class="ds-change ds-change--{"up" if x >= 0 else "down"}" data-fin="marg">{"+" if x >= 0 else MINUS}{abs(x):.1f} pts</em>')(m - d['profit'][k - 1] / d['rev'][k - 1] * 100)   # margin change in percentage points
    mode = ('<div class="ds-chips" data-ds-fin-mode role="group" aria-label="Period"><button type="button" aria-pressed="true" data-value="y">Annual</button>'
            '<button type="button" aria-pressed="false" data-value="q">Quarterly</button></div>') if fin.get('q') else ''
    payload = json.dumps({k_: v for k_, v in fin.items() if v}, ensure_ascii=False, separators=(',', ':'))
    pro_state = 'aria-disabled="true"' if loss else 'aria-pressed="true"'
    mtxt = (MINUS if m < 0 else '') + f'{abs(m):.1f}%'
    return (f'<div class="ds-bar-chart{" is-no-pro" if loss else ""}" data-ds-fin id="{uid}">'
            f'<div class="ds-bar-chart-top"><p class="ds-bar-chart-cap" data-fin="cap"><b>{esc(d["l"][k])}</b> · Consolidated · ₹ Cr, L = lakh Cr</p>{mode}</div>'
            f'<div class="ds-bar-chart-keys">'
            f'<button type="button" class="ds-bar-chart-key ds-bar-chart-key--rev" data-series="rev" aria-pressed="true"><span>Revenue</span><div><b data-fin="rev">{crore(d["rev"][k])}</b>{g(gr, "revg")}</div></button>'
            f'<button type="button" class="ds-bar-chart-key ds-bar-chart-key--pro" data-series="pro" {pro_state}><span>Profit</span><div><b data-fin="pro">{crore(d["profit"][k])}</b>{g(gp, "prog")}</div></button>'
            f'<p class="ds-bar-chart-margin"><span>Net margin</span><span><b data-fin="margin">{mtxt}</b>{mp}</span></p>'
            f'</div>'
            f'<div class="ds-bar-chart-plot" role="group" aria-label="{esc(cap_name)}"><div class="ds-bar-chart-grid" aria-hidden="true">{grid}</div><div class="ds-bar-chart-cols">{cols}</div></div>'
            f'<script type="application/json" data-fin-data>{payload}</script></div>')


# ---------------------------------------------------------------- price chart (a port of the chart engine in foundations/ds.js, 1D line view)
def _agg(rows, n):
    if len(rows) <= n: return rows
    out, size = [], len(rows) / n
    for i in range(n):
        a = math.floor(i * size); b = max(a + 1, math.floor((i + 1) * size)); s = rows[a:b]
        out.append([s[-1][0] if i == n - 1 else s[0][0], s[0][1], max(x[2] for x in s), min(x[3] for x in s), s[-1][4]])
    return out


def _nice_ticks(lo, hi, n):
    span = hi - lo
    if not span > 0: return []
    raw = span / (n + 1); mag = 10 ** math.floor(math.log10(raw)); f = raw / mag
    step = (1 if f <= 1 else 2 if f <= 2 else 5 if f <= 5 else 10) * mag
    out, v = [], math.ceil(lo / step) * step
    while v <= hi + 1e-9 and len(out) < n + 1:
        if lo + span * .12 < v < hi - span * .12: out.append(round(v * 100) / 100)
        v += step
    return out[:n]


def _js_round(x):   # JS toFixed rounds half up on the decimal string closely enough for plotting
    return x


def price_chart(cand, prev, ranges_order=('1D', '1W', '1M', '3M', '6M', '1Y', '3Y', '5Y', 'ALL'), labels=None, bare=False, cur='₹', first='1D', types=True):
    """cand = {range: [[time, o, h, l, c, ...], ...]}. cur: the unit before a price ('' for an index). Prints the first range as a line chart that the script redraws; the JSON block carries every range.
    first: the range shown first. '1D' runs on the session clock with a previous-close line; any other range (a daily series such as gold) is spaced evenly, has no previous-close line, and takes its change from the first point.
    types False: no line/candle switch (a series with only closing values)."""
    day = first == '1D'
    rows = [[r[0][:16], r[1], r[2], r[3], r[4]] for r in cand[first]]
    view = _agg(rows, 160); n = len(view); last = view[-1][4]
    hi = max(r[2] for r in view); lo = min(r[3] for r in view)
    top, bot = (max(hi, prev), min(lo, prev)) if day else (hi, lo); span = (top - bot) or 1
    Y = lambda v: 12 + (top - v) / span * 76
    mins = lambda t: int(t[11:13]) * 60 + int(t[14:16])
    X = (lambda i: max(0, min(100, (mins(view[i][0]) - 555) / 375 * 100))) if day else (lambda i: 50 if n == 1 else i / (n - 1) * 100)
    ticks = _nice_ticks(bot, top, 2)
    svg = ''.join(f'<line class="ds-price-chart-grid" x1="0" x2="100" y1="{Y(v):.2f}" y2="{Y(v):.2f}"/>' for v in ticks)
    if day: svg += f'<line class="ds-price-chart-ref" x1="0" x2="100" y1="{Y(prev):.2f}" y2="{Y(prev):.2f}"/>'
    pts = [(X(i), Y(r[4])) for i, r in enumerate(view)]
    if day and (pts[0][0] > .5 or abs(view[0][4] - prev) > .005): pts.insert(0, (0.0, Y(prev)))   # the day's line starts on the previous close (a gap open draws the step), as on the old pages
    svg += '<polyline class="ds-price-chart-line" points="' + ' '.join(f'{x:.2f},{y:.2f}' for x, y in pts) + '"/>'
    area = f'polygon({pts[0][0]:.2f}% 100%,' + ','.join(f'{x:.2f}% {y:.2f}%' for x, y in pts) + f',{pts[-1][0]:.2f}% 100%)'
    ih = max(range(n), key=lambda i: (view[i][2], -i)); il = min(range(n), key=lambda i: (view[i][3], i))
    base = prev if day else view[0][1]; d = last - base; p = d / base * 100; down = last < base
    sg = lambda v: ('+' if v >= 0 else MINUS) + indian(abs(v), 2)
    tags = (f'<span class="ds-price-chart-tag ds-price-chart-tag--high" style="--x:{X(ih):.1f}%;--y:{Y(hi):.1f}%">High <b>{cur}{indian(hi, 2)}</b></span>'
            f'<span class="ds-price-chart-tag ds-price-chart-tag--low" style="--x:{X(il):.1f}%;--y:{Y(lo):.1f}%">Low <b>{cur}{indian(lo, 2)}</b></span>')
    if day: tags += f'<span class="ds-price-chart-tag ds-price-chart-tag--ref" style="--y:{Y(prev):.1f}%">Prev close <b>{indian(prev, 2)}</b></span>'
    tk = ''.join(f'<span class="ds-price-chart-tick" style="--y:{Y(v):.1f}%">{indian(v, 0)}</span>' for v in ticks if not day or abs(Y(v) - Y(prev)) >= 12)   # a tick label too close to the "Prev close" tag is left out
    marks = (f'<span class="ds-price-chart-mark" style="--x:{X(ih):.2f}%;--y:{Y(hi):.2f}%"></span><span class="ds-price-chart-mark" style="--x:{X(il):.2f}%;--y:{Y(lo):.2f}%"></span>'
             f'<span class="ds-price-chart-mark ds-price-chart-mark--end" style="--x:{X(n - 1):.2f}%;--y:{Y(last):.2f}%"></span>')
    if day:
        xl = ''.join(f'<span style="--x:{x}%">{t}</span>' for x, t in zip((0, 24, 48, 72, 100), ('9:15 AM', '10:45 AM', '12:15 PM', '1:45 PM', '3:30 PM')))   # each label sits at its time on the session clock
    else:
        MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        dt = lambda t: t[8:10] + ' ' + MON[int(t[5:7]) - 1]
        xl = ''.join(f'<span>{dt(view[k][0])}</span>' for k in (0, n // 2, n - 1))   # first, middle, last, as the script prints them
    labels = labels or {'ALL': 'All'}
    chips = ''.join(f'<button type="button" aria-pressed="{"true" if k == first else "false"}" data-value="{k}">{labels.get(k, k)}</button>' for k in ranges_order)
    data = {}
    for k in ranges_order:
        if k in cand: data[k] = [[r[0][:16], r[1], r[2], r[3], r[4]] for r in cand[k]]
    payload = json.dumps({'prev': prev, 'ranges': data}, separators=(',', ':'))
    aria = f'Price, {first}, line: first {indian(view[0][1], 2)}, high {indian(hi, 2)}, low {indian(lo, 2)}, last {indian(last, 2)}'
    ext = (' data-ds-price="#price" data-ds-change="#chg"' if bare else '') + ('' if cur == '₹' else f' data-cur="{cur}"')   # the page shows the price above the chart: the readout follows the pointer there
    kind = '<div class="ds-chips" data-ds-chart-type role="group" aria-label="Chart type"><button type="button" aria-pressed="true" data-value="line" aria-label="Line chart"><i class="ds-icon ds-icon--show-chart" aria-hidden="true"></i></button><button type="button" aria-pressed="false" data-value="candle" aria-label="Candle chart"><i class="ds-icon ds-icon--candlestick-chart" aria-hidden="true"></i></button></div>' if types else ''
    return (f'<figure class="ds-price-chart{" ds-price-chart--down" if down else ""}{" ds-price-chart--bare" if bare else ""}" data-ds-chart data-reveal data-range="{first}"{ext}>'
            f'<div class="ds-price-chart-read"><b data-r="price">{cur}{indian(last, 2)}</b><span class="ds-change ds-change--{"down" if down else "up"}" data-r="change">{sg(d)} ({sg(p)}%)</span><span data-r="time">{first}</span></div>'
            f'<div class="ds-price-chart-plot" role="img" aria-label="{aria}" tabindex="0"><div class="ds-price-chart-dots" style="--area:{area}"></div>'
            f'<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{svg}</svg>{tags}{tk}{marks}</div>'
            f'<div class="ds-price-chart-x{" ds-price-chart-x--day" if day else ""}" aria-hidden="true">{xl}</div>'
            f'<div class="ds-price-chart-controls"><div class="ds-chips ds-chips--fill" data-ds-chart-range role="group" aria-label="Chart period">{chips}</div>{kind}</div>'
            f'<script type="application/json">{payload}</script></figure>')


def gauge(score, verdict):
    """The verdict dial (component gauge): three arcs, the current zone lit, a needle. Same geometry as the old page's gauge3."""
    import math
    cx, cy, r = 120, 112, 84
    pt = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    def arc(a0, a1):
        x0, y0 = pt(a0); x1, y1 = pt(a1)
        return 'M%.1f %.1fA%d %d 0 0 1 %.1f %.1f' % (x0, y0, r, r, x1, y1)
    zi = 0 if score < -0.2 else 2 if score > 0.2 else 1
    arcs = ''.join('<path class="ds-gauge-arc ds-gauge-arc--%s%s" d="%s"/>' % (c, ' is-on' if i == zi else '', arc(a0, a1)) for i, (a0, a1, c) in enumerate([(180, 238, 'bear'), (242, 298, 'neu'), (302, 360, 'bull')]))
    labels = ('<text class="ds-gauge-label" x="%d" y="%d" text-anchor="middle">Bearish</text><text class="ds-gauge-label" x="%d" y="%d" text-anchor="middle">Neutral</text>'
              '<text class="ds-gauge-label" x="%d" y="%d" text-anchor="middle">Bullish</text>') % (cx - r, cy + 22, cx, cy - r - 14, cx + r, cy + 22)
    sc = max(-1, min(1, score)); ang = sc / 0.2 * 30 if abs(sc) <= 0.2 else (30 + (sc - 0.2) / 0.8 * 50 if sc > 0 else -30 + (sc + 0.2) / 0.8 * 50)
    z = ('bear', 'neu', 'bull')[zi]
    return ('<figure class="ds-gauge" style="--a:%.1fdeg"><svg viewBox="0 0 240 140" role="img" aria-label="Technical summary: %s">%s%s<g class="ds-gauge-needle"><line x1="%d" y1="%d" x2="%d" y2="%d"/></g>'
            '<circle class="ds-gauge-hub" cx="%d" cy="%d" r="6"/></svg><figcaption class="ds-gauge-verdict ds-gauge-verdict--%s">%s</figcaption></figure>') % (ang, verdict, arcs, labels, cx, cy, cx, cy - r + 20, cx, cy, z, verdict)


# ---------- technicals blocks, shared by the stock and index Technicals pages ----------
_SIG = {'Bullish': 'bull', 'Bearish': 'bear', 'Neutral': 'neu'}


def signal(bear, neu, bull):
    """The bearish / neutral / bullish split bar with its counts (component meter)."""
    parts = ''.join(f'<i class="ds-signal--{k}" style="--n:{n}"></i>' for k, n in (('bear', bear), ('neu', neu), ('bull', bull)) if n > 0)
    return (f'<div class="ds-signal"><p class="ds-signal-bar" role="img" aria-label="{bear} bearish, {neu} neutral, {bull} bullish">{parts}</p>'
            f'<p class="ds-signal-counts"><span class="ds-signal--bear">Bearish <b>{bear}</b></span><span class="ds-signal--neu">Neutral <b>{neu}</b></span><span class="ds-signal--bull">Bullish <b>{bull}</b></span></p></div>')


def meter(title, m, zone):
    """One meter card: m = {rows: [[name, value, signal]], b, s, t, score}; zone(score) gives the verdict word."""
    nn = m['t'] - m['b'] - m['s']; z = zone(m['score'])
    rows = ''.join(f'<li><span>{html.escape(n)}</span><b>{indian(v, 2)}</b><span class="ds-signal-tag ds-signal-tag--{_SIG[sg]}">{sg}</span></li>' for n, v, sg in m['rows'])
    return (f'<div class="ds-card ds-meter"><div class="ds-meter-head"><h3>{title}</h3><b class="ds-signal-tag ds-signal-tag--{_SIG[z]}">{z}</b></div>'
            f'{signal(m["s"], nn, m["b"])}<ul class="ds-meter-list">{rows}</ul></div>')


def tech_panels(ser, meters, zone, first='1D'):
    """Timeframe chips and one panel per timeframe (gauge, signal split, two meters). ser = [(key, label, ...)], meters = {key: {osc, mav}}."""
    chips = ''.join(f'<button type="button" aria-pressed="{"true" if k == first else "false"}" aria-controls="tf-{k}" data-value="{k}">{html.escape(lab)}</button>' for k, lab, *_ in ser)
    panels = ''
    for k, lab, *_ in ser:
        M = meters[k]; b = M['osc']['b'] + M['mav']['b']; s = M['osc']['s'] + M['mav']['s']; t = M['osc']['t'] + M['mav']['t']; nu = t - b - s
        score = (b - s) / t; verdict = zone(score)
        panels += (f'<div id="tf-{k}"{"" if k == first else " hidden"}><div class="ds-card ds-gauge-card" data-reveal>{gauge(score, verdict)}'
                   f'<div>{signal(s, nu, b)}<p class="ds-prose">Across {t} indicators on the {html.escape(lab)} timeframe: {b} bullish, {nu} neutral and {s} bearish signals.</p></div></div>'
                   f'<div class="ds-meters">{meter("Oscillators", M["osc"], zone)}{meter("Moving averages", M["mav"], zone)}</div></div>')
    return chips, panels


def pivot_tables(PIV, LAB, col='Price (₹)', unit='rupees'):
    """Pivot levels by method: chips and one compact table per method on phones, one table with every method on web (layout ds-phone-only / ds-web-only)."""
    pchips = ''.join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" aria-controls="pv-{i}" data-value="{k}">{k}</button>' for i, k in enumerate(PIV))
    ppanels = ''
    for i, (k, vals) in enumerate(PIV.items()):
        rows = ''.join('<tr%s><td>%s</td><td>%s</td></tr>' % (' class="is-key"' if lab == 'Pivot' else '', lab, '–' if v is None else indian(v, 2)) for lab, v in zip(LAB, vals))
        ppanels += (f'<div id="pv-{i}"{"" if i == 0 else " hidden"}><div class="ds-card ds-card--flush"><div class="ds-table ds-table--compact" role="region" aria-label="{k} pivot points" tabindex="0"><table>'
                    f'<caption class="ds-sr-only">{k} pivot points, {unit}</caption><thead><tr><th scope="col">Level</th><th scope="col">{col}</th></tr></thead><tbody>{rows}</tbody></table></div></div></div>')
    prows_all = ''.join('<tr%s><td>%s</td>%s</tr>' % (' class="is-key"' if lab == 'Pivot' else '', lab, ''.join('<td>%s</td>' % ('–' if vals[j] is None else indian(vals[j], 2)) for vals in PIV.values())) for j, lab in enumerate(LAB))
    heads = ''.join(f'<th scope="col">{k}</th>' for k in PIV)
    return (f'<div class="ds-phone-only"><div class="ds-chips" data-ds-switch role="group" aria-label="Pivot method">{pchips}</div>\n{ppanels}</div>\n'
            f'<div class="ds-web-only"><div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="Pivot points by method" tabindex="0"><table><caption class="ds-sr-only">Pivot points by method, {unit}</caption>\n'
            f'<thead><tr><th scope="col">Level</th>{heads}</tr></thead><tbody>{prows_all}</tbody></table></div></div></div>')
