#!/usr/bin/env python3
"""Calculators: the browser script and the page generator must print the same numbers.   python3 tools/calcverify.py   (exit 1 on any difference)

For every calculator page (pages/calculators/<name>/index.html) it opens the page in headless Chrome, sets the inputs to several sets (the defaults, every minimum, every
maximum, values in between, values far above the maximum that the calculator must clamp), lets the script run, and reads back what the script printed: every output text, the
donut arcs, the columns and the year table. It prints the same page's own markup for those inputs with src/calc_engine.py (the arithmetic of the first answer on every page)
and compares the two. A difference means a formula in foundations/ds.js (initCalculator) and in src/calc_engine.py have drifted apart."""
import html, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src')); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import calc_engine as E
import calc_content as C
import calculators as K
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')

JS = r'''<script>addEventListener("load",function(){setTimeout(function(){
var CASES=%s, out=[];
function setIn(k,v){var g=document.querySelector('[data-seg="'+k+'"]');
 if(g){var b=g.querySelector('[data-value="'+v+'"]');if(b)b.click();return}
 var n=document.querySelector('[data-in="'+k+'"]');n.value=v;n.dispatchEvent(new Event('input',{bubbles:true}));n.dispatchEvent(new Event('change',{bubbles:true}))}
function grab(){var o={};document.querySelectorAll('[data-o]').forEach(function(e){var n=e.getAttribute('data-o');if(n==='bars'||n==='rows')return;(o[n]=o[n]||[]).push(e.textContent)});
 var bars=document.querySelector('[data-o="bars"]'),rows=document.querySelector('[data-o="rows"]'),dn=document.querySelector('.ds-donut');
 return {o:o,bars:bars?bars.innerHTML:'',label:null,rows:rows?rows.innerHTML:'',
  arcs:[].map.call(document.querySelectorAll('.ds-donut-slice'),function(e){return e.getAttribute('style')}),
  donut:dn?dn.getAttribute('aria-label'):'',
  split:(function(){var b=document.querySelector('[data-split]');return b?[b.hidden,[].map.call(b.querySelectorAll('.ds-bar>i'),function(e){return e.style.getPropertyValue('--v').replace(/\s/g,'')}),b.querySelector('.ds-bar').getAttribute('aria-label')]:null})(),
  viz:[].map.call(document.querySelectorAll('[data-bar]>i,.ds-calculator-opt'),function(e){return e.tagName==='I'?e.style.getPropertyValue('--v').replace(/\s/g,''):(e.classList.contains('is-best')?'best':'-')+e.querySelector('i').style.getPropertyValue('--v').replace(/\s/g,'')}),
  loss:document.querySelector('.ds-calculator').classList.contains('is-loss')}}
CASES.forEach(function(c){for(var k in c)setIn(k,c[k]);
 out.push(grab());});
var p=document.createElement('pre');p.id='cv';p.textContent=JSON.stringify(out);document.body.appendChild(p)},300)})</script></body>'''


def cases(spec):
    ins = [i for i in spec['inputs'] if i.get('t') != 'seg']
    segs = [i for i in spec['inputs'] if i.get('t') == 'seg']
    if segs:   # a breakdown calculator: every choice, each with the defaults, the extremes and clamped values
        mid = lambda i, f: min(i['max'], max(i['min'], round((i['min'] + f * (i['max'] - i['min'])) / i['step']) * i['step']))
        base = [{}, {i['k']: i['min'] for i in ins}, {i['k']: i['max'] for i in ins}, {i['k']: i['max'] * 3 for i in ins}, {i['k']: i['min'] / 2 if i['min'] else -5 for i in ins}] + [{i['k']: mid(i, f) for i in ins} for f in (.05, .13, .21, .37, .55, .81)]
        full = lambda c: dict({i['k']: i['val'] for i in spec['inputs']}, **c)   # the page keeps the last case's values, so every case names every input
        out = [full(b) for b in base]
        for sg in segs:
            for v, _ in sg['opts']:
                for b in base[:4] + base[5:]: out.append(full(dict(b, **{sg['k']: v})))
        return out
    mid = lambda i, f: min(i['max'], max(i['min'], round((i['min'] + f * (i['max'] - i['min'])) / i['step']) * i['step']))
    return [{}, {i['k']: i['min'] for i in ins}, {i['k']: i['max'] for i in ins}, {i['k']: mid(i, .37) for i in ins}, {i['k']: mid(i, .81) for i in ins},
            {i['k']: i['max'] * 3 for i in ins}, {i['k']: i['min'] / 2 if i['min'] else -5 for i in ins}] + ([{'amt': 5000000, 'fin': 1000000, 'yrs': 7}] if any(i['k'] == 'fin' for i in ins) else [])   # a final value below the initial one: the CAGR's loss


def norm(s): return re.sub(r'\s', '', html.unescape(s)).replace(';"', '"')


def _outs(card):
    o = {}
    for m in re.finditer(r'<(\w+)[^>]*data-o="([\w-]+)"[^>]*>(.*?)</\1>', card, re.S):
        o.setdefault(m.group(2), []).append(html.unescape(re.sub(r'<[^>]+>', '', m.group(3))))
    return o


def _viz(card):
    """The comparison's bars and which option is marked best, in page order (the script reads the same from the page)."""
    out = []
    for m in re.finditer(r'data-bar="[\d-]+"[^>]*><i style="--v:([\d.]+%)"|class="ds-calculator-opt( is-best)?"[^>]*>.*?<i style="--v:([\d.]+%)"', card, re.S):
        out.append(m.group(1) if m.group(1) else ('best' if m.group(2) else '-') + m.group(3))
    return out


def expected(slug, case):
    pg = C.PAGES[slug]; spec = E.SPECS[slug]
    vals = {i['k']: case.get(i['k'], i['val']) for i in spec['inputs']}
    res = E.run(spec, vals)
    card = K.calc_card(slug, spec, res, pg)
    sp = re.search(r'<div class="ds-calculator-split" data-split( hidden)?>.*?aria-label="([^"]*)"><i style="--v:([\d.]+%)"></i><i style="--v:([\d.]+%)"></i>', card, re.S)
    split = [bool(sp.group(1)), [sp.group(3), sp.group(4)], html.unescape(sp.group(2))] if sp else None
    loss = 'is-loss' in re.search(r'class="ds-card ds-calculator([^"]*)"', card).group(1)
    viz = _viz(card)
    if spec['kind'] in E.TOOLS: return dict(o=_outs(card), bars='', rows='', arcs=[], donut='', label=None, split=split, loss=loss, viz=viz)
    o = {}
    for m in re.finditer(r'<(\w+)[^>]*data-o="([\w-]+)"[^>]*>(.*?)</\1>', card, re.S):
        if m.group(2) in ('bars', 'rows'): continue
        o.setdefault(m.group(2), []).append(html.unescape(re.sub(r'<[^>]+>', '', m.group(3))))
    bars = re.search(r'data-o="bars"[^>]*>(.*?)</div>', card, re.S).group(1)
    rows = re.search(r'data-o="rows">(.*?)</tbody>', card, re.S).group(1)
    arcs = re.findall(r'<circle class="ds-donut-slice[^>]*style="([^"]+)"', card)
    donut = re.search(r'class="ds-donut ds-donut--lg" role="img" aria-label="([^"]+)"', card).group(1)
    label = None   # the chart's own label is fixed text; the keys, the axis, the caption and the columns are compared below
    if pg.get('ins'):
        w = E.words(spec, res)
        x = K.insights(res, w)
        for k, t in enumerate(pg['ins']):
            o['i-l-%d' % k] = [E.fill(t['l'], x)]; o['i-v-%d' % k] = [E.fill(t['v'], x)]; o['i-n-%d' % k] = [E.fill(t['n'], x)]
    return dict(o=o, bars=bars, rows=rows, arcs=arcs, donut=html.unescape(donut), label=label, split=split, loss=loss, viz=viz)


def run_page(slug):
    spec = E.SPECS[slug]; cs = cases(spec)
    page = os.path.join(ROOT, 'pages', 'calculators', slug, 'index.html')
    tmp = os.path.join(os.path.dirname(page), '__cv%d.check.html' % os.getpid())
    open(tmp, 'w').write(open(page).read().replace('</body>', JS % json.dumps(cs), 1))
    try:
        p = subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={os.environ.get("TMPDIR", "/tmp")}/chcv{os.getpid()}', '--window-size=1280,900', '--virtual-time-budget=20000', '--dump-dom', 'file://' + tmp.replace(' ', '%20')],
                           capture_output=True, text=True, timeout=180)
    finally:
        os.unlink(tmp)
    m = re.search(r'<pre id="cv">(.*?)</pre>', p.stdout, re.S)
    if not m: return cs, None, ['the page did not report (script error?) ' + p.stderr[-160:]]
    got = json.loads(html.unescape(m.group(1)))
    bad = []
    for n, (c, g) in enumerate(zip(cs, got)):
        e = expected(slug, c)
        tag = f'{slug} case {n} {json.dumps(c)[:90]}'
        for k in sorted(set(e['o']) | set(g['o'])):
            if e['o'].get(k) != g['o'].get(k): bad.append(f'{tag}: [{k}] page {e["o"].get(k)} != script {g["o"].get(k)}')
        if norm(e['bars']) != norm(g['bars']): bad.append(f'{tag}: columns differ\n   page   {norm(e["bars"])[:240]}\n   script {norm(g["bars"])[:240]}')
        if norm(e['rows']) != norm(g['rows']): bad.append(f'{tag}: year table differs')
        if [norm(a).rstrip(';') for a in e['arcs']] != [norm(a).rstrip(';') for a in g['arcs']]: bad.append(f'{tag}: donut arcs {e["arcs"]} != {g["arcs"]}')
        if e['donut'] != g['donut']: bad.append(f'{tag}: donut label {e["donut"]!r} != {g["donut"]!r}')
        if e['viz'] != g['viz']: bad.append(f'{tag}: bars and best card page {e["viz"]} != script {g["viz"]}')
        if e['loss'] != g['loss']: bad.append(f'{tag}: loss state page {e["loss"]} != script {g["loss"]}')
        if e['split'] != g['split'] and not (e['split'] and g['split'] and e['split'][0] and g['split'][0]): bad.append(f'{tag}: split bar page {e["split"]} != script {g["split"]}')
        if e['label'] != g['label']: bad.append(f'{tag}: chart label {e["label"]!r} != {g["label"]!r}')
    return cs, got, bad


def run():
    if not os.path.exists(CHROME): return None
    bad = []; n = 0
    for slug in C.PAGES:
        cs, got, b = run_page(slug); bad += b; n += len(cs)
    return n, bad


if __name__ == '__main__':
    r = run()
    if r is None: print('calcverify: skipped (no Chrome)'); sys.exit(0)
    n, bad = r
    for b in bad[:30]: print('FAIL', b)
    print(f'calcverify: {len(C.PAGES)} calculators, {n} input sets, {len(bad)} differences')
    sys.exit(1 if bad else 0)
