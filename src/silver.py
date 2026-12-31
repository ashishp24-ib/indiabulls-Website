#!/usr/bin/env python3
"""Silver Rate Today: the gold pages' layout for silver. A five-tab page for each of the 15 priced cities (/silver-rates/silver-rate-today-in-<city>), a page for each state and the India page.
Same chrome, price block, chart, tabs, tables, calculators and side card as the gold pages (src/gold.py): the printers are gold.py's, the copy and the numbers are silver's (src/silver_data.py).
Silver is priced per gram and per kg in three purities: 999 fine silver, 925 sterling and 800. Built from components and patterns only: no page-only classes, no inline style except custom properties.
python3 src/silver.py writes the reference pages; SILVER_ALL=1 writes a page for every place (src/silver_pages.py)."""
import logos as LG
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import shell as S
import render as R
import demat as DM
import gold as GD
import gold_data as G
import silver_data as V

E = html.escape
MINUS = R.MINUS
inr = R.indian
rs = lambda v, d=0: '₹' + inr(v, d)
r2 = lambda v: rs(v, 2)
chgc, sg, sgp = GD.chgc, GD.sg, GD.sgp
ntable, field, number, select, chips_pick, tile, read_card, steps_card = GD.ntable, GD.field, GD.number, GD.select, GD.chips_pick, GD.tile, GD.read_card, GD.steps_card
KEYS = V.KEYS
RANGES = GD.RANGES
SD = lambda slug: f'/silver-rates/silver-rate-today-in-{slug}'
GU = lambda slug: f'/gold-rates/gold-rate-today-in-{slug}'
HUB = '/silver-rates'
up = lambda t: f'<b class="ds-change--plain ds-change--up">{t}</b>'
dn = lambda t: f'<b class="ds-change--plain ds-change--down">{t}</b>'
word = lambda v: 'rose' if v > 0 else 'fell' if v < 0 else 'was unchanged'
PURE = [('999', 'Fine silver', 'Bars, coins and investment silver. Soft, so rarely made into ornaments.'),
        ('925', 'Sterling silver', 'Most silver jewellery and silverware: chains, anklets, bangles, cutlery.'),
        ('800', '80% silver', 'Some utensils and traditional pieces, where more copper is mixed in for strength.')]
KG_NOTE = 'Silver is quoted per gram and per kg.'
ETF_NAMES = 'Nippon India Silver ETF, ICICI Prudential Silver ETF, HDFC Silver ETF and Kotak Silver ETF'


# ---------------------------------------------------------------- copy that does not depend on the place
def drivers(cn):
    return [('monitoring', 'The international silver price', f'Silver is priced in dollars worldwide, so a move in London or New York reaches {cn} the same day.'),
            ('tune', 'The dollar-rupee rate', 'A weaker rupee makes imported silver dearer in rupees even when the dollar price has not moved.'),
            ('shield', 'Import duty and GST', 'Customs duty on imported silver and 3% GST on the sale are part of what you pay, so a change in either shows up in the rate or the bill.'),
            ('apartment', 'Industrial demand', 'Solar panels, electronics and electric vehicles use silver, so factory demand moves the price as well as buying by savers.'),
            ('bar_chart', 'Gold and the gold-silver ratio', 'Silver often follows gold, but it moves further in both directions, so the number of grams of silver that buy 1 gram of gold keeps changing.'),
            ('event', 'Festival and wedding demand', 'Demand for coins, utensils and gifts rises around Dhanteras and the wedding season, which can widen the local premium.')]


CITY_WHY = [(None, 'Local taxes and levies', 'States and cities can add their own charges, so the same silver can cost a little more in one city than another.'),
            (None, 'Transport and insurance', 'Moving silver from the refiner to the city has a cost that is built into the dealer rate.'),
            (None, 'Local demand', 'A city with heavy festival or wedding buying can carry a higher premium than one with quiet demand.'),
            (None, 'Dealer and jeweller margins', 'The benchmark is the same, but each dealer adds a margin, so two shops in one street can quote different rates.')]

COMPARE = [('Purity or backing', '925 or 999 silver', 'Silver held by the fund', 'Invests in a Silver ETF', 'Contract-grade silver'),
           ('Making charges', 'On jewellery; a small premium on coins and bars', '<b>0%</b>', '<b>0%</b>', '<b>0%</b>'),
           ('Exit', 'Shop buyback', 'NSE and BSE market hours', 'Redeem with the fund house', 'Contract expiry'),
           ('Long-term after', 'More than 24 months', 'More than 12 months', 'More than 24 months', 'Tax rules apply'),
           ('Best for', 'Utensils, gifts and ornaments', 'Liquid silver holding', 'Monthly SIPs', 'Hedging and trading')]

ETF_STEPS = [('Open a Demat account', 'Apply online with your PAN and Aadhaar. A Demat account holds your ETF units, as it holds shares.'),
             ('Add money', 'Transfer funds to your trading account from your linked bank account.'),
             ('Find the Silver ETF', 'Search by fund name or NSE symbol, and read the fund\'s factsheet and its expense ratio.'),
             ('Buy units', 'Place a buy order in market hours. To build up slowly, buy the same amount every month.')]

BILL = [('Net silver weight × the day\'s rate', 'The weight of the silver alone, times the rate for its purity on the day you pay.'),
        ('Making charge or wastage', 'A percentage of the silver value, or a fixed amount per gram. Fine work and chains cost more than plain pieces.'),
        ('GST at 3%', 'Charged on the silver value plus the making charge.'),
        ('Stones, solder and polish', 'Priced and billed separately. Ask for the net silver weight, not the weight of the whole piece.')]

SAFE = [('lock', 'A store of value', 'People have held silver for centuries, and it is not tied to the profits of any one company.'),
        ('bar_chart', 'More volatile than gold', 'Silver swings further in both directions, because industry uses a large share of it and the market is smaller.'),
        ('pie_chart', 'A diversifier, not the whole plan', 'Many investors hold a small share of silver next to shares and bonds.')]

SELL = [('edit', 'Ask for the buy rate in writing', 'A shop pays below the rate of the day and may deduct for melting or polish. Ask for the rate, the purity result and every deduction.'),
        ('bookmark', 'Bring the bill and the hallmark', 'The original bill and a clear purity mark make a sale or an exchange simpler.'),
        ('candlestick_chart', 'Silver ETFs sell on the exchange', 'There is no purity test and no deduction: you sell at the market price during market hours.')]

TAX = [('show_chart', 'Listed Silver ETFs', 'Long-term gains after more than 12 months. Gains before that are taxed at your slab rate.'),
       ('pie_chart', 'Physical silver and silver mutual funds', 'Long-term gains after more than 24 months.'),
       ('person', 'PAN and cash limits', 'PAN is needed for a purchase above ₹2 lakh, and cash payments of ₹2 lakh or more are restricted.')]

HUID = [('BIS mark', 'The triangular Bureau of Indian Standards mark stamped on the piece.'),
        ('Purity grade', 'The fineness stamp, such as 800, 925 or 999.'),
        ('HUID', 'A unique alphanumeric Hallmark Unique ID, where the piece carries one.'),
        ('Check in the BIS Care app', 'Enter the HUID in the BIS Care app before you pay.')]

CHECKLIST = ['Compare the shop\'s rate for the day with the rate on this page, and ask which benchmark it follows.',
             'Ask for the making charge and wastage in writing, as a percentage and as an amount.',
             'Look for the BIS mark and the purity grade (925 for sterling), and check the HUID in the BIS Care app if there is one.',
             'Ask for an itemised bill that shows net silver weight, purity, making charge and GST.',
             'Ask about the buyback and exchange terms before you pay.']

MCX = [('candlestick_chart', 'Contract specs', 'MCX silver futures come in set sizes (Silver, Silver Mini and Silver Micro) with fixed expiry dates and delivery rules.'),
       ('tune', 'Why spot differs', 'A shop rate follows the spot rate and adds the dealer margin, making charges and 3% GST, so it differs from a futures price.')]

FESTIVE = [('event', 'Dhanteras, Akshaya Tritiya and weddings', 'Coins, utensils and gifts are in demand and the premium widens. Buying in a quieter week, or building a Silver ETF SIP, avoids the rush.'),
           ('lock', 'Advance and rate-lock schemes', 'When you buy for a wedding, compare net silver weight gram for gram, not just the headline making charge.')]

UNITS = [('Gram', '1 g', 1, 'Indian rates are quoted per gram'), ('10 grams', '10 g', 10, 'A common unit for small purchases'),
         ('Tola', '11.664 g', 11.664, 'Traditional; often rounded to 12 g'), ('100 grams', '100 g', 100, 'Coins and small bars'),
         ('Kilogram', '1,000 g', 1000, 'The unit a day\'s rate is quoted in'), ('Troy ounce', '31.1035 g', 31.1035, 'The international price, in dollars')]


# ---------------------------------------------------------------- derived text for a place
def facts(p):
    T, Y, D1, P1 = p['T'], p['Y'], p['D1'], p['P1']
    ten = [t[1]['999'] for t in p['ten']]
    f = dict(T=T, Y=Y, D1=D1, P1=P1, kg={k: T[k] * 1000 for k in KEYS}, hi=max(ten), lo=min(ten), hi_d=p['ten'][ten.index(max(ten))][0], lo_d=p['ten'][ten.index(min(ten))][0])
    f['r10'] = (T['999'] / ten[-1] - 1) * 100
    f['dir'] = 'up' if D1['999'] > 0 else 'down' if D1['999'] < 0 else 'flat'
    cities = [(c[0], V.row(c[0])) for c in G.CITIES]
    f['spread'] = max(r[3] for _, r in cities) - min(r[3] for _, r in cities)
    near = [c for c in p['nearby'] if c in V.MAJOR and c != p['name']] or [c for c in V.MAJOR if c != p['name']]
    f['near'] = near[0]; f['near_t'] = V.row(near[0])[3]
    return f


def lead_html(p, cn=None, shown=''):
    T = p['T']; cn = cn or p['name']
    return (f'\n  <p class="ds-price-block-lead">Today\'s silver price in {cn}{shown} is <b>{r2(T["999"])}</b> per gram for 999 fine silver, <b>{r2(T["925"])}</b> for 925 sterling '
            f'and <b>{r2(T["800"])}</b> for 800 silver. 1 kg of 999 silver costs <b>{rs(T["999"] * 1000)}</b>.</p>')


def faqs_for(p):
    cn = p['name']; T, Y, D1, P1 = p['T'], p['Y'], p['D1'], p['P1']; f = facts(p); kg = f['kg']
    gap = f['near_t'] - T['999']
    near_ans = (f"On {V.ASOF}, 999 silver is {r2(T['999'])} per gram in {cn} and {r2(f['near_t'])} in {f['near']}, " +
                ('so the two cities have the same rate. ' if abs(gap) < .005 else f"so {f['near']} is {r2(abs(gap))} per gram {'dearer' if gap > 0 else 'cheaper'}. ") +
                "Making charges and the 3% GST decide the final bill more than a gap of a few paise on the rate.")
    ov = [(f"What is today's silver rate in {cn}?",
           f"On {V.ASOF}, 999 silver is {r2(T['999'])} per gram ({rs(kg['999'])} per kg), 925 sterling silver is {r2(T['925'])} per gram and 800 silver is {r2(T['800'])} per gram. These rates are before 3% GST and making charges."),
          ('How much did the silver rate change today compared with yesterday?',
           f"999 silver {word(D1['999'])} {r2(abs(D1['999']))} per gram ({rs(abs(D1['999']) * 1000)} per kg, {abs(P1['999']):.2f}%) from yesterday's {r2(Y['999'])}, to {r2(T['999'])}. "
           f"925 sterling {word(D1['925'])} {r2(abs(D1['925']))} per gram, to {r2(T['925'])}."),
          (f'What is the silver rate in {cn} per kg?',
           f"1 kg of 999 silver is {rs(kg['999'])} in {cn} today, 1 kg of 925 sterling is {rs(kg['925'])} and 1 kg of 800 silver is {rs(kg['800'])}. Per 10 grams, 999 silver is {rs(T['999'] * 10, 2)}."),
          ('Why is the silver rate different in different cities?',
           f"Local taxes and levies, transport, local demand and dealers' margins differ a little from city to city. Silver rates stay close: across the {len(G.CITIES)} cities on this page the gap between the cheapest and the dearest "
           f"is {r2(f['spread'])} per gram for 999 silver."),
          ('What is the difference between 999, 925 and 800 silver?',
           "999 is fine silver, 99.9% pure, soft and sold as coins and bars. 925 is sterling silver, 92.5% silver mixed with other metals so jewellery and silverware hold their shape. "
           "800 is 80% silver. The rate falls with purity."),
          (f'Is silver cheaper in {f["near"]} than in {cn} today?', near_ans),
          (f'What will the silver rate be tomorrow in {cn}?',
           "No one can say for certain. Tomorrow's rate is set by the international silver price, the dollar-rupee rate and local demand overnight. This page shows each day's rate, with the last 10 days and the monthly trend.")]
    hi = [(f'What was the silver rate in {cn} 10 days ago?',
           f"On {p['ten'][-1][0]}, 999 silver was {r2(p['ten'][-1][1]['999'])} per gram ({rs(p['ten'][-1][1]['999'] * 1000)} per kg). Today it is {r2(T['999'])} per gram, a change of {sgp(f['r10'])} over the period."),
          (f'What was the highest silver rate in {cn} in the last 10 days?',
           f"999 silver touched {r2(f['hi'])} per gram ({rs(f['hi'] * 1000)} per kg) on {f['hi_d']}. The lowest in the same period was {r2(f['lo'])} on {f['lo_d']}."),
          (f'What factors affect the silver price in {cn}?',
           "Six things move it: the international silver price in dollars, the dollar-rupee rate, import duty and GST, factory demand for solar, electronics and vehicles, the gold-silver ratio, "
           "and festival and wedding demand. The first two move it every day; the others shift it over weeks and months.")]
    ca = [(f'How much silver can I buy for ₹1 lakh in {cn}?',
           f"At {r2(T['999'])} per gram, ₹1,00,000 buys about {100000 / T['999']:.1f} grams of 999 silver before GST, or {100000 / (T['999'] * 1.03):.1f} grams once 3% GST is added. Making charges, if you buy jewellery, reduce the grams further."),
          ('How are making charges and 3% GST calculated on silver jewellery?',
           "The shop multiplies the weight by the day's rate, adds making charges and wastage as a percentage of that value, and charges 3% GST on the total. Silver ETFs bought on NSE or BSE carry no making charge or wastage.")]
    inv = [('What is a Silver ETF?',
            "A Silver ETF is a fund listed on NSE and BSE whose units are backed by silver. You buy and sell units through a Demat account at market prices, with no making charge or wastage. A yearly fund expense ratio applies."),
           ('Is it cheaper to buy silver jewellery or a Silver ETF?',
            "The silver is the same price either way, but jewellery adds making charges and GST. In the calculator, 100 grams of 999 silver with 12% making charges costs more as jewellery than as an ETF. Jewellery gives you something to wear; an ETF is easier to sell.")]
    gd = [('What is 925 silver and how do I check it?',
           "925 means 92.5% silver, the standard for sterling jewellery. Look for the BIS mark and the purity grade on the piece, check the HUID in the BIS Care app if it has one, and ask the shop for an itemised bill."),
          ('How many grams are in a tola and a troy ounce?',
           "A traditional tola is 11.664 grams, often rounded to 12. One troy ounce is 31.1035 grams, the unit of the international silver price in dollars."),
          (f'Where can I sell silver in {cn}?',
           "You can sell silver jewellery, coins or bars back to a shop, exchange them for new pieces, or sell a Silver ETF on the exchange. Ask for the rate, the purity test result and any deduction in writing, and compare more than one offer on the same day.")]
    return dict(overview=ov, history=hi, calculator=ca, invest=inv, guide=gd)


# ---------------------------------------------------------------- the top of the page (price block, chart and tiles)
def rates_json(p):
    d = {'rates': dict(p['T']), 'prev': dict(p['Y']), 'per': {str(g): w for g, w in V.PER.items()}, 'names': V.NAMES, 'gst': V.GST, 'hallmark': 0, 'etf_fee': V.ETF_FEE, 'unit': '', 'ref': '999'}
    return '<script type="application/json" data-ds-rates>' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '</script>'


def places_options(sel):
    opt = lambda name, on: f'<option value="{SD(V.SLUG(name))}"{" selected" if on else ""}>{name}</option>'
    return (opt(sel, True) if sel and sel not in V.MAJOR else '') + ''.join(opt(c, c == sel) for c in V.MAJOR)


def top_html(p, base, h1, lead, sel=None):
    cn = p['name']; T, D1, P1 = p['T'], p['D1'], p['P1']
    sel = cn if sel is None else sel
    city_opts = ('<option value="" selected disabled>Choose a city</option>' if not sel else '') + places_options(sel)
    cand = {k: [[d, v * V.DEFAULT_G, v * V.DEFAULT_G, v * V.DEFAULT_G, v * V.DEFAULT_G] for d, v in rows] for k, rows in p['series'].items()}
    chart = R.price_chart(cand, None, ranges_order=RANGES, first='10D', types=False, bare=True, cur='₹')
    tiles = ''.join(f'<div class="ds-stat"><dt>{k} per gram</dt><dd>{r2(T[k])}<small>{chgc(D1[k], sgp(P1[k]))} · {V.WORDS[k]}</small></dd></div>' for k in KEYS)
    d1 = D1['999'] * V.DEFAULT_G
    chg = f'{"+" if d1 >= 0 else MINUS}{inr(abs(d1), 2)} ({abs(P1["999"]):.2f}%)'
    qsel = ''.join(f'<option value="{g}"{" selected" if g == V.DEFAULT_G else ""}>{t}</option>' for g, t in V.QUOTE)
    wchips = chips_pick('Weight', 'grams', [(str(g), t) for g, t in V.QUOTE], str(V.DEFAULT_G)).replace('class="ds-chips', 'class="ds-chips ds-web-only').replace('role="group"', 'role="group" aria-labelledby="lbl-grams"').replace(' aria-label="Weight"', '')
    pchips = chips_pick('Purity', 'karat', [(k, k) for k in KEYS], '999').replace('role="group"', 'role="group" aria-labelledby="lbl-karat"').replace(' aria-label="Purity"', '')
    return f'''<section id="top" aria-label="Silver rate in {cn}" data-ds-quote>
{rates_json(p)}
<div class="ds-calc">
<div class="ds-price-block">
  <div class="ds-price-block-top">
    <span class="ds-avatar ds-avatar--lg ds-avatar--logo"><img src="{base}dist/images/silver.png" alt="Silver" width="44" height="44" fetchpriority="high"></span>
    <div class="ds-price-block-actions">
      <label class="ds-sr-only" for="city">City</label><div class="ds-field-control ds-field-control--select"><select id="city" data-ds-go>{city_opts}</select></div>
    </div>
  </div>
  <h1 class="ds-price-block-title">{h1}</h1>
  <div class="ds-price-block-price">
    <b class="ds-price-block-ltp" id="price" data-q="price" data-ds-announce="Silver price">{rs(T['999'] * V.DEFAULT_G, 2)}</b>
    <span class="ds-change ds-change--{"up" if d1 >= 0 else "down"} ds-change--plain" id="chg" data-q="change">{chg}</span>
  </div>
  <div class="ds-price-block-meta"><span class="ds-asof">Last updated: {V.ASOF}</span><span class="ds-price-block-per" data-q="per">999 · {V.PER[V.DEFAULT_G]}</span></div>{lead}
</div>
<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-3">{tiles}</dl>
<div class="ds-calc-in ds-calc-in--2">
  <div class="ds-field"><span class="ds-field-label" id="lbl-karat">Purity</span>{pchips}</div>
  <div class="ds-field"><span class="ds-field-label" id="lbl-grams">Weight</span>{wchips}<div class="ds-field-control ds-field-control--select ds-field-control--chip ds-phone-only"><select aria-labelledby="lbl-grams" data-ds-quote-pick="grams">{qsel}</select></div></div>
</div>
{chart}
<noscript><p class="ds-prose">999 silver in {cn}: {r2(T['999'])} per gram on {V.ASOF}. Turn on JavaScript for the interactive chart and weight picker.</p></noscript>
</div>
</section>
'''


def scale_k(lo_lbl, hi_lbl, lo, hi, now):
    """The range gauge, for 999 silver per kg."""
    pc = (now - lo) / (hi - lo) * 100 if hi > lo else 0
    return (f'<div class="ds-scale" style="--p:{pc:.1f}%"><div class="ds-scale-ends"><div><span>{lo_lbl}</span><b>{inr(lo * 1000, 0)}</b></div><div><span>{hi_lbl}</span><b>{inr(hi * 1000, 0)}</b></div></div>'
            f'<div class="ds-scale-track" aria-hidden="true"><i></i><span class="ds-scale-value">{rs(now * 1000, 0)}</span></div></div>')


# ---------------------------------------------------------------- the sections, once per place; each tab page picks the ones it shows
def pills(label, names, link, skip=None, lead=''):
    return (f'<h3>{label}</h3><nav class="ds-link-list ds-link-list--pills" aria-label="{label}">' + lead
            + ''.join(f'<a href="{link(c)}">{c}</a>' for c in names if c != skip) + '</nav>')


def sections(p):
    S.reset()
    cn = p['name']; T, Y, D1, P1, TEN = p['T'], p['Y'], p['D1'], p['P1'], p['ten']; f = facts(p); sec = DM.section
    SER = p['series']; now = T['999']
    g10 = [v for _, v in SER['10D']]; g3 = [v for _, v in SER['3M']]
    lo10, hi10, lo3, hi3 = min(g10), max(g10), min(g3), max(g3)
    below = lambda hi: (hi - now) / hi * 100; above = lambda lo: (now - lo) / lo * 100
    pos10 = (f'{dn(f"{below(hi10):.1f}% below")} the 10‑day high · ' + (f'{up(f"{above(lo10):.1f}% above")} the 10‑day low' if above(lo10) >= .05 else 'at the 10‑day low')) if below(hi10) >= .05 else \
            (f'at the 10‑day high · {up(f"{above(lo10):.1f}% above")} the 10‑day low')
    pos3 = f'{dn(f"{below(hi3):.1f}% below")} the 3‑month high · {up(f"{above(lo3):.1f}% above")} the 3‑month low'
    tip = S.info('Where today\'s 999 rate sits between the lowest and highest rate over the period, per kg', 'About the rate range')
    out = {}
    ret = [(pn, (now / V.price_at(p, d) - 1) * 100) for pn, d in V.RETURN_FROM]
    rets = ''.join(f'<div class="ds-stat"><dt>{pn}</dt><dd>{chgc(v, ("+" if v >= 0 else MINUS) + f"{abs(v):.1f}%")}</dd></div>' for pn, v in ret)
    m10 = (now / g10[0] - 1) * 100
    out['overview'] = f'''<section class="ds-section" id="overview"><h2>Today's Silver Rate in {cn} at a Glance {tip}</h2>
<div class="ds-prose"><p>The <b>999 silver rate in {cn} today is {r2(T['999'])} per gram</b> ({rs(f['kg']['999'])} per kg). <b>925 sterling silver is {r2(T['925'])} per gram</b> ({rs(f['kg']['925'])} per kg)
and <b>800 silver is {r2(T['800'])} per gram</b> ({rs(f['kg']['800'])} per kg). All three {word(D1['999'])} {abs(P1['999']):.2f}% from yesterday.</p>
<ul><li>999 silver {word(D1['999'])} {r2(abs(D1['999']))} per gram since yesterday; 925 {word(D1['925'])} {r2(abs(D1['925']))} and 800 {word(D1['800'])} {r2(abs(D1['800']))}.</li>
<li>Over the last 10 days, 999 silver is {"up" if m10 >= 0 else "down"} {abs(m10):.2f}%, between {r2(lo10)} and {r2(hi10)} per gram.</li>
<li>A jeweller's bill adds 3% GST and making charges to these rates: <a href="#cost-calculator">work out the total</a>.</li></ul></div>
<h3>Where today's 999 rate sits <small class="ds-asof">per kg</small></h3>
{scale_k('10-day low', '10-day high', lo10, hi10, now)}
{scale_k('3-month low', '3-month high', lo3, hi3, now)}
<p class="ds-prose">{pos10}<br>{pos3}</p>
<h3>Returns <small class="ds-asof">999, to today's rate</small></h3>
<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-7">{rets}</dl>
<p class="ds-asof">Returns show the change in the 999 rate over each period up to today's rate. Updated {V.ASOF}.</p>
{S.links('Learn more:', [('#cost-calculator', 'Silver price calculator'), ('#invest-silver', 'Ways to invest in silver'), ('#purity-guide', '999 vs 925 silver')])}
</section>\n'''

    rows = [[f'{k} {V.WORDS[k]}', r2(T[k]), r2(Y[k]), chgc(D1[k], f'{sg(D1[k], 2)} ({sgp(P1[k])})'), rs(f['kg'][k])] for k in KEYS]
    out['today-vs-yesterday'] = sec('today-vs-yesterday', f'999, 925 and 800 Silver Rate in {cn}: Today vs Yesterday',
            ntable(f'Silver rate in {cn} today and yesterday, per gram', ['Per gram', 'Today', 'Yesterday', 'Change', 'Today, per kg'], rows, ' ds-table--compact', hide=(2, 4)))

    wk = [[f'{d[:6]}<span class="ds-web-only">{d[6:]}</span>', r2(v['999']), r2(v['925']), r2(v['800']), chgc(pc, sgp(pc) if pc else '0.00%')] for d, v, pc in TEN[:5]]
    out['this-week'] = sec('this-week', f'Silver Rate in {cn} This Week',
            '<p class="ds-prose">999, 925 and 800 silver per gram for the last five days.</p>' +
            ntable(f'Silver rate in {cn} this week, per gram', ['Date', '999', '925', '800', '999 change'], wk, ' ds-table--compact', hide=(4,)) +
            S.links('More history:', [('#history-10d', 'Last 10 days'), ('#history-monthly', 'Month by month')]))

    cell = lambda k, g: f'{rs(T[k] * g, 2 if g < 10 else 0)}<small>{chgc(D1[k], sg(D1[k] * g, 2 if g < 10 else 0))}</small>'
    rows = [[w, cell('999', g), cell('925', g), cell('800', g)] for g, w in V.WEIGHTS]
    out['weight-matrix'] = sec('weight-matrix', f'Silver Price per Gram, 10 g, 100 g and 1 kg in {cn}',
            ntable(f'Silver price in {cn} by weight and purity', ['Weight', '999', '925', '800'], rows, ' ds-table--compact') +
            '<p class="ds-asof">Silver rates are quoted per gram and per kg. A tola is 11.664 grams; the buying guide has the units.</p>')

    chips = ('<div class="ds-chips" role="group" aria-label="Region" data-ds-chipfilter="#city-rows">' + ''.join(
        f'<button type="button" aria-pressed="{"true" if v == "all" else "false"}" data-value="{v}">{t}</button>' for v, t in (('all', 'All'), ('west', 'West'), ('north', 'North'), ('south', 'South'), ('east', 'East'))) + '</div>')
    near = {n: i for i, n in enumerate(p['nearby'])}
    crow = ''
    for c in sorted(V.MAJOR, key=lambda n: (0 if n == cn else 1 if n in near else 2, near.get(n, 0))):
        _, st, rg, a, b, d = V.row(c)
        sp = a - now
        spread = 'Base' if c == cn else (f'+{r2(sp)}' if sp > .004 else f'{MINUS}{r2(-sp)}' if sp < -.004 else 'Same')
        link = f'<a class="ds-link" href="{SD(V.SLUG(c))}">{c}</a>' if c != cn else c
        crow += f'<tr data-filter="{rg}"><th scope="row">{link}<small>{st}</small></th><td>{r2(a)}</td><td>{r2(b)}</td><td>{r2(d)}</td><td class="ds-web-only">{spread}</td></tr>'
    ctable = ('<div class="ds-card ds-card--flush"><div class="ds-table ds-table--compact ds-table--even" role="region" aria-label="Silver rate per gram in Indian cities" tabindex="0"><table><caption class="ds-sr-only">Silver rate per gram in Indian cities</caption>'
              f'<thead><tr><th scope="col">City</th><th scope="col">999</th><th scope="col">925</th><th scope="col">800</th><th scope="col" class="ds-web-only">999 vs {cn}</th></tr></thead>'
              f'<tbody id="city-rows">{crow}</tbody></table></div></div>')
    out['city-directory'] = sec('city-directory', f'Silver Rate Today in {cn} and Other Major Cities',
            f'<p class="ds-prose">999, 925 and 800 silver per gram in {len(V.MAJOR)} cities. Silver rates stay close from city to city: the gap between the cheapest and the dearest is {r2(f["spread"])} per gram. Pick a region, or a city to open its page.</p>' + chips + ctable)

    ratio = p['gold24'] / now
    gl = ''.join(tile(k, v) for k, v in (('Gold 24K per gram', rs(p['gold24'])), ('Silver 999 per gram', r2(now)), ('Gold : silver', f'~{ratio:.1f}×')))
    out['gold-rate'] = sec('gold-rate', f'Gold Rate and Silver Rate in {cn}',
            f'<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-3">{gl}</dl>' +
            f'<p class="ds-asof">About {ratio:.0f} grams of silver buy 1 gram of 24K gold at today\'s rates.</p>' +
            S.links('See also:', [(GU(p['slug']) if p['kind'] == 'city' else '/gold-rates', f'Gold rate in {cn}')]))

    # ---- price history
    unit = lambda u, x: [(([f'{d[:6]}<span class="ds-web-only">{d[6:]}</span>', rs(v['999'] * x, 2 if x == 1 else 0), rs(v['925'] * x, 2 if x == 1 else 0), rs(v['800'] * x, 2 if x == 1 else 0), chgc(pc, sgp(pc) if pc else '0.00%')]),
                          f' data-filter="{u}"' + ('' if u == 'g1' else ' hidden')) for d, v, pc in TEN]
    rows = unit('g1', 1) + unit('kg', 1000)
    per = ('<div class="ds-chips" role="group" aria-label="Show rates" data-ds-chipfilter="#ten-day">' + ''.join(
        f'<button type="button" aria-pressed="{"true" if v == "g1" else "false"}" data-value="{v}">{t}</button>' for v, t in (('g1', 'Per gram'), ('kg', 'Per kg'))) + '</div>')
    tiles10 = ''.join((tile('10-day high', f'{r2(f["hi"])}<small>999 · {f["hi_d"][:6]}</small>'), tile('10-day low', f'{r2(f["lo"])}<small>999 · {f["lo_d"][:6]}</small>'),
                       tile('Change', f'{chgc(f["r10"], sgp(f["r10"]))}<small>since {TEN[-1][0][:6]}</small>')))
    out['history-10d'] = sec('history-10d', f'Silver Rate in {cn} for the Last 10 Days',
            f'<dl class="ds-stats ds-stats--tiles ds-stats--phone-3 ds-stats--web-3">{tiles10}</dl>' +
            per + '<div id="ten-day">' + ntable(f'Silver rate in {cn}, last 10 days', ['Date', '999', '925', '800', '999 change'], rows, ' ds-table--compact', hide=(4,)) + '</div>')

    mon = SER['1Y']; mrows = []
    for i, (iso, v) in enumerate(mon):
        pv = mon[i - 1][1] if i else V.price_at(p, '2025-12-31')
        mc = (v / pv - 1) * 100
        mrows.append([MONTHS[int(iso[5:7]) - 1] + ' ' + iso[:4] + ('' if iso[8:] in ('30', '31', '28', '29') else f'<small>to {int(iso[8:])} Dec</small>'), r2(v), rs(v * 1000), chgc(mc, sgp(mc))])
    mrows = mrows[::-1]
    tb = ntable(f'Silver rate in {cn}, month-end rates, 999', ['Month', 'Per gram', 'Per kg', 'Change'], mrows, ' ds-table--compact', hide=(2,))
    tb = tb.replace('<div class="ds-card ds-card--flush">', '<div class="ds-card ds-card--flush" data-ds-more="6">', 1)[:-len('</div>')] + f'<button class="ds-card-foot" type="button" data-ds-more-btn>See all {len(mrows)} months</button></div>'
    out['history-monthly'] = sec('history-monthly', f'Monthly Silver Price Movements in {cn}, 2026',
            '<p class="ds-prose">The 999 rate at the end of each month, per gram and per kg, with the change from the month before.</p>' + tb +
            '<p class="ds-asof">Month-end rates, 999 silver. Past prices do not predict future prices.</p>')

    out['why-rates-change'] = sec('why-rates-change', f'What Moves the Silver Rate in {cn}?',
            f'<p class="ds-prose">Silver is priced in dollars worldwide and quoted in rupees per kg in India, so {cn} follows the international price and the rupee. It moves with six things.</p>' +
            DM.features(drivers(cn), 2) + '<h3>Why silver rates differ from city to city</h3>' + DM.features(CITY_WHY, 2, plain=True) +
            S.links('Learn more:', [('#city-directory', 'Silver rate in other cities'), ('#history-monthly', 'Silver price by month')]))

    # ---- calculators
    mk = V.MAKING
    C = {}
    C['base'] = now * 100; C['making'] = C['base'] * mk / 100; C['gst'] = (C['base'] + C['making']) * V.GST; C['phys'] = C['base'] + C['making'] + C['gst']
    C['fee'] = C['base'] * V.ETF_FEE; C['etf'] = C['base'] + C['fee']; C['save'] = C['phys'] - C['etf']
    cost_rows = [('Silver value', f'<span data-o="base-phys">{rs(C["base"])}</span>', f'<span data-o="base-etf">{rs(C["base"])}</span>'),
                 (f'<span data-o="making-label">Making and wastage ({mk}%)</span>', f'<span data-o="making-phys">+ {rs(C["making"])}</span>', '₹0'),
                 ('3% GST', f'<span data-o="gst-phys">+ {rs(C["gst"])}</span>', '₹0'),
                 ('Brokerage and exchange (0.1%)', '₹0', f'<span data-o="fee-etf">+ {rs(C["fee"])}</span>'),
                 ('<b>Estimated total</b>', f'<b data-o="total-phys">{rs(C["phys"])}</b>', f'<b data-o="total-etf">{rs(C["etf"])}</b>')]
    cost_tr = ''.join(f'<tr{" class=" + chr(34) + "is-key" + chr(34) if i == 4 else ""}><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for i, (a, b, c) in enumerate(cost_rows))
    KARATS = [('999', '999 (fine silver)'), ('925', '925 (sterling)'), ('800', '800 (80% silver)')]
    g_in = field('cost-grams', 'Weight', number('cost-grams', 'grams', 100, 1, 100000, 1, suf='g'), True, [(False, 10, '10 g'), (True, 100, '100 g'), (False, 500, '500 g'), (False, 1000, '1 kg')])
    k_in = field('cost-karat', 'Purity', select('cost-karat', 'karat', KARATS, '999'))
    gst_in = ('<div class="ds-field"><span class="ds-field-label" id="lbl-gst">GST (3%)</span><div class="ds-chips" role="group" aria-labelledby="lbl-gst" data-in="gst">'
              '<button type="button" aria-pressed="true" data-value="1">Include</button><button type="button" aria-pressed="false" data-value="0">Leave out</button></div></div>')
    m_in = field('cost-making', 'Making and wastage', number('cost-making', 'making', mk, 0, 50, 0.5, suf='%'), True, [(False, 5, '5%'), (True, 12, '12%'), (False, 20, '20%')])
    answer = ''.join((tile('Physical silver, all in', f'<span data-o="total-phys">{rs(C["phys"])}</span>'), tile('Silver ETF, all in', f'<span data-o="total-etf">{rs(C["etf"])}</span>'),
                      tile('You save with the ETF', f'<span data-o="save">{rs(C["save"])}</span>')))
    pc = [C['base'], C['making'], C['gst']]; pct = [v / C['phys'] * 100 for v in pc]; off = [sum(pct[:i]) for i in range(3)]
    arcs = ''.join(f'<circle class="ds-donut-slice{"" if i == 0 else f" ds-donut-slice--{i + 1}"}" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:{pct[i]:.2f};--o:{off[i]:.2f}"/>' for i in range(3))
    leg = ''.join(f'<li class="ds-legend--{i + 1}"><span class="ds-legend-name">{n}</span><b class="ds-legend-value" data-o="pct-{i}">{pct[i]:.2f}%</b><span class="ds-bar" aria-hidden="true" style="--v:{pct[i]:.2f}%"><i></i></span></li>'
                  for i, n in enumerate(('Silver value', 'Making charges', 'GST (3%)')))
    split = (f'<div class="ds-card ds-legend-card"><div class="ds-donut ds-donut--lg" role="img" aria-label="Share of the silver bill: silver value, making and wastage, and GST">'
             f'<svg viewBox="0 0 36 36" aria-hidden="true"><circle class="ds-donut-track" cx="18" cy="18" r="15.9155" pathLength="100"/>{arcs}</svg>'
             f'<div class="ds-donut-label"><b data-o="pct-0">{pct[0]:.1f}%</b><span>is silver</span></div></div><ul class="ds-legend">{leg}</ul></div>')
    out['cost-calculator'] = sec('cost-calculator', 'Silver Price Calculator: Making Charges, GST and Silver ETF Cost',
            '<p class="ds-prose">Enter the weight, the purity and the shop\'s making charge to see what a piece really costs, next to buying the same weight of silver as an ETF.</p>'
            f'<div class="ds-calc" data-ds-calc="cost"><div class="ds-calc-in ds-calc-in--3">{g_in}{k_in}{m_in}</div>{gst_in}'
            f'<dl class="ds-stats ds-stats--tiles ds-stats--phone-1 ds-stats--web-3" aria-live="polite">{answer}</dl><h3>Where the money goes on a silver bill</h3>{split}<h3>Line by line, against a Silver ETF</h3>'
            '<div class="ds-card ds-card--flush"><div class="ds-table ds-table--compact" role="region" aria-label="Cost of physical silver against a Silver ETF" tabindex="0"><table>'
            '<caption class="ds-sr-only">Cost of physical silver against a Silver ETF</caption>'
            '<thead><tr><th scope="col">Cost</th><th scope="col">Jewellery<small data-o="head-phys">999, 100 g</small></th><th scope="col">Silver ETF<small data-o="head-etf">100 g of 999</small></th></tr></thead>'
            f'<tbody>{cost_tr}</tbody></table></div></div>'
            '<p class="ds-asof">Estimates. The ETF column assumes 0.1% brokerage and exchange charges; its yearly expense ratio is extra. Priced at the 999 rate.</p></div>' +
            S.links('Learn more:', [('/calculators/brokerage-calculator', 'Brokerage calculator'), ('/calculators/cagr-calculator', 'CAGR calculator'), ('#invest-silver', 'Silver ETF and other ways to own silver')]))

    out['bill-steps'] = sec('bill-steps', 'How a Shop\'s Silver Bill Is Worked Out',
            '<p class="ds-prose">Two shops can quote the same rate and still send different bills. Ask for each of these lines, in this order, before you compare.</p>' + steps_card(BILL) +
            '<p class="ds-asof">Stones and other metals are priced and billed separately from the silver.</p>')

    b_in = field('bud-amt', 'Budget', number('bud-amt', 'budget', 100000, 500, 10000000, 1000, pre='₹'), True, [(False, 10000, '₹10k'), (True, 100000, '₹1L'), (False, 250000, '₹2.5L')])
    bk_in = field('bud-karat', 'Purity', select('bud-karat', 'karat', KARATS, '999'))
    out['budget'] = sec('budget', 'How Much Silver Can I Buy? Rupees to Grams',
            f'<div class="ds-card" data-ds-calc="budget"><h3>Rupees to grams</h3><div class="ds-calc-in">{b_in}{bk_in}</div>'
            f'<dl class="ds-stats ds-stats--ends"><div class="ds-stat"><dt>Silver before GST</dt><dd data-o="grams">{inr(100000 / now, 3)} g</dd></div><div class="ds-stat"><dt>Silver with 3% GST</dt><dd data-o="grams-gst">{inr(100000 / (now * (1 + V.GST)), 3)} g</dd></div></dl></div>'
            '<p class="ds-asof">Estimates. Making charges reduce the grams if you buy jewellery.</p>')

    # ---- invest
    out['invest-silver'] = sec('invest-silver', 'Physical Silver vs Silver ETF, Mutual Fund and MCX Futures',
            ntable('Ways to own silver compared', ['Feature', 'Physical silver', 'Silver ETFs', 'Silver mutual funds', 'MCX futures'], [list(r) for r in COMPARE], ' ds-table--text ds-table--wide') +
            '<h3>Silver ETFs on NSE</h3>'
            f'<p class="ds-prose">A Silver ETF is a fund whose units are backed by silver. Several fund houses list one on NSE, such as {ETF_NAMES}. Compare their expense ratios and how closely each tracks the silver price in the fund\'s factsheet. Examples, not a recommendation.</p>'
            '<h3>Silver mutual funds</h3><p class="ds-prose">A silver mutual fund (a fund of funds) puts your money into a Silver ETF, so you can start a SIP without a Demat account. Its expense ratio comes on top of the ETF\'s.</p>' +
            S.links('Learn more:', [('/etf', 'ETFs'), ('/mutual-funds', 'Mutual funds'), ('/open-demat-account', 'Demat account')]))
    out['buy-silver-etf'] = sec('buy-silver-etf', 'How to Buy a Silver ETF Online',
            '<p class="ds-prose">A Silver ETF gives you silver at the market price with no making charge, held in your Demat account and sold on any market day.</p>' + steps_card(ETF_STEPS) +
            S.links('Next:', [('/open-demat-account', 'Open a free Demat account'), ('#invest-silver', 'Compare ways to own silver')]))
    out['silver-safe'] = sec('silver-safe', 'Is Silver a Safe Investment?',
            '<p class="ds-prose">Silver has a place in some portfolios because it often moves differently from shares. That is not the same as safe: its price rises and falls, as the table of months on the history tab shows.</p>' +
            DM.features(SAFE, 2) + '<p class="ds-asof">Information, not advice. Investment in the securities market is subject to market risks.</p>')
    out['mcx-festive'] = sec('mcx-festive', 'MCX Silver Futures and Festive Buying',
            '<h3>MCX silver futures and the local rate</h3>' + DM.features(MCX, 2) + '<h3>Wedding and festive buying</h3>' + DM.features(FESTIVE, 2) +
            S.links('Learn more:', [('/commodity-trading', 'Commodity trading'), (GU(p['slug']) if p['kind'] == 'city' else '/gold-rates', f'Gold rate in {cn}')]))

    # ---- guide
    rows = [[f'{w}<small>{n}</small>', g, rs(now * v, 2 if v < 10 else 0)] for w, g, v, n in UNITS]
    out['units'] = sec('units', 'Silver Weight Units: Gram, Tola, Kilogram and Troy Ounce',
            '<p class="ds-prose">Indian silver rates are quoted per gram or per kg. The international price is quoted in dollars per <b>troy ounce</b>, which is 31.1035 grams, not the 28.35 grams of an everyday ounce. Check which unit a quote uses before you compare.</p>' +
            ntable('Silver weight units in grams, with the 999 value at today\'s rate', ['Unit', 'Grams', '999 today'], rows, ' ds-table--compact'))
    cards = ''.join(read_card(f'{k} {w}', f'{r2(T[k])} per gram', use, [('Silver', f'{V.FACTOR[k] * 100:.1f}%', V.FACTOR[k] * 100), ('Other metals', f'{100 - V.FACTOR[k] * 100:.1f}%', 100 - V.FACTOR[k] * 100)]) for k, w, use in PURE)
    out['purity-guide'] = sec('purity-guide', '999, 925 and 800 Silver: What the Rate Means',
            '<p class="ds-prose"><b>The number is the parts of silver in 1,000.</b> 999 is almost pure. 925 is sterling silver: 925 parts silver and 75 parts other metal, usually copper, which makes it hard enough for jewellery and silverware.</p>' +
            f'<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--phone-1 ds-stats--web-3">{cards}</dl>')
    chk = '<ul>' + ''.join(f'<li>{c}</li>' for c in CHECKLIST) + '</ul>'
    out['hallmark'] = sec('hallmark', 'BIS Hallmark: How to Check Silver Purity',
            '<p class="ds-prose">BIS hallmarking is available for silver jewellery and artefacts, with grades such as 800, 925 and 999. If a piece carries a hallmark, check these four things.</p>' + steps_card(HUID) +
            f'<h3>Before you buy silver in {cn}</h3><div class="ds-prose">{chk}</div>')
    out['sell-silver'] = sec('sell-silver', f'Selling or Exchanging Silver in {cn}',
            '<p class="ds-prose">You are paid for the pure silver in the piece, so a good sale starts with a fair purity test and a clear rate.</p>' + DM.features(SELL, 2))
    out['silver-tax'] = sec('silver-tax', 'Silver Tax and PAN Rules in India', DM.features(TAX, 2) +
            '<p class="ds-asof">Tax rates and holding periods change with the Budget. Check the current rules or ask a tax adviser before you buy or sell.</p>')
    nb = f['near']
    read_two = f'<p>That is why a shop in {cn}, a shop in {nb} and an online price can differ by a few paise a gram on the same morning, and why a bill can differ by far more once making charges and GST are added. Read the rate and the charges as two separate lines.</p></div>'
    if p['bench']:
        out['local-market'] = sec('local-market', f'Silver in {cn}: the Benchmark Rate',
                '<div class="ds-prose"><p>Mumbai is where India\'s benchmark bullion rates are published, and its Zaveri Bazar is the old market for gold and silver. Most shops in India price their stock from a benchmark like it, then add their own margin.</p>' + read_two)
    else:
        dif = p['T']['999'] - V.row('Mumbai')[3]
        gap = 'matches the Mumbai benchmark today' if abs(dif) < .005 else f'is {r2(abs(dif))} per gram {"above" if dif > 0 else "below"} the Mumbai benchmark today'
        out['local-market'] = sec('local-market', f'Silver in {cn}: How the Local Rate Is Set',
                f'<div class="ds-prose"><p>India\'s benchmark silver rate is set from Mumbai. Shops in {cn} price from it and add the local difference, which covers transport, insurance, taxes and levies and local demand. 999 silver in {cn} {gap}.</p>' + read_two)

    st = p['state']; stl = SD(V.SLUG(V.STATE_NAME.get(st, st))) if p['has_state'] else None
    own = [c for c in G.STATE_PLACES.get(st, []) if c in V.MAJOR and c != cn] if p['has_state'] else []
    major = [c for c in V.MAJOR if c != cn]
    link = lambda c: SD(V.SLUG(c))
    out['other-cities'] = sec('other-cities', 'Silver Rate Today in Other Cities and States',
            f'<p class="ds-prose">Today\'s 999, 925 and 800 silver rate in {len(major)} other major cities and in {len(V.STATES)} states and union territories. Rates differ a little from city to city with local transport costs and demand.</p>'
            + pills(f'Silver rate near {cn}', [c for c in p['nearby'] if c in V.MAJOR], link)
            + (pills(f'Silver rate in {st}', own, link, lead=f'<a href="{stl}">All {st} cities</a>') if stl and (own or stl) else '')
            + pills('Silver rate in major cities', major, link) + pills('Silver rate by state', V.STATES, link))
    out['source'] = f'''<section class="ds-section" id="source"><h2>Where These Silver Rates Come From</h2>
<div class="ds-prose"><p>The rates are the spot benchmark for Mumbai{LOCAL(p)}, shown for {V.ASOF}. They are before 3% GST and making charges, which a shop adds to the bill. {KG_NOTE}</p>
<p>Rates are indicative: the rate at your shop on the day applies. Indiabulls Securities is a stock broker, not a jeweller, and does not sell physical silver. Investment in the securities market is subject to market risks.</p></div>
</section>\n'''
    return out


MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def LOCAL(p):
    if p['bench']: return ''
    return f', adjusted for {p["name"]}' if abs(p['T']['999'] - V.row('Mumbai')[3]) >= .005 else f', which {p["name"]} follows today'


# ---------------------------------------------------------------- the five tab pages
def pages_of(p):
    cn = p['name']; T = p['T']; f = facts(p); kg = f['kg']
    tt = f'Silver Rate Today in {cn}: 999 & 925 Price per Gram, kg | Indiabulls'
    desc = (f"Silver rate in {cn} today ({V.ASOF}): 999 {r2(T['999'])} per gram ({rs(kg['999'])} per kg), 925 {r2(T['925'])} and 800 {r2(T['800'])}. Change from yesterday, 10-day history and calculator.")
    return {
        'overview': dict(file='index.html', tab='Overview', crumb=None, h1=f'Silver Rate Today <span>in {cn} ({V.ASOF})</span>', title=tt, desc=desc,
                         og=f'Silver Rate Today in {cn}: 999, 925 and 800 | Indiabulls Securities',
                         secs=[('overview', 'At a glance'), ('today-vs-yesterday', 'Vs yesterday'), ('this-week', 'This week'), ('weight-matrix', 'By weight'), ('city-directory', 'Cities'), ('gold-rate', 'Gold'), ('faq', 'FAQs')],
                         faq_h=f'Silver Rate in {cn}: Frequently Asked Questions', faq_i='What people ask about today\'s rate, using the figures on this page.'),
        'history': dict(file='price-history.html', tab='Price history', crumb='Price History', h1=f'Silver Price History <span>in {cn}</span>',
                        title=f'Silver Price History in {cn}: Last 10 Days and Month by Month',
                        desc=f"{cn} silver price history: daily 999, 925 and 800 rates for the last 10 days, month-end rates for 2026, and what moves the silver price in India.",
                        og=f'Silver Price History in {cn} | Indiabulls Securities',
                        secs=[('history-10d', '10 days'), ('history-monthly', 'Monthly'), ('why-rates-change', 'Why it changes'), ('faq', 'FAQs')],
                        faq_h='Silver Price History: Frequently Asked Questions', faq_i=f'What people ask about how the {cn} silver rate has moved.'),
        'calculator': dict(file='calculator.html', tab='Calculator', crumb='Calculator', h1=f'Silver Price Calculator <span>for {cn}</span>',
                           title=f'Silver Price Calculator {cn}: Making Charges, GST and Silver ETF Cost',
                           desc=f"Work out what silver costs in {cn}: weight, purity, making charges and 3% GST, next to a Silver ETF. Also rupees to grams for your budget.",
                           og=f'Silver Price Calculator for {cn} | Indiabulls Securities',
                           secs=[('cost-calculator', 'Cost calculator'), ('bill-steps', 'The bill'), ('budget', 'Budget'), ('faq', 'FAQs')],
                           faq_h='Silver Calculator: Frequently Asked Questions', faq_i='What people ask about making charges, GST and budgets.'),
        'invest': dict(file='invest-in-silver.html', tab='Invest in silver', crumb='Invest in Silver', h1=f'Ways to Invest in Silver <span>from {cn}</span>',
                       title=f'Invest in Silver from {cn}: Silver ETF vs Physical Silver, MCX Futures',
                       desc=f"Invest in silver from {cn}: compare physical silver, Silver ETFs on NSE and BSE, silver mutual funds and MCX futures, with costs, tax periods and a Silver ETF SIP.",
                       og=f'Invest in Silver from {cn}: ETF, Mutual Fund | Indiabulls Securities',
                       secs=[('invest-silver', 'Compare'), ('buy-silver-etf', 'Buy a Silver ETF'), ('silver-safe', 'Is silver safe'), ('mcx-festive', 'MCX and festive'), ('faq', 'FAQs')],
                       faq_h='Investing in Silver: Frequently Asked Questions', faq_i='What people ask before they put money into silver.'),
        'guide': dict(file='buying-guide.html', tab='Buying guide', crumb='Buying Guide', h1=f'Silver Buying Guide <span>for {cn}</span>',
                      title=f'Silver Buying Guide {cn}: 999 vs 925 Silver, Hallmark, Tax, Selling',
                      desc=f"Before you buy silver in {cn}: what 999, 925 and 800 mean, how to check a BIS hallmark, silver weight units, tax and PAN rules, buyback and where to sell.",
                      og=f'Silver Buying Guide for {cn} | Indiabulls Securities',
                      secs=[('units', 'Units'), ('purity-guide', '999 vs 925'), ('hallmark', 'Hallmark'), ('sell-silver', 'Selling'), ('silver-tax', 'Tax'), ('local-market', cn), ('faq', 'FAQs')],
                      faq_h='Silver Buying: Frequently Asked Questions', faq_i='What people ask before they buy or sell silver.'),
    }


def ld(p, PG, key, faq, urls, extra_crumbs=None):
    P = PG[key]; u = urls[key]; cn = p['name']
    org = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO,
           'identifier': {'@type': 'PropertyValue', 'propertyID': 'SEBI registration (stock broker)', 'value': 'INZ000036136'}}
    page = {'@type': 'WebPage', '@id': u + '#page', 'url': u, 'name': P['title'], 'description': P['desc'], 'inLanguage': 'en-IN', 'dateModified': V.ASOF_ISO, 'publisher': {'@id': S.DOMAIN + '/#org'}, 'breadcrumb': {'@id': u + '#crumbs'}}
    st = V.STATE_NAME.get(p['state'], p['state'])
    items = [('Home', S.DOMAIN + '/'), ('Markets', S.DOMAIN + '/markets'), ('Silver Rates', S.DOMAIN + HUB)] + ([(f'Silver Rate in {st}', S.DOMAIN + SD(V.SLUG(st)))] if p['has_state'] else []) + [(f'Silver Rate Today in {cn}', urls['overview'])]
    if key != 'overview': items.append((P['crumb'], u))
    crumbs = {'@type': 'BreadcrumbList', '@id': u + '#crumbs', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': h} for i, (n, h) in enumerate(items)]}
    graph = [org, page, crumbs]
    if key in ('overview', 'history'):
        graph.append({'@type': 'Dataset', 'name': f'Daily silver rate in {cn} (999, 925 and 800)', 'description': f'Silver rate per gram in {cn} for 999, 925 and 800 silver, with the change from the previous day, daily rates for the last 10 days and month-end rates for 2026, before GST and making charges.',
                      'temporalCoverage': f'2026-01/{V.ASOF_ISO[:10]}', 'spatialCoverage': {'@type': 'Place', 'name': f'{cn}, {p["state"]}, India'}, 'dateModified': V.ASOF_ISO[:10], 'creator': {'@id': S.DOMAIN + '/#org'}, 'inLanguage': 'en-IN'})
    graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]})
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)


def chrome(p, foot_label, bar_label, source=None):
    stock = open(os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    hdr = S.header([('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE'), ('/indices/nifty-50', 'N', 'Nifty 50', 'NIFTY · NSE · INDEX')])
    ret = lambda n, k: chgc(V.RETURNS[n][k], sgp(V.RETURNS[n][k]))
    note = f'<p class="ds-asof">NAV returns to {V.NAV_DATE}. 3Y is a yearly average.</p>'
    lists = (GD.rail_list('Silver ETFs on NSE', ['Fund', '1Y', '3Y'], [[LG.named(n, f'{n}<small>{s}</small>'), ret(n, 0), ret(n, 1)] for n, s in V.ETFS], ('#invest-silver', 'See more<span class="ds-sr-only"> Silver ETFs</span>'), note) +
             GD.rail_list('Silver mutual funds', ['Fund', '1Y', '3Y'], [[LG.named(n, f'{n}<small>Direct, growth</small>'), ret(n, 0), ret(n, 1)] for n in V.FUNDS], ('#invest-silver', 'See more<span class="ds-sr-only"> silver funds</span>'), note))
    rail_of = lambda key: S.rail('Invest in silver with zero making charges', 'Open a demat account', 'Open a Demat account', 'Silver ETFs, silver funds and MCX silver in one account.',
                  ['0% making and wastage charges', 'Buy and sell on NSE and BSE', 'Start with one ETF unit or a SIP', 'Long-term gains after 12 months on ETFs'],
                  ('#cost-calculator', 'Compare physical silver and ETF cost'), extra=lists, legal=False)
    footer = S.footer(S.crumbs([('Home', '/'), ('Markets', '/markets'), ('Silver Rates', HUB), (foot_label, None)]), None, None, tab('ft-2'), tab('ft-3'), V.ASOF,
                      source or f'Silver rates are the spot benchmark for Mumbai{LOCAL(p)}.')
    bar = S.bottom_bar(bar_label, rs(p['T']['999'] * V.DEFAULT_G, 2), 'Open account', mirror='price')
    return hdr, rail_of, footer, bar


def city_pages(name):
    """The five tab pages of one city: {file stem: html}."""
    p = V.place(name)
    S.reset()
    cn = name; slug = p['slug']; URL = S.DOMAIN + SD(slug); BASE = '../../../'
    PG = pages_of(p); ORDER = list(PG); FILES = {k: v['file'] for k, v in PG.items()}
    URLS = {k: URL if k == 'overview' else f'{URL}/{v["file"][:-5]}' for k, v in PG.items()}
    SEC_PAGE = {sid: k for k, v in PG.items() for sid, _ in v['secs']}; SEC_PAGE['cost-calculator'] = 'calculator'
    FQ = faqs_for(p); faq_of = lambda key: FQ[key]
    hdr, rail_of, footer, bar = chrome(p, f'Silver Rate Today in {cn}', f'Silver rate in {cn}')
    SEC = sections(p)
    st = V.STATE_NAME.get(p['state'], p['state']); STATE_HREF = SD(V.SLUG(st)) if p['has_state'] else None
    d1 = p['D1']['999'] * V.DEFAULT_G; P1 = p['P1']['999']
    chg_txt = f'{"+" if d1 >= 0 else MINUS}{inr(abs(d1), 2)} ({abs(P1):.2f}%)'
    out = {}
    for key in ORDER:
        P = PG[key]
        cr = S.crumbs([('Home', '/'), ('Markets', '/markets'), ('Silver Rates', HUB)] + ([(f'Silver Rate in {st}', STATE_HREF)] if STATE_HREF else []) +
                      ([(f'Silver Rate Today in {cn}', None)] if key == 'overview' else [(f'Silver Rate Today in {cn}', 'index.html'), (P['crumb'], None)]))
        tabs = S.page_tabs([(FILES[k], PG[k]['tab'], k == key) for k in ORDER], 'Silver rate pages')
        secbar = S.secbar(f'Silver · {cn}', rs(p['T']['999'] * V.DEFAULT_G, 2), 'up' if d1 >= 0 else 'down', chg_txt, [(FILES[k], PG[k]['tab'], k == key) for k in ORDER], P['secs'])
        main = ''.join(GD.faq_block(faq_of(key), P['faq_h'], P['faq_i']) if sid == 'faq' else SEC[sid] for sid, _ in P['secs'])
        if key == 'overview': main += SEC['source']
        main += SEC['other-cities']
        main += S.links('Also see:', [(FILES[k], PG[k]['tab']) for k in ORDER if k != key] + [(GU(slug), f'Gold rate in {cn}'), ('/commodity-trading', 'Commodity trading'), ('/etf', 'ETFs'), ('/open-demat-account', 'Demat account')])
        main += '\n' + S.cta_card('Invest in silver with zero making charges', 'Silver ETFs, silver funds and MCX silver in one account.', 'Open a Demat account')
        html_ = (S.head(P['title'], P['desc'], URLS[key], ld(p, PG, key, faq_of(key), URLS), BASE, None, '', V.ASOF_ISO, P['og'])
                 + S.body(BASE, hdr, cr, top_html(p, BASE, P['h1'], lead_html(p)) + tabs + secbar, main, rail_of(key), footer, bar, spacious=True))
        html_ = html_.replace('class="ds-prose"', 'class="ds-prose ds-prose--full"')
        ids = set(re.findall(r'\bid="([^"]+)"', html_))
        html_ = re.sub(r'href="#([a-z0-9-]+)"', lambda m: m.group(0) if m.group(1) in ids or m.group(1) not in SEC_PAGE or SEC_PAGE[m.group(1)] == key else f'href="{FILES[SEC_PAGE[m.group(1)]]}#{m.group(1)}"', html_)
        out[FILES[key][:-5]] = html_
    return out


if __name__ == '__main__':
    import silver_pages
    n, names = silver_pages.write(); print(f'pages/: {len(names)} silver pages ({n:,} bytes)')
