#!/usr/bin/env python3
"""Interaction smoke test in headless Chrome: python3 tools/smoke.py  (exit 1 on any failure). Covers the shared script: chips glide, reveal, chart hover/keyboard/period/type, bar select, toggles, count-up, theme."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pagecheck
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')

def run_url(url):
    if not os.path.exists(CHROME): return None
    p = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--enable-logging=stderr', '--v=0', '--window-size=1280,7000', '--virtual-time-budget=45000', '--dump-dom', url], capture_output=True, text=True, timeout=180)
    m = re.search(r'<pre id="smoke-result">(.*?)</pre>', p.stdout, re.S)
    bad = []
    errs = [l for l in p.stderr.splitlines() if 'CONSOLE' in l and ('Uncaught' in l or 'ERROR' in l.upper().split('CONSOLE')[1][:12])]
    bad += ['browser console: ' + e[-160:] for e in errs]
    if not m: return [], bad + ['smoke test did not finish']
    r = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>'))
    bad += [f"FAIL {t['name']}: {t.get('info')}" for t in r if not t['pass']]
    return r, bad

def run():
    """Components page (only the sections that have interactions, to keep it fast) and the patterns page."""
    a = run_url(f'file://{ROOT}/docs/components.html?smoke=1&only=price-chart,bar-chart,legend,donut,stat,icon-button,chips,tabs,accordion,info,tick,to-top,toast,clamp,search')
    if a is None: return None
    b = run_url(f'file://{ROOT}/docs/patterns.html?smoke=patterns')
    res, bad = a[0] + b[0], a[1] + b[1]
    with pagecheck.copies() as pcs:   # the built pages, driven as a visitor would
        for pc in pcs:
            c = run_url(f'file://{pc}?smoke=1'); res += c[0]; bad += c[1]
    return res, bad


if __name__ == '__main__':
    r = run()
    if r is None: print('smoke skipped: Chrome not found'); sys.exit(0)
    res, bad = r
    for t in res: print(('ok   ' if t['pass'] else 'FAIL ') + t['name'])
    print('\n'.join(bad) if bad else f'smoke ok: {len(res)} interaction checks pass')
    sys.exit(1 if bad else 0)
