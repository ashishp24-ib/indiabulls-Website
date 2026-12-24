"""Mutual fund details page (/mutual-funds/<slug>), laid out like the stock page: price block and chart, then sections, with the account card at the side.
Facts: src/mf_data.py (the app's fund screen). NAV history: src/mf_nav.json. Run: python3 src/mf.py"""
import datetime, html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'src'), os.path.join(ROOT, 'tools')]
import shell as S
import render as R
import mf_data as DATA

E = html.escape
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
NAV = [(datetime.date.fromisoformat(d), v) for d, v in json.load(open(os.path.join(ROOT, 'src', 'mf_nav.json')))['nav']]
YEARS = (1, 2, 3, 5, 10)
SHORT = {'Aditya Birla SL PSU Equity Fund': 'ABSL'}   # column heads in the side-by-side table: the fund house's first word, or this


def day(d): return f'{d.day} {MON[d.month - 1]} {d.year}'
def rs(v, dec=0): return '₹' + R.indian(v, dec)
def sign(v, dec=2): return ('+' if v >= 0 else '−') + f'{abs(v):.{dec}f}%'
def chg(v, dec=2): return f'<span class="ds-change ds-change--plain ds-change--{"up" if v >= 0 else "down"}">{sign(v, dec)}</span>'


def num(v):
    if v is None:
        return '—'
    return f'<span class="ds-change ds-change--plain ds-change--{"up" if v >= 0 else "down"}">{"" if v >= 0 else "−"}{abs(v):.1f}</span>'


def at(d):
    """The last NAV on or before a date."""
    return [p for p in NAV if p[0] <= d][-1]


def back(years):
    end = NAV[-1][0]
    return end.replace(year=end.year - years, day=min(end.day, 28) if end.month == 2 else end.day)


def cagr(years=None):
    """Annualised return to the last NAV, from the NAV history; None years: since the first NAV."""
    a = NAV[0] if years is None else at(back(years)); b = NAV[-1]
    n = (b[0] - a[0]).days / 365.25 if years is None else years
    return ((b[1] / a[1]) ** (1 / n) - 1) * 100


PEERS = {k: [(datetime.date.fromisoformat(d), v) for d, v in rows] for k, rows in json.load(open(os.path.join(ROOT, 'src', 'mf_peers_nav.json')))['nav'].items()}


def sip(years, amt, hist=None):
    """amt on the first NAV day of each of the 12 × years months before the last NAV: (invested, value now)."""
    hist = hist or NAV
    end, units = hist[-1][0], 0.0
    for m in range(12 * years, 0, -1):
        k = end.year * 12 + end.month - 1 - m
        first = datetime.date(k // 12, k % 12 + 1, 1)
        units += amt / next(v for d, v in hist if d >= first)
    return 12 * years * amt, units * hist[-1][1]


def once(years, amt, hist=None):
    hist = hist or NAV
    return amt, amt / [v for d, v in hist if d <= back(years)][-1] * hist[-1][1]


# real NAVs of SBI Gold Fund (Direct, Growth), the gold comparison in the calculator
GOLD = [(datetime.date.fromisoformat(d), v) for d, v in json.load(open(os.path.join(ROOT, 'src', 'mf_gold_nav.json')))['nav']]


def per_rupee(hist):
    """Value of each rupee put into one fund's history, for each mode and period."""
    return {'sip': {y: sip(y, 1, hist)[1] / sip(y, 1, hist)[0] for y in YEARS}, 'once': {y: once(y, 1, hist)[1] for y in YEARS}}


def peer_average():
    """Value per rupee of the similar funds, for each mode and period, averaged over those whose NAVs reach back that far."""
    out = {'sip': {}, 'once': {}}
    for y in YEARS:
        old = [h for h in PEERS.values() if h[0][0] <= back(y)]
        out['sip'][y] = sum(sip(y, 1, h)[1] / sip(y, 1, h)[0] for h in old) / len(old)
        out['once'][y] = sum(once(y, 1, h)[1] for h in old) / len(old)
    return out


def series():
    """The chart's ranges as [date, o, h, l, c] rows. Long ranges keep one NAV a week, so the page stays light."""
    end = NAV[-1][0]
    since = lambda days: [p for p in NAV if p[0] >= end - datetime.timedelta(days=days)]
    weekly = lambda rows: rows[::-5][::-1]
    out = {'1M': since(31), '6M': since(183), '1Y': since(365), '3Y': weekly(since(1096)), '5Y': weekly(since(1826)), 'ALL': weekly(NAV)}
    return {k: [[d.isoformat(), v, v, v, v] for d, v in rows] for k, rows in out.items()}


def chips(name, items):
    """A chip row that shows one panel: items [(panel id, label)], the first pressed."""
    b = ''.join(f'<button type="button" aria-pressed="{"true" if k == 0 else "false"}" aria-controls="{i}" data-value="{i}">{t}</button>' for k, (i, t) in enumerate(items))
    return f'<div class="ds-chips" data-ds-switch role="group" aria-label="{name}">{b}</div>'


def section(sid, h2, body):
    return f'<section class="ds-section" id="{sid}"><h2>{h2}</h2>{body}</section>\n'


def stats(rows, cols=4, extra=''):
    return f'<dl class="ds-stats{extra} ds-stats--web-{cols}">' + ''.join(S.stat(k, v) for k, v in rows) + '</dl>'


def table(label, head, rows, web_only=(), more=0):
    """The design system table in its card. web_only: column numbers left off a phone. more: rows shown before "See more"."""
    cls = lambda k: ' class="ds-web-only"' if k in web_only else ''
    th = ''.join(f'<th scope="col"{cls(k)}>{h}</th>' for k, h in enumerate(head))
    tr = ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(f'<td{cls(k)}>{v}</td>' for k, v in enumerate(r[1:], 1)) + '</tr>' for r in rows)
    hide = f' data-ds-more="{more}"' if more else ''
    foot = '<button class="ds-card-foot" type="button" data-ds-more-btn>See more</button>' if more else ''
    return (f'<div class="ds-card ds-card--flush"{hide}><div class="ds-table" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>{foot}</div>')


def name_cell(name, sub='', symbol=None, href=None):
    """Logo tile and name, with a grey line under it, as in the stock page's tables. symbol: a listed company's, for its logo; the initial stands in if it does not load."""
    small = f'<small>{E(sub)}</small>' if sub else ''
    mark = f'<span class="ds-avatar ds-avatar--sm" aria-hidden="true">{E(name[0])}</span>'
    if symbol:
        mark = (f'<span class="ds-avatar ds-avatar--sm ds-avatar--logo"><img src="https://image.ibullssecurities.com/company-logos/80/{symbol.lower()}.webp" alt="" width="32" height="32" loading="lazy" '
                f'onerror="this.replaceWith(document.createTextNode(\'{name[0]}\'))"></span>')
    text = f'<a href="{href}">{E(name)}</a>' if href else f'<span>{E(name)}{small}</span>'   # the link sits straight in the cell, so it reads as plain text
    return f'<span class="ds-table-name">{mark}{text}</span>'


# the fifth part onwards: a colour of its own, set as the fourth chart colour on that arc and row only
MORE_COLOURS = ('--chart-up', '--p-danger-300', '--chart-bar-selected')


def donut(label, parts, shown=5):
    """The stock page's shareholding card: donut, and a legend with a bar for each part. There are four chart colours; parts five to
    seven borrow theirs from MORE_COLOURS, and any beyond that share the last. A list longer than `shown` folds behind See more."""
    own = lambda k: f'--chart-4:var({MORE_COLOURS[min(k - 5, len(MORE_COLOURS) - 1)]})' if k > 4 else ''
    row = lambda k: ' style="%s"' % own(k) if k > 4 else ''
    off, arcs = 0.0, ''
    for k, (_, v) in enumerate(parts, 1):
        arcs += f'<circle class="ds-donut-slice ds-donut-slice--{min(k, 4)}" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:{max(v - 0.9, 0.5):.2f};--o:{off:.2f};{own(k)}"/>'
        off += v
    leg = ''.join(f'<li class="ds-legend--{min(k, 4)}"{row(k)}><span class="ds-legend-name">{E(nm)}</span><b class="ds-legend-value">{v:.1f}%</b><span class="ds-bar" aria-hidden="true" style="--v:{v:.1f}%"><i></i></span></li>'
                  for k, (nm, v) in enumerate(parts, 1))
    aria = label + ': ' + ', '.join(f'{nm} {v}%' for nm, v in parts)
    fold = len(parts) > shown
    more = f' data-ds-more="{shown}"' if fold else ''
    return (f'<div class="ds-card ds-card--flush"{more} data-ds-linked data-reveal><div class="ds-card-head ds-legend-card"><div class="ds-donut ds-donut--lg" role="img" aria-label="{E(aria)}"><svg viewBox="0 0 36 36" aria-hidden="true">'
            f'<circle class="ds-donut-track" cx="18" cy="18" r="15.9155" pathLength="100"/>{arcs}</svg><div class="ds-donut-label"><b>{parts[0][1]:.1f}%</b><span>{parts[0][0]}</span></div></div>'
            f'<ul class="ds-legend">{leg}</ul></div>' + ('<button class="ds-card-foot" type="button" data-ds-more-btn>See more</button>' if fold else '') + '</div>')


def ext(url, label):
    return f'<a class="ds-link" href="{url}" target="_blank" rel="noopener">{E(label)} <i class="ds-icon ds-icon--open-in-new" aria-hidden="true"></i></a>'


def compare_picker(label, funds):
    """The funds beside this one, each with a box; Compare lays the chosen ones side by side (initCompare). funds: (name, logo, 1Y, 3Y, 5Y, size, expense), this fund first."""
    dash = lambda v: num(v) if v is not None else '—'
    rows = ''
    for k, (name, sym, y1, y3, y5, size, exp) in enumerate(funds):
        lock = ' checked disabled' if k == 0 else (' checked' if k == 1 else '')
        mine = ' class="is-on"' if k == 0 else ''
        rows += (f'<tr{mine}><th scope="row"><label class="ds-compare-pick"><input type="checkbox" data-f="{k}"{lock}><i aria-hidden="true"></i>{name_cell(name, "This fund" if k == 0 else "", sym)}</label></th>'
                 f'<td>{dash(y1)}</td><td>{dash(y3)}</td><td class="ds-web-only">{R.indian(size, 0)}</td></tr>')
    cell = lambda k, v: f'<td data-f="{k}"{"" if k < 2 else " hidden"}>{v}</td>'
    head = ''.join(f'<th scope="col" data-f="{k}"{"" if k < 2 else " hidden"}>{E(SHORT.get(x[0], x[0].split()[0]))}</th>' for k, x in enumerate(funds))
    side = ''.join(f'<tr><th scope="row">{t}</th>' + ''.join(cell(k, fn(x)) for k, x in enumerate(funds)) + '</tr>' for t, fn in (
        ('1Y returns', lambda x: dash(x[2])), ('3Y returns', lambda x: dash(x[3])), ('5Y returns', lambda x: dash(x[4])), ('Fund size', lambda x: rs(x[5]) + ' Cr')))
    return (f'<div class="ds-compare" data-ds-compare><div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}</caption>'
            f'<thead><tr><th scope="col">Fund</th><th scope="col">1Y</th><th scope="col">3Y</th><th scope="col" class="ds-web-only">Size (₹ Cr)</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<button class="ds-card-foot" type="button" data-compare aria-expanded="false" aria-controls="compare-side">Compare</button></div>'
            f'<div class="ds-card ds-card--flush" id="compare-side" hidden><div class="ds-table" role="region" aria-label="Chosen funds side by side" tabindex="0"><table><caption class="ds-sr-only">Chosen funds side by side</caption>'
            f'<thead><tr><th scope="col"><span class="ds-sr-only">Measure</span></th>{head}</tr></thead><tbody>{side}</tbody></table></div></div></div>')


def slug(name):
    """A fund page's address from its name."""
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def rated(stars):
    """A rating as a number and a solid yellow star, the same in light and dark."""
    return (f'{stars} <span class="ds-star" aria-hidden="true"></span>'
            '<span class="ds-sr-only"> out of 5 stars</span>')


def icon_row(icon, label):
    """An icon tile and a name, the row of a side list."""
    return (f'<span class="ds-table-name"><span class="ds-avatar ds-avatar--sm" aria-hidden="true"><i class="ds-icon ds-icon--sm ds-icon--{icon.replace("_", "-")}"></i></span>'
            f'<span>{E(label)}</span></span>')


def side_list(title, links, more=None, sticky=False):
    """A side card of links, the design system's calculator list: links [(address, logo or icon with the name)], more: the (address, text) at its foot."""
    li = ''.join(f'<li><a href="{h}">{mark}</a></li>' for h, mark in links)
    foot = f'<a class="ds-card-foot" href="{more[0]}">{more[1]}</a>' if more else ''
    side = ' ds-calculator-side' if sticky else ''
    return f'<div class="ds-card ds-card--flush{side}"><div class="ds-card-head"><h3>{title}</h3></div><ul class="ds-calculator-list">{li}</ul>{foot}</div>'


def side_rank(title, funds, more):
    """A side card ranking funds by 3-year return: funds [(name, logo, 3Y or None, address)], the address None for the page's own fund.
    The rank is among the funds listed; one without a 3-year figure goes last, unranked."""
    order = sorted(funds, key=lambda x: (x[2] is None, -(x[2] or 0)))
    rows = ''
    for k, (name, sym, y3, href) in enumerate(order, 1):
        on = '' if href else ' class="is-on"'
        place = str(k) if y3 is not None else '\u2012'   # the figure dash is as wide as a digit, so the logos stay in line
        cell = name_cell(name, '' if href else 'This fund', sym, href).replace(
            '<span class="ds-table-name">', f'<span class="ds-table-name"><span><span class="ds-sr-only">Rank </span>{place}</span>', 1)
        rows += f'<tr{on}><th scope="row">{cell}</th><td>{chg(y3) if y3 is not None else "—"}</td></tr>'
    return (f'<div class="ds-card ds-card--flush"><div class="ds-card-head"><h3>{title}</h3></div><div class="ds-table" role="region" aria-label="{title}" tabindex="0">'
            f'<table data-ds-rowlink><caption class="ds-sr-only">{title}</caption><thead><tr><th scope="col">Rank and fund</th><th scope="col">3Y</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div><a class="ds-card-foot" href="{more[0]}">{more[1]}</a></div>')


def manager_card(m, opened):
    """One manager as a card that folds: initials, name and start date on top; inside, the record and the other schemes."""
    initials = ''.join(w[0] for w in m['name'].split()[:2])
    body = f'<p><b>Education</b><br>{m["education"]}</p><p><b>Experience</b><br>{m["experience"]}</p>'
    if m.get('also'):
        link = lambda x: f'<span class="ds-table-name"><a href="/mutual-funds/{slug(x)}">{E(x)}</a></span>'
        rows = ''.join(f'<tr><th scope="row">{link(x)}</th></tr>' for x in m['also'])
        label = f'Other schemes {E(m["name"])} manages'
        body += (f'<div class="ds-card ds-card--flush" data-ds-more="3"><div class="ds-table" role="region" aria-label="{label}" tabindex="0"><table data-ds-rowlink><caption class="ds-sr-only">{label}</caption>'
                 f'<thead><tr><th scope="col">Also manages</th></tr></thead><tbody>{rows}</tbody></table></div><button class="ds-card-foot" type="button" data-ds-more-btn>See more</button></div>')
    return (f'<details class="ds-accordion ds-accordion--card"{" open" if opened else ""}><summary><span class="ds-table-name"><span class="ds-avatar ds-avatar--sm" aria-hidden="true">{E(initials)}</span>'
            f'<span>{E(m["name"])}<small>Since {m["since"]}</small></span></span></summary><div class="ds-accordion-body">{body}</div></details>')


def returns_widget(name, amounts, factors, against, first_years=3):
    """The app's return calculator: monthly SIP or one-time, an amount slider, the past period, and what it would be worth; then every period in a table.
    factors: {mode: {years: value of each rupee put in}} from the NAV history; the script (initReturns) does only the multiplication.
    against: [(key, bar label, {mode: {years: value per rupee}})], drawn beside the fund as columns of money put in and gain or loss.
    amounts: {mode: (default, min, max, step, field label)}. The default state is printed, so it reads without script."""
    amt, lo, hi, step, label = amounts['sip']
    put = lambda y: amt * 12 * y
    worth = lambda y: put(y) * factors['sip'][y]
    pill = lambda y: f'ds-change ds-change--{"up" if factors["sip"][y] >= 1 else "down"}'
    pc = lambda y: sign((factors['sip'][y] - 1) * 100)
    years = list(factors['sip'])
    mode = ''.join(f'<button type="button" aria-pressed="{"true" if k == "sip" else "false"}" data-value="{k}">{t}</button>' for k, t in (('sip', 'Monthly SIP'), ('once', 'One-time')))
    period = ''.join(f'<button type="button" aria-pressed="{"true" if y == first_years else "false"}" data-value="{y}" aria-label="{y} year{"s" if y > 1 else ""}">{y}Y</button>' for y in years)
    on = ' class="is-on"'
    biggest = max(max(put(y), worth(y)) for y in years)
    pair = lambda y: (f'<span class="ds-returns-bar{" is-loss" if factors["sip"][y] < 1 else ""}" aria-hidden="true"><i style="--w:{put(y) / biggest:.3f}"></i>'
                      f'<i style="--w:{worth(y) / biggest:.3f}"></i></span>')
    rows = ''.join(f'<tr data-y="{y}"{on if y == first_years else ""}><th scope="row">{y} year{"s" if y > 1 else ""}</th><td class="ds-web-only" data-o="put">{rs(put(y))}</td><td data-o="worth">{rs(worth(y))}</td><td class="ds-web-only">{pair(y)}</td>'
                   f'<td><span class="ds-change ds-change--plain ds-change--{"up" if factors["sip"][y] >= 1 else "down"}" data-o="pct">{pc(y)}</span></td></tr>' for y in years)
    bars = [('fund', 'This fund', factors)] + against
    top_value = max(max(put(first_years), put(first_years) * fx['sip'][first_years]) for _, _, fx in bars)
    def column(key, label, fx):
        inv, val = put(first_years), put(first_years) * fx['sip'][first_years]
        p = (fx['sip'][first_years] - 1) * 100
        return (f'<li class="ds-column{" is-loss" if val < inv else ""}" data-s="{key}"><b>{rs(val)}</b><small class="ds-change ds-change--plain ds-change--{"up" if p >= 0 else "down"}">{sign(p)}</small><span class="ds-column-bar" style="--r:{max(inv, val) / top_value:.3f}"><i style="--in:{min(inv, val) / max(inv, val):.3f}"></i></span>'
                f'<em>{label}</em></li>')
    key = ('<ul class="ds-column-key"><li>Invested</li><li>Gain</li><li data-o="losskey"' + ('' if any(fx['sip'][first_years] < 1 for _, _, fx in bars) else ' hidden') + '>Loss</li></ul>')
    graph = ('<figure class="ds-returns-graph" aria-label="Invested amount and returns, compared">'
             '<ul class="ds-columns ds-columns--returns">' + ''.join(column(*b) for b in bars) + '</ul>' + key + '</figure>')
    spec = json.dumps({'against': {key: {k: {str(yy): round(x, 6) for yy, x in v.items()} for k, v in fx.items()} for key, _, fx in against},
                       'amounts': {k: list(v) for k, v in amounts.items()}, 'factors': {k: {str(y): round(x, 6) for y, x in v.items()} for k, v in factors.items()}}, separators=(',', ':'))
    y = first_years
    return (f'<div class="ds-returns" data-ds-returns><div class="ds-card ds-returns-calc">'
            f'<div class="ds-returns-top"><div class="ds-returns-in"><div class="ds-chips" data-r="mode" role="group" aria-label="Investment type">{mode}</div>'
            f'<div class="ds-slider"><label for="ret-amt" data-o="label">{label}</label><span class="ds-slider-hint">Drag to set</span><div class="ds-field-control"><span class="ds-field-prefix">₹</span>'
            f'<input id="ret-amt" type="number" inputmode="numeric" min="{lo}" max="{hi}" step="any" value="{amt}"></div>'
            f'<input type="range" aria-label="{label}, slider" min="{lo}" max="{hi}" step="{step}" value="{amt}" style="--p:{(amt - lo) / (hi - lo) * 100:.2f}%">'
            f'<small class="ds-slider-ends" aria-hidden="true"><span data-o="min">{rs(lo)}</span><span data-o="max">{rs(hi)}</span></small></div>'
            f'<div class="ds-returns-period"><span>Over the past</span><div class="ds-chips" data-r="years" role="group" aria-label="Over the past">{period}</div></div></div>'
            f'<div class="ds-returns-side">'
            f'<div class="ds-returns-out" aria-live="polite"><span>Investment of <b data-o="invested">{rs(put(y))}</b> would have become</span>'
            f'<div><b data-o="value">{rs(worth(y))}</b><span class="{pill(y)}" data-o="change">{pc(y)}</span></div></div>'
            + graph + '</div>'
            f'<div class="ds-returns-cta"><a class="ds-button ds-button--primary ds-button--sm" href="https://stocks-onboarding.indiabullssecurities.com" rel="noopener">Start SIP</a><a class="ds-button ds-button--secondary ds-button--sm" href="https://stocks-onboarding.indiabullssecurities.com" rel="noopener">Invest one-time</a></div></div></div>'
            f'<details class="ds-accordion ds-accordion--card"><summary><span>Returns for every period<small>{", ".join(str(y) for y in years[:-1])} and {years[-1]} years</small></span></summary><div class="ds-accordion-body">'
            f'<div class="ds-table" role="region" aria-label="Value of the investment in {E(name)} over each period" tabindex="0"><table><caption class="ds-sr-only">Value of the investment in {E(name)} over each period</caption>'
            f'<thead><tr><th scope="col">Over the past</th><th scope="col" class="ds-web-only">Total investment</th><th scope="col">Would’ve become</th><th scope="col" class="ds-web-only">Historic returns</th><th scope="col">Returns</th></tr></thead><tbody>{rows}</tbody></table></div></div></details>'
            f'<script type="application/json">{spec}</script></div>')


def faqs(f):
    nav, when = NAV[-1][1], day(NAV[-1][0]); n = f['name']; who = f['managers']
    inv, val = sip(3, 5000)
    return [
        (f'What is the NAV of {n}?', f'The NAV was {rs(nav, 2)} on {when}. A mutual fund NAV is published once every business day.'),
        (f'What returns has {n} given?', f'To {when}, the annualised return was {sign(f["returns"][1], 1)} over 1 year, {sign(f["returns"][3], 1)} over 3 years and {sign(f["returns"][5], 1)} over 5 years. Past performance does not tell what the fund will return.'),
        (f'What would a ₹5,000 monthly SIP in {n} be worth after 3 years?', f'A SIP of ₹5,000 a month over the 3 years to {when} put in {rs(inv)} and was worth {rs(val)}.'),
        (f'What is the minimum SIP amount for {n}?', f'The minimum SIP is {rs(f["min_sip"])}.'),
        (f'What is the expense ratio of {n}?', f'The expense ratio is {f["expense"]}%, GST included. It is taken from the fund’s assets every day and is already reflected in the NAV.'),
        (f'Is there an exit load or lock-in in {n}?', f'The exit load is {f["exit_load"].rstrip(".")}. The fund has no lock-in period.'),
        (f'How are gains from {n} taxed?', ' '.join(f['tax'])),
        (f'What is the fund size (AUM) of {n}?', f'The fund size was {rs(f["size_cr"])} crore on {when}.'),
        (f'What are the P/E and P/B ratios of {n}?', f'The portfolio has a P/E ratio of {f["ratios"][0][1]} and a P/B ratio of {f["ratios"][1][1]}.'),
        (f'How do I redeem {n}?', 'Place a redemption request for the units you want to sell. The money is paid to your bank account, usually within three working days for equity funds. An exit load applies to units held for less than 30 days.'),
        (f'Who manages {n}?', ' '.join(f'{m["name"]} has managed the fund since {m["since"]}.' for m in who)),
        (f'Is {n} a high-risk fund?', f'Yes. Its risk level is {f["risk"].lower()}. It is a thematic equity fund that invests mainly in public sector companies, so it depends on one theme more than a diversified fund does.'),
    ]


def build():
    S.reset()
    f = DATA.FUND; n, short = f['name'], f['short']; amc, rta = f['amc'], f['rta']
    url = f'{S.DOMAIN}/mutual-funds/{f["slug"]}'
    nav, prev, when = NAV[-1][1], NAV[-2][1], day(NAV[-1][0])
    pct = f['day_pct']; down = pct < 0
    ret, avg, rank = f['returns'], f['category_avg'], f['rank']
    title = f'{short} Direct Growth: NAV & Returns | Indiabulls'
    desc = f'{n}: NAV {rs(nav, 2)} on {when}, {f["headline_3y"]}% a year over 3 years. See SIP returns, holdings, expense ratio, exit load and fund manager.'
    iso = NAV[-1][0].isoformat() + 'T23:00:00+05:30'
    info = lambda label, text: f'{label} {S.info(text, "About " + label)}'

    # ---------------- head, in the stock page's order: logo and actions, the small line, the name, the headline figure, the date, the chart
    mark = ('<span class="ds-avatar ds-avatar--lg ds-avatar--logo"><img src="https://image.ibullssecurities.com/company-logos/80/sbin.webp" '
            f'alt="{E(f["house"])} logo" width="44" height="44" fetchpriority="high" decoding="async" onerror="this.replaceWith(document.createTextNode(\'S\'))"></span>')
    secs = [('overview', 'Overview'), ('calculator', 'Calculator'), ('holdings', 'Holdings'), ('analysis', 'Analysis'), ('ranking', 'Returns'), ('costs', 'Costs and tax'),
            ('compare', 'Compare'), ('manager', 'Management'), ('about', 'Fund house'), ('pros-cons', 'Pros and cons'), ('how', 'How to invest'), ('faq', 'FAQs')]
    chart = R.price_chart(series(), prev, ranges_order=('1M', '6M', '1Y', '3Y', '5Y', 'ALL'), bare=True, first='3Y', types=False)
    chart = chart.replace(' data-ds-price="#price" data-ds-change="#chg"', '')   # the headline is the 3-year return, so hovering the chart must not overwrite it
    top = (f'<section id="top" aria-label="{n} returns">\n<div class="ds-price-block">\n  <div class="ds-price-block-top">{mark}<div class="ds-price-block-actions">'
           f'<button class="ds-icon-button ds-icon-button--outline" type="button" aria-label="Share this page" data-ds-copy="{url}" data-ds-share><i class="ds-icon ds-icon--share" aria-hidden="true"></i></button>'
           f'<a class="ds-icon-button ds-icon-button--outline" href="{S.LOGIN}" rel="noopener" aria-label="Add to watchlist"><i class="ds-icon ds-icon--bookmark" aria-hidden="true"></i></a></div></div>\n'
           f'  <span class="ds-price-block-sym">{f["category"]} · {f["sub"]} · {f["risk"]} risk · {rated(f["rating"])}</span>\n'
           f'  <h1 class="ds-price-block-title">{n} <span>NAV</span></h1>\n'
           f'  <div class="ds-price-block-price"><b class="ds-price-block-ltp ds-change--plain ds-change--{"down" if f["headline_3y"] < 0 else "up"}">{f["headline_3y"]}%</b>'
           f'<span class="ds-price-block-per">3Y annualised</span><span class="ds-change ds-change--{"down" if down else "up"} ds-change--plain">{sign(pct)} 1D</span></div>\n'
           f'  <p class="ds-asof">NAV {rs(nav, 2)} as of {when}</p>\n</div>\n' + chart + '\n</section>\n' + S.secbar_plain(short, secs, '#overview'))

    # ---------------- sections
    about_h = lambda title, text: f'{title} {S.info(text, "About " + title)}'
    overview = section('overview', about_h(f'{short} overview', 'The NAV, size, rating, smallest investment and costs of this scheme.'),
                       stats([(info(f'NAV, {when}', 'The price of one unit, published once every business day.'), rs(nav, 2)),
                              (info('Fund size', 'The money the scheme manages, also called AUM.'), rs(f['size_cr']) + ' Cr'),
                              (info('Rating', 'Out of five stars.'), rated(f['rating'])),
                              (info('Min. SIP / one-time', 'The smallest monthly instalment, and the smallest single investment.'), f'{rs(f["min_sip"])} / {rs(f["min_first"])}'),
                              (info('Expense ratio', 'The yearly fee for running the fund, GST included. The NAV is after this fee.'), f'{f["expense"]}%'),
                              (info('Exit load', f['exit_load']), f['exit_load'].split()[0])], 3))
    def deposit_value(y):
        """Value of each rupee in a deposit at the assumed rate: put in monthly, or all at the start."""
        m = (1 + f['fd_rate'] / 100) ** (1 / 12) - 1
        return sum((1 + m) ** k for k in range(1, 12 * y + 1)) / (12 * y), (1 + f['fd_rate'] / 100) ** y
    deposit = {mode: {y: deposit_value(y)[k] for y in YEARS} for k, mode in enumerate(('sip', 'once'))}
    calc = section('calculator', about_h(f'{short} return calculator', 'What an amount invested in the past would be worth now.'), returns_widget(n,
                   {'sip': (5000, f['min_sip'], 100000, 500, 'Monthly investment'), 'once': (50000, f['min_first'], 1000000, 5000, 'Investment')},
                   {'sip': {y: sip(y, 1)[1] / sip(y, 1)[0] for y in YEARS}, 'once': {y: once(y, 1)[1] for y in YEARS}},
                   [('peers', 'Category\u00a0avg.', peer_average()), ('fd', 'Bank FD', deposit), ('gold', 'Gold', per_rupee(GOLD))])
                   + f'<p class="ds-asof">Actual NAVs to {when}, before exit load and tax. Category avg.: the PSU funds under Compare. Bank FD at {f["fd_rate"]:g}% a year. Gold: SBI Gold Fund, Direct plan.</p>'
                   + S.links('Learn more:', [('/calculators/sip-calculator', 'SIP calculator'), ('/calculators/lumpsum-calculator', 'Lumpsum calculator')]))
    splits = {k: (t, parts) for k, t, parts in f['split']}
    holdings = section('holdings', f'{short} holdings ({f["holdings_count"]})',
                       table(f'Largest holdings of {n}', ['Name', 'Sector', 'Instrument', 'Assets'],
                             [[name_cell(c, sy, sy), sec, 'Equity', f'{w:.2f}%'] for c, sy, sec, w in f['holdings']], web_only=(1, 2), more=5))
    top5 = sum(h[3] for h in f['holdings'][:5]); top10 = sum(h[3] for h in f['holdings'][:10])
    tips = {'P/E ratio': 'Price of the shares held against their yearly earnings.', 'P/B ratio': 'Price of the shares held against their book value.',
            'Alpha': 'Return above or below what the benchmark explains.', 'Beta': 'How far the fund moves when its benchmark moves. 1 means the same.',
            'Sharpe': 'Return for each unit of total risk. Higher is better.', 'Sortino': 'Return for each unit of downside risk. Higher is better.'}
    analysis = section('analysis', about_h(f'{short} holdings analysis', 'How the money is split, and the portfolio ratios.'),
                       chips('Split by', [('split-asset', 'Equity and cash'), ('split-cap', 'Market cap'), ('split-sector', 'Sectors')])
                       + ''.join(f'<div id="split-{k}"{"" if k == "asset" else " hidden"}>{donut(*splits[k])}</div>' for k in ('asset', 'cap', 'sector'))
                       + '<h3>Advanced ratios</h3>' + stats([('Top 5 holdings', f'{top5:.1f}%'), ('Top 10 holdings', f'{top10:.1f}%')] + [(info(k, tips[k]), v) for k, v in f['ratios']])
                       + '<h3>Minimum investments</h3>' + stats([('First investment', rs(f['min_first'])), ('Additional investment', rs(f['min_more'])), ('Monthly SIP', rs(f['min_sip']))], 3))

    old = (NAV[-1][0] - NAV[0][0]).days / 365.25
    yearly = {1: ret[1], 3: ret[3], 5: ret[5], 10: cagr(10), 'all': ret['all']}
    def total(r, k):   # an annualised figure as the whole gain over the period
        return None if r is None else ((1 + r / 100) ** (old if k == 'all' else k) - 1) * 100
    cols = [(1, '1Y'), (3, '3Y'), (5, '5Y'), (10, '10Y'), ('all', 'All')]
    def rtab(kind):
        shown = lambda r, k: num(r if kind == 'annualised' else total(r, k))
        return table(f'{n} returns and rank in its category, {kind}', [''] + [t for _, t in cols],
                     [['Fund returns'] + [shown(yearly[k], k) for k, _ in cols], ['Category avg.'] + [shown(avg[k], k) for k, _ in cols], ['Rank in category'] + [str(rank[k] or '—') for k, _ in cols]])
    ranking = section('ranking', about_h(f'{short} returns and ranking', 'Returns beside the category average, and the rank in the category.'),
                      chips('Return type', [('ret-ann', 'Annualised'), ('ret-abs', 'Absolute')]) + f'<div id="ret-ann">{rtab("annualised")}</div><div id="ret-abs" hidden>{rtab("absolute")}</div>'
                      + f'<p class="ds-asof">Figures in percent, to {when}. Category: {f["category"]} {f["sub"]}.</p>')
    costs = section('costs', about_h('Expense ratio, exit load and tax', 'What you pay to hold and to sell.'),
                    stats([('Expense ratio', f'{f["expense"]}%<small>A year, GST included</small>'),
                           ('Exit load', '0.50%<small>If redeemed within 30 days</small>'),
                           ('Stamp duty', '0.005%<small>On investment, from 1 July 2020</small>')], 3, ' ds-stats--tiles ds-stats--read ds-stats--phone-1')
                    + '<h3>Tax on returns</h3>'
                    + table(f'Tax on returns from {n}', ['If you redeem', 'Tax'], [['Within 1 year', '20%'], ['After 1 year', '12.5%']])
                    + '<p class="ds-asof">After 1 year, only returns above ₹1.25 lakh in a financial year are taxed.</p>'
                    + S.links('Learn more:', [('/calculators/income-tax-calculator', 'Income tax calculator')]))
    funds = [(short, 'sbin', ret[1], ret[3], ret[5], f['size_cr'], f['expense'])] + f['peers']
    compare = section('compare', 'Compare similar funds', compare_picker(f'{n} compared with other PSU funds', funds)
                      + '<p class="ds-asof">Direct Growth plans. Annualised returns in percent. Choose funds, then Compare to see them side by side.</p>')
    manager = section('manager', 'Fund management', ''.join(manager_card(m, k == 0) for k, m in enumerate(f['managers'])))
    about_text = (f'{n} is a thematic equity mutual fund from {f["house"]}. It invests mainly in shares of public sector undertakings (PSUs), companies in which the government holds a majority stake. {f["objective"]}')
    link = lambda url, text: f'<a class="ds-link" href="{url}" target="_blank" rel="noopener">{E(text)}</a>'
    phones = ' / '.join(f'<a class="ds-link" href="tel:{"".join(c for c in t if c.isdigit())}">{t}</a>' for t in amc['phone'].split(' / '))
    contacts = (f'<p><b>{E(f["house"])}</b><br>{E(amc["address"])}<br>{phones}<br>{link("https://" + amc["web"], amc["web"])}</p>'
                f'<p><b>Custodian</b><br>{E(rta["custodian"])}</p>'
                f'<p><b>Registrar and transfer agent</b><br>{E(rta["name"])}, {E(rta["address"])}<br>'
                f'<a class="ds-link" href="mailto:{rta["email"]}">{rta["email"]}</a><br>{link("https://" + rta["web"], rta["web"])}</p>')
    about = section('about', 'Fund house and objective',
                    f'<div class="ds-clamp"><p>{about_text}</p><button type="button" class="ds-link" aria-expanded="false">Read more</button></div>'
                    + stats([('Rank by total assets', amc['rank']), ('Total AUM', '₹' + R.indian(amc['aum_cr'], 0) + ' Cr'), ('Incorporated', amc['since']),
                             ('Benchmark', f['benchmark']), ('Other plan', E(f['other_plan'])), ('Scheme document', ext('https://' + amc['web'], 'SBI MF website'))], 3)
                    + f'<h3>Fund house contact details</h3><div class="ds-prose">{contacts}</div>')

    pros = ['Consistently top ranked fund', f'Lower expense ratio: {f["expense"]}%', 'Consistently higher annualised returns than category average for the past 1Y and 3Y']
    cons = ['5Y and 10Y annualised returns lower than category average']
    case = lambda kind, items: f'<div class="ds-card ds-card--flush ds-points ds-points--{kind}"><ul>' + ''.join(f'<li><p>{E(x)}</p></li>' for x in items) + '</ul></div>'
    proscons = section('pros-cons', f'{short} pros and cons', chips('Pros or cons', [('case-pros', f'Pros ({len(pros)})'), ('case-cons', f'Cons ({len(cons)})')])
                       + f'<div id="case-pros">{case("up", pros)}</div><div id="case-cons" hidden>{case("risk", cons)}</div>')
    explore = section('explore', 'Other funds to explore',
                      table('Other funds to explore', ['Fund', 'Rating', '3Y returns'], [[name_cell(a_, b_, s_), rated(r), chg(v) if v is not None else '—'] for a_, b_, r, v, s_ in f['explore']]))
    takeaways = section('takeaways', f'{short}: key takeaways', '<div class="ds-prose"><ul>'
                        f'<li>NAV was <b>{rs(nav, 2)}</b> on {when}.</li><li>Returned {ret[3]}% a year over 3 years against a category average of {avg[3]}%.</li>'
                        f'<li>Expense ratio is {f["expense"]}% and the minimum SIP is {rs(f["min_sip"])}.</li><li>Exit load is 0.50% within 30 days; there is no lock-in.</li>'
                        f'<li>Very high risk: it invests mainly in one theme, public sector companies.</li></ul></div>')
    steps = [('Open an account', 'Open a free Demat and trading account.'), ('Complete KYC', 'Finish your KYC online with PAN and Aadhaar.'),
             ('Pick SIP or one-time', f'Search for {short}. SIP from {rs(f["min_sip"])}.'), ('Pay', 'Units are allotted at the applicable NAV.')]
    how = section('how', f'How to invest in {short}', '<div class="ds-card"><ol class="ds-steps">' + ''.join(f'<li><div><b>{t}</b><p>{x}</p></div></li>' for t, x in steps) + '</ol>'
                  f'<aside class="ds-cta ds-cta--inline" aria-label="Open a demat account"><div><h3>Start a SIP from {rs(f["min_sip"])}</h3><p>Paperless KYC, fully online</p></div>'
                  f'<a class="ds-button ds-button--primary" href="{S.ONB}" rel="noopener">Open a Demat account</a></aside></div>'
                  + S.links('Also see:', [('/calculators/mutual-fund-returns-calculator', 'Mutual fund returns calculator'), ('/calculators/step-up-sip-calculator', 'Step-up SIP calculator'), ('/open-demat-account', 'Open Demat account')]))
    qa = faqs(f)
    faq = S.faq_section(qa, f'{short} FAQs')
    closing = '<p class="ds-asof">Mutual fund investments are subject to market risks. Read all scheme related documents carefully before investing.</p>\n'

    crumbs = [('Home', '/'), ('Mutual funds', '/mutual-funds'), (n, None)]
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'en-IN', 'dateModified': iso},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': t, 'item': S.DOMAIN + (h or f'/mutual-funds/{f["slug"]}')} for k, (t, h) in enumerate(crumbs)]},
        {'@type': 'InvestmentFund', 'name': n, 'url': url, 'identifier': f['isin'], 'provider': {'@type': 'Organization', 'name': f['house']}, 'category': f'{f["category"]} {f["sub"]}'},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': x}} for q, x in qa]}]}, ensure_ascii=False, indent=1)

    stock = open(os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    popular = [('/ipo', 'Upcoming IPOs'), ('/open-demat-account', 'Open Demat Account'), ('/stock', 'Stocks A to Z'), ('/indices', 'All indices'), ('/calculators', 'Calculators')]
    base = '../../../'
    hdr = S.header([('/mutual-funds/' + f['slug'], 'S', n, 'Mutual fund'), ('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE')])
    cr = lambda: S.crumbs(crumbs)
    similar = side_rank('PSU funds by 3Y returns', [(short, 'sbin', ret[3], None)] + [(x[0], x[1], x[3], f'/mutual-funds/{slug(x[0])}') for x in f['peers']],
                        ('/mutual-funds/category/psu', 'See more<span class="ds-sr-only"> PSU funds</span>'))
    kinds = (('Large Cap', 'apartment'), ('Mid Cap', 'bar_chart'), ('Small Cap', 'show_chart'), ('Flexi Cap', 'tune'), ('ELSS Tax Saver', 'shield'), ('Index', 'monitoring'))
    tools = side_list('Other fund categories', [(f'/mutual-funds/category/{slug(k)}', icon_row(icon, f'{k} funds')) for k, icon in kinds], ('/mutual-funds/category', 'See more<span class="ds-sr-only"> fund categories</span>'), sticky=True)
    # phone and tablet have no side column, so the two lists close the page there, as on the calculator pages
    more_lists = f'<div class="ds-calculator-more">{similar}{tools}</div>'
    main = overview + calc + holdings + analysis + ranking + costs + compare + manager + about + proscons + explore + takeaways + how + faq + closing + more_lists
    # not indexed until the NAV and portfolio feeds are connected: the figures stop at AS_OF and some are stand-ins
    head = S.head(title, desc, url, ld, base, None, '', iso, title).replace('content="index, follow, max-image-preview:large, max-snippet:-1"', 'content="noindex, follow"', 1)
    rail = S.rail('Invest in this fund', button='Start SIP', bullets=[f'SIP from {rs(f["min_sip"])} a month', '100% digital, paperless onboarding', 'SEBI registered stock broker'],
                  more=('/calculators/sip-calculator', 'Plan your SIP'), extra=similar + tools, legal=False)
    # both ways to invest in the side card; a phone has them in the bar at the bottom
    one_time = lambda cls: f'<a class="ds-button ds-button--secondary{cls}" href="{S.ONB}" rel="noopener">Invest one-time</a>'
    assert '>Start SIP</a>' in rail
    rail, gone = re.subn(r'\n?\s*<a href="/calculators/sip-calculator">Plan your SIP</a>', '', rail)
    assert gone == 1
    rail = rail.replace('>Start SIP</a>', '>Start SIP</a>' + one_time(' ds-button--block'), 1)
    # the phone's bar: the 3-year return in place of the NAV, and both buttons
    tone = 'down' if f['headline_3y'] < 0 else 'up'
    bar = (f'<div class="ds-bottom-bar"><div><small>3Y annualised</small><b class="ds-change--plain ds-change--{tone}">{f["headline_3y"]}%</b></div>'
           f'<a class="ds-button ds-button--primary" href="{S.ONB}" rel="noopener">Start SIP</a>'
           f'<a class="ds-button ds-button--secondary" href="{S.ONB}" rel="noopener">Invest</a></div>\n')
    return (head + S.body(base, hdr, cr(), top, main, rail, S.footer(cr(), 'Popular', popular, tab('ft-2'), tab('ft-3'), day(NAV[-1][0]), 'NAV history: AMFI.'),
                          bar))


def write():
    assert NAV[-1][0].isoformat() == DATA.AS_OF
    p = os.path.join(ROOT, 'pages', 'mutual-funds', DATA.FUND['slug'], 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = build(); open(p, 'w').write(s)
    return len(s), ['mutual-funds/' + DATA.FUND['slug'] + '/index']


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {", ".join(names)} ({n:,} bytes)')
