# Range (compact)

**Status:** beta · **Since:** 0.10.0 · **Code:** `range.css`, demo `range.html`

## Overview
A small 52-week range for a table cell: L, a colour track with a dot at today's price, H. It is the table version of the scale, so the red to amber to green colour stays.

## Anatomy
"L", track with a dot, "H".

## Variants
None.

## States
Static.

## Spec
Track 4px high, 48 to 80px wide, dot 8px with a 2px ring in the surface colour. `--p` is how far from the low to the high, in percent (data, set inline).

## Themes / Responsive
Same tokens in both themes.

## Accessibility
`role="img"` with an `aria-label` that says the position in words ("Price is 25 percent of the way from the 52-week low to the high"). The colour is never the only signal; the position is.

## Content
Say the position in the label. Do not show the numbers in the cell; the table has the price.

## Do / don't
- Do: use inside tables and lists. Don't: use it where there is room for the full scale.

## Code
`<div class="ds-range" role="img" aria-label="…" style="--p:25%"><span>L</span><i></i><span>H</span></div>`

## Screenshots
Gallery `docs/components.html`.
