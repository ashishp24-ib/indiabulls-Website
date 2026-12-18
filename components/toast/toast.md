# Toast

**Status:** beta · **Since:** 0.10.0 · **Code:** `toast.css`, demo `toast.html`, `DS.toast` and `data-ds-copy` in `ds.js`

## Overview
A short message that confirms an action ("Link copied") and leaves by itself after about three seconds. One at a time.

## Anatomy
A dark pill at the bottom centre of the screen with one line of text.

## Variants
None.

## States
Hidden, shown. A new message replaces the old one at once.

## Spec
Inverse colours, 14/20 weight 500, 8px radius, soft shadow, 24px above the bottom edge (plus `--bar-h` when a bottom bar is on the page). Layer `--z-toast`. Fades and rises over `--duration-normal`.

## Themes / Responsive
Inverse colours swap with the theme. Maximum width is the screen less 32px, so long text wraps.

## Accessibility
A `role="status"` region that exists before the text is set, so screen readers announce the message politely. The message is never the only record of an action that matters (a failed order needs a visible error, not a toast). Reduced motion removes the movement.

## Content
Past tense, two or three words: "Link copied", "Added to watchlist". On failure say what happened: "Couldn't copy the link".

## Do / don't
- Do: confirm small, reversible actions. Don't: put buttons or links in a toast. Don't: use it for errors the user must act on.

## Code
`<button data-ds-copy data-toast="Link copied">` copies the page address. From script: `DS.toast("Added to watchlist")`.

## Screenshots
Gallery `docs/components.html`.
