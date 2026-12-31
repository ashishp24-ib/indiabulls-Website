# Features

**Status:** beta · **Since:** 0.21.0 · **Code:** `features.css`, demo `features.html`

## Overview
A grid of short points, each a tile with an icon, a title and one or two sentences. For "why choose us", documents, who can open, benefits and similar lists on a product page.

## Anatomy
`ul.ds-features` > `li` tile (1px border, tile radius, surface) > icon tile `.ds-features-icon` (40px, neutral fill) or a drawing (`.ds-illo--icon`), then a `div` with `h3` and `p`.

## Variants
| Class | Use |
|---|---|
| `ds-features--web-2` | Two columns from 641px at every width after; for two or four short points that look cramped in a narrow four-column grid. |
| `ds-features--web-3` | Two columns from 641px, three from 1025px. Icon beside the text. |
| `ds-features--web-4` | Two columns from 641px, four from 1025px. From 1025px the icon sits above the title so the text gets the full tile width. |
| `ds-features--compact` | Icon and a label only (a `span`), two across on phone, four from 641px. |
| `ds-features--plain` | No border or fill: icon, title and text on open space, 32px apart on phone, 40px on tablet, 48px on web; from 641px the icon sits above the title. For a calm product page; keep tiles for items that must read as separate choices. |
| `ds-features--media` | A card with a picture on top (a blog post): the `img` fills the card width at a 358:187 ratio, cropped if the file differs, and the title and text sit under it with 16px padding. Use with `--web-3` for a row of three. Give the `img` `width`, `height` and a short `alt`. |
| no modifier | One column at every width. |

A tile may drop the icon, or carry a drawing instead of the icon tile (`illustration --icon`, 80px, 96px from 1025px).

## States
Static.

## Spec
Gap 12px (8px compact). Tile padding 16px (12px compact). Icon tile 40px (32px compact), radius as the tile. Title 14/20 weight 600 on phone, 16/24 from 641px; sentence 14/20 reading size, secondary.

## Themes / Responsive
Tokens only, so the dark theme needs nothing extra. One column on phone, then two, then three or four.

## Accessibility
A list, so the count is announced. Icons and drawings are `aria-hidden`; the title says it all. Titles are `h3` under the section's `h2`.

## Content
A title of 2 to 6 words that states the point ("Flat ₹11 per executed order"), then one sentence of proof. No marketing filler; a number in the title if there is one.

## Do / don't
- Do: keep tiles in one grid the same kind (all with icons, or none). Don't: mix a compact grid with full tiles in one list.

## Code
`<ul class="ds-features ds-features--web-4"><li><span class="ds-features-icon" aria-hidden="true"><i class="ds-icon ds-icon--show-chart"></i></span><div><h3>…</h3><p>…</p></div></li></ul>`

## Screenshots
Gallery `docs/components.html`.

## ds-points
A flush card of rows, each a headline plus one fact, split by hairlines, with a thumb: `--up` (strengths) thumbs-up in success colour, `--risk` (risks) thumbs-down in warning colour. Show one list at a time behind a chips switch (`data-ds-switch`) with the count in each chip, on web and phone: lists are often uneven, and two columns would leave a ragged gap.

**1.3.0:** a link inside a tile's `h3` covers the whole tile. It has no underline; the tile's border changes on hover. Give such a tile no second link.
A compact tile may hold an `h3` (a linked name) and a `small` figure; its heading stays at the small size.
