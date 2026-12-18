#!/usr/bin/env python3
"""The folder a static host serves.   python3 tools/make_site.py   (Vercel runs it: see vercel.json)

Writes site/ from the built pages and the design system: every page folder of pages/ at the root (site/calculators/..., site/gold-rates/...) and dist/ as site/dist.
A page links to its CSS and script with a path that climbs out of its folder and enters dist/ (../../../dist/design-system.css); on a site whose root holds the page
folders and dist/, that path lands on /dist whatever the depth, so no page needs rewriting. A landing page lists the families for a reviewer. The check at the end
opens every page's relative file links: a missing file under dist/ fails the build; a link to a page that was not built (the gold and silver pages are written for a sample of
places, so a city outside it links to tabs that do not exist) is listed as a warning. Root links (/blog, /mf) point at other parts of the live site and are only counted.
This copies the pages as they are in the repository: run python3 build.py (or --no-audit) first when the sources changed."""
import glob, html, os, posixpath, re, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES, DIST, SITE = (os.path.join(ROOT, d) for d in ('pages', 'dist', 'site'))
FAMILIES = [('Calculators', '/calculators'), ('Gold rates', '/gold-rates'), ('Silver rates', '/silver-rates'), ('Indices', '/indices'),
            ('Stock overview', '/stock/reliance-industries-ltd'), ('Pricing', '/pricing'), ('Open demat account', '/open-demat-account')]


def landing():
    items = ''.join(f'<li><a href="{u}">{html.escape(n)}</a></li>' for n, u in FAMILIES if os.path.exists(os.path.join(SITE, u.lstrip('/'), 'index.html')))
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">'
            '<title>Preview: Indiabulls Securities pages</title><link rel="stylesheet" href="/dist/design-system.css"></head>'
            f'<body><main class="ds-prose"><h1>Preview</h1><p>Pages built from the design system. Not the live site.</p><ul>{items}</ul></main></body></html>')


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
