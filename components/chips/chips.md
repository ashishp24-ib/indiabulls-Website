# Chips

**Status:** beta · **Since:** 0.2.0 · **Code:** `chips.css`, demo `chips.html`

## Overview
One pill-shaped switch for choosing one option from a short set: chart period, exchange, chart type, quarter, filter. Use **tabs** to switch whole views.

## Anatomy
Track (pill, `--chip-track`) → chips. The selected chip is a raised pill. Chips may hold an icon (16px) instead of text.

## Variants
| Markup | Use | Used by |
|---|---|---|
| `<button aria-pressed>` | Changes something on the page | 1D 1W 1M…, NSE/BSE, line/candle |
| `<a aria-current="true">` | Goes to a URL | Shareholding quarters |
| `--fill` | Chips share the row on phones | Chart periods |

## States
Default, hover (text darkens), selected, pressed (scale .96), focus-visible (ring drawn inside), disabled. The selected chip keeps weight 500 so the row never shifts.

## Spec
Phone: chip 28px in a 32px track painted inside a 44px tap row; 12/16. Web (641+): chip 32px in a 36px track; 14/20. Radius `--rad-pill`. The row scrolls sideways when too long; it never wraps.

## Themes
`--chip-text` on `--chip-track` and `--chip-selected-text` on `--chip-selected` pass 4.5:1 (gate pairs, both themes).

## Responsive
Row `margin-block` pulls in 4px so the 44px tap row does not add visible space on phones.

## Accessibility
Wrap in `role="group"` with `aria-label`. Exactly one chip selected. Icon chips need `aria-label`. Arrow keys are not required for a group of buttons; Tab moves between them. The raised pill slides to the newly selected chip (chip glide, from the old pages): the shared script measures the selected chip and sets `--gx` and `--gw`; without the script the selected chip simply shows raised. Single-select and `ds:change` come from the same script.

## Content
1 to 5 characters where possible ("1D", "NSE"). Same order on every page.

## Do / don't
- Do: 2 to 9 chips. Do: keep one selected. Do: label the group.
- Don't: use chips for navigation between pages of a section (use tabs). Don't: add a "none selected" state. Don't: wrap onto two lines.

## Changed in 0.18.0
A chip row wider than its box fades at the edge where more chips wait (classes `fl` / `fr`, set by `ds.js`), as the section bar does.

## Code
`<div class="ds-chips" role="group" aria-label="Exchange"><button aria-pressed="true">NSE</button><button aria-pressed="false">BSE</button></div>`

## Screenshots
Gallery `docs/components.html`.
