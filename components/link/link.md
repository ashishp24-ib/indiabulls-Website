# Link

**Status:** beta · **Since:** 0.2.0 · **Code:** `link.css`, demo `link.html`

## Overview
Takes the user to another page or section, or reveals more text. Use **button** for actions that change something.

## Anatomy
Text with a thin underline in `--border-link`; the underline turns solid on hover. Optional trailing arrow icon.

## Variants
| Class | Use | Used by |
|---|---|---|
| `ds-link` | Inside a sentence | About text, notes |
| `ds-link ds-link--action` | Stand-alone, 44px high, weight 500; add an arrow icon after the label for "go there" | View all financials, Calculate your brokerage |
| `ds-link-list` | "Learn more:" and "Compare:" rows of links | Every section footer |
| `<button class="ds-link">` | Looks like a link, acts in place | Read more |

## States
Default, hover (solid underline), focus-visible (ring), visited (same as default; no purple).

## Spec
Colour `--text-brand` (brand green in light, plain text in dark, per direction principle 4). Underline 1px, offset `--space-1` (4px). Link list: phone one per line at 32px rows; web one row, 44px rows.

## Themes
`--text-brand` passes 4.5:1 on every surface in both themes. The underline carries the meaning, so a link is never colour alone.

## Responsive
Link list changes layout at 641px. Inline links wrap with the text.

## Changed in 0.34.0
`ds-link-list--scroll` (with `--pills`): on a phone the pills stay on one line that scrolls sideways (scrollbar hidden); web wraps as before. `aria-current="page"` on a pill marks the one for this page (brand border and text), as on the IPO lists.

## Changed in 0.25.0
`ds-link-list--pills`: a wrapping set of outlined pill links for many short links of one kind (the gold page's Maharashtra cities). 36px pill, 44px tap area, 8px gaps; 12/16 text on a phone, 14/20 from 641px. Put it in a `<nav>` with an `aria-label`.

## Accessibility
Link text makes sense alone (no "click here"). Stand-alone links reach 44px; inline links are exempt (WCAG 2.5.8). Links that open elsewhere say so in text.

## Content
Name the destination: "Stock market circuit breakers explained". Sentence case.

## Do / don't
- Do: keep the underline. Do: put the arrow after the label only on action links. Do: end a link list with the most useful link first.
- Don't: use green text without the underline. Don't: use a link as a button. Don't: nest links in links.

## Changed in 0.17.0
In a link list, short links share a row and wrap together instead of one per line.

## Changed in 0.18.0
Link lists put 24px between links in a row (was 16), closer to the row height, so wrapped rows read as one group. `ds-link--arrow`: brand text, no underline, a trailing arrow.

## Changed in 0.19.0
An arrow link that stands on its own in a section (not inside a row) is 44px tall, so it is a full tap target on a phone.

## Code
`<a class="ds-link" href="/…">NSE and BSE</a>`; `<a class="ds-link ds-link--action" href="/…">View all financials<i class="ds-icon ds-icon--sm ds-icon--arrow-forward" aria-hidden="true"></i></a>`

## Screenshots
Gallery `docs/components.html`.
