# Scale

**Status:** beta · **Since:** 0.4.0 · colour restored in 0.7.0 · **Code:** `scale.css`, demo `scale.html`

## Overview
Shows where the price sits between a low and a high: today's range, the 52-week range. The track runs red to amber to green (owner decision: kept from the old pages). The pointer marks a position; it is not an up or down signal. Use **bar** for a share of a whole.

## Anatomy
Low and high labels (top) · track · pointer (small triangle under the track) · value under the pointer. The wording carries the meaning in a sentence beside it ("17.2% below the 52-week high").

## Variants and states
One look. The pointer position comes from `style="--p:51.9%"` on `.ds-scale` (0% to 100%). Inside a `data-reveal` section the pointer starts at 0 and glides to the value when the section scrolls into view; reduced motion makes it instant.

## Spec
Track `--bh` (4px), `linear-gradient` from `--change-down` through `--bg-warning-default` to `--chart-up`. Pointer 16 by 8px in `--text-primary`. Value 12/600 tabular, centred under the pointer and kept inside the track at either end (at 0% it left-aligns, at 100% it right-aligns).

## Themes
Pointer and value use `--text-primary`; track is decorative. Both pass in light and dark.

## Responsive
Fills its container; labels never collide because they sit on the far ends.

## Accessibility
The scale is decorative (`aria-hidden` on the track) because low, high and value are all written as text. Do not rely on the pointer alone.

## Content
Compute `--p = (value - low) / (high - low)`, clamped 0 to 100. If low equals high, show no scale.

## Do / don't
- Do: write low, high and the current price as text. Do: add the one-sentence reading. Do: use for today's and 52-week range only.
- Don't: use up or down arrows. Don't: add a second colour scale elsewhere; this track is the one place colour shows position. Don't: show a scale without real low and high.

## Owner decision
I first made the track neutral so colour would mean change only. The owner asked to keep the coloured track from the old pages: it is part of the site's character. The exception is recorded in DIRECTION.md. The reading sentence beside the bar stays neutral wording.

## Changed in 0.18.0
44px under the track (was 36), so the pointer value keeps 24px from the next scale and 28px from the line after it.

## Changed in 0.25.0
Two stacked ranges are 24px apart (16px), so the first pointer label does not run into the second range's ends.

## Code
`<div class="ds-scale" style="--p:51.9%"><div class="ds-scale-ends">…</div><div class="ds-scale-track" aria-hidden="true"><i></i><span class="ds-scale-value">₹1,335.10</span></div></div>`

## Screenshots
Gallery `docs/components.html`, including both edge cases.
