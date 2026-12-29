#!/usr/bin/env python3
"""The calculator pages: the hub (/calculators) and one page for each calculator built so far (/calculators/<name>), on the v2 system.   python3 src/calculators.py

Each calculator page: title and lead, the calculator (components/calculator: sliders, headline, donut with its two parts, a column for each year, the year table), then the sections
of src/calc_content.py, the FAQs, a card to open an account (a side card on web, an inline card on phone and tablet) and links to the next calculators. The page prints a
first answer with the arithmetic of src/calc_engine.py; foundations/ds.js repeats it in the browser; tools/calcverify.py checks the two agree.
The hub lists 114 calculators in nine groups, with a filter: 44 calculators in five groups (the live site's 25, simple and compound interest, and 17 more: returns, savings schemes, salary and tax, trading, option value, position size) and 70 for a bank, the Post Office or a fund house (src/calc_brands.py). A calculator without a page here keeps its address on the live site."""
import logos as LG
import html, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools'))
import render as R
import shell as S
import demat as D
import pricing as P
import calc_engine as E
import calc_content as C
import calc_brands as B   # the bank, Post Office and fund house pages: base pages with the brand's name, in B.PAGES and B.SPECS

ROOT = os.path.dirname(HERE)
EH = html.escape
UPDATED, UPDATED_ISO = '17 Dec 2026', '2026-12-17T10:00:00+05:30'
ONB = S.ONB
MILES = [1e5, 5e5, 1e6, 2.5e6, 5e6, 1e7, 2.5e7, 5e7, 1e8]


# ---------------------------------------------------------------- the calculator card
def num(v): return str(int(v)) if v == int(v) else repr(v)


def seg(i):
    """A choice between a few options, as a chips group the script reads (data-seg)."""
    bs = ''.join(f'<button type="button" aria-pressed="{"true" if v == i["val"] else "false"}" data-value="{v}">{EH(l)}</button>' for v, l in i['opts'])
    return f'<div class="ds-field"><span class="ds-field-label">{EH(i["label"])}</span><div class="ds-chips{" ds-chips--fill" if len(i["opts"]) < 5 else ""}" role="group" aria-label="{EH(i["label"])}" data-seg="{i["k"]}">{bs}</div></div>'


def slider(i, shown=None):
    if i.get('t') == 'seg': return seg(i)
    k = i['k']; cid = 'c-' + k
    pre = f'<span class="ds-field-prefix">{i["pre"]}</span>' if i['pre'] else ''
    suf = f'<span class="ds-field-suffix">{i["suf"]}</span>' if i['suf'] else ''
    log = i['f'] in ('inr', 'num', 'inr2') and i['min'] > 0 and i['max'] / i['min'] >= 300   # a wide amount range runs on a log scale: the range input holds a position from 0 to 1000
    pos = round(math.log(i['val'] / i['min']) / math.log(i['max'] / i['min']) * 1000) if log else i['val']
    lo, hi = (0, 1000) if log else (i['min'], i['max'])
    p = (pos - lo) / (hi - lo) * 100
    end = lambda v: f'{int(v)} Yr' if i['f'] == 'yr' else E.FMT[i['f']](v)
    step = num(i['step'])
    log_attr = f' data-log aria-valuetext="{num(i["val"])}"' if log else ''
    hint = f'<small class="ds-slider-hint" data-o="hint-{k}">{E.hint(i["val"] if shown is None else shown)}</small>' if i['f'] == 'inr' else ''
    track = '' if i.get('box') else (f'<input type="range" aria-label="{EH(i["label"])}, slider" min="{num(lo)}" max="{num(hi)}" step="{1 if log else step}" value="{num(pos)}"{log_attr} style="--p:{E.fx(p, 2)}%">'
                                     f'<small class="ds-slider-ends" aria-hidden="true"><span>{end(i["min"])}</span><span>{end(i["max"])}</span></small>')
    return (f'<div class="ds-slider"><label for="{cid}">{EH(i["label"])}</label>{hint}'
            f'<div class="ds-field-control">{pre}<input id="{cid}" type="number" inputmode="decimal" step="any" min="{num(i["min"])}" max="{num(i["max"])}" value="{num(i["val"])}" data-in="{k}">{suf}</div>{track}</div>')


def spec_json(spec):
    d = dict(kind=spec['kind'], inputs=[dict(k=i['k'], t='seg', val=i['val']) if i.get('t') == 'seg' else dict(k=i['k'], f=i['f'], min=i['min'], max=i['max'], val=i['val']) for i in spec['inputs']],
             head=spec['head'], hf=spec['hf'], sentence=spec['sentence'])
    if spec['kind'] not in E.TOOLS: d.update(names=list(spec['names']), bars=spec['bars'], k3=list(spec['k3']), dn=spec['dn'], cols=list(spec['cols']), kn=list(E.KN[spec['kind']]))
    if spec.get('lo'): d['lo'] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in spec['lo'].items()}
    if spec.get('alt'): d['alt'] = spec['alt']
    if spec.get('ins'): d['ins'] = spec['ins']
    return json.dumps(d, ensure_ascii=False, separators=(',', ':'))


def insights(res, w):
    """A SIP's "what if" cards (the script's insights()): a 10% yearly step-up, starting later, the time to a milestone, today's money."""
    v = res['v']; head = res['head']
    su = E._grow(dict(v, step=10))['head']
    d = max(1, E.rnd(v['yrs'] / 3))
    wv = 0 if d >= v['yrs'] else E._grow(dict(v, yrs=v['yrs'] - d))['head']
    ms = 0
    for m in MILES:
        if m <= head: ms = m
    if not ms: ms = MILES[0]
    q = (1 + v['rate'] / 100) ** (1 / 12) - 1; bal = 0.0; m = 0
    while bal < ms and m < 1200:
        m += 1; bal = (bal + v['amt']) * (1 + q)
    x = dict(w, su=E.inr(su), su_pct='+' + str(E.rnd((su / head - 1) * 100)) + '%', wd=E.yr(d), w_val=E.inr(wv), w_loss=E.inr(head - wv),
             ms=('₹%g lakh' % (ms / 1e5)) if ms < 1e7 else ('₹%g crore' % (ms / 1e7)), ms_t='Over 100 years' if m >= 1200 else E.span(m), real=E.inr(head / 1.06 ** v['yrs']))
    return x


def chart_html(spec, res):
    """The year chart on the financials chart's component (bar-chart): the keys above (the two parts and a third figure for the year picked), paired bars for each year drawn, a right-hand axis. The script (ds.js drawChart) prints the same markup."""
    n0, n1 = spec['names']; k0, k1 = spec.get('kn') or E.KN[spec['kind']]; rows = res['rows']; idx = E.chart_idx(len(rows)); sel = len(idx) - 1
    top = E.nice(max(max(rows[k][4], rows[k][5]) for k in idx)) * 4; st = top / 4
    grid = ''.join(f'<span style="--i:{q}">{E.axis(q * st)}</span>' for q in range(5))
    cols = ''.join(f'<button type="button" aria-pressed="{"true" if j == sel else "false"}" aria-label="Year {rows[k][0]}: {EH(n0)} {E.inr(rows[k][4])}, {EH(n1)} {E.inr(rows[k][5])}" '
                   f'style="--r:{E.fx(rows[k][4] / top, 4)};--p:{E.fx(rows[k][5] / top, 4)}"><i></i><i class="ds-bar-chart-pro"></i><span>Yr {rows[k][0]}</span></button>' for j, k in enumerate(idx))
    r = rows[idx[sel]]; l3, c3 = spec['k3']
    return (f'<div class="ds-bar-chart"><div class="ds-bar-chart-top"><p class="ds-bar-chart-cap" data-o="cap"><b>Year {r[0]}</b> · ₹, K = thousand, L = lakh, Cr = crore</p></div>'
            f'<div class="ds-bar-chart-keys"><button type="button" class="ds-bar-chart-key ds-bar-chart-key--rev" data-series="a" aria-pressed="true"><span data-o="kn-a">{EH(k0)}</span><div><b data-o="k-a">{E.compact(r[4])}</b></div></button>'
            f'<button type="button" class="ds-bar-chart-key ds-bar-chart-key--pro" data-series="b" aria-pressed="true"><span data-o="kn-b">{EH(k1)}</span><div><b data-o="k-b">{E.compact(r[5])}</b></div></button>'
            f'<p class="ds-bar-chart-margin"><span>{EH(l3)}</span><span><b data-o="k-t">{E.compact(r[c3])}</b></span></p></div>'
            f'<div class="ds-bar-chart-plot" role="group" aria-label="{EH(spec["bars"])}, by year"><div class="ds-bar-chart-grid" aria-hidden="true" data-o="grid">{grid}</div><div class="ds-bar-chart-cols" data-o="bars">{cols}</div></div></div>')


def kind_cls(spec, res, loss=False):
    """The card's state classes: is-cost (the second part is a cost you pay: orange), has-pl (the answer is a profit or a loss: green, orange below zero), is-loss (a loss now)."""
    k = spec['kind']
    return (' is-cost' if k in E.COST else '') + (' has-pl' if k in E.PL else '') + (' is-loss' if loss else '')


def split_html(res):
    """A breakdown card's composition bar: the two parts of the whole as a split bar, each named in a legend row. Hidden when the calculator has no split for these inputs; the script (ds.js) keeps it current."""
    sp = res.get('split'); hid = '' if sp else ' hidden'
    (la, va, na), (lb, vb, nb) = sp if sp else (('', '', 0), ('', '', 0))
    pa = na / (na + nb) * 100 if sp else 0.0; pb = 100 - pa if sp else 0.0
    return (f'<div class="ds-calculator-split" data-split{hid}><div class="ds-bar ds-bar--split" role="img" aria-label="{EH(la)} {EH(va)}, {EH(lb)} {EH(vb)}"><i style="--v:{E.fx(pa, 2)}%"></i><i style="--v:{E.fx(pb, 2)}%"></i></div>'
            f'<ul class="ds-legend"><li class="ds-legend--1"><span class="ds-legend-name" data-o="sn-0">{EH(la)}</span><b class="ds-legend-value" data-o="sv-0">{EH(va)}</b></li>'
            f'<li class="ds-legend--2"><span class="ds-legend-name" data-o="sn-1">{EH(lb)}</span><b class="ds-legend-value" data-o="sv-1">{EH(vb)}</b></li></ul></div>')


def inputs_html(spec, res):
    """The card's inputs. A calculator with many (income tax) keeps its main choices on top and folds the rest into groups (spec['groups'], an input's 'grp'), the first group open."""
    one = lambda i: slider(i, None if i.get('t') == 'seg' else res['v'][i['k']])
    out = ''.join(one(i) for i in spec['inputs'] if not i.get('grp'))
    for gid, title, op in spec.get('groups', []):
        out += f'<details class="ds-accordion"{" open" if op else ""}><summary>{EH(title)}</summary><div class="ds-accordion-body">{"".join(one(i) for i in spec["inputs"] if i.get("grp") == gid)}</div></details>'
    return out


def tax_out(spec, res, line):
    """The income tax result: the two regimes as cards (the tax of each, a note saying which saves and by how much, a bar), which are also its tabs; the opened regime shows how its income narrows to the taxable income as bars, then the tax built up line by line; the tax already paid closes the list."""
    v = res['viz']; act = res['pane']; panes = spec['panes']; cls = ('ds-bar--series-1', 'ds-bar--up', 'ds-bar--series-1')
    opts = ''.join(f'<button type="button" class="ds-calculator-opt{" is-best" if i == act else ""}" data-pane="{i}" aria-pressed="{"true" if i == act else "false"}"><span>{EH(nm)}</span>'
                   f'<b data-o="cv-{i}">{EH(v["cmp"][i][0])}</b><small data-o="cc-{i}">{EH(v["cmp"][i][1])}</small><span class="ds-bar" aria-hidden="true"><i style="--v:{E.fx(v["cmp"][i][2], 2)}%"></i></span></button>' for i, (nm, _a, _b) in enumerate(panes))
    bodies = ''
    for i, (nm, a, b) in enumerate(panes):
        bars = ''.join(f'<div class="ds-calculator-bar">{line(j)}<div class="ds-bar {cls[j - a]}" data-bar="{i}-{j - a}" aria-hidden="true"><i style="--v:{E.fx(v["bars"][i][j - a], 2)}%"></i></div></div>' for j in range(a, a + 3))
        bodies += (f'<div class="ds-calculator-pane" data-pane-body="{i}" role="group" aria-label="{EH(nm)} workings"{"" if i == act else " hidden"}><div class="ds-calculator-bars">{bars}</div>'
                   f'<div>{"".join(line(j) for j in range(a + 3, b))}</div></div>')
    tail = ''.join(line(j) for j in range(panes[-1][2], len(res['tool'])))
    return f'<div class="ds-calculator-cmp" role="group" aria-label="Compare the regimes" data-tabs>{opts}</div>{bodies}<div>{tail}</div>'


def tool_card(slug, spec, res, pg):
    """A calculator with a breakdown instead of a donut and a year chart (GST, HRA, stock average, Greeks, gratuity, flat rate, income tax): the answer on top, the inputs, a ruled list of figures."""
    w = E.words(spec, res)
    sentence = E.fill(spec['alt'] if spec.get('alt') and res['x'].get('out') else spec['sentence'], w)
    def line(j): l, v = res['tool'][j]; return f'<p class="ds-calculator-sum"><span data-o="tl-{j}">{EH(l)}</span><b data-o="t-{j}">{EH(v)}</b></p>'
    inner = tax_out(spec, res, line) if spec.get('layout') == 'tax' else '<div>' + ''.join(line(j) for j in range(len(res['tool']))) + '</div>'
    return (f'<div class="ds-card ds-calculator{kind_cls(spec, res, res.get("loss"))}" data-ds-calculator="{spec["kind"]}"><div class="ds-calculator-body"><div class="ds-calculator-panel">'
            f'<div class="ds-calculator-top"><p class="ds-calculator-head"><span data-o="head-label">{EH(E.fill(spec["head"], w))}</span><b data-o="head">{w["head"]}</b></p>'
            f'<button class="ds-button ds-button--secondary ds-button--sm" type="button" data-ds-calc-reset>Reset</button></div>'
            f'<p class="ds-calculator-note" data-o="sentence" aria-live="polite">{EH(sentence)}</p>'
            f'<div class="ds-calculator-out">{split_html(res)}{inner}</div></div>'
            f'<div class="ds-calculator-in">{inputs_html(spec, res)}</div></div>'
            f'<script type="application/json" data-ds-calc-spec>{spec_json(spec)}</script></div>')


def calc_card(slug, spec, res, pg):
    if spec['kind'] in E.TOOLS: return tool_card(slug, spec, res, pg)
    spec = dict(spec, ins=pg.get('ins')); orig = spec   # the script gets the starting spec, and swaps in the loss wording itself
    loss = bool(res['x'].get('loss') and spec.get('lo'))
    if loss: spec = dict(spec, names=spec['lo']['names'], dn=spec['lo']['dn'], cols=spec['lo']['cols'], kn=spec['lo']['kn'])
    w = E.words(spec, res)
    a, b = res['parts']; t = a + b
    sb = b / t * 100 if t else 0.0; sa = 100 - sb
    n0, n1 = spec['names']
    sentence = E.fill(spec['alt'] if spec.get('alt') and res['x'].get('out') else spec['sentence'], w)
    arcs = (f'<circle class="ds-donut-slice ds-donut-slice--1" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:{E.fx(sa, 2)};--o:0.00"/>'
            f'<circle class="ds-donut-slice ds-donut-slice--2" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:{E.fx(sb, 2)};--o:{E.fx(sa, 2)}"/>')
    donut = (f'<div class="ds-donut ds-donut--lg" role="img" aria-label="{EH(n0)} {w["a"]}, {EH(n1)} {w["b"]}"><svg viewBox="0 0 36 36" aria-hidden="true"><circle class="ds-donut-track" cx="18" cy="18" r="15.9155" pathLength="100"/>{arcs}</svg>'
             f'<div class="ds-donut-label"><b data-o="share">{E.fx(sb, 1)}%</b><span data-o="dn">{spec["dn"]}</span></div></div>')
    leg = ''.join(f'<li class="ds-legend--{j + 1}"><span class="ds-legend-name" data-o="n-{j}">{EH(n)}</span><b class="ds-legend-value" data-o="v-{j}">{w["a" if j == 0 else "b"]}</b>'
                  f'</li>' for j, n in enumerate(spec['names']))
    sum_row = f'<p class="ds-calculator-sum"><span>{EH(spec["sum"])}</span><b data-o="sum">{w["sum"]}</b></p>' if spec.get('sum') else ''
    cell = lambda x: f'<td><span class="ds-web-only">{E.inr(x)}</span><span class="ds-phone-only">{E.compact(x)}</span></td>'   # a phone reads ₹1.67L, a wide screen the full amount
    rows = ''.join(f'<tr><th scope="row">{r[0]}</th>{cell(r[1])}{cell(r[2])}{cell(r[3])}</tr>' for r in res['rows'])
    th = ''.join(f'<th scope="col"{" data-o=" + chr(34) + "th-2" + chr(34) if j == 2 else ""}>{EH(c)}</th>' for j, c in enumerate(spec['cols']))
    return (f'<div class="ds-card ds-calculator{kind_cls(spec, res, loss)}" data-ds-calculator="{spec["kind"]}"><div class="ds-calculator-body"><div class="ds-calculator-panel">'
            f'<div class="ds-calculator-top"><p class="ds-calculator-head"><span data-o="head-label">{EH(E.fill(spec["head"], w))}</span><b data-o="head">{w["head"]}</b></p>'
            f'<button class="ds-button ds-button--secondary ds-button--sm" type="button" data-ds-calc-reset>Reset</button></div>'
            f'<p class="ds-calculator-note" data-o="sentence" aria-live="polite">{EH(sentence)}</p>'
            f'<div class="ds-calculator-out"><div class="ds-legend-card" data-ds-linked>{donut}<ul class="ds-legend">{leg}</ul></div>{sum_row}</div></div>'
            f'<div class="ds-calculator-in">{"".join(slider(i, res["v"][i["k"]]) for i in spec["inputs"])}</div>'
            f'<div class="ds-calculator-chart">{chart_html(spec, res)}'
            f'<details class="ds-accordion"><summary>Year-by-year table</summary><div class="ds-accordion-body"><div class="ds-card ds-card--flush"><div class="ds-table ds-table--even" role="region" aria-label="{EH(spec["name"])}: year by year" tabindex="0"><table>'
            f'<caption class="ds-sr-only">{EH(spec["name"])}: year by year</caption><thead><tr>{th}</tr></thead><tbody data-o="rows">{rows}</tbody></table></div></div>'
            f'<button class="ds-button ds-button--secondary ds-button--sm ds-calculator-all" type="button" data-ds-calc-all aria-expanded="false" hidden>Show all years</button></div></details></div></div>'
            f'<script type="application/json" data-ds-calc-spec>{spec_json(orig)}</script></div>')


def cards_of(res, spec, w):
    x = insights(res, w)
    items = ''.join(f'<div class="ds-stat"><dt data-o="i-l-{k}">{EH(E.fill(t["l"], x))}</dt><dd><span data-o="i-v-{k}">{EH(E.fill(t["v"], x))}</span><small data-o="i-n-{k}">{EH(E.fill(t["n"], x))}</small></dd></div>' for k, t in enumerate(spec['ins']))
    return f'<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--phone-1 ds-stats--web-4">{items}</dl>'


# ---------------------------------------------------------------- the sections
def ctbl(label, head, rows, text):
    """A table in a flush card (the pricing page's). Every column stays on a phone: a table that fits its width shows as it is, one that does not scrolls sideways under its sticky first column and fades at the edge that has more. A table of words (ds-table--prose) keeps 288px a column and a label 128 to 200px, so a cell is two or three lines at most and the table scrolls sideways instead of squeezing words. """
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    tr = ''.join('<tr>' + ''.join(f'<th scope="row">{c}</th>' if j == 0 else f'<td>{c}</td>' for j, c in enumerate(r)) + '</tr>' for r in rows)
    kind = ' ds-table--text ds-table--compact ds-table--prose' if text else ' ds-table--compact'
    return (f'<div class="ds-card ds-card--flush"><div class="ds-table{kind}" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></div>')


def block(b):
    t = b[0]
    if t == 'p': return f'<p class="ds-prose">{b[1]}</p>'
    if t == 'ul': return '<div class="ds-prose"><ul>' + ''.join(f'<li>{x}</li>' for x in b[1]) + '</ul></div>'
    if t == 'h3': return f'<h3>{b[1]}</h3>'
    if t == 'note': return f'<p class="ds-asof">{b[1]}</p>'
    if t == 'steps': return D.steps(b[1], stack=True)
    if t == 'formula': return f'<p class="ds-card ds-calculator-formula">{b[1]}</p>'
    if t == 'table': return ctbl(b[1], b[2], b[3], b[4])
    if t == 'matrix': return ctbl(b[1][0], b[1][1], b[1][2], False)
    if t == 'features': return D.features(b[1], 2, plain=True)
    if t == 'cards3': return D.features(b[1], 3, plain=True)
    raise ValueError(t)


def faq_html(items, h2):
    """The FAQ list of S.faq_section, but an answer may hold a link (the schema's text is the same words without the tags)."""
    acc = ''.join(f'<details class="ds-accordion" name="faq"{" open" if i == 0 else ""}><summary>{EH(q)}</summary><div class="ds-accordion-body"><p>{a}</p></div></details>' for i, (q, a) in enumerate(items))
    return f'<section class="ds-section" id="faq"><h2>{h2}</h2><div>{acc}</div></section>\n'


def ld(slug, pg, spec):
    url = f'{S.DOMAIN}/calculators/{slug}'
    org = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO}
    page = {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': pg['title'], 'description': pg['desc'], 'inLanguage': 'en-IN', 'dateModified': UPDATED_ISO,
            'publisher': {'@id': S.DOMAIN + '/#org'}, 'breadcrumb': {'@id': url + '#crumbs'}, 'mainEntity': {'@id': url + '#app'}}
    app = {'@type': 'WebApplication', '@id': url + '#app', 'name': spec['name'], 'description': pg['lead'], 'url': url, 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Any', 'browserRequirements': 'Requires JavaScript',
           'inLanguage': 'en-IN', 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'INR'}, 'publisher': {'@id': S.DOMAIN + '/#org'}}
    crumbs = {'@type': 'BreadcrumbList', '@id': url + '#crumbs', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': S.DOMAIN + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Calculators', 'item': S.DOMAIN + '/calculators'},
        {'@type': 'ListItem', 'position': 3, 'name': spec['name'], 'item': url}]}
    faq = {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', a)}} for q, a in pg['faqs']]}
    return json.dumps({'@context': 'https://schema.org', '@graph': [org, page, app, crumbs, faq]}, ensure_ascii=False, indent=1)


def chrome(crumb_items, bar=True):
    """The header, footer and bottom bar every calculator page shares (the footer's link tabs come from the stock page, as on the pricing page)."""
    S.reset()
    stock = open(os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    hdr = S.header([('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE'), ('/indices/nifty-50', 'N', 'Nifty 50', 'NIFTY · NSE · INDEX')])
    cr = lambda: S.crumbs(crumb_items)
    foot = S.footer(cr(), None, None, tab('ft-2'), tab('ft-3'), None, '')
    return hdr, cr(), foot, S.bottom_bar('Account opening', '₹0', 'Open account', mirror=False)


def rail_card(slug):
    """The side cards, as on Groww: "Popular Calculators" (twelve, most used first) and a second card for this calculator's own topic: the fund houses' SIP calculators beside a fund calculator, the others of its group beside the rest."""
    group = next(r[3] for r in C.REG if r[0] == slug)
    bank = {'fd-calculator': 'fd', 'rd-calculator': 'rd', 'ppf-calculator': 'ppf'}.get(slug)   # the main FD, RD and PPF calculators point to the same calculator at each bank
    if bank: group = bank
    if group in ('invest', 'funds'): second = [x for x in C.FUNDS if x[0] != slug]
    elif group in ('fd', 'rd', 'ppf'): second = [(r[0], r[1]) for r in C.REG if r[3] == group and r[0] != slug][:10]   # the same calculator at the other banks, the most searched first
    else: second = [(r[0], r[1]) for r in C.REG if r[3] == group and r[0] != slug]
    skip = {slug} | {s for s, _ in second}
    popular = [(s, C.NAME[s]) for s in C.ORDER if s not in skip][:12]
    card = lambda title, items, foot='', cls='': (f'<div class="ds-card ds-card--flush{cls}"><div class="ds-card-head"><h3>{title}</h3></div><ul class="ds-calculator-list">'
                                          + ''.join(f'<li><a href="/calculators/{s}">{C.list_name(s, n)}</a></li>' for s, n in items) + f'</ul>{foot}</div>')
    return card('Popular Calculators', popular, '<a class="ds-card-foot" href="/calculators">All calculators</a>') + (card(C.SIDE[group], second, '', ' ds-calculator-side') if second else '')


def page(slug):
    pg = B.PAGES.get(slug) or C.PAGES[slug]; spec = B.SPECS.get(slug) or E.SPECS[slug]; res = E.run(spec, {}); w = E.words(spec, res)
    url = f'/calculators/{slug}'
    hdr, cr, foot, bar = chrome([('Home', '/'), ('Calculators', '/calculators'), (spec['name'], None)])
    tabs = S.page_tabs([(f'/calculators/{s}', C.NAME[s].replace(' Calculator', ''), s == slug) for s in pg['family']], 'Related calculators') if len(pg['family']) > 1 else ''
    top = (f'<section id="top" aria-label="{EH(spec["name"])}"><div class="ds-price-block"><h1 class="ds-price-block-title">{EH(pg["h1"])} <span>{EH(pg["tail"])}</span></h1>'
           f'</div></section>\n' + tabs)   # the calculator comes first: the lead sentence follows it, in the same section
    secs = [('calculator', 'Calculator')]
    main = (f'<section class="ds-section" id="calculator"><h2 class="ds-sr-only">{EH(spec["name"])}</h2>\n{calc_card(slug, spec, res, pg)}\n<p class="ds-asof">{EH(pg["note"])} Last updated {UPDATED}.</p>\n<p class="ds-prose">{EH(pg["lead"])}</p></section>\n')
    if pg.get('ins'):
        secs.append(('what-if', 'What if'))
        main += D.section('what-if', pg['ins_h2'], cards_of(res, pg, w), pg['ins_intro'])
    for sec in pg['sections']:
        secs.append((sec['id'], sec['nav']))
        main += D.section(sec['id'], sec['h2'], '\n'.join(block(b) for b in sec['blocks']), band=sec.get('band', False))
    secs.append(('faq', 'FAQs'))
    main += faq_html(pg['faqs'], f'{EH(spec["name"])} FAQs')
    main += S.cta_card(pg['cta'] + ' with Indiabulls', 'Open a free Demat account in minutes · paperless KYC · flat ₹11 per executed order', 'Open a Demat account')
    main += f'<div class="ds-calculator-more">{rail_card(slug)}</div>\n'   # phone and tablet: the side cards move to the end of the page
    rail = S.rail(pg['cta'], 'Open a demat account', 'Open a Demat account', 'Open a free account and start investing in minutes.',
                  ['Mutual fund SIPs from ₹100 a month', '100% digital, paperless onboarding', 'Flat ₹11 per executed order'], extra=rail_card(slug), legal=False)
    secbar = S.secbar_plain(spec['name'], secs, '#calculator')
    base = '../../../'
    return (S.head(pg['title'], pg['desc'], S.DOMAIN + url, ld(slug, pg, spec), base, None, '', UPDATED_ISO, pg['title'].replace(' | Indiabulls', ' | Indiabulls Securities'))
            + S.body(base, hdr, cr, top + secbar, main, rail, foot, bar, spacious=True))


# ---------------------------------------------------------------- the hub
HUB_TITLE = 'Financial Calculators: SIP, Lumpsum, EMI and More | Indiabulls'
HUB_DESC = 'Free financial calculators from Indiabulls Securities: SIP, lumpsum, FD, RD, PPF, EMI, brokerage, margin and more, for banks and fund houses too.'
HUB_FAQS = [
    ('Are these calculators free?', 'Yes. Every calculator is free, needs no sign-in and runs in your browser, so the numbers you enter stay on your device.'),
    ('How accurate are the results?', 'They are exact for the inputs and the method each page describes, but they are estimates of the future. Returns are assumptions you choose, and taxes, fees and costs are left out unless a page says it includes them.'),
    ('Which calculator should I start with?', 'To invest a fixed amount every month, use the SIP calculator. For a sum you have now, use the lumpsum calculator. To compare loans, use the EMI calculator, and to know the cost of a trade before you place it, use the brokerage calculator.'),
    ('What return rate should I enter?', 'There is no right number and returns are never guaranteed. Try a cautious rate, a middle one and a hopeful one, and plan so the cautious case still meets your goal.'),
    ('What is the best investment calculator for a mutual fund?', 'For a mutual fund, start with the SIP calculator for a monthly investment, the lumpsum calculator for a one-time amount, the step-up SIP calculator if your investment will rise each year and the SWP calculator for a monthly income. The CAGR calculator measures the return a fund has given.'),
    ('Which calculators help me compare a deposit, a SIP and a loan?', 'Use the FD, RD and PPF calculators for fixed-return savings, the SIP and lumpsum calculators for market-linked investing and the EMI calculator for what a loan will cost each month. Putting the same amount and years into each shows how they differ.'),
    ('How is a SIP different from a lumpsum?', 'A SIP invests a fixed amount every month, so you invest from your income and your average cost evens out. A lumpsum invests the whole amount at once, so all of it starts earning from day one. Each page has a table that compares the two.'),
    ('Do these calculators include tax and charges?', 'No. They show the value before tax, exit loads and fund expenses, so that you can compare plans on the same footing. Your return after tax and charges will be lower.'),
    ('Is there an FD, RD, PPF or SIP calculator for my bank or fund house?', 'Yes. There is a page for each of 21 banks and the Post Office (FD, RD and PPF, for the banks listed) and for ten fund houses (SIP). They use the same calculation as the main calculators, so you type in the rate your bank or scheme gives. They do not show any bank’s or fund’s own rates or returns.'),
    ('Can I rely on the results for a decision?', 'Use them to compare options and size a plan. For a financial decision, check the terms of the product and, if you need it, speak to a qualified adviser.'),
]


def hub():
    url = '/calculators'
    hdr, cr, foot, bar = chrome([('Home', '/'), ('Calculators', None)])
    chips = ('<div class="ds-chips" data-ds-chipfilter="#calc-list" role="group" aria-label="Filter calculators by type"><button type="button" aria-pressed="true" data-value="all">All</button>'
             + ''.join(f'<button type="button" aria-pressed="false" data-value="{g}">{EH(t)}</button>' for g, t, _ in C.GROUPS) + '</div>')
    secs = []; groups = ''
    for g, t, blurb in C.GROUPS:
        items = [r for r in C.REG if r[3] == g]
        li = ''.join(f'<li data-filter="{g}"><a href="/calculators/{s}">{LG.tile(n, size="") if LG.symbol(n) else D.icon(C.ICON[s])}<div><h3>{n}</h3><p>{EH(d)}</p></div></a></li>' for s, n, d, _ in items)
        groups += f'<section class="ds-section" id="{g}" data-ds-filter-group><h2>{EH(t)}</h2><p class="ds-prose">{EH(blurb)}</p><ul class="ds-calculator-grid">{li}</ul></section>\n'
        secs.append((g, t.split(' and ')[0]))
    secs.append(('choose', 'Which one'))
    secs.append(('faq', 'FAQs'))
    top = ('<section id="top" aria-label="Calculators"><div class="ds-price-block"><h1 class="ds-price-block-title">Calculators <span>to Plan, Invest and Trade</span></h1>'
           '<p class="ds-price-block-lead">Free tools to estimate returns, plan withdrawals, compare loans and know the cost of a trade. Choose a calculator, change the numbers and read the answer.</p></div></section>\n'
           + S.secbar_plain('Calculators', secs, '#calc-list'))
    main = f'<section class="ds-section" id="find"><h2 class="ds-sr-only">Find a calculator</h2>{chips}</section>\n<div id="calc-list">{groups}</div>\n<p class="ds-asof" data-ds-empty hidden>No calculators match this filter.</p>\n'
    pick = lambda *s: ' · '.join(f'<a class="ds-link" href="/calculators/{x}">{C.NAME[x]}</a>' for x in s)
    rows = [['Invest a fixed amount every month', pick('sip-calculator')], ['Raise my SIP as my income grows', pick('step-up-sip-calculator')],
            ['Invest a sum I have now', pick('lumpsum-calculator')], ['Take a regular income from my investments', pick('swp-calculator')],
            ['Compare returns over different periods', pick('cagr-calculator')], ['Save in a bank deposit', pick('fd-calculator', 'rd-calculator')],
            ['Save for the long term in a government scheme', pick('ppf-calculator')], ['Know what a loan will cost each month', pick('emi-calculator')],
            ['Know what a trade will cost before I place it', pick('brokerage-calculator')],
            ['Check a deposit or SIP for my own bank or fund house', ' · '.join(f'<a class="ds-link" href="#{g}">{t}</a>' for g, t in (('fd', 'Bank FD'), ('rd', 'Bank RD'), ('ppf', 'Bank PPF'), ('funds', 'Fund house SIP')))]]
    main += D.section('choose', 'Which Calculator Do You Need?', P.tbl('Which calculator to use for what you want to do', ['I want to', 'Use the'], rows, '', None, True),
                      'Start from what you want to do. Each calculator opens with a sensible example, so you can read an answer straight away.')
    main += S.faq_section(HUB_FAQS, 'Calculator FAQs')
    main += S.cta_card('Put the numbers to work')
    main += '<p class="ds-asof">Calculators give estimates for the inputs you enter, not advice or an offer. Investments in the securities market are subject to market risks.</p>\n'
    faq = {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in HUB_FAQS]}
    org = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO}
    lst = {'@type': 'ItemList', 'name': 'Calculators', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': re.sub('&amp;', '&', r[1]), 'url': f'{S.DOMAIN}/calculators/{r[0]}'} for i, r in enumerate(C.REG)]}
    page_ = {'@type': 'CollectionPage', '@id': S.DOMAIN + url + '#page', 'url': S.DOMAIN + url, 'name': HUB_TITLE, 'description': HUB_DESC, 'inLanguage': 'en-IN', 'dateModified': UPDATED_ISO, 'publisher': {'@id': S.DOMAIN + '/#org'},
             'breadcrumb': {'@id': S.DOMAIN + url + '#crumbs'}, 'mainEntity': {'@id': S.DOMAIN + url + '#list'}}
    lst['@id'] = S.DOMAIN + url + '#list'
    crumbs = {'@type': 'BreadcrumbList', '@id': S.DOMAIN + url + '#crumbs', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': S.DOMAIN + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Calculators', 'item': S.DOMAIN + url}]}
    ldj = json.dumps({'@context': 'https://schema.org', '@graph': [org, page_, lst, crumbs, faq]}, ensure_ascii=False, indent=1)
    base = '../../'
    return (S.head(HUB_TITLE, HUB_DESC, S.DOMAIN + url, ldj, base, None, '', UPDATED_ISO, 'Financial Calculators | Indiabulls Securities')
            + S.body(base, hdr, cr, top, main, None, foot, bar, spacious=True))


def write():
    out = os.path.join(ROOT, 'pages', 'calculators'); os.makedirs(out, exist_ok=True)
    n = 0; names = []
    s = hub(); open(os.path.join(out, 'index.html'), 'w').write(s); n += len(s); names.append('calculators/index')
    for slug in list(C.PAGES) + list(B.PAGES):
        d = os.path.join(out, slug); os.makedirs(d, exist_ok=True)
        s = page(slug); open(os.path.join(d, 'index.html'), 'w').write(s); n += len(s); names.append(f'calculators/{slug}/index')
    return n, names


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {len(names)} calculator pages ({n:,} bytes)')
