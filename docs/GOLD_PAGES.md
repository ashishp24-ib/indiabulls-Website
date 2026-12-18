# Gold and silver rate pages: one template, one record per place

The gold pages are built the way the stock page is: the site holds one reference page for each kind of page, and production prints every other place from the same template with that place's data. Nothing here is a page that someone writes by hand for each city.

## What the site build holds

| Kind of page | Reference | Count in the full list |
|---|---|---|
| City with five tabs (Overview, Price history, Calculator, Invest in gold, Buying guide) | Mumbai (all five tabs, the benchmark), Pune (Overview and Buying guide, the wording of a city that is not the benchmark) | 15 cities, 75 pages |
| City with one page | Lucknow, Thiruvananthapuram (the longest name) | 264 |
| State | Maharashtra (has priced cities), Tamil Nadu (the longest table), Goa (no city of its own) | 35 |
| India | `/gold-rates` | 1 |

`python3 src/gold_pages.py` writes the 13 reference pages. `GOLD_ALL=1 python3 src/gold_pages.py` writes a page for all 375 places, for a preview and for `tools/goldcheck.py` over every one of them. `src/gold-places.json` lists every place.

## Addresses

- India: `/gold-rates`
- City or state: `/gold-rates/gold-rate-today-in-{slug}`
- Tab of a five-tab city: `/gold-rates/gold-rate-today-in-{slug}/{tab}` where the tab is `price-history`, `calculator`, `invest-in-gold` or `buying-guide`. Overview is the city address itself.
- A slug is the place name in lower case with spaces as hyphens. Every place has one address. A second spelling (Bangalore, Bombay) is not built yet: production should answer it with a redirect to the one address, never a second page.

## What each place needs

`src/gold-places.json` holds the fixed part. The rates come from the feed, once a day.

| Field | Source |
|---|---|
| name, slug, kind, state, state_slug, nearby, anchor | `gold-places.json` |
| 24K, 22K and 18K per gram today and yesterday | rate feed |
| The last 10 days | rate feed |
| Month and year history | rate feed |

A place with no feed is priced from its `anchor` city plus a fixed offset. The offset is derived from the name, so it is the same on every run. These are rates for building the pages, not quotes. They must not be published as real rates: connect a feed for every place, or leave the place out, before launch (`src/gold_places.py`, `derive`).

## Text rules

| Part | Rule |
|---|---|
| Title | `Gold Rate Today in {place} ({date}) \| Indiabulls`. States with a long name drop the date. Tabs name the tab. |
| H1 | `Gold Rate Today in {place}` (the Overview adds the date) |
| Description | 60 to 200 characters. It states the 24K, 22K and 18K rate, the change from yesterday and what is on the page. No two places share one. |
| Canonical | the page's own address. No place is `noindex`. |
| Schema | BreadcrumbList (India, State, City), the price offer and the FAQ. Every JSON-LD block must parse. |
| Breadcrumbs | India, then state, then city. A place with no state page skips that level. |

## Linking

Every page links up and across, so a crawler can reach all 375 places from the India page in three steps.

- The city picker lists the top cities only (the 15 priced cities, as Groww's does). A city outside them is shown first, selected. Every other place is reached from the links on the page: the nearest cities, the state, the major cities, the states and a fold of every city by state.
- A city links to the state page first, then to its nearest cities, then to the major cities.
- A state page links to every city of that state, to the major cities and to every other state.
- The India page links to every state and every major city, and lists every city by state.
- A city page says in a sentence whether it is cheaper or dearer than its nearest city today.

## Sitemap and freshness

Production writes `sitemap.xml` from `gold-places.json` with a `lastmod` that moves when the rate does. Pages regenerate once a day after the feed. A page for a place with no feed is not published, and is not in the sitemap.

## Checks

`tools/goldcheck.py` reads the pages that exist. It checks one h1, unique ids, JSON-LD that parses, title and description length, a unique title, description and H1 for every page, a canonical that is the page's own address and no `noindex`. A link to a gold page passes when it names a place in `gold-places.json` (and a real tab for a five-tab city), so the reference set can link to places that production prints.

## Silver pages

Silver uses the gold pages' layout: the same price block, chart, tabs, tables, calculators, side card and linking. The printers are `src/gold.py`'s; the copy and the numbers are silver's (`src/silver.py`, `src/silver_data.py`, `src/silver_region.py`, `src/silver_pages.py`).

| Kind of page | Reference in the site build | Full list |
|---|---|---|
| City with five tabs (Overview, Price history, Calculator, Invest in silver, Buying guide) | Mumbai (all five), Pune (Overview and Buying guide) | 15 cities, 75 pages |
| State | Maharashtra, Tamil Nadu, Goa | 35 |
| India | `/silver-rates` | 1 |

Silver launches with the India page, the 15 priced cities and the states. There is no one-page city: silver rates barely differ between cities, so a page for every town would repeat itself. A town can be added later when there is a feed and local content for it. `python3 src/silver_pages.py` writes the 11 reference pages; `SILVER_ALL=1 python3 src/silver_pages.py` writes all 111. `src/silver-places.json` lists every place.

- **Addresses:** `/silver-rates`, `/silver-rates/silver-rate-today-in-{slug}`, and for a city `/{tab}` where the tab is `price-history`, `calculator`, `invest-in-silver` or `buying-guide`. Each silver page links to the same place's gold page, and each gold page can link back.
- **What silver changes:** three purities (999 fine silver, 925 sterling, 800) instead of 24K, 22K and 18K; rates per gram and per kg (the price block starts at 1 kg); a Silver ETF in the cost calculator; MCX silver futures; no hallmark fee line, gold loan or sovereign bonds. The icon is the owner's `Silver icon.png`, cropped square (`foundations/images/silver.png`; the gold one is `gold.png`). The calculators and the price block are the same scripts: `data-ds-rates` carries `unit` (empty for silver) and `ref` (the purity the ETF column uses, 999).
- **What a place needs:** the same fields as a gold place, with 999, 925 and 800 per gram today and yesterday, the last 10 days and the month-end rates. No silver fund returns are printed: the pages name the ETFs without figures until the returns come from a feed.
- **Rates:** one figure is the owner's (999 silver at 165 a gram in Mumbai on 16 Dec 2026). The history is derived from the gold history and a drifting gold-silver ratio, a city or state differs from Mumbai by half of its gold difference, and 925 and 800 are the silver share of 999. These are for building the pages only: replace `src/silver_data.py` with the silver rate feed before launch.
- **Checks:** `tools/goldcheck.py` checks the silver pages as it does the gold ones, with its own place list and tab names.
