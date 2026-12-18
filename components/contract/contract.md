# Contract

**Status:** beta · **Since:** 0.16.0 · **Code:** `contract.css`, demo `contract.html`

## Overview
One futures contract as a card. Two sit side by side on web. For an options row use the **option chain** and **table**.

## Anatomy
Left: name, expiry, lot and contract value. Right: price, change (sign always shown), premium over spot.

## Variants
None. The `ds-contracts` wrapper lays out several.

## States
Static.

## Spec
Card border and radius as **card**; inset 16px phone, 20px web. Price in the data role, other lines in the label role.

## Themes
Surface and border tokens; the change uses the change colours.

## Responsive
Stacked on phone, two columns from 641px. The right column never wraps: price and change stay on their own lines.

## Accessibility
Plain text in a group; the change shows a sign, not only a colour.

## Content
Name as "SYMBOL Fut", expiry as "29 Dec '26", value in lakh with "L".

## Do / don't
- Do: say the prices are not live nearby. Don't: add buttons inside the card.

## Code
`<div class="ds-contract"><div><b>RELIANCE Fut</b><small>29 Dec '26</small></div><div><b>₹1,340.65</b><small>…</small></div></div>`
