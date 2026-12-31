#!/usr/bin/env python3
"""Gold Rate Today in one city (/gold-rates/gold-rate-today-in-<city>) on the v2 system, for the place gold_data.use() set (Mumbai by default): price block, chart, tables, tools, guide, FAQs and a side card.

Research: reference/gold-research/SEO-SERP-RESEARCH.md (16 Dec 2026): topics and structure only; no competitor rate, text or picture is used.
Rates and history are the owner's own figures (src/gold_data.py, from Gold Price page.html). Every number printed in the text, the tables, the FAQs and the
schema comes from that one module, so they always agree. Built from components and patterns only: no page-only classes, no inline style except custom properties.
"""
import logos as LG
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shell as S
import render as R
import gold_data as G
import demat as DM   # the section, feature-list, table and steps printers the demat page already uses

E = html.escape
MINUS = R.MINUS
ONB = S.ONB
inr = R.indian
rs = lambda v, d=0: '₹' + inr(v, d)
PL = G.PLACE; CN = PL['name']; BENCH = PL['bench']      # the place this run prints (gold_data.use(name) sets it); Mumbai is the benchmark city
URL = S.DOMAIN + f'/gold-rates/gold-rate-today-in-{PL["slug"]}'
STATE_HREF = f'/gold-rates/gold-rate-today-in-{G.SLUG(PL["state"])}' if PL['has_state'] else '/gold-rates'    # the state page this city sits under
BASE = '../../../'
T, Y = G.TODAY, G.YESTERDAY

TITLE = f'Gold Rate Today in {CN}: 24K, 22K & 18K Price | Indiabulls'
DESC = (f"Gold rate in {CN} today ({G.ASOF}): 24K {rs(T[24], 0)}, 22K {rs(T[22], 0)} and 18K {rs(T[18], 0)} per gram. Change from yesterday, 10-day history, "
        "making charge and GST calculator.")


def chgc(v, text):
    k = 'up' if v > 0 else 'down' if v < 0 else 'flat'
    return f'<span class="ds-change ds-change--plain ds-change--{k}">{text}</span>'


def sg(v, d=2): return ('+' if v >= 0 else MINUS) + inr(abs(v), d)


def sgp(v): return ('+' if v > 0 else MINUS if v < 0 else '') + f'{abs(v):.2f}%'


# ---------------------------------------------------------------- derived numbers (one place, so text, tables, FAQs and schema agree)
D1 = {k: T[k] - Y[k] for k in T}                       # change per gram since yesterday
P1 = {k: D1[k] / Y[k] * 100 for k in T}
MTD = G.MONTHS[0][5]; NOV = G.MONTHS[1][5]
RATIO = T[24] / G.SILVER_G
COST = {}                                              # the cost calculator at its defaults (10 g, 24K, 14% making)
_b = T[24] * 10; _m = _b * .14; _g = (_b + _m) * G.GST
COST.update(base=_b, making=_m, gst=_g, hall=G.HALLMARK, phys=_b + _m + _g + G.HALLMARK, etf_fee=_b * G.ETF_FEE, etf=_b + _b * G.ETF_FEE)
COST['save'] = COST['phys'] - COST['etf']
def _join(xs): return ', '.join(xs[:-1]) + ' and ' + xs[-1] if len(xs) > 1 else xs[0]


# the cities in the table that match this one (nearest first, at most three) and the one that differs most
SAME = [c for c in PL['nearby'] if any(r[0] == c and r[3] == T[24] for r in G.CITIES)][:3]
_far = [(r[0], r[3] - T[24]) for r in G.CITIES if r[0] != CN and r[3] != T[24]]
FAR, FAR_D = max(_far, key=lambda x: abs(x[1])) if _far else (None, 0)
CMP = '; '.join(([f'{_join(SAME)} match{"" if len(SAME) > 1 else "es"} {CN} today'] if SAME else []) +
                ([(f'{FAR} is' if sum(1 for _, x in _far if x == FAR_D) < 3 else f'{sum(1 for _, x in _far if x == FAR_D)} other cities are') + f' {rs(abs(FAR_D), 0)} {"higher" if FAR_D > 0 else "lower"}'] if FAR else [])) + '.'
LOCAL = '' if BENCH else (f', adjusted for {CN}' if any(PL['d'].values()) else f', which {CN} follows today')   # how a city's rate is worded against the benchmark
DIFF24 = PL['d'][24]                                   # this city's 24K difference from the benchmark, per gram


LEAD = (f'\n  <p class="ds-price-block-lead">Today\'s gold price in {CN} is <b>{rs(T[24])}</b> per gram for 24 carat (99.9% pure), <b>{rs(T[22])}</b> for 22 carat (91.6%) '
        f'and <b>{rs(T[18])}</b> for 18 carat (75%).</p>')


def rates_json():
    d = {'rates': {str(k): v for k, v in T.items()}, 'prev': {str(k): v for k, v in Y.items()}, 'per': {str(k): v for k, v in G.PER.items()},
         'names': {str(k): v for k, v in G.NAMES.items()}, 'gst': G.GST, 'hallmark': G.HALLMARK, 'etf_fee': G.ETF_FEE}
    return '<script type="application/json" data-ds-rates>' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '</script>'


# ---------------------------------------------------------------- copy
FAQS = [
    (f"What is today's gold rate in {CN} for 24K, 22K and 18K gold?",
     f"On {G.ASOF}, 24K gold (99.9%) is {rs(T[24])} per gram ({rs(T[24] * 10)} per 10 grams), 22K gold (91.6%) is {rs(T[22])} per gram ({rs(T[22] * 10)} per 10 grams) "
     f"and 18K gold (75%) is {rs(T[18])} per gram ({rs(T[18] * 10)} per 10 grams). These rates are before 3% GST, making charges and the hallmarking fee."),
    ('How much did the gold rate change today compared with yesterday?',
     f"24K gold fell {rs(-D1[24])} per gram ({rs(-D1[24] * 10)} per 10 grams, {abs(P1[24]):.2f}%) from yesterday's {rs(Y[24])}. 22K fell {rs(-D1[22])} per gram "
     f"({abs(P1[22]):.2f}%) from {rs(Y[22])}, and 18K fell {rs(-D1[18])} per gram ({abs(P1[18]):.2f}%) from {rs(Y[18])}."),
    (f'What is the gold rate in {CN} per gram and per 10 grams?',
     f"Per gram: 24K {rs(T[24])}, 22K {rs(T[22])}, 18K {rs(T[18])}. Per 10 grams, multiply by 10: {rs(T[24] * 10)}, {rs(T[22] * 10)} and {rs(T[18] * 10)}. "
     "The weight table on this page also lists 8 grams (1 sovereign), 12 grams (1 tola) and 100 grams."),
    (f'Does the gold rate in {CN} change every day?',
     f"Yes. Bullion follows the international gold price and the dollar-rupee rate through the day, and the IBJA benchmark that {CN} jewellers go by is published twice a day, "
     f"a morning and an evening rate. This page shows one dated rate ({G.ASOF}); your jeweller's rate at the time you buy is the one that applies."),
    (f'How is the gold price decided in {CN}?',
     "The benchmark is set from the international gold price, the dollar-rupee rate and import duty, and published by the India Bullion and Jewellers Association (IBJA), "
     "whose market is Mumbai's Zaveri Bazar. " + ("Jewellers and dealers add their own margin on top." if BENCH else f"Jewellers in {CN} follow it, then add the local difference and their own margin on top.")),
    ('Why is the gold rate different in different cities?',
     f"Local taxes and levies, transport and insurance, local demand and dealers' margins all differ a little from city to city. On this page, 24K gold in "
     f"{FAR} is {rs(abs(FAR_D), 0)} per gram {'above' if FAR_D > 0 else 'below'} {CN}" + (f", while {_join(SAME)} match it." if SAME else ".")),
    ('What is the difference between 24K, 22K and 18K gold?',
     "24K gold is 99.9% pure (hallmark 999) and soft, so it is sold as coins and bars. 22K is 91.6% gold (916), mixed with other metals so ornaments hold their shape. "
     "18K is 75% gold (750), harder still, and used for diamond and studded jewellery. The rate falls with purity."),
    ('How many grams are in 1 sovereign and 1 tola?',
     "1 sovereign is 8 grams. The traditional tola is 11.664 grams; many jewellers and rate pages round it to 10 or 12 grams, so check which one your jeweller means. "
     "The weight table on the Overview tab shows 8, 10 and 12 gram rows."),
    ('How are making charges and 3% GST calculated on gold jewellery?',
     "The jeweller multiplies the weight by the day's rate, adds making charges and wastage as a percentage of that value, and charges 3% GST on the total, plus a small hallmarking fee. "
     "Gold ETFs bought on NSE or BSE carry no making charge or wastage."),
    ('Why is jewellery more expensive than the gold rate shown online?',
     f"The rate is for the gold alone. The bill adds making charges, wastage, 3% GST and hallmarking, and the price of any stones. In the calculator above, 10 grams of 24K "
     f"gold with 14% making charges comes to {rs(COST['phys'])}, against {rs(COST['base'])} for the gold itself."),
    ('What is BIS hallmarking and how do I check the HUID?',
     "A BIS hallmark shows the BIS mark, the purity grade (such as 22K916 or 18K750) and a 6-character alphanumeric HUID that is unique to each piece. "
     "Enter the HUID in the BIS Care app to confirm the piece was hallmarked."),
    ('How is gold taxed in India for physical gold, Gold ETFs and SGBs?',
     "Gains on listed Gold ETFs are long-term after more than 12 months. Physical gold and gold mutual funds are long-term after more than 24 months. "
     "Redemption of a Sovereign Gold Bond at maturity is exempt for the original individual buyer. Tax rates change with the Budget, so check the current rules."),
    ('How can I invest in gold without paying making charges?',
     "Buy Gold ETFs on NSE or BSE through a Demat account. An ETF is backed by 99.5% pure gold, is bought in units from as little as one, has no making charge or wastage, "
     "and can be sold on any market day. A yearly fund expense ratio applies. You can open a Demat account with Indiabulls Securities online."),
    (f'What should I check before buying gold in {CN}?',
     "Compare the day's rate with the jeweller's, ask for the making charge in writing, look for the BIS mark, the purity grade and the HUID on the piece, "
     "ask for an itemised bill showing weight, purity and GST, and understand the buyback terms. PAN is needed for purchases above ₹2 lakh."),
]

CARAT = [('24K', '99.9%', '999', 24, 'Coins, bars and investment gold. Soft, so rarely made into ornaments.'),
         ('22K', '91.6%', '916 (22K916)', 22, 'Most jewellery: bangles, chains, necklaces.'),
         ('18K', '75.0%', '750 (18K750)', 18, 'Diamond and studded pieces, where the setting needs a harder metal.')]

DRIVERS = [('monitoring', 'The international gold price', f'Gold is priced in dollars worldwide, so a move in London or New York reaches {CN} the same day.'),
           ('tune', 'The dollar-rupee rate', 'A weaker rupee makes imported gold dearer in rupees even when the dollar price has not moved.'),
           ('shield', 'Import duty and GST', 'Customs duty on imported gold and 3% GST on the sale are part of what you pay, so a change in either shows up in the rate or the bill.'),
           ('apartment', 'Central bank and ETF demand', 'Large purchases by central banks and money flowing into Gold ETFs lift the price; selling lowers it.'),
           ('bar_chart', 'Interest rates and inflation', 'Gold pays no interest. When interest rates fall or prices rise faster, holding gold looks more attractive.'),
           ('event', 'Festival and wedding demand', 'Demand rises around Dhanteras, Akshaya Tritiya and the wedding season, which can widen the local premium.')]

CITY_WHY = [(None, 'Local taxes and levies', 'States and cities can add their own charges, so the same gold can cost a little more in one city than another.'),
            (None, 'Transport and insurance', 'Moving gold from the refiner to the city has a cost that is built into the dealer rate.'),
            (None, 'Local demand', 'A city with heavy festival or wedding buying can carry a higher premium than one with quiet demand.'),
            (None, 'Dealer and jeweller margins', 'The benchmark is the same, but each dealer adds a margin, so two jewellers in one street can quote different rates.')]

COMPARE = [('Purity or backing', '916 or 999 gold', '99.5% pure gold', 'Backed by the Government of India', '99.5% gold, held through ETFs', '995 or 999 gold'),
           ('Making charges', '8% to 20%', '<b>0%</b>', '<b>0%</b>', '<b>0%</b>', '<b>0%</b>'),
           ('Exit', 'Jeweller buyback', 'NSE and BSE market hours', 'Maturity, or sell on the exchange', 'Redeem with the fund house', 'Contract expiry'),
           ('Long-term after', 'More than 24 months', 'More than 12 months', 'Maturity rules apply', 'More than 24 months', 'Tax rules apply'),
           ('Best for', 'Ornaments and gifts', 'Liquid gold holding', 'Long-term holding', 'Monthly SIPs', 'Hedging and trading')]

HUID = [('BIS mark', 'The triangular Bureau of Indian Standards mark stamped on the piece.'),
        ('Purity grade', 'The carat and fineness stamp, such as 22K916 or 18K750.'),
        ('6-character HUID', 'A unique alphanumeric Hallmark Unique ID marked on every piece.'),
        ('Check in the BIS Care app', 'Enter the HUID in the BIS Care app before you pay.')]

CHECKLIST = ['Compare the jeweller\'s rate for the day with the rate on this page, and ask which of the two daily benchmark rates they follow.',
             'Ask for the making charge and wastage in writing, as a percentage and as an amount.',
             'Look for the BIS mark, the purity grade and the HUID, then verify the HUID in the BIS Care app.',
             'Ask for an itemised bill that shows net gold weight, purity, making charge, GST and the hallmarking fee.',
             'Ask about the buyback and exchange terms before you pay.']

TAX = [('show_chart', 'Listed Gold ETFs', 'Long-term gains after more than 12 months. Gains before that are taxed at your slab rate.'),
       ('pie_chart', 'Physical gold and gold mutual funds', 'Long-term gains after more than 24 months.'),
       ('person', 'PAN and cash limits', 'PAN is needed for a purchase above ₹2 lakh, and cash payments of ₹2 lakh or more are restricted.')]

BUYBACK = [(None, 'Pure gold weight', 'A jeweller values the net pure gold weight at the rate of the day when you exchange or sell.'),
           (None, 'Charges are not returned', 'Making charges, wastage and GST paid at purchase are usually not refunded on buyback or exchange.')]

MCX = [('candlestick_chart', 'Contract specs', 'MCX gold futures come in set sizes (such as Gold 1 kg, Gold Mini and Gold Guinea) with fixed expiry dates and delivery rules.'),
       ('tune', 'Why spot differs', f'A {CN} showroom rate follows the IBJA spot rate and adds the dealer margin, hallmarking, making charges and 3% GST, so it differs from a futures price.')]

FESTIVE = [('event', 'Dhanteras, Akshaya Tritiya and weddings', 'Demand narrows the making-charge discounts. Buying in a quieter week, or building a Gold ETF SIP, avoids the rush.'),
           ('lock', 'Advance and rate-lock schemes', 'When you buy for a wedding, compare net gold weight gram for gram, not just the headline making charge.')]

# ---------------------------------------------------------------- printers
def ntable(label, head, rows, cls='', hide=()):
    """Numbers right-aligned, first column is the row heading. head: [html]; rows: [[html]]; a head cell may be (html, data-o)."""
    w = lambda j: ' class="ds-web-only"' if j in hide else ''   # columns a phone has no room for
    th = ''.join('<th scope="col"' + w(j) + (f' data-o="{h[1]}"' if isinstance(h, tuple) else '') + '>' + (h[0] if isinstance(h, tuple) else h) + '</th>' for j, h in enumerate(head))
    tr = ''.join('<tr' + (r[1] if isinstance(r, tuple) else '') + '>' + ''.join(
        (f'<th scope="row">{c}</th>' if j == 0 else f'<td{w(j)}>{c}</td>') for j, c in enumerate(r[0] if isinstance(r, tuple) else r)) + '</tr>' for r in rows)
    even = '' if '--text' in cls or '--wide' in cls else ' ds-table--even'   # number tables: equal columns on web
    return (f'<div class="ds-card ds-card--flush"><div class="ds-table{cls}{even}" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></div>')


def val(label, o, cls=''):   # a table cell whose text the calculators rewrite
    return f'<span data-o="{o}">{label}</span>'


def field(fid, label, inner, preset=None, presets=()):
    chips = ''
    if preset:
        chips = (f'<div class="ds-chips" role="group" aria-label="{label}, quick picks" data-ds-preset="#{fid}">' + ''.join(
            f'<button type="button" aria-pressed="{"true" if p[0] else "false"}" data-value="{p[1]}">{p[2]}</button>' for p in presets) + '</div>')
    return f'<div><div class="ds-field"><label for="{fid}">{label}</label>{inner}</div>{chips}</div>'


def number(fid, name, value, lo, hi, step, pre='', suf=''):
    p = f'<span class="ds-field-prefix">{pre}</span>' if pre else ''
    s = f'<span class="ds-field-suffix">{suf}</span>' if suf else ''
    return (f'<div class="ds-field-control">{p}<input id="{fid}" data-in="{name}" type="number" inputmode="decimal" min="{lo}" max="{hi}" step="{step}" value="{value}">{s}</div>')


def select(fid, name, options, sel):
    o = ''.join(f'<option value="{v}"{" selected" if v == sel else ""}>{t}</option>' for v, t in options)
    return f'<div class="ds-field-control ds-field-control--select"><select id="{fid}" data-in="{name}">{o}</select></div>'


KARATS = [('24', '24K (99.9%)'), ('22', '22K (91.6%)'), ('18', '18K (75%)')]


def chips_pick(label, pick, items, sel):
    return (f'<div class="ds-chips ds-chips--fill" role="group" aria-label="{label}" data-ds-quote-pick="{pick}">' + ''.join(
        f'<button type="button" aria-pressed="{"true" if v == sel else "false"}" data-value="{v}">{t}</button>' for v, t in items) + '</div>')


# ---------------------------------------------------------------- the top of the page (price block, chart and tiles: the same on every tab)
RANGES = ('10D', '1M', '3M', '6M', '1Y', '3Y', '5Y')
QW = [('1', '1 gram'), ('8', '8 g (sovereign)'), ('10', '10 grams'), ('12', '12 g (tola)'), ('100', '100 grams')]   # the phone's weight list: short enough for half a row
qsel = lambda items, sel: ''.join(f'<option value="{v}"{" selected" if v == sel else ""}>{t}</option>' for v, t in items)


def places_options(sel):
    """The picker lists the top cities, as Groww's does (G.CITIES). A city that is not one of them is shown first, selected, so the picker always names the page; every other place is reached from the links below the table."""
    opt = lambda name, on: f'<option value="/gold-rates/gold-rate-today-in-{G.SLUG(name)}"{" selected" if on else ""}>{name}</option>'
    top = [c[0] for c in G.CITIES]
    return (opt(sel, True) if sel and sel not in top else '') + ''.join(opt(c, c == sel) for c in top)


def state_groups(skip=None):
    """[(state, [pill links])] for every state with a city page: the state's own page first ('All Goa cities'), then its cities. This page's own city is left out (skip: another name, or '' to leave none out)."""
    skip = CN if skip is None else skip
    out = []
    for st in list(G.STATES) + [x for x in G.STATE_PLACES if x not in G.STATES]:
        cities = [c for c in G.STATE_PLACES.get(st, []) if c != skip]
        if not cities: continue
        lead = f'<a href="/gold-rates/gold-rate-today-in-{G.SLUG(st)}">All {st} cities</a>' if st in G.STATES else ''
        out.append((st, len(cities), lead + ''.join(f'<a href="/gold-rates/gold-rate-today-in-{G.SLUG(c)}">{c}</a>' for c in cities)))
    return out


def every_place_fold(skip=None):
    """Every city page, by state, in one fold: the links are in the page for readers and crawlers and take one row of space."""
    groups = state_groups(skip)
    body = ''.join(f'<h3>{st}</h3><nav class="ds-link-list ds-link-list--pills" aria-label="Gold rate in {st} cities">{pills}</nav>' for st, n, pills in groups)
    return f'<details class="ds-accordion"><summary>See all {sum(n for _, n, _ in groups)} cities by state</summary><div class="ds-accordion-body">{body}</div></details>'


def top_html(h1, lead='', sel=None):
    """sel: the city the picker shows (default: this page's city); '' shows 'Choose a city' (a state or India page, whose price is one city's)."""
    sel = CN if sel is None else sel
    city_opts = ('<option value="" selected disabled>Choose a city</option>' if not sel else '') + places_options(sel)
    cand = {k: [[d, v * 10, v * 10, v * 10, v * 10] for d, v in rows] for k, rows in G.SERIES.items()}
    chart = R.price_chart(cand, None, ranges_order=RANGES, first='10D', types=False, bare=True, cur='₹')
    tiles = ''.join(f'<div class="ds-stat"><dt>{k}K per gram</dt><dd>{rs(T[k], 0)}<small>{chgc(D1[k], sgp(P1[k]))} · {h}</small></dd></div>'
                    for k, h in ((24, '999'), (22, '916'), (18, '750')))
    return f'''<section id="top" aria-label="Gold rate in {CN}" data-ds-quote>
{rates_json()}
<div class="ds-calc">
<div class="ds-price-block">
  <div class="ds-price-block-top">
    <span class="ds-avatar ds-avatar--lg ds-avatar--logo"><img src="{BASE}dist/images/gold.png" alt="Gold" width="44" height="44" fetchpriority="high"></span>
    <div class="ds-price-block-actions">
      <label class="ds-sr-only" for="city">City</label><div class="ds-field-control ds-field-control--select"><select id="city" data-ds-go>{city_opts}</select></div>
    </div>
  </div>
  <h1 class="ds-price-block-title">{h1}</h1>
  <div class="ds-price-block-price">
    <b class="ds-price-block-ltp" id="price" data-q="price" data-ds-announce="Gold price">{rs(T[24] * 10, 2)}</b>
    <span class="ds-change ds-change--down ds-change--plain" id="chg" data-q="change">{MINUS}{inr(-D1[24] * 10, 2)} ({abs(P1[24]):.2f}%)</span>
  </div>
  <div class="ds-price-block-meta"><span class="ds-asof">Last updated: {G.ASOF}</span><span class="ds-price-block-per" data-q="per">24K · {G.PER[10]}</span></div>{lead}
</div>
<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-3">{tiles}</dl>
<div class="ds-calc-in ds-calc-in--2">
  <div class="ds-field"><span class="ds-field-label" id="lbl-karat">Purity</span>{chips_pick('Purity', 'karat', [('24', '24K'), ('22', '22K'), ('18', '18K')], '24').replace('role="group"', 'role="group" aria-labelledby="lbl-karat"').replace(' aria-label="Purity"', '')}</div>
  <div class="ds-field"><span class="ds-field-label" id="lbl-grams">Weight</span>{chips_pick('Weight', 'grams', [(str(g), f'{g} g') for g, _ in G.WEIGHTS], '10').replace('class="ds-chips', 'class="ds-chips ds-web-only').replace('role="group"', 'role="group" aria-labelledby="lbl-grams"').replace(' aria-label="Weight"', '')}<div class="ds-field-control ds-field-control--select ds-field-control--chip ds-phone-only"><select aria-labelledby="lbl-grams" data-ds-quote-pick="grams">{qsel(QW, '10')}</select></div></div>
</div>
{chart}
<noscript><p class="ds-prose">24K gold in {CN}: {rs(T[24])} per gram on {G.ASOF}. Turn on JavaScript for the interactive chart and weight picker.</p></noscript>
</div>
</section>
'''


# ---------------------------------------------------------------- printers for the new blocks
def scale(lo_lbl, hi_lbl, lo, hi, now):
    """The stock page's range gauge, for a 24K rate per 10 g: the pointer sits where today's rate falls between the low and the high."""
    p = (now - lo) / (hi - lo) * 100
    return (f'<div class="ds-scale" style="--p:{p:.1f}%"><div class="ds-scale-ends"><div><span>{lo_lbl}</span><b>{inr(lo * 10, 0)}</b></div><div><span>{hi_lbl}</span><b>{inr(hi * 10, 0)}</b></div></div>'
            f'<div class="ds-scale-track" aria-hidden="true"><i></i><span class="ds-scale-value">{rs(now * 10, 0)}</span></div></div>')


def tile(k, v):
    return f'<div class="ds-stat"><dt>{k}</dt><dd>{v}</dd></div>'


def read_card(k, v, small, rows):
    """A 'Quick read' card (as on the stock page): label, the figure, one line of meaning, and bars to compare. rows: [(label, text, percent)]."""
    r = ''.join(f'<span><em>{a}</em><b>{t}</b><span class="ds-bar" style="--v:{p:.1f}%"><i></i></span></span>' for a, t, p in rows)
    lab = ', '.join(f'{a} {t}' for a, t, _ in rows)
    return f'<div class="ds-stat"><dt>{k}</dt><dd>{v}<small>{small}</small><span class="ds-stat-compare" role="img" aria-label="{lab}">{r}</span></dd></div>'


def faq_block(items, h2='Frequently Asked Questions', intro=None):
    acc = ''.join(f'<details class="ds-accordion" name="faq"{" open" if i == 0 else ""}><summary>{E(q)}</summary><div class="ds-accordion-body"><p>{E(a)}</p></div></details>' for i, (q, a) in enumerate(items))
    p = f'<p class="ds-prose">{intro}</p>' if intro else ''
    return f'<section class="ds-section" id="faq"><h2>{h2}</h2>{p}<div>{acc}</div></section>\n'


# ---------------------------------------------------------------- the sections, once; each tab page picks the ones it shows
def sections():
    S.reset()
    out = {}
    sec = DM.section
    G1 = {k: [v for _, v in rows] for k, rows in G.SERIES.items()}        # 24K per gram, dated points
    now = T[24]
    lo10, hi10, lo3, hi3 = min(G1['10D']), max(G1['10D']), min(G1['3M']), max(G1['3M'])
    r10, r1, r3 = (now / G1['10D'][0] - 1) * 100, (now / G1['1M'][0] - 1) * 100, (now / G1['3M'][0] - 1) * 100
    below = lambda hi: (hi - now) / hi * 100
    above = lambda lo: (now - lo) / lo * 100
    up = lambda t: f'<b class="ds-change--plain ds-change--up">{t}</b>'
    dn = lambda t: f'<b class="ds-change--plain ds-change--down">{t}</b>'
    pos10 = (f'{dn(f"{below(hi10):.1f}% below")} the 10‑day high · at the 10‑day low' if above(lo10) < .05 else f'{dn(f"{below(hi10):.1f}% below")} the 10‑day high · {up(f"{above(lo10):.1f}% above")} the 10‑day low')
    pos3 = f'{dn(f"{below(hi3):.1f}% below")} the 3‑month high · {up(f"{above(lo3):.1f}% above")} the 3‑month low'
    tip = S.info('Where today\'s 24K rate sits between the lowest and highest rate over the period, per 10 grams', 'About the rate range')
    f0 = lambda v: rs(v, 0)

    # ---- overview
    rets = ''.join(f'<div class="ds-stat"><dt>{p}</dt><dd>{chgc(v, ("+" if v >= 0 else MINUS) + f"{abs(v):.1f}%")}</dd></div>'
                   for p, v in ((p, (now / G.price_at(d) - 1) * 100) for p, d in G.RETURN_FROM))
    out['overview'] = f'''<section class="ds-section" id="overview"><h2>Today's Gold Rate in {CN} at a Glance {tip}</h2>
<div class="ds-prose"><p>The <b>24 carat gold rate in {CN} today is {rs(T[24])} per gram</b> ({rs(T[24] * 10)} per 10 grams). <b>22 carat gold is {rs(T[22])} per gram</b> ({rs(T[22] * 10)} per 10 grams)
and <b>18 carat gold is {rs(T[18])} per gram</b> ({rs(T[18] * 10)} per 10 grams). All three are down {abs(P1[24]):.2f}% from yesterday.</p>
<ul><li>24K gold fell {rs(-D1[24])} per gram since yesterday; 22K fell {rs(-D1[22])} and 18K {rs(-D1[18])}.</li>
<li>After a fall of {abs(NOV):.2f}% in November, 24K gold is up {MTD:.2f}% so far in December.</li>
<li>A jeweller's bill adds 3% GST, making charges, wastage and the hallmarking fee to these rates: <a href="#cost-calculator">work out the total</a>.</li></ul></div>
<h3>Where today's 24K rate sits <small class="ds-asof">per 10 grams</small></h3>
{scale('10-day low', '10-day high', lo10, hi10, now)}
{scale('3-month low', '3-month high', lo3, hi3, now)}
<p class="ds-prose">{pos10}<br>{pos3}</p>
<h3>Returns <small class="ds-asof">24K, to today's rate</small></h3>
<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-7">{rets}</dl>
<p class="ds-asof">Returns show the change in the 24K rate over each period up to today's rate. Updated {G.ASOF}.</p>
{S.links('Learn more:', [('#cost-calculator', 'Gold price calculator'), ('#invest-gold', 'Ways to invest in gold'), ('#hallmark', 'Check a BIS hallmark')])}
</section>\n'''

    rows = [[f'{k}K gold', rs(T[k]), rs(Y[k]), chgc(D1[k], f'{sg(D1[k], 0)} ({sgp(P1[k])})'), rs(T[k] * 10)] for k in (24, 22, 18)]
    out['today-vs-yesterday'] = sec('today-vs-yesterday', f'24, 22 and 18 Carat Gold Rate in {CN}: Today vs Yesterday',
            ntable(f'Gold rate in {CN} today and yesterday, per gram', ['Per gram', 'Today', 'Yesterday', 'Change', 'Today, per 10 g'], rows, ' ds-table--compact', hide=(2, 4)))

    wk = [[f'{d[:6]}<span class="ds-web-only">{d[6:]}</span>', rs(a), rs(b), rs(c), chgc(p, sgp(p) if p else '0.00%')] for d, a, b, c, p in G.TEN_DAY[:5]]
    out['this-week'] = sec('this-week', f'Gold Rate in {CN} This Week',
            '<p class="ds-prose">24K, 22K and 18K gold per 10 grams for the last five days.</p>' +
            ntable(f'Gold rate in {CN} this week, 24K, 22K and 18K per 10 grams', ['Date', '24K gold', '22K gold', '18K gold', '24K change'], wk, ' ds-table--compact', hide=(4,)) +
            S.links('More history:', [('#history-10d', 'Last 10 days'), ('#history-monthly', 'Month by month'), ('#history-yearly', 'Year by year since 1964')]))

    short = lambda w: re.sub(r' grams?', ' g', w.split(' (')[0])
    fold = lambda w: f'<span class="ds-web-only">{w}</span><span class="ds-phone-only">{short(w)}' + (f'<small>{w.split(" (")[1][:-1].replace("1 ", "")}</small>' if '(' in w else '') + '</span>'   # a phone writes 8 g and puts the unit's name under it
    cell = lambda k, g: f'{rs(T[k] * g)}<small>{chgc(D1[k], sg(D1[k] * g, 0))}</small>'
    rows = [[fold(w), cell(24, g), cell(22, g), cell(18, g)] for g, w in G.WEIGHTS]
    out['weight-matrix'] = sec('weight-matrix', f'Gold Price per Gram, 8 g, 10 g and 100 g in {CN}',
            ntable(f'Gold price in {CN} by weight and purity', ['Weight', '24K (999)', '22K (916)', '18K (750)'], rows, ' ds-table--compact') +
            '<p class="ds-asof">A sovereign is 8 grams. Jewellers round a tola (11.664 grams) to 12 grams, as this table does; the buying guide has the exact weight.</p>')

    chips = ('<div class="ds-chips" role="group" aria-label="Region" data-ds-chipfilter="#city-rows">' + ''.join(
        f'<button type="button" aria-pressed="{"true" if v == "all" else "false"}" data-value="{v}">{t}</button>' for v, t in (('all', 'All'), ('west', 'West'), ('north', 'North'), ('south', 'South'), ('east', 'East'))) + '</div>')
    crow = ''
    near = {n: i for i, n in enumerate(PL['nearby'])}   # this city first, then the nearest, then the rest in the table's order
    for c, st, rg, a, b, d in sorted(G.CITIES, key=lambda r: (0 if r[0] == CN else 1 if r[0] in near else 2, near.get(r[0], 0))):
        sp = a - T[24]
        spread = 'Base' if c == CN else (f'+{rs(sp, 0)}' if sp > 0 else f'{MINUS}{rs(-sp, 0)}' if sp < 0 else 'Same')
        link = f'<a class="ds-link" href="/gold-rates/gold-rate-today-in-{G.SLUG(c)}">{c}</a>' if c != CN else c
        crow += f'<tr data-filter="{rg}"><th scope="row">{link}<small>{st}</small></th><td>{rs(a, 0)}</td><td>{rs(b, 0)}</td><td>{rs(d, 0)}</td><td class="ds-web-only">{spread}</td></tr>'
    ctable = ('<div class="ds-card ds-card--flush"><div class="ds-table ds-table--compact ds-table--even" role="region" aria-label="Gold rate per gram in Indian cities" tabindex="0"><table><caption class="ds-sr-only">Gold rate per gram in Indian cities</caption>'
              f'<thead><tr><th scope="col">City</th><th scope="col">24K</th><th scope="col">22K</th><th scope="col">18K</th><th scope="col" class="ds-web-only">24K vs {CN}</th></tr></thead>'
              f'<tbody id="city-rows">{crow}</tbody></table></div></div>')
    out['city-directory'] = sec('city-directory', f'Gold Rate Today in {CN} and Other Major Cities',
            f'<p class="ds-prose">24K, 22K and 18K gold per gram in {len(G.CITIES)} cities. {CMP} Pick a region, or a city to open its page.</p>' + chips + ctable)

    sl = ''.join(tile(k, v) for k, v in (('1 gram', rs(G.SILVER_G)), ('1 kg', rs(G.SILVER_G * 1000)), ('Gold : silver', f'~{RATIO:.1f}×')))
    out['silver-rate'] = sec('silver-rate', f'Silver Rate Today in {CN}',
            f'<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-3">{sl}</dl>' +
            f'<p class="ds-asof">999 silver. Gold to silver: about {RATIO:.0f} grams of silver buy 1 gram of 24K gold.</p>')

    # ---- price history
    d10 = [r[1] for r in G.TEN_DAY]
    hi_i, lo_i = d10.index(max(d10)), d10.index(min(d10))
    unit = lambda u, x: [(([f'{d[:6]}<span class="ds-web-only">{d[6:]}</span>', rs(a / x), rs(b / x), rs(c / x), chgc(p, sgp(p) if p else '0.00%')]),
                          f' data-filter="{u}"' + ('' if u == 'g10' else ' hidden')) for d, a, b, c, p in G.TEN_DAY]
    rows = unit('g10', 1) + unit('g1', 10)
    per = ('<div class="ds-chips" role="group" aria-label="Show rates" data-ds-chipfilter="#ten-day">' + ''.join(
        f'<button type="button" aria-pressed="{"true" if v == "g10" else "false"}" data-value="{v}">{t}</button>' for v, t in (('g10', 'Per 10 grams'), ('g1', 'Per gram'))) + '</div>')
    tiles10 = ''.join((tile('10-day high', f'{rs(max(d10), 0)}<small>24K · {G.TEN_DAY[hi_i][0][:6]}</small>'), tile('10-day low', f'{rs(min(d10), 0)}<small>24K · {G.TEN_DAY[lo_i][0][:6]}</small>'),
                       tile('Change', f'{chgc(r10, sgp(r10))}<small>since {G.TEN_DAY[-1][0][:6]}</small>')))
    out['history-10d'] = sec('history-10d', f'Gold Rate in {CN} for the Last 10 Days',
            f'<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-3">{tiles10}</dl>' +
            per + '<div id="ten-day">' + ntable(f'Gold rate in {CN}, last 10 days', ['Date', '24K gold', '22K gold', '18K gold', '24K change'], rows, ' ds-table--compact', hide=(4,)) + '</div>')

    # months: one fold per month, 24K as published; 22K and 18K follow 24K by purity (22/24 and 18/24), which is how the day's rates relate
    def month_card(i, m):
        name, o, c, h, l, mv = m
        r = lambda lab, v: [lab, f0(v), f0(v * 22 / 24), f0(v * 18 / 24)] if v is not None else None
        rows = [x for x in (r('First day', o), r('Last day', c), r('Highest', h), r('Lowest', l)) if x]
        rows.append(['Change', chgc(mv, sgp(mv)), chgc(mv, sgp(mv)), chgc(mv, sgp(mv))])
        note = '' if len(rows) == 5 else f'<p class="ds-asof">Only the figures available for {name.split()[0]} are shown.</p>'
        t = ntable(f'Gold rate in {CN}, {name}, per gram', ['Per gram', '24K', '22K', '18K'], rows, ' ds-table--compact')
        return f'<details class="ds-accordion" name="months"{" open" if i == 0 else ""}><summary><span>{name} {chgc(mv, sgp(mv))}</span></summary><div class="ds-accordion-body">{t}{note}</div></details>'
    out['history-monthly'] = sec('history-monthly', f'Monthly Gold Price Movements in {CN}, 2026',
            '<p class="ds-prose">Open a month for the first and last day, the highest and the lowest rate, and the change. Rates are per gram.</p>' + '<div>' + ''.join(month_card(i, m) for i, m in enumerate(G.MONTHS)) + '</div>')

    # one table, 1964 to today; from 2018 each year carries what moved it (a sub-line under the year)
    now_y = int(G.ASOF[-4:]); l64 = G.SINCE_1964 + [(now_y, T[24] * 10)]
    yl = lambda y: (f'Today<small>{G.ASOF} · {G.YEAR_DRIVERS[y]}</small>' if y == now_y else f'{y}<small>{G.YEAR_DRIVERS[y]}</small>' if y in G.YEAR_DRIVERS else str(y))
    rows64 = [[yl(y), rs(v, 2 if v < 100 else 0), 'Start' if i == 0 else chgc(v - l64[i - 1][1], sgp((v / l64[i - 1][1] - 1) * 100))] for i, (y, v) in enumerate(l64)][::-1]
    yrs = now_y - 1964; cagr = ((T[24] * 10 / 63.25) ** (1 / yrs) - 1) * 100
    t64 = ''.join((tile('In 1964', f'{rs(63.25, 2)}<small>24K, 10 g</small>'), tile('Today', f'{rs(T[24] * 10, 0)}<small>24K, 10 g</small>'), tile('Yearly rise', f'~{cagr:.0f}%<small>over {yrs} years</small>')))
    tb64 = ntable('Gold price in India by year since 1964, 24K per 10 grams', ['Year', '24K, 10 g', 'Change'], rows64, ' ds-table--compact')
    tb64 = tb64.replace('<div class="ds-card ds-card--flush">', '<div class="ds-card ds-card--flush" data-ds-more="10">', 1)[:-len('</div>')] + '<button class="ds-card-foot" type="button" data-ds-more-btn>See all years</button></div>'
    out['history-yearly'] = sec('history-yearly', 'Gold Price History in India, Year by Year Since 1964',
            f'<p class="ds-prose">10 grams of gold cost about ₹63 in 1964. Today it is {rs(T[24] * 10, 0)}, an average rise of about {cagr:.0f}% a year in rupees, with falls along the way, such as 1997 to 1998, 2013 to 2015 and 2022. From 2018 each year shows what moved it.</p>' +
            f'<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-3">{t64}</dl>' + tb64 +
            '<p class="ds-asof">Yearly averages, 24K per 10 grams; today is the latest rate. Past prices do not predict future prices.</p>')

    out['why-rates-change'] = sec('why-rates-change', f'What Moves the Gold Rate in {CN}?',
            (f'<p class="ds-prose">Mumbai\'s Zaveri Bazar is where India\'s benchmark gold rate is set. The IBJA publishes it twice a day, and jewellers across the city follow it. It moves with six things.</p>' if BENCH else
             f'<p class="ds-prose">India\'s benchmark gold rate is set in Mumbai\'s Zaveri Bazar, and the IBJA publishes it twice a day. Jewellers in {CN} follow it and add the local difference for {CN}. It moves with six things.</p>') +
            DM.features(DRIVERS, 2) +
            '<h3>Why gold rates differ from city to city</h3>' + DM.features(CITY_WHY, 2, plain=True) +
            S.links('Learn more:', [('#city-directory', 'Gold rate in other cities'), ('#history-yearly', 'Gold price history')]))

    # ---- calculators
    cost_rows = [
        ('Gold value', f'<span data-o="base-phys">{rs(COST["base"])}</span>', f'<span data-o="base-etf">{rs(COST["base"])}</span>'),
        (f'<span data-o="making-label">Making and wastage (14%)</span>', f'<span data-o="making-phys">+ {rs(COST["making"])}</span>', '₹0'),
        ('3% GST', f'<span data-o="gst-phys">+ {rs(COST["gst"])}</span>', '₹0'),
        ('Brokerage and exchange (0.1%)', '₹0', f'<span data-o="fee-etf">+ {rs(COST["etf_fee"])}</span>'),
        ('Hallmark fee (HUID)', f'<span data-o="hall-phys">+ {rs(G.HALLMARK)}</span>', '₹0'),
        ('<b>Estimated total</b>', f'<b data-o="total-phys">{rs(COST["phys"])}</b>', f'<b data-o="total-etf">{rs(COST["etf"])}</b>'),
    ]
    key = ' class="is-key"'
    cost_tr = ''.join(f'<tr{key if i == 5 else ""}><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for i, (a, b, c) in enumerate(cost_rows))
    g_in = field('cost-grams', 'Weight', number('cost-grams', 'grams', 10, 1, 1000, 1, suf='g'), True, [(False, 5, '5 g'), (True, 10, '10 g'), (False, 25, '25 g'), (False, 50, '50 g')])
    k_in = field('cost-karat', 'Purity', select('cost-karat', 'karat', KARATS, '24'))
    gst_in = ('<div class="ds-field"><span class="ds-field-label" id="lbl-gst">GST (3%)</span><div class="ds-chips" role="group" aria-labelledby="lbl-gst" data-in="gst">'
              '<button type="button" aria-pressed="true" data-value="1">Include</button><button type="button" aria-pressed="false" data-value="0">Leave out</button></div></div>')
    m_in = field('cost-making', 'Making and wastage', number('cost-making', 'making', 14, 0, 35, 0.5, suf='%'), True, [(False, 8, '8%'), (True, 14, '14%'), (False, 20, '20%')])
    answer = ''.join((tile('Physical gold, all in', f'<span data-o="total-phys">{rs(COST["phys"])}</span>'), tile('Gold ETF, all in', f'<span data-o="total-etf">{rs(COST["etf"])}</span>'),
                      tile('You save with the ETF', f'<span data-o="save">{rs(COST["save"])}</span>')))
    pc = [COST['base'], COST['making'], COST['gst'], G.HALLMARK]; pct = [v / COST['phys'] * 100 for v in pc]; off = [sum(pct[:i]) for i in range(4)]
    arcs = ''.join(f'<circle class="ds-donut-slice{"" if i == 0 else f" ds-donut-slice--{i + 1}"}" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:{pct[i]:.2f};--o:{off[i]:.2f}"/>' for i in range(4))
    leg = ''.join(f'<li class="ds-legend--{i + 1}"><span class="ds-legend-name">{n}</span><b class="ds-legend-value" data-o="pct-{i}">{pct[i]:.2f}%</b><span class="ds-bar" aria-hidden="true" style="--v:{pct[i]:.2f}%"><i></i></span></li>'
                  for i, n in enumerate(('Gold value', 'Making charges', 'GST (3%)', 'Hallmark fee')))
    split = (f'<div class="ds-card ds-legend-card"><div class="ds-donut ds-donut--lg" role="img" aria-label="Share of the jewellery bill: gold value, making and wastage, GST and the hallmarking fee">'
             f'<svg viewBox="0 0 36 36" aria-hidden="true"><circle class="ds-donut-track" cx="18" cy="18" r="15.9155" pathLength="100"/>{arcs}</svg>'
             f'<div class="ds-donut-label"><b data-o="pct-0">{pct[0]:.1f}%</b><span>is gold</span></div></div><ul class="ds-legend">{leg}</ul></div>')
    out['cost-calculator'] = sec('cost-calculator', 'Gold Price Calculator: Making Charges, GST and Gold ETF Cost',
            f'<p class="ds-prose">Enter the weight, the purity and the jeweller\'s making charge to see what a piece really costs, next to buying the same weight of gold as an ETF.</p>'
            f'<div class="ds-calc" data-ds-calc="cost"><div class="ds-calc-in ds-calc-in--3">{g_in}{k_in}{m_in}</div>{gst_in}'
            f'<dl class="ds-stats ds-stats--tiles ds-stats--phone-1 ds-stats--web-3" aria-live="polite">{answer}</dl><h3>Where the money goes on a jewellery bill</h3>{split}<h3>Line by line, against a Gold ETF</h3>'
            '<div class="ds-card ds-card--flush"><div class="ds-table ds-table--compact" role="region" aria-label="Cost of physical gold against a Gold ETF" tabindex="0"><table>'
            '<caption class="ds-sr-only">Cost of physical gold against a Gold ETF</caption>'
            '<thead><tr><th scope="col">Cost</th><th scope="col">Jewellery<small data-o="head-phys">24K, 10 g</small></th><th scope="col">Gold ETF<small data-o="head-etf">10 g of 24K</small></th></tr></thead>'
            f'<tbody>{cost_tr}</tbody></table></div></div>'
            '<p class="ds-asof">Estimates. The ETF column assumes 0.1% brokerage and exchange charges; its yearly expense ratio is extra.</p></div>' +
            S.links('Learn more:', [('/calculators/brokerage-calculator', 'Brokerage calculator'), ('/calculators/cagr-calculator', 'CAGR calculator'), ('#invest-gold', 'Gold ETF and other ways to own gold')]))

    out['bill-steps'] = sec('bill-steps', 'How a Jeweller\'s Gold Bill Is Worked Out',
            '<p class="ds-prose">Two jewellers can quote the same rate and still send different bills. Ask for each of these lines, in this order, before you compare.</p>' + steps_card(BILL) +
            '<p class="ds-asof">Stones and other metals are priced and billed separately from the gold. Ask for the net gold weight, not the weight of the whole piece.</p>')

    b_in = field('bud-amt', 'Budget', number('bud-amt', 'budget', 100000, 500, 10000000, 1000, pre='₹'), True, [(False, 50000, '₹50k'), (True, 100000, '₹1L'), (False, 250000, '₹2.5L')])
    bk_in = field('bud-karat', 'Purity', select('bud-karat', 'karat', KARATS, '24'))
    l_in = field('loan-g', 'Weight pledged', number('loan-g', 'grams', 25, 1, 5000, 1, suf='g'), True, [(False, 10, '10 g'), (True, 25, '25 g'), (False, 50, '50 g')])
    lt_in = field('loan-ltv', 'Loan to value', select('loan-ltv', 'ltv', [('70', '70%'), ('75', '75%'), ('80', '80%')], '75'))
    bud = 100000 / T[24]; bud_gst = 100000 / (T[24] * (1 + G.GST)); lv = T[22] * 25
    out['budget-loan'] = sec('budget-loan', 'How Much Gold Can I Buy? Rupees to Grams and Gold Loan Value',
            f'''<div class="ds-calc-pair">
<div class="ds-card" data-ds-calc="budget"><h3>Rupees to grams</h3><div class="ds-calc-in">{b_in}{bk_in}</div>
<dl class="ds-stats ds-stats--ends"><div class="ds-stat"><dt>Gold before GST</dt><dd data-o="grams">{inr(bud, 3)} g</dd></div><div class="ds-stat"><dt>Gold with 3% GST</dt><dd data-o="grams-gst">{inr(bud_gst, 3)} g</dd></div></dl></div>
<div class="ds-card" data-ds-calc="loan"><h3>Gold loan value</h3><div class="ds-calc-in">{l_in}{lt_in}</div>
<dl class="ds-stats ds-stats--ends"><div class="ds-stat"><dt>Value at the 22K rate</dt><dd data-o="value">{rs(lv)}</dd></div><div class="ds-stat"><dt data-o="ltv">Loan at 75% of value</dt><dd data-o="loan">{rs(lv * .75)}</dd></div></dl></div>
</div>
<p class="ds-asof">Estimates. Each lender sets its own loan-to-value ratio.</p>''')

    out['gold-loan'] = sec('gold-loan', 'Gold Loan: What to Compare Before You Pledge Gold',
            '<p class="ds-prose">A gold loan lets you borrow against gold you already own, and you get the gold back when you repay. Banks and gold-loan companies both lend, on different terms, so compare more than the interest rate.</p>' +
            DM.features(LOAN, 2) +
            '<p class="ds-asof">General information. Indiabulls Securities does not offer gold loans.</p>')

    # ---- invest
    crows = [list(r) for r in COMPARE]
    etf_rows = [[LG.named(n, f'{n}<small>{s}</small>'), ret(n, 0), ret(n, 1)] for n, s in G.ETFS]
    fund_rows = [[LG.named(n, f'{n}<small>Via {e}</small>'), ret(n, 0), ret(n, 1)] for n, e in G.GOLD_FUNDS]
    out['invest-gold'] = sec('invest-gold', 'Physical Gold vs Gold ETF, SGB, Mutual Fund and MCX Futures',
            ntable('Ways to own gold compared', ['Feature', 'Physical gold', 'Gold ETFs', 'Sovereign Gold Bonds', 'Gold mutual funds', 'MCX futures'], crows, ' ds-table--text ds-table--wide') +
            '<h3>Popular Gold ETFs on NSE</h3>' + ntable('Gold ETFs listed on NSE, with returns', ['Fund', '1Y return', '3Y return'], etf_rows, ' ds-table--compact') +
            '<h3>Gold mutual funds</h3><p class="ds-prose">A gold mutual fund (a fund of funds) puts your money into a Gold ETF, so you can start a SIP without a Demat account. Its expense ratio comes on top of the ETF\'s.</p>' +
            ntable('Gold mutual funds, with returns', ['Fund', '1Y return', '3Y return'], fund_rows, ' ds-table--compact') +
            f'<p class="ds-asof">NAV returns to {G.NAV_DATE} (AMFI); 3Y is a yearly average; funds are Direct, growth. Past returns do not predict future returns. Examples, not a recommendation.</p>' +
            S.links('Learn more:', [('/etf', 'ETFs'), ('/mutual-funds', 'Mutual funds'), ('/open-demat-account', 'Demat account')]))

    out['buy-gold-etf'] = sec('buy-gold-etf', 'How to Buy a Gold ETF Online',
            '<p class="ds-prose">A Gold ETF gives you gold at the market price with no making charge, held in your Demat account and sold on any market day.</p>' + steps_card(ETF_STEPS) +
            S.links('Next:', [('/open-demat-account', 'Open a free Demat account'), ('#invest-gold', 'Compare Gold ETFs')]))

    out['gold-schemes'] = sec('gold-schemes', 'Gold Schemes: SGB, Gold SIP and Jeweller Savings Plans',
            '<p class="ds-prose">You can build a gold holding slowly instead of buying in one go. These are the usual routes, and what to read before you start.</p>' + DM.features(SCHEMES, 2))

    out['gold-safe'] = sec('gold-safe', 'Is Gold a Safe Investment?',
            '<p class="ds-prose">Gold has a place in many portfolios because it often moves differently from shares. That is not the same as safe: its price rises and falls, as the table of months on this page shows.</p>' +
            DM.features(SAFE, 2) +
            '<p class="ds-asof">Information, not advice. Investment in the securities market is subject to market risks.</p>')

    out['mcx-festive'] = sec('mcx-festive', 'MCX Gold Futures and Festive Buying',
            '<h3>MCX gold futures and the local rate</h3>' + DM.features(MCX, 2) +
            '<h3>Wedding and festive buying</h3>' + DM.features(FESTIVE, 2) +
            S.links('Learn more:', [('/commodity-trading', 'Commodity trading'), ('#silver-rate', 'Silver rate today')]))

    # ---- guide
    rows = [[f'{w}<small>{n}</small>', g, rs(T[24] * v, 0)] for w, g, v, n in UNITS]
    out['units'] = sec('units', 'Gold Weight Units: Gram, Tola, Sovereign and Troy Ounce',
            '<p class="ds-prose">Indian rates are quoted per gram or per 10 grams. The international price is quoted in dollars per <b>troy ounce</b>, which is 31.1035 grams, not the 28.35 grams of an everyday ounce. Check which unit a quote uses before you compare.</p>' +
            ntable('Gold weight units in grams, with the 24K value at today\'s rate', ['Unit', 'Grams', '24K today'], rows, ' ds-table--compact'))

    cards = ''.join(read_card(f'{k} gold, hallmark {h}', f'{rs(T[int(k[:2])])} per gram', use, [('Gold', p, float(p[:-1])), ('Other metals', f'{100 - float(p[:-1]):.1f}%', 100 - float(p[:-1]))])
                    for k, p, h, _, use in CARAT)
    out['carat-guide'] = sec('carat-guide', '22K, 24K and 18K Gold: What the Rate Means',
            '<p class="ds-prose"><b>Carat (K) is how much of the metal is gold</b>: 24 parts in 24 is pure. A 22K piece is 22 parts gold and 2 parts other metals, which is why it costs less per gram than 24K and holds its shape as jewellery.</p>' +
            f'<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--phone-1 ds-stats--web-3">{cards}</dl>')

    huid = steps_card(HUID)
    chk = '<ul>' + ''.join(f'<li>{c}</li>' for c in CHECKLIST) + '</ul>'
    out['hallmark'] = sec('hallmark', 'BIS Hallmark and HUID: How to Check Gold Purity',
            '<h3>Check a hallmark in four steps</h3>' + huid + f'<h3>Before you buy gold in {CN}</h3><div class="ds-prose">{chk}</div>')

    out['sell-gold'] = sec('sell-gold', f'Selling or Exchanging Gold in {CN}',
            '<p class="ds-prose">You are paid for the pure gold in the piece, so a good sale starts with a fair purity test and a clear rate.</p>' +
            DM.features(SELL, 2) + '<h3>Buyback and exchange</h3>' + DM.features(BUYBACK, 2, plain=True))

    out['gold-tax'] = sec('gold-tax', 'Gold Tax and PAN Rules in India',
            DM.features(TAX, 2) +
            '<p class="ds-asof">Tax rates and holding periods change with the Budget. Check the current rules or ask a tax adviser before you buy or sell.</p>')

    nb = 'Pune' if BENCH else PL['nearby'][0]
    read_two = f'<p>That is why a shop in {CN}, a shop in {nb} and an online price can differ by a few rupees a gram on the same morning, and why a bill can differ by far more once making charges and GST are added. Read the rate and the charges as two separate lines.</p></div>'
    if BENCH:
        out['local-market'] = sec('local-market', f'Gold in {CN}: Zaveri Bazar and the Benchmark Rate',
                '<div class="ds-prose"><p>Zaveri Bazar, near Mumbadevi, is the old wholesale market for gold and jewellery in Mumbai, and the city is where the IBJA benchmark is published twice a day. Most jewellers in India price their stock from a benchmark like it, then add their own margin.</p>' + read_two)
    else:
        gap = ('matches the Mumbai benchmark today' if DIFF24 == 0 else f'is {rs(abs(DIFF24), 0)} per gram {"above" if DIFF24 > 0 else "below"} the Mumbai benchmark today')
        out['local-market'] = sec('local-market', f'Gold in {CN}: How the Local Rate Is Set',
                f'<div class="ds-prose"><p>India\'s benchmark gold rate is published twice a day by the IBJA from Mumbai\'s Zaveri Bazar. Jewellers in {CN} price from it and add the local difference, which covers transport, insurance, taxes and levies and local demand. '
                f'24K gold in {CN} {gap}.</p>' + read_two)

    # ---- other cities and states (every tab, above Also see; Groww keeps these on the page, not in the footer)
    pills = lambda label, names, lead='': (f'<h3>{label}</h3><nav class="ds-link-list ds-link-list--pills" aria-label="{label}">' + lead
                                           + ''.join(f'<a href="/gold-rates/gold-rate-today-in-{G.SLUG(c)}">{c}</a>' for c in names if c != CN) + '</nav>')
    st = PL['state']
    own = [c for c in G.STATE_PLACES.get(st, []) if c != CN]
    major = [c for c in G.MAJOR if c != CN]
    st_lead = f'<a href="{STATE_HREF}">All {st} cities</a>' if PL['has_state'] else ''
    out['other-cities'] = sec('other-cities', 'Gold Rate Today in Other Cities and States',
            f'<p class="ds-prose">Today\'s 24K, 22K and 18K gold rate in {st} and {len(major)} other major cities, and in {len(G.STATES)} states and union territories. '
            'Rates differ a little from city to city with local transport costs, demand and the rate set by each city\'s jewellers\' association.</p>'
            + pills(f'Gold rate near {CN}', PL['nearby'])
            + (pills(f'Gold rate in {st}', own[:24], st_lead) if own or st_lead else '')
            + pills('Gold rate in major cities', major) + pills('Gold rate by state', [x for x in G.STATES if x != CN]) + every_place_fold())

    # ---- source, links, cta
    out['source'] = f'''<section class="ds-section" id="source"><h2>Where These Gold Rates Come From</h2>
<div class="ds-prose"><p>The rates are the IBJA and MCX spot benchmark for Mumbai{LOCAL}, shown for {G.ASOF}. They are before 3% GST, making charges, wastage and hallmarking, which a jeweller adds to the bill.</p>
<p>Rates are indicative: the rate at your jeweller on the day applies. Indiabulls Securities is a stock broker, not a jeweller, and does not sell physical gold. Investment in the securities market is subject to market risks.</p></div>
</section>\n'''
    return out


# ---------------------------------------------------------------- copy for the new blocks
ETF_STEPS = [('Open a Demat account', 'Apply online with your PAN and Aadhaar. A Demat account holds your ETF units, as it holds shares.'),
             ('Add money', 'Transfer funds to your trading account from your linked bank account.'),
             ('Find the Gold ETF', 'Search by its NSE symbol, such as GOLDBEES or HDFCGOLD, and read the fund\'s factsheet.'),
             ('Buy units', 'Place a buy order in market hours. To build up slowly, buy the same amount every month.')]
BILL = [('Net gold weight × the day\'s rate', 'The weight of the gold alone, times the rate for its purity on the day you pay.'),
        ('Making charge and wastage', 'A percentage of the gold value, or a fixed amount per gram. Ask which, and ask for it in writing.'),
        ('3% GST', 'Charged on the gold value plus the making charge, not on the gold alone.'),
        ('Hallmarking fee', 'A small fixed fee for each hallmarked piece, shown as its own line on the bill.')]

LOAN = [('tune', 'Interest rate and how it is charged', 'Ask whether interest is monthly or at the end, and whether it is on the full amount or the balance.'),
        ('bar_chart', 'Loan to value', 'The share of the gold\'s value you can borrow. Lenders set their own limit, so the same gold can fetch different amounts.'),
        ('account_balance_wallet', 'Processing fee and other charges', 'Add up the fee, the valuation charge and any charge for early repayment, not only the interest.'),
        ('lock', 'Valuation and safekeeping', 'Check how purity is tested, how the gold is stored and insured, and what happens if you miss a payment.')]

SCHEMES = [('shield', 'Sovereign Gold Bonds', 'Government securities priced in grams of gold. Existing bonds can be bought and sold on the exchange; whether a new tranche is open depends on the government.'),
           ('show_chart', 'Gold ETF SIP', 'Buy a fixed amount of a Gold ETF every month through a Demat account. There is no making charge and you can sell on any market day.'),
           ('pie_chart', 'Gold mutual fund SIP', 'A fund that invests in Gold ETFs, bought from as little as a monthly amount. No Demat account is needed, and a yearly expense ratio applies.'),
           ('event', 'Jeweller savings plans', 'You pay a fixed amount each month and use the total on jewellery at the end. Read the terms on discounts, lock-in and what happens if you stop.')]

SAFE = [('lock', 'A store of value', 'People have held gold for centuries, and it is not tied to the profits of any one company.'),
        ('pie_chart', 'A diversifier', 'Gold often, but not always, moves differently from shares, so a small holding can spread risk.'),
        ('account_balance_wallet', 'It pays no income', 'Gold does not pay interest or dividends. Your return is the change in its price.'),
        ('monitoring', 'The price can fall', 'A fall of several percent in a month is normal for gold. Cost also matters: making charges can take years of price gains.')]

SELL = [('edit', 'Ask for the buy rate in writing', 'A jeweller pays below the rate of the day and may deduct for melting. Ask for the rate, the purity result and the deduction before you agree.'),
        ('visibility', 'See the purity test', 'Ask to see the test on your piece and note the result. Compare offers from more than one jeweller on the same day.'),
        ('bookmark', 'Bring the bill and the hallmark', 'The original bill and a clear BIS hallmark with its HUID make a sale or an exchange simpler.'),
        ('candlestick_chart', 'Gold ETFs and SGBs sell on the exchange', 'There is no purity test and no deduction: you sell at the market price during market hours.')]

UNITS = [('Gram', '1 g', 1, 'Indian rates are quoted per gram'), ('Sovereign (pavan)', '8 g', 8, 'Coins and jewellery in South India'),
         ('10 grams', '10 g', 10, 'The usual unit for a day\'s rate'), ('Tola', '11.664 g', 11.664, 'Traditional; often rounded to 12 g'),
         ('Troy ounce', '31.1035 g', 31.1035, 'The international price, in dollars'), ('Kilogram', '1,000 g', 1000, 'Bars and bullion')]

_nb = next((c for c in PL['nearby'] if G.ROW(c)[3] != T[24]), PL['nearby'][0])   # the nearest city with a different rate, else the nearest
NB0 = _nb; _nr = G.ROW(NB0); _gap = _nr[3] - T[24]
NB_ANS = (f"On {G.ASOF}, 24K gold is {rs(T[24])} per gram in {CN} and {rs(_nr[3])} in {NB0}, " +
          ("so the two cities have the same benchmark rate. " if _gap == 0 else f"so {NB0} is {rs(abs(_gap), 0)} per gram {'dearer' if _gap > 0 else 'cheaper'}. ") +
          "Jewellers' making charges, wastage and the 3% GST decide the final bill more than a gap of a few rupees on the rate.")

EXTRA_FAQS = {
    'overview': [
        (f'Is gold cheaper in {NB0} than in {CN} today?', NB_ANS),
        (f'What is the 916 gold rate in {CN} today?',
         f"916 is the BIS hallmark grade for 22 carat gold (91.6% pure). The 916 gold rate in {CN} today is {rs(T[22])} per gram, or {rs(T[22] * 10)} per 10 grams, before 3% GST and making charges."),
        (f'What is the price of 1 tola gold in {CN} today?',
         f"A traditional tola is 11.664 grams, so 1 tola of 24K gold is about {rs(T[24] * 11.664)} and 1 tola of 22K about {rs(T[22] * 11.664)} today. Many jewellers round a tola to 12 grams: {rs(T[24] * 12)} for 24K."),
        (f'What will the gold rate be tomorrow in {CN}?',
         "No one can say for certain. Tomorrow's rate is set by the international gold price, the dollar-rupee rate and local demand overnight. This page shows each day's rate as it is published, with the last 10 days and the monthly trend."),
    ],
    'history': [
        (f'What was the gold rate in {CN} 10 days ago?',
         f"On {G.TEN_DAY[-1][0]}, 24K gold was {rs(G.TEN_DAY[-1][1] / 10)} per gram ({rs(G.TEN_DAY[-1][1])} per 10 grams). Today it is {rs(T[24])} per gram, "
         f"a change of {sgp((T[24] * 10 / G.TEN_DAY[-1][1] - 1) * 100)} over the period."),
        (f'What was the highest gold rate in {CN} in the last 10 days?',
         f"24K gold touched {rs(max(r[1] for r in G.TEN_DAY))} per 10 grams on {G.TEN_DAY[[r[1] for r in G.TEN_DAY].index(max(r[1] for r in G.TEN_DAY))][0]}. The lowest in the same period is today's {rs(min(r[1] for r in G.TEN_DAY))}."),
        ('How much has the gold rate fallen in the last 3 months?',
         f"24K gold was {rs(G.SERIES['3M'][0][1])} per gram on {G.SERIES['3M'][0][0][8:]} September and is {rs(T[24])} today, a change of {sgp((T[24] / G.SERIES['3M'][0][1] - 1) * 100)}. "
         "The monthly table on this page shows each month's first and last day, high and low."),
        (f'What factors affect the gold price in {CN}?',
         "Six things move it: the international gold price in dollars, the dollar-rupee rate, import duty and GST, buying by central banks and Gold ETFs, "
         "interest rates and inflation, and festival and wedding demand. The first two move it every day; the others shift it over weeks and months."),
    ],
    'calculator': [
        (f'How much gold can I buy for ₹1 lakh in {CN}?',
         f"At {rs(T[24])} per gram, ₹1,00,000 buys about {100000 / T[24]:.3f} grams of 24K gold before GST, or {100000 / (T[24] * 1.03):.3f} grams once 3% GST is added. "
         "Making charges, if you buy jewellery, reduce the grams further."),
        ('How much gold loan can I get on 25 grams of 22K gold?',
         f"25 grams of 22K gold is worth {rs(T[22] * 25)} at {rs(T[22])} per gram. At a loan-to-value ratio of 75% a lender could offer about {rs(T[22] * 25 * .75)}. "
         "Each lender sets its own ratio, charges and the gold it accepts. Indiabulls Securities does not offer gold loans."),
    ],
    'invest': [
        ('What is a Gold ETF?',
         "A Gold ETF is a fund listed on NSE and BSE whose units are backed by gold, usually 99.5% pure. You buy and sell units through a Demat account at market prices, "
         "with no making charge or wastage. A yearly fund expense ratio applies."),
        ('Is it cheaper to buy gold jewellery or a Gold ETF?',
         f"The gold is the same price either way, but jewellery adds making charges, GST and a hallmarking fee. In the calculator, 10 grams of 24K gold with 14% making charges costs {rs(COST['phys'])} "
         f"as jewellery and about {rs(COST['etf'])} as an ETF. Jewellery gives you something to wear; an ETF is easier to sell."),
    ],
    'guide': [
        ('What is the difference between KDM and 916 gold?',
         "KDM refers to jewellery soldered with a cadmium alloy, an older practice; it is not a purity grade. 916 is the BIS hallmark grade for 22 carat gold, 91.6% pure. Buy by the BIS hallmark and its HUID, not by a KDM claim."),
        ('How many grams are in a troy ounce?',
         "One troy ounce is 31.1035 grams. The international gold price is quoted in dollars per troy ounce, which is why it differs from the 28.35 grams of an everyday ounce."),
        (f'Where can I sell gold in {CN}?',
         "You can sell gold jewellery or coins back to a jeweller, exchange them for new jewellery, or sell a Gold ETF or Sovereign Gold Bond on the exchange. "
         "Ask for the rate, the purity test result and any deduction in writing, and compare more than one offer on the same day."),
    ],
}

# the FAQs above, by index, for the tab each one belongs to
FAQ_PAGES = {'overview': [0, 1, 2, 5], 'history': [3, 4], 'calculator': [8, 9], 'invest': [11, 12], 'guide': [6, 7, 10, 13]}
faq_of = lambda key: [FAQS[i] for i in FAQ_PAGES[key]] + EXTRA_FAQS.get(key, [])

# ---------------------------------------------------------------- the five tab pages (like the stock page's Overview, Technicals, F&O, News and Events)
PAGES = {
    'overview': dict(file='index.html', tab='Overview', crumb=None, h1=f'Gold Rate Today <span>in {CN} ({G.ASOF})</span>', title=TITLE, desc=DESC,
                     og=f'Gold Rate Today in {CN}: 24K, 22K and 18K | Indiabulls Securities',
                     secs=[('overview', 'At a glance'), ('today-vs-yesterday', 'Vs yesterday'), ('this-week', 'This week'), ('weight-matrix', 'By weight'), ('city-directory', 'Cities'), ('silver-rate', 'Silver'), ('faq', 'FAQs')],
                     faq_h=f'Gold Rate in {CN}: Frequently Asked Questions', faq_i='What people ask about today\'s rate, using the figures on this page.'),
    'history': dict(file='price-history.html', tab='Price history', crumb='Price History', h1=f'Gold Price History <span>in {CN}</span>',
                    title=f'Gold Price History in {CN}: Last 10 Days, Monthly and Yearly',
                    desc=f"{CN} gold price history: daily 24K, 22K and 18K rates for the last 10 days, monthly highs and lows for 2026, and yearly gold prices in India since 1964.",
                    og=f'Gold Price History in {CN} | Indiabulls Securities',
                    secs=[('history-10d', '10 days'), ('history-monthly', 'Monthly'), ('history-yearly', 'Since 1964'), ('why-rates-change', 'Why it changes'), ('faq', 'FAQs')],
                    faq_h='Gold Price History: Frequently Asked Questions', faq_i=f'What people ask about how the {CN} gold rate has moved.'),
    'calculator': dict(file='calculator.html', tab='Calculator', crumb='Calculator', h1=f'Gold Price Calculator <span>for {CN}</span>',
                       title=f'Gold Price Calculator {CN}: Making Charges, GST and Loan Value',
                       desc=f"Work out what gold costs in {CN}: weight, purity, making charges, 3% GST and the hallmarking fee, next to a Gold ETF. Also rupees to grams and gold loan value.",
                       og=f'Gold Price Calculator for {CN} | Indiabulls Securities',
                       secs=[('cost-calculator', 'Cost calculator'), ('bill-steps', 'The bill'), ('budget-loan', 'Budget and loan'), ('gold-loan', 'Gold loan'), ('faq', 'FAQs')],
                       faq_h='Gold Calculator: Frequently Asked Questions', faq_i='What people ask about making charges, GST, budgets and gold loans.'),
    'invest': dict(file='invest-in-gold.html', tab='Invest in gold', crumb='Invest in Gold', h1=f'Ways to Invest in Gold <span>from {CN}</span>',
                   title=f'Invest in Gold from {CN}: Gold ETF vs Physical Gold, SGB, Mutual Funds',
                   desc=f"Invest in gold from {CN}: compare physical gold, Gold ETFs on NSE and BSE, Sovereign Gold Bonds, gold mutual funds and MCX futures, with costs, tax periods and a Gold ETF SIP.",
                   og=f'Invest in Gold from {CN}: ETF, SGB, Mutual Fund | Indiabulls Securities',
                   secs=[('invest-gold', 'Compare'), ('buy-gold-etf', 'Buy a Gold ETF'), ('gold-schemes', 'SIP and schemes'), ('gold-safe', 'Is gold safe'), ('mcx-festive', 'MCX and festive'), ('faq', 'FAQs')],
                   faq_h='Investing in Gold: Frequently Asked Questions', faq_i='What people ask before they put money into gold.'),
    'guide': dict(file='buying-guide.html', tab='Buying guide', crumb='Buying Guide', h1=f'Gold Buying Guide <span>for {CN}</span>',
                  title=f'Gold Buying Guide {CN}: 22K vs 24K, BIS Hallmark, HUID, Tax, Selling',
                  desc=f"Before you buy gold in {CN}: what 22K, 24K and 18K mean, how to check a BIS hallmark and HUID, gold weight units, tax and PAN rules, buyback and where to sell.",
                  og=f'Gold Buying Guide for {CN} | Indiabulls Securities',
                  secs=[('units', 'Units'), ('carat-guide', '22K vs 24K'), ('hallmark', 'Hallmark'), ('sell-gold', 'Selling'), ('gold-tax', 'Tax'), ('local-market', CN), ('faq', 'FAQs')],
                  faq_h='Gold Buying: Frequently Asked Questions', faq_i='What people ask before they buy or sell gold.'),
}
ORDER = list(PAGES)
FILES = {k: v['file'] for k, v in PAGES.items()}
URLS = {k: URL if k == 'overview' else f'{URL}/{v["file"][:-5]}' for k, v in PAGES.items()}
SEC_PAGE = {sid: k for k, v in PAGES.items() for sid, _ in v['secs']}
SEC_PAGE.update({s: k for k, s in (('cost-calculator', 'calculator'),)})   # the rail's calculator link


# ---------------------------------------------------------------- head, schema, page
def ld(key):
    P = PAGES[key]; u = URLS[key]
    org = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO,
           'identifier': {'@type': 'PropertyValue', 'propertyID': 'SEBI registration (stock broker)', 'value': 'INZ000036136'}}
    page = {'@type': 'WebPage', '@id': u + '#page', 'url': u, 'name': P['title'], 'description': P['desc'], 'inLanguage': 'en-IN', 'dateModified': G.ASOF_ISO,
            'publisher': {'@id': S.DOMAIN + '/#org'}, 'breadcrumb': {'@id': u + '#crumbs'}}
    items = [('Home', S.DOMAIN + '/'), ('Markets', S.DOMAIN + '/markets'), ('Gold Rates', S.DOMAIN + '/gold-rates'), *([(f'Gold Rate in {PL["state"]}', S.DOMAIN + STATE_HREF)] if PL['has_state'] else []), (f'Gold Rate Today in {CN}', URL)]
    if key != 'overview': items.append((P['crumb'], u))
    crumbs = {'@type': 'BreadcrumbList', '@id': u + '#crumbs', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': h} for i, (n, h) in enumerate(items)]}
    graph = [org, page, crumbs]
    if key in ('overview', 'history'):
        graph.append({'@type': 'Dataset', 'name': f'Daily gold rate in {CN} (24K, 22K and 18K)', 'description': f'Gold rate per gram in {CN} for 24K, 22K and 18K gold, with the change from the previous day, '
                      'daily rates for the last 10 days, monthly figures for 2026 and yearly rates since 1964, as the IBJA and MCX spot benchmark before GST and making charges.',
                      'temporalCoverage': f'2018/{G.ASOF_ISO[:10]}', 'spatialCoverage': {'@type': 'Place', 'name': f'{CN}, {PL["state"]}, India'}, 'dateModified': G.ASOF_ISO[:10],
                      'creator': {'@id': S.DOMAIN + '/#org'}, 'inLanguage': 'en-IN'})
    graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq_of(key)]})
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)


def steps_card(items):   # numbered steps in a card, as the stock page's How to buy
    return '<div class="ds-card">' + DM.steps(items) + '</div>'


def ret(name, i):
    v = G.RETURNS[name][i]
    return chgc(v, sgp(v)) if v is not None else '<span class="ds-asof">New</span>'


def rail_list(title, head, rows, more, note=''):
    """A list card in the side column: a title, a compact table, a link to the full section."""
    tr = ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(f'<td>{c}</td>' for c in r[1:]) + '</tr>' for r in rows)
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    return (f'<div class="ds-card ds-card--flush"><div class="ds-card-head"><h3>{title}</h3>{note}</div><div class="ds-table ds-table--compact" role="region" aria-label="{title}" tabindex="0"><table>'
            f'<caption class="ds-sr-only">{title}</caption><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div><a class="ds-card-foot" href="{more[0]}">{more[1]}</a></div>')


def chrome(foot_label, bar_label, source=None):
    """The header, side card, footer and bottom bar every gold page shares. foot_label: the last breadcrumb in the footer."""
    stock = open(os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    hdr = S.header([('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE'), ('/indices/nifty-50', 'N', 'Nifty 50', 'NIFTY · NSE · INDEX')])
    note = f'<p class="ds-asof">NAV returns to {G.NAV_DATE}. 3Y is a yearly average.</p>'
    lists = (rail_list('Gold ETFs on NSE', ['Fund', '1Y', '3Y'], [[LG.named(n, f'{n}<small>{s}</small>'), ret(n, 0), ret(n, 1)] for n, s in G.ETFS[:6]], ('#invest-gold', 'See more<span class="ds-sr-only"> Gold ETFs</span>'), note) +
             rail_list('Gold mutual funds', ['Fund', '1Y', '3Y'], [[LG.named(n, f'{n}<small>Direct, growth</small>'), ret(n, 0), ret(n, 1)] for n, _ in G.GOLD_FUNDS], ('#invest-gold', 'See more<span class="ds-sr-only"> gold funds</span>'), note))
    rail_of = lambda key: S.rail('Invest in gold with zero making charges', 'Open a demat account', 'Open a Demat account', 'Gold ETFs, gold funds and MCX gold in one account.',
                  ['0% making and wastage charges', 'Buy and sell on NSE and BSE', 'Start with one ETF unit or a SIP', 'Long-term gains after 12 months on ETFs'],
                  ('#cost-calculator', 'Compare physical gold and ETF cost'), extra='' if key == 'invest' else lists, legal=False)
    footer = S.footer(S.crumbs([('Home', '/'), ('Markets', '/markets'), ('Gold Rates', '/gold-rates'), (foot_label, None)]), None, None, tab('ft-2'), tab('ft-3'), G.ASOF,
                      source or f'Gold rates are the IBJA and MCX spot benchmark for Mumbai{LOCAL}.')
    bar = S.bottom_bar(bar_label, rs(T[24] * 10, 2), 'Open account', mirror='price')
    return hdr, rail_of, footer, bar


def build():
    S.reset()
    hdr, rail_of, footer, bar = chrome(f'Gold Rate Today in {CN}', f'Gold rate in {CN}')
    SEC = sections()
    pages = {}
    for key in ORDER:
        P = PAGES[key]
        cr = S.crumbs([('Home', '/'), ('Markets', '/markets'), ('Gold Rates', '/gold-rates')] + ([(f'Gold Rate in {PL["state"]}', STATE_HREF)] if PL['has_state'] else []) + ([(f'Gold Rate Today in {CN}', None)] if key == 'overview' else [(f'Gold Rate Today in {CN}', 'index.html'), (P['crumb'], None)]))
        tabs = S.page_tabs([(FILES[k], PAGES[k]['tab'], k == key) for k in ORDER], 'Gold rate pages')
        secbar = S.secbar(f'Gold · {CN}', rs(T[24] * 10, 2), 'down', f'{MINUS}{inr(-D1[24] * 10, 2)} ({abs(P1[24]):.2f}%)', [(FILES[k], PAGES[k]['tab'], k == key) for k in ORDER], P['secs'])
        main = ''.join(faq_block(faq_of(key), P['faq_h'], P['faq_i']) if sid == 'faq' else SEC[sid] for sid, _ in P['secs'])
        if key == 'overview':
            main += SEC['source']
        main += SEC['other-cities']
        also = S.links('Also see:', [(FILES[k], PAGES[k]['tab']) for k in ORDER if k != key] + [('/commodity-trading', 'Commodity trading'), ('/etf', 'ETFs'), ('/open-demat-account', 'Demat account')])
        main += also + '\n' + S.cta_card('Invest in gold with zero making charges', 'Gold ETFs, gold funds and MCX gold in one account.', 'Open a Demat account')
        html_ = (S.head(P['title'], P['desc'], URLS[key], ld(key), BASE, None, '', G.ASOF_ISO, P['og'])
                 + S.body(BASE, hdr, cr, top_html(P['h1'], LEAD) + tabs + secbar, main, rail_of(key), footer, bar, spacious=True))
        html_ = html_.replace('class="ds-prose"', 'class="ds-prose ds-prose--full"')   # the text fills the main column (owner: no empty band at the right)
        # a link to a section that lives on another tab goes to that tab
        ids = set(re.findall(r'\bid="([^"]+)"', html_))
        html_ = re.sub(r'href="#([a-z0-9-]+)"', lambda m: m.group(0) if m.group(1) in ids or m.group(1) not in SEC_PAGE or SEC_PAGE[m.group(1)] == key else f'href="{FILES[SEC_PAGE[m.group(1)]]}#{m.group(1)}"', html_)
        pages[key] = html_
    return pages


def write():
    slug = f'gold-rate-today-in-{PL["slug"]}'; d = os.path.join(ROOT, 'pages', 'gold-rates', slug); os.makedirs(d, exist_ok=True)
    pages = build(); n = 0; names = []
    for key, s in pages.items():
        name = FILES[key][:-5]
        open(os.path.join(d, name + '.html'), 'w').write(s); n += len(s); names.append(f'gold-rates/{slug}/' + name)
    return n, names


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {", ".join(names)} ({n:,} bytes)')
