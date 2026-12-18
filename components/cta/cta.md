# CTA card

**Status:** beta · **Since:** 0.10.0 · **Code:** `cta.css`, demo `cta.html`

## Overview
The "open an account" card: why, three short facts, one button, one link, and the legal line. It is the only place a page asks for a decision, so it carries one primary button.

## Anatomy
Title, one sentence, a list of three facts with check marks, a block primary button, a text link, the registration line.

## Variants
| Class | Use |
|---|---|
| `ds-cta--sticky` | The side card: from 1025px it stays in view beside the page content (top offset 80px). Pages wrap it in `<aside aria-label>` in the layout's side column. |
| `ds-cta--inline` | A strip inside a section: title and one line on the left, the button on the right (stacks on phones). In a card it becomes the card's foot. |
| `ds-cta--inline ds-cta--band` | The closing call to action of a full-width page: a brand-subtle panel with an `h2`, one line and the button; no border. |
| `ds-cta--inline ds-cta--no-rail` | The same strip at the end of a page for phone and tablet, where the side card is hidden; it hides from 1025px. |

## States
Static; the button and link have the usual states.

## Spec
Soft fill (`--bg-surface-subtle`), no border, 12px radius, 20px padding, 16px between parts. Title 16/24 weight 600. Facts 14/20. Legal line 12/16 muted.

## Themes / Responsive
Same tokens in both themes. On phone the page may show it inline or replace it with the bottom bar.

## Accessibility
Use `<aside aria-label>`. The link has a visible underline and a 44px tap height. Check marks are decoration (CSS), the list is read as a list.

## Content
Facts must be true and approved: the "Flat ₹11 per executed order" line needs compliance sign-off before launch. Registration number and "Subject to market risks" stay on the card, except where the owner has dropped them (the gold page, from 0.25.0: its footer carries the registration and the risk statement on every page).

## Do / don't
- Do: one primary button. Don't: add a second primary action. Don't: promise returns or speed that is not guaranteed.

## Changed in 0.17.0
The icon sits in a tinted tile, the sub line is small and muted, ticks use the small icon size and the link is brand text with no underline. On web the card stays in view beside the page.

## Changed in 0.18.0
`ds-cta--no-rail`: the account card for phone and tablet, where the side card is hidden; it is not shown from 1025px. An inline cta as the last child of a card becomes the card's tinted foot.

## Changed in 0.21.0
`ds-cta--band`: the closing panel of a full-width page (Open Demat Account).

## Changed in 0.25.0
The header icon sits level with the top of the title (it was centred on the whole title and sub line, so beside a two-line title it floated at the sub line). The title wraps in balanced lines; the sub line uses the full width and never ends on a single word.

## Code
`<aside class="ds-cta ds-cta--sticky" aria-label="Open a demat account"><h3>…</h3><p>…</p><ul><li>…</li></ul><a class="ds-button ds-button--primary ds-button--block" href="…">Buy now</a><a href="…">Calculate your brokerage</a><small>…</small></aside>`

## Screenshots
Gallery `docs/components.html`.
