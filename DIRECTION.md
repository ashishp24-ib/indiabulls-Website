# Design direction

**Status: approved 09 Dec 2026** on the owner's instruction: the new pages must give the same output as the pages built before, and the design system must be organised like the top design systems. So every decision below is **keep**, and the visual reference is the old site (baseline screenshots in `reference/baselines/`).

Draft 09 Dec 2026. Carried from the old design guide where it was right; changed where the pages showed it was not. 

## Who it is for
Retail investors in India researching a stock or index before they trade: mostly on phones (360 to 390px), often on slow connections, reading numbers quickly. Also search visitors landing on a stock page from Google.

## What it should feel like
Calm, exact, trustworthy. Numbers lead; chrome stays quiet. Looks like a modern broker app (Groww, Zerodha, Kite) rather than a marketing site.

## Owner instruction, 09 Dec 2026 (later): the previous version's pages are the design reference
"Take the design inspiration from our pages built in the previous version, for design and responsiveness." The components in v2 had been simplified toward a Groww look (soft fills, no borders, plain numbers, no chart axes) and the owner found them worse than the earlier version and not good enough on mobile and web. **This instruction outranks the Simplicity rule below wherever the two differ.** What it means in practice:
- The reference is `../Website/site/stock/reliance-industries-ltd/` (and `design-system/`), checked at 390px and 1280px, in both themes. A component is not finished until it has been compared with the same thing on that page.
- **Restore:** the large price coloured by direction with its change; outlined round icon buttons; bordered tiles and cards (returns, growth, quick read); the chart axis with two price ticks, faint dashed gridlines and an end-point dot; avatar tiles in tables; a card-style call-to-action with an icon and a divider; green bullets in the takeaways; "See more" with a chevron; the shortcut badge on search; the period row on one line on a phone (3M and 3Y hide) with the line/candle switch beside it.
- **Keep from the Simplicity rule only what the old page also did:** one accent, whitespace before lines, no card inside a card.
- Responsiveness is judged against the old page's behaviour, not only by the overflow gate.

## Simplicity rule (owner instruction, 09 Dec 2026)
**Less clutter, simple and neat, like Groww.** This outranks "keep the old look" wherever the two differ; list each change under "improvements" in the page acceptance. In practice:
- **Soft fills, not outlines.** Controls (secondary button, search, tiles, icon buttons) sit on a quiet grey fill with no border. A border is only for the card and for a table's row lines.
- **Fewer variants.** Two button looks (primary, secondary). A variant that no page needs is not built.
- **Fewer lines.** No dividers inside a card unless rows need them; no card inside a card; no shadow on cards.
- **Whitespace over chrome.** Group by spacing first, lines second. No decorative hints (shortcut badges, arrows beside every link).
- **One accent.** Green for the primary action and up-moves, red for down-moves. Everything else is grey and black.
- **Numbers lead.** Big, plain values; labels small and grey.

## Where we are better (owner question, 09 Dec 2026: "do not copy Groww, be better")
Clean and simple is the minimum, not the difference. We do not copy another broker's layouts, colours or illustrations. We win on five things, and each one is checked, not just claimed:
1. **Honest data.** Every data block shows its source and update time in the same place ("As of 1:24 PM IST, NSE, delayed 15 min"). Missing data says "Not available", never 0. No generated or sample numbers on a live page.
2. **Meaning next to the number.** Key ratios carry one plain sentence that compares, never advises: "P/E 18.89, higher than the industry's 15.10".
3. **Speed.** Static pages, almost no script, small CSS. Budgets fail the build.
4. **Accessible to everyone.** AA contrast in both themes, 44px targets, keyboard, reduced motion, a sign on every change, axe with zero violations.
5. **Cost where the decision happens.** Next to Buy: "100 shares, about ₹1,33,510 + ₹11 brokerage + statutory charges".
6. **One signature element of our own** (decide when the range scale is built): the 52-week range pointer with its as-of stamp, and our own number typography (Inter 550).
Not doing: copying Groww's look, and decorative extras (badges, hints) that only make the page look rich.

**Signature features kept from the old pages (owner, 09 Dec 2026):** the dotted-fade price chart, the coloured high/low range bar, and the motion and interactions (chart draw-in, crosshair and tooltip, chip glide, count-up numbers, reveal on scroll, bars and arcs growing in, the theme switch transition). Simple means less chrome, not less character. Motion is purposeful, under half a second, and off for reduced motion.

## Principles (proposed)
1. **Mobile first.** Design at 390px, then widen. The page never scrolls sideways; wide tables scroll inside their own container.
2. **One style per component.** A card, chip, table or button looks the same on every page. Reuse before adding a variant.
3. **Colour means change.** Green and red only for gains and losses and buy/sell signals. Plain values use the text colour.
3b. **Exception: the range scale.** The red to amber to green track on today's and 52-week range is kept from the old pages (owner decision, 09 Dec 2026): colour shows position there, with the numbers written beside it.
4. **Bright green is rare.** The bright brand green is for the primary button fill and up-moves only. Links and selected states are neutral text with a thin line (we learned this in dark theme; it applies in light too).
5. **Never colour alone.** Changes carry a sign or a word. No up and down arrows except the range pointer.
6. **Quiet structure.** One hairline border, one card radius, one bar height. No shadows on cards, no card inside a card.
7. **Honest data.** Every data block shows when it was updated. Skeletons while loading, never fake zeros. Chart only what has a real scale.
8. **Reachable for everyone.** 44px touch targets, WCAG AA contrast in both themes, visible focus, reduced motion respected.

## Two rules that come from the approval
1. **Visual parity:** a rebuilt page is accepted only when it matches the old page's screenshots (same layout, spacing, type, colour, content) at 390px and 1280px in light and dark. Differences must be improvements we list, not accidents.
2. **Top-system structure:** foundations, components (each with the full template), patterns, versions and changelog, gates, as in `PROCESS.md`.

## Decisions (all keep, as approved)
| # | Question | My proposal |
|---|---|---|
| 1 | Brand colour: keep the current green family (`#11B254` family; deep green for light-theme text)? | Keep |
| 2 | Typeface: keep Inter with the rupee glyph file? | Keep |
| 3 | Density: broker-app compact (rows 36 to 44px, 14px body) or roomier? | Compact, 14px body, 16px on phones for reading text |
| 4 | Themes: light and dark both at launch? | Both |
| 5 | Corner radius: 12px cards, 8px controls, pill chips? | Keep |
| 6 | Which two or three broker apps do you want it to feel closest to? | **Groww**, for structure and visual feel (owner, 09 Dec 2026): clean, simple, uncluttered |
| 7 | Anything in the current look you do not want carried over? | Tell me; I will list it under "drop" |

## Out of scope for v2.0
Figma library, framework wrappers (React/Vue), a design-token JSON for native apps. The code is the source of truth first.
