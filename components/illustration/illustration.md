# Illustration

**Status:** beta · **Since:** 0.21.0 · **Code:** `illustration.css`, art in `illustration/art/*.svg`, demo `illustration.html`

## Overview
Detailed isometric drawings in the brand's own colours that give a product page warmth without photos: a hero scene, spot scenes for steps, and small objects for cards. Inline SVG, coloured only through `ds-illo-*` classes, so one file serves light and dark.

## Anatomy
`svg.ds-illo` (viewBox, `aria-hidden="true"`, `focusable="false"`). Shapes carry a fill class and, when outlined, `ds-illo-ln`. Text inside a drawing uses the sans font.

## Variants
| Class | Use |
|---|---|
| `ds-illo--hero` | Beside a page title in `ds-hero`, up to 460px. Hidden on phone with the hero art column. |
| `ds-illo--wide` | Beside a section intro, up to 380px. |
| `ds-illo--spot` | Above a step: a soft neutral gradient tile (16px by 24px padding; 12px by 32px on phone), at most 288px tall on a tablet. |
| `ds-illo--icon` | 80px (96px from 1025px), at the head of a features tile in place of the icon tile. |

## States
Static. No motion.

## Spec
One isometric grid (30°), drawn as line art: stroke only, one outline weight (a fixed 1.5px on screen, whatever the drawing's size, through `vector-effect: non-scaling-stroke`; text-like lines 1.25px, ticks and the signature 2px), no tinted faces, no pools, no gradients, filters or shadows, and the same treatment in every drawing. Lines are a neutral mix of `--text-secondary` and the surface (`--illo-line`), brighter in dark. Each solid is filled with the ground behind the drawing (`--illo-ground`: the surface, or `--bg-tint` inside a tinted band) and nothing else, so lines behind it stay hidden; text-like lines are thin outlined pills. The one colour is the exact brand green (`ds-illo-green`, `--bg-brand-default`), as an outline, in one or two small accents per drawing on the thing that matters (a shield, a tick, the tallest column, a signature, a door, a pin, a flag); chart lines use it too. No other green, no tints of it, no other hue. One subject per drawing and only the lines that carry the idea: no slab clutter, coins, second cards, chips, plants, trees, chimneys or connector lines. No text on tilted faces. Label pills are flat, at 14px, so their words read straight. No tile or disc behind a drawing.

## Themes / Responsive
Dark theme: the same drawing with a brighter line (86% of the secondary text colour over the surface, 72% in light), so the shapes read clearly on the near-black page; the green is the same token.

## Accessibility
Decoration only: `aria-hidden="true"`. Any fact a drawing shows (₹0 opening fee, ₹11 per order) is also in the page text.

## Content
Our own drawings, made by a script from boxes, cylinders and face-mapped details; never traced from another site. Numbers in a drawing must match the page.

## Do / don't
- Do: one drawing per idea, on the same footing as its neighbours. Don't: use a drawing to carry information the text does not.

## Code
`<svg class="ds-illo ds-illo--spot" viewBox="…" aria-hidden="true" focusable="false">…</svg>` (copy from `illustration/art/step-kyc.svg` and add the size class).

## Screenshots
Gallery `docs/components.html`.
