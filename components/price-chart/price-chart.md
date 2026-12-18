# Price chart

**Status:** beta · **Since:** 0.5.0 · dots and interactions in 0.7.0 · **Code:** `price-chart.css`, demo `price-chart.html`

## Overview
The price over a period, as a line or as candles. Plain SVG and CSS drawn on the server, readable with no script. The shared script (`foundations/ds.js`) then adds the readout, crosshair, tooltip, period and chart-type switching, and the draw-in.

## Anatomy
Readout (price, change, time) · plot (dotted fade under the line, the line, dashed previous-close line, or candles) · tags (High, Low, Prev close) · time labels under the plot (five on 1D, three on longer periods), ticks on the right edge. The dotted fade is the signature of the old pages and is kept. No gridlines and no axis numbers: the three tags carry the scale.

## Variants
`ds-price-chart--bare` hides the readout row when the page already shows the price above the chart (the stock page).

| Markup | Use |
|---|---|
| line (default) | 1D to All |
| candles (`ds-price-chart-wick` + `-body`) | Same ranges, chart-type chip "Candle" |
| `ds-price-chart--down` | The line and area take the down colour. Up is the default |

Line colour follows the period's change: last price vs previous close for 1D, vs the first price of the period for longer ranges. Candles colour themselves (close above open is up).

## States
Draw-in: the line draws from the left when it scrolls into view and again on every period or type switch, the dots wipe in under it, the end dot pops in (see Changed in 0.17.0). Reduced motion makes it instant.

## Spec
Plot height `--plot` (220px on a phone, 252px on web). SVG `viewBox="0 0 100 100" preserveAspectRatio="none"`, strokes `non-scaling-stroke`, so one drawing fits every width. The dots are CSS: a `radial-gradient` 4px grid (1.05px dots) clipped to the area under the line with `clip-path: polygon()` (`--area`, percent coordinates) and faded with a mask, so they stay round at every width. Marks sit between 12% and 88% of the height so tags have room. Tags and time labels are HTML (12px, muted, tabular numbers), placed with `--x` and `--y`; a tag slides so it stays inside the plot at either edge.

## Themes
Line and candles use `--chart-up` / `--change-down`, tuned per theme. Tag text uses `--text-muted` and `--text-primary` on a soft surface backing.

## Responsive
Same at 390 and 1280: only the width changes. Labels never shrink, because they are not inside the SVG.

## Accessibility
The plot is `role="img"` with a label giving open, high, low and last, so the figures are in text. The marks and time labels are `aria-hidden`.

## Content
Time labels: first, middle, last (or the data's real end, "1:24 PM", if the session is not over). Never label a time the data does not reach. Missing data: show "Not available", not an empty plot.

## Interactions (built, in `foundations/ds.js`)
Markup contract: `<figure data-ds-chart data-reveal>` with a JSON block `{"prev": 1335.7, "ranges": {"1D": [[time,o,h,l,c], …], …}}`, `[data-r="price|change|time"]` readouts, and chips groups `[data-ds-chart-range]` (buttons with `data-value`) and `[data-ds-chart-type]` (`line` or `candle`). Hover or touch shows the dimmed rest of the chart, a crosshair, a point and a time pill (candles: a band, a price line and chip, and an O H L C line); ← → Home End step along the chart and Esc clears; the readout follows the pointer, returns to the latest price on leave, and fires `ds:hover`. Switching range or type redraws the same structure the server prints. Tested in a real browser by `tools/smoke.py`.

## Do / don't
- Do: include previous close on the 1D chart. Do: scale the y-range to the data (and the previous close). Do: write the high and low.
- Don't: glow or heavy gridlines. Don't: draw a flat line for missing data. Don't: colour by anything but change.

## Kept and changed from the old page
Kept: the dotted fade, draw-in, crosshair and tooltip, period and type switching. Changed (0.13.0): back to the previous version's axis, with two price ticks on faint dashed gridlines, a dot on the high and low and a ringed dot on the last price; 1D runs on the session clock (9:15 AM to 3:30 PM) so a part-day line stops where trading stopped; on phone 3M and 3Y step aside so the period row and the line/candle switch share one line.

## Changed in 0.17.0
Motion is the old pages' own: the line draws left to right in 1.5s on first view (0.4s delay) and 1.3s on a period or type switch (a clip wipe, because a non-scaling stroke cannot dash-draw), the dotted fade wipes in over 0.9s, the end dot pops in with a pulsing ring, candles grow staggered 7ms apart. Reduced motion shows the final chart.
Hover (line): the chart after the pointer dims, a crosshair follows, a point in the up or down colour replaces the end dot, a time pill sits at the bottom of the plot, and the price and change above the chart (`data-ds-price`, `data-ds-change`) follow the pointer and return on leave. Hover (candles): a faint band behind the candle, a dashed price line with a price chip on the right edge, an O H L C line at the top of the plot (the High, Low and Prev close tags step aside), and the time in the pill. Keys: ← → Home End, Esc.
1D draws from the previous close, with x labels placed at their time on the session clock; the neutral reading everywhere is grey (`--chart-bar-selected`).

## Changed in 0.18.0
The plot ends before a 56px axis gutter on the right (`--axis`). Price ticks, the "Prev close" label with its value, and the candle hover chip sit in the gutter, centred on their line, so the line never runs under them; the time row ends with the plot. A tick closer than 12% of the plot to the previous-close line is left out.

## Changed in 0.19.0
`data-cur` on the figure sets the unit before a price in the readout and the High / Low tags; the default is ₹, and `data-cur=""` prints none (index values are points). `render.price_chart(..., cur='')` writes it.

## Code
`<figure class="ds-price-chart"><div class="ds-price-chart-plot" role="img" aria-label="…"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">…</svg><span class="ds-price-chart-tag ds-price-chart-tag--high" style="--x:42%;--y:14%">High <b>1,346.70</b></span></div><div class="ds-price-chart-x">…</div></figure>`

## Screenshots
Gallery `docs/components.html`: real Reliance 1-minute candles (4 Dec 2026, to 1:24 PM) and daily candles for the month.
## Changed in 0.24.0
- **A chart that starts on a longer range** (`render.price_chart(..., first='10D', types=False)`): the first range is spaced evenly in time order, there is no previous-close line, the line colour compares the last point with the first, and the time row shows three dates (first, middle, last). `types=False` leaves out the line and candle switch (a daily rate has no candles) and the payload's `prev` is `null`. Used for the gold rate, which has no intraday.
- **Phone:** the rule that hides the 3M and 3Y chips so the range row shares a line with the line/candle switch now applies only when that switch is present.
- **Rescale:** a page can fire `ds:scale` on the figure with a factor; every range is multiplied against the series as printed and the chart redraws (the gold page's purity and weight chips).
