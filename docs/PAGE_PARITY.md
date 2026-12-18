# Stock overview: what the old page has, and what v2 still lacks

Checked on 09 Dec 2026, updated 11 Dec 2026 for 0.14.0 (the first page is built: see the Build order and the plans at the end) against `../Website/site/stock/reliance-industries-ltd/index.html` (section by section). Status: **have** = built and gated; **gap** = not built yet; **decision** = needs the owner.

## Section by section

| Old page | v2 status |
|---|---|
| Skip link, breadcrumbs, theme toggle | have (breadcrumbs, icon-button). Skip link: gap (goes in the header pattern) |
| Header: logo, search with `⌘K` hint and a results list, Login / Sign up | **have** (header pattern; search results list; `/` and Ctrl or Cmd+K) |
| Company logo, share, price alert, watchlist | **have** (avatar, icon-button, toast on Share) |
| Price block: `RELIANCE · NSE`, H1, big price, change, "1D" | have (change, tick). Big price size is a page detail to settle in the price-block pattern |
| As-of line (old had a pulsing dot) | have (asof; text only on purpose) |
| Price chart, periods, line / candle | **have.** 6M and 5Y are derived from the real 1-year and all-time series, as the old page did |
| Sticky tab bar with a mini price that appears on scroll | **have** (subnav pattern: tabs, scroll spy, mini price) |
| Performance: today's and 52-week range, "17.2% below the high" | have (scale, change) |
| Trading details incl. **lower and upper circuit** | stat have. **Decided 11 Dec:** sample data, labelled on the page, until a feed exists |
| Returns 1W to 5Y | have (tiles). Same 6M and 5Y data note |
| Market depth: buy/sell split, 5 bids and asks, totals | have (bar split, table). **Decision:** sample data only |
| Fundamentals: 9 stats, each with an "i" | have (stat, info) |
| "Quick read" with a plain comparison | have (stat sub-line) |
| Financials: revenue and profit chart, **Annual / Quarterly switch**, legend toggles, **net margin readout**, growth stats | **have** (bar-chart 2.0.0: switch, keys with growth, net margin, axis; quarterly is sample data) |
| "All financials" expander with Profit and loss, Balance sheet, Cash flow tables | have (accordion, tabs, table) |
| Shareholding: quarter chips, donut with legend | have (chips, donut) |
| About: clamped text with Read more, facts grid, BSE code, ISIN, auditors | **have** (clamp, stat, link) |
| Mutual funds table, initials avatars, See more | have (card flush, table, avatar) |
| Peers table: logo, sparkline, price and change, small 52-week range in each row, market cap, P/E, P/B | **have** (table, avatar, sparkline, change, range) |
| Key takeaways (summary list, "Last updated", paragraph) | **have** (prose, asof) |
| How to buy: 5 steps | have (steps) |
| "Flat ₹11 brokerage · statutory charges apply" + Open a Demat account | CTA block is built (cta). **Decided 11 Dec:** wording stays, no sign-off needed |
| FAQ (15 questions) | have (accordion) |
| Right rail "Want to invest in this stock?" (sticky on web) | **have** (cta with `--sticky`, inside the layout frame) |
| Mobile bottom bar: symbol, price, Buy now | **have** (bottom-bar pattern) |
| Footer: breadcrumbs, about, social, link columns, similar stocks, calculators, learn, disclaimers | **have** (footer pattern; the three lists all show without script) |
| Back to top, toast, hidden live region for price changes | **have** (to-top, toast, `DS.announce` live region) |
| "Learn more" link lists | have (link-list) |

## Not visible on the page, but it must carry over
- **SEO and sharing:** canonical, robots, description, Open Graph and Twitter tags, og:updated_time, theme-color, preload and preconnect, the share image, sitemap entries.
- **Structured data (JSON-LD):** BreadcrumbList, WebPage, WebSite, Corporation (with Person and PropertyValue), ItemList of similar stocks, Organization, and FAQPage (15 Q&As). The FAQ answers in the markup must match the JSON-LD.
- **No-script fallback:** the old page prints last price, open, high and low, and the financial tables, when script is off. v2 components degrade well, but the chart needs the same one-line fallback.
- **Four sibling pages** that the tab bar links to: Technicals, F&O, News, Events. They need components we do not have yet (news list, events table, technicals gauge and pivots, option chain). They are outside the first page but must be planned.

## Things the old page did that v2 chose not to repeat
Pulsing live dot (replaced by the as-of text), legend toggles on the financials chart (replaced by one metric at a time), borders and gridlines on charts. These were deliberate (DIRECTION.md).

## Build order that closes the gaps
1. Components: toast, CTA card, text clamp, compact range marker, prose and summary list, results list for search. **Done (0.10.0).**
2. Patterns: header, section-nav with mini price, bottom bar, footer, plus the layout frame. **Done (0.11.0).**
3. Financials Annual / Quarterly and net margin, shareholding legend, quick-read cards, live region. **Done (0.14.0).**
4. Page assembly with the JSON-LD and meta carried over, plus the no-script fallback. **Done (0.14.0): `pages/stock/reliance-industries-ltd/`.**
5. Owner decisions. **Done 11 Dec 2026:** sample depth and circuit data, the ₹11 wording stays, 6M and 5Y derived from real series.
6. The four sibling pages (below). **Open.**

## Sibling pages: plan
The tab bar (Overview, Technicals, F&O, News, Events) is left out of the first page because its links would be dead. The old generator already prepares all the data for these pages (it is the same script, further down), so each page is built the way the first one was: old data and text, v2 markup. Every page has the same frame (header, crumbs, price block, tab bar, rail, footer) and its own SEO head, JSON-LD and FAQ, taken from the old page.

| Page | Old page has | New components needed | Order |
|---|---|---|---|
| **Events** | Dividend and event rows grouped by year (date block, type, amount), filter chips, "Dividend history" expander, how dividends work, FAQ | **event-row** (date block, title, upcoming badge, amount or value at the end), filter chips (chips exist; needs a filter hook like search) | 1 (smallest; reuses chips, accordion, prose) |
| **News** | List of items (source, age, headline), a short "about" text | **news-item** (source and age line, headline) | 2 |
| **Technicals** | Summary verdict gauge, oscillator and moving-average meters per timeframe (1H to 1M), pivot points table (Classic and others), delivery volume bars, indicator tables, how to read, FAQ | **gauge** (3-zone verdict meter), **meter-card** (signal bar and counts), **signal-bar**; tables and chips exist | 3 |
| **F&O** | Open interest summary, futures cards, option chain 29 Dec '26 (strike, call and put side with OI bars, spot row), top options, about text, FAQ | **option-chain** table (call and put sides, strike column, OI bars, spot row), **future-card**, OI bar; depth table bars exist | 4 (largest; its data is generated in the old script until a feed exists) |

Plan per page: add the components (spec, demo, gates, release), build the page from the old data, run the page gates, compare with the old page at 360 and 1280 in both themes, then turn on the tab bar on all five pages together.

## Owner decisions (11 Dec 2026)
Sample data for market depth and circuit limits (labelled on the page). The "Flat ₹11" wording stays. 6M and 5Y chart data: derived from real series, not dummy.
