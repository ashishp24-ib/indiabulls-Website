"""Corrects 1, 3 and 5 year returns in src/mf_all.json for unit splits and consolidations.
A fund that splits one unit into ten shows a NAV a tenth the size overnight; read plainly, that is a 90% loss.
Every ETF, and any scheme far from its category's median, is recomputed from its full NAV history with those jumps taken out.
Run after refreshing mf_all.json: python3 tools/mf_splits.py"""
import collections, datetime as dt, json, os, statistics, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'mf_all.json')
RATIOS = [2, 5, 10, 20, 50, 100, 1000]
CACHE = os.environ.get('MF_NAV_CACHE')      # a folder to keep downloaded histories in, so a second run is quick
YEARS = {'r1': 1, 'r3': 3, 'r5': 5}


def suspects(funds):
    groups, out = collections.defaultdict(list), {}
    for f in funds: groups[f['cat']].append(f)
    for cat, fs in groups.items():
        for key in YEARS:
            got = [f[key] for f in fs if f[key] is not None]
            if not got: continue
            mid = statistics.median(got); spread = statistics.median(abs(x - mid) for x in got) or 0.05
            for f in fs:
                if f[key] is not None and ('ETF' in cat or abs(f[key]) > 40 or (abs(f[key] - mid) > 8 * spread and abs(f[key] - mid) > 3)):
                    out[f['code']] = f
    return list(out.values())


def history(code):
    kept = CACHE and os.path.join(CACHE, f'{code}.json')
    if kept and os.path.exists(kept):
        return [(dt.date.fromisoformat(d), v) for d, v in json.load(open(kept))]
    rows = fetch(code)
    if rows and kept:
        json.dump([(d.isoformat(), v) for d, v in rows], open(kept, 'w'))
    return rows


def fetch(code):
    for wait in (1, 3, 8):
        try:
            with urllib.request.urlopen(f'https://api.mfapi.in/mf/{code}', timeout=60) as r:
                rows = json.load(r)['data']
            return sorted((dt.datetime.strptime(x['date'], '%d-%m-%Y').date(), float(x['nav'])) for x in rows if float(x['nav']) > 0)
        except Exception:
            time.sleep(wait)
    return None


def ratio_of(a, b, etf):
    """The split ratio between two NAVs in a row, or 1. A split leaves the day's own move, up to 12% here, on top of a round ratio.
    Outside ETFs only 10 and above count: a debt fund's NAV can really halve on a default and double on a recovery."""
    big, small = max(a, b), min(a, b)
    for r in RATIOS if etf else [x for x in RATIOS if x >= 10]:
        if abs(big / small / r - 1) < 0.12: return r if a > b else 1 / r
    return 1


def recompute(f):
    h = history(f['code'])
    if not h: return f, None, None
    h = [x for x in h if x[0] <= dt.date.fromisoformat(f['date'])]
    splits, factor, adj = [], 1.0, [h[-1]]
    for i in range(len(h) - 1, 0, -1):      # walk back from today, scaling older NAVs to today's units
        r = ratio_of(h[i - 1][1], h[i][1], 'ETF' in f['cat'])
        if r != 1: factor /= r; splits.append((h[i][0].isoformat(), r))
        adj.append((h[i - 1][0], h[i - 1][1] * factor))
    adj.reverse()
    end, out = adj[-1], {}
    for key, n in YEARS.items():
        then = end[0].replace(year=end[0].year - n, day=min(end[0].day, 28))      # the same start day as every other return in the file
        past = [x for x in adj if x[0] <= then]
        out[key] = round(((end[1] / past[-1][1]) ** (1 / n) - 1) * 100, 2) if past and (then - past[-1][0]).days <= 10 else None
    return f, out, splits


if __name__ == '__main__':
    data = json.load(open(FILE, encoding='utf-8'))
    todo = suspects(data['funds']); changed = failed = 0
    with ThreadPoolExecutor(8) as pool:
        for f, new, splits in pool.map(recompute, todo):
            if new is None: failed += 1; print('no history', f['name']); continue
            old = {k: f[k] for k in YEARS}
            moved = [k for k in YEARS if old[k] is not None and new[k] is not None and abs(old[k] - new[k]) > 0.05]
            if splits and moved:
                changed += 1; print(f['name'], splits, old, '->', new)
                if '--dry' not in sys.argv: f.update({k: new[k] for k in moved})
            elif moved: print('differs, no split found, left alone:', f['name'], old, new)
    print(f'{len(todo)} checked, {changed} corrected, {failed} without history')
    if '--dry' not in sys.argv:
        json.dump(data, open(FILE, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
