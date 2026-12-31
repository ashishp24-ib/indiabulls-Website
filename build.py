#!/usr/bin/env python3
"""Build the design system into dist/.   python3 build.py

1. Gates: icons generated, tokens + contrast (tools/tokens.py), lint (tools/lint_css.py), markup check (tools/ds_check.py). The build stops on any failure.
2. dist/design-system.css = foundations/tokens.css + icons.css (generated) + base.css + every components/*/*.css + patterns/*/*.css
3. Size budget gate: gzipped CSS must stay under BUDGET_KB.
4. dist/fonts/. 5. tools/audit.py: contrast audit in headless Chrome (skip with --no-audit). = foundations/fonts/
Docs and pages are added to this build as they are written.
"""
import re, glob, gzip, hashlib, os, shutil, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tokens, lint_css, icons, ds_check, gallery, docsite, audit, smoke, responsive, pagecheck

icons.write()
bad = tokens.check()
if bad: sys.exit('tokens failed:\n  ' + '\n  '.join(bad))
bad = lint_css.run()
if bad: sys.exit('lint failed:\n  ' + '\n  '.join(bad))

bad = ds_check.run()
if bad: sys.exit('markup check failed:\n  ' + '\n  '.join(bad))

# Pages are built from the system (src/build.py); they must exist before the markup gate and the browser gates run.
sys.path.insert(0, os.path.join(ROOT, 'src'))
import build as pages_build
_n, _names = pages_build.write()
print(f'pages/: {", ".join(n for n in _names if not n.startswith(("gold-rates/", "silver-rates/")))}, {sum(1 for n in _names if n.startswith("gold-rates/"))} gold pages and {sum(1 for n in _names if n.startswith("silver-rates/"))} silver pages ({_n:,} bytes)')
import goldcheck   # every gold page, without a browser (the browser gates open a sample of them)
_gn, _ge = goldcheck.run()
if _ge: sys.exit('gold pages check failed:\n  ' + '\n  '.join(_ge[:20]))
print(f'goldcheck ok: {_gn} gold and silver pages')
bad = ds_check.run()
if bad: sys.exit('markup check failed:\n  ' + '\n  '.join(bad))

DIST = os.path.join(ROOT, 'dist'); os.makedirs(DIST, exist_ok=True)
parts = [os.path.join(ROOT, 'foundations', 'tokens.css'), os.path.join(ROOT, 'foundations', 'icons.css'), os.path.join(ROOT, 'foundations', 'base.css')]
parts += sorted(glob.glob(os.path.join(ROOT, 'components', '**', '*.css'), recursive=True))
parts += sorted(glob.glob(os.path.join(ROOT, 'patterns', '**', '*.css'), recursive=True))
css = '\n'.join(open(p).read() for p in parts if os.path.exists(p))
css = re.sub(r'\n\s*\n+', '\n', re.sub(r'/\*.*?\*/', '', css, flags=re.S))   # the shipped file has no comments (the sources keep them); the budget measures what ships
css = re.sub(r'[ \t]+\n', '\n', css)   # nor the spaces those comments leave at the ends of lines
BUDGET_KB = 38   # gzipped CSS for the whole system (DIRECTION.md: speed). Raised from 37 for the open-in-new icon on the IPO offer document link (owner asked for it, 23 Dec 2026). Raised from 36 in 0.36.0 (IPO list cards and the calendar list scroll cue on the IPO page). Raised from 35 in 0.32.0 (the calendar component for the IPO page). Raised from 30 in 0.16.0 (seven components for the four stock sub-pages) and from 34 in 0.27.0 (the calculators: phone layout, chart colours)
gz = len(gzip.compress(css.encode(), 9))
if gz > BUDGET_KB * 1024: sys.exit(f'size budget failed: design-system.css is {gz/1024:.1f} KB gzipped, budget {BUDGET_KB} KB')
open(os.path.join(DIST, 'design-system.css'), 'w').write(css)
fonts = os.path.join(DIST, 'fonts'); shutil.rmtree(fonts, ignore_errors=True); shutil.copytree(os.path.join(ROOT, 'foundations', 'fonts'), fonts)
ims = os.path.join(DIST, 'images'); shutil.rmtree(ims, ignore_errors=True); shutil.copytree(os.path.join(ROOT, 'foundations', 'images'), ims)   # page icons (gold, silver, Nifty)
docs_ = os.path.join(DIST, 'files'); shutil.rmtree(docs_, ignore_errors=True); shutil.copytree(os.path.join(ROOT, 'foundations', 'files'), docs_)   # offer documents the IPO pages link to
shutil.copyfile(os.path.join(ROOT, 'foundations', 'ds.js'), os.path.join(DIST, 'design-system.js'))
print(f'docs/components.html: {gallery.build()} components')
print(f'docs site: {docsite.build()} pages')
print(f'dist/design-system.css: {len(css):,} bytes ({gz/1024:.1f} KB gzipped, budget {BUDGET_KB}) from {len(parts)} files, v={hashlib.md5(css.encode()).hexdigest()[:8]}')

# 5. Browser audit (needs Chrome; skipped without it): text contrast of every component, light and dark.
r = audit.run() if '--no-audit' not in sys.argv else None
if r is None: print('audit: skipped')
else:
    if r[1]: sys.exit('accessibility audit failed:\n  ' + '\n  '.join(r[1]))
    print(f'audit ok: {r[0]} text elements pass WCAG AA contrast in light and dark')

# 6. Interaction smoke test (needs Chrome; skipped without it): chips glide, chart hover and keyboard, period and type switching, toggles, theme.
r = smoke.run() if '--no-audit' not in sys.argv else None
if r is None: print('smoke: skipped')
else:
    if r[1]: sys.exit('smoke test failed:\n  ' + '\n  '.join(r[1]))
    print(f'smoke ok: {len(r[0])} interaction checks pass')

# 6b. Calculators: the script in foundations/ds.js and the page generator (src/calc_engine.py) must print the same numbers for the same inputs (needs Chrome).
import calcverify
r = calcverify.run() if '--no-audit' not in sys.argv else None
if r is None: print('calcverify: skipped')
else:
    if r[1]: sys.exit('calculator check failed:\n  ' + '\n  '.join(r[1][:20]))
    print(f'calcverify ok: {len(calcverify.C.PAGES)} calculators, {r[0]} input sets, the script and the page agree')

# 7. Responsive gate (needs Chrome; skipped without it): every demo at 360, 390, 768, 1024 and 1280px, no overflow, off-screen content or clipped text.
r = responsive.run() if '--no-audit' not in sys.argv else None
if r is None: print('responsive: skipped')
else:
    if r[1]: sys.exit('responsive check failed:\n  ' + '\n  '.join(r[1]))
    print(f'responsive ok: {r[0]} demo views at 360, 390, 768, 1024, 1280px')
