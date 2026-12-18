#!/usr/bin/env python3
"""The folder a static host serves.   python3 tools/make_site.py   (Vercel runs it: see vercel.json)

Writes site/ from the built pages and the design system: every page folder of pages/ at the root (site/calculators/..., site/gold-rates/...) and dist/ as site/dist.
A page links to its CSS and script with a path that climbs out of its folder and enters dist/ (../../../dist/design-system.css); on a site whose root holds the page
folders and dist/, that path lands on /dist whatever the depth, so no page needs rewriting. A landing page lists the pages chosen in preview.json for a reviewer. The check at the end
opens every page's relative file links: a missing file under dist/ fails the build; a link to a page that was not built (the gold and silver pages are written for a sample of
places, so a city outside it links to tabs that do not exist) is listed as a warning. Root links (/blog, /mf) point at other parts of the live site and are only counted.
This copies the pages as they are in the repository: run python3 build.py (or --no-audit) first when the sources changed."""
import glob, html, json, os, posixpath, re, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES, DIST, SITE = (os.path.join(ROOT, d) for d in ('pages', 'dist', 'site'))

def page_file(path):
    """The built file for an address (/calculators/sip-calculator is site/calculators/sip-calculator/index.html), or None."""
    for f in (os.path.join(SITE, path.strip('/'), 'index.html'), os.path.join(SITE, path.strip('/') + '.html')):
        if os.path.isfile(f): return f


def landing():
    """The page a reviewer opens first: the pages listed in preview.json, in its groups and order. Edit that file to change what the preview shows; an address that is not built fails the build.
    Every built page is still served (the pages link to each other), the list only says where to start."""
    cfg = json.load(open(os.path.join(ROOT, 'preview.json'), encoding='utf-8')); gone = []; secs = ''
    for g in cfg['groups']:
        li = ''
        for p in g['pages']:
            if not page_file(p['path']): gone.append(p['path']); continue
            icon = f'<span class="ds-features-icon" aria-hidden="true"><i class="ds-icon ds-icon--{p["icon"]}"></i></span>' if p.get('icon') else ''
            li += f'<li><a href="{html.escape(p["path"])}">{icon}<div><h3>{html.escape(p["title"])}</h3><p>{html.escape(p.get("note", ""))}</p></div></a></li>'
        secs += f'<section class="ds-section"><h2>{html.escape(g["title"])}</h2><p class="ds-prose">{html.escape(g.get("note", ""))}</p><ul class="ds-calculator-grid">{li}</ul></section>\n'
    if gone: sys.exit('preview.json lists pages that are not built:\n  ' + '\n  '.join(gone))
    ver = os.environ.get('VERCEL_GIT_COMMIT_SHA', '')[:7]
    foot = 'Preview' + (f' of commit {ver}' if ver else '') + '. Figures are estimates for the inputs entered, not advice. Investments in the securities market are subject to market risks.'
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">'
            f'<title>{html.escape(cfg["title"])}</title><link rel="stylesheet" href="/dist/design-system.css"></head><body class="ds-page"><div class="ds-wrap"><div class="ds-layout ds-layout--full ds-layout--spacious"><main id="main">'
            f'<section id="top"><div class="ds-price-block"><h1 class="ds-price-block-title">{html.escape(cfg["title"])}</h1><p class="ds-price-block-lead">{html.escape(cfg["intro"])}</p></div></section>\n'
            f'{secs}<p class="ds-asof">{html.escape(foot)}</p></main></div></div></body></html>')


def check():
    """Every relative href and src in every page must name a file that exists in site/ (a path above the root stops at the root, as a browser does)."""
    bad = []; roots = 0; n = 0
    for f in glob.glob(os.path.join(SITE, '**', '*.html'), recursive=True):
        rel = '/' + os.path.relpath(f, SITE).replace(os.sep, '/'); here = posixpath.dirname(rel); n += 1
        for u in re.findall(r'(?:href|src)="([^"#?]+)', open(f, encoding='utf-8').read()):
            if re.match(r'(?:[a-z]+:|//|data:|mailto:|tel:)', u): continue
            if u.startswith('/'): roots += 1; continue
            p = posixpath.normpath(posixpath.join(here, u))
            p = '/' + p.lstrip('./') if p.startswith('..') else p
            if not (os.path.isfile(SITE + p) or os.path.isfile(SITE + p.rstrip('/') + '/index.html') or os.path.isfile(SITE + p + '.html')): bad.append(f'{rel}: {u}')
    return n, roots, bad


def main():
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(PAGES, SITE, ignore=shutil.ignore_patterns('*.py', '*.txt', '*.json', '.DS_Store'))
    shutil.copytree(DIST, os.path.join(SITE, 'dist'))
    open(os.path.join(SITE, 'index.html'), 'w', encoding='utf-8').write(landing())
    n, roots, bad = check()
    print(f'site/: {n} pages, dist/ and a landing page; {roots:,} root links point at other parts of the live site')
    gone = sorted(set(b for b in bad if b.endswith(tuple(['.css', '.js', '.png', '.woff2', '.woff', '.svg'])) or '/dist/' in b))
    if gone: sys.exit('files that do not exist:\n  ' + '\n  '.join(gone[:20]))
    if bad: print(f'warning: {len(set(bad))} links go to pages that were not built, from {len(set(b.split(": ")[0] for b in bad))} pages (first: {sorted(set(bad))[0]})')


if __name__ == '__main__':
    main()
