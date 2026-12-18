# Price tick

**Status:** beta · **Since:** 0.9.0 · **Code:** `tick.css`, demo `tick.html`, `DS.tick` in `ds.js`

## Overview
When a live number changes, it flashes once: soft green if it went up, soft red if it went down. It shows that the number is alive, then goes quiet. It is the old site's price flash, kept.

## Anatomy
A background and a 4px halo around the number, fading out in 600ms.

## Variants
Up and down (`is-tick-up`, `is-tick-down`), added by the script. Never set by hand.

## States
Flash, then back to normal. A second change restarts the flash.

## Spec
Colours come from `--change-up-bg` and `--change-down-bg`. Only plus and minus moves use them (principle 3). Duration `--duration-reveal`.

## Themes / Responsive
Same in both themes. With reduced motion the flash is switched off globally.

## Accessibility
The flash is never the only signal: the number itself and the change line carry the meaning. Do not announce every tick to screen readers; if a live region is needed, update it at most every 10 seconds.

## Content
No text of its own.

## Do / don't
- Do: flash only when the value really changed. Don't: flash on first load. Don't: flash a number that is not a price move.

## Code
`DS.tick(document.querySelector('#price'), '₹1,348.75')` or `<button data-ds-set="#price" data-value="₹1,348.75">`.

## Screenshots
Gallery `docs/components.html`.
