"""The preview's home page: a dashboard of every page in the built site, built only from design-system components.   (tools/make_site.py calls it)

Nothing has to be listed by hand: every .html file of site/ is read and grouped by the first part of its address (/ipo/..., /gold-rates/...), so a new page or a new
section appears on the next build. preview.json only gives nicer names: a page listed there keeps its title and note. The page reuses the header of a built page, and prints
the title block, the totals, a table of sections with their page counts and links, and every page in groups (by section, then by category or folder), each a table that
sorts by name or address; one dropdown filters by section.
Nothing here is styled by hand: every class is the system's."""
import glob, html, os, re

E = html.escape


TABS = {'fno': 'Futures and options'}
# a section's name by its first path part; a section not named here is named from the path, so it still shows
NAMES = {'calculators': 'Calculators', 'docs': 'Design system', 'gold-rates': 'Gold rates', 'silver-rates': 'Silver rates', 'indices': 'Indices', 'ipo': 'IPO', 'market-movers': 'Market lists',
         'mutual-funds': 'Mutual funds', 'open-demat-account': 'Open Demat Account', 'pricing': 'Pricing', 'stock': 'Stocks'}
FIRST = ['open-demat-account', 'pricing', 'stock', 'indices', 'market-movers', 'ipo', 'mutual-funds', 'calculators', 'gold-rates', 'silver-rates']   # reading order; others follow, the design system last

FRONT = {'market-movers': 'market-movers/top-gainers/index.html'}   # sections with no page at their own address

def heading(f):
    """A page's h1 as plain text (else its title), without the date in brackets some carry."""
    t = open(f, encoding='utf-8').read()
    h = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S) or re.search(r'<title>(.*?)</title>', t, re.S)
    name = html.unescape(re.sub(r'<[^>]+>', '', h.group(1))).strip() if h else os.path.basename(f)[:-5]
    return re.sub(r'\s*\(\d{1,2} \w+ \d{4}\)$', '', name.split(' | ')[0])


def address(site, f):
    """A folder's own page at its folder address (with the slash), any other page as its file (the pages' tab links are relative files)."""
    rel = '/' + os.path.relpath(f, site).replace(os.sep, '/')
    return rel[:-len('index.html')] if rel.endswith('/index.html') and not rel.startswith('/docs/') else rel


def sections(site):
    """{first path part: [files]} for every page of the site; the home page (this dashboard), the assets and the audits' temporary copies are not pages."""
    out = {}
    for f in glob.glob(os.path.join(site, '**', '*.html'), recursive=True):
        rel = os.path.relpath(f, site).replace(os.sep, '/'); top = rel.split('/')[0]
        if rel == 'index.html' or top in ('dist', 'tools') or f.endswith('.check.html') or os.path.basename(f).startswith('__'): continue
        out.setdefault(top, []).append(f)
    order = lambda k: (k == 'docs', FIRST.index(k) if k in FIRST else len(FIRST), k)
    # within a section: by folder, the folder's own page before the others, so a place's overview comes before its tabs
    return {k: sorted(out[k], key=lambda f: (os.path.dirname(f), os.path.basename(f) != 'index.html', f)) for k in sorted(out, key=order)}


def stat(label, value): return f'<div class="ds-stat"><dt>{E(label)}</dt><dd><span>{value}</span></dd></div>'


def row(gid, path, title, note):
    """One table row: the name (a real link: the whole row opens it), the address (web only) and an Open link. A note sits under the name only where the name alone does not tell pages apart (a place's tabs)."""
    sub = f'<small>{E(note)}</small>' if note else ''
    return (f'<tr data-filter="{gid}" data-n="{E(title)}" data-u="{E(path)}"><td><span class="ds-table-name"><span><a class="ds-link" href="{E(path)}">{E(title)}</a>{sub}</span></span></td>'
            f'<td class="ds-web-only">{E(path)}</td><td><a class="ds-link" href="{E(path)}" aria-label="Open {E(title)}">Open</a></td></tr>')


DOCS = {'component': 'Components', 'pattern': 'Patterns', 'foundation': 'Foundations'}   # a documentation page's kind is the first word of its file name


def group_of(site, key, f, shared, cat, cats):
    """The group a page is listed under inside its section: a calculator by its category on the hub, a documentation page by its kind,
    and any other page by its folder when that folder holds several pages (a stock or a city with its tabs). '' is the section's own group."""
    if key == 'calculators': return cats.get(cat.get(f), '')
    if key == 'docs': return DOCS.get(os.path.basename(f).split('-')[0], '')
    folder = os.path.relpath(os.path.dirname(f), site).split(os.sep)
    if len(folder) < 2 or shared[os.path.dirname(f)] < 2: return ''
    return re.sub(r'^(gold|silver) rate today in ', '', folder[1].replace('-', ' ')).title().replace(' Ltd', '')


def listing(gid, label, path, rows):
    """One group of the page list: its heading and its own sortable table. The section filter hides a group with no row left."""
    return (f'<div data-ds-filter-group><h3>{E(label)} <span>({len(rows)})</span></h3>'
            f'<div class="ds-card ds-card--flush"><div class="ds-table ds-table--text ds-table--compact" role="region" aria-label="{E(label)}" tabindex="0"><table data-ds-sort data-ds-rowlink><caption class="ds-sr-only">{E(label)}: pages under {E(path)}</caption>'
            '<thead><tr><th scope="col" aria-sort="none"><button type="button" data-key="n">Page</button></th>'
            '<th scope="col" aria-sort="none" class="ds-web-only"><button type="button" data-key="u">Address</button></th><th scope="col"><span class="ds-sr-only">Open</span></th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div></div>')


def build(root, site, cfg, page_file, version):
    """Returns (html, missing): missing lists the addresses in preview.json that are not built."""
    tpl = open(os.path.join(site, 'pricing', 'index.html'), encoding='utf-8').read()    # a built page: its header and footer are the system's
    head = re.search(r'<a class="ds-skip".*?</header>', tpl, re.S).group(0)
    totop = re.search(r'<a class="ds-icon-button[^"]*ds-to-top".*?</a>', tpl, re.S).group(0)
    named = [p for g in cfg['groups'] for p in g.get('pages', [])] + cfg['design_system']
    missing = [p['path'] for p in named if not page_file(p['path'])]
    given = {page_file(p['path']): p for p in named if page_file(p['path'])}
    hub = os.path.join(site, 'calculators', 'index.html')   # a calculator's name as the hub's card says it: the page's own h1 is the long search title
    page = open(hub, encoding='utf-8').read()
    cards = re.findall(r'<li data-filter="(\w+)"><a href="([^"]+)">.*?<h3>(.*?)</h3>', page, re.S)
    calc = {page_file(h): html.unescape(n) for _, h, n in cards if page_file(h)}
    cat = {page_file(h): c for c, h, _ in cards if page_file(h)}
    cats = {c: html.unescape(n).strip() for c, n in re.findall(r'data-value="(\w+)"[^>]*>([^<]+)<', page) if c != 'all'}   # the hub's own category names
    lists = ''; summary = ''; options = ''; found = ''; total = 0
    for key, files in sections(site).items():
        area = NAMES.get(key, key.replace('-', ' ').capitalize())
        per_folder = {}
        for f in files: per_folder[os.path.dirname(f)] = per_folder.get(os.path.dirname(f), 0) + 1
        groups = {'': []}
        for f in files:
            p = given.get(f, {}); stem = os.path.basename(f)[:-5]
            note = p.get('note', '') if f in given else ''
            if not note and key != 'docs' and per_folder[os.path.dirname(f)] > 1 and stem != 'index': note = 'Tab: ' + TABS.get(stem, stem.replace('-', ' ').capitalize())
            title = p.get('title') or calc.get(f) or heading(f); url = address(site, f)
            groups.setdefault(group_of(site, key, f, per_folder, cat, cats), []).append(row(key, url, title, note))
            found += f'<li role="option"><a href="{E(url)}"><span><b>{E(title)}</b><small>{E(area)} · {E(url)}</small></span></a></li>'
        front = next((f for f in files if os.path.relpath(f, site).replace(os.sep, '/') in (f'{key}/index.html', f'{key}.html', FRONT.get(key))), files[0])   # the section's own front page, or its first
        summary += (f'<tr><th scope="row"><span class="ds-table-name"><a href="{E(address(site, front))}">{E(area)}</a></span></th>'
                    f'<td class="ds-web-only">/{E(key)}/</td><td>{len(files)}</td></tr>')
        options += f'<option value="{E(key)}">{E(area)} ({len(files)})</option>'
        total += len(files)
        order = list(cats.values()) if key == 'calculators' else list(DOCS.values()) if key == 'docs' else []
        for g in sorted(groups, key=lambda g: (g != '', order.index(g) if g in order else len(order), g)):
            if groups[g]: lists += listing(key, f'{area}: {g}' if g else area, f'/{key}/', groups[g])
    n_sections = len(sections(site))
    docs = len(sections(site).get('docs', []))
    stats = ('<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--phone-3 ds-stats--web-3">'
             + stat('Total pages', f'{total}') + stat('Website pages', f'{total - docs}') + stat('Sections', f'{n_sections}') + '</dl>')
    search = ('<div class="ds-search" role="search"><i class="ds-icon ds-icon--search" aria-hidden="true"></i><input type="search" placeholder="Search pages by name or address" aria-label="Search pages" aria-controls="sr-pages" autocomplete="off">'
              '<button type="button" class="ds-icon-button" aria-label="Clear search"><i class="ds-icon ds-icon--close" aria-hidden="true"></i></button>'
              f'<ul class="ds-search-results" id="sr-pages" role="listbox" aria-label="Matching pages" data-ds-filter hidden>{found}<li data-ds-empty hidden>No pages found. Try part of the name or address.</li></ul></div>')
    by_section = ('<div class="ds-card ds-card--flush"><div class="ds-table ds-table--compact" role="region" aria-label="Pages in each section" tabindex="0"><table data-ds-rowlink><caption class="ds-sr-only">Each section with its address and number of pages</caption>'
                  '<thead><tr><th scope="col">Section</th><th scope="col" class="ds-web-only">Address</th><th scope="col">Pages</th></tr></thead>'
                  f'<tbody>{summary}<tr class="is-key"><th scope="row">Total</th><td class="ds-web-only"></td><td>{total}</td></tr></tbody></table></div></div>')
    pick = ('<div class="ds-field-control ds-field-control--select ds-field-control--chip"><select data-ds-chipfilter="#preview-list" autocomplete="off" aria-label="Filter pages by section">'
            f'<option value="all" selected>All sections ({total})</option>{options}</select></div>')
    foot_note = 'Preview' + (f' of commit {version}' if version else '') + '. Figures are estimates for the inputs entered, not advice. Investments in the securities market are subject to market risks.'
    doc = ('<!DOCTYPE html>\n<html lang="en-IN" data-theme="light">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">\n'
           f'<title>{E(cfg["title"])} | Indiabulls Securities</title>\n<meta name="robots" content="noindex, nofollow">\n'
           '<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">\n<meta name="theme-color" content="#131316" media="(prefers-color-scheme: dark)">\n'
           '<link rel="preload" href="/dist/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
           "<script>document.documentElement.classList.add('ds-js');try{var t=localStorage.getItem('ds-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>\n"
           '<link rel="stylesheet" href="/dist/design-system.css">\n</head>\n<body class="ds-page">\n<a class="ds-skip" href="#main">Skip to main content</a>\n'
           + head.split('</a>', 1)[1] + '\n<div class="ds-wrap"><div class="ds-layout ds-layout--full" style="--sp:var(--space-6)">\n<main id="main">\n'
           f'<section class="ds-section" id="top" aria-label="Preview"><div class="ds-price-block"><h1 class="ds-price-block-title">{E(cfg["title"])} <span>{E(cfg.get("subtitle", ""))}</span></h1><p class="ds-price-block-lead">{E(cfg["intro"])}</p></div></section>\n'
           f'<section class="ds-section" id="overview"><h2 class="ds-sr-only">Search and totals</h2>{search}{stats}</section>\n'
           f'<section class="ds-section" id="sections"><h2>Sections</h2>{by_section}</section>\n'
           f'<section class="ds-section" id="pages"><div class="ds-section-head"><h2>All pages</h2>{pick}</div>\n'
           f'<div id="preview-list">{lists}</div>\n<p class="ds-asof" data-ds-empty hidden>No pages match this filter.</p></section>\n'
           f'<p class="ds-asof">{E(foot_note)}</p>\n</main>\n</div></div>\n'
           f'{totop}\n<script src="/dist/design-system.js"></script>\n</body>\n</html>\n')
    return doc, missing
