# Gauge

**Status:** beta · **Since:** 0.16.0 · **Code:** `gauge.css`, demo `gauge.html`

## Overview
The overall reading of many signals as one word: Bearish, Neutral or Bullish. Use it for the technical summary; use **meter** for the signals behind it. For one plain value use **scale** or **stat**.

## Anatomy
Half dial with three arcs (the current zone lit, the others at 30%) · zone names on the dial · a needle that points at the reading · the verdict word under it.

## Variants
Verdict colour classes `ds-gauge-verdict--bear`, `--neu`, `--bull` and the arc classes. The needle angle is set with `--a` (−80deg to +80deg) on the figure.

## States
Lit zone `is-on`. When the card scrolls into view the needle swings from the centre to `--a`. Reduced motion: it appears at `--a`.

## Spec
Dial 240px wide at most (viewBox 240×140), arcs 14px, needle 3px. Zone names 12px medium.

## Themes
Arcs use the change colours (red, green) and the neutral grey (`--chart-bar-selected`, as on the old pages) for neutral; names and needle use text tokens. Zone and verdict are always also written as words.

## Responsive
Shrinks to the card width on phone; the card puts the counts beside it from 641px.

## Accessibility
The svg has `role="img"` and a label that names the verdict. The verdict word and the counts are real text next to it.

## Content
Verdict is one word. Under it say how many indicators agree: "6 bullish, 2 neutral and 10 bearish".

## Do / don't
- Do: say it is not advice nearby. Don't: show a gauge for fewer than five signals.

## Changed in 0.17.0
The needle starts at the left end and swings to the reading in 1s with a small overshoot; the lit arc fades up. The neutral zone is grey (`--chart-bar-selected`), not a colour.

## Changed in 0.18.0
Web: the summary card is compact (200px dial) with the signal bar and sentence centred beside it.

## Code
`<figure class="ds-gauge" style="--a:-18deg"><svg viewBox="0 0 240 140" role="img" aria-label="Technical summary: Bearish">…</svg><figcaption class="ds-gauge-verdict ds-gauge-verdict--bear">Bearish</figcaption></figure>` (build the svg with `tools/render.py: gauge()`).
