# Tabs

**Status:** beta · **Since:** 0.8.0 · **Code:** `tabs.css`, demo `tabs.html`, script in `ds.js`

## Overview
Underline tabs to move between sections of one page (links) or between panels of one block (buttons). One row, one line of text per tab. The underline glides to the selected tab.

## Anatomy
Row with a hairline under it, tabs, and a 2px underline on the selected tab.

## Variants
| Variant | Markup | Use |
|---|---|---|
| Links | `<nav class="ds-tabs"><a aria-current="page">` | Page sections, deep links |
| Panels | `<div class="ds-tabs" role="tablist"><button role="tab" aria-selected aria-controls>` | Statement switch |

## States
Default (muted), hover (primary text), selected (primary text + brand underline), focus (ring inside the tab), disabled (buttons only).

## Spec
Height 48px phone, 52px web. Gap 16px, 32px on web. Label 14/20 weight 500. A pseudo-element widens the tap area to 44px or more. A row that is too wide scrolls sideways with no scrollbar.

## Themes / Responsive
Same tokens in both themes. The row scrolls on narrow screens; the selected tab scrolls into view when changed by keyboard.

## Accessibility
Links: `aria-current="page"` on the current one. Panels: `role="tablist"`, `role="tab"`, `aria-selected`, `aria-controls`, roving `tabindex`, `role="tabpanel"` with `aria-labelledby`. Arrow keys, Home and End move between tabs. Without script the first panel still shows and links still work.

## Content
One or two words. Same noun style across tabs.

## Do / don't
- Do: keep to 3 to 8 tabs. Do: use links when each tab is a place on the page or a URL.
- Don't: wrap labels. Don't: use tabs for a choice that changes a value (use chips).

## Changed in 0.17.0
Inactive tabs use `--text-secondary`, the selected tab `--text-brand` with the underline; weights do not change, so the row does not shift.

## Changed in 0.19.0
A tab panel with `data-hash="name"` puts `#name` in the address when its tab is chosen, and an address with that name opens it (all indices: `#indian`, `#global`).

## Code
`<nav class="ds-tabs" aria-label="Sections"><a href="#overview" aria-current="page">Overview</a><a href="#news">News</a></nav>`

## Screenshots
Gallery `docs/components.html`.

## Changed in 0.25.0
A row that scrolls sideways fades at an edge that has more tabs (the same `fl`/`fr` edge classes the chips use, set by the chip-fade script), so a cut-off tab reads as "more this way".
Page tabs wider than the screen open with the current tab scrolled into view (the shared script centres the `aria-current="page"` tab). Before, a phone on the gold page's Invest in gold tab saw the tab cut off at the edge.
