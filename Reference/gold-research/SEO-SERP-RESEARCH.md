# Gold Rate page: SEO and SERP research

**Date:** 16 Dec 2026
**Purpose:** decide the structure, content, keywords, FAQs and schema for the Indiabulls Securities **Gold Rate Today in Mumbai** page (`/gold-rates/gold-rate-today-in-mumbai`) so it can compete with the pages that rank for "gold rate today in Mumbai", "22 carat gold rate Mumbai" and "24 carat gold rate Mumbai".
**Rule:** competitors are used for **topics and structure only**. Their rates, text and visuals are not copied. The rates on our page are the owner's (`Gold Price page.html`, 16 Dec 2026).

## Method and limits

- **Pages read (structure only):** Groww, Goodreturns, Paytm (24K Mumbai page), HDFC Bank (gold rate Mumbai). One search for the rate query and one for Moneycontrol, to see who else ranks.
- **Moneycontrol:** the fetch layer refused the page, and it did not appear in the search results. It is **not** in this analysis. If wanted, paste its HTML or rendered text and it can be added.
- **Not visible in any fetch:** the `<head>` (meta description, canonical) and JSON-LD were stripped by the page converter. Schema types below are therefore **not confirmed** for any competitor; the plan uses the types that suit the content (FAQPage, BreadcrumbList, Dataset, WebPage).
- **Rates disagree across the web.** The same-day search results showed figures that differ by more than a day's move, so no competitor number is used or compared. The page's rates must come from one dated, named feed.
- The search tool is not Google India. Treat the set below as a guide, not a ranking.

## 1. Who ranks for the rate query

Aggregators and finance pages: Groww, Paytm (a separate page per karat), ClearTax, Kotak Neo, Angel One, 5paisa, BankBazaar (many white-label copies), INDmoney, Goodreturns, Business Standard, Bajaj Finserv, Shriram Finance, Axis Max Life, HDFC Bank. Banks and lenders write around **gold loans**; investing apps write around **ETFs and digital gold**.

## 2. What each page covers

| Topic | Groww | Goodreturns | Paytm | HDFC Bank | Draft (owner) |
|---|---|---|---|---|---|
| 24K, 22K, 18K per gram and per 10 g, today with change | yes | yes | 24K focus, 22K | yes (per 10 g tiles) | yes |
| Weight rows: 1, 8, 10, 12 (tola), 100 g | yes | 1, 8, 10, 100 | 1 and 10 g | 1, 2, 8, 10 | yes |
| Today vs yesterday | in tables | brackets | stamp only | updated-on stamps | table |
| Last 10 days table | yes (3 karats, % move) | yes (24K, 22K) | yes (24K, 22K) | no | yes (3 karats) |
| Monthly and yearly history | FY averages 1964 to now (RBI) | not visible | 12-month lows, 30-day high and low | no | monthly cards, 2018 to 2026 |
| Price chart with periods | 7D to All, weight picker | weekly and monthly | 7D, 1M, 6M, 1Y, from and to | no | 10D to 1Y |
| Rate calculator | yes | yes (GST toggle, reverse "amount to grams") | yes (city, karat, GST) | no | yes (cost, budget, loan) |
| Physical vs ETF true cost | yes | no | no | no | yes |
| Nearby cities and other cities | table of 19 and 27 links | city picker (about 100) | 19 city tabs, link blocks | 18 states and 18 cities | 15-city table |
| Silver, MCX, gold:silver ratio | links | metal switcher | no | no | yes |
| Education: what is 24K, 24K vs 22K vs 18K | FAQs | long list of topics | **yes, full sections and a comparison table** | short | partly |
| Why rates differ city to city | FAQ | topic | **section with checklist** | FAQ | no |
| How the price is fixed (IBJA, dollar-rupee, demand) | FAQ | topic | section | section | no |
| BIS hallmark, HUID, how to check purity | FAQ | topic | section and FAQ | no | yes |
| Taxes: GST, making charge, capital gains | FAQ | topic | FAQ | no | yes |
| Gold loan, LTV and documents | no | topic | no | **core of the page** | LTV tool |
| ETFs, SGB, digital gold | ETF links | topics | digital gold | no | table, ETF list |
| Buying checklist, festive timing | no | topics | **5-point checklist** | no | festive tips |
| FAQs | 6 | none visible | 9 | 4 | 4 on page, 6 in schema |
| Trust: stamp, source, disclaimer | stamp, RBI source for history | date, "indicative, excludes GST" | date | "updated on" per tile | stamp |

## 3. Gaps in the draft, and what the page adds

1. **Education and "why" content** (Paytm and Goodreturns lead here): what 24K gold is, 24K vs 22K vs 18K as a table with the hallmark code, why rates differ between cities, how the price is fixed (IBJA, the dollar-rupee rate, global demand, import duty), what changes it day to day.
2. **A fuller FAQ**: 14 questions covering every question a competitor asks, answered in 40 to 70 words, with the same text in the page and the FAQPage markup.
3. **A buying checklist** and a **where the rate comes from** note (source, time of day, what is and is not included).
4. **Keyword-led headings** for the three karats: "22 carat gold rate in Mumbai today", "24 carat ... per 10 grams", "18 carat ...", and per-gram and per-10-gram wording.
5. **Wider internal links**: nearby Maharashtra cities, the other big cities, silver and MCX, the calculators, and the ETF and demat pages.
6. **Honest limits**: the "ETF" column states its assumptions (brokerage and exchange charges at 0.1%, a yearly fund expense ratio on top; hallmarking fee for one piece), and the tola is explained as 11.664 g with 12 g shown for convenience.

## 4. Keywords the page targets

Primary: `gold rate today in Mumbai`, `gold rate Mumbai`. Karat: `22 carat gold rate Mumbai`, `24 carat gold rate Mumbai`, `18 carat gold rate Mumbai`, `916 gold rate`. Weight: `gold rate per gram Mumbai`, `gold rate 10 grams Mumbai`, `tola gold rate`, `1 sovereign gold rate`. Time: `gold rate yesterday`, `gold rate last 10 days Mumbai`, `gold price history`. Tools: `gold rate calculator`, `making charges calculator`, `gold loan value calculator`. Related: `silver rate Mumbai`, `gold ETF vs physical gold`, `BIS hallmark HUID`, `gold tax India`.

## 5. Schema plan

`BreadcrumbList` (Home, Markets, Gold Rates, this page), `WebPage` (with `dateModified`), `Dataset` (daily gold rate in Mumbai, 2018 to 2026, with a creator and a spatial coverage), `FAQPage` (the 14 questions) and the `Organization` with the SEBI registration, as on the demat page.

## 6. Open items for the owner

- **A live rate feed.** The numbers are the draft's, dated 16 Dec 2026. A page that is stale by a day loses its ranking and misleads buyers. Name the source (IBJA, MCX or other) and the update time.
- **6M and 1Y chart ranges.** The draft's series have a month label and no day, and its August figure does not match its own monthly cards. They are left out until daily history is supplied.
- **Per-city pages.** The city picker links to `/gold-rates/gold-rate-today-in-<city>`. Only Mumbai is built.
- **Tax rates.** Holding periods are the draft's; capital gains rates are left out because they change with the Budget.
