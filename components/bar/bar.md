# Bar

**Status:** beta · **Since:** 0.3.0 · **Code:** `bar.css`, demo `bar.html`

## Overview
A thin horizontal bar showing a share of a whole: shareholding, buy and sell split. The value is always also written as text next to it. For a position between a low and a high, use the range scale (later batch).

## Anatomy
Track (soft grey) → fill `<i>` whose width is `--v`. Split: two fills in one row with a 2px gap.

## Variants
Default brand fill · `--up`, `--down` · `--series-1…4` (chart colours: categories, never change) · `--split` (first up, second down).

## States
Static. The fill animates to a new value (`--duration-data`); reduced motion makes it instant.

## Spec
Height `--bh` (4px, the one bar height); radius pill. Data reaches the bar only as `style="--v:49.62%"` (the markup gate allows custom properties only).

## Themes
Fills use the chart and change tokens, which hold 3:1 against the track in both themes. Because the number is written out, the bar is decorative.

## Responsive
Fills its container.

## Accessibility
Decorative bars are `aria-hidden="true"`. A bar that is the only display of a value uses `role="progressbar"` with `aria-valuenow`, `aria-label`.

## Content
Label, share with 2 decimals and `%`, bar. Series order is fixed per page.

## Do / don't
- Do: write the value as text. Do: keep the same series colour for the same holder everywhere. Do: use split only for two shares of one whole.
- Don't: use green and red for categories. Don't: make bars taller for emphasis. Don't: chart values with no real scale.

## Changed in 0.17.0
On first view the fill grows from the left over 0.55s; legend rows follow 0.1s and 0.3s later. Reduced motion shows the final bar.

## Code
`<div class="ds-bar ds-bar--series-1" aria-hidden="true" style="--v:49.62%"><i></i></div>`

## Screenshots
Gallery `docs/components.html`.
