# Legend

**Status:** beta · **Since:** 0.14.0 · **Code:** `legend.css`, demo `legend.html`

## Overview
Names the parts of a donut and gives each its exact number: shareholding (Promoters, DII, FII, Public). Use it with **donut** so nothing is colour-only. For a single value use **stat**.

## Anatomy
Per row: colour dot and name · share (tabular) · change pill since the last period (`change`, `--flat` for 0.00%) · thin bar (`bar`) across the full row.

## Variants
Row colour `ds-legend--1…4` on the `li` (the same series colours as the donut slices and `bar--series-N`). Series colours are categories, never gains or losses.

## States
Default. **Linked:** the shared script adds `is-on` to a row (and to its donut arc) on hover or keyboard focus of either, and the other rows and arcs step back to 45%. Reduced motion: no fade.

## Spec
Row gap 16px; columns: name (fills), share, change pill (min 64px, right aligned). The bar is 4px and spans the row. Dot 8px.

## Themes
Colours come from `--chart-N`; text from `--text-primary`. Both themes pass the contrast gate.

## Responsive
Same layout at 360 and 1280: three columns plus the bar underneath. The card around it is 100% wide on phone, and the donut sits above the rows.

## Accessibility
A legend is a plain list; every number is text. The change pill carries a sign or "0.00%", never colour alone. Rows are focusable (`tabindex="0"`) only when the donut link is enabled.

## Content
Names: Promoters, DII, FII, Public. Share with two decimals and "%". Change since the previous quarter, with a sign ("+0.02%", "−0.10%"); a missing previous quarter leaves the pill out.

## Do / don't
- Do: keep each holder's colour the same in donut, dot and bar. Do: write the share as text. Do: show 0.00% as a flat pill.
- Don't: more than four rows. Don't: colour a row green or red for being up or down (the pill does that).

## Changed in 0.18.0
Web: one line per holder, name · bar · value · change; phone keeps the bar under the name.

## Script hooks
- `data-ds-linked` on the card that holds the donut and the legend: hover or focus on a legend row or an arc lights both and shows that share in the middle of the donut.

## Code
`<ul class="ds-legend"><li class="ds-legend--3"><span class="ds-legend-name">Promoters</span><b class="ds-legend-value">49.62%</b><span class="ds-change ds-change--flat">0.00%</span><span class="ds-bar" aria-hidden="true" style="--v:49.62%"><i></i></span></li>…</ul>`

## Changed in 0.25.0
On a phone, a row with no change pill puts its value at the end of the row (it used to stop short, leaving an empty pill column).
The value column is at least 64px, so values of different lengths line up row to row. On web, a row with no change pill drops the empty last column (the gold calculator's cost split).
