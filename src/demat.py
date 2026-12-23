#!/usr/bin/env python3
"""Open Demat Account page (/open-demat-account) on the v2 system: full width, no side card.

Research: reference/open-demat-research/SEO-SERP-RESEARCH.md (14 Dec 2026). Groww is the benchmark; the page answers every topic the ranking pages cover,
with one set of numbers used everywhere (hero, body, FAQ, meta, schema).
Facts from the owner's draft (Open Demat Account/Indiabulls Open Demat Account.html): zero opening fee, ₹11 per executed order or 2.5% if lower,
MTF at 14%, NSDL and CDSL, the account types offered. Left out: the draft's rating, video view counts and testimonials (no source; the names
match another broker's live testimonials). AMC (₹25 + GST a month) and the DP charge (₹20 + GST per transaction) are the figures on the live pricing page, as on src/pricing.py.
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shell as S

E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = S.DOMAIN + '/open-demat-account'
UPDATED, UPDATED_ISO = '14 Dec 2026', '2026-12-14T10:00:00+05:30'
BASE = '../../'
ONB = S.ONB

TITLE = 'Open Demat Account Online: Free, Paperless KYC | Indiabulls'
DESC = 'Open a free demat and trading account online with Indiabulls Securities. Paperless KYC with PAN and Aadhaar, flat ₹11 per executed order. See all charges.'
H1 = 'Open Your Free Demat Account <span>Online</span>'


PLAY = "https://play.google.com/store/apps/details?id=com.indiabulls.securities"
APPLE = "https://apps.apple.com/in/app/indiabulls-securities/id6774553361"
SHOTS = [('stock', 'Follow any stock with live prices and charts'), ('chart', 'Study candlestick charts before you trade'), ('order', 'Place delivery, intraday and MTF orders from one screen'),
         ('portfolio', 'See your holdings, value and profit in one place'), ('ipo', 'Apply for IPOs and track each application'), ('fno', 'Trade F&amp;O from a live option chain')]


def hero_art(shots=None):
    """The app's screens, one at a time with a line above each (the same six and lines as the onboarding sign-in page)."""
    SHOTS_ = shots or SHOTS
    on = lambda i: ' data-on' if i == 0 else ''
    caps = ''.join(f'<p class="ds-hero-cap"{on(i)}>{t}</p>' for i, (_, t) in enumerate(SHOTS_))
    cur = lambda i: ' aria-current="true"' if i == 0 else ''
    dots = ''.join(f'<button type="button" aria-label="Show: {t}"{cur(i)}></button>' for i, (_, t) in enumerate(SHOTS_))
    shots = ''.join(f'<img class="ds-hero-shot"{on(i)} src="img/app-{n}.png" alt="" width="440" height="794" loading="{"eager" if i == 0 else "lazy"}">' for i, (n, _) in enumerate(SHOTS_))
    return (f'<div class="ds-hero-art" data-ds-slides role="group" aria-roledescription="carousel" aria-label="Screens of the Indiabulls app">'
            f'<div class="ds-hero-stage"><p class="ds-hero-kicker">Indiabulls Securities app</p><div class="ds-hero-caps" aria-live="off">{caps}</div>'
            f'<div class="ds-hero-dots">{dots}</div><div class="ds-hero-phones">{shots}</div></div>'
            f'<p class="ds-hero-get"><img class="ds-hero-appicon" src="img/app-icon.png" alt="" width="40" height="40" loading="lazy"><span>Get the app on <a class="ds-link" href="{PLAY}" rel="noopener">Android</a> or <a class="ds-link" href="{APPLE}" rel="noopener">iOS</a></span></p></div>')


def art(name, mod):
    s = open(os.path.join(ROOT, 'components', 'illustration', 'art', name + '.svg')).read().strip()
    return s.replace('class="ds-illo"', f'class="ds-illo ds-illo--{mod}"', 1)


def icon(n):
    if n.startswith('art:'): return art(n[4:], 'icon')   # a drawing in place of the icon tile
    return f'<span class="ds-features-icon" aria-hidden="true"><i class="ds-icon ds-icon--{n.replace("_", "-")}"></i></span>'


def features(items, cols, compact=False, plain=False):
    """items: [(icon or None, title, text)]; compact: [(icon, label)]."""
    if compact:
        return '<ul class="ds-features ds-features--compact">' + ''.join(f'<li>{icon(i)}<span>{t}</span></li>' for i, t in items) + '</ul>'
    return f'<ul class="ds-features ds-features--web-{cols}{" ds-features--plain" if plain else ""}">' + ''.join(f'<li>{icon(i) if i else ""}<div><h3>{t}</h3><p>{x}</p></div></li>' for i, t, x in items) + '</ul>'


def section(sid, h2, body, intro=None, band=False):
    p = f'<p class="ds-prose">{intro}</p>' if intro else ''
    return f'<section class="ds-section{" ds-section--band" if band else ""}" id="{sid}"><h2>{h2}</h2>{p}\n{body}\n</section>\n'


def table(label, head, rows, fold=False, stack=False):
    """fold: on a phone the second column folds under the row heading (ds-web-only column, ds-phone-only note), so three columns fit."""
    web = ' class="ds-web-only"' if fold else ''
    th = ''.join(f'<th scope="col"{web if fold and j == 1 else ""}>{h}</th>' for j, h in enumerate(head))
    lab = lambda j: f' data-label="{head[j]}"' if stack and len(head) > 2 else ''   # a stacked table names each value, but not on two columns
    cell = lambda r, j, c: (f'<th scope="row">{c}' + (f'<small class="ds-phone-only">{r[1]}</small>' if fold else '') + '</th>') if j == 0 else f'<td{web if fold and j == 1 else ""}{lab(j)}>{c}</td>'
    tr = ''.join('<tr>' + ''.join(cell(r, j, c) for j, c in enumerate(r)) + '</tr>' for r in rows)
    return (f'<div class="ds-card ds-card--flush"><div class="ds-table ds-table--text{" ds-table--stack" if stack else ""}" role="region" aria-label="{label}" tabindex="0"><table><caption class="ds-sr-only">{label}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div></div>')


def steps(items, arts=None, stack=False):
    return f'<ol class="ds-steps{" ds-steps--stack" if stack else ""}">' + ''.join(f'<li><div>{art(arts[i], "spot") if arts else ""}<b>{n}</b><p>{t}</p></div></li>' for i, (n, t) in enumerate(items)) + '</ol>'


WHY = [('show_chart', 'Flat ₹11 per executed order', 'The same brokerage on NSE and BSE equity and F&amp;O, currency and MCX, or 2.5% of the trade value if that is lower. Statutory charges are extra.'),
       ('smartphone', 'One login on every device', 'Android and iOS apps, the web platform and a desktop terminal, with charts, an option chain and alerts built in.'),
       ('call', 'Relationship manager on request', 'On the assisted plan a dedicated relationship manager helps with research, orders and questions.'),
       ('lock', 'Margin trading at 14% a year', 'Buy more with the Margin Trading Facility at a flat 14% a year. Read the terms and the risks before you use it.')]

STEPS = [('Verify your mobile number', 'Enter your number and the one-time password sent by SMS. Under a minute.'),
         ('Complete e-KYC', 'Add your PAN, date of birth, email and bank details. Aadhaar OTP or DigiLocker confirms who you are, so nothing is couriered.'),
         ('Upload and e-sign', 'Add a photo of your signature (and an income proof for F&amp;O), choose your segments and e-sign with Aadhaar.'),
         ('Start investing', 'After the depository checks, your client ID and Demat (BO) ID arrive by email and you can place your first order.')]
STEP_ART = ['step-mobile', 'step-kyc', 'step-sign', 'step-invest']

DOCS = [('person', 'PAN card', 'Mandatory for every investor in India. Your name and date of birth must match your bank and Aadhaar records.'),
        ('home', 'Aadhaar or other address proof', 'Aadhaar is used for e-KYC. A passport, driving licence or voter ID also works as address proof.'),
        ('account_balance_wallet', 'Bank proof', 'A cancelled cheque, or a statement or passbook page with your name, account number and IFSC.'),
        ('edit', 'Signature', 'A clear photo of your signature on white paper, matching the one on your PAN.'),
        ('visibility', 'Photograph', 'A clear, recent photo of yourself, taken as you sign up.'),
        ('upload_file', 'Income proof (for F&amp;O only)', 'A 6-month bank statement, a recent salary slip or an ITR acknowledgement.')]

WHO = [('art:who-resident', 'Resident individuals', 'Any Indian resident aged 18 or over with a PAN, an Aadhaar-linked mobile number and a bank account.'),
       ('art:who-minor', 'Minors', 'Through a parent or guardian, who runs the account until the minor turns 18. Minors cannot trade F&amp;O.'),
       ('art:who-nri', 'NRIs', 'A repatriable account linked to an NRE bank account, or a non-repatriable one linked to an NRO account.'),
       ('art:who-entity', 'HUFs, companies and trusts', 'An HUF opens through its Karta; companies, firms and trusts with their registration documents.')]

CHARGES = [('Account opening', 'One-time fee to open the account', '<b>₹0</b>'),
           ('Annual maintenance (AMC)', 'Fee to keep the Demat account', '<b>₹25</b> + GST a month (₹300 + GST a year)'),
           ('Brokerage', 'What the broker charges for each executed order', '<b>₹11</b> per executed order, or 2.5% if lower'),
           ('DP transaction charge', 'Charged each time shares leave your Demat account on a sale', '<b>₹20</b> + GST per transaction'),
           ('Statutory charges', 'STT, exchange and SEBI fees, GST and stamp duty', 'Set by the government and the exchanges; the same at every broker')]

WORKS = [('You place an order', 'On the app or web, through your trading account.'),
         ('The exchange matches it', 'NSE or BSE pairs it with a seller or buyer and confirms the trade.'),
         ('The depository settles it', 'On the next working day (T+1) NSDL or CDSL moves the shares to the buyer\'s Demat account.'),
         ('Your holdings update', 'The shares show in your holdings, ready to hold, pledge or sell.')]

VS = [('Demat account', 'Holds your securities', 'Shares, ETFs, bonds, mutual fund units', 'NSDL or CDSL, through a depository participant'),
      ('Trading account', 'Places buy and sell orders', 'Nothing; it links you to the exchange', 'Your stock broker'),
      ('Bank account', 'Holds your money', 'Cash', 'Your bank')]

INVEST = [('show_chart', 'Stocks'), ('candlestick_chart', 'Futures and options'), ('pie_chart', 'Mutual funds'), ('bar_chart', 'ETFs'),
          ('event', 'IPOs'), ('shield', 'Government bonds'), ('monitoring', 'Commodities'), ('add_circle', 'NFOs')]

FAQS = [('Is it free to open a Demat account with Indiabulls Securities?', 'Yes. There is no account opening fee. The account carries an AMC of ₹25 + GST a month and a DP charge of ₹20 + GST per transaction when shares are sold, as listed on the pricing page.'),
        ('What is the annual maintenance charge (AMC)?', 'A fee for keeping your Demat account: ₹25 + GST a month, or ₹300 + GST a year. The full tariff is on the pricing page; a Basic Services Demat Account has a lower charge.'),
        ('How long does it take for the account to become active?', 'The form takes about 10 minutes. The account is usually active within a working day after your KYC is verified.'),
        ('What if my Aadhaar is not linked to my mobile number?', 'You can still apply, but identity is then checked from your documents and the form may need a physical signature, so it takes longer. Linking your mobile to Aadhaar makes it quicker.'),
        ('Can I open a Demat account without a bank account?', 'No. A bank account in your name pays for what you buy and receives sale proceeds and dividends.'),
        ('Can an NRI open a Demat account, and which bank account is linked?', 'Yes. A repatriable account is linked to an NRE bank account and a non-repatriable one to an NRO account. Buying shares on a repatriable basis also needs a PIS permission from your bank.'),
        ('Can I open a Demat account for my child?', 'Yes. A parent or guardian opens and runs it until the child turns 18, then the account is converted with the child\'s own KYC. Minors cannot trade F&O.'),
        ('Can a Demat account be held jointly?', 'Yes, by up to three holders. The first holder is the main account holder for tax and the trading account.'),
        ('Is a nominee mandatory?', 'You must either add a nominee or opt out with a signed declaration. You can change the nominee later in the app.'),
        ('What are the types of Demat account?', 'A regular Demat account for resident Indians; a Basic Services Demat Account (BSDA) for small holdings; and, for NRIs, a repatriable account linked to an NRE bank account or a non-repatriable one linked to an NRO account.'),
        ('What is a Basic Services Demat Account (BSDA)?', 'A low-cost Demat account for individuals with only one Demat account and holdings up to ₹10 lakh. SEBI caps its yearly charge: nil up to ₹4 lakh and ₹100 a year from ₹4 lakh to ₹10 lakh.'),
        ('Do I need a Demat account for an IPO or a mutual fund SIP?', 'For an IPO, yes: allotted shares are credited to your Demat account. For a mutual fund SIP it is optional; units can also be held in statement form.'),
        ('Can I have more than one Demat account?', 'Yes, with different depository participants. All of them are linked to your PAN.'),
        ('How do I move shares from another broker?', 'Use CDSL Easiest or NSDL Speed-e to transfer online, or give a delivery instruction slip to your old broker with your new BO ID.'),
        ('Where do I find my BO ID and DP ID?', 'Both are in your welcome email and app profile. On CDSL the first 8 digits of the 16-digit BO ID are the DP ID; on NSDL the DP ID starts with "IN".'),
        ('Do I have to sign a DDPI to sell shares?', 'No, it is optional. Without a DDPI you approve each sale with your TPIN and an OTP (e-DIS).'),
        ('How do I check my application status?', 'Log in to the onboarding page with your mobile number, or call customer service on 022-61446300.')]

SECTIONS = [('why-indiabulls', 'Why us'), ('how-to-open', 'Steps'), ('documents', 'Documents'), ('eligibility', 'Who can open'), ('charges', 'Charges'),
            ('what-is-demat', 'What is Demat'), ('demat-vs-trading', 'Demat vs trading'), ('faq', 'FAQs')]
ALSO = [('/pricing', 'Pricing and charges'), ('/calculators/brokerage-calculator', 'Brokerage calculator'), ('/stock', 'Stocks A to Z'),
        ('/indices', 'All indices'), ('/blog', 'Learn to invest')]


def ld():
    org = {'@type': 'Organization', '@id': S.DOMAIN + '/#org', 'name': 'Indiabulls Securities Limited', 'url': S.DOMAIN + '/', 'logo': S.LOGO,
           'identifier': {'@type': 'PropertyValue', 'propertyID': 'SEBI registration (stock broker)', 'value': 'INZ000036136'}}
    page = {'@type': 'WebPage', '@id': URL + '#page', 'url': URL, 'name': TITLE, 'description': DESC, 'inLanguage': 'en-IN',
            'dateModified': UPDATED_ISO, 'publisher': {'@id': S.DOMAIN + '/#org'}, 'breadcrumb': {'@id': URL + '#crumbs'}}
    crumbs = {'@type': 'BreadcrumbList', '@id': URL + '#crumbs', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': S.DOMAIN + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Open Demat Account', 'item': URL}]}
    howto = {'@type': 'HowTo', 'name': 'How to open a Demat account online with Indiabulls Securities', 'totalTime': 'PT10M',
             'step': [{'@type': 'HowToStep', 'position': i + 1, 'name': n, 'text': html.unescape(t), 'url': URL + '#how-to-open'} for i, (n, t) in enumerate(STEPS)]}
    faq = {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQS]}
    return json.dumps({'@context': 'https://schema.org', '@graph': [org, page, crumbs, howto, faq]}, ensure_ascii=False, indent=1)


def top_html():
    hero = f'''<section class="ds-hero ds-dots-host ds-dots-host--page" id="top" aria-labelledby="h1">
  <canvas class="ds-dots" data-ds-dots aria-hidden="true"></canvas>
  <div class="ds-hero-copy">
    <h1 class="ds-hero-title" id="h1">{H1}</h1>
    <p class="ds-hero-lead">Stocks, IPOs, mutual funds, ETFs, F&amp;O and bonds in one account. Paperless KYC with PAN and Aadhaar, in about 10 minutes.</p>
    <form class="ds-hero-form" action="{ONB}" method="post">
      <div class="ds-field"><label for="hero-mobile">Mobile number</label><div class="ds-field-control"><span class="ds-field-prefix" id="hero-mobile-cc">+91</span><input id="hero-mobile" name="mobile" type="tel" inputmode="numeric" autocomplete="tel-national" pattern="[6-9][0-9]{{9}}" maxlength="10" placeholder="10-digit mobile number" title="A 10-digit Indian mobile number" required aria-describedby="hero-mobile-cc"></div></div>
      <button class="ds-button ds-button--primary" type="submit">Open free Demat account</button>
    </form>
  </div>
  {hero_art()}
  <dl class="ds-hero-facts">
    <div><dt>Account opening fee</dt><dd>₹0</dd></div>
    <div><dt>Brokerage per order</dt><dd>₹11</dd></div>
    <div><dt>Aadhaar e-KYC</dt><dd>Paperless</dd></div>
    <div><dt>Registered broker</dt><dd>SEBI</dd></div>
  </dl>
</section>
'''
    return hero + S.secbar_plain('Open Demat Account', SECTIONS, '#why-indiabulls')


def main_html():
    why = section('why-indiabulls', 'Why Open a Demat Account with Indiabulls Securities', features(WHY, 4, plain=True))
    how = section('how-to-open', 'How to Open a Demat Account Online in 4 Steps', steps(STEPS, STEP_ART),
                  'Everything happens online: nothing to print, no branch visit. Keep your PAN, Aadhaar-linked mobile and bank details handy.')
    docs = section('documents', 'Documents Required to Open a Demat Account', features(DOCS, 3, plain=True), 'Keep these ready before you start. Photos from your phone are fine.')
    who = section('eligibility', 'Who Can Open a Demat Account', features(WHO, 4), band=True)
    charges = section('charges', 'Demat Account Charges and AMC', table('Demat account charges at Indiabulls Securities', ['Charge', 'What it is', 'At Indiabulls Securities'], CHARGES, fold=True) +
                      '<p class="ds-asof">See the full tariff on the pricing page, or work out the cost of a trade with the '
                      '<a class="ds-link" href="/calculators/brokerage-calculator">brokerage calculator</a>.</p>')
    what = ('<section class="ds-section ds-section--band ds-split" id="what-is-demat"><div class="ds-split-intro"><h2>What Is a Demat Account and How Does It Work?</h2>'
            '<p class="ds-prose">A Demat (dematerialised) account holds your shares and other securities in electronic form, the way a bank account holds money. '
            'Shares you buy are credited to it; shares you sell are debited from it.</p>'
            '<p class="ds-prose">India has two depositories, NSDL and CDSL. They keep Demat accounts through SEBI-registered depository participants such as Indiabulls Securities, '
            'which opens your Demat and trading accounts together.</p>'
            '</div>'
            f'<div>{art("demat-vault", "wide")}<h3>From order to holding</h3>{steps(WORKS, stack=True)}</div></section>\n')
    vs = section('demat-vs-trading', 'Demat Account vs Trading Account vs Bank Account',
                 table('Demat, trading and bank accounts compared', ['Account', 'What it does', 'What it holds', 'Who keeps it'], VS, fold=True) +
                 '<p class="ds-asof">To invest in shares you use all three: the bank account pays, the trading account places the order and the Demat account holds the shares.</p>')
    invest = section('invest', 'What You Can Invest in with One Demat Account', features(INVEST, 4, compact=True), 'Stocks, funds, IPOs and more from one account and one login.', band=True)
    acc = ''.join(f'<details class="ds-accordion" name="faq"{" open" if i == 0 else ""}><summary>{E(q)}</summary><div class="ds-accordion-body"><p>{E(a)}</p></div></details>' for i, (q, a) in enumerate(FAQS))
    faq = ('<section class="ds-section ds-split" id="faq"><div class="ds-split-intro"><h2>Demat Account FAQs</h2>'
           '<p class="ds-prose">Quick answers to what people ask before they open an account. Still unsure? Call us on 022-61446300 or visit '
           '<a class="ds-link" href="/support">Help and Support</a>.</p></div><div>' + acc + '</div></section>\n')
    band = (f'<aside class="ds-cta ds-cta--inline ds-cta--band" aria-label="Open a demat account"><div><h2>Open your free Demat account today</h2>'
            f'<p>Paperless KYC in about 10 minutes, no opening fee and a flat ₹11 per executed order.</p></div>'
            f'<a class="ds-button ds-button--primary" href="{ONB}" rel="noopener">Open free Demat account</a></aside>\n')
    also = '<p class="ds-link-list"><span>Also see:</span>' + ''.join(f'<a class="ds-link" href="{h}">{t}</a>' for h, t in ALSO) + '</p>\n'
    return why + how + docs + who + charges + what + vs + invest + faq + band + also


def build():
    S.reset()
    stock = open(os.path.join(ROOT, 'pages', 'stock', 'reliance-industries-ltd', 'index.html')).read()
    tab = lambda pid: re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'id="%s"[^>]*>.*?<ul>(.*?)</ul>' % pid, stock, re.S).group(1))
    popular = [('/open-demat-account', 'Open Demat Account'), ('/stock', 'Stocks A to Z'), ('/indices', 'All indices'), ('/pricing', 'Pricing'), ('/calculators', 'Calculators')]
    hdr = S.header([('/stock/reliance-industries-ltd', 'R', 'Reliance Industries', 'RELIANCE · NSE'), ('/indices/nifty-50', 'N', 'Nifty 50', 'NIFTY · NSE · INDEX')])
    cr = lambda: S.crumbs([('Home', '/'), ('Open Demat Account', None)])
    return (S.head(TITLE, DESC, URL, ld(), BASE, None, '', UPDATED_ISO, 'Open Your Free Demat Account Online | Indiabulls Securities')
            + S.body(BASE, hdr, cr(), top_html(), main_html(), None,
                     S.footer(cr(), 'Popular', popular, tab('ft-2'), tab('ft-3'), None, ''),
                     S.bottom_bar('Free Demat account', '₹0 opening fee', 'Open account', mirror=False), spacious=True))


def write():
    p = os.path.join(ROOT, 'pages', 'open-demat-account', 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = build(); open(p, 'w').write(s); return len(s), ['open-demat-account/index']


if __name__ == '__main__':
    n, names = write(); print(f'pages/: {", ".join(names)} ({n:,} bytes)')
