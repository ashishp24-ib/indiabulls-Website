# Inventory of the old project (frozen reference)

Source: `../Website/` at v9.12, 09 Dec 2026. Decision per item: **keep** (copy the file as is, after checking), **redo** (build again through the full process, using the old one as a spec), **drop** (do not carry over).

## Foundations and tooling
| Item | Old location | Decision | Note |
|---|---|---|---|
| Colour primitives and the contrast gate | `tools/tokens.py`, `design-system.css` section 1 | keep | Proven; re-document each role with its pairs |
| Semantic tokens (bg, text, border, change, state) | `design-system.css` section 1 | redo | Re-derive names from principles; avoid duplicates |
| Type scale and roles (display, heading, body, data) | `design-system.css` section 2 | redo | Keep Inter and the 550 data weight idea |
| Spacing, shape, elevation, motion | sections 2 to 3 | keep | 4px grid, radii 12/8/pill |
| Fonts (Inter latin, rupee glyph) | `fonts/` | keep | |
| Icons (Material Symbols Rounded, 59 used) | `tools/icons.py`, `fetch_icons.py` | keep | One icon source |
| 4px grid lint, token lint, no `!important` | `tools/lint_css.py` | keep | Port; start with zero baseline |
| Unknown-class check, page-class gate | `tools/ds_check.py`, `page_classes.py` | keep | New project starts at zero page-only classes |
| Build and asset pruning | `build.py`, `tools/assets.py` | redo | Simpler: one CSS, one JS |
| `site.css` (about 2,600 lines of page rules) | `design-system/site.css` | drop | Everything in it becomes a component or pattern |
| Live page copies in docs | `tools/export_pages.py` | drop | Docs render components and patterns directly |

## Components (37 in the old catalog)
| Batch | Components | Notes from the old build |
|---|---|---|
| 1 Actions and inputs | button, icon-button, link, field, search, check, switch, range, otp, drop, chips, choice | Link has an arrow variant; chips glide the highlight; fields need error/help states |
| 2 Data display | table (with option-chain variant), row/date/main/end, card, stat tile, scale (range pointer), bar, ichart (line, candle, dotted gradient), badge, signal, change (`ds-chg`), avatar, divider | Table spec is settled: head 12/500, cell 14/500, 36px rows, sticky first column, scroll shadows, hover row. Option chain adds OI bars, strike column, ATM row, current-price pill |
| 3 Navigation | tabs (underline with glide), crumbs, pager, menu, steps (rich), accordion and FAQ, header, footer, mobile bottom bar | Section nav bar appears on scroll; theme switch uses a view transition |
| 4 Feedback and overlays | alert, banner, toast, sheet/dialog, empty, skeleton, tooltip and info marker | Info marker (`inf`) was page-only; make it a real component |

## Real data to reuse (do not invent new numbers)
`../Website/pages/stock-details/raw/` (candles, financials, peers, shareholding, extra: news, mutual funds, events, quarterly, peers) and `../Website/pages/indices/raw/`.

## Lessons learned (carry into the process)
- Page rules in a later CSS layer beat component rules; pages must not restyle components.
- A table is one component; do not let option chains, depth ladders and pivots become separate systems.
- Bright green in dark theme is for the primary button and up-moves only.
- Container `overflow` rules clip absolutely positioned labels (chart axis labels were clipped by `overflow-y:hidden`); test every chart at phone and web.
- Stacked cards need a defined gap between every combination (rows, accordions, cards).
- Info markers, sticky headers and sticky first columns need their own spec; they were the main sources of one-off CSS.
