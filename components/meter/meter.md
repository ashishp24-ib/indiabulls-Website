# Meter

**Status:** beta · **Since:** 0.16.0 · **Code:** `meter.css`, demo `meter.html`

## Overview
Shows what a group of indicators say: a bar split into bearish, neutral and bullish, the counts, and every indicator with its value and word. Used for oscillators and moving averages. The one-word overall reading is **gauge**.

## Anatomy
Head: group name and its overall word · signal bar (three parts sized by count) · counts with a dot each · list: indicator, value, signal word.

## Variants
Signal classes `ds-signal--bear`, `--neu`, `--bull` (on bar parts and counts) and `ds-signal-tag--bear|neu|bull` (the word). Two cards sit side by side from 641px (`ds-meters`).

## States
Static. The data changes with the timeframe chips (`data-ds-switch`).

## Spec
Bar 8px, parts separated by 2px, size by `--n`. List rows 44px with a hairline above; the word column is at least 64px and right aligned.

## Themes
Red and green are the change colours; neutral is amber in the bar and secondary text in the word, so neutral never looks like a gain or loss. Words are always printed.

## Responsive
One column on phone, two cards from 641px.

## Accessibility
The bar has `role="img"` and a label with the three counts; the counts and every word are text, so colour is never alone.

## Content
Indicator names as traders know them ("RSI (14)", "EMA 21"). Values with two decimals. Words: Bullish, Neutral, Bearish.

## Do / don't
- Do: show all indicators of the group. Don't: colour the value itself; colour only the word.

## Changed in 0.17.0
Neutral is grey in the bar, the count and the tag. The three-part bar grows in from the left on first view.

## Changed in 0.18.0
Rows are 36px, as in a table (were 44). Inside `ds-meters` the two cards sit level: the stacked-card gap is not applied in the grid.

## Code
`<div class="ds-card ds-meter"><div class="ds-meter-head"><h3>Oscillators</h3><b class="ds-signal-tag ds-signal-tag--bear">Bearish</b></div><div class="ds-signal">…</div><ul class="ds-meter-list"><li><span>RSI (14)</span><b>51.94</b><span class="ds-signal-tag ds-signal-tag--neu">Neutral</span></li></ul></div>`
