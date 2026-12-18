# Info marker

**Status:** beta · **Since:** 0.9.0 · **Code:** `info.css`, demo `info.html`, script in `ds.js`

## Overview
A small "i" beside a term that most people do not know (P/E, face value, circuit limit). It explains in one or two sentences, without taking the reader off the page.

## Anatomy
Round icon button, and a dark tip above it (below if there is no room above).

## Variants
None.

## States
Closed, open (hover, keyboard focus, or tap). Hover on the icon darkens it.

## Spec
Icon 16px inside a 20px button, 44px tap area. Tip: inverse colours, 12/16 text, max width 240px, 8px gap, soft shadow. The script moves the tip sideways to keep it 8px inside the screen.

## Themes / Responsive
Inverse colours swap with the theme, so contrast holds in both.

## Accessibility
The button has an `aria-label` naming the term. The tip has `role="tooltip"` and is linked with `aria-describedby`, so a screen reader reads it even when it is hidden. Escape closes it. It opens on keyboard focus, not only on hover.

## Content
One or two sentences, plain words, no advice. Define the term first, then say what a higher or lower number means if that is neutral and true.

## Do / don't
- Do: use it for jargon only. Don't: hide a cost, a risk or a date in a tip. Don't: put links or buttons inside the tip.

## Code
`<span class="ds-info"><button type="button" aria-label="What is P/E?" aria-expanded="false" aria-describedby="t1"><i class="ds-icon ds-icon--info" aria-hidden="true"></i></button><span class="ds-info-tip" role="tooltip" id="t1">Text.</span></span>`

## Screenshots
Gallery `docs/components.html`.
