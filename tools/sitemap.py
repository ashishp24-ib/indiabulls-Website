"""sitemap.xml for the built pages: every page's own canonical address and the day it was last changed (the dateModified in its structured data).   (tools/make_site.py writes it)

The addresses are the ones the pages declare as canonical (https://www.indiabullssecurities.com/...), so the file is ready for the live site; a page that says noindex is left out.
The preview serves it too, but the preview is closed to search engines (noindex header and robots.txt): at launch, remove both, serve this file at /sitemap.xml and submit it in Search Console."""
import glob, html, os, re


def build(pages_dir):
    """Returns (xml text, number of addresses)."""
    rows = []
    for f in sorted(glob.glob(os.path.join(pages_dir, '**', '*.html'), recursive=True)):
        t = open(f, encoding='utf-8').read()
        c = re.search(r'<link rel="canonical" href="([^"]+)"', t)
        if not c or re.search(r'<meta name="robots" content="[^"]*noindex', t): continue
        m = re.search(r'"dateModified": ?"(\d{4}-\d{2}-\d{2})', t)
        rows.append((c.group(1), m.group(1) if m else None))
    rows = sorted(set(rows))
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in rows: out.append(f'<url><loc>{html.escape(u)}</loc>' + (f'<lastmod>{d}</lastmod>' if d else '') + '</url>')
    out.append('</urlset>')
    return '\n'.join(out) + '\n', len(rows)


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(f'{build(os.path.join(root, "pages"))[1]} addresses')
