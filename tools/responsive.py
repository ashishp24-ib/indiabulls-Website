#!/usr/bin/env python3
"""Responsive gate: every component and pattern demo is opened at 360, 390, 768, 1024 and 1280px (real iframe widths, so media queries behave as for a visitor)
and measured by tools/measure.js. Fails on horizontal page overflow, content past the screen edge outside a scroll box, and clipped text.
  python3 tools/responsive.py          (needs Chrome; skipped without it)"""
import glob, json, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pagecheck
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
WIDTHS = (360, 390, 768, 1024, 1280)


def harness(width, demos):
    frames = ''.join(f'<iframe src="file://{d}?measure=1" style="width:{width}px;height:900px;border:0;display:block"></iframe>' for d in demos)
    return f'''<!DOCTYPE html><meta charset="utf-8"><body style="margin:0">{frames}<script>var res=[];addEventListener("message",function(e){{if(e.data&&e.data.ds==="measure"){{res.push(e.data);var p=document.getElementById("out");if(!p){{p=document.createElement("pre");p.id="out";document.body.appendChild(p)}}p.textContent=JSON.stringify(res)}}}})</script>'''


def run():
    with pagecheck.copies() as pcs:
        return _run(pcs)


def _run(pcs):
    if not os.path.exists(CHROME): return None
    demos = sorted(glob.glob(os.path.join(ROOT, 'docs', 'demo-*.html'))) + list(pcs)   # demos, then the built pages
    bad, checked = [], 0
    for w in WIDTHS:
        for i in range(0, len(demos), 10):   # ten frames per page keeps the headless run quick and steady
            chunk = demos[i:i + 10]
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f: f.write(harness(w, chunk)); path = f.name
            out = subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--window-size={max(w, 500)},900', '--virtual-time-budget=20000', '--dump-dom', 'file://' + path], capture_output=True, text=True, timeout=240).stdout
            os.unlink(path)
            m = re.search(r'<pre id="out">(.*?)</pre>', out, re.S)
            if not m: bad.append(f'{w}px: no result for {len(chunk)} demos'); continue
            res = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>'))
            checked += len(res)
            if len(res) < len(chunk): bad.append(f'{w}px: only {len(res)} of {len(chunk)} demos reported')
            for r in res:
                if r['pageOverflow']: bad.append(f"{w}px {r['id']}: page scrolls sideways (content {r['pageOverflow']}px wide)")
                for it in r['issues']: bad.append(f"{w}px {r['id']}: {it['k']} {it['el']} " + (f"(right edge {it['right']}px, screen {it['vw']}px)" if it['k'] == 'off-screen' else f"(content {it['scroll']}px in {it['box']}px)"))
    return checked, bad


if __name__ == '__main__':
    r = run()
    if r is None: print('responsive skipped: Chrome not found'); sys.exit(0)
    checked, bad = r
    print('\n'.join(bad) if bad else f'responsive ok: {checked} demo views at {", ".join(map(str, WIDTHS))}px')
    sys.exit(1 if bad else 0)
