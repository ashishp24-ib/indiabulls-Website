# As-of line

**Status:** beta · **Since:** 0.6.0 · **Code:** `asof.css`, demo `asof.html`

## Overview
One small line under every block of data saying when the numbers are from, where, and how fresh. It is the visible form of "honest data" (DIRECTION.md, strength 1). It replaces the old free-form note line.

## Anatomy
`As of <time> · exchange · freshness word`. The freshness word is bold-ish; the rest is muted.

## Variants
None. The wording changes, the look does not.

| Case | Line |
|---|---|
| Delayed quote | As of 04 Dec 2026, 1:24 PM IST · NSE · **Delayed 15 min** |
| Live feed | As of 1:24:05 PM IST · NSE · **Live** |
| After close | As of 04 Dec 2026, 3:30 PM IST · NSE · **Market closed** |
| Reported figures | Quarter ended Sep 2026 · Source: exchange filings |
| No data | **Not available** right now. |

## States
Static.

## Spec
12/16 muted (`--text-muted`), freshness word `--text-secondary` weight 500, tabular numbers, 16px above (`--space-4`). Always directly under the block's last element, left-aligned.

## Themes / Responsive
Same tokens, same layout. Wraps on phones; never truncated.

## Accessibility
Use `<time datetime="…">` so the date and time are machine readable. The freshness is a word, never a coloured dot.

## Content
Date as "04 Dec 2026", time as "1:24 PM IST", exchange named. Say "Delayed 15 min" only if that is true for the feed. If the data is older than the feed's normal lag, say "Last updated …" with the real time and do not call it live. Never show a time the data does not reach.

## Do / don't
- Do: put it on every data block, same place. Do: use the true time of the data, not the page build time. Do: say "Not available" when there is no data.
- Don't: show a zero for missing data. Don't: use a green "live" dot as the only signal. Don't: round the time to look fresher.

## Code
`<p class="ds-asof">As of <time datetime="2026-12-04T13:24:00+05:30">04 Dec 2026, 1:24 PM IST</time> · NSE · <b>Delayed 15 min</b></p>`

## Screenshots
Gallery `docs/components.html`.
