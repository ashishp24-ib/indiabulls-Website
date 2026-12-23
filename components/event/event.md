# Event

**Status:** beta · **Since:** 0.16.0 · **Code:** `event.css`, demo `event.html`

## Overview
One dated company event per row: results, dividends, meetings, bonus and splits. Rows group under a year heading (`h3`) and sit in a flush card. For a plain list of headlines use **news**.

## Anatomy
Date tile (day over month) · title with an optional **Upcoming** badge · one line of detail · at the end a time or an amount with its unit, or a link when there is nothing to show.

## Variants
None. The end slot is `ds-event-end` (value over unit) or any link. `data-filter="results"` on the row lets a chips group filter the list (`data-ds-chipfilter`).

## States
Default, filtered out (`hidden`). Rows are not interactive, so there is no hover state; links in the end slot carry their own.

## Spec
Grid: 48px date tile, flexible middle, auto end. Row padding 12px by the card inset; hairline between rows. Title 14/20 medium, detail and unit use the label role, value 14/20 semibold.

## Themes
Tile uses `--bg-surface-subtle`, the badge `--bg-brand-subtle` with `--text-brand`. Both themes pass the contrast gate.

## Responsive
Same grid at 360 and 1280; the middle column wraps to two lines before the end column moves.

## Accessibility
A list (`ul`). The badge is text. Dates are written as text (day, month); the year is the heading above the group.

## Content
Type in sentence case ("Quarterly result", "Board meeting", "AGM"). Amount as ₹ with "per share" under it. Time with its zone under it.

## Do / don't
- Do: newest first within a year; mark future events Upcoming. Don't: put a long sentence in the detail line.

## Changed in 0.32.0
An event may list lines under its title: a `p` per line, a `ds-table-tag` and the names after it (the IPO calendar: one row per date, a line each for bidding opens, bidding closes, allotment and listing). The lines sit 8px apart, 14/20, in the primary text colour. A card with `data-ds-more` and `data-ds-more-btn` folds a long event list the way it folds a table. The date tile sits at the top of the row (it was centred, which floated it in a tall row), and a row with `hidden` is hidden (the grid display had kept it visible).

## Changed in 0.18.0
The event name is 16px (`--fs-md`), a step above the date number. The date tile has a hairline and the `--bg-tint` fill, so it stays visible in dark. An `event` row can sit inside an accordion summary. Actions use `ds-link--arrow`.

## Script hooks
- `data-ds-filter-group` on a year group (its heading and list): the group hides when the type chips leave none of its rows; `[data-ds-empty]` shows when nothing matches at all.

## Code
`<li class="ds-event"><span class="ds-event-date"><b>16</b><small>Aug</small></span><span class="ds-event-main"><b>Dividend</b><small>Ex-dividend date</small></span><span class="ds-event-end"><b>₹5.50</b><small>per share</small></span></li>`
