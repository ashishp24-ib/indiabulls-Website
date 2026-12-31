"""Line icons for the mutual fund categories: one per name, on a 24px grid with a 1.5px round stroke, in the weight of the system's icons.
The design system stylesheet has no room for more icon classes, so each icon reaches .ds-icon through its own --ic setting. Used by the category lists and /mutual-funds/category."""
from urllib.parse import quote


def c(x, y, r):
    return f'M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0'


def box(x, y, w, h, r=2):
    return f'M{x + r} {y}h{w - 2 * r}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r}a{r} {r} 0 0 1 {-r} {r}h{-(w - 2 * r)}a{r} {r} 0 0 1 {-r} {-r}v{-(h - 2 * r)}a{r} {r} 0 0 1 {r} {-r}z'


SHIELD = 'M12 3l7.5 3v5.5c0 4.7-3.2 8-7.5 9.5-4.300-1.500-7.500-4.800-7.500-9.500V6z'
BANK = 'M3 9l9-5.500L21 9zM5.500 12v6M10 12v6M14 12v6M18.500 12v6M3 21h18'
CLOCK = c(12, 12, 8.500)
BARS = lambda *h: 'M3 21h18' + ''.join(f'M{x} 21v-{n}' for x, n in zip((6, 12, 18), h))

ART = {
    # debt, by how long the money stays
    'Liquid': 'M12 3c3.500 4.200 6 7.500 6 11a6 6 0 0 1-12 0c0-3.500 2.500-6.800 6-11zM9 14.500a3 3 0 0 0 3 3',
    'Overnight': 'M19.500 14.500A8 8 0 1 1 9.500 4.500a6.500 6.500 0 0 0 10 10zM17 3.500v4M15 5.500h4',
    'Ultra Short Duration': 'M13.500 3L5 13.500h6L10.500 21 19 10.500h-6z',
    'Low Duration': 'M7 3h10M7 21h10M8 3v3.500L12 12l4-5.500V3M8 21v-3.500L12 12l4 5.500V21',
    'Money Market': box(3, 6, 18, 12) + c(12, 12, 2.800) + 'M6.500 12h.01M17.500 12h.01',
    'Short Duration': CLOCK + 'M12 12V7.500M12 12h3.500',
    'Medium Duration': box(4, 5, 16, 16) + 'M4 10h16M8.500 3v4M15.500 3v4M8 15.500h8',
    'Medium to Long Duration': box(4, 5, 16, 16) + 'M4 10h16M8.500 3v4M15.500 3v4M8 15.500h8M13.500 13l2.500 2.500-2.500 2.500',
    'Long Duration': 'M5 21V4M5 5h12l-2.500 4L17 13H5',
    'Corporate Bond': box(3, 8, 18, 12) + 'M9 8V5.500A1.500 1.500 0 0 1 10.500 4h3A1.500 1.500 0 0 1 15 5.500V8M3 13.500h18',
    'Banking and PSU': BANK,
    'Gilt': SHIELD + 'M9 12l2.200 2.200L15.500 10',
    'Gilt with 10 year Constant Duration': SHIELD + 'M9.500 9.500v5' + 'M13 11a1.500 1.500 0 0 1 3 0v2a1.500 1.500 0 0 1-3 0z',
    'Dynamic Bond': 'M4 8h13M14 5l3 3-3 3M20 16H7M10 13l-3 3 3 3',
    'Credit Risk': 'M12 4l9 16H3zM12 10v4.500M12 17.500h.01',
    'Floater': 'M3 9c2 0 2.500-2.500 4.500-2.500S10 9 12 9s2.500-2.500 4.500-2.500S19 9 21 9M3 16c2 0 2.500-2.500 4.500-2.500S10 16 12 16s2.500-2.500 4.500-2.500S19 16 21 16',
    'Sectoral Debt': 'M12 3v9h9M12 3a9 9 0 1 0 9 9M16 3.800a9 9 0 0 1 4.200 4.200',
    'Target Maturity': c(12, 12, 8.500) + c(12, 12, 4.500) + c(12, 12, 0.700),
    # commodities
    'Gold': 'M8 9h8l1.500 5h-11zM3.500 15h7l1 5h-9zM13.500 15h7l1 5h-9z',
    'Silver': c(9, 10, 6) + 'M13.500 9a6 6 0 1 1-4.500 7',
    # hybrid
    'Aggressive Hybrid': CLOCK + 'M12 3.500V12l6 6',
    'Conservative Hybrid': CLOCK + 'M12 3.500V12h8.500',
    'Balanced Hybrid': 'M12 4v16M7 20h10M5 7h14M5 7l-2.500 6h5zM19 7l-2.500 6h5z',
    'Dynamic Asset Allocation': 'M4 7h9M17 7h3M4 17h3M11 17h9' + c(15, 7, 2) + c(9, 17, 2),
    'Multi Asset Allocation': box(4, 4, 7, 7, 1.500) + box(13, 4, 7, 7, 1.500) + box(4, 13, 7, 7, 1.500) + c(16.500, 16.500, 3.500),
    'Arbitrage': 'M7 4v16M4 7l3-3 3 3M17 20V4M14 17l3 3 3-3',
    'Equity Savings': 'M5 12a6.500 6.500 0 0 1 6.500-6H14a6 6 0 0 1 5 2.700l2 .800v4.500l-2 .800a6 6 0 0 1-2 2.200V20h-3v-2h-3v2H8v-3a6.500 6.500 0 0 1-3-5zM15.500 11h.01',
    # equity
    'Large Cap': BARS(5, 10, 16), 'Mid Cap': BARS(8, 16, 8), 'Small Cap': BARS(16, 10, 5),
    'Flexi Cap': 'M3 17l5-6 4 3 8-9M15 5h5v5',
    'Multi Cap': 'M12 3l9 4.500-9 4.500-9-4.500zM3 12l9 4.500 9-4.500M3 16.500L12 21l9-4.500',
    'Large & Mid Cap': box(3, 4, 8, 17, 1.500) + box(13, 10, 8, 11, 1.500),
    'ELSS': box(5, 11, 14, 10) + 'M8 11V7.500a4 4 0 0 1 8 0V11M12 15v2.500',
    'Focused': c(12, 12, 6.500) + 'M12 2.500v5M12 16.500v5M2.500 12h5M16.500 12h5',
    'Value Oriented': 'M12.500 3.500H20.500v8l-9 9-8-8zM16.500 7.500h.01',
    'Contra': 'M9 5L4 10l5 5M4 10h10a6 6 0 0 1 0 12h-3',
    'Dividend Yield': c(12, 7.500, 4.500) + 'M12 5.500v4M3 17h3.500l4 2.500h5l5.500-4M3 21h3',
    'Sectoral': CLOCK + 'M12 12V3.500M12 12l7.400 4.300M12 12l-7.400 4.300',
    'Thematic': 'M9 18h6M10 21h4M12 3a6 6 0 0 0-3.500 10.900c.500.400.500 1 .500 2.100h6c0-1.100 0-1.700.500-2.100A6 6 0 0 0 12 3z',
    'International': CLOCK + 'M3.500 12h17M12 3.500c5 5 5 12 0 17M12 3.500c-5 5-5 12 0 17',
    # others
    'Index Funds': 'M4 4v16h16M7 15l3.500-4 3 2.500L19 8M19 8v.01',
    'ETFs': 'M7 4v3M7 15v5' + box(5, 7, 4, 8, 1) + 'M17 4v5M17 17v3' + box(15, 9, 4, 8, 1),
    'Fund of Funds': c(12, 7, 3.500) + c(7, 16.500, 3.500) + c(17, 16.500, 3.500),
    'Passive ELSS': box(5, 11, 14, 10) + 'M8 11V7.500a4 4 0 0 1 7.500-2M9 16h6',
    'Life Cycle Funds': 'M20 12a8 8 0 1 1-2.500-5.800M18 2.500v4h-4',
    'Children’s Funds': c(12, 12, 8.500) + 'M9 10h.01M15 10h.01M8.500 14.500a4.500 4.500 0 0 0 7 0',
    'Retirement Funds': 'M3 12a9 9 0 0 1 18 0zM12 12v6.500a2 2 0 0 1-4 0',
    # sectors
    'Infrastructure': 'M3 20h18M5 20V8h14v12M5 8l7-4 7 4M9.500 20v-5h5v5',
    'PSU': BANK + c(12, 6.800, .400),
    'Energy': c(12, 12, 4) + 'M12 2.500v2.500M12 19v2.500M2.500 12H5M19 12h2.500M5.300 5.300L7 7M17 17l1.700 1.700M5.300 18.700L7 17M17 7l1.700-1.700',
    'Consumption': 'M5 8h14l-1 13H6zM9 11V6.500a3 3 0 0 1 6 0V11',
    'Banking': box(3, 5, 18, 14) + 'M3 10h18M6.500 15h4',
    'Technology': box(7, 7, 10, 10, 1.500) + 'M10 3v4M14 3v4M10 17v4M14 17v4M3 10h4M3 14h4M17 10h4M17 14h4',
    # risk and duration: a needle for the level, a sweep for the time
    'risk:High': 'M3 18a9 9 0 0 1 18 0M12 18l5-5.500', 'risk:Moderate': 'M3 18a9 9 0 0 1 18 0M12 18v-7', 'risk:Low': 'M3 18a9 9 0 0 1 18 0M12 18l-5-5.500',
    'duration:Low': CLOCK + 'M12 7.500V12h4.500', 'duration:Medium': CLOCK + 'M12 7.500V12v4.500', 'duration:Long': CLOCK + 'M12 7.500V12H7.500',
}
ART['Debt'] = BANK
ART['Equity'] = ART['Flexi Cap']
ART['Hybrid'] = ART['Balanced Hybrid']


def icon(name):
    """<i class="ds-icon"> drawing the icon for this name."""
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#000' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>"
           f"<path d='{ART[name]}'/></svg>")
    return f'<i class="ds-icon" style="--ic:url(data:image/svg+xml,{quote(svg, safe="")})"></i>'
