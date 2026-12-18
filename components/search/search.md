# Search

**Status:** beta · **Since:** 0.2.0 · simplified in 0.3.0 · results list in 0.10.0 · **Code:** `search.css`, demo `search.html`

## Overview
A single-line search field with a magnifier, used to find a stock. Below it sits an optional results list (a listbox of stock rows).

## Anatomy
Leading search icon · `<input type="search">` · clear button (an **icon-button**, shown only when text is typed). A small `/` hint shows on web only (hidden on phones, while typing and on focus). `/` and Ctrl or Cmd+K focus the field.

## Variants and states
One size, 44px. States: default, hover (slightly darker fill), focus (ring, white surface), filled (clear button shown), disabled.

## Spec
Height `--ctl-h`; padding start `--space-10`, end `--space-12`; fill `--bg-surface-elevated`, no border; radius `--rad-ctl`; 14/20.

## Themes
Input text `--text-primary`, placeholder `--text-muted` (4.5:1 on the field fill, both themes).

## Responsive
Fills its container.

## Accessibility
`role="search"` on the wrapper; the input has `aria-label`; the clear button has `aria-label="Clear search"`. The ⌘K shortcut is a page behaviour (script contract, later).

## Content
Placeholder names what can be found: "Search stocks". Empty and no-result text belong to the results component.

## Do / don't
- Do: keep the label as `aria-label` when the placeholder names it. Do: show the clear button only with text. Do: use `type="search"`.
- Don't: use the placeholder as the only label for a form field. Don't: add a second button for submit (Enter submits). Don't: add hint badges.

## Code
See `search.html`.

## Screenshots
Gallery `docs/components.html`.

## Results list (0.10.0)
`<ul class="ds-search-results" role="listbox" hidden>` with `<li role="option"><a>` rows: a small avatar, the name (14/20, 500) and the symbol and exchange (12/16 muted). Opens when something is typed. Arrow keys move the selection (`aria-selected`, `aria-activedescendant`), Enter follows the link, Escape closes, a click outside closes. Add `data-ds-filter` to filter the rows by what is typed; otherwise listen for the `ds:search` event and fill the list from your search service. A `<li data-ds-empty>` row shows "No stocks found" when nothing matches. Without script the list stays hidden, so the page needs a plain search page or form as the fallback.
