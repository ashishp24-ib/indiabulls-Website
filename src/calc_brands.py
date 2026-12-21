"""The calculators named after a bank, the Post Office or a fund house: FD, RD and PPF for the banks, SIP for the fund houses (70 pages).   (src/calculators.py writes them)

Each is the base calculator's page (src/calc_content.py) with the brand's name in the title, heading, lead, section titles and FAQs, one added section ("what to check before you invest") and
four FAQs about that brand. The arithmetic is the base calculator's, unchanged: tools/calcverify.py checks the base pages, so a brand page cannot differ from them.

What these pages do NOT hold is any figure of the brand's own: no deposit rate, no fund return, no charge. A bank's FD and RD rates change by term, amount and age, and a fund's return is
the fund's own, so the visitor types them in; the calculator starts at the base page's round figure and says so. The PPF rate is the Government's and is the same at every bank and the Post
Office, so the PPF pages say that. To add a brand's own facts later (with their source and date), put them in FACTS below: a row is added to the "what to check" table."""
import copy, math
import calc_content as C
import calc_engine as E
import bank_rates as R

# the banks, in the order the side card lists them (the most searched first); key -> (name in titles, the products that have a page)
BANKS = [('sbi', 'SBI', 'fd rd ppf'), ('hdfc-bank', 'HDFC Bank', 'fd rd ppf'), ('icici-bank', 'ICICI Bank', 'fd rd ppf'), ('axis-bank', 'Axis Bank', 'fd rd ppf'),
         ('kotak-bank', 'Kotak Bank', 'fd rd ppf'), ('post-office', 'Post Office', 'fd rd ppf'), ('pnb', 'PNB', 'fd rd ppf'), ('bank-of-baroda', 'Bank of Baroda', 'fd rd ppf'),
         ('canara-bank', 'Canara Bank', 'fd rd ppf'), ('union-bank', 'Union Bank of India', 'fd rd ppf'), ('bank-of-india', 'Bank of India', 'fd rd ppf'),
         ('indian-bank', 'Indian Bank', 'fd rd ppf'), ('idbi-bank', 'IDBI Bank', 'fd rd ppf'), ('yes-bank', 'Yes Bank', 'fd rd ppf'), ('uco-bank', 'UCO Bank', 'fd rd ppf'),
         ('iob', 'IOB', 'fd rd ppf'), ('central-bank-of-india', 'Central Bank of India', 'fd rd ppf'), ('bank-of-maharashtra', 'Bank of Maharashtra', 'ppf'),
         ('idfc-first-bank', 'IDFC First Bank', 'fd rd'), ('indusind-bank', 'IndusInd Bank', 'fd rd'), ('rbl-bank', 'RBL Bank', 'fd rd'), ('equitas-bank', 'Equitas Bank', 'fd rd')]
# the fund houses: slug (the live site's address), name in titles
FUNDS = [('sbi-sip-calculator', 'SBI Mutual Fund'), ('hdfc-sip-calculator', 'HDFC Mutual Fund'), ('icici-sip-calculator', 'ICICI Prudential'), ('axis-sip-calculator', 'Axis Mutual Fund'),
         ('kotak-sip-calculator', 'Kotak Mutual Fund'), ('nippon-india-sip-calculator', 'Nippon India'), ('tata-sip-calculator', 'Tata Mutual Fund'), ('uti-sip-calculator', 'UTI Mutual Fund'),
         ('mirae-asset-sip-calculator', 'Mirae Asset'), ('aditya-birla-sip-calculator', 'Aditya Birla')]
FACTS = {}   # (brand slug, product) -> [(what to check, the fact, with its source and date)]: none yet, see the docstring

def A(b):
    """a or an, by how the name is said: "an HDFC", "an Axis", "a UTI", "a Union"."""
    w = b.split()[0]
    if w.isupper() and len(w) > 1: return 'an' if w[0] in 'AEFHILMNORSX' else 'a'
    return 'an' if w[0] in 'AEIO' else 'a'


def _title(name, options):
    """The longest wording that keeps the title within 60 characters, so a search result shows it whole."""
    for o in options:
        t = f'{name}: {o} | Indiabulls'
        if len(t) <= 60: return t
    return f'{name} | Indiabulls'


def _desc(options):
    """The first wording within 160 characters, so a search result shows it whole."""
    for o in options:
        if len(o) <= 160: return o
    raise ValueError('description too long: ' + options[-1])


PRODUCT = {'fd': 'FD', 'rd': 'RD', 'ppf': 'PPF'}
GROUPS = [('funds', 'Fund house SIP calculators', 'The SIP calculator for the schemes of each fund house.'),
          ('fd', 'Bank and Post Office FD calculators', 'Fixed deposit maturity for each bank and the Post Office.'),
          ('rd', 'Bank and Post Office RD calculators', 'Recurring deposit maturity for each bank and the Post Office.'),
          ('ppf', 'Bank and Post Office PPF calculators', 'Public Provident Fund maturity, where the account is held.')]
SIDE = {'funds': 'Mutual Fund SIP Calculators', 'fd': 'Bank FD Calculators', 'rd': 'Bank RD Calculators', 'ppf': 'PPF Calculators'}

PAGES = {}; SPECS = {}; _slugs = {'fd': [], 'rd': [], 'ppf': []}


def _rows(brand, kind, rows):
    """The "what to check" rows, plus any fact added in FACTS."""
    return rows + [[a, b] for a, b in FACTS.get((brand, kind), [])]


def _pct(x): return f'{x:.2f}%'


def _link(src): return f'<a class="ds-link" href="{src[1]}" rel="noopener">{src[0]}</a>'


def _page(base, slug, name, brand, product, h1, tail, lead, title, desc, brand_secs, faqs, family, extra_note, default_rate=None):
    pg = copy.deepcopy(C.PAGES[base]); spec = copy.deepcopy(E.SPECS[base]); spec['name'] = name
    if default_rate is not None:
        for i in spec['inputs']:
            if i['k'] == 'rate': i['val'] = default_rate
    pg.update(title=title, desc=desc, h1=h1, tail=tail, lead=lead, family=family, note=pg['note'] + ' ' + extra_note, faqs=faqs + pg['faqs'])
    secs = []
    for s in pg['sections']:
        if s['id'] == 'what-is': s['h2'] = f'What Is the {name}?'
        if s['id'] == 'how-to': s['h2'] = f'How to Use the {name}'
        if s['id'] == 'formula': s['h2'] = f'{brand} {s["h2"]}'
        secs.append(s)
        if s['id'] == 'how-to': secs.extend(brand_secs)
    pg['sections'] = secs
    PAGES[slug] = pg; SPECS[slug] = spec


def _data(key, kind):
    """(the entry, its rows) from src/bank_rates.py, or (None, None) when the bank's own page was not clear enough to copy."""
    d = R.RATES.get((key, kind))
    if not d: return None, None
    return d, (d['rows'] or R.RATES[(key, d['same_as'])]['rows'])


def _rates_section(key, b, P, word, d, rows, po):
    """The published rates as a table, with where they come from and the day they were read."""
    two = rows[0][2] is not None
    head = ['Tenure', 'General public', 'Senior citizens'] if two else ['Tenure', 'Rate a year']
    body = [[t, _pct(g)] + ([_pct(sr)] if two else []) for t, g, sr in rows]
    if po: intro = f'The Government set these rates for {d["period"]}. They are from {_link(d["source"])}, checked on {d["checked"]}. The Government reviews them every quarter, so check the current rate before you invest.'
    else: intro = (f'These are the rates {b} published, in effect from {d["as_on"]}, for deposits below ₹3 crore, in percent a year. They are copied from {_link(d["source"])} and were checked on {d["checked"]}. '
                   f'Rates change without notice, so confirm the current rate with {b} before you invest. Indiabulls Securities is not {b}.')
    blocks = [('p', intro), ('matrix', (f'{b} {P} interest rates by tenure', head, body))] + [('note', n) for n in d['notes']]
    h2 = f'{b} {P} Interest Rates ' + (f'for {d["period"]}' if po else f'as on {d["as_on"]}')
    return dict(id='rates', nav=f'{b} rates', h2=h2, blocks=blocks)


def _rate_faqs(key, b, P, word, d, rows, po):
    """Questions people search, answered from the published table."""
    two = rows[0][2] is not None
    hi = max(r[1] for r in rows); lo = min(r[1] for r in rows); ties = [r[0] for r in rows if r[1] == hi]
    out = []
    when = f'for {d["period"]}' if po else f'on {d["as_on"]}'
    if len(rows) == 1:
        out.append((f'What is the {b} {P} interest rate?', f'{when.capitalize()}, the rate for a {rows[0][0]} {b} {word} is {_pct(hi)} a year. The Government sets it and reviews it every quarter.'))
    else:
        txt = f'{when.capitalize()}, {b} published {P} rates from {_pct(lo)} to {_pct(hi)} a year for the general public'
        if two: txt += f' and {_pct(min(r[2] for r in rows))} to {_pct(max(r[2] for r in rows))} for senior citizens'
        out.append((f'What is the {b} {P} interest rate?', txt + ', depending on the tenure. The table on this page lists every tenure. Rates change, so confirm the current rate with ' + ('India Post' if po else b) + '.'))
        names = ', '.join(ties[:3]) + (' and others' if len(ties) > 3 else '')
        out.append((f'Which tenure gives the highest {b} {P} rate?', f'The highest general rate {when} was {_pct(hi)}, for {names}. A longer tenure does not always pay more, so compare the table, then choose the term that matches when you need the money.'))
    if two:
        shi = max(rows, key=lambda r: r[2])
        out.append((f'What is the {b} {P} rate for senior citizens?', f'{when.capitalize()}, {b}’s senior citizen rates were {_pct(min(r[2] for r in rows))} to {_pct(shi[2])} a year, against {_pct(lo)} to {_pct(hi)} for the general public. The highest senior rate was {_pct(shi[2])}, for {shi[0]}. Check the age and eligibility rules with {b}.'))
    return out


def _fd_rd(key, b, kind):
    P = PRODUCT[kind]; po = key == 'post-office'
    slug = f'{key}-{kind}-calculator'; name = f'{b} {P} Calculator'
    fd = kind == 'fd'
    word = ('time deposit' if po else 'fixed deposit') if fd else 'recurring deposit'
    d, drows = _data(key, kind)
    rate0, tenure0 = d['default'] if d else (7.0, None)
    base = E.SPECS[f'{kind}-calculator']
    rows = [['Interest rate for your term', f'Rates differ by term, amount and age group. Enter the rate {b} shows for your exact term.' if not po else 'The Government sets the rates and reviews them every quarter. Enter the rate India Post shows for your term.'],
            ['How often interest is added', 'Quarterly compounding is assumed here. A different frequency changes the maturity amount a little.']]
    if fd: rows.append(['Cumulative or payout', 'A payout deposit pays the interest out instead of adding it, so the deposit itself matures at less.'])
    else: rows.append(['Missed deposits', 'A missed monthly deposit usually costs a small fee, and several misses can close the account.'])
    if po: rows.append(['Term', 'Post Office time deposits are offered for 1, 2, 3 and 5 years.' if fd else 'A Post Office recurring deposit runs for 5 years and can be extended by another 5. The smallest monthly deposit is ₹100.'])
    else: rows.append(['Minimum amount and term', f'Check the smallest {"deposit" if fd else "monthly deposit"} and the shortest and longest term {b} accepts.'])
    rows += [['Early withdrawal', f'Closing a {word} early usually earns a lower rate and may cost a penalty.'], ['Tax at source', 'Interest above a yearly limit can have tax deducted before you receive it.'],
             ['Backing', 'Post Office deposits are a Government of India savings scheme.' if po else 'Deposits in banks are insured by the DICGC up to ₹5 lakh per depositor per bank, principal and interest together.']]
    depo = '₹1,00,000' if fd else '₹5,000 a month'
    mrows = [(f'{r}% a year', {'rate': r}) for r in (6, 6.5, 7, 7.5, 8)]; mcols = [(f'{y} year' + ('s' if y > 1 else ''), {'yrs': y}) for y in (1, 3, 5)]
    if d: start = f'This calculator works a cumulative {word} the way banks do, with interest added every quarter. It starts at {_pct(rate0)}, the rate {b} published on {d["as_on"]} for {tenure0}' + ('' if not po else f' (for {d["period"]})') + '; change it to the rate for your own term.'
    else: start = f'This calculator works a cumulative {word} the way banks do, with interest added every quarter. It starts at 7% a year to show an answer straight away; that is a round figure, not {A(b)} {b} rate.'
    sec = dict(id='brand', nav=f'{b} {P}', h2=f'{b} {P}: What to Check Before You Invest', blocks=[
        ('p', start),
        ('p', f'To see your own result, note the rate {b} gives for your term, in its app, on its website or at a branch, and type it in. Then try a nearby term, because the rate and the maturity amount both change with it.'),
        ('table', f'What to check on {A(b)} {b} {word}', ['Check', 'Why it matters'], _rows(key, kind, rows), True),
        ('h3', f'What {depo} could become at different rates'),
        ('p', f'The same {word} at a range of yearly rates, so you can read off the one that matches the rate you were quoted:'),
        ('matrix', C.matrix(f'{kind}-calculator', mrows, mcols, C.money, 'Rate', f'Maturity amount of {depo} {"for a" if fd else "a month for a"} {word} at different yearly rates')),
        ('note', f'These are rates to test, not rates {b} offers.')])
    secs = ([_rates_section(key, b, P, word, d, drows, po)] if d else []) + [sec]
    amt, yrs = (100000, 5) if fd else (5000, 5)
    res = E.run(base, {'amt': amt, 'rate': rate0, 'yrs': yrs}); mat, intr = res['head'], res['parts'][1]
    how = f'₹{amt:,} {"for" if fd else "a month for"} {yrs} years'
    if d: amount = f'At {_pct(rate0)} a year, the rate {b} published {"for " + d["period"] if po else "on " + d["as_on"]} for {tenure0}, {how} {"matures at" if fd else "grows to"} about {E.inr(mat)}, an interest of {E.inr(intr)}, before tax. The calculator adds interest every quarter; {b}’s own figure can differ slightly.'
    else: amount = f'As an illustration, at 7% a year, {how} {"matures at" if fd else "grows to"} about {E.inr(mat)}, an interest of {E.inr(intr)}, before tax. Enter the rate {b} gives you to see your own figure.'
    other = 'rd' if fd else 'fd'
    has_other = other in dict((x[0], x[2].split()) for x in BANKS)[key]
    versus = (f'Should I choose {A(b)} {b} {PRODUCT[kind]} or {PRODUCT[other]}?',
              f'Choose an FD if you have a sum to put away once, and an RD if you want to save a fixed amount every month. You can try both: see the <a class="ds-link" href="/calculators/{key}-{other}-calculator">{b} {PRODUCT[other]} calculator</a>.') if has_other else None
    faqs = [(f'How do I calculate my {b} {P} maturity amount?', f'Enter the {"deposit" if fd else "monthly deposit"}, the interest rate {b} gives for your term and the number of years. The calculator adds the interest every quarter and shows the maturity amount, the interest earned and the value at the end of each year.')]
    if d: faqs += _rate_faqs(key, b, P, word, d, drows, po)
    else: faqs.append((f'What is the {b} {P} interest rate?', f'It depends on the term, the amount and your age, and it can change. This page does not show {b}’s rates: check {b}’s website, app or branch for the current rate and type it in. The calculator starts at 7% only so that you see an answer straight away.'))
    faqs.append((f'How much {"will ₹1,00,000 become in" if fd else "will ₹5,000 a month become in"} {A(b)} {b} {P}?', amount))
    if versus: faqs.append(versus)
    faqs += [(f'Is this the official {b} {P} calculator?', f'No. It is a general calculator from Indiabulls Securities and is not issued by or linked to {b}. For the exact figure on your receipt, use {b}’s own; small differences come from how a bank counts days and adds interest.'),
             (f'Is {A(b)} {b} {word} backed by the Government?' if po else f'Are deposits with {b} insured?', 'Post Office deposits are a Government of India savings scheme. The interest is fixed for the term, but check the current rules and rates with India Post.' if po else f'Deposits in banks in India are insured by the DICGC up to ₹5 lakh per depositor per bank, principal and interest together. The interest rate on a {word} is fixed for its term, so the maturity amount is known when you start.')]
    lead = (f'Work out what {A(b)} {b} {word} could pay at maturity. Enter the deposit, the interest rate {b} gives for your term and the number of years.' if fd else
            f'See what {A(b)} {b} {word} adds up to. Enter the monthly deposit, the rate {b} gives for your term and the number of years.')
    if d: lead += f' The table below lists {b}’s published rates.'
    suffix = f'{"Time Deposit" if po else "Fixed Deposit"} Maturity Amount' if fd else 'Recurring Deposit Maturity Amount'
    desc = _desc(([f'Free {name} with the published interest rates as on {d["as_on"]}: see the maturity amount and interest for your {"deposit" if fd else "monthly deposit"} and tenure.'] if d and not po else []) +
                 [f'Free {name}: enter the {"deposit" if fd else "monthly deposit"}, your interest rate and the years to see the maturity amount, the interest earned and a yearly chart.', f'Free {name}: see the maturity amount and interest for your {"deposit" if fd else "monthly deposit"}, rate and years.'])
    _page(f'{kind}-calculator', slug, name, b, P, f'{b} {P} Calculator', ('Time Deposit' if po else 'Fixed Deposit') + ' Maturity Amount' if fd else 'Recurring Deposit Maturity Amount', lead,
          _title(name, [suffix, 'Maturity Amount']), desc, secs, faqs, [f'{key}-{k}-calculator' for k in ('fd', 'rd', 'ppf') if k in dict((x[0], x[2].split()) for x in BANKS)[key]],
          f'This is an independent calculator from Indiabulls Securities; it is not issued by {b}.', rate0 if d else None)
    _slugs[kind].append(slug)


def _ppf(key, b):
    slug = f'{key}-ppf-calculator'; name = f'{b} PPF Calculator'; po = key == 'post-office'
    g = R.PPF; rate = f'{g["rate"]}%'
    rows = [['Interest rate', f'Set by the Government of India and the same at every bank and the Post Office: {rate} a year for {g["period"]}.'],
            ['Yearly deposit', '₹500 to ₹1.5 lakh in a financial year, across all your PPF accounts.'], ['Term', '15 years, which can be extended in blocks of five.'],
            ['Where the account is held', 'PPF accounts are opened at post offices and at authorised banks.' if not po else 'PPF accounts are opened at post offices and at authorised banks. The scheme’s rules are the same in both.'],
            ['Moving the account', 'An account can be moved between a bank and a post office, or between branches, and keeps its opening date.'],
            ['Tax', 'Under current rules the deposit qualifies for a deduction in the old tax regime and the interest and maturity are exempt. Rules can change.']]
    if not po: rows.insert(3, ['Opening an account', f'Ask {b} which forms, identity documents and first deposit it needs at your branch.'])
    sec = dict(id='brand', nav=f'{b} PPF', h2=f'PPF at {b}: What to Know Before You Invest', blocks=[
        ('p', f'The PPF rate and rules come from the Government of India, so a PPF account earns the same interest wherever it is held. The result on this page is therefore the same for {b} as for any other bank or the Post Office; what differs is the service: how you open the account, deposit and keep track of it.'),
        ('p', f'The Government’s PPF rate is {rate} a year for {g["period"]}, from {_link(g["source"])}, checked on {g["checked"]}. It reviews the rate every quarter and the next review is due around 31 Dec 2026, so check the current rate before you rely on this one.'),
        ('table', f'PPF at {b}: what to know', ['Point', 'What to know'], _rows(key, 'ppf', rows), True),
        ('note', 'The Government can change the rate every quarter and the rules at any time. Check the current figures before you rely on this one.')])
    base = E.SPECS['ppf-calculator']; res = E.run(base, {}); mat, intr = res['head'], res['parts'][1]
    has_fd = 'fd' in dict((x[0], x[2].split()) for x in BANKS)[key]
    faqs = [(f'What is the PPF interest rate at {b}?', f'The Government of India sets it, and it is the same at every bank and the Post Office: {rate} a year for {g["period"]}. It is reviewed every quarter, so check the current rate. The calculator starts at {rate}.'),
            (f'How much will ₹1,50,000 a year grow to in {A(b)} {b} PPF account?', f'At {rate} a year, depositing ₹1,50,000 every year for 15 years builds about {E.inr(mat)}, of which {E.inr(intr)} is interest. The Government can change the rate, so the real figure may differ.'),
            (f'How do I open a PPF account at {b}?', f'Ask {b}, in its app or at a branch, which forms and identity documents it needs and what the first deposit must be. The scheme allows ₹500 to ₹1.5 lakh a year.'),
            (f'Is a PPF account at {b} different from one at another bank?', f'The scheme is the same: the rate, the 15-year term, the yearly limit and the tax treatment come from the Government. What can differ is how each bank lets you open, fund and view the account.'),
            (f'Can I move my PPF account to {b}?', f'Yes, an account can be moved between a bank and a post office, or between branches, and it keeps its original opening date. Ask {b} what it needs to accept the transfer.')]
    if has_fd: faqs.append((f'Is PPF better than {A(b)} {b} FD?', f'They suit different goals. PPF has a 15-year term, a Government-set rate and a yearly limit; an FD has a shorter, fixed term and a rate set by the bank. Compare them with the <a class="ds-link" href="/calculators/{key}-fd-calculator">{b} FD calculator</a>.'))
    _page('ppf-calculator', slug, name, b, 'PPF', f'{b} PPF Calculator', 'Maturity Amount and Interest',
          f'A PPF account at {b} is a 15-year, government-backed saving scheme with a rate set by the Government. Enter your yearly deposit to see what it builds.',
          _title(name, ['Maturity Amount and Interest', 'Maturity Amount']),
          _desc([f'Free {name}: see the maturity amount and interest on a PPF account at the Government’s {rate} rate from your yearly deposit and the years, with a chart.', f'Free {name}: see the maturity amount and interest on a PPF account from your yearly deposit and the years.']),
          [sec], faqs, [f'{key}-{k}-calculator' for k in ('fd', 'rd', 'ppf') if k in dict((x[0], x[2].split()) for x in BANKS)[key]], f'This is an independent calculator from Indiabulls Securities; it is not issued by {b}.')
    _slugs['ppf'].append(slug)


def _sip(slug, b):
    name = f'{b} SIP Calculator'
    five = C.val('sip-calculator', amt=5000, yrs=10, rate=12)
    need = math.ceil(C.sip_needed(1e7, 12, 15) / 100) * 100
    sec = dict(id='brand', nav=f'{b} SIP', h2=f'{b} SIP: What to Check Before You Start', blocks=[
        ('p', f'A SIP is a way of investing, not a product: the money goes into a scheme. {b} has more than one, so the return you enter should be the one for the scheme you are considering, not a figure for the fund house as a whole.'),
        ('p', f'A scheme’s factsheet and its fund house page show the returns it has given over 1, 3 and 5 years. Past returns do not predict future ones, so try a lower rate too. The calculator starts at 12% a year to show an answer; that is a round figure, not a return of any {b} scheme.'),
        ('table', f'What to check before you start a SIP in {A(b)} {b} scheme', ['Check', 'Why it matters'], _rows(slug, 'sip', [
            ['The type of scheme', 'Equity, debt and hybrid schemes carry different risk and suit different periods. Match the scheme to how long you will stay invested.'],
            ['Direct or regular plan', 'A direct plan has a lower expense ratio than a regular plan of the same scheme, which adds up over many years.'],
            ['Expense ratio', 'It is deducted from the scheme’s return every year. The calculator’s result is before it.'],
            ['Exit load', 'A fee for selling within a set period. Check it before you plan to withdraw.'],
            ['Minimum SIP amount', 'It differs by scheme, and many start from a small amount.'],
            ['Lock-in', 'Tax-saving (ELSS) schemes lock each instalment for three years.'],
            ['Risk level', 'Every scheme shows a risk level on its documents. Read it before you invest.']]), True),
        ('note', f'The calculator shows an estimate at the return you enter, before tax and charges. It does not say what any {b} scheme will earn.')])
    faqs = [(f'What return should I enter for {A(b)} {b} SIP?', f'Use the return of the scheme you are considering, from its factsheet, and try a lower one as well. No scheme can promise a return, and past returns do not guarantee future ones.'),
            (f'How much would a ₹5,000 SIP in {b} schemes be worth in 10 years?', f'It depends on the scheme’s return, which nobody can promise. As an illustration, at an assumed 12% a year, ₹5,000 a month for 10 years grows to about {E.inr(five)}. That is a calculation, not a return of any {b} scheme.'),
            (f'How much SIP do I need to reach ₹1 crore in {b} schemes?', f'As an illustration, at an assumed 12% a year it takes about {E.inr(need)} a month for 15 years. A lower return needs a larger SIP, so try a cautious rate too. This is a calculation, not a return of any {b} scheme.'),
            (f'What is the minimum SIP amount in {b} schemes?', f'It differs by scheme, and many accept a SIP from a small amount a month. Check the scheme’s documents before you start.'),
            (f'Is this the official {b} SIP calculator?', f'No. It is a general calculator from Indiabulls Securities and is not issued by or linked to {b}. It uses the standard SIP formula, so it works for any scheme once you enter its return.')]
    base = 'sip-calculator'
    _page(base, slug, name, b, 'SIP', f'{b} SIP Calculator', 'for Monthly Investments',
          f'Estimate what a monthly SIP in {b} schemes could grow into. Enter the amount, the yearly return you want to test and the years; the answer, the chart and the table update as you go.',
          _title(name, ['Calculate Monthly SIP Returns', 'Monthly SIP Returns', 'SIP Returns']),
          _desc([f'Free {name}: enter the monthly amount, the return you expect and the years to see your total value and a year-by-year chart.', f'Free {name}: enter the monthly amount, the return and the years to see your SIP’s total value.']),
          [sec], faqs, [slug, 'sip-calculator', 'step-up-sip-calculator', 'lumpsum-calculator', 'swp-calculator'], f'This is an independent calculator from Indiabulls Securities; it is not issued by {b}.')


def register():
    """Add the 70 pages to the calculators' registry: the hub's groups, names and icons (the pages themselves stay in PAGES and SPECS here, so tools/calcverify.py checks the base pages once)."""
    if PAGES: return
    for slug, b in FUNDS: _sip(slug, b)
    for key, b, prods in BANKS:
        for k in prods.split():
            _ppf(key, b) if k == 'ppf' else _fd_rd(key, b, k)
    C.GROUPS.extend(GROUPS); C.SIDE.update(SIDE)
    C.FUNDS[:] = [(s, f'{n} SIP Calculator') for s, n in FUNDS]
    for slug, b in FUNDS:
        C.REG.append((slug, f'{b} SIP Calculator', f'Estimate what a monthly SIP in {b} schemes could grow to.', 'funds')); C.ICON[slug] = C.ICON['sip-calculator']
    for kind, group in (('fd', 'fd'), ('rd', 'rd'), ('ppf', 'ppf')):
        for slug in _slugs[kind]:
            key = slug[:-len(f'-{kind}-calculator')]; b = next(x[1] for x in BANKS if x[0] == key)
            what = {'fd': 'Fixed deposit maturity at', 'rd': 'Recurring deposit maturity at', 'ppf': 'PPF maturity at'}[kind]
            C.REG.append((slug, f'{b} {PRODUCT[kind]} Calculator', f'{what} {b}.', group)); C.ICON[slug] = C.ICON[f'{kind}-calculator']
    for r in C.REG: C.NAME[r[0]] = r[1]


register()
