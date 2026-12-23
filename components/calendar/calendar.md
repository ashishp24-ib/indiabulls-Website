# Calendar

**Status:** beta · **Since:** 0.32.0 · **Code:** `calendar.css`, demo `calendar.html`

## Overview
A calendar of dated events, as weeks of days: the IPO calendar shows when issues open, close, are allotted and list. A day with something on it is a link; picking it highlights it and scrolls the list of day cards beside the grid (below it on a phone) to that day. Every day is a card in that list, and a click on a card picks its day too. For a plain list of dated rows use **event**; for one event per row with an amount use **news**.

## Anatomy
Key (what each coloured dot means) · weekday header · weeks of seven days · per day: the number, the month name under the number on the first of a month, and one mark for each kind of event with its count · the list of day cards (`ds-cal-days` holding `ds-events`, one `ds-event` per day; names inside a card may be links).

## Variants
None. The mark colour is a class on the mark and its key entry: `ds-cal-open`, `ds-cal-close`, `ds-cal-allot`, `ds-cal-list`.

## States
Day with events: a link with a hairline. Day with none: plain muted number. Picked day (`is-on`): tinted with a 2px brand outline in the grid; its card is tinted with a 4px brand bar at the left. Hover: a soft fill. Focus: the focus ring. Without script the grid links jump to the day in the list, and every day is listed (it always is).

## Spec
Gap between days 4px. Day: 56px tall on a phone, 96px on web, 4px padding (8px on web), number 14/20 medium. Marks 11px, dot 8px. Web: the grid takes three fifths, the list two fifths; under 1025px the list sits below the grid. The list is 384px tall and scrolls.

## Themes
Dots use the text tokens (`--text-info`, `--text-warning`, `--text-muted`, `--text-success`), the picked day `--bg-brand-subtle` and `--border-brand`. Both themes pass the contrast gate.

## Changed in 0.36.0
The list beside the grid shows that it scrolls: a thin scrollbar and a soft shadow at the bottom edge while more days are below (the shadow goes at the end). A day line is its tag, then the names in their own `span`: above 640px the tags make one 112px column and the names the next, so the lines scan down; on a phone the names sit under the tag. The card title is the weekday; the date is in the tile.

On a phone the scrolling day row is `position:relative`, so the screen-reader labels in the day tiles (`ds-sr-only`, absolutely positioned) are held inside it. Before, they sat against an ancestor outside the scroll box and could widen the page to 557px while it loaded (the responsive check caught it on /ipo).

## Responsive
Phone (up to 640px): the grid becomes one row of 56px day tiles (the next one peeks in) (weekday, date, the marks) that scrolls sideways, and only the picked day's card shows below it, so there is no long list to scroll past. Each tile carries its weekday in a `ds-phone-only` `small`. Without script every card shows. Above 640px: the grid of weeks, the list beside it.

## Accessibility
The list is a scrollable region (`tabindex="0"`, labelled). A real table: weekday `th` headers, one row per week. A day link reads its date and counts ("22 December: 4 open, 3 close") in `ds-sr-only` text; the marks are `aria-hidden` and never the only carrier of the meaning, since every event is also written in the list. The picked day is marked `aria-current="date"`.

## Content
The key in sentence case: Bidding opens, Bidding closes, Allotment, Listing. A mark is the count of events of that kind that day.

## Do / don't
- Do: keep the list of every day in the markup for readers without script and for search engines. Do: show the month name on the first day of each month.
- Don't: put names in the day cells. Don't: more than four kinds of event.

## Script hooks
- `data-ds-cal` on the wrapper: a click on `[data-ds-cal-day]` (or on a `.ds-event[data-day]` card, not on a link inside it) moves `is-on` to that day and its card, sets `aria-current` on the day link, and scrolls the `.ds-cal-days` list to the card. It does not jump the page. The day marked `is-on` in the markup is picked first.
