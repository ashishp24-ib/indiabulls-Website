# Bottom bar

**Status:** beta · **Since:** 0.11.0 · **Code:** `bottom-bar.css`, demo `bottom-bar.html` (shown in a 390px frame)

## Overview
The phone and tablet bar fixed to the bottom of the screen: the stock and its price on the left, Buy now on the right. From 1025px it is hidden and the side card does the same job.

## Anatomy
Symbol and exchange (small), price (large), primary button.

## Variants
None.

## States
Static; the price follows the main price when `data-ds-mirror` is used.

## Spec
Padding 12px plus the device safe area, a one-pixel line on top, layer `--z-mobbar`. The page gets bottom padding equal to the bar, and `--bar-h` is set so the back-to-top button and the toast sit above it.

## Themes / Responsive
Surface colour from tokens, so it follows the theme.

## Accessibility
The button is a real link with a clear label. The bar is plain content, not a landmark. Keep content clear of the safe area at the bottom.

## Content
"Buy now" only if that is what the link does; the label must match the action.

## Do / don't
- Do: one action. Don't: show it on web next to the side card.

## Script hooks
- `data-ds-mirror="#price"` keeps a copy of the price text in step with the price block; `data-ds-cycle-mirror` follows the exchange switch.

## Code
`<div class="ds-bottom-bar"><div><small>RELIANCE · NSE</small><b data-ds-mirror="#price"></b></div><a class="ds-button ds-button--primary" href="…">Buy now</a></div>`

## Screenshots
Gallery `docs/patterns.html`.
