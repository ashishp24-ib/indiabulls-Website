# Price block

**Status:** beta · **Since:** 0.13.0 · **Code:** `price-block.css`, demo `price-block.html`

## Overview
The top of a stock page. It answers "what is it, and what is it now": company logo, symbol and exchange, the page title, the large price in the primary text colour with its change (the change carries the direction colour), and an optional freshness line (the stock pages leave it out). Share, alert and watchlist sit top right as round outlined buttons. It follows the previous version's price block.

## Anatomy
Logo tile (an index shows its letter) · outlined icon buttons: copy link is a button; alert and watchlist are links to the login page on the public pages (a page with a choice of place, such as the gold rate, puts its city select in the actions slot instead, with a screen-reader label) · symbol and exchange switch (an index prints the symbol as text: there is nothing to switch) · title with a muted "Share Price" · price, change and "1D" · freshness line with an amber dot.

## Variants
| Markup | Use |
|---|---|
| `ds-price-block-ltp` | The price in the primary text colour; the colour for the day's direction sits on the change beside it (`ds-change--up` / `--down`), as on the old pages |
| `ds-icon-button--outline` | The ringed round buttons used by the old pages |

## States
The price, change and freshness line update from the chart readout (`data-r="price"`, `data-r="change"`) when the chart is hovered. Buttons as their component.

## Spec
Title 20px phone, 24px web, price 32px phone, 36px web (`--fs-xxl`), semibold, tabular figures. The change is plain text beside the price in its colour, with the sign. The symbol row has a 44px tap height. The amber dot is `--bg-warning-default` and is always shown with the word "Delayed".

## Themes / Responsive
Colours come from tokens. The price and change wrap under each other on narrow screens, the buttons stay on the first row.

## Accessibility
One `h1` per page, the title. Icon buttons carry labels; the watchlist button keeps `aria-pressed`. Colour is never the only signal: the change has a sign.

## Content
When used: "Delayed prices as of 04 Dec 2026, 1:24 PM IST". Never "Live" unless the feed is live. The stock pages omit the line (owner decision, 14 Dec 2026).

## Do / don't
- Do: keep the price the largest figure on the page. Don't: put promotions in this block.

## Changed in 0.17.0
The price is set in the primary text colour at the display size (32/40 phone, 36/44 web); only the change carries the up or down colour. Spacing: logo, 12 to the symbol line, 6 to the title (the symbol groups with the title), 8 to the price. The freshness line is optional and the stock page does not use it.

## Changed in 0.19.0
The symbol line can be a plain `<span>` when there is nothing to switch (an index trades on one exchange): it keeps the button's type and spacing without the pointer or the chevron.

## Changed in 0.25.0
The title wraps in balanced lines (no lone "2026)" on a second line). `ds-price-block-lead`: an optional one-sentence summary under the freshness line, 14/20 secondary text with the figures in semibold, filling the block's width (gold: the three rates and their purity, which is what a search result quotes; on every tab, as the price block is). The actions slot can hold a select (the gold page's city list). The symbol line is optional: the gold page leaves it out and names the purity in the per line ("24K · per 10 grams"), and `ds-price-block-meta` puts the per line and the freshness stamp on one line under the price ("● Last updated: 16 Dec 2026  24K · per 10 grams": the freshness stamp first, then the unit; it wraps only on a very narrow screen); the source and what the rate excludes are in the page's notes and its source section.

`ds-price-block-meta` can also sit straight under the title, as a status line that belongs to the name (a listed IPO: type, status tag, listing date). The spacing then groups it: 16px from the logo to the name, 4px to the line, 12px to the price.

## Changed in 0.24.0
The gold page uses the block for a rate, not a stock: an "Au" tile (an `ds-avatar` with text) in place of a logo, a plain `span.ds-price-block-sym` that shows the purity ("24K · 99.9% pure"), and `ds-price-block-per` after the change ("per 10 grams"). The block sits in a `ds-calc` with the purity and weight controls under it, and the chart under those.

## Changed in 0.24.0
The gold page uses the block for a rate, not a stock: an "Au" tile (an `ds-avatar` with text) in place of a logo, no symbol line, and `ds-price-block-per` after the change naming the purity and the weight ("24K · per 10 grams"); the freshness line is "Last updated: 16 Dec 2026". The block sits in a `ds-calc` with the purity and weight controls under it, and the chart under those.

## Changed in 0.24.0
The gold page uses the block for a rate, not a stock: a gold-bars icon in a logo tile (`ds-avatar--logo`, from `dist/images/gold.png`) in place of a company logo, no symbol line, and `ds-price-block-per` after the change naming the purity and the weight ("24K · per 10 grams"); the freshness line is "Last updated: 16 Dec 2026". The block sits in a `ds-calc` with the purity and weight controls under it, and the chart under those.

## Changed in 0.24.0
The gold page uses the block for a rate, not a stock: a gold-bars icon in a logo tile (`ds-avatar--logo`, from `dist/images/gold.png`) in place of a company logo, no symbol line, and `ds-price-block-per` after the change naming the purity and the weight ("24K · per 10 grams"); the freshness line is "Last updated: 16 Dec 2026". The block sits in a `ds-calc` with the purity and weight controls under it, and the chart under those.

## Script hooks
- `data-ds-quote` on the wrapper (the page's top section): purity and weight pickers (`data-ds-quote-pick="karat"` and `"grams"`: a `select`, or a chips group of buttons with `data-value`) change the price, the change and the per line, which carry `data-q="price"`, `"change"` and `"per"` (and an optional symbol line, `"sym"`). A price chart inside is rescaled by the same factor (event `ds:scale`). The numbers come from the `data-ds-rates` block (see `calc`).
- `data-ds-rates` on `<script type="application/json">`: `{"rates":{"24":12775,…},"prev":{…},"per":{"10":"per 10 grams",…},"names":{"24":"24K · 99.9% pure",…},"gst":0.03,"hallmark":45,"etf_fee":0.001}`. The page prints the first values; the script only recalculates.
- `data-ds-quote` on the wrapper (the page's top section): purity and weight pickers (`data-ds-quote-pick="karat"` and `"grams"`: a `select`, or a chips group of buttons with `data-value`) change the price, the change and the per line, which carry `data-q="price"`, `"change"` and `"per"` (and an optional symbol line, `"sym"`). A price chart inside is rescaled by the same factor (event `ds:scale`). The numbers come from the `data-ds-rates` block (see `calc`).
- `data-ds-rates` on `<script type="application/json">`: `{"rates":{"24":12775,…},"prev":{…},"per":{"10":"per 10 grams",…},"names":{"24":"24K · 99.9% pure",…},"gst":0.03,"hallmark":45,"etf_fee":0.001}`. The page prints the first values; the script only recalculates. Optional: `"unit":""` (the text after a purity in the per line, default `K`: silver's 999 has none) and `"ref":"999"` (the purity the ETF column of the cost calculator is priced at, default `24`).
- `data-ds-quote` on the wrapper (the page's top section): purity and weight chips (`data-ds-quote-pick="karat"` and `"grams"`, buttons with `data-value`) change the price, the change, the unit and the symbol line, which carry `data-q="price"`, `"change"`, `"per"` and `"sym"`. A price chart inside is rescaled by the same factor (event `ds:scale`). The numbers come from the `data-ds-rates` block (see `calc`).
- `data-ds-rates` on `<script type="application/json">`: `{"rates":{"24":12775,…},"prev":{…},"per":{"10":"per 10 grams",…},"names":{"24":"24K · 99.9% pure",…},"gst":0.03,"hallmark":45,"etf_fee":0.001}`. The page prints the first values; the script only recalculates.
- `data-ds-quote` on the wrapper (the page's top section): purity and weight chips (`data-ds-quote-pick="karat"` and `"grams"`, buttons with `data-value`) change the price, the change, the unit and the symbol line, which carry `data-q="price"`, `"change"`, `"per"` and `"sym"`. A price chart inside is rescaled by the same factor (event `ds:scale`). The numbers come from the `data-ds-rates` block (see `calc`).
- `data-ds-rates` on `<script type="application/json">`: `{"rates":{"24":12775,…},"prev":{…},"per":{"10":"per 10 grams",…},"names":{"24":"24K · 99.9% pure",…},"gst":0.03,"hallmark":45,"etf_fee":0.001}`. The page prints the first values; the script only recalculates.
- `data-ds-announce="Reliance Industries price"` on the price: when the price changes, the live region reads the label, the new price and the move (up or down by how much).
- `data-ds-cycle="RELIANCE · NSE|RELIANCE · BSE"` on the symbol button: each press shows the next option; every `[data-ds-cycle-mirror]` (section bar, bottom bar) shows the same one.

## Code
`<div class="ds-price-block"><div class="ds-price-block-top">…</div><button class="ds-price-block-sym">…</button><h1 class="ds-price-block-title">…</h1><div class="ds-price-block-price"><b class="ds-price-block-ltp">…</b>…</div><p class="ds-asof">…</p></div>`

## Screenshots
Gallery `docs/patterns.html`.

Figures may sit inside the block, after the lead, as `ds-stats--tiles` (a listed IPO page). They keep 16px above.
