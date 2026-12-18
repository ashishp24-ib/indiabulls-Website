#!/usr/bin/env python3
"""Markup gate for component demos (components/**/*.html, patterns/**/*.html, pages/**/*.html).
  1. unknown class: every ds-* class used in markup must be defined in the built CSS (dist/design-system.css is not needed: reads the sources).
  2. icon-only buttons: a <button> or <a> with no visible text must have aria-label.
  3. inline style may only set custom properties (style="--v:62%"): that is how data (a bar width) reaches a component. No other inline style.
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def css_sources():
    fs = [os.path.join(ROOT, 'foundations', n) for n in ('tokens.css', 'icons.css', 'base.css')]
    fs += sorted(glob.glob(os.path.join(ROOT, 'components', '**', '*.css'), recursive=True))
    fs += sorted(glob.glob(os.path.join(ROOT, 'patterns', '**', '*.css'), recursive=True))
    return ''.join(open(f).read() for f in fs if os.path.exists(f))


def clashes():
    """A class name defined as a base rule (`.ds-x{`) in two different folders means two components fight over it (the bar chart track and the bottom bar both had `.ds-bar`)."""
    owner, bad = {}, []
    for f in sorted(glob.glob(os.path.join(ROOT, 'components', '**', '*.css'), recursive=True) + glob.glob(os.path.join(ROOT, 'patterns', '**', '*.css'), recursive=True)):
        folder = os.path.relpath(os.path.dirname(f), ROOT)
        css = re.sub(r'/\*.*?\*/', '', open(f).read(), flags=re.S)
        for c in set(re.findall(r'(?:^|[}{;])\s*\.(ds-[\w-]+)\s*\{', css)):
            if c in owner and owner[c] != folder: bad.append(f'class {c} is defined in both {owner[c]} and {folder}')
            owner.setdefault(c, folder)
    return bad


def sync():
    """Pages and the system stay in step (0.20.0). For now the pages are the reference: when they differ, the demos and specs are updated to match them.
      1. a page uses only ds- classes and state classes (is-*, has-*); a demo may add doc-* layout helpers.
      2. every ds- class and data-ds-* hook a page uses is shown in at least one component or pattern demo.
      3. every data-ds-* hook a page uses is named in a spec (.md).
      4. no dead CSS: every class the system defines is used by a page, a demo, the script, or the docs site."""
    rd = lambda f: open(f).read()
    g = lambda pat: sorted(glob.glob(os.path.join(ROOT, pat), recursive=True))
    cls = lambda h: set(c for m in re.findall(r'class="([^"]*)"', h) for c in m.split())
    hooks = lambda h: set(re.findall(r'\s(data-ds-[\w-]+)', h))
    pages = {os.path.relpath(f, ROOT): rd(f) for f in g('pages/**/*.html')}
    demos = {os.path.relpath(f, ROOT): rd(f) for f in g('components/*/*.html') + g('patterns/*/*.html')}
    specs = ''.join(rd(f) for f in g('components/*/*.md') + g('patterns/*/*.md'))
    js = rd(os.path.join(ROOT, 'foundations', 'ds.js'))
    docs = rd(os.path.join(ROOT, 'tools', 'docsite.py')) + rd(os.path.join(ROOT, 'tools', 'gallery.py'))
    bad = []
    state = re.compile(r'(is|has)-[\w-]+$')
    for f, h in list(pages.items()) + list(demos.items()):
        for c in sorted(cls(h)):
            if c.startswith('ds-') or state.match(c) or (f in demos and c.startswith('doc-')): continue
            bad.append(f'{f}: class "{c}" is not a ds- class (pages use the system only)')
    pc = set().union(*map(cls, pages.values())); ph = set().union(*map(hooks, pages.values()))
    dc = set().union(*map(cls, demos.values())); dh = set().union(*map(hooks, demos.values()))
    for c in sorted(x for x in pc - dc if x.startswith('ds-') and x != 'ds-page'):   # ds-page is the body class of every gallery frame
        bad.append(f'class {c} is used on the pages but shown in no demo: add the page markup to its demo')
    for a in sorted(ph - dh): bad.append(f'hook {a} is used on the pages but shown in no demo')
    for a in sorted(ph):
        if a not in specs: bad.append(f'hook {a} is used on the pages but named in no spec: add it under "Script hooks"')
    css = re.sub(r'/\*.*?\*/', '', css_sources(), flags=re.S)
    used = pc | dc | set(re.findall(r'ds-[\w-]+', js)) | set(re.findall(r'ds-[\w-]+', docs))
    for c in sorted(set(re.findall(r'\.(ds-[\w-]+)', css)) - used):
        base, _, mod = c.partition('--')
        if mod and base in js and "'--" + mod + "'" in js: continue   # built in the script: 'ds-price-chart-body' + '--down'
        if c.startswith('ds-t-') and 'ds-t-[' in docs: continue   # the foundations page prints every type role class it finds in base.css
        bad.append(f'class {c} is defined but used by no page, demo, script or docs page: remove it, or show it in a demo')
    return bad


def run():
    css = re.sub(r'/\*.*?\*/', '', css_sources(), flags=re.S)
    defined = set(re.findall(r'\.(ds-[\w-]+)', css))
    bad = clashes() + sync()
    for pat in ('components/**/*.html', 'patterns/**/*.html', 'pages/**/*.html'):
        for f in sorted(glob.glob(os.path.join(ROOT, pat), recursive=True)):
            h = open(f).read(); rel = os.path.relpath(f, ROOT)
            for cls in sorted(set(c for m in re.findall(r'class="([^"]*)"', h) for c in m.split() if c.startswith('ds-'))):
                if cls not in defined: bad.append(f'{rel}: unknown class {cls}')
            for tag, attrs, inner in re.findall(r'<(button|a)\b([^>]*)>(.*?)</\1>', h, flags=re.S):
                text = re.sub(r'<[^>]+>', '', inner).strip()
                if not text and 'aria-label' not in attrs: bad.append(f'{rel}: <{tag}> has no text and no aria-label')
            for st in re.findall(r'\sstyle="([^"]*)"', h):
                if not re.fullmatch(r'\s*(--[\w-]+\s*:[^;]+;?\s*)+', st): bad.append(f'{rel}: inline style "{st}" (only custom properties allowed)')
    return bad


if __name__ == '__main__':
    b = run()
    print('\n'.join(b) if b else 'ds_check ok')
    raise SystemExit(1 if b else 0)
