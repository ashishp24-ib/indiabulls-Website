# Donut

**Status:** beta · **Since:** 0.4.0 · **Code:** `donut.css`, demo `donut.html`

## Overview
Shares of a whole as arcs: the shareholding pattern. Use it only for parts that belong to one total, with at most four slices. The rows beside it give the exact numbers.

## Anatomy
Soft track ring · up to four slices · centre label (the headline share and its name).

## Variants
Slice colours `--chart-1…4` (categories, never change). Each slice sets `--s` (its share, 0 to 100) and `--o` (the total of the slices before it).

## States
Static. Slices animate to new values; reduced motion makes it instant.

## Spec
96px, ring stroke 5 of 36 units, start at 12 o'clock, clockwise. Built with `pathLength="100"` so values map straight to percent. Slices do not have to add to 100: the remainder stays as the soft track. Never rescaled to fill the ring.

## Themes
Chart colours are tuned per theme and hold 3:1 against the track.

## Responsive
Fixed size; sits beside the rows on web and above them on phones (pattern decides).

## Accessibility
The wrapper is `role="img"` with a label listing every share. The same figures appear as text rows next to it, so nothing is colour-only.

## Content
Centre: the largest or most relevant share and its name ("49.6% Promoters").

## Do / don't
- Do: keep the same colour per holder as in the bars. Do: list every number as text. Do: leave the unexplained remainder visible.
- Don't: more than four slices. Don't: force the slices to 100%. Don't: use for values over time.

## Changed in 0.17.0
The arcs draw in over 1s on first view. Reduced motion shows the final chart.

## Changed in 0.18.0
The large ring's centre value is 22px (`--fs-xl`).

## Code
`<circle class="ds-donut-slice ds-donut-slice--2" cx="18" cy="18" r="15.9155" pathLength="100" style="--s:37.86;--o:49.62"/>`

## Screenshots
Gallery `docs/components.html` (real Sep 2026 shareholding).
