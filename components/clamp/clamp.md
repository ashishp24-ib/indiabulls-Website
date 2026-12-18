# Text clamp

**Status:** beta · **Since:** 0.10.0 · **Code:** `clamp.css`, demo `clamp.html`, script in `ds.js`

## Overview
A long paragraph shown in three lines, with Read more to open the rest. Used for the About text.

## Anatomy
A paragraph and a text button below it.

## Variants
None.

## States
Closed (three lines), open (all text, button says Read less). If the text already fits in three lines the button hides.

## Spec
Text 14/24 on phone, 16/28 from 641px, secondary colour. The button is a link-style text button with a 44px tap height.

## Themes / Responsive
Same in both themes. The "fits or not" check runs again when the width changes.

## Accessibility
The button has `aria-expanded`. Without script the whole text shows and the button is hidden, so nothing is lost. All the text is in the page, so search engines and find-in-page see it.

## Content
Put the most useful sentence first; the cut can fall anywhere after line three.

## Do / don't
- Do: use for background text. Don't: hide costs, risks or dates behind it.

## Code
`<div class="ds-clamp"><p>Long text…</p><button type="button" class="ds-link" aria-expanded="false">Read more</button></div>`

## Screenshots
Gallery `docs/components.html`.
