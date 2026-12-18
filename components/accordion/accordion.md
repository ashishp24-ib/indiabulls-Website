# Accordion

**Status:** beta · **Since:** 0.8.0 · **Code:** `accordion.css`, demo `accordion.html`

## Overview
Open and close a block of text. Built on the native `<details>` element, so it works with no script, with the keyboard and with find-in-page. Flat for FAQs; card for one expander inside a section.

## Anatomy
Summary row (label, optional sub-line, chevron) and a body.

## Variants
| Variant | Class | Use |
|---|---|---|
| Flat | `ds-accordion` | FAQs: hairlines between rows, no box |
| Card | `ds-accordion ds-accordion--card` | "All financials", "Peer comparison" |

## States
Closed, open (chevron turns up), hover (chevron darkens; card row gets a soft fill), focus (ring).

## Spec
Row min height 48px phone, 56px web (flat); 64px (card). Label 14/20 phone, 16/24 web (flat), weight 500 (600 on card). Body 14/24 secondary text. Open and close animate the height over `--duration-normal`; browsers without support just snap.

## Themes / Responsive
Same tokens. Body keeps a right gutter so lines stay readable on web.

## Accessibility
`<details>` and `<summary>` give role, state and keyboard (Enter, Space) for free. Give a group the same `name` so only one is open. Never put a link or button inside `<summary>`.

## Content
Questions in the user's words, answers in 1 to 3 sentences. The first answer may be open by default.

## Do / don't
- Do: put the answer in the HTML so search engines and find-in-page see it. Don't: hide content that must be read before a decision (costs, risks).

## Changed in 0.17.0
The opened answer fades and slides in (the fast duration token). Reduced motion opens it instantly.

## Changed in 0.18.0
A flat list (FAQ) is ruled above the first question and below the last. `ds-accordion--row`: rows inside one flush card, for lists that sit beside an event list (dividend years); the summary can hold an `event` row.

## Changed in 0.25.0
A table card inside a plain fold runs to the fold's right edge (the body drops its right padding when its child is a card).

## Code
`<details class="ds-accordion" name="faq"><summary>Question?</summary><div class="ds-accordion-body"><p>Answer.</p></div></details>`

## Screenshots
Gallery `docs/components.html`.
