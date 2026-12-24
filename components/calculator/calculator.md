# Calculator

**Status:** beta · **Since:** 0.27.0 (1.1.0: headline on top, amount in words, Reset; 1.4.0: a comparison with option cards, typed fields without a track; 1.3.0: the card is laid out by type: a wide card puts the answer, its sentence and the figures on a tinted panel beside the sliders; a statement card shows a split bar; a profit or loss colours the answer; 1.2.0: the year chart is the financials chart, wide amount ranges run on a log scale, Reset moves to the top; the answer is pinned on a phone, bigger slider handles on a touch screen, a tapped number is selected, no double padding on the card) · **Code:** `calculator.css`, demo `calculator.html`, script `foundations/ds.js` (`initCalculator`), generator `src/calculators.py`

## Overview
The calculator pages' tool: sliders with a typed value beside each, the answer next to them (a headline figure, a donut with its two parts, one sentence) and the financials chart (paired bars for the years, keys above) underneath, with a year-by-year table in a fold. One markup and one script serve every calculator: SIP, step-up SIP, lumpsum, SWP, FD, RD, PPF, EMI and CAGR. It is not the gold page's `calc` (a row of controls against a result table); that component keeps its own script.

## Anatomy
`div.ds-card.ds-calculator` (the card, a size container) holds `div.ds-calculator-body`, a grid, and `script[data-ds-calc-spec]`. The body holds
- `div.ds-calculator-panel`: the answer. On a phone it has no box of its own, so its three parts take their place in the column: `div.ds-calculator-top` first, then `p.ds-calculator-note` (the answer in one sentence, `aria-live="polite"`), then, after the sliders, `div.ds-calculator-out` (the figures, on a tinted band). On a card 640px wide or more the panel is a tinted column on the right with the three parts stacked (the headline and Reset, the sentence, the figures) and the sliders on the left. The top holds the headline figure and the Reset button at the right. On a phone (card narrower than 640px, script on) it stays pinned under the header and section bar while the card scrolls, so the answer is in view while a slider moves; wider cards do not pin it;
- `div.ds-calculator-in` (the sliders and choices);
- `div.ds-calculator-chart` (the projection cards only; across the bottom of the grid): the **bar chart** (`div.ds-bar-chart`, the stock page's financials chart: a caption naming the year picked, three keys, paired bars with a right-hand axis) and a `details.ds-accordion` with the year table;

The card is laid out by what the calculator does. A **projection** card (investing, saving and loans: SIP, lumpsum, FD, EMI...) puts a donut with its two parts in `div.ds-calculator-out`, and the year chart under the grid. A **statement** card (tax, pay, charges, returns, trading: GST, income tax, in-hand salary, TDS, ROI, MTF, brokerage, margin...) puts `div.ds-calculator-split` first in `div.ds-calculator-out`: a `ds-bar ds-bar--split` of the two parts of the whole (take-home and tax, the amount invested and the gain, your own funds and the broker's) over a `ds-legend` that names each with its amount (`data-o="sn-0|sv-0|sn-1|sv-1"`); it is hidden when the calculator has no split for the inputs (a loss in brokerage). Two state classes follow the type: `is-cost` (the second part is a cost you pay, so it is orange: a loan's interest, tax, charges, an option's time value) and `has-pl` (the answer is a profit or a loss: green, and orange when `is-loss` is on). `is-loss` is set by the script when the answer turns into a loss.

The top holds `p.ds-calculator-head` (a small label over the headline figure; the figure is larger from 640px of card width). The donut side is `div.ds-legend-card` (a `donut --lg` and a `legend` of the two parts, each with its rupee amount) and an optional `p.ds-calculator-sum` (a total under a rule: the EMI's total payment, the SWP's amount invested).

The chart: the first two keys are the two parts (buttons that turn a series off; one always stays on) and the third is a figure for the year picked (the total value, the loan balance). Each year drawn is a button: choosing it writes its figures in the keys. It draws every year up to eight, then every 2nd, 3rd... year, so there are never more than eight columns. Values are in lakh and crore (₹56.01L, ₹4.26Cr). The second part takes the donut's second colour (`--chart-2`), so the chart and the donut read together.

A **breakdown card** (GST, HRA, stock average, Greeks, gratuity, flat-to-reducing rate, income tax) has no donut, no chart and no year table: its top and sentence are the same, `div.ds-calculator-in` holds sliders and choices, and `div.ds-calculator-out` holds a plain list of ruled figures, each a `p.ds-calculator-sum` (`span` label, `b` value). A choice between a few options (more than four, as the eight segments of the brokerage calculator, scroll as chips instead of sharing the row) (add or remove GST, metro or other city, call or put, salaried or other) is `div.ds-field` > `span.ds-field-label` + `div.ds-chips.ds-chips--fill[data-seg]` with one `button[data-value][aria-pressed]` for each option; the script reads the one pressed, and Reset presses the starting option again. A long list of inputs (the income tax calculator has twenty) is grouped: the choices and the main income stay at the top of `div.ds-calculator-in`, and each group that follows is a `details.ds-accordion` (its `summary` names the group, the first group is open, the others closed) holding the same fields; the script reads a field inside a closed accordion as it does any other, so a closed group still counts. Only the main amount keeps a slider: the other amounts of a long list are typed (`div.ds-slider` with the label and the number box and no track or end labels), as a rent or a deduction is; the script treats the two alike. A comparison (income tax: the new and the old regime) is `div.ds-calculator-cmp[data-tabs]` at the top of `div.ds-calculator-out`: one `button.ds-calculator-opt[data-pane][aria-pressed]` for each option (its name, its figure `data-o="cv-N"`, a note `data-o="cc-N"` that says what the better one saves, and a `ds-bar` that sets the tax against the larger of the two; `is-best` marks the better option). The buttons are also its tabs: each opens a `div.ds-calculator-pane[data-pane-body]` (the others `hidden`) with `div.ds-calculator-bars`, the income narrowing to the taxable income as three lines each over a `ds-bar` (`data-bar="pane-line"`), then the ruled figures. The card opens on the better option (`pane` in the result) until the visitor picks one, and Reset hands the choice back to the result.

A slider is `div.ds-slider`: a `label`, for an amount a `small.ds-slider-hint` that says it in words (₹25 thousand, ₹1.5 lakh, ₹2 crore), a `field` control with the typed value (prefix `₹`, suffix `%` or `Yr`), the range input, and `small.ds-slider-ends` (the two ends of the range).

## Variants
| Markup | Use |
|---|---|
| `ds-calculator` | The card with its answer and chart |
| `ds-slider` | One input: label, typed value, track, ends |
| `ds-calculator-sum` | A third figure under the two parts |
| `ds-calculator-formula` | A formula in a card, on its own line, for the "how it is worked out" section |
| `ds-calculator-list` | A list of calculator links in a side card (inside `ds-card--flush`), as on Groww: a "Popular Calculators" card of twelve and a second card for the calculator's own topic (the fund houses' SIP calculators beside a fund calculator, the rest of its group beside the others). Every calculator page has both |
| `ds-calculator-more` | The same side cards at the end of a phone or tablet page, where the side rail is hidden (hidden from 1025px) |
| `ds-calculator-grid` | The hub's grid of calculators: an icon tile (`ds-features-icon`), a name and a line each, 240px minimum column |
| `ds-columns--stack` (column-chart 1.3.0) | One column per year with two parts stacked and no value over it; the first and every fifth year are named |

## States
Slider: rest, hover, focus (ring), dragging. The typed value follows the slider and the slider follows the typed value; a typed value outside the range is used at the nearest end and the box is corrected when the visitor leaves it. Results update on every input. Reduced motion: the donut and columns change without easing.

## Spec
Card padding 20px (32px from 640px of card width). The inputs and the answer sit side by side from 640px of **card** width and stack below it, whatever the screen: a page with a side card gets a narrower calculator than a full-width one and needs no media query. Headline 32/36 (`--fs-xxl`) weight 600, tabular. Slider track 4px, thumb 20px with a 2px ring and the small shadow, in a 44px row; the filled part of the track is `--p`, set by the script. Typed value box 144px, right aligned. The columns are 140px high (180px from 641px), 2px apart.

## Themes / Responsive
Tokens only; the donut and columns use the series colours (`--chart-1` for the first part, `--chart-2` for the second), which hold 3:1 in both themes. 390px: one column, the answer under the sliders; a 40-year plan still fits as 40 thin columns.

## Accessibility
Every slider has a visible `label` tied to its number input and a range input named "…, slider". The answer is `aria-live="polite"`. The donut is `role="img"` with both amounts in its label, and the columns `role="img"` with a label that gives the number of years; the same figures are in the legend, the sentence and the year table, so nothing is shown only by colour. Each column has a `title` ("Year 5: Invested amount ₹…, Est. returns ₹…") for the mouse.

## Content
Start with sensible numbers so the first view is an answer (₹25,000 a month for 10 years at 12%). The sentence states the assumption in words ("grows to about"). Say what is left out (tax, charges) in the note under the card. Never show an estimate as an offer or a promise.

## Do / don't
- Do: print the first answer on the server with the same arithmetic as the script (the page does; `tools/calcverify.py` checks the two agree). Don't: leave the card empty until the script runs.
- Do: keep each formula in one place for the page (`src/calc_engine.py`) and one for the browser (`initCalculator`). Don't: add a second copy of a rate or a convention in a page.
- Don't: a third part in the donut. Two parts, always: what you put in and what it earned (principal and interest, withdrawn and left, initial and gain).

## Script hooks

- `data-ds-returns` on `div.ds-returns`: `data-r="mode"` and `data-r="years"` on its chip groups, `data-o` on the figures the script rewrites, `data-y` on the table rows, and the JSON block of values per rupee.
- `data-tabs` on `div.ds-calculator-cmp` and `data-pane` on each of its `button`s, with `data-pane-body` on the matching pane; `data-bar` on the bars of a pane. They are not inputs: the script shows one pane and hides the rest, and sets the bars' widths and the better option; it does not read them as a choice (`data-seg` is the choice).
- `data-ds-calc-spec` on a `<script type="application/json">`: that spec. One calculator for each card.
- `data-ds-calculator="gst|hra|avg|greeks|gratuity|flat|tax|roi|mfret|xirr|irr|fv|elss|salary|tds|mtf|fire|scss|mis|brokerage|margin|optval|possize"` on a breakdown card; its figures are `data-o="tl-N"` (the label, which may change with the choice) and `data-o="t-N"` (the value), the top is `data-o="head-label"` and `data-o="head"`.
- `data-seg="key"` on the `div.ds-chips` of a choice: the script reads its pressed `data-value` as the input `key` and moves the press on a click.
- `data-ds-calc-reset` on a button inside the card: every input goes back to the starting value in the page's markup.
- `data-ds-calc-all` on a button after the year-by-year table (`hidden` in the markup): a table of more than 12 years shows its first ten years and the last (`is-cut` on the `tbody`) until the button is pressed; it reads "Show all 40 years" and then "Show fewer years". The table has a full amount (`ds-web-only`) and a short one (`ds-phone-only`, ₹1.67L) in every cell, so a phone fits three columns.
- `data-log` on the range input of an amount whose range is 300 times wide or more (₹1,000 to ₹1 crore): the range holds a position from 0 to 1000 along a log scale, so a start of ₹1 lakh is not jammed at the left end. The typed box still holds the rupees, to two significant figures.
- `data-series` (the bar chart's own hook) on the first two keys: turns that series off or on.
- `data-o="hint-key"` on the `small.ds-slider-hint` of an amount input: the script writes the amount in words as it changes.
- A card whose spec has `ins` also fills the "what if" cards (`dl.ds-stats--read`) anywhere on the page: a 10% yearly step-up, starting later, the time to a milestone, today's money at 6% inflation.

## Formulas (the same in `src/calc_engine.py` and `foundations/ds.js`)
SIP, step-up SIP and SWP use the monthly rate (1 + r)^(1/12) − 1, so twelve months compound to exactly the yearly return; an instalment goes in at the start of its month and a withdrawal comes out at the end of its month. Lumpsum and CAGR compound yearly, FD quarterly, RD quarterly on each deposit, PPF yearly on a deposit at the start of the year, EMI on a reducing balance at r/12.

## Code
`<div class="ds-card ds-calculator" data-ds-calculator="grow"><div class="ds-calculator-body"><div class="ds-calculator-in"><div class="ds-slider"><label for="c-amt">…</label><div class="ds-field-control">…<input id="c-amt" type="number" data-in="amt" …></div><input type="range" …><small class="ds-slider-ends">…</small></div>…</div><div class="ds-calculator-out">…</div></div><div class="ds-calculator-chart">…</div><script type="application/json" data-ds-calc-spec>{…}</script></div>`

## Screenshots
Gallery `docs/components.html`.

## Colours of the two parts
The first part (what you put in: invested, principal, deposited, withdrawn, the starting value) is `--chart-1`, blue. The second part takes the colour of what it means to the person: green (`--chart-up`, the financials chart's profit green) when it is a benefit, and orange (`--chart-2`) when it is a cost. Returns, gain, interest earned (FD, RD, PPF) and the balance left (SWP) are green. Interest paid on a loan (EMI and the loan variants) is orange, so is the extra cost of inflation, and so is a loss: the CAGR calculator with a final value below the initial one adds `is-loss` to the card, words the second part as "Loss" (`data-o="n-1"`, `dn`, `th-2`, `kn-b` carry the words the script swaps) and turns it orange. The card sets `--chart-up` for the donut, the legend, the bars and the keys together.

## Past returns (`ds-returns`)
The fund page's calculator: what an amount put in over a past period would be worth now. `div.ds-returns[data-ds-returns]` holds a card (`ds-returns-calc`, ending in two small buttons, `ds-returns-cta`), then a closed `ds-accordion--card` with the table of periods. The card holds the inputs (`ds-returns-in`: chips `data-r="mode"`, a `ds-slider`, chips `data-r="years"`), the answer (`ds-returns-out`), a table with one row per period (`tr[data-y]`) and a JSON block with the value of each rupee put in, per mode and period, worked out from the NAV history. The script only multiplies. It is not the assumed-rate calculator above.
