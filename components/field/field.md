# Field

**Status:** beta · **Since:** 0.22.0 · 1.1.0 in 0.24.0 · 1.2.0 in 0.25.0 · **Code:** `field.css`, demo `field.html`

## Overview
A labelled text input for a short value the visitor types: today, the mobile number that starts an account opening.

## Anatomy
`div.ds-field` > `label` (for the input) + `div.ds-field-control` > optional `span.ds-field-prefix` (+91) + `input`.

## Variants
| Markup | Use |
|---|---|
| no modifier | A text input |
| `ds-field-prefix` | A short text before the value inside the box (+91, ₹) |
| `ds-field-suffix` | A short unit after the value inside the box (g, %) |
| `ds-field-control--select` | A `select` in the same box; the native chevron is replaced by one drawn in CSS |
| `ds-field-control--chip` | With `--select`: a select drawn as a 32px chip track inside a 44px tap row, 12/16 medium text, to sit beside a chips group (the gold page's Weight on a phone, next to the Purity chips). Name it with `aria-labelledby` |
| `ds-field-label` | A label for something that is not an input (a chips group): a `span` that looks like the `label`, tied to the group with `aria-labelledby` |

Number inputs show no spinner arrows (the quick-pick chips and the keypad do the job).

## States
Rest (strong border), hover (secondary border), selected (focus: one 2px ring in the brand colour on the box's own edge with a soft 4px glow, `--shadow-focus`; the prefix and suffix cells, the caret and the divider lines take the same colour, and a number selected on focus has a brand tint; with an error it is the danger ring, `--shadow-focus-danger`), invalid after the visitor has typed and left it (`:user-invalid`, danger border; never on load), disabled (the input's own).

## Spec
Box 44px (`--ctl-h`), 1px `--border-strong`, control radius, surface fill. Prefix 16px medium, secondary, with a 1px divider. Input text 16px tabular (so phones do not zoom in), placeholder muted. Label 14/20 medium, 8px above the box.

## Themes / Responsive
Tokens only. Full width of its column.

## Accessibility
A real `label for`. The prefix has an id and is named in the input's `aria-describedby`, with any note, so "+91" is read. Use the right `type`, `inputmode` and `autocomplete` (mobile: `tel`, `numeric`, `tel-national`) and the browser's checks (`required`, `pattern`, `maxlength`, a `title` that says what is expected).

## Content
Label names the thing ("Mobile number"); the placeholder shows the shape ("10-digit mobile number"), never the label's job.

## Do / don't
- Do: one field and one button for a quick start. Don't: show an error before the visitor has typed.

## Script hooks
- `data-ds-chipfilter="#list"` on a `select` (in the `--chip` box): choosing an option shows the rows of #list whose `data-filter` holds its value; `all` shows everything. The same rows rule as the chip filter, for a list of choices too long for chips.
- `data-ds-go` on a `select`: choosing an option opens the page in its `value` (the gold page's city list; each option is also a real page, so a search engine can follow it).

## Code
`<div class="ds-field"><label for="m">Mobile number</label><div class="ds-field-control"><span class="ds-field-prefix" id="m-cc">+91</span><input id="m" name="mobile" type="tel" inputmode="numeric" autocomplete="tel-national" pattern="[6-9][0-9]{9}" maxlength="10" required aria-describedby="m-cc"></div></div>`

## Screenshots
Gallery `docs/components.html`.
