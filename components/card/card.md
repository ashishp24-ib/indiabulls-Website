# Card

**Status:** beta · **Since:** 0.3.0 · **Code:** `card.css`, demo `card.html`

## Overview
The one container for a block of content. Hairline border, 12px radius, no shadow, no fill. Never put a card inside a card. Group by spacing first; use a card only when the block needs an edge (data blocks, tables, the account prompt).

## Anatomy
Card · content · optional footer action (`ds-card-foot`, 48px, top hairline).

## Variants
| Class | Use |
|---|---|
| `ds-card` | Padded (16px phone, 20px web): text, stats, prompts |
| `ds-card--flush` | No padding, clips to the radius: tables, lists |
| `ds-card-foot` | "See more", "Show all" row at the bottom of a card |

## States
Static. Only the footer has hover (soft fill), focus-visible (ring inside) and pressed.

## Spec
Border `--border-default`; radius `--rad-card`; padding `--pad`; footer height `--cta-h`. Stacked cards: 16px apart (`.ds-card+.ds-card`).

## Themes / Responsive / Accessibility
Same tokens both themes. Same layout at every width (padding steps 16 to 20 at 641px). A card is not interactive itself; if the whole card is a link, make the heading the link. The footer is a `<button>` or `<a>`.

## Content
Heading above the card, not inside it, unless the card is a prompt.

## Do / don't
- Do: use `--flush` for anything with rows. Do: let spacing separate blocks inside a card. Do: one footer action.
- Don't: card inside a card. Don't: shadows or coloured fills. Don't: dividers inside a padded card.

## Changed in 0.18.0
`ds-card-foot` ends with a chevron ("See more ›"; "See less" with the chevron up once the rows are open) and, under a table, draws no line of its own: the last row's line is the only one. `ds-card-part`: a second part of a padded card under a hairline.

## Script hooks
- `data-ds-more="n"` on a card with a table, and `data-ds-more-btn` on its `ds-card-foot` button: the See more pattern (see table).

## Code
`<div class="ds-card ds-card--flush"><div class="ds-table">…</div><button class="ds-card-foot">See more</button></div>`

## Screenshots
Gallery `docs/components.html`.

## Changed in 0.25.0
A heading in `ds-card-head` is the card's title: 16/24 semibold, no margin (it used to take the browser's heading margins). Used by the gold page's rail lists.
