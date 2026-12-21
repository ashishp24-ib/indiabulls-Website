"""The published deposit rates of the banks and the Post Office, as the banks print them, for the pages in src/calc_brands.py.

Every figure here was read from the bank's own website (or, for the Post Office and PPF, the National Savings Institute tables and the Ministry of Finance order) and is dated. Nothing comes from a
comparison or broker site. A table is kept only when the bank's own page was clear and current: ICICI's FD table (its page and its data file disagree), Axis's RD table (dated Dec 2025), PNB's and
Bank of Baroda's RD (no rate table is published) are left out, and those pages say "enter the rate" as before.

To refresh: change a table and its AS_ON date, run python3 src/calculators.py. Each entry: as_on = the date the bank states the rates apply from; checked = the day we read them; source = (text, address);
rows = (tenure as the bank words it, general rate, senior citizen rate or None); default = the rate the calculator starts at, and for which tenure; notes = what the bank says that changes the reading.
A rate is a percentage a year, below Rs 3 crore, for a resident individual."""

CHECKED = '21 Dec 2026'


def _r(rows): return [(t, float(g), None if s is None else float(s)) for t, g, s in rows]


RATES = {
    ('sbi', 'fd'): dict(
        as_on='15 Dec 2026', checked=CHECKED, source=('SBI’s retail domestic term deposit rates', 'https://sbi.bank.in/web/interest-rates/deposit-rates/retail-domestic-term-deposits'),
        default=(6.05, '5 years'), rows=_r([('7 days to 45 days', 3.05, 3.55), ('46 days to 90 days', 5.00, 5.50), ('91 days to 179 days', 5.20, 5.70), ('180 days to 210 days', 5.65, 6.15),
            ('211 days to less than 1 year', 5.90, 6.40), ('1 year to less than 2 years', 6.50, 7.00), ('2 years to less than 3 years', 6.65, 7.15), ('3 years to less than 5 years', 6.30, 6.80),
            ('5 years and up to 10 years', 6.05, 7.05)]),
        notes=['SBI’s senior citizen rate for 5 years and above includes an extra 0.50% under its We-care deposit scheme.',
               'SBI also offers special-tenure deposits, such as Amrit Vrishti (444 days, 6.60%) and Sapta Nidhi (777 days, 6.75%) for the general public; see SBI for their senior citizen rates.']),
    ('sbi', 'rd'): dict(
        as_on='15 Dec 2026', checked=CHECKED, source=('SBI’s retail domestic term deposit rates', 'https://sbi.bank.in/web/interest-rates/deposit-rates/retail-domestic-term-deposits'),
        default=(6.05, '5 years'), rows=None, same_as='fd',
        notes=['SBI publishes no separate table for its recurring deposit: its RD page says the rate is the one that applies to term deposits for the public and for senior citizens, so the table above is the one it points to. An RD runs for 12 to 120 months.']),
    ('hdfc-bank', 'fd'): dict(
        as_on='16 Dec 2026', checked=CHECKED, source=('HDFC Bank’s FD interest rates', 'https://www.hdfc.bank.in/fixed-deposit/fd-interest-rate'),
        default=(6.75, '5 years'), rows=_r([('7 to 14 days', 3.00, 3.50), ('15 to 29 days', 3.00, 3.50), ('30 to 45 days', 3.30, 3.80), ('46 to 60 days', 4.30, 4.80), ('61 to 89 days', 4.80, 5.30),
            ('90 days to 6 months', 4.85, 5.35), ('6 months 1 day to 9 months', 5.75, 6.25), ('9 months 1 day to less than 1 year', 6.00, 6.50), ('1 year to less than 15 months', 6.60, 7.10),
            ('15 months to less than 18 months', 6.65, 7.15), ('18 months to less than 21 months', 6.75, 7.25), ('21 months to 2 years', 6.75, 7.25), ('2 years 1 day to 2 years 11 months', 6.90, 7.50),
            ('2 years 11 months 1 day to 3 years', 6.90, 7.50), ('3 years 1 day to 4 years 7 months', 6.75, 7.25), ('4 years 7 months 1 day to 5 years', 6.75, 7.25), ('5 years 1 day to 10 years', 6.75, 7.25)]),
        notes=['Higher senior citizen rates are for resident senior citizens only. A deposit of up to 6 months earns simple interest.']),
    ('hdfc-bank', 'rd'): dict(
        as_on='16 Dec 2026', checked=CHECKED, source=('HDFC Bank’s interest rates page', 'https://www.hdfc.bank.in/interest-rates'),
        default=(6.75, '5 years'), rows=_r([('6 months', 4.85, 5.35), ('9 months', 5.75, 6.25), ('12 months', 6.60, 7.10), ('15 months', 6.65, 7.15), ('18 months', 6.75, 7.25), ('21 months', 6.75, 7.25),
            ('24 months', 6.75, 7.25), ('27 to 36 months', 6.90, 7.50), ('39 to 120 months', 6.75, 7.25)]),
        notes=['HDFC Bank says RD interest is calculated from the date of each instalment and compounded quarterly. Higher senior citizen rates are for resident senior citizens only.']),
    ('icici-bank', 'rd'): dict(
        as_on='10 Dec 2026', checked=CHECKED, source=('ICICI Bank’s RD interest rates', 'https://www.icici.bank.in/personal-banking/deposits/recurring-deposits/rd-interest-rates'),
        default=(6.75, '5 years'), rows=_r([('Up to 6 months', 4.75, 5.25), ('Above 6 months up to 12 months', 5.75, 6.25), ('Above 12 months up to 18 months', 6.60, 7.10),
            ('Above 18 months up to 2 years', 6.65, 7.15), ('Above 2 years up to 3 years', 6.90, 7.50), ('Above 3 years up to 5 years', 6.75, 7.25), ('Above 5 years up to 10 years', 6.75, 7.25)]),
        notes=['ICICI Bank’s RD runs from 6 months to 10 years, in multiples of 3 months, and is for resident Indians.']),
    ('axis-bank', 'fd'): dict(
        as_on='12 Dec 2026', checked=CHECKED, source=('Axis Bank’s domestic FD rates (below ₹3 crore)', 'https://www.axis.bank.in/deposits/fixed-deposits/fd-interest-rates'),
        default=(6.90, '5 years'), rows=_r([('7 to 14 days', 3.25, 3.75), ('15 to 29 days', 3.25, 3.75), ('30 to 45 days', 3.50, 4.00), ('46 to 60 days', 4.25, 4.75), ('61 to 87 days', 5.00, 5.50),
            ('88 days to 3 months 24 days', 5.25, 5.75), ('3 months 25 days to under 4 months', 5.25, 5.75), ('4 months to under 6 months', 5.25, 5.75), ('6 months to under 9 months', 5.75, 6.25),
            ('9 months to 11 months 21 days', 6.00, 6.50), ('11 months 22 days to 1 year 10 days', 6.65, 7.15), ('1 year 11 days to under 13 months', 6.65, 7.15), ('13 months to under 15 months', 6.65, 7.15),
            ('15 months to under 18 months', 6.75, 7.25), ('18 months to under 2 years', 6.75, 7.50), ('2 years to under 3 years', 6.90, 7.65), ('3 years to under 5 years', 6.90, 7.65),
            ('5 years to 10 years', 6.90, 7.65)]),
        notes=['Axis Bank’s own table is a PDF dated 12 Dec 2026; the bank may have published a newer one since.']),
    ('kotak-bank', 'fd'): dict(
        as_on='15 Dec 2026', checked=CHECKED, source=('Kotak Mahindra Bank’s interest rates', 'https://www.kotak.bank.in/en/rates/interest-rates.html'),
        default=(6.75, '5 years'), rows=_r([('7 to 14 days', 2.75, 3.25), ('15 to 30 days', 2.75, 3.25), ('31 to 45 days', 3.00, 3.50), ('46 to 90 days', 3.50, 4.00), ('91 days', 4.00, 4.50),
            ('92 to 179 days', 4.25, 4.75), ('180 days', 5.25, 5.75), ('181 to 269 days', 5.65, 6.15), ('270 days', 5.65, 6.15), ('271 to 363 days', 6.15, 6.65), ('364 days', 6.15, 6.65),
            ('365 days to less than 15 months', 6.60, 7.35), ('15 months to less than 18 months', 6.75, 7.50), ('18 months to less than 2 years', 6.75, 7.50), ('2 years to less than 3 years', 7.00, 7.75),
            ('3 years to less than 4 years', 6.75, 7.25), ('4 years to less than 5 years', 6.75, 7.25), ('5 years to 10 years', 6.75, 7.25)]),
        notes=['This is Kotak’s table for deposits that allow premature withdrawal. Kotak says deposits of less than 181 days earn simple interest at maturity, and that senior citizen rates do not apply to NRO and NRE deposits.']),
    ('kotak-bank', 'rd'): dict(
        as_on='15 Dec 2026', checked=CHECKED, source=('Kotak Mahindra Bank’s interest rates', 'https://www.kotak.bank.in/en/rates/interest-rates.html'),
        default=(6.75, '5 years'), rows=_r([('6 months', 5.65, 6.15), ('9 months', 6.15, 6.65), ('12 months', 6.60, 7.35), ('15 months', 6.75, 7.50), ('18 months', 6.75, 7.50), ('21 months', 6.75, 7.50),
            ('24 months', 7.00, 7.75), ('27 to 33 months', 7.00, 7.75), ('3 years to less than 4 years', 6.75, 7.25), ('4 years to less than 5 years', 6.75, 7.25), ('5 to 10 years', 6.75, 7.25)]),
        notes=['Kotak’s RD is open to resident individuals and HUFs.']),
    ('pnb', 'fd'): dict(
        as_on='18 Dec 2026', checked=CHECKED, source=('PNB’s domestic term deposit rates', 'https://pnb.bank.in/Interest-Rates-Deposit.html'),
        default=(6.35, '5 years'), rows=_r([('7 to 14 days', 3.00, 3.50), ('15 to 45 days', 3.00, 3.50), ('46 to 90 days', 5.50, 6.00), ('91 to 179 days', 5.75, 6.25), ('180 to 270 days', 6.25, 6.75),
            ('271 to 302 days', 6.40, 6.90), ('303 days', 6.35, 6.85), ('304 days to under 1 year', 6.40, 6.90), ('1 year', 6.50, 7.00), ('Over 1 year to 443 days', 6.30, 6.80), ('444 days', 6.85, 7.35),
            ('445 to 679 days', 6.30, 6.80), ('680 days', 7.00, 7.50), ('681 days to 2 years', 6.30, 6.80), ('Over 2 to 3 years', 6.30, 6.80), ('Over 3 years to 1203 days', 6.35, 6.85),
            ('1204 days', 6.30, 6.80), ('1205 days to 5 years', 6.35, 6.85), ('Over 5 to 10 years', 6.00, 6.60)]),
        notes=['PNB lists the senior citizen rate for those aged 60 to under 80; its page also gives a slightly higher rate for those aged 80 and above.']),
    ('bank-of-baroda', 'fd'): dict(
        as_on='14 Dec 2026', checked=CHECKED, source=('Bank of Baroda’s fixed deposit rates', 'https://bankofbaroda.bank.in/interest-rate-and-service-charges/deposits-interest-rates/fixed-deposits-callable-and-non-callable-upto-ten-crores'),
        default=(6.30, '5 years'), rows=_r([('7 to 14 days', 3.50, 4.00), ('15 to 45 days', 3.50, 4.00), ('46 to 90 days', 5.00, 5.50), ('91 to 180 days', 5.00, 5.50), ('181 to 210 days', 5.50, 6.00),
            ('211 to 270 days', 5.75, 6.25), ('271 days to under 1 year', 6.00, 6.50), ('1 year', 6.25, 6.75), ('Over 1 year to 2 years (except 555 days)', 6.60, 7.10), ('Over 2 years to 3 years', 6.25, 6.75),
            ('Over 3 years to 5 years', 6.30, 6.90), ('Over 5 years to 10 years', 6.00, 7.00)]),
        notes=['Bank of Baroda’s senior citizen rates already include the extra interest it gives resident senior citizens. It also offers special deposits (444 days and 555 days) at other rates; see the bank.']),
    ('post-office', 'fd'): dict(
        as_on='1 Oct 2026', checked=CHECKED, period='1 Oct to 31 Dec 2026', source=('the National Savings Institute’s time deposit rates', 'https://www.nsiindia.gov.in/InternalPage.aspx?Id_Pk=185'),
        default=(7.50, '5 years'), rows=_r([('1 year', 6.90, None), ('2 years', 7.00, None), ('3 years', 7.10, None), ('5 years', 7.50, None)]),
        notes=['The Government sets these rates and reviews them every quarter; the next review is due around 31 Dec 2026. The 5-year time deposit qualifies for a deduction under Section 80C in the old tax regime.']),
    ('post-office', 'rd'): dict(
        as_on='1 Oct 2026', checked=CHECKED, period='1 Oct to 31 Dec 2026', source=('the National Savings Institute’s recurring deposit rate', 'https://www.nsiindia.gov.in/InternalPage.aspx?Id_Pk=184'),
        default=(6.70, '5 years'), rows=_r([('5 years', 6.70, None)]),
        notes=['The Government sets this rate and reviews it every quarter; the next review is due around 31 Dec 2026. India Post says the interest is compounded quarterly.']),
}

# the PPF rate is the Government's, the same at every bank and the Post Office
PPF = dict(rate=7.1, period='1 Oct to 31 Dec 2026', checked=CHECKED, source=('the National Savings Institute’s PPF rate', 'https://www.nsiindia.gov.in/InternalPage.aspx?Id_Pk=178'))
