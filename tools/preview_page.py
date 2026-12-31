"""The preview's home page: a dashboard of every page in the built site, built only from design-system components.   (tools/make_site.py calls it)

Nothing has to be listed by hand: every .html file of site/ is read and grouped by the first part of its address (/ipo/..., /gold-rates/...), so a new page or a new
section appears on the next build. preview.json only gives nicer names: a page listed there keeps its title and note. The page reuses the header of a built page, and prints
the title block with the total, a search of every page, and three tabs shown one at a time: the built website pages (one row per section, closed until opened, with chips for
existing or new and a menu for the order), the list of pages still wanted, and the design system's pages.
Two files beside preview.json add what the built pages cannot tell: live_pages.json lists our addresses that the current website already has (the rest count as new), and
page_plan.tsv is the list of pages still wanted, shown under the built ones.
Nothing here is styled by hand: every class is the system's."""
import csv, glob, html, json, os, re

E = html.escape


TABS = {'fno': 'Futures and options'}
# a section's name by its first path part; a section not named here is named from the path, so it still shows
NAMES = {'calculators': 'Calculators', 'docs': 'Design system', 'gold-rates': 'Gold rates', 'silver-rates': 'Silver rates', 'indices': 'Indices', 'ipo': 'IPO', 'market-movers': 'Market lists',
         'mutual-funds': 'Mutual funds', 'open-demat-account': 'Open Demat Account', 'pricing': 'Pricing', 'stock': 'Stocks'}
FIRST = ['open-demat-account', 'pricing', 'stock', 'indices', 'market-movers', 'ipo', 'mutual-funds', 'calculators', 'gold-rates', 'silver-rates']   # reading order; others follow, the design system last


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


KINDS = {'existing': 'Existing', 'new': 'New'}
# a page of page_plan.tsv that is built here: its priority number in the list -> our address
BUILT = {'2': '/mutual-funds/debt-funds/', '280': '/mutual-funds/debt-funds/liquid-funds/', '273': '/mutual-funds/index-funds/', '3': '/mutual-funds/sbi-psu-direct-plan-growth/', '45': '/market-movers/top-gainers/', '46': '/market-movers/top-losers/', '47': '/market-movers/most-traded/',
         '48': '/market-movers/52-week-high/', '127': '/indices/'}
# the mutual fund category pages (src/mf_content.py)
BUILT.update({
    '274': '/mutual-funds/equity-funds/elss-funds/',
    '275': '/mutual-funds/equity-funds/small-cap-funds/',
    '276': '/mutual-funds/equity-funds/mid-cap-funds/',
    '278': '/mutual-funds/equity-funds/large-cap-funds/',
    '279': '/mutual-funds/hybrid-funds/arbitrage-funds/',
    '281': '/mutual-funds/equity-funds/multi-cap-funds/',
    '282': '/mutual-funds/hybrid-funds/dynamic-asset-allocation-funds/',
    '283': '/mutual-funds/equity-funds/',
    '284': '/mutual-funds/etfs-funds/',
    '285': '/mutual-funds/hybrid-funds/multi-asset-allocation-funds/',
    '286': '/mutual-funds/debt-funds/gilt-funds/',
    '287': '/mutual-funds/equity-funds/contra-funds/',
    '288': '/mutual-funds/equity-funds/thematic-funds/',
    '289': '/mutual-funds/hybrid-funds/',
    '290': '/mutual-funds/debt-funds/banking-and-psu-funds/',
    '291': '/mutual-funds/debt-funds/overnight-funds/',
    '292': '/mutual-funds/childrens-funds/',
    '293': '/mutual-funds/equity-funds/large-and-midcap-funds/',
    '294': '/mutual-funds/hybrid-funds/aggressive-funds/',
    '295': '/mutual-funds/equity-funds/dividend-yield-funds/',
    '296': '/mutual-funds/equity-funds/value-funds/',
    '297': '/mutual-funds/debt-funds/ultra-short-term-funds/',
    '298': '/mutual-funds/hybrid-funds/conservative-funds/',
    '299': '/mutual-funds/debt-funds/corporate-bond-funds/',
    '300': '/mutual-funds/debt-funds/credit-risk-funds/',
    '301': '/mutual-funds/equity-funds/flexi-cap-funds/',
    '302': '/mutual-funds/equity-funds/focused-funds/',
    '303': '/mutual-funds/debt-funds/dynamic-funds/',
    '304': '/mutual-funds/retirement-funds/',
    '305': '/mutual-funds/debt-funds/low-duration-funds/',
    '306': '/mutual-funds/hybrid-funds/equity-savings-funds/',
    '307': '/mutual-funds/equity-funds/sectoral-funds/',
    '308': '/mutual-funds/debt-funds/money-market-funds/',
    '309': '/mutual-funds/fund-of-funds/',
    '310': '/mutual-funds/debt-funds/medium-duration-funds/',
    '311': '/mutual-funds/debt-funds/floater-funds/',
    '312': '/mutual-funds/passive-elss-funds/',
    '313': '/mutual-funds/debt-funds/gilt-fund-with-10-year-constant-duration/',
    '314': '/mutual-funds/debt-funds/long-duration-funds/'})
PLAN_GROUPS = ['High and medium search traffic', 'Low search volume', 'Trust, brand and platform', 'Mutual fund category pages']


def th(key, label, web=False):
    cls = ' class="ds-web-only"' if web else ''
    return f'<th scope="col" aria-sort="none"{cls}><button type="button" data-key="{key}">{label}</button></th>'


def row(path, title, note, kind):
    """One table row: the name (a real link: the whole row opens it), existing or new, and the address (web only). A note sits under the name only where the name alone does not tell pages apart (a place's tabs)."""
    sub = f'<small>{E(note)}</small>' if note else ''
    status = KINDS.get(kind, '')
    return (f'<tr data-filter="{kind or "docs"}" data-n="{E(title)}" data-s="{status}" data-u="{E(path)}"><td><span class="ds-table-name"><span><a class="ds-link" href="{E(path)}">{E(title)}</a>{sub}</span></span></td>'
            f'<td>{status or "—"}</td><td class="ds-web-only">{E(path)}</td></tr>')


def fold(label, line, head, rows, attrs=''):
    """A closed row with a name and a line under it, which opens its table. It hides when the chips leave it no row."""
    return (f'<details class="ds-accordion ds-accordion--row" data-ds-filter-group{attrs}><summary><span>{E(label)}<small>{E(line)}</small></span></summary><div class="ds-accordion-body">'
            f'<div class="ds-table ds-table--text ds-table--compact" role="region" aria-label="{E(label)}" tabindex="0"><table data-ds-sort data-ds-rowlink><caption class="ds-sr-only">{E(label)}</caption>'
            f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div></div></details>')


def count(n): return f'{n} page' + ('' if n == 1 else 's')


def chips(label, items, attrs=''):
    """items: [(value, text)]; the first is pressed."""
    return (f'<div class="ds-chips" role="group" aria-label="{label}"{attrs}>' +
            ''.join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" data-value="{v}">{x}</button>' for i, (v, x) in enumerate(items)) + '</div>')


def tiles(items):
    return '<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--phone-3 ds-stats--web-3">' + ''.join(stat(a, b) for a, b in items) + '</dl>'


def head_row(title, control=''):
    return f'<div class="ds-section-head"><h2>{title}</h2>{control}</div>'


def plan(root, site_address):
    """The wanted pages of page_plan.tsv as (how many, panel html), or (0, ''). Only the name and whether it is new are shown, not the list's search notes."""
    f = os.path.join(root, 'page_plan.tsv')
    if not os.path.isfile(f): return 0, ''
    groups = {g: [] for g in PLAN_GROUPS}; n = {'existing': 0, 'new': 0}; built = 0; total = 0
    for r in list(csv.reader(open(f, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))[1:]:
        number, name, category, status, _, url, bucket = (r + [''] * 7)[:7]
        url = url if url.startswith('https://') else next((c for c in r if c.startswith('https://')), '')   # two rows have their columns one place out
        kind = 'new' if status.startswith('Missing') else 'existing'
        group = 'Mutual fund category pages' if category == 'Mutual Fund' else (PLAN_GROUPS[0] if bucket.startswith('High') else PLAN_GROUPS[1] if bucket.startswith('Low Search') else PLAN_GROUPS[2])
        ours = BUILT.get(number)
        if ours and ours in site_address: link = f'<a class="ds-link" href="{E(ours)}">{E(name)}</a>'; note = 'Built in this preview'; built += 1
        elif url: link = f'<a class="ds-link" href="{E(url)}" rel="noopener">{E(name)}</a>'; note = 'Opens the current website'
        else: link = E(name); note = ''
        small = f'<small>{note}</small>' if note else ''
        groups[group].append(f'<tr data-filter="{kind}" data-p="{int(number)}" data-n="{E(name)}" data-s="{KINDS[kind]}"><td>{number}</td><td><span class="ds-table-name"><span>{link}{small}</span></span></td><td>{KINDS[kind]}</td></tr>')
        n[kind] += 1; total += 1
    head = th('p', 'Priority') + th('n', 'Page') + th('s', 'Status')
    folds = ''
    for g, rows in groups.items():
        old = sum('data-filter="existing"' in x for x in rows)
        if rows: folds += fold(g, f'{count(len(rows))} · {old} existing, {len(rows) - old} new', head, rows)
    pick = chips('Show pages in the list', [('all', f'All ({total})'), ('existing', f'Existing ({n["existing"]})'), ('new', f'New ({n["new"]})')], ' data-ds-chipfilter="#plan-list"')
    return total, (tiles([('In your list', total), ('Built so far', built), ('Left to build', total - built)]) + head_row('Pages by priority') + pick +
                   f'<div class="ds-card ds-card--flush" id="plan-list">{folds}</div>')


# the order of the section rows: the menu #sec-sort moves them (the system has no hook for reordering folds; a table's own headings sort its rows)
ORDER_JS = ('<script>document.addEventListener("change",function(e){if(e.target.id!=="sec-sort")return;var v=e.target.value,box=document.getElementById("built-list");'
            '[].slice.call(box.children).sort(function(a,b){var i=a.dataset.i-b.dataset.i;return v==="size"?(b.dataset.c-a.dataset.c)||i:v==="name"?a.dataset.name.localeCompare(b.dataset.name):i})'
            '.forEach(function(d){box.appendChild(d)})})</script>\n')


def build(root, site, cfg, page_file, version):
    """Returns (html, missing): missing lists the addresses in preview.json that are not built."""
    tpl = open(os.path.join(site, 'pricing', 'index.html'), encoding='utf-8').read()    # a built page: its header and footer are the system's
    head = re.search(r'<a class="ds-skip".*?</header>', tpl, re.S).group(0)
    totop = re.search(r'<a class="ds-icon-button[^"]*ds-to-top".*?</a>', tpl, re.S).group(0)
    named = [p for g in cfg['groups'] for p in g.get('pages', [])] + cfg['design_system']
    missing = [p['path'] for p in named if not page_file(p['path'])]
    given = {page_file(p['path']): p for p in named if page_file(p['path'])}
    hub = os.path.join(site, 'calculators', 'index.html')   # a calculator's name as the hub's card says it: the page's own h1 is the long search title
    cards = re.findall(r'<li data-filter="\w+"><a href="([^"]+)">.*?<h3>(.*?)</h3>', open(hub, encoding='utf-8').read(), re.S)
    calc = {page_file(h): html.unescape(n) for h, n in cards if page_file(h)}
    live_file = os.path.join(root, 'live_pages.json')
    live = set(json.load(open(live_file, encoding='utf-8'))['existing']) if os.path.isfile(live_file) else None
    folds = ''; found = ''; total = 0; docs = 0; sections_built = 0; doc_rows = []; kinds = {'existing': 0, 'new': 0}; addresses = set()
    every = sections(site)
    for i, (key, files) in enumerate(every.items()):
        area = NAMES.get(key, key.replace('-', ' ').capitalize())
        per_folder = {}
        for f in files: per_folder[os.path.dirname(f)] = per_folder.get(os.path.dirname(f), 0) + 1
        rows = []; here = {'existing': 0, 'new': 0}
        for f in files:
            p = given.get(f, {}); stem = os.path.basename(f)[:-5]
            note = p.get('note', '') if f in given else ''
            if not note and key != 'docs' and per_folder[os.path.dirname(f)] > 1 and stem != 'index': note = 'Tab: ' + TABS.get(stem, stem.replace('-', ' ').capitalize())
            title = p.get('title') or calc.get(f) or heading(f); url = address(site, f)
            if key == 'docs': title = title[:1].upper() + title[1:]
            kind = '' if key == 'docs' or live is None else 'existing' if url in live else 'new'
            if kind: here[kind] += 1; kinds[kind] += 1
            addresses.add(url); rows.append(row(url, title, note, kind))
            found += f'<li role="option"><a href="{E(url)}"><span><b>{E(title)}</b><small>{E(area)} · {E(url)}</small></span></a></li>'
        split = f' · {here["existing"]} existing, {here["new"]} new' if here["existing"] + here["new"] else ''
        total += len(files)
        if key == 'docs': docs = len(files); doc_rows = rows; continue
        sections_built += 1
        folds += fold(area, f'{count(len(rows))}{split} · /{key}/', th('n', 'Page') + th('s', 'Status') + th('u', 'Address', web=True), rows,
                      f' data-i="{i}" data-c="{len(rows)}" data-name="{E(area)}"')
    search = ('<div class="ds-search" role="search"><i class="ds-icon ds-icon--search" aria-hidden="true"></i><input type="search" placeholder="Search pages by name or address" aria-label="Search pages" aria-controls="sr-pages" autocomplete="off">'
              '<button type="button" class="ds-icon-button" aria-label="Clear search"><i class="ds-icon ds-icon--close" aria-hidden="true"></i></button>'
              f'<ul class="ds-search-results" id="sr-pages" role="listbox" aria-label="Matching pages" data-ds-filter hidden>{found}<li data-ds-empty hidden>No pages found. Try part of the name or address.</li></ul></div>')
    site_pages = total - docs
    numbers = [('Website pages', site_pages)] + ([('Existing pages', kinds["existing"]), ('New pages', kinds["new"])] if live is not None else [('Sections', sections_built), ('Design system', docs)])
    show = chips('Show pages', [('all', f'All ({site_pages})'), ('existing', f'Existing ({kinds["existing"]})'), ('new', f'New ({kinds["new"]})')], ' data-ds-chipfilter="#built-list"') if live is not None else ''
    order = ('<div class="ds-field-control ds-field-control--select ds-field-control--chip"><select id="sec-sort" autocomplete="off" aria-label="Order the sections">'
             '<option value="menu" selected>Menu order</option><option value="size">Most pages</option><option value="name">A to Z</option></select></div>')
    built_panel = tiles(numbers) + head_row('Pages by section', order) + show + f'<div class="ds-card ds-card--flush" id="built-list">{folds}</div>'
    listed, plan_panel = plan(root, addresses)
    doc_table = (head_row('Design system') + '<div class="ds-card ds-card--flush" data-ds-more="12"><div class="ds-table ds-table--text ds-table--compact" role="region" aria-label="Design system pages" tabindex="0">'
                 '<table data-ds-sort data-ds-rowlink><caption class="ds-sr-only">Design system pages</caption><thead><tr>' + th('n', 'Page') + th('u', 'Address', web=True) +
                 '</tr></thead><tbody>' + ''.join(re.sub(r'<td>—</td>', '', r) for r in doc_rows) + '</tbody></table></div><button class="ds-card-foot" type="button" data-ds-more-btn>See more</button></div>')
    panels = [p for p in [('built', f'Built ({site_pages})', built_panel), ('plan', f'Your list ({listed})', plan_panel), ('system', f'Design ({docs})', doc_table)] if p[2] and (p[0] != 'plan' or listed)]
    off = ('', ' tabindex="-1"')
    bar = ('<div class="ds-tabs" role="tablist" aria-label="Views">' + ''.join(
        f'<button type="button" role="tab" id="tab-{k}" aria-controls="view-{k}" aria-selected="{"true" if i == 0 else "false"}"{off[i > 0]}>{x}</button>' for i, (k, x, _) in enumerate(panels)) + '</div>')
    views = ''.join(f'<section class="ds-section" id="view-{k}" role="tabpanel" aria-labelledby="tab-{k}" data-hash="{k}"{"" if i == 0 else " hidden"}>{body}</section>\n' for i, (k, _, body) in enumerate(panels))
    lead = f'{total} pages in all: {site_pages} website pages and {docs} design system pages. Search for one, or browse by view.'
    foot_note = 'Preview' + (f' of commit {version}' if version else '') + '. Figures are estimates for the inputs entered, not advice. Investments in the securities market are subject to market risks.'
    doc = ('<!DOCTYPE html>\n<html lang="en-IN" data-theme="light">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">\n'
           f'<title>{E(cfg["title"])} | Indiabulls Securities</title>\n<meta name="robots" content="noindex, nofollow">\n'
           '<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">\n<meta name="theme-color" content="#131316" media="(prefers-color-scheme: dark)">\n'
           '<link rel="preload" href="/dist/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
           "<script>document.documentElement.classList.add('ds-js');try{var t=localStorage.getItem('ds-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>\n"
           '<link rel="stylesheet" href="/dist/design-system.css">\n</head>\n<body class="ds-page">\n<a class="ds-skip" href="#main">Skip to main content</a>\n'
           + head.split('</a>', 1)[1] + '\n<div class="ds-wrap"><div class="ds-layout ds-layout--full" style="--sp:var(--space-6)">\n<main id="main">\n'
           f'<section class="ds-section" id="top" aria-label="Preview"><div class="ds-price-block"><h1 class="ds-price-block-title">{E(cfg["title"])} <span>{E(cfg.get("subtitle", ""))}</span></h1><p class="ds-price-block-lead">{E(lead)}</p></div></section>\n'
           f'<section class="ds-section" id="overview"><h2 class="ds-sr-only">Search</h2>{search}{bar}</section>\n'
           f'{views}'
           f'<p class="ds-asof">{E(foot_note)}</p>\n</main>\n</div></div>\n'
           f'{totop}\n<script src="/dist/design-system.js"></script>\n{ORDER_JS}</body>\n</html>\n')
    return doc, missing
