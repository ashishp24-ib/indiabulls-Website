# Change

**Status:** beta · **Since:** 0.3.0 · **Code:** `change.css`, demo `change.html`

## Overview
Shows how a price or value moved. Green and red mean change and nothing else. Use plain text for values that did not change.

## Anatomy
A pill (or plain text) holding a signed number: `+2.50%`, `−0.60 (−0.04%)`.

## Variants
`--up`, `--down`, `--flat` (0.00%, never blank). `--plain`: text only, for stats, tiles and table sub-lines; it inherits size and weight from where it sits, so a value never looks smaller than its neighbours. Plain text colour uses the stronger `--change-up` / `--change-down`.

## States
Static.

## Spec
12/500, tabular numbers, pill padding 2px 8px, radius pill. Fills `--change-up-bg` / `--change-down-bg`; text `--change-up-text` / `--change-down-text` (4.5:1 on the tint, gate pairs, both themes).

## Responsive
Never wraps.

## Accessibility
The sign is in the text, so colour is never the only signal. Use the true minus sign (−, U+2212), not a hyphen. No arrow icons.

## Content
Percent with 2 decimals, absolute change with 2 decimals, always signed. Indian digit grouping for large numbers.

## Do / don't
- Do: show a sign on every value. Do: show 0.00% as flat. Do: put the pill next to the price it explains.
- Don't: colour a plain value (market cap, P/E) green or red. Don't: add up and down arrows. Don't: use for status (use alert/badge).

## Code
`<span class="ds-change ds-change--down">−0.60 (−0.04%)</span>`

## Screenshots
Gallery `docs/components.html`.

## Rating star (`ds-star`)
A yellow star after a rating number. It is decoration (`aria-hidden`); give the scale in `ds-sr-only` text beside it.
