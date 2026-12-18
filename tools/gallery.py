#!/usr/bin/env python3
"""docs/components.html: one page showing every component's demo (components/<name>/<name>.html), light and dark (toggle top right).
Open it from the project folder: docs/components.html (needs dist/design-system.css, written by build.py). ?theme=dark opens dark; ?only=table,bar shows only those components."""
import glob, html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC_CSS = """
body{margin:0}
.doc-wrap{max-width:960px;margin:0 auto;padding:var(--space-6) var(--gutter) var(--space-20)}
.doc-top{display:flex;align-items:center;justify-content:space-between;gap:var(--space-4);padding-bottom:var(--space-4);border-bottom:1px solid var(--border-default)}
.doc-top h1{margin:0;font-size:var(--fs-lg);line-height:var(--lh-lg);font-weight:var(--fw-sb);letter-spacing:-.02em}
.doc-nav{display:flex;flex-wrap:wrap;gap:var(--space-2) var(--space-4);margin:var(--space-4) 0 0;padding:0;list-style:none}
.doc-sec{margin-top:var(--space-12)}
.doc-sec>h2{display:flex;align-items:baseline;gap:var(--space-3);margin:0 0 var(--space-2);font-size:var(--fs-lg);line-height:var(--lh-lg);font-weight:var(--fw-sb);letter-spacing:-.02em}
.doc-sec>h2 small{font-size:var(--fs-xs);font-weight:var(--fw-m);color:var(--text-muted)}
.doc-sec [data-reveal]>h3,.doc-sec>h3{margin:var(--space-6) 0 var(--space-3);font-size:var(--fs-xs);line-height:var(--lh-xs);font-weight:var(--fw-m);color:var(--text-muted);text-transform:uppercase;letter-spacing:.04em}
.doc-row{display:flex;flex-wrap:wrap;align-items:center;gap:var(--space-4)}
.doc-room{min-height:340px}
.doc-frame{display:block;max-width:100%;border:1px solid var(--border-default);border-radius:var(--rad-card)}
.doc-inset{padding:0 var(--gutter)}
.doc-stack{display:flex;flex-direction:column;gap:var(--space-4);max-width:360px}
.doc-card{max-width:360px;padding:var(--pad);border:1px solid var(--border-default);border-radius:var(--rad-card)}
.doc-card-wide{max-width:560px}
.doc-card-wide>*+*{margin-top:var(--space-4)}
.doc-between{justify-content:space-between}
.doc-text{max-width:var(--measure);margin:0;font-size:var(--fs-sm);line-height:var(--lh-body);color:var(--text-secondary)}
.doc-focus{outline:var(--focus-ring);outline-offset:var(--focus-offset)}
.ds-chips .doc-focus{outline-offset:-2px}
.doc-focus-input>input{outline:var(--focus-ring);outline-offset:var(--focus-offset);border-color:var(--border-focus);background:var(--bg-surface)}
"""
HEAD_JS = '<script>document.documentElement.classList.add("ds-js");var q=new URLSearchParams(location.search);if(q.get("theme")==="dark")document.documentElement.setAttribute("data-theme","dark");if(q.get("audit"))window.addEventListener("DOMContentLoaded",function(){var x=document.createElement("script");x.src="@P@tools/audit.js";document.body.appendChild(x)});if(q.get("smoke"))window.addEventListener("DOMContentLoaded",function(){var x=document.createElement("script");x.src="@P@tools/"+(q.get("smoke")==="patterns"?"smoke_patterns.js":"smoke.js");document.body.appendChild(x)});if(q.get("only"))document.write("<style>.doc-sec{display:none}"+q.get("only").split(",").map(function(n){return "#"+n}).join(",")+"{display:block}</style>")</script>'
JS = """document.addEventListener('click',function(e){if(e.target.closest('a[href="#"]'))e.preventDefault()});"""


def frame_page(title, body, depth):
    P = '../' * depth
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="{P}dist/design-system.css"><style>{DOC_CSS}</style>
{HEAD_JS.replace('@P@', P)}</head>
<body class="ds-page">{body}<script src="{P}dist/design-system.js"></script><script>{JS}</script></body></html>"""


def build_kind(kind, title, outname):
    names = sorted(os.path.basename(d) for d in glob.glob(os.path.join(ROOT, kind, '*')) if os.path.isdir(d))
    secs, nav = [], []
    for n in names:
        f = os.path.join(ROOT, kind, n, n + '.html')
        if not os.path.exists(f): continue
        css = open(os.path.join(ROOT, kind, n, n + '.css')).read()
        ver = (re.search(r'\b' + re.escape(n) + r' (v\d+(?:\.\d+)+)', css) or [0, ''])[1]
        html_ = open(f).read()
        m = re.match(r'<!-- frame:(\d+)x(\d+) -->', html_)
        if m:   # a phone-only demo: shown in its own phone-width page, because a media query reads the window, not the box
            w, h = m.groups(); os.makedirs(os.path.join(ROOT, 'docs', 'frames'), exist_ok=True)
            open(os.path.join(ROOT, 'docs', 'frames', n + '.html'), 'w').write(frame_page(n, html_[m.end():], 2))
            html_ = f'<iframe class="doc-frame" title="{n} at phone width" src="frames/{n}.html" width="{w}" height="{h}"></iframe>'
        nav.append(f'<li><a class="ds-link" href="#{n}">{n}</a></li>')
        secs.append(f'<section class="doc-sec" id="{n}"><h2>{n}<small>{ver} · beta · <a class="ds-link" href="../{kind}/{n}/{n}.md">spec</a></small></h2>\n<div data-reveal>{html_}</div></section>')
    page = f"""<!DOCTYPE html>
<html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="../dist/design-system.css"><style>{DOC_CSS}</style>
{HEAD_JS.replace('@P@', '../')}</head>
<body class="ds-page"><div class="doc-wrap">
<header class="doc-top"><h1>{title}</h1>
<button class="ds-icon-button" data-ds-theme-toggle aria-pressed="false" aria-label="Switch to dark theme"><i class="ds-icon ds-icon--dark-mode" aria-hidden="true"></i><i class="ds-icon ds-icon--light-mode" aria-hidden="true"></i></button></header>
<ul class="doc-nav">{''.join(nav)}</ul>
{chr(10).join(secs)}
</div><script src="../dist/design-system.js"></script><script>{JS}</script></body></html>"""
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    open(os.path.join(ROOT, 'docs', outname), 'w').write(page)
    return len(names)


def build():
    n = build_kind('components', 'Design system v2: components', 'components.html')
    build_kind('patterns', 'Design system v2: patterns', 'patterns.html')
    return n


if __name__ == '__main__':
    print(f'docs/components.html: {build()} components')
