"""One logo tile for every list that names a company, a fund house, a bank or an index.

The pictures are the company logos on the image server, by stock symbol; a fund house shows its listed company's (or its parent bank's) logo. A name with no picture there keeps the
system's letter tile, and so does a picture that fails to load."""
import html, re
from urllib.parse import quote

CDN = 'https://image.ibullssecurities.com/company-logos/80/'
# how a name starts -> the symbol whose logo it shows. Each symbol here has a picture on the server; the longest start wins ('HDFC Bank' before 'HDFC').
BRANDS = {
    'HDFC Bank': 'hdfcbank', 'HDFC': 'hdfcamc', 'SBI': 'sbin', 'State Bank': 'sbin', 'ICICI Prudential': 'iciciamc', 'ICICI': 'icicibank', 'Nippon': 'nam-india', 'Axis': 'axisbank',
    'Kotak': 'kotakbank', 'Aditya Birla': 'abslamc', 'UTI': 'utiamc', 'Tata': 'tatainvest', 'Motilal Oswal': 'motilalofs', 'Edelweiss': 'edelweiss',
    'PNB': 'pnb', 'Punjab National': 'pnb', 'Bank of Baroda': 'bankbaroda', 'Canara': 'canbk', 'Union Bank': 'unionbank', 'IDBI': 'idbi', 'IDFC First': 'idfcfirstb', 'IndusInd': 'indusindbk',
    'Yes Bank': 'yesbank', 'RBL': 'rblbank', 'Indian Bank': 'indianb', 'Bank of India': 'bankindia', 'Central Bank': 'centralbk', 'IOB': 'iob', 'Indian Overseas': 'iob',
    'UCO': 'ucobank', 'Bank of Maharashtra': 'mahabank', 'Equitas': 'equitasbnk', 'NDR InvIT': 'ndrinvit', 'Atomberg': 'atomberg',
}

# fund houses whose sponsor or parent has a picture on the server. Used only for a scheme or fund house name, so that another company starting with the same word keeps its letter tile.
HOUSES = {
    'Bandhan': 'bandhanbnk', 'LIC MF': 'lici', 'LIC Mutual': 'lici', 'Baroda BNP Paribas': 'bankbaroda', 'Mahindra Manulife': 'm&m', 'Bajaj Finserv': 'bajajfinsv', 'JM': 'jmfinancil',
    'Groww': 'groww', 'Jio BlackRock': 'jiofin', 'Angel One': 'angelone', 'Shriram': 'shriramfin', 'Sundaram': 'sundarmfin', '360 ONE': '360one', 'Choice': 'choicein',
    'Union': 'unionbank', 'Canara Robeco': 'canbk', 'ITI': 'theinvest',
}
HOUSES.update({'Edelweiss ETF': 'edelweiss', 'Bharat Bond': 'edelweiss', 'BHARAT 22': 'iciciamc', 'CPSE': 'nam-india', 'Mahindra': 'm&m', 'Nuvama': 'nuvama', 'Monarch': 'monarch'})
# fund houses the server has no picture of: their own mark, from their own website, in foundations/images/fund-houses (80 x 80)
BRANDS['Franklin India'] = 'own:franklin'; HOUSES['MahindraManulife'] = 'm&m'
OWN = {'Invesco': 'invesco', 'Mirae': 'mirae', 'DSP': 'dsp', 'Franklin': 'franklin', 'Templeton': 'franklin', 'HSBC': 'hsbc', 'Quant': 'quant', 'Quantum': 'quantum', 'Zerodha': 'zerodha', 'PGIM': 'pgim',
       'WhiteOak': 'whiteoak', 'Jio BlackRock': 'jioblackrock', 'JioBlackRock': 'jioblackrock', 'Samco': 'samco', 'The Wealth Company': 'wealthcompany', 'Navi': 'navi', 'Trust': 'trust', 'TRUSTMF': 'trust',
       'Taurus': 'taurus', 'Helios': 'helios', 'PPFAS': 'ppfas', 'Parag Parikh': 'ppfas', 'NJ': 'nj', 'Capitalmind': 'capitalmind', 'Abakkus': 'abakkus', 'Old Bridge': 'oldbridge', 'AlphaGrep': 'alphagrep',
       'Carnelian': 'carnelian', 'ASK': 'ask', 'Unifi': 'unifi'}
HOUSES.pop('Jio BlackRock')
HOUSES.update({k: 'own:' + v for k, v in OWN.items()})
ROOT_MARK = '{{root}}'      # the page's climb to the site root, filled in by shell.body
FUND_NAME = re.compile(r'\b(Mutual|Fund|ETF|FOF)\b', re.I)


def symbol(name):
    """The logo symbol for a fund house's or a bank's name, or None."""
    brands = {**BRANDS, **HOUSES} if FUND_NAME.search(name) else BRANDS
    for start in sorted(brands, key=len, reverse=True):
        if re.match(re.escape(start) + r'(?![A-Za-z0-9])', name, re.I): return brands[start]


def index_symbol(name):
    """An Indian index shows its exchange's mark; an index of another country has none on the server."""
    if name.startswith(('Nifty', 'GIFT Nifty')): return 'nifty'
    if name.startswith('BSE'): return 'bse'
    if name.startswith('India VIX'): return 'nse'


# an index of another country shows its flag (foundations/images/flags: flag-icons 7.2.3, MIT)
FLAGS = {'Australia': 'au', 'Brazil': 'br', 'Canada': 'ca', 'China': 'cn', 'France': 'fr', 'Germany': 'de', 'Hong Kong': 'hk', 'India': 'in', 'Italy': 'it', 'Japan': 'jp', 'Mexico': 'mx',
         'Singapore': 'sg', 'South Africa': 'za', 'South Korea': 'kr', 'Taiwan': 'tw', 'United Kingdom': 'gb', 'United States': 'us'}


def flag(country, base):
    """The flag tile beside a global index's name (the country is in the text under it). base: the page's climb to the site root, as its stylesheet link."""
    return (f'<span class="ds-avatar ds-avatar--sm ds-avatar--logo"><img src="{base}dist/images/flags/{FLAGS[country]}.svg" alt="" width="32" height="32" loading="lazy"></span>')


def tile(name, sym=None, size='sm'):
    """The avatar beside a name (the name is in the text, so the tile is decorative). sym: a listed company's; without it the name's start is looked up."""
    sym = sym or symbol(name)
    letter = (re.sub(r'[^A-Za-z0-9]', '', name)[:1] or 'I').upper()
    cls = 'ds-avatar' + (f' ds-avatar--{size}' if size else '')
    if not sym: return f'<span class="{cls}" aria-hidden="true">{letter}</span>'
    px = {'sm': 32, 'lg': 48}.get(size, 40) - (0 if size == 'sm' else 4)
    src = f'{ROOT_MARK}dist/images/fund-houses/{sym[4:]}.png' if sym.startswith('own:') else f'{CDN}{quote(sym.lower())}.webp'
    return (f'<span class="{cls} ds-avatar--logo"><img src="{src}" alt="" width="{px}" height="{px}" loading="lazy" '
            f'onerror="this.replaceWith(document.createTextNode(\'{letter}\'))"></span>')


def named(name, inner, sym=None):
    """The tile beside a table cell's text: inner is the cell as it was (a name, or a name with its small line)."""
    return f'<span class="ds-table-name">{tile(html.unescape(name), sym)}<span>{inner}</span></span>'
