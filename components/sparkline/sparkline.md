# Sparkline

**Status:** beta · **Since:** 0.4.0 · **Code:** `sparkline.css`, demo `sparkline.html`

## Overview
A tiny trend line in a table row: the shape of the price over the period. No axes, no labels, no hover. For a real chart use the instrument chart (later batch).

## Anatomy
`<svg viewBox="0 0 64 24">` with one `<polyline>`. 64 by 24px.

## Variants
Default grey, `--up`, `--down`. Colour follows the period's change (close vs previous close, or first vs last for longer periods), and the change is written next to it.

## States
Static.

## Spec
Stroke 1.5px, round caps, `vector-effect: non-scaling-stroke`. Colours `--change-up`, `--change-down`, `--text-muted`. Points are computed on the server, scaled to the box with 2px margin; 24 or so points are enough.

## Themes / Responsive
Same in both themes; fixed size. In a table it sits in its own column.

## Accessibility
`role="img"` with a label ("1 month trend: up"). The real value is the change figure beside it.

## Content
Needs a real series. If there is none, show "Not available", not a flat line.

## Do / don't
- Do: pair it with the signed change. Do: use the same period in every row of a table. Do: scale each line to its own min and max.
- Don't: compare heights between rows. Don't: add dots, areas or tooltips. Don't: draw a flat line for missing data.

## Code
`<svg class="ds-sparkline ds-sparkline--up" viewBox="0 0 64 24" role="img" aria-label="1 month trend: up"><polyline points="0,22 2.7,20.2 …"/></svg>`

## Screenshots
Gallery `docs/components.html` (points from real Reliance candles).
