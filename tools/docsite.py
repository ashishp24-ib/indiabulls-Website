#!/usr/bin/env python3
"""The documentation site, generated from the code: python3 tools/docsite.py  (build.py runs it).
Writes into docs/: index.html, foundations.html, direction.html, process.html, changelog.html, parity.html, gold-pages.html,
component-<name>.html and pattern-<name>.html (live preview + code + spec), and demo-<kind>-<name>.html (the preview frames).
Nothing here is hand-written content about a component: the spec is the component's own .md, the demo is its own .html,
the tokens are read from foundations/tokens.css, the icons from foundations/icons/icons.json. There is no second copy."""
import glob, gzip, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def esc(s):
    return html.escape(s, quote=True)


# ---------- a small markdown renderer (headings, paragraphs, lists, tables, code, bold, links) ----------
def inline(t):
    out = []
    for i, part in enumerate(re.split(r'`', t)):
        if i % 2:
            out.append('<code>' + esc(part) + '</code>')
            continue
        s = esc(part)
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)), s)
        out.append(s)
    return ''.join(out)


def md(text, base=2, skip_h1=True):
    lines, out, i = text.split('\n'), [], 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1; continue
        m = re.match(r'(#{1,4}) (.*)', l)
        if m:
            lvl = len(m.group(1))
            if not (lvl == 1 and skip_h1):
                n = 1 if lvl == 1 else min(6, base + lvl - 2)
                out.append('<h%d id="%s">%s</h%d>' % (n, re.sub(r'[^a-z0-9]+', '-', m.group(2).lower()).strip('-'), inline(m.group(2)), n))
            i += 1; continue
        if l.startswith('```'):
            j = i + 1
            while j < len(lines) and not lines[j].startswith('```'): j += 1
            out.append('<pre><code>' + esc('\n'.join(lines[i + 1:j])) + '</code></pre>'); i = j + 1; continue
        if l.startswith('|') and i + 1 < len(lines) and re.match(r'\|[\s:|-]+\|?\s*$', lines[i + 1]):
            head = [c.strip() for c in l.strip().strip('|').split('|')]; j = i + 2; rows = []
            while j < len(lines) and lines[j].startswith('|'):
                rows.append([c.strip() for c in lines[j].strip().strip('|').split('|')]); j += 1
            out.append('<div class="dg-tw"><table><thead><tr>' + ''.join('<th scope="col">%s</th>' % inline(c) for c in head) + '</tr></thead><tbody>'
                       + ''.join('<tr>' + ''.join('<td>%s</td>' % inline(c) for c in r) + '</tr>' for r in rows) + '</tbody></table></div>')
            i = j; continue
        if re.match(r'\s*([-*]|\d+\.) ', l):
            ordered = bool(re.match(r'\s*\d+\. ', l)); items = []
            while i < len(lines) and (re.match(r'\s*([-*]|\d+\.) ', lines[i]) or (lines[i].startswith('  ') and lines[i].strip() and items)):
                if re.match(r'\s*([-*]|\d+\.) ', lines[i]): items.append(re.sub(r'^\s*([-*]|\d+\.) ', '', lines[i]))
                else: items[-1] += ' ' + lines[i].strip()
                i += 1
            tag = 'ol' if ordered else 'ul'
            out.append('<%s>%s</%s>' % (tag, ''.join('<li>%s</li>' % inline(x) for x in items), tag)); continue
        if l.startswith('>'):
            q = []
            while i < len(lines) and lines[i].startswith('>'): q.append(lines[i].lstrip('> ')); i += 1
            out.append('<blockquote>%s</blockquote>' % inline(' '.join(q))); continue
        if re.match(r'-{3,}\s*$', l):
            out.append('<hr>'); i += 1; continue
        p = [l]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'(#{1,4} |\||```|\s*([-*]|\d+\.) |>)', lines[i]): p.append(lines[i]); i += 1
        out.append('<p>%s</p>' % inline(' '.join(p)))
    return '\n'.join(out)


# ---------- tokens, read from foundations/tokens.css ----------
def block(css, start):
    i = css.index(start); i = css.index('{', i); d = 0
    for j in range(i, len(css)):
        d += css[j] == '{'; d -= css[j] == '}'
        if d == 0: return css[i + 1:j]
    return ''


def decls(b):
    b = re.sub(r'/\*.*?\*/', '', b, flags=re.S)
    return dict((m.group(1), m.group(2).strip()) for m in re.finditer(r'--([\w-]+)\s*:\s*([^;]+);', b))


def tokens():
    css = read('foundations', 'tokens.css')
    prim = decls(block(css, ':root{'))
    light = decls(block(css, ':root,:root[data-theme="light"]'))
    dark = decls(block(css, ':root[data-theme="dark"]'))
    shared = decls(css[css.index('/* 1c.'):css.index('/* 1e.')])
    return prim, light, dark, shared


COLOR_PREFIX = ('bg-', 'text-', 'border-', 'change-', 'chip-', 'chart-', 'state-')
COLOR_GROUPS = [('Surface', 'bg-'), ('Text', 'text-'), ('Border', 'border-'), ('Price change', 'change-'), ('Chips', 'chip-'), ('Charts', 'chart-'), ('States', 'state-')]


def is_colour(v):
    return not re.search(r'\d(px|ms|em|%)\b', v.split('color-mix')[0] if 'color-mix' in v else v) and not v.startswith(('var(--fs', 'var(--space', 'var(--ctl'))


def swatch_row(name, lv, dv):
    return ('<div class="dg-sw"><i style="background:var(--%s)"></i><div><b>--%s</b><small>Light %s</small><small>Dark %s</small></div></div>'
            % (name, name, esc(lv), esc(dv)))


def foundations_html():
    prim, light, dark, shared = tokens()
    h = ['<h1>Foundations</h1><p class="dg-lead">Every value a component uses is a token, defined once in <code>foundations/tokens.css</code>. This page is generated from that file, so it cannot drift from the code. Use the theme button to see both themes.</p>']
    # colour
    h.append('<section id="colour"><h2>Colour</h2><p>Semantic tokens say what a colour is <em>for</em>. Components never use the raw palette (<code>--p-*</code>). Green and red mean price change only (principle 3); the range scale is the one exception.</p>')
    for title, pre in COLOR_GROUPS:
        names = [n for n in light if n.startswith(pre) and is_colour(light[n])]
        for n in list(dark) + list(shared):
            if n.startswith(pre) and n not in names and is_colour((dark.get(n) or shared.get(n))): names.append(n)
        if not names: continue
        h.append('<h3>%s</h3><div class="dg-swgrid">%s</div>' % (title, ''.join(swatch_row(n, light.get(n) or shared.get(n) or '-', dark.get(n, 'same as light')) for n in names)))
    fam = {}
    for n, v in prim.items():
        n = n[2:] if n.startswith('p-') else n
        m = re.match(r'([a-z]+)-(\d+|white|black)$', n) or re.match(r'([a-z]+)-(a\d+)$', n)
        if m: fam.setdefault(m.group(1), []).append((n, v))
    h.append('<h3>Palette (generated by <code>tools/tokens.py</code>; do not use in components)</h3>')
    for f, items in fam.items():
        h.append('<div class="dg-ramp"><b>%s</b>%s</div>' % (f, ''.join('<i title="--p-%s: %s" style="background:var(--p-%s)"></i>' % (n, esc(v), n) for n, v in items)))
    h.append('</section>')
    # type
    h.append('<section id="type"><h2>Typography</h2><p>One family, Inter. Weight does the work: 400 body, 500 labels, 600 headings, 550 for numbers. Numbers use tabular figures so columns line up. Sizes marked * step up on web (641px and over).</p><div class="dg-tw"><table><thead><tr><th scope="col">Token</th><th scope="col">Size / line</th><th scope="col">Sample</th></tr></thead><tbody>')
    for k in ('2xs', 'xs', 'sm', 'md', 'lg', 'xl', 'xxl'):
        fs, lh = shared.get('fs-' + k, ''), shared.get('lh-' + k, '')
        star = '*' if k in ('lg', 'xxl') else ''
        h.append('<tr><td><code>--fs-%s</code></td><td>%s / %s%s</td><td style="font-size:var(--fs-%s);line-height:var(--lh-%s)">Reliance Industries ₹1,334.70</td></tr>' % (k, esc(fs), esc(lh), star, k, k if ('lh-' + k) in shared else 'md'))
    h.append('</tbody></table></div><div class="dg-row">')
    for k, label in (('r', 'Regular 400'), ('m', 'Medium 500'), ('sb', 'Semibold 600'), ('data', 'Data 550')):
        h.append('<div class="dg-card"><span style="font-weight:var(--fw-%s);font-size:var(--fs-lg)">1,21,39,915</span><small>%s · <code>--fw-%s</code></small></div>' % (k, label, k))
    h.append('</div><h3>Type role classes</h3><p>One class sets size, line height, weight and letter spacing together; colour stays separate. The pages use the components instead, so these are for new layouts.</p><div class="dg-tw"><table><thead><tr><th scope="col">Class</th><th scope="col">Sample</th></tr></thead><tbody>')
    for c in re.findall(r'^\.(ds-t-[\w-]+)\{', read('foundations', 'base.css'), flags=re.M):
        h.append('<tr><td><code>%s</code></td><td class="%s">Reliance Industries ₹1,334.70</td></tr>' % (c, c))
    h.append('</tbody></table></div></section>')
    # space
    h.append('<section id="space"><h2>Spacing</h2><p>A 4px grid. Every length in a component is 0, 1px, 2px or a multiple of 4; the lint fails the build otherwise.</p><div class="dg-space">')
    for n in sorted([k for k in shared if k.startswith('space-')], key=lambda x: float(x[6:].replace('-', '.')) if x[6:].replace('-', '').isdigit() else 0):
        h.append('<div><code>--%s</code><i style="width:var(--%s)"></i><small>%s</small></div>' % (n, n, esc(shared[n])))
    h.append('</div></section>')
    # shape and elevation
    h.append('<section id="shape"><h2>Shape and elevation</h2><div class="dg-row">')
    for n in ('rad-card', 'rad-tile', 'rad-ctl', 'rad-pill'):
        h.append('<div class="dg-card"><i class="dg-box" style="border-radius:var(--%s)"></i><small><code>--%s</code> %s</small></div>' % (n, n, esc(shared.get(n, ''))))
    h.append('</div><p>Cards have a hairline border and no shadow. Shadows are only for things that float over the page:</p><div class="dg-row">')
    for n in ('shadow-xs', 'shadow-sm', 'shadow-md', 'shadow-lg', 'shadow-xl'):
        use = {'xs': 'pressed', 'sm': 'tooltip, toast', 'md': 'menu, floating button', 'lg': 'sheet, dialog', 'xl': 'full takeover'}[n[7:]]
        h.append('<div class="dg-card"><i class="dg-box" style="box-shadow:var(--%s)"></i><small><code>--%s</code> %s</small></div>' % (n, n, use))
    h.append('</div></section>')
    # motion
    h.append('<section id="motion"><h2>Motion</h2><p>Motion explains change; it never decorates. Press or hover a row to play it. Reduced motion switches all of it off.</p><div class="dg-motion">')
    for n in ('duration-instant', 'duration-fast', 'duration-normal', 'duration-slow', 'duration-data', 'duration-reveal'):
        h.append('<button type="button" class="dg-play" style="--d:var(--%s)"><code>--%s</code><span>%s</span><i></i></button>' % (n, n, esc(shared.get(n, ''))))
    h.append('</div><p>Easings: <code>--ease-enter</code> (things arriving, most common), <code>--ease-exit</code> (leaving), <code>--ease-standard</code> (moving between two places).</p></section>')
    # layout
    h.append('<section id="layout"><h2>Layout, size and layers</h2><div class="dg-tw"><table><thead><tr><th scope="col">Token</th><th scope="col">Value</th><th scope="col">Meaning</th></tr></thead><tbody>')
    meaning = {'wrap': 'Container width', 'gutter': 'Page side padding (32 from 1025px)', 'rail': 'Side card width from 1025px', 'hdr': 'Sticky header height (64 from 641px)', 'measure': 'Longest line of running text',
               'tap': 'Minimum touch target', 'ctl-h': 'Button and input height', 'ctl-sm': 'Header control height', 'bh': 'Every horizontal bar', 'pad': 'Card inset (20 from 641px)', 'sp': 'Gap between page sections (64 from 641px)'}
    for n, mean in meaning.items():
        h.append('<tr><td><code>--%s</code></td><td>%s</td><td>%s</td></tr>' % (n, esc(shared.get(n, '')), mean))
    h.append('</tbody></table></div><p><b>Breakpoints:</b> phone up to 640px, tablet 641 to 1024px, web 1025px and over. Design at 360px first, then check 390, 768 and 1280.</p>')
    z = [(k, v) for k, v in shared.items() if k.startswith('z-')]
    h.append('<p><b>Layers:</b> ' + ' · '.join('<code>--%s</code> %s' % (k, esc(v)) for k, v in sorted(z, key=lambda kv: int(re.sub(r'\D', '', kv[1]) or 0))) + '</p></section>')
    # icons
    icons = json.load(open(os.path.join(ROOT, 'foundations', 'icons', 'icons.json')))
    h.append('<section id="icons"><h2>Icons</h2><p>%d icons (Material Symbols, drawn in the text colour). Use <code>&lt;i class="ds-icon ds-icon--name" aria-hidden="true"&gt;&lt;/i&gt;</code>; the build writes CSS only for icons a demo or spec uses. An icon alone on a button needs an <code>aria-label</code>.</p><div class="dg-icons">' % len(icons))
    for n in sorted(icons):
        h.append('<div><svg viewBox="0 -960 960 960" width="24" height="24" fill="currentColor" aria-hidden="true"><path d="%s"/></svg><small>%s</small></div>' % (icons[n], n.replace('_', '-')))
    h.append('</div></section>')
    return '\n'.join(h)


# ---------- component facts ----------
def facts(kind, name):
    d = os.path.join(ROOT, kind, name)
    css = read(kind, name, name + '.css'); spec = read(kind, name, name + '.md')
    ver = (re.search(r'\b' + re.escape(name) + r' (v\d+(?:\.\d+)+)', css) or [0, 'v1.0.0'])[1]
    st = re.search(r'\*\*Status:\*\* (\w+)', spec); since = re.search(r'\*\*Since:\*\* ([\d.]+)', spec)
    first = re.search(r'## Overview\n(.+?)\n\n', spec, re.S)
    return dict(kind=kind, name=name, ver=ver, status=st.group(1) if st else 'beta', since=since.group(1) if since else '', overview=(first.group(1).strip() if first else ''), css=css, spec=spec,
                demo=read(kind, name, name + '.html'), href=('component-' if kind == 'components' else 'pattern-') + name + '.html')


def all_items():
    items = []
    for kind in ('components', 'patterns'):
        for d in sorted(glob.glob(os.path.join(ROOT, kind, '*'))):
            n = os.path.basename(d)
            if os.path.exists(os.path.join(d, n + '.html')) and os.path.exists(os.path.join(d, n + '.md')): items.append(facts(kind, n))
    return items


# ---------- page shell ----------
def nav_html(items, current):
    def a(href, label):
        return '<a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if href == current else '', label)
    n = ['<p class="dg-navh">Start</p>', a('index.html', 'Overview'), a('direction.html', 'Direction'), a('process.html', 'Process and gates'), a('changelog.html', 'Changelog'), a('parity.html', 'Old page check'), a('gold-pages.html', 'Gold pages'),
         '<p class="dg-navh">Foundations</p>'] + [a('foundations.html#' + i, l) for i, l in (('colour', 'Colour'), ('type', 'Typography'), ('space', 'Spacing'), ('shape', 'Shape and elevation'), ('motion', 'Motion'), ('layout', 'Layout and layers'), ('icons', 'Icons'))]
    n.append('<p class="dg-navh">Components</p>' + ''.join(a(i['href'], i['name']) for i in items if i['kind'] == 'components'))
    n.append('<p class="dg-navh">Patterns</p>' + ''.join(a(i['href'], i['name']) for i in items if i['kind'] == 'patterns'))
    return '\n'.join(n)


def shell(title, body, items, current, wide=False):
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · Indiabulls design system</title><link rel="stylesheet" href="../dist/design-system.css"><link rel="stylesheet" href="docs.css">
<script>document.documentElement.classList.add("ds-js");try{{var t=localStorage.getItem("dg-theme");if(t)document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}
var q=new URLSearchParams(location.search);if(q.get("theme"))document.documentElement.setAttribute("data-theme",q.get("theme"));if(q.get("audit"))addEventListener("DOMContentLoaded",function(){{var x=document.createElement("script");x.src="../tools/audit.js";document.body.appendChild(x)}})</script></head>
<body class="ds-page"><a class="ds-skip" href="#main">Skip to content</a>
<header class="dg-top"><a class="dg-brand" href="index.html">Indiabulls design system</a>
<button class="ds-icon-button" data-ds-theme-toggle aria-pressed="false" aria-label="Switch to dark theme"><i class="ds-icon ds-icon--dark-mode" aria-hidden="true"></i><i class="ds-icon ds-icon--light-mode" aria-hidden="true"></i></button></header>
<div class="dg-shell">
<details class="dg-side" open><summary>Menu</summary><div class="ds-search" role="search"><i class="ds-icon ds-icon--search" aria-hidden="true"></i><input type="search" id="dg-filter" placeholder="Find a component" aria-label="Find a component" autocomplete="off"><button type="button" class="ds-icon-button" aria-label="Clear"><i class="ds-icon ds-icon--close" aria-hidden="true"></i></button></div><nav class="dg-nav" aria-label="Documentation">
{nav_html(items, current)}
</nav></details>
<main id="main" class="dg-main{' dg-wide' if wide else ''}">{body}</main></div>
<script src="../dist/design-system.js"></script><script src="docs.js"></script></body></html>"""


def demo_page(it):
    demo = it['demo']; minh = 0
    m = re.match(r'<!-- frame:(\d+)x(\d+) -->', demo)
    if m: demo = demo[m.end():]; minh = int(m.group(2))
    pad = ' class="dd-pad"' if it['kind'] == 'components' else ''
    ident = it['kind'] + '-' + it['name']
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(it['name'])} demo</title><link rel="stylesheet" href="../dist/design-system.css"><link rel="stylesheet" href="docs.css">
<script>document.documentElement.classList.add("ds-js")</script></head>
<body class="ds-page dd"><div{pad} data-reveal>{demo}</div>
<script src="../dist/design-system.js"></script>
<script>(function(){{var ID="{ident}",MIN={minh};function post(){{parent.postMessage({{ds:"h",id:ID,h:Math.max(document.documentElement.scrollHeight,MIN)}},"*")}}
addEventListener("load",function(){{post();setTimeout(post,400)}});if(window.ResizeObserver)new ResizeObserver(post).observe(document.body);
addEventListener("message",function(e){{if(e.data&&e.data.ds==="theme")document.documentElement.setAttribute("data-theme",e.data.theme)}});
document.addEventListener("click",function(e){{if(e.target.closest('a[href="#"]'))e.preventDefault()}})}})()</script>
<script>if(location.search.indexOf("measure")>-1)addEventListener("load",function(){{var s=document.createElement("script");s.src="../tools/measure.js";document.body.appendChild(s)}})</script></body></html>"""


_USE = {}
def usage():
    """Which component owns each ds- class (the one whose CSS most often starts a selector with it), and the classes each built page uses."""
    if not _USE:
        cnt = {}
        for f in glob.glob(os.path.join(ROOT, 'components', '*', '*.css')) + glob.glob(os.path.join(ROOT, 'patterns', '*', '*.css')):
            n = os.path.basename(os.path.dirname(f))
            for sel in re.findall(r'([^{}]+)\{', re.sub(r'/\*.*?\*/', '', open(f).read(), flags=re.S)):
                for part in sel.split(','):
                    m = re.search(r'\.(ds-[\w-]+)', part)
                    if m: cnt.setdefault(m.group(1), {}); cnt[m.group(1)][n] = cnt[m.group(1)].get(n, 0) + 1
        _USE['own'] = {c: max(sorted(d), key=d.get) for c, d in cnt.items()}
        _USE['pages'] = [(os.path.relpath(p, ROOT), set(c for m in re.findall(r'class="([^"]*)"', open(p).read()) for c in m.split()))
                         for p in sorted(glob.glob(os.path.join(ROOT, 'pages', '**', '*.html'), recursive=True))]
    return _USE


def in_code(it):
    """Generated from the CSS and the built pages, so it cannot drift: the component's classes and the pages that use it."""
    u = usage(); mine = sorted(c for c, n in u['own'].items() if n == it['name'])
    used = [p for p, cls in u['pages'] if cls & set(mine)]
    label = lambda p: esc(re.sub(r'/index$', '', p[len('pages/'):-len('.html')]))
    pages = ', '.join(f'<a href="../{p}">{label(p)}</a>' for p in used) or 'not on the pages yet'
    return (f'<h2 id="in-code">In the code</h2><p>Classes ({len(mine)}): ' + ' '.join(f'<code>{c}</code>' for c in mine) + '</p>'
            f'<p>Used on the pages ({len(used)} of {len(u["pages"])}): {pages}</p>')


def item_page(it, items):
    spec = it['spec']
    spec = re.sub(r'^# .*\n+\*\*Status:\*\*.*\n+', '', spec, count=1)
    spec = re.sub(r'\n## Screenshots\n.*', '\n', spec, flags=re.S)
    spec = re.sub(r'## Overview\n.*?(?=\n## )', '', spec, count=1, flags=re.S)
    ident = it['kind'] + '-' + it['name']
    markup = esc(re.sub(r'^<!-- frame:.*?-->\n?', '', it['demo']).strip())
    body = f"""<p class="dg-crumb">{'Components' if it['kind'] == 'components' else 'Patterns'}</p>
<h1>{esc(it['name'])}</h1>
<p class="dg-meta"><span class="dg-badge">{esc(it['status'])}</span><span>{esc(it['ver'])}</span><span>since {esc(it['since'])}</span></p>
<p class="dg-lead">{inline(it['overview'])}</p>
<h2 id="preview">Live preview</h2>
<div class="dg-tool"><div class="ds-chips" role="group" aria-label="Preview width" data-dg-size><button type="button" aria-pressed="false" data-w="360">Phone 360</button><button type="button" aria-pressed="false" data-w="768">Tablet 768</button><button type="button" aria-pressed="true" data-w="1280">Web 1280</button></div>
<small>The preview is a real page at that width, so the layout changes as it would for a visitor. The theme button above switches it too.</small></div>
<div class="dg-stage"><div class="dg-frame"><iframe title="{esc(it['name'])} preview" src="demo-{ident}.html" data-id="{ident}" height="320"></iframe></div></div>
<details class="dg-code"><summary>Markup of this demo</summary><pre><code>{markup}</code></pre></details>
{md(spec, base=2)}
{in_code(it)}
<p class="dg-src">Source: <code>{it['kind']}/{it['name']}/{it['name']}.css</code>, <code>.html</code>, <code>.md</code>. This page is generated; edit those files, not this one.</p>"""
    return shell(it['name'], body, items, it['href'])


def doc_page(title, mdfile, items, current, intro=''):
    return shell(title, intro + md(read(mdfile), base=2, skip_h1=False), items, current)


def index_page(items):
    css = open(os.path.join(ROOT, 'dist', 'design-system.css'), 'rb').read() if os.path.exists(os.path.join(ROOT, 'dist', 'design-system.css')) else b''
    budget = re.search(r'^BUDGET_KB = (\d+)', open(os.path.join(ROOT, 'build.py')).read(), re.M).group(1)   # one source for the number: build.py
    gz = len(gzip.compress(css, 9)) / 1024
    ver = (re.search(r'## (\d+\.\d+\.\d+)', read('CHANGELOG.md')) or [0, ''])[1]
    prim, light, dark, shared = tokens(); icons = json.load(open(os.path.join(ROOT, 'foundations', 'icons', 'icons.json')))
    nc = sum(1 for i in items if i['kind'] == 'components'); npat = len(items) - nc
    rows = ''.join('<tr><td><a href="%s">%s</a></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (i['href'], i['name'], i['kind'][:-1], esc(i['ver']), esc(i['status']), esc(i['since'])) for i in items)
    body = f"""<h1>Indiabulls Securities design system</h1>
<p class="dg-lead">One set of tokens, components and patterns for the stock pages. Simple and clean, with honest data, meaning next to every number, speed, accessibility, and a few signature features of our own: the dotted price chart, the coloured range scale and the motion. Version {esc(ver)}.</p>
<div class="dg-stats"><div><b>{nc}</b><span>components</span></div><div><b>{npat}</b><span>patterns</span></div><div><b>{len(icons)}</b><span>icons</span></div><div><b>{len(light) + len(shared)}</b><span>design tokens</span></div><div><b>{gz:.1f} KB</b><span>CSS, gzipped (budget {budget})</span></div></div>
<h2 id="start">Start</h2><ul class="dg-links"><li><a href="foundations.html">Foundations</a>: colour, type, spacing, shape, motion, layout, icons</li><li><a href="direction.html">Direction</a>: what the design should feel like, and where we aim to beat other brokers</li><li><a href="process.html">Process and gates</a>: how a component is finished, and the checks that run on every build</li><li><a href="changelog.html">Changelog</a> · <a href="parity.html">Old page check</a></li></ul>
<h2 id="use">Use it in a page</h2><pre><code>&lt;head&gt;
  &lt;link rel="stylesheet" href="dist/design-system.css"&gt;
  &lt;script&gt;document.documentElement.classList.add('ds-js')&lt;/script&gt;
&lt;/head&gt;
&lt;body class="ds-page"&gt;
  …
  &lt;script src="dist/design-system.js"&gt;&lt;/script&gt;
&lt;/body&gt;</code></pre><p>Everything works without the script; the script adds motion and interaction (chart crosshair, tab and period switching, theme switch, count-up numbers).</p>
<h2 id="status">Everything in the system</h2><div class="dg-tw"><table><thead><tr><th scope="col">Name</th><th scope="col">Kind</th><th scope="col">Version</th><th scope="col">Status</th><th scope="col">Since</th></tr></thead><tbody>{rows}</tbody></table></div>"""
    return shell('Overview', body, items, 'index.html')


def build():
    os.makedirs(DOCS, exist_ok=True)
    items = all_items(); n = 0; made = set()
    def w(name, s):
        nonlocal n
        open(os.path.join(DOCS, name), 'w', encoding='utf-8').write(s); n += 1; made.add(name)
    w('index.html', index_page(items))
    w('foundations.html', shell('Foundations', foundations_html(), items, 'foundations.html'))
    w('direction.html', doc_page('Direction', 'DIRECTION.md', items, 'direction.html'))
    w('process.html', doc_page('Process and gates', 'PROCESS.md', items, 'process.html'))
    w('changelog.html', doc_page('Changelog', 'CHANGELOG.md', items, 'changelog.html'))
    w('gold-pages.html', shell('Gold rate pages', md(read('docs', 'GOLD_PAGES.md'), base=2, skip_h1=False), items, 'gold-pages.html'))
    w('parity.html', shell('Old page check', md(read('docs', 'PAGE_PARITY.md'), base=2, skip_h1=False), items, 'parity.html'))
    for it in items:
        w(it['href'], item_page(it, items))
        w('demo-' + it['kind'] + '-' + it['name'] + '.html', demo_page(it))
    for f in os.listdir(DOCS):   # pages of a component or pattern that no longer exists (subnav became section-bar in 0.16.0)
        if re.match(r'(component|pattern|demo)-.*\.html$', f) and f not in made: os.remove(os.path.join(DOCS, f)); print('docs site: removed stale', f)
    return n


if __name__ == '__main__':
    print('docs site: %d pages' % build())
