# Page spec: Stock overview

Reference page: `../Website/site/stock/reliance-industries-ltd/index.html` (built from `../Website/pages/stock-details/build.py`). Written 09 Dec 2026 from the built page. The new page must match this on **content, SEO and behaviour**. Visual design follows the new design system, not the old CSS.

URL pattern: `/stock/<slug>/` (Overview). Siblings: `technicals`, `fno`, `news`, `events` (separate specs).

## 1. SEO (must be identical in form)
| Item | Value on the reference page |
|---|---|
| `<title>` | `Reliance Share Price Today ₹1,334.70 \| NSE & BSE \| Indiabulls` |
| meta description | `Reliance Industries share price today ₹1,334.70 (-0.07%). Live NSE/BSE chart, market cap, P/E, 52-week range, financials and technicals.` |
| robots | `index, follow, max-image-preview:large, max-snippet:-1` |
| canonical, hreflang `en-in` and `x-default` | `https://www.indiabullssecurities.com/stock/<slug>` |
| Open Graph | type website, site name, locale en_IN, title, description, url, image 1200x630 (`/og/stock/<slug>.png`) with alt, `og:updated_time` |
| Twitter | summary_large_image, title, description, image |
| theme-color | `#FFFFFF` (light), `#131316` (dark) |
| Performance hints | preconnect to the company-logo host; preload the Latin font |
| JSON-LD | BreadcrumbList; WebPage; WebSite; ImageObject; Corporation (with Person for leadership, PropertyValue for identifiers); ItemList (peers); Organization; FAQPage with all questions |
| Headings | one `h1` (stock name + "Share Price"); one `h2` per section |
| Sitemap | `sitemap-<site>.xml` lists every stock URL; sitemap index at `/sitemap.xml` |

## 2. Page structure, top to bottom
Layout: two columns on web (content + sticky "open an account" rail), one column on phone with a sticky bottom bar.

| # | Section (id) | What it shows | Data it needs | Interactions | Patterns / components needed (new DS names are proposals) |
|---|---|---|---|---|---|
| 0 | Site header | Logo, nav (Stocks, Calculators, Blog, Pricing), search (⌘K), theme switch, Login/Sign up | none | search, theme switch (view transition), keyboard shortcut | `site-header` pattern: button, icon-button, search field |
| 1 | Breadcrumbs | Home > Stocks > Reliance Industries | slug, name | links | breadcrumbs |
| 2 | Price block (`top`) | Logo, symbol with exchange switch NSE/BSE, H1, price, change and percent, "1D", delayed-price note with time, line/candle chart with high, low, prev-close markers and dotted gradient, timeframe chips (1D 1W 1M 3M 6M 1Y 3Y 5Y All), chart-type toggle, share, alert, bookmark | quote, candles per range (`candles.json`), previous close | exchange switch, range chips, chart type, hover/touch tooltip, price tick, count-up | price header, instrument chart (line, candle), chips, segmented control, icon buttons |
| 3 | Tabs | Overview, Technicals, F&O, News, Events | page list | tab links, hash deep-links | tabs (underline, glide) |
| 4 | Performance | Today's range and 52-week range as scale bars with price pointer; text "17.2% below the 52-week high, 15.8% above the 52-week low"; Trading details (open, previous close, day change, volume today, lower/upper circuit); Returns tiles 1W 1M 3M 6M 1Y 3Y 5Y; note with update time; learn links | quote, ranges, returns | info tooltip on heading | range scale, stat grid, return tile, note, link list |
| 5 | Market depth | Buy vs sell order split bar; 5-level bid/ask table with quantity bars; bid and ask totals; update time | depth snapshot | none | card, table (depth variant), split bar |
| 6 | Fundamentals | 10 metrics (market cap, ROE, P/E TTM, EPS TTM, P/B, dividend yield, industry P/E, book value, debt to equity, face value), each with info marker explaining it; "Quick read" cards: P/E vs industry, dividend yield, debt to equity; note; learn links | fundamentals (`ib_rsc.txt`, `extra.json`) | info markers (hover/focus/touch) | key-value grid, info marker, stat card, note |
| 7 | Financials | Revenue and profit bar chart by financial year with selected year, net margin, legend toggles (Revenue, Profit); Growth tiles (revenue 1Y and 3Y CAGR, profit 1Y and 3Y CAGR); "All financials" expander with Profit and loss, Balance sheet, Cash flow tables (period stepper) | `fin.json` | select a year, toggle series, open panel, switch statement tabs | bar chart, legend toggle, stat tiles, accordion card, tabs, table |
| 8 | Shareholding | Period chips (last 5 quarters), donut with promoter share, four rows (Promoters, DII, FII, Public) with share, change pill and bar; note; learn link | `sh.json` | period chips | donut chart, chips, progress row with delta badge |
| 9 | About | Description with "Read more" clamp; facts (CEO/MD, founded, NSE symbol, industry); line with BSE code, ISIN, auditors; learn links | `extra.json`, `ib_rsc.txt` | expand text | text clamp, key-value grid, link list |
| 10 | Mutual funds | "Mutual funds holding <name> (N)": table of funds (initial tile, name, AUM %), first 4 rows then "See more" | `extra.json` mf | See more | table (list variant), avatar tile |
| 11 | Peers | "Stocks similar to <name>": table with logo, name, ticker, 1D sparkline, price and change, 52-week range, market cap, P/E, P/B; 4 rows then "See more"; sticky first column | `peers.json`, `peer_ratios.json` | See more, row click, horizontal scroll | table (peers variant), sparkline, range track |
| 12 | Key takeaways (`about-price`) | Last-updated time; 5 to 6 data-driven sentences; "Compare" links to peers | derived from quote | none | bullet list, link list |
| 13 | How to buy | 5 steps with titles and text; brokerage card ("Flat ₹11 per executed order") with primary button; learn links | static copy | button | steps (rich), card, button |
| 14 | FAQ | 15 questions with data-driven answers; first open | derived; also output as FAQPage JSON-LD | accordion | accordion (flat) |
| 15 | Rail (`open`) | "Want to invest in this stock?" card with benefits, Buy now, "Calculate your brokerage"; sticky on web | static | buttons | card, button, link |
| 16 | Footer | Breadcrumbs, link columns, legal and SEBI line, social | static | footer tabs on phone | `site-footer` pattern |
| — | Mobile bottom bar | Symbol, price, Buy now; visible on phone while scrolling | quote | button | `bottom-bar` |
| — | Section nav bar | Appears on scroll: stock name, price, section jump chips (Performance, Market depth, Fundamentals, Financials, Shareholding, About, Mutual funds, Peers, How to buy, FAQs) | page sections | scroll spy, horizontal scroll, arrows | `section-nav` |
| — | Back to top | Round button after scrolling | none | scroll | icon-button |

## 3. Behaviours to carry over (from `site.js`)
Chart (line, candle, ranges, tooltip, dotted gradient, extremes labels); financial chart; all-financials panel; shareholding periods; See more; filter chips with glide; tabs with hash; sticky mini price; section nav bar with scroll spy; search; info tooltips kept on screen; theme switch with view transition; back to top; price tick between loads (replace with live feed when connected); number count-up; reveal on scroll; exchange switch NSE/BSE.

## 4. Data contract
Structured files only: quote, candles by range, depth, fundamentals, financial statements, shareholding quarters, peers with ratios, mutual funds, company profile, FAQ inputs. Real values from `../Website/pages/stock-details/raw/`. Every block shows its update time. Missing data shows a skeleton or a plain "not available" line, never a zero.

## 5. Acceptance
- [ ] Every number and sentence on the reference page appears (content parity script).
- [ ] SEO table above matches (title, description, canonical, JSON-LD types, headings).
- [ ] 390px and 1280px, light and dark: no overflow, no clipped labels, every touch target at least 44px (24px minimum).
- [ ] Zero page-only classes; zero raw values; gates green.
- [ ] Interactions in section 3 work.
