# Button

**Status:** beta · **Since:** 0.2.0 · simplified in 0.3.0 · **Code:** `button.css`, demo `button.html`

## Overview
An action the user takes now: buy, sign up, see more. Use a **link** to go somewhere or read more. One primary button per card or screen.

## Anatomy
`[icon] label [spinner when loading]` inside a 8px-radius box. Label 14/600, one line, never wraps.

## Variants and sizes
| Class | Use | Used by |
|---|---|---|
| `ds-button--primary` | The one main action (bright green fill, dark label in dark theme) | Buy now, Open a Demat account, Sign up |
| `ds-button--secondary` | Second action: soft grey fill, no border | Calculate your brokerage, Login |
| (default) 44px · `--sm` 40px (44px tap) · `--block` full width | md in content, sm in the header, block inside cards on phones | |

## States
Default, hover (primary darkens to `--bg-brand-hover`; secondary takes `--state-pressed`), pressed (scale .98; `--state-pressed`), focus-visible (2px ring, 2px offset), disabled (`disabled` or `aria-disabled="true"`, 40% opacity, no pointer events), loading (`aria-busy="true"`, spinner; reduced motion shows a still ring).

## Spec
Height `--ctl-h` / `--ctl-sm`; padding `--space-4`; gap `--space-2`; radius `--rad-ctl`; type 600 `--fs-sm`. No raw values.

## Themes
Primary: `--text-on-brand` on `--bg-brand-default` and `-hover` pass 4.5:1 in both themes (gate pairs). Secondary uses `--text-primary` on `--bg-surface-elevated`.

## Responsive
Same size at 390 and 1280. Use `--block` inside cards on phones. Labels stay on one line, so keep them short; the row wraps, the button does not.

## Accessibility
Native `<button>`; use `<a class="ds-button">` only when it navigates. Touch target 44px (the 40px size adds a tap area). Icon-only actions use **icon-button**. A loading button keeps its label and gets `aria-busy`; the page must not allow a second click.

## Content
Verb first, 1 to 3 words, sentence case: "Buy now", "Open a Demat account". No full stops. Numbers in labels use the Indian format.

## Do / don't
- Do: one primary per card. Do: put the loading label as the in-progress verb ("Placing order"). Do: keep `--block` for phones only.
- Don't: two primary buttons side by side. Don't: use green fill for anything but the main action. Don't: disable a button without saying why nearby.

## Code
`<button class="ds-button ds-button--primary">Buy now</button>`; icon first: `<i class="ds-icon ds-icon--bookmark" aria-hidden="true"></i>Add to watchlist`.

## Screenshots
Gallery `docs/components.html` (light, dark). Automated baseline comparison arrives with the screenshot gate (not yet built). Hover and pressed cannot be shown statically; they are verified in the browser.
