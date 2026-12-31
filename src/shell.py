"""Page chrome shared by every page family (stock pages, indices): head and SEO, header, breadcrumbs, page tabs, section bar, side card, footer,
bottom bar and back-to-top. Markup only, from components and patterns; no page-only classes, no inline style except custom properties.
`base` is the relative path from the page to the system root (where dist/ lives), e.g. '../../../' for pages/stock/<slug>/."""
import logos as LG
import html
E = html.escape

DOMAIN = 'https://www.indiabullssecurities.com'
ONB = 'https://stocks-onboarding.indiabullssecurities.com'
LOGIN = 'https://login.indiabullssecurities.com'
LOGO = 'https://image.indiabullssecurities.com/prelogin/assets/images/ib_logo_lightbg.svg'

_uid = [0]


def reset():
    """Start the id counter again (one run of a page family): ids stay unique within every page."""
    _uid[0] = 0


def nid(p):
    _uid[0] += 1
    return f'{p}{_uid[0]}'


def info(text, label):
    i = nid('tip')
    return (f'<span class="ds-info"><button type="button" aria-label="{E(label)}" aria-expanded="false" aria-describedby="{i}"><i class="ds-icon ds-icon--info" aria-hidden="true"></i></button>'
            f'<span class="ds-info-tip" role="tooltip" id="{i}">{E(text)}</span></span>')


def links(label, items, pills=False):
    if pills:   # a set of outlined pills (link --pills): tidier than a wrapping text row when there are several
        return f'<p class="ds-link-list ds-link-list--pills"><span>{label}</span>' + ''.join(f'<a href="{h}">{E(t)}</a>' for h, t in items) + '</p>'
    return f'<p class="ds-link-list"><span>{label}</span>' + ''.join(f'<a class="ds-link" href="{h}">{E(t)}</a>' for h, t in items) + '</p>'


def chg(v, fmt):   # coloured text, sign always shown
    return f'<span class="ds-change ds-change--plain ds-change--{"up" if v >= 0 else "down"}">{fmt}</span>'


def stat(k, v):
    return f'<div class="ds-stat"><dt>{k}</dt><dd>{v}</dd></div>'


def faq_section(items, h2):
    acc = ''.join(f'<details class="ds-accordion" name="faq"{" open" if i == 0 else ""}><summary>{E(q)}</summary><div class="ds-accordion-body"><p>{E(a)}</p></div></details>' for i, (q, a) in enumerate(items))
    return f'<section class="ds-section" id="faq"><h2>{h2}</h2><div>{acc}</div></section>\n'


def head(title, desc, url, ld, base, og_image, og_alt, updated_iso, og_title=None, og_desc=None):
    """og_image None: no share image (summary card). og_title / og_desc: the share title and text when they differ from the page's own."""
    ot = E(og_title, quote=False) if og_title else E(title.rsplit(' | ', 1)[0], quote=False)
    od = E(og_desc) if og_desc else E(desc)
    img = (f'<meta property="og:image" content="{og_image}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
           f'<meta property="og:image:alt" content="{E(og_alt)}">\n<meta name="twitter:card" content="summary_large_image">\n') if og_image else '<meta name="twitter:card" content="summary">\n'
    timg = f'<meta name="twitter:image" content="{og_image}">\n' if og_image else ''
    return f'''<!DOCTYPE html>
<html lang="en-IN" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{E(title, quote=False)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en-in" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Indiabulls Securities">
<meta property="og:locale" content="en_IN">
<meta property="og:title" content="{ot}">
<meta property="og:description" content="{od}">
<meta property="og:url" content="{url}">
{img}<meta name="twitter:title" content="{ot}">
<meta name="twitter:description" content="{od}">
{timg}<meta property="og:updated_time" content="{updated_iso}">
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#131316" media="(prefers-color-scheme: dark)">
<meta name="format-detection" content="telephone=no">
<link rel="preconnect" href="https://image.ibullssecurities.com" crossorigin>
<link rel="preload" href="{base}dist/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<script>document.documentElement.classList.add('ds-js');try{{var t=localStorage.getItem('ds-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="stylesheet" href="{base}dist/design-system.css">
<script type="application/ld+json">
{ld}
</script>
</head>
'''


def _mega():
    """The main menu (desktop panels) and the full menu (phone and tablet), both from src/menu_data.py."""
    import menu_data as M
    nav, acc = [], []
    for i, m in enumerate(M.MENU):
        if 'cols' not in m:
            nav.append(f'<a class="ds-header-link" href="{M.link(m["href"])}">{E(m["label"])}</a>')
            acc.append(f'<a class="ds-header-row" href="{M.link(m["href"])}">{E(m["label"])}</a>')
            continue
        cols = ''.join('<div><p class="ds-header-head">' + E(c['head']) + '</p>' + ''.join(
            f'<a class="ds-header-mi" href="{M.link(h)}"><b>{E(t)}</b>' + (f'<small>{E(sub)}</small>' if sub else '') + '</a>' for h, t, sub in c['links']) + '</div>' for c in m['cols'])
        p = m.get('promo')
        promo = ''
        if p:
            ext = p['href'].startswith('http')
            promo = (f'<div class="ds-header-promo"><b>{E(p["title"])}</b><p>{E(p["text"])}</p>'
                     f'<a class="ds-button ds-button--sm ds-button--{"primary" if p["primary"] else "secondary"}" href="{p["href"] if ext else M.link(p["href"])}"{" rel=noopener" if ext else ""}>{E(p["button"])}</a></div>')
        nav.append(f'<button type="button" class="ds-header-link" aria-expanded="false" aria-controls="mm-{i}">{E(m["label"])}<i class="ds-icon ds-icon--expand-more" aria-hidden="true"></i></button>'
                   f'<div class="ds-header-panel" id="mm-{i}" hidden><div class="ds-wrap ds-header-cols">{cols}{promo}</div></div>')
        body = ''.join('<p class="ds-header-head">' + E(c['head']) + '</p>' + ''.join(f'<a href="{M.link(h)}">{E(t)}</a>' for h, t, sub in c['links']) for c in m['cols'])
        acc.append(f'<details class="ds-header-acc" name="ds-menu"><summary>{E(m["label"])}<i class="ds-icon ds-icon--expand-more" aria-hidden="true"></i></summary><div>{body}</div></details>')
    return ''.join(nav), ''.join(acc)


def header(search):
    """search: [(href, initial, name, sub)] for the header search list."""
    nav, acc = _mega()
    results = ''.join(f'<li role="option"><a href="{h}">{LG.tile(n, {"Reliance Industries": "reliance"}.get(n) or LG.index_symbol(n))}<span><b>{E(n)}</b><small>{E(s)}</small></span></a></li>' for h, i, n, s in search)
    return f'''<a class="ds-skip" href="#main">Skip to main content</a>
<header class="ds-header"><div class="ds-wrap">
  <a class="ds-header-logo" href="/" aria-label="Indiabulls Securities home"><img src="{LOGO}" data-ds-logo alt="" width="150" height="30"></a>
  <nav class="ds-header-nav" aria-label="Main">{nav}</nav>
  <button type="button" class="ds-icon-button ds-icon-button--outline ds-header-searchbtn" aria-label="Search stocks" aria-controls="sr-hdr"><i class="ds-icon ds-icon--search" aria-hidden="true"></i></button>
  <div class="ds-search" role="search"><i class="ds-icon ds-icon--search" aria-hidden="true"></i><input type="search" placeholder="Search stocks" aria-label="Search stocks" aria-controls="sr-hdr" autocomplete="off"><kbd aria-hidden="true">/</kbd><button type="button" class="ds-icon-button" aria-label="Clear search"><i class="ds-icon ds-icon--close" aria-hidden="true"></i></button>
    <ul class="ds-search-results" id="sr-hdr" role="listbox" aria-label="Matching stocks" data-ds-filter hidden>{results}<li data-ds-empty hidden>No stocks found. Check the spelling or try the symbol.</li>
    </ul>
  </div>
  <button type="button" class="ds-header-cancel">Cancel</button>
  <div class="ds-header-actions">
    <button class="ds-icon-button ds-icon-button--outline" data-ds-theme-toggle aria-pressed="false" aria-label="Switch to dark theme"><i class="ds-icon ds-icon--dark-mode" aria-hidden="true"></i><i class="ds-icon ds-icon--light-mode" aria-hidden="true"></i></button>
    <a class="ds-button ds-button--secondary ds-button--sm" href="{LOGIN}" rel="noopener">Login</a>
    <a class="ds-button ds-button--primary ds-button--sm" href="{ONB}" rel="noopener">Open account</a>
  </div>
  <button type="button" class="ds-icon-button ds-icon-button--outline ds-header-menubtn" aria-expanded="false" aria-controls="mm-menu" aria-label="Open menu"><i class="ds-icon ds-icon--menu" aria-hidden="true"></i><i class="ds-icon ds-icon--close" aria-hidden="true"></i></button>
</div>
<nav class="ds-header-menu" id="mm-menu" aria-label="Menu" hidden><div class="ds-header-menu-body">{acc}</div>
<div class="ds-header-menu-foot"><a class="ds-button ds-button--secondary" href="{LOGIN}" rel="noopener">Login</a><a class="ds-button ds-button--primary" href="{ONB}" rel="noopener">Open account</a></div></nav>
</header>
'''


def crumbs(items):
    """items: [(label, href or None)]; the last one is the current page."""
    li = ''.join(f'<li><a href="{h}">{t}</a></li>' if h else f'<li><span aria-current="page">{t}</span></li>' for t, h in items)
    return f'<nav aria-label="Breadcrumb"><ol class="ds-crumbs">{li}</ol></nav>'


def page_tabs(items, label):
    """items: [(href, label, current)]."""
    return (f'<nav class="ds-tabs" id="pagetabs" aria-label="{label}">' + ''.join(
        '<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if c else '', t) for h, t, c in items) + '</nav>\n')


def secbar(name, price, dirc, chg_txt, pages, sections):
    """The bar that slides in under the header once the page tabs have scrolled away (patterns/section-bar). Without script it is a plain row of section links.
    pages: [(href, label, current)] for the page switcher; sections: [(id, label)]."""
    cur = next(t for h, t, c in pages if c)
    menu = ''.join('<a role="menuitem" href="%s"%s>%s</a>' % (h, ' aria-current="page"' if c else '', t) for h, t, c in pages)
    arrow = lambda d, side, label: ('<button class="ds-secbar-arrow" type="button" hidden data-dir="%s" aria-label="%s"><i class="ds-icon ds-icon--chevron-%s" aria-hidden="true"></i></button>' % (d, label, side))
    lk = ''.join('<a href="#%s">%s</a>' % (i, t) for i, t in sections)
    return ('<div class="ds-secbar" data-ds-watch="#pagetabs"><div class="ds-wrap ds-secbar-in">\n'
            '  <div class="ds-secbar-id" aria-hidden="true"><b>' + name + '</b><span data-ds-mirror="#price">' + price + '</span>'
            '<span class="ds-change ds-change--' + dirc + ' ds-change--plain" data-ds-mirror-change="#chg">' + chg_txt + '</span></div>\n'
            '  <div class="ds-secbar-pgw"><button class="ds-secbar-pg" type="button" aria-haspopup="menu" aria-expanded="false" aria-controls="secmenu">' + cur + '<i class="ds-icon ds-icon--expand-more" aria-hidden="true"></i></button>'
            '<div class="ds-secbar-menu" id="secmenu" role="menu" hidden>' + menu + '</div></div>\n'
            '  ' + arrow(-1, 'left', 'Scroll sections left') + '<nav class="ds-secbar-list" aria-label="Sections of this page">' + lk + '</nav>' + arrow(1, 'right', 'Scroll sections right') + '\n'
            '</div></div>\n')


def secbar_plain(name, sections, watch):
    """The section bar for a page with no price and no sibling pages (section-bar --plain): the page name and its section links. watch: the element whose top shows the bar."""
    arrow = lambda d, side, label: ('<button class="ds-secbar-arrow" type="button" hidden data-dir="%s" aria-label="%s"><i class="ds-icon ds-icon--chevron-%s" aria-hidden="true"></i></button>' % (d, label, side))
    lk = ''.join('<a href="#%s">%s</a>' % (i, t) for i, t in sections)
    return ('<div class="ds-secbar ds-secbar--plain" data-ds-watch="' + watch + '"><div class="ds-wrap ds-secbar-in">\n'
            '  <div class="ds-secbar-id" aria-hidden="true"><b>' + name + '</b></div>\n'
            '  ' + arrow(-1, 'left', 'Scroll sections left') + '<nav class="ds-secbar-list" aria-label="Sections of this page">' + lk + '</nav>' + arrow(1, 'right', 'Scroll sections right') + '\n'
            '</div></div>\n')


def rail(title, label='Open a demat account', button='Buy now', sub='Open a free Demat account in minutes.', bullets=None, more=('/calculators/brokerage-calculator', 'Calculate your brokerage'), extra='', sticky=True, legal=False):
    """extra: more rail cards under the offer; a rail with extra cards does not stick (a sticky card would slide over them). legal: the registration line on the card, off by default because the footer carries it."""
    bullets = bullets or ['Flat ₹11 per executed order', '100% digital, paperless onboarding', 'SEBI registered stock broker']
    li = ''.join(f'<li>{b}</li>' for b in bullets)
    legal_line = '  <small>SEBI Reg. INZ000036136 · Subject to market risks</small>\n' if legal else ''
    return f'''<aside aria-label="{label}"><div class="ds-cta{' ds-cta--sticky' if sticky and not extra else ''}">
  <header><span class="ds-cta-icon"><i class="ds-icon ds-icon--apartment" aria-hidden="true"></i></span><div><h3>{title}</h3><p>{sub}</p></div></header>
  <ul>{li}</ul>
  <a class="ds-button ds-button--primary ds-button--block" href="{ONB}" rel="noopener">{button}</a>
  <a href="{more[0]}">{more[1]}</a>
{legal_line}</div>{extra}</aside>'''


def side_table(title, head, rows, more):
    """A side card under the offer, a short table of pages like this one: head the column names, rows lists of cells (the first names the row and holds its link), more (address, text)."""
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    tr = ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(f'<td>{c}</td>' for c in r[1:]) + '</tr>' for r in rows)
    return (f'<div class="ds-card ds-card--flush"><div class="ds-card-head"><h3>{title}</h3></div><div class="ds-table ds-table--compact" role="region" aria-label="{title}" tabindex="0">'
            f'<table data-ds-rowlink><caption class="ds-sr-only">{title}</caption><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div><a class="ds-card-foot" href="{more[0]}">{more[1]}</a></div>')


def cta_card(title, text='Open a free Demat account in minutes · flat ₹11 per executed order', button='Open a Demat account'):
    """The account card for phone and tablet, where the side card is hidden (cta --no-rail)."""
    return (f'<aside class="ds-cta ds-cta--inline ds-cta--no-rail" aria-label="Open a demat account"><div><h3>{title}</h3><p>{text}</p></div>'
            f'<a class="ds-button ds-button--primary" href="{ONB}" rel="noopener">{button}</a></aside>\n')


def footer(crumbs_nav, tab1, tab1_links, calc_links, learn_links, asof, source):
    """tab1: label of the first link tab ("Similar stocks", "Indices"); None drops that tab (the gold page keeps its city links in the page). *_links: [(href, text)] with text already escaped. asof None: a page with no market data (no "Market data as of" line)."""
    t1 = (f'<button role="tab" id="ft-t1" aria-selected="true" aria-controls="ft-1" data-value="similar">{tab1}</button>\n      ') if tab1 else ''
    p1 = (f'<div class="ds-footer-panel" role="tabpanel" id="ft-1" aria-labelledby="ft-t1"><h4>{tab1}</h4><ul>' + ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in tab1_links) + '</ul></div>\n    ') if tab1 else ''
    sel2 = 'aria-selected="false" aria-controls="ft-2" tabindex="-1"' if tab1 else 'aria-selected="true" aria-controls="ft-2"'
    data_line = f'\n    <p>Market data as of {asof}. {source}</p>' if asof else ''
    li = lambda items: ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in items)
    return f'''<footer class="ds-footer"><div class="ds-wrap">
  {crumbs_nav}
  <div class="ds-footer-grid">
    <div class="ds-footer-brand"><a class="ds-header-logo" href="/" aria-label="Indiabulls Securities home"><img src="{LOGO}" data-ds-logo alt="" width="150" height="30"></a><p>Equity and demat trading platform for NSE and BSE investors.</p>
      <div class="ds-footer-social"><a href="https://www.instagram.com/indiabullssec/" rel="noopener" aria-label="Instagram">IG</a><a href="https://www.linkedin.com/company/indiabullssec" rel="noopener" aria-label="LinkedIn">in</a><a href="https://www.facebook.com/indiabullssec" rel="noopener" aria-label="Facebook">f</a><a href="https://t.me/indiabullssecurities" rel="noopener" aria-label="Telegram">TG</a></div></div>
    <div><h3>Indiabulls</h3><ul><li><a href="/pricing">Pricing</a></li><li><a href="/partner">Partner with us</a></li><li><a href="/blog">Blog</a></li><li><a href="/support">Help &amp; Support</a></li><li><a href="/sitemap">Sitemap</a></li></ul></div>
    <div><h3>Products</h3><ul><li><a href="/stock">Stocks</a></li><li><a href="/calculators">Calculators</a></li><li><a href="/power-indiabulls-exe">Terminal</a></li><li><a href="https://play.google.com/store/apps/details?id=com.indiabulls.securities" rel="noopener">Android app</a></li><li><a href="https://apps.apple.com/in/app/indiabulls-securities/id6774553361" rel="noopener">iOS app</a></li></ul></div>
  </div>
  <div class="ds-footer-links">
    <div class="ds-tabs" role="tablist" aria-label="More links">
      {t1}<button role="tab" id="ft-t2" {sel2} data-value="calc">Calculators</button>
      <button role="tab" id="ft-t3" aria-selected="false" aria-controls="ft-3" tabindex="-1" data-value="learn">Learn</button>
    </div>
    {p1}<div class="ds-footer-panel" role="tabpanel" id="ft-2" aria-labelledby="ft-t2"><h4>Calculators</h4><ul>{li(calc_links)}</ul></div>
    <div class="ds-footer-panel" role="tabpanel" id="ft-3" aria-labelledby="ft-t3"><h4>Learn</h4><ul>{li(learn_links)}</ul></div>
  </div>
  <div class="ds-footer-legal">
    <p>Indiabulls Securities Limited | SEBI Registration (Stock Broker): INZ000036136 | Customer Service: 022-61446300</p>
    <p>Investment in the securities market is subject to market risks. Read all related documents carefully before investing.</p>{data_line}
  </div>
</div></footer>
'''


def bottom_bar(label, price, button='Buy now', mirror=True):
    """mirror False: a page with no price block (the label and value are fixed text). mirror 'price': the value follows #price, the label stays fixed."""
    m1, m2 = ((' data-ds-cycle-mirror' if mirror is True else ''), ' data-ds-mirror="#price"') if mirror else ('', '')
    return f'<div class="ds-bottom-bar"><div><small{m1}>{label}</small><b{m2}>{price}</b></div><a class="ds-button ds-button--primary" href="{ONB}" rel="noopener">{button}</a></div>\n'


TOTOP = '<a class="ds-icon-button ds-icon-button--floating ds-to-top" href="#top" aria-label="Back to top" data-ds-top><i class="ds-icon ds-icon--arrow-upward" aria-hidden="true"></i></a>\n'


def body(base, hdr, crumbs_html, top, main, rail_html, foot, bar, spacious=False):
    """The page body. rail_html None: a full-width page with no side card (layout --full). spacious: a product page's looser rhythm (layout --spacious)."""
    lay = ('ds-layout' if rail_html else 'ds-layout ds-layout--full') + (' ds-layout--spacious' if spacious else '')
    page = (f'<body class="ds-page">\n{hdr}<div class="ds-wrap"><div class="{lay}">\n<main id="main">\n{crumbs_html}{top}{main}</main>\n{rail_html or ""}\n</div></div>\n'
            f'{foot}{bar}{TOTOP}<script src="{base}dist/design-system.js"></script>\n</body>\n</html>\n')
    return page.replace('{{root}}', base)      # pictures kept in this site (logos.py)
