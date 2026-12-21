# Hero

**Status:** beta · **Since:** 0.21.0 · **Code:** `hero.css`, demo `hero.html`

## Overview
The top of a full-width product page (Open Demat Account), open on the page: a display-size title, one sentence, the sign-up start (mobile number and one button), the Indiabulls app beside them on web and tablet, its six screens taking turns with a line above each, and the key numbers in an open strip along the foot.

## Anatomy
`section.ds-hero` > `.ds-hero-copy` (`h1.ds-hero-title` with one accent `span`, `p.ds-hero-lead`, `form.ds-hero-form`: a `field` with the +91 prefix, and the primary submit button) + `.ds-hero-art[data-ds-slides]` (a `.ds-hero-stage` panel holding `p.ds-hero-kicker`, `.ds-hero-caps` of six `p.ds-hero-cap`, `.ds-hero-dots` of six buttons and `.ds-hero-phones` of six `img.ds-hero-shot`; the one in view carries `data-on`; then `p.ds-hero-get` with the store links) + `dl.ds-hero-facts` (four `div` > `dt` + `dd`).

## Variants
| Class | Use |
|---|---|
| `ds-hero--center` | One centred column and no app: title, sentence, `p.ds-hero-price`, the form, then the facts strip. For a page whose first job is one headline figure (Pricing). Added in 0.26.0 |

## States
Static. The button and link have their own states.

## Spec
No panel: 32px above and below on phone and tablet, 48px on web. Web (1025+): copy and art in a 7 : 5 grid, 48px by 64px gaps. Title `--fs-display` (36 / 44 / 48px), balanced lines, the accent word in brand green in both themes (`--bg-brand-default`). Lead 16/24 secondary, at most 52 characters a line. Form at most 520px: field and button on one line from 641px (button aligned to the input) except from 768 to 1024px, where the copy column is narrow and they stack; stacked on phone. Facts: an open strip under a 1px hairline, each value above its label (the markup keeps `dt` before `dd`; the order is visual only). Two across up to 1024px, an odd last fact taking the row; four across with dividers from 1025px. Value `--fs-lg` (the section-title size: 20px phone, 24px web) semibold, tabular, primary text; label 12px muted. Only sourced figures: no customer counts or timings the owner has not confirmed.

## Themes / Responsive
Tokens only. Phone: the button fills the row and the app is hidden (the words carry it; the bottom bar repeats the action). Tablet (768 to 1024px): the app in a 300px column beside the copy (the six segments need 264px plus the panel's 16px sides; below 768px the app is hidden, like on a phone), 32px apart, so the numbers stay near the top. Web: side by side. The panel is at most 420px wide, 16px radius, a 1px line and the soft neutral gradient of the step tiles; inside it a small capitals label, the line (20px semibold, two lines kept free so the bars never move), the six bars, and a phone 264px wide that is cropped at the panel's foot (the phones box is 304px tall) so it leaves the panel instead of floating in it. Under the panel one line, "Get the app on Android or iOS". The screens are 440 by 794px (width and height set, so nothing shifts). In dark they are dimmed a little (`brightness(.88)`) so they do not glare.

## Centred variant
`section.ds-hero.ds-hero--center` > `.ds-hero-copy` (title, lead, `p.ds-hero-price`, form) + `dl.ds-hero-facts`. `ds-hero-price` stacks the figure (`b`, 1.5 times the display size: 54px phone, 66px tablet, 72px web, semibold, tabular), the unit (`span`, 16px medium) and one muted line (`small`, 14px). The copy is centred at every width; the form is at most 520px; the lead at most 60ch. The grid is one column from phone to web (the 7 : 5 and tablet columns apply only to the default hero). Figure only from the owner's published tariff. The Pricing page adds `ds-dots-host` to the hero and a `canvas.ds-dots[data-ds-dots]` as its first child (component **dots**): a still dotted field that swells around a mouse; the hero's own markup is unchanged.

## Accessibility
One `h1` per page, labelled by `aria-labelledby`. Facts are a description list, so each value is read with its label. The group is a labelled carousel; the line above each screen says what it shows, so the screens carry `alt=""`. Only the line in view is readable (the others are hidden). The six bars form one strip: each is a real button, 44px square with a 36px segment drawn inside (4px tall, dark when it is the one in view), labelled with its line, and `aria-current` marks the one in view. The turning is held by a pointer or focus on the group, a hidden tab and a screen out of view, and never starts with reduced motion.

## Content
Title states the job ("Open Your Free Demat Account Online"); one accent word. Lead: what you get, in one sentence. Nothing under the form but the button. Facts strip: four facts that also appear in the body, each label short enough for one line (about 20 characters).

## Script hooks
- `data-ds-slides` on the art group turns its screens every 5 seconds; a bar shows its screen.

## Do / don't
- Do: one primary action, the mobile number first; write each line about what that screen does, in plain words, one short sentence. Don't: add a kicker line above the title, or a second button, or show figures on the screens that are not real.

## Code
`<section class="ds-hero" id="top" aria-labelledby="h1"><div class="ds-hero-copy"><h1 class="ds-hero-title" id="h1">… <span>Online</span></h1>…</div><div class="ds-hero-art">…</div><dl class="ds-hero-facts">…</dl></section>`

## Screenshots
Gallery `docs/patterns.html`.
