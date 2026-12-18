"""The preview's home page: a dashboard of the pages chosen in preview.json, built only from design-system components.   (tools/make_site.py calls it)

It reuses the header and footer of a built page as they are, and prints: the page title block, four figures counted from the built site (stats tiles), a section bar, a filter
(chips) over the groups, each group's pages as cards, and a short "how to review" list (features). Nothing here is styled by hand: every class is the system's."""
import glob, gzip, html, json, os, re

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


def feature(icon, title, text): return f'<li><span class="ds-features-icon" aria-hidden="true"><i class="ds-icon ds-icon--{icon}"></i></span><div><h3>{E(title)}</h3><p>{E(text)}</p></div></li>'


def card(href, title, note, icon, external=False):
    ic = f'<span class="ds-features-icon" aria-hidden="true"><i class="ds-icon ds-icon--{icon}"></i></span>' if icon else ''
    return f'<a href="{E(href)}"{" rel=" + chr(34) + "noopener" + chr(34) if external else ""}>{ic}<div><h3>{E(title)}</h3><p>{E(note)}</p></div></a>'


def gz_kb(f): return f'{len(gzip.compress(open(f, "rb").read(), 9)) / 1024:.1f} KB'


def build(root, site, cfg, page_file, version):
    """Returns (html, missing): missing lists the addresses in preview.json that are not built."""
    tpl = open(os.path.join(site, 'pricing', 'index.html'), encoding='utf-8').read()    # a built page: its header and footer are the system's
    head = re.search(r'<a class="ds-skip".*?</header>', tpl, re.S).group(0)
    foot = re.search(r'<footer class="ds-footer">.*?</footer>', tpl, re.S).group(0)
    totop = re.search(r'<a class="ds-icon-button[^"]*ds-to-top".*?</a>', tpl, re.S).group(0)
    missing = []; chips = ''; secs = ''; shown = 0; repo = cfg['repo']; br = cfg['branch']
    for g in cfg['groups']:
        gid = re.sub(r'[^a-z0-9]+', '-', g['title'].lower()).strip('-'); li = ''
        pages = list(g.get('pages', []))
        if g.get('auto', '').startswith('/'): pages += auto_pages(site, g['auto'], g.get('icon', ''), g.get('page_note', ''))
        for p in pages:
            if not page_file(p['path']): missing.append(p['path']); continue
            li += f'<li data-filter="{gid}">{card(p["path"], p["title"], p.get("note", ""), p.get("icon"))}</li>'; shown += 1
        more = ''
        if g.get('auto') == 'calculators':   # every calculator, in the hub's groups: read from the built hub page, so a new calculator appears here without editing preview.json
            hub = open(os.path.join(site, 'calculators', 'index.html'), encoding='utf-8').read()
            for sid, title, blurb, items in re.findall(r'<section class="ds-section" id="(\w+)" data-ds-filter-group><h2>(.*?)</h2><p class="ds-prose">(.*?)</p><ul class="ds-calculator-grid">(.*?)</ul></section>', hub, re.S):
                items = re.sub(r'data-filter="\w+"', f'data-filter="{gid}"', items); shown += items.count('<li ')
                more += f'<h3>{title}</h3><p class="ds-prose">{blurb}</p><ul class="ds-calculator-grid">{items}</ul>'
        chips += f'<button type="button" aria-pressed="false" data-value="{gid}">{E(g["title"])}</button>'
        secs += f'<section class="ds-section" id="{gid}" data-ds-filter-group><h2>{E(g["title"])}</h2><p class="ds-prose">{E(g.get("note", ""))}</p><ul class="ds-calculator-grid">{li}</ul>{more}</section>\n'
    ds = ''
    for p in cfg['design_system']:
        if not page_file(p['path']): missing.append(p['path']); continue
        ds += f'<li>{card(p["path"], p["title"], p["note"], p.get("icon"))}</li>'
    pages_n = len([f for f in glob.glob(os.path.join(site, '**', '*.html'), recursive=True) if os.path.relpath(f, site) != 'index.html' and not os.path.relpath(f, site).startswith(('docs' + os.sep, 'dist' + os.sep))])   # the home page itself is not counted
    comps = len(glob.glob(os.path.join(root, 'components', '*', '*.css'))); pats = len(glob.glob(os.path.join(root, 'patterns', '*', '*.css')))
    stats = ('<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--phone-1 ds-stats--web-4">'
             + stat('Pages built', f'{pages_n}', 'in 7 page families')
             + stat('Calculators', f'{count(site, "calculators/*/index.html")}', 'and the hub that lists them')
             + stat('Gold and silver rates', f'{count(site, "gold-rates/**/*.html") + count(site, "silver-rates/**/*.html")}', 'pages: cities, states and India')
             + stat('Design system', f'{comps} components', f'and {pats} patterns, in light and dark')
             + '</dl>')
    dev_stats = ('<dl class="ds-stats ds-stats--tiles ds-stats--read ds-stats--phone-1 ds-stats--web-4">'
                 + stat('Stylesheet', gz_kb(os.path.join(site, 'dist', 'design-system.css')), 'gzipped, the whole system; budget 35 KB')
                 + stat('Script', gz_kb(os.path.join(site, 'dist', 'design-system.js')), 'gzipped, no framework')
                 + stat('Build', 'Python 3', 'no Node and no packages to install')
                 + stat('Branches', '3', 'main, develop and all-files (with the research folder)')
                 + '</dl>')
    dev = ''.join(f'<li>{card(h, t, n, i, True)}</li>' for h, t, n, i in [
        (repo, 'Repository', 'The code on GitHub. Sign-in needed: it is a private repository.', 'link'),
        (f'{repo}/blob/{br}/DEVELOPMENT.md', 'Development guide', 'Setup, folders, where to change what, the rules the build enforces and the pull request flow.', 'edit'),
        (f'{repo}/blob/{br}/vercel.json', 'Preview setup', 'How this preview is built: tools/make_site.py and vercel.json.', 'upload-file'),
        (f'{repo}/tree/{br}/src', 'Page generators', 'One script for each page family, the calculator engine and the wording.', 'tune')])
    todo = '<ul class="ds-features ds-features--web-2">' + ''.join(feature(x['icon'], x['title'], x['text']) for x in cfg['before_launch']) + '</ul>'
    roles = ''.join(f'<li>{card(h, t, n, i)}</li>' for h, t, n, i in [
        ('#find', 'I am reviewing the pages', f'All {shown} pages, grouped by area, with a filter.', 'visibility'),
        ('#design-system', 'I design or test', 'Components, patterns, tokens and the rules.', 'tune'),
        ('#developers', 'I build or run it', 'Repository, setup guide and the build.', 'link'),
        ('#before-launch', 'What is left before launch', 'Live data, figures to verify and what is not built.', 'info')])
    links = ''.join(f'<a href="#{i}">{E(t)}</a>' for i, t in [('find', 'Review the pages'), ('design-system', 'Design system'), ('developers', 'For developers'), ('before-launch', 'Before launch')])
    bar = ('<div class="ds-secbar ds-secbar--plain" data-ds-watch="#find"><div class="ds-wrap ds-secbar-in"><div class="ds-secbar-id" aria-hidden="true"><b>Preview</b></div>'
           '<button class="ds-secbar-arrow" type="button" hidden data-dir="-1" aria-label="Scroll sections left"><i class="ds-icon ds-icon--chevron-left" aria-hidden="true"></i></button>'
           f'<nav class="ds-secbar-list" aria-label="Sections of this page">{links}</nav>'
           '<button class="ds-secbar-arrow" type="button" hidden data-dir="1" aria-label="Scroll sections right"><i class="ds-icon ds-icon--chevron-right" aria-hidden="true"></i></button></div></div>')
    foot_note = 'Preview' + (f' of commit {version}' if version else '') + '. Figures are estimates for the inputs entered, not advice. Investments in the securities market are subject to market risks.'
    doc = ('<!DOCTYPE html>\n<html lang="en-IN" data-theme="light">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">\n'
           f'<title>{E(cfg["title"])} | Indiabulls Securities</title>\n<meta name="robots" content="noindex, nofollow">\n'
           '<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">\n<meta name="theme-color" content="#131316" media="(prefers-color-scheme: dark)">\n'
           '<link rel="preload" href="/dist/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
           "<script>document.documentElement.classList.add('ds-js');try{var t=localStorage.getItem('ds-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>\n"
           '<link rel="stylesheet" href="/dist/design-system.css">\n</head>\n<body class="ds-page">\n<a class="ds-skip" href="#main">Skip to main content</a>\n'
           + head.split('</a>', 1)[1] + '\n<div class="ds-wrap"><div class="ds-layout ds-layout--full ds-layout--spacious">\n<main id="main">\n'
           f'<section id="top" aria-label="Preview"><div class="ds-price-block"><h1 class="ds-price-block-title">{E(cfg["title"])} <span>{E(cfg.get("subtitle", ""))}</span></h1><p class="ds-price-block-lead">{E(cfg["intro"])}</p></div></section>\n'
           f'<section class="ds-section" id="start"><h2 class="ds-sr-only">Where to start</h2><ul class="ds-calculator-grid">{roles}</ul></section>\n'
           f'<section class="ds-section" id="overview"><h2 class="ds-sr-only">Overview</h2>{stats}</section>\n{bar}\n'
           f'<section class="ds-section" id="find"><h2>Review the pages</h2><p class="ds-prose">Every page built so far. Pick an area, or show all.</p><div class="ds-chips" data-ds-chipfilter="#preview-list" role="group" aria-label="Filter pages by area"><button type="button" aria-pressed="true" data-value="all">All {shown}</button>{chips}</div></section>\n'
           f'<div id="preview-list">{secs}</div>\n<p class="ds-asof" data-ds-empty hidden>No pages match this filter.</p>\n'
           f'<section class="ds-section" id="design-system"><h2>Design system</h2><p class="ds-prose">For designers and testers: the components, patterns and rules every page is built from.</p><ul class="ds-calculator-grid">{ds}</ul></section>\n'
           f'<section class="ds-section" id="developers"><h2>For developers</h2><p class="ds-prose">The code, how to run it and what it weighs.</p>{dev_stats}<ul class="ds-calculator-grid">{dev}</ul></section>\n'
           f'<section class="ds-section" id="before-launch"><h2>Before launch</h2><p class="ds-prose">What this preview does not yet have, so nobody mistakes it for the finished site.</p>{todo}</section>\n'
           f'<p class="ds-asof">{E(foot_note)}</p>\n</main>\n</div></div>\n'
           f'{foot}\n{totop}\n<script src="/dist/design-system.js"></script>\n</body>\n</html>\n')
    return doc, missing
