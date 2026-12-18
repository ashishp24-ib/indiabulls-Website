#!/usr/bin/env python3
"""Lint for components, patterns and base (everything except tokens.css). Zero tolerance: no baseline, no ratchet.

HARD rules
  colour    no #hex, rgb(), hsl(), oklch() (use a token)
  important no !important
  z-index   no raw numbers (use a --z-* token)
  grid      every length is 0, 1px, 2px or a multiple of 4px
            exempt: font-size (type scale), box-shadow/filter, mask/gradient, @media breakpoints, radius 999px+, calc() factors
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ([os.path.join(ROOT, 'foundations', 'base.css')]
         + sorted(glob.glob(os.path.join(ROOT, 'components', '**', '*.css'), recursive=True))
         + sorted(glob.glob(os.path.join(ROOT, 'patterns', '**', '*.css'), recursive=True)))
COLOUR = re.compile(r'#[0-9a-fA-F]{3,8}\b|\b(?:rgb|rgba|hsl|hsla|oklch)\(')
LEN = re.compile(r'(-?\d*\.?\d+)px')
EXEMPT_PROP = re.compile(r'^(font-size|box-shadow|filter|backdrop-filter|-webkit-mask|mask|background|background-image|clip-path|line-height|letter-spacing|stroke-width|outline-offset)$')


def strip_comments(s): return re.sub(r'/\*.*?\*/', '', s, flags=re.S)


def run():
    bad = []
    for f in FILES:
        if not os.path.exists(f): continue
        css = strip_comments(open(f).read())
        rel = os.path.relpath(f, ROOT)
        css = re.sub(r'@media[^{]*\{', '{', css)         # breakpoints are exempt
        for m in re.finditer(r'([\w-]+)\s*:\s*([^;{}]+)', css):
            prop, val = m.group(1), m.group(2)
            if prop.startswith('--'): continue
            if COLOUR.search(val): bad.append(f'{rel}: raw colour in "{prop}: {val.strip()[:50]}"')
            if '!important' in val: bad.append(f'{rel}: !important in "{prop}"')
            if prop == 'z-index' and re.match(r'^\s*-?\d', val): bad.append(f'{rel}: raw z-index "{val.strip()}"')
            if EXEMPT_PROP.match(prop): continue
            if prop == 'border-radius' and re.search(r'\b9{3,}px', val): continue
            for n in LEN.findall(re.sub(r'calc\([^)]*\)', '', val)):
                v = float(n)
                if v in (0, 1, 2) or v % 4 == 0: continue
                bad.append(f'{rel}: off-grid {n}px in "{prop}: {val.strip()[:50]}"')
    return bad


if __name__ == '__main__':
    b = run()
    if b: print('\n'.join(b)); sys.exit(1)
    print('lint ok')
