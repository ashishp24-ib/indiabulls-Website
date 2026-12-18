# Globe

**Status:** beta · **Since:** 0.19.0 · **Code:** `globe.css`, script `globe()` in `foundations/ds.js`, demo `globe.html`

## Overview
World stock markets on a turning globe, for the Global indices panel of the all indices page. It shows where markets are, which are up or down,
which are in their night (closed), and how a market's move reaches India. Beside it: the selected market's value and levels, and one row per region.
The globe is the picture; the table under it is the list. Every value on the globe is also in the table.

## Anatomy
A `ds-card ds-globe` with two parts:
- `ds-globe-view`: a `<canvas>` (role img, a label that counts markets up and down), the key (Day, Night now, Global cue to India) and a one-line hint.
- `ds-globe-side`: `ds-globe-sel` (country and city, market name, value and change, a `ds-stats` row of Open, High, Low, Prev. close; the fields carry `data-g`) and `ds-globe-regions` (one button per region: name, up and down count, average move).
- A `<script type="application/json">` with the land dots and markets (below).

## Variants
One. `data-ds-globe-chips="#id"` links it to a chips group that filters the table by region: a chip flies the globe to that region and labels its markets, and the region rows press those chips. Without it the region rows filter the globe alone.

## States
Turning slowly (about 4° a second) only while on screen; stopped off screen, in a hidden tab or a background browser tab. Dragging (touch turns it sideways only, so the page still scrolls), then a short glide. A marker under the pointer grows; the selected marker has a dark ring, a label, and a dashed arc to India. Reduced motion: no spin, no pulse; it draws on demand.

## Spec
Flat: a faint disc and a hairline rim, no glow, shading or graticule. Land dots dim toward the edge and on today's night side (the sun's real position). Markers are `--change-up` / `--change-down`, sized by the size of the move, with one soft pulse ring. Labels are pills on `--bg-surface` and never overlap. Colours are read from the tokens and read again when the theme changes. Canvas 440px at most (340px on a phone), square. Web: globe and side in two columns (5:4), 32px apart; phone: one column.

## Data
`{ dots: [lat*10, lon*10, ...], mk: [{la, lo, up, rg, city, lead, n, pc, ct, v, ch, o, h, l, pv}], start: [lat, lon], sel, reg: {region: [lat, lon]} }`. `lead` is 1 for the first market of a city (one marker per city; a second tap on it steps to its next market). Values are printed text (`v`, `ch`, `o`, ...), formatted on the server.

## Themes / Responsive
Both themes, from tokens. On a phone, put `ds-globe-panel` on the panel that holds the globe and the table: the table comes first and the globe after it.

## Accessibility
The canvas is a picture with a label; the table carries every market, and a table row `tr[data-globe="n"]` selects market n (the row gets `is-selected`, the side updates with `aria-live="polite"`). Region rows are buttons with `aria-pressed`.

## Content
Names as the exchanges publish them; values in each market's own points; signed changes with a true minus.

## Do / don't
- Do: keep the table; the globe never replaces it. Do: show the night side, so closed markets read as closed.
- Don't: add a second globe to a page. Don't: show prices that are not in the table.

## Code
See `globe.html`. The page markup: `src/indices.py` (Global indices panel).

## Screenshots
Gallery `docs/components.html`; page `pages/indices/index.html#global`.
