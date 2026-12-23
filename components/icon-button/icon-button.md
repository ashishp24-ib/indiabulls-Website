# Icon button

**Status:** beta · **Since:** 0.2.0 · simplified in 0.3.0 · **Code:** `icon-button.css`, demo `icon-button.html`

## Overview
A round button with only an icon: share, alert, bookmark, theme, back to top, clear. Use **button** when a word fits; icon-only needs a clear, familiar icon.

## Anatomy
40px circle, no border, one 20px icon (`ds-icon`). 44px tap area (2px extra on each side).

## Variants
| Class | Use | Used by |
|---|---|---|
| (default) plain | A bare icon: actions in a row, bars, inside fields | Share, alert, bookmark, theme, search clear |
| `--floating` | Surface fill and shadow, floats over content (the one shadow we allow) | Back to top |
| `aria-pressed` | Toggle: the icon turns brand colour when on | Bookmark |

## States
Default, hover (`--state-hover`), pressed (scale .96), focus-visible (ring), selected (`aria-pressed="true"`), disabled.

## Spec
Size `--ctl-sm`; radius circle; icon `--icon-md`; selected uses `--text-brand` (plain text colour in dark).

## Themes
Icon uses `--text-primary` (7:1+). Focus ring passes 3:1 in both themes.

## Responsive
Same at all widths.

## Accessibility
**`aria-label` is required** (the markup gate fails without it). A toggle sets `aria-pressed` and keeps the label stable ("Bookmark"), or the label states the action. Icon is `aria-hidden`.

## Content
Label names the action: "Share", "Set price alert", "Back to top".

## Do / don't
- Do: one icon per button, from the icon set. Do: use `aria-pressed` for on/off. Do: group related buttons with 8px gap.
- Don't: use an icon alone for a rare action. Don't: change the icon colour to green for meaning. Don't: use it for navigation to another page.

## Script hooks
- `data-ds-share` (with `data-ds-copy`): a Share button, with the `share` icon. It opens the device's share sheet; where there is none, it copies the link and says so. The `link` icon stays for buttons that only copy a link (stock page, option chain).
- `data-ds-theme-toggle`: switches between the light and dark theme, keeps `aria-pressed` and the label ("Switch to dark theme") in step, and remembers the choice for the next visit.

## Code
`<button class="ds-icon-button" aria-label="Share"><i class="ds-icon ds-icon--share" aria-hidden="true"></i></button>`

## Screenshots
Gallery `docs/components.html`.
