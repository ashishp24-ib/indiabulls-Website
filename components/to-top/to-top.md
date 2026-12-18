# Back to top

**Status:** beta · **Since:** 0.9.0 · **Code:** `to-top.css`, demo `to-top.html`, script in `ds.js`

## Overview
A round floating button that returns to the top of a long page. It shows only after one screen of scrolling, so it never competes with the content.

## Anatomy
A floating icon button with an up arrow. It is a link (`href="#top"`), so it works without script.

## Variants
None.

## States
Hidden, shown, hover, focus, pressed (same as the icon button).

## Spec
44px target, bottom right: 16px from the edges on phone, 32px on web. A page with a bottom bar sets `--bar-h` so the button sits above it. Layer `--z-float`.

## Themes / Responsive
Same in both themes. Without script it is not shown.

## Accessibility
`aria-label="Back to top"`. Needs an element with `id="top"` at the top of the page (the header or `<body>`).

## Content
No text; the label is the icon's name.

## Do / don't
- Do: use it on long pages only. Don't: add a second one on the same page.

## Code
`<a class="ds-icon-button ds-icon-button--floating ds-to-top" href="#top" aria-label="Back to top" data-ds-top><i class="ds-icon ds-icon--arrow-upward" aria-hidden="true"></i></a>`

## Screenshots
Gallery `docs/components.html`.
