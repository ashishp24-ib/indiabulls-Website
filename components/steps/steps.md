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
`ds-steps--icon`: each step opens with `span.ds-steps-icon` holding a `ds-icon` (16px) in place of the number, for a schedule of milestones (the IPO pages: anchor bidding, IPO opens, IPO closes, allotment, refunds, Demat credit, listing). A step with `is-done` (the date has passed) has the filled brand circle; a step still to come has the soft brand circle with a 1px brand ring and the brand icon (the ring keeps it visible on a dark card).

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

## Changed in 0.36.0
`ds-steps--icon` with `is-done`: icons instead of numbers, and the schedule shows which milestones have passed. The list is still ordered, so the position is still announced; the icon is `aria-hidden`.

## Code
`<ol class="ds-steps"><li><div><b>Open an account</b><p>Sign up with your PAN.</p></div></li></ol>`

## Screenshots
Gallery `docs/components.html`.

## --track (1.6.0)
The schedule of the reference issue page: a filled disc with a drawn tick per milestone, a grey line between, the date over the label, no card. Centred on one line on web, a list below 1025px. A step still to come has a soft disc and no tick. Use with --icon and is-done; the icon span stays empty.
