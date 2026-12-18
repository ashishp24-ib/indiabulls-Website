# Header

**Status:** beta · **Since:** 0.11.0 · **Changed:** 1.2.0 (phone bar and full menu) · **Code:** `header.css`, demo `header.html`

## Overview
The sticky top bar: logo, the main menu (web), search, theme switch, Login and Open account. Under Products, Markets, Calculators, Learn and More a panel of link columns opens, with a card at the end; on phone and tablet one button opens the same links as a full menu. It never changes height while scrolling.

On a phone the bar holds the logo and three round buttons: search, theme and menu. Login and Open account are the two buttons in the foot of the full menu. The search button opens the field over the whole bar with a Cancel button beside it.

## Anatomy
Skip link, logo, main menu (`nav.ds-header-nav`: `a.ds-header-link` or a `button.ds-header-link` with its `div.ds-header-panel`), search button (`ds-header-searchbtn`, phone only), search field with its results list, `button.ds-header-cancel` (phone, while searching), `div.ds-header-actions` (theme icon button, Login, Open account), menu button (`ds-header-menubtn`) and the full menu (`nav.ds-header-menu`).
Panel: `div.ds-wrap.ds-header-cols` holding one `div` per column (`p.ds-header-head` and `a.ds-header-mi` links, each with a bold name and a small line) and an optional `div.ds-header-promo` (a bold title, one sentence, one small button).
Full menu: `div.ds-header-menu-body` (scrolls) with a `details.ds-header-acc` per group (summary and links; all groups share `name="ds-menu"`, so only one is open), and a plain `a.ds-header-row` for Pricing; and `div.ds-header-menu-foot` (stays on screen) with Login and Open account side by side.

## Variants
None. The layout follows the screen: phone shows the logo and the search, theme and menu buttons; from 641px the theme button, Login and Open account join the bar; from 1201px the main menu replaces the menu button.

## States
Menu names: muted, hover primary, open in brand text with the arrow turned, current page primary. Panel links: name primary, brand text on hover. The menu button shows a cross while the full menu is open.

## Spec
Height `--hdr` (56px phone, 64px web), page colour with a one-pixel line under it, layer `--z-header` (above the section bar and the bottom bar). A panel is as wide as the bar, hangs from its lower edge, has 32px above and below, columns 32px apart and equal in width; the card has 20px padding, a 1px line, `--rad-card` and `--bg-tint`. Links in a panel are at least 44px tall (8px above and below a name and its line). The full menu fills the screen under the bar and scrolls on its own; the page behind does not scroll. Search grows to 360px and sits right; on phone it is a 44px button until opened. In the full menu a group name is 56px tall in 16px medium text; the open group turns brand colour and its links sit 12px in from a 2px line; the foot has 16px around two equal buttons and clears the phone's bottom bar. Built from search, icon-button and button.

## Themes / Responsive
Colours come from tokens, so the header follows the theme. The logo file must have a version that works on both. The 1201px break is where the six menu names, the search and the three buttons fit in one row.

## Accessibility
A skip link comes first. The menus have `aria-label` ("Main", "Menu"). A menu name that opens a panel is a button with `aria-expanded` and `aria-controls`; a panel is not a dialog and does not trap focus. Escape closes the open panel (or the full menu) and returns focus to its button; a click outside closes it. The menu button says "Open menu" or "Close menu". The theme button states what it will do and keeps `aria-pressed`.

## Content
Menu names are one or two words. Each link has a bold name and, in a panel, one short line that says what is there. A card offers one next step (Open account, View IPO list). Login is "Login"; the primary button is "Open account".

## Do / don't
- Do: keep one primary button in the bar. Don't: put more than three columns and a card in a panel, or a link in a panel that is not also in the full menu.

## Changed in 1.2.0
Phone bar: the search field no longer fills the bar; a round search button (same outlined style as the theme and menu buttons) opens it over the bar (Cancel closes it). Full menu: one group open at a time, nested links, Login and Open account pinned at the foot; the theme button stays in the bar on every screen, so the menu has no theme row.

## Changed in 1.1.0
Mega menu and full menu; "Login / Sign up" became Login (secondary) and Open account (primary); the menu list is `src/menu_data.py`, copied from the owner's pre-login site, with its links turned into this site's clean paths.

## Script hooks
- `data-ds-logo` on the logo `img` (header and footer): the theme switch swaps the light and dark logo files (`ib_logo_lightbg` / `ib_logo_darkbg`).
- `.ds-header-searchbtn` opens the search field over the bar (`is-search` on the header, phone only) and closes the full menu; `.ds-header-cancel` or Escape closes it again and clears what was typed.
- A `button[aria-controls]` in `.ds-header-nav` opens its panel; `.ds-header-menubtn` opens `.ds-header-menu` (the page gets `ds-noscroll` meanwhile).

## Code
`<header class="ds-header"><div class="ds-wrap"><a class="ds-header-logo">…</a><nav class="ds-header-nav"><button class="ds-header-link" aria-expanded="false" aria-controls="mm-0">Products</button><div class="ds-header-panel" id="mm-0" hidden>…</div>…</nav><div class="ds-search">…</div><div class="ds-header-actions">…</div><button class="ds-header-menubtn">…</button></div><nav class="ds-header-menu" hidden>…</nav></header>`

## Screenshots
Gallery `docs/patterns.html`.
