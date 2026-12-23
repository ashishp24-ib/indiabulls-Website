# Stat

**Status:** beta · **Since:** 0.3.0 · **Version:** 1.1.0 · **Code:** `stat.css`, demo `stat.html`

## Overview
A grid of label and value pairs: trading details, fundamentals, returns. Numbers lead; labels are small and grey. Built as a `<dl>`.

## Anatomy
`dt` label (12/500 muted) above `dd` value (16/550, tabular; the same size in the scale ends). Optional `small` sub-line inside `dd`.

## Variants
| Class | Use |
|---|---|
| `ds-stats` (2 columns phone, 3 web) | Trading details, fundamentals |
| `ds-stats--web-3 / --web-4 / --web-5 / --web-7` | More columns on web (a `--read` grid of four goes 2 by 2 between 641px and 1024px) |
| `ds-stats--phone-1 / --phone-3` | 1 or 3 columns on phone (tiles) |
| `ds-stats--tiles` | Each pair in a hairline tile (1px border, no fill): returns, growth |
| `ds-stats--tiles ds-stats--read` | **Quick read** card, as on the stock page: the label, the reading as a plain sentence ("25% above industry") at the sub-heading size (`--fs-h3`: 16px phone, 18px web), what it measures in `small`, then `ds-stat-compare` at the foot: two rows of name, value and bar (this stock in the chart colour, the comparison in grey) that line up across the cards. Use `--phone-1 --web-3` |
| `ds-stat--wide` | One item takes the whole row (a long value such as the index method) |
| `ds-stats--ends` | Two figures at the two ends of a bar, in a card head (buy and sell totals, put and call open interest) |

## States
Static.

## Spec
Gap 12px by 20px (24 web); tile padding 12px 16px, radius `--rad-tile`, 1px `--border-default` border, no fill. Values never wrap awkwardly: long values break anywhere.

## Themes
Label `--text-muted` and value `--text-primary` pass 4.5:1 on page and on tile fill, both themes.

## Responsive
Column count set by the modifiers above; 7 tiles on phone leave a short last row, which is fine.

## Accessibility
`dl`/`dt`/`dd` give the pairing to screen readers. Put a change in the value with **change** `--plain`.

## Content
Label: noun, sentence case, with unit in brackets if needed ("P/E (TTM)"). Value: formatted number, Indian grouping, unit after it. Missing value: "Not available", never 0.

## Meaning next to the number
The sub-line is where a plain comparison goes: "Higher than the industry's 15.10". State a fact and its reference; never say good, bad, buy or sell.

## Do / don't
- Do: keep labels to 1 to 3 words. Do: use the sub-line for context ("Industry 15.10"). Do: use tiles only for a row of comparable values.
- Don't: border the tiles. Don't: put a value in colour unless it is a change. Don't: mix tiles and plain pairs in one grid.

## Changed in 0.34.0
`ds-stats--scroll` (with `--tiles`): on a phone (up to 640px) the tiles are one row, 144px each, that scrolls sideways with snap; the next tile peeks in to show there is more. Web keeps its grid.

`ds-stats--five` (with `--tiles --web-5`): on a phone five tiles sit as three in the first row and two below, so none is off screen.

## Changed in 0.18.0
Tiles: a lone last tile keeps its column width (it used to stretch across the row on a phone); values line up along the bottom when a label wraps to two lines. `--ends` with three stats puts the middle one in the centre. `ds-stat--wide` spans two columns for a long value. Quick read (`--read`): label, the reading at sub-heading size 8px under it (so the cards line up from the top), one short muted note, then `ds-stat-compare`: two labelled bars at the foot of the card (this stock or year in `--chart-1`, what it is compared with in grey), built from `bar`, so they line up across the cards and grow in on reveal. No icon.

## Script hooks
- `data-ds-count="8.69"` (with `data-dec`, `data-prefix`, `data-suffix`) on a value: it counts up once when the card comes into view; the final text is in the markup, so nothing depends on the script. The pages do not use it yet.

## Code
`<dl class="ds-stats ds-stats--web-4"><div class="ds-stat"><dt>Open</dt><dd>1,335.50</dd></div>…</dl>`

## Screenshots
Gallery `docs/components.html`.
