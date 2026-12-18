#!/usr/bin/env python3
"""Pricing page (/pricing) on the v2 system: full width, no side card, the Open Demat Account page's chrome and rhythm.

Content: the live page https://www.indiabullssecurities.com/pricing (read 17 Dec 2026): the brokerage line, the three "levied charges" tables (equity, currency,
commodity), the demat account fees and the seven FAQs, with the same figures. Call & Trade (₹50 + GST per executed order) and the DP charge (₹20 + GST per
transaction) are in the live page's FAQ answers, so they are printed in the demat table here. Structure follows the reference screenshots in
reference/Pricing (FYERS: centred hero with the headline price, a segment table, then the detailed charges, a worked saving, why-us cards, FAQs;
Dhan: charges by segment in tabs, the demat and other charges below). Words and figures are ours; nothing from either broker is copied.
The worked example is arithmetic on the rates in the tables above it (see EXAMPLE); it makes no claim about any other broker.
"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import render as R
import shell as S
import demat as D

E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = S.DOMAIN + '/pricing'
UPDATED, UPDATED_ISO = '17 Dec 2026', '2026-12-17T10:00:00+05:30'
BASE = '../../'
ONB = S.ONB
CALC = '/calculators/brokerage-calculator'

TITLE = 'Brokerage Charges and Pricing: Flat ₹11 per Order | Indiabulls'
DESC = ('Indiabulls Securities pricing: flat ₹11 per executed order (or 2.5% if lower), no account opening fee, AMC ₹25 + GST a month. '
        'Every charge for equity, F&O, currency and commodity.')
H1 = 'Transparent Pricing, <span>No Hidden Charges</span>'

SEG = [('Equity delivery', '0.1% on buy and sell'), ('Equity intraday', '0.025% on the sell side'), ('Futures (equity)', '0.05% on the sell side'),
       ('Options (equity)', '0.15% on the sell side, on the premium'), ('Currency futures', 'None'), ('Currency options', 'None'),
       ('Commodity futures', '0.01% on the sell side'), ('Commodity options', '0.05% on the sell side')]
BROK = '<b>₹11</b> per executed order, or 2.5% if lower'
GST = '18% on brokerage, SEBI and transaction charges'
BROK_L = '₹11 per executed order, or 2.5% if lower'

# the three "levied charges" tables of the live page: (tab label, tab id, column heads, rows of [row heading, cell, cell...])
CHARGES = [
    ('Equity', 'equity', ['Equity delivery', 'Equity intraday', 'Futures', 'Options'], [
        ['Brokerage'] + [BROK_L] * 4,
        ['STT / CTT', '0.1% on buy and sell', '0.025% on the sell side', '0.05% on the sell side', '0.15% on the sell side, on the premium'],
        ['Transaction charges', 'NSE 0.00307%<br>BSE 0.00375%', 'NSE 0.00307%<br>BSE 0.00375%', 'NSE 0.00183%<br>BSE 0', 'NSE 0.03553% on the premium<br>BSE 0.0325% on the premium'],
        ['GST'] + [GST] * 4,
        ['SEBI charges'] + ['₹10 per crore'] * 4,
        ['Stamp duty', '0.015% (₹1,500 per crore) on the buy side', '0.003% (₹300 per crore) on the buy side', '0.002% (₹200 per crore) on the buy side', '0.003% (₹300 per crore) on the buy side']]),
    ('Currency', 'currency', ['Currency futures', 'Currency options'], [
        ['Brokerage'] + [BROK_L] * 2,
        ['STT / CTT', 'None', 'None'],
        ['Transaction charges', 'NSE 0.0004%', 'NSE 0.0331%'],
        ['GST'] + [GST] * 2,
        ['SEBI charges'] + ['₹10 per crore'] * 2,
        ['Stamp duty', '0.0001% on the buy side', '0.0001% on the buy side']]),
    ('Commodity', 'commodity', ['Commodity futures', 'Commodity options'], [
        ['Brokerage'] + [BROK_L] * 2,
        ['STT / CTT', '0.01% on the sell side', '0.05% on the sell side'],
        ['Transaction charges', 'MCX 0.00210% of the turnover', 'MCX 0.04180% of the turnover'],
        ['GST'] + [GST] * 2,
        ['SEBI charges'] + ['₹5 per crore'] * 2,
        ['Stamp duty', '0.002% on the buy side', '0.003% on the buy side']]),
]

DEMAT = [('Account opening', 'When you open the account', '<b>₹0</b>'),
         ('Annual maintenance (AMC)', 'Every month the account is open', '<b>₹25</b> + GST a month (₹300 + GST a year)'),
         ('Inactive account', 'An account with no trades', '<b>No charge</b>'),
         ('DP charge', 'Shares are debited from your Demat account, as on a sale', '<b>₹20</b> + GST per transaction'),
         ('Pledge', 'Creation, confirmation, closure or invocation', '<b>₹35</b> or 0.02% of the value, whichever is higher'),
         ('Margin pledge', 'Creation or closure', '<b>₹15</b>'),
         ('Call and Trade', 'An order placed through the Call and Trade service', '<b>₹50</b> + GST per executed order')]

TERMS = [(None, 'Brokerage', 'What Indiabulls charges for each executed order: ₹11, or 2.5% of the order value if that is lower. Orders under ₹440 pay the 2.5%.'),
         (None, 'STT and CTT', 'The Securities Transaction Tax and the Commodities Transaction Tax. The government sets them, and they differ by segment and by buy or sell.'),
         (None, 'Exchange transaction charges', 'A fee on your turnover that NSE, BSE or MCX collects for matching the trade. It is the same at every broker.'),
         (None, 'SEBI charges', 'A turnover fee for the market regulator: ₹10 per crore, and ₹5 per crore on commodities.'),
         (None, 'Stamp duty', 'A state levy on the buy side of a trade, as a share of the value bought.'),
         (None, 'GST', 'Charged at 18% on the brokerage, the SEBI charges and the exchange transaction charges, not on STT or stamp duty.')]

WHY = [('show_chart', 'One flat price across segments', 'The same ₹11 per executed order on equity delivery and intraday, futures and options, currency and commodity, and never more than 2.5% of an order.'),
       ('account_balance_wallet', 'No opening or inactivity fee', 'Opening the account costs nothing, and an account you do not trade in is not charged.'),
       ('visibility', 'Every charge on one page', 'Brokerage, taxes, exchange and SEBI fees, stamp duty and the demat fees are listed above, segment by segment.'),
       ('tune', 'Work out your cost first', 'Put in the trade you have in mind and see the total before you place it, with the brokerage calculator.')]

FAQS = [('What are the brokerage charges for intraday trading?', 'Flat ₹11 per executed order, or 2.5% of the order value if that is lower. There are no percentage-based fees on larger trades, so the brokerage stays at ₹11 however big the order is.'),
        ('What is the brokerage for options trading?', 'Flat ₹11 per executed order, or 2.5% if that is lower, on equity, currency and commodity options. STT and the exchange charges on the premium are extra.'),
        ('How is brokerage worked out?', 'It is ₹11 per executed order, or 2.5% of the order value if that is lower. An order under ₹440 therefore pays 2.5% and a larger one pays ₹11. Taxes and exchange charges are added to it.'),
        ('Are there any hidden charges with Indiabulls Securities?', 'No. Statutory charges such as STT, exchange transaction charges, GST and stamp duty apply as the regulations set them, and each one is listed on this page.'),
        ('What is AMC, and how much does Indiabulls Securities charge?', 'AMC is the fee for maintaining a Demat account. Indiabulls Securities charges ₹25 + GST a month, which is ₹300 + GST a year.'),
        ('Are there any charges for inactive accounts?', 'No. Indiabulls Securities does not charge for an inactive account, so the account suits both frequent and occasional traders.'),
        ('Is there any charge for Call and Trade?', 'Yes. ₹50 + GST is charged for each executed order placed through the Call and Trade service.'),
        ('What are DP charges, and when are they applied?', 'DP (depository participant) charges are ₹20 + GST per transaction. They apply when shares are debited from your Demat account, for example when you sell them.'),
        ('How is GST charged on trades?', 'GST is 18% of the brokerage, the SEBI charges and the exchange transaction charges added together. It is not charged on STT or stamp duty.'),
        ('Which charges does Indiabulls Securities set, and which are fixed by others?', 'Indiabulls Securities sets the brokerage, the AMC and the Call and Trade charge. STT and CTT, exchange transaction charges, SEBI charges, stamp duty and GST are fixed by the government, the exchanges and the regulator, and are the same at every broker.'),
        ('How much does it cost to pledge shares?', 'Creating, confirming, closing or invoking a pledge costs ₹35 or 0.02% of the transaction value, whichever is higher. Creating or closing a margin pledge costs ₹15.'),
        ('Can I work out my charges before I trade?', 'Yes. Use the brokerage calculator to add the brokerage and every statutory charge for a trade and see the total.')]

SECTIONS = [('segments', 'Brokerage'), ('charges', 'All charges'), ('demat-charges', 'Demat charges'), ('example', 'Example'),
            ('charges-explained', 'Charges explained'), ('why-indiabulls', 'Why us'), ('faq', 'FAQs')]
ALSO = [('/open-demat-account', 'Open Demat account'), (CALC, 'Brokerage calculator'), ('/stock', 'Stocks A to Z'), ('/indices', 'All indices'), ('/blog', 'Learn to invest')]


# ---------------------------------------------------------------- the worked example: intraday, 100 shares bought at ₹500 and sold at ₹510 on NSE
def example():
    qty, buy, sell = 100, 500, 510
    bv, sv = qty * buy, qty * sell; tv = bv + sv
    brok = 2 * min(0.025 * bv, 11)   # ₹11 on each order (2.5% of ₹50,000 is far more)
    stt = 0.00025 * sv; txn = 0.0000307 * tv; sebi = 1e-6 * tv; stamp = 0.00003 * bv
    gst = 0.18 * (brok + sebi + txn)
    total = brok + stt + txn + sebi + stamp + gst
    r = lambda v: '₹' + R.indian(v, 2)
    inr = lambda v: '₹' + R.indian(v, 0)
    from_tbl = [('Brokerage', f'₹11 on each of the two orders (2.5% of an order would be more)', r(round(brok, 2))),
                ('STT', f'0.025% of the sell value, {inr(sv)}', r(round(stt, 2))),
                ('Exchange transaction charges', f'NSE 0.00307% of the turnover, {inr(tv)}', r(round(txn, 2))),
                ('SEBI charges', '₹10 per crore of the turnover', r(round(sebi, 2))),
                ('Stamp duty', f'0.003% of the buy value, {inr(bv)}', r(round(stamp, 2))),
                ('GST', f'18% of the brokerage, SEBI and transaction charges, {r(round(brok + sebi + txn, 2))}', r(round(gst, 2)))]
    # the rows must add up to the total as printed
    tot = round(sum(round(x, 2) for x in (brok, stt, txn, sebi, stamp, gst)), 2)
    gross = (sell - buy) * qty
    return from_tbl, r(tot), inr(gross), r(round(gross - tot, 2)), (qty, buy, sell)


def tbl(label, head, rows, cls='', key=None, text=True):
    """Text table in a flush card. rows: [[row heading, cell, ...]]; key: index of a row tinted as the total."""
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    keyed = ' class="is-key"'
    tr = ''.join('<tr' + (keyed if i == key else '') + '>' + ''.join(f'<th scope="row">{c}</th>' if j == 0 else f'<td>{c}</td>' for j, c in enumerate(r)) + '</tr>' for i, r in enumerate(rows))
    return (f'<div class="ds-card ds-card--flush"><div class="ds-table{" ds-table--text" if text else ""}{cls}" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></div>')


def tabs():
    def tab(k, t, i):
        sel, ti = ('true', '') if k == 0 else ('false', ' tabindex="-1"')   # the first tab is selected; the others leave the tab order (arrow keys move between them)
        return f'<button role="tab" id="ch-t-{i}" aria-selected="{sel}" aria-controls="ch-p-{i}"{ti} data-value="{i}">{t}</button>'
    bar = '<div class="ds-tabs" role="tablist" aria-label="Segment">' + ''.join(tab(k, t, i) for k, (t, i, _, _) in enumerate(CHARGES)) + '</div>'
    panels = ''.join(f'<div role="tabpanel" id="ch-p-{i}" aria-labelledby="ch-t-{i}" tabindex="0">' + tbl(f'{t} charges at Indiabulls Securities', ['Charge'] + h, r, ' ds-table--wide') + '</div>' for t, i, h, r in CHARGES)
    return bar + panels


# ---------------------------------------------------------------- sections
def ld():
    org = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO,
           'identifier': {'@type': 'PropertyValue', 'propertyID': 'SEBI registration (stock broker)', 'value': 'INZ000036136'}}
    page = {'@type': 'WebPage', '@id': URL + '#page', 'url': URL, 'name': TITLE, 'description': DESC, 'inLanguage': 'en-IN',
            'dateModified': UPDATED_ISO, 'publisher': {'@id': S.DOMAIN + '/#org'}, 'breadcrumb': {'@id': URL + '#crumbs'}}
    crumbs = {'@type': 'BreadcrumbList', '@id': URL + '#crumbs', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': S.DOMAIN + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Pricing', 'item': URL}]}
    faq = {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQS]}
    return json.dumps({'@context': 'https://schema.org', '@graph': [org, page, crumbs, faq]}, ensure_ascii=False, indent=1)


def top_html():
    hero = f'''<section class="ds-hero ds-hero--center ds-dots-host ds-dots-host--page" id="top" aria-labelledby="h1">
  <canvas class="ds-dots" data-ds-dots aria-hidden="true"></canvas>
  <div class="ds-hero-copy">
    <h1 class="ds-hero-title" id="h1">{H1}</h1>
    <p class="ds-hero-lead">Simple, affordable pricing for equity, F&amp;O, currency and commodity trading, with every charge listed below.</p>
    <p class="ds-hero-price"><b>₹11</b><span>per executed order</span><small>or 2.5% of the order value, if that is lower</small></p>
    <form class="ds-hero-form" action="{ONB}" method="post">
      <div class="ds-field"><label for="hero-mobile">Mobile number</label><div class="ds-field-control"><span class="ds-field-prefix" id="hero-mobile-cc">+91</span><input id="hero-mobile" name="mobile" type="tel" inputmode="numeric" autocomplete="tel-national" pattern="[6-9][0-9]{{9}}" maxlength="10" placeholder="10-digit mobile number" title="A 10-digit Indian mobile number" required aria-describedby="hero-mobile-cc"></div></div>
      <button class="ds-button ds-button--primary" type="submit">Open free Demat account</button>
    </form>
  </div>
  <dl class="ds-hero-facts">
    <div><dt>Account opening</dt><dd>₹0</dd></div>
    <div><dt>AMC a month + GST</dt><dd>₹25</dd></div>
    <div><dt>Inactive account fee</dt><dd>₹0</dd></div>
    <div><dt>DP charge + GST</dt><dd>₹20</dd></div>
  </dl>
</section>
'''
    return hero + S.secbar_plain('Pricing', SECTIONS, '#segments')


def main_html():
    seg_rows = [(n, BROK, stt) for n, stt in SEG]
    segments = D.section('segments', 'Brokerage by Segment', D.table('Brokerage and STT by segment at Indiabulls Securities', ['Segment', 'Brokerage', 'STT / CTT'], seg_rows, fold=True) +
                         '<p class="ds-asof">See every charge for each segment <a class="ds-link" href="#charges">below</a>, or work out the cost of a trade with the <a class="ds-link" href="' + CALC + '">brokerage calculator</a>.</p>',
                         'The same brokerage in every segment. Taxes and exchange fees are added to it.')
    charges = D.section('charges', 'All Charges by Segment', tabs() +
                        '<p class="ds-asof">Applicable in all segments of NSE (CM, F&amp;O, CD), BSE (CM, F&amp;O) and MCX.</p>',
                        'Brokerage, taxes and fees for each segment. Choose a segment to see its charges.')
    demat = D.section('demat-charges', 'Demat Account and Other Charges', D.table('Demat account and other charges at Indiabulls Securities', ['Charge', 'When it applies', 'Amount'], DEMAT, fold=True) +
                      '<p class="ds-asof">Opening a Demat account takes about 10 minutes and nothing is charged for it. <a class="ds-link" href="/open-demat-account">Open a Demat account</a>.</p>')
    rows, total, gross, net, (qty, buy, sell) = example()
    ex_rows = [[f'{n}<small>{how}</small>', amt] for n, how, amt in rows] + [['Total charges<small>On a turnover of ₹' + R.indian(qty * buy + qty * sell, 0) + '</small>', f'<b>{total}</b>']]
    ex = D.section('example', 'What a Trade Costs: An Example',
                   tbl(f'Charges on an intraday trade of {qty} shares at Indiabulls Securities', ['Charge', 'Amount'], ex_rows, ' ds-table--even', key=len(ex_rows) - 1, text=False) +
                   f'<p class="ds-asof">Intraday on NSE: {qty} shares bought at ₹{buy} and sold at ₹{sell}, a gain of {gross} before charges and {net} after them. '
                   'Worked out from the rates above and rounded to the paisa; your contract note is the record. '
                   f'<a class="ds-link" href="{CALC}">Try your own trade</a>.</p>',
                   'Every charge on one intraday round trip, added up.', band=True)
    terms = D.section('charges-explained', 'Trading Charges Explained', D.features(TERMS, 3, plain=True), 'What each line on the contract note means, and who sets it.')
    why = D.section('why-indiabulls', 'Why Trade with Indiabulls Securities', D.features(WHY, 4, plain=True), band=True)
    acc = ''.join(f'<details class="ds-accordion" name="faq"{" open" if i == 0 else ""}><summary>{E(q)}</summary><div class="ds-accordion-body"><p>{E(a)}</p></div></details>' for i, (q, a) in enumerate(FAQS))
    faq = ('<section class="ds-section ds-split" id="faq"><div class="ds-split-intro"><h2>Pricing and Brokerage FAQs</h2>'
           '<p class="ds-prose">Quick answers on brokerage, taxes and account fees. Still unsure? Call us on 022-61446300 or visit '
           '<a class="ds-link" href="/support">Help and Support</a>.</p></div><div>' + acc + '</div></section>\n')
    band = (f'<aside class="ds-cta ds-cta--inline ds-cta--band" aria-label="Open a demat account"><div><h2>Start trading at ₹11 an order</h2>'
            f'<p>No account opening fee, paperless KYC in about 10 minutes and no charge on an inactive account.</p></div>'
            f'<a class="ds-button ds-button--primary" href="{ONB}" rel="noopener">Open free Demat account</a></aside>\n')
    also = '<p class="ds-link-list"><span>Also see:</span>' + ''.join(f'<a class="ds-link" href="{h}">{t}</a>' for h, t in ALSO) + '</p>\n'
    return segments + charges + demat + ex + terms + why + faq + band + also


def build():
    S.reset()
    import re
    stock = open(os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    popular = [('/open-demat-account', 'Open Demat Account'), ('/stock', 'Stocks A to Z'), ('/indices', 'All indices'), ('/pricing', 'Pricing'), ('/calculators', 'Calculators')]
    hdr = S.header([('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE'), ('/indices/nifty-50', 'N', 'Nifty 50', 'NIFTY · NSE · INDEX')])
    cr = lambda: S.crumbs([('Home', '/'), ('Pricing', None)])
    return (S.head(TITLE, DESC, URL, ld(), BASE, None, '', UPDATED_ISO, 'Brokerage Charges and Pricing | Indiabulls Securities')
            + S.body(BASE, hdr, cr(), top_html(), main_html(), None,
                     S.footer(cr(), 'Popular', popular, tab('ft-2'), tab('ft-3'), None, ''),
                     S.bottom_bar('Brokerage per order', '₹11', 'Open account', mirror=False), spacious=True))


def write():
    p = os.path.join(ROOT, 'pages', 'pricing', 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = build(); open(p, 'w').write(s); return len(s), ['pricing/index']


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {", ".join(names)} ({n:,} bytes)')
