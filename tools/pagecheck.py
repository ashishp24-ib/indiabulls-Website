#!/usr/bin/env python3
"""Test copies of the built pages (pages/**/index.html) with the check scripts switched on, for the browser gates (audit.py, responsive.py).
A real page never carries these scripts; the copy (`index.check.html`, next to the page so its relative paths still work) is deleted afterwards.
  with pagecheck.copies() as files: ...   (absolute paths)"""
import contextlib, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNIPPET = ('<script>var q=new URLSearchParams(location.search);if(q.get("theme"))document.documentElement.setAttribute("data-theme",q.get("theme"));'
           'if(q.get("audit"))addEventListener("DOMContentLoaded",function(){var x=document.createElement("script");x.src="{T}audit.js";document.body.appendChild(x)});'
           'if(q.get("smoke"))addEventListener("DOMContentLoaded",function(){var x=document.createElement("script");x.src="{T}smoke_page.js";document.body.appendChild(x)});'
           'if(q.get("measure"))addEventListener("load",function(){var s=document.createElement("script");s.src="{T}measure.js";document.body.appendChild(s)})</script>')


def _gold_sample():
    """The gold pages the browser gates open. There are hundreds, most printed from one template, so pages/gold-rates/checked.txt (written by
    src/gold_pages.py) names a fixed sample: every page of five cities, the first tab of the rest, the largest and the smallest state pages, the India page and a spread of the
    single-page cities. The structure and links of every one are checked, in full and without a browser, by tools/goldcheck.py. No list: all of them."""
    f = os.path.join(ROOT, 'pages', 'gold-rates', 'checked.txt')
    return set(open(f).read().split()) if os.path.exists(f) else None


@contextlib.contextmanager
def copies():
    made = []; gold = _gold_sample(); gdir = os.path.join(ROOT, 'pages', 'gold-rates') + os.sep
    try:
        for f in sorted(glob.glob(os.path.join(ROOT, 'pages', '**', '*.html'), recursive=True)):
            if f.endswith('.check.html'): continue
            if gold is not None and f.startswith(gdir) and f[len(gdir):] not in gold: continue
            tmp = f[:-5] + '.check.html'
            t = os.path.relpath(os.path.join(ROOT, 'tools'), os.path.dirname(f)) + '/'   # the check scripts, relative to this page (pages sit at different depths)
            open(tmp, 'w').write(open(f).read().replace('</head>', SNIPPET.replace('{T}', t) + '</head>', 1)); made.append(tmp)
        yield made
    finally:
        for t in made:
            if os.path.exists(t): os.unlink(t)
