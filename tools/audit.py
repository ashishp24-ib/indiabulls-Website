#!/usr/bin/env python3
"""Interim accessibility audit: text contrast of every component, light and dark, in headless Chrome.
  python3 tools/audit.py        exits 1 if any text fails WCAG AA contrast.
Needs Google Chrome (macOS app path below). Axe itself is still pending (no Node here); this covers contrast, the most common failure."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pagecheck

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')


PAGES = ['components.html', 'patterns.html', 'frames/bottom-bar.html', 'index.html', 'foundations.html', 'direction.html', 'component-stat.html']   # frames hold the phone-only patterns


def run():
    with pagecheck.copies() as pcs:
        return _run(pcs)


def _run(pcs):
    if not os.path.exists(CHROME): return None
    bad = []; checked = 0
    targets = [(f'file://{ROOT}/docs/{p}', p) for p in PAGES] + [(f'file://{p}', os.path.relpath(p, ROOT)) for p in pcs]   # docs pages, then the built pages
    for theme, (base, page) in [(t, g) for t in ('light', 'dark') for g in targets]:
        url = f'{base}?theme={theme}&audit=1'
        out = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--window-size=1280,900', '--virtual-time-budget=6000', '--dump-dom', url],
                             capture_output=True, text=True, timeout=120).stdout
        m = re.search(r'<pre id="audit-result">(.*?)</pre>', out, re.S)
        if not m: bad.append(f'{theme} {page}: audit did not run'); continue
        r = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>'))
        checked += r['checked']
        bad += [f"{theme} {page}: {f['ratio']}:1 (needs {f['need']}) {f['el']} \"{f['text']}\"" for f in r['failures']]
    # tap targets at phone width (a 500px window is below every phone breakpoint)
    taps = 0
    for base, page in targets:
        url = f'{base}?theme=light&audit=1'
        out = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--window-size=500,900', '--virtual-time-budget=6000', '--dump-dom', url], capture_output=True, text=True, timeout=120).stdout
        m = re.search(r'<pre id="audit-result">(.*?)</pre>', out, re.S)
        if m:
            r = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>'))
            bad += [f"phone tap target {t['size']} (needs 44x44) on {page}: {t['el']} \"{t['text']}\"" for t in r['taps']]
            taps += r['tapChecked']
    print(f'tap targets checked: {taps}')
    return checked, bad


if __name__ == '__main__':
    r = run()
    if r is None: print('audit skipped: Chrome not found (set CHROME=...)'); sys.exit(0)
    checked, bad = r
    print('\n'.join(bad) if bad else f'audit ok: {checked} text elements pass WCAG AA contrast in light and dark')
    sys.exit(1 if bad else 0)
