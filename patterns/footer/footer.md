# Footer

**Status:** beta · **Since:** 0.11.0 · first list optional in 0.25.0 · **Code:** `footer.css`, demo `footer.html`, tab script in `ds.js`

## Overview
The closing block of every page: trail, brand and social links, two link columns, three tabbed link lists (similar stocks, calculators, learn) and the legal text.

## Anatomy
Breadcrumbs, brand and social, columns (Indiabulls, Products), tabbed lists, legal lines.

## Variants
None. Phone: two columns with the brand on top. From 641px: brand and two columns in one row.

## States
Tab list: the tabs component. Without script all three lists show, each under its own heading (crawlers and no-script readers see every link). A page that shows the first list's links in its own body drops that tab (the gold page: its city and state links are a section on every tab, as on Groww), leaving Calculators and Learn with Calculators selected.

## Spec
Soft fill background, no border, a hairline above the legal text. Links 14/20 with a 44px tap height. Legal text 12/16 muted.

## Themes / Responsive
Uses the subtle surface token, so it follows the theme.

## Accessibility
Headings h3 for columns, h4 for the lists. Tabs follow the tabs component (roles, arrow keys). Social links name the network in text.

## Content
Registration number, the market-risk line and the data source line stay on every page. The data line states the same time as the page.

## Do / don't
- Do: keep legal text on every page. Don't: remove the no-script lists.

## Changed in 0.18.0
Link lists are one per row on phone, two columns on tablet and three on web (they were a ragged inline flow). Legal lines run the full width. Column heads are small capitals (`--ls-caps`). Social links are 44px round buttons with the network's short name and a full label. On web the link columns sit at the right of the brand column.

## Changed in 0.25.0
The first link list is optional. A page that shows those links in its own body (the gold page: its city and state links are a section on every tab) drops the first tab, so the footer opens on Calculators. The list and its tab are removed together, so no tab points at a missing panel.

## Code
`<footer class="ds-footer"><div class="ds-wrap">…<div class="ds-footer-links"><div class="ds-tabs" role="tablist">…</div><div class="ds-footer-panel" role="tabpanel">…</div></div>…</div></footer>`

## Screenshots
Gallery `docs/patterns.html`.
