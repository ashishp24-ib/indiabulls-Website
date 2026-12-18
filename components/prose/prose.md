# Prose

**Status:** beta · **Since:** 0.10.0 · **Code:** `prose.css`, demo `prose.html`

## Overview
Readable running text for the key-takeaways list and the longer summary under it. It keeps lines short and the numbers easy to find.

## Anatomy
An optional as-of line, a list with small dots, and paragraphs.

## Variants
| Markup | Use |
|---|---|
| no modifier | Lines stop at about 68 characters |
| `ds-prose--full` | No measure: the text fills its column (the gold page, whose main column is already the measure; added in 0.25.0) |

## States
Links: default, hover, focus.

## Spec
Maximum line length 68 characters. Text 14/24 on phone, 16/28 from 641px, secondary colour; bold numbers in primary colour, weight 500, tabular. List dots 4px, 16px gap between items.

## Themes / Responsive
Same tokens in both themes.

## Accessibility
Use real `<ul>` and `<p>`. Wrap dates in `<time datetime>`. Links are underlined.

## Content
Facts and numbers only, each with its date. No advice and no "buy" or "sell" wording. The text on the page must match the FAQ and structured data.

## Do / don't
- Do: write each fact as one sentence. Don't: bury a number in a long sentence.

## Changed in 0.18.0
Bold run-ins in prose are 600, so they read as bold against 400 text.

## Changed in 0.25.0
`ds-prose--full` (prose 1.2.0): no measure, so the text fills its column. The gold page uses it because its main column is already the reading width, so a 68ch cap left an empty band at the right.

## Code
`<div class="ds-prose"><p class="ds-asof">…</p><ul><li>…</li></ul><p>…</p></div>`

## Screenshots
Gallery `docs/components.html`.
