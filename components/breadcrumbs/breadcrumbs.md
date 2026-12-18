# Breadcrumbs

**Status:** beta · **Since:** 0.8.0 · **Code:** `breadcrumbs.css`, demo `breadcrumbs.html`

## Overview
Shows where the page sits: Home, Stocks, then the company. Quiet, muted, and always one line.

## Anatomy
List of links separated by a small chevron; the last item is plain text for the current page.

## Variants
None.

## States
Link: default muted, hover primary with underline, focus ring. Current page: primary text, not a link.

## Spec
12/16 text, chevron 16px with 4px each side. Links have a 44px high tap area.

## Themes / Responsive
Same in both themes. Never wraps. On a phone (640px and below) the trail shows Home, the parent and the current page; the levels between are hidden (they stay in the markup and in the BreadcrumbList data). If an item is still too long for the line, it shortens with an ellipsis, the longest the most; Home stays whole.

## Changed in 0.25.0
One line on every width, and a phone shows Home, the parent and the current page. It used to wrap onto a second line on phones, which pushed the page title down on deep pages such as the gold rate tabs.

## Accessibility
`<nav aria-label="Breadcrumb">` around an ordered list. The current page has `aria-current="page"`. The chevron is decoration (CSS only, not read).

## Content
Use the name people know ("Reliance Industries"), not the legal name, unless the legal name is the title.

## Do / don't
- Do: keep the trail true to the site structure. Don't: add a trail item for the same page twice.

## Code
`<nav aria-label="Breadcrumb"><ol class="ds-crumbs"><li><a href="/">Home</a></li><li><span aria-current="page">Stocks</span></li></ol></nav>`

## Screenshots
Gallery `docs/components.html`.
