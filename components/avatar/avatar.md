# Avatar

**Status:** beta · **Since:** 0.4.0 · **Code:** `avatar.css`, demo `avatar.html`

## Overview
A small tile that stands for a fund house, a person or a company. Use it only where it helps scanning a list.

## Anatomy
A rounded square holding one initial or a logo image.

## Variants
Sizes `--sm` 32px, default 40px, `--lg` 48px. `--logo`: adds the hairline and surface fill, for company logos (an `<img>` fits inside with 4px padding). One neutral colour: no colour coding.

## States
Static.

## Spec
Fill `--bg-surface-elevated`, initial 14/600 `--text-secondary`, uppercase. Radius `--rad-tile` for every avatar. Logo tile: surface fill, inset hairline `--border-default`.

## Themes / Responsive
Same tokens in both themes; fixed sizes at all widths.

## Accessibility
Decorative (`aria-hidden="true"`) when the name is beside it. A standalone logo `<img>` needs `alt` with the company name.

## Content
First letter of the name. If the logo fails to load, the letter shows.

## Do / don't
- Do: put the name next to the tile. Do: keep one size per list. Do: use `--logo` for companies only.
- Don't: give each fund its own colour. Don't: put text longer than one letter inside. Don't: use as a button.

## Improvement over the old page
The old tiles used a different brand colour per fund. One neutral tile is calmer and keeps colour for price changes.

## Changed in 0.17.0
Every avatar is a rounded square (`--rad-tile`), initials and logos alike. `--logo` adds the surface fill and hairline for company logos, with the image contained and 4px padding. Use `--logo` for any company logo in a table, list or header.

## Changed in 0.18.0
Letter avatars are a white tile with a hairline and a brand initial (they were a grey fill). Logo tiles use `--logo-tile`, which stays white in dark, so a logo with its own white background is not framed by a dark ring.

## Code
`<span class="ds-avatar ds-avatar--sm" aria-hidden="true">S</span>`

## Screenshots
Gallery `docs/components.html`.
