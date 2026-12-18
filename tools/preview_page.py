"""The preview's home page: a dashboard of the pages chosen in preview.json, built only from design-system components.   (tools/make_site.py calls it)

It reuses the header and footer of a built page as they are, and prints: the page title block, four figures counted from the built site (stats tiles), and one table of every page
(name, area, address, an Open button) that sorts by name, area or address and filters by area (chips). Nothing here is styled by hand: every class is the system's."""
import glob, html, os, re

E = html.escape


TABS = {'fno': 'Futures and options'}


def heading(f):
    """A page's h1 as plain text, without the date in brackets some carry."""
    h = re.search(r'<h1[^>]*>(.*?)</h1>', open(f, encoding='utf-8').read(), re.S)
    return re.sub(r'\s*\(\d{1,2} \w+ \d{4}\)$', '', html.unescape(re.sub(r'<[^>]+>', '', h.group(1))).strip()) if h else os.path.basename(os.path.dirname(f))


def auto_pages(site, prefix, icon, page_note):
    """Every built page under an address, as cards: the folder's own page first, then each place (the one with most tabs first), a place's overview before its tabs."""
    base = os.path.join(site, prefix.strip('/')); folders = {}
    for f in glob.glob(os.path.join(base, '**', '*.html'), recursive=True): folders.setdefault(os.path.dirname(f), []).append(f)
    out = []
    for d in sorted(folders, key=lambda d: (d != base, -len(folders[d]), d)):
        files = sorted(folders[d], key=lambda f: (os.path.basename(f) != 'index.html', f))
        for f in files:
            rel = '/' + os.path.relpath(f, site).replace(os.sep, '/'); stem = os.path.basename(f)[:-5]
            url = rel[:-len('index.html')] if stem == 'index' else rel   # a folder's own page at its folder address (with the slash), a tab as its file: the pages' tab links are relative files
            note = page_note if len(files) == 1 else (f'Overview, with {len(files) - 1} tabs' if stem == 'index' else 'Tab: ' + TABS.get(stem, stem.replace('-', ' ').capitalize()))
            out.append(dict(path=url or '/', title=heading(f), note=note, icon=icon))
    return out


def count(site, pattern): return len(glob.glob(os.path.join(site, pattern), recursive=True))


def stat(label, value, note): return f'<div class="ds-stat"><dt>{E(label)}</dt><dd><span>{value}</span><small>{E(note)}</small></dd></div>'


def row(gid, area, path, title, note):
    """One table row: the name (a real link: the whole row opens it), the area, the address and an Open button."""
    return (f'<tr data-filter="{gid}" data-n="{E(title)}" data-a="{E(area)}" data-u="{E(path)}"><td><span class="ds-table-name"><span><a class="ds-link" href="{E(path)}">{E(title)}</a>'
            f'<small>{E(note)}</small></span></span></td><td>{E(area)}</td><td>{E(path)}</td>'
            f'<td><a class="ds-button ds-button--secondary ds-button--sm" href="{E(path)}" aria-label="Open {E(title)}">Open</a></td></tr>')


def build(root, site, cfg, page_file, version):
    """Returns (html, missing): missing lists the addresses in preview.json that are not built."""
    tpl = open(os.path.join(site, 'pricing', 'index.html'), encoding='utf-8').read()    # a built page: its header and footer are the system's
    head = re.search(r'<a class="ds-skip".*?</header>', tpl, re.S).group(0)
    foot = re.search(r'<footer class="ds-footer">.*?</footer>', tpl, re.S).group(0)
    totop = re.search(r'<a class="ds-icon-button[^"]*ds-to-top".*?</a>', tpl, re.S).group(0)
    missing = []; chips = ''; rows = ''; shown = 0
    hub = open(os.path.join(site, 'calculators', 'index.html'), encoding='utf-8').read()
    info = {}   # a calculator's address -> (its name, what it does) as the hub's cards say it: the page's own h1 is the long search title
    for h, name, blurb in re.findall(r'<li data-filter="\w+"><a href="([^"]+)">.*?<h3>(.*?)</h3><p>(.*?)</p></div></a></li>', hub, re.S): info[h.rstrip('/')] = (html.unescape(name), html.unescape(blurb))
    for g in cfg['groups'] + [dict(title='Design system', pages=cfg['design_system'])]:
        gid = re.sub(r'[^a-z0-9]+', '-', g['title'].lower()).strip('-'); n = 0
        pages = list(g.get('pages', []))
        if g.get('auto', '').startswith('/'): pages += auto_pages(site, g['auto'], '', g.get('page_note', ''))
        if g.get('auto') == 'calculators':   # every calculator, read from the built site, so a new one appears here without editing preview.json
            for f in sorted(glob.glob(os.path.join(site, 'calculators', '*', 'index.html'))):
                path = '/calculators/' + os.path.basename(os.path.dirname(f)) + '/'
                name, blurb = info.get(path.rstrip('/'), (heading(f), 'Calculator')); pages.append(dict(path=path, title=name, note=blurb))
        for p in pages:
            if not page_file(p['path']): missing.append(p['path']); continue
            rows += row(gid, g['title'], p['path'], p['title'], p.get('note', '')); n += 1
        shown += n
        chips += f'<button type="button" aria-pressed="false" data-value="{gid}">{E(g["title"])} <small>{n}</small></button>'
    pages_n = len([f for f in glob.glob(os.path.join(site, '**', '*.html'), recursive=True) if os.path.relpath(f, site) != 'index.html' and not os.path.relpath(f, site).startswith(('docs' + os.sep, 'dist' + os.sep))])   # the home page itself is not counted
    stats = ('<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--phone-1 ds-stats--web-4">'
             + stat('Pages built', f'{pages_n}', 'in 7 page families')
             + stat('Calculators', f'{count(site, "calculators/*/index.html")}', 'and the hub that lists them')
             + stat('Gold and silver rates', f'{count(site, "gold-rates/**/*.html") + count(site, "silver-rates/**/*.html")}', 'pages: cities, states and India')
             + stat('Stocks and indices', f'{count(site, "stock/**/*.html") + count(site, "indices/**/*.html")}', 'one stock with five tabs, four indices')
             + '</dl>')
    table = ('<div class="ds-card ds-card--flush"><div class="ds-table ds-table--text" role="region" aria-label="Every page in this preview" tabindex="0"><table data-ds-sort data-ds-rowlink><caption class="ds-sr-only">Every page in this preview, with its area and address</caption>'
             '<thead><tr><th scope="col" aria-sort="none"><button type="button" data-key="n">Page</button></th><th scope="col" aria-sort="none"><button type="button" data-key="a">Area</button></th>'
             '<th scope="col" aria-sort="none"><button type="button" data-key="u">Address</button></th><th scope="col"><span class="ds-sr-only">Open</span></th></tr></thead>'
             f'<tbody>{rows}</tbody></table></div></div>')
    foot_note = 'Preview' + (f' of commit {version}' if version else '') + '. Figures are estimates for the inputs entered, not advice. Investments in the securities market are subject to market risks.'
    doc = ('<!DOCTYPE html>\n<html lang="en-IN" data-theme="light">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">\n'
           f'<title>{E(cfg["title"])} | Indiabulls Securities</title>\n<meta name="robots" content="noindex, nofollow">\n'
           '<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">\n<meta name="theme-color" content="#131316" media="(prefers-color-scheme: dark)">\n'
           '<link rel="preload" href="/dist/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
           "<script>document.documentElement.classList.add('ds-js');try{var t=localStorage.getItem('ds-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>\n"
           '<link rel="stylesheet" href="/dist/design-system.css">\n</head>\n<body class="ds-page">\n<a class="ds-skip" href="#main">Skip to main content</a>\n'
           + head.split('</a>', 1)[1] + '\n<div class="ds-wrap"><div class="ds-layout ds-layout--full ds-layout--spacious">\n<main id="main">\n'
           f'<section id="top" aria-label="Preview"><div class="ds-price-block"><h1 class="ds-price-block-title">{E(cfg["title"])} <span>{E(cfg.get("subtitle", ""))}</span></h1><p class="ds-price-block-lead">{E(cfg["intro"])}</p></div></section>\n'
           f'<section class="ds-section" id="overview"><h2 class="ds-sr-only">Overview</h2>{stats}</section>\n'
           f'<section class="ds-section" id="pages"><h2>All pages</h2><div class="ds-chips" data-ds-chipfilter="#preview-list" role="group" aria-label="Filter pages by area"><button type="button" aria-pressed="true" data-value="all">All <small>{shown}</small></button>{chips}</div>\n'
           f'<div id="preview-list">{table}</div>\n<p class="ds-asof" data-ds-empty hidden>No pages match this filter.</p></section>\n'
           f'<p class="ds-asof">{E(foot_note)}</p>\n</main>\n</div></div>\n'
           f'{foot}\n{totop}\n<script src="/dist/design-system.js"></script>\n</body>\n</html>\n')
    return doc, missing
