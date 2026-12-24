# Column chart

**Status:** beta · **Since:** 0.16.0 · **Code:** `column-chart.css`, demo `column-chart.html`

## Overview
A few columns to compare one value across days or years: delivery volume by session, dividend per share by year. For revenue and profit over many periods with keys use **bar-chart**.

## Anatomy
Per column: value above · the bar (height `--r` of the plot, optional inner part `--in` for a share) · label under · optional second line (percentage).

## Variants
Single bar (dividend) or bar with an inner part (delivery). The key list `ds-column-key` names the two parts when there are two.

## States
Static. Columns grow from the baseline when their card scrolls into view; reduced motion shows the final height.

## Spec
Plot height 160px phone, 200px web. Bar width 40px at most (70% of the column), gap 8px phone and 16px web. Values 12px medium above the bar, labels in the label role.

## Themes
Bars use `--chart-bar`, the inner part `--chart-1`. Values and labels are text, so the numbers are readable without the colours.

## Responsive
Up to eight columns fit at 360px; more should use **bar-chart**.

## Accessibility
Every value is printed as text above its column, so the chart needs no tooltip. The list is a plain `ul`.

## Content
Compact numbers for volume (Cr, L, K), ₹ with two decimals for money. Labels: short date or "FY25".

## Do / don't
- Do: start the baseline at zero. Don't: add gridlines or an axis; the values are the axis.

## Changed in 0.17.0
Columns grow up from the baseline 70ms apart. `ds-columns--latest` lights the newest column in the chart colour (dividends by year).

## Changed in 0.18.0
`ds-columns--few`: a shorter plot (96px phone, 112px web) and 14px values, for a handful of columns. `ds-column-head`: the chart title left and its unit right, inside the card. `ds-columns--up`: the newest column in the up colour (money paid out).

## Code
`<li class="ds-column"><b>₹5.5</b><span class="ds-column-bar" style="--r:.55"></span><em>FY25</em></li>`

## Returns compared (`ds-columns--returns`)
One column for each choice (a fund, its category, a deposit). The column is as tall as the larger of money put in and value; the inner part (`--in`) is what is common to both, grey; the rest is the gain (up colour) or, with `is-loss`, the part lost (down colour). Inside a `ds-returns-graph` figure with a three-part key. Value then percentage above, name below, so nothing rests on colour.
