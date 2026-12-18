# Dots

**Status:** beta · **Since:** 0.26.0 · **Code:** `dots.css`, demo `dots.html`, script in `ds.js`

## Overview
A quiet field of small dots behind a block of content, such as the top of the Pricing and Open Demat Account pages. With a mouse, the dots near the pointer swell and move aside, then settle when it stops. It is decoration only: nothing is said or done through it.

## Anatomy
`.ds-dots-host` (the block, its own stacking context) > `canvas.ds-dots[data-ds-dots][aria-hidden="true"]` as the first child, then the content.

## Variants
| Class | Use |
|---|---|
| `ds-dots-host--page` | On the host of a page's first block, which follows the breadcrumb row: the dots start at the header's lower edge, behind the breadcrumb (which is lifted in front of them), so no bare strip is left between the header and the dots. Added in 1.1.0 |

## States
Still (the CSS pattern) and drawn (`is-on`, set by the script, which then draws the dots itself). The drawn field redraws only while the pointer moves over the block or the lens is settling; at rest it draws nothing and costs no processor time.

## Spec
Cell 12px, a dot 1px across its radius, sizes varied by up to 40% from a fixed pseudo-random value (so the field looks organic and never shimmers). Colour `--text-muted` at 50% opacity (80% in dark, where muted dots on a near-black page read fainter). The field is strongest at the top centre of its block, under the header, and fades down and out to the sides to nothing (a radial mask centred on the top edge, 60% as wide and as tall as the block). The lens: 160px radius, dots up to 2.4 times larger at the pointer, pushed up to 6px away from it, the pointer position eased (18% a frame). Resolution at most 2 times the screen's. The canvas fills the host (with `--page`, it reaches up 68px: the breadcrumb row's 24px of air and 44px of height) and sits behind it (`z-index` one below `--z-base`), with `pointer-events:none`.

## Themes / Responsive
One colour token, so light and dark follow it; the script re-reads the colour when the theme changes. The script runs only with a fine pointer (a mouse) and without reduced motion; elsewhere the still pattern stays. It sizes itself again when the host changes size.

## Accessibility
`aria-hidden="true"`; not focusable; no pointer events. It carries no information. Reduced motion: no script, the still pattern only. Keep text on it readable: 50% muted dots on the page background stay clear of the text colours, and the edges fade.

## Content
None. Do not put text, figures or links in the canvas.

## Script hooks
- `data-ds-dots` on a `canvas.ds-dots`: draws the dots with the pointer lens. The script listens on the document for a mouse moving over the host, pauses while the host is off screen or the tab is hidden, and adds `is-on` to the canvas when it takes over.

## Do / don't
- Do: put it behind a hero or a band, one per screen. Don't: put it behind a table, a form field's text or small print, or use it to carry a message. Don't: make it brighter or larger to look busier; it is there to be felt, not read.

## Performance
Under 2 KB of script and a few hundred bytes of CSS, no request and no image. About 5,000 dots behind a 1,280 by 600px block; a frame is drawn only while the pointer moves. Check the page's Lighthouse score with and without it.

## Code
`<div class="ds-dots-host"><canvas class="ds-dots" data-ds-dots aria-hidden="true"></canvas>…</div>`

## Screenshots
Gallery `docs/components.html`.
