# Section bar

**Status:** beta · **Since:** 0.16.0 (replaces the sticky tab bar `subnav`, 0.11.0) · **Code:** `section-bar.css`, demo `section-bar.html`, script in `ds.js` (`initSecbar`)

## Overview
The bar that slides in under the header once the page tabs have scrolled away, as on the old pages. It tells you what you are looking at (symbol, live price and change), lets you switch to a sibling page, and jumps between the sections of this page with the section in view marked.

## Anatomy
Left to right: identity (symbol, price, change; wide screens only), page switcher (plain text with a chevron and a menu; it takes a tint on hover), left arrow, the section list, right arrow. Phone and tablet show the page switcher and the section list only; the arrows show on web when the list overflows.

## Variants
No modifier: identity (name, price, change), page menu and section links, for a page family with page tabs.
`ds-secbar--plain`: the page name and its section links only, for a page with no price and no sibling pages (Open Demat Account). `data-ds-watch` points at the first section. The sections come from the page's own headings (`#id` links). On web the name sits at the left and the sections at the right edge, as on the other bar.

## States
Hidden or shown (`is-on`, set by the script when the element named in `data-ds-watch`, the page tabs, reaches the header). A section pill is marked when its section is in view (`is-on` and `aria-current="true"`); the list scrolls to keep it centred. The edge fades (`fl` and `fr`) and the arrows show only on the side where more sections wait. The page menu is open or closed (`aria-expanded`).

## Spec
Fixed at `--hdr` under the header, layer `--z-subnav`, 56px high on phone and 60px on web. Pills are 32px on phone and 36px on web. It slides in 12px over `--duration-normal`. The menu opens below the pill, layer `--z-dropdown`, and closes on an outside click or Esc. The price and change are copies of the page's own (`data-ds-mirror` and `data-ds-mirror-change`), so they follow every tick.

## Themes / Responsive
Same tokens in both themes. At 1025px and wider the identity shows with a divider before the page switcher; at 640px and narrower the arrows are gone and the list scrolls by touch.

## Accessibility
Section list is a `<nav aria-label>` of links; the pill in view has `aria-current="true"`. The page switcher is a button with `aria-haspopup="menu"`, `aria-expanded` and `aria-controls`; menu items are links, the current page has `aria-current="page"`. The identity is `aria-hidden` because the main price is already on the page and a repeated live number would be noise. Pills and menu items meet the tap size (the pill row is 32px high on phone; the page tabs and menu rows are 44px). Motion is off under reduced motion.

## Content
Section names as on the page headings: Performance, Market depth, Financials, Shareholding, FAQs. Page names: Overview, Technicals, F&O, News, Events.

## Do / don't
- Do: keep to 4 to 8 sections. Don't: put actions (Buy) in this bar; the bottom bar and side card carry them.
- Do: keep the page tabs row in the page flow. The bar replaces it only while it is out of sight.

## No script
The bar is plain HTML: a row of section links under the page tabs, with the identity, page menu and arrows left out. Nothing is lost, the page tabs still link every page.

## Changed in 0.17.0
As on the old pages: the page switcher is plain text, not a bordered pill, and space separates it from the sections instead of a hairline (24px phone, 32px tablet). On web (1025px and up) the section list is at most 432px wide and sits at the right edge, so about three sections show and the rest wait behind the arrow; the bar reads as a quick jump, not a second menu.

## Changed in 0.21.0
`ds-secbar--plain` (no price, no page menu).

## Code
`<div class="ds-secbar" data-ds-watch="#pagetabs"><div class="ds-wrap ds-secbar-in"><div class="ds-secbar-id">…</div><div class="ds-secbar-pgw">…</div><nav class="ds-secbar-list">…</nav></div></div>` (see `section-bar.html`).
A bar may hold page links (tabs or link pills) in place of the section list, where every sibling page should show (the market lists): no arrows; a narrow screen swipes.

## Screenshots
Gallery `docs/patterns.html`.
