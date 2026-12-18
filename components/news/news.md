# News

**Status:** beta · **Since:** 0.16.0 · **Code:** `news.css`, demo `news.html`

## Overview
Recent headlines about one company, newest first. For dated company events use **event**.

## Anatomy
Source (medium weight) and age on one line · the headline under it, up to three lines on phone.

## Variants
None. When a headline has a link, wrap the title text in a `ds-link`.

## States
Default only. A link headline shows the usual link hover and focus.

## Spec
Row padding 16px by the card inset; hairline between rows. Source and age use the label role; headline uses the reading role, medium weight.

## Themes
Text tokens only; both themes pass the contrast gate.

## Responsive
Same at every width; the headline wraps.

## Accessibility
A list of plain text. The age is written ("2 hours ago"), never a bare icon.

## Content
Source name as published; age in words; headline as written, no trailing full stop trimming.

## Do / don't
- Do: keep the list to the latest 10. Don't: add images or summaries here.

## Changed in 0.18.0
Headlines are regular weight and share one measure (72ch).

## Code
`<li><p class="ds-news-meta"><b>Business Standard</b><span>2 hours ago</span></p><p class="ds-news-title">Headline…</p></li>`
