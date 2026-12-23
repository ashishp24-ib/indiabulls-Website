# Bar chart (financials)

**Status:** beta · **Since:** 0.5.0 · **Version:** 2.0.0 (0.14.0) · **Code:** `bar-chart.css`, demo `bar-chart.html` (printed by `tools/render.py`), `fin` in `ds.js`

## Overview
Revenue and profit by financial year or quarter, as on the previous version's page. Two toggle keys above the chart show the selected period's value and growth; a net margin line sits under them; paired bars stand on a zero baseline with a right-hand axis. 2.0.0 replaces the single-metric chart of 1.0.0 (breaking markup): the owner asked for the previous page's design and behaviour. For shares of a whole use **bar** or **donut**.

## Anatomy
Caption ("FY25 · ₹ Cr · L = lakh Cr") and Annual / Quarterly **chips** · two keys (Revenue, Profit: swatch, value, growth pill) · Net margin · plot: dashed gridlines with four round values on the right, one button per period holding a revenue bar, a profit bar and the period label.

## Variants
Annual and Quarterly share one component: the page prints the annual chart and a JSON block with both; the chips are left out when there is no quarterly data.

## States
Column: dimmed bars (default), lit bars on a soft background (selected, `aria-pressed="true"`), hover (brighter), focus-visible ring. Key: on, off (hollow swatch, 60%). One series always stays on. Bars grow in on reveal and animate to new heights when a key toggles (the axis rescales to the visible series); reduced motion makes it instant.

## Spec
Plot 160px of bars plus a 24px label row. Bars 24px wide (32px when one series is hidden), top corners 4px. Height = `--r` or `--p` (0 to 1, share of the axis top) times the plot. The axis top is four times a round step (1, 2, 2.5, 5 × 10ⁿ). Baseline is zero, always. Growth: against the previous year (annual) or the same quarter a year ago (quarterly), so the first year (or four quarters) show none.

## Themes
Revenue uses `--chart-1`, profit `--chart-up` (the previous page showed profit green). Dimmed bars are the same colours at 45%.

## Responsive
At 360px two keys sit side by side (a growth pill wraps under the value if it must), four annual columns or eight quarterly columns share the width. Same layout on web.

## Accessibility
Each column is a button with a label ("FY25: revenue 9,97,795 crore, profit 80,787 crore") and `aria-pressed`. Values are also visible as text in the keys. Keys are toggle buttons with `aria-pressed`. Without script the annual chart prints in full and the Annual / Quarterly chips are hidden.

## Content
Indian units: lakh crore for large ("₹9.98L Cr"), crore otherwise ("₹80,787 Cr"). Periods "FY25", "Mar '26". **Revenue must be above 0.** A profit below zero draws no profit bars (the chart cannot go below zero, so a bar would mislead): the loss shows in the Profit key and in a table under the card. Net margin is profit over revenue, one decimal.

## Do / don't
- Do: start at zero. Do: write every selected value. Do: hide the Quarterly chip when the data is missing.
- Don't: truncate the axis. Don't: more than eight columns. Don't: colour bars by gain or loss.

## Improvement over 1.0.0
Back to the previous page's chart (owner, 11 Dec 2026). What stays better than the old page: the markup is printed by the server (readable without script) and one series always stays on.

## Changed in 0.17.0
Bars grow up 55ms apart on first view, and switching Annual or Quarterly replays the growth. Neutral is grey. The profit bars are drawn on the same scale as revenue, so they are honestly smaller.

## Changed in 0.18.0
Net margin is the third key on the key row (Revenue | Profit | Net margin, split by hairlines) instead of its own row. Plot 116px phone and 132px web (was 160 and 200), so the card is about as tall as the old pages'. The selected year uses a light tint of the revenue colour (`--chart-1` at 10%). The caption leads with the selected year in bold ("FY25 · Consolidated · ₹ Cr"). Net margin shows its change from the year before in percentage points (`data-fin="marg"`), updated with the year. `ds-bar-chart-foot` holds a line under the chart inside the card (3-year CAGR). Quarterly stays optional: without a `q` block no period switch is printed.

## Script hooks
- `data-ds-fin-mode` on the Annual / Quarterly chips: switches the chart, and every `[data-ds-fin-only]` block, to that period. Printed only when quarterly data exists (the stock page is yearly only).

## Code
`tools/render.py` `fin_chart({"y": {"l": [...], "rev": [...], "profit": [...]}, "q": {...}})` prints the markup; `foundations/ds.js` redraws it. Events: `ds:change` {value: period label} when a column is chosen. Elements with `data-ds-fin-only="y"` elsewhere on the page (growth tiles) hide in quarterly mode.

## Screenshots
Gallery `docs/components.html`: real consolidated Reliance FY22 to FY25 and sample quarters.

## Used by the calculators
The calculator pages (`calculator.md`) draw their year chart with this component: the two series are the two parts of the answer (invested and returns, principal and interest, withdrawn and balance), the third key is a figure for the year picked, and at most eight years are drawn. Inside `ds-calculator` the second series takes `--chart-2`, the donut's second colour. The calculator script redraws the markup itself, so it has no `data-ds-fin` hook.
The right-hand axis is 40px wide. A chart of long values (the calculators: `20,000Cr`) sets `--axis` on `ds-bar-chart-plot` (the script does it from the longest label), and the grid and the columns both follow it.

## Changed in 0.36.0
Axis values under 1,000 print as they are (`800`, not `0.8k`): a small company's figures in crore, as on the IPO pages. 1,000 and over keep `k` and `L`.

Losses: when a profit in the data is below zero, the chart draws revenue only (`is-no-pro`); the Profit key keeps its value with a true minus (`−₹149 Cr`), a hollow swatch and `aria-disabled="true"` (it cannot be switched on), net margin shows with a minus, and no growth pill is shown across a loss year. The full figures go in the All financials tables under the card. Revenue must still be above zero.

## Losses and a third series (2.6.0)
A loss hangs below the zero line in the loss colour and the axis runs both ways (--z is the zero line's share of the plot; a negative bar sets --b). An optional `assets` list adds a third key and bar (--a), used on IPO pages. Add `is-loss` when any year is a loss.
With losses, zero is the one baseline, and no line or label is drawn under it (2.7.0). A loss no bigger than half a step takes half a step below zero instead of a whole one, so the plot is not mostly empty.
