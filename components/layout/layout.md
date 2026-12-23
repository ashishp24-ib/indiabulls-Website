# Layout

**Status:** beta · **Since:** 0.11.0 · **Code:** `layout.css`, demo `layout.html`

## Overview
The page frame every page uses: a centred container, a main column with an optional side card, a steady rhythm between sections, and a skip link.

## Anatomy
`ds-wrap` (container), `ds-layout` (main plus side card), `ds-section` (a block with its heading), `ds-skip` (skip to main content).

## Variants
| Class | Use |
|---|---|
| `ds-layout--full` | A page with no side card takes the full width on web. |
| `ds-split` (on a `ds-section`) | Web: the title and intro (`.ds-split-intro`) in a sticky left column (5 : 7, 64px gap); the content on the right. Stacks on phone and tablet. |
| `ds-layout--spacious` | A product page read top to bottom (Open Demat Account): sections 56px apart on phone and 96px on web, 24 / 32px under a title and between blocks, bands padded 56 / 80px. Notes stay 12px under their block. |
| `ds-section--band` | A full-width tinted strip (`--bg-tint`, visible in dark too) behind the section, 40px padding top and bottom (56px on web). The content keeps the page column. |

## States
The skip link is hidden until it has keyboard focus.

## Spec
Container 1280px, side padding 16px (32px on web, plus the phone safe areas). From 1025px `ds-layout` is two columns: the main column and a 360px side card with a 48px gap. Below that the side card is hidden. Sections are `--sp` apart (40px, 64px on web); section headings 20/28 (24/32 on web), weight 600; sub headings 16/24; 16px between the parts of a section. A jump to `#section` lands below the sticky header and section bar.

## Themes / Responsive
No colour of its own, so both themes work. Safe-area insets keep content clear of notches.

## Accessibility
Put `id="main"` on the main element and the skip link first in the body. Headings step h1, h2, h3 with none skipped. The side card is an `<aside>` with a label.

## Content
One h1 per page (the stock name and "Share Price"). Section headings name the section plus the company ("Reliance fundamentals").

## Do / don't
- Do: build every page from these four. Don't: add a page-only wrapper or margin.

## Changed in 0.17.0
Type steps, phone / web: price 32 / 36, page and section titles 20 / 24 (`--fs-lg`), sub-headings 16 / 18 (`--fs-h3`), key numbers 15 / 16 (`--fs-data`), reading text 14 / 15, labels and notes 12. Each role is one clear step from the next; a sub-heading is never the size of the numbers under it. The rail stretches the full height of the page so the sticky card stays in view. Spacing: 24 under the header to the breadcrumb on phone, 16 from the breadcrumb to the tabs; section headings balance their line breaks; link lists sit 24 under their section.

## Changed in 0.18.0
The grey tail after a sub-heading is regular weight, 12px after the heading. A one-line `ds-asof` intro sits tight under a section title. `ds-section-head` puts a control on the title row. `ds-phone-only` / `ds-web-only` show one of two views per screen size.

## Changed in 0.19.0
A tab panel inside a section (`[role="tabpanel"]`, e.g. Indian / Global indices) keeps the section rhythm: 16px between blocks, notes 12px under their block, link rows 24px apart. `ds-layout--full`: a page with no side card takes the full width on web (all indices, whose tables are wide).

## Changed in 0.21.0
`ds-split` (Open Demat Account: what is a demat account, FAQs) and `ds-section--band` (a tinted strip every few sections on a long page).

## Changed in 0.25.0
On a spacious page (`ds-layout--spacious`: the gold tabs, the Demat page) a section sub-heading (h3) sits 16px above its own content; the bigger block gap stays above the h3, so a heading no longer floats halfway between two blocks. Other pages (the stock page) keep their rhythm.

## Changed in 0.36.0
`ds-section-head` can hold page tabs (`ds-tabs`) and chips on one row (the IPO list pages: Current, Upcoming, Closed, Listed tabs and All / Mainboard / SME): the tabs take the free width and their line runs up to the chips. On a phone the chips go under the tabs.

## Changed in 0.31.0
A `ds-group` may start with an `h2` instead of an `h3`: it then looks like a section title (24px on web, 20px on a phone) and the one-line note under it behaves as under an h3. Use it when each block is a section of its own (the four IPO tables); keep `h3` for a sub-heading inside a section.

## Changed in 0.30.0
A one-line `ds-asof` note directly under a `ds-group` heading sits 4px under the heading (as under a section title) and 16px above the table or card it describes. Before, it sat 28px under the heading and 8px above the table, so it read as part of the table and not the heading.

A `ds-split` is one column that may shrink (`minmax(0,1fr)`) below 1025px. Before, a chip row or table inside it set the column width, and the whole page scrolled sideways on a phone (the IPO FAQ topic chips pushed it to 460px).

## Code
`<div class="ds-wrap"><div class="ds-layout"><main id="main"><section class="ds-section"><h2>…</h2>…</section></main><aside>…</aside></div></div>`

## Screenshots
Gallery `docs/components.html`.
