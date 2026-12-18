# Option chain

**Status:** beta · **Since:** 0.16.0 · **Code:** `option-chain.css`, demo `option-chain.html`

## Overview
The strikes of one expiry in a single table: call open interest and price on the left, put price and open interest on the right, the strike between them. Use it for options; for plain prices use **table**.

## Anatomy
Columns: Call OI, Call LTP, Strike, Put LTP, Put OI. A thin bar sits behind each OI number (call side grows to the left, put side to the right). A **spot row** (current price) sits between the two strikes that straddle it. The row nearest the price is the at-the-money row (strike in brand colour). Cells that are in the money are shaded. A key above names the two bar colours.

## Variants
Collapsed (`data-collapsed`): rows marked `data-far` are hidden until the footer button is pressed. Without script every strike is printed.

## States
Collapsed or expanded; rows are not interactive.

## Spec
Fixed layout: OI columns 27%, strike 16%, price columns share the rest. Rows 40px. Bar width is the share of the largest OI (`--v`). Numbers come in two spellings (`ds-dual-full`, `ds-dual-short`): full Indian grouping from 641px, compact (Cr, L, K) on phone.

## Themes
Bars use `--chart-1` (calls) and `--chart-2` (puts) at 28%; shading `--bg-surface-subtle`. The numbers are text, so colour is never needed.

## Responsive
Five columns fit 360px without a sideways scroll; that is why the compact spelling exists.

## Accessibility
A real table with a caption and column headers; the key and the shading are extra, every value is text. The spot row is a normal row with text.

## Content
Strike without a comma ("1330"), prices to two decimals, OI compact on phone. The button reads "Show all strikes" then "Show fewer strikes".

## Do / don't
- Do: show about 13 strikes around the price first. Don't: use red and green for calls and puts; they would read as loss and gain.

## Changed in 0.17.0
Fixed column widths (26 / 17 / 14 / 17 / 26%) with border-box cells; the Call and Put LTP headers keep a little side padding and never wrap, so nothing overlaps at 360px. `tools/measure.js` checks fixed-layout cells for overflow.

## Changed in 0.18.0
In-the-money cells and the strike column use `--bg-tint`, which shows in dark. Open interest bars stop 4px short of the card edge.

## Code
`<div class="ds-card ds-card--flush ds-chain" data-ds-collapse><table>…<tr data-far>…</table><button class="ds-card-foot" type="button" data-ds-expand-btn data-more="Show all strikes" data-less="Show fewer strikes">Show all strikes</button></div>`
