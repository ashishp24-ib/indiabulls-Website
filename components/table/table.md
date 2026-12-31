# Table

**Status:** beta · **Since:** 0.3.0 · **Code:** `table.css`, demo `table.html`

## Overview
The one table for every list of numbers: depth, peers, funds, financial statements. Option chains, ladders and pivots will be variants of this, not new tables. Always inside a `ds-card--flush`.

## Anatomy
Scroll wrapper `ds-table` → `<table>` → head (12/500 muted) → rows (36px, 14/500 numbers, 14/400 first column) → optional foot. Hairline between rows only.

## Variants
| Markup | Use |
|---|---|
| default | Numbers right-aligned, first column left and sticky |
| `ds-table--wide` | With `--text`: a comparison of several text columns. On a phone each column keeps 128px and the table scrolls sideways under the sticky first column |
| `ds-table--even` | Number tables: on web every column gets the same width, so the gaps between columns are regular (automatic widths gave a long head or a wide value the extra room). A phone keeps automatic widths. Added in 0.25.0 for the gold page |
| `ds-table--prose` | With `--text`: columns of sentences (the calculator pages' tables). On a phone each column after the first keeps 288px and a `--compact` label 128 to 200px, so a cell takes two or three lines and the table scrolls sideways |
| `ds-table--text` | Words, left-aligned, wrapping |
| `ds-table--label` | With `--text`: the row label in medium weight, for comparisons and glossaries (the IPO page's price band, categories, Mainboard vs SME and glossary tables) |
| `ds-table--depth` | Four equal columns that all fit a 360px phone: prices left, quantities right, no sticky column |
| `td.ds-table-bar` (+ `--down`) | A soft bar behind a number, width `--v` (depth quantity) |
| `span.ds-table-tag` in a cell | A small pill for a type or kind (Mainboard, SME): tinted fill, hairline ring, label size, medium weight |
| `span.ds-table-name` in a first cell | Avatar tile beside the name; the name wraps, the tile does not shrink |
| `a` directly in `span.ds-table-name` | The name as a plain-text link (primary colour, medium weight, no underline): with `data-ds-rowlink` on the `<table>` the whole row is the link, and the name underlines when the pointer is on the row. Keyboards, screen readers and crawlers still get a real link (the IPO lists) |
| `<small>` in a cell | Sub-line: ticker, change |

## States
Row hover (soft fill, hover devices only). Scroll edge fade shows on a side that has more content. Focus: the wrapper is focusable and shows a ring.

## Spec
Cell padding 8px 12px (8px phone, 16px first and last); first column min 152px, max 200px, wraps to two lines. Row lines `--border-subtle`. Tabular numbers.

## Themes
Text and muted head pass 4.5:1 on the surface; bars use change tints.

## Responsive
Never scrolls the page: the wrapper scrolls inside the card. Phone shows the name column plus as many numbers as fit; the rest scroll under a fade.

## Accessibility
Wrapper: `role="region"`, `tabindex="0"`, `aria-label`. `<caption class="ds-sr-only">` or the label names the table. Head cells `scope="col"`, row labels `scope="row"`. Bars are decorative; the number is the value.

## Content
Short column heads, units in the head ("Market cap (Cr)"). Missing value: "Not available", not 0. "See more" is a card footer, not a table row.

## Do / don't
- Do: put totals outside the table (stats) when labels are long. Do: align numbers right. Do: keep the first column for the name.
- Don't: vertical lines or zebra stripes. Don't: put a card inside a cell. Don't: colour a column except changes.

## Changed in 0.17.0
A name never runs to a third line: the first column clamps to two lines with an ellipsis (phone 168 to 200px, web up to 288px) and the full name stays in the link. Logos in a row are square tiles. The ticker is hidden visually on phone (the link still names the stock). Depth bars shade in with the card.

## Changed in 0.18.0
The key row (`tr.is-key`) is tinted across every cell, the sticky first cell included (it used to tint only part of the row). `ds-table--compact`: the first column takes only what it needs, for short labels such as option contracts. Depth totals are primary text at 500. Sortable headings show a quiet two-way arrow until sorted.

## Changed in 0.19.0
Sorting handles text columns: a name column sorts A to Z on the first click (numbers still sort high to low first). In a See more card that is still closed, the first rows of the new order are the ones shown. `<table data-ds-rowlink>`: a click anywhere on a row opens the row's first link (the name stays a real link for keyboards and screen readers).

## Script hooks
- `data-ds-sort` on the `<table>`: each `th` holds a `button[data-key]` and carries `aria-sort`; rows carry `data-<key>` values. A text column sorts A to Z on the first press, a number column high to low; the next press reverses.
- `data-ds-rowlink` on the `<table>`: a click anywhere on a body row opens the row's first link (the name), as a tap on a list row does in the app. The name stays a real link for keyboards, screen readers and crawlers; another link or button in the row does its own job; Ctrl or Cmd opens a new tab.
- `data-ds-more="n"` on the card: rows after the first n start hidden; the card foot `button[data-ds-more-btn]` shows the rest, sets `data-ds-more-open` on the card and reads "See less" with the chevron up; pressing it again folds the rows back to n (and scrolls the card into view if its top is above the screen). Sorting while it is closed shows the first n rows of the new order.
- `data-ds-compare` on `div.ds-compare`: the boxes `input[data-f]` choose which `[data-f]` cells of the second table show; `button[data-compare]` (with `aria-controls`) opens and closes it, and is off with fewer than two chosen.

## Code
`<div class="ds-card ds-card--flush"><div class="ds-table" role="region" aria-label="…" tabindex="0"><table>…</table></div></div>`

## Screenshots
Gallery `docs/components.html`. Market depth demo uses **sample values**: the old site generated depth from the price; there is no depth feed.

## Changed in 0.31.0
- The type tag has no border: a soft fill with the kind's text colour, 2px above and below the word (it was a hairline pill with no air). Contrast is unchanged: the fill and text tokens are a pair.
- `ds-table-tag--info`, `ds-table-tag--warning` and `ds-table-tag--success`: a coloured pill (blue, amber, green) in place of the neutral one, set through `--tag-bg` and `--tag-text`. The IPO list shows Mainboard in blue and SME in amber. The colour only tells two kinds apart; the word is always in the pill.

## Changed in 0.36.0
`a` directly inside `ds-table-name`: the name reads as plain text, not as a link, and with `data-ds-rowlink` the row is the link (pointer cursor, name underlined on row hover). The IPO lists use it for the page of each issue.

A name link in a row header (`th`) is plain like one in a cell, and a row link underlines the name on hover when the name sits in a span with a small line under it (the IPO pages' similar IPOs, laid out like the stock page's peers).

## Changed in 0.35.0
`ds-table--cards` (with `--stack`): on a phone (up to 640px) each row of a list of items, such as the IPO lists, is a bordered card: the logo and name, a line under them (a `ds-phone-only` `small` in the name cell: the tag left, a short fact such as the subscription right), a hairline, then the other values in two columns, each under its small heading (`data-label`), and a button (`ds-button`) across the full width. Add `ds-table--cards-3` when the card has three short facts, so they sit in one row. On web the type tag follows the name (`ds-web-only` inside `ds-table-name`), so it needs no column of its own. Put `ds-web-only` on a column the card does not need (here the type and the subscription, which are in the line under the name, and the smaller facts). The wrapping `ds-card` loses its border so cards are not nested, and its foot link ("View all") becomes a card of its own. Web keeps the table.

## Changed in 0.33.0
`ds-table--stack` (with `--text`): on a phone (up to 640px) a table of words is one block per row. The row label comes first, then each other cell under its small heading (`data-label` on the `td`, left out on a two-column table, where the label and its text need no heading). No sideways scroll and no column of one word a line. Web keeps the table.

## Changed in 0.30.0
- `ds-table-tag`: a small pill for a type or kind in a cell. The IPO list shows Mainboard / SME as its own Type column, as the layout reference does.
- The table box is `position:relative` (1.10.1). The screen-reader-only text in a cell (an empty column header such as "Apply", a link's "for Company") is positioned absolutely; with a static box it sat outside the scroll area and made the page scroll sideways on a tablet (802px at 768px).

## Changed in 0.29.0
- `ds-table--label` (with `--text`): the row label in medium weight (the IPO page's text tables).
- A button in a cell keeps its own colours: the cell link rule (`td a`, dark and medium weight) no longer reaches `ds-button` (the IPO list's Apply button was dark on green).
- The IPO list uses the default number table with an avatar, the type as a sub-line, `ds-web-only` columns and `ds-phone-only` sub-lines, so a phone keeps the company, the price band and Apply on screen.

## Changed in 0.28.0
- `ds-table--prose` (with `--text`): on a phone each text column keeps 288px, and a `--compact` first column 128 to 200px (it was squeezed to about 100px, three or four lines a label). Cells no longer wrap to three, four or ten lines; the table scrolls sideways.

## Changed in 0.25.0
- `ds-table--wide` (with `--text`): on a phone every column keeps 128px and the table scrolls sideways under its sticky first column (the gold page's five ways to own gold). Before, six text columns squeezed to one word a line.
- A column heading can carry a `<small>` note under it, as a row heading and a cell can.

## Compare (`ds-compare`)
A list of like things with a box before each name (`label.ds-compare-pick`, `input[data-f]`), a card foot button (`data-compare`) and a hidden second table with one column per row of the list, its cells carrying the same `data-f`. The first box is checked and locked (the thing this page is about). Fewer than two chosen: the button is off and says to choose one more.

<!-- 1.17.1 -->
**1.17.1**: a sortable header is as tall as its 44px button (the button takes up the cell padding), not 60px.
