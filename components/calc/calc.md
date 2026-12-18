# Calc

**Status:** beta · **Since:** 0.24.0 (`--3` and `--2` in 0.25.0) · **Code:** `calc.css`, demo `calc.html`, script `foundations/ds.js` (`initCalc`)

## Overview
The layout for a small calculator, or for a row of controls that change what the page shows. Used on the gold rate page: weight, purity and making charge against a result table; rupees to grams; gold loan value. It lays things out and the shared script calculates; the page prints a first answer from the same numbers, so it reads with no script.

## Anatomy
`div.ds-calc` (gap 20px) > `div.ds-calc-in` (the inputs) + the result (a table in a flush card, or a `dl.ds-stats--ends`) + a note (`p.ds-asof`).
Each cell of `ds-calc-in` is a `div` holding a `field` and, when useful, a chips group of quick picks under it.
`div.ds-calc-pair` puts two `ds-card` calculators side by side.

## Variants
| Markup | Use |
|---|---|
| `ds-calc` | One calculator or one set of controls; children stacked 20px apart |
| `ds-calc-in` | The input row: columns of at least 280px that fill the width and wrap (one column on phone, two or three on web) |
| `ds-calc-in--3` | Three fields: one under another on a phone, three in a row from 641px (the gold cost calculator) |
| `ds-calc-in--2` | Two fields on one line at every width: half the row each on a phone, 240px each on web (the gold page's Purity chips and Weight select) |
| `ds-calc-pair` | Two calculators in cards, side by side from about 600px, stacked below that; the cards are equal height |

## States
Inputs and chips are their own components. A quick-pick chip is pressed when the input holds its value, and typing any other value leaves none pressed.

## Spec
Gap 16px between inputs, 8px between an input and its chips, 20px between the inputs and the result, 20px inside a card. Card title `h3` with no margin. The second card's top margin is zero so both cards start on one line.

## Themes / Responsive
Tokens only. The grid is `auto-fit` with a 280px minimum, so no media query is needed.

## Accessibility
Every input has a visible `label` (or `ds-field-label` plus `aria-labelledby` for a chips group). A result table has a caption and `th scope`. Results that change are not announced by default; the headline quote uses `data-ds-announce` on its price. A note states the assumptions (rates used, charges assumed).

## Content
Say what an estimate assumes, right under it ("assumed 0.1%", "for one piece", "rate used"). Show the rate used. Never present a calculated figure as an offer.

## Do / don't
- Do: start with sensible values so the first view already shows an answer. Don't: leave the result empty until the visitor types.
- Do: keep the formulas in one place (the script reads the page's data block). Don't: repeat a rate in two places.

## Script hooks
- `data-ds-calc="cost|budget|loan"` on the calculator (`.ds-calc` or a card). The script reads inputs marked `data-in="grams|karat|making|budget|ltv|gst"` (`gst` is a chips group: the pressed chip's `data-value` 1 includes 3% GST, 0 leaves it out) and writes the text of every element marked `data-o="…"` inside it, on every input or change.
- `data-ds-preset="#input-id"` on a chips group: pressing a chip sets that input to the chip's `data-value`; typing a matching value presses the chip.
- `data-ds-rates` on a `<script type="application/json">`: the rates (`rates`, `prev`, `per`, `names`, `gst`, `hallmark`, `etf_fee`) every calculator and the quote read. One per page.

## Changed in 0.25.0
- `ds-calc-in--3` and `ds-calc-in--2` (above). The short-lived `--row` variant is gone.
- The cost calculator has a GST switch (Include / Leave out) and updates its donut and legend.
- The quote (`data-ds-quote`) reads a purity or weight picker that is a `select` as well as a chips group.

## Code
`<div class="ds-calc" data-ds-calc="cost"><div class="ds-calc-in"><div><div class="ds-field">…<input data-in="grams">…</div><div class="ds-chips" data-ds-preset="#cost-grams">…</div></div></div><div class="ds-card ds-card--flush">…<span data-o="total-phys">…</span></div></div>`

## Screenshots
Gallery `docs/components.html`.
