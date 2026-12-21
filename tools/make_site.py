#!/usr/bin/env python3
"""The folder a static host serves.   python3 tools/make_site.py   (Vercel runs it: see vercel.json)

Writes site/ from the built pages and the design system: every page folder of pages/ at the root (site/calculators/..., site/gold-rates/...) and dist/ as site/dist.
A page links to its CSS and script with a path that climbs out of its folder and enters dist/ (../../../dist/design-system.css); on a site whose root holds the page
folders and dist/, that path lands on /dist whatever the depth, so no page needs rewriting. docs/ (the documentation site) is copied with its links rewritten. A landing page, a dashboard of figures and a table of every page, is built from preview.json. The check at the end
opens every page's relative file links: a missing file under dist/ fails the build; a link to a page that was not built (the gold and silver pages are written for a sample of
places, so a city outside it links to tabs that do not exist) is listed as a warning. Root links (/blog, /mf) point at other parts of the live site and are only counted.
This copies the pages as they are in the repository: run python3 build.py (or --no-audit) first when the sources changed."""
import glob, html, json, os, posixpath, re, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PAGES, DIST, SITE = (os.path.join(ROOT, d) for d in ('pages', 'dist', 'site'))

def page_file(path):
    """The built file for an address (/calculators/sip-calculator is site/calculators/sip-calculator/index.html), or None."""
    if path.endswith('.html') and os.path.isfile(SITE + path): return SITE + path
    for f in (os.path.join(SITE, path.strip('/'), 'index.html'), os.path.join(SITE, path.strip('/') + '.html')):
        if os.path.isfile(f): return f


def landing():
    """The page a reviewer opens first: a dashboard of the pages listed in preview.json (tools/preview_page.py prints it, from design-system components only).
    Edit preview.json to change what it shows; an address that is not built fails the build. Every built page is still served (the pages link to each other): the list only says where to start."""
    import preview_page
    cfg = json.load(open(os.path.join(ROOT, 'preview.json'), encoding='utf-8'))
    doc, missing = preview_page.build(ROOT, SITE, cfg, page_file, os.environ.get('VERCEL_GIT_COMMIT_SHA', '')[:7])
    if missing: sys.exit('preview.json lists pages that are not built:\n  ' + '\n  '.join(missing))
    return doc


def check():
    """Every relative href and src in every page must name a file that exists in site/ (a path above the root stops at the root, as a browser does)."""
    bad = []; roots = 0; n = 0
    for f in glob.glob(os.path.join(SITE, '**', '*.html'), recursive=True):
        rel = '/' + os.path.relpath(f, SITE).replace(os.sep, '/'); here = posixpath.dirname(rel); n += 1
        for u in re.findall(r'(?:href|src)="([^"#?]+)', re.sub(r'&lt;.*?&gt;', '', open(f, encoding='utf-8').read())):   # markup shown as an example is text, not a link
            if re.match(r'(?:[a-z]+:|//|data:|mailto:|tel:)', u): continue
            if u.startswith('/'): roots += 1; continue
            p = posixpath.normpath(posixpath.join(here, u))
            p = '/' + p.lstrip('./') if p.startswith('..') else p
            if not (os.path.isfile(SITE + p) or os.path.isfile(SITE + p.rstrip('/') + '/index.html') or os.path.isfile(SITE + p + '.html')): bad.append(f'{rel}: {u}')
    return n, roots, bad


def copy_docs():
    """The documentation site, for designers and developers: links to pages become the preview's addresses, links to source files become links into the repository."""
    cfg = json.load(open(os.path.join(ROOT, 'preview.json'), encoding='utf-8')); repo = f"{cfg['repo']}/blob/{cfg['branch']}/"
    shutil.copytree(os.path.join(ROOT, 'docs'), os.path.join(SITE, 'docs'), ignore=shutil.ignore_patterns('*.md', '*.py', '.DS_Store'))
    os.makedirs(os.path.join(SITE, 'tools'), exist_ok=True); [shutil.copyfile(os.path.join(ROOT, 'tools', n), os.path.join(SITE, 'tools', n)) for n in ('audit.js', 'measure.js')]   # the docs and their demos load these on request
    for f in glob.glob(os.path.join(SITE, 'docs', '**', '*.html'), recursive=True):
        t = open(f, encoding='utf-8').read()
        t = re.sub(r'(href|src)="(?:\.\./)+pages/([^"#]*?)(?:/index)?\.html(#[^"]*)?"', lambda m: f'{m.group(1)}="/{m.group(2)}{m.group(3) or ""}"', t)
        t = re.sub(r'(href|src)="(?:\.\./)+pages/([^"#]*)"', lambda m: f'{m.group(1)}="/{m.group(2)}"', t)   # the pictures the demos load from the pages' folders
        t = re.sub(r'href="(?:\.\./)+((?:components|foundations|patterns|tools|src)/[^"]*|[A-Za-z_]+\.md)"', lambda m: f'href="{repo}{m.group(1)}" rel="noopener"', t)
        t = re.sub(r'href="([A-Za-z_]+\.md)"', lambda m: f'href="{repo}{"docs/" if os.path.exists(os.path.join(ROOT, "docs", m.group(1))) else ""}{m.group(1)}" rel="noopener"', t)   # a document named without a folder
        open(f, 'w', encoding='utf-8').write(t)


def main():
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(PAGES, SITE, ignore=shutil.ignore_patterns('*.py', '*.txt', '*.json', '.DS_Store'))
    shutil.copytree(DIST, os.path.join(SITE, 'dist'))
    copy_docs()
    open(os.path.join(SITE, 'index.html'), 'w', encoding='utf-8').write(landing())
    import sitemap
    xml, n_urls = sitemap.build(PAGES)
    open(os.path.join(SITE, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)
    open(os.path.join(SITE, 'robots.txt'), 'w', encoding='utf-8').write('# The preview is closed to search engines. At launch: remove this file and the noindex header in vercel.json, serve sitemap.xml and submit it.\nUser-agent: *\nDisallow: /\n')
    n, roots, bad = check()
    print(f'site/: {n} pages, dist/, a landing page and a sitemap of {n_urls} addresses; {roots:,} root links point at other parts of the live site')
    gone = sorted(set(b for b in bad if b.endswith(tuple(['.css', '.js', '.png', '.woff2', '.woff', '.svg'])) or '/dist/' in b))
    if gone: sys.exit('files that do not exist:\n  ' + '\n  '.join(gone[:20]))
    if bad: print(f'warning: {len(set(bad))} links go to pages that were not built, from {len(set(b.split(": ")[0] for b in bad))} pages (first: {sorted(set(bad))[0]})')


if __name__ == '__main__':
    main()
