# Steps

**Status:** beta · **Since:** 0.8.0 · **Code:** `steps.css`, demo `steps.html`

## Overview
A numbered how-to. Each step has a short title and one sentence. A line joins the numbers.

## Anatomy
Number circle (soft fill), title, sentence, joining line.

## Variants
No modifier: layout follows the screen, one column with a vertical line up to 1024px, one row with a horizontal line from 1025px.
`ds-steps--stack`: one column at every width (a narrow column, as in a split section).
A step may open with a picture (`illustration --spot`) above its title.

## States
Static.

## Spec
Circle 32px, number 14/20 weight 600 with tabular figures. Title 14/20 weight 600 (16/24 weight 500 from 641px). Sentence 14/20 secondary. Numbers come from a CSS counter, so they cannot go out of order.

## Themes / Responsive
Same tokens. Long words wrap (`overflow-wrap`), never overflow.

## Accessibility
An ordered list, so the order is announced. The number is generated content; screen readers still read the list position.

## Content
Verb first: "Open an account". 3 to 6 steps. One sentence each. No promised time unless it is true.

## Do / don't
- Do: say what the user does. Don't: use steps for things that are not in order.

## Changed in 0.18.0
Step numbers are brand filled with on-brand text, and the connector is the brand line. Inside a card, the inline cta becomes the card's foot.

## Changed in 0.21.0
`ds-steps--stack` keeps the column on web. Steps can carry an `illustration --spot` picture.

## Code
`<ol class="ds-steps"><li><div><b>Open an account</b><p>Sign up with your PAN.</p></div></li></ol>`

## Screenshots
Gallery `docs/components.html`.
